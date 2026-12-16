# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [i18n/CONTRIBUTING-ZH.md](i18n/CONTRIBUTING-ZH.md)
- [i18n/README-JA.md](i18n/README-JA.md)
- [i18n/README-KR.md](i18n/README-KR.md)
- [i18n/README-TW.md](i18n/README-TW.md)
- [i18n/README-ZH.md](i18n/README-ZH.md)
- [package.json](package.json)
- [packages/agentflow/package.json](packages/agentflow/package.json)
- [packages/components/README-ZH.md](packages/components/README-ZH.md)
- [packages/components/README.md](packages/components/README.md)
- [packages/components/package.json](packages/components/package.json)
- [packages/components/src/utils.ts](packages/components/src/utils.ts)
- [packages/observe/package.json](packages/observe/package.json)
- [packages/server/README-ZH.md](packages/server/README-ZH.md)
- [packages/server/README.md](packages/server/README.md)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/src/NodesPool.ts](packages/server/src/NodesPool.ts)
- [packages/server/src/commands/start.ts](packages/server/src/commands/start.ts)
- [packages/server/src/index.ts](packages/server/src/index.ts)
- [packages/server/src/utils/index.ts](packages/server/src/utils/index.ts)
- [packages/ui/README-ZH.md](packages/ui/README-ZH.md)
- [packages/ui/README.md](packages/ui/README.md)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Flowise codebase architecture, explaining its purpose as a visual AI workflow builder, the monorepo structure, core architectural components, and deployment patterns. 

Flowise is a low-code/no-code platform for building AI agent workflows and chatbots visually. It provides a drag-and-drop interface for connecting AI models, tools, vector stores, and other components to create complex conversational AI applications without writing code.

For detailed information about specific subsystems, refer to:
- Key Concepts & Terminology: [Key Concepts & Terminology](#1.1) — Define core concepts like Chatflows, Agentflows, Nodes, Tools, Chains, Agents, Memory, and the `INode` interface.
- Monorepo Structure: [Monorepo Structure](#1.2) — Explain the `packages/` directory structure: server, ui, components, agentflow, observe, and api-documentation.
- Component plugin architecture: [Component Plugin System](#2.2)
- Execution patterns: [Execution Engines](#3)
- User interface implementation: [UI Architecture](#2.4)
- Security implementation: [Security & Access Control](#2.5)

Sources: [README.md:1-210](), [packages/server/src/index.ts:64-159]()

---

## System Purpose and Architecture

Flowise enables users to visually construct AI workflows called "chatflows" and "agentflows" by connecting pre-built components on a canvas. The system executes these visual graphs by traversing nodes, calling AI provider APIs, managing conversation state, and returning results via REST API or streaming.

### High-Level System Mapping

The following diagram bridges the visual interface concepts to the underlying code entities that manage them.

```mermaid
graph TB
    subgraph "Natural Language Space (User Concepts)"
        UserCanvas["Visual Canvas"]
        UserNode["Workflow Node"]
        UserCred["API Credentials"]
    end
    
    subgraph "Code Entity Space (System Implementation)"
        UI_Package["packages/ui"]
        Server_Package["packages/server"]
        Comp_Package["packages/components"]
        
        ReactFlow["ReactFlow Canvas<br/>(packages/ui/src/views/canvas)"]
        NodesPool["NodesPool Registry<br/>(packages/server/src/NodesPool.ts)"]
        ChatflowEntity["ChatFlow Entity<br/>(packages/server/src/database/entities/ChatFlow.ts)"]
        AppClass["App.ts<br/>(packages/server/src/index.ts)"]
        INode["INode Interface<br/>(packages/components/src/Interface.ts)"]
    end

    UserCanvas --> ReactFlow
    UserNode --> INode
    UserNode --> NodesPool
    UserCred --> Comp_Package
    
    ReactFlow --> ChatflowEntity
    ChatflowEntity --> AppClass
    NodesPool --> Comp_Package
```

**Diagram: Mapping User Concepts to Code Entities**

Sources: [packages/server/src/index.ts:64-159](), [packages/components/package.json:1-16]()

The system follows a plugin-based architecture where the `NodesPool` class dynamically discovers and loads component nodes from the `flowise-components` package at startup [packages/server/src/index.ts:98-100](). Each workflow execution traverses the visual graph, initializing nodes with credentials from the database and executing them in sequence or parallel depending on dependencies.

Sources: [packages/server/src/index.ts:98-100](), [packages/components/package.json:1-16]()

---

## Monorepo Structure

Flowise is organized as a Turborepo monorepo with several main packages managed by pnpm workspaces [package.json:6-12](). For a deep dive into the directory layout and build orchestration, see [Monorepo Structure](#1.2).

| Package | Path | Purpose |
|---------|------|---------|
| **server** | `packages/server` | Express.js backend providing REST API, execution engine, and database management. |
| **ui** | `packages/ui` | React + Vite frontend with ReactFlow canvas for visual workflow building. |
| **components** | `packages/components` | Plugin library containing integrations with AI providers, vector stores, and tools. |
| **agentflow** | `packages/agentflow` | Modular React component for advanced agentic graph workflows. |
| **observe** | `packages/observe` | Runtime observability SDK for monitoring execution trees. |
| **api-docs** | `packages/api-documentation` | Auto-generated swagger-ui API documentation. |

```mermaid
graph LR
    Root["Root Package<br/>package.json<br/>(Turbo + PNPM)"]
    
    Server["packages/server<br/>(flowise)"]
    UI["packages/ui<br/>(flowise-ui)"]
    Components["packages/components<br/>(flowise-components)"]
    Agentflow["packages/agentflow<br/>(@flowiseai/agentflow)"]
    Observe["packages/observe<br/>(@flowiseai/observe)"]
    
    Root -->|"workspaces"| Server
    Root -->|"workspaces"| UI
    Root -->|"workspaces"| Components
    Root -->|"workspaces"| Agentflow
    Root -->|"workspaces"| Observe
    
    UI -->|"API"| Server
    Server -->|"imports"| Components
    Agentflow -->|"shared"| UI
    Observe -->|"monitors"| Server
```

**Diagram: Monorepo package relationships**

Sources: [package.json:6-12](), [package.json:14-17]()

The root `package.json` defines workspace configuration and build orchestration via Turbo [package.json:14-17](). Build order is generally managed by dependencies where `server` depends on `flowise-components` and `flowise-ui` [packages/server/package.json:138-140]().

Sources: [package.json:6-12](), [package.json:14-17](), [packages/server/package.json:138-140]()

---

## Core Technology Stack

### Backend Stack
The `packages/server` package uses:
- **Express.js**: HTTP server framework [packages/server/package.json:134]().
- **TypeORM**: ORM supporting SQLite, PostgreSQL, MySQL, and MariaDB [packages/server/package.json:180]().
- **BullMQ**: Redis-based job queue for distributed execution [packages/server/package.json:123]().
- **Passport.js**: Authentication middleware [packages/server/package.json:162]().

Sources: [packages/server/package.json:123-180]()

### Frontend Stack
The `packages/ui` and `packages/agentflow` packages use:
- **React 18**: UI library [packages/ui/package.json:86]().
- **Vite**: Build tool and dev server [packages/ui/package.json:157]().
- **ReactFlow**: Graph visualization library [packages/ui/package.json:99]().
- **Material-UI (MUI)**: Component library [packages/ui/package.json:53]().
- **Redux Toolkit**: State management [packages/ui/package.json:57]().

Sources: [packages/ui/package.json:53-157]()

### Component Library Stack
The `packages/components` package integrates a vast AI ecosystem:
- **LangChain Core**: `@langchain/core: 1.1.20` [packages/components/package.json:98]().
- **AI Providers**: OpenAI, Anthropic, Google, AWS Bedrock, etc. [packages/components/package.json:63-116]().
- **Sandboxing**: `vm2` for secure custom code execution [packages/components/src/utils.ts:19]().

Sources: [packages/components/package.json:63-116](), [packages/components/src/utils.ts:19]()

---

## Component Plugin Discovery

The server dynamically discovers and loads components at startup through the `NodesPool` class [packages/server/src/index.ts:98-100](). For details on how nodes are loaded and filtered, see [Component Plugin System](#2.2).

### Component Discovery Mapping

The following diagram illustrates how natural language configuration and directory structures map to runtime code entities during discovery.

```mermaid
graph TB
    subgraph "Natural Language Space (Plugin Concepts)"
        DirectoryScan["Directory Scan<br/>packages/components/dist/nodes"]
        CredentialMap["Credential Definitions<br/>packages/components/dist/credentials"]
    end
    
    subgraph "Code Entity Space (Runtime Implementation)"
        AppInit["App.initDatabase()<br/>(packages/server/src/index.ts)"]
        NodesPool["NodesPool Instance<br/>(packages/server/src/NodesPool.ts)"]
        ComponentNodes["componentNodes Dictionary<br/>(packages/server/src/NodesPool.ts)"]
    end

    DirectoryScan --> NodesPool
    CredentialMap --> NodesPool
    AppInit --> NodesPool
    NodesPool --> ComponentNodes
```

**Diagram: NodesPool Discovery Lifecycle**

Sources: [packages/server/src/index.ts:98-100](), [packages/components/package.json:12-15]()

---

## Deployment and Operations

Flowise supports two primary deployment modes defined in `MODE` [packages/server/src/Interface.ts]():
1. **Standard Mode**: Single process handling both API and execution.
2. **Queue Mode**: Distributed architecture using Redis and BullMQ for horizontal scaling [packages/server/src/index.ts:137-158]().

For details on Docker, environment variables, and scaling, see [Deployment & Operations](#10).

### Multi-Backend Storage
Flowise abstracts storage via `StorageProviderFactory` [packages/server/src/utils/index.ts:41]() supporting:
- **Local**: Default file system storage.
- **AWS S3**: Integration via `multer-s3` [packages/server/package.json:156]().
- **Google Cloud Storage**: Integration via `multer-cloud-storage` [packages/server/package.json:155]().
- **Azure Blob**: Integration via `multer-azure-blob-storage` [packages/server/package.json:154]().

Sources: [packages/server/package.json:154-156](), [README.md:55-84](), [packages/server/src/index.ts:137-158]()

---

## Summary of Subsystems

- **[Key Concepts & Terminology](#1.1)**: Explains Chatflows (DAG) vs. Agentflows (Stateful) and the `INode` interface.
- **[Monorepo Structure](#1.2)**: Details the pnpm workspace and turbo build orchestration.
- **[Execution Engines](#3)**: Covers the traversal logic for running visual graphs.
- **[AI Model Integration](#4)**: Details the model registry and provider implementations.
- **[Storage & File Management](#7)**: Documents the multi-backend BLOB storage and file validation.
- **[Deployment & Operations](#10)**: Covers Docker, environment variables, and observability.

Sources: [README.md:86-124](), [package.json:1-12]()

---

# Page: Key Concepts & Terminology

# Key Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/src/Interface.ts](packages/components/src/Interface.ts)
- [packages/server/src/Interface.ts](packages/server/src/Interface.ts)
- [packages/server/src/database/entities/Assistant.ts](packages/server/src/database/entities/Assistant.ts)
- [packages/server/src/database/entities/ChatFlow.ts](packages/server/src/database/entities/ChatFlow.ts)
- [packages/server/src/database/entities/ChatMessage.ts](packages/server/src/database/entities/ChatMessage.ts)
- [packages/server/src/database/entities/ChatMessageFeedback.ts](packages/server/src/database/entities/ChatMessageFeedback.ts)
- [packages/server/src/database/entities/Credential.ts](packages/server/src/database/entities/Credential.ts)
- [packages/server/src/database/entities/Tool.ts](packages/server/src/database/entities/Tool.ts)
- [packages/server/src/database/entities/Variable.ts](packages/server/src/database/entities/Variable.ts)
- [packages/server/src/database/entities/index.ts](packages/server/src/database/entities/index.ts)
- [packages/server/src/database/migrations/mariadb/index.ts](packages/server/src/database/migrations/mariadb/index.ts)
- [packages/server/src/database/migrations/mysql/index.ts](packages/server/src/database/migrations/mysql/index.ts)
- [packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts](packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts)
- [packages/server/src/database/migrations/postgres/index.ts](packages/server/src/database/migrations/postgres/index.ts)
- [packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts](packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts)
- [packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts](packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts)
- [packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts](packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts)
- [packages/server/src/database/migrations/sqlite/index.ts](packages/server/src/database/migrations/sqlite/index.ts)
- [packages/server/src/enterprise/controllers/account.controller.ts](packages/server/src/enterprise/controllers/account.controller.ts)
- [packages/server/src/enterprise/routes/account.route.ts](packages/server/src/enterprise/routes/account.route.ts)
- [packages/server/src/routes/index.ts](packages/server/src/routes/index.ts)
- [packages/server/src/utils/constants.ts](packages/server/src/utils/constants.ts)
- [packages/ui/src/api/account.api.js](packages/ui/src/api/account.api.js)
- [packages/ui/src/api/feedback.js](packages/ui/src/api/feedback.js)
- [packages/ui/src/routes/MainRoutes.jsx](packages/ui/src/routes/MainRoutes.jsx)
- [packages/ui/src/utils/genericHelper.js](packages/ui/src/utils/genericHelper.js)
- [packages/ui/src/views/organization/index.jsx](packages/ui/src/views/organization/index.jsx)

</details>



## Purpose & Scope

This page defines the foundational concepts, interfaces, and architectural abstractions used throughout Flowise. These core entities include **Chatflows**, **Agentflows**, **Nodes**, **Tools**, **Chains**, **Agents**, **Memory**, and the `INode` component interface. Understanding these concepts is essential for navigating the codebase and working with any subsystem in Flowise.

For monorepo layout details, see page 1.2. For deep execution mechanics, see page 3.

---

## Workflows: Chatflows vs Agentflows

Flowise supports multiple workflow execution paradigms. The base configuration for any workflow is persisted via the `ChatFlow` TypeORM entity and governed by `IChatFlow`.

### IChatFlow - Workflow Definition

The `IChatFlow` interface and its corresponding entity define the structural schema of a workflow stored in the database:

```typescript
export interface IChatFlow {
    id: string
    name: string
    flowData: string              // JSON-serialized ReactFlow graph payload
    updatedDate: Date
    createdDate: Date
    deployed?: boolean
    isPublic?: boolean
    apikeyid?: string
    analytic?: string
    speechToText?: string
    textToSpeech?: string
    chatbotConfig?: string       // UI configuration (theme, starter prompts)
    apiConfig?: string           // API-specific parameter overrides
    category?: string
    type?: ChatflowType          // 'CHATFLOW' | 'MULTIAGENT' | 'ASSISTant' | 'AGENTFLOW'
    mcpServerConfig?: string
    workspaceId: string
    webhookSecret?: string | null
    webhookSecretConfigured?: boolean
}

export type ChatflowType = 'CHATFLOW' | 'MULTIAGENT' | 'ASSISTANT' | 'AGENTFLOW'
```

**Sources:** [packages/server/src/Interface.ts:59-80](), [packages/server/src/database/entities/ChatFlow.ts:1-75]()

### Workflow Types Comparison

| Type | Execution Engine | Execution Model | Implementation Reference |
|------|-----------------|-----------------|--------------------------|
| `CHATFLOW` | `buildChatflow.ts` | DAG (Directed Acyclic Graph) | Breadth-first search traversal [packages/server/src/utils/buildChatflow.ts:49]() |
| `MULTIAGENT` | `buildChatflow.ts` | LangGraph-based | Supervisor/Worker multi-agent orchestration [packages/server/src/utils/buildChatflow.ts:49]() |
| `AGENTFLOW` | `buildAgentflow.ts` | Stateful Sequential Graph | Queue-based execution with loop boundaries [packages/server/src/utils/buildAgentflow.ts:170]() |

**Sources:** [packages/server/src/Interface.ts:19-21](), [packages/server/src/database/entities/ChatFlow.ts:5-10](), [packages/server/src/utils/buildChatflow.ts:49](), [packages/server/src/utils/buildAgentflow.ts:170]()

### Chatflow Execution Model (DAG)

Standard Chatflows use a Breadth-First Search (BFS) graph traversal algorithm. The execution engine analyzes node dependencies and initializes nodes that have zero incoming edges as entry points.

Title: Chatflow DAG Execution Logic
```mermaid
graph LR
    "getStartingNode()" --> "constructGraphs()"
    "constructGraphs()" --> "buildFlow()"
    "buildFlow()" --> "resolveVariables()"
    "resolveVariables()" --> "Node.init() / Node.run()"
```

**Key characteristics:**
- Graph topology is constructed via `constructGraphs` [packages/server/src/utils/index.ts:155-207]().
- Entry points are determined using `getStartingNode` [packages/server/src/utils/index.ts:213-221]().
- Variable interpolation across graph edges is performed by `resolveVariables` [packages/server/src/utils/buildChatflow.ts:184-193]().

**Sources:** [packages/server/src/utils/index.ts:155-221](), [packages/server/src/utils/buildChatflow.ts:184-193]()

### Agentflow Execution Model (Stateful)

Agentflows (type `AGENTFLOW`) utilize a stateful model capable of managing iterative loops, conditional routing, and persistent execution state. Execution is coordinated by queue-based processors that evaluate node outputs and transition states.

Title: Agentflow Stateful Execution Logic
```mermaid
graph TB
    "StartNode" --> "nodeExecutionQueue"
    "nodeExecutionQueue" -- "Dequeue" --> "processNodeOutputs()"
    "processNodeOutputs()" -- "Next Nodes" --> "nodeExecutionQueue"
    "processNodeOutputs()" -- "State Update" --> "ExecutionEntity"
    "processNodeOutputs()" -- "Conditionals" --> "waitingNodes"
```

**Key characteristics:**
- Execution runtimes are persisted in the `Execution` entity [packages/server/src/Interface.ts:176-188]().
- Loop iterations are bounded by execution constraints [packages/server/src/utils/buildAgentflow.ts:170-174]().
- Supports human-in-the-loop flows via `agentInterruptToolNode` [packages/components/src/Interface.ts:230]().

**Sources:** [packages/server/src/Interface.ts:176-188](), [packages/server/src/utils/buildAgentflow.ts:67-174](), [packages/components/src/Interface.ts:216-232]()

---

## Nodes: The Component System

Nodes are the atomic functional units of Flowise. Every component (such as an LLM provider, Tool, Chain, or Vector Store) implements the `INode` interface.

### INode Interface

The `INode` interface defines component metadata, input parameters, credential hooks, and execution handlers:

```typescript
export interface INode extends INodeProperties {
    credential?: INodeParams
    inputs?: INodeParams[]
    output?: INodeOutputsValue[]
    loadMethods?: {
        [key: string]: (nodeData: INodeData, options?: ICommonObject) => Promise<INodeOptionsValue[]>
    }
    vectorStoreMethods?: {
        upsert: (nodeData: INodeData, options?: ICommonObject) => Promise<IndexingResult | void>
        search: (nodeData: INodeData, options?: ICommonObject) => Promise<any>
        delete: (nodeData: INodeData, ids: string[], options?: ICommonObject) => Promise<void>
    }
    init?(nodeData: INodeData, input: string, options?: ICommonObject): Promise<any>
    run?(nodeData: INodeData, input: string, options?: ICommonObject): Promise<string | ICommonObject>
}
```

**Sources:** [packages/components/src/Interface.ts:150-164]()

### INodeData - Runtime Instance

`INodeData` represents the instantiated node configuration and state on the canvas during graph compilation and runtime execution:

```typescript
export interface INodeData extends INodeProperties {
    id: string
    inputs?: ICommonObject
    outputs?: ICommonObject
    credential?: string
    instance?: any
    loadMethod?: string
}
```

**Sources:** [packages/components/src/Interface.ts:166-173]()

Title: UI to Code Entity Mapping - Node Architecture
```mermaid
graph TD
    subgraph "Natural Language & UI Space (packages/ui)"
        "CanvasNode"["CanvasNode.jsx"]
        "NodeInputHandler"["NodeInputHandler.jsx"]
    end

    subgraph "Persistence & Routing (packages/server)"
        "ChatFlow"["ChatFlow Entity"]
        "NodesPool"["NodesPool.ts"]
    end

    subgraph "Code Entity Space (packages/components)"
        "INode"["INode Interface"]
        "INodeData"["INodeData Runtime Instance"]
        "ComponentFile"["ChatOpenAI.ts / Tool Node"]
    end

    "CanvasNode" -- "serializes to JSON" --> "ChatFlow"
    "NodesPool" -- "discovers and loads" --> "ComponentFile"
    "ComponentFile" -- "implements" --> "INode"
    "ChatFlow" -- "instantiates" --> "INodeData"
```

**Sources:** [packages/components/src/Interface.ts:150-173](), [packages/server/src/database/entities/ChatFlow.ts:13-75]()

---

## Agents, Tools & Memory

### Agents
Agents leverage LLM reasoning loops to decide actions dynamically.
- **Sequential Agents**: Use `ISeqAgentNode` for strict dependency-ordered step execution [packages/components/src/Interface.ts:216-232]().
- **Multi-Agents**: Use `IMultiAgentNode` to orchestrate Supervisor/Worker team structures [packages/components/src/Interface.ts:197-211]().

### Tools
Tools allow agents to interface with external APIs, databases, or custom functions. They are modeled via the `ITool` interface and persisted as database entities [packages/server/src/Interface.ts:115-126](). In component packages, tools wrap around LangChain tool primitives like `DynamicStructuredTool`.

### Memory
Memory subsystems manage conversational context and state persistence across message turns. Flowise supports standard LangChain memory structures (e.g., `BufferMemory`, `ConversationSummaryMemory`) alongside external datastores like Redis or MongoDB [packages/components/src/Interface.ts:1-3]().

---

## Variable & Persistence System

### Variable Resolution
Flowise provides a dynamic variable replacement engine (`{{variable}}`) evaluated during workflow execution:
- **Global Variables**: Stored in the `Variable` persistence entity [packages/server/src/Interface.ts:148-156]().
- **System Variables**: Prefixes such as `$flow`, `$vars`, and `$iteration` are resolved inside runtime helper routines.

### Database Persistence
Flowise uses TypeORM to support multi-dialect database persistence (PostgreSQL, MySQL, SQLite, MariaDB) with structured migrations.

Title: Data Persistence Entity Relationship Mapping
```mermaid
graph TD
    subgraph "Database Entities (packages/server/src/database/entities)"
        "ChatFlow"["ChatFlow.ts"]
        "ChatMessage"["ChatMessage.ts"]
        "Credential"["Credential.ts"]
        "Tool"["Tool.ts"]
        "Execution"["Execution.ts"]
        "Variable"["Variable.ts"]
    end

    subgraph "Migrations Management (packages/server/src/database/migrations)"
        "SqliteMigrations"["sqlite/index.ts"]
        "PostgresMigrations"["postgres/index.ts"]
        "MysqlMigrations"["mysql/index.ts"]
    end

    "SqliteMigrations" -- "executes schema" --> "ChatFlow"
    "PostgresMigrations" -- "executes schema" --> "ChatMessage"
    "MysqlMigrations" -- "executes schema" --> "Execution"
```

**Sources:** [packages/server/src/Interface.ts:59-188](), [packages/server/src/database/migrations/sqlite/index.ts:1-100](), [packages/server/src/database/migrations/postgres/index.ts:1-100](), [packages/server/src/database/migrations/mysql/index.ts:1-100]()

---

## Code Execution Sandbox

Custom script evaluation inside `CustomFunction` or `CustomTool` nodes is securely isolated within a `NodeVM` execution sandbox. 
- **Security Whitelist**: Module availability is restricted via `availableDependencies` [packages/components/src/utils.ts]() and built-in restrictions (`defaultAllowBuiltInDep`).

**Sources:** [packages/components/src/Interface.ts:150-164]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/agentflow/package.json](packages/agentflow/package.json)
- [packages/components/package.json](packages/components/package.json)
- [packages/components/src/utils.ts](packages/components/src/utils.ts)
- [packages/observe/package.json](packages/observe/package.json)
- [packages/server/bin/dev](packages/server/bin/dev)
- [packages/server/bin/dev.cmd](packages/server/bin/dev.cmd)
- [packages/server/bin/run](packages/server/bin/run)
- [packages/server/bin/run.cmd](packages/server/bin/run.cmd)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/src/index.ts](packages/server/src/index.ts)
- [packages/server/src/utils/index.ts](packages/server/src/utils/index.ts)
- [packages/ui/.env.example](packages/ui/.env.example)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/store/constant.js](packages/ui/src/store/constant.js)
- [packages/ui/vite.config.js](packages/ui/vite.config.js)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document describes the physical organization of the Flowise codebase as a monorepo. It explains the core packages (`server`, `ui`, `components`, `agentflow`, `observe`, `api-documentation`), their inter-dependencies, build tooling (pnpm workspaces and Turborepo build orchestration), and how they relate to form the complete Flowise application runtime.

---

## Monorepo Layout & Workspace Dependency Graph

Flowise is organized as a single monorepo managed by **pnpm workspaces** and orchestrated by **Turborepo** [package.json:6-17](). The structure separates the backend execution engine (`packages/server`), the node component library (`packages/components`), user interfaces (`packages/ui`, `packages/agentflow`, `packages/observe`), and API documentation (`packages/api-documentation`) [package.json:6-12]().

```mermaid
graph TB
    subgraph "Root Workspace"
        RootPkg["package.json"]
        TurboConfig["turbo.json"]
        PnpmLock["pnpm-lock.yaml"]
    end
    
    subgraph "packages/"
        Server["packages/server<br/>(flowise)"]
        UI["packages/ui<br/>(flowise-ui)"]
        Agentflow["packages/agentflow<br/>(@flowiseai/agentflow)"]
        Observe["packages/observe<br/>(@flowiseai/observe)"]
        Components["packages/components<br/>(flowise-components)"]
        APIDocs["packages/api-documentation"]
    end
    
    RootPkg -->|"manages"| Server
    RootPkg -->|"manages"| UI
    RootPkg -->|"manages"| Agentflow
    RootPkg -->|"manages"| Observe
    RootPkg -->|"manages"| Components
    RootPkg -->|"manages"| APIDocs
    
    Server -->|"workspace:^"| Components
    Server -->|"workspace:^"| UI
    
    UI -.->|"embeds"| Agentflow
    Observe -.->|"analyzes"| Agentflow
```

**Sources:** [package.json:6-12](), [packages/server/package.json:109-111]()

---

## Workspace Configuration & Resolution Strategy

The root `package.json` defines the workspace structure under the `workspaces` array, encompassing the `packages/*` glob alongside specific directory entries [package.json:6-12](). 

| Configuration Aspect | Target Value | Source Location |
|----------------------|--------------|-----------------|
| Package Manager | `pnpm ^10.26.0` | [package.json:107]() |
| Build Orchestrator | `turbo 1.10.16` | [package.json:65]() |
| Node.js Runtime Engine | `^24` | [package.json:106]() |
| Shared Lockfile | `pnpm-lock.yaml` | [pnpm-lock.yaml:1]() |

To prevent version divergence across deep transitive dependencies (particularly within LangChain SDKs, AI client providers like `openai`, and security-critical sub-dependencies), the monorepo enforces strict version alignment through global `pnpm.overrides` and `resolutions` blocks in the root configuration [package.json:68-118]().

**Sources:** [package.json:68-118](), [pnpm-lock.yaml:1-43]()

---

## Package Breakdown

### Package: `packages/server/` (`flowise`)
The server package is the core backend application built using Express.js [packages/server/package.json:1-4]() and TypeScript.
- **CLI & Binary**: Configured via `@oclif/core` to expose the `flowise` executable command [packages/server/package.json:7-9]().
- **Lifecycle Management**: The `App` class initialized in `index.ts` sets up the `DataSource` (TypeORM), `NodesPool`, `CachePool`, `AbortControllerPool`, `RateLimiterManager`, and `SSEStreamer` [packages/server/src/index.ts:63-77]().
- **Queue Mode**: Conditionally activates `QueueManager` and `RedisEventSubscriber` when `process.env.MODE === MODE.QUEUE` [packages/server/src/index.ts:138-157]().

**Sources:** [packages/server/package.json:1-183](), [packages/server/src/index.ts:63-165]()

### Package: `packages/components/` (`flowise-components`)
This package encapsulates the entire library of AI provider integrations, chains, agents, memory providers, tools, and document loaders [packages/components/package.json:1-188]().
- **Exports**: Exposes main entry points for server consumption at `dist/src/index` and `dist/nodes/index` [packages/components/package.json:5-16]().
- **Sandbox Security**: Defines the strict whitelist of modules permitted for import within the `NodeVM` custom function execution environment via `availableDependencies` [packages/components/src/utils.ts:58-117]().

**Sources:** [packages/components/package.json:1-188](), [packages/components/src/utils.ts:58-117]()

### Package: `packages/ui/` (`flowise-ui`)
The legacy React frontend providing the visual canvas, node property drawers, chat interfaces, and management dashboards [packages/ui/package.json:1-161]().
- **Framework & State**: React 18, Vite build system, Redux Toolkit state management, and ReactFlow graph visualization [packages/ui/package.json:56-101]().
- **Proxy Configuration**: Routes API requests during local development to the backend Express server [packages/ui/vite.config.js:8-20]().

**Sources:** [packages/ui/package.json:1-161](), [packages/ui/vite.config.js:1-51]()

### Packages: `packages/agentflow/` & `packages/observe/`
Modern, embeddable React component libraries (`@flowiseai/agentflow` and `@flowiseai/observe`) designed for modular agent workflow visualization and runtime observability [packages/agentflow/package.json:1-10], [packages/observe/package.json:1-10]().
- **Architecture**: Domain-driven modular design incorporating strict separation between atoms, features, and core infrastructure.
- **Publishing**: Automated builds and independent publishing configuration to the public npm registry [packages/agentflow/package.json:25-28](), [packages/observe/package.json:26-29]().

**Sources:** [packages/agentflow/package.json:1-147](), [packages/observe/package.json:1-132]()

---

## Build Orchestration (Turborepo)

Turborepo orchestrates task execution across workspace boundaries by reading `turbo.json` and respecting package dependency declarations.

### Task Execution Commands

| Command | Action Description | Underlying Script Implementation |
|---------|-------------------|----------------------------------|
| `pnpm build` | Executes coordinated parallel builds across all packages | `turbo run build` [package.json:14]() |
| `pnpm build:docker` | Builds core packages while excluding experimental UI packages | `turbo run build --filter=!@flowiseai/agentflow --filter=!@flowiseai/observe` [package.json:15]() |
| `pnpm dev` | Starts development watchers in parallel across packages | `turbo run dev --parallel --no-cache` [package.json:17]() |

**Sources:** [package.json:13-39]()

---

## Cross-Package Code Entities & Integration Map

The following diagram bridges natural language subsystem descriptions to exact code entities, classes, and workspace dependency links within the codebase:

```mermaid
classDiagram
    direction LR
    class App ["App (packages/server/src/index.ts)"] {
        +express.Application app
        +NodesPool nodesPool
        +CachePool cachePool
        +initDatabase()
    }
    
    class NodesPool ["NodesPool (packages/server/src/NodesPool.ts)"] {
        +initialize()
        +componentNodes
    }

    class ComponentUtils ["utils (packages/components/src/utils.ts)"] {
        +availableDependencies
        +getBaseClasses()
        +handleErrorMessage()
    }

    class AgentflowCanvas ["Agentflow (packages/agentflow/src)"] {
        +AgentflowProvider
        +useAgentflow()
    }

    class ObserveViewer ["Observe (packages/observe/src)"] {
        +ObserveProvider
        +ExecutionsViewer
    }

    App --> NodesPool : "instantiates [packages/server/src/index.ts:99]"
    NodesPool --> ComponentUtils : "loads nodes from flowise-components"
    App --> ComponentUtils : "calls flowise-components utils"
    ObserveViewer ..> AgentflowCanvas : "consumes components/types"
```

**Sources:** [packages/server/package.json:109-111](), [packages/server/src/index.ts:64-101](), [packages/components/src/utils.ts:58-148]()

---

# Page: System Architecture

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

# Page: Server Runtime & Initialization

# Server Runtime & Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/agentflow/package.json](packages/agentflow/package.json)
- [packages/components/package.json](packages/components/package.json)
- [packages/components/src/utils.ts](packages/components/src/utils.ts)
- [packages/observe/package.json](packages/observe/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/src/DataSource.ts](packages/server/src/DataSource.ts)
- [packages/server/src/database/migrations/mysql/1693840429259-Init.ts](packages/server/src/database/migrations/mysql/1693840429259-Init.ts)
- [packages/server/src/database/migrations/postgres/1693891895163-Init.ts](packages/server/src/database/migrations/postgres/1693891895163-Init.ts)
- [packages/server/src/database/migrations/postgres/1711637331047-AddDocumentStore.ts](packages/server/src/database/migrations/postgres/1711637331047-AddDocumentStore.ts)
- [packages/server/src/database/migrations/sqlite/1693835579790-Init.ts](packages/server/src/database/migrations/sqlite/1693835579790-Init.ts)
- [packages/server/src/index.ts](packages/server/src/index.ts)
- [packages/server/src/utils/index.ts](packages/server/src/utils/index.ts)
- [packages/server/src/utils/rateLimit.ts](packages/server/src/utils/rateLimit.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents the Express.js server startup process, including the initialization sequence, middleware configuration, and runtime mode selection. The server is responsible for orchestrating the execution engine, managing component plugins, handling authentication, and serving the REST API.

For information about component discovery and loading, see [Component Plugin System](#2.2). For queue-based execution architecture, see [Queue Mode & Worker Architecture](#3.4).

---

## Overview

The Flowise server follows a two-phase initialization pattern implemented in the `App` class:

1. **Database Initialization Phase** (`initDatabase()`) - Sets up core subsystems including database connections, component registry, caching, and telemetry. [packages/server/src/index.ts:83-165]()
2. **Middleware Configuration Phase** (`config()`) - Configures Express middleware stack, authentication, routing, and static file serving. [packages/server/src/index.ts:167-357]()

The entry point is the `start()` function, which instantiates the `App` class and triggers both phases before binding to the configured port. [packages/server/src/index.ts:375-393]()

Sources: [packages/server/src/index.ts:63-393](), [packages/server/src/index.ts:83-165](), [packages/server/src/index.ts:167-357]()

---

## Server Entry Points

### Command-Line Startup

The startup process is typically triggered via the CLI. The server bin file [packages/server/bin/run]() serves as the entry point, utilizing `@oclif/core` to route commands.

| Step | Code Entity | Action |
| :--- | :--- | :--- |
| 1 | `flowise start` | CLI entry point defined in `oclif` configuration. [packages/server/package.json:18-21]() |
| 2 | `DataSource.init()` | Pre-initializes the database connection and configuration. [packages/server/src/DataSource.ts:15-102]() |
| 3 | `Server.start()` | Main exported function that handles the Express server lifecycle. [packages/server/src/index.ts:375-393]() |
| 4 | `new App()` | Instantiates the `App` class and the Express application. [packages/server/src/index.ts:79-81]() |
| 5 | `app.initDatabase()` | Orchestrates subsystem initialization. [packages/server/src/index.ts:83-165]() |
| 6 | `app.config()` | Mounts middleware and routes. [packages/server/src/index.ts:167-357]()

### Application Class Structure

The `App` class serves as the central registry for the server's runtime state.

| Property | Type | Purpose |
| :--- | :--- | :--- |
| `app` | `express.Application` | The underlying Express.js instance. [packages/server/src/index.ts:64]() |
| `nodesPool` | `NodesPool` | Component registry for Nodes and Credentials. [packages/server/src/index.ts:65]() |
| `abortControllerPool` | `AbortControllerPool` | Manages `AbortController` instances for cancelling requests. [packages/server/src/index.ts:66]() |
| `cachePool` | `CachePool` | In-memory cache for frequently accessed data. [packages/server/src/index.ts:67]() |
| `telemetry` | `Telemetry` | Handles telemetry data collection. [packages/server/src/index.ts:68]() |
| `rateLimiterManager` | `RateLimiterManager` | Enforces API rate limits per Chatflow. [packages/server/src/index.ts:69]() |
| `AppDataSource` | `DataSource` | TypeORM connection to the persistent store. [packages/server/src/index.ts:70]() |
| `sseStreamer` | `SSEStreamer` | Manages Server-Sent Events for real-time streaming. [packages/server/src/index.ts:71]() |
| `identityManager` | `IdentityManager` | Manages user identities and authentication. [packages/server/src/index.ts:72]() |
| `metricsProvider` | `IMetricsProvider` | Provides metrics (Prometheus/OpenTelemetry). [packages/server/src/index.ts:73]() |
| `queueManager` | `QueueManager` | Manages BullMQ queues for async processing. [packages/server/src/index.ts:74]() |
| `redisSubscriber` | `RedisEventSubscriber` | Subscribes to Redis events for real-time updates. [packages/server/src/index.ts:75]() |
| `usageCacheManager` | `UsageCacheManager` | Tracks storage and prediction quotas. [packages/server/src/index.ts:76]() |

Sources: [packages/server/src/index.ts:63-79]()

---

## Database Initialization Phase

The `initDatabase()` method executes a strict sequence of initialization steps. Each step must complete before the next begins.

Title: Initialization Sequence
```mermaid
sequenceDiagram
    participant Main as "start()"
    participant App as "AppInstance"
    participant DS as "DataSource"
    participant IM as "IdentityManager"
    participant NP as "NodesPool"
    participant RL as "RateLimiterManager"
    participant QM as "QueueManager"
    participant Redis as "RedisEventSubscriber"
    participant Telemetry as "Telemetry"
    participant SSE as "SSEStreamer"
    participant UsageCache as "UsageCacheManager"

    Main->>App: "initDatabase()"
    App->>DS: "initialize()"
    DS-->>App: "Connected"
    App->>DS: "runMigrations()"
    DS-->>App: "MigrationsComplete"
    
    App->>IM: "getInstance()"
    IM-->>App: "IdentityManagerInstance"
    
    App->>NP: "new NodesPool()"
    NP->>NP: "initialize()"
    NP-->>App: "ComponentsLoaded"
    
    App->>App: "new AbortControllerPool()"
    App->>App: "getEncryptionKey()"
    App->>App: "initAuthSecrets()"
    
    App->>RL: "getInstance()"
    RL->>DS: "ChatFlow.find()"
    RL->>RL: "initializeRateLimiters()"
    RL-->>App: "RateLimitersReady"
    
    App->>App: "new CachePool()"
    App->>UsageCache: "getInstance()"
    UsageCache-->>App: "UsageCacheManagerInstance"
    
    App->>Telemetry: "new Telemetry()"
    App->>SSE: "new SSEStreamer()"
    SSE->>SSE: "startHeartbeat()"

    alt "MODE === queue"
        App->>QM: "getInstance()"
        App->>QM: "setupAllQueues()"
        QM-->>App: "QueuesConfigured"
        App->>Redis: "new RedisEventSubscriber()"
        Redis->>Redis: "connect()"
        Redis->>Redis: "startPeriodicCleanup()"
        Redis-->>App: "RedisConnected"
    end
```

### Key Initialization Functions

#### 1. Database & Migrations
The server uses TypeORM to manage schema across SQLite, MySQL, MariaDB, and PostgreSQL. It runs migrations using `transaction: 'each'` to ensure schema consistency. [packages/server/src/index.ts:86-91](), [packages/server/src/DataSource.ts:21-101]()

#### 2. IdentityManager
The `IdentityManager` is initialized as a singleton to handle user identities. [packages/server/src/index.ts:94-95]()

#### 3. NodesPool Component Registry
`NodesPool` is initialized to discover and load all available nodes from the `flowise-components` package. [packages/server/src/index.ts:98-100]()

#### 4. Encryption Key Management
The `getEncryptionKey()` utility determines the AES-256 key used for sensitive data. It prioritizes `FLOWISE_SECRETKEY_OVERWRITE` from environment variables, then AWS Secrets Manager if `SECRETKEY_STORAGE_TYPE=aws` is set. [packages/server/src/utils/index.ts:75-93](), [packages/server/src/index.ts:107]()

#### 5. RateLimiterManager
Initializes rate limiters for all existing `ChatFlow` entities found in the database. [packages/server/src/index.ts:115-117]()

#### 6. Queue Mode Setup
If `process.env.MODE` is set to `queue`, the server initializes the `QueueManager` and `RedisEventSubscriber`. This allows the server to delegate heavy execution tasks to workers. [packages/server/src/index.ts:137-157]()

Sources: [packages/server/src/index.ts:83-165](), [packages/server/src/DataSource.ts:15-102](), [packages/server/src/utils/index.ts:75-93]()

---

## Middleware Configuration Phase

The `config()` method sets up the Express middleware stack. The order of these middlewares is critical for security and request processing.

Title: Middleware Execution Flow
```mermaid
graph TD
    Request["IncomingRequest"] --> JSON["express.json()"]
    JSON --> URL["express.urlencoded()"]
    URL --> TrustProxy["app.set('trust proxy')"]
    TrustProxy --> CORS["cors(getCorsOptions())"]
    CORS --> Cookies["cookie-parser()"]
    Cookies --> CSP["CSP Header"]
    CSP --> Logger["expressRequestLogger"]
    Logger --> Sanitize["sanitizeMiddleware"]
    Sanitize --> JWT["initializeJwtCookieMiddleware()"]
    JWT --> Metrics["MetricsProvider"]
    Metrics --> Routes["flowiseApiV1Router"]
    Routes --> ErrorHandler["errorHandlerMiddleware"]
```

### Security Middlewares

* **XSS Sanitization**: The `sanitizeMiddleware` prevents script injection attacks by sanitizing request bodies. [packages/server/src/index.ts:208](), [packages/server/src/utils/XSS.ts:44-50]()
* **CORS**: Configured via `getCorsOptions()`, which reads from `CORS_ORIGINS`. [packages/server/src/index.ts:184](), [packages/server/src/utils/XSS.ts:11-30]()
* **CSP**: Sets `frame-ancestors` based on `IFRAME_ORIGINS` to prevent clickjacking via `getIframeSecurityHeaders()`. [packages/server/src/index.ts:188-199]()
* **JWT Authentication**: `initializeJwtCookieMiddleware()` sets up the passport-based JWT strategy. [packages/server/src/index.ts:209]()

Sources: [packages/server/src/index.ts:167-357](), [packages/server/src/utils/XSS.ts:1-50]()

---

## Pools and Resource Management

The server maintains several "Pools" to manage state and resources during flow execution.

### NodesPool
The `NodesPool` class is responsible for the dynamic discovery of node definitions. It scans the filesystem for component classes. [packages/server/src/NodesPool.ts:18-25]()

### CachePool
Used to store transient data such as active chatflow configurations. [packages/server/src/index.ts:120-121]()

### AbortControllerPool
Maps `chatId` or `executionId` to `AbortController` instances. This allows the server to stop LLM generation immediately if a user cancels a request. [packages/server/src/index.ts:103-104]()

### RateLimiterManager
Uses `express-rate-limit` to limit the number of requests to specific chatflow endpoints. [packages/server/src/utils/rateLimit.ts:17-48]()

Sources: [packages/server/src/index.ts:63-67](), [packages/server/src/NodesPool.ts:18-25]()

---

## Data Flow: Initialization to Routing

This diagram maps system concepts to specific code entities involved in the server lifecycle.

Title: Code Entity Mapping
```mermaid
graph LR
    subgraph InitializationSpace
        InitDB["App.initDatabase()"]
        Config["App.config()"]
    end

    subgraph CoreLogicSpace
        NP["NodesPool"]
        RLM["RateLimiterManager"]
        SSE["SSEStreamer"]
        ACP["AbortControllerPool"]
        CP["CachePool"]
        UCM["UsageCacheManager"]
        IM["IdentityManager"]
        QM["QueueManager"]
        RES["RedisEventSubscriber"]
        SB["ScheduleBeat"]
    end

    subgraph DatabaseSpace
        DS["getDataSource()"]
        CF["ChatFlow"]
    end

    InitDB --> DS
    InitDB --> IM
    InitDB --> NP
    InitDB --> ACP
    InitDB --> RLM
    RLM --> CF
    InitDB --> CP
    InitDB --> UCM
    InitDB --> SSE
    InitDB --> QM
    InitDB --> RES
    InitDB --> SB
    Config --> Router["flowiseApiV1Router"]
```

Sources: [packages/server/src/index.ts:63-357](), [packages/server/src/DataSource.ts:104-109](), [packages/server/src/utils/index.ts:95-106]()

---

## Graceful Shutdown

The server handles shutdown signals to ensure clean exits.

1. **Stop App**: The `stopApp()` method is called when the server receives a shutdown signal. [packages/server/src/index.ts:359-370]()
2. **Telemetry Flush**: Flushes any pending analytics events via `telemetry.flush()`. [packages/server/src/index.ts:361]()
3. **Queue Disconnect**: If in queue mode, it stops the `redisSubscriber`. [packages/server/src/index.ts:363]()

Sources: [packages/server/src/index.ts:359-370]()

---

# Page: Component Plugin System

# Component Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [i18n/CONTRIBUTING-ZH.md](i18n/CONTRIBUTING-ZH.md)
- [i18n/README-JA.md](i18n/README-JA.md)
- [i18n/README-KR.md](i18n/README-KR.md)
- [i18n/README-TW.md](i18n/README-TW.md)
- [i18n/README-ZH.md](i18n/README-ZH.md)
- [packages/components/nodes/agentflow/Start/Start.ts](packages/components/nodes/agentflow/Start/Start.ts)
- [packages/server/README-ZH.md](packages/server/README-ZH.md)
- [packages/server/README.md](packages/server/README.md)
- [packages/server/src/NodesPool.ts](packages/server/src/NodesPool.ts)
- [packages/server/src/commands/start.ts](packages/server/src/commands/start.ts)
- [packages/server/src/controllers/nodes/index.ts](packages/server/src/controllers/nodes/index.ts)
- [packages/server/src/routes/node-load-methods/index.ts](packages/server/src/routes/node-load-methods/index.ts)
- [packages/server/src/services/credentials/index.ts](packages/server/src/services/credentials/index.ts)
- [packages/server/src/services/nodes/index.ts](packages/server/src/services/nodes/index.ts)
- [packages/server/src/services/nodes/nodes.test.ts](packages/server/src/services/nodes/nodes.test.ts)
- [packages/server/src/utils/executeCustomNodeFunction.ts](packages/server/src/utils/executeCustomNodeFunction.ts)
- [packages/ui/src/api/nodes.js](packages/ui/src/api/nodes.js)
- [packages/ui/src/ui-component/dialog/ShareWithWorkspaceDialog.jsx](packages/ui/src/ui-component/dialog/ShareWithWorkspaceDialog.jsx)
- [packages/ui/src/views/canvas/NodeInputHandler.jsx](packages/ui/src/views/canvas/NodeInputHandler.jsx)

</details>



## Purpose and Scope

The Component Plugin System is Flowise's dynamic plugin architecture that discovers, loads, and registers AI/ML integrations at server startup. This system enables Flowise to support 1000+ nodes spanning chat models, embeddings, vector stores, tools, and other AI components without hardcoding dependencies. The system scans the compiled `packages/components/dist/` directory, instantiates component classes, and registers them in the `NodesPool` for runtime use.

The system also handles environment-based filtering (e.g., `DISABLED_NODES`), community node visibility, icon resolution, and dynamic credential mapping.

**Sources:** [packages/server/src/NodesPool.ts:18-102](), [packages/server/src/index.ts:95-98]()

---

## Component Discovery and Loading

At server startup, Flowise performs a recursive directory scan to discover and load all available component plugins. The discovery process is orchestrated by the `NodesPool` class, which is initialized during the server's startup sequence.

### Discovery Flow

Title: NodesPool Initialization Flow
```mermaid
flowchart TD
    Start["Start<br/>packages/server/src/commands/start.ts"] --> InitPool["NodesPool.initialize()<br/>packages/server/src/NodesPool.ts"]
    InitPool --> InitNodes["initializeNodes()<br/>packages/server/src/NodesPool.ts"]
    InitPool --> InitCreds["initializeCredentials()<br/>packages/server/src/NodesPool.ts"]
    
    InitNodes --> ScanNodes["Scan packages/components/dist/nodes/**/*.js"]
    ScanNodes --> LoadNode["require() each .js file"]
    LoadNode --> CheckClass{"Has nodeClass<br/>property?"}
    
    CheckClass -->|Yes| Instantiate["new nodeModule.nodeClass()"]
    CheckClass -->|No| Skip1["Skip file"]
    
    Instantiate --> SetPath["Set filePath property"]
    SetPath --> IconCheck{"Icon file path<br/>exists?"}
    
    IconCheck -->|Yes| ResolveIcon["Resolve absolute icon path"]
    IconCheck -->|No| CheckCategory
    
    ResolveIcon --> StoreCredIcon["Store icon for credential<br/>in credentialIconPath map"]
    StoreCredIcon --> CheckCategory{"Category in<br/>['Analytic', 'SpeechToText']?"}
    
    CheckCategory -->|No| CheckCommunity{"SHOW_COMMUNITY_NODES=false<br/>AND author exists?"}
    CheckCategory -->|Yes| Skip2["Skip node"]
    
    CheckCommunity -->|No| CheckDisabled{"Node name in<br/>DISABLED_NODES?"}
    CheckCommunity -->|Yes| Skip3["Skip node"]
    
    CheckDisabled -->|No| Register["componentNodes[name] = instance"]
    CheckDisabled -->|Yes| Skip4["Skip node"]
    
    InitCreds --> ScanCreds["Scan packages/components/dist/credentials/**/*.credential.js"]
    ScanCreds --> LoadCred["require() each .credential.js file"]
    LoadCred --> CheckCredClass{"Has credClass<br/>property?"}
    
    CheckCredClass -->|Yes| InstantiateCred["new credentialModule.credClass()"]
    CheckCredClass -->|No| Skip5["Skip file"]
    
    InstantiateCred --> AssignIcon["Assign icon from credentialIconPath"]
    AssignIcon --> RegisterCred["componentCredentials[name] = instance"]
```
**Sources:** [packages/server/src/NodesPool.ts:18-102](), [packages/server/src/commands/start.ts:6-11]()

### File System Structure

The component plugin system expects a specific directory layout within the compiled `flowise-components` package. During development, nodes are created in `packages/components/nodes/`, which are built into the `dist/` folder.

| Directory | Content | File Pattern | Purpose |
|-----------|---------|--------------|---------|
| `dist/nodes/` | Node implementations | `*.js` | Component logic (chat models, tools, etc.) |
| `dist/credentials/` | Credential definitions | `*.credential.js` | Authentication schemas |
| `dist/src/` | Shared utilities | `*.js` | Helper functions, interfaces, utilities |

**Sources:** [packages/server/src/NodesPool.ts:27-30](), [packages/server/src/NodesPool.ts:87-89](), [README.md:86-91]()

---

## NodesPool Registry

The `NodesPool` class maintains two primary registries that store all discovered components and credentials in memory. This pool is a singleton accessible via the Express app.

### Class Structure and Interfaces

Title: NodesPool Class and Interfaces
```mermaid
classDiagram
    class NodesPool {
        +IComponentNodes componentNodes
        +IComponentCredentials componentCredentials
        -ICommonObject credentialIconPath
        +initialize() Promise~void~
        -initializeNodes() Promise~void~
        -initializeCredentials() Promise~void~
        -getFiles(dir: string) Promise~string[]~
    }
    
    class IComponentNodes {
        <<map>>
        +[nodeName: string]: INode
    }
    
    class INode {
        +string label
        +string name
        +string type
        +string icon
        +string category
        +string description
        +string[] baseClasses
        +INodeParams[] inputs
        +init(nodeData, input, options) any
        +run(nodeData, input, options) any
    }
    
    class INodeCredential {
        +string label
        +string name
        +string description
        +INodeParams[] inputs
    }
    
    NodesPool *-- IComponentNodes
    IComponentNodes o-- INode
    NodesPool o-- INodeCredential
```
**Sources:** [packages/server/src/NodesPool.ts:10-119](), [packages/components/src/Interface.ts:142-180]()

### Initialization Sequence

Title: NodesPool Initialization Sequence
```mermaid
sequenceDiagram
    participant App as Server Startup
    participant Pool as NodesPool
    participant FS as File System
    participant Node as Node Module
    
    App->>Pool: initialize()
    
    Pool->>Pool: initializeNodes()
    Pool->>FS: getFiles(dist/nodes)
    FS-->>Pool: [file1.js, file2.js, ...]
    
    loop For each .js file
        Pool->>Node: require(file)
        Node-->>Pool: { nodeClass: class }
        Pool->>Node: new nodeClass()
        Node-->>Pool: nodeInstance
        
        Pool->>Pool: Set filePath and resolve icon
        Pool->>Pool: Filter by DISABLED_NODES/COMMUNITY
        
        alt Pass all filters
            Pool->>Pool: componentNodes[name] = instance
        end
    end
    
    Pool->>Pool: initializeCredentials()
    Pool->>FS: getFiles(dist/credentials)
    FS-->>Pool: [cred1.credential.js, ...]
    
    loop For each .credential.js file
        Pool->>Node: require(file)
        Node-->>Pool: { credClass: class }
        Pool->>Node: new credClass()
        Pool->>Pool: componentCredentials[name] = instance
    end
```
**Sources:** [packages/server/src/NodesPool.ts:18-102](), [packages/server/src/commands/start.ts:6-11]()

---

## Component Filtering and Security

Flowise provides granular control over which components are loaded into the runtime through environment variables and internal category checks.

### Filtering Logic

The system applies three layers of filtering before a node is registered in the pool:

1.  **Category Exclusion**: Nodes in the `Analytic` or `SpeechToText` categories are currently skipped during standard initialization [packages/server/src/NodesPool.ts:61-64]().
2.  **Community Filter**: If `SHOW_COMMUNITY_NODES` is set to `false`, any node containing an `author` property is excluded [packages/server/src/NodesPool.ts:66-68]().
3.  **Disabled Nodes**: Any node name listed in the `DISABLED_NODES` environment variable (comma-separated) is skipped [packages/server/src/NodesPool.ts:70-72]().

**Sources:** [packages/server/src/NodesPool.ts:61-72](), [i18n/CONTRIBUTING-ZH.md:148-149]()

---

## Credential Mapping and Icon Resolution

The plugin system maps icons from nodes to their associated credentials to ensure a consistent UI experience.

### Icon Resolution Process

The `NodesPool` resolves icon paths relative to the component's location in the file system:

```typescript
const filePath = file.replace(/\\/g, '/').split('/')
filePath.pop()
const nodeIconAbsolutePath = `${filePath.join('/')}/${newNodeInstance.icon}`
newNodeInstance.icon = nodeIconAbsolutePath
```
**Sources:** [packages/server/src/NodesPool.ts:42-51]()

### Credential Data Retrieval

When the UI or execution engine requires credential metadata, the `nodesService` and `credentialsService` interact with the `NodesPool`.

Title: Credential Data Flow
```mermaid
flowchart LR
    UI["UI Canvas"] -->|GET /api/v1/node-load-method/:nodeName| Server["Express Server"]
    Server -->|Invoke| Service["nodesService.getSingleNodeAsyncOptions"]
    Service -->|Access| Pool["NodesPool.componentNodes"]
    Pool -->|Load| Cred["credentialsService.getCredentialById"]
    Cred -->|Decrypt| Crypto["decryptCredentialData"]
    Crypto -->|Schema| PoolCred["NodesPool.componentCredentials"]
```
**Sources:** [packages/server/src/services/nodes/index.ts:95-134](), [packages/server/src/services/credentials/index.ts:127-146]()

---

## Dynamic Node Methods

Beyond static properties, components can define dynamic methods that the plugin system invokes during runtime:

*   **`loadMethods`**: Used to fetch options asynchronously (e.g., listing models from an API). These are called via `getSingleNodeAsyncOptions` [packages/server/src/services/nodes/index.ts:108-116]().
*   **`vectorStoreMethods`**: Specific to vector store nodes for `upsert`, `search`, and `delete` operations [packages/components/src/Interface.ts:157-161]().
*   **`init` and `run`**: Core execution methods for initializing and executing node logic [packages/components/src/Interface.ts:162-163]().

**Sources:** [packages/components/src/Interface.ts:154-164](), [packages/server/src/services/nodes/index.ts:108-116]()

---

# Page: Package Dependencies & Infrastructure

# Package Dependencies & Infrastructure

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

This document details the extensive dependency tree and infrastructure configuration of Flowise. It covers the LangChain ecosystem integration, AI provider SDKs, vector store clients, observability tools, and the specific `pnpm` override strategy used to maintain version consistency across the monorepo. Flowise relies on a complex web of peer dependencies to provide a unified interface for disparate AI services.

Sources: [package.json:1-147](), [packages/components/package.json:1-62]()

---

## Monorepo Dependency Strategy

Flowise uses `pnpm` workspaces to manage dependencies across `packages/server`, `packages/ui`, `packages/components`, `packages/agentflow`, and `packages/observe` [package.json:6-12](). To prevent version drift in critical AI libraries, the project employs a strict override and resolution strategy in the root `package.json`.

### Version Consistency & Overrides

The root `package.json` enforces specific versions for high-risk dependencies to ensure compatibility between the server runtime and the dynamically loaded components. This is crucial for maintaining stability across the LangChain ecosystem.

```json
"pnpm": {
    "overrides": {
        "axios": "1.15.0",
        "uuid": "^10.0.0",
        "ws": "8.18.3",
        "xlsx": "0.18.5",
        "semver": "7.7.1",
        "@modelcontextprotocol/sdk": ">=1.25.2"
    }
},
"resolutions": {
    "@langchain/core": "1.1.20",
    "openai": "6.19.0",
    "@anthropic-ai/sdk": "^0.73.0",
    "@google/generative-ai": "^0.24.0"
}
```

**Key Infrastructure Rules:**
- **Built Dependencies:** Only specific native modules like `faiss-node` and `sqlite3` are allowed to run build scripts during installation to ensure security and predictable builds [package.json:69-72]().
- **Engine Restrictions:** The project targets Node.js `^24` and pnpm `^10.26.0` [package.json:105-108]().
- **Monorepo Management:** Flowise uses `turbo` for high-performance build orchestration across the workspace packages [package.json:14-17]().

Sources: [package.json:6-118](), [pnpm-lock.yaml:7-42]()

---

## AI & LangChain Ecosystem

The core of Flowise's functionality is built upon the LangChain ecosystem, supplemented by direct provider SDKs for specialized features like multi-modal support and proprietary tool calling.

### LangChain Modular Dependencies

Flowise utilizes the modular `@langchain/*` packages in `packages/components` to minimize bundle size while supporting a vast array of integrations.

| Package | Version | Role |
|---------|---------|------|
| `@langchain/core` | 1.1.20 | Base classes for Runnables, Tools, and Models [packages/components/package.json:98]() |
| `@langchain/langgraph` | ^0.0.22 | Stateful graph orchestration for Agentflows [packages/components/package.json:104]() |
| `@langchain/openai` | 1.2.5 | Wrapper for GPT-4o, GPT-4, and Embeddings [packages/components/package.json:108]() |
| `@langchain/anthropic` | 1.3.20 | Integration for Claude 3.5 Sonnet/Opus [packages/components/package.json:91]() |
| `@langchain/google-genai`| 2.1.15 | Gemini Pro and Flash integration [packages/components/package.json:101]() |
| `@langchain/community` | 1.1.12 | Third-party integrations (Cassandra, Brave, etc.) [packages/components/package.json:97]() |

### Provider SDKs

Direct SDKs are used alongside LangChain for lower-level API control and non-LLM services (e.g., TTS, Image Gen, and Model Context Protocol).

- **OpenAI:** `openai: 6.19.0` [packages/server/package.json:161]()
- **Anthropic:** `@anthropic-ai/sdk: ^0.73.0` [packages/components/package.json:63]()
- **Google Generative AI:** `@google/generative-ai: ^0.24.0` [packages/components/package.json:87]()
- **MCP SDK:** `@modelcontextprotocol/sdk: 1.29.0` [packages/components/package.json:119]()

Sources: [packages/components/package.json:62-119](), [packages/server/package.json:161]()

---

## Infrastructure Components

### Database & Persistence
Flowise uses `TypeORM` as its abstraction layer to support multiple SQL backends, initialized via the `DataSource` utility.

- **ORM:** `typeorm: ^0.3.28` [packages/server/package.json:180]()
- **Initialization:** The `App` class initializes the `AppDataSource` during the `initDatabase` lifecycle [packages/server/src/index.ts:64-88]().
- **Drivers:** 
    - `pg: ^8.11.1` (PostgreSQL) [packages/server/package.json:170]()
    - `sqlite3: ^5.1.6` (SQLite) [packages/server/package.json:177]()
    - `mysql2: ^3.11.3` (MySQL/MariaDB) [packages/server/package.json:157]()

### Distributed Execution (Queue Mode)
For horizontal scaling, Flowise integrates Redis-backed queues managed via environment variables and coordinated through the `QueueManager` class [packages/server/src/index.ts:139-152]().
- **Queue Engine:** `bullmq: 5.45.2` [packages/server/package.json:123]()
- **Redis Client:** `ioredis: ^5.3.2` [packages/components/package.json:170]()
- **Dashboard:** `@bull-board/express: ^6.11.0` [packages/server/package.json:96]()

Title: Server Initialization and Infrastructure Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Server Runtime Startup"]
        B["Component Pooling"]
        C["Queue Management"]
    end

    subgraph "CodeEntitySpace"
        D["App class in packages/server/src/index.ts"]
        E["NodesPool class in packages/server/src/NodesPool.ts"]
        F["QueueManager class in packages/server/src/queue/QueueManager.ts"]
        G["DataSource instance in packages/server/src/DataSource.ts"]
    end

    A --> D
    D --> G
    D --> E
    D --> F
```

Sources: [packages/server/package.json:96,123,157-180](), [packages/server/src/index.ts:64-158](), [packages/components/package.json:170]()

---

## Observability & Monitoring

Flowise implements the OpenTelemetry (OTel) standard for tracing and metrics, allowing integration with external collectors.

### OpenTelemetry Stack
The server initializes OTel auto-instrumentation to capture HTTP and database spans via classes like `OpenTelemetry` and `Prometheus` [packages/server/src/index.ts:22-23]().

Title: OpenTelemetry Data Flow
```mermaid
graph TD
    subgraph "InstrumentationLayer"
        A["@opentelemetry/sdk-node"]
        B["@opentelemetry/auto-instrumentations-node"]
    end
    
    subgraph "ExporterLayer"
        C["@opentelemetry/exporter-trace-otlp-http"]
        D["@opentelemetry/exporter-metrics-otlp-grpc"]
    end
    
    subgraph "ExternalSinks"
        E["Prometheus/Grafana"]
        F["OTLP Collector"]
    end

    B --> A
    A --> C
    A --> D
    C --> F
    D --> E
```

**Package Versions:**
- `api`: 1.9.0 [packages/server/package.json:101]()
- `sdk-node`: ^0.54.0 [packages/server/package.json:112]()
- `exporter-trace-otlp-http`: 0.54.0 [packages/server/package.json:108]()

Sources: [packages/server/package.json:101-114](), [packages/components/package.json:125-138](), [packages/server/src/index.ts:22-23]()

---

## UI Infrastructure

The Flowise UI is a React application utilizing `ReactFlow` for the canvas and `TipTap` for rich text input with variable injection. Modular packages like `@flowiseai/agentflow` [packages/agentflow/package.json:2-3]() and `@flowiseai/observe` [packages/observe/package.json:2-4]() provide embeddable workflow building and observability components.

### Canvas & Editor Dependencies

Title: UI Entity Association
```mermaid
graph LR
    subgraph "Canvas_Entity_Space"
        RF["reactflow_v11.5.6"]
        CN["CanvasNode component"]
    end
    
    subgraph "Input_Entity_Space"
        TT["@tiptap/core"]
        CM["CustomMention extension"]
        RI["RichInput component"]
    end

    subgraph "State_Entity_Space"
        RTK["@reduxjs/toolkit"]
        S["store configuration"]
    end

    RF --> CN
    CN --> RTK
    RTK --> S
    RI --> TT
    TT --> CM
```

**Key UI Components:**
- **ReactFlow:** Handles the DAG/Graph rendering and node connections [packages/ui/package.json:99]().
- **TipTap:** Powering rich text editors with markdown support [packages/ui/package.json:59-66]().
- **State Management:** `@reduxjs/toolkit` manages the global application state [packages/ui/package.json:57]().
- **Sanitization:** `dompurify` ensures safe rendering of user-generated content [packages/ui/package.json:72]().

Sources: [packages/ui/package.json:57-99](), [packages/agentflow/package.json:100-124](), [packages/observe/package.json:97-107]()

---

## Security & Sandboxing

For executing custom JavaScript and tools, Flowise utilizes a hardened sandbox and strict environment configuration.

Title: Sandbox Security Whitelisting
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Custom Function Execution"]
        B["Built-in Module Restriction"]
    end

    subgraph "CodeEntitySpace"
        C["NodeVM sandbox engine in packages/components/src/utils.ts"]
        D["availableDependencies array in packages/components/src/utils.ts"]
        E["defaultAllowBuiltInDep list in packages/components/src/utils.ts"]
    end

    A --> C
    C --> D
    C --> E
```

- **Sandbox Engine:** `vm2` is used for isolating custom function execution [packages/components/src/utils.ts:19]().
- **Allowed Dependencies:** The `availableDependencies` array explicitly whitelists modules that can be imported within the sandbox [packages/components/src/utils.ts:58-117](). Similarly, `defaultAllowBuiltInDep` lists allowed Node.js built-in modules [packages/components/src/utils.ts:121](). 
- **Encryption:** Credentials are encrypted using AES-256 via `crypto-js` [packages/server/src/utils/index.ts:44](). The server also supports AWS Secrets Manager for storing the encryption key [packages/server/src/utils/index.ts:75-93]().
- **HTML Sanitization:** `sanitize-html` is used on the server side to clean inputs [packages/server/package.json:176]().

Sources: [packages/components/package.json:183](), [packages/server/package.json:176](), [packages/components/src/utils.ts:19,58-121](), [packages/server/src/utils/index.ts:44,75-93]()

---

# Page: UI Architecture

# UI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/src/controllers/executions/index.ts](packages/server/src/controllers/executions/index.ts)
- [packages/server/src/services/executions/index.ts](packages/server/src/services/executions/index.ts)
- [packages/ui/.env.example](packages/ui/.env.example)
- [packages/ui/src/store/constant.js](packages/ui/src/store/constant.js)
- [packages/ui/src/ui-component/button/FlowListMenu.jsx](packages/ui/src/ui-component/button/FlowListMenu.jsx)
- [packages/ui/src/ui-component/cards/ItemCard.jsx](packages/ui/src/ui-component/cards/ItemCard.jsx)
- [packages/ui/src/ui-component/dialog/AllowedDomainsDialog.jsx](packages/ui/src/ui-component/dialog/AllowedDomainsDialog.jsx)
- [packages/ui/src/ui-component/dialog/ChatFeedbackDialog.jsx](packages/ui/src/ui-component/dialog/ChatFeedbackDialog.jsx)
- [packages/ui/src/ui-component/dialog/SpeechToTextDialog.jsx](packages/ui/src/ui-component/dialog/SpeechToTextDialog.jsx)
- [packages/ui/src/ui-component/dialog/StarterPromptsDialog.jsx](packages/ui/src/ui-component/dialog/StarterPromptsDialog.jsx)
- [packages/ui/src/ui-component/extended/ScheduleStatusBadge.jsx](packages/ui/src/ui-component/extended/ScheduleStatusBadge.jsx)
- [packages/ui/src/ui-component/table/FlowListTable.jsx](packages/ui/src/ui-component/table/FlowListTable.jsx)
- [packages/ui/src/ui-component/tooltip/MoreItemsTooltip.jsx](packages/ui/src/ui-component/tooltip/MoreItemsTooltip.jsx)
- [packages/ui/src/views/agentexecutions/index.jsx](packages/ui/src/views/agentexecutions/index.jsx)
- [packages/ui/src/views/agentflows/index.jsx](packages/ui/src/views/agentflows/index.jsx)
- [packages/ui/src/views/agentflowsv2/Canvas.jsx](packages/ui/src/views/agentflowsv2/Canvas.jsx)
- [packages/ui/src/views/agentflowsv2/MarketplaceCanvas.jsx](packages/ui/src/views/agentflowsv2/MarketplaceCanvas.jsx)
- [packages/ui/src/views/agentflowsv2/index.css](packages/ui/src/views/agentflowsv2/index.css)
- [packages/ui/src/views/canvas/ButtonEdge.jsx](packages/ui/src/views/canvas/ButtonEdge.jsx)
- [packages/ui/src/views/canvas/index.css](packages/ui/src/views/canvas/index.css)
- [packages/ui/src/views/canvas/index.jsx](packages/ui/src/views/canvas/index.jsx)
- [packages/ui/src/views/chatflows/index.jsx](packages/ui/src/views/chatflows/index.jsx)
- [packages/ui/src/views/chatmessage/ChatMessage.jsx](packages/ui/src/views/chatmessage/ChatMessage.jsx)
- [packages/ui/src/views/marketplaces/MarketplaceCanvas.jsx](packages/ui/src/views/marketplaces/MarketplaceCanvas.jsx)
- [packages/ui/src/views/marketplaces/index.jsx](packages/ui/src/views/marketplaces/index.jsx)
- [packages/ui/vite.config.js](packages/ui/vite.config.js)

</details>



## Purpose and Scope

This document describes the React-based frontend architecture of Flowise. The frontend is split into two primary packages: the legacy `packages/ui` (Chatflows and standard Canvas) and the modern, modular `@flowiseai/agentflow` (Agentflows v2). It covers the ReactFlow canvas integration, node rendering strategies, state management via Redux and React Context, and the relationship between these packages.

Sources: [packages/ui/vite.config.js:1-51]()

## Package Architecture & Relationship

Flowise utilizes a multi-package UI strategy. While `packages/ui` serves as the main application shell and dashboard, the newer `packages/agentflow` is designed as an embeddable, domain-driven React component.

| Package | Purpose | Architecture Style | Key Technologies |
|---------|---------|--------------------|------------------|
| `packages/ui` | Main Dashboard & Chatflows | Monolithic React/Redux | React, Redux, Vite, MUI |
| `packages/agentflow` | Agentflow v2 Canvas | Modular Domain-Driven | React, ReactFlow, TipTap, CodeMirror |

The `agentflow` package is consumed by the main UI but maintains its own internal structure and build pipeline configured via Vite [packages/ui/vite.config.js:1-51]().

Sources: [packages/ui/vite.config.js:1-51]()

## Main Application Views & Routing

### Canvas Editor (Legacy vs. Agentflow v2)

Flowise provides two distinct canvas implementations. The legacy `Canvas` handles standard Chatflows (DAGs), while the `Agentflow` component handles stateful agentic graphs. Users can toggle between these versions in the Agentflows dashboard [packages/ui/src/views/agentflows/index.jsx:49-51]().

**System Navigation and Canvas Routing**
The UI uses `react-router-dom` to route between different flow types:
- Chatflows: `/canvas/:id` [packages/ui/src/views/chatflows/index.jsx:89-91]()
- Agentflows (Legacy): `/agentcanvas/:id` [packages/ui/src/views/agentflows/index.jsx:109-111]()
- Agentflows (v2): `/v2/agentcanvas/:id` [packages/ui/src/views/agentflows/index.jsx:107-108]()

Title: UI Navigation to View Components
```mermaid
graph TB
    subgraph "Navigation Routing"
        User["User"] -->|"/canvas/:id"| ChatflowsView["ChatflowsView [packages/ui/src/views/chatflows/index.jsx]"]
        User -->|"/agentcanvas/:id"| AgentflowsLegacy["AgentflowsLegacy [packages/ui/src/views/agentflows/index.jsx]"]
        User -->|"/v2/agentcanvas/:id"| AgentflowsV2["AgentflowsV2 [packages/ui/src/views/agentflowsv2/index.jsx]"]
    end
    
    subgraph "Canvas Controller"
        ChatflowsView -->|Load| CanvasInstance["Canvas [packages/ui/src/views/canvas/index.jsx]"]
        AgentflowsLegacy -->|Load| CanvasInstance
        AgentflowsV2 -->|Load| AgentflowMain["Agentflow [packages/agentflow]"]
    end
```
Sources: [packages/ui/src/views/agentflows/index.jsx:36-112](), [packages/ui/src/views/chatflows/index.jsx:35-91](), [packages/ui/src/views/canvas/index.jsx:63-76]()

## Node Rendering & Input Handling

### Component Rendering
Nodes are rendered differently based on the flow type:
- **CanvasNode**: Standard chatflow nodes with full input/output sections [packages/ui/src/views/canvas/index.jsx:58-58]().
- **StickyNote**: Utility node for documentation on the canvas [packages/ui/src/views/canvas/index.jsx:58-58]().
- **AgentFlowNode**: Compact, color-coded nodes for Agentflows. It uses `AGENTFLOW_ICONS` to map node names to specific icons [packages/ui/src/store/constant.js:40-116](), [packages/ui/src/views/agentflows/index.jsx:157-160]().

### NodeInputHandler
The `NodeInputHandler` is a central component that dynamically renders UI controls based on parameter schemas [packages/ui/src/views/chatmessage/ChatMessage.jsx:51-51]().

Sources: [packages/ui/src/views/canvas/index.jsx:58-58](), [packages/ui/src/store/constant.js:40-116](), [packages/ui/src/views/chatmessage/ChatMessage.jsx:51-51]()

## ReactFlow Integration & Data Flow

Both canvases utilize `reactflow` for graph management [packages/ui/src/views/canvas/index.jsx:2-2](). 

### Legacy Canvas State (Redux)
In `packages/ui`, the canvas state (including `nodes`, `edges`, and `chatflow` metadata) is managed via Redux. Actions like `SET_CHATFLOW` and `SET_DIRTY` update the global state [packages/ui/src/views/canvas/index.jsx:8-13](). 

The `Canvas` component uses `useNodesState` and `useEdgesState` from `reactflow` to manage the visual representation of the graph [packages/ui/src/views/canvas/index.jsx:94-95](). When a connection is made, the `onConnect` function updates the nodes' inputs to reflect the new connection, specifically handling tool ordering and variable injection using the `{{nodeId.data.instance}}` syntax [packages/ui/src/views/canvas/index.jsx:119-164]().

### Initialization Logic
Raw node definitions are transformed into the format required by the UI, separating parameters into input anchors and input parameters [packages/ui/src/utils/genericHelper.js:45-51]().

Sources: [packages/ui/src/views/canvas/index.jsx:2-164](), [packages/ui/src/utils/genericHelper.js:45-51]()

## List and Table Views

Flowise provides high-level management tables for both Chatflows and Agentflows.

Title: Flow Data Management Architecture
```mermaid
sequenceDiagram
    participant User as "User"
    participant AgentflowsView as "Agentflows [packages/ui/src/views/agentflows/index.jsx]"
    participant ChatflowsApi as "ChatflowsApi [packages/ui/src/api/chatflows.js]"
    participant FlowListTable as "FlowListTable [packages/ui/src/ui-component/table/FlowListTable.jsx]"

    User->>AgentflowsView: "Opens Agentflows Page"
    AgentflowsView->>ChatflowsApi: "getAllAgentflows(type, params)"
    ChatflowsApi-->>AgentflowsView: "Returns JSON Flow Data"
    AgentflowsView->>FlowListTable: "Render(data, icons, images)"
    FlowListTable->>User: "Display Sortable Table with MUI"
```
Sources: [packages/ui/src/views/agentflows/index.jsx:36-122](), [packages/ui/src/ui-component/table/FlowListTable.jsx:54-109](), [packages/ui/src/ui-component/button/FlowListMenu.jsx:77-178]()

## Chat Interface & Streaming

The `ChatMessage` component handles the real-time interaction between the user and the flow [packages/ui/src/views/chatmessage/ChatMessage.jsx:188-199]().

Title: Chat Prediction and Stream Architecture
```mermaid
graph TB
    subgraph "Chat Component UI"
        ChatMessageComponent["ChatMessage [packages/ui/src/views/chatmessage/ChatMessage.jsx]"] -->|Triggers| PredictionAPI["predictionApi [packages/ui/src/api/prediction.js]"]
        PredictionAPI -->|Streams Events| FetchEventSource["fetchEventSource [packages/ui/src/views/chatmessage/ChatMessage.jsx]"]
    end

    subgraph "Rendering and Audio"
        FetchEventSource -->|Updates Stream| MarkdownRenderer["MemoizedReactMarkdown [packages/ui/src/ui-component/markdown/MemoizedReactMarkdown.jsx]"]
        UserAudio["MediaRecorder API"] -->|Audio Blob| RecordingHelper["startAudioRecording [packages/ui/src/views/chatmessage/audio-recording.js]"]
        RecordingHelper -->|Uploads| AttachmentAPI["attachmentsApi [packages/ui/src/api/attachments.js]"]
    end
```

- **SSE Streaming**: Uses `@microsoft/fetch-event-source` to handle Server-Sent Events for real-time response generation [packages/ui/src/views/chatmessage/ChatMessage.jsx:7-7]().
- **Audio Recording**: Supports voice input using the MediaRecorder API, with specific handling for various MIME types (`audio/webm`, `audio/mp4`, etc.) to ensure server-side compatibility [packages/ui/src/views/chatmessage/ChatMessage.jsx:102-120]().
- **Markdown Rendering**: Uses `MemoizedReactMarkdown` for efficient rendering of LLM outputs [packages/ui/src/views/chatmessage/ChatMessage.jsx:52-52]().

Sources: [packages/ui/src/views/chatmessage/ChatMessage.jsx:1-120]()

---

# Page: Security & Access Control

# Security & Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/chains/ApiChain/postCore.ts](packages/components/nodes/chains/ApiChain/postCore.ts)
- [packages/components/nodes/tools/WebScraperTool/WebScraperTool.ts](packages/components/nodes/tools/WebScraperTool/WebScraperTool.ts)
- [packages/components/nodes/tools/WebScraperTool/webScraperTool.svg](packages/components/nodes/tools/WebScraperTool/webScraperTool.svg)
- [packages/components/src/httpSecurity.test.ts](packages/components/src/httpSecurity.test.ts)
- [packages/components/src/httpSecurity.ts](packages/components/src/httpSecurity.ts)
- [packages/server/src/enterprise/controllers/audit/index.ts](packages/server/src/enterprise/controllers/audit/index.ts)
- [packages/server/src/enterprise/rbac/Permissions.ts](packages/server/src/enterprise/rbac/Permissions.ts)
- [packages/server/src/enterprise/routes/audit/index.ts](packages/server/src/enterprise/routes/audit/index.ts)
- [packages/server/src/enterprise/services/audit/index.ts](packages/server/src/enterprise/services/audit/index.ts)
- [packages/server/src/routes/attachments/index.ts](packages/server/src/routes/attachments/index.ts)
- [packages/server/src/routes/executions/index.ts](packages/server/src/routes/executions/index.ts)
- [packages/server/src/routes/openai-assistants-vector-store/index.ts](packages/server/src/routes/openai-assistants-vector-store/index.ts)
- [packages/server/src/routes/openai-assistants/index.ts](packages/server/src/routes/openai-assistants/index.ts)
- [packages/server/src/routes/predictions/index.ts](packages/server/src/routes/predictions/index.ts)
- [packages/server/src/routes/vectors/index.ts](packages/server/src/routes/vectors/index.ts)
- [packages/server/src/utils/XSS.test.ts](packages/server/src/utils/XSS.test.ts)
- [packages/server/src/utils/XSS.ts](packages/server/src/utils/XSS.ts)
- [packages/server/src/utils/domainValidation.ts](packages/server/src/utils/domainValidation.ts)
- [packages/ui/src/api/audit.js](packages/ui/src/api/audit.js)
- [packages/ui/src/views/agentexecutions/ExecutionDetails.jsx](packages/ui/src/views/agentexecutions/ExecutionDetails.jsx)
- [packages/ui/src/views/agentexecutions/ShareExecutionDialog.jsx](packages/ui/src/views/agentexecutions/ShareExecutionDialog.jsx)
- [packages/ui/src/views/auth/loginActivity.jsx](packages/ui/src/views/auth/loginActivity.jsx)

</details>



This page describes the security mechanisms and access control systems in Flowise. It covers authentication (JWT, API keys, SSO), authorization (roles, multi-tenancy), XSS sanitization, domain validation, SSRF network protection, file validation, and path traversal safety.

---

## Authentication Systems

Flowise supports three authentication mechanisms that can be used together:

1. **JWT Token Authentication** - Session-based authentication for web UI users.
2. **API Key Authentication** - Token-based authentication for API consumers.
3. **Single Sign-On (SSO)** - Enterprise integration with identity providers (Auth0, Google, GitHub, Azure).

### JWT Token Authentication

JWT authentication is initialized during server startup and uses Passport middleware for cookie-based session management. It supports both database-backed and Redis-backed session stores (for `MODE=queue`) [packages/server/src/enterprise/middleware/passport/index.ts:65-78]().

**JWT Token & Session Flow**

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant Express as "Express Server"
    participant Passport as "passport.initialize()"
    participant AccountSvc as "AccountService"
    participant SessionStore as "SessionPersistance.ts"
    participant DB as "User Entity"
    
    Client->>Express: POST /api/v1/auth/login
    Express->>Passport: passport.authenticate('login')
    Passport->>AccountSvc: login(email, password)
    AccountSvc->>DB: "readUserByEmail()"
    DB-->>AccountSvc: "User + Hashed Credential"
    AccountSvc->>AccountSvc: "compareHash(password, hash)"
    AccountSvc-->>Passport: "LoggedInUser Object"
    Passport->>SessionStore: "initializeDBClientAndStore()"
    SessionStore->>Client: "Set-Cookie (connect.sid)"
    Client-->>Express: 200 OK + User Data
```
Sources: [packages/server/src/enterprise/middleware/passport/index.ts:52-96](), [packages/server/src/enterprise/utils/authSecrets.ts:24-29]()

**Key Configuration Variables**

| Variable | Purpose | File Reference |
|----------|---------|----------------|
| `JWT_AUTH_TOKEN_SECRET` | Secret for signing auth tokens | [packages/server/src/enterprise/utils/authSecrets.ts:26-26]() |
| `EXPRESS_SESSION_SECRET` | Secret for session cookie encryption | [packages/server/src/enterprise/utils/authSecrets.ts:24-24]() |
| `SECURE_COOKIES` | Force HTTPS-only cookies in production | [packages/server/src/enterprise/middleware/passport/index.ts:41-50]() |
| `EXPIRE_AUTH_TOKENS_ON_RESTART` | Invalidate all sessions on server restart | [packages/server/src/enterprise/middleware/passport/index.ts:36-36]() |

Sources: [packages/server/src/enterprise/middleware/passport/index.ts:36-78]()

### API Key Authentication

API keys provide programmatic access to chatflows. Requests to `/api/v1/*` are intercepted by validation middleware. Certain endpoints are excluded via a whitelist:
- **Whitelist**: Endpoints like `/api/v1/ping`, `/api/v1/version`, and `/api/v1/node-icon/` bypass authentication.
- **Blacklist**: Sensitive endpoints like `/api/v1/files` or `/api/v1/account/delete` specifically block API key usage to prevent administrative actions via keys.

Sources: [packages/server/src/utils/XSS.ts:44-57]()

### Single Sign-On (SSO)

Enterprise SSO is implemented via dedicated strategies handling OAuth2 flows and mapping external identities to internal `User` entities.

| Provider | Implementation | Callback URI |
|----------|----------------|--------------|
| Google | `GoogleSSO` | `/api/v1/google/callback` |
| GitHub | `GithubSSO` | `/api/v1/github/callback` |
| Auth0 | `Auth0SSO` | `/api/v1/auth0/callback` |
| Azure | `AzureSSO` | `/api/v1/azure/callback` |

Sources: [packages/server/src/utils/XSS.ts:48-51]()

---

## Authorization & Multi-Tenancy

Flowise implements a hierarchical multi-tenant architecture scoped by `workspaceId`.

### Workspace Isolation

Every major entity (`ChatFlow`, `Credential`, `Tool`) is associated with a `workspaceId`.
- **Identity Context**: The `LoggedInUser` type carries the user's active workspace and organization details.
- **Service Layer Scoping**: `AccountService` manages the lifecycle of `WorkspaceUser` and `OrganizationUser` entities to ensure isolation [packages/server/src/enterprise/middleware/passport/index.ts:121-146]().

### Role-Based Access Control (RBAC)

Permissions are defined in `Permissions.ts` and enforced via route middleware using `checkPermission` or `checkAnyPermission`.
- **Permissions Definition**: Categories such as `chatflows`, `agentflows`, `tools`, `assistants`, and `credentials` define atomic permissions (e.g., `chatflows:view`, `chatflows:create`, `assistants:create`) [packages/server/src/enterprise/rbac/Permissions.ts:8-80]().
- **Route Guards**: Express routes apply these guards before executing controller logic or parsing multipart bodies [packages/server/src/routes/openai-assistants-vector-store/index.ts:9-36]().

Sources: [packages/server/src/enterprise/rbac/Permissions.ts:1-91](), [packages/server/src/routes/openai-assistants-vector-store/index.ts:1-38]()

---

## Request Security & Sanitization

### XSS Sanitization

Flowise uses `sanitize-html` in a global middleware to prevent Cross-Site Scripting (XSS) by cleaning incoming request data.

- **Middleware Implementation**: `sanitizeMiddleware` decodes the URI and runs `sanitizeHtml` on `req.url` and all `req.query` parameters [packages/server/src/utils/XSS.ts:6-21]().
- **Array Handling**: The middleware recursively sanitizes arrays within query parameters [packages/server/src/utils/XSS.ts:11-16]().

### Domain Validation & CORS

Flowise supports strict domain restriction for public chatflows and session endpoints.
- **Session Endpoints**: Endpoints listed in `SESSION_ENDPOINTS` (such as `/api/v1/auth/login`) ignore global wildcards and only allow origins defined in `APP_URL` or explicit `CORS_ORIGINS` [packages/server/src/utils/XSS.ts:44-57]().
- **Chatflow Domain Validation**: The `validateChatflowDomain` function checks if the request `Origin` matches the allowed domains configured in `chatbotConfig` for a specific `chatflowId` [packages/server/src/utils/domainValidation.ts:22-59]().
- **CORS Safety**: If `CORS_ORIGINS=*` is used with `CORS_ALLOW_CREDENTIALS=true`, `validateCorsConfig` forces credentials to `false` and issues a warning [packages/server/src/utils/XSS.ts:72-81]().
- **Iframe Security**: `getAllowedIframeOrigins` converts comma-separated `IFRAME_ORIGINS` into a space-separated string for the CSP `frame-ancestors` directive [packages/server/src/utils/XSS.ts:158-168]().

Sources: [packages/server/src/utils/XSS.ts:1-168](), [packages/server/src/utils/domainValidation.ts:1-145]()

---

## Network & File Security

### HTTP Security Check (SSRF Protection)

To prevent Server-Side Request Forgery (SSRF), Flowise implements an IP deny list for outgoing HTTP requests made by tools and nodes.

- **Deny List**: `getHttpDenyList` combines `DEFAULT_DENY_LIST` (blocking RFC1918 private ranges, loopback, and cloud metadata endpoints like `169.254.169.254`) with custom user entries [packages/components/src/httpSecurity.ts:8-49]().
- **IP Normalization & CIDR Matching**: `isDeniedIP` normalizes IPv4-mapped IPv6 addresses (e.g., `::ffff:x.x.x.x`) to IPv4 and evaluates CIDR ranges using `ipaddr.js` to prevent bypass techniques [packages/components/src/httpSecurity.ts:57-114]().
- **Secure Axios**: `secureAxiosRequest` resolves hostnames, checks them against the deny list via `checkDenyList`, and uses pinned agents for every hop in a redirect chain [packages/components/src/httpSecurity.ts:121-190]().

Sources: [packages/components/src/httpSecurity.ts:1-194]()

### File Validation & Path Traversal

- **File MIME Validation**: Uploaded files processed via multer storage configurations are validated to ensure MIME types match their file extensions.
- **Path Traversal Safety**: File read and write operations are strictly scoped to designated directories (such as `BLOB_STORAGE_PATH`), rejecting path traversal sequences (`../`).

Sources: [packages/server/src/routes/predictions/index.ts:10-15]()

---

## Credential Encryption

Sensitive data is protected using hashing and encryption utilities.

**Encryption Architecture**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIn["User Input (Password/API Key)"]
        Request["Save Credential Request"]
    end

    subgraph "CodeEntitySpace"
        AccountSvc["AccountService.ts"]
        EncryptUtil["encryption.util.ts"]
        Bcrypt["bcryptjs"]
        UserEnt["User Entity"]
        CredEnt["Credential Entity"]
    end

    UserIn --> AccountSvc
    AccountSvc -- "Passwords" --> Bcrypt
    Bcrypt --> UserEnt
    AccountSvc -- "API Keys" --> EncryptUtil
    EncryptUtil --> CredEnt
```
Sources: [packages/server/src/enterprise/middleware/passport/index.ts:93-105]()

- **Hashing**: User passwords are securely hashed using `bcryptjs` before storage.
- **Encryption**: API credentials for LLM providers are encrypted using `AES-256` via encryption utility functions.
- **Credential Sanitization**: Sensitive authentication fields are stripped from user objects prior to client response serialization.

Sources: [packages/server/src/enterprise/middleware/passport/index.ts:93-105]()

---

## Deployment Security

The container and pipeline configuration ensure a secure runtime environment.

- **Non-Root User**: The `Dockerfile` switches execution to the non-root `node` user (UID 1000) after dependency installation.
- **Environment Isolation**: Production builds use minimal base images to reduce the attack surface.
- **CI/CD Security**: GitHub Actions workflows authenticate with cloud providers securely via OIDC role assumption rather than storing long-lived access keys.

Sources: [Dockerfile:7-45](), [.github/workflows/docker-image-ecr.yml:51-81]()

---

# Page: Execution Engines

# Execution Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/src/controllers/openai-realtime/index.ts](packages/server/src/controllers/openai-realtime/index.ts)
- [packages/server/src/routes/openai-realtime/index.ts](packages/server/src/routes/openai-realtime/index.ts)
- [packages/server/src/services/openai-realtime/index.ts](packages/server/src/services/openai-realtime/index.ts)
- [packages/server/src/utils/buildAgentGraph.ts](packages/server/src/utils/buildAgentGraph.ts)
- [packages/server/src/utils/buildAgentflow.ts](packages/server/src/utils/buildAgentflow.ts)
- [packages/server/src/utils/buildChatflow.ts](packages/server/src/utils/buildChatflow.ts)
- [packages/server/src/utils/updateChatMessageFeedback.ts](packages/server/src/utils/updateChatMessageFeedback.ts)
- [packages/server/src/utils/upsertVector.ts](packages/server/src/utils/upsertVector.ts)

</details>



This document provides an overview of Flowise's execution engines, which are responsible for traversing and executing chatflows, agentflows, and vector upserts. The execution engines construct directed graphs from flow definitions, resolve dependencies, initialize nodes, and orchestrate the execution of AI/ML components.

For detailed information on specific execution paths, see:
- **Chatflow execution details**: [Chatflow Execution](#3.1) — Deep dive into BFS traversal, node initialization, and SSE streaming.
- **Agentflow execution details**: [Agentflow Execution](#3.2) — Explanation of queue-based execution, stateful graphs, and loop handling.
- **Variable resolution mechanisms**: [Variable Resolution System](#3.3) — Documentation on the `{{variable}}` syntax, types, and resolution process.
- **Distributed execution**: [Queue Mode & Worker Architecture](#3.4) — Details on BullMQ integration, Redis-based job distribution, and worker scaling.

---

## Purpose and Scope

The execution engines are the core orchestration layer in Flowise that:

1. **Parses flow definitions** into executable graphs using `constructGraphs` [packages/server/src/utils/upsertVector.ts:26-26]().
2. **Resolves node dependencies** to determine execution order.
3. **Initializes component instances** by dynamically loading node classes from the `NodesPool`.
4. **Executes nodes** based on their category (e.g., Chains, Agents, Vector Stores, or Sequential Agents) [packages/server/src/utils/buildAgentGraph.ts:115-117]().
5. **Manages runtime state** including chat history, variables, and file uploads [packages/server/src/utils/buildAgentflow.ts:97-102]().
6. **Handles streaming responses** via server-sent events (`IServerSideEventStreamer`) [packages/server/src/utils/buildChatflow.ts:21-21]().
7. **Supports distributed execution** through a Redis-backed queue architecture.

Sources: [packages/server/src/utils/buildChatflow.ts:21-22](), [packages/server/src/utils/upsertVector.ts:26-34](), [packages/server/src/utils/buildAgentGraph.ts:115-117](), [packages/server/src/utils/buildAgentflow.ts:97-102]()

---

## Execution Model Overview

Flowise supports multiple execution models depending on the flow configuration and type:

Title: Execution Path Selection
```mermaid
graph TB
    IncomingRequest["IncomingInput<br/>packages/server/src/Interface.ts"]
    RouteHandler["prediction.ts<br/>Route Handler"]
    ExecuteFlow["executeFlow()<br/>buildChatflow.ts"]
    ExecuteAgentFlow["executeAgentFlow()<br/>buildAgentflow.ts"]
    ExecuteUpsert["executeUpsert()<br/>upsertVector.ts"]
    
    ChatflowCheck{"Flow Type / Mode"}
    
    BuildFlow["buildFlow()<br/>BFS Traversal"]
    BuildAgentGraph["buildAgentGraph()<br/>LangGraph Compilation"]
    ExecuteAgentFlowV2["executeAgentFlow()<br/>Queue-based Execution"]
    UpsertFlow["executeUpsert()<br/>Vector Store Upsert"]
    
    Response["Response<br/>JSON/SSE"]
    
    IncomingRequest --> RouteHandler
    RouteHandler --> ExecuteFlow
    ExecuteFlow --> ChatflowCheck
    
    ChatflowCheck -->|"CHATFLOW"| BuildFlow
    ChatflowCheck -->|"MULTIAGENT"| BuildAgentGraph
    ChatflowCheck -->|"AGENTFLOW"| ExecuteAgentFlowV2
    ChatflowCheck -->|"UPSERT"| UpsertFlow
    
    BuildFlow --> Response
    BuildAgentGraph --> Response
    ExecuteAgentFlowV2 --> Response
    UpsertFlow --> Response
```

| Model | Entry Function | Graph Model | Use Case |
|-------|----------------|-------------|----------|
| **Chatflow** | `executeFlow()` [packages/server/src/utils/buildChatflow.ts:1-196]() | BFS Traversal | Simple chains, single-agent flows, retrieval pipelines |
| **Multi-Agent** | `executeFlow()` / `buildAgentGraph()` [packages/server/src/utils/buildAgentGraph.ts:36-78]() | LangGraph `StateGraph` | Supervisor-worker multi-agent systems |
| **Agentflow** | `executeAgentFlow()` [packages/server/src/utils/buildAgentflow.ts:170-172]() | Queue-based DAG | Complex workflows with conditionals and loops |
| **Vector Upsert** | `executeUpsert()` [packages/server/src/utils/upsertVector.ts:42-56]() | Reversed Graph Traversal | Document loading and vector store embedding upserts |

Sources: [packages/server/src/utils/buildChatflow.ts:1-196](), [packages/server/src/utils/buildAgentGraph.ts:36-78](), [packages/server/src/utils/buildAgentflow.ts:170-172](), [packages/server/src/utils/upsertVector.ts:42-56]()

---

## Graph Construction and Traversal

Flowise represents flows as directed graphs using node and edge definitions parsed from JSON canvas objects.

Title: Graph Transformation from Visual to Code Entities
```mermaid
graph LR
    subgraph "Visual Space (UI)"
        Nodes["IReactFlowNode[]<br/>Visual nodes from canvas"]
        Edges["IReactFlowEdge[]<br/>Connections between nodes"]
    end
    
    subgraph "Code Entity Space (Server)"
        Parse["constructGraphs()<br/>packages/server/src/utils/index.ts"]
        Forward["INodeDirectedGraph<br/>{nodeId: [children]}"]
        Reverse["Reversed Graph<br/>{nodeId: [parents]}"]
        Deps["INodeDependencies<br/>{nodeId: incomingCount}"]
    end
    
    subgraph "Traversal Utilities"
        Start["getStartingNodes()<br/>Find nodes with 0 dependencies"]
        End["getEndingNodes()<br/>Find terminal Chain/Agent nodes"]
        Queue["IDepthQueue<br/>Topological ordering"]
    end
    
    Nodes --> Parse
    Edges --> Parse
    Parse --> Forward
    Parse --> Reverse
    Parse --> Deps
    
    Forward --> Start
    Forward --> End
    Deps --> Start
    Deps --> End
    
    Start --> Queue
    End --> Queue
```

For detailed graph algorithms and traversal mechanisms, refer to [Chatflow Execution](#3.1) and [Agentflow Execution](#3.2).

Sources: [packages/server/src/utils/upsertVector.ts:131-168](), [packages/server/src/services/openai-realtime/index.ts:35-61]()

---

## Node Lifecycle & Orchestration

Each node goes through a standardized lifecycle during execution, managed by the execution engines:

1. **Discovery & Resolution**: The engine identifies starting and ending nodes using directed or reversed graph structures [packages/server/src/utils/upsertVector.ts:137-160]().
2. **Variable Substitution**: Runtime inputs, system variables, and configuration overrides are resolved into node properties [packages/server/src/utils/buildChatflow.ts:180-193]().
3. **Initialization**: Components are instantiated dynamically via module imports [packages/server/src/services/openai-realtime/index.ts:137-149]().
4. **Execution**: Terminal nodes execute their primary logic (e.g., LLM inference, tool execution, or vector upsertion).

For deep dives into specific execution flows, check:
- [Chatflow Execution](#3.1)
- [Agentflow Execution](#3.2)
- [Variable Resolution System](#3.3)
- [Queue Mode & Worker Architecture](#3.4)

Sources: [packages/server/src/utils/buildChatflow.ts:180-193](), [packages/server/src/utils/upsertVector.ts:137-160](), [packages/server/src/services/openai-realtime/index.ts:137-149]()

---

# Page: Chatflow Execution

# Chatflow Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/AzureCognitiveServices.credential.ts](packages/components/credentials/AzureCognitiveServices.credential.ts)
- [packages/components/src/speechToText.ts](packages/components/src/speechToText.ts)
- [packages/server/src/controllers/openai-realtime/index.ts](packages/server/src/controllers/openai-realtime/index.ts)
- [packages/server/src/routes/openai-realtime/index.ts](packages/server/src/routes/openai-realtime/index.ts)
- [packages/server/src/services/openai-realtime/index.ts](packages/server/src/services/openai-realtime/index.ts)
- [packages/server/src/utils/buildAgentGraph.ts](packages/server/src/utils/buildAgentGraph.ts)
- [packages/server/src/utils/buildAgentflow.ts](packages/server/src/utils/buildAgentflow.ts)
- [packages/server/src/utils/buildChatflow.ts](packages/server/src/utils/buildChatflow.ts)
- [packages/server/src/utils/updateChatMessageFeedback.ts](packages/server/src/utils/updateChatMessageFeedback.ts)
- [packages/server/src/utils/upsertVector.ts](packages/server/src/utils/upsertVector.ts)
- [packages/ui/src/assets/images/groq.png](packages/ui/src/assets/images/groq.png)
- [packages/ui/src/assets/images/localai.png](packages/ui/src/assets/images/localai.png)
- [packages/ui/src/ui-component/button/ImageButton.js](packages/ui/src/ui-component/button/ImageButton.js)
- [packages/ui/src/views/chatmessage/audio-recording.css](packages/ui/src/views/chatmessage/audio-recording.css)
- [packages/ui/src/views/chatmessage/audio-recording.js](packages/ui/src/views/chatmessage/audio-recording.js)

</details>



## Purpose and Scope

This page provides a technical deep dive into the execution lifecycle of a **Chatflow** within Flowise. A Chatflow is modeled as a Directed Acyclic Graph (DAG) where nodes representing chains, language models, tools, and memory are orchestrated to process user requests and generate AI responses.

This document focuses on the execution machinery implemented in `packages/server/src/utils/buildChatflow.ts` and associated modules, covering:
- **Execution Entry Point**: Request validation, file processing, and session resolution.
- **Graph Construction & BFS Traversal**: Adjacency list creation and node initialization order (`constructGraphs`, `buildFlow`).
- **Variable Resolution**: Dynamic templating via `resolveVariables`.
- **Multipart File & Multimodal Handling**: Audio transcription via `convertSpeechToText` and image/document attachment mapping.
- **Response Generation & Streaming**: Server-Sent Events (SSE) streaming and Text-to-Speech (TTS) integration via `generateTTSForResponseStream`.

For multi-agent workflows, refer to **3.2 Agentflow Execution**.

---

## Execution Entry Point

### The executeFlow Function
The primary execution orchestrator is `executeFlow`, which transitions an incoming HTTP request into an evaluated runtime graph.

```mermaid
graph TD
    subgraph "Request Handling Space"
        A["POST /api/v1/prediction/:id"] --> B["executeFlow() in buildChatflow.ts"]
        B --> C["Process Multi-part Files<br/>(Images, Audio, Docs)"]
    end

    subgraph "Graph Analysis Space"
        C --> D["constructGraphs() in index.ts"]
        D --> E["getStartingNodes() &<br/>getEndingNodes()"]
    end

    subgraph "Execution Engine Space"
        E --> F["buildFlow() - BFS Traversal"]
        F --> G["Node Initialization<br/>(resolveVariables)"]
        G --> H["initEndingNode()"]
    end

    subgraph "Output Phase Space"
        H --> I["Stream/Generate Response"]
        I --> J["generateTTSForResponseStream()"]
        J --> K["utilAddChatMessage()"]
    end

    Sources["Sources: packages/server/src/utils/buildChatflow.ts:497-850"]
```

**Sources:** [packages/server/src/utils/buildChatflow.ts:497-850]()

---

## Graph Construction and BFS Traversal

### Adjacency List Generation
Flowise transforms ReactFlow JSON definitions (`nodes` and `edges`) into a directed graph using `constructGraphs`.

| Entity | Code Identifier | Role |
| --- | --- | --- |
| **Nodes** | `IReactFlowNode[]` | Visual graph nodes containing input configurations and component types. |
| **Edges** | `IReactFlowEdge[]` | Connections linking source and target handles. |
| **Adjacency List** | `INodeDirectedGraph` | Mapping of node IDs to connected neighbor IDs. |
| **Dependency Map** | `INodeDependencies` | In-degree count tracker ensuring parent nodes execute before children. |

**Sources:** [packages/server/src/utils/index.ts:153-205](), [packages/server/src/Interface.ts:196-202]()

### BFS Initialization (`buildFlow`)
The `buildFlow` function manages node evaluation order through Breadth-First Search (BFS).

```mermaid
graph LR
    Queue["nodeQueue (BFS)"]
    NodesPool["NodesPool.componentNodes"]
    Instance["node.init()"]

    Queue -->|Pop Node| CheckDeps{"All Parents<br/>Initialized?"}
    CheckDeps -->|Yes| Resolve["resolveVariables()"]
    Resolve --> Load["Import nodeClass"]
    Load --> Instance
    Instance -->|Store| Data["node.data.instance"]
    Data -->|Push Children| Queue

    Sources["Sources: packages/server/src/utils/index.ts:516-755"]
```

**Key Implementation Details:**
- **Variable Resolution**: `resolveVariables` injects runtime variables (`{{nodeId.output}}`, `{{$vars.name}}`) before node initialization [packages/server/src/utils/index.ts:583-605]().
- **Cycle Prevention**: Explored node tracking with `remainingLoop` guards against infinite loops [packages/server/src/utils/index.ts:559-564]().
- **Dynamic Imports**: Component classes are loaded dynamically from file paths stored in `NodesPool` [packages/server/src/utils/index.ts:638-641]().

**Sources:** [packages/server/src/utils/index.ts:516-755](), [packages/server/src/utils/buildChatflow.ts:184-193]()

---

## Variable Resolution System

The `resolveVariables` function supports dynamic template expansion during graph execution. It handles:
1. **Flow Variables**: `$flow.chatId`, `$flow.sessionId`, `$flow.chatflowId`.
2. **Global Variables**: Retrieved from the `Variable` database entity.
3. **Upstream Node Outputs**: Data produced by parent nodes during traversal.
4. **API Overrides**: Values supplied via `incomingInput.overrideConfig` through `replaceInputsWithConfig`.

**Sources:** [packages/server/src/utils/index.ts:1140-1350](), [packages/server/src/utils/buildChatflow.ts:52-61](), [packages/server/src/utils/buildChatflow.ts:184-193]()

---

## Multipart File & Multimodal Handling

Flowise supports rich inputs via `IncomingInput.uploads`.

### Speech-to-Text (STT) Conversion
When users record audio, `convertSpeechToText` translates audio files into text, overriding the prompt before model evaluation.

```mermaid
graph TD
    subgraph "Input Space"
        A["Incoming Audio File<br/>IncomingInput.uploads"] --> B["convertSpeechToText() in speechToText.ts"]
    end

    subgraph "Provider Integration Space"
        B --> C1["OpenAI Whisper<br/>openAIWhisper"]
        B --> C2["AssemblyAI<br/>assemblyAiTranscribe"]
        B --> C3["LocalAI STT<br/>localAISTT"]
        B --> C4["Azure Cognitive<br/>azureCognitive"]
        B --> C5["Groq Whisper<br/>groqWhisper"]
    end

    subgraph "Output Space"
        C1 --> D["Transcribed Text String"]
        C2 --> D
        C3 --> D
        C4 --> D
        C5 --> D
        D --> E["Prompt Evaluation"]
    end

    Sources["Sources: packages/components/src/speechToText.ts:17-133"]
```

**Sources:** [packages/server/src/utils/buildChatflow.ts:386-407](), [packages/components/src/speechToText.ts:17-133]()

### Multimodal Image Support
Image attachments are mapped via `mapMimeTypeToInputField` and `mapExtToInputField` to target correct model inputs. Vector upserts (`executeUpsert`) manage file persistence safely with `validateFileMimeTypeAndExtensionMatch`.

**Sources:** [packages/server/src/utils/buildChatflow.ts:15-18](), [packages/server/src/utils/upsertVector.ts:78-85](), [packages/server/src/utils/fileValidation.ts:1-20]()

---

## Response Generation & Streaming

### SSE Streaming Logic
Flowise uses `IServerSideEventStreamer` to transmit real-time events over HTTP:
1. **Token Streaming**: Emits incremental model text via `streamTokenEvent` [packages/server/src/utils/buildChatflow.ts:750-753]().
2. **Source Documents**: Transmits retrieved RAG context using `streamSourceDocumentsEvent` [packages/server/src/utils/buildChatflow.ts:754-757]().
3. **Reasoning Steps**: Broadcasts agent thought traces via `streamAgentReasoningEvent` [packages/server/src/utils/buildChatflow.ts:696-698]().

### Text-to-Speech (TTS) Pipeline
If configured, `generateTTSForResponseStream` converts final responses into audio streams.

```mermaid
sequenceDiagram
    participant S as "buildChatflow.ts: executeFlow"
    participant T as "generateTTSForResponseStream()"
    participant SSE as "IServerSideEventStreamer"
    participant C as "Client (UI)"

    S->>T: "responseText, config"
    T->>T: "Select Active Provider"
    T->>SSE: "streamTTSStartEvent()"
    SSE->>C: "SSE: ttsStart"
    loop Audio Chunks
        T->>SSE: "streamTTSDataEvent()"
        SSE->>C: "SSE: ttsData"
    end
    T->>SSE: "streamTTSEndEvent()"
    SSE->>C: "SSE: ttsEnd"

    Sources["Sources: packages/server/src/utils/buildChatflow.ts:93-142"]
```

**Sources:** [packages/server/src/utils/buildChatflow.ts:93-142](), [packages/server/src/utils/buildChatflow.ts:76-91]()

---

## Key Functions and Classes

| Class/Function | File Path | Description |
| --- | --- | --- |
| `executeFlow` | `packages/server/src/utils/buildChatflow.ts:497` | Main entry point for chatflow execution. |
| `initEndingNode` | `packages/server/src/utils/buildChatflow.ts:144` | Resolves final variables and initializes the terminating node. |
| `buildFlow` | `packages/server/src/utils/index.ts:516` | BFS graph traversal and node initialization engine. |
| `constructGraphs` | `packages/server/src/utils/index.ts:153` | Generates adjacency lists and dependency graphs. |
| `resolveVariables` | `packages/server/src/utils/index.ts:1140` | Substitutes template tags with runtime values. |
| `convertSpeechToText` | `packages/components/src/speechToText.ts:17` | Transcribes audio recordings via STT providers. |
| `utilAddChatMessage` | `packages/server/src/utils/addChatMesage.ts:1` | Persists conversation messages to the database. |

**Sources:** [packages/server/src/utils/buildChatflow.ts:497-850](), [packages/server/src/utils/index.ts:153-205](), [packages/server/src/utils/index.ts:516-755](), [packages/components/src/speechToText.ts:17-133]()

---

# Page: Agentflow Execution

# Agentflow Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/agentflow/Agent/Agent.ts](packages/components/nodes/agentflow/Agent/Agent.ts)
- [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts](packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts)
- [packages/components/nodes/agentflow/ConditionAgent/matchScenario.test.ts](packages/components/nodes/agentflow/ConditionAgent/matchScenario.test.ts)
- [packages/components/nodes/agentflow/ConditionAgent/matchScenario.ts](packages/components/nodes/agentflow/ConditionAgent/matchScenario.ts)
- [packages/components/nodes/agentflow/CustomFunction/CustomFunction.ts](packages/components/nodes/agentflow/CustomFunction/CustomFunction.ts)
- [packages/components/nodes/agentflow/HTTP/HTTP.ts](packages/components/nodes/agentflow/HTTP/HTTP.ts)
- [packages/components/nodes/agentflow/Iteration/Iteration.ts](packages/components/nodes/agentflow/Iteration/Iteration.ts)
- [packages/components/nodes/agentflow/LLM/LLM.ts](packages/components/nodes/agentflow/LLM/LLM.ts)
- [packages/components/nodes/agentflow/Loop/Loop.ts](packages/components/nodes/agentflow/Loop/Loop.ts)
- [packages/components/nodes/agentflow/Retriever/Retriever.ts](packages/components/nodes/agentflow/Retriever/Retriever.ts)
- [packages/components/nodes/agentflow/Tool/Tool.ts](packages/components/nodes/agentflow/Tool/Tool.ts)
- [packages/components/nodes/agentflow/prompt.ts](packages/components/nodes/agentflow/prompt.ts)
- [packages/components/nodes/tools/RequestsDelete/RequestsDelete.ts](packages/components/nodes/tools/RequestsDelete/RequestsDelete.ts)
- [packages/components/nodes/tools/RequestsDelete/core.ts](packages/components/nodes/tools/RequestsDelete/core.ts)
- [packages/components/nodes/tools/RequestsGet/RequestsGet.ts](packages/components/nodes/tools/RequestsGet/RequestsGet.ts)
- [packages/components/nodes/tools/RequestsGet/core.ts](packages/components/nodes/tools/RequestsGet/core.ts)
- [packages/components/nodes/tools/RequestsPost/RequestsPost.ts](packages/components/nodes/tools/RequestsPost/RequestsPost.ts)
- [packages/components/nodes/tools/RequestsPost/core.ts](packages/components/nodes/tools/RequestsPost/core.ts)
- [packages/components/nodes/tools/RequestsPut/RequestsPut.ts](packages/components/nodes/tools/RequestsPut/RequestsPut.ts)
- [packages/components/nodes/tools/RequestsPut/core.ts](packages/components/nodes/tools/RequestsPut/core.ts)
- [packages/components/src/agentflowv2Generator.ts](packages/components/src/agentflowv2Generator.ts)
- [packages/ui/src/ui-component/input/suggestionOption.js](packages/ui/src/ui-component/input/suggestionOption.js)

</details>



## Purpose and Scope

This document describes the execution engine for **agentflows** in Flowise. Agentflows represent a queue-based, dependency-driven workflow execution model that supports complex branching, conditional logic, and iterative processing. Unlike chatflows (see [3.1. Chatflow Execution]()), which use breadth-first graph traversal, agentflows employ a queue-based execution strategy with explicit dependency resolution implemented in server and component packages.

This page covers:
- The agentflow execution model and its key differences from chatflows.
- Queue-based node execution with dependency tracking.
- Conditional branching and loop handling.
- State management and runtime context propagation.
- Variable resolution specific to agentflows.
- Interrupt mechanisms for human-in-the-loop and artifact streaming.

Sources: [packages/server/src/utils/buildAgentflow.ts:1-75](), [packages/server/src/Interface.ts:19-28]()

---

## Execution Model Overview

Agentflows execute nodes based on **dependency resolution** rather than simple graph traversal. The execution engine maintains a queue of nodes ready to execute and a map of nodes waiting for inputs. Nodes execute only when all required dependencies are satisfied, enabling complex branching and convergence patterns.

### Agentflow vs Chatflow Execution

| Aspect | Chatflow | Agentflow |
|--------|----------|-----------|
| **Traversal Strategy** | Breadth-first search (BFS) | Queue-based with dependency resolution |
| **Branching** | Sequential execution | Conditional branching with decision nodes |
| **Convergence** | Not supported | Multiple inputs can converge at a single node |
| **Loops** | Not supported | Explicit loop nodes with count tracking |
| **State Management** | Flow config only | Runtime state object with updates |
| **Execution Tracking** | Chat messages | Full execution records with node outputs |

Sources: [packages/server/src/utils/buildAgentflow.ts:1-75](), [packages/server/src/Interface.ts:19-28]()

---

## High-Level Execution Flow & Code Entity Mapping

The diagram below bridges the natural language concepts of agentflow execution to their underlying code entities within `packages/server/src/utils/buildAgentflow.ts` and component packages.

Title: Agentflow Execution Architecture to Code Entities

```mermaid
flowchart TD
    Start[""executeAgentFlow()""] --> InitExec[""addExecution()""]
    InitExec --> LoadFlow[""Load ChatFlow Entity""]
    LoadFlow --> ParseGraph[""constructGraphs()""]
    ParseGraph --> FindStart[""getStartingNode()""]
    
    FindStart --> InitQueue[""Initialize nodeExecutionQueue""]
    InitQueue --> InitWaiting[""Initialize waitingNodes Map""]
    InitWaiting --> QueueStart[""Queue Starting Node""]
    
    QueueStart --> CheckQueue{"Node Queue Empty?"}
    CheckQueue -->|No| Dequeue[""Dequeue Node""]
    CheckQueue -->|Yes| Finalize[""Finalization""]
    
    Dequeue --> ResolveVars[""resolveVariables()""]
    ResolveVars --> ExecNode[""node.run(nodeData, input, options)<br/>(e.g., Agent_Agentflow, LLM_Agentflow)""]
    ExecNode --> ProcessOut[""processNodeOutputs()""]
    
    ProcessOut --> CheckCond{"Is Condition Node?<br/>(e.g., ConditionAgent_Agentflow)"}
    CheckCond -->|Yes| DetermineIgnore[""determineNodesToIgnore()""]
    CheckCond -->|No| PropagateOutput[""Propagate Output to Edges""]
    
    DetermineIgnore --> PropagateOutput
    PropagateOutput --> UpdateWaiting[""Update waitingNodes Map<br/>(receivedInputs)""]
    UpdateWaiting --> CheckDeps{"Dependencies Satisfied?"}
    
    CheckDeps -->|Yes| QueueNode[""Queue Node for Execution""]
    CheckDeps -->|No| WaitMore[""Keep in Waiting Map""]
    
    QueueNode --> CheckCheckLoop{"Is Loop Node?<br/>(Loop_Agentflow)"}
    CheckCheckLoop -->|Yes| HandleLoop[""Process Loop Logic<br/>(Check loop count vs MAX)""]
    CheckCheckLoop -->|No| CheckQueue
    
    HandleLoop --> CheckLoopCount{"Loop Count < MAX?"}
    CheckLoopCount -->|Yes| CheckQueue
    CheckLoopCount -->|No| FallbackMsg[""Return Fallback Message""]
    FallbackMsg --> CheckQueue
    
    WaitMore --> CheckQueue
    
    Finalize --> UpdateExecDB[""updateExecution(state = FINISHED)""]
    UpdateExecDB --> Return[""Return Execution Results""]
```

Sources: [packages/server/src/utils/buildAgentflow.ts:170-203](), [packages/server/src/utils/buildAgentflow.ts:1039-1250](), [packages/components/nodes/agentflow/Agent/Agent.ts:99-121](), [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts:12-35]()

---

## Core Data Structures

### IWaitingNode

The `IWaitingNode` interface tracks nodes waiting for dependencies. It distinguishes between standard required inputs and conditional branches.

```typescript
interface IWaitingNode {
    nodeId: string
    receivedInputs: Map<string, any>        // Inputs received so far
    expectedInputs: Set<string>             // Required non-conditional inputs
    isConditional: boolean                  // Has conditional branches
    conditionalGroups: Map<string, string[]> // Conditional branch groups
}
```

**Key Concepts:**
- `expectedInputs`: Non-conditional inputs that must be received [packages/server/src/utils/buildAgentflow.ts:70]().
- `conditionalGroups`: Maps condition node IDs to their possible source nodes. A node executes when it receives at least one input from each conditional group [packages/server/src/utils/buildAgentflow.ts:72]().

Sources: [packages/server/src/utils/buildAgentflow.ts:67-73]()

### INodeQueue

Queue entries contain the node ID, its static data from the UI, and the runtime inputs collected from predecessors.

```typescript
interface INodeQueue {
    nodeId: string
    data: any                    // Node data from React Flow
    inputs: Record<string, any>  // Collected inputs from dependencies
}
```

Sources: [packages/server/src/utils/buildAgentflow.ts:75-79]()

### IAgentFlowRuntime

The runtime context maintains the shared state and accumulated history during a single execution.

```interface
interface IAgentFlowRuntime {
    state?: ICommonObject        // Runtime state object
    chatHistory?: IMessage[]     // Accumulated chat messages
    form?: Record<string, any>   // Form input data
    webhook?: Record<string, any>// Webhook payload data
}
```

Sources: [packages/server/src/utils/buildAgentflow.ts:97-102]()

---

## Execution Lifecycle

### 1. Initialization Phase

During initialization, the server loads the flow definition from the `ChatFlow` entity and prepares the graph structures using `constructGraphs`.

Title: Initialization Sequence Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant buildAgentflow as executeAgentFlow()
    participant DB as TypeORM DataSource
    
    Client->>buildAgentflow: executeAgentFlow(params)
    buildAgentflow->>DB: Load ChatFlow from ChatFlow entity
    DB-->>buildAgentflow: flowData JSON
    
    buildAgentflow->>buildAgentflow: constructGraphs(nodes, edges)
    Note over buildAgentflow: Create graph & reversedGraph
    
    buildAgentflow->>DB: addExecution(agentflowId, sessionId)
    DB-->>buildAgentflow: executionId
    
    buildAgentflow->>buildAgentflow: getStartingNode(nodeDependencies)
    Note over buildAgentflow: Find node with 0 dependencies
    
    buildAgentflow->>buildAgentflow: Initialize nodeExecutionQueue
    buildAgentflow->>buildAgentflow: Initialize waitingNodes Map
```

Sources: [packages/server/src/utils/buildAgentflow.ts:184-203](), [packages/server/src/utils/index.ts:155-207](), [packages/server/src/utils/index.ts:213-223]()

### 2. Node Execution Loop

The execution engine iterates through the `nodeExecutionQueue`. For each node, it resolves variables, instantiates the component class, and calls `run()`.

Sources: [packages/server/src/utils/buildAgentflow.ts:1039-1250](), [packages/server/src/utils/buildAgentflow.ts:1300-1450]()

---

## Dependency Resolution Logic

### Setup Node Dependencies

The `setupNodeDependencies` function analyzes a node's incoming edges to determine what it must wait for. It uses `findConditionParent` to identify if an input is part of a conditional branch.

```mermaid
flowchart TD
    Setup[""setupNodeDependencies(nodeId, edges, nodes)""] --> GetInputs[""getNodeInputConnections(edges, nodeId)""]
    GetInputs --> InitWaiting[""Create IWaitingNode""]
    
    InitWaiting --> ForEachInput[""For each input connection""]
    ForEachInput --> FindCondition[""findConditionParent(source, edges, nodes)""]
    
    FindCondition --> HasCondition{"Has condition parent?"}
    HasCondition -->|Yes| MarkConditional[""waitingNode.isConditional = true""]
    HasCondition -->|No| AddRequired[""Add to expectedInputs""]
    
    MarkConditional --> AddToGroup[""Add to conditionalGroups""]
    AddToGroup --> ForEachInput
    AddRequired --> ForEachInput
```

Sources: [packages/server/src/utils/buildAgentflow.ts:626-721]()

### Ready Check

A node is ready to execute if it has received all inputs in `expectedInputs` AND at least one input from every group in `conditionalGroups`.

Sources: [packages/server/src/utils/buildAgentflow.ts:726-745]()

---

## Conditional Branching and Loop Handling

### Decision Nodes

Decision nodes such as `ConditionAgent_Agentflow` [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts:12]() and `IfElseFunction` return an array of conditions in their output. The `determineNodesToIgnore` function uses these to prune the graph traversal for the current execution.

Sources: [packages/server/src/utils/buildAgentflow.ts:755-790](), [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts:1-50]()

### Loop Mechanism

Loop nodes (`loopAgentflow`) allow workflows to return to a previous node. The engine tracks iteration counts in a `loopCounts` Map to prevent infinite execution.

- `MAX_LOOP_COUNT`: Default is 10, configurable via environment variable [packages/server/src/utils/buildAgentflow.ts:174]().
- **Logic**: If the loop count is below the threshold, the target node is re-queued. Otherwise, a fallback message is used and execution continues to the next branch [packages/server/src/utils/buildAgentflow.ts:865-920]().

Sources: [packages/server/src/utils/buildAgentflow.ts:865-920](), [packages/components/nodes/agentflow/Loop/Loop.ts:1-50]()

---

## State Management and Variable Resolution

### Runtime State

The `agentflowRuntime.state` is a shared object. Nodes can update it via the `updateFlowState` utility [packages/components/nodes/agentflow/utils.ts:35](), which merges new values and processes template variables within the state itself.

Sources: [packages/components/nodes/agentflow/utils.ts:35-100](), [packages/server/src/utils/buildAgentflow.ts:1350-1370]()

### Variable Resolution Patterns

The `resolveVariables` function handles several namespaces configured via UI helpers like `suggestionOptions` [packages/ui/src/ui-component/input/suggestionOption.js:44]():
- `{{$vars.name}}`: Global variables [packages/server/src/utils/buildAgentflow.ts:275-285]().
- `{{$flow.state.key}}`: Values from the runtime state [packages/server/src/utils/buildAgentflow.ts:294-306]().
- `{{nodeId.output.path}}`: Outputs from previously executed nodes stored in `agentFlowExecutedData` [packages/server/src/utils/buildAgentflow.ts:358-388]().
- `{{$iteration}}`: Current iteration context inside loop/iteration blocks [packages/ui/src/ui-component/input/suggestionOption.js:97]().
- `{{$form.*}}`: Form input values [packages/ui/src/ui-component/input/suggestionOption.js:152]().

Sources: [packages/server/src/utils/buildAgentflow.ts:215-596](), [packages/ui/src/ui-component/input/suggestionOption.js:44-180]()

---

## Interrupt Mechanism & Artifact Streaming

### Human-in-the-Loop (Interrupt)

Agentflows support an interrupt mechanism where execution pauses for human input. This is typically triggered by nodes that require approval or additional data.
- The execution state is set to `INPROGRESS` with an `action` field containing the required input schema [packages/server/src/utils/buildAgentflow.ts:194]().
- When the user provides input via `IncomingAgentflowInput.humanInput`, the engine resumes execution from the paused node [packages/server/src/utils/buildAgentflow.ts:10-15]().

Sources: [packages/server/src/utils/buildAgentflow.ts:1-30]()

### Artifact Streaming

As nodes execute, they can stream artifacts (images, documents, tool logs) back to the UI via the `IServerSideEventStreamer`.
- **Tool Artifacts**: Agents using tools stream tool names and arguments [packages/components/nodes/agentflow/Agent/Agent.ts:20-22]().
- **Image Artifacts**: Multi-modal responses stream base64 data or file references [packages/components/nodes/agentflow/utils.ts:27-36]().

Sources: [packages/components/src/Interface.ts:13](), [packages/server/src/utils/buildAgentflow.ts:1520-1550](), [packages/components/nodes/agentflow/Agent/Agent.ts:20-40]()

---

## Comparison of Agentflow Components

| Node Category | Primary Class | Role |
|---------------|---------------|------|
| **Agent** | `Agent_Agentflow` | Multi-step reasoning with tool use [packages/components/nodes/agentflow/Agent/Agent.ts:99]() |
| **LLM** | `LLM_Agentflow` | Direct inference with optional memory [packages/components/nodes/agentflow/LLM/LLM.ts:22]() |
| **Tool** | `Tool_Agentflow` | Executes a specific tool with defined inputs [packages/components/nodes/agentflow/Tool/Tool.ts:13]() |
| **Custom Function** | `CustomFunction_Agentflow` | Executes custom JavaScript code in `NodeVM` sandbox [packages/components/nodes/agentflow/CustomFunction/CustomFunction.ts:44]() |
| **Condition** | `ConditionAgent_Agentflow` | Logical branching based on rules [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts:12]() |
| **HTTP** | `HTTP_Agentflow` | Sends secure external HTTP requests [packages/components/nodes/agentflow/HTTP/HTTP.ts:8]() |

Sources: [packages/components/nodes/agentflow/Agent/Agent.ts:99-121](), [packages/components/nodes/agentflow/LLM/LLM.ts:22-45](), [packages/components/nodes/agentflow/Tool/Tool.ts:13-35](), [packages/components/nodes/agentflow/CustomFunction/CustomFunction.ts:44-68](), [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts:12-35](), [packages/components/nodes/agentflow/HTTP/HTTP.ts:8-30]()

---

# Page: Variable Resolution System

# Variable Resolution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agentflow/src/__mocks__/@tiptap/react.ts](packages/agentflow/src/__mocks__/@tiptap/react.ts)
- [packages/agentflow/src/atoms/ExpandTextDialog.test.tsx](packages/agentflow/src/atoms/ExpandTextDialog.test.tsx)
- [packages/agentflow/src/atoms/ExpandTextDialog.tsx](packages/agentflow/src/atoms/ExpandTextDialog.tsx)
- [packages/agentflow/src/atoms/MessagesInput.test.tsx](packages/agentflow/src/atoms/MessagesInput.test.tsx)
- [packages/agentflow/src/atoms/RichTextEditor.test.tsx](packages/agentflow/src/atoms/RichTextEditor.test.tsx)
- [packages/agentflow/src/atoms/RichTextEditor.tsx](packages/agentflow/src/atoms/RichTextEditor.tsx)
- [packages/agentflow/src/atoms/VariableInput.test.tsx](packages/agentflow/src/atoms/VariableInput.test.tsx)
- [packages/agentflow/src/atoms/VariableInput.tsx](packages/agentflow/src/atoms/VariableInput.tsx)
- [packages/agentflow/src/atoms/utils/index.ts](packages/agentflow/src/atoms/utils/index.ts)
- [packages/agentflow/src/atoms/utils/xmlTagUtils.test.ts](packages/agentflow/src/atoms/utils/xmlTagUtils.test.ts)
- [packages/agentflow/src/atoms/utils/xmlTagUtils.ts](packages/agentflow/src/atoms/utils/xmlTagUtils.ts)
- [packages/ui/jest.config.js](packages/ui/jest.config.js)
- [packages/ui/src/__mocks__/styleMock.js](packages/ui/src/__mocks__/styleMock.js)
- [packages/ui/src/ui-component/dialog/ExpandRichInputDialog.jsx](packages/ui/src/ui-component/dialog/ExpandRichInputDialog.jsx)
- [packages/ui/src/ui-component/input/RichInput.jsx](packages/ui/src/ui-component/input/RichInput.jsx)
- [packages/ui/src/utils/customMention.js](packages/ui/src/utils/customMention.js)
- [packages/ui/src/utils/xmlTagUtils.js](packages/ui/src/utils/xmlTagUtils.js)
- [packages/ui/src/utils/xmlTagUtils.test.js](packages/ui/src/utils/xmlTagUtils.test.js)

</details>



## Purpose and Scope

The Variable Resolution System enables dynamic value substitution in Flowise workflows using a `{{variable}}` syntax. This system allows users to reference runtime values, node outputs, global variables, flow configuration, and contextual data throughout their chatflows and agentflows. Variable resolution occurs during flow execution, transforming template strings into concrete values before nodes process them. On the UI side, the system integrates with TipTap-based rich text editors via the `CustomMention` extension and `VariableInput` components to provide interactive autocomplete and mention chips for variables.

This document covers the syntax, types, resolution process, backend resolution functions, and UI-side variable injection implementation. For information about node execution and graph traversal, see [Chatflow Execution](3.1) and [Agentflow Execution](3.2).

Sources: [packages/server/src/utils/buildAgentflow.ts:110-123](), [packages/ui/src/ui-component/input/RichInput.jsx:1-55](), [packages/agentflow/src/atoms/VariableInput.tsx:1-50]()

---

## Variable Syntax and Categories

### Syntax Format

Variables are enclosed in double curly braces: `{{variable_name}}`. The system supports:
- Simple variables: `{{question}}`
- Dotted path access: `{{$vars.API_KEY}}`
- Node output references: `{{nodeId.output.path}}`
- Nested object access: `{{$flow.state.userPreferences}}`

### Variable Categories

| Category | Prefix | Examples | Description |
|----------|--------|----------|-------------|
| **Chat Context** | None | `{{question}}`, `{{chat_history}}`, `{{file_attachment}}` | User input and conversation data |
| **Flow Variables** | `$flow.` | `{{$flow.sessionId}}`, `{{$flow.chatId}}` | Current flow execution context |
| **Global Variables** | `$vars.` | `{{$vars.API_KEY}}`, `{{$vars.DATABASE_URL}}` | Workspace-level configuration values |
| **Node Outputs** | `nodeId.output.` | `{{llmNode_0.output.content}}` | Results from previously executed nodes |
| **Iteration Context** | `$iteration` | `{{$iteration}}`, `{{$iteration.name}}` | Current item in loop/map operations |
| **Form Data** | `$form.` | `{{$form.userName}}` | Values from agentflow start forms |
| **Webhook Data** | `$webhook.` | `{{$webhook.body.id}}` | Values from incoming webhook payloads |

Sources: [packages/server/src/utils/buildAgentflow.ts:37-50](), [packages/server/src/utils/buildAgentflow.ts:110-123]()

---

## Variable Types and Constants

The system defines several core prefixes and constant identifiers used during the parsing phase to identify system-level variables.

Title: Variable Constant Definitions Bridging Natural Language Space to Code Entity Space
```mermaid
graph LR
    subgraph "Code Entity Space"
        QVAR["QUESTION_VAR_PREFIX<br/>'question'"]
        FVAR["FILE_ATTACHMENT_PREFIX<br/>'file_attachment'"]
        CVAR["CHAT_HISTORY_VAR_PREFIX<br/>'chat_history'"]
        RVAR["RUNTIME_MESSAGES_LENGTH_VAR_PREFIX<br/>'runtime_messages_length'"]
        LVAR["LOOP_COUNT_VAR_PREFIX<br/>'loop_count'"]
        DVAR["CURRENT_DATE_TIME_VAR_PREFIX<br/>'current_date_time'"]
    end
    
    subgraph "Natural Language Space"
        ChatCtx["{{question}}<br/>{{chat_history}}"]
        FlowVars["{{$flow.sessionId}}"]
        GlobalVars["{{$vars.API_KEY}}"]
        NodeOutputs["{{llmNode_0.output.content}}"]
        IterCtx["{{$iteration.name}}"]
        FormData["{{$form.userName}}"]
        WebhookData["{{$webhook.body.id}}"]
    end
    
    QVAR --> ChatCtx
    FVAR --> ChatCtx
    CVAR --> ChatCtx
    RVAR --> ChatCtx
    LVAR --> ChatCtx
    DVAR --> ChatCtx
```

Sources: [packages/server/src/utils/buildAgentflow.ts:37-50]()

---

## Resolution Process Overview

### Resolution Flow

Variable resolution is triggered by the execution engine before a node's `init` or `run` method is called. It acts as a pre-processing layer that maps "Natural Language Space" (the `{{}}` templates) to "Code Entity Space" (actual runtime data structures).

Title: Variable Resolution Sequence
```mermaid
sequenceDiagram
    participant Exec as "Flow Execution Engine"
    participant Resolver as "resolveVariables()"
    participant VarStack as "Variable Stack Parser"
    participant VarDict as "Variable Dictionary"
    participant DataSources as "Data Sources / Database"
    
    Exec->>Resolver: Call resolveVariables(nodeData, ...)
    Resolver->>VarStack: Parse input string for {{...}}
    
    loop For each {{variable}} found
        VarStack->>VarStack: Extract variable path
        VarStack->>Resolver: Check variable type
        
        alt Chat Context Variable
            Resolver->>DataSources: Get question/history/files
            DataSources-->>VarDict: Return value
        else Global Variable ($vars.)
            Resolver->>DataSources: getGlobalVariable()
            DataSources-->>VarDict: Return config value
        else Flow Variable ($flow.)
            Resolver->>DataSources: Get from flowConfig
            DataSources-->>VarDict: Return flow property
        else Node Output (nodeId.output.)
            Resolver->>DataSources: Find in reactFlowNodes / agentFlowExecutedData
            DataSources-->>VarDict: Return node result
        else Iteration Variable ($iteration.)
            Resolver->>DataSources: Get from iterationContext
            DataSources-->>VarDict: Return iteration item
        else Form Variable ($form.)
            Resolver->>DataSources: Get from form object
            DataSources-->>VarDict: Return form value
        else Webhook Variable ($webhook.)
            Resolver->>DataSources: resolveWebhookRefs()
            DataSources-->>VarDict: Return webhook property
        end
        
        VarDict->>VarStack: Store resolved value
    end
    
    VarStack->>Resolver: Return resolved string
    Resolver-->>Exec: Return nodeData with resolved values
```

Sources: [packages/server/src/utils/buildAgentflow.ts:110-123](), [packages/server/src/utils/buildChatflow.ts:184-193]()

---

## Core Resolution Functions

### Chatflow Resolution: `resolveVariables`

In Chatflows, `resolveVariables` handles the mapping of template strings to values. It transforms node data before execution.

**Key Steps:**
1. Parse input string to find `{{` and `}}` pairs.
2. Extract variable paths between braces.
3. Match variable type and retrieve value from appropriate source.
4. Replace template with resolved value.
5. Apply escape character handling via `handleEscapeCharacters`.

Title: getVariableValue Logic Flow Bridging Natural Language Space to Code Entity Space
```mermaid
graph TD
    Input["Input String with {{variables}}"]
    Parser["Stack-Based Parser<br/>startIdx, endIdx tracking"]
    VarPath["Extract Variable Path"]
    TypeCheck{"Variable Type?"}
    
    Input --> Parser
    Parser --> VarPath
    VarPath --> TypeCheck
    
    TypeCheck -->|"question"| QValue["IncomingInput parameter"]
    TypeCheck -->|"chat_history"| CHValue["convertChatHistoryToText()"]
    TypeCheck -->|"file_attachment"| FValue["uploadedFilesContent"]
    TypeCheck -->|"$vars.*"| GValue["getGlobalVariable()"]
    TypeCheck -->|"$flow.*"| FLValue["get(flowConfig, path)"]
    TypeCheck -->|"nodeId.output.*"| NValue["reactFlowNodes lookup"]
    
    QValue --> Replace["Replace {{variable}} with value"]
    CHValue --> Replace
    FValue --> Replace
    GValue --> Replace
    FLValue --> Replace
    NValue --> Replace
    
    Replace --> Output["Resolved String"]
```

Sources: [packages/server/src/utils/buildChatflow.ts:184-193](), [packages/server/src/services/openai-realtime/index.ts:125-134]()

### Agentflow Resolution: `resolveVariables`

The agentflow resolution function extends standard resolution with recursive object/array traversal and support for agentflow-specific features like form data, loop counts, and webhook references.

Title: resolveVariables Recursive Logic Flow
```mermaid
graph TD
    NodeData["INodeData with inputs"]
    Recursive["resolveNodeReference()"]
    
    NodeData --> Recursive
    
    Recursive -->|"Array"| ArrayMap["Process each element"]
    Recursive -->|"Object"| ObjMap["Process each property"]
    Recursive -->|"String"| StrParse["Parse for {{...}}"]
    
    ArrayMap --> Recursive
    ObjMap --> Recursive
    
    StrParse --> Turndown["TurndownService<br/>HTML to Markdown"]
    Turndown --> MatchVars["Extract matches"]
    
    MatchVars --> ResolveTypes["Resolve by type:<br/>- question<br/>- $form.*<br/>- $iteration.*<br/>- $vars.*<br/>- $flow.*<br/>- nodeId.output.*<br/>- $webhook.*"]
    
    ResolveTypes --> FormatValue["Format value:<br/>Stringify objects/arrays"]
    FormatValue --> ReplaceStr["String replace"]
    ReplaceStr --> Return["Return resolved value"]
```

Sources: [packages/server/src/utils/buildAgentflow.ts:110-123]()

---

## Variable Sources and Data Flow

### Data Sources Mapping

Title: Variable Source Mapping
```mermaid
graph TB
    subgraph "Variable Resolution Context"
        VarResolver["Variable Resolver"]
    end
    
    subgraph "Data Sources"
        Question["question parameter<br/>(IncomingInput)"]
        History["chatHistory: IMessage[]<br/>(from Memory or DB)"]
        Files["uploadedFilesContent<br/>(processed file data)"]
        FlowConfig["flowConfig: IFlowConfig<br/>(sessionId, chatId, etc)"]
        GlobalVars["availableVariables: Variable[]<br/>(from Variable table)"]
        ReactNodes["reactFlowNodes: IReactFlowNode[]<br/>(executed node instances)"]
        AgentData["agentFlowExecutedData[]<br/>(agentflow execution history)"]
        IterCtx["iterationContext<br/>(loop/map item)"]
        FormData["form: Record<string, any><br/>(agentflow start form)"]
        LoopCounts["loopCounts: Map<string, number><br/>(loop iteration tracking)"]
        WebhookData["webhook: Record<string, any><br/>(incoming webhook payload)"]
    end
    
    VarResolver -."|{{question}}|"..-> Question
    VarResolver -."|{{chat_history}}|"..-> History
    VarResolver -."|{{file_attachment}}|"..-> Files
    VarResolver -."|{{$flow.*}}|"..-> FlowConfig
    VarResolver -."|{{$vars.*}}|"..-> GlobalVars
    VarResolver -."|{{nodeId}}|"..-> ReactNodes
    VarResolver -."|{{nodeId.output.*}}|"..-> AgentData
    VarResolver -."|{{$iteration.*}}|"..-> IterCtx
    VarResolver -."|{{$form.*}}|"..-> FormData
    VarResolver -."|{{loop_count}}|"..-> LoopCounts
    VarResolver -."|{{$webhook.*}}|"..-> WebhookData
```

Sources: [packages/server/src/utils/buildAgentflow.ts:97-102](), [packages/server/src/utils/buildAgentflow.ts:110-123](), [packages/server/src/utils/buildChatflow.ts:184-193]()

---

## UI Integration: CustomMention TipTap Extension & VariableInput Atoms

The Flowise UI facilitates interactive variable injection using TipTap-based rich text editors (`RichInput`, `VariableInput`, `ExpandRichInputDialog`) combined with the `CustomMention` extension.

### Implementation and Data Flow

1.  **Trigger & Autocomplete**: When a user types `{{` inside `RichInput` [packages/ui/src/ui-component/input/RichInput.jsx:1-164]() or `VariableInput` [packages/agentflow/src/atoms/VariableInput.tsx:1-154](), the `CustomMention` extension triggers a suggestion dropdown configured via `suggestionOptions`.
2.  **Markdown & XML Round-tripping**: The `CustomMention` extension defines custom markdown tokenizers (`markdownTokenizer`), parsers (`parseMarkdown`), and serializers (`renderMarkdown`) to ensure that `{{variable}}` syntax survives markdown serialization and round-trips without data loss [packages/ui/src/utils/customMention.js:1-64]().
3.  **Paste Rules**: A `PasteRule` automatically intercepts pasted `{{variable_name}}` strings and converts them into structured mention chips inside the editor [packages/ui/src/utils/customMention.js:46-63]().

Title: UI Variable Suggestion Flow
```mermaid
graph TD
    Editor["TipTap Editor<br/>(RichInput / VariableInput / ExpandRichInputDialog)"]
    Trigger["User types '{{'"]
    Fetch["getAvailableNodesForVariable() / suggestionOptions"]
    
    Editor --> Trigger
    Trigger --> Fetch
    
    Fetch --> BuildItems["Build suggestion items"]
    
    BuildItems --> ChatCtx["Chat Context:<br/>question, chat_history, etc."]
    BuildItems --> FlowVars["Flow Variables:<br/>$flow.sessionId, etc."]
    BuildItems --> GlobalVars["Global Variables:<br/>$vars.*"]
    BuildItems --> NodeOutputs["Node Outputs:<br/>nodeId, nodeId.output.*"]
    
    ChatCtx --> Filter["Filter by query"]
    FlowVars --> Filter
    GlobalVars --> Filter
    NodeOutputs --> Filter
    
    Filter --> GroupBy["Group by category"]
    GroupBy --> Display["SuggestionDropdown / SuggestionList"]
    Display --> Select["User selects variable"]
    Select --> Insert["Insert {{variable}} as Mention"]
```

Sources: [packages/ui/src/ui-component/input/RichInput.jsx:1-164](), [packages/agentflow/src/atoms/VariableInput.tsx:1-154](), [packages/ui/src/utils/customMention.js:1-64]()

---

## Implementation Details: Parser, Security, and XML Unescaping

### Webhook Resolution and Security
The `resolveWebhookRefs` function specifically handles `$webhook.*` references. To prevent security vulnerabilities such as prototype pollution, it explicitly blocks paths containing `__proto__`, `constructor`, or `prototype`.

Sources: [packages/server/src/utils/buildAgentflow.ts:110-123]()

### XML Tag and Entity Unescaping
When editors load or update content containing XML tags or prompt instructions alongside variables, utility functions such as `unescapeXmlTags` and `unescapeXmlEntities` ensure that entity-escaped tags (like `&lt;instructions&gt;`) are correctly converted back into valid markup before being parsed or saved [packages/agentflow/src/atoms/utils/index.ts:1-2](), [packages/ui/src/ui-component/input/RichInput.jsx:150-158]().

Sources: [packages/agentflow/src/atoms/utils/index.ts:1-2](), [packages/ui/src/ui-component/input/RichInput.jsx:150-158](), [packages/agentflow/src/atoms/VariableInput.tsx:19-20]()

---

# Page: Queue Mode & Worker Architecture

# Queue Mode & Worker Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.env.example](docker/.env.example)
- [docker/docker-compose-queue-prebuilt.yml](docker/docker-compose-queue-prebuilt.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/worker/.env.example](docker/worker/.env.example)
- [docker/worker/docker-compose.yml](docker/worker/docker-compose.yml)
- [packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts](packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts)
- [packages/components/nodes/tools/MCP/Supergateway/SupergatewayMCP.ts](packages/components/nodes/tools/MCP/Supergateway/SupergatewayMCP.ts)
- [packages/components/nodes/tools/MCP/Supergateway/supermachine-logo.png](packages/components/nodes/tools/MCP/Supergateway/supermachine-logo.png)
- [packages/components/nodes/tools/MCP/core.test.ts](packages/components/nodes/tools/MCP/core.test.ts)
- [packages/components/nodes/tools/MCP/core.ts](packages/components/nodes/tools/MCP/core.ts)
- [packages/server/.env.example](packages/server/.env.example)
- [packages/server/src/commands/base.ts](packages/server/src/commands/base.ts)
- [packages/server/src/controllers/internal-predictions/index.ts](packages/server/src/controllers/internal-predictions/index.ts)
- [packages/server/src/controllers/predictions/index.ts](packages/server/src/controllers/predictions/index.ts)
- [packages/server/src/queue/BaseQueue.ts](packages/server/src/queue/BaseQueue.ts)
- [packages/server/src/queue/PredictionQueue.ts](packages/server/src/queue/PredictionQueue.ts)
- [packages/server/src/queue/QueueManager.ts](packages/server/src/queue/QueueManager.ts)
- [packages/server/src/queue/RedisEventPublisher.ts](packages/server/src/queue/RedisEventPublisher.ts)
- [packages/server/src/queue/RedisEventSubscriber.ts](packages/server/src/queue/RedisEventSubscriber.ts)
- [packages/server/src/utils/SSEStreamer.ts](packages/server/src/utils/SSEStreamer.ts)

</details>



## Purpose and Scope

This document describes Flowise's queue-based execution architecture, which enables horizontal scaling and fault isolation by separating HTTP request handling from chatflow/agentflow execution. Queue mode uses BullMQ and Redis to distribute work across multiple worker processes, allowing production deployments to handle high concurrent load and long-running workflows.

For information about how chatflows and agentflows are executed within workers, see **3.1 Chatflow Execution** and **3.2 Agentflow Execution**. For deployment configuration, see **10.1 Environment Configuration** and **10.2 Docker & Container Deployment**.

---

## Execution Modes

Flowise supports two execution modes controlled by the `MODE` environment variable:

| Mode | Description | Use Case |
|------|-------------|----------|
| **Standard** (default) | Single process handles both HTTP and execution | Development, light workloads, single-server deployments |
| **Queue** (`MODE=queue`) | Main server enqueues work; separate worker processes execute | Production, high concurrency, horizontal scaling |

**Mode Selection Diagram**

```mermaid
graph TB
    [Start] --> [CheckMode]
    [CheckMode] -- "MODE != 'queue'" --> [StandardMode]
    [CheckMode] -- "MODE = 'queue'" --> [QueueMode]
    
    subgraph "Standard Mode"
        [StandardMode] --> [StandardHTTP]
        [StandardHTTP] --> [StandardExec]
    end
    
    subgraph "Queue Mode"
        [QueueMode] --> [MainHTTP]
        [MainHTTP] --> [Redis]
        [Redis] --> [Worker1]
        [Redis] --> [Worker2]
        [Redis] --> [WorkerN]
    end

    [StandardHTTP] ["Express App<br/>packages/server/src/index.ts"]
    [StandardExec] ["Execution Engine<br/>buildChatflow/buildAgentflow"]
    [MainHTTP] ["Main Server<br/>packages/server/src/queue/PredictionQueue.ts"]
    [Redis] ["Redis<br/>BullMQ Queue"]
    [Worker1] ["Worker Process<br/>packages/server/src/queue/QueueManager.ts"]
    [Worker2] ["Worker Process<br/>packages/server/src/queue/QueueManager.ts"]
    [WorkerN] ["Worker Process N<br/>packages/server/src/queue/QueueManager.ts"]
```
Sources: [packages/server/.env.example:121](), [docker/.env.example:121](), [packages/server/src/commands/base.ts:89]()

---

## Architecture Components

### Main Server

The main server runs with `MODE=queue` and handles:

- **HTTP API requests** on `PORT` (default 3000) [packages/server/.env.example:1]()
- **Job enqueuing** to BullMQ/Redis via `PredictionQueue` [packages/server/src/queue/PredictionQueue.ts:34-109]()
- **SSE streaming** of results back to clients using `RedisEventSubscriber` and `SSEStreamer` [packages/server/src/queue/RedisEventSubscriber.ts](), [packages/server/src/utils/SSEStreamer.ts:13-387]()
- **BullMQ Dashboard** (optional) for monitoring [packages/server/.env.example:137]()

The main server does **not** execute chatflows/agentflows directly. Instead, it creates jobs and waits for workers to process them.

### Worker Processes

Workers are initiated via the `flowise worker` command and utilize:

- **QueueManager:** Handles job processing logic and worker lifecycle [packages/server/src/queue/QueueManager.ts]()
- **Execution Engine:** Runs the actual chatflow or agentflow logic.
- **RedisEventPublisher:** Publishes real-time execution events (tokens, errors) back to Redis [packages/server/src/queue/RedisEventPublisher.ts]()
- **Health Check:** Runs on `WORKER_PORT` (default 5566) [docker/worker/docker-compose.yml:8]()

### Redis

Redis acts as the message broker and job storage:

- **Job queue:** Managed by BullMQ via `BaseQueue` abstractions [packages/server/src/queue/BaseQueue.ts]()
- **Event stream:** Facilitates communication between workers and the main server via `RedisEventPublisher/Subscriber`.
- **Retention:** Configurable via `REMOVE_ON_AGE` and `REMOVE_ON_COUNT` [packages/server/.env.example:125-126]()

**Component Interaction Diagram**

```mermaid
sequenceDiagram
    participant Client as "Client UI"
    participant Main as "Main Server<br/>PredictionQueue.ts"
    participant Redis as "Redis<br/>BullMQ + PubSub"
    participant Worker as "Worker Process<br/>QueueManager.ts"
    participant DB as "Shared Database<br/>DataSource.ts"
    
    Client->>Main: POST /api/v1/prediction/{id}
    Main->>DB: Load ChatFlow entity
    DB-->>Main: flowData JSON
    
    Main->>Redis: Enqueue job (PredictionQueue.add)
    Main-->>Client: 202 Accepted (SSE Stream)
    
    Redis->>Worker: Dequeue job (QueueManager)
    Worker->>DB: Load Credentials/Variables
    Worker->>Worker: execute() via buildChatflow
    
    loop Real-time Streaming
        Worker->>Redis: RedisEventPublisher.publish()
        Redis-->>Main: RedisEventSubscriber.onMessage()
        Main-->>Client: SSE: token event
    end
    
    Worker->>DB: Save ChatMessage result
    Worker->>Redis: Job Complete
    Main-->>Client: SSE: final result
```
Sources: [packages/server/src/queue/PredictionQueue.ts:34-109](), [packages/server/src/queue/RedisEventPublisher.ts](), [packages/server/src/queue/RedisEventSubscriber.ts](), [packages/server/src/queue/QueueManager.ts]()

---

## Configuration

### Environment Variables

Queue mode is configured via environment variables in `.env` files or CLI flags:

**Core Queue Settings**

| Variable | Description | Default |
|----------|-------------|---------|
| `MODE` | Execution mode: `queue` for distributed | (empty) |
| `QUEUE_NAME` | BullMQ queue identifier | `flowise-queue` |
| `WORKER_CONCURRENCY` | Max concurrent jobs per worker process | `1` |
| `QUEUE_REDIS_EVENT_STREAM_MAX_LEN` | Max length of Redis event stream | `10000` |

**Redis Connection**

| Variable | Description | Default |
|----------|-------------|---------|
| `REDIS_URL` | Complete Redis connection URL | (empty) |
| `REDIS_HOST` | Redis server hostname | `localhost` |
| `REDIS_PORT` | Redis server port | `6379` |
| `REDIS_USERNAME` | Redis username | (empty) |
| `REDIS_PASSWORD` | Redis password | (empty) |
| `REDIS_TLS` | Enable TLS for Redis | `false` |
| `REDIS_CERT` | Redis client certificate | (empty) |
| `REDIS_KEY` | Redis client key | (empty) |
| `REDIS_CA` | Redis CA certificate | (empty) |
| `REDIS_KEEP_ALIVE` | Keep Redis connection alive | (empty) |

Sources: [packages/server/.env.example:121-137](), [packages/server/src/commands/base.ts:89-105]()

---

## Deployment Patterns

### Docker Compose - Queue Mode

The `docker-compose-queue-prebuilt.yml` file demonstrates a multi-container setup. The worker process uses a specific `flowise-worker` image or overrides the entrypoint of the standard image.

```yaml
services:
  redis:
    image: redis:alpine
    
  flowise:
    image: flowiseai/flowise:latest
    environment:
      - MODE=queue
      - REDIS_URL=redis://redis:6379
    
  flowise-worker:
    image: flowiseai/flowise:latest
    command: /bin/sh -c "flowise worker"
    environment:
      - MODE=queue
      - REDIS_URL=redis://redis:6379
```
Sources: [docker/docker-compose-queue-prebuilt.yml](), [docker/worker/docker-compose.yml]()

---

## Shared Resources Architecture

Both main server and workers must access the same underlying resources to ensure execution consistency.

**Shared Resources Diagram**

```mermaid
graph TB
    subgraph "Main Server"
        [MainApp] ["Express Server<br/>packages/server/src/index.ts"]
        [PQ] ["PredictionQueue.ts"]
        [RES] ["RedisEventSubscriber.ts"]
    end
    
    subgraph "Worker Processes"
        [QM] ["QueueManager.ts"]
        [REP] ["RedisEventPublisher.ts"]
    end
    
    [Redis] ["Redis<br/>BullMQ + PubSub"]
    
    subgraph "Shared Backend"
        [DB] [("Database<br/>DataSource.ts")]
        [Storage] [("Storage Layer<br/>storageUtils.ts")]
        [NodesPool] ["NodesPool.ts<br/>Component Registry"]
    end
    
    [MainApp] --> [PQ]
    [PQ] --> [Redis]
    [Redis] --> [QM]
    [QM] --> [REP]
    [REP] -.-> [RES]
    
    [MainApp] -.-> [DB]
    [QM] -.-> [DB]
    [QM] -.-> [Storage]
    [QM] -.-> [NodesPool]
```
Sources: [packages/server/src/NodesPool.ts](), [packages/server/src/DataSource.ts](), [packages/server/src/queue/QueueManager.ts]()

---

## Worker Healthcheck Mechanism

Flowise workers include a healthcheck mechanism to ensure they are alive and connected to the infrastructure.

1.  **Healthcheck Server:** A lightweight server runs on `WORKER_PORT` (default 5566) within the worker process. [docker/worker/docker-compose.yml:8]()
2.  **Logic:** Verifies that the worker can still communicate with Redis and the Database.
3.  **Docker Integration:** The `docker/worker/Dockerfile` and `docker-compose.yml` utilize this port for container orchestration health checks. [docker/worker/docker-compose.yml:8]()

Sources: [docker/worker/docker-compose.yml:8](), [docker/worker/Dockerfile](), [packages/server/src/commands/base.ts:90]()

---

## Horizontal Scaling Patterns

### Scaling Workers
Workers are designed to be stateless relative to each other. You can scale by increasing the number of worker containers. Each worker will subscribe to the same `QUEUE_NAME` in Redis and process jobs based on the `WORKER_CONCURRENCY` limit. [packages/server/.env.example:122-124]()

### Scaling Main Server
The main server can also be scaled horizontally behind a load balancer. Since all job state and event streaming is mediated through Redis, any main server instance can receive events from `RedisEventSubscriber` and stream them back to the specific client that holds the SSE connection.

Sources: [packages/server/src/queue/RedisEventSubscriber.ts](), [packages/server/src/queue/PredictionQueue.ts:34-109]()

---

# Page: AI Model Integration

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/GroqApi.credential.ts](packages/components/credentials/GroqApi.credential.ts)
- [packages/components/models.json](packages/components/models.json)
- [packages/components/nodes/chatmodels/ChatMistral/ChatMistral_LlamaIndex.ts](packages/components/nodes/chatmodels/ChatMistral/ChatMistral_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/ChatTogetherAI/ChatTogether_LlamaIndex.ts](packages/components/nodes/chatmodels/ChatTogetherAI/ChatTogether_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/Groq/ChatGroq_LlamaIndex.ts](packages/components/nodes/chatmodels/Groq/ChatGroq_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/Groq/Groq.ts](packages/components/nodes/chatmodels/Groq/Groq.ts)
- [packages/components/nodes/chatmodels/Groq/groq.png](packages/components/nodes/chatmodels/Groq/groq.png)
- [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.test.ts](packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.test.ts)
- [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts](packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts)
- [packages/components/nodes/embeddings/BaiduQianfanEmbedding/baiduwenxin.svg](packages/components/nodes/embeddings/BaiduQianfanEmbedding/baiduwenxin.svg)

</details>



## Purpose and Scope

This page documents how Flowise integrates with AI/ML model providers (OpenAI, Azure OpenAI, Anthropic, Google Vertex AI, AWS Bedrock, HuggingFace, Groq, Baidu Qianfan, etc.) and manages model configurations. It provides a high-level overview of the model registry system, chat and embedding model implementations, and credential management specific to AI models.

**Child Pages:**
- [Model Registry & Configuration](#4.1) — Explain `models.json` structure, `getModels()`, dynamic model loading, cost tracking per token, region configuration, and `modelLoader.ts`.
- [Chat Model Implementations](#4.2) — Document chat model nodes (`ChatOpenAI`, `AzureChatOpenAI`, `ChatAnthropic`, Google GenAI/VertexAI, `AWSBedrock`, `Mistral`, `Ollama`, `HuggingFace`, `Cerebras`, `OpenRouter`, `Groq`) with parameter handling and multi-modal support.
- [Embedding Models](#4.3) — Cover embedding model implementations (OpenAI, Azure, Cohere, Google Vertex AI, AWS Bedrock, HuggingFace, Ollama, Baidu Qianfan, etc.) and their configuration patterns.
- [Credential Management](#4.4) — Explain credential storage, encryption (AES-256), AWS Secrets Manager integration, `getCredentialData` utility, and the credential entity lifecycle.

---

## Model Registry System

### models.json Structure

Flowise maintains a centralized model registry at `packages/components/models.json` that defines supported models across providers [packages/components/models.json:1-142](). The registry structure organizes models by category and includes pricing information for cost tracking.

**Structure:**

```mermaid
graph TB
    subgraph "models.json Registry"
        [Root] --> [Chat]
        [Root] --> [Embedding]
        [Root] --> [LLM]
    end
    
    subgraph "Provider Entry"
        [Chat] --> [ProviderObject]
        [ProviderObject] --> [ProviderName]
        [ProviderObject] --> [ModelsArray]
        [ProviderObject] --> [RegionsArray]
    end
    
    subgraph "Model Definition"
        [ModelsArray] --> [ModelObject]
        [ModelObject] --> [Label]
        [ModelObject] --> [Name]
        [ModelObject] --> [InputCost]
        [ModelObject] --> [OutputCost]
        [ModelObject] --> [Geos]
    end
    
    [ProviderName] -- "e.g. 'awsChatBedrock'"
    [Label] -- "e.g. 'Claude 4.5 Sonnet'"
    [InputCost] -- "input_cost: 0.000003"
    [Geos] -- "inference_profile_geos: ['us', 'eu']"
```

**Supported Model Categories:**
- **chat**: Chat models (`ChatOpenAI`, `ChatAnthropic`, `Groq`, etc.) [packages/components/models.json:2-142]()
- **embeddings**: Embedding models (`BaiduQianfanEmbedding`, OpenAI, etc.) [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]()

For complete details on model loading and configuration, see [Model Registry & Configuration](#4.1).

Sources: [packages/components/models.json:1-142](), [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]()

---

### Dynamic Model Loading with getModels()

Model nodes use the `getModels()` function from the model loader utility to populate dropdown options dynamically in the UI. For instance, the Groq chat node loads models via `getModels(MODEL_TYPE.CHAT, 'groqChat')` [packages/components/nodes/chatmodels/Groq/Groq.ts:76-80](). Similarly, embedding nodes load their models dynamically [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]().

```mermaid
sequenceDiagram
    participant UI as "UI Canvas (ReactFlow)"
    participant Node as "Groq.ts"
    participant Loader as "modelLoader.ts::getModels"
    participant JSON as "models.json"
    
    UI->>Node: Trigger "loadMethod: listModels"
    Node->>Loader: getModels(MODEL_TYPE.CHAT, 'groqChat')
    Loader->>JSON: Read provider models
    JSON-->>Loader: Filtered list with costs
    Loader-->>Node: Array of INodeOptionsValue
    Node-->>UI: Populate Select Component
```

Sources: [packages/components/nodes/chatmodels/Groq/Groq.ts:76-80](), [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]()

---

### Cost Tracking and Pricing Information

Each model definition in `models.json` includes `input_cost` and `output_cost` fields measured in dollars per token [packages/components/models.json:1-142](). This enables accurate token and cost tracking during execution. For details, see [Model Registry & Configuration](#4.1).

Sources: [packages/components/models.json:1-142]()

---

## Chat Model Node Architecture

### INode Interface for Model Nodes

All chat model nodes implement the `INode` interface, defining metadata, credential requirements, and the `init` lifecycle method. For example, `Groq_ChatModels` defines its inputs (`modelName`, `temperature`, `maxTokens`, `streaming`) and connects to `groqApi` credentials [packages/components/nodes/chatmodels/Groq/Groq.ts:7-73]().

For deep dives into specific chat implementations, see [Chat Model Implementations](#4.2).

Sources: [packages/components/nodes/chatmodels/Groq/Groq.ts:7-73]()

---

## Embedding Model Implementations

Embedding nodes focus on text vectorization for RAG workflows. They require a `modelName` and provide provider-specific options such as batch sizing and stripping new lines. For example, `BaiduQianfanEmbedding_Embeddings` loads model options via `getModels(MODEL_TYPE.EMBEDDING, 'baiduQianfanEmbeddings')` [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]() and initializes `BaiduQianfanEmbeddings` [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:87-113]().

For details on all embedding integrations, see [Embedding Models](#4.3).

Sources: [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-113]()

---

## Credential Management for AI Models

AI models rely on secure credential retrieval via `getCredentialData` and `getCredentialParam` [packages/components/nodes/chatmodels/Groq/Groq.ts:89-90](). Credentials are mapped to specific node parameters (e.g., `groqApiKey` from `GroqApi` credentials) [packages/components/credentials/GroqApi.credential.ts:1-23]().

```mermaid
graph LR
    [initMethod] --> [getCredentialData]
    [getCredentialData] --> [getCredentialParam]
    [getCredentialParam] -- 1 --> [NodeDataInputs]
    [getCredentialParam] -- 2 --> [DecryptedDBSecret]
    [getCredentialParam] -- 3 --> [process.env.FALLBACK]
```

For complete coverage of encryption, storage, and AWS Secrets Manager integration, see [Credential Management](#4.4).

Sources: [packages/components/nodes/chatmodels/Groq/Groq.ts:89-90](), [packages/components/credentials/GroqApi.credential.ts:1-23]()

---

# Page: Model Registry & Configuration

# Model Registry & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/GroqApi.credential.ts](packages/components/credentials/GroqApi.credential.ts)
- [packages/components/models.json](packages/components/models.json)
- [packages/components/nodes/chatmodels/ChatMistral/ChatMistral_LlamaIndex.ts](packages/components/nodes/chatmodels/ChatMistral/ChatMistral_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/ChatTogetherAI/ChatTogether_LlamaIndex.ts](packages/components/nodes/chatmodels/ChatTogetherAI/ChatTogether_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/Groq/ChatGroq_LlamaIndex.ts](packages/components/nodes/chatmodels/Groq/ChatGroq_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/Groq/Groq.ts](packages/components/nodes/chatmodels/Groq/Groq.ts)
- [packages/components/nodes/chatmodels/Groq/groq.png](packages/components/nodes/chatmodels/Groq/groq.png)
- [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.test.ts](packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.test.ts)
- [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts](packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts)
- [packages/components/nodes/embeddings/BaiduQianfanEmbedding/baiduwenxin.svg](packages/components/nodes/embeddings/BaiduQianfanEmbedding/baiduwenxin.svg)

</details>



This document describes the centralized model registry system that manages AI model metadata, cost tracking, and dynamic model loading across Flowise's 15+ AI provider integrations. The registry enables consistent model configuration, automatic cost calculation, and dynamic UI population for model selection dropdowns.

For information about chat model node implementations and their lifecycle, see [Chat Model Implementations](#4.2). For credential management and encryption, see [Credential Management](#4.4).

---

## Model Registry File Structure

The model registry is centralized in a single JSON file that defines all available models across providers. This file serves as the source of truth for model names, pricing, regional availability, and metadata.

**File Location**: [packages/components/models.json:1-3221]()

The registry is organized by provider and model type, with three main categories:
- **`chat`**: Chat completion models (`ChatOpenAI`, `ChatAnthropic`, `Groq_ChatModels`, etc.)
- **`llm`**: Text completion models (`OpenAI`, `AzureOpenAI`, etc.)
- **`embedding`**: Embedding/vector models (`OpenAIEmbedding`, `BaiduQianfanEmbedding_Embeddings`, etc.)

### Registry Schema Structure

Title: "models.json Data Hierarchy and Code Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        Root["Model Registry File"]
        ChatCat["Chat Models Collection"]
        EmbedCat["Embedding Models Collection"]
    end

    subgraph "Code Entity Space"
        JSONFile["packages/components/models.json"]
        GroqNode["Groq_ChatModels<br/>packages/components/nodes/chatmodels/Groq/Groq.ts"]
        BaiduNode["BaiduQianfanEmbedding_Embeddings<br/>packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts"]
        ModelLoader["getModels()<br/>packages/components/src/modelLoader.ts"]
    end

    Root --> JSONFile
    JSONFile --> ChatCat
    JSONFile --> EmbedCat
    ChatCat --> GroqNode
    EmbedCat --> BaiduNode
    GroqNode --> ModelLoader
    BaiduNode --> ModelLoader
```

**Sources**: [packages/components/models.json:1-3221](), [packages/components/nodes/chatmodels/Groq/Groq.ts:4-78](), [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:3-84]()

### Provider Entry Format

Each provider entry in the registry contains:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Node name matching the implementation (e.g., `'groqChat'`, `'baiduQianfanEmbeddings'`) |
| `models` | array | Yes | Array of model definitions with pricing and metadata |
| `regions` | array | No | Available deployment regions (AWS Bedrock, Google Vertex AI) |

**Example Provider Entry**:
```json
{
  "name": "awsChatBedrock",
  "models": [
    {
      "label": "ai21.jamba-1-5-large-v1:0",
      "name": "ai21.jamba-1-5-large-v1:0",
      "description": "AI21 Jamba 1.5 Large - Text generation",
      "input_cost": 0.000002,
      "output_cost": 0.000008
    }
  ]
}
```

**Sources**: [packages/components/models.json:3-12]()

### Model Definition Format

Each model entry contains pricing and display information:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `label` | string | Yes | Display name shown in UI dropdown |
| `name` | string | Yes | Model identifier passed to provider API |
| `description` | string | No | Model capabilities and use cases |
| `input_cost` | number | Yes | Cost per input token (USD) |
| `output_cost` | number | Yes | Cost per output token (USD) |
| `inference_profile_geos` | array | No | Supported geo-locations for AWS Bedrock inference profiles |
| `stop_sequences` | boolean | No | Indicates if the model supports stop sequences (e.g., for DeepSeek models) |

**Cost Units**: Pricing is specified per token in USD. For example, `input_cost: 0.000002` means $0.000002 per input token or $2.00 per million tokens.

**Sources**: [packages/components/models.json:6-11](), [packages/components/models.json:21-27](), [packages/components/models.json:122-123]()

---

## Dynamic Model Loading System

The model registry integrates with node implementations through the `getModels()` function and `MODEL_TYPE` enum, enabling dynamic population of model selection dropdowns at runtime via `modelLoader.ts`.

### Model Loading Architecture

Title: "Dynamic Model Loading Sequence"
```mermaid
sequenceDiagram
    participant UI as "UI Canvas<br/>ReactFlow"
    participant Node as "Groq_ChatModels<br/>Groq.ts"
    participant Loader as "getModels()<br/>modelLoader.ts"
    participant Registry as "models.json<br/>models.json"
    
    UI->>Node: Call loadMethods.listModels()
    Node->>Loader: getModels(MODEL_TYPE.CHAT, 'groqChat')
    Loader->>Registry: Read and parse models.json
    Registry-->>Loader: Return provider entry
    Loader->>Loader: Filter by MODEL_TYPE and name
    Loader-->>Node: Return INodeOptionsValue[]
    Node-->>UI: Return model options array
```

**Sources**: [packages/components/nodes/chatmodels/Groq/Groq.ts:76-80](), [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]()

### MODEL_TYPE Enum

The `MODEL_TYPE` enum defines categories for model classification used to filter the appropriate section of `models.json`.

```typescript
export enum MODEL_TYPE {
    CHAT = 'chat',
    LLM = 'llm',
    EMBEDDING = 'embedding'
}
```

**Sources**: [packages/components/nodes/chatmodels/Groq/Groq.ts:4-4](), [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:3-3]()

### getModels() and getRegions() Functions

The `modelLoader.ts` utility provides functions to fetch data from the registry:

```typescript
export const getModels = async (
    type: MODEL_TYPE, 
    name: string
): Promise<INodeOptionsValue[]>

export const getRegions = async (
    type: MODEL_TYPE,
    name: string
): Promise<INodeOptionsValue[]>
```

**Usage Pattern in Nodes**:
```typescript
loadMethods = {
    async listModels(): Promise<INodeOptionsValue[]> {
        return await getModels(MODEL_TYPE.CHAT, 'groqChat')
    }
}
```

**Sources**: [packages/components/nodes/chatmodels/Groq/Groq.ts:76-80](), [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]()

---

## Node Integration Pattern

Node implementations follow a consistent pattern for integrating with the model registry through the `loadMethods` property and `asyncOptions` input type.

### Integration Components

Title: "Association of Code Entities to UI Configuration"
```mermaid
graph LR
    subgraph "Node Class Implementation"
        Constructor["Groq_ChatModels constructor()<br/>Groq.ts"]
        LoadMethods["loadMethods.listModels()<br/>Groq.ts"]
        InitMethod["init()<br/>Groq.ts"]
    end
    
    subgraph "Registry Utilities"
        GetModelsFunc["getModels()<br/>modelLoader.ts"]
        RegistryFile["models.json"]
    end
    
    Constructor --> LoadMethods
    LoadMethods --> GetModelsFunc
    GetModelsFunc --> RegistryFile
    LoadMethods --> InitMethod
```

**Sources**: [packages/components/nodes/chatmodels/Groq/Groq.ts:19-103](), [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:18-113]()

### Input Definition with asyncOptions

Model selection inputs use the `asyncOptions` type to trigger dynamic loading:

```typescript
{
    label: 'Model Name',
    name: 'modelName',
    type: 'asyncOptions',
    loadMethod: 'listModels',
    placeholder: 'llama3-70b-8192'
}
```

**Sources**: [packages/components/nodes/chatmodels/Groq/Groq.ts:43-48](), [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:35-40]()

---

## Cost Tracking System

The model registry includes granular cost information for each model, enabling automatic cost calculation and budgeting.

### Cost Data Structure

Each model entry in `models.json` contains two cost fields:

```json
{
    "label": "ai21.jamba-1-5-large-v1:0",
    "name": "ai21.jamba-1-5-large-v1:0",
    "input_cost": 0.000002,
    "output_cost": 0.000008
}
```

**Cost Units**: Pricing is specified per token in USD.

**Sources**: [packages/components/models.json:6-11]()

### Cost Calculation Utility

Cost calculation is performed during execution by leveraging the token usage reported by providers and the costs defined in the registry. This is integrated into the tracing system to provide real-time cost feedback for chatflow executions.

**Sources**: [packages/components/models.json:1-3221]()

---

## Model-Specific Overrides & Behavior

Flowise implements specialized logic to handle provider-specific capabilities such as custom model name overrides, credential mapping, and timeout configurations.

### Custom Model Name Overrides

Embedding and chat models support custom overrides when providers add new models faster than the static registry updates:

```typescript
{
    label: 'Custom Model Name',
    name: 'customModelName',
    type: 'string',
    placeholder: 'Qwen3-Embedding-4B',
    description: 'Custom model name to use. If provided, it will override the selected model.',
    additionalParams: true,
    optional: true
}
```

**Sources**: [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:41-49]()

---

## Environment Variable Fallbacks & Credentials

Credential parameters are dynamically loaded and mapped via credential utility functions linked to nodes like `GroqApi`.

```typescript
const credentialData = await getCredentialData(nodeData.credential ?? '', options)
const groqApiKey = getCredentialParam('groqApiKey', credentialData, nodeData)
```

**Sources**: [packages/components/nodes/chatmodels/Groq/Groq.ts:89-90](), [packages/components/credentials/GroqApi.credential.ts:1-23]()

---

# Page: Chat Model Implementations

# Chat Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/CerebrasApi.credential.ts](packages/components/credentials/CerebrasApi.credential.ts)
- [packages/components/credentials/CloudflareApi.credential.ts](packages/components/credentials/CloudflareApi.credential.ts)
- [packages/components/credentials/GoogleGenerativeAI.credential.ts](packages/components/credentials/GoogleGenerativeAI.credential.ts)
- [packages/components/credentials/LitellmApi.credential.ts](packages/components/credentials/LitellmApi.credential.ts)
- [packages/components/credentials/LocalAIApi.credential.ts](packages/components/credentials/LocalAIApi.credential.ts)
- [packages/components/credentials/MistralApi.credential.ts](packages/components/credentials/MistralApi.credential.ts)
- [packages/components/credentials/OpenRouterApi.credential.ts](packages/components/credentials/OpenRouterApi.credential.ts)
- [packages/components/nodes/chatmodels/AzureChatOpenAI/AzureChatOpenAI.ts](packages/components/nodes/chatmodels/AzureChatOpenAI/AzureChatOpenAI.ts)
- [packages/components/nodes/chatmodels/AzureChatOpenAI/FlowiseAzureChatOpenAI.ts](packages/components/nodes/chatmodels/AzureChatOpenAI/FlowiseAzureChatOpenAI.ts)
- [packages/components/nodes/chatmodels/AzureChatOpenAI/README.md](packages/components/nodes/chatmodels/AzureChatOpenAI/README.md)
- [packages/components/nodes/chatmodels/ChatCerebras/ChatCerebras.ts](packages/components/nodes/chatmodels/ChatCerebras/ChatCerebras.ts)
- [packages/components/nodes/chatmodels/ChatCerebras/cerebras.png](packages/components/nodes/chatmodels/ChatCerebras/cerebras.png)
- [packages/components/nodes/chatmodels/ChatCloudflareWorkersAI/ChatCloudflareWorkersAI.ts](packages/components/nodes/chatmodels/ChatCloudflareWorkersAI/ChatCloudflareWorkersAI.ts)
- [packages/components/nodes/chatmodels/ChatCloudflareWorkersAI/cloudflare.svg](packages/components/nodes/chatmodels/ChatCloudflareWorkersAI/cloudflare.svg)
- [packages/components/nodes/chatmodels/ChatGoogleGenerativeAI/ChatGoogleGenerativeAI.ts](packages/components/nodes/chatmodels/ChatGoogleGenerativeAI/ChatGoogleGenerativeAI.ts)
- [packages/components/nodes/chatmodels/ChatGoogleGenerativeAI/FlowiseChatGoogleGenerativeAI.ts](packages/components/nodes/chatmodels/ChatGoogleGenerativeAI/FlowiseChatGoogleGenerativeAI.ts)
- [packages/components/nodes/chatmodels/ChatHuggingFace/ChatHuggingFace.ts](packages/components/nodes/chatmodels/ChatHuggingFace/ChatHuggingFace.ts)
- [packages/components/nodes/chatmodels/ChatLitellm/ChatLitellm.ts](packages/components/nodes/chatmodels/ChatLitellm/ChatLitellm.ts)
- [packages/components/nodes/chatmodels/ChatLitellm/litellm.jpg](packages/components/nodes/chatmodels/ChatLitellm/litellm.jpg)
- [packages/components/nodes/chatmodels/ChatLocalAI/ChatLocalAI.ts](packages/components/nodes/chatmodels/ChatLocalAI/ChatLocalAI.ts)
- [packages/components/nodes/chatmodels/ChatMistral/ChatMistral.ts](packages/components/nodes/chatmodels/ChatMistral/ChatMistral.ts)
- [packages/components/nodes/chatmodels/ChatNemoGuardrails/ChatNemoGuardrails.ts](packages/components/nodes/chatmodels/ChatNemoGuardrails/ChatNemoGuardrails.ts)
- [packages/components/nodes/chatmodels/ChatNvdiaNIM/ChatNvdiaNIM.ts](packages/components/nodes/chatmodels/ChatNvdiaNIM/ChatNvdiaNIM.ts)
- [packages/components/nodes/chatmodels/ChatOllama/ChatOllama.ts](packages/components/nodes/chatmodels/ChatOllama/ChatOllama.ts)
- [packages/components/nodes/chatmodels/ChatOllama/ChatOllama_LlamaIndex.ts](packages/components/nodes/chatmodels/ChatOllama/ChatOllama_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts](packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts)
- [packages/components/nodes/chatmodels/ChatOpenAICustom/ChatOpenAICustom.ts](packages/components/nodes/chatmodels/ChatOpenAICustom/ChatOpenAICustom.ts)
- [packages/components/nodes/chatmodels/ChatOpenRouter/ChatOpenRouter.ts](packages/components/nodes/chatmodels/ChatOpenRouter/ChatOpenRouter.ts)
- [packages/components/nodes/chatmodels/ChatOpenRouter/FlowiseChatOpenRouter.ts](packages/components/nodes/chatmodels/ChatOpenRouter/FlowiseChatOpenRouter.ts)
- [packages/components/nodes/chatmodels/ChatOpenRouter/openRouter.svg](packages/components/nodes/chatmodels/ChatOpenRouter/openRouter.svg)
- [packages/components/nodes/embeddings/AWSBedrockEmbedding/aws.svg](packages/components/nodes/embeddings/AWSBedrockEmbedding/aws.svg)
- [packages/components/nodes/embeddings/AzureOpenAIEmbedding/AzureOpenAIEmbedding.ts](packages/components/nodes/embeddings/AzureOpenAIEmbedding/AzureOpenAIEmbedding.ts)
- [packages/components/nodes/embeddings/AzureOpenAIEmbedding/README.md](packages/components/nodes/embeddings/AzureOpenAIEmbedding/README.md)
- [packages/components/nodes/embeddings/CohereEmbedding/CohereEmbedding.ts](packages/components/nodes/embeddings/CohereEmbedding/CohereEmbedding.ts)
- [packages/components/nodes/embeddings/LocalAIEmbedding/LocalAIEmbedding.ts](packages/components/nodes/embeddings/LocalAIEmbedding/LocalAIEmbedding.ts)
- [packages/components/nodes/embeddings/LocalAIEmbedding/localai.png](packages/components/nodes/embeddings/LocalAIEmbedding/localai.png)
- [packages/components/nodes/embeddings/MistralEmbedding/MistralEmbedding.ts](packages/components/nodes/embeddings/MistralEmbedding/MistralEmbedding.ts)
- [packages/components/nodes/embeddings/OllamaEmbedding/OllamaEmbedding.ts](packages/components/nodes/embeddings/OllamaEmbedding/OllamaEmbedding.ts)
- [packages/components/nodes/embeddings/OpenAIEmbedding/OpenAIEmbedding.ts](packages/components/nodes/embeddings/OpenAIEmbedding/OpenAIEmbedding.ts)
- [packages/components/nodes/embeddings/OpenAIEmbeddingCustom/OpenAIEmbeddingCustom.ts](packages/components/nodes/embeddings/OpenAIEmbeddingCustom/OpenAIEmbeddingCustom.ts)
- [packages/components/nodes/llms/AWSBedrock/aws.svg](packages/components/nodes/llms/AWSBedrock/aws.svg)
- [packages/components/nodes/llms/Azure OpenAI/AzureOpenAI.ts](packages/components/nodes/llms/Azure OpenAI/AzureOpenAI.ts)
- [packages/components/nodes/llms/Azure OpenAI/README.md](packages/components/nodes/llms/Azure OpenAI/README.md)
- [packages/components/nodes/llms/Cohere/Cohere.ts](packages/components/nodes/llms/Cohere/Cohere.ts)
- [packages/components/nodes/llms/HuggingFaceInference/HuggingFaceInference.ts](packages/components/nodes/llms/HuggingFaceInference/HuggingFaceInference.ts)
- [packages/components/nodes/llms/Ollama/Ollama.ts](packages/components/nodes/llms/Ollama/Ollama.ts)
- [packages/components/nodes/llms/OpenAI/OpenAI.ts](packages/components/nodes/llms/OpenAI/OpenAI.ts)

</details>



This page documents the implementations of chat model nodes in Flowise, covering integrations with LLM providers including OpenAI, Azure OpenAI, Anthropic, Google GenAI/Vertex AI, AWS Bedrock, Mistral, Ollama, HuggingFace, Cerebras, OpenRouter, and others. Each implementation follows the `INode` interface pattern and provides provider-specific configurations while maintaining consistent behavior across the system.

For information about the model registry and loading mechanisms, see [Model Registry & Configuration](packages/components/src/modelLoader.ts) [4.1](). For embedding model implementations, see [Embedding Models](packages/components/nodes/embeddings/OpenAIEmbedding/OpenAIEmbedding.ts) [4.3]().

## Chat Model Architecture

All chat model nodes implement the `INode` interface defined in `packages/components/src/Interface.ts`. The execution engines dynamically load these nodes via `NodesPool`, call their `init` method to instantiate the underlying LangChain chat model, and use them for generation.

**Chat Model Architecture: From Registration to Execution**

```mermaid
graph TB
    subgraph "Registration Layer"
        ModelsJSON["models.json<br/>{chat: [{name, models, regions}]}"]
        ChatOpenAIFile["ChatOpenAI.ts<br/>class ChatOpenAI_ChatModels"]
        ChatGoogleFile["ChatGoogleGenerativeAI.ts<br/>class GoogleGenerativeAI_ChatModels"]
        AzureChatOpenAIFile["AzureChatOpenAI.ts<br/>class AzureChatOpenAI_ChatModels"]
    end
    
    subgraph "INode Interface Contract"
        INodeProps["INodeProperties:<br/>label, name, version<br/>type, icon, category<br/>baseClasses[]"]
        INodeInputs["inputs: INodeParams[]<br/>credential: INodeParams"]
        INodeMethods["init(nodeData, _, options): Promise&lt;any&gt;<br/>loadMethods?: {listModels(), listRegions()}"]
    end
    
    subgraph "Runtime Loading"
        NodesPool["NodesPool.componentNodes<br/>Map&lt;string, INode&gt;"]
        GetNodeData["getNodeFromNodeData(nodeData)<br/>returns INode instance"]
        InitCall["node.init(nodeData, input, options)<br/>returns LangChain model"]
    end
    
    subgraph "LangChain Models"
        ChatOpenAI["ChatOpenAI<br/>from @langchain/openai"]
        ChatGoogle["ChatGoogleGenerativeAI<br/>from FlowiseChatGoogleGenerativeAI"]
        AzureChatOpenAI["AzureChatOpenAI<br/>from @langchain/openai"]
    end
    
    ModelsJSON --> NodesPool
    ChatOpenAIFile -->|implements| INodeProps
    ChatOpenAIFile -->|implements| INodeInputs
    ChatOpenAIFile -->|implements| INodeMethods
    ChatGoogleFile -->|implements| INodeProps
    AzureChatOpenAIFile -->|implements| INodeProps
    
    ChatOpenAIFile --> NodesPool
    ChatGoogleFile --> NodesPool
    AzureChatOpenAIFile --> NodesPool
    
    NodesPool --> GetNodeData
    GetNodeData --> InitCall
    
    InitCall -->|returns| ChatOpenAI
    InitCall -->|returns| ChatGoogle
    InitCall -->|returns| AzureChatOpenAI
```

Sources: [packages/components/src/Interface.ts:140-154](), [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts:9-24](), [packages/components/nodes/chatmodels/ChatGoogleGenerativeAI/ChatGoogleGenerativeAI.ts:11-31](), [packages/components/nodes/chatmodels/AzureChatOpenAI/AzureChatOpenAI.ts:15-42]()

## INode Implementation Pattern

Each chat model node follows a consistent structure. The pattern includes metadata, input parameters, model loading, and initialization.

| Property | Type | Description |
|----------|------|-------------|
| `label` | `string` | Display name in UI (e.g., "OpenAI") |
| `name` | `string` | Internal identifier (e.g., "chatOpenAI") |
| `version` | `number` | Node version for tracking updates |
| `type` | `string` | Type identifier for filtering |
| `category` | `string` | Always "Chat Models" |
| `baseClasses` | `string[]` | Inheritance chain for compatibility [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts:29-29]() |
| `credential` | `INodeParams` | Credential configuration [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts:30-35]() |
| `inputs` | `INodeParams[]` | Parameter definitions (Model, Temperature, etc.) |

**Common Input Parameters:**

```mermaid
graph LR
    subgraph "Core Parameters"
        Model["Model Name<br/>asyncOptions<br/>loadMethod: listModels"]
        Temp["Temperature<br/>number, step 0.1<br/>default: 0.9"]
        Cache["Cache<br/>BaseCache<br/>optional"]
    end
    
    subgraph "Generation Control"
        MaxTokens["Max Tokens<br/>number, step 1<br/>optional"]
        TopP["Top Probability<br/>number, step 0.1<br/>optional"]
        Stream["Streaming<br/>boolean<br/>default: true"]
    end
    
    subgraph "Advanced"
        FreqPenalty["Frequency Penalty<br/>number, step 0.1<br/>additionalParams"]
        PresPenalty["Presence Penalty<br/>number, step 0.1<br/>additionalParams"]
        StopSeq["Stop Sequence<br/>string, rows 4<br/>additionalParams"]
    end
```

Sources: [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts:36-194](), [packages/components/src/Interface.ts:73-108]()

## Provider Implementations

### OpenAI Chat Models

The `ChatOpenAI_ChatModels` class implements OpenAI's GPT models.

- **Reasoning Models:** Uses `isReasoningModelOpenAI(modelName)` [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts:4-4]() to detect o-series and newer reasoning models. For these, `temperature` is often ignored and `reasoningEffort` / `reasoningSummary` are applied [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts:85-136]().
- **Multimodal Support:** `allowImageUploads` [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts:67-74]() enables vision capabilities.
- **Strict Tool Calling:** Introduces `strictToolCalling` which adds the `strict` argument to tool definitions [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts:178-185]().

Sources: [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts:9-210]()

### Azure OpenAI

The `AzureChatOpenAI_ChatModels` class implements Azure-hosted OpenAI models using `FlowiseAzureChatOpenAI` [packages/components/nodes/chatmodels/AzureChatOpenAI/AzureChatOpenAI.ts:1-6]().

- **Configuration:** Requires Azure deployment parameters, instance name, and API version [packages/components/nodes/chatmodels/AzureChatOpenAI/AzureChatOpenAI.ts:9-13]().
- **Reasoning Support:** Includes `reasoning`, `reasoningEffort`, and `reasoningSummary` configurations for Azure-hosted reasoning models [packages/components/nodes/chatmodels/AzureChatOpenAI/AzureChatOpenAI.ts:91-146]().

Sources: [packages/components/nodes/chatmodels/AzureChatOpenAI/AzureChatOpenAI.ts:15-195]()

### Google Generative AI (Gemini)

The `GoogleGenerativeAI_ChatModels` class implements Google's Gemini models with comprehensive multimodal and safety configuration support [packages/components/nodes/chatmodels/ChatGoogleGenerativeAI/ChatGoogleGenerativeAI.ts:11-30]().

- **Safety Settings:** Configurable array of `harmCategory` and `harmBlockThreshold` [packages/components/nodes/chatmodels/ChatGoogleGenerativeAI/ChatGoogleGenerativeAI.ts:152-180]().
- **Thinking Budget & Level:** Parameters to guide reasoning token usage and reasoning effort across Gemini model versions [packages/components/nodes/chatmodels/ChatGoogleGenerativeAI/ChatGoogleGenerativeAI.ts:90-125]().

Sources: [packages/components/nodes/chatmodels/ChatGoogleGenerativeAI/ChatGoogleGenerativeAI.ts:11-170]()

### MistralAI

The `ChatMistral_ChatModels` class implements Mistral large language models using `ChatMistralAI` [packages/components/nodes/chatmodels/ChatMistral/ChatMistral.ts:2-27]().

- **Parameters:** Supports `temperature`, `maxOutputTokens`, `topP`, `randomSeed`, `safeMode`, and `overrideEndpoint` [packages/components/nodes/chatmodels/ChatMistral/ChatMistral.ts:49-108]().

Sources: [packages/components/nodes/chatmodels/ChatMistral/ChatMistral.ts:7-152]()

### Ollama

The `ChatOllama_ChatModels` class enables local chat completion using open-source LLMs via Ollama [packages/components/nodes/chatmodels/ChatOllama/ChatOllama.ts:9-29]().

- **Local Inference:** Configurable `baseUrl` (default `http://localhost:11434`) [packages/components/nodes/chatmodels/ChatOllama/ChatOllama.ts:45-49]().
- **Advanced Controls:** Supports `keepAlive`, `jsonMode`, `mirostat`, and thinking parameters for reasoning models [packages/components/nodes/chatmodels/ChatOllama/ChatOllama.ts:84-153]().

Sources: [packages/components/nodes/chatmodels/ChatOllama/ChatOllama.ts:9-153]()

### HuggingFace

The `ChatHuggingFace_ChatModels` class provides a wrapper around HuggingFace inference endpoints and router models [packages/components/nodes/chatmodels/ChatHuggingFace/ChatHuggingFace.ts:6-26]().

- **Endpoints & Inference:** Supports specifying model identifiers or custom `endpoint` URLs [packages/components/nodes/chatmodels/ChatHuggingFace/ChatHuggingFace.ts:41-56]().

Sources: [packages/components/nodes/chatmodels/ChatHuggingFace/ChatHuggingFace.ts:6-160]()

### LocalAI & NVIDIA NIM

Additional specialized provider nodes include `ChatLocalAI_ChatModels` and `ChatNvdiaNIM_ChatModels`, which extend OpenAI-compatible interfaces to target LocalAI (`llama.cpp`, `gpt4all`) and NVIDIA NIM Inference APIs with custom base paths and API keys [packages/components/nodes/chatmodels/ChatLocalAI/ChatLocalAI.ts:7-27](), [packages/components/nodes/chatmodels/ChatNvdiaNIM/ChatNvdiaNIM.ts:7-27]().

Sources: [packages/components/nodes/chatmodels/ChatLocalAI/ChatLocalAI.ts:7-138](), [packages/components/nodes/chatmodels/ChatNvdiaNIM/ChatNvdiaNIM.ts:7-176]()

## Multimodal and Media Support

Chat models supporting image inputs implement the `IVisionChatModal` interface. The system uses the `IMultiModalOption` interface to configure capabilities.

**Multimodal Configuration Flow**

```mermaid
graph TB
    subgraph "Interface Definitions"
        IMultiModalOption["interface IMultiModalOption {<br/>  image?: Record&lt;string, any&gt;<br/>  audio?: Record&lt;string, any&gt;<br/>}"]
        IVisionChatModal["interface IVisionChatModal {<br/>  multiModalOption: IMultiModalOption<br/>  setMultiModalOption(option): void<br/>}"]
    end
    
    subgraph "Node Input Parameters"
        AllowUploadsInput["allowImageUploads: INodeParams<br/>type: 'boolean'<br/>default: false"]
    end
    
    subgraph "Model Initialization"
        CreateOption["const multiModalOption: IMultiModalOption = {<br/>  image: {<br/>  allowImageUploads: allowImageUploads ?? false<br/>  }<br/>}"]
        SetOption["model.setMultiModalOption(multiModalOption)"]
    end
    
    subgraph "Provider-Specific Conversion"
        GeminiFormat["Gemini: InlineDataPart | FileDataPart<br/>{inlineData: {mimeType, data}}<br/>{fileData: {mimeType, fileUri}}"]
    end
    
    AllowUploadsInput --> CreateOption
    CreateOption --> SetOption
    SetOption --> GeminiFormat
```

Sources: [packages/components/src/Interface.ts:266-269](), [packages/components/nodes/chatmodels/ChatGoogleGenerativeAI/FlowiseChatGoogleGenerativeAI.ts:131-162]()

## Model Registry Integration

Chat model nodes load available models from `packages/components/models.json` using the `getModels()` helper function [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI.ts:6-6]().

Sources: [packages/components/src/modelLoader.ts:1-30]()

---

# Page: Embedding Models

# Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/AWSCredential.credential.ts](packages/components/credentials/AWSCredential.credential.ts)
- [packages/components/credentials/GoogleAuth.credential.ts](packages/components/credentials/GoogleAuth.credential.ts)
- [packages/components/nodes/agentflow/HumanInput/HumanInput.ts](packages/components/nodes/agentflow/HumanInput/HumanInput.ts)
- [packages/components/nodes/chatmodels/AWSBedrock/AWSChatBedrock.ts](packages/components/nodes/chatmodels/AWSBedrock/AWSChatBedrock.ts)
- [packages/components/nodes/chatmodels/AzureChatOpenAI/Azure.svg](packages/components/nodes/chatmodels/AzureChatOpenAI/Azure.svg)
- [packages/components/nodes/chatmodels/ChatAnthropic/ChatAnthropic.ts](packages/components/nodes/chatmodels/ChatAnthropic/ChatAnthropic.ts)
- [packages/components/nodes/chatmodels/ChatGoogleVertexAI/ChatGoogleVertexAI.ts](packages/components/nodes/chatmodels/ChatGoogleVertexAI/ChatGoogleVertexAI.ts)
- [packages/components/nodes/chatmodels/ChatHuggingFace/core.ts](packages/components/nodes/chatmodels/ChatHuggingFace/core.ts)
- [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts](packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts)
- [packages/components/nodes/embeddings/AzureOpenAIEmbedding/Azure.svg](packages/components/nodes/embeddings/AzureOpenAIEmbedding/Azure.svg)
- [packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts](packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts)
- [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts](packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts)
- [packages/components/nodes/embeddings/HuggingFaceInferenceEmbedding/HuggingFaceInferenceEmbedding.ts](packages/components/nodes/embeddings/HuggingFaceInferenceEmbedding/HuggingFaceInferenceEmbedding.ts)
- [packages/components/nodes/embeddings/HuggingFaceInferenceEmbedding/core.ts](packages/components/nodes/embeddings/HuggingFaceInferenceEmbedding/core.ts)
- [packages/components/nodes/llms/AWSBedrock/AWSBedrock.ts](packages/components/nodes/llms/AWSBedrock/AWSBedrock.ts)
- [packages/components/nodes/llms/Azure OpenAI/Azure.svg](packages/components/nodes/llms/Azure OpenAI/Azure.svg)
- [packages/components/nodes/llms/GoogleVertexAI/GoogleVertexAI.ts](packages/components/nodes/llms/GoogleVertexAI/GoogleVertexAI.ts)
- [packages/components/nodes/llms/HuggingFaceInference/core.ts](packages/components/nodes/llms/HuggingFaceInference/core.ts)
- [packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.svg](packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.svg)
- [packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.ts](packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.ts)
- [packages/components/nodes/tools/AWSDynamoDBKVStorage/AWSDynamoDBKVStorage.ts](packages/components/nodes/tools/AWSDynamoDBKVStorage/AWSDynamoDBKVStorage.ts)
- [packages/components/src/anthropicUtils.ts](packages/components/src/anthropicUtils.ts)
- [packages/components/src/awsToolsUtils.ts](packages/components/src/awsToolsUtils.ts)
- [packages/components/src/google-utils.ts](packages/components/src/google-utils.ts)

</details>



This page documents the embedding model implementations in Flowise. Embedding models convert text into numerical vector representations (embeddings) that capture semantic meaning, enabling similarity search and retrieval operations in vector stores. This page covers the architecture of embedding nodes, supported providers, configuration patterns, and the model registry system.

For details on chat models and language models, see [Chat Model Implementations (4.2)](4.2). For credential encryption and management, see [Credential Management (4.4)](4.4).

---

## Overview

Embedding models in Flowise implement the `INode` interface and extend provider-specific base classes from LangChain. All embedding nodes follow a consistent structural and runtime pattern to load model metadata, resolve credentials, and instantiate provider SDK clients.

Typical flow for embedding nodes:
1. Load available models dynamically from metadata registry using utilities like `getModels(MODEL_TYPE.EMBEDDING, providerName)` [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts:85-87]().
2. Read credential data from the database or environment using `getCredentialData()` and `getCredentialParam()` [packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts:98-100]().
3. Instantiate a provider-specific embedding client class configured with relevant parameters like model name, region, batch size, and task types.
4. Provide two core interface execution methods:
   - `embedDocuments(texts: string[])` — converts multiple texts to embeddings.
   - `embedQuery(text: string)` — converts a single query text to its embedding.

Title: Embedding Node Architecture Data Flow
```mermaid
graph TB
    subgraph "EmbeddingNodeArchitecture"
        EN["GoogleVertexAIEmbedding_Embeddings"]
        LM["loadMethods.listModels()"]
        INIT["init(nodeData, _, options)"]
        EMB["VertexAIEmbeddingsWithStripNewLines"]
    end

    subgraph "ExternalSystems"
        Json["models.json"]
        CredDB["Database Credential Entity"]
        ProviderAPI["Provider API Endpoint"]
    end

    subgraph "RuntimeMethods"
        EmbedDocs["embedDocuments(texts)"]
        EmbedQuery["embedQuery(text)"]
    end

    LM -->|"queries"| Json
    INIT -->|"fetches"| CredDB
    EN --> LM
    EN --> INIT
    INIT --> EMB
    EMB --> EmbedDocs
    EMB --> EmbedQuery
    EmbedDocs -->|"HTTP"| ProviderAPI
    EmbedQuery -->|"HTTP"| ProviderAPI
```

Sources: [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts:26-111](), [packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts:97-133]()

---

## Supported Embedding Providers & Node Architecture

Flowise supports multiple embedding model providers, implemented as discrete node classes within the `packages/components/nodes/embeddings/` directory.

| Provider | Node Name | Base Class | Key Features |
| :--- | :--- | :--- | :--- |
| **Azure OpenAI** | `azureOpenAIEmbeddings` | `AzureOpenAIEmbeddings` | Batch size control, timeout, `basepath` override [packages/components/nodes/embeddings/AzureOpenAIEmbedding/AzureOpenAIEmbedding.ts:11-70]() |
| **Google Vertex AI** | `googlevertexaiEmbeddings` | `VertexAIEmbeddings` | Region selection, `stripNewLines` pre-processing [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts:7-111]() |
| **Google Gemini** | `googleGenerativeAiEmbeddings` | `GoogleGenerativeAIEmbeddings` | Task type configuration, API key credential [packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts:3-134]() |
| **AWS Bedrock** | `AWSBedrockEmbeddings` | `BedrockEmbeddings` | Cohere input types, batch size, custom endpoint host [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:8-154]() |
| **HuggingFace** | `huggingFaceInferenceEmbeddings` | `HuggingFaceInferenceEmbeddings` | Inference API, custom endpoints, model name input [packages/components/nodes/embeddings/HuggingFaceInferenceEmbedding/HuggingFaceInferenceEmbedding.ts:5-68]() |
| **OpenAI / Cohere / Ollama / Baidu** | Provider specific | LangChain equivalents | Standard parameter mapping and model loader integration |

Sources: [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts:26-81](), [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:8-115]()

---

## Google Vertex AI & Gemini Embedding Implementations

### Google Vertex AI Embedding
The Google Vertex AI embedding node (`googlevertexaiEmbeddings`) wraps `VertexAIEmbeddings` in a custom subclass `VertexAIEmbeddingsWithStripNewLines` to remove newline characters (`\n`) if `stripNewLines` is enabled, reducing token counts [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts:7-24](). It uses `googleVertexAuth` credentials [packages/components/credentials/GoogleAuth.credential.ts:3-52]() and `buildGoogleCredentials()` to support default GCP environments [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts:47-104]().

### Google Gemini Embedding
The Google Gemini embedding node (`googleGenerativeAiEmbeddings`) utilizes `GoogleGenerativeAIEmbeddings` with support for `TaskType` configurations (`RETRIEVAL_QUERY`, `RETRIEVAL_DOCUMENT`, `SEMANTIC_SIMILARITY`, etc.) [packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts:64-77]() and explicit `googleGenerativeAI` credentials [packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts:47-54]().

Title: GoogleEmbeddingExecutionFlow
```mermaid
graph TD
    subgraph "GoogleEmbeddingExecution"
        NodeInit["GoogleVertexAIEmbedding_Embeddings.init()"]
        BuildCreds["buildGoogleCredentials(nodeData, options)"]
        SubClass["VertexAIEmbeddingsWithStripNewLines"]
        EmbedMethod["embedDocuments(texts) / embedQuery(text)"]
    end

    NodeInit --> BuildCreds
    BuildCreds --> SubClass
    SubClass -->|"stripNewLines == true"| StripLogic["Replace '\\n' with ' '"]
    SubClass --> EmbedMethod
```

Sources: [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts:7-111](), [packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts:7-134](), [packages/components/credentials/GoogleAuth.credential.ts:3-52]()

---

## AWS Bedrock Embedding Implementation

The AWS Bedrock embedding node (`AWSBedrockEmbeddings`) wraps `BedrockEmbeddings` from `@langchain/aws` [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:1-28](). It supports:
- Region selection and model name loading via `listModels()` and `listRegions()` [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:117-124]().
- Cohere input type selection (`search_document`, `search_query`, `classification`, `clustering`) required for Cohere v3+ models [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:67-95]() and [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:135-137]().
- Credential configuration via `getAWSCredentialConfig()` supporting STS AssumeRole and SDK fallback chains [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:150-154]().

Title: AWSBedrockEmbeddingInitialization
```mermaid
graph TD
    subgraph "AWSBedrockEmbeddingInit"
        Node["AWSBedrockEmbedding_Embeddings.init()"]
        CredConfig["getAWSCredentialConfig(nodeData, options, iRegion)"]
        BedrockClient["BedrockEmbeddings"]
    end

    Node --> CredConfig
    CredConfig -->|"credentials & endpointHost"| BedrockClient
    BedrockClient -->|"InvokeModelCommand"| AWSBedrockRuntime["AWS Bedrock Runtime API"]
```

Sources: [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:1-162]()

---

## HuggingFace Inference Embedding Implementation

The HuggingFace inference embedding node (`huggingFaceInferenceEmbeddings`) uses `HuggingFaceInferenceEmbeddings` to connect to HuggingFace models or custom private endpoints [packages/components/nodes/embeddings/HuggingFaceInferenceEmbedding/HuggingFaceInferenceEmbedding.ts:5-68]().
- It accepts `modelName` (defaulting to empty for custom inference endpoints) and `endpoint` URLs [packages/components/nodes/embeddings/HuggingFaceInferenceEmbedding/HuggingFaceInferenceEmbedding.ts:33-48]().
- Resolves API keys via `getCredentialData()` and `getCredentialParam()` [packages/components/nodes/embeddings/HuggingFaceInferenceEmbedding/HuggingFaceInferenceEmbedding.ts:56-57]().

Title: HuggingFaceEmbeddingFlow
```mermaid
graph TD
    subgraph "HuggingFaceEmbeddingRuntime"
        Init["HuggingFaceInferenceEmbedding_Embeddings.init()"]
        GetCreds["getCredentialData() & getCredentialParam()"]
        Client["HuggingFaceInferenceEmbeddings"]
    end

    Init --> GetCreds
    GetCreds -->|"apiKey"| Client
    Client -->|"Inference API Request"| HFCloud["HuggingFace Hub API"]
```

Sources: [packages/components/nodes/embeddings/HuggingFaceInferenceEmbedding/HuggingFaceInferenceEmbedding.ts:1-71]()

---

## Natural Language to Code Entity Space Mapping

Title: EmbeddingModelProviderToCodeMapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Google Vertex AI Embedding"]
        NL2["Google Gemini Embedding"]
        NL3["AWS Bedrock Embedding"]
        NL4["HuggingFace Inference Embedding"]
    end

    subgraph "CodeEntitySpace"
        CE1["GoogleVertexAIEmbedding_Embeddings\n(GoogleVertexAIEmbedding.ts)"]
        CE2["GoogleGenerativeAIEmbedding_Embeddings\n(GoogleGenerativeAIEmbedding.ts)"]
        CE3["AWSBedrockEmbedding_Embeddings\n(AWSBedrockEmbedding.ts)"]
        CE4["HuggingFaceInferenceEmbedding_Embeddings\n(HuggingFaceInferenceEmbedding.ts)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4

    CE1 --> LangChainVertex["VertexAIEmbeddingsWithStripNewLines"]
    CE2 --> LangChainGemini["GoogleGenerativeAIEmbeddingsWithStripNewLines"]
    CE3 --> LangChainBedrock["BedrockEmbeddings"]
    CE4 --> LangChainHF["HuggingFaceInferenceEmbeddings"]
```

Sources: [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts:26-111](), [packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts:26-134](), [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:8-162](), [packages/components/nodes/embeddings/HuggingFaceInferenceEmbedding/HuggingFaceInferenceEmbedding.ts:5-68]()

Title: CredentialAndRegistryResolutionMapping
```mermaid
graph TD
    subgraph "ProviderNodes"
        NodeGoogle["GoogleVertexAIEmbedding_Embeddings"]
        NodeAWS["AWSBedrockEmbedding_Embeddings"]
    end

    subgraph "UtilityFunctions"
        ModelLoader["getModels(MODEL_TYPE.EMBEDDING, name)\n(modelLoader.ts)"]
        GoogleUtils["buildGoogleCredentials()\n(google-utils.ts)"]
        AWSUtils["getAWSCredentialConfig()\n(awsToolsUtils.ts)"]
        CredUtils["getCredentialData() & getCredentialParam()\n(utils.ts)"]
    end

    NodeGoogle --> ModelLoader
    NodeGoogle --> GoogleUtils
    NodeGoogle --> CredUtils
    NodeAWS --> ModelLoader
    NodeAWS --> AWSUtils
```

Sources: [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts:85-103](), [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:117-150]()

---

# Page: Credential Management

# Credential Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/agentflow/package.json](packages/agentflow/package.json)
- [packages/components/package.json](packages/components/package.json)
- [packages/components/src/utils.ts](packages/components/src/utils.ts)
- [packages/observe/package.json](packages/observe/package.json)
- [packages/server/marketplaces/tools/Make Webhook.json](packages/server/marketplaces/tools/Make Webhook.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/src/controllers/credentials/index.ts](packages/server/src/controllers/credentials/index.ts)
- [packages/server/src/index.ts](packages/server/src/index.ts)
- [packages/server/src/routes/credentials/index.ts](packages/server/src/routes/credentials/index.ts)
- [packages/server/src/utils/index.ts](packages/server/src/utils/index.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/views/apikey/APIKeyDialog.jsx](packages/ui/src/views/apikey/APIKeyDialog.jsx)
- [packages/ui/src/views/credentials/AddEditCredentialDialog.jsx](packages/ui/src/views/credentials/AddEditCredentialDialog.jsx)
- [packages/ui/src/views/credentials/CredentialInputHandler.jsx](packages/ui/src/views/credentials/CredentialInputHandler.jsx)
- [packages/ui/src/views/tools/HowToUseFunctionDialog.jsx](packages/ui/src/views/tools/HowToUseFunctionDialog.jsx)
- [packages/ui/src/views/tools/PasteJSONDialog.jsx](packages/ui/src/views/tools/PasteJSONDialog.jsx)
- [packages/ui/src/views/tools/ToolDialog.jsx](packages/ui/src/views/tools/ToolDialog.jsx)
- [packages/ui/src/views/variables/AddEditVariableDialog.jsx](packages/ui/src/views/variables/AddEditVariableDialog.jsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document explains how Flowise manages sensitive credentials such as API keys, authentication tokens, and secrets required by AI providers and tool nodes. It details database storage schemas, AES-256 encryption, AWS Secrets Manager integration, the `getCredentialData` utility, and the full credential lifecycle.

---

## Overview

Flowise provides secure credential management by encrypting sensitive attributes at rest before persisting them to the database. Two primary storage backends are supported:
1. **Local Encryption**: AES-256 encryption backed by an encryption key stored on the filesystem or injected via environment variables.
2. **AWS Secrets Manager**: Centralized secret storage using the `@aws-sdk/client-secrets-manager` SDK.

Credentials are bound to individual workspaces via `workspaceId` fields to enforce multi-tenant isolation. During runtime, execution engines fetch and decrypt credentials on-demand.

Sources: [packages/server/src/utils/index.ts:73-93](), [packages/components/src/utils.ts:31-50]()

---

## Database Schema & Credential Entity

The `Credential` TypeORM entity defines the structure of stored credentials within the database layer.

Title: Credential Entity Schema Diagram
```mermaid
erDiagram
    "Credential" {
        uuid "id" PK
        string "name"
        string "credentialName"
        text "encryptedData"
        timestamp "createdDate"
        timestamp "updatedDate"
        text "workspaceId"
    }
```
Sources: [packages/server/src/utils/index.ts:98-99]()

| Field | Type | Role & Description |
|-------|------|--------------------|
| `id` | UUID | Primary key identifier for the credential record. |
| `name` | string | User-friendly name assigned to the credential instance. |
| `credentialName` | string | Component-specific credential type identifier (e.g., `openAIApi`, `googleVertexAuth`). |
| `encryptedData` | text | AES-256 encrypted payload containing secret properties. |
| `workspaceId` | text | Scoping identifier for multi-tenancy and workspace boundaries. |
| `createdDate` | timestamp | Timestamp when the credential was created. |
| `updatedDate` | timestamp | Timestamp when the credential was last updated. |

Sources: [packages/server/src/utils/index.ts:95-106]()

---

## Encryption Architecture & Storage Backends

### Initialization Flow

During server initialization (`App.initDatabase()`), the encryption client and decryption keys are set up prior to loading execution flows.

Title: Encryption Initialization Flow
```mermaid
sequenceDiagram
    participant App as "App.initDatabase()"
    participant Utils as "utils/index.ts"
    participant SM as "SecretsManagerClient"

    App->>Utils: getEncryptionKey()
    Utils->>Utils: Check FLOWISE_SECRETKEY_OVERWRITE
    Utils->>Utils: Fall back to local file / home directory key
    alt USE_AWS_SECRETS_MANAGER
        Utils->>SM: new SecretsManagerClient(secretManagerConfig)
    end
```
Sources: [packages/server/src/index.ts:107-114](), [packages/server/src/utils/index.ts:75-93]()

### Decryption Mechanism

When a node requires authentication parameters, encrypted payloads are processed using `decryptCredentialData` via `crypto-js` or fetched dynamically from AWS Secrets Manager if configured.

Title: Credential Decryption Sequence
```mermaid
sequenceDiagram
    participant Node as "INode.init()"
    participant Utils as "getCredentialData"
    participant Decrypt as "decryptCredentialData"
    participant DB as "AppDataSource"

    Node->>Utils: getCredentialData(credentialId, options)
    Utils->>DB: findOne(Credential, credentialId)
    DB-->>Utils: Credential Entity
    Utils->>Decrypt: decryptCredentialData(encryptedData)
    alt Local Storage Backend
        Decrypt->>Decrypt: AES.decrypt(encryptedData, key)
    else AWS Secrets Manager Backend
        Decrypt->>SecretsManagerClient: GetSecretValueCommand(secretId)
        SecretsManagerClient-->>Decrypt: Plaintext Secret JSON
    end
    Decrypt-->>Utils: Plain Data Object
    Utils-->>Node: Credential Object
```
Sources: [packages/server/src/utils/index.ts:44-45](), [packages/server/src/utils/index.ts:75-93]()

---

## Credential Lifecycle & Retrieval Utilities

### Lifecycle Operations

The credential lifecycle moves through creation, transformation, persistence, and redaction:
1. **Creation & Transformation**: New credentials are submitted through API routes and processed by `credentialsService`, which transforms inputs into the correct persistence format using `transformToCredentialEntity`.
2. **Retrieval**: `getCredentialById()` retrieves the target entity scoped by `workspaceId`.
3. **Redaction**: When returning credentials to the client UI, sensitive values are replaced with a constant redaction token (`REDACTED_CREDENTIAL_VALUE`) to prevent secret exposure.

Sources: [packages/server/src/utils/index.ts:73](), [packages/server/src/services/credentials/index.ts:13-147]()

---

## Code Entity Reference & Data Flow

The following diagrams map natural language execution paths directly to codebase symbols, services, and entities.

Title: Credential Service to Database Entity Mapping
```mermaid
graph TB
    subgraph "packages/server/src/services/credentials"
        CS["credentialsService"]
        GCA["getAllCredentials()"]
        GCID["getCredentialById()"]
        CC["createCredential()"]
        
        CS --> GCA
        CS --> GCID
        CS --> CC
    end

    subgraph "packages/server/src/database/entities"
        CredEntity["Credential"]
        AppDS["DataSource"]
        
        GCID -- "getRepository" --> AppDS
        CC -- "save" --> AppDS
        AppDS -- "findOneBy" --> CredEntity
    end

    subgraph "packages/server/src/utils"
        DCD["decryptCredentialData()"]
        REDACT["REDACTED_CREDENTIAL_VALUE"]
        
        GCID -- "invokes" --> DCD
        GCA -- "omits payload" --> REDACT
    end
```
Sources: [packages/server/src/services/credentials/index.ts:13-147](), [packages/server/src/database/entities/Credential.ts:1-10](), [packages/server/src/utils/index.ts:73]()

Title: Runtime Credential Flow to Component Nodes
```mermaid
graph LR
    subgraph "Persistence"
        DB[("Credential Table")]
    end

    subgraph "packages/server/src/services/credentials"
        S_GET["getCredentialById()"]
        S_DEC["decryptCredentialData()"]
    end

    subgraph "packages/components/nodes"
        NODE_INIT["INode.init()"]
    end

    DB --> S_GET
    S_GET --> S_DEC
    S_DEC --> NODE_INIT
```
Sources: [packages/server/src/services/credentials/index.ts:130-147]()

---

# Page: Chains & Agent Systems

# Chains & Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts](packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts)
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts](packages/components/nodes/chains/ConversationChain/ConversationChain.ts)
- [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts](packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts)
- [packages/components/nodes/chains/LLMChain/LLMChain.ts](packages/components/nodes/chains/LLMChain/LLMChain.ts)
- [packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts](packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts)
- [packages/components/src/multiModalUtils.ts](packages/components/src/multiModalUtils.ts)

</details>



This document covers Flowise's chain patterns and agent systems, which orchestrate interactions between language models, tools, and memory. Chains provide structured, deterministic flows for LLM interactions, while agents enable dynamic, multi-step reasoning with tool selection. Sequential agent flows extend this with complex conditional branching and state management.

For details on individual chain implementations, see [LLM Chains](#5.1). For traditional agent architectures, see [Conversational Agents](#5.2). For graph-based multi-agent orchestration, see [Sequential Agent Flows](#5.3). For memory persistence, see [Memory Management](#5.4).

## Chain Architecture Overview

Flowise implements two primary orchestration patterns: **chains** (deterministic, LangChain-based) and **agents** (dynamic, tool-using). The newer agentflow system combines both paradigms with graph-based execution.

### Chain vs Agent Execution Models

The following diagram bridges the conceptual "Natural Language Space" (User Input/Intent) to the "Code Entity Space" (specific classes and interfaces).

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["User Query / Prompt"]
    end

    subgraph "Code Entity Space: Chains"
        Input --> LLMChain["LLMChain_Chains.run()"]
        LLMChain --> LC_Chain["LLMChain (langchain/classic)"]
        LC_Chain --> PromptTpl["PromptTemplate / ChatPromptTemplate"]
    end
    
    subgraph "Code Entity Space: Agents"
        Input --> AgentExec["AgentExecutor.invoke()"]
        AgentExec --> ConvAgent["ConversationalAgent_Agents"]
        ConvAgent --> Scratchpad["agent_scratchpad (formatted log)"]
        Scratchpad --> Tools["Tool (langchain/core/tools)"]
        Tools --> Decision{"Action or Final?"}
        Decision -->|"Action"| Tools
        Decision -->|"Final Answer"| Output["Response"]
    end
```
Sources: [packages/components/nodes/chains/LLMChain/LLMChain.ts:22-89](), [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:36-105]()

### Node Category Structure

| Category | Node Type | Execution Model | Primary Class |
|----------|-----------|----------------|---------------|
| **Chains** | `llmChain` | Single LLM call with template | `LLMChain_Chains` [packages/components/nodes/chains/LLMChain/LLMChain.ts:22-25]() |
| | `conversationChain` | Chain with managed memory | `ConversationChain_Chains` [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:33-36]() |
| | `conversationalRetrievalQAChain` | RAG with history rephrasing | `ConversationalRetrievalQAChain_Chains` [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:36-43]() |
| **Agents** | `conversationalAgent` | ReAct loop (Deprecated) | `ConversationalAgent_Agents` [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:36-58]() |

Sources: [packages/components/nodes/chains/LLMChain/LLMChain.ts:22-25](), [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:33-36](), [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:36-43](), [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:36-58]()

## LLM Chains

### LLMChain Implementation

The `LLMChain` class provides the simplest chain pattern: a prompt template combined with an LLM. It supports output parsing, input moderation, and streaming. It is primarily used for deterministic tasks where the prompt structure is known in advance.

- **Variable Resolution:** Maps user `input` to `inputVariables` defined in the prompt [packages/components/nodes/chains/LLMChain/LLMChain.ts:119-123]().
- **Multi-Modal Support:** Uses `addImagesToMessages` to inject base64 images into the prompt if the model supports vision [packages/components/src/multiModalUtils.ts:4-41](), [packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts:4-25]().
- **Output Parsing:** Integrates with `BaseLLMOutputParser` and supports `OutputFixingParser` for automatic error correction [packages/components/nodes/chains/LLMChain/LLMChain.ts:96-103]().

For details, see [LLM Chains](#5.1).

Sources: [packages/components/nodes/chains/LLMChain/LLMChain.ts:91-141](), [packages/components/src/multiModalUtils.ts:4-41](), [packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts:4-25]()

## Conversational Agents

### Agent Execution Lifecycle

Agents use an `AgentExecutor` to manage a loop where the LLM decides which tool to call. Flowise extends the standard LangChain executor with specialized handlers for streaming and artifact tracking.

```mermaid
graph LR
    subgraph "Execution Flow"
        User["User Input"] --> Prep["prepareAgent()"]
        Prep --> Invoke["AgentExecutor.invoke()"]
        Invoke --> Model["BaseChatModel (e.g. ChatOpenAI)"]
        Model --> Decision{"Tool Call?"}
        Decision -->|"Yes"| Tool["Tool.call()"]
        Tool --> Scratchpad["Update Scratchpad"]
        Scratchpad --> Model
        Decision -->|"No"| Final["Final Answer"]
    end

    subgraph "Components"
        Model --- ChatOpenAI["FlowiseChatOpenAI"]
        Tool --- Calculator["Calculator Tool"]
    end
```
Sources: [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:107-140](), [packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts:4-25]()

- **Tool Selection:** Agents accept a list of tools which are converted into model-specific tool calling schemas.
- **Scratchpad:** A temporary memory of the current reasoning chain used to store intermediate agent steps.
- **Detailed Streaming:** Streams intermediate tool steps and thoughts back to the user interface via server-sent events.

For details, see [Conversational Agents](#5.2).

Sources: [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:107-140]()

## Sequential Agent Flows

Sequential agents represent a transition from simple chains to stateful graphs. Unlike traditional agents that loop internally, sequential agents are nodes in a larger graph that can branch and loop based on logic.

- **Conversational Retrieval:** Combines document retrieval with history rephrasing before generating answers or selecting tools [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:82-102]().
- **Rephrase Logic:** Uses specialized prompt templates to transform user queries into standalone context-aware questions.

For details, see [Sequential Agent Flows](#5.3).

Sources: [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:82-102]()

## Memory Management

Memory allows chains and agents to persist state across multiple turns. Flowise supports several memory strategies that integrate directly into execution contexts.

### History Handling
- **`ConversationChain`:** Explicitly adds user and API messages to memory after each chain invocation [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:151-163]().
- **`ConversationalRetrievalQAChain`:** Uses `chat_history` as a variable in rephrase prompts to maintain conversation context during retrieval [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:29-32]().

For details, see [Memory Management](#5.4).

Sources: [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:151-163](), [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:29-32]()

---

# Page: LLM Chains

# LLM Chains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docker/docker-compose-queue-source.yml](docker/docker-compose-queue-source.yml)
- [docker/worker/Dockerfile](docker/worker/Dockerfile)
- [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts](packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts)
- [packages/components/nodes/chains/ApiChain/GETApiChain.ts](packages/components/nodes/chains/ApiChain/GETApiChain.ts)
- [packages/components/nodes/chains/ApiChain/OpenAPIChain.ts](packages/components/nodes/chains/ApiChain/OpenAPIChain.ts)
- [packages/components/nodes/chains/ApiChain/POSTApiChain.ts](packages/components/nodes/chains/ApiChain/POSTApiChain.ts)
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts](packages/components/nodes/chains/ConversationChain/ConversationChain.ts)
- [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts](packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts)
- [packages/components/nodes/chains/LLMChain/LLMChain.ts](packages/components/nodes/chains/LLMChain/LLMChain.ts)
- [packages/components/nodes/chains/MultiPromptChain/MultiPromptChain.ts](packages/components/nodes/chains/MultiPromptChain/MultiPromptChain.ts)
- [packages/components/nodes/chains/MultiRetrievalQAChain/MultiRetrievalQAChain.ts](packages/components/nodes/chains/MultiRetrievalQAChain/MultiRetrievalQAChain.ts)
- [packages/components/nodes/chains/RetrievalQAChain/RetrievalQAChain.ts](packages/components/nodes/chains/RetrievalQAChain/RetrievalQAChain.ts)
- [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts](packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts)
- [packages/components/nodes/chains/VectorDBQAChain/VectorDBQAChain.ts](packages/components/nodes/chains/VectorDBQAChain/VectorDBQAChain.ts)
- [packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts](packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts)
- [packages/components/src/index.ts](packages/components/src/index.ts)
- [packages/components/src/multiModalUtils.ts](packages/components/src/multiModalUtils.ts)
- [packages/components/src/validator.test.ts](packages/components/src/validator.test.ts)
- [packages/components/src/validator.ts](packages/components/src/validator.ts)
- [packages/server/marketplaces/chatflows/SQL DB Chain.json](packages/server/marketplaces/chatflows/SQL DB Chain.json)

</details>



## Purpose and Scope

This document describes the core chain implementations in Flowise for orchestrating LLM interactions. It covers foundational patterns like `LLMChain`, conversational abstractions such as `ConversationChain` and `ConversationalRetrievalQAChain`, and specialized utility chains including `SqlDatabaseChain`, `ApiChain`, and `MultiPromptChain`. These chains provide varying levels of abstraction for prompt engineering, memory management, and data source integration.

For information about agentic workflows that make tool-based decisions, see [Conversational Agents](). For details on memory implementations used by these chains, see [Memory Management]().

Sources:
- [packages/components/nodes/chains/LLMChain/LLMChain.ts:22-43]()
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:33-53]()
- [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:36-56]()

---

## Chain Types Overview

Flowise provides several distinct chain implementations, each serving specific architectural patterns:

| Chain Type | File | Primary Use Case | Framework Pattern |
|------------|------|------------------|-------------------|
| **LLMChain** | [packages/components/nodes/chains/LLMChain/LLMChain.ts]() | Simple prompt-based queries with optional output parsing | `LLMChain` (Classic) |
| **ConversationChain** | [packages/components/nodes/chains/ConversationChain/ConversationChain.ts]() | Multi-turn conversations with memory | `RunnableSequence` |
| **ConversationalRetrievalQAChain** | [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts]() | Document-based Q&A with chat history | `RunnableSequence` |
| **SqlDatabaseChain** | [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts]() | Natural language to SQL generation and execution | `SqlDatabaseChain` |
| **ApiChain / OpenAPIChain** | [packages/components/nodes/chains/ApiChain/OpenAPIChain.ts]() | Automated API calling based on OpenAPI specs | `createOpenAPIChain` |
| **MultiPromptChain** | [packages/components/nodes/chains/MultiPromptChain/MultiPromptChain.ts]() | Router-based selection between multiple prompts | `MultiPromptChain` |

Sources:
- [packages/components/nodes/chains/LLMChain/LLMChain.ts:22-43]()
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:33-53]()
- [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:36-56]()
- [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts:15-34]()
- [packages/components/nodes/chains/ApiChain/OpenAPIChain.ts:10-31]()
- [packages/components/nodes/chains/MultiPromptChain/MultiPromptChain.ts:9-30]()

---

## LLMChain Implementation

### Architecture

`LLMChain` is the fundamental building block for LLM interactions in Flowise. It accepts a language model, a prompt template, and an optional output parser to execute single-turn queries via the `LLMChain_Chains` class [packages/components/nodes/chains/LLMChain/LLMChain.ts:22-29]().

Title: LLMChain_Chains Class Architecture
```mermaid
graph TB
    subgraph "LLMChain_Chains_Class"
        LLMNode["class LLMChain_Chains implements INode"]
        InitMethod["init(nodeData, input, options)"]
        RunMethod["run(nodeData, input, options)"]
    end
    
    subgraph "Input_Parameters"
        Model["nodeData.inputs.model BaseLanguageModel"]
        Prompt["nodeData.inputs.prompt BasePromptTemplate"]
        OutputParser["nodeData.inputs.outputParser BaseLLMOutputParser"]
        Moderation["nodeData.inputs.inputModeration Moderation[]"]
    end
    
    subgraph "Execution_Functions"
        RunPrediction["runPrediction(inputVariables, chain, input, promptValues, options, nodeData)"]
        CheckMod["checkInputs(moderations, input)"]
        InjectParser["injectOutputParser(outputParser, chain, promptValues)"]
        ChainCall["chain.call(options, callbacks)"]
        FormatResp["formatResponse(res.text)"]
    end
    
    Model --> InitMethod
    Prompt --> InitMethod
    OutputParser --> InitMethod
    
    RunMethod --> RunPrediction
    RunPrediction --> CheckMod
    CheckMod --> InjectParser
    InjectParser --> ChainCall
    ChainCall --> FormatResp
```

The `LLMChain_Chains` class implements the `INode` interface [packages/components/src/Interface.ts:10-15](). Its `init` method [packages/components/nodes/chains/LLMChain/LLMChain.ts:91-141]() initializes the `LLMChain` from LangChain, configuring it with the provided language model, prompt, and output parser. The `run` method [packages/components/nodes/chains/LLMChain/LLMChain.ts:143-158]() executes the chain.

Sources:
- [packages/components/nodes/chains/LLMChain/LLMChain.ts:22-89]()
- [packages/components/nodes/chains/LLMChain/LLMChain.ts:91-141]()
- [packages/components/nodes/chains/LLMChain/LLMChain.ts:143-158]()
- [packages/components/src/Interface.ts:10-15]()

### Variable Resolution Patterns

`LLMChain` supports flexible prompt variable handling through three execution patterns in the `runPrediction` function:

1.  **All Variables Provided**: If all `inputVariables` in the prompt have values in `promptValues`, it executes `chain.call(options, callbacks)` [packages/components/nodes/chains/LLMChain/LLMChain.ts:257-267]().
2.  **Single Missing Variable**: If exactly one variable is missing a value, Flowise automatically assigns the user's `input` to that variable before calling the chain [packages/components/nodes/chains/LLMChain/LLMChain.ts:268-283]().
3.  **Direct Input**: If no variables are defined or mapped, it uses `chain.run(input, callbacks)` [packages/components/nodes/chains/LLMChain/LLMChain.ts:287-295]().

Sources:
- [packages/components/nodes/chains/LLMChain/LLMChain.ts:247-295]()

---

## ConversationChain Implementation

### Architecture & RunnableSequence

`ConversationChain` is optimized for multi-turn conversations via `ConversationChain_Chains` [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:33-53](). In version 3.0, it utilizes the `RunnableSequence` pattern to pipeline memory retrieval, prompt formatting, and LLM execution.

Title: ConversationChain RunnableSequence Data Flow
```mermaid
graph LR
    subgraph "RunnableSequence_Pipeline"
        InputMapping["input_chat_history_vars"]
        PromptStep["prepareChatPrompt()"]
        LLMStep["BaseChatModel"]
        ParserStep["StringOutputParser"]
    end
    
    InputMapping --> PromptStep
    PromptStep --> LLMStep
    LLMStep --> ParserStep
```

The `init` method [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:105-108]() calls `prepareChain` to construct the `RunnableSequence`.

The sequence is constructed in the `prepareChain` helper function:
1.  **Input Mapping**: Maps the user input and retrieves chat history from the connected `FlowiseMemory` [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:262-268]().
2.  **Prompt Construction**: `prepareChatPrompt` builds a `ChatPromptTemplate` including a `SystemMessagePromptTemplate`, `MessagesPlaceholder` for history, and `HumanMessagePromptTemplate` [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:171-225]().
3.  **Execution**: The chain is invoked via `chain.invoke({ input }, { callbacks })` [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:146-148]().

Sources:
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:33-53]()
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:105-108]()
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:143-149]()
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:171-225]()
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:260-268]()

---

## ConversationalRetrievalQAChain Implementation

### Two-Stage RAG Pipeline

`ConversationalRetrievalQAChain` implements a complex Retrieval-Augmented Generation (RAG) pipeline using a `RunnableBranch` and `RunnableSequence` within `ConversationalRetrievalQAChain_Chains` [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:36-56]().

Title: ConversationalRetrievalQAChain Two-Stage Logic
```mermaid
graph TB
    subgraph "Stage_1_Question_Rephrasing"
        HistoryCheck["HasChatHistory"]
        Rephrase["CondenseQuestionChain"]
        Direct["UseOriginalQuestion"]
    end
    
    subgraph "Stage_2_Retrieval_and_Response"
        Retriever["VectorStoreRetriever FindDocs"]
        FormatDocs["formatDocs XMLFormat"]
        Synth["ResponseSynthesizerChain"]
    end
    
    HistoryCheck -->|Yes| Rephrase
    HistoryCheck -->|No| Direct
    Rephrase --> Retriever
    Direct --> Retriever
    Retriever --> FormatDocs
    FormatDocs --> Synth
```

The `init` method [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:153-168]() calls `createChain` to build the RAG pipeline.

1.  **Retriever Chain**: Built via `createRetrieverChain`, it uses a `RunnableBranch` to decide whether to condense the question based on `chat_history` length [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:307-331]().
2.  **Document Formatting**: Retrieved documents are transformed into an XML-like structure to provide clear context boundaries for the LLM [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:333-335]().
3.  **Response Synthesis**: The final `answerChain` uses `streamLog` to track the retrieval process (named `FindDocs`) and the generation process simultaneously [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:234-240]().

Sources:
- [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:36-56]()
- [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:153-168]()
- [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:234-240]()
- [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:307-331]()
- [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:333-335]()

---

## Specialized Chains

### SqlDatabaseChain

The `SqlDatabaseChain` enables natural language interaction with relational databases (SQLite, PostgreSQL, MSSQL, MySQL) via `SqlDatabaseChain_Chains` [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts:16-34]().

Title: SqlDatabaseChain Data Flow
```mermaid
graph TD
    UserQuestion["UserQuestion"]
    SqlDatabaseChainNode["SqlDatabaseChain_Chains INode"]
    LLM["BaseLanguageModel"]
    SqlDatabaseWrapper["SqlDatabase DataSource"]
    Database["SQL Database SQLite Postgres MSSQL MySQL"]
    
    UserQuestion --> SqlDatabaseChainNode
    SqlDatabaseChainNode --> LLM
    LLM -->|Generates SQL Query| SqlDatabaseWrapper
    SqlDatabaseWrapper -->|Executes Query| Database
    Database -->|Query Results| SqlDatabaseWrapper
    SqlDatabaseWrapper -->|Results| LLM
    LLM -->|Synthesizes Answer| SqlDatabaseChainNode
    SqlDatabaseChainNode --> FinalAnswer["FinalAnswer"]
```

Its `init` method [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts:135-158]() calls `getSQLDBChain` to set up the chain.

*   **Implementation**: It uses the LangChain `SqlDatabase` utility to wrap a TypeORM `DataSource` [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts:1-6]().
*   **Workflow**:
    1.  LLM receives the user question, database dialect, and `table_info` (schema) [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts:112-123]().
    2.  LLM generates a SQL query.
    3.  The chain executes the SQL query against the database. Queries are restricted to read-only SELECT/WITH statements for security [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts:71-72]().
    4.  LLM synthesizes the final answer based on query results.

Sources:
- [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts:1-10]()
- [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts:16-34]()
- [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts:71-72]()
- [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts:135-158]()

### OpenAPIChain (ApiChain)

The `OpenApiChain_Chains` class implements a chain that automatically selects and calls APIs based on an OpenAPI specification (YAML) [packages/components/nodes/chains/ApiChain/OpenAPIChain.ts:10-31]().

Title: OpenAPIChain Data Flow
```mermaid
graph TD
    UserQuery["UserQuery"]
    OpenApiChainNode["OpenApiChain_Chains INode"]
    YAMLSource["YAML Link or File"]
    LLM["BaseChatModel"]
    OpenAPIChainCreator["createOpenAPIChain"]
    APIEndpoint["External API Endpoint"]
    
    UserQuery --> OpenApiChainNode
    YAMLSource --> OpenApiChainNode
    OpenApiChainNode --> OpenAPIChainCreator
    OpenAPIChainCreator -->|Uses| LLM
    OpenAPIChainCreator -->|Parses| YAMLSource
    OpenAPIChainCreator -->|Calls| APIEndpoint
    APIEndpoint -->|API Response| OpenAPIChainCreator
    OpenAPIChainCreator -->|Formatted Result| OpenApiChainNode
    OpenApiChainNode --> FinalResult["FinalResult"]
```

Its `init` method [packages/components/nodes/chains/ApiChain/OpenAPIChain.ts:70-72]() calls `initChain` to set up the chain.

*   **Logic**: It uses `createOpenAPIChain` to initialize a chain that can parse the spec, identify the correct endpoint, and construct the HTTP request [packages/components/nodes/chains/ApiChain/OpenAPIChain.ts:131-135]().
*   **Input**: Supports both direct YAML links or uploaded YAML files [packages/components/nodes/chains/ApiChain/OpenAPIChain.ts:114-129]().

Sources:
- [packages/components/nodes/chains/ApiChain/OpenAPIChain.ts:10-31]()
- [packages/components/nodes/chains/ApiChain/OpenAPIChain.ts:70-72]()
- [packages/components/nodes/chains/ApiChain/OpenAPIChain.ts:114-136]()

### MultiPromptChain

The `MultiPromptChain` acts as a router. It takes a list of prompt templates and their descriptions, then uses an LLM to determine which prompt is most relevant to the user's input [packages/components/nodes/chains/MultiPromptChain/MultiPromptChain.ts:9-30]().

Title: MultiPromptChain Routing Logic
```mermaid
graph TD
    UserQuery["UserQuery"]
    MultiPromptChainNode["MultiPromptChain_Chains INode"]
    RouterLLM["RouterLLM"]
    PromptRetriever["PromptRetriever PromptsAndDescriptions"]
    Prompt1["PromptTemplate1"]
    Prompt2["PromptTemplate2"]
    PromptN["PromptTemplateN"]
    
    UserQuery --> MultiPromptChainNode
    MultiPromptChainNode --> RouterLLM
    RouterLLM -->|Selects Best Prompt| PromptRetriever
    PromptRetriever --> Prompt1
    PromptRetriever --> Prompt2
    PromptRetriever --> PromptN
    
    Prompt1 -->|Execute| LLM1["LLM with Prompt 1"]
    Prompt2 -->|Execute| LLM2["LLM with Prompt 2"]
    PromptN -->|Execute| LLMN["LLM with Prompt N"]
    
    LLM1 --> Result1["Result1"]
    LLM2 --> Result2["Result2"]
    LLMN --> ResultN["ResultN"]
    
    Result1 --> MultiPromptChainNode
    Result2 --> MultiPromptChainNode
    ResultN --> MultiPromptChainNode
    MultiPromptChainNode --> FinalAnswer["FinalAnswer"]
```

Its `init` method initializes the `MultiPromptChain`.

*   **Configuration**: It requires a `PromptRetriever` list containing names, descriptions, and system messages.
*   **Initialization**: Created using `MultiPromptChain.fromLLMAndPrompts`.

Sources:
- [packages/components/nodes/chains/MultiPromptChain/MultiPromptChain.ts:9-30]()

---

## Common Implementation Patterns

### Input Moderation

Most chains integrate a moderation layer that executes before the LLM call.

Title: Shared Moderation Pattern
```mermaid
graph LR
    User["UserInput"]
    CheckMod["checkInputs(moderations, input)"]
    ChainRun["Chain.run() or Chain.invoke()"]
    Error["streamResponse(ErrorMessage)"]
    
    User --> CheckMod
    CheckMod -->|Pass| ChainRun
    CheckMod -->|Fail| Error
```

This is implemented via the `checkInputs` function from the `Moderation` module [packages/components/nodes/chains/LLMChain/LLMChain.ts:18](). If moderation fails, the chain execution is aborted, and a formatted error is returned [packages/components/nodes/chains/LLMChain/LLMChain.ts:180-191]().

Sources:
- [packages/components/nodes/chains/LLMChain/LLMChain.ts:18]()
- [packages/components/nodes/chains/LLMChain/LLMChain.ts:180-191]()
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:120-131]()

### Multimodal Support

`LLMChain` and `ConversationChain` support vision-capable models (e.g., GPT-4o).

*   **Detection**: Uses `llmSupportsVision(model)` [packages/components/src/multiModalUtils.ts:51-52]() to check if the model is configured for image uploads. This function checks if the model implements `IVisionChatModal` and has `multiModalOption.image.allowImageUploads` set to true.
*   **Processing**: `addImagesToMessages` [packages/components/src/multiModalUtils.ts:4-41]() retrieves images from storage or URLs and converts them to base64 `image_url` message content.
*   **Injection**: Images are injected into the prompt templates before execution [packages/components/nodes/chains/LLMChain/LLMChain.ts:200-245]().

Sources:
- [packages/components/src/Interface.ts:8-15]()
- [packages/components/src/multiModalUtils.ts:4-52]()
- [packages/components/nodes/chains/LLMChain/LLMChain.ts:20]()
- [packages/components/nodes/chains/LLMChain/LLMChain.ts:200-245]()

---

# Page: Conversational Agents

# Conversational Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/PipedreamOAuthApi.credential.ts](packages/components/credentials/PipedreamOAuthApi.credential.ts)
- [packages/components/nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts](packages/components/nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts)
- [packages/components/nodes/agents/ConversationalRetrievalToolAgent/toolAgent.png](packages/components/nodes/agents/ConversationalRetrievalToolAgent/toolAgent.png)
- [packages/components/nodes/agents/LlamaIndexAgents/AnthropicAgent/AnthropicAgent_LlamaIndex.ts](packages/components/nodes/agents/LlamaIndexAgents/AnthropicAgent/AnthropicAgent_LlamaIndex.ts)
- [packages/components/nodes/agents/LlamaIndexAgents/OpenAIToolAgent/OpenAIToolAgent_LlamaIndex.ts](packages/components/nodes/agents/LlamaIndexAgents/OpenAIToolAgent/OpenAIToolAgent_LlamaIndex.ts)
- [packages/components/nodes/agents/OpenAIAssistant/OpenAIAssistant.ts](packages/components/nodes/agents/OpenAIAssistant/OpenAIAssistant.ts)
- [packages/components/nodes/agents/ReActAgentLLM/ReActAgentLLM.ts](packages/components/nodes/agents/ReActAgentLLM/ReActAgentLLM.ts)
- [packages/components/nodes/agents/XMLAgent/XMLAgent.ts](packages/components/nodes/agents/XMLAgent/XMLAgent.ts)
- [packages/components/nodes/tools/MCP/Pipedream/PipedreamMCP.ts](packages/components/nodes/tools/MCP/Pipedream/PipedreamMCP.ts)
- [packages/components/nodes/tools/MCP/Pipedream/pipedream.svg](packages/components/nodes/tools/MCP/Pipedream/pipedream.svg)
- [packages/components/src/agents.ts](packages/components/src/agents.ts)
- [packages/server/marketplaces/chatflows/OpenAI Assistant.json](packages/server/marketplaces/chatflows/OpenAI Assistant.json)
- [packages/server/marketplaces/chatflows/ReAct Agent.json](packages/server/marketplaces/chatflows/ReAct Agent.json)
- [packages/ui/src/ui-component/markdown/MemoizedReactMarkdown.jsx](packages/ui/src/ui-component/markdown/MemoizedReactMarkdown.jsx)

</details>



This document describes the architecture, implementation, and usage of **Conversational Agents** in Flowise. It covers the traditional agent paradigm, focusing on dynamic tool selection, the ReAct pattern, OpenAI Function/Tool agents, and the `AgentExecutor` lifecycle.

---

## Purpose and Scope

Conversational Agents in Flowise are autonomous components that use a chat model (LLM) to interpret user input, select and invoke tools, and maintain conversational context. Unlike standard chains, agents use a reasoning loop to determine which actions to take based on the evolving conversation and available tools.

This document covers:
- The agent node architecture and key code entities.
- ReAct (Reason + Act) pattern and XML agent variants.
- OpenAI Tool/Function calling agents.
- The `AgentExecutor` and `AgentExecutorIterator` mechanisms.
- Tool selection, scratchpad management, and streaming.

Sources: 
- [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:36-105]()
- [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:24-107]()
- [packages/components/src/agents.ts:60-155]()

---

## System Overview

Conversational Agents are implemented as nodes in the Flowise component system. The primary code entity is the `AgentExecutor`, which orchestrates the interaction between a `BaseChatModel`, a set of `Tool` objects, and the conversation `Memory`.

### Key Code Entities

| Entity/Class Name       | File Path                                                                          | Description                                            |
|------------------------|-----------------------------------------------------------------------------------|--------------------------------------------------------|
| `ConversationalAgent_Agents` | [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:36-105]() | Legacy ReAct agent node for chat models.               |
| `ToolAgent_Agents`      | [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:24-107]()                | Modern agent using native LLM tool-calling capabilities.|
| `XMLAgent_Agents`       | [packages/components/nodes/agents/XMLAgent/XMLAgent.ts:50-113]()                  | Agent optimized for XML-based reasoning (e.g., Anthropic Claude).|
| `ConversationalRetrievalToolAgent_Agents` | [packages/components/nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts:27-155]() | Agent combining vector retrieval with function calling.|
| `OpenAIAssistant_Agents`| [packages/components/nodes/agents/OpenAIAssistant/OpenAIAssistant.ts:26-180]()    | Deprecated OpenAI Assistant API agent managing tools and threads.|
| `AgentExecutor`         | [packages/components/src/agents.ts:60-104]()                                     | Custom Flowise agent executor extending LangChain's logic.|
| `AgentExecutorIterator` | [packages/components/src/agents.ts:60-155]()                                     | Iterator for step-by-step execution and streaming of agent actions.|

### Diagram: Agent Entity Space Mapping

This diagram bridges Natural Language concepts to the concrete Code Entities used during execution.

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace
        UserQuery[""User Input / Query""]
        Reasoning[""Agent Reasoning Loop (Thought, Action, Tool Input, Observation)""]
        Observation[""Tool Output / Observation""]
    end

    subgraph CodeEntitySpace
        ConversationalAgent["ConversationalAgent_Agents\n(nodes/agents/ConversationalAgent/ConversationalAgent.ts)"]
        ToolAgent["ToolAgent_Agents\n(nodes/agents/ToolAgent/ToolAgent.ts)"]
        XMLAgent["XMLAgent_Agents\n(nodes/agents/XMLAgent/XMLAgent.ts)"]
        RetrievalToolAgent["ConversationalRetrievalToolAgent_Agents\n(nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts)"]
        OpenAIAssistant["OpenAIAssistant_Agents\n(nodes/agents/OpenAIAssistant/OpenAIAssistant.ts)"]

        Exec["AgentExecutor\n(src/agents.ts)"]
        Iter["AgentExecutorIterator\n(src/agents.ts)"]
        Model["ChatOpenAI\n(nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts)"]
        Tools["DynamicStructuredTool\n(nodes/tools/OpenAPIToolkit/core.ts)"]
        Memory["FlowiseMemory\n(src/Interface.ts)"]
        Handlers["CustomChainHandler\n(src/handler.ts)"]
    end

    UserQuery -->|Input| ConversationalAgent
    UserQuery -->|Input| ToolAgent
    UserQuery -->|Input| XMLAgent
    UserQuery -->|Input| RetrievalToolAgent
    UserQuery -->|Input| OpenAIAssistant
    ConversationalAgent --> Exec
    ToolAgent --> Exec
    XMLAgent --> Exec
    RetrievalToolAgent --> Exec
    OpenAIAssistant --> Exec

    Exec --> Iter
    Iter --> Model
    Model --> Reasoning
    Reasoning --> Tools
    Tools --> Observation
    Observation --> Memory
    Memory --> Exec
    Iter --> Handlers
```

Sources:
- [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:36-105]()
- [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:24-107]()
- [packages/components/nodes/agents/XMLAgent/XMLAgent.ts:50-113]()
- [packages/components/nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts:27-155]()
- [packages/components/nodes/agents/OpenAIAssistant/OpenAIAssistant.ts:26-180]()
- [packages/components/src/agents.ts:60-155]()
- [packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts:4-25]()

---

## Agent Architectures

Flowise supports multiple agent implementation patterns depending on the underlying LLM capabilities and specific use cases.

### 1. ReAct Agent (Conversational Agent)
- Implements the classic ReAct (Reason + Act) pattern for dynamic tool use in chat [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:36-105]().
- Constructs prompts instructing the LLM to iterate through reasoning, action selection, action inputs, and observations.
- Uses an **agent scratchpad**, injected in the prompt as `{agent_scratchpad}`, to maintain the history of thoughts and tool results via `formatLogToString` [packages/components/src/agents.ts:25]().
- Typically uses `ChatConversationalAgent` from LangChain as the core agent wrapper [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:10]().

### 2. OpenAI Tool / Function Agent (ToolAgent)
- Leverages native function-calling capabilities of chat models (e.g., OpenAI's functions API) [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:24-107]().
- Formats conversation with the specialized `formatToOpenAIToolMessages` utility, converting `AgentStep`s to OpenAI function call messages [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:8]().
- Uses `ToolCallingAgentOutputParser` which transforms LLM responses indicating function calls into concrete tool calls [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:19]().
- Supports detailed streaming via `CustomStreamingHandler` when `enableDetailedStreaming` is enabled [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:141-145]().

### 3. XML Agent
- Designed for models that excel at structured XML reasoning (e.g., Anthropic Claude) [packages/components/nodes/agents/XMLAgent/XMLAgent.ts:50-113]().
- Employs explicit XML tags such as `<tool>`, `<tool_input>`, `<observation>`, and `<final_answer>` [packages/components/nodes/agents/XMLAgent/XMLAgent.ts:26-48]().
- Uses `XMLAgentOutputParser` for parsing responses [packages/components/nodes/agents/XMLAgent/XMLAgent.ts:22]().

### 4. Conversational Retrieval Tool Agent
- Combines vector retrieval with tool/agent function calling [packages/components/nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts:27-155]().
- Rephrases user queries to standalone questions using a rephrase prompt [packages/components/nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts:81-90]().
- Uses a `BaseRetriever` to fetch relevant documents [packages/components/nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts:116-119]().

### 5. Deprecated OpenAI Assistant Agent
- Uses OpenAI Assistant API for managing assistants, threads, and runs [packages/components/nodes/agents/OpenAIAssistant/OpenAIAssistant.ts:26-180]().
- Deprecated in favor of `AgentFlow` agents [packages/components/nodes/agents/OpenAIAssistant/OpenAIAssistant.ts:47-48]().

Sources:
- [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:10-105]()
- [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:8-145]()
- [packages/components/nodes/agents/XMLAgent/XMLAgent.ts:22-113]()
- [packages/components/nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts:27-155]()
- [packages/components/nodes/agents/OpenAIAssistant/OpenAIAssistant.ts:26-180]()

---

## AgentExecutor Lifecycle

The `AgentExecutor` class manages the iterative reasoning and execution cycle of an agent.

- Offers an asynchronous iterator via `AgentExecutorIterator` for streaming partial results and incremental responses [packages/components/src/agents.ts:60-155]().
- The execution loop logic:
  1. Construct input prompt with current conversation, system message, and agent scratchpad.
  2. Invoke LLM to generate next action or final answer.
  3. Parse output; if final answer, finish; else, invoke appropriate tool with parsed arguments via `_executeNextStep` [packages/components/src/agents.ts:190-192]().
  4. Capture tool output as observation, append to scratchpad for next iteration via `_processNextStepOutput` [packages/components/src/agents.ts:198-201]().
  5. Repeat until `maxIterations` reached or final answer detected.
- Integrates with `FlowiseMemory` to persist conversation messages and agent steps [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:114]().

### Diagram: Execution Lifecycle & Data Flow

```mermaid
flowchart TD
    Start[""AgentExecutor.invoke()""] --> InitIter[""AgentExecutorIterator.streamIterator()""]
    InitIter --> FirstStep[""AgentExecutorIterator.onFirstStep()""]

    subgraph ReasoningLoop
        NextStep[""_executeNextStep()""]
        ModelInvoke[""LLM.invoke()""]
        Parse[""OutputParser.parse()""]
        Decision{""Is Final Answer?"}
        
        NextStep --> ModelInvoke
        ModelInvoke --> Parse
        Parse --> Decision
    end

    Decision -- ""No (Tool Call)"" --> ToolInvoke[""Tool.call(args)""]
    ToolInvoke --> UpdateScratch[""_processNextStepOutput()""]
    UpdateScratch --> NextStep

    Decision -- ""Yes"" --> Final[""_return()""]
    Final --> MemoryAdd[""memory.addChatMessages()""]
    MemoryAdd --> End[""Return to User""]

    subgraph StreamingEvents
        ModelInvoke -.-> TokenEvent[""sseStreamer.streamTokenEvent""]
        ToolInvoke -.-> ToolEvent[""sseStreamer.streamUsedToolsEvent""]
    end
```

Sources:
- [packages/components/src/agents.ts:60-201]()
- [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:114-180]()

---

## Tool Selection and Agent Scratchpad Mechanism

- Each agent instance is initialized with a set of allowed tools (`Tool[]`).
- Tools encapsulate external capabilities, each exposing a `.call()` method.
- The `AgentExecutor` tracks each interaction as `AgentStep` objects containing action parameters and tool outputs (`observation`).
- These steps populate the **scratchpad** working context string or message array fed back to the LLM [packages/components/src/agents.ts:25]().
- Tool execution errors are formatted via `formatToolError`, appending tool parameters to help debugging [packages/components/src/agents.ts:39-41]().

Sources:
- [packages/components/src/agents.ts:25-41]()

---

## Multi-Modal Support

- Agents using vision-capable chat models (e.g., GPT-4o) can process uploaded images as part of their input.
- The utility `addImagesToMessages` converts uploaded images into base64 URLs and inserts them as message objects (`image_url` type) [packages/components/src/multiModalUtils.ts:4-41]().
- The helper `llmSupportsVision` verifies if the model configuration supports image inputs [packages/components/src/multiModalUtils.ts:51-52]().

Sources:
- [packages/components/src/multiModalUtils.ts:4-52]()

---

## Detailed Streaming and Observability

- The `AgentExecutorIterator` enables streaming intermediate agent reasoning steps, token-level outputs, tool calls, and source documents [packages/components/src/agents.ts:60-155]().
- `CustomChainHandler` streams tokens and final response chunks.
- `CustomStreamingHandler` supports detailed intermediate step streaming [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:143-145]().
- Events include `streamUsedToolsEvent` and `streamSourceDocumentsEvent` [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:164-169]().

Sources:
- [packages/components/src/agents.ts:60-155]()
- [packages/components/nodes/agents/ToolAgent/ToolAgent.ts:141-169]()

---

## Summary Table of Agent Node Types in Flowise

| Node Name                             | Capability                      | Best Use Case / Notes                                         |
|-------------------------------------|--------------------------------|---------------------------------------------------------------|
| **Conversational Agent**             | ReAct/Text-based               | Legacy text-based ReAct loop; supports non-function-calling LLMs [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts]()|
| **Tool Agent**                      | Native Function Calling        | Uses function-calling APIs (OpenAI, Anthropic, etc) [packages/components/nodes/agents/ToolAgent/ToolAgent.ts]()|
| **XML Agent**                      | XML Structured Reasoning       | For XML-output LLMs like Anthropic Claude models [packages/components/nodes/agents/XMLAgent/XMLAgent.ts]()|
| **Conversational Retrieval Tool Agent** | Vector-store Retrieval + Function Calling | For retrieval-augmented tool calling with rephrasing prompt [packages/components/nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts]()|
| **OpenAI Assistant Agent**          | OpenAI Assistant API           | Deprecated; used managed assistant/threads/tools (OpenAI) [packages/components/nodes/agents/OpenAIAssistant/OpenAIAssistant.ts]()|

Sources:
- [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts]()
- [packages/components/nodes/agents/ToolAgent/ToolAgent.ts]()
- [packages/components/nodes/agents/XMLAgent/XMLAgent.ts]()
- [packages/components/nodes/agents/ConversationalRetrievalToolAgent/ConversationalRetrievalToolAgent.ts]()
- [packages/components/nodes/agents/OpenAIAssistant/OpenAIAssistant.ts]()

---

# Page: Sequential Agent Flows

# Sequential Agent Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [packages/components/nodes/agents/ToolAgent/ToolAgent.ts](packages/components/nodes/agents/ToolAgent/ToolAgent.ts)
- [packages/components/nodes/documentloaders/CustomDocumentLoader/CustomDocumentLoader.ts](packages/components/nodes/documentloaders/CustomDocumentLoader/CustomDocumentLoader.ts)
- [packages/components/nodes/multiagents/Supervisor/Supervisor.ts](packages/components/nodes/multiagents/Supervisor/Supervisor.ts)
- [packages/components/nodes/multiagents/Worker/Worker.ts](packages/components/nodes/multiagents/Worker/Worker.ts)
- [packages/components/nodes/retrievers/ExtractMetadataRetriever/ExtractMetadataRetriever.ts](packages/components/nodes/retrievers/ExtractMetadataRetriever/ExtractMetadataRetriever.ts)
- [packages/components/nodes/retrievers/ExtractMetadataRetriever/dynamicMetadataRetriever.svg](packages/components/nodes/retrievers/ExtractMetadataRetriever/dynamicMetadataRetriever.svg)
- [packages/components/nodes/sequentialagents/Agent/Agent.ts](packages/components/nodes/sequentialagents/Agent/Agent.ts)
- [packages/components/nodes/sequentialagents/Condition/Condition.ts](packages/components/nodes/sequentialagents/Condition/Condition.ts)
- [packages/components/nodes/sequentialagents/ConditionAgent/ConditionAgent.ts](packages/components/nodes/sequentialagents/ConditionAgent/ConditionAgent.ts)
- [packages/components/nodes/sequentialagents/CustomFunction/CustomFunction.ts](packages/components/nodes/sequentialagents/CustomFunction/CustomFunction.ts)
- [packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts](packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts)
- [packages/components/nodes/sequentialagents/State/State.ts](packages/components/nodes/sequentialagents/State/State.ts)
- [packages/components/nodes/sequentialagents/ToolNode/ToolNode.ts](packages/components/nodes/sequentialagents/ToolNode/ToolNode.ts)
- [packages/components/nodes/sequentialagents/commonUtils.ts](packages/components/nodes/sequentialagents/commonUtils.ts)
- [packages/components/nodes/tools/CustomTool/CustomTool.ts](packages/components/nodes/tools/CustomTool/CustomTool.ts)
- [packages/components/nodes/tools/CustomTool/core.ts](packages/components/nodes/tools/CustomTool/core.ts)
- [packages/components/nodes/tools/OpenAPIToolkit/OpenAPIToolkit.ts](packages/components/nodes/tools/OpenAPIToolkit/OpenAPIToolkit.ts)
- [packages/components/nodes/tools/OpenAPIToolkit/core.ts](packages/components/nodes/tools/OpenAPIToolkit/core.ts)
- [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts](packages/components/nodes/utilities/CustomFunction/CustomFunction.ts)
- [packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts](packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts)

</details>



## Purpose and Scope

Sequential Agent Flows represent the execution model for Agentflow V2 (marked by `type: 'AGENTFLOW'` in chatflows). They enable stateful, dependency-resolving execution of nodes, differing from the breadth-first traversal in traditional chatflows. This model is built upon **LangGraph** abstractions to support complex multi-agent orchestration involving Supervisor/Worker patterns, conditional branching, and state sharing.

This page delves into the technical implementation of sequential agent nodes, multi-agent orchestration, agent state propagation, ConditionAgent branching logic, and the core utilities shared across agentflow nodes.

---

## Multi-Agent Orchestration Patterns

Flowise supports multi-agent orchestration primarily through:

- **Supervisor/Worker Pattern**
- **Direct Sequential State Transitions**

### Supervisor/Worker Pattern

In this setup, a **Supervisor** node coordinates multiple **Worker** agent nodes orchestrated by a language model. The Supervisor guides the workflow by deciding the next worker to act based on conversation context and its internal prompts.

Title: Supervisor/Worker Orchestration Flow
```mermaid
graph TD
    subgraph "Supervisor Module (packages/components/nodes/multiagents/Supervisor)"
        Supervisor["Supervisor_MultiAgents<br/>(Supervisor.ts)"]
        Router["RouteTool<br/>(StructuredTool)"]
        LLM["BaseChatModel<br/>(Tool Calling)"]
    end

    subgraph "Worker Module (packages/components/nodes/multiagents/Worker)"
        Worker1["Worker_MultiAgents 1"]
        Worker2["Worker_MultiAgents 2"]
    end

    User["User Request"] --> Supervisor
    Supervisor --> LLM
    LLM --> Router
    Router -->|"selects next"| Worker1
    Worker1 -->|"results"| Supervisor
    Supervisor -->|"FINISH"| End["Final Response"]
```

- The **Supervisor** ingests user input and maintains global context [packages/components/nodes/multiagents/Supervisor/Supervisor.ts:106-123]().
- It asks a language model (**LLM**) through a `RouteTool` to output structured JSON instructions deciding which worker to invoke next [packages/components/nodes/multiagents/Supervisor/Supervisor.ts:127-142]().
- The `RouteTool` schema includes `reasoning`, `next` (worker name or FINISH), and `instructions` for the sub-task [packages/components/nodes/multiagents/Supervisor/Supervisor.ts:136-142]().

**Sources:**
- [packages/components/nodes/multiagents/Supervisor/Supervisor.ts:28-48]()
- [packages/components/nodes/multiagents/Supervisor/Supervisor.ts:127-142]()

### Sequential Agent Node (LangGraph-based)

The `Agent_SeqAgents` class embodies an individual stateful agent node within a LangGraph execution. It integrates LLMs, tool invocations, and state management in a unified runtime [packages/components/nodes/sequentialagents/Agent/Agent.ts:198-221]().

Key features:
- Stateful conversation history across invocations.
- Supports tool use with approval prompts [packages/components/nodes/sequentialagents/Agent/Agent.ts:56-56]().
- Allows custom output transformation via JavaScript [packages/components/nodes/sequentialagents/Agent/Agent.ts:59-75]().
- Interfaces for input/output nodes from the LangGraph execution engine [packages/components/nodes/sequentialagents/Agent/Agent.ts:53-53]().

**Sources:**
- [packages/components/nodes/sequentialagents/Agent/Agent.ts:198-221]()
- [packages/components/nodes/sequentialagents/Agent/Agent.ts:53-53]()

---

## Agent State Management

State is central to sequential agent flows, enabling agents to share context and coordinate complex tasks over multiple steps.

### State Definition and Updates

- State is declared at the `START` node via the `State_SeqAgents` node [packages/components/nodes/sequentialagents/State/State.ts:1-53]().
- The `State` node supports two operation types: **Replace** (overwrites value) and **Append** (concatenates to array) [packages/components/nodes/sequentialagents/State/State.ts:17-28]().
- Agents can update state by running customizable JavaScript functions after execution, returning a key-value JSON object [packages/components/nodes/sequentialagents/Agent/Agent.ts:59-72]().

Key implementation notes:

| Feature | Description | Code Location |
|---------|-------------|---------------|
| Access via `$flow.state` | Nodes/codes access current state to use in prompts or code | [packages/components/nodes/sequentialagents/Agent/Agent.ts:101-106]() |
| Update via returned object | Custom JS returns an object to merge with state | [packages/components/nodes/sequentialagents/Agent/Agent.ts:67-72]() |
| Output transformations | JS can transform agent output (`$flow.output`) to update specific state keys | [packages/components/nodes/sequentialagents/Agent/Agent.ts:74-99]() |
| State merger | Updates merge with existing values using `value` and `default` functions | [packages/components/nodes/sequentialagents/State/State.ts:6-15]() |

**Sources:**
- [packages/components/nodes/sequentialagents/State/State.ts:1-53]()
- [packages/components/nodes/sequentialagents/Agent/Agent.ts:59-110]()
- [packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts:42-140]()

### Variable Resolution in State

Before execution, state variables and references to previous message outputs are resolved using `transformObjectPropertyToFunction` [packages/components/nodes/sequentialagents/commonUtils.ts:81-126]().

- It substitutes JSON keys with functions that dynamically pull values from current state or message history.
- It handles complex nested references and selects last message outputs via `[-1]` style indices using `customGet` [packages/components/nodes/sequentialagents/commonUtils.ts:138-166]().

**Sources:**
- [packages/components/nodes/sequentialagents/commonUtils.ts:81-126]()
- [packages/components/nodes/sequentialagents/commonUtils.ts:138-166]()

---

## Conditional Branching and Routing

Sequential flows support runtime branching using the `ConditionAgent` and `Condition` nodes by evaluating custom conditions.

### Condition Evaluation Logic

The utility function `checkCondition` encapsulates the logic for comparing inputs with provided conditions [packages/components/nodes/sequentialagents/commonUtils.ts:15-79]().

Title: Condition Evaluation Engine
```mermaid
graph LR
    subgraph "commonUtils.ts (Condition Logic)"
        Check["checkCondition(input, condition, value)"]
    end

    subgraph "Supported Condition Types"
        StringCond["String: Contains, Not Contains, Start With, End With, Is, Is Not, Is Empty, Is Not Empty"]
        NumericCond["Numeric: Greater Than, Less Than, Equal To, Not Equal To, Greater or Equal, Less or Equal"]
    end

    Check --> StringCond
    Check --> NumericCond
```

**Sources:**
- [packages/components/nodes/sequentialagents/commonUtils.ts:15-79]()

### Condition Agent (Agentflow)

The `ConditionAgent_Agentflow` utilizes a chat model to split flows based on dynamic "Scenarios" [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts:12-32]().
- It takes a set of defined scenarios and uses an LLM to find the best match index via `findBestScenarioIndex` [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts:7-7]().
- It supports memory types like `allMessages`, `windowSize`, and `conversationSummary` [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts:93-123]().

**Sources:**
- [packages/components/nodes/sequentialagents/commonUtils.ts:15-79]()
- [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts:12-32]()
- [packages/components/nodes/agentflow/ConditionAgent/ConditionAgent.ts:62-83]()

---

## Shared Utilities (`commonUtils.ts`)

The `commonUtils.ts` module contains shared helper functions critical for sequential flow operations:

| Function | Description |
| -------- | ----------- |
| `customGet` | Safely accesses nested properties with support for negative indices (`[-1]`) [packages/components/nodes/sequentialagents/commonUtils.ts:138-166]() |
| `processImageMessage` | Checks if LLM supports vision and processes multi-modal inputs [packages/components/nodes/sequentialagents/commonUtils.ts:128-136]() |
| `transformObjectPropertyToFunction` | Resolves `$flow.state` and node output references into getter functions [packages/components/nodes/sequentialagents/commonUtils.ts:81-126]() |
| `checkCondition` | Core logic for string and numeric comparisons in routing nodes [packages/components/nodes/sequentialagents/commonUtils.ts:15-79]() |

**Sources:**
- [packages/components/nodes/sequentialagents/commonUtils.ts:1-166]()

---

## Code Entity Mapping

The following diagram bridges the high-level sequential flow concepts to their concrete class implementations and utility dependencies.

Title: Sequential Flow Entity Relationships
```mermaid
classDiagram
    class INode {
        <<interface>>
        init(nodeData, input, options)
        run(nodeData, input, options)
    }

    class Agent_SeqAgents {
        +init()
        +run()
    }
    INode <|-- Agent_SeqAgents

    class State_SeqAgents {
        +init()
    }
    INode <|-- State_SeqAgents

    class Supervisor_MultiAgents {
        +init()
    }
    INode <|-- Supervisor_MultiAgents

    class commonUtils {
        +checkCondition()
        +customGet()
        +transformObjectPropertyToFunction()
        +processImageMessage()
    }

    Agent_SeqAgents ..> commonUtils : "resolves state & history"
    State_SeqAgents ..> commonUtils : "initializes state schema"
    Supervisor_MultiAgents ..> commonUtils : "processes multi-modal input"
    
    class DynamicStructuredTool {
        +call(arg, config)
        +setVariables(vars)
    }
    
    Agent_SeqAgents --> DynamicStructuredTool : "invokes tools"
```

**Sources:**
- [packages/components/nodes/sequentialagents/Agent/Agent.ts:198-210]()
- [packages/components/nodes/sequentialagents/State/State.ts:31-52]()
- [packages/components/nodes/multiagents/Supervisor/Supervisor.ts:28-48]()
- [packages/components/nodes/sequentialagents/commonUtils.ts:1-13]()
- [packages/components/nodes/tools/CustomTool/core.ts:32-35]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/memory/BufferMemory/BufferMemory.ts](packages/components/nodes/memory/BufferMemory/BufferMemory.ts)
- [packages/components/nodes/memory/BufferWindowMemory/BufferWindowMemory.ts](packages/components/nodes/memory/BufferWindowMemory/BufferWindowMemory.ts)
- [packages/components/nodes/memory/ConversationSummaryBufferMemory/ConversationSummaryBufferMemory.ts](packages/components/nodes/memory/ConversationSummaryBufferMemory/ConversationSummaryBufferMemory.ts)
- [packages/components/nodes/memory/ConversationSummaryMemory/ConversationSummaryMemory.ts](packages/components/nodes/memory/ConversationSummaryMemory/ConversationSummaryMemory.ts)
- [packages/components/nodes/memory/DynamoDb/DynamoDb.ts](packages/components/nodes/memory/DynamoDb/DynamoDb.ts)
- [packages/components/nodes/memory/MongoDBMemory/MongoDBMemory.ts](packages/components/nodes/memory/MongoDBMemory/MongoDBMemory.ts)
- [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts](packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts)
- [packages/components/nodes/memory/UpstashRedisBackedChatMemory/UpstashRedisBackedChatMemory.ts](packages/components/nodes/memory/UpstashRedisBackedChatMemory/UpstashRedisBackedChatMemory.ts)
- [packages/components/nodes/memory/ZepMemory/ZepMemory.ts](packages/components/nodes/memory/ZepMemory/ZepMemory.ts)
- [packages/components/nodes/vectorstores/MongoDBAtlas/MongoDBAtlas.ts](packages/components/nodes/vectorstores/MongoDBAtlas/MongoDBAtlas.ts)
- [packages/server/src/controllers/chat-messages/index.ts](packages/server/src/controllers/chat-messages/index.ts)
- [packages/server/src/controllers/stats/index.ts](packages/server/src/controllers/stats/index.ts)
- [packages/server/src/services/chat-messages/index.ts](packages/server/src/services/chat-messages/index.ts)
- [packages/server/src/services/stats/index.test.ts](packages/server/src/services/stats/index.test.ts)
- [packages/server/src/services/stats/index.ts](packages/server/src/services/stats/index.ts)
- [packages/server/src/utils/getChatMessage.ts](packages/server/src/utils/getChatMessage.ts)

</details>



## Purpose and Scope

This document covers Flowise's memory management system, enabling chat models, agents, and chains to maintain conversation context across multiple turns. Memory management handles the retrieval, formatting, storage, and lifecycle of chat messages throughout workflow execution. Flowise extends standard LangChain memory components with the `FlowiseMemory` base class to provide deep integration with the Flowise database and external providers including Redis, MongoDB, DynamoDB, Upstash, and Zep.

Sources: [packages/components/src/Interface.ts:19-26](), [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:123-137]()

---

## Memory Architecture Overview

Flowise implements a multi-layered memory system that operates across both traditional chatflows and agentflows, offering flexible strategies to manage conversation history based on use case requirements and token constraints.

**Memory System Hierarchy**
```mermaid
graph TB
    subgraph "MemoryAbstractionLayer"
        FlowiseMemory["FlowiseMemory"]
        BaseMemory["BaseMemory"]
        FlowiseMemory -.-> |"extends"| BaseMemory
    end
    
    subgraph "MemoryImplementations"
        BufferMemory["BufferMemory"]
        ConvSummary["ConversationSummaryMemory"]
        ConvSummaryBuffer["ConversationSummaryBufferMemory"]
        WindowBuffer["BufferWindowMemory"]
    end
    
    subgraph "ExternalProviders"
        Redis["RedisBackedChatMemory"]
        Mongo["MongoDBAtlasChatMemory"]
        Dynamo["DynamoDBChatMemory"]
        Upstash["UpstashRedisBackedChatMemory"]
        Zep["ZepMemory"]
    end
    
    subgraph "MemoryConsumers"
        ConvChain["ConversationChain"]
        ConvAgent["ConversationalAgent"]
        LLMChain["LLMChain"]
        ConvRetQA["ConversationalRetrievalQAChain"]
    end
    
    FlowiseMemory --> BufferMemory
    FlowiseMemory --> ConvSummary
    FlowiseMemory --> Redis
    FlowiseMemory --> Mongo
    
    ConvChain --> FlowiseMemory
    ConvAgent --> FlowiseMemory
    LLMChain --> FlowiseMemory
    ConvRetQA --> FlowiseMemory
```
Sources: [packages/components/src/Interface.ts:19-26](), [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:123-137](), [packages/components/nodes/memory/ZepMemory/ZepMemory.ts:144-152]()

---

## Memory Types and Strategies

Flowise supports several memory strategies targeting different conversation storage and retrieval needs. These are selectable in chatflows as nodes and, in agentflows, configured per agent or model.

| Memory Type           | Strategy                                                  | Node Class Name                            | Key Configuration                                     |
|-----------------------|-----------------------------------------------------------|-------------------------------------------|-------------------------------------------------------|
| **allMessages**         | Retrieve the full persistent message history from DB      | `FlowiseMemory`-derived nodes              | No window size, loads entire conversation             |
| **windowSize**          | Sliding window of last K back-and-forth messages         | `BufferWindowMemory`                       | `k` or `windowSize` as number of messages             |
| **conversationSummary** | Summarizes entire conversation to condensed text via LLM  | `ConversationSummaryMemory`                 | `model`: language model to generate summary           |
| **summaryBuffer**       | Hybrid: recent raw messages + summarized older history    | `ConversationSummaryBufferMemory`           | `maxTokenLimit` to control token count balance        |

Sources: [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:68-75](), [packages/components/nodes/memory/ZepMemory/ZepMemory.ts:60-66]()

---

## FlowiseMemory Base Class and Implementations

The `FlowiseMemory` abstract base class extends LangChain's memory interface to integrate various persistence backends, defining the contract for fetching and adding chat messages.

**Memory Class Structure**
```mermaid
classDiagram
    class FlowiseMemory {
        +string sessionId
        +string memoryKey
        +constructor(fields)
        +abstract getChatMessages()
        +abstract addChatMessages()
    }
    class MemoryMethods {
        <<interface>>
        +getChatMessages()
        +addChatMessages()
    }
    class BufferMemoryExtended {
        +RedisOptions redisOptions
        +number? windowSize
        +getChatMessages()
        +addChatMessages()
    }
    class ZepMemoryExtended {
        +ZepMemory integration
        +getChatMessages()
        +addChatMessages()
    }
    FlowiseMemory <|-- BufferMemoryExtended
    FlowiseMemory <|-- ZepMemoryExtended
    MemoryMethods <|.. BufferMemoryExtended
    MemoryMethods <|.. ZepMemoryExtended
```

Sources: [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:123-137](), [packages/components/nodes/memory/MongoDBMemory/MongoDBMemory.ts:117-132](), [packages/components/nodes/memory/DynamoDb/DynamoDb.ts:166-183](), [packages/components/nodes/memory/ZepMemory/ZepMemory.ts:144-152]()

---

## External Memory Providers

### Redis Backed Chat Memory
- Uses `ioredis` client [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:1]().
- Stores messages as a Redis List keyed by `sessionId` [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:169]().
- Supports `sessionTTL` for expiration and `windowSize` for retrieval slicing [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:53-74]().
- `withRedisClient` ensures connection management per operation [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:139-160]().

### Upstash Redis-Backed Chat Memory
- Uses `@upstash/redis` REST client [packages/components/nodes/memory/UpstashRedisBackedChatMemory/UpstashRedisBackedChatMemory.ts:1-96]().
- Integrates `UpstashRedisChatMessageHistory` with session TTL support [packages/components/nodes/memory/UpstashRedisBackedChatMemory/UpstashRedisBackedChatMemory.ts:98-102]().
- Implements `getChatMessages` and `addChatMessages` using REST commands [packages/components/nodes/memory/UpstashRedisBackedChatMemory/UpstashRedisBackedChatMemory.ts:137-175]().

### MongoDB Atlas Chat Memory
- Uses `MongoClient` from the native driver [packages/components/nodes/memory/MongoDBMemory/MongoDBMemory.ts:1]().
- Stores conversation history as a document per `sessionId` with a `messages` array [packages/components/nodes/memory/MongoDBMemory/MongoDBMemory.ts:143-144]().
- Appends new messages using `$push` with `upsert: true` [packages/components/nodes/memory/MongoDBMemory/MongoDBMemory.ts:168-174]().

### DynamoDB Chat Memory
- Uses AWS SDK `DynamoDBClient` and LangChain's `DynamoDBChatMessageHistory` [packages/components/nodes/memory/DynamoDb/DynamoDb.ts:2-12]().
- Stores history in a DynamoDB table under a specified `partitionKey` [packages/components/nodes/memory/DynamoDb/DynamoDb.ts:121-126]().
- Implements `addNewMessage` using `UpdateItemCommand` to manage message lists [packages/components/nodes/memory/DynamoDb/DynamoDb.ts:205-220]().

### Zep Memory
- Integrates with the Zep server for long-term memory and auto-summarization [packages/components/nodes/memory/ZepMemory/ZepMemory.ts:32]().
- Supports JWT via `apiKey` credentials [packages/components/nodes/memory/ZepMemory/ZepMemory.ts:39-40]().
- Overrides `loadMemoryVariables` to support `lastN` (k) message retrieval [packages/components/nodes/memory/ZepMemory/ZepMemory.ts:154-159]().

Sources: [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:1-160](), [packages/components/nodes/memory/UpstashRedisBackedChatMemory/UpstashRedisBackedChatMemory.ts:93-175](), [packages/components/nodes/memory/MongoDBMemory/MongoDBMemory.ts:139-174](), [packages/components/nodes/memory/DynamoDb/DynamoDb.ts:121-126](), [packages/components/nodes/memory/ZepMemory/ZepMemory.ts:154-159]()

---

## Chat History Handling

### Retrieval Lifecycle
When a chain runs:
1. Memory is initialized with a `sessionId` [packages/components/nodes/memory/BufferWindowMemory/BufferWindowMemory.ts:64-73]().
2. During execution, `getChatMessages` fetches data from the backend storage [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:162-171]().
3. Messages are ordered chronologically and mapped to `BaseMessage` or `IMessage` [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:170-171]().

### Storage Lifecycle & Server Services
- Server endpoints in `packages/server/src/controllers/chat-messages/index.ts` and services in `packages/server/src/services/chat-messages/index.ts` handle historical message persistence, pagination, and feedback management [packages/server/src/services/chat-messages/index.ts:16-62]().
- Messages are saved via `utilAddChatMessage` or backend-specific `addChatMessages` methods [packages/server/src/services/chat-messages/index.ts:16-19](), [packages/components/nodes/memory/MongoDBMemory/MongoDBMemory.ts:154-175]().

**Data Flow Sequence**
```mermaid
sequenceDiagram
    participant Chain as ConversationChain
    participant Memory as FlowiseMemory
    participant Storage as External Storage
    
    Chain->>Chain: "LLM generates response"
    Chain->>Memory: "addChatMessages(msgArray, sessionId)"
    Memory->>Memory: "Map text to Human/AIMessage"
    Memory->>Storage: "Persist messages (LPUSH / UpdateItem)"
```
Sources: [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:151-163](), [packages/server/src/services/chat-messages/index.ts:16-26]()

---

## Natural Language to Code Entity Mapping

**Concept Mapping Diagram 1**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ConversationHistory["Conversation History"]
        SessionID["Session ID Parameter"]
        HistorySummarization["History Summarization"]
    end

    subgraph "CodeEntitySpace"
        FlowiseMemoryNode["FlowiseMemory"]
        RedisNode["RedisBackedChatMemory"]
        SummaryNode["ConversationSummaryMemory"]
        ChainMemory["ConversationChain"]
    end

    ConversationHistory --> FlowiseMemoryNode
    SessionID --> FlowiseMemoryNode
    HistorySummarization --> SummaryNode
    FlowiseMemoryNode --> ChainMemory
```
Sources: [packages/components/src/Interface.ts:123-137](), [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:61-64]()

**Concept Mapping Diagram 2**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ExternalDatabase["External DB / Cache"]
        SlidingWindow["Sliding Window Buffer"]
        ChatMessagesAPI["Chat Messages REST API"]
    end

    subgraph "CodeEntitySpace"
        MongoClass["MongoDBAtlasChatMemory"]
        RedisClass["RedisBackedChatMemory"]
        WindowMemoryClass["BufferWindowMemory"]
        ChatMsgService["chatMessagesService"]
    end

    ExternalDatabase --> MongoClass
    ExternalDatabase --> RedisClass
    SlidingWindow --> WindowMemoryClass
    ChatMessagesAPI --> ChatMsgService
```
Sources: [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:123-137](), [packages/components/nodes/memory/MongoDBMemory/MongoDBMemory.ts:117-132](), [packages/server/src/services/chat-messages/index.ts:29-68]()

---

# Conclusion

Flowise memory management provides a robust abstraction over LangChain memory, allowing workflows to maintain state across disparate backends. By implementing the `FlowiseMemory` class, developers ensure consistent chat history handling across local databases, Redis, Upstash, MongoDB, DynamoDB, and Zep.

Sources: [packages/components/nodes/memory/RedisBackedChatMemory/RedisBackedChatMemory.ts:1-181](), [packages/components/nodes/memory/UpstashRedisBackedChatMemory/UpstashRedisBackedChatMemory.ts:1-186](), [packages/components/nodes/memory/MongoDBMemory/MongoDBMemory.ts:1-207](), [packages/components/nodes/memory/DynamoDb/DynamoDb.ts:1-220](), [packages/components/nodes/memory/ZepMemory/ZepMemory.ts:1-198]()

---

# Page: Tools & Custom Code

# Tools & Custom Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/agents/ToolAgent/ToolAgent.ts](packages/components/nodes/agents/ToolAgent/ToolAgent.ts)
- [packages/components/nodes/documentloaders/CustomDocumentLoader/CustomDocumentLoader.ts](packages/components/nodes/documentloaders/CustomDocumentLoader/CustomDocumentLoader.ts)
- [packages/components/nodes/sequentialagents/Agent/Agent.ts](packages/components/nodes/sequentialagents/Agent/Agent.ts)
- [packages/components/nodes/sequentialagents/Condition/Condition.ts](packages/components/nodes/sequentialagents/Condition/Condition.ts)
- [packages/components/nodes/sequentialagents/ConditionAgent/ConditionAgent.ts](packages/components/nodes/sequentialagents/ConditionAgent/ConditionAgent.ts)
- [packages/components/nodes/sequentialagents/CustomFunction/CustomFunction.ts](packages/components/nodes/sequentialagents/CustomFunction/CustomFunction.ts)
- [packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts](packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts)
- [packages/components/nodes/sequentialagents/State/State.ts](packages/components/nodes/sequentialagents/State/State.ts)
- [packages/components/nodes/sequentialagents/ToolNode/ToolNode.ts](packages/components/nodes/sequentialagents/ToolNode/ToolNode.ts)
- [packages/components/nodes/sequentialagents/commonUtils.ts](packages/components/nodes/sequentialagents/commonUtils.ts)
- [packages/components/nodes/tools/CustomTool/CustomTool.ts](packages/components/nodes/tools/CustomTool/CustomTool.ts)
- [packages/components/nodes/tools/CustomTool/core.ts](packages/components/nodes/tools/CustomTool/core.ts)
- [packages/components/nodes/tools/OpenAPIToolkit/OpenAPIToolkit.ts](packages/components/nodes/tools/OpenAPIToolkit/OpenAPIToolkit.ts)
- [packages/components/nodes/tools/OpenAPIToolkit/core.ts](packages/components/nodes/tools/OpenAPIToolkit/core.ts)
- [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts](packages/components/nodes/utilities/CustomFunction/CustomFunction.ts)
- [packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts](packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts)

</details>



This page documents the tool system and custom code execution capabilities in Flowise. It covers how tools are defined, invoked by agents, and how custom JavaScript and Python code can be securely executed within the system. For deep technical details on specific tool and code subsystems, see the child pages linked below.

---

## Overview

Flowise provides a flexible and extensible tool system designed to extend agent capabilities beyond text generation. This system allows agents and workflows to perform external actions such as API calls, database queries, calling other chatflows or agentflows, document retrieval, and executing custom code snippets. 

Tools implement a unified interface built upon LangChain’s `StructuredTool` class, enabling consistent invocation and schema-driven input validation (`packages/components/nodes/tools/CustomTool/core.ts:32-35`()). The platform enables custom code execution mainly through sandboxed JavaScript environments (`NodeVM`) and also supports Python execution via external sandbox mechanisms.

Additionally, Flowise integrates the Model Context Protocol (MCP) standard, allowing seamless connection with external MCP servers hosted independently, supporting various transport protocols including `stdio`, `sse`, and `http`.

Sources:  
[packages/components/nodes/tools/CustomTool/core.ts:32-35]()  
[packages/components/nodes/tools/CustomTool/CustomTool.ts:1-5]()  

---

## Tool Architecture

All tools in Flowise extend LangChain's foundational `StructuredTool` class (`packages/components/nodes/tools/CustomTool/core.ts:35`()). This class formalizes tool behavior with properties such as `name`, `description`, and `schema`. Flowise tools are instantiated via specific `INode` classes which configure these properties and behavior.

A common design pattern is the `DynamicStructuredTool`, which extends `StructuredTool` with runtime capabilities such as dynamic variable injection (`$vars`, `$flow`) and credentials (`packages/components/nodes/tools/CustomTool/core.ts:32-57`()).

### Natural Language to Code Entity Space: Tool Invocation

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & UI Space"]
        UserInput["UserInput (\"Query or Tool Args\")"]
        ToolConfig["ToolConfig (\"Custom Tool Definition\")"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CustomToolNode["CustomTool_Tools.init() [packages/components/nodes/tools/CustomTool/CustomTool.ts:96-139]()"]
        DynamicTool["DynamicStructuredTool._call() [packages/components/nodes/tools/CustomTool/core.ts:108-134]()"]
        SandboxExec["executeJavaScriptCode() [packages/components/nodes/tools/CustomTool/core.ts:127]()"]
    end

    UserInput --> DynamicTool
    ToolConfig --> CustomToolNode
    CustomToolNode -->|instantiates| DynamicTool
    DynamicTool --> SandboxExec
```
Sources:  
[packages/components/nodes/tools/CustomTool/CustomTool.ts:96-139]()  
[packages/components/nodes/tools/CustomTool/core.ts:108-134]()  

For detailed coverage on tool schemas, `ChatflowTool`, `AgentAsTool`, `RetrieverTool`, `OpenAPIToolkit`, HTTP request tools, and Composio integration, see [Tool Architecture](#6.1).

---

## Custom Function Execution

The `CustomFunction` node enables execution of user-provided JavaScript code inside a secure sandbox (`packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:21-59`()). The system prepares a sandbox environment with injected variables (`$vars`, `$flow`) and utility functions (`packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:85-137`()).

Similarly, `IfElseFunction` splits workflow branches based on dynamic JavaScript evaluation (`packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts:25-77`()).

### Natural Language to Code Entity Space: Custom Code Execution

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language & UI Space"]
        JSFunction["javascriptFunction (UI Code Input)"]
        InputVars["functionInputVariables ($vars)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CustomFunc["CustomFunction_Utilities.init() [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:75-149]()"]
        SandboxBuilder["createCodeExecutionSandbox() [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:137]()"]
        JSRuntime["executeJavaScriptCode() [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:140]()"]
    end

    JSFunction --> JSRuntime
    InputVars --> CustomFunc
    CustomFunc --> SandboxBuilder
    SandboxBuilder --> JSRuntime
```
Sources:  
[packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:75-149]()  
[packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts:80-145]()  

For deep technical details on `CustomFunction`, `CustomTool`, NodeVM JavaScript execution, variable injection, and Python code validation, see [Custom Function Execution](#6.2).

---

## Sandbox Security

Flowise enforces sandbox security by restricting code execution environments through dependency whitelisting, built-in module limitations, and MCP security validations. The code execution sandbox isolates user code from the host operating system while permitting safe execution of custom scripts.

For details on the NodeVM sandbox, `availableDependencies`, built-in module restrictions, and MCP security validation, see [Sandbox Security](#6.3).

Sources:  
[packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:4-5]()  

---

## Child Pages

For deep technical details on specific tool and code subsystems, see the following child pages:

* **[Tool Architecture](#6.1)** — Covers the `DynamicStructuredTool` pattern, tool schema definitions, ChatflowTool, AgentAsTool, RetrieverTool, OpenAPIToolkit, HTTP request tools, and Composio integration.
* **[Custom Function Execution](#6.2)** — Details the `CustomFunction` and `CustomTool` nodes, sandbox JavaScript execution, variable injection rules, Python code validation, and the `IfElseFunction` utility node.
* **[Sandbox Security](#6.3)** — Explains the NodeVM sandboxing environment, the `availableDependencies` whitelist, restrictions on built-in dependencies, security isolation practices, and MCP integration via `CustomMCP` and `SupergatewayMCP` nodes.

---

# Page: Tool Architecture

# Tool Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/GoogleDocsOAuth2.credential.ts](packages/components/credentials/GoogleDocsOAuth2.credential.ts)
- [packages/components/credentials/JiraApiBearerToken.credential.ts](packages/components/credentials/JiraApiBearerToken.credential.ts)
- [packages/components/nodes/agentflow/ExecuteFlow/ExecuteFlow.ts](packages/components/nodes/agentflow/ExecuteFlow/ExecuteFlow.ts)
- [packages/components/nodes/agentflow/HTTP/HTTP.ts](packages/components/nodes/agentflow/HTTP/HTTP.ts)
- [packages/components/nodes/agentflow/Iteration/Iteration.ts](packages/components/nodes/agentflow/Iteration/Iteration.ts)
- [packages/components/nodes/sequentialagents/ExecuteFlow/ExecuteFlow.ts](packages/components/nodes/sequentialagents/ExecuteFlow/ExecuteFlow.ts)
- [packages/components/nodes/tools/AgentAsTool/AgentAsTool.ts](packages/components/nodes/tools/AgentAsTool/AgentAsTool.ts)
- [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts](packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts)
- [packages/components/nodes/tools/Gmail/Gmail.ts](packages/components/nodes/tools/Gmail/Gmail.ts)
- [packages/components/nodes/tools/GoogleCalendar/GoogleCalendar.ts](packages/components/nodes/tools/GoogleCalendar/GoogleCalendar.ts)
- [packages/components/nodes/tools/GoogleDocs/GoogleDocs.ts](packages/components/nodes/tools/GoogleDocs/GoogleDocs.ts)
- [packages/components/nodes/tools/GoogleDocs/core.ts](packages/components/nodes/tools/GoogleDocs/core.ts)
- [packages/components/nodes/tools/GoogleDocs/google-docs.svg](packages/components/nodes/tools/GoogleDocs/google-docs.svg)
- [packages/components/nodes/tools/GoogleDrive/GoogleDrive.ts](packages/components/nodes/tools/GoogleDrive/GoogleDrive.ts)
- [packages/components/nodes/tools/GoogleSheets/GoogleSheets.ts](packages/components/nodes/tools/GoogleSheets/GoogleSheets.ts)
- [packages/components/nodes/tools/Jira/Jira.ts](packages/components/nodes/tools/Jira/Jira.ts)
- [packages/components/nodes/tools/Jira/core.ts](packages/components/nodes/tools/Jira/core.ts)
- [packages/components/nodes/tools/MicrosoftOutlook/MicrosoftOutlook.ts](packages/components/nodes/tools/MicrosoftOutlook/MicrosoftOutlook.ts)
- [packages/components/nodes/tools/MicrosoftTeams/MicrosoftTeams.ts](packages/components/nodes/tools/MicrosoftTeams/MicrosoftTeams.ts)
- [packages/components/nodes/tools/RequestsDelete/RequestsDelete.ts](packages/components/nodes/tools/RequestsDelete/RequestsDelete.ts)
- [packages/components/nodes/tools/RequestsDelete/core.ts](packages/components/nodes/tools/RequestsDelete/core.ts)
- [packages/components/nodes/tools/RequestsGet/RequestsGet.ts](packages/components/nodes/tools/RequestsGet/RequestsGet.ts)
- [packages/components/nodes/tools/RequestsGet/core.ts](packages/components/nodes/tools/RequestsGet/core.ts)
- [packages/components/nodes/tools/RequestsPost/RequestsPost.ts](packages/components/nodes/tools/RequestsPost/RequestsPost.ts)
- [packages/components/nodes/tools/RequestsPost/core.ts](packages/components/nodes/tools/RequestsPost/core.ts)
- [packages/components/nodes/tools/RequestsPut/RequestsPut.ts](packages/components/nodes/tools/RequestsPut/RequestsPut.ts)
- [packages/components/nodes/tools/RequestsPut/core.ts](packages/components/nodes/tools/RequestsPut/core.ts)
- [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts](packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts)
- [packages/components/src/utils.test.ts](packages/components/src/utils.test.ts)

</details>



## Purpose and Scope

This document details the architecture of Flowise's tool system, which enables agents, chains, and workflows to interact with external APIs, execute custom code, invoke other flows dynamically, and integrate with third-party ecosystems. Tools conform to the `INode` interface and typically extend LangChain's `StructuredTool` base class, enhanced with validation schemas, sandboxed execution, and flexible input injection.

This page covers key classes and patterns such as the `DynamicStructuredTool` pattern, detailed tool schema definitions (`Zod`), workflow invocation tools (`ChatflowTool`, `AgentAsTool`), retriever integration (`RetrieverTool`), HTTP request tools, the `OpenAPIToolkit`, productivity integrations (Google Workspace, Microsoft 365, Jira), and external platform connectors like Composio.

---

## Tool Interface and Lifecycle

### INode Interface for Tools

Every tool in Flowise implements the `INode` interface [packages/components/src/Interface.ts](), which standardizes metadata properties, input configurations, credential handling, and lifecycle methods like `init()` and `run()`.

Upon initialization, a tool's `init()` method returns a configured instance of a subclass of `StructuredTool`, ready for invocation [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:160-185](). The `call()` method is the primary entrypoint for tool execution, handling argument validation with Zod schemas, managing callbacks, and invoking the tool's internal logic through `_call()` [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:54-95]().

**Tool Execution Flow Diagram**

```mermaid
graph TB
    subgraph "Tool Node Structure"
        INode["INode Interface"]
        Metadata["Metadata<br/>label, name, version<br/>category, icon, description"]
        Inputs["Inputs<br/>INodeParams[]<br/>configuration fields"]
        BaseClasses["baseClasses<br/>['Tool', 'CustomTool', ...]"]
        InitMethod["init(nodeData, input, options)<br/>Returns StructuredTool instance"]
    end
    
    subgraph "StructuredTool Lifecycle"
        Constructor["Constructor<br/>Set name, description, schema"]
        CallMethod["call(arg, config, tags, flowConfig)<br/>Entry point with callbacks"]
        InternalCall["_call(arg, runManager, flowConfig)<br/>Actual execution logic"]
        Schema["schema: ZodObject<br/>Input validation"]
    end
    
    subgraph "Execution Flow"
        NodesPool["NodesPool.componentNodes<br/>Tool registration"]
        AgentExecutor["Agent/Chain<br/>Selects tool by name"]
        ToolCall["tool.call(args)<br/>LLM-provided arguments"]
        Validate["parseWithTypeConversion<br/>Zod schema validation"]
        Execute["_call()<br/>Execute tool logic"]
        Result["Return string result"]
    end
    
    INode --> Metadata
    INode --> Inputs
    INode --> BaseClasses
    INode --> InitMethod
    
    InitMethod --> Constructor
    Constructor --> Schema
    Constructor --> CallMethod
    CallMethod --> InternalCall
    
    NodesPool --> AgentExecutor
    AgentExecutor --> ToolCall
    ToolCall --> CallMethod
    CallMethod --> Validate
    Validate --> Execute
    Execute --> Result
```

Tools are registered as plug-ins in the system and can be selected dynamically by conversational agents or chain executors during runtime.

**Sources:** [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:17-122](), [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:119-180]()

### Tool Lifecycle Stages

| Stage           | Method                                | Description                                                       |
|-----------------|-------------------------------------|-------------------------------------------------------------------|
| Registration    | `loadMethods`                       | Optional async loaders for dynamic input options (e.g., `listChatflows`) [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:125-158](). |
| Initialization  | `init(nodeData, input, options)`    | Instantiates and configures the `StructuredTool` subclass instance [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:160-185](). |
| Invocation      | `call(arg, configArg, tags, flowConfig)` | Handles input parsing and callback management [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:54-95]().                 |
| Execution       | `_call(arg, runManager, flowConfig)` | Contains the tool-specific logic, returns string result [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:98-112]().         |

**Sources:** [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:125-185](), [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:54-112]()

---

## DynamicStructuredTool Pattern & Tool Schemas

### Architectural Overview

The `DynamicStructuredTool` class is a central abstraction extending LangChain’s `StructuredTool` [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:27-29](). It incorporates:

- Input schema validation through Zod schemas [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:61-63]().
- Flexible JSON schema-driven parameter parsing.
- Flow context injection (`$flow`, `$vars`) for dynamic runtime data access [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:107-109]().

This base is specialized by subclasses such as `RetrieverTool`, HTTP request tools, OpenAPI actions, and service-specific tools (e.g., `BaseGoogleDocsTool`).

**Tool Class Hierarchy Diagram**

```mermaid
classDiagram
    class StructuredTool {
        <<LangChain>>
        +name: string
        +description: string
        +schema: ZodObject
        +call(arg, config)
        +_call(arg, runManager)*
    }
    
    class DynamicStructuredTool {
        +name: string
        +description: string
        +schema: T
        -flowObj: any
        +constructor(fields)
        +call(arg, configArg, tags, flowConfig)
        #_call(arg, runManager, flowConfig)
        +setFlowObject(flow)
    }
    
    class Retriever_Tools {
        +label: string
        +name: string
        +inputs: INodeParams[]
        +init(nodeData, input, options)
    }
    
    class RequestsGetTool {
        +url: string
        +queryParamsSchema: string
        +_call(arg)
    }

    StructuredTool <|-- DynamicStructuredTool
    DynamicStructuredTool <|-- RequestsGetTool
    DynamicStructuredTool <.. Retriever_Tools : "instantiates"
```

### Schema Validation & Type Conversion

Input validation relies on Zod schemas defined statically or parsed dynamically from raw JSON schema configurations. The `call()` function parses inputs using `parseWithTypeConversion()` and throws a `ToolInputParsingException` when validation fails [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:61-64](). For instance, `RequestsGetTool` generates validation objects dynamically from `queryParamsSchema` strings [packages/components/nodes/tools/RequestsGet/core.ts:22-66](), while `RequestsPostTool` parses `bodySchema` definitions into corresponding Zod structures [packages/components/nodes/tools/RequestsPost/core.ts:27-75]().

**Sources:** [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:27-117](), [packages/components/nodes/tools/RequestsGet/core.ts:22-66](), [packages/components/nodes/tools/RequestsPost/core.ts:27-75]()

---

## Tool Implementations and Categories

### 1. Workflow Invocation Tools: ChatflowTool & AgentAsTool

These tools enable invoking other chatflows or agentflows recursively within a flow execution, turning downstream workflows into callable tools for agents.

- `ChatflowTool` executes another chatflow by making a request to the Flowise backend API [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:30-36]().
- `AgentAsTool` targets agentflow instances specifically (`type: 'AGENTFLOW'`) to leverage multi-agent reasoning steps as an atomic tool call [packages/components/nodes/tools/AgentAsTool/AgentAsTool.ts:30-36]().
- Both support input overrides, base URL configurations, custom session handling (`startNewSession`), and ID validation using `isValidUUID` [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:73-100](), [packages/components/nodes/tools/AgentAsTool/AgentAsTool.ts:73-100]().

**Sources:** [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:17-185](), [packages/components/nodes/tools/AgentAsTool/AgentAsTool.ts:17-175]()

### 2. RetrieverTool

The `RetrieverTool` wraps any LangChain `BaseRetriever` instance [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:132-139](). Its key features:

- Exposes document retrievers as allowed tools for conversational agents.
- Allows additional dynamic metadata filtering via JSON configuration that references runtime state variables such as `$flow.sessionId`, `$flow.chatId`, and `$flow.state` [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:11-17]().
- Injects flow runtime context automatically during tool execution calls [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:107-109]().

**Sources:** [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:1-180]()

### 3. HTTP Request Tools & OpenAPIToolkit

Flowise provides dedicated HTTP tool nodes as well as OpenAPI-driven capabilities:

- `RequestsGet` and `RequestsPost` execute specific HTTP methods using dynamic parameter schemas [packages/components/nodes/tools/RequestsGet/RequestsGet.ts:31-37](), [packages/components/nodes/tools/RequestsPost/RequestsPost.ts:28-35]().
- The `HTTP_Agentflow` node provides a general-purpose execution path supporting multiple methods (GET, POST, PUT, DELETE, PATCH) and body types (JSON, Raw, Form Data, x-www-form-urlencoded) [packages/components/nodes/agentflow/HTTP/HTTP.ts:40-140]().
- HTTP interactions leverage `secureAxiosRequest` and `secureFetch` to enforce safety boundaries [packages/components/nodes/agentflow/HTTP/HTTP.ts:11](), [packages/components/nodes/tools/RequestsGet/core.ts:3]().

**HTTP Agentflow Request Flow Diagram**

```mermaid
sequenceDiagram
    participant Node as "HTTP_Agentflow"
    participant prepare as "PrepareRequest"
    participant secure as "secureAxiosRequest"
    participant API as "External API"
    
    Node->>prepare: Gather method, URL, headers, query/body
    prepare->>secure: Perform secured HTTP request
    secure->>API: Send HTTP request
    API-->>secure: Receive response
    secure-->>Node: Return response (JSON/Text/Base64)
```

**Sources:** [packages/components/nodes/agentflow/HTTP/HTTP.ts:8-202](), [packages/components/nodes/tools/RequestsGet/RequestsGet.ts:19-139](), [packages/components/nodes/tools/RequestsPost/RequestsPost.ts:17-152]()

### 4. Productivity & Enterprise Tools: Google, Microsoft, and Jira

Flowise includes comprehensive integration suites for enterprise platforms:

- **Google Workspace**: Tools for Google Docs, Google Drive, Google Calendar, Google Sheets, and Gmail. They extend `BaseGoogleDocsTool` (which inherits from `DynamicStructuredTool`) to interact with Google APIs using OAuth2 credentials (`GoogleDocsOAuth2.credential.ts`) [packages/components/nodes/tools/GoogleDocs/core.ts:90-167](). Each action (e.g., `CreateDocumentTool`, `GetDocumentTool`) defines specific Zod input validation schemas [packages/components/nodes/tools/GoogleDocs/core.ts:30-88]().
- **Microsoft 365**: Includes nodes for Microsoft Teams and Microsoft Outlook to handle messages, calendar events, and notifications.
- **Jira**: Integrates with Jira APIs for issue tracking and project management using bearer token or API key authentication (`JiraApiBearerToken.credential.ts`) [packages/components/credentials/JiraApiBearerToken.credential.ts]().

**Sources:** [packages/components/nodes/tools/GoogleDocs/core.ts:1-198](), [packages/components/credentials/GoogleDocsOAuth2.credential.ts](), [packages/components/credentials/JiraApiBearerToken.credential.ts]()

### 5. Composio Integration

Flowise integrates with Composio to provide seamless access to hundreds of third-party tools and actions through a unified execution interface [packages/components/nodes/tools/Composio/Composio.ts]().

- Authenticated via `ComposioApi` credentials (`ComposioApi.credential.ts`) [packages/components/credentials/ComposioApi.credential.ts]().
- Automatically translates Composio action registries into LangChain-compatible structured tools for agent execution.

**Sources:** [packages/components/nodes/tools/Composio/Composio.ts](), [packages/components/credentials/ComposioApi.credential.ts]()

---

## Natural Language Concepts to Code Entities

### Overview: Tool Concepts Mapping to Code Implementation

```mermaid
graph LR
    Chatflows["Chatflows / Agentflows"]
    Agents["Agents"]
    Tools["Tools System"]

    Chatflows -->|Invoke| Tools
    Agents -->|Select & Run| Tools
    Tools -->|Implemented as| INode

    subgraph "Code Entities"
        ChatflowTool_Tools["ChatflowTool_Tools (ChatflowTool.ts:17)"]
        AgentAsTool_Tools["AgentAsTool_Tools (AgentAsTool.ts:17)"]
        Retriever_Tools["Retriever_Tools (RetrieverTool.ts:119)"]
        RequestsGetTool["RequestsGetTool (RequestsGet/core.ts:68)"]
        BaseGoogleDocsTool["BaseGoogleDocsTool (GoogleDocs/core.ts:90)"]
    end

    Tools --> ChatflowTool_Tools
    Tools --> AgentAsTool_Tools
    Tools --> Retriever_Tools
    Tools --> RequestsGetTool
    Tools --> BaseGoogleDocsTool
```

### Detailed Call Flow: Tool Selection and Schema Validation

```mermaid
sequenceDiagram
    participant Agent as "AgentExecutor"
    participant Tool as "DynamicStructuredTool"
    participant Zod as "Zod Schema Parser"
    participant Impl as "_call Implementation"

    Agent->>Tool: call(arg, configArg, tags, flowConfig)
    Tool->>Zod: parseWithTypeConversion(this.schema, arg)
    Zod-->>Tool: Validated & Converted Arguments
    Tool->>Impl: _call(parsed, runManager, flowConfig)
    Impl-->>Tool: Return string result
    Tool-->>Agent: Result string
```

**Sources:** [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:54-112](), [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:17-185](), [packages/components/nodes/tools/GoogleDocs/core.ts:90-167]()

---

## Summary of Key Classes and Files

| Class / Tool               | Location                                                               | Description                                                                                 |
|---------------------------|------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| `DynamicStructuredTool`    | [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:27]()  | Core tool abstraction supporting schema validation and context injection.                   |
| `ChatflowTool_Tools`       | [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:17]()    | Tool to execute another chatflow as a sub-workflow.                                         |
| `AgentAsTool_Tools`        | [packages/components/nodes/tools/AgentAsTool/AgentAsTool.ts:17]()      | Tool to execute an agentflow as a sub-workflow.                                             |
| `Retriever_Tools`          | [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:119]() | Wraps a `BaseRetriever` for document retrieval as an agent tool.                           |
| `HTTP_Agentflow`           | [packages/components/nodes/agentflow/HTTP/HTTP.ts:8]()                 | Multi-method HTTP node for agentflows with security enforcement.                           |
| `RequestsGetTool`          | [packages/components/nodes/tools/RequestsGet/core.ts:68]()             | Specialized HTTP GET structured tool with schema-based query parameter parsing.             |
| `BaseGoogleDocsTool`       | [packages/components/nodes/tools/GoogleDocs/core.ts:90]()              | Base class for Google Docs and Drive actions utilizing OAuth2 tokens.                       |

**Sources:**
- [packages/components/nodes/tools/ChatflowTool/ChatflowTool.ts:17-185]()
- [packages/components/nodes/tools/AgentAsTool/AgentAsTool.ts:17-175]()
- [packages/components/nodes/tools/RetrieverTool/RetrieverTool.ts:27-180]()
- [packages/components/nodes/agentflow/HTTP/HTTP.ts:8-202]()
- [packages/components/nodes/tools/RequestsGet/core.ts:68-90]()
- [packages/components/nodes/tools/GoogleDocs/core.ts:90-167]()

---

# Page: Custom Function Execution

# Custom Function Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/agentflow/Start/Start.ts](packages/components/nodes/agentflow/Start/Start.ts)
- [packages/components/nodes/agents/ToolAgent/ToolAgent.ts](packages/components/nodes/agents/ToolAgent/ToolAgent.ts)
- [packages/components/nodes/documentloaders/CustomDocumentLoader/CustomDocumentLoader.ts](packages/components/nodes/documentloaders/CustomDocumentLoader/CustomDocumentLoader.ts)
- [packages/components/nodes/sequentialagents/Agent/Agent.ts](packages/components/nodes/sequentialagents/Agent/Agent.ts)
- [packages/components/nodes/sequentialagents/Condition/Condition.ts](packages/components/nodes/sequentialagents/Condition/Condition.ts)
- [packages/components/nodes/sequentialagents/ConditionAgent/ConditionAgent.ts](packages/components/nodes/sequentialagents/ConditionAgent/ConditionAgent.ts)
- [packages/components/nodes/sequentialagents/CustomFunction/CustomFunction.ts](packages/components/nodes/sequentialagents/CustomFunction/CustomFunction.ts)
- [packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts](packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts)
- [packages/components/nodes/sequentialagents/State/State.ts](packages/components/nodes/sequentialagents/State/State.ts)
- [packages/components/nodes/sequentialagents/ToolNode/ToolNode.ts](packages/components/nodes/sequentialagents/ToolNode/ToolNode.ts)
- [packages/components/nodes/sequentialagents/commonUtils.ts](packages/components/nodes/sequentialagents/commonUtils.ts)
- [packages/components/nodes/tools/CustomTool/CustomTool.ts](packages/components/nodes/tools/CustomTool/CustomTool.ts)
- [packages/components/nodes/tools/CustomTool/core.ts](packages/components/nodes/tools/CustomTool/core.ts)
- [packages/components/nodes/tools/OpenAPIToolkit/OpenAPIToolkit.ts](packages/components/nodes/tools/OpenAPIToolkit/OpenAPIToolkit.ts)
- [packages/components/nodes/tools/OpenAPIToolkit/core.ts](packages/components/nodes/tools/OpenAPIToolkit/core.ts)
- [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts](packages/components/nodes/utilities/CustomFunction/CustomFunction.ts)
- [packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts](packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts)
- [packages/server/src/controllers/nodes/index.ts](packages/server/src/controllers/nodes/index.ts)
- [packages/server/src/routes/node-load-methods/index.ts](packages/server/src/routes/node-load-methods/index.ts)
- [packages/server/src/services/credentials/index.ts](packages/server/src/services/credentials/index.ts)
- [packages/server/src/services/nodes/index.ts](packages/server/src/services/nodes/index.ts)
- [packages/server/src/services/nodes/nodes.test.ts](packages/server/src/services/nodes/nodes.test.ts)
- [packages/server/src/utils/executeCustomNodeFunction.ts](packages/server/src/utils/executeCustomNodeFunction.ts)
- [packages/ui/src/api/nodes.js](packages/ui/src/api/nodes.js)
- [packages/ui/src/ui-component/dialog/ShareWithWorkspaceDialog.jsx](packages/ui/src/ui-component/dialog/ShareWithWorkspaceDialog.jsx)
- [packages/ui/src/views/canvas/NodeInputHandler.jsx](packages/ui/src/views/canvas/NodeInputHandler.jsx)

</details>



## Purpose and Scope
This document details the execution of custom JavaScript functions within Flowise, covering the `CustomFunction` and `CustomTool` nodes, sandboxed JavaScript execution via `NodeVM`, variable injection (`$flow`, `$vars`, `$tools`), the `IfElseFunction` conditional routing node, and custom code blocks used in sequential agent state management.

---

## 1. CustomFunction Node (`CustomFunction_Utilities`)

The `CustomFunction_Utilities` class implements the `Custom JS Function` node, enabling users to execute arbitrary JavaScript code inside chatflows or agentflows [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:7-29]().

### Key Inputs & Configuration
- **Input Variables (`functionInputVariables`)**: JSON object defining variables prefixed with `$` inside the code (e.g., `$var`) [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:30-39]().
- **Additional Tools (`tools`)**: List of `StructuredTool` instances that can be invoked within the code via `$tools.{tool_name}.invoke(args)` [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:48-54]().
- **Javascript Function (`javascriptFunction`)**: The user-supplied script body [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:56-59]().

### Execution Flow
During `init()` or `run()`, the node resolves global variables using `getVars()`, constructs the `$flow` context object (containing `input`, `chatflowId`, `sessionId`, `chatId`, `chatHistory`, etc.), parses input variables, builds an additional sandbox map, and invokes `executeJavaScriptCode()` within a `createCodeExecutionSandbox()` wrapper [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:75-153]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserContext[""User Input & Runtime Context""]
    end

    subgraph "Code Entity Space"
        CF["CustomFunction_Utilities.init()"]
        GetVars["getVars()"]
        Sandbox["createCodeExecutionSandbox()"]
        Exec["executeJavaScriptCode()"]
    end

    UserContext -->|input string| CF
    CF -->|fetch global vars| GetVars
    GetVars --> Sandbox
    CF -->|bind $flow, $tools, $vars| Sandbox
    Sandbox --> Exec
    Exec -->|returns evaluated result| Output["Node Output"]
```

**Sources:**
- [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:7-154]()

---

## 2. CustomTool Node & `DynamicStructuredTool`

The `CustomTool` node allows users to define reusable tools with custom schemas, descriptions, and JavaScript logic [packages/components/nodes/tools/CustomTool/CustomTool.ts:8-27]().

### Implementation Details
- **`CustomTool_Tools`**: Loads saved tool entities from the database via `loadMethods.listTools` and instantiates `DynamicStructuredTool` [packages/components/nodes/tools/CustomTool/CustomTool.ts:70-139]().
- **`DynamicStructuredTool`**: Extends LangChain's `StructuredTool` to validate arguments against a Zod schema (`convertSchemaToZod`) and run user script inside `_call()` [packages/components/nodes/tools/CustomTool/core.ts:32-143]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        AgentLLM["LLM Agent Tool Selection"]
        ToolInvocation["Tool Call with Arguments"]
    end

    subgraph "Code Entity Space"
        CustomToolClass["CustomTool_Tools"]
        DynTool["DynamicStructuredTool"]
        Parse["parseWithTypeConversion()"]
        Sandbox["createCodeExecutionSandbox()"]
        JSExec["executeJavaScriptCode()"]
    end

    AgentLLM --> ToolInvocation
    ToolInvocation -->|arg object| CustomToolClass
    CustomToolClass --> DynTool
    DynTool -->|validate schema| Parse
    Parse -->|injected as $arg| Sandbox
    Sandbox --> JSExec
    JSExec --> Result["Stringified Tool Output"]
```

**Sources:**
- [packages/components/nodes/tools/CustomTool/CustomTool.ts:8-140]()
- [packages/components/nodes/tools/CustomTool/core.ts:32-143]()

---

## 3. IfElseFunction Node (`IfElseFunction_Utilities`)

The `IfElseFunction` node provides conditional routing based on two separate JavaScript snippets: `ifFunction` and `elseFunction` [packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts:5-63]().

### Execution Logic
- Evaluates `ifFunction` inside the execution sandbox [packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts:131-134]().
- If truthy, returns `{ output, type: true }` routed to the `returnTrue` anchor [packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts:64-70,136-137]().
- Otherwise, evaluates `elseFunction` and returns `{ output, type: false }` routed to the `returnFalse` anchor [packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts:71-77,139-141]().

**Sources:**
- [packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts:5-146]()

---

## 4. Sequential Agent State Custom Code

Sequential agent nodes (`Agent_SeqAgents` and `LLMNode_SeqAgents`) allow custom JavaScript code blocks to transform agent outputs and update the shared state graph (`ISeqAgentsState`) [packages/components/nodes/sequentialagents/Agent/Agent.ts:59-110](), [packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts:43-87]().

- `$flow.output` exposes the raw output or tool usage details from the preceding step [packages/components/nodes/sequentialagents/Agent/Agent.ts:74-92]().
- The script returns a JSON object merging updates back into the active agent state [packages/components/nodes/sequentialagents/Agent/Agent.ts:69-72]().

**Sources:**
- [packages/components/nodes/sequentialagents/Agent/Agent.ts:59-110]()
- [packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts:43-87]()

---

## 5. Sandbox & Variable Injection System

Custom JavaScript execution relies on shared helper functions in `packages/components/src/utils.ts`:

1. **`createCodeExecutionSandbox()`**: Binds execution globals such as `$flow`, `$vars`, and `$tools` [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:137]() [packages/components/nodes/tools/CustomTool/core.ts:125]().
2. **`executeJavaScriptCode()`**: Runs the provided code snippet inside a secure `NodeVM` instance [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:140]() [packages/components/nodes/tools/CustomTool/core.ts:127]().
3. **`getVars()`**: Loads configured global variables from the database [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:85]() [packages/components/nodes/tools/CustomTool/CustomTool.ts:126]().

**Sources:**
- [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:4-5,137-140]()
- [packages/components/nodes/tools/CustomTool/core.ts:5,125-127]()

---

# Page: Sandbox Security

# Sandbox Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.env.example](docker/.env.example)
- [docker/docker-compose-queue-prebuilt.yml](docker/docker-compose-queue-prebuilt.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/worker/.env.example](docker/worker/.env.example)
- [docker/worker/docker-compose.yml](docker/worker/docker-compose.yml)
- [packages/components/nodes/chains/ApiChain/postCore.ts](packages/components/nodes/chains/ApiChain/postCore.ts)
- [packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts](packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts)
- [packages/components/nodes/tools/MCP/Supergateway/SupergatewayMCP.ts](packages/components/nodes/tools/MCP/Supergateway/SupergatewayMCP.ts)
- [packages/components/nodes/tools/MCP/Supergateway/supermachine-logo.png](packages/components/nodes/tools/MCP/Supergateway/supermachine-logo.png)
- [packages/components/nodes/tools/MCP/core.test.ts](packages/components/nodes/tools/MCP/core.test.ts)
- [packages/components/nodes/tools/MCP/core.ts](packages/components/nodes/tools/MCP/core.ts)
- [packages/components/nodes/tools/WebScraperTool/WebScraperTool.ts](packages/components/nodes/tools/WebScraperTool/WebScraperTool.ts)
- [packages/components/nodes/tools/WebScraperTool/webScraperTool.svg](packages/components/nodes/tools/WebScraperTool/webScraperTool.svg)
- [packages/components/src/httpSecurity.test.ts](packages/components/src/httpSecurity.test.ts)
- [packages/components/src/httpSecurity.ts](packages/components/src/httpSecurity.ts)
- [packages/server/.env.example](packages/server/.env.example)
- [packages/server/src/commands/base.ts](packages/server/src/commands/base.ts)

</details>



This page documents the sandbox security architecture in Flowise, detailing the isolation mechanisms for executing user-supplied code safely. It covers the `NodeVM` sandbox used for JavaScript code, the dependency whitelisting system, the restrictions on built-in modules, and the integration of the Model Context Protocol (MCP) via specialized nodes (`CustomMCP` and `SupergatewayMCP`) alongside their rigorous security validation layers.

---

## Overview

Flowise allows embedding custom code in workflow nodes such as `CustomFunction`, `CustomTool`, and `IfElseFunction`. Because user code can introduce severe security risks, Flowise executes it within sandboxed environments applying:

- **Strict sandboxing**: Isolation using `NodeVM` for JavaScript, restricting runtime capabilities.
- **Allowlisting dependencies**: Only explicitly allowed npm packages and Node.js built-in modules can be imported.
- **Context control**: Limited and securely prepared sandbox context injecting variables for flow state, inputs, and external variables.
- **MCP integration with transport-level security**: MCP nodes validate and securely connect to remote services, mitigating SSRF and command injection risks.
- **Protocol-specific security validation**: MCP config validation, deny list enforcement on network requests, and instruction-injection sanitization.

Sources:
[packages/components/nodes/tools/MCP/core.ts:22-58](),
[packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:176-182](),
[packages/server/.env.example:43-45]()

---

## NodeVM Sandbox and Dependency Control

### NodeVM Sandbox Implementation

Flowise executes all JavaScript custom code inside a `NodeVM` sandbox. This environment provides a secure isolate of the V8 engine, preventing implicit access to Node.js internals.

Key functions facilitating this include:
- `createCodeExecutionSandbox`: Constructs the environment variables and objects available to the script.
- `executeJavaScriptCode`: The entry point for running the script within the VM context.

### Dependency and Built-in Module Whitelisting

To reduce attack vectors, Flowise enforces strict allowlists on dependencies. These are configurable via environment variables or CLI flags:

| Env Variable | Description | Default / Example |
|--------------|-------------|-------------------|
| `TOOL_FUNCTION_BUILTIN_DEP` | Built-in modules allowed in custom functions [packages/server/.env.example:43-43]() | `crypto,fs` |
| `TOOL_FUNCTION_EXTERNAL_DEP`| External npm packages allowed in custom functions [packages/server/.env.example:47-47]() | `moment,lodash,redis` |
| `ALLOW_BUILTIN_DEP` | Global toggle for built-in module access [packages/server/.env.example:48-48]() | `false` |

These restrictions are defined as flags in the `BaseCommand` class [packages/server/src/commands/base.ts:36-38]() and enforced during the `NodeVM` initialization.

### Sandbox Context Creation

The sandbox context bridges the gap between the flow execution state and the isolated script. It includes:
- **Flow State**: Input, chatflowId, sessionId, and chatHistory.
- **Variables**: Resolved via `getVars` and injected as `$vars` [packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:141-148]().
- **Tools**: External tools mapped to `$tools` for invocation.

**Data Flow: Sandbox Context & Code Execution**

```mermaid
graph TB
    subgraph "ContextPreparation"
    getVars["getVars()"]
    prepareVars["prepareSandboxVars()"]
    createSandbox["createCodeExecutionSandbox()"]
    end

    subgraph "InjectedObjects"
    flowObj["$flow_ExecutionState"]
    varsObj["$vars_UserVariables"]
    toolsObj["$tools_FunctionalTools"]
    end

    script["javascriptFunction_UserCode"]
    vm["NodeVM_ExecutionContext"]

    getVars --> prepareVars
    prepareVars --> varsObj
    varsObj --> createSandbox
    flowObj --> createSandbox
    toolsObj --> createSandbox
    createSandbox --> vm
    script --> vm

    classDef code fill:#ffffff,stroke:#333,stroke-width:2px;
    class getVars,prepareVars,createSandbox,vm code;
```

Sources:
[packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:141-148](),
[packages/server/.env.example:43-48](),
[packages/server/src/commands/base.ts:36-38]()

---

## MCP (Model Context Protocol) Security Integration

Flowise implements MCP integration via specialized nodes like `CustomMCP` and `SupergatewayMCP`. These nodes connect to external MCP servers while enforcing deep security layers.

### MCPToolkit Class and Transports

The `MCPToolkit` class [packages/components/nodes/tools/MCP/core.ts:74-88]() manages the lifecycle of MCP clients across different transports:
- **stdio**: Local process execution [packages/components/nodes/tools/MCP/core.ts:107-118]() with command and flag sanitization.
- **sse/http**: Remote network-based connections [packages/components/nodes/tools/MCP/core.ts:119-153]() with URL deny-list checking.

### Security Validation Functions

Before launching any MCP server configuration, `validateMCPServerConfig` executes checks across several dimensions:
- `validateCommandFlags`: Blocks dangerous execution flags (e.g., `-c`, `--eval`, `--node-options`, `--require`, `--loader`) depending on whether the command is `npx`, `node`, or `python` [packages/components/nodes/tools/MCP/core.test.ts:12-160]().
- `validateCommandInjection`: Detects shell command injection patterns.
- `validateEnvironmentVariables`: Restricts environment variable injection.
- `validateArgsForLocalFileAccess`: Validates path traversal safety for file-system MCP servers.

### Security Sanitization

To prevent prompt injection and malicious server behavior, Flowise performs content sanitization:
- `sanitizeMCPToolName`: Restricts tool names to alphanumeric characters, underscores, and hyphens [packages/components/nodes/tools/MCP/core.ts:60-72]().
- `sanitizeMCPToolDescription`: Filters C0 control characters and identifies instruction-injection patterns using `MCP_INJECTION_PATTERNS` [packages/components/nodes/tools/MCP/core.ts:22-58]().

### Network Security and Deny Lists

For network-based MCP transports (SSE/HTTP), Flowise validates all URLs:
- `checkDenyList` and `isDeniedIP`: Enforces restrictions against private IP ranges, loopback addresses, and custom deny lists to prevent SSRF [packages/components/src/httpSecurity.ts:35-139]().
- `secureFetch`: A security-hardened fetch wrapper used for event source initialization [packages/components/nodes/tools/MCP/core.ts:148-151]().

**Sequence Diagram: MCP Security Validation & Connection Flow**

```mermaid
sequenceDiagram
    participant Node as "CustomMCP / SupergatewayMCP"
    participant Config as "validateMCPServerConfig()"
    participant TK as "MCPToolkit"
    participant Sec as "checkDenyList()"

    Node->>Config: Validate Server Config & Flags
    Config-->>Node: Configuration Verified
    Node->>TK: initialize()
    TK->>Sec: checkDenyList(serverUrl)
    Sec-->>TK: URL Permitted
    TK->>TK: createClient()
    TK->>Node: tools[] (Sanitized & Safe)
```

Sources:
[packages/components/nodes/tools/MCP/core.ts:22-153](),
[packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:176-182](),
[packages/components/nodes/tools/MCP/Supergateway/SupergatewayMCP.ts:109-115](),
[packages/components/src/httpSecurity.ts:35-139]()

---

## Security Isolation Summary

| Feature | Implementation | Source |
|---------|----------------|--------|
| **NodeVM Isolation** | V8 Context isolation for JS scripts | [packages/components/nodes/tools/MCP/core.ts:22-58]() |
| **Dependency Control** | Whitelist via `availableDependencies` | [packages/server/src/commands/base.ts:36-38]() |
| **MCP Config Validation** | `validateMCPServerConfig` checks commands/args | [packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:178-180]() |
| **Network Deny List** | SSRF protection via `checkDenyList` | [packages/components/src/httpSecurity.ts:121-139]() |
| **Instruction Filtering** | Regex-based detection of injection patterns | [packages/components/nodes/tools/MCP/core.ts:22-36]() |
| **Command Flag Shielding** | Blocks unsafe flags (`-e`, `--eval`, `-c`) | [packages/components/nodes/tools/MCP/core.test.ts:12-160]() |

Sources:
[packages/components/nodes/tools/MCP/core.ts:22-58](),
[packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:178-180](),
[packages/components/src/httpSecurity.ts:121-139](),
[packages/components/nodes/tools/MCP/core.test.ts:12-160](),
[packages/server/src/commands/base.ts:36-38]()

---

## MCP Node Execution Flow

The `CustomMCP` and `SupergatewayMCP` nodes act as bridges between external tool servers and the agent framework. They execute the following lifecycle during initialization:

1. **Variable Resolution**: `getVars` retrieves environment and flow variables when `$vars` syntax is present [packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:141-148]().
2. **Substitution**: Variables are injected into the JSON configuration [packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:169-174]().
3. **Security Check**: `validateMCPServerConfig` is invoked unless explicitly disabled via `CUSTOM_MCP_SECURITY_CHECK=false` [packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:176-182]().
4. **Caching**: Results are stored in `cachePool` using a hash of the workspace ID, configuration, and sandbox state [packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:157-164]().

Sources:
[packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts:133-185](),
[packages/components/nodes/tools/MCP/Supergateway/SupergatewayMCP.ts:73-124](),
[packages/components/nodes/tools/MCP/core.ts:74-153]()

---

# Page: Storage & File Management

# Storage & File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/agentflow/utils.ts](packages/components/nodes/agentflow/utils.ts)
- [packages/components/src/followUpPrompts.ts](packages/components/src/followUpPrompts.ts)
- [packages/components/src/storageUtils.ts](packages/components/src/storageUtils.ts)
- [packages/server/src/controllers/get-upload-file/index.ts](packages/server/src/controllers/get-upload-file/index.ts)
- [packages/server/src/utils/logger.ts](packages/server/src/utils/logger.ts)
- [packages/ui/src/ui-component/extended/FollowUpPrompts.jsx](packages/ui/src/ui-component/extended/FollowUpPrompts.jsx)
- [packages/ui/src/ui-component/markdown/Markdown.css](packages/ui/src/ui-component/markdown/Markdown.css)
- [packages/ui/src/views/agentexecutions/NodeExecutionDetails.jsx](packages/ui/src/views/agentexecutions/NodeExecutionDetails.jsx)

</details>



This section provides a high-level overview of Flowise's storage and file management subsystem, which handles file uploads, multi-modal image processing, document loaders, and web scraping. The system abstracts over multiple storage backends (`local`, `s3`, `gcs`, `azure`) and provides security validation, quota management, and stream retrieval [packages/components/src/storageUtils.ts:50-65]().

**Related Topics:**
- For multi-backend details, storage quotas, and configuration, see [Multi-Backend Storage System (#7.1)]()
- For file upload flows, MIME validation, and multi-modal handling, see [File Upload & Processing (#7.2)]()
- For document loaders, parsers, and web scrapers, see [Document Loaders & Web Scraping (#7.3)]()

## Storage Architecture Overview

Flowise implements a unified storage abstraction layer via `StorageProviderFactory` and `storageUtils.ts`, allowing seamless integration with local filesystems or cloud object stores based on the `STORAGE_TYPE` environment variable [packages/components/src/storageUtils.ts:12-65]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["Client File Request"]
        CloudStore["Cloud Storage Backend"]
    end

    subgraph "Code Entity Space"
        Factory["StorageProviderFactory.getProvider()"]
        Utils["storageUtils.ts"]
        Local["LocalStorageProvider"]
        S3["S3StorageProvider"]
        GCS["GCSStorageProvider"]
        Azure["AzureStorageProvider"]
    end

    Req -->|"Triggers"| Factory
    Factory -->|"Evaluates STORAGE_TYPE"| Utils
    Utils --> Local
    Utils --> S3
    Utils --> GCS
    Utils --> Azure
    S3 -.->|"Cloud Object"| CloudStore
    GCS -.->|"Cloud Object"| CloudStore
    Azure -.->|"Cloud Object"| CloudStore

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging storage user requests to `StorageProviderFactory` and backend providers.*

**Sources:** [packages/components/src/storageUtils.ts:12-65](), [packages/server/src/utils/logger.ts:11-14]()

## Core Storage Operations

File operations such as storing base64 assets, streaming attachments, and checking quotas are routed through unified helper functions. For instance, file retrieval and streaming are managed securely through controllers like `streamUploadedFile` [packages/server/src/controllers/get-upload-file/index.ts:11-71]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Upload["File Upload Flow"]
        Stream["File Stream Request"]
    end

    subgraph "Code Entity Space"
        Controller["streamUploadedFile() in index.ts"]
        Validator["isUnsafeFilePath()"]
        StreamUtils["streamStorageFile() in storageUtils.ts"]
        Provider["StorageProviderFactory"]
    end

    Upload --> Provider
    Stream --> Controller
    Controller -->|"Validates UUID & Path"| Validator
    Validator -->|"Calls"| StreamUtils
    StreamUtils -->|"Delegates"| Provider

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Flow of file requests through validation and streaming code entities.*

**Sources:** [packages/server/src/controllers/get-upload-file/index.ts:11-71](), [packages/components/src/storageUtils.ts:87-95]()

## Security & Path Validation

To protect against vulnerabilities such as path traversal and MIME spoofing, Flowise validates file paths and inputs prior to execution [packages/server/src/controllers/get-upload-file/index.ts:21-33](). Request logging and sanitization helpers in `logger.ts` also mask sensitive fields and headers before persisting logs [packages/server/src/utils/logger.ts:57-90]().

**Sources:** [packages/server/src/controllers/get-upload-file/index.ts:21-33](), [packages/server/src/utils/logger.ts:57-90]()

---

For detailed technical breakdowns, refer to the child pages:
- [Multi-Backend Storage System (#7.1)]() — Covers `storageUtils.ts`, configuration options, and backend implementations.
- [File Upload & Processing (#7.2)]() — Covers upload workflows, MIME validation, and multi-modal support.
- [Document Loaders & Web Scraping (#7.3)]() — Covers scrapers (Puppeteer, Playwright, Cheerio) and document loaders.

---

# Page: Multi-Backend Storage System

# Multi-Backend Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/jest.config.js](packages/components/jest.config.js)
- [packages/components/nodes/agentflow/utils.ts](packages/components/nodes/agentflow/utils.ts)
- [packages/components/nodes/documentloaders/S3Directory/S3Directory.ts](packages/components/nodes/documentloaders/S3Directory/S3Directory.ts)
- [packages/components/nodes/documentloaders/S3File/S3File.ts](packages/components/nodes/documentloaders/S3File/S3File.ts)
- [packages/components/src/followUpPrompts.ts](packages/components/src/followUpPrompts.ts)
- [packages/components/src/storage/S3StorageProvider.ts](packages/components/src/storage/S3StorageProvider.ts)
- [packages/components/src/storageUtils.ts](packages/components/src/storageUtils.ts)
- [packages/server/src/controllers/get-upload-file/index.ts](packages/server/src/controllers/get-upload-file/index.ts)
- [packages/server/src/controllers/webhook/index.test.ts](packages/server/src/controllers/webhook/index.test.ts)
- [packages/server/src/services/validation/index.ts](packages/server/src/services/validation/index.ts)
- [packages/server/src/services/validation/validateFlowData.test.ts](packages/server/src/services/validation/validateFlowData.test.ts)
- [packages/server/src/utils/logger.ts](packages/server/src/utils/logger.ts)
- [packages/ui/src/ui-component/extended/FollowUpPrompts.jsx](packages/ui/src/ui-component/extended/FollowUpPrompts.jsx)
- [packages/ui/src/ui-component/markdown/Markdown.css](packages/ui/src/ui-component/markdown/Markdown.css)
- [packages/ui/src/views/agentexecutions/NodeExecutionDetails.jsx](packages/ui/src/views/agentexecutions/NodeExecutionDetails.jsx)

</details>



## Purpose and Scope

This document details Flowise's multi-backend storage system, which establishes a unified storage abstraction layer (`storageUtils.ts`) and factory pattern (`StorageProviderFactory`) across multiple backend targets: local filesystem, AWS S3, Google Cloud Storage (GCS), and Azure Blob Storage. The system handles chat attachments, multimodal image persistence, document loader binaries, and centralized logging transports, ensuring secure path validation and organization-scoped storage quotas.

Sources: [packages/components/src/storageUtils.ts:1-103](), [packages/components/src/storage/S3StorageProvider.ts:20-60]()

## Architecture Overview

The multi-backend architecture decouples high-level application services (such as chatflow execution, document loading, and Winston logging) from low-level storage APIs by routing all filesystem and cloud blob operations through a unified proxy (`storageUtils.ts`) managed by `StorageProviderFactory`.

### Storage Abstraction Layer

```mermaid
graph TB
    subgraph "ApplicationLayer"
        FileUpload["File Upload Handler"]
        ChatFlow["Chatflow Execution"]
        DocLoader["S3_DocumentLoaders"]
        Logger["logger.ts"]
    end
    
    subgraph "StorageUtilsProxy [storageUtils.ts]"
        GetType["getStorageType()"]
        AddFiles["addBase64FilesToStorage()"]
        AddSingle["addSingleFileToStorage()"]
        GetFiles["getFileFromStorage()"]
        RemoveFiles["removeFilesFromStorage()"]
        ListFiles["getFilesListFromStorage()"]
        Quota["getStorageSize()"]
    end
    
    subgraph "StorageProviderFactory"
        Factory["StorageProviderFactory.getProvider()"]
    end
    
    subgraph "BackendImplementations"
        LocalFS["LocalStorageProvider"]
        S3Client["S3StorageProvider"]
        GCSClient["GCSStorageProvider"]
        AzureClient["AzureStorageProvider"]
    end
    
    FileUpload --> AddFiles
    ChatFlow --> GetFiles
    DocLoader --> GetFiles
    
    AddFiles --> Factory
    GetFiles --> Factory
    RemoveFiles --> Factory
    
    Factory -->|"STORAGE_TYPE=local"| LocalFS
    Factory -->|"STORAGE_TYPE=s3"| S3Client
    Factory -->|"STORAGE_TYPE=gcs"| GCSClient
    Factory -->|"STORAGE_TYPE=azure"| AzureClient
```

Sources: [packages/components/src/storageUtils.ts:6-103](), [packages/server/src/utils/logger.ts:11-15]()

### Storage Backend Selection Flow

The `getStorageType()` utility inspects the `STORAGE_TYPE` environment variable to instantiate the correct provider subclass.

```mermaid
flowchart TD
    Start["Application calls storageUtils function"] --> GetProvider["StorageProviderFactory.getProvider()"]
    GetProvider --> CheckEnv{"process.env.STORAGE_TYPE"}
    
    CheckEnv -->|"undefined or 'local'"| Local["Return LocalStorageProvider"]
    CheckEnv -->|"'s3'"| S3["Return S3StorageProvider"]
    CheckEnv -->|"'gcs'"| GCS["Return GCSStorageProvider"]
    CheckEnv -->|"'azure'"| Azure["Return AzureStorageProvider"]
    
    Local --> LocalOps["fs.readFileSync()<br/>fs.writeFileSync()"]
    S3 --> S3Ops["AWS SDK v3<br/>PutObjectCommand / GetObjectCommand"]
    GCS --> GCSOps["Google Cloud Storage SDK<br/>file.download()"]
    Azure --> AzureOps["Azure Blob Storage SDK"]
```

Sources: [packages/components/src/storageUtils.ts:63-65](), [packages/components/src/storage/S3StorageProvider.ts:20-68]()

## Configuration

### Local Filesystem Configuration

When operating under local storage, files are written directly to the server's disk. The root path defaults to `.flowise/storage` inside the home directory but can be explicitly customized using `BLOB_STORAGE_PATH`.

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `STORAGE_TYPE` | Selects the active storage provider (`local`, `s3`, `gcs`, `azure`) | `local` |
| `BLOB_STORAGE_PATH` | Overrides the base filesystem path for local storage | `~/.flowise/storage` |

The `getStoragePath()` function evaluates `BLOB_STORAGE_PATH`, ensures the directory hierarchy exists via `fs.mkdirSync`, and returns the absolute path:
[packages/components/src/storageUtils.ts:50-58]()

Sources: [packages/components/src/storageUtils.ts:50-58]()

### Cloud Storage Configuration

Cloud-backed configurations require specific connection credentials. For instance, `S3StorageProvider` initializes its client using environment variables such as `S3_STORAGE_ACCESS_KEY_ID`, `S3_STORAGE_SECRET_ACCESS_KEY`, `S3_STORAGE_REGION`, `S3_STORAGE_BUCKET_NAME`, and `S3_ENDPOINT_URL` [packages/components/src/storage/S3StorageProvider.ts:33-56](). Document loaders like `S3` and `S3 Directory` also leverage AWS credential utilities [packages/components/nodes/documentloaders/S3File/S3File.ts:51-57](), [packages/components/nodes/documentloaders/S3Directory/S3Directory.ts:43-49]().

Sources: [packages/components/src/storage/S3StorageProvider.ts:33-56](), [packages/components/nodes/documentloaders/S3File/S3File.ts:51-57]()

## Core Storage Operations

The `storageUtils.ts` module exports standardized asynchronous wrappers that delegate directly to the active provider implementation.

### File Addition Operations

| Function | Description | Implementation Pointer |
|----------|-------------|------------------------|
| `addBase64FilesToStorage` | Decodes base64 data URIs and persists them under an organization/chatflow namespace | [packages/components/src/storageUtils.ts:6-14]() |
| `addArrayFilesToStorage` | Stores an array of file buffers under specified path segments | [packages/components/src/storageUtils.ts:16-25]() |
| `addSingleFileToStorage` | Persists a single `Buffer` with given mime type and path segments | [packages/components/src/storageUtils.ts:27-30]() |

Sources: [packages/components/src/storageUtils.ts:6-30]()

### File Retrieval and Management

| Function | Description | Implementation Pointer |
|----------|-------------|------------------------|
| `getFileFromStorage` | Fetches a file `Buffer` from storage given path segments | [packages/components/src/storageUtils.ts:37-40]() |
| `streamStorageFile` | Obtains a `ReadStream` or `Buffer` for streaming large files or media | [packages/components/src/storageUtils.ts:87-95]() |
| `getFilesListFromStorage` | Enumerates `FileInfo[]` objects within a storage prefix | [packages/components/src/storageUtils.ts:42-45]() |
| `removeFilesFromStorage` | Deletes designated files or paths, returning consumption updates | [packages/components/src/storageUtils.ts:67-70]() |
| `removeFolderFromStorage` | Recursively removes an entire folder prefix from storage | [packages/components/src/storageUtils.ts:82-85]() |

Sources: [packages/components/src/storageUtils.ts:37-95]()

## Quota and Size Management

Storage consumption is tracked per organization to enforce workspace limits.

*   **`getStorageSize(orgId)`**: Delegates to the active provider to aggregate the total size (in bytes) of all objects stored under a specific `orgId` namespace [packages/components/src/storageUtils.ts:100-103]().
*   **Result Calculations**: Storage modification operations return updated metrics (e.g., `StorageSizeResult`) used by higher-level service controllers to validate tenant limits.

Sources: [packages/components/src/storageUtils.ts:100-103](), [packages/components/src/storage/S3StorageProvider.ts:93-95]()

## Integration with Logging

The storage system integrates directly with application logging. Winston loggers in `packages/server/src/utils/logger.ts` retrieve cloud-appropriate transport configurations via `StorageProviderFactory.getProvider().getLoggerTransports(...)`, enabling server logs, error logs, request logs, and audit logs to be streamed directly to cloud object storage when running in containerized environments [packages/server/src/utils/logger.ts:11-15](), [packages/server/src/utils/logger.ts:39-47]().

Sources: [packages/server/src/utils/logger.ts:11-15](), [packages/server/src/utils/logger.ts:39-47]()

## Secure File Store & Streaming

Security is strictly enforced through tenant scoping, UUID checks, and path traversal prevention.

### Secure File Streaming Data Flow

```mermaid
sequenceDiagram
    participant Client
    participant Controller as "streamUploadedFile [index.ts]"
    participant Utils as "storageUtils [storageUtils.ts]"
    participant DB as "AppDataSource"

    Client->>Controller: GET /api/v1/get-upload-file?chatflowId=...
    Controller->>Controller: validate chatflowId (isValidUUID)
    Controller->>Controller: validate fileName (isUnsafeFilePath)
    Controller->>DB: find ChatFlow & Workspace
    DB-->>Controller: return orgId
    Controller->>Utils: streamStorageFile(chatflowId, chatId, fileName, orgId)
    Utils-->>Controller: return ReadStream | Buffer
    Controller->>Client: pipe(res) or res.send()
```

1.  **UUID & Path Validation**: Incoming requests are validated to ensure `chatflowId` is a valid UUID and `fileName` does not contain directory traversal sequences (`isUnsafeFilePath`) [packages/server/src/controllers/get-upload-file/index.ts:22-33]().
2.  **Organization Scoping**: The server resolves the associated organization (`orgId`) from the database to restrict file access to authorized tenants [packages/server/src/controllers/get-upload-file/index.ts:38-51]().
3.  **Root Anchoring**: Local paths are anchored to `BLOB_STORAGE_PATH` via `getStoragePath()` to prevent escape from the designated storage root [packages/components/src/storageUtils.ts:50-58]().

Sources: [packages/server/src/controllers/get-upload-file/index.ts:11-71](), [packages/components/src/storageUtils.ts:50-58]()

## Multimodal Storage Handling

In multimodal agent flows, the storage system manages image attachments and artifacts:

*   **Base64 Conversion**: `storedFileToBase64` fetches stored files and encodes them into base64 data URLs for LLM API consumption [packages/components/nodes/agentflow/utils.ts:62-65]().
*   **Persistence**: `saveImageToStorage` persists incoming image buffers via `addSingleFileToStorage` [packages/components/nodes/agentflow/utils.ts:68-84]().
*   **Token Optimization**: `revertBase64ImagesToFileRefs` strips bulky base64 payloads after model invocation, replacing them with lightweight references to keep chat history efficient [packages/components/nodes/agentflow/utils.ts:170-181]().

Sources: [packages/components/nodes/agentflow/utils.ts:61-181]()

---

# Page: File Upload & Processing

# File Upload & Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/documentloaders/File/File.ts](packages/components/nodes/documentloaders/File/File.ts)
- [packages/server/src/controllers/openai-assistants-vector-store/index.ts](packages/server/src/controllers/openai-assistants-vector-store/index.ts)
- [packages/server/src/controllers/openai-assistants/index.ts](packages/server/src/controllers/openai-assistants/index.ts)
- [packages/server/src/controllers/text-to-speech/index.ts](packages/server/src/controllers/text-to-speech/index.ts)
- [packages/server/src/routes/openai-assistants-files/index.ts](packages/server/src/routes/openai-assistants-files/index.ts)
- [packages/server/src/routes/text-to-speech/index.ts](packages/server/src/routes/text-to-speech/index.ts)
- [packages/server/src/services/openai-assistants-vector-store/index.ts](packages/server/src/services/openai-assistants-vector-store/index.ts)
- [packages/server/src/services/openai-assistants/index.ts](packages/server/src/services/openai-assistants/index.ts)
- [packages/server/src/services/text-to-speech/index.ts](packages/server/src/services/text-to-speech/index.ts)
- [packages/server/src/utils/createAttachment.ts](packages/server/src/utils/createAttachment.ts)
- [packages/ui/src/assets/images/langchain.png](packages/ui/src/assets/images/langchain.png)
- [packages/ui/src/themes/compStyleOverride.js](packages/ui/src/themes/compStyleOverride.js)
- [packages/ui/src/ui-component/dialog/ChatflowConfigurationDialog.jsx](packages/ui/src/ui-component/dialog/ChatflowConfigurationDialog.jsx)
- [packages/ui/src/ui-component/extended/AllowedDomains.jsx](packages/ui/src/ui-component/extended/AllowedDomains.jsx)
- [packages/ui/src/ui-component/extended/AnalyseFlow.jsx](packages/ui/src/ui-component/extended/AnalyseFlow.jsx)
- [packages/ui/src/ui-component/extended/ChatFeedback.jsx](packages/ui/src/ui-component/extended/ChatFeedback.jsx)
- [packages/ui/src/ui-component/extended/FileUpload.jsx](packages/ui/src/ui-component/extended/FileUpload.jsx)
- [packages/ui/src/ui-component/extended/Leads.jsx](packages/ui/src/ui-component/extended/Leads.jsx)
- [packages/ui/src/ui-component/extended/McpServer.jsx](packages/ui/src/ui-component/extended/McpServer.jsx)
- [packages/ui/src/ui-component/extended/OverrideConfig.jsx](packages/ui/src/ui-component/extended/OverrideConfig.jsx)
- [packages/ui/src/ui-component/extended/PostProcessing.jsx](packages/ui/src/ui-component/extended/PostProcessing.jsx)
- [packages/ui/src/ui-component/extended/RateLimit.jsx](packages/ui/src/ui-component/extended/RateLimit.jsx)
- [packages/ui/src/ui-component/extended/SpeechToText.jsx](packages/ui/src/ui-component/extended/SpeechToText.jsx)
- [packages/ui/src/ui-component/extended/StarterPrompts.jsx](packages/ui/src/ui-component/extended/StarterPrompts.jsx)

</details>



This document covers the file upload and processing system in Flowise, including validation mechanisms, storage integration, and multi-modal image processing for AI models. It details the server-side attachment creation logic, security mitigations for CVE-2025-61687, and the UI configuration components.

## Overview

Flowise supports file uploads as part of user interactions with chatflows and agentflows. The system handles:
- **Validation**: MIME type verification, path traversal prevention, and filename sanitization [packages/server/src/utils/createAttachment.ts:35-40]().
- **Storage**: Integration with multi-backend storage system via `addArrayFilesToStorage` [packages/server/src/utils/createAttachment.ts:158-166]().
- **Processing**: Conversion of uploaded files for use with AI models, including PDF page strategies [packages/server/src/utils/createAttachment.ts:77-108]().
- **Multi-Modal Support**: Automatic image injection into vision-capable language models.
- **Speech-to-Text**: Handling audio file uploads for transcription via providers like OpenAI Whisper or AssemblyAI [packages/ui/src/ui-component/extended/SpeechToText.jsx:32-38]().

The file upload system implements security measures to prevent attacks, including **CVE-2025-61687** mitigation for MIME type spoofing [packages/server/src/utils/createAttachment.ts:147-151]().

Sources: [packages/server/src/utils/createAttachment.ts:29-166](), [packages/ui/src/ui-component/extended/SpeechToText.jsx:32-38]()

## File Attachment Creation Flow

The `createFileAttachment` function in `packages/server/src/utils/createAttachment.ts` manages the lifecycle of an uploaded file, from validation to storage and metadata extraction.

### Attachment Processing Sequence

Title: File Attachment Creation Flow
```mermaid
sequenceDiagram
    participant Client as "Client (UI/API)"
    participant Controller as "createFileAttachment()"
    participant DB as "AppDataSource (TypeORM)"
    participant Valid as "validateFileMimeTypeAndExtensionMatch()"
    participant Storage as "addArrayFilesToStorage()"
    participant Cache as "usageCacheManager"

    Client->>Controller: "POST /api/v1/attachments/:chatflowId/:chatId"
    Controller->>Controller: "isValidUUID(chatflowid)"
    Controller->>Controller: "isPathTraversal(chatflowid)"
    
    Controller->>DB: "findOneBy(ChatFlow, {id: chatflowid})"
    DB-->>Controller: "chatflow (with chatbotConfig)"
    
    Note over Controller: "Parse chatbotConfig.fullFileUpload"
    
    alt "File Upload Disabled"
        Controller-->>Client: "400 Bad Request"
    end

    loop "For each file in req.files"
        Controller->>Valid: "validateFileMimeTypeAndExtensionMatch(file.originalname, file.mimetype)"
        Note right of Valid: "Mitigation for CVE-2025-61687"
        
        Controller->>Cache: "checkStorage(orgId, subscriptionId, usageCacheManager)"
        
        Controller->>Storage: "addArrayFilesToStorage(file.mimetype, fileBuffer, file.originalname, ...)"
        Storage-->>Controller: "{ path: storagePath, totalSize }"
        
        Controller->>Cache: "updateStorageUsage(orgId, workspaceId, totalSize)"
    end
    
    Controller-->>Client: "200 OK (fileAttachments[])"
```

Sources: [packages/server/src/utils/createAttachment.ts:29-180]()

## Security & Validation

### MIME Type and Extension Match (CVE-2025-61687)
To prevent MIME type spoofing (e.g., uploading a `.js` file disguised as `text/plain`), Flowise implements strict match validation. This ensures the file extension aligns with the declared MIME type before the file is persisted to storage. This check is enforced both during standard chatflow attachment creation [packages/server/src/utils/createAttachment.ts:147-151]() and OpenAI Assistant file uploads [packages/server/src/controllers/openai-assistants/index.ts:134-135]().

| Function | Purpose | Location |
|---|---|---|
| `validateFileMimeTypeAndExtensionMatch` | Server-side validation helper against CVE-2025-61687 | [packages/server/src/utils/createAttachment.ts:150]() |
| `mapMimeTypeToInputField` | Maps MIME types to internal Flowise input fields | [packages/server/src/utils/createAttachment.ts:8]() |
| `mapExtToInputField` | Maps file extensions to internal Flowise input fields | [packages/server/src/utils/createAttachment.ts:7]() |

Sources: [packages/server/src/utils/createAttachment.ts:147-151](), [packages/server/src/controllers/openai-assistants/index.ts:131-142]()

### Path Traversal & UUID Validation
The system prevents directory traversal attacks by sanitizing parameters used in storage path construction.

- **`isValidUUID`**: Validates UUID format for `chatflowId` [packages/server/src/utils/createAttachment.ts:35-37]().
- **`isPathTraversal`**: Detects dangerous path traversal sequences in `chatflowId` or `chatId` [packages/server/src/utils/createAttachment.ts:38-40]().

Sources: [packages/server/src/utils/createAttachment.ts:35-40]()

## UI Configuration Components

Flowise provides several UI components within the `ChatflowConfigurationDialog` component to manage how files and media are handled [packages/ui/src/ui-component/dialog/ChatflowConfigurationDialog.jsx:88-109]().

### FileUpload Component
The `FileUpload` component (`packages/ui/src/ui-component/extended/FileUpload.jsx`) allows administrators to configure upload settings per Chatflow.

| Property | Type | Description |
|---|---|---|
| `status` | Boolean | Enables/Disables file upload in the chat interface [packages/ui/src/ui-component/extended/FileUpload.jsx:87]() |
| `allowedUploadFileTypes` | String | Comma-separated list of allowed MIME types [packages/ui/src/ui-component/extended/FileUpload.jsx:88]() |
| `pdfFile.usage` | String | PDF processing strategy: `perPage` or `perFile` [packages/ui/src/ui-component/extended/FileUpload.jsx:89-91]() |

### SpeechToText Component
The `SpeechToText` component configures audio file processing for voice input, supporting providers such as `OPENAI_WHISPER`, `ASSEMBLYAI_TRANSCRIBE`, `LOCALAI_STT`, `AZURE_COGNITIVE`, and `GROQ_WHISPER` [packages/ui/src/ui-component/extended/SpeechToText.jsx:32-38]().

### Configuration Data Flow

Title: UI Configuration Data Flow
```mermaid
graph TD
    subgraph "UI Layer"
        CFG["ChatflowConfigurationDialog.jsx"] --> FU["FileUpload.jsx"]
        CFG --> STT["SpeechToText.jsx"]
        FU --> |"onSave()"| API["chatflowsApi.updateChatflow()"]
        STT --> |"onSave()"| API
    end

    subgraph "Server Layer"
        API --> |"PUT /api/v1/chatflows/:id"| ENT["ChatFlow Entity"]
        ENT --> |"chatbotConfig (JSON)"| DB[("Database")]
        ENT --> |"speechToText (JSON)"| DB
    end

    subgraph "Security"
        DB -.-> |"Validation at runtime"| VAL["validateFileMimeTypeAndExtensionMatch()"]
    end
```

Sources: [packages/ui/src/ui-component/extended/FileUpload.jsx:84-130](), [packages/ui/src/ui-component/extended/SpeechToText.jsx:32-80](), [packages/ui/src/ui-component/dialog/ChatflowConfigurationDialog.jsx:188-189]()

## Multi-Modal Image Handling

For vision-capable models, uploaded images are processed into standard message payloads:
1. **Detection**: The server identifies image MIME types using mapping utilities [packages/server/src/utils/createAttachment.ts:8]().
2. **Base64 Handling**: If `req.body.base64` is set, buffers are processed accordingly [packages/server/src/utils/createAttachment.ts:130-131]().
3. **Storage Persistence**: Images are stored via `addArrayFilesToStorage` and associated with the chat message context [packages/server/src/utils/createAttachment.ts:158-166]().

Sources: [packages/server/src/utils/createAttachment.ts:127-166]()

---

# Page: Document Loaders & Web Scraping

# Document Loaders & Web Scraping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/ApifyApi.credential.ts](packages/components/credentials/ApifyApi.credential.ts)
- [packages/components/credentials/UnstructuredApi.credential.ts](packages/components/credentials/UnstructuredApi.credential.ts)
- [packages/components/nodes/documentloaders/API/api.svg](packages/components/nodes/documentloaders/API/api.svg)
- [packages/components/nodes/documentloaders/Airtable/Airtable.ts](packages/components/nodes/documentloaders/Airtable/Airtable.ts)
- [packages/components/nodes/documentloaders/Airtable/airtable.svg](packages/components/nodes/documentloaders/Airtable/airtable.svg)
- [packages/components/nodes/documentloaders/ApifyWebsiteContentCrawler/ApifyWebsiteContentCrawler.ts](packages/components/nodes/documentloaders/ApifyWebsiteContentCrawler/ApifyWebsiteContentCrawler.ts)
- [packages/components/nodes/documentloaders/ApifyWebsiteContentCrawler/apify-symbol-transparent.svg](packages/components/nodes/documentloaders/ApifyWebsiteContentCrawler/apify-symbol-transparent.svg)
- [packages/components/nodes/documentloaders/Cheerio/Cheerio.ts](packages/components/nodes/documentloaders/Cheerio/Cheerio.ts)
- [packages/components/nodes/documentloaders/Cheerio/cheerio.svg](packages/components/nodes/documentloaders/Cheerio/cheerio.svg)
- [packages/components/nodes/documentloaders/Confluence/confluence.svg](packages/components/nodes/documentloaders/Confluence/confluence.svg)
- [packages/components/nodes/documentloaders/Csv/Csv.ts](packages/components/nodes/documentloaders/Csv/Csv.ts)
- [packages/components/nodes/documentloaders/Docx/Docx.ts](packages/components/nodes/documentloaders/Docx/Docx.ts)
- [packages/components/nodes/documentloaders/Figma/Figma.ts](packages/components/nodes/documentloaders/Figma/Figma.ts)
- [packages/components/nodes/documentloaders/Folder/Folder.ts](packages/components/nodes/documentloaders/Folder/Folder.ts)
- [packages/components/nodes/documentloaders/Gitbook/Gitbook.ts](packages/components/nodes/documentloaders/Gitbook/Gitbook.ts)
- [packages/components/nodes/documentloaders/Gitbook/gitbook.svg](packages/components/nodes/documentloaders/Gitbook/gitbook.svg)
- [packages/components/nodes/documentloaders/Github/Github.ts](packages/components/nodes/documentloaders/Github/Github.ts)
- [packages/components/nodes/documentloaders/Json/Json.ts](packages/components/nodes/documentloaders/Json/Json.ts)
- [packages/components/nodes/documentloaders/Json/json.svg](packages/components/nodes/documentloaders/Json/json.svg)
- [packages/components/nodes/documentloaders/Jsonlines/Jsonlines.ts](packages/components/nodes/documentloaders/Jsonlines/Jsonlines.ts)
- [packages/components/nodes/documentloaders/Jsonlines/jsonlines.svg](packages/components/nodes/documentloaders/Jsonlines/jsonlines.svg)
- [packages/components/nodes/documentloaders/Notion/NotionDB.ts](packages/components/nodes/documentloaders/Notion/NotionDB.ts)
- [packages/components/nodes/documentloaders/Notion/NotionFolder.ts](packages/components/nodes/documentloaders/Notion/NotionFolder.ts)
- [packages/components/nodes/documentloaders/Notion/NotionPage.ts](packages/components/nodes/documentloaders/Notion/NotionPage.ts)
- [packages/components/nodes/documentloaders/Notion/notionTableFix.test.ts](packages/components/nodes/documentloaders/Notion/notionTableFix.test.ts)
- [packages/components/nodes/documentloaders/Notion/notionTableFix.ts](packages/components/nodes/documentloaders/Notion/notionTableFix.ts)
- [packages/components/nodes/documentloaders/Pdf/Pdf.ts](packages/components/nodes/documentloaders/Pdf/Pdf.ts)
- [packages/components/nodes/documentloaders/PlainText/PlainText.ts](packages/components/nodes/documentloaders/PlainText/PlainText.ts)
- [packages/components/nodes/documentloaders/PlainText/plaintext.svg](packages/components/nodes/documentloaders/PlainText/plaintext.svg)
- [packages/components/nodes/documentloaders/Playwright/Playwright.ts](packages/components/nodes/documentloaders/Playwright/Playwright.ts)
- [packages/components/nodes/documentloaders/Playwright/playwright.svg](packages/components/nodes/documentloaders/Playwright/playwright.svg)
- [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts](packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts)
- [packages/components/nodes/documentloaders/S3File/README.md](packages/components/nodes/documentloaders/S3File/README.md)
- [packages/components/nodes/documentloaders/Text/Text.ts](packages/components/nodes/documentloaders/Text/Text.ts)
- [packages/components/nodes/documentloaders/Unstructured/README.md](packages/components/nodes/documentloaders/Unstructured/README.md)
- [packages/components/nodes/documentloaders/Unstructured/Unstructured.ts](packages/components/nodes/documentloaders/Unstructured/Unstructured.ts)
- [packages/components/nodes/documentloaders/Unstructured/UnstructuredFile.ts](packages/components/nodes/documentloaders/Unstructured/UnstructuredFile.ts)
- [packages/ui/src/ui-component/dialog/ManageScrapedLinksDialog.jsx](packages/ui/src/ui-component/dialog/ManageScrapedLinksDialog.jsx)
- [packages/ui/src/views/canvas/AddNodes.jsx](packages/ui/src/views/canvas/AddNodes.jsx)
- [packages/ui/src/views/canvas/CanvasNode.jsx](packages/ui/src/views/canvas/CanvasNode.jsx)
- [packages/ui/src/views/canvas/StickyNote.jsx](packages/ui/src/views/canvas/StickyNote.jsx)
- [packages/ui/src/views/credentials/index.jsx](packages/ui/src/views/credentials/index.jsx)
- [packages/ui/src/views/variables/index.jsx](packages/ui/src/views/variables/index.jsx)

</details>



## Purpose and Scope

This document describes the document loader subsystem in Flowise, which serves as the bridge between external data sources and the AI execution engine. Document loaders fetch, parse, and convert content from various formats (PDF, CSV, JSON, Airtable, Docx, Text, etc.) and web sources into `Document` objects from `@langchain/core/documents`. These objects contain `pageContent` (text) and `metadata` (source info, page numbers, etc.) for downstream processing by text splitters and vector stores.

This page covers:
- Web scraping implementations: Puppeteer, Playwright, and Cheerio scrapers.
- File-based loaders: PDF, CSV, JSON, Docx, Text, and Folder loaders.
- SaaS and Cloud loaders: Airtable, Confluence, Notion, GitHub, and S3 files.
- Advanced scraping and parsing services: FireCrawl and Unstructured.io.
- UI components and utilities: `ManageScrapedLinksDialog` and `AddNodes`.

Related documentation: For vector store integration and upserting, see page 8.3. For file upload validation and storage backends, see page 7.1 and 7.2.

Sources: [packages/components/nodes/documentloaders/Folder/Folder.ts:1-14](), [packages/components/nodes/documentloaders/Csv/Csv.ts:1-5]()

---

## Document Loader Architecture

All document loaders in Flowise implement the `INode` interface defined in `packages/components/src/Interface.ts` and are categorized under `"Document Loaders"` [packages/components/nodes/documentloaders/Airtable/Airtable.ts:10-29](). They follow a standard lifecycle: initialization via `init()`, data fetching, optional splitting via `TextSplitter`, and output formatting.

### Core Class Hierarchy & Code Entities

The diagram below bridges natural language space to code entity space, illustrating how concrete loader implementations map to LangChain base classes and Flowise node definitions.

Title: Document Loader Class Relationships
```mermaid
classDiagram
    class INode {
        <<interface>>
        +label: string
        +name: string
        +version: number
        +inputs: INodeParams[]
        +outputs: INodeOutputsValue[]
        +init(nodeData, _, options): Promise~any~
    }
    
    class BaseDocumentLoader {
        <<LangChain>>
        +load(): Promise~Document[]~
    }

    class Folder_DocumentLoaders {
        +folderPath: string
        +recursive: boolean
        +init(nodeData): Promise~any~
    }

    class Airtable_DocumentLoaders {
        +baseId: string
        +tableId: string
        +init(nodeData, _, options): Promise~any~
    }

    class Csv_DocumentLoaders {
        +getFiles(nodeData)
        +getFileData(file, options, fromStorage)
        +init(nodeData, _, options): Promise~any~
    }

    class Json_DocumentLoaders {
        +init(nodeData, _, options): Promise~any~
    }

    class Text_DocumentLoaders {
        +init(nodeData, _, options): Promise~any~
    }

    INode <|.. Folder_DocumentLoaders
    INode <|.. Airtable_DocumentLoaders
    INode <|.. Csv_DocumentLoaders
    INode <|.. Json_DocumentLoaders
    INode <|.. Text_DocumentLoaders
    Folder_DocumentLoaders ..> BaseDocumentLoader : uses DirectoryLoader
```

Sources: [packages/components/nodes/documentloaders/Folder/Folder.ts:15-117](), [packages/components/nodes/documentloaders/Airtable/Airtable.ts:10-142](), [packages/components/nodes/documentloaders/Csv/Csv.ts:6-19](), [packages/components/nodes/documentloaders/Json/Json.ts:35-46](), [packages/components/nodes/documentloaders/Text/Text.ts:7-18]()

---

## Web Scraping Loaders

Flowise provides specialized web scraping nodes designed for different rendering and extraction demands.

### Puppeteer and Playwright Web Scrapers
These loaders utilize headless browser automation (`PuppeteerWebBaseLoader` and `PlaywrightWebBaseLoader`) to render and extract content from JavaScript-heavy single-page applications.
- **URL Validation**: Employs `linkifyjs` via `test(url)` to ensure valid URL inputs before execution [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:4-37](), [packages/components/nodes/documentloaders/Playwright/Playwright.ts:9-41]().
- **Wait Strategies**: Supports multiple lifecycle wait options like `load`, `domcontentloaded`, `networkidle0`, and `networkidle2` (Puppeteer) or `commit` and `networkidle` (Playwright) [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:77-105](), [packages/components/nodes/documentloaders/Playwright/Playwright.ts:81-106]().
- **Selective CSS Extraction**: Allows specifying a `cssSelector` input to isolate text extraction to targeted DOM elements instead of the entire page body [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:115-121](), [packages/components/nodes/documentloaders/Playwright/Playwright.ts:119-125]().

### Cheerio Web Scraper
`Cheerio_DocumentLoaders` is a lightweight alternative that fetches static HTML via `CheerioWebBaseLoader` [packages/components/nodes/documentloaders/Cheerio/Cheerio.ts:3-117]().
- **Security Protections**: Integrates `checkDenyList(url)` and `secureFetch` to block SSRF attacks and enforce domain security policies [packages/components/nodes/documentloaders/Cheerio/Cheerio.ts:9-164]().
- **Selector Parsing**: Validates CSS selectors using the `css-what` library parser (`parse(selector)`) during initialization [packages/components/nodes/documentloaders/Cheerio/Cheerio.ts:5-147]().
- **PDF Skips**: Automatically bypasses `.pdf` extensions since Cheerio cannot parse binary PDF streams [packages/components/nodes/documentloaders/Cheerio/Cheerio.ts:152-158]().

Sources: [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:1-163](), [packages/components/nodes/documentloaders/Playwright/Playwright.ts:1-167](), [packages/components/nodes/documentloaders/Cheerio/Cheerio.ts:1-165]()

---

## File and Folder Loaders

### Folder Loader
`Folder_DocumentLoaders` uses LangChain's `DirectoryLoader` to recursively or flatly traverse local directories [packages/components/nodes/documentloaders/Folder/Folder.ts:5-144]().
- **Path Traversal Defense**: Calls `isPathTraversal(folderPath)` to prevent malicious path traversal exploits targeting the server filesystem [packages/components/nodes/documentloaders/Folder/Folder.ts:13-135]().
- **Extension Routing**: Maps file extensions to corresponding loaders (e.g., `.pdf` to `PDFLoader`, `.docx` to `DocxLoader`, `.csv` to `CSVLoader`, `.jsonl` to `JSONLinesLoader`, and spreadsheet formats `.xlsx` / `.xls` to `LoadOfSheet`) [packages/components/nodes/documentloaders/Folder/Folder.ts:142-164]().

### Structured Data Loaders: PDF, CSV, JSON, Text, and Docx
- **PDF Loader**: `Pdf_DocumentLoaders` supports `perPage` and `perFile` document splitting modes, with optional legacy build configurations [packages/components/nodes/documentloaders/Pdf/Pdf.ts:42-63]().
- **CSV Loader**: `Csv_DocumentLoaders` processes local or storage-backed CSV files, supporting single column extraction via `columnName` [packages/components/nodes/documentloaders/Csv/Csv.ts:41-47]().
- **JSON Loader**: `Json_DocumentLoaders` supports pointer extraction via `jsonpointer` and a `separateByObject` toggle that treats individual items in a JSON array as separate chunks [packages/components/nodes/documentloaders/Json/Json.ts:6-76]().
- **Text Loader**: `Text_DocumentLoaders` parses code and plain text files across extensive source code extensions (`.txt`, `.js`, `.py`, `.ts`, `.md`, etc.) [packages/components/nodes/documentloaders/Text/Text.ts:30-35]().

Sources: [packages/components/nodes/documentloaders/Folder/Folder.ts:1-164](), [packages/components/nodes/documentloaders/Csv/Csv.ts:1-149](), [packages/components/nodes/documentloaders/Json/Json.ts:1-174](), [packages/components/nodes/documentloaders/Text/Text.ts:1-174](), [packages/components/nodes/documentloaders/Pdf/Pdf.ts:1-108]()

---

## SaaS and Cloud Integration

### Airtable Loader
`Airtable_DocumentLoaders` connects to Airtable bases using Axios to query table records [packages/components/nodes/documentloaders/Airtable/Airtable.ts:1-143]().
- **Credentials**: Relies on `airtableApi` credentials resolved through `getCredentialData()` [packages/components/nodes/documentloaders/Airtable/Airtable.ts:32-37]().
- **Filtering & Fields**: Supports `filterByFormula` formulas and `fields` inclusion lists to restrict returned attributes [packages/components/nodes/documentloaders/Airtable/Airtable.ts:71-126]().

### GitHub Loader
`Github_DocumentLoaders` utilizes `GithubRepoLoader` to ingest repository content [packages/components/nodes/documentloaders/Github/Github.ts:4-173]().
- **Enterprise Settings**: Exposes `githubBaseUrl` and `githubInstanceApi` for custom GitHub Enterprise domains [packages/components/nodes/documentloaders/Github/Github.ts:65-81]().
- **Ignore Rules**: Supports `ignorePath` string arrays to skip specific file patterns during traversal [packages/components/nodes/documentloaders/Github/Github.ts:83-91]().

### Unstructured.io & Cloud Files
- **Unstructured File Loader**: `UnstructuredFile_DocumentLoaders` integrates with Unstructured.io APIs (`unstructuredAPIUrl`) supporting strategies like `hi_res`, `fast`, `ocr_only`, and `auto`, along with `skipInferTableTypes` configuration [packages/components/nodes/documentloaders/Unstructured/UnstructuredFile.ts:3-190]().
- **S3 & Confluence/Notion Loaders**: Flowise also includes dedicated loaders for Amazon S3 files, Notion pages/databases (`NotionDB`, `NotionPage`), and Confluence spaces, enabling comprehensive enterprise knowledge base integration [packages/components/nodes/documentloaders/Github/Github.ts:7]().

Sources: [packages/components/nodes/documentloaders/Airtable/Airtable.ts:1-161](), [packages/components/nodes/documentloaders/Github/Github.ts:1-173](), [packages/components/nodes/documentloaders/Unstructured/UnstructuredFile.ts:1-192]()

---

## Link Discovery & UI Interaction

### Web Crawling & Sitemaps
Web scrapers feature built-in relative link discovery via `webCrawl()` (crawling HTML anchors) or `xmlScrape()` (parsing XML sitemaps) [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:7-64](). Setting a `limit` of `0` retrieves all discovered links [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:66-74]().

### ManageScrapedLinksDialog & AddNodes Component
- **ManageScrapedLinksDialog**: A React UI dialog (`ManageScrapedLinksDialog.jsx`) that lets users inspect, filter, and select specific scraped or crawled URLs before executing document ingestion [packages/ui/src/ui-component/dialog/ManageScrapedLinksDialog.jsx]().
- **AddNodes**: The canvas node drawer (`AddNodes.jsx`) provides category-based filtering and fuzzy searching (`fuzzyScore`) to help users locate specific document loaders quickly [packages/ui/src/views/canvas/AddNodes.jsx:1-193]().

Sources: [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:45-75](), [packages/ui/src/ui-component/dialog/ManageScrapedLinksDialog.jsx](), [packages/ui/src/views/canvas/AddNodes.jsx:120-193]()

---

## Execution Pipeline Data Flow

The diagram below bridges natural language space to code entity space for the document ingestion pipeline.

Title: Document Ingestion Pipeline Execution Flow
```mermaid
flowchart LR
    subgraph "UI Space (packages/ui)"
        CanvasNode["CanvasNode.jsx"]
        ScrapedLinks["ManageScrapedLinksDialog.jsx"]
        AddNodes["AddNodes.jsx"]
    end

    subgraph "Execution Space (packages/components)"
        NodeInit["Loader.init()"]
        Utility["webCrawl() / xmlScrape()"]
        LangChainLoader["BaseDocumentLoader<br/>(LangChain)"]
        Splitter["TextSplitter.splitDocuments()"]
    end

    subgraph "Output Space"
        Docs["IDocument[]<br/>(pageContent + metadata)"]
    end

    AddNodes -- "Select Node" --> CanvasNode
    CanvasNode -- "nodeData" --> NodeInit
    NodeInit -- "discovery" --> Utility
    Utility -- "URLs" --> ScrapedLinks
    ScrapedLinks -- "selectedLinks" --> NodeInit
    NodeInit -- "instantiate" --> LangChainLoader
    LangChainLoader -- "raw docs" --> Splitter
    Splitter --> Docs
```

Sources: [packages/ui/src/views/canvas/CanvasNode.jsx](), [packages/ui/src/views/canvas/AddNodes.jsx](), [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:158-170](), [packages/components/src/utils.ts]()

---

## Metadata and Output Handling

### Metadata Management
All loaders follow a uniform metadata sanitization process:
1. **Additional Metadata**: Appends user-defined JSON metadata attributes to every extracted document [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:123-129](), [packages/components/nodes/documentloaders/Text/Text.ts:143-160]().
2. **Omit Metadata Keys**: Removes unwanted default metadata keys specified in `omitMetadataKeys`. Setting `*` omits all default keys except explicitly provided additional metadata [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:131-140](), [packages/components/nodes/documentloaders/Text/Text.ts:148-172]().

### Output Formats
Loaders declare two output choices via their `outputs` property:
- **`document`**: Returns an array of `IDocument` objects containing both `pageContent` and `metadata` [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:143-147]().
- **`text`**: Concatenates all `pageContent` strings into a single unified text block [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:149-153]().

Sources: [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:123-154](), [packages/components/nodes/documentloaders/Text/Text.ts:43-75]()

---

# Page: Data Persistence

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/src/Interface.ts](packages/server/src/Interface.ts)
- [packages/server/src/database/entities/Assistant.ts](packages/server/src/database/entities/Assistant.ts)
- [packages/server/src/database/entities/ChatFlow.ts](packages/server/src/database/entities/ChatFlow.ts)
- [packages/server/src/database/entities/ChatMessage.ts](packages/server/src/database/entities/ChatMessage.ts)
- [packages/server/src/database/entities/ChatMessageFeedback.ts](packages/server/src/database/entities/ChatMessageFeedback.ts)
- [packages/server/src/database/entities/Credential.ts](packages/server/src/database/entities/Credential.ts)
- [packages/server/src/database/entities/Tool.ts](packages/server/src/database/entities/Tool.ts)
- [packages/server/src/database/entities/Variable.ts](packages/server/src/database/entities/Variable.ts)
- [packages/server/src/database/entities/index.ts](packages/server/src/database/entities/index.ts)
- [packages/server/src/database/migrations/mariadb/index.ts](packages/server/src/database/migrations/mariadb/index.ts)
- [packages/server/src/database/migrations/mysql/index.ts](packages/server/src/database/migrations/mysql/index.ts)
- [packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts](packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts)
- [packages/server/src/database/migrations/postgres/index.ts](packages/server/src/database/migrations/postgres/index.ts)
- [packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts](packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts)
- [packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts](packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts)
- [packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts](packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts)
- [packages/server/src/database/migrations/sqlite/index.ts](packages/server/src/database/migrations/sqlite/index.ts)
- [packages/ui/src/api/feedback.js](packages/ui/src/api/feedback.js)
- [packages/ui/src/routes/MainRoutes.jsx](packages/ui/src/routes/MainRoutes.jsx)

</details>



This page provides a high-level overview of Flowise's data persistence layer, including the database architecture, TypeORM integration, core entities, vector stores, and record management mechanisms. Flowise supports SQLite, PostgreSQL, MySQL, and MariaDB through TypeORM to persist application state, workflow configurations, conversation histories, credentials, and execution data.

This is a PARENT page. For detailed implementation specifics, refer to the child pages:
- [Database Schema & Entities](#8.1) — Detailed documentation on core entities (`ChatFlow`, `ChatMessage`, `ChatMessageFeedback`, `Tool`, `Credential`, `Variable`, `Assistant`, `Execution`, etc.) and `DataSource` configuration.
- [Migrations & Database Setup](#8.2) — Migration systems for MySQL, PostgreSQL, SQLite, and MariaDB, chronology, and the `Init` migration structure.
- [Vector Stores & Record Managers](#8.3) — Vector store implementations (Pinecone, Qdrant, Chroma, pgvector, etc.), upsert patterns, and record managers.
- [Multi-Tenancy & Enterprise Features](#8.4) — `workspaceId` scoping, organizations, enterprise SSO, RBAC, and workspace sharing.

---

## Database Architecture Overview

Flowise utilizes TypeORM as its Object-Relational Mapping (ORM) layer, configured dynamically via `appDataSource` in `packages/server/src/DataSource.ts` based on environment variables like `DATABASE_TYPE`. The architecture bridges high-level persistence needs to concrete TypeORM entities and database-specific migration bundles.

### Persistence Layer Component Mapping

The following diagram bridges natural language persistence concepts to specific code entities, data sources, and migration arrays in the Flowise repository.

```mermaid
graph TB
    subgraph "Application Runtime Space"
        App["AppClass<br/>packages/server/src/App.ts"]
        DataSourceInit["appDataSource<br/>packages/server/src/DataSource.ts"]
    end
    
    subgraph "Code Entity Space"
        ChatFlow["ChatFlow<br/>packages/server/src/database/entities/ChatFlow.ts"]
        ChatMessage["ChatMessage<br/>packages/server/src/database/entities/ChatMessage.ts"]
        Credential["Credential<br/>packages/server/src/database/entities/Credential.ts"]
        Tool["Tool<br/>packages/server/src/database/entities/Tool.ts"]
        Execution["Execution<br/>packages/server/src/database/entities/Execution.ts"]
    end
    
    subgraph "Database Migration Space"
        sqliteMigrations["sqliteMigrations<br/>packages/server/src/database/migrations/sqlite/index.ts"]
        postgresMigrations["postgresMigrations<br/>packages/server/src/database/migrations/postgres/index.ts"]
        mysqlMigrations["mysqlMigrations<br/>packages/server/src/database/migrations/mysql/index.ts"]
        mariadbMigrations["mariadbMigrations<br/>packages/server/src/database/migrations/mariadb/index.ts"]
    end

    subgraph "Physical Storage Space"
        SQLiteDB["SQLiteStorage<br/>DATABASE_TYPE=sqlite"]
        PostgresDB["PostgresStorage<br/>DATABASE_TYPE=postgres"]
        MySQLDB["MySQLStorage<br/>DATABASE_TYPE=mysql"]
    end

    App --> DataSourceInit
    DataSourceInit --> ChatFlow
    DataSourceInit --> ChatMessage
    DataSourceInit --> Credential
    DataSourceInit --> Tool
    DataSourceInit --> Execution
    
    ChatFlow -.-> sqliteMigrations
    ChatFlow -.-> postgresMigrations
    ChatFlow -.-> mysqlMigrations
    ChatFlow -.-> mariadbMigrations
    
    sqliteMigrations --> SQLiteDB
    postgresMigrations --> PostgresDB
    mysqlMigrations --> MySQLDB
    mariadbMigrations --> MySQLDB
```

**Sources:** `packages/server/src/DataSource.ts:15-102](), [packages/server/src/database/entities/index.ts:33-67](), [packages/server/src/database/migrations/mysql/index.ts:65-115]()

---

## Core Entity Model

Flowise defines relational entities in `packages/server/src/database/entities/` corresponding to business objects defined in `packages/server/src/Interface.ts`. 

| Entity | Class Name | File Location | Purpose |
|--------|------------|---------------|---------|
| **ChatFlow** | `ChatFlow` | `packages/server/src/database/entities/ChatFlow.ts` | Stores DAG/agentflow JSON definitions and configuration [packages/server/src/database/entities/ChatFlow.ts:13-75]() |
| **ChatMessage** | `ChatMessage` | `packages/server/src/database/entities/ChatMessage.ts` | Persists message history, tool usage, and reasoning [packages/server/src/database/entities/ChatMessage.ts:7-73]() |
| **Credential** | `Credential` | `packages/server/src/database/entities/Credential.ts` | Stores AES-256 encrypted authentication secrets [packages/server/src/database/entities/Credential.ts:6-29]() |
| **Tool** | `Tool` | `packages/server/src/database/entities/Tool.ts` | Custom user-defined JavaScript tool schemas and handlers [packages/server/src/database/entities/Tool.ts:6-38]() |
| **Variable** | `Variable` | `packages/server/src/database/entities/Variable.ts` | Global variables accessible across chatflows [packages/server/src/database/entities/Variable.ts:6-29]() |
| **Execution** | `Execution` | `packages/server/src/database/entities/Execution.ts` | Records runtime states and snapshots for Agentflows |

### Entity Relationships and Mapping

The following entity-relationship diagram maps domain concepts directly to TypeORM class identifiers and database relations.

```mermaid
erDiagram
    ChatFlow ||--o{ ChatMessage : "has history"
    ChatFlow ||--o{ Execution : "triggers"
    ChatMessage ||--o| Execution : "links executionId"
    ChatMessage ||--o| ChatMessageFeedback : "receives feedback"
    
    ChatFlow {
        uuid id PK
        text flowData
        varchar type
        text workspaceId FK
    }
    
    ChatMessage {
        uuid id PK
        uuid chatflowid FK
        uuid executionId FK
        text content
        varchar chatId
    }
    
    Execution {
        uuid id PK
        text executionData
        varchar state
        text workspaceId FK
    }

    Credential {
        uuid id PK
        varchar credentialName
        text encryptedData
        text workspaceId FK
    }
```

**Sources:** `packages/server/src/database/entities/ChatFlow.ts:13-75](), [packages/server/src/database/entities/ChatMessage.ts:7-73](), [packages/server/src/database/entities/Credential.ts:6-29]()

For deep dives into individual entity schemas, field definitions, and foreign key constraints, see [Database Schema & Entities](#8.1).

---

## Key Persistence Mechanisms

### 1. Database Migrations
Flowise maintains explicit migration sets for each supported database dialect under `packages/server/src/database/migrations/`. Each dialect folder exports an ordered array of migration classes (e.g., `sqliteMigrations`, `postgresMigrations`, `mysqlMigrations`, `mariadbMigrations`) starting with an initialization migration (`Init`) followed by incremental modification classes [packages/server/src/database/migrations/mysql/index.ts:65-115](), [packages/server/src/database/migrations/postgres/index.ts:63-110](), [packages/server/src/database/migrations/sqlite/index.ts:61-110]().
For migration execution rules and custom migration creation, see [Migrations & Database Setup](#8.2).

### 2. Multi-Tenancy & Workspace Scoping
Workspace isolation ensures that assets like chatflows, credentials, tools, and variables are scoped to specific workspaces via the mandatory `workspaceId` column present across primary entities [packages/server/src/database/entities/ChatFlow.ts:74](), [packages/server/src/database/entities/Credential.ts:28](), [packages/server/src/database/entities/Tool.ts:37](). 
For details on workspace structures, organization tiers, and role-based access control (RBAC), see [Multi-Tenancy & Enterprise Features](#8.4).

### 3. Vector Stores & Document Management
Flowise integrates with external vector databases (Pinecone, Qdrant, Chroma, pgvector, Weaviate, etc.) and manages document chunks via `DocumentStore` and `DocumentStoreFileChunk` entities [packages/server/src/database/entities/index.ts:8-9](). 
For vector upsert mechanics and record manager strategies, see [Vector Stores & Record Managers](#8.3).

### 4. Credential Encryption
Sensitive credentials stored in the `Credential` entity are protected using AES-256 encryption within the `encryptedData` text column [packages/server/src/database/entities/Credential.ts:17]().

---

## Child Pages Summary

- **[Database Schema & Entities](#8.1)**: Comprehensive breakdown of all TypeORM entities, columns, indexes, and constraints.
- **[Migrations & Database Setup](#8.2)**: Step-by-step guide for setting up SQLite, PostgreSQL, MySQL, and MariaDB, along with migration execution flows.
- **[Vector Stores & Record Managers](#8.3)**: Implementation details for vector store integrations, embedding persistence, and deduplication via record managers.
- **[Multi-Tenancy & Enterprise Features](#8.4)**: Workspace ID scoping, enterprise SSO integration, user management, and RBAC policies.

**Sources:** `packages/server/src/DataSource.ts:1-122](), [packages/server/src/database/entities/index.ts:1-67](), [packages/server/src/database/migrations/mysql/index.ts:1-116]()

---

# Page: Database Schema & Entities

# Database Schema & Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/src/DataSource.ts](packages/server/src/DataSource.ts)
- [packages/server/src/Interface.ts](packages/server/src/Interface.ts)
- [packages/server/src/database/entities/Assistant.ts](packages/server/src/database/entities/Assistant.ts)
- [packages/server/src/database/entities/ChatFlow.ts](packages/server/src/database/entities/ChatFlow.ts)
- [packages/server/src/database/entities/ChatMessage.ts](packages/server/src/database/entities/ChatMessage.ts)
- [packages/server/src/database/entities/ChatMessageFeedback.ts](packages/server/src/database/entities/ChatMessageFeedback.ts)
- [packages/server/src/database/entities/Credential.ts](packages/server/src/database/entities/Credential.ts)
- [packages/server/src/database/entities/Tool.ts](packages/server/src/database/entities/Tool.ts)
- [packages/server/src/database/entities/Variable.ts](packages/server/src/database/entities/Variable.ts)
- [packages/server/src/database/entities/index.ts](packages/server/src/database/entities/index.ts)
- [packages/server/src/database/migrations/mariadb/index.ts](packages/server/src/database/migrations/mariadb/index.ts)
- [packages/server/src/database/migrations/mysql/1693840429259-Init.ts](packages/server/src/database/migrations/mysql/1693840429259-Init.ts)
- [packages/server/src/database/migrations/mysql/index.ts](packages/server/src/database/migrations/mysql/index.ts)
- [packages/server/src/database/migrations/postgres/1693891895163-Init.ts](packages/server/src/database/migrations/postgres/1693891895163-Init.ts)
- [packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts](packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts)
- [packages/server/src/database/migrations/postgres/1711637331047-AddDocumentStore.ts](packages/server/src/database/migrations/postgres/1711637331047-AddDocumentStore.ts)
- [packages/server/src/database/migrations/postgres/index.ts](packages/server/src/database/migrations/postgres/index.ts)
- [packages/server/src/database/migrations/sqlite/1693835579790-Init.ts](packages/server/src/database/migrations/sqlite/1693835579790-Init.ts)
- [packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts](packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts)
- [packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts](packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts)
- [packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts](packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts)
- [packages/server/src/database/migrations/sqlite/index.ts](packages/server/src/database/migrations/sqlite/index.ts)
- [packages/ui/src/api/feedback.js](packages/ui/src/api/feedback.js)
- [packages/ui/src/routes/MainRoutes.jsx](packages/ui/src/routes/MainRoutes.jsx)

</details>



This document details the database schema, TypeORM entities, persistence patterns, and migration framework implemented in Flowise [packages/server/src/DataSource.ts:1-121](). It covers core entities (`ChatFlow`, `ChatMessage`, `ChatMessageFeedback`, `Tool`, `Credential`, `Variable`, `Assistant`, `Execution`), database configuration across multiple SQL dialects, multi-tenancy scoping via `workspaceId`, and the database migration system.

Sources: [packages/server/src/DataSource.ts:1-121]()

---

## 1. DataSource Configuration & Database Layer

Flowise utilizes TypeORM as its Object-Relational Mapping (ORM) layer, supporting SQLite, MySQL, MariaDB, and PostgreSQL [packages/server/src/DataSource.ts:21-89](). The `init()` function configures the `appDataSource` singleton based on the `DATABASE_TYPE` environment variable [packages/server/src/DataSource.ts:15-102](). 

- **SQLite**: Resolves database path to `.flowise/database.sqlite` within the user home directory by default [packages/server/src/DataSource.ts:17-31]().
- **MySQL / MariaDB**: Configured with `utf8mb4` charset and optional SSL handling via `getDatabaseSSLFromEnv()` [packages/server/src/DataSource.ts:33-64](), [packages/server/src/DataSource.ts:111-121]().
- **PostgreSQL**: Configured with explicit connection pooling options, idle timeouts (`idleTimeoutMillis: 120000`), advanced console logging, and error pool handlers [packages/server/src/DataSource.ts:65-88]().

Entities are registered centrally through `Object.values(entities)` [packages/server/src/DataSource.ts:29](), mapping directly to the entity classes exported by `packages/server/src/database/entities/index.ts` [packages/server/src/database/entities/index.ts:33-67]().

```mermaid
graph TD
    subgraph "Initialization Space"
        A["getDataSource() in DataSource.ts"] --> B{"DATABASE_TYPE"}
        B -->|sqlite| C["DataSource SQLite Config"]
        B -->|postgres| D["DataSource Postgres Config"]
        B -->|mysql| E["DataSource MySQL Config"]
        B -->|mariadb| F["DataSource MariaDB Config"]
    end

    subgraph "Entity Registry Space"
        C --> G["entities Object Array"]
        D --> G
        E --> G
        F --> G
        G --> H["TypeORM appDataSource"]
    end
```

**Diagram: DataSource Initialization Flow**

Sources: [packages/server/src/DataSource.ts:13-121](), [packages/server/src/database/entities/index.ts:33-67]()

---

## 2. Core Entity Definitions

### ChatFlow Entity

The `ChatFlow` entity stores workflow definitions, ReactFlow canvas state (`flowData`), chatbot configurations, speech/text provider settings, deployment status, and multi-tenancy scoping [packages/server/src/database/entities/ChatFlow.ts:13-75]().

**Table: `chat_flow`**
- `id`: `uuid` (Primary Key) [packages/server/src/database/entities/ChatFlow.ts:14-15]()
- `name`: `varchar` [packages/server/src/database/entities/ChatFlow.ts:17-18]()
- `flowData`: `text` (JSON graph representation) [packages/server/src/database/entities/ChatFlow.ts:20-21]()
- `type`: `varchar(20)` (Enum: `CHATFLOW`, `AGENTFLOW`, `MULTIAGENT`, `ASSISTANT`) [packages/server/src/database/entities/ChatFlow.ts:53-54]()
- `workspaceId`: `text` (Multi-tenancy scope) [packages/server/src/database/entities/ChatFlow.ts:73-74]()

**TypeORM Entity:** [packages/server/src/database/entities/ChatFlow.ts:13-75]()  
**TypeScript Interface:** [packages/server/src/Interface.ts:59-80]()

Sources: [packages/server/src/database/entities/ChatFlow.ts:13-75](), [packages/server/src/Interface.ts:59-80]()

### ChatMessage Entity

The `ChatMessage` entity tracks chat interactions, associating message content with execution identifiers, source documents, tool usage, and agent reasoning steps [packages/server/src/database/entities/ChatMessage.ts:7-73]().

**Table: `chat_message`**
- `id`: `uuid` (Primary Key) [packages/server/src/database/entities/ChatMessage.ts:8-9]()
- `role`: `MessageType` (`apiMessage` or `userMessage`) [packages/server/src/database/entities/ChatMessage.ts:11-12]()
- `chatflowid`: `uuid` (Indexed foreign key) [packages/server/src/database/entities/ChatMessage.ts:14-16]()
- `executionId`: `uuid` (Nullable foreign key to `Execution`) [packages/server/src/database/entities/ChatMessage.ts:18-23]()
- `content`: `text` [packages/server/src/database/entities/ChatMessage.ts:25-26]()
- `chatId`: `varchar` (Session grouping) [packages/server/src/database/entities/ChatMessage.ts:55-56]()

**TypeORM Entity:** [packages/server/src/database/entities/ChatMessage.ts:7-73]()  
**TypeScript Interface:** [packages/server/src/Interface.ts:82-103]()

Sources: [packages/server/src/database/entities/ChatMessage.ts:7-73](), [packages/server/src/Interface.ts:82-103]()

### ChatMessageFeedback Entity

The `ChatMessageFeedback` entity records user feedback ratings (`THUMBS_UP`, `THUMBS_DOWN`) and text remarks linked to messages, enforcing a unique constraint on `messageId` [packages/server/src/database/entities/ChatMessageFeedback.ts:5-31]().

**TypeORM Entity:** [packages/server/src/database/entities/ChatMessageFeedback.ts:5-31]()  
**TypeScript Interface:** [packages/server/src/Interface.ts:105-113]()

Sources: [packages/server/src/database/entities/ChatMessageFeedback.ts:5-31](), [packages/server/src/Interface.ts:105-113]()

### Tool Entity

The `Tool` entity defines custom tools containing schemas and executable JavaScript functions registered in workspaces [packages/server/src/database/entities/Tool.ts:5-38]().

**TypeORM Entity:** [packages/server/src/database/entities/Tool.ts:5-38]()  
**TypeScript Interface:** [packages/server/src/Interface.ts:115-126]()

Sources: [packages/server/src/database/entities/Tool.ts:5-38](), [packages/server/src/Interface.ts:115-126]()

### Credential Entity

The `Credential` entity stores encrypted service API keys and parameters using AES-256 encryption within the `encryptedData` text column [packages/server/src/Interface.ts:138-146]().

**TypeScript Interface:** [packages/server/src/Interface.ts:138-146]()

Sources: [packages/server/src/Interface.ts:138-146]()

### Variable Entity

The `Variable` entity manages global runtime variables referenced via template expressions inside chatflows [packages/server/src/Interface.ts:148-156]().

**TypeScript Interface:** [packages/server/src/Interface.ts:148-156]()

Sources: [packages/server/src/Interface.ts:148-156]()

### Assistant Entity

The `Assistant` entity holds configuration configurations for OpenAI or Azure Assistants API integrations [packages/server/src/Interface.ts:128-136]().

**TypeScript Interface:** [packages/server/src/Interface.ts:128-136]()

Sources: [packages/server/src/Interface.ts:128-136]()

### Execution Entity

The `Execution` entity tracks the state (`INPROGRESS`, `FINISHED`, `ERROR`, etc.) and snapshot output data of stateful agentflows and long-running runs [packages/server/src/Interface.ts:23](), [packages/server/src/Interface.ts:176-188]().

**TypeScript Interface:** [packages/server/src/Interface.ts:176-188]()

Sources: [packages/server/src/Interface.ts:23](), [packages/server/src/Interface.ts:176-188]()

---

## 3. Entity Relationships & Data Flow

```mermaid
erDiagram
    ChatFlow ||--o{ ChatMessage : "generates"
    ChatFlow ||--o{ Execution : "executes"
    ChatMessage ||--o| Execution : "references"
    ChatMessage ||--o{ ChatMessageFeedback : "receives"
    
    ChatFlow {
        uuid id PK
        varchar name
        text flowData
        text workspaceId
    }

    ChatMessage {
        uuid id PK
        uuid chatflowid FK
        uuid executionId FK
        varchar role
        text content
    }

    Execution {
        uuid id PK
        uuid agentflowId FK
        varchar state
        text workspaceId
    }

    ChatMessageFeedback {
        uuid id PK
        uuid messageId FK
        varchar rating
    }
```

**Diagram: Core Entity Relationship Model**

Sources: [packages/server/src/Interface.ts:59-188](), [packages/server/src/database/entities/ChatMessage.ts:7-23]()

---

## 4. Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User creates or updates a Chatflow"]
        B["End-user posts chat message"]
        C["Agent runs stateful workflow"]
    end

    subgraph "CodeEntitySpace"
        D["ChatFlow Entity class in ChatFlow.ts"]
        E["ChatMessage Entity class in ChatMessage.ts"]
        F["Execution Entity class in Execution.ts"]
    end

    subgraph "DataSource & Runtime"
        G["DataSource.init() TypeORM"]
        H["chatMessagesService utility handlers"]
    end

    A --> D
    B --> E
    C --> F

    G --> D
    G --> E
    G --> F
    H --> E
```

**Diagram: Concept-to-Entity Mapping Space**

Sources: [packages/server/src/DataSource.ts:15-101](), [packages/server/src/database/entities/ChatFlow.ts:13-75](), [packages/server/src/database/entities/ChatMessage.ts:7-73]()

---

## 5. Multi-Tenancy via workspaceId

All primary structural and operational entities enforce workspace isolation via the required `workspaceId` column [packages/server/src/database/entities/ChatFlow.ts:73-74](), [packages/server/src/database/entities/Tool.ts:36-37]()):
- `ChatFlow` [packages/server/src/database/entities/ChatFlow.ts:73-74]()
- `Credential` [packages/server/src/Interface.ts:145]()
- `Tool` [packages/server/src/database/entities/Tool.ts:36-37]()
- `Variable` [packages/server/src/Interface.ts:155]()
- `Assistant` [packages/server/src/Interface.ts:135]()
- `Execution` [packages/server/src/Interface.ts:187]()

Sources: [packages/server/src/database/entities/ChatFlow.ts:73-74](), [packages/server/src/database/entities/Tool.ts:36-37](), [packages/server/src/Interface.ts:135-187]()

---

## 6. Database Migration System

Flowise manages schema evolution per database dialect through versioned TypeORM migration files registered in respective migration index modules:
- **PostgreSQL Migrations:** [packages/server/src/database/migrations/postgres/index.ts:1-124]()
- **MySQL Migrations:** [packages/server/src/database/migrations/mysql/index.ts:1-128]()
- **SQLite Migrations:** [packages/server/src/database/migrations/sqlite/index.ts:1-120]()
- **MariaDB Migrations:** [packages/server/src/database/migrations/mariadb/index.ts:1-126]()

These migration arrays are injected directly into the `DataSource` configuration on startup [packages/server/src/DataSource.ts:30-77]().

Sources: [packages/server/src/DataSource.ts:30-77](), [packages/server/src/database/migrations/postgres/index.ts:1-124](), [packages/server/src/database/migrations/mysql/index.ts:1-128](), [packages/server/src/database/migrations/sqlite/index.ts:1-120](), [packages/server/src/database/migrations/mariadb/index.ts:1-126]()

---

# Page: Migrations & Database Setup

# Migrations & Database Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/src/DataSource.ts](packages/server/src/DataSource.ts)
- [packages/server/src/Interface.ts](packages/server/src/Interface.ts)
- [packages/server/src/database/entities/Assistant.ts](packages/server/src/database/entities/Assistant.ts)
- [packages/server/src/database/entities/ChatFlow.ts](packages/server/src/database/entities/ChatFlow.ts)
- [packages/server/src/database/entities/ChatMessage.ts](packages/server/src/database/entities/ChatMessage.ts)
- [packages/server/src/database/entities/ChatMessageFeedback.ts](packages/server/src/database/entities/ChatMessageFeedback.ts)
- [packages/server/src/database/entities/Credential.ts](packages/server/src/database/entities/Credential.ts)
- [packages/server/src/database/entities/Tool.ts](packages/server/src/database/entities/Tool.ts)
- [packages/server/src/database/entities/Variable.ts](packages/server/src/database/entities/Variable.ts)
- [packages/server/src/database/entities/index.ts](packages/server/src/database/entities/index.ts)
- [packages/server/src/database/migrations/mariadb/index.ts](packages/server/src/database/migrations/mariadb/index.ts)
- [packages/server/src/database/migrations/mysql/1693840429259-Init.ts](packages/server/src/database/migrations/mysql/1693840429259-Init.ts)
- [packages/server/src/database/migrations/mysql/index.ts](packages/server/src/database/migrations/mysql/index.ts)
- [packages/server/src/database/migrations/postgres/1693891895163-Init.ts](packages/server/src/database/migrations/postgres/1693891895163-Init.ts)
- [packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts](packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts)
- [packages/server/src/database/migrations/postgres/1711637331047-AddDocumentStore.ts](packages/server/src/database/migrations/postgres/1711637331047-AddDocumentStore.ts)
- [packages/server/src/database/migrations/postgres/index.ts](packages/server/src/database/migrations/postgres/index.ts)
- [packages/server/src/database/migrations/sqlite/1693835579790-Init.ts](packages/server/src/database/migrations/sqlite/1693835579790-Init.ts)
- [packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts](packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts)
- [packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts](packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts)
- [packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts](packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts)
- [packages/server/src/database/migrations/sqlite/index.ts](packages/server/src/database/migrations/sqlite/index.ts)
- [packages/ui/src/api/feedback.js](packages/ui/src/api/feedback.js)
- [packages/ui/src/routes/MainRoutes.jsx](packages/ui/src/routes/MainRoutes.jsx)

</details>



This document explains Flowise's database migration system, schema evolution, and database initialization process. It covers TypeORM migration mechanics, supported database types, and the chronological progression of schema changes from initial deployment through current releases.

For information about the actual entity definitions and relationships, see [Database Schema & Entities](8.1). For multi-tenancy and workspace isolation features, see [Multi-Tenancy & Enterprise Features](8.4).

---

## Supported Database Types

Flowise supports four relational database systems through TypeORM, with separate migration paths maintained for each. The `init` function in `DataSource.ts` determines which migration set to load based on the `DATABASE_TYPE` environment variable [packages/server/src/DataSource.ts:21-101]().

| Database | Migration Path | Use Case |
|----------|---------------|----------|
| **SQLite** | `packages/server/src/database/migrations/sqlite/` | Development, single-user deployments, embedded use |
| **PostgreSQL** | `packages/server/src/database/migrations/postgres/` | Production deployments, high concurrency |
| **MySQL** | `packages/server/src/database/migrations/mysql/` | Production deployments, traditional hosting |
| **MariaDB** | `packages/server/src/database/migrations/mariadb/` | MySQL-compatible alternative, production |

Each database type has its own index file that exports an array of migration classes applied in chronological order:
- **MySQL**: `mysqlMigrations` [packages/server/src/database/migrations/mysql/index.ts:65-128]()
- **Postgres**: `postgresMigrations` [packages/server/src/database/migrations/postgres/index.ts:63-124]()
- **SQLite**: `sqliteMigrations` [packages/server/src/database/migrations/sqlite/index.ts:61-120]()
- **MariaDB**: `mariadbMigrations` [packages/server/src/database/migrations/mariadb/index.ts:64-126]()

Sources: [packages/server/src/DataSource.ts:15-102](), [packages/server/src/database/migrations/mysql/index.ts](), [packages/server/src/database/migrations/postgres/index.ts](), [packages/server/src/database/migrations/sqlite/index.ts](), [packages/server/src/database/migrations/mariadb/index.ts]()

---

## Migration System Architecture

Flowise uses TypeORM's migration framework to manage schema changes. Each migration is a TypeScript class implementing `MigrationInterface` with `up()` and `down()` methods for applying and reverting changes.

### Migration Naming Convention

```
<timestamp>-<DescriptiveName>.ts
```

Examples:
- `1693840429259-Init.ts` - Initial schema creation [packages/server/src/database/migrations/mysql/index.ts:1]()
- `1765360298674-AddApiKeyPermission.ts` - Granular permission addition [packages/server/src/database/migrations/mysql/index.ts:45]()

The timestamp prefix ensures migrations execute in chronological order regardless of when they're added to the codebase.

### Migration Class Structure

Migration Implementation Logic
```mermaid
graph TB
    "MigrationInterface"["MigrationInterface<br/>(TypeORM)"]
    
    subgraph "ExampleMigrationEntity"
        "MigrationClass"["ModifyCredential1693923551694"]
        "UpMethod"["up(queryRunner: QueryRunner)"]
        "DownMethod"["down(queryRunner: QueryRunner)"]
    end
    
    subgraph "SQLOperations"
        "CreateTable"["CREATE TABLE"]
        "AlterTable"["ALTER TABLE"]
        "InsertData"["INSERT INTO"]
        "DropTable"["DROP TABLE"]
    end
    
    "MigrationInterface" -.implements.-> "MigrationClass"
    "MigrationClass" --> "UpMethod"
    "MigrationClass" --> "DownMethod"
    
    "UpMethod" --> "CreateTable"
    "UpMethod" --> "AlterTable"
    "UpMethod" --> "InsertData"
    
    "DownMethod" --> "DropTable"
```
Sources: [packages/server/src/database/migrations/sqlite/index.ts:1-5](), [packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts:1-20]()

Migrations such as `ModifyCredential1693923551694` [packages/server/src/database/migrations/sqlite/index.ts:4]() demonstrate a typical pattern where columns are modified to support features like encryption. In SQLite, this often involves creating temporary tables due to limited `ALTER TABLE` support.

---

## Migration Chronology

The migration system has evolved through multiple phases. Below is a categorized timeline of major schema changes.

### Phase 1: Core Foundation (September 2023)

The initial migrations established the core schema:

| Timestamp | Migration | Purpose |
|-----------|-----------|---------|
| 1693835579790 | `Init` | Create initial tables: `chat_flow`, `chat_message`, `credential`, `tool` |
| 1693920824108 | `ModifyChatFlow` | Add deployment and visibility flags |
| 1693921865247 | `ModifyChatMessage` | Restructure message storage |
| 1693923551694 | `ModifyCredential` | Add encryption support |
| 1693924207475 | `ModifyTool` | Extend tool metadata |

### Phase 2: Feature Expansion (Late 2023 - Early 2024)

| Timestamp | Migration | Purpose |
|-----------|-----------|---------|
| 1694099200729 | `AddApiConfig` | API configuration storage [packages/server/src/database/migrations/mysql/index.ts:6]() |
| 1694432361423 | `AddAnalytic` | Analytics tracking [packages/server/src/database/migrations/mysql/index.ts:7]() |
| 1699325775451 | `AddAssistantEntity` | OpenAI Assistant integration [packages/server/src/database/migrations/mysql/index.ts:9]() |
| 1699481607341 | `AddUsedToolsToChatMessage` | Track tool usage [packages/server/src/database/migrations/mysql/index.ts:10]() |
| 1702200925471 | `AddVariableEntity` | Global variable storage [packages/server/src/database/migrations/mysql/index.ts:14]() |

### Phase 3: Advanced Features & RAG (2024)

| Timestamp | Migration | Purpose |
|-----------|-----------|---------|
| 1706364937060 | `AddSpeechToText` | Voice input support [packages/server/src/database/migrations/mysql/index.ts:15]() |
| 1707213626553 | `AddFeedback` | User feedback collection [packages/server/src/database/migrations/mysql/index.ts:16]() |
| 1711637331047 | `AddDocumentStore` | Document store for RAG [packages/server/src/database/migrations/mysql/index.ts:20]() |
| 1714548873039 | `AddEvaluation` | Evaluation framework [packages/server/src/database/migrations/mysql/index.ts:21]() |
| 1715861032479 | `AddVectorStoreConfigToDocStore` | RAG configuration [packages/server/src/database/migrations/mysql/index.ts:25]() |

### Phase 4: Enterprise & Execution (Late 2024 - 2025)

| Timestamp | Migration | Purpose |
|-----------|-----------|---------|
| 1720230151482 | `AddAuthTables` | Enterprise authentication [packages/server/src/database/migrations/mysql/index.ts:53]() |
| 1720230151484 | `AddWorkspace` | Workspace isolation [packages/server/src/database/migrations/mysql/index.ts:54]() |
| 1738090872625 | `AddExecutionEntity` | Agentflow execution tracking [packages/server/src/database/migrations/mysql/index.ts:35]() |
| 1766000000000 | `AddCustomMcpServer` | MCP integration [packages/server/src/database/migrations/mysql/index.ts:48]() |
| 1772000000000 | `AddScheduleEntities` | Scheduled triggers [packages/server/src/database/migrations/mysql/index.ts:50]() |

Sources: [packages/server/src/database/migrations/mysql/index.ts](), [packages/server/src/database/migrations/postgres/index.ts](), [packages/server/src/database/migrations/sqlite/index.ts](), [packages/server/src/database/migrations/mariadb/index.ts]()

---

## Core Entity Schema

The migration system maintains several core entities. Each entity is defined using TypeORM decorators and implements an interface from `Interface.ts`.

### Entity Relationships

Code-to-System Mapping
```mermaid
erDiagram
    "ChatFlow" ||--o{ "ChatMessage" : "generates"
    "ChatFlow" {
        uuid id
        string name
        text flowData
        boolean deployed
        boolean isPublic
        string category
        varchar type
        text workspaceId
    }
    
    "ChatMessage" ||--o| "Execution" : "links_to"
    "ChatMessage" {
        uuid id
        MessageType role
        uuid chatflowid
        uuid executionId
        text content
        text sourceDocuments
        text usedTools
        text fileAnnotations
        text agentReasoning
        text artifacts
        string chatType
        varchar chatId
        varchar sessionId
    }
    
    "Credential" {
        uuid id
        string name
        string credentialName
        text encryptedData
        text workspaceId
    }
    
    "Execution" {
        uuid id
        text executionData
        ExecutionState state
        uuid agentflowId
        string sessionId
        text workspaceId
    }
```
Sources: [packages/server/src/database/entities/index.ts](), [packages/server/src/database/entities/ChatFlow.ts](), [packages/server/src/database/entities/ChatMessage.ts](), [packages/server/src/Interface.ts]()

### Entity Definitions in Code

Entities are registered in the central `entities` object [packages/server/src/database/entities/index.ts:33-67]().

- **ChatFlow**: Defined in `ChatFlow.ts` [packages/server/src/database/entities/ChatFlow.ts:13-75](). Implements `IChatFlow` [packages/server/src/Interface.ts:59-80]().
- **ChatMessage**: Defined in `ChatMessage.ts` [packages/server/src/database/entities/ChatMessage.ts:7-73](). Implements `IChatMessage` [packages/server/src/Interface.ts:82-103]().
- **ChatMessageFeedback**: Defined in `ChatMessageFeedback.ts` [packages/server/src/database/entities/ChatMessageFeedback.ts:7-31](). Implements `IChatMessageFeedback` [packages/server/src/Interface.ts:105-113]().
- **Credential**: Defined in `Credential.ts` [packages/server/src/database/entities/Credential.ts](). Implements `ICredential` [packages/server/src/Interface.ts:138-146]().
- **Tool**: Defined in `Tool.ts` [packages/server/src/database/entities/Tool.ts:6-38](). Implements `ITool` [packages/server/src/Interface.ts:115-126]().
- **Execution**: Defined in `Execution.ts`. Implements `IExecution` [packages/server/src/Interface.ts:176-188]().

**Key Schema Characteristics:**

1. **UUID Primary Keys**: Most entities use UUID-based primary keys (e.g., `ChatMessage.id` [packages/server/src/database/entities/ChatMessage.ts:9]()).
2. **Text Storage for JSON**: Complex data structures like `flowData` [packages/server/src/database/entities/ChatFlow.ts:21]() or `executionData` [packages/server/src/Interface.ts:178]() are stored as `text` or `longtext`.
3. **Workspace Isolation**: User-created entities include a `workspaceId` column for multi-tenancy [packages/server/src/database/entities/ChatFlow.ts:74]().
4. **Timestamps**: Automatic tracking via `@CreateDateColumn` [packages/server/src/database/entities/ChatMessage.ts:65-66]() and `@UpdateDateColumn` [packages/server/src/database/entities/ChatFlow.ts:61-62]().

---

## Database-Specific Migration Differences

While migrations maintain functional parity, implementation details differ due to SQL dialect variations.

### PostgreSQL Field Types
PostgreSQL migrations often require explicit type casting. Migration `FieldTypes1710497452584` demonstrates altering columns to use the `uuid` type with specific `USING` clauses [packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts:7-12]().

### MySQL/MariaDB Long Text
MySQL and MariaDB require `LONGTEXT` for very large columns. Migration `LongTextColumn1722301395521` handles this for columns that might exceed standard `TEXT` limits [packages/server/src/database/migrations/mysql/index.ts:29]().

### Indexing Syntax
Index creation varies. PostgreSQL uses `CREATE INDEX IF NOT EXISTS` [packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts:19](), while MySQL/MariaDB might use specific index classes like `AddChatFlowNameIndex1759424828558` [packages/server/src/database/migrations/mysql/index.ts:43]() for performance.

Sources: [packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts](), [packages/server/src/database/migrations/mysql/index.ts](), [packages/server/src/database/migrations/mariadb/index.ts]()

---

## Enterprise vs Open Source Migrations

Flowise merges enterprise migrations into the main migration arrays. These migrations handle multi-tenancy, organizations, and SSO.

### Migration Import Pattern

The index files for each database type import migrations from both the core and enterprise directories:

- **MySQL**: [packages/server/src/database/migrations/mysql/index.ts:51-63]()
- **Postgres**: [packages/server/src/database/migrations/postgres/index.ts:49-61]()
- **SQLite**: [packages/server/src/database/migrations/sqlite/index.ts:47-59]()
- **MariaDB**: [packages/server/src/database/migrations/mariadb/index.ts:50-62]()

### Enterprise Migration Scope

Enterprise migrations cover:
- **Auth Tables**: `AddAuthTables1720230151482` [packages/server/src/database/migrations/mysql/index.ts:53]()
- **Workspaces**: `AddWorkspace1720230151484` [packages/server/src/database/migrations/mysql/index.ts:54]()
- **Organizations**: `AddOrganization1727798417345` [packages/server/src/database/migrations/mysql/index.ts:57]()
- **Linking**: `LinkWorkspaceId1729130948686` [packages/server/src/database/migrations/mysql/index.ts:58]()

Sources: [packages/server/src/database/migrations/mysql/index.ts](), [packages/server/src/database/migrations/postgres/index.ts](), [packages/server/src/database/migrations/sqlite/index.ts]()

---

## Database Initialization Summary

The `DataSource.ts` file is responsible for initializing the connection and configuring the `DataSource` instance with the correct entities and migrations.

Initialization Flow
```mermaid
graph TD
    "init_fn"["DataSource.ts: init()"] --> "EnvCheck"["Check DATABASE_TYPE"]
    "EnvCheck" -->|"sqlite"| "SQLiteDS"["New DataSource (sqlite)"]
    "EnvCheck" -->|"postgres"| "PostgresDS"["New DataSource (postgres)"]
    "EnvCheck" -->|"mysql"| "MySQLDS"["New DataSource (mysql)"]
    "EnvCheck" -->|"mariadb"| "MariaDBDS"["New DataSource (mariadb)"]
    
    "SQLiteDS" --> "LoadEntities"["entities: Object.values(entities)"]
    "PostgresDS" --> "LoadEntities"
    "MySQLDS" --> "LoadEntities"
    "MariaDBDS" --> "LoadEntities"
    
    "SQLiteDS" --> "LoadSQLiteMig"["migrations: sqliteMigrations"]
    "PostgresDS" --> "LoadPostgresMig"["migrations: postgresMigrations"]
    "MySQLDS" --> "LoadMySQLMig"["migrations: mysqlMigrations"]
    "MariaDBDS" --> "LoadMariaDBMig"["migrations: mariadbMigrations"]
```
Sources: [packages/server/src/DataSource.ts:15-121](), [packages/server/src/database/entities/index.ts:33-67]()

The `getDataSource()` function ensures that `init()` is called before returning the `appDataSource` instance [packages/server/src/DataSource.ts:104-109](). SSL configuration is also handled dynamically via `getDatabaseSSLFromEnv()` [packages/server/src/DataSource.ts:111-121]().

---

# Page: Vector Stores & Record Managers

# Vector Stores & Record Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/AstraApi.credential.ts](packages/components/credentials/AstraApi.credential.ts)
- [packages/components/credentials/BaiduApi.credential.ts](packages/components/credentials/BaiduApi.credential.ts)
- [packages/components/credentials/ChromaApi.credential.ts](packages/components/credentials/ChromaApi.credential.ts)
- [packages/components/credentials/CouchbaseApi.credential.ts](packages/components/credentials/CouchbaseApi.credential.ts)
- [packages/components/credentials/MongoDBUrlApi.credential.ts](packages/components/credentials/MongoDBUrlApi.credential.ts)
- [packages/components/credentials/MySQLApi.credential.ts](packages/components/credentials/MySQLApi.credential.ts)
- [packages/components/credentials/OpenSearchUrl.credential.ts](packages/components/credentials/OpenSearchUrl.credential.ts)
- [packages/components/credentials/PostgresUrl.credential.ts](packages/components/credentials/PostgresUrl.credential.ts)
- [packages/components/nodes/chains/VectaraChain/VectaraChain.ts](packages/components/nodes/chains/VectaraChain/VectaraChain.ts)
- [packages/components/nodes/chains/VectaraChain/vectara.png](packages/components/nodes/chains/VectaraChain/vectara.png)
- [packages/components/nodes/chatmodels/ChatBaiduWenxin/ChatBaiduWenxin.test.ts](packages/components/nodes/chatmodels/ChatBaiduWenxin/ChatBaiduWenxin.test.ts)
- [packages/components/nodes/chatmodels/ChatBaiduWenxin/ChatBaiduWenxin.ts](packages/components/nodes/chatmodels/ChatBaiduWenxin/ChatBaiduWenxin.ts)
- [packages/components/nodes/chatmodels/ChatBaiduWenxin/baiduwenxin.svg](packages/components/nodes/chatmodels/ChatBaiduWenxin/baiduwenxin.svg)
- [packages/components/nodes/chatmodels/ChatNemoGuardrails/NemoClient.ts](packages/components/nodes/chatmodels/ChatNemoGuardrails/NemoClient.ts)
- [packages/components/nodes/chatmodels/ChatNemoGuardrails/nemo.svg](packages/components/nodes/chatmodels/ChatNemoGuardrails/nemo.svg)
- [packages/components/nodes/chatmodels/ChatNemoGuardrails/readme.md](packages/components/nodes/chatmodels/ChatNemoGuardrails/readme.md)
- [packages/components/nodes/llms/Replicate/Replicate.ts](packages/components/nodes/llms/Replicate/Replicate.ts)
- [packages/components/nodes/llms/Replicate/replicate.svg](packages/components/nodes/llms/Replicate/replicate.svg)
- [packages/components/nodes/memory/AgentMemory/AgentMemory.ts](packages/components/nodes/memory/AgentMemory/AgentMemory.ts)
- [packages/components/nodes/memory/AgentMemory/MySQLAgentMemory/MySQLAgentMemory.ts](packages/components/nodes/memory/AgentMemory/MySQLAgentMemory/MySQLAgentMemory.ts)
- [packages/components/nodes/memory/AgentMemory/PostgresAgentMemory/PostgresAgentMemory.ts](packages/components/nodes/memory/AgentMemory/PostgresAgentMemory/PostgresAgentMemory.ts)
- [packages/components/nodes/memory/AgentMemory/SQLiteAgentMemory/SQLiteAgentMemory.ts](packages/components/nodes/memory/AgentMemory/SQLiteAgentMemory/SQLiteAgentMemory.ts)
- [packages/components/nodes/memory/ZepMemoryCloud/ZepMemoryCloud.ts](packages/components/nodes/memory/ZepMemoryCloud/ZepMemoryCloud.ts)
- [packages/components/nodes/recordmanager/MySQLRecordManager/MySQLrecordManager.ts](packages/components/nodes/recordmanager/MySQLRecordManager/MySQLrecordManager.ts)
- [packages/components/nodes/recordmanager/MySQLRecordManager/mysql.png](packages/components/nodes/recordmanager/MySQLRecordManager/mysql.png)
- [packages/components/nodes/recordmanager/PostgresRecordManager/PostgresRecordManager.ts](packages/components/nodes/recordmanager/PostgresRecordManager/PostgresRecordManager.ts)
- [packages/components/nodes/recordmanager/PostgresRecordManager/postgres.svg](packages/components/nodes/recordmanager/PostgresRecordManager/postgres.svg)
- [packages/components/nodes/recordmanager/SQLiteRecordManager/SQLiteRecordManager.ts](packages/components/nodes/recordmanager/SQLiteRecordManager/SQLiteRecordManager.ts)
- [packages/components/nodes/recordmanager/SQLiteRecordManager/sqlite.png](packages/components/nodes/recordmanager/SQLiteRecordManager/sqlite.png)
- [packages/components/nodes/vectorstores/Astra/Astra.ts](packages/components/nodes/vectorstores/Astra/Astra.ts)
- [packages/components/nodes/vectorstores/Astra/astra.svg](packages/components/nodes/vectorstores/Astra/astra.svg)
- [packages/components/nodes/vectorstores/Chroma/Chroma.ts](packages/components/nodes/vectorstores/Chroma/Chroma.ts)
- [packages/components/nodes/vectorstores/Chroma/chroma.svg](packages/components/nodes/vectorstores/Chroma/chroma.svg)
- [packages/components/nodes/vectorstores/Chroma/core.ts](packages/components/nodes/vectorstores/Chroma/core.ts)
- [packages/components/nodes/vectorstores/Couchbase/Couchbase.ts](packages/components/nodes/vectorstores/Couchbase/Couchbase.ts)
- [packages/components/nodes/vectorstores/Couchbase/couchbase.svg](packages/components/nodes/vectorstores/Couchbase/couchbase.svg)
- [packages/components/nodes/vectorstores/Faiss/faiss.svg](packages/components/nodes/vectorstores/Faiss/faiss.svg)
- [packages/components/nodes/vectorstores/InMemory/InMemoryVectorStore.ts](packages/components/nodes/vectorstores/InMemory/InMemoryVectorStore.ts)
- [packages/components/nodes/vectorstores/InMemory/memory.svg](packages/components/nodes/vectorstores/InMemory/memory.svg)
- [packages/components/nodes/vectorstores/Kendra/Kendra.ts](packages/components/nodes/vectorstores/Kendra/Kendra.ts)
- [packages/components/nodes/vectorstores/Milvus/Milvus.ts](packages/components/nodes/vectorstores/Milvus/Milvus.ts)
- [packages/components/nodes/vectorstores/OpenSearch/OpenSearch.ts](packages/components/nodes/vectorstores/OpenSearch/OpenSearch.ts)
- [packages/components/nodes/vectorstores/OpenSearch/opensearch.svg](packages/components/nodes/vectorstores/OpenSearch/opensearch.svg)
- [packages/components/nodes/vectorstores/Pinecone/Pinecone.ts](packages/components/nodes/vectorstores/Pinecone/Pinecone.ts)
- [packages/components/nodes/vectorstores/Pinecone/pinecone.svg](packages/components/nodes/vectorstores/Pinecone/pinecone.svg)
- [packages/components/nodes/vectorstores/Postgres/Postgres.ts](packages/components/nodes/vectorstores/Postgres/Postgres.ts)
- [packages/components/nodes/vectorstores/Postgres/driver/PGVector.ts](packages/components/nodes/vectorstores/Postgres/driver/PGVector.ts)
- [packages/components/nodes/vectorstores/Postgres/driver/TypeORM.ts](packages/components/nodes/vectorstores/Postgres/driver/TypeORM.ts)
- [packages/components/nodes/vectorstores/Qdrant/Qdrant.ts](packages/components/nodes/vectorstores/Qdrant/Qdrant.ts)
- [packages/components/nodes/vectorstores/Supabase/Supabase.ts](packages/components/nodes/vectorstores/Supabase/Supabase.ts)
- [packages/components/nodes/vectorstores/Upstash/Upstash.ts](packages/components/nodes/vectorstores/Upstash/Upstash.ts)
- [packages/components/nodes/vectorstores/Vectara/Vectara.ts](packages/components/nodes/vectorstores/Vectara/Vectara.ts)
- [packages/components/nodes/vectorstores/Vectara/Vectara_Upload.ts](packages/components/nodes/vectorstores/Vectara/Vectara_Upload.ts)
- [packages/components/nodes/vectorstores/Weaviate/Weaviate.ts](packages/components/nodes/vectorstores/Weaviate/Weaviate.ts)
- [packages/components/nodes/vectorstores/Zep/Zep.ts](packages/components/nodes/vectorstores/Zep/Zep.ts)
- [packages/components/nodes/vectorstores/ZepCloud/ZepCloud.ts](packages/components/nodes/vectorstores/ZepCloud/ZepCloud.ts)
- [packages/server/marketplaces/chatflows/HuggingFace LLM Chain.json](packages/server/marketplaces/chatflows/HuggingFace LLM Chain.json)
- [packages/server/marketplaces/chatflows/List Output Parser.json](packages/server/marketplaces/chatflows/List Output Parser.json)
- [packages/server/marketplaces/chatflows/Prompt Chaining.json](packages/server/marketplaces/chatflows/Prompt Chaining.json)
- [packages/server/marketplaces/chatflows/Replicate LLM.json](packages/server/marketplaces/chatflows/Replicate LLM.json)

</details>



This page documents the vector store implementations and record management systems in Flowise. These components are responsible for the storage, indexing, and retrieval of high-dimensional vector embeddings, as well as the deduplication of documents during the "upsert" process.

---

## Vector Store Architecture

Vector stores in Flowise implement the `INode` interface and typically output two types of objects: a `VectorStoreRetriever` (for use in chains) and the raw `VectorStore` instance [packages/components/nodes/vectorstores/Pinecone/Pinecone.ts:114-125](). Most implementations wrap LangChain's vector store classes, extending them with Flowise-specific `vectorStoreMethods` for lifecycle management [packages/components/nodes/vectorstores/Pinecone/Pinecone.ts:129-130]().

### Data Flow: Upsert vs. Retrieval

Flowise distinguishes between the **Initialization** (retrieval) and **Upsert** (indexing) phases of a vector store's lifecycle. During the upsert phase, the system can optionally use a `RecordManager` to track document hashes and prevent duplicate entries [packages/components/nodes/vectorstores/Pinecone/Pinecone.ts:165-177]().

**Title: Vector Store Lifecycle Data Flow**
```mermaid
graph TD
    subgraph "Upsert Phase (Indexing)"
        A["Document Loader"] --> B["Text Splitter"]
        B --> C["Embeddings Node"]
        C --> D["Vector Store Node (upsert)"]
        D --> E["Record Manager (Optional)"]
        E --> F["Vector Database (Pinecone/Postgres/etc)"]
    end

    subgraph "Query Phase (Retrieval)"
        G["User Query"] --> H["Embeddings Node"]
        H --> I["Vector Store Node (init)"]
        I --> J["Similarity Search"]
        J --> K["Retrieved Documents"]
    end
```
**Sources:** [packages/components/nodes/vectorstores/Pinecone/Pinecone.ts:129-185](), [packages/components/nodes/vectorstores/Postgres/Postgres.ts:241-300](), [packages/components/nodes/vectorstores/Qdrant/Qdrant.ts:195-230]()

---

## Supported Vector Stores

Flowise supports a wide range of providers. Each node handles specific credential mapping and provider-specific parameters (e.g., namespaces, indexes, or collections).

### Key Implementations

| Vector Store | Node Class | Primary Dependencies | Key Features |
|--------------|------------|----------------------|--------------|
| **Pinecone** | `Pinecone_VectorStores` | `@langchain/pinecone` | Namespaces, Metadata filtering, MMR search [packages/components/nodes/vectorstores/Pinecone/Pinecone.ts:12-24]() |
| **Postgres** | `Postgres_VectorStores` | `typeorm`, `pgvector` | Local hosting, distance strategies (Cosine, Euclidean, Inner Product) [packages/components/nodes/vectorstores/Postgres/Postgres.ts:35-57]() |
| **Qdrant** | `Qdrant_VectorStores` | `@qdrant/js-client-rest` | Scalable Rust-based store, custom payload keys [packages/components/nodes/vectorstores/Qdrant/Qdrant.ts:19-42]() |
| **Vectara** | `Vectara_VectorStores` | `@langchain/community` | Search-as-a-service, hybrid search (Lambda), summary generation [packages/components/nodes/vectorstores/Vectara/Vectara.ts:16-38]() |
| **Milvus** | `Milvus_VectorStores` | `@zilliz/milvus2-sdk-node` | Advanced open-source, partition support, TLS/SSL [packages/components/nodes/vectorstores/Milvus/Milvus.ts:14-36]() |
| **Astra DB** | `Astra_VectorStores` | `@langchain/community` | DataStax serverless Cassandra-based store [packages/components/nodes/vectorstores/Astra/Astra.ts:9-31]() |
| **Supabase** | `Supabase_VectorStores` | `@supabase/supabase-js` | pgvector-based storage with RPC filter support [packages/components/nodes/vectorstores/Supabase/Supabase.ts:13-35]() |
| **InMemory** | `InMemoryVectorStore_VectorStores` | `langchain/vectorstores/memory` | Ephemeral storage for testing/small datasets [packages/components/nodes/vectorstores/InMemory/InMemoryVectorStore.ts:14-25]() |

---

## Record Managers & Deduplication

Record Managers are used to prevent duplicate document indexing and to handle efficient cleanup of old data. They track the hash of the document content and its source metadata [packages/components/nodes/recordmanager/MySQLRecordManager/MySQLrecordManager.ts:26-27]().

### The Indexing Process

When a `RecordManager` is connected to a vector store node, the `upsert` method calls the `index` function from `src/indexing` [packages/components/nodes/vectorstores/Pinecone/Pinecone.ts:168-177]().

**Title: Record Manager Indexing Sequence**
```mermaid
sequenceDiagram
    participant VS as "VectorStore Node"
    participant IDX as "indexing.ts (index function)"
    participant RM as "RecordManager (MySQL/Postgres/SQLite)"
    participant DB as "Vector Database"

    VS->>IDX: "index(docs, recordManager, vectorStore)"
    IDX->>RM: "createSchema()"
    IDX->>RM: "listKeys(sourceId)"
    RM-->>IDX: "existingKeys"
    IDX->>IDX: "Calculate hashes & Compare"
    IDX->>DB: "addDocuments(newOrUpdatedDocs)"
    IDX->>RM: "update(newKeys, hashes)"
    IDX->>DB: "delete(deletedDocs)"
```
**Sources:** [packages/components/nodes/vectorstores/Pinecone/Pinecone.ts:165-177](), [packages/components/nodes/recordmanager/MySQLRecordManager/MySQLrecordManager.ts:167-178](), [packages/components/nodes/recordmanager/PostgresRecordManager/PostgresRecordManager.ts:12-33]()

### Cleanup Modes

Record managers support three deletion/cleanup modes defined by LangChain:
1. **None**: No cleanup of old content [packages/components/nodes/recordmanager/MySQLRecordManager/MySQLrecordManager.ts:79-82]().
2. **Incremental**: Deletes previous versions of the content if the source document has changed. Requires a `SourceId Key` [packages/components/nodes/recordmanager/MySQLRecordManager/MySQLrecordManager.ts:84-88]().
3. **Full**: Same as incremental, but if the source document has been deleted, it will be deleted from the vector store as well [packages/components/nodes/recordmanager/MySQLRecordManager/MySQLrecordManager.ts:90-94]().

---

## Code Entity Mapping

The following diagram maps high-level vector store concepts to specific classes and drivers within the Flowise codebase.

**Title: Vector Store Logic & Drivers Class Hierarchy**
```mermaid
classDiagram
    class INode {
        <<interface>>
        +init()
        +vectorStoreMethods
    }
    class Postgres_VectorStores {
        +vectorStoreMethods.upsert()
        +vectorStoreMethods.delete()
    }
    class VectorStoreDriver {
        <<abstract>>
        +upsert()
        +search()
    }
    class TypeORMDriver {
        +save()
    }
    class RecordManagerInterface {
        <<interface>>
        +update()
        +listKeys()
    }
    class MySQLRecordManager {
        +tableName
        +namespace
    }

    INode <|.. Postgres_VectorStores
    Postgres_VectorStores --> VectorStoreDriver
    VectorStoreDriver <|-- TypeORMDriver
    RecordManagerInterface <|.. MySQLRecordManager
```
**Sources:** [packages/components/nodes/vectorstores/Postgres/Postgres.ts:35-47](), [packages/components/nodes/vectorstores/Postgres/driver/Base.ts:8-10](), [packages/components/nodes/vectorstores/Postgres/driver/TypeORM.ts:9-10](), [packages/components/nodes/recordmanager/MySQLRecordManager/MySQLrecordManager.ts:167-178]()

---

## Implementation Details: Postgres (pgvector)

The Postgres implementation is highly flexible, supporting multiple drivers and distance strategies.

### Distance Strategies
Flowise supports the following pgvector distance operators:
- **Cosine**: `cosine` (default)
- **Euclidean**: `euclidean`
- **Inner Product**: `innerProduct`

**Sources:** [packages/components/nodes/vectorstores/Postgres/Postgres.ts:142-163]()

### Dynamic Credential Resolution
The Postgres node can use environment variables (`POSTGRES_VECTORSTORE_USER`, etc.) or Flowise credentials. It resolves these using `getCredentialData` and `getCredentialParam` [packages/components/nodes/vectorstores/Postgres/Postgres.ts:13-14](), [packages/components/nodes/vectorstores/Postgres/Postgres.ts:249-251]().

---

## Implementation Details: Vectara

Vectara is unique as it handles both embeddings and retrieval internally. It also supports "Grounded Generation" (RAG) directly via the `VectaraQAChain` [packages/components/nodes/chains/VectaraChain/VectaraChain.ts:39-58]().

### Summary & Citations
The `VectaraChain_Chains` implementation includes helper functions to reorder citations in the generated summary to match the search results.

- `reorderCitations(unorderedSummary)`: Uses regex to normalize citation numbers (e.g., `[3][1]` becomes `[1][2]`) [packages/components/nodes/chains/VectaraChain/VectaraChain.ts:11-21]().
- `applyCitationOrder(searchResults, unorderedSummary)`: Reorders the raw search result array to align with the sequence of citations in the text [packages/components/nodes/chains/VectaraChain/VectaraChain.ts:22-37]().

### Hybrid Search
The `lambda` parameter in Vectara nodes controls the balance between neural search (0.0) and keyword-based search (1.0) [packages/components/nodes/vectorstores/Vectara/Vectara.ts:90-99]().

---

## Metadata Filtering

Most vector stores support metadata filtering via a JSON input or specific query strings.

| Provider | Filter Input Name | Format |
|----------|-------------------|--------|
| Pinecone | `pineconeMetadataFilter` | JSON [packages/components/nodes/vectorstores/Pinecone/Pinecone.ts:96-102]() |
| Qdrant | `qdrantFilter` | JSON [packages/components/nodes/vectorstores/Qdrant/Qdrant.ts:170-177]() |
| Milvus | `milvusFilter` | String Query [packages/components/nodes/vectorstores/Milvus/Milvus.ts:96-105]() |
| Vectara | `filter` | String [packages/components/nodes/vectorstores/Vectara/Vectara.ts:62-70]() |
| Supabase | `supabaseMetadataFilter` | JSON [packages/components/nodes/vectorstores/Supabase/Supabase.ts:78-84]() |

**Sources:** [packages/components/nodes/vectorstores/Pinecone/Pinecone.ts:96-102](), [packages/components/nodes/vectorstores/Milvus/Milvus.ts:96-105](), [packages/components/nodes/vectorstores/Vectara/Vectara.ts:62-70](), [packages/components/nodes/vectorstores/Supabase/Supabase.ts:78-84]()

---

# Page: Multi-Tenancy & Enterprise Features

# Multi-Tenancy & Enterprise Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/src/IdentityManager.ts](packages/server/src/IdentityManager.ts)
- [packages/server/src/StripeManager.ts](packages/server/src/StripeManager.ts)
- [packages/server/src/UsageCacheManager.ts](packages/server/src/UsageCacheManager.ts)
- [packages/server/src/enterprise/controllers/audit/index.ts](packages/server/src/enterprise/controllers/audit/index.ts)
- [packages/server/src/enterprise/controllers/login-method.controller.ts](packages/server/src/enterprise/controllers/login-method.controller.ts)
- [packages/server/src/enterprise/controllers/organization-user.controller.ts](packages/server/src/enterprise/controllers/organization-user.controller.ts)
- [packages/server/src/enterprise/controllers/workspace-user.controller.ts](packages/server/src/enterprise/controllers/workspace-user.controller.ts)
- [packages/server/src/enterprise/controllers/workspace.controller.ts](packages/server/src/enterprise/controllers/workspace.controller.ts)
- [packages/server/src/enterprise/database/entities/user.entity.ts](packages/server/src/enterprise/database/entities/user.entity.ts)
- [packages/server/src/enterprise/database/migrations/mariadb/1780000000000-AddSSOIdentityBinding.ts](packages/server/src/enterprise/database/migrations/mariadb/1780000000000-AddSSOIdentityBinding.ts)
- [packages/server/src/enterprise/database/migrations/mysql/1780000000000-AddSSOIdentityBinding.ts](packages/server/src/enterprise/database/migrations/mysql/1780000000000-AddSSOIdentityBinding.ts)
- [packages/server/src/enterprise/database/migrations/postgres/1780000000000-AddSSOIdentityBinding.ts](packages/server/src/enterprise/database/migrations/postgres/1780000000000-AddSSOIdentityBinding.ts)
- [packages/server/src/enterprise/database/migrations/sqlite/1780000000000-AddSSOIdentityBinding.ts](packages/server/src/enterprise/database/migrations/sqlite/1780000000000-AddSSOIdentityBinding.ts)
- [packages/server/src/enterprise/middleware/passport/index.ts](packages/server/src/enterprise/middleware/passport/index.ts)
- [packages/server/src/enterprise/rbac/Permissions.ts](packages/server/src/enterprise/rbac/Permissions.ts)
- [packages/server/src/enterprise/routes/audit/index.ts](packages/server/src/enterprise/routes/audit/index.ts)
- [packages/server/src/enterprise/routes/login-method.route.ts](packages/server/src/enterprise/routes/login-method.route.ts)
- [packages/server/src/enterprise/routes/organization.route.ts](packages/server/src/enterprise/routes/organization.route.ts)
- [packages/server/src/enterprise/services/account.service.ts](packages/server/src/enterprise/services/account.service.ts)
- [packages/server/src/enterprise/services/audit/index.ts](packages/server/src/enterprise/services/audit/index.ts)
- [packages/server/src/enterprise/services/login-method.service.ts](packages/server/src/enterprise/services/login-method.service.ts)
- [packages/server/src/enterprise/services/organization-user.service.ts](packages/server/src/enterprise/services/organization-user.service.ts)
- [packages/server/src/enterprise/services/role.service.ts](packages/server/src/enterprise/services/role.service.ts)
- [packages/server/src/enterprise/services/user.service.ts](packages/server/src/enterprise/services/user.service.ts)
- [packages/server/src/enterprise/services/workspace-user.service.ts](packages/server/src/enterprise/services/workspace-user.service.ts)
- [packages/server/src/enterprise/services/workspace.service.ts](packages/server/src/enterprise/services/workspace.service.ts)
- [packages/server/src/enterprise/sso/Auth0SSO.ts](packages/server/src/enterprise/sso/Auth0SSO.ts)
- [packages/server/src/enterprise/sso/AzureSSO.ts](packages/server/src/enterprise/sso/AzureSSO.ts)
- [packages/server/src/enterprise/sso/GithubSSO.ts](packages/server/src/enterprise/sso/GithubSSO.ts)
- [packages/server/src/enterprise/sso/GoogleSSO.ts](packages/server/src/enterprise/sso/GoogleSSO.ts)
- [packages/server/src/enterprise/sso/SSOBase.test.ts](packages/server/src/enterprise/sso/SSOBase.test.ts)
- [packages/server/src/enterprise/sso/SSOBase.ts](packages/server/src/enterprise/sso/SSOBase.ts)
- [packages/server/src/routes/executions/index.ts](packages/server/src/routes/executions/index.ts)
- [packages/ui/src/api/audit.js](packages/ui/src/api/audit.js)
- [packages/ui/src/api/workspace.js](packages/ui/src/api/workspace.js)
- [packages/ui/src/layout/MainLayout/AnnouncementBanner.jsx](packages/ui/src/layout/MainLayout/AnnouncementBanner.jsx)
- [packages/ui/src/layout/MainLayout/Header/index.jsx](packages/ui/src/layout/MainLayout/Header/index.jsx)
- [packages/ui/src/views/account/index.jsx](packages/ui/src/views/account/index.jsx)
- [packages/ui/src/views/agentexecutions/ExecutionDetails.jsx](packages/ui/src/views/agentexecutions/ExecutionDetails.jsx)
- [packages/ui/src/views/agentexecutions/ShareExecutionDialog.jsx](packages/ui/src/views/agentexecutions/ShareExecutionDialog.jsx)
- [packages/ui/src/views/auth/loginActivity.jsx](packages/ui/src/views/auth/loginActivity.jsx)
- [packages/ui/src/views/auth/register.jsx](packages/ui/src/views/auth/register.jsx)
- [packages/ui/src/views/auth/signIn.jsx](packages/ui/src/views/auth/signIn.jsx)
- [packages/ui/src/views/auth/ssoConfig.jsx](packages/ui/src/views/auth/ssoConfig.jsx)
- [packages/ui/src/views/workspace/EditWorkspaceUserRoleDialog.jsx](packages/ui/src/views/workspace/EditWorkspaceUserRoleDialog.jsx)
- [packages/ui/src/views/workspace/WorkspaceUsers.jsx](packages/ui/src/views/workspace/WorkspaceUsers.jsx)

</details>



This page describes the technical implementation of multi-tenancy, organization structures, and enterprise-grade security features within Flowise. The system utilizes a hierarchical scoping model (`Organization > Workspace > User`) to enforce data isolation, alongside advanced authentication methods (Enterprise SSO via Auth0, GitHub, Google, Azure AD, and local JWT strategies), Role-Based Access Control (RBAC), subscription-based tier management via Stripe, and workspace sharing mechanics.

---

## 1. Overview of Multi-Tenancy Architecture

Flowise implements strict multi-tenancy by scoping resources (such as `ChatFlow`, `Credential`, `Variable`, `Assistant`, `Tool`, and `ChatMessage`) to specific `workspaceId` and `organizationId` identifiers. The architecture supports single-user Open Source instances, Cloud deployments, and multi-tenant Enterprise environments.

### Data Isolation Hierarchy
1. **Organization**: The top-level enterprise container. In Enterprise and Cloud modes, an organization contains multiple workspaces and users [packages/server/src/enterprise/database/entities/organization.entity:37-37]().
2. **Workspace**: A logical grouping of projects and resources. All chatflows, executions, and operational data are filtered by `workspaceId` [packages/server/src/enterprise/database/entities/workspace.entity:41-41]().
3. **User**: Associated with organizations and workspaces via junction entities (`OrganizationUser`, `WorkspaceUser`) that define their respective security roles and activation statuses [packages/server/src/enterprise/database/entities/organization-user.entity:36-36](), [packages/server/src/enterprise/database/entities/workspace-user.entity:40-40]().

### Account Service Flow
The `AccountService` manages the initialization and lifecycle of these entities during registration and onboarding, adhering to the active platform type managed by `IdentityManager` [packages/server/src/enterprise/services/account.service.ts:78-98]().

| Platform Type | Organization Behavior | Workspace Behavior |
| :--- | :--- | :--- |
| `OPEN_SOURCE` | Single default organization initialized | Single default workspace initialized |
| `CLOUD` / `ENTERPRISE` | New organization created per workspace owner | Workspaces created, invited, and shared via `AccountService` [packages/server/src/enterprise/services/account.service.ts:78-98]() |

Sources: [packages/server/src/enterprise/services/account.service.ts:78-136](), [packages/server/src/enterprise/database/entities/organization.entity:37-37](), [packages/server/src/enterprise/database/entities/workspace.entity:41-41](), [packages/server/src/enterprise/services/account.service.ts:35-41]()

---

## 2. Enterprise Authentication & SSO

Flowise supports multiple authentication strategies, including standard Email/Password authentication and Enterprise SSO integration with Auth0, GitHub, Google, and Azure AD.

### Authentication Middleware & Passport Integration
The Express application uses `passport.js` to manage session persistence, cookie serialization, and strategy validation [packages/server/src/enterprise/middleware/passport/index.ts:80-96]().
* **Session Store**: In `MODE=queue`, sessions are stored in Redis via `initializeRedisClientAndStore()` [packages/server/src/enterprise/middleware/passport/index.ts:68-70](). In standard mode, sessions can be persisted via TypeORM database session stores (`initializeDBClientAndStore()`) [packages/server/src/enterprise/middleware/passport/index.ts:72-76]().
* **Security Cookies**: Session cookies are configured with `httpOnly: true` and `sameSite: 'lax'`, enforcing secure transmission over HTTPS in production environments [packages/server/src/enterprise/middleware/passport/index.ts:58-61]().
* **Local Strategy**: The `'login'` passport strategy utilizes `AccountService.login()` to authenticate user credentials, update workspace login timestamps, and establish organization contexts [packages/server/src/enterprise/middleware/passport/index.ts:108-147]().

### SSO Implementation
SSO providers inherit from the abstract base class `SSOBase` and register OAuth2/OIDC callbacks [packages/server/src/enterprise/sso/SSOBase.ts:18-37]().
* **Supported Providers**: `Auth0SSO` [packages/server/src/enterprise/sso/Auth0SSO.ts:6-6](), `AzureSSO` [packages/server/src/enterprise/sso/AzureSSO.ts:6-6](), `GithubSSO` [packages/server/src/enterprise/sso/GithubSSO.ts:6-6](), and `GoogleSSO` [packages/server/src/enterprise/sso/GoogleSSO.ts:6-6]().
* **Identity Validation & Binding**: During `verifyAndLogin()`, `SSOBase` validates user existence, prevents unverified or pending invited users from auto-activating via SSO, and binds the provider subject ID (`ssoSubjectId`) to the `User` entity via `UserService.bindSSOIdentity()` [packages/server/src/enterprise/sso/SSOBase.ts:38-93]().

### SSO Authentication and Workspace Resolution Flow

Title: "SSO Authentication and Workspace Resolution Flow"
```mermaid
sequenceDiagram
    participant UserUI as "User (packages/ui)"
    participant Passport as "PassportMiddleware (packages/server/src/enterprise/middleware/passport)"
    participant SSOBase as "SSOBase (packages/server/src/enterprise/sso/SSOBase)"
    participant UserSvc as "UserService (packages/server/src/enterprise/services/user.service)"
    participant WSUserSvc as "WorkspaceUserService (packages/server/src/enterprise/services/workspace-user.service)"
    participant DB as "AppDataSource (TypeORM)"

    UserUI->>Passport: GET /api/v1/:provider/login
    Passport->>SSOBase: authenticate(provider)
    SSOBase->>DB: readUserByEmail(email)
    DB-->>SSOBase: User Entity
    SSOBase->>UserSvc: bindSSOIdentity(userId, provider, subjectId)
    SSOBase->>WSUserSvc: readWorkspaceUserByLastLogin(userId)
    WSUserSvc-->>SSOBase: WorkspaceUser Record
    SSOBase-->>Passport: LoggedInUser Payload + AssignedWorkspaces
    Passport-->>UserUI: Set-Cookie: connect.sid (Session Established)
```

Sources: [packages/server/src/enterprise/middleware/passport/index.ts:101-160](), [packages/server/src/enterprise/services/account.service.ts:121-136](), [packages/server/src/IdentityManager.ts:10-40](), [packages/server/src/enterprise/sso/SSOBase.ts:38-133](), [packages/server/src/enterprise/services/user.service.ts:71-73]()

---

## 3. Role-Based Access Control (RBAC)

Access control in Flowise is governed by granular permissions mapped to `Role` entities at both the organization and workspace boundaries [packages/server/src/enterprise/rbac/Permissions.ts:1-91]().

### Permission Definitions
The `Permissions` class defines categorical capabilities across resources such as chatflows, agentflows, tools, credentials, variables, API keys, document stores, datasets, and executions [packages/server/src/enterprise/rbac/Permissions.ts:8-91](). Each permission specifies whether it applies globally or is scoped to workspaces.

### Request Guards and Authorization
API controllers utilize security guard utilities (such as `assertWorkspaceIdAccessibleToUser`, `assertQueryOrganizationMatchesActiveOrg`, and `userMayManageOrgUsers`) to inspect the `req.user` object attached by Passport and ensure that IDOR (Insecure Direct Object Reference) and cross-tenant data access attempts are blocked [packages/server/src/enterprise/controllers/workspace-user.controller.ts:33-88]().

Sources: [packages/server/src/enterprise/rbac/Permissions.ts:1-189](), [packages/server/src/enterprise/controllers/workspace-user.controller.ts:33-95]()

---

## 4. Subscription Tiers & Quota Management

Enterprise and Cloud instances enforce resource quotas (such as AI predictions limits, storage limits, and seat counts) integrated directly with Stripe [packages/server/src/StripeManager.ts:9-120]().

### Subscription Management via StripeManager
* **Product & Feature Resolution**: The `StripeManager.getFeaturesByPlan()` method fetches active subscription metadata from Stripe and caches feature flags (prefixed with `feat:`) using `UsageCacheManager` [packages/server/src/StripeManager.ts:76-120]().
* **Customer Portal Sessions**: `StripeManager.createStripeCustomerPortalSession()` generates secure billing portal redirect URLs for subscription management and seat scaling [packages/server/src/StripeManager.ts:122-165]().
* **Usage Enforcement**: The `checkUsageLimit()` utility intercepts operations to ensure organizations remain within their provisioned usage tiers [packages/server/src/enterprise/services/account.service.ts:32-32]().

Sources: [packages/server/src/StripeManager.ts:9-165](), [packages/server/src/enterprise/services/account.service.ts:32-32](), [packages/server/src/UsageCacheManager.ts:10-25]()

---

## 5. Workspace Scoping, Sharing, and Cleanup

Every data retrieval and write operation in enterprise Flowise is filtered by `workspaceId`.

### Entity Relationship Scoping

Title: "Entity Relationship Scoping Diagram"
```mermaid
classDiagram
    class UserEntity {
        +String id
        +String email
        +UserStatus status
    }
    class OrganizationEntity {
        +String id
        +String name
    }
    class WorkspaceEntity {
        +String id
        +String name
        +String organizationId
    }
    class ChatFlowEntity {
        +String id
        +String workspaceId
    }
    class ChatMessageEntity {
        +String id
        +String workspaceId
        +String chatflowid
    }

    UserEntity "1" -- "*" OrganizationUser : "belongs to"
    OrganizationEntity "1" -- "*" OrganizationUser : "contains"
    OrganizationEntity "1" -- "*" WorkspaceEntity : "owns"
    WorkspaceEntity "1" -- "*" WorkspaceUser : "has members"
    UserEntity "1" -- "*" WorkspaceUser : "member of"
    WorkspaceEntity "1" -- "*" ChatFlowEntity : "contains"
    ChatFlowEntity "1" -- "*" ChatMessageEntity : "generates"
```

### Account Deletion & Cascading Cleanup
When an account or workspace is purged, `AccountService` coordinates a secure teardown transaction across TypeORM `QueryRunner`:
1. **Storage Cleanup**: Associated filesystem or cloud storage folders are removed using `removeFolderFromStorage()` [packages/server/src/enterprise/services/account.service.ts:2-2]().
2. **Database Purge**: All associated child entities (`ChatFlow`, `Credential`, `Tool`, `Variable`, `Assistant`, `Dataset`, `Execution`) assigned to the workspace are deleted [packages/server/src/enterprise/services/account.service.ts:7-25]().
3. **Session Invalidation**: Active user sessions are destroyed via `destroyAllSessionsForUser()` [packages/server/src/enterprise/services/user.service.ts:10-10]().

Sources: [packages/server/src/enterprise/services/account.service.ts:1-136](), [packages/server/src/enterprise/services/user.service.ts:10-10](), [packages/server/src/enterprise/database/entities/user.entity:9-9](), [packages/server/src/enterprise/services/workspace-user.service.ts:10-30]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/views/agentflowsv2/Canvas.jsx](packages/ui/src/views/agentflowsv2/Canvas.jsx)
- [packages/ui/src/views/agentflowsv2/MarketplaceCanvas.jsx](packages/ui/src/views/agentflowsv2/MarketplaceCanvas.jsx)
- [packages/ui/src/views/agentflowsv2/index.css](packages/ui/src/views/agentflowsv2/index.css)
- [packages/ui/src/views/canvas/ButtonEdge.jsx](packages/ui/src/views/canvas/ButtonEdge.jsx)
- [packages/ui/src/views/canvas/index.css](packages/ui/src/views/canvas/index.css)
- [packages/ui/src/views/canvas/index.jsx](packages/ui/src/views/canvas/index.jsx)
- [packages/ui/src/views/chatmessage/ChatMessage.jsx](packages/ui/src/views/chatmessage/ChatMessage.jsx)
- [packages/ui/src/views/marketplaces/MarketplaceCanvas.jsx](packages/ui/src/views/marketplaces/MarketplaceCanvas.jsx)

</details>



## Purpose and Scope

This wiki page provides a high-level overview of the React-based user interface components, visual canvas architectures, chat interaction loops, and embeddable packages within Flowise (`packages/ui`, `packages/agentflow`, and `@flowiseai/observe`). 

As a PARENT page, this section outlines the core UI subsystems and links to detailed child pages for granular technical specifications.

For detailed information, refer to the following child pages:
- [Chat Interface & Streaming](#9.1)
- [Canvas & Node Rendering](#9.2)
- [Theming System](#9.3)
- [Embeddable Agentflow Package](#9.4)
- [Observe Package (Runtime Observability SDK)](#9.5)

---

## Package Structure & Architecture

The Flowise frontend architecture is organized around a primary dashboard application and specialized embeddable modules:

| Package / Directory | Purpose |
|---------------------|---------|
| `packages/ui` | The main Flowise dashboard, canvas editor, and chat preview client [packages/ui/src/views/canvas/index.jsx:1-60]() |
| `packages/agentflow` | Embeddable React component package for workflow and agent graph visualization |
| `packages/observe` | Runtime observability SDK for execution tracking and Human-In-The-Loop (HITL) interactions |

Sources: [packages/ui/src/views/canvas/index.jsx:1-60]()

---

## Visual Canvas Architecture

Flowise leverages `reactflow` to render interactive graph canvases. It supports distinct execution paradigms: standard directed acyclic graph **Chatflows** and stateful **Agentflows** [packages/ui/src/views/canvas/index.jsx:58-60](), [packages/ui/src/views/agentflowsv2/Canvas.jsx:64-65](). Connections between nodes are managed via custom edge components like `ButtonEdge` [packages/ui/src/views/canvas/ButtonEdge.jsx:13-78]().

### Diagram: UI Component to Code Mapping
```mermaid
graph TD
    subgraph "Canvas Views [packages/ui/src/views]"
        CF_Canvas["Canvas (index.jsx)"]
        AF_Canvas["AgentflowCanvas (agentflowsv2/Canvas.jsx)"]
        MP_Canvas["MarketplaceCanvas (MarketplaceCanvas.jsx)"]
    end

    subgraph "Edge Components"
        BtnEdge["ButtonEdge (ButtonEdge.jsx)"]
    end

    CF_Canvas --> BtnEdge
    AF_Canvas --> BtnEdge
    MP_Canvas --> CF_Canvas
```
Sources: [packages/ui/src/views/canvas/index.jsx:58-60](), [packages/ui/src/views/agentflowsv2/Canvas.jsx:64-65](), [packages/ui/src/views/marketplaces/MarketplaceCanvas.jsx:21-23](), [packages/ui/src/views/canvas/ButtonEdge.jsx:13-78]()

---

## Chat Interface & Streaming

The chat interface provides real-time conversational interaction with configured workflows. 
- **Message Rendering & Cards**: Utilizes memoized markdown and rich cards (`AgentReasoningCard`, `StarterPromptsCard`) [packages/ui/src/views/chatmessage/ChatMessage.jsx:52-59]().
- **Streaming & SSE**: Implements `@microsoft/fetch-event-source` to process Server-Sent Events for token-by-token streaming updates [packages/ui/src/views/chatmessage/ChatMessage.jsx:7-8]().
- **Audio Handling**: Supports audio recording wrappers with MIME-type normalization for Speech-to-Text capabilities [packages/ui/src/views/chatmessage/ChatMessage.jsx:64-118]().

For deep technical details, see [Chat Interface & Streaming](#9.1).

Sources: [packages/ui/src/views/chatmessage/ChatMessage.jsx:1-118]()

---

## Canvas & Node Rendering

The canvas view manages node state, drag-and-drop wiring, and validation. 
- **Chatflows**: Uses `CanvasNode` mapped through `nodeTypes` [packages/ui/src/views/canvas/index.jsx:58-60]().
- **Agentflows**: Uses `AgentflowCanvas` with specialized iteration and agent node definitions [packages/ui/src/views/agentflowsv2/Canvas.jsx:64-65]().
- **State Management**: Integrates with Redux actions such as `SET_DIRTY` and `SET_CHATFLOW` to track unsaved edits [packages/ui/src/views/canvas/index.jsx:8-13]().

For deep technical details, see [Canvas & Node Rendering](#9.2).

Sources: [packages/ui/src/views/canvas/index.jsx:8-13](), [packages/ui/src/views/canvas/index.jsx:58-60](), [packages/ui/src/views/agentflowsv2/Canvas.jsx:64-65]()

---

## Theming System

Flowise provides customizable theme options supporting light and dark modes via Material-UI (`@mui/material`) theme configuration and CSS variables (e.g., `.dark-mode-controls`) [packages/ui/src/views/canvas/index.css:52-88]().

For deep technical details, see [Theming System](#9.3).

Sources: [packages/ui/src/views/canvas/index.css:52-88]()

---

## Embeddable Agentflow Package

The `@flowiseai/agentflow` package allows developers to embed agent builder canvases into external web applications with a modular domain-driven architecture, imperative ref APIs, and flow validation utilities.

For deep technical details, see [Embeddable Agentflow Package](#9.4).

---

## Observe Package (Runtime Observability SDK)

The `@flowiseai/observe` runtime SDK provides components like `ExecutionsViewer` and `ExecutionDetail` for monitoring graph state, execution trees, and managing Human-In-The-Loop (HITL) interactions.

For deep technical details, see [Observe Package (Runtime Observability SDK)](#9.5).

---

## System Integration

### Diagram: UI to Backend Interaction
```mermaid
graph LR
    subgraph "UI Layer [packages/ui]"
        NodesAPI["nodesApi.getAllNodes"]
        ChatflowAPI["chatflowsApi.getSpecificChatflow"]
    end

    subgraph "Server Layer [packages/server]"
        NodesPool["NodesPool.ts"]
        ChatflowService["ChatflowService.ts"]
    end

    NodesAPI -->|GET /api/v1/nodes| NodesPool
    ChatflowAPI -->|GET /api/v1/chatflows/:id| ChatflowService
```
Sources: [packages/ui/src/views/canvas/index.jsx:111-115]()

---

# Page: Chat Interface & Streaming

# Chat Interface & Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [i18n/CODE_OF_CONDUCT-ZH.md](i18n/CODE_OF_CONDUCT-ZH.md)
- [packages/components/credentials/FireCrawlApi.credential.ts](packages/components/credentials/FireCrawlApi.credential.ts)
- [packages/components/credentials/JiraApi.credential.ts](packages/components/credentials/JiraApi.credential.ts)
- [packages/components/credentials/StripeApi.credential.ts](packages/components/credentials/StripeApi.credential.ts)
- [packages/components/nodes/documentloaders/API/APILoader.ts](packages/components/nodes/documentloaders/API/APILoader.ts)
- [packages/components/nodes/documentloaders/FireCrawl/FireCrawl.ts](packages/components/nodes/documentloaders/FireCrawl/FireCrawl.ts)
- [packages/components/nodes/documentloaders/FireCrawl/firecrawl.png](packages/components/nodes/documentloaders/FireCrawl/firecrawl.png)
- [packages/components/nodes/documentloaders/Jira/Jira.ts](packages/components/nodes/documentloaders/Jira/Jira.ts)
- [packages/components/nodes/documentloaders/Jira/jira.svg](packages/components/nodes/documentloaders/Jira/jira.svg)
- [packages/components/nodes/tools/Searxng/SearXNG.svg](packages/components/nodes/tools/Searxng/SearXNG.svg)
- [packages/components/nodes/tools/Searxng/Searxng.ts](packages/components/nodes/tools/Searxng/Searxng.ts)
- [packages/components/nodes/tools/StripeTool/StripeTool.ts](packages/components/nodes/tools/StripeTool/StripeTool.ts)
- [packages/components/nodes/tools/StripeTool/stripe.png](packages/components/nodes/tools/StripeTool/stripe.png)
- [packages/server/src/controllers/leads/index.ts](packages/server/src/controllers/leads/index.ts)
- [packages/server/src/controllers/upsert-history/index.ts](packages/server/src/controllers/upsert-history/index.ts)
- [packages/server/src/enterprise/controllers/role.controller.ts](packages/server/src/enterprise/controllers/role.controller.ts)
- [packages/server/src/routes/upsert-history/index.ts](packages/server/src/routes/upsert-history/index.ts)
- [packages/server/src/services/upsert-history/index.ts](packages/server/src/services/upsert-history/index.ts)
- [packages/ui/src/menu-items/settings.js](packages/ui/src/menu-items/settings.js)
- [packages/ui/src/ui-component/cards/StarterPromptsCard.css](packages/ui/src/ui-component/cards/StarterPromptsCard.css)
- [packages/ui/src/ui-component/dialog/ViewMessagesDialog.jsx](packages/ui/src/ui-component/dialog/ViewMessagesDialog.jsx)
- [packages/ui/src/views/agentflowsv2/Canvas.jsx](packages/ui/src/views/agentflowsv2/Canvas.jsx)
- [packages/ui/src/views/agentflowsv2/MarketplaceCanvas.jsx](packages/ui/src/views/agentflowsv2/MarketplaceCanvas.jsx)
- [packages/ui/src/views/agentflowsv2/index.css](packages/ui/src/views/agentflowsv2/index.css)
- [packages/ui/src/views/canvas/ButtonEdge.jsx](packages/ui/src/views/canvas/ButtonEdge.jsx)
- [packages/ui/src/views/canvas/index.css](packages/ui/src/views/canvas/index.css)
- [packages/ui/src/views/canvas/index.jsx](packages/ui/src/views/canvas/index.jsx)
- [packages/ui/src/views/chatbot/index.jsx](packages/ui/src/views/chatbot/index.jsx)
- [packages/ui/src/views/chatflows/ShareChatbot.jsx](packages/ui/src/views/chatflows/ShareChatbot.jsx)
- [packages/ui/src/views/chatmessage/ChatMessage.css](packages/ui/src/views/chatmessage/ChatMessage.css)
- [packages/ui/src/views/chatmessage/ChatMessage.jsx](packages/ui/src/views/chatmessage/ChatMessage.jsx)
- [packages/ui/src/views/chatmessage/ChatPopUp.jsx](packages/ui/src/views/chatmessage/ChatPopUp.jsx)
- [packages/ui/src/views/marketplaces/MarketplaceCanvas.jsx](packages/ui/src/views/marketplaces/MarketplaceCanvas.jsx)
- [packages/ui/src/views/vectorstore/UpsertHistoryDialog.jsx](packages/ui/src/views/vectorstore/UpsertHistoryDialog.jsx)
- [packages/ui/src/views/vectorstore/VectorStoreDialog.jsx](packages/ui/src/views/vectorstore/VectorStoreDialog.jsx)
- [packages/ui/src/views/vectorstore/VectorStorePopUp.jsx](packages/ui/src/views/vectorstore/VectorStorePopUp.jsx)

</details>



## Purpose and Scope

This page documents the chat interface system in Flowise's React-based UI, which handles message display, markdown rendering, Server-Sent Events (SSE) streaming, audio input, conversation management (`ViewMessagesDialog`), and chatbot customization (`ShareChatbot`). The chat interface serves as the primary end-user interaction surface for chatflows and agentflows. It is implemented primarily in the `ChatMessage` component and supported by specialized audio recording utilities, speech-to-text integration, and management dialogs.

---

## Message Display System

### Message Container Types

The chat interface distinguishes between message types through specific CSS classes that dictate visual treatment and animations.

| CSS Class | Purpose | Visual Treatment |
|-----------|---------|------------------|
| `.usermessage` | User-submitted messages | Static display with standard padding [packages/ui/src/views/chatmessage/ChatMessage.css:14-16]() |
| `.usermessagewaiting-light` / `-dark` | User message awaiting response | Animated gradient background to indicate processing [packages/ui/src/views/chatmessage/ChatMessage.css:18-37]() |
| `.apimessage` | Bot/AI responses | Fade-in animation [packages/ui/src/views/chatmessage/ChatMessage.css:48-51]() |

The waiting state provides visual feedback using a CSS keyframe animation:

```css
@keyframes loading-gradient {
    0% { background-position: -100% 0; }
    100% { background-position: 100% 0; }
}
```
[packages/ui/src/views/chatmessage/ChatMessage.css:39-46]()

Sources: [packages/ui/src/views/chatmessage/ChatMessage.css:1-205]()

### Message State Flow

The `ChatMessage` component manages the transition between user input, waiting for a response, and rendering the final output. It utilizes specialized cards for different types of content, such as `AgentReasoningCard` for internal thought processes, `AgentExecutedDataCard` for tool outputs [packages/ui/src/views/chatmessage/ChatMessage.jsx:57-58](), and `ThinkingCard` [packages/ui/src/views/chatmessage/ChatMessage.jsx:59]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        BotResp["AI Response"]
    end

    subgraph "Code Entity Space"
        ChatMessage["ChatMessage.jsx"]
        PredictionAPI["predictionApi.predict"]
        SSE["fetchEventSource"]
        Markdown["MemoizedReactMarkdown"]
        Thinking["ThinkingCard.jsx"]
    end

    UserMsg --> ChatMessage
    ChatMessage --> PredictionAPI
    PredictionAPI --> SSE
    SSE --> Thinking
    Thinking --> Markdown
    Markdown --> BotResp

    style ChatMessage stroke-dasharray: 5 5
```

Sources: [packages/ui/src/views/chatmessage/ChatMessage.jsx:1-188](), [packages/ui/src/views/chatmessage/ChatMessage.css:14-60]()

---

## Markdown & Content Rendering

### Markdown Styling

The `.markdownanswer` class provides comprehensive styling for LLM-generated markdown content, ensuring that code blocks and links are readable.

| Element | Style Properties |
|---------|-----------------|
| Links (`a`) | `color: #16bed7`, `font-weight: 500`, `word-wrap: break-word` [packages/ui/src/views/chatmessage/ChatMessage.css:76-82]() |
| Code (`code`) | `color: #0ab126`, `font-weight: 500`, `white-space: pre-wrap` [packages/ui/src/views/chatmessage/ChatMessage.css:84-88]() |
| Lists (`ol`, `ul`) | `margin: 1rem` [packages/ui/src/views/chatmessage/ChatMessage.css:90-93]() |
| Headings (`h1-h3`) | `font-size: inherit` [packages/ui/src/views/chatmessage/ChatMessage.css:102-106]() |

The `MemoizedReactMarkdown` component is used to render this content efficiently [packages/ui/src/views/chatmessage/ChatMessage.jsx:52]().

Sources: [packages/ui/src/views/chatmessage/ChatMessage.css:68-106](), [packages/ui/src/views/chatmessage/ChatMessage.jsx:52]()

---

## Streaming Architecture

### Server-Sent Events (SSE)

Flowise uses the `@microsoft/fetch-event-source` library to handle real-time streaming of LLM responses [packages/ui/src/views/chatmessage/ChatMessage.jsx:7](). The UI establishes a connection to the prediction endpoint and listens for incremental token updates.

```mermaid
sequenceDiagram
    participant UI as "ChatMessage.jsx"
    participant FetchSSE as "fetchEventSource"
    participant Server as "predictionApi"
    
    UI->>FetchSSE: "fetchEventSource(url, options)"
    FetchSSE->>Server: "POST /api/v1/prediction/:id"
    
    loop "Stream Processing"
        Server-->>FetchSSE: "data: { token: '...' }"
        FetchSSE-->>UI: "onmessage(event)"
        UI->>UI: "Update state with new token"
    end
    
    Server-->>FetchSSE: "data: [DONE]"
    FetchSSE-->>UI: "onclose()"
```

Sources: [packages/ui/src/views/chatmessage/ChatMessage.jsx:7-15]()

---

## Audio Recording & STT

### MediaRecorder API & Safari Workaround

The audio recording system uses the browser's `MediaRecorder` API. A specialized utility handles the lifecycle of the recording process.

**Key Functions:**
- **`startAudioRecording`**: Requests microphone access and starts the recorder [packages/ui/src/views/chatmessage/ChatMessage.jsx:64]().
- **`stopAudioRecording`**: Stops the recorder and returns the `Blob` for processing [packages/ui/src/views/chatmessage/ChatMessage.jsx:64]().
- **`cancelAudioRecording`**: Aborts the current session [packages/ui/src/views/chatmessage/ChatMessage.jsx:64]().

**Safari Compatibility:** The recording MIME types are mapped securely to match server validation requirements (`audio/webm`, `audio/mp4`, `audio/ogg`) [packages/ui/src/views/chatmessage/ChatMessage.jsx:101-119]().

### Speech-to-Text (STT) Integration

Once audio is recorded, it is sent to the server where speech-to-text processing converts audio payloads into text inputs for chatflows.

Sources: [packages/ui/src/views/chatmessage/ChatMessage.jsx:64](), [packages/ui/src/views/chatmessage/ChatMessage.jsx:101-119]()

---

## UI Components, Popups & Dialogs

### ChatPopUp & ViewMessagesDialog

Flowise provides multiple interaction modes and management panels:
- **ChatPopUp**: A floating chat widget wrapper used across canvas interfaces and embedded setups [packages/ui/src/views/canvas/index.jsx:27]().
- **ViewMessagesDialog**: A comprehensive dialog allowing administrators and users to view historical chat logs, inspect statistics, manage feedback, and execute deletions (including hard deletes from 3rd-party memory nodes) [packages/ui/src/views/chatmessage/ChatMessage.jsx:55](), [packages/ui/src/views/chatmessage/ChatMessage.jsx:74](), [packages/ui/src/ui-component/dialog/ViewMessagesDialog.jsx:1-194]().

Dimensions are managed via CSS layout wrappers:
- `.cloud-wrapper`: Standard popup container (width: 400px) [packages/ui/src/views/chatmessage/ChatMessage.css:118-121]().
- `.cloud-dialog-wrapper`: Full-height dialog container [packages/ui/src/views/chatmessage/ChatMessage.css:123-126]().

### Starter Prompts & File Attachments

Starter prompts offer suggested questions using `StarterPromptsCard` [packages/ui/src/views/chatmessage/ChatMessage.jsx:56]() inside a horizontal flex container with touch-friendly momentum scrolling [packages/ui/src/ui-component/cards/StarterPromptsCard.css:1-11]().

Multimodal file attachments use drag-and-drop zones [packages/ui/src/views/chatmessage/ChatMessage.css:139-148]() with interactive previews managed via `CardWithDeleteOverlay` [packages/ui/src/views/chatmessage/ChatMessage.jsx:121-179]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User Upload / Prompt"]
        DialogView["Chat History Logs"]
    end

    subgraph "Code Entity Space"
        PopUp["ChatPopUp.jsx"]
        MsgComp["ChatMessage.jsx"]
        ViewMsg["ViewMessagesDialog.jsx"]
        ShareCfg["ShareChatbot.jsx"]
    end

    UserAction --> PopUp
    PopUp --> MsgComp
    DialogView --> ViewMsg
    ShareCfg --> MsgComp

    style MsgComp stroke-dasharray: 5 5
```

Sources: [packages/ui/src/views/chatmessage/ChatMessage.jsx:55-179](), [packages/ui/src/views/chatmessage/ChatMessage.css:118-200](), [packages/ui/src/ui-component/cards/StarterPromptsCard.css:1-11](), [packages/ui/src/ui-component/dialog/ViewMessagesDialog.jsx:1-194](), [packages/ui/src/views/chatflows/ShareChatbot.jsx:1-147]()

---

# Page: Canvas & Node Rendering

# Canvas & Node Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/ComposioApi.credential.ts](packages/components/credentials/ComposioApi.credential.ts)
- [packages/components/nodes/tools/Composio/Composio.ts](packages/components/nodes/tools/Composio/Composio.ts)
- [packages/components/nodes/tools/Composio/composio.svg](packages/components/nodes/tools/Composio/composio.svg)
- [packages/server/src/controllers/executions/index.ts](packages/server/src/controllers/executions/index.ts)
- [packages/server/src/controllers/webhook-listener/index.ts](packages/server/src/controllers/webhook-listener/index.ts)
- [packages/server/src/services/executions/index.ts](packages/server/src/services/executions/index.ts)
- [packages/server/src/services/mcp-endpoint/index.test.ts](packages/server/src/services/mcp-endpoint/index.test.ts)
- [packages/server/src/services/mcp-endpoint/index.ts](packages/server/src/services/mcp-endpoint/index.ts)
- [packages/server/src/services/schedule/index.ts](packages/server/src/services/schedule/index.ts)
- [packages/server/src/services/webhook/index.ts](packages/server/src/services/webhook/index.ts)
- [packages/ui/src/hooks/useSearchShortcut.jsx](packages/ui/src/hooks/useSearchShortcut.jsx)
- [packages/ui/src/layout/MainLayout/ViewHeader.jsx](packages/ui/src/layout/MainLayout/ViewHeader.jsx)
- [packages/ui/src/store/actions.js](packages/ui/src/store/actions.js)
- [packages/ui/src/store/reducers/canvasReducer.js](packages/ui/src/store/reducers/canvasReducer.js)
- [packages/ui/src/ui-component/button/FlowListMenu.jsx](packages/ui/src/ui-component/button/FlowListMenu.jsx)
- [packages/ui/src/ui-component/cards/ItemCard.jsx](packages/ui/src/ui-component/cards/ItemCard.jsx)
- [packages/ui/src/ui-component/dialog/AgentflowGeneratorDialog.jsx](packages/ui/src/ui-component/dialog/AgentflowGeneratorDialog.jsx)
- [packages/ui/src/ui-component/dialog/AllowedDomainsDialog.jsx](packages/ui/src/ui-component/dialog/AllowedDomainsDialog.jsx)
- [packages/ui/src/ui-component/dialog/ChatFeedbackDialog.jsx](packages/ui/src/ui-component/dialog/ChatFeedbackDialog.jsx)
- [packages/ui/src/ui-component/dialog/NodeInfoDialog.jsx](packages/ui/src/ui-component/dialog/NodeInfoDialog.jsx)
- [packages/ui/src/ui-component/dialog/SpeechToTextDialog.jsx](packages/ui/src/ui-component/dialog/SpeechToTextDialog.jsx)
- [packages/ui/src/ui-component/dialog/StarterPromptsDialog.jsx](packages/ui/src/ui-component/dialog/StarterPromptsDialog.jsx)
- [packages/ui/src/ui-component/dropdown/AsyncDropdown.jsx](packages/ui/src/ui-component/dropdown/AsyncDropdown.jsx)
- [packages/ui/src/ui-component/dropdown/Dropdown.jsx](packages/ui/src/ui-component/dropdown/Dropdown.jsx)
- [packages/ui/src/ui-component/dropdown/MultiDropdown.jsx](packages/ui/src/ui-component/dropdown/MultiDropdown.jsx)
- [packages/ui/src/ui-component/extended/ScheduleStatusBadge.jsx](packages/ui/src/ui-component/extended/ScheduleStatusBadge.jsx)
- [packages/ui/src/ui-component/input/Input.jsx](packages/ui/src/ui-component/input/Input.jsx)
- [packages/ui/src/ui-component/table/FlowListTable.jsx](packages/ui/src/ui-component/table/FlowListTable.jsx)
- [packages/ui/src/ui-component/table/ToolsListTable.jsx](packages/ui/src/ui-component/table/ToolsListTable.jsx)
- [packages/ui/src/ui-component/tooltip/MoreItemsTooltip.jsx](packages/ui/src/ui-component/tooltip/MoreItemsTooltip.jsx)
- [packages/ui/src/views/agentexecutions/index.jsx](packages/ui/src/views/agentexecutions/index.jsx)
- [packages/ui/src/views/agentflows/index.jsx](packages/ui/src/views/agentflows/index.jsx)
- [packages/ui/src/views/assistants/custom/CustomAssistantConfigurePreview.jsx](packages/ui/src/views/assistants/custom/CustomAssistantConfigurePreview.jsx)
- [packages/ui/src/views/assistants/custom/CustomAssistantLayout.jsx](packages/ui/src/views/assistants/custom/CustomAssistantLayout.jsx)
- [packages/ui/src/views/assistants/index.jsx](packages/ui/src/views/assistants/index.jsx)
- [packages/ui/src/views/canvas/CanvasHeader.jsx](packages/ui/src/views/canvas/CanvasHeader.jsx)
- [packages/ui/src/views/chatflows/APICodeDialog.jsx](packages/ui/src/views/chatflows/APICodeDialog.jsx)
- [packages/ui/src/views/chatflows/index.jsx](packages/ui/src/views/chatflows/index.jsx)
- [packages/ui/src/views/credentials/CredentialListDialog.jsx](packages/ui/src/views/credentials/CredentialListDialog.jsx)
- [packages/ui/src/views/docstore/ComponentsListDialog.jsx](packages/ui/src/views/docstore/ComponentsListDialog.jsx)
- [packages/ui/src/views/docstore/DocStoreInputHandler.jsx](packages/ui/src/views/docstore/DocStoreInputHandler.jsx)
- [packages/ui/src/views/docstore/DocumentLoaderListDialog.jsx](packages/ui/src/views/docstore/DocumentLoaderListDialog.jsx)
- [packages/ui/src/views/docstore/LoaderConfigPreviewChunks.jsx](packages/ui/src/views/docstore/LoaderConfigPreviewChunks.jsx)
- [packages/ui/src/views/docstore/ShowStoredChunks.jsx](packages/ui/src/views/docstore/ShowStoredChunks.jsx)
- [packages/ui/src/views/docstore/VectorStoreConfigure.jsx](packages/ui/src/views/docstore/VectorStoreConfigure.jsx)
- [packages/ui/src/views/docstore/VectorStoreQuery.jsx](packages/ui/src/views/docstore/VectorStoreQuery.jsx)
- [packages/ui/src/views/marketplaces/index.jsx](packages/ui/src/views/marketplaces/index.jsx)
- [packages/ui/src/views/tools/index.jsx](packages/ui/src/views/tools/index.jsx)

</details>



This document describes the visual workflow builder system in Flowise, focusing on how nodes are rendered on the canvas and how users interact with node parameters, headers, dropdowns, and flow list views. The canvas is the primary interface where users build AI workflows by connecting different component nodes together.

## Overview

Flowise provides two distinct node rendering systems:
- **CanvasNode**: Used for traditional chatflow graphs with detailed parameter configuration [packages/ui/src/views/canvas/CanvasNode.jsx:26-292]().
- **AgentFlowNode**: Used for agentflow v2 graphs with a simplified, state-focused interface [packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx:61-129]().

Both node types integrate with React Flow for drag-and-drop functionality and edge connections, but differ significantly in their visual presentation and configuration approach.

## Node Rendering Architecture

The rendering system bridges the "Natural Language Space" (UI labels and descriptions) to the "Code Entity Space" (React components and data interfaces).

### Component Association Diagram

Title: Node Rendering Component Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        Canvas["Visual Canvas"]
        Node["Workflow Node"]
        Inputs["Node Parameters"]
        AddBtn["Add Nodes Button"]
    end
    
    subgraph "Code Entity Space"
        ReactFlowInstance["ReactFlow (packages/ui/src/views/canvas/index.jsx)"]
        CanvasNode["CanvasNode (packages/ui/src/views/canvas/CanvasNode.jsx)"]
        AgentFlowNode["AgentFlowNode (packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx)"]
        NodeInputHandler["NodeInputHandler (packages/ui/src/views/canvas/NodeInputHandler.jsx)"]
        AddNodesDrawer["AddNodesDrawer (packages/ui/src/views/canvas/AddNodes.jsx)"]
    end
    
    Canvas -.-> ReactFlowInstance
    Node -.-> CanvasNode
    Node -.-> AgentFlowNode
    Inputs -.-> NodeInputHandler
    AddBtn -.-> AddNodesDrawer
    
    CanvasNode --> NodeInputHandler
    AgentFlowNode --> NodeInputHandler
```
Sources: [packages/ui/src/views/canvas/CanvasNode.jsx:26-50](), [packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx:61-80](), [packages/ui/src/views/canvas/NodeInputHandler.jsx:130-141](), [packages/ui/src/views/canvas/AddNodes.jsx:73-80]()

### Implementation Flow

```mermaid
graph TB
    ReactFlow["React Flow Instance"]
    
    subgraph "Node Components"
        CanvasNode["CanvasNode<br/>(Chatflows)"]
        AgentFlowNode["AgentFlowNode<br/>(Agentflows V2)"]
    end
    
    subgraph "Node Structure"
        NodeData["node.data<br/>INodeData"]
        InputParams["inputParams[]<br/>Parameter definitions"]
        InputValues["inputs{}<br/>Current values"]
        OutputAnchors["outputAnchors[]"]
    end
    
    subgraph "Input Rendering"
        NodeInputHandler["NodeInputHandler"]
        ConfigInput["ConfigInput<br/>(Nested components)"]
        ArrayRenderer["ArrayRenderer<br/>(Multi-value params)"]
        CredentialHandler["CredentialInputHandler"]
    end
    
    ReactFlow --> CanvasNode
    ReactFlow --> AgentFlowNode
    
    CanvasNode --> NodeData
    AgentFlowNode --> NodeData
    
    NodeData --> InputParams
    NodeData --> InputValues
    
    CanvasNode --> NodeInputHandler
    AgentFlowNode --> NodeInputHandler
    NodeInputHandler --> ConfigInput
    NodeInputHandler --> ArrayRenderer
    NodeInputHandler --> CredentialHandler
```
Sources: [packages/ui/src/views/canvas/CanvasNode.jsx:1-297](), [packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx:1-130](), [packages/ui/src/views/canvas/NodeInputHandler.jsx:46-77]()

## AgentFlowNode Component

The `AgentFlowNode` component is used in Agentflow V2. It renders a more compact, status-aware card [packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx:61]().

### Status and Styling
- **Status Indicators**: The node changes color based on execution status (ERROR, INPROGRESS, STOPPED, FINISHED) using `getStatusBackgroundColor` [packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx:115-129]().
- **Dynamic Icons**: Icons are resolved from `AGENTFLOW_ICONS` based on the node name [packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx:131-136]().
- **Built-in Tool Icons**: Specific icons are rendered for tools like `code_interpreter` or `web_search_preview` [packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx:138-173]().

### Anchor Positioning
The component calculates output anchor positions dynamically based on the number of anchors to ensure even spacing [packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx:89-100]().

Sources: [packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx:61-173]()

## NodeInputHandler

The `NodeInputHandler` is the central router for rendering different parameter types [packages/ui/src/views/canvas/NodeInputHandler.jsx:130-141]().

### Input Type Routing
It maps `inputParam.type` to specific UI components:
- `string`, `password`, `number`: `Input` component [packages/ui/src/views/canvas/NodeInputHandler.jsx:48]().
- `code`: `CodeEditor` [packages/ui/src/views/canvas/NodeInputHandler.jsx:56]().
- `json`: `JsonEditorInput` [packages/ui/src/views/canvas/NodeInputHandler.jsx:54]().
- `boolean`: `SwitchInput` [packages/ui/src/views/canvas/NodeInputHandler.jsx:52]().
- `options`: `Dropdown` [packages/ui/src/views/canvas/NodeInputHandler.jsx:45]().
- `asyncOptions`: `AsyncDropdown` [packages/ui/src/views/canvas/NodeInputHandler.jsx:47]().
- `array`: `ArrayRenderer` [packages/ui/src/views/canvas/NodeInputHandler.jsx:59]().
- `credential`: `CredentialInputHandler` [packages/ui/src/views/canvas/NodeInputHandler.jsx:77]().

### Specialized Handlers
- **CredentialInputHandler**: Manages credential selection and inline creation [packages/ui/src/views/canvas/NodeInputHandler.jsx:77]().
- **DocStoreInputHandler**: Handles document store specific inputs [packages/ui/src/views/docstore/DocStoreInputHandler.jsx:31-150]().
- **Time/Date Pickers**: Specialized pickers for schedule-based nodes [packages/ui/src/views/canvas/NodeInputHandler.jsx:64-67]().

Sources: [packages/ui/src/views/canvas/NodeInputHandler.jsx:45-77](), [packages/ui/src/views/docstore/DocStoreInputHandler.jsx:31-150]()

## ConfigInput & ArrayRenderer

### ConfigInput
`ConfigInput` is used for configuring nested component parameters. It is frequently used in Agentflow V2 for configuring complex sub-objects within a node [packages/ui/src/views/canvas/NodeInputHandler.jsx:61]().

### ArrayRenderer
The `ArrayRenderer` manages lists of inputs. It supports recursive rendering of `NodeInputHandler` for each item in the array, allowing for complex nested structures like form input definitions [packages/ui/src/views/canvas/NodeInputHandler.jsx:59]().

Sources: [packages/ui/src/views/canvas/NodeInputHandler.jsx:59-61](), [packages/components/nodes/agentflow/Start/Start.ts:109-170]()

## AsyncDropdown Component

The `AsyncDropdown` component handles parameter values that require dynamic loading from backend APIs or node context (such as load methods, credential lists, or dynamic node properties) [packages/ui/src/views/dropdown/AsyncDropdown.jsx:63-76]().

### Data Fetching and Context Resolution
- **Credential Lists**: If `credentialNames` are provided, it fetches matching credentials via `credentialsApi.getCredentialsByName()` [packages/ui/src/views/dropdown/AsyncDropdown.jsx:100-123]().
- **Node Load Methods**: Otherwise, it posts the current node data, previous connected nodes, and current node configuration to `${baseURL}/api/v1/node-load-method/${nodeData.name}` using `reactFlowInstance` graph traversal via `getAvailableNodesForVariable()` [packages/ui/src/views/dropdown/AsyncDropdown.jsx:31-61]().

Sources: [packages/ui/src/views/dropdown/AsyncDropdown.jsx:31-176]()

## CanvasHeader Component

The `CanvasHeader` component provides the top navigation bar within the canvas view, managing flow naming, saving, export options, settings dialogs, and API code generation triggers [packages/ui/src/views/canvas/CanvasHeader.jsx:123-154]().

### Key Actions & Dialogs
- **Flow Renaming**: Manages inline state for editing the flow name (`isEditingFlowName`) [packages/ui/src/views/canvas/CanvasHeader.jsx:130-131]().
- **API Code Dialog (`APICodeDialog`)**: Triggers integration code generation across Python, JavaScript, cURL, and embed widgets, accounting for webhooks, schedules, and custom node overrides [packages/ui/src/views/chatflows/APICodeDialog.jsx:87-119]().
- **Settings & Configuration**: Accesses chatflow/agentflow configurations, API keys, leads, and upsert history [packages/ui/src/views/canvas/CanvasHeader.jsx:132-143]().

Sources: [packages/ui/src/views/canvas/CanvasHeader.jsx:123-154](), [packages/ui/src/views/chatflows/APICodeDialog.jsx:87-119]()

## AddNodes Drawer

The `AddNodes` component provides the side drawer for dragging new nodes onto the canvas [packages/ui/src/views/canvas/AddNodes.jsx:73]().

### Fuzzy Search Logic
It implements a custom `fuzzyScore` function to rank nodes based on the search term, checking matches in the node name, label, and description [packages/ui/src/views/canvas/AddNodes.jsx:120-193](). The search logic provides bonuses for matches at word boundaries or the start of strings [packages/ui/src/views/canvas/AddNodes.jsx:136-173]().

### Category Filtering and Blacklisting
Nodes are grouped by category. It applies context-aware blacklisting:
- `blacklistCategoriesForAgentCanvas`: Hides "Agents", "Memory", etc., from the general palette in agent flows [packages/ui/src/views/canvas/AddNodes.jsx:58]().
- `exceptionsForAgentCanvas`: Specifically allows certain nodes (like `agentMemory` or `stickyNote`) even if their category is blacklisted [packages/ui/src/views/canvas/AddNodes.jsx:63-66]().

Sources: [packages/ui/src/views/canvas/AddNodes.jsx:58-73](), [packages/ui/src/views/canvas/AddNodes.jsx:120-193]()

## Flow List Views & Management

Flow list views (`Chatflows`, `Agentflows`, and `Marketplace`) display collections of saved configurations in either card or tabular layout modes [packages/ui/src/views/chatflows/index.jsx:35-46](), [packages/ui/src/views/agentflows/index.jsx:36-52](), [packages/ui/src/views/marketplaces/index.jsx:76-96]().

### FlowListTable & ItemCard
- **`FlowListTable`**: Renders sorting headers (Name, Category, Nodes, Last Modified Date, Actions) with custom pagination and RBAC permission checks (`FlowListMenu`) [packages/ui/src/views/table/FlowListTable.jsx:54-147]().
- **`ItemCard`**: Renders visual card representations in grid view, extracting node icons and image badges dynamically from serialized `flowData` [packages/ui/src/views/cards/ItemCard.jsx:34-144](), [packages/ui/src/views/chatflows/index.jsx:109-125]().

Sources: [packages/ui/src/views/chatflows/index.jsx:35-131](), [packages/ui/src/views/agentflows/index.jsx:36-175](), [packages/ui/src/ui-component/table/FlowListTable.jsx:54-147](), [packages/ui/src/ui-component/cards/ItemCard.jsx:34-144]()

## Canvas Interaction & State

### Canvas Implementation
The main `Canvas` component utilizes `reactflow` to manage nodes and edges [packages/ui/src/views/canvas/index.jsx:2](). It defines `nodeTypes` including `customNode` (CanvasNode) and `stickyNote` [packages/ui/src/views/canvas/index.jsx:58]().

### Connection Logic
The `onConnect` function handles edge creation and updates the target node's data. If the target input is a list (e.g., `tools`), it appends the source instance reference; otherwise, it sets the value to a variable template `{{sourceNodeId.data.instance}}` [packages/ui/src/views/canvas/index.jsx:119-164]().

### API Code Generation
The code generation logic provides snippets for Python, JavaScript, and cURL [packages/ui/src/views/chatflows/APICodeDialog.jsx:116-119](). For Agentflows, it checks the `Start` node's `startInputType` (e.g., `webhookTrigger` or `formInput`) to adjust the generated request schema [packages/ui/src/views/chatflows/APICodeDialog.jsx:96-114]().

Title: Canvas State Update Flow
```mermaid
sequenceDiagram
    participant U as User
    participant H as CanvasHeader (CanvasHeader.jsx)
    participant C as Canvas (index.jsx)
    participant S as Server API
    
    U->>H: Clicks Save
    H->>C: handleSaveFlow()
    C->>C: generateExportFlowData()
    C->>S: POST /api/v1/chatflows
    S-->>C: 200 OK (Chatflow Object)
    C->>H: Update local chatflow state
```
Sources: [packages/ui/src/views/canvas/index.jsx:63-164](), [packages/ui/src/views/canvas/CanvasHeader.jsx:123-160](), [packages/ui/src/views/chatflows/APICodeDialog.jsx:87-135]()

## Component Definition Example
Nodes define their visual properties (icon, color, category) and inputs in their constructor. For example, `UnstructuredFile_DocumentLoaders` defines multiple input types including `file`, `string`, `options`, and `multiOptions` [packages/components/nodes/documentloaders/Unstructured/UnstructuredFile.ts:42-190]().

| Node Property | Purpose |
| --- | --- |
| `icon` | SVG filename for the node [packages/components/nodes/documentloaders/Unstructured/UnstructuredFile.ts:31]() |
| `category` | UI category for grouping [packages/components/nodes/documentloaders/Unstructured/UnstructuredFile.ts:32]() |
| `credential` | Credential requirements [packages/components/nodes/documentloaders/Unstructured/UnstructuredFile.ts:35-41]() |
| `inputs` | Array of `INodeParams` defining the configuration UI [packages/components/nodes/documentloaders/Unstructured/UnstructuredFile.ts:42]() |

Sources: [packages/components/nodes/documentloaders/Unstructured/UnstructuredFile.ts:13-190](), [packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:11-156](), [packages/components/nodes/documentloaders/Cheerio/Cheerio.ts:11-118]()

---

# Page: Theming System

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agentflow/examples/src/demos/ValidationActionsExample.tsx](packages/agentflow/examples/src/demos/ValidationActionsExample.tsx)
- [packages/agentflow/examples/src/demos/index.ts](packages/agentflow/examples/src/demos/index.ts)
- [packages/agentflow/src/atoms/ConditionBuilder.tsx](packages/agentflow/src/atoms/ConditionBuilder.tsx)
- [packages/agentflow/src/atoms/CredentialTypeSelector.tsx](packages/agentflow/src/atoms/CredentialTypeSelector.tsx)
- [packages/agentflow/src/atoms/Dropdown.tsx](packages/agentflow/src/atoms/Dropdown.tsx)
- [packages/agentflow/src/atoms/MessagesInput.tsx](packages/agentflow/src/atoms/MessagesInput.tsx)
- [packages/agentflow/src/atoms/ScenariosInput.tsx](packages/agentflow/src/atoms/ScenariosInput.tsx)
- [packages/agentflow/src/atoms/StateKeyValueInput.tsx](packages/agentflow/src/atoms/StateKeyValueInput.tsx)
- [packages/agentflow/src/atoms/StructuredOutputBuilder.tsx](packages/agentflow/src/atoms/StructuredOutputBuilder.tsx)
- [packages/agentflow/src/core/theme/createAgentflowTheme.ts](packages/agentflow/src/core/theme/createAgentflowTheme.ts)
- [packages/agentflow/src/core/theme/tokens.ts](packages/agentflow/src/core/theme/tokens.ts)
- [packages/agentflow/src/core/types/agentflow.ts](packages/agentflow/src/core/types/agentflow.ts)
- [packages/agentflow/src/features/canvas/components/ValidationFeedback.tsx](packages/agentflow/src/features/canvas/components/ValidationFeedback.tsx)
- [packages/agentflow/src/features/node-editor/ConfigInput.tsx](packages/agentflow/src/features/node-editor/ConfigInput.tsx)
- [packages/agentflow/src/features/node-palette/AddNodesDrawer.tsx](packages/agentflow/src/features/node-palette/AddNodesDrawer.tsx)
- [packages/ui/.env.example](packages/ui/.env.example)
- [packages/ui/src/store/constant.js](packages/ui/src/store/constant.js)
- [packages/ui/vite.config.js](packages/ui/vite.config.js)

</details>



## Purpose and Scope

This document details the theming system utilized across Flowise to ensure visual consistency, dark/light mode support, and token-driven design tokens. The system bridges legacy Material-UI customization patterns in the `ui` package with the modern design token architecture in the `agentflow` package (`packages/agentflow/src/core/theme/`).

For related architecture overviews, see [UI Architecture](2.4) and [Embeddable Agentflow Package](9.4).

---

## Theme Architecture Overview

Flowise uses a layered styling approach. Primitive color values are defined in a single source of truth and mapped to semantic tokens, which are subsequently consumed by Material-UI theme factories and React components.

**Theme Implementation Flow**
```mermaid
graph TB
    subgraph "Design Token Layer"
        Tokens["tokens.ts"]
        CreateTheme["createAgentflowTheme.ts"]
    end
    
    subgraph "Legacy Configuration"
        ThemePalette["constant.js"]
        Icons["AGENTFLOW_ICONS"]
    end
    
    subgraph "Styling Consumers"
        Validation["ValidationFeedback.tsx"]
        Drawer["AddNodesDrawer.tsx"]
        Inputs["MessagesInput.tsx"]
    end
    
    Tokens --> CreateTheme
    CreateTheme --> Validation
    Tokens --> Drawer
    Icons --> Inputs
```
Sources: [packages/agentflow/src/core/theme/tokens.ts:1-15](), [packages/agentflow/src/core/theme/createAgentflowTheme.ts:1-12](), [packages/ui/src/store/constant.js:40-116]()

---

## Design Tokens (Agentflow)

The `agentflow` package centralizes design decisions into primitive and semantic tokens in `packages/agentflow/src/core/theme/tokens.ts`.

### Token Structure
- **Base Colors (`baseColors`)**: Primitive hex codes (`gray50`, `darkGray100`, `primaryMain`, etc.) defining raw palette values.
- **Semantic Tokens (`tokens.colors`)**: Contextual bindings for `background`, `border`, `text`, and node types that dynamically adapt to light and dark modes.

| Category | Token Path | Description |
|----------|------------|-------------|
| Node Type | `tokens.colors.nodes.condition` | Brand color for condition nodes (`#FFB938`) |
| Node Type | `tokens.colors.nodes.llm` | Brand color for LLM nodes (`#64B5F6`) |
| Background | `tokens.colors.background.canvas` | Canvas background mapping for light/dark modes |
| Border | `tokens.colors.border.default` | Default container border tokens |

Sources: [packages/agentflow/src/core/theme/tokens.ts:18-132](), [packages/agentflow/src/core/theme/tokens.ts:135-157]()

---

## MUI Integration & Theme Factory

The Material-UI theme is instantiated via `createAgentflowTheme` in `packages/agentflow/src/core/theme/createAgentflowTheme.ts`, which takes an `isDarkMode` boolean flag and configures the `palette`, `typography`, and component style overrides.

### Component Style Overrides
The theme factory customizes core MUI components for canvas compatibility:
- `MuiPaper`: Removes default background images (`backgroundImage: 'none'`) and sets elevation to `0`.
- `MuiOutlinedInput`: Binds background color and border states to `tokens.colors.background.input` and `tokens.colors.border.input`.
- `MuiListItemButton`: Manages selected state background and text colors for dark and light modes.

```mermaid
classDiagram
    class createAgentflowTheme {
        +createAgentflowTheme(isDarkMode: boolean) Theme
    }
    class tokens {
        +colors: Object
        +typography: Object
    }
    class MuiOutlinedInput {
        +styleOverrides: Object
    }
    class MuiPaper {
        +styleOverrides: Object
    }

    createAgentflowTheme --> tokens : consumes
    createAgentflowTheme ..> MuiOutlinedInput : overrides
    createAgentflowTheme ..> MuiPaper : overrides
```
Sources: [packages/agentflow/src/core/theme/createAgentflowTheme.ts:1-120](), [packages/agentflow/src/core/theme/tokens.ts:113-186]()

---

## Code Entity Mapping

To bridge natural language concepts to the codebase, the following diagram maps core theming modules to their respective files and symbols.

**Theming Code Entity Map**
```mermaid
classDiagram
    class tokens_ts {
        +baseColors
        +tokens
    }
    class createAgentflowTheme_ts {
        +createAgentflowTheme()
    }
    class constant_js {
        +AGENTFLOW_ICONS
        +gridSpacing
    }
    class AddNodesDrawer_tsx {
        +AddNodesDrawerComponent()
    }
    class ValidationFeedback_tsx {
        +ValidationFeedbackComponent()
    }

    createAgentflowTheme_ts --> tokens_ts : imports tokens
    AddNodesDrawer_tsx --> tokens_ts : references zIndex
    ValidationFeedback_tsx --> tokens_ts : references border.validation
    constant_js --> AGENTFLOW_ICONS : defines icons
```
Sources: [packages/agentflow/src/core/theme/tokens.ts:1-113](), [packages/agentflow/src/core/theme/createAgentflowTheme.ts:1-14](), [packages/ui/src/store/constant.js:40-116](), [packages/agentflow/src/features/node-palette/AddNodesDrawer.tsx:24-30](), [packages/agentflow/src/features/canvas/components/ValidationFeedback.tsx:9-15]()

---

## Component Theming Patterns

UI components across the agentflow package leverage MUI `useTheme()` and direct token references for styling consistency:

- **`AddNodesDrawer`**: Uses `tokens.zIndex.canvasButton` and `tokens.zIndex.canvasPanel` to position the search drawer and node list over the ReactFlow canvas [packages/agentflow/src/features/node-palette/AddNodesDrawer.tsx:155-178]().
- **`ValidationFeedback`**: Applies `tokens.colors.border.validation` for error highlighting and reads primary palette colors for floating action buttons [packages/agentflow/src/features/canvas/components/ValidationFeedback.tsx:14-15](), [packages/agentflow/src/features/canvas/components/ValidationFeedback.tsx:155-160]().
- **`ConditionBuilder` & `MessagesInput`**: Leverage `theme.palette.divider` for borders and `theme.palette.error.main` for delete action hover states [packages/agentflow/src/atoms/ConditionBuilder.tsx:109-124](), [packages/agentflow/src/atoms/MessagesInput.tsx:134-151]().

Sources: [packages/agentflow/src/features/node-palette/AddNodesDrawer.tsx:144-198](), [packages/agentflow/src/features/canvas/components/ValidationFeedback.tsx:14-175](), [packages/agentflow/src/atoms/ConditionBuilder.tsx:102-165](), [packages/agentflow/src/atoms/MessagesInput.tsx:125-156]()

---

# Page: Embeddable Agentflow Package

# Embeddable Agentflow Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-agentflow.yml](.github/workflows/publish-agentflow.yml)
- [.github/workflows/publish-observe.yml](.github/workflows/publish-observe.yml)
- [.github/workflows/publish-package.yml](.github/workflows/publish-package.yml)
- [.gitignore](.gitignore)
- [packages/agentflow/.npmignore](packages/agentflow/.npmignore)
- [packages/agentflow/.prettierrc](packages/agentflow/.prettierrc)
- [packages/agentflow/ARCHITECTURE.md](packages/agentflow/ARCHITECTURE.md)
- [packages/agentflow/README.md](packages/agentflow/README.md)
- [packages/agentflow/TESTS.md](packages/agentflow/TESTS.md)
- [packages/agentflow/examples/README.md](packages/agentflow/examples/README.md)
- [packages/agentflow/examples/src/App.tsx](packages/agentflow/examples/src/App.tsx)
- [packages/agentflow/examples/src/FlowStatePanel.tsx](packages/agentflow/examples/src/FlowStatePanel.tsx)
- [packages/agentflow/examples/src/demos/AllNodeTypesExample.tsx](packages/agentflow/examples/src/demos/AllNodeTypesExample.tsx)
- [packages/agentflow/examples/src/demos/BasicExample.tsx](packages/agentflow/examples/src/demos/BasicExample.tsx)
- [packages/agentflow/examples/src/demos/CustomNodeExample.tsx](packages/agentflow/examples/src/demos/CustomNodeExample.tsx)
- [packages/agentflow/examples/src/demos/CustomUIExample.tsx](packages/agentflow/examples/src/demos/CustomUIExample.tsx)
- [packages/agentflow/examples/src/demos/DarkModeExample.tsx](packages/agentflow/examples/src/demos/DarkModeExample.tsx)
- [packages/agentflow/examples/src/demos/FilteredComponentsExample.tsx](packages/agentflow/examples/src/demos/FilteredComponentsExample.tsx)
- [packages/agentflow/examples/src/demos/MultiNodeFlow.tsx](packages/agentflow/examples/src/demos/MultiNodeFlow.tsx)
- [packages/agentflow/examples/src/demos/StatusIndicatorsExample.tsx](packages/agentflow/examples/src/demos/StatusIndicatorsExample.tsx)
- [packages/agentflow/jest.config.js](packages/agentflow/jest.config.js)
- [packages/agentflow/src/Agentflow.test.tsx](packages/agentflow/src/Agentflow.test.tsx)
- [packages/agentflow/src/Agentflow.tsx](packages/agentflow/src/Agentflow.tsx)
- [packages/agentflow/src/AgentflowProvider.tsx](packages/agentflow/src/AgentflowProvider.tsx)
- [packages/agentflow/src/__mocks__/reactflow.tsx](packages/agentflow/src/__mocks__/reactflow.tsx)
- [packages/agentflow/src/atoms/ArrayInput.test.tsx](packages/agentflow/src/atoms/ArrayInput.test.tsx)
- [packages/agentflow/src/atoms/ArrayInput.tsx](packages/agentflow/src/atoms/ArrayInput.tsx)
- [packages/agentflow/src/atoms/NodeInputHandler.test.tsx](packages/agentflow/src/atoms/NodeInputHandler.test.tsx)
- [packages/agentflow/src/atoms/NodeInputHandler.tsx](packages/agentflow/src/atoms/NodeInputHandler.tsx)
- [packages/agentflow/src/atoms/index.ts](packages/agentflow/src/atoms/index.ts)
- [packages/agentflow/src/core/types/context.ts](packages/agentflow/src/core/types/context.ts)
- [packages/agentflow/src/core/types/flow.ts](packages/agentflow/src/core/types/flow.ts)
- [packages/agentflow/src/core/types/index.ts](packages/agentflow/src/core/types/index.ts)
- [packages/agentflow/src/core/types/node.ts](packages/agentflow/src/core/types/node.ts)
- [packages/agentflow/src/core/utils/fieldVisibility.test.ts](packages/agentflow/src/core/utils/fieldVisibility.test.ts)
- [packages/agentflow/src/core/utils/fieldVisibility.ts](packages/agentflow/src/core/utils/fieldVisibility.ts)
- [packages/agentflow/src/core/utils/flowExport.test.ts](packages/agentflow/src/core/utils/flowExport.test.ts)
- [packages/agentflow/src/core/utils/flowExport.ts](packages/agentflow/src/core/utils/flowExport.ts)
- [packages/agentflow/src/core/utils/index.ts](packages/agentflow/src/core/utils/index.ts)
- [packages/agentflow/src/core/utils/nodeFactory.test.ts](packages/agentflow/src/core/utils/nodeFactory.test.ts)
- [packages/agentflow/src/core/utils/nodeFactory.ts](packages/agentflow/src/core/utils/nodeFactory.ts)
- [packages/agentflow/src/core/validation/flowValidation.test.ts](packages/agentflow/src/core/validation/flowValidation.test.ts)
- [packages/agentflow/src/core/validation/flowValidation.ts](packages/agentflow/src/core/validation/flowValidation.ts)
- [packages/agentflow/src/features/canvas/components/NodeModelConfigs.tsx](packages/agentflow/src/features/canvas/components/NodeModelConfigs.tsx)
- [packages/agentflow/src/features/canvas/components/NodeOutputHandles.tsx](packages/agentflow/src/features/canvas/components/NodeOutputHandles.tsx)
- [packages/agentflow/src/features/canvas/containers/AgentFlowNode.tsx](packages/agentflow/src/features/canvas/containers/AgentFlowNode.tsx)
- [packages/agentflow/src/features/canvas/containers/IterationNode.tsx](packages/agentflow/src/features/canvas/containers/IterationNode.tsx)
- [packages/agentflow/src/features/canvas/containers/NodeInfoDialog.tsx](packages/agentflow/src/features/canvas/containers/NodeInfoDialog.tsx)
- [packages/agentflow/src/features/canvas/hooks/useFlowHandlers.test.tsx](packages/agentflow/src/features/canvas/hooks/useFlowHandlers.test.tsx)
- [packages/agentflow/src/features/canvas/hooks/useFlowHandlers.ts](packages/agentflow/src/features/canvas/hooks/useFlowHandlers.ts)
- [packages/agentflow/src/features/canvas/hooks/useOpenNodeEditor.test.tsx](packages/agentflow/src/features/canvas/hooks/useOpenNodeEditor.test.tsx)
- [packages/agentflow/src/features/canvas/hooks/useOpenNodeEditor.ts](packages/agentflow/src/features/canvas/hooks/useOpenNodeEditor.ts)
- [packages/agentflow/src/features/node-editor/AsyncInput.test.tsx](packages/agentflow/src/features/node-editor/AsyncInput.test.tsx)
- [packages/agentflow/src/features/node-editor/AsyncInput.tsx](packages/agentflow/src/features/node-editor/AsyncInput.tsx)
- [packages/agentflow/src/features/node-editor/EditNodeDialog.test.tsx](packages/agentflow/src/features/node-editor/EditNodeDialog.test.tsx)
- [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx](packages/agentflow/src/features/node-editor/EditNodeDialog.tsx)
- [packages/agentflow/src/features/node-editor/useAvailableVariables.test.tsx](packages/agentflow/src/features/node-editor/useAvailableVariables.test.tsx)
- [packages/agentflow/src/features/node-editor/useAvailableVariables.ts](packages/agentflow/src/features/node-editor/useAvailableVariables.ts)
- [packages/agentflow/src/index.ts](packages/agentflow/src/index.ts)
- [packages/agentflow/src/infrastructure/api/chatflows.test.ts](packages/agentflow/src/infrastructure/api/chatflows.test.ts)
- [packages/agentflow/src/infrastructure/api/chatflows.ts](packages/agentflow/src/infrastructure/api/chatflows.ts)
- [packages/agentflow/src/infrastructure/api/client.test.ts](packages/agentflow/src/infrastructure/api/client.test.ts)
- [packages/agentflow/src/infrastructure/api/client.ts](packages/agentflow/src/infrastructure/api/client.ts)
- [packages/agentflow/src/infrastructure/api/deduplicatedClient.test.ts](packages/agentflow/src/infrastructure/api/deduplicatedClient.test.ts)
- [packages/agentflow/src/infrastructure/api/deduplicatedClient.ts](packages/agentflow/src/infrastructure/api/deduplicatedClient.ts)
- [packages/agentflow/src/infrastructure/api/embeddings.ts](packages/agentflow/src/infrastructure/api/embeddings.ts)
- [packages/agentflow/src/infrastructure/api/hooks/useAsyncOptions.test.tsx](packages/agentflow/src/infrastructure/api/hooks/useAsyncOptions.test.tsx)
- [packages/agentflow/src/infrastructure/api/hooks/useAsyncOptions.ts](packages/agentflow/src/infrastructure/api/hooks/useAsyncOptions.ts)
- [packages/agentflow/src/infrastructure/api/index.ts](packages/agentflow/src/infrastructure/api/index.ts)
- [packages/agentflow/src/infrastructure/api/loadMethodRegistry.test.ts](packages/agentflow/src/infrastructure/api/loadMethodRegistry.test.ts)
- [packages/agentflow/src/infrastructure/api/loadMethodRegistry.ts](packages/agentflow/src/infrastructure/api/loadMethodRegistry.ts)
- [packages/agentflow/src/infrastructure/api/nodes.test.ts](packages/agentflow/src/infrastructure/api/nodes.test.ts)
- [packages/agentflow/src/infrastructure/api/nodes.ts](packages/agentflow/src/infrastructure/api/nodes.ts)
- [packages/agentflow/src/infrastructure/store/AgentflowContext.test.tsx](packages/agentflow/src/infrastructure/store/AgentflowContext.test.tsx)
- [packages/agentflow/src/infrastructure/store/AgentflowContext.tsx](packages/agentflow/src/infrastructure/store/AgentflowContext.tsx)
- [packages/agentflow/src/infrastructure/store/ApiContext.test.tsx](packages/agentflow/src/infrastructure/store/ApiContext.test.tsx)
- [packages/agentflow/src/infrastructure/store/ApiContext.tsx](packages/agentflow/src/infrastructure/store/ApiContext.tsx)
- [packages/agentflow/src/infrastructure/store/agentflowReducer.test.ts](packages/agentflow/src/infrastructure/store/agentflowReducer.test.ts)
- [packages/agentflow/src/infrastructure/store/agentflowReducer.ts](packages/agentflow/src/infrastructure/store/agentflowReducer.ts)
- [packages/agentflow/tsconfig.json](packages/agentflow/tsconfig.json)
- [packages/agentflow/vite.config.ts](packages/agentflow/vite.config.ts)
- [packages/components/evaluation/EvaluationRunTracer.ts](packages/components/evaluation/EvaluationRunTracer.ts)
- [packages/components/nodes/chatmodels/AWSBedrock/AWSBedrockCatalog.test.ts](packages/components/nodes/chatmodels/AWSBedrock/AWSBedrockCatalog.test.ts)
- [packages/components/nodes/chatmodels/AWSBedrock/AWSChatBedrock.test.ts](packages/components/nodes/chatmodels/AWSBedrock/AWSChatBedrock.test.ts)
- [packages/components/nodes/chatmodels/AWSBedrock/AWSChatBedrockImported.test.ts](packages/components/nodes/chatmodels/AWSBedrock/AWSChatBedrockImported.test.ts)
- [packages/components/nodes/chatmodels/AWSBedrock/FlowiseAWSChatBedrock.ts](packages/components/nodes/chatmodels/AWSBedrock/FlowiseAWSChatBedrock.ts)
- [packages/components/nodes/chatmodels/AWSBedrock/FlowiseAWSChatBedrockImported.ts](packages/components/nodes/chatmodels/AWSBedrock/FlowiseAWSChatBedrockImported.ts)
- [packages/observe/tsconfig.json](packages/observe/tsconfig.json)
- [packages/observe/vite.config.ts](packages/observe/vite.config.ts)
- [packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx](packages/ui/src/views/agentflowsv2/AgentFlowNode.jsx)

</details>



The `@flowiseai/agentflow` package is a modular, embeddable React component library designed for building and visualizing AI agent workflows [packages/agentflow/README.md:1-6](). It provides a specialized canvas environment for Agentflows (stateful graphs), distinct from the legacy Chatflow DAG model.

## Overview and Purpose

The package allows developers to integrate the Flowise agent-building experience into any React application. It abstracts the complexities of ReactFlow orchestration, node state management, and API interactions with the Flowise server.

**Key capabilities:**
*   **Visual Workflow Builder:** A drag-and-drop canvas for connecting AI agents, LLMs, and tools using `reactflow` [packages/agentflow/src/Agentflow.tsx:2-3]().
*   **Domain-Driven Architecture:** A clean separation between UI atoms, business features, and infrastructure [packages/agentflow/src/Agentflow.tsx:7-26]().
*   **State Management:** Built-in providers for managing flow state, API configurations, and node data via `AgentflowContext` [packages/agentflow/src/infrastructure/store/AgentflowContext.tsx:57-104]().
*   **Validation:** Client-side flow validation to detect cycles, hanging edges, and missing inputs [packages/agentflow/README.md:37]().

### Package Metadata
| Property | Value |
| --- | --- |
| **Package Name** | `@flowiseai/agentflow` [packages/agentflow/README.md:1]() |
| **Current Version** | `0.0.0-dev.13` [packages/agentflow/README.md:10]() |
| **Peer Dependencies** | React 18, MUI 5, ReactFlow 11 [packages/agentflow/README.md:54-55]() |

**Sources:** [packages/agentflow/README.md:1-71](), [packages/agentflow/src/Agentflow.tsx:1-28]()

---

## Domain-Driven Modular Architecture

The package follows a domain-driven modular structure to ensure maintainability, testability, and clear separation of concerns across its directory tree.

### Architecture Layers

| Layer | Description | Key Entities |
| --- | --- | --- |
| **Atoms** | Low-level, reusable UI components and primitive handlers. | `NodeInputHandler`, `ArrayInput`, `MessagesInput`, `VariablePicker` [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx:8](), [packages/agentflow/src/atoms/ArrayInput.tsx:55]() |
| **Features** | Domain-specific modules orchestrating multiple atoms and canvas views. | `Canvas`, `NodeEditor` (`EditNodeDialog`), `NodePalette`, `Generator` [packages/agentflow/src/Agentflow.tsx:11-24]() |
| **Core** | Pure business logic, types, utilities, and validation functions. | `NodeData`, `InputParam`, `validateFlow`, `initNode`, `tokens` [packages/agentflow/src/Agentflow.tsx:7-10](), [packages/agentflow/src/core/types/node.ts:43-53]() |
| **Infrastructure** | External concerns like state management, API clients, and async registries. | `AgentflowProvider`, `AgentflowContext`, `loadMethodRegistry` [packages/agentflow/src/infrastructure/store/AgentflowContext.tsx:106](), [packages/agentflow/src/infrastructure/api/loadMethodRegistry.ts:1-3]() |

### System Entity Map (Natural Language to Code)

This diagram maps the conceptual "Agentflow Builder" space to the specific code entities implementing them.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Input Field"]
        B["Node Editor"]
        C["Canvas State"]
        D["API Integration"]
    end

    subgraph "Code_Entity_Space"
        A1["NodeInputHandler.tsx"]
        B1["EditNodeDialog.tsx"]
        C1["AgentflowContext.tsx"]
        D1["loadMethodRegistry.ts"]
    end

    A -- "implements" --> A1
    B -- "manages" --> B1
    C -- "stored in" --> C1
    D -- "defined in" --> D1
    
    A1 -- "calls" --> B1
    B1 -- "uses" --> C1
    C1 -- "triggers" --> D1
```

**Sources:** [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx:1-50](), [packages/agentflow/src/infrastructure/store/AgentflowContext.tsx:57-104](), [packages/agentflow/src/infrastructure/api/loadMethodRegistry.ts:1-43]()

---

## Core Components, Hooks, and Imperative Ref API

### Agentflow Component
The primary entry point is the `Agentflow` component. It initializes the ReactFlow environment and provides the UI for the header, palette, and canvas [packages/agentflow/src/Agentflow.tsx:35-59]().

*   **Imperative Ref API:** It exposes an `AgentFlowInstance` via `useImperativeHandle`, allowing parent components to programmatically access methods such as `getFlow`, `validate`, `fitView`, `clear`, `addNode`, and `toJSON` [packages/agentflow/README.md:41]().
*   **Validation on Save:** The save handler runs `validateFlow` before executing the `onSave` callback [packages/agentflow/src/Agentflow.tsx:162-179]().
*   **Automatic Initialization:** For new empty flows, the component automatically initializes the canvas with a `startAgentflow` node [packages/agentflow/src/Agentflow.tsx:115-136]().

### AgentflowProvider & useAgentflow Hook
Wraps the application to provide `AgentflowContext` and `ConfigContext` [packages/agentflow/src/Agentflow.tsx:25-26]().
*   **AgentflowContext:** Manages active nodes, edges, dirty states, and execution tracking [packages/agentflow/src/infrastructure/store/AgentflowContext.tsx:57-104]().
*   **useAgentflow Hook:** A convenience hook for consumers to interact with internal flow states and dispatch actions without manual context wiring [packages/agentflow/src/Agentflow.tsx:74]().

**Sources:** [packages/agentflow/src/Agentflow.tsx:1-174](), [packages/agentflow/src/infrastructure/store/AgentflowContext.tsx:57-118](), [packages/agentflow/README.md:41-43]()

---

Data Flow and State Management

The package uses a centralized state management pattern via `useReducer` and React Context [packages/agentflow/src/infrastructure/store/AgentflowContext.tsx:114-118]().

### Node Data Structure
Nodes are defined by the `NodeData` interface [packages/agentflow/src/core/types/node.ts:43]().
*   `inputParams`: Parameter definitions (schema) received from the API [packages/agentflow/src/core/types/node.ts:45]().
*   `inputs`: The actual values configured by the user in the UI [packages/agentflow/src/core/types/node.ts:46]().
*   `outputAnchors`: Dynamic handles generated based on node configuration (e.g., Condition branches) [packages/agentflow/src/core/types/node.ts:31]().

### State Synchronization Diagram

```mermaid
sequenceDiagram
    participant UI as "EditNodeDialog.tsx"
    participant AT as "ArrayInput.tsx"
    participant CTX as "AgentflowContext.tsx"
    participant RF as "ReactFlow State"

    UI->>AT: "Render input for Param"
    AT->>AT: "User types value"
    AT->>UI: "onDataChange(newValue)"
    UI->>CTX: "updateNodeData(nodeId, { inputs })"
    CTX->>RF: "syncNodesFromReactFlow()"
    RF-->>UI: "Re-render with updated props"
```

**Sources:** [packages/agentflow/src/core/types/node.ts:43-53](), [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx:103-146](), [packages/agentflow/src/infrastructure/store/AgentflowContext.tsx:167-173]()

---

## Implementation Details

### Dynamic Output Anchors
Certain nodes like `conditionAgentflow` or `conditionAgentAgentflow` generate output ports dynamically based on the number of conditions or scenarios defined in their `inputs` [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx:58-63]().

*   **Logic:** `buildDynamicOutputAnchors` keeps ports in sync with data [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx:119-133]().
*   **Cleanup:** `cleanupOrphanedEdges` ensures that if a condition is deleted, the corresponding edge is removed from the canvas [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx:63]().

### Async Input Handling
The `AsyncInput` component manages inputs such as `asyncOptions` populated by API calls [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx:13]().
*   **Registry:** The `loadMethodRegistry` maps string keys from node definitions (e.g., `listModels`, `listTools`) to specific API calls [packages/agentflow/src/infrastructure/api/loadMethodRegistry.test.ts:49-94]().
*   **Node Methods:** Specific nodes can load their own methods via `nodesApi.loadNodeMethod` [packages/agentflow/src/infrastructure/api/loadMethodRegistry.test.ts:96-108]().

### Specialized Inputs
*   **MessagesInput:** Handles an array of message entries with role selection and multiline content with variable support [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx:8]().
*   **StructuredOutputBuilder:** Allows users to define JSON schemas for agent responses [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx:8]().
*   **ArrayInput:** Manages repeating item structures with stable keys and nested validation [packages/agentflow/src/atoms/ArrayInput.tsx:55-75]().

### Flow Validation
The `validateFlow` function checks the graph for integrity [packages/agentflow/src/Agentflow.tsx:10]().
*   **Criteria:** Detects empty flows, missing start nodes, disconnected nodes, cycles, and per-node input errors [packages/agentflow/README.md:37]().
*   **Visual Feedback:** Errors are applied to nodes via `applyValidationErrorsToNodes`, triggering the `NodeWarningIndicator` and red borders in the `AgentFlowNode` component [packages/agentflow/src/features/canvas/containers/AgentFlowNode.tsx:59-105]().

**Sources:** [packages/agentflow/src/features/node-editor/EditNodeDialog.tsx:58-133](), [packages/agentflow/src/infrastructure/api/loadMethodRegistry.test.ts:49-165](), [packages/agentflow/src/features/canvas/containers/AgentFlowNode.tsx:59-105](), [packages/agentflow/src/atoms/ArrayInput.tsx:55-128](), [packages/agentflow/README.md:37]()

---

## Publish Workflow

The package is published and managed via automated GitHub Actions workflows supporting flexible version bumps and distribution tagging (.github/workflows/publish-agentflow.yml) [packages/agentflow/src/Agentflow.tsx:1]() -> [.github/workflows/publish-agentflow.yml:1-44]().

*   **Workflow Inputs:** Supports `bump` choice (`prerelease`, `patch`, `minor`, `major`, `custom`), optional `custom_version`, and npm dist-tags (`dev`, `next`, `latest`) [.github/workflows/publish-agentflow.yml:3-28]().
*   **Reusable Workflow:** Delegates execution to `.github/workflows/publish-package.yml` with specific configuration parameters for `@flowiseai/agentflow` [.github/workflows/publish-agentflow.yml:31-42]().

```mermaid
graph TD
    A["Workflow Dispatch"] --> B["Select Bump & Tag"]
    B --> C["Publish Agentflow Action"]
    C --> D["Reusable publish-package.yml"]
    D --> E["NPM Registry"]
```

**Sources:** [.github/workflows/publish-agentflow.yml:1-44]()

---

# Page: Observe Package (Runtime Observability SDK)

# Observe Package (Runtime Observability SDK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-agentflow.yml](.github/workflows/publish-agentflow.yml)
- [.github/workflows/publish-observe.yml](.github/workflows/publish-observe.yml)
- [.github/workflows/publish-package.yml](.github/workflows/publish-package.yml)
- [packages/agentflow/tsconfig.json](packages/agentflow/tsconfig.json)
- [packages/observe/tsconfig.json](packages/observe/tsconfig.json)
- [packages/observe/vite.config.ts](packages/observe/vite.config.ts)
- [packages/server/src/controllers/executions/index.ts](packages/server/src/controllers/executions/index.ts)
- [packages/server/src/services/executions/index.ts](packages/server/src/services/executions/index.ts)
- [packages/ui/src/ui-component/button/FlowListMenu.jsx](packages/ui/src/ui-component/button/FlowListMenu.jsx)
- [packages/ui/src/ui-component/cards/ItemCard.jsx](packages/ui/src/ui-component/cards/ItemCard.jsx)
- [packages/ui/src/ui-component/dialog/AllowedDomainsDialog.jsx](packages/ui/src/ui-component/dialog/AllowedDomainsDialog.jsx)
- [packages/ui/src/ui-component/dialog/ChatFeedbackDialog.jsx](packages/ui/src/ui-component/dialog/ChatFeedbackDialog.jsx)
- [packages/ui/src/ui-component/dialog/SpeechToTextDialog.jsx](packages/ui/src/ui-component/dialog/SpeechToTextDialog.jsx)
- [packages/ui/src/ui-component/dialog/StarterPromptsDialog.jsx](packages/ui/src/ui-component/dialog/StarterPromptsDialog.jsx)
- [packages/ui/src/ui-component/extended/ScheduleStatusBadge.jsx](packages/ui/src/ui-component/extended/ScheduleStatusBadge.jsx)
- [packages/ui/src/ui-component/table/FlowListTable.jsx](packages/ui/src/ui-component/table/FlowListTable.jsx)
- [packages/ui/src/ui-component/tooltip/MoreItemsTooltip.jsx](packages/ui/src/ui-component/tooltip/MoreItemsTooltip.jsx)
- [packages/ui/src/views/agentexecutions/index.jsx](packages/ui/src/views/agentexecutions/index.jsx)
- [packages/ui/src/views/agentflows/index.jsx](packages/ui/src/views/agentflows/index.jsx)
- [packages/ui/src/views/chatflows/index.jsx](packages/ui/src/views/chatflows/index.jsx)
- [packages/ui/src/views/marketplaces/index.jsx](packages/ui/src/views/marketplaces/index.jsx)

</details>



The `@flowiseai/observe` package is a specialized SDK providing embeddable React components for visualizing AI agent runtime activity. It serves as the **"Observe"** layer in the Build-Run-Observe trio, complementing `@flowiseai/agentflow` (Build) by providing deep visibility into execution traces, node-level steps, and Human-in-the-Loop (HITL) interactions `[packages/observe/README.md:20-25]()`.

## Overview

This package allows developers to embed observability dashboards directly into their own applications. It provides high-level components like `ExecutionsViewer` for managing lists of runs and `ExecutionDetail` for inspecting specific execution trees `[packages/observe/package.json:4-4]()` `[packages/observe/README.md:8-19]()`.

### Key Features
*   **Execution Tracing**: Visualizes the hierarchical flow of node executions, including loops and iterations `[packages/observe/README.md:29-30]()`.
*   **Step Inspection**: Detailed view of inputs, outputs, tokens, costs, and execution time per node `[packages/observe/README.md:31-32]()`.
*   **Human-in-the-Loop (HITL)**: Integrated UI for approving or rejecting agent actions when a manual checkpoint is reached `[packages/observe/README.md:33-33]()`.
*   **Auto-Polling**: Real-time updates for `INPROGRESS` executions, automatically halting once a terminal state is reached `[packages/observe/README.md:32-32]()`.

Sources: `[packages/observe/README.md:8-33]()`, `[packages/observe/package.json:4-4]()`

---

## System Architecture

The package follows a **Domain-Driven Modular Architecture**, ensuring a strict separation between UI primitives, business logic, and infrastructure `[packages/observe/README.md:22-24]()`.

### Modular Layers

| Layer | Responsibility | Contents |
| :--- | :--- | :--- |
| **Atoms** | UI Primitives | Stateless components like `StatusIndicator`, `MetricsDisplay`, `JsonBlock`, and `CodeFenceBlock` `[packages/observe/src/atoms/index.ts:1-5]()`. |
| **Features** | Domain Modules | "Smart" components and hooks (Executions list, Detail view) `[packages/observe/README.md:28-30]()`. |
| **Core** | Business Logic | Theme factory and design tokens `[packages/observe/src/core/theme/tokens.ts:1-10]()` `[packages/observe/src/core/theme/createObserveTheme.ts:1-5]()`. |
| **Infrastructure** | External Services | API client configuration and React Context providers `[packages/observe/examples/src/App.tsx:15-15]()`. |

### Natural Language to Code Entity Mapping

The following diagram maps high-level observability concepts to the specific code entities that implement them.

**Title: Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Dashboard"]
        B["Trace"]
        C["ManualApproval"]
        D["AutoRefresh"]
    end

    subgraph "CodeEntitySpace"
        E["ExecutionsViewer"]
        F["useExecutionTree"]
        G["onHumanInput"]
        H["pollInterval"]
    end

    A --- E
    B --- F
    C --- G
    D --- H

    E -- "renders" --> I["ExecutionsListTable"]
    E -- "manages" --> J["ExecutionDetail"]
    I -- "displays" --> K["ExecutionState"]
```
Sources: `[packages/observe/README.md:59-73]()`, `[packages/observe/README.md:91-107]()`, `[packages/observe/README.md:168-170]()`

---

## Execution Tree Construction

A critical function of the package is transforming the flat array of execution data emitted by the server into a hierarchical tree structure for the UI.

### `useExecutionTree` Logic
The `useExecutionTree` hook processes execution data using two primary mechanisms `[packages/observe/README.md:29-30]()`:

1.  **Parenting**: Nodes are linked based on execution sequence and dependency metadata.
2.  **Iteration Grouping**: Nodes containing iteration metadata are grouped into virtual container nodes to represent loops.

### Tree Data Flow

**Title: Execution Data Transformation Flow**
```mermaid
graph LR
    subgraph "InfrastructureLayer"
        API["ObserveProvider_API"]
    end

    subgraph "FeatureHook"
        JSON["ParseExecutionData"]
        Map["BuildNodeMap"]
        Virtual["CreateVirtualIterationNodes"]
    end

    subgraph "UIComponent"
        Sidebar["ExecutionDetail_Sidebar"]
        Detail["NodeStepViewer"]
    end

    API -- "RawData" --> JSON
    JSON --> Map
    Map --> Virtual
    Virtual -- "TreeStructure" --> Sidebar
    Virtual -- "NodeData" --> Detail
```
Sources: `[packages/observe/README.md:29-32]()`, `[packages/observe/README.md:77-89]()`

---

## Key Components

### `ObserveProvider`
The root provider that initializes the environment. It configures the API client (via `apiBaseUrl` and `token`) and injects the Material UI theme `[packages/observe/examples/src/App.tsx:15-15]()` `[packages/observe/README.md:157-160]()`.

*   **Request Interceptors**: Allows host applications to inject custom headers or handle proxy authentication (e.g., for enterprise gateways) `[packages/observe/README.md:111-114]()`.
*   **Theming**: Injects a standalone MUI theme, allowing the SDK to work without a host theme `[packages/observe/README.md:37-37]()`.

### `ExecutionsViewer`
The primary entry point for listing executions. It supports:
*   **Scoping**: Filtering by `agentflowId` to show executions for a specific flow `[packages/observe/README.md:57-58]()`.
*   **Management**: Single and bulk deletion of execution records `[packages/observe/README.md:35-35]()`.
*   **Filtering**: Filtering by execution state and date range `[packages/observe/README.md:34-34]()`.

### `ExecutionDetail`
A resizable split-pane component that displays the execution tree and specific step details `[packages/observe/README.md:29-30]()`.
*   **Auto-Poll**: Automatically refreshes while an execution is in an `INPROGRESS` state `[packages/observe/README.md:32-32]()`.
*   **Node Step Viewer**: Renders markdown, JSON, raw code, and metrics (tokens, cost, duration) `[packages/observe/README.md:31-32]()`.

Sources: `[packages/observe/README.md:29-60]()`, `[packages/observe/examples/src/App.tsx:15-15]()`

---

## Human-in-the-Loop (HITL) Pattern

The SDK implements HITL by delegating the actual network request to the host application via the `onHumanInput` callback `[packages/observe/README.md:91-94]()`.

### Implementation Flow
1.  A node execution reaches a state requiring input.
2.  The UI renders "Approve" and "Reject" actions `[packages/observe/README.md:33-33]()`.
3.  When clicked, the `onHumanInput` callback is triggered with the user's feedback `[packages/observe/README.md:96-106]()`.

```tsx
// Example host implementation from SDK README
<ExecutionsViewer
    onHumanInput={async (agentflowId, params) => {
        // OSS: call Flowise prediction endpoint directly
        await fetch(`/api/v1/prediction/${agentflowId}`, {
            method: 'POST',
            headers: { Authorization: `Bearer ${token}` },
            body: JSON.stringify(params.humanInput)
        })
    }}
/>
```
Sources: `[packages/observe/README.md:91-106]()`

---

## Development and Build
The package uses **Vite** for the build pipeline and library bundling `[packages/observe/package.json:45-45]()`.

*   **Library Mode**: Bundles into `ES` and `UMD` formats `[packages/observe/vite.config.ts:25-30]()`.
*   **Deduplication**: In development examples, peer dependencies like `@mui/material` and `react` are deduped to ensure a single instance of the theme context `[packages/observe/examples/vite.config.ts:9-15]()`.

Sources: `[packages/observe/package.json:30-45]()`, `[packages/observe/vite.config.ts:25-30]()`, `[packages/observe/examples/vite.config.ts:9-15]()`

---

# Page: Deployment & Operations

# Deployment & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image-dockerhub.yml](.github/workflows/docker-image-dockerhub.yml)
- [.github/workflows/docker-image-ecr.yml](.github/workflows/docker-image-ecr.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/proprietary-path-guard.yml](.github/workflows/proprietary-path-guard.yml)
- [.github/workflows/test_docker_build.yml](.github/workflows/test_docker_build.yml)
- [.husky/pre-push](.husky/pre-push)
- [.nvmrc](.nvmrc)
- [Dockerfile](Dockerfile)
- [docker/Dockerfile](docker/Dockerfile)
- [packages/server/src/enterprise/utils/tenantRequestGuards.test.ts](packages/server/src/enterprise/utils/tenantRequestGuards.test.ts)

</details>



This document provides a high-level overview of deploying and operating Flowise in production environments, covering installation methods, deployment architectures, runtime modes, and operational patterns. For detailed information on specific topics, see the following child pages:

- **Environment Configuration**: [Environment Configuration](#10.1) — Comprehensive guide to environment variables, configuration precedence, and runtime overrides.
- **Docker & Container Deployment**: [Docker & Container Deployment](#10.2) — Docker Compose configurations, standard vs. queue mode, and CI/CD workflows.
- **Logging & Observability**: [Logging & Observability](#10.3) — Monitoring, Winston logging, OpenTelemetry integration, and LLM observability.
- **Evaluation System**: [Evaluation System](#10.4) — Framework for running evaluations, calculating costs, and tracing execution quality.

---

## Installation Methods

Flowise supports multiple deployment entry points depending on whether you are running from source, via global npm packages, or inside containerized infrastructure.

### Deployment Entry Points

The following diagram maps natural language deployment concepts to the specific code entities that handle system startup.

**Startup Sequence & Code Entities**
```mermaid
graph TB
    subgraph "CLI_Entry_Points"
        NPM["NPM Global<br/>'flowise start'"]
        Source["Source Build<br/>'pnpm start'"]
    end

    subgraph "Command_Logic_[packages/server/src/commands/]"
        StartClass["class Start extends BaseCommand"]
        BaseClass["abstract class BaseCommand"]
        StartRun["Start.run()"]
        BaseInit["BaseCommand.init()"]
    end

    subgraph "Server_Initialization_[packages/server/src/]"
        DataSourceInit["DataSource.init()"]
        ServerStart["Server.start()"]
        AppClass["class App"]
    end

    NPM --> StartRun
    Source --> StartRun
    StartRun --> BaseInit
    BaseInit --> DataSourceInit
    DataSourceInit --> ServerStart
    ServerStart --> AppClass
```
Sources: [packages/server/src/commands/start.ts:6-11](), [packages/server/src/commands/base.ts:13-168](), [packages/server/src/commands/start.ts:24-25]()

### NPM Installation
The simplest method for quick deployment or development:
```bash
npm install -g flowise
flowise start
```
This method uses the pre-built package and defaults to a SQLite database.
Sources: [docker/Dockerfile:15-16](), [packages/server/.env.example:7]()

### Docker Deployment
Docker provides consistent runtime environments. Flowise provides multi-stage `Dockerfile` definitions and automated GitHub Actions workflows for building and pushing images [Dockerfile:1-45](), [docker/Dockerfile:1-40](), [.github/workflows/docker-image-dockerhub.yml:1-147]().
- **Standard Image**: `flowiseai/flowise:latest`
- **Worker Image**: Used for horizontal scaling in Queue Mode (`flowiseai/flowise-worker`)
- **Build Process**: Relies on Node.js 24 Alpine base images and multi-stage compilation steps [Dockerfile:7](), [docker/Dockerfile:5]().

Sources: [Dockerfile:1-45](), [docker/Dockerfile:1-40](), [.github/workflows/docker-image-dockerhub.yml:39-62]()

---

## Deployment Architectures

Flowise supports two main architectures depending on scaling requirements. For deep configuration details, see [Docker & Container Deployment](#10.2).

### Single Server Architecture (Default)
In this mode, the Express server handles API requests, the UI, and the execution of chatflows synchronously.
- **MODE**: `main` (implicit default)
- **Database**: Configurable via `DATABASE_TYPE` (postgres, mysql, sqlite, etc.).
- **Storage**: Configurable via `STORAGE_TYPE` (local, s3, gcs, azure).

Sources: [packages/server/.env.example:1-72](), [packages/server/src/commands/base.ts:89]()

### Queue Mode Architecture (Scalable)
Queue mode separates the API gateway from workflow execution using **BullMQ** and **Redis**.

**Queue Mode Entity Mapping**
```mermaid
graph LR
    subgraph "Main_Process_[MODE=queue]"
        API["Express App"]
        PQ["PredictionQueue"]
    end

    subgraph "Message_Broker"
        Redis[("Redis Instance<br/>REDIS_URL")]
    end

    subgraph "Worker_Process_[MODE=queue]"
        Worker["Worker"]
        WorkerHealth["WorkerPort Server"]
    end

    API --> PQ
    PQ -->|"Enqueue Job"| Redis
    Redis -->|"Dequeue Job"| Worker
    Worker -->|"Status Updates"| Redis
```
Sources: [packages/server/src/commands/base.ts:89-105](), [docker/docker-compose.yml:121-137](), [docker/worker/docker-compose.yml:8]()

---

## Configuration & Initialization

### Configuration Hierarchy
Flowise resolves runtime configuration with the following precedence:
1. **CLI Flags**: Passed during startup (e.g., `--PORT=3001`). Defined as `Flags` in `BaseCommand`.
2. **Environment Variables**: Defined in `.env` files via `dotenv.config()`.
3. **Defaults**: Hardcoded values in the codebase.

The `BaseCommand` class defines flags that map directly to `process.env` variables for database, storage, security, and more. For exhaustive documentation on all available variables, see [Environment Configuration](#10.1).
Sources: [packages/server/src/commands/base.ts:6-168]()

### Component Discovery
At startup, the `NodesPool` class dynamically discovers and loads all available nodes and credentials.
- **Filtering**: Nodes can be excluded via the `DISABLED_NODES` environment variable.
- **Customization**: Community nodes visibility can be toggled via `SHOW_COMMUNITY_NODES`.

Sources: [packages/server/src/commands/base.ts:25-27](), [packages/server/.env.example:83-85]()

---

## Operations & Health

### Health Checks & Monitoring
Flowise and its workers provide mechanisms for monitoring system health and execution tracing. For application logging, OpenTelemetry integration, and metrics configuration, see [Logging & Observability](#10.3).
- **Worker Health**: Workers run on a dedicated `WORKER_PORT` (default 5566).
- **Redis Connectivity**: Essential for Queue Mode operations.

Sources: [packages/server/.env.example:127-136](), [docker/worker/docker-compose.yml:8]()

### Graceful Shutdown
The system implements a graceful shutdown pattern to ensure in-flight executions complete and database connections close properly.
- **Signals**: Listens for termination signals via `onTerminate()`.
- **Cleanup**: Calls `stopApp()` on the `Server` instance to release resources.
- **Timeout**: Forces shutdown after 30 seconds if cleanup hangs.

Sources: [packages/server/src/commands/base.ts:174-188](), [packages/server/src/commands/start.ts:21-32]()

### Logging & Sanitization
The logging system supports multiple levels (`error`, `warn`, `info`, `verbose`, `debug`). It automatically sanitizes sensitive fields from request bodies and headers to prevent credential leakage in logs.
- **Sanitized Body Fields**: `password`, `secret`, `token`, `apikey`, etc.
- **Sanitized Header Fields**: `authorization`, `x-api-key`, `cookie`.

Sources: [packages/server/.env.example:38-42](), [packages/server/src/commands/base.ts:31-33]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docker/.env.example](docker/.env.example)
- [docker/docker-compose-queue-prebuilt.yml](docker/docker-compose-queue-prebuilt.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/worker/.env.example](docker/worker/.env.example)
- [docker/worker/docker-compose.yml](docker/worker/docker-compose.yml)
- [i18n/CONTRIBUTING-ZH.md](i18n/CONTRIBUTING-ZH.md)
- [i18n/README-JA.md](i18n/README-JA.md)
- [i18n/README-KR.md](i18n/README-KR.md)
- [i18n/README-TW.md](i18n/README-TW.md)
- [i18n/README-ZH.md](i18n/README-ZH.md)
- [packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts](packages/components/nodes/tools/MCP/CustomMCP/CustomMCP.ts)
- [packages/components/nodes/tools/MCP/Supergateway/SupergatewayMCP.ts](packages/components/nodes/tools/MCP/Supergateway/SupergatewayMCP.ts)
- [packages/components/nodes/tools/MCP/Supergateway/supermachine-logo.png](packages/components/nodes/tools/MCP/Supergateway/supermachine-logo.png)
- [packages/components/nodes/tools/MCP/core.test.ts](packages/components/nodes/tools/MCP/core.test.ts)
- [packages/components/nodes/tools/MCP/core.ts](packages/components/nodes/tools/MCP/core.ts)
- [packages/server/.env.example](packages/server/.env.example)
- [packages/server/README-ZH.md](packages/server/README-ZH.md)
- [packages/server/README.md](packages/server/README.md)
- [packages/server/bin/dev](packages/server/bin/dev)
- [packages/server/bin/dev.cmd](packages/server/bin/dev.cmd)
- [packages/server/bin/run](packages/server/bin/run)
- [packages/server/bin/run.cmd](packages/server/bin/run.cmd)
- [packages/server/src/NodesPool.ts](packages/server/src/NodesPool.ts)
- [packages/server/src/commands/base.ts](packages/server/src/commands/base.ts)
- [packages/server/src/commands/start.ts](packages/server/src/commands/start.ts)

</details>



## Purpose and Scope

This document details the environment variable configuration system used by Flowise to control server behavior, integrations, and deployment options. Flowise supports over 100+ configuration parameters that can be set via `.env` files, environment variables, or CLI flags to customize database connections, storage backends, authentication, queue systems, logging, and more.

For information about Docker deployment configurations, see [Docker & Container Deployment](#10.2). For logging-specific configuration details, see [Logging & Observability](#10.3). For authentication and security settings, see [Security & Access Control](#2.5).

Sources: [packages/server/.env.example:1-189](), [CONTRIBUTING.md:180-186]()

## Configuration Hierarchy

Flowise resolves configuration values using a three-tier precedence system. The application uses the `BaseCommand` class from the `@oclif/core` framework to manage these inputs.

**Configuration Precedence Flow**
```mermaid
graph LR
    CLI["CLI Flags<br/>(e.g., --PORT=3000)"]
    Env["Environment Variables<br/>(export PORT=3000)"]
    DotEnv[".env File<br/>(PORT=3000)"]
    Default["Default Values<br/>(Hardcoded)"]
    
    CLI -->|"Highest Priority"| Resolution["Configuration<br/>Resolution"]
    Env -->|"Medium Priority"| Resolution
    DotEnv -->|"Low Priority"| Resolution
    Default -->|"Fallback"| Resolution
    
    Resolution --> Runtime["Runtime<br/>process.env.PORT"]
```
Sources: [packages/server/src/commands/base.ts:1-168]()

### Configuration Sources

| Priority | Source | Example | Use Case |
|----------|--------|---------|----------|
| 1 (Highest) | CLI Flags | `npx flowise start --PORT=3000` | Temporary overrides, testing |
| 2 | Environment Variables | `export PORT=3000` | Container orchestration, CI/CD |
| 3 | `.env` Files | `PORT=3000` in `packages/server/.env` | Local development, persistent config |
| 4 (Lowest) | Default Values | Hardcoded in code | Fallback behavior |

Sources: [packages/server/README.md:25-33](), [packages/server/src/commands/base.ts:1-168]()

### Code Implementation

The `BaseCommand` class in `packages/server/src/commands/base.ts` implements the configuration hierarchy by parsing CLI flags and loading environment variables.

The `.env` file is loaded via `dotenv` with the `override: true` option at [packages/server/src/commands/base.ts:6-6]().

CLI flags are defined in the `BaseCommand.flags` static object [packages/server/src/commands/base.ts:14-168](). These flags correspond directly to the environment variable names (e.g., `PORT`, `DATABASE_TYPE`, `STORAGE_TYPE`).

Sources: [packages/server/src/commands/base.ts:1-168](), [CONTRIBUTING.md:89-97]()

## Configuration Categories

### 1. Server & General Settings

Core server runtime configuration for the Express application.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `PORT` | Number | `3000` | HTTP port for the Express server |
| `CORS_ORIGINS` | String | `*` | Comma-separated origins for CORS headers |
| `IFRAME_ORIGINS` | String | `*` | Comma-separated origins allowed for iframe embedding |
| `FLOWISE_FILE_SIZE_LIMIT` | String | `50mb` | Maximum file upload size |
| `NUMBER_OF_PROXIES` | Number | `1` | Number of proxy hops for IP detection |
| `SHOW_COMMUNITY_NODES` | Boolean | `true` | Display community-contributed nodes in the UI |
| `DISABLED_NODES` | String | - | Comma-separated list of node names to disable |
| `MODEL_LIST_CONFIG_JSON` | String | - | Path to custom model list JSON file |

Sources: [packages/server/.env.example:1-88](), [packages/server/src/commands/base.ts:14-27]()

### 2. Database Configuration

TypeORM database connection settings supporting SQLite, PostgreSQL, and MySQL.

**Database Configuration Logic**
```mermaid
graph TB
    EnvVars["Environment Variables"]
    
    subgraph "Database Selection"
        DBType["DATABASE_TYPE<br/>(sqlite | postgres | mysql)"]
    end
    
    subgraph "SQLite Mode"
        SQLitePath["DATABASE_PATH<br/>(e.g., ~/.flowise)"]
    end
    
    subgraph "Remote Mode"
        DBConn["DATABASE_HOST<br/>DATABASE_PORT<br/>DATABASE_NAME"]
        DBAuth["DATABASE_USER<br/>DATABASE_PASSWORD"]
        DBSSL["DATABASE_SSL<br/>DATABASE_REJECT_UNAUTHORIZED"]
    end
    
    EnvVars --> DBType
    DBType -->|"sqlite"| SQLitePath
    DBType -->|"postgres/mysql"| DBConn
    DBConn --> DBAuth
    DBConn --> DBSSL
    
    SQLitePath --> DataSource["DataSource.init()<br/>packages/server/src/DataSource.ts"]
    DBConn --> DataSource
```
Sources: [packages/server/.env.example:6-16](), [packages/server/src/commands/start.ts:9-9]()

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `DATABASE_TYPE` | Enum | `sqlite` | Database type: `sqlite`, `postgres`, `mysql`, `mariadb` |
| `DATABASE_PATH` | String | `~/.flowise` | SQLite database file path |
| `DATABASE_HOST` | String | - | Database server hostname |
| `DATABASE_PORT` | Number | - | Database server port |
| `DATABASE_NAME` | String | `flowise` | Database name |
| `DATABASE_USER` | String | - | Database username |
| `DATABASE_PASSWORD` | String | - | Database password |
| `DATABASE_SSL` | Boolean | `true` | Enable SSL connection |

Sources: [packages/server/.env.example:6-16](), [packages/server/src/commands/start.ts:9-9](), [packages/server/src/commands/base.ts:40-51]()

### 3. Secret Keys & Encryption

Flowise uses these keys to encrypt sensitive credential data and sign authentication tokens.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `SECRETKEY_STORAGE_TYPE` | Enum | `local` | Storage backend for the master key: `local` or `aws` |
| `SECRETKEY_PATH` | String | - | Path for local encryption key storage |
| `FLOWISE_SECRETKEY_OVERWRITE`| String | - | Manual override for the master encryption key |
| `JWT_AUTH_TOKEN_SECRET` | String | - | Secret for signing JWT access tokens |
| `TOKEN_HASH_SECRET` | String | - | Secret for hashing API tokens |

Sources: [packages/server/.env.example:20-31](), [packages/server/src/commands/base.ts:79-87]()

### 4. Storage & Blobs

Configuration for the multi-backend storage system used for chat history files and document uploads.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `STORAGE_TYPE` | Enum | `local` | Backend: `local`, `s3`, `gcs`, `azure` |
| `BLOB_STORAGE_PATH` | String | - | Local directory for blob storage |
| `S3_STORAGE_BUCKET_NAME` | String | - | AWS S3 bucket name |
| `S3_STORAGE_REGION` | String | - | AWS S3 region |
| `GOOGLE_CLOUD_STORAGE_BUCKET_NAME`| String | - | GCP bucket name |
| `AZURE_BLOB_STORAGE_CONNECTION_STRING`| String | - | Azure connection string |

Sources: [packages/server/.env.example:49-70](), [packages/server/src/commands/base.ts:61-77]()

### 5. Execution Mode (Queue Mode)

When scaling horizontally, Flowise uses BullMQ and Redis to distribute chatflow execution.

**Queue Mode Code Entity Map**
```mermaid
graph TB
    subgraph "Flowise Main Instance"
        Server["Server Runtime<br/>packages/server/src/index.ts"]
        QPublisher["RedisEventPublisher<br/>packages/server/src/utils/"]
    end
    
    subgraph "Message Broker"
        Redis["Redis Server<br/>(REDIS_HOST:REDIS_PORT)"]
    end
    
    subgraph "Flowise Worker Instance"
        Worker["Worker Runtime<br/>packages/server/src/commands/base.ts"]
        QSubscriber["RedisEventSubscriber<br/>packages/server/src/utils/"]
    end
    
    Server -->|"MODE=queue"| Redis
    Redis -->|"BullMQ Job"| Worker
    
    subgraph "Queue Configuration"
        V1["QUEUE_NAME"]
        V2["REDIS_URL"]
        V3["WORKER_CONCURRENCY"]
    end
```
Sources: [docker/docker-compose-queue-prebuilt.yml:135-152](), [packages/server/src/commands/base.ts:88-105]()

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `MODE` | Enum | - | Set to `queue` to enable distributed mode |
| `REDIS_URL` | String | - | Full Redis connection string |
| `REDIS_HOST` | String | - | Redis hostname |
| `QUEUE_NAME` | String | - | BullMQ queue name |
| `WORKER_CONCURRENCY` | Number | - | Concurrent jobs per worker |

Sources: [packages/server/src/commands/base.ts:88-105](), [docker/docker-compose-queue-prebuilt.yml:135-152]()

### 6. Security & MCP Configuration

Configuration for authentication, path traversal protection, and the Model Context Protocol (MCP) sandbox.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `HTTP_SECURITY_CHECK` | Boolean | - | Enable/disable general HTTP security checks |
| `PATH_TRAVERSAL_SAFETY` | Boolean | - | Enable protection against path traversal attacks |
| `CUSTOM_MCP_SECURITY_CHECK` | Boolean | `true` | Enable security validation for MCP server configs |
| `CUSTOM_MCP_PROTOCOL` | Enum | `stdio` | Protocol for MCP: `stdio` or `sse` |
| `CUSTOM_MCP_TOOL_NAME_MAX_LENGTH` | Number | `128` | Maximum length for MCP tool names |
| `ALLOW_BUILTIN_DEP` | Boolean | `false` | Allow custom functions to use built-in Node.js modules |

Sources: [packages/server/src/commands/base.ts:107-121](), [packages/components/nodes/tools/MCP/core.ts:9-20]()

**MCP Security Implementation**
The `MCPToolkit` class in `packages/components/nodes/tools/MCP/core.ts` utilizes several environment variables to enforce security constraints during runtime. For example, `getMCPToolNameMaxLength` reads `CUSTOM_MCP_TOOL_NAME_MAX_LENGTH` to sanitize tool names [packages/components/nodes/tools/MCP/core.ts:17-20](). Similarly, the `Custom_MCP` node checks `CUSTOM_MCP_SECURITY_CHECK` before validating server configurations.

Sources: [packages/server/src/commands/base.ts:107-121](), [packages/components/nodes/tools/MCP/core.ts:9-20]()

## Runtime Lifecycle

The `BaseCommand` class handles the lifecycle of the server process, ensuring that environment configurations are applied and that the server shuts down gracefully.

- **Initialization**: `Start.run()` initializes the `DataSource` using the configured database variables before starting the Express server [packages/server/src/commands/start.ts:7-11]().
- **Termination**: `BaseCommand.onTerminate()` provides a window for the app to clear pools before a forced exit [packages/server/src/commands/base.ts:178-185]().
- **Shutdown**: `Start.stopProcess()` retrieves the server instance via `Server.getInstance()` and executes `stopApp()` to close connections [packages/server/src/commands/start.ts:21-32]().

Sources: [packages/server/src/commands/base.ts:174-190](), [packages/server/src/commands/start.ts:1-33]()

---

# Page: Docker & Container Deployment

# Docker & Container Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image-dockerhub.yml](.github/workflows/docker-image-dockerhub.yml)
- [.github/workflows/docker-image-ecr.yml](.github/workflows/docker-image-ecr.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/proprietary-path-guard.yml](.github/workflows/proprietary-path-guard.yml)
- [.github/workflows/test_docker_build.yml](.github/workflows/test_docker_build.yml)
- [.husky/pre-push](.husky/pre-push)
- [.nvmrc](.nvmrc)
- [Dockerfile](Dockerfile)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/docker-compose-queue-source.yml](docker/docker-compose-queue-source.yml)
- [docker/worker/Dockerfile](docker/worker/Dockerfile)
- [packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts](packages/components/nodes/chains/SqlDatabaseChain/SqlDatabaseChain.ts)
- [packages/components/src/index.ts](packages/components/src/index.ts)
- [packages/components/src/validator.test.ts](packages/components/src/validator.test.ts)
- [packages/components/src/validator.ts](packages/components/src/validator.ts)
- [packages/server/marketplaces/chatflows/SQL DB Chain.json](packages/server/marketplaces/chatflows/SQL DB Chain.json)
- [packages/server/src/enterprise/utils/tenantRequestGuards.test.ts](packages/server/src/enterprise/utils/tenantRequestGuards.test.ts)

</details>



## Purpose & Scope
This document covers deploying Flowise using Docker containers and Docker Compose. It explains the available container images, multi-stage Dockerfile build strategies, standard versus distributed queue mode configurations, volume mounts for data persistence, healthcheck mechanisms, and automated GitHub Actions CI/CD workflows.

Sources: `[docker/Dockerfile:1-41]`, `[Dockerfile:1-45]`, `[docker/worker/Dockerfile:1-56]`, `[docker/README.md:1-54]`

---

## Container Images & Multi-Stage Builds

Flowise provides official Docker images built from a monorepo structure. The build process uses a multi-stage approach to optimize image size and separate build-time dependencies from the runtime environment.

### Dockerfile Implementation

The project uses a multi-stage `Dockerfile` to build the application and keep image footprint small.

1.  **Build Stage (`build`)**: Uses `node:${NODE_VERSION}-alpine` as the base image `[docker/Dockerfile:5]`. It installs system build tools (`git`, `python3`, `py3-pip`, `make`, `g++`, `build-base`, `cairo-dev`, `pango-dev`) required for native node modules `[docker/Dockerfile:10]`. It installs Flowise globally using `npm install -g flowise` and executes `npm dedupe` to collapse duplicate dependencies `[docker/Dockerfile:16-19]`.
2.  **Runtime Stage**: A fresh `node:${NODE_VERSION}-alpine` image installs only runtime dependencies like `chromium` for web scraping nodes, `curl` for healthchecks, and build tooling `[docker/Dockerfile:22-25]`. It copies the installed node modules and binaries from the build stage `[docker/Dockerfile:30-32]`.

The root `Dockerfile` (used for local development builds) follows a similar pattern but copies the entire local source code `[Dockerfile:31]` and runs `pnpm install` and `pnpm build:docker` directly `[Dockerfile:34-35]`. It specifically sets `PUPPETEER_EXECUTABLE_PATH` to the Alpine chromium path `[Dockerfile:24]`.

### Image Variants

| Image | Purpose | Entry Point / Command |
|-------|---------|------------------------|
| `flowiseai/flowise:latest` | Main application server (UI + API) | `flowise start` `[docker/Dockerfile:40]` |
| `flowiseai/flowise-worker:latest` | Worker process for queue mode | `node /app/healthcheck/healthcheck.js & pnpm run start-worker` `[docker/worker/Dockerfile:55]` |

Sources: `[docker/Dockerfile:1-41]`, `[Dockerfile:1-45]`, `[docker/worker/Dockerfile:1-56]`

---

## Standard Mode vs. Queue Mode Deployment

### Standard Mode
In standard mode, Flowise runs as a single container (`flowiseai/flowise`). This process handles the Express.js server, the React UI, and the execution of all chatflows synchronously.

### System Start Flow Diagram
This diagram bridges natural language startup concepts to the actual code entities in `packages/server`.

```mermaid
graph TD
    StartCmd["StartCommand<br/>packages/server/src/commands/start.ts"] --> DataSourceInit["DataSourceInit<br/>packages/server/src/DataSource.ts"]
    DataSourceInit --> ServerStart["ServerStart<br/>packages/server/src/index.ts"]
    ServerStart --> NodesPoolInit["NodesPoolInitialize<br/>packages/server/src/NodesPool.ts"]
    
    EnvFile[".env File"] --> StartCmd
    VolumeMount["Volume Mount<br/>~/.flowise"] --- SQLite[("SQLiteDB<br/>/root/.flowise")]
```

Sources: `[docker/docker-compose.yml:1-154]`, `[packages/server/src/commands/base.ts:14-168]`

---

## Queue Mode & Worker Sidecar

Queue mode separates the API server from the execution engine using Redis and BullMQ. This requires a "Main" container and one or more "Worker" containers.

### Worker Sidecar Healthcheck Server

Workers include a specialized healthcheck mechanism. Because the worker process does not expose a standard HTTP API, a sidecar health server is used.

The worker entrypoint starts a small Node.js server in the background (`healthcheck.js`) before starting the main worker process `[docker/worker/Dockerfile:55]`. The health server listens on `WORKER_PORT` (default `5566`) `[docker/worker/Dockerfile:43]`.

The Docker Compose healthcheck queries this sidecar:
`test: ["CMD", "curl", "-f", "http://localhost:${WORKER_PORT}/healthz"]` `[docker/worker/docker-compose.yml:151-152]` (or similar configuration in prebuilt/source compose files).

### Distributed Queue Architecture Diagram

```mermaid
graph LR
    MainContainer["ServerMain<br/>packages/server/src/index.ts"] -->|EnqueueJob| RedisQueue["BullMQ / Redis<br/>REDIS_URL"]
    RedisQueue -->|DequeueJob| WorkerProcess["WorkerProcess<br/>packages/server/src/commands/start.ts"]
    WorkerProcess -.->|StatusReport| SidecarServer["HealthServer<br/>:5566/healthz"]
```

Sources: `[docker/worker/docker-compose.yml:1-154]`, `[docker/worker/Dockerfile:1-56]`, `[docker/README.md:1-54]`

---

## Volume Mounts & Persistence

Flowise relies on persistent storage for databases, credentials, configuration, and uploaded files.

### Standard Mounts
The default configuration mounts the host's `~/.flowise` directory to `/root/.flowise` or `/home/node/.flowise` inside the container `[docker/README.md:16-23]`. In queue configurations, this volume is shared so workers can access persistent assets and SQLite databases if used.

### Data Flow for Persistence
1.  **Database**: Managed by `DATABASE_PATH` (defaults to SQLite in the mounted volume) `[docker/README.md:16]`.
2.  **Secret Keys**: Managed by `SECRETKEY_PATH` (stores the AES-256 encryption key for credentials) `[docker/README.md:18]`.
3.  **Logs**: Managed by `LOG_PATH` (stores Winston logs) `[docker/README.md:17]`.
4.  **Blobs/Storage**: Managed by `BLOB_STORAGE_PATH` (stores uploaded images and documents) `[docker/README.md:19]`.

Sources: `[docker/README.md:1-54]`, `[docker/docker-compose.yml:1-154]`

---

## GitHub Actions CI/CD Workflows

Flowise uses GitHub Actions to automate image builds, testing, and multi-architecture publishing.

### Docker Hub Workflow
The workflow in `.github/workflows/docker-image-dockerhub.yml` triggers on manual dispatch or releases, utilizing Docker Buildx to build multi-platform (`linux/amd64`, `linux/arm64`) images for both `flowiseai/flowise` and `flowiseai/flowise-worker`, pushing by digest and creating manifest lists `[.github/workflows/docker-image-dockerhub.yml:1-148]`.

### AWS ECR Workflow
The workflow in `.github/workflows/docker-image-ecr.yml` authenticates with AWS via OIDC, sets up QEMU and Buildx, and builds/pushes the main image to an Amazon ECR repository `[.github/workflows/docker-image-ecr.yml:1-82]`.

### Build Testing & CI
The `Node CI` workflow in `.github/workflows/main.yml` runs on every push and pull request `[.github/workflows/main.yml:1-8]`. It installs dependencies via `pnpm install`, lints code, builds the monorepo with expanded heap limits (`NODE_OPTIONS='--max_old_space_size=4096'`), runs unit and coverage tests, and executes Cypress E2E tests against a running instance `[.github/workflows/main.yml:19-54]`.

Sources: `[.github/workflows/main.yml:1-54]`, `[.github/workflows/docker-image-dockerhub.yml:1-148]`, `[.github/workflows/docker-image-ecr.yml:1-82]`

---

## Configuration Reference

Configuration is primarily handled via environment variables passed into the `BaseCommand` class which utilizes `oclif` flags `[packages/server/src/commands/base.ts:13-168]`.

| Variable | Description | Default |
|----------|-------------|---------|
| `PORT` | HTTP port for the server | `3000` `[packages/server/.env.example:1]` |
| `MODE` | Execution mode (`main` or `queue`) | `main` `[packages/server/src/commands/base.ts:89]` |
| `DATABASE_TYPE` | TypeORM database type (`sqlite`, `postgres`, `mysql`) | `sqlite` `[packages/server/.env.example:8]` |
| `DEBUG` | Enable verbose logging | `false` `[packages/server/.env.example:38]` |
| `WORKER_CONCURRENCY` | Max concurrent jobs per worker | `1` `[packages/server/src/commands/base.ts:90]` |
| `STORAGE_TYPE` | Storage backend (`local`, `s3`, `gcs`, `azure`) | `local` `[packages/server/.env.example:52]` |
| `REDIS_URL` | Redis connection string for Queue Mode | `redis://redis:6379` `[docker/docker-compose-queue-prebuilt.yml:142]` |

Sources: `[packages/server/src/commands/base.ts:14-168]`, `[docker/docker-compose-queue-prebuilt.yml:136-152]`

---

# Page: Logging & Observability

# Logging & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metrics/prometheus/prometheus.config.yml](metrics/prometheus/prometheus.config.yml)
- [packages/components/nodes/agentflow/utils.ts](packages/components/nodes/agentflow/utils.ts)
- [packages/components/src/followUpPrompts.ts](packages/components/src/followUpPrompts.ts)
- [packages/components/src/handler.test.ts](packages/components/src/handler.test.ts)
- [packages/components/src/handler.ts](packages/components/src/handler.ts)
- [packages/components/src/storageUtils.ts](packages/components/src/storageUtils.ts)
- [packages/components/src/tracingEnv.test.ts](packages/components/src/tracingEnv.test.ts)
- [packages/components/src/tracingEnv.ts](packages/components/src/tracingEnv.ts)
- [packages/server/src/controllers/assistants/index.ts](packages/server/src/controllers/assistants/index.ts)
- [packages/server/src/controllers/export-import/index.ts](packages/server/src/controllers/export-import/index.ts)
- [packages/server/src/controllers/get-upload-file/index.ts](packages/server/src/controllers/get-upload-file/index.ts)
- [packages/server/src/controllers/tools/index.ts](packages/server/src/controllers/tools/index.ts)
- [packages/server/src/controllers/variables/index.ts](packages/server/src/controllers/variables/index.ts)
- [packages/server/src/routes/export-import/index.ts](packages/server/src/routes/export-import/index.ts)
- [packages/server/src/routes/oauth2/templates.ts](packages/server/src/routes/oauth2/templates.ts)
- [packages/server/src/services/assistants/index.ts](packages/server/src/services/assistants/index.ts)
- [packages/server/src/services/export-import/index.ts](packages/server/src/services/export-import/index.ts)
- [packages/server/src/services/tools/index.ts](packages/server/src/services/tools/index.ts)
- [packages/server/src/services/variables/index.ts](packages/server/src/services/variables/index.ts)
- [packages/server/src/utils/logger.ts](packages/server/src/utils/logger.ts)
- [packages/ui/src/api/exportimport.js](packages/ui/src/api/exportimport.js)
- [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx](packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx)
- [packages/ui/src/ui-component/extended/FollowUpPrompts.jsx](packages/ui/src/ui-component/extended/FollowUpPrompts.jsx)
- [packages/ui/src/ui-component/markdown/Markdown.css](packages/ui/src/ui-component/markdown/Markdown.css)
- [packages/ui/src/utils/exportImport.js](packages/ui/src/utils/exportImport.js)
- [packages/ui/src/views/agentexecutions/NodeExecutionDetails.jsx](packages/ui/src/views/agentexecutions/NodeExecutionDetails.jsx)

</details>



This page documents Flowise's logging and observability infrastructure, including the Winston-based logging system, multi-backend log transports, OpenTelemetry distributed tracing, Prometheus metrics, Grafana dashboards, Datadog integration, and third-party LLM observability platforms.

## Purpose and Scope

Flowise provides comprehensive monitoring, logging, and tracing capabilities across multiple operational layers:
- **Winston Logging**: Structured application logs, errors, and HTTP requests supporting local disk, S3, and GCS storage backends [packages/server/src/utils/logger.ts:1-55]().
- **OpenTelemetry & Datadog**: Distributed tracing via OTLP exporters, supporting custom tracers like `getArizeTracer`, `getPhoenixTracer`, and `getOpikTracer` [packages/components/src/handler.ts:52-184]().
- **Prometheus Metrics & Grafana**: System and application metric collection via the `metrics/` directory configuration [metrics/prometheus/prometheus.config.yml]().
- **LLM Observability**: Integrations with LangSmith, Langfuse, Lunary, Opik, and LangWatch managed via `handler.ts` [packages/components/src/handler.ts:4-32]().

---

## Winston Logging System & Transports

Flowise uses Winston as its primary logging engine, initialized in [packages/server/src/utils/logger.ts](). The system dynamically resolves storage transports based on the configured storage provider.

### Logger Architecture

The `StorageProviderFactory` inspects the environment configuration to supply appropriate log transports for server application logs, error handlers, and request loggers [packages/server/src/utils/logger.ts:11-16]().

```mermaid
graph TB
    subgraph "Logger_Code_Entities"
        MainLogger["logger [packages/server/src/utils/logger.ts:25]"]
        RequestLogger["requestLogger [packages/server/src/utils/logger.ts:49]"]
        AuditLogger["auditLogger [packages/server/src/utils/logger.ts:147]"]
        ProviderFactory["StorageProviderFactory [packages/components/src/storageUtils.ts:12]"]
    end
    
    subgraph "Log_Transports"
        ConsoleTr["transports.Console()"]
        FileTr["DailyRotateFile (Local)"]
        S3Tr["S3StreamLogger (S3)"]
        GCSTr["LoggingWinston (GCS)"]
    end
    
    MainLogger -->|uses| ProviderFactory
    RequestLogger -->|uses| ProviderFactory
    AuditLogger -->|uses| ProviderFactory
    ProviderFactory -->|getProvider| ConsoleTr
    ProviderFactory -->|getProvider| FileTr
    ProviderFactory -->|getProvider| S3Tr
    ProviderFactory -->|getProvider| GCSTr
```

Sources: [packages/server/src/utils/logger.ts:11-55](), [packages/components/src/storageUtils.ts:11-14](), [packages/server/src/utils/logger.ts:147-152]()

### Log Backends and Transports

The logging transports are categorized into server logs, error handlers, rejection handlers, and HTTP requests:
1. **Local Storage**: Default configuration writes files to `config.logging.dir` (defaulting to `.flowise/logs`) [packages/server/src/utils/logger.ts:17-23]().
2. **S3 Storage**: Leverages cloud storage streams via `StorageProviderFactory.getProvider().getLoggerTransports()` [packages/server/src/utils/logger.ts:12]() [packages/components/src/storageUtils.ts:12]().
3. **GCS Storage**: Google Cloud Storage transport loaded dynamically through the storage provider abstraction [packages/server/src/utils/logger.ts:12]().

Sources: [packages/server/src/utils/logger.ts:11-47](), [packages/components/src/storageUtils.ts:11-14]()

---

## Request Logging & Sanitization

HTTP request tracing is handled by `expressRequestLogger` middleware, which intercepts calls and applies metadata filtering [packages/server/src/utils/logger.ts:92-145]().

### Request Logging Flow

```mermaid
sequenceDiagram
    participant Client as "Client Request"
    participant Middleware as "expressRequestLogger [packages/server/src/utils/logger.ts:92]"
    participant Sanitizer as "sanitizeObject() [packages/server/src/utils/logger.ts:73]"
    participant Logger as "requestLogger [packages/server/src/utils/logger.ts:49]"
    
    Client->>Middleware: HTTP Request (/api/v1/...)
    Note over Middleware: Skip unwanted URLs (/ping, icons)
    
    alt Debug Level Enabled
        Middleware->>Sanitizer: sanitizeObject(req.body)
        Sanitizer-->>Middleware: Masked body & headers
    end
    
    alt Method == GET
        Middleware->>Logger: logger.http(method, url)
    else Method != GET
        Middleware->>Logger: logger.info(method, url)
    end
    
    Middleware->>Client: next()
```

Sources: [packages/server/src/utils/logger.ts:92-145]()

### Sanitization Rules

To prevent leaking sensitive information, `sanitizeObject` checks against user-defined environment variables:
- **Body & Header Sanitization**: Fields specified in `LOG_SANITIZE_BODY_FIELDS` and `LOG_SANITIZE_HEADER_FIELDS` have their values replaced with `********` [packages/server/src/utils/logger.ts:57-71]().
- **Email Masking**: Strings containing email patterns are automatically scrubbed [packages/server/src/utils/logger.ts:82-86]().

Sources: [packages/server/src/utils/logger.ts:57-90]()

---

## OpenTelemetry & Tracing Exporters

Flowise supports distributed tracing via OpenTelemetry implementations located in [packages/components/src/handler.ts](). 

### Tracer Initialization Architecture

```mermaid
graph TD
    subgraph "Tracing_Handlers [packages/components/src/handler.ts]"
        ArizeFn["getArizeTracer() [packages/components/src/handler.ts:52]"]
        PhoenixFn["getPhoenixTracer() [packages/components/src/handler.ts:95]"]
        OpikFn["getOpikTracer() [packages/components/src/handler.ts:150]"]
    end
    
    subgraph "OTel_SDK_Components"
        TracerProvider["NodeTracerProvider [packages/components/src/handler.ts:62]"]
        SpanProcessor["SimpleSpanProcessor [packages/components/src/handler.ts:70]"]
        GrpcExporter["GrpcOTLPTraceExporter [packages/components/src/handler.ts:58]"]
        ProtoExporter["ProtoOTLPTraceExporter [packages/components/src/handler.ts:113]"]
        LangChainInst["LangChainInstrumentation [packages/components/src/handler.ts:75]"]
    end
    
    ArizeFn --> TracerProvider
    PhoenixFn --> TracerProvider
    OpikFn --> TracerProvider
    
    TracerProvider --> SpanProcessor
    SpanProcessor --> GrpcExporter
    SpanProcessor --> ProtoExporter
    LangChainInst -->|manuallyInstrument| TracerProvider
```

Sources: [packages/components/src/handler.ts:52-184]()

- **Arize Phoenix / Datadog / OTLP**: Configured via gRPC or Protocol Buffers OTLP exporters (`GrpcOTLPTraceExporter`, `ProtoOTLPTraceExporter`), injecting custom headers and metadata such as API keys, workspace names, and project identifiers [packages/components/src/handler.ts:52-162]().
- **Instrumentation**: Automatically binds to LangChain callback managers using `LangChainInstrumentation` from `@arizeai/openinference-instrumentation-langchain` [packages/components/src/handler.ts:9-75]().

Sources: [packages/components/src/handler.ts:1-184]()

---

## Prometheus Metrics & Grafana Dashboards

Metrics collection is set up to feed time-series data into Prometheus and visualize execution counters, API latencies, and node statuses.

### Prometheus Configuration

Prometheus scrapes Flowise metrics endpoints using configuration defined in [metrics/prometheus/prometheus.config.yml](). 

| Metric Category | Target Component | Description |
|-----------------|------------------|-------------|
| **HTTP Request Metrics** | Express Server | Tracks request latency, error counts, and throughput. |
| **Execution Counters** | `metricsProvider` | Tracks successful vs failed chatflows, agentflows, and tool creations [packages/server/src/services/tools/index.ts:27](). |
| **System Resources** | Node.js Runtime | CPU usage, memory heap allocation, and event loop lag. |

Sources: [metrics/prometheus/prometheus.config.yml]()

---

## LLM Observability Integrations

Flowise integrates directly with major LLM observability frameworks inside [packages/components/src/handler.ts]() by configuring native SDK callbacks.

### Supported Observability Platforms

| Platform | Integration Class / SDK | Key References |
|----------|-------------------------|----------------|
| **LangSmith** | `LangsmithClient`, `RunTree` | [packages/components/src/handler.ts:4, 7]() |
| **Langfuse** | `CallbackHandler` (`langfuse-langchain`), `Langfuse` SDK | [packages/components/src/handler.ts:5, 8]() |
| **Lunary** | `LunaryHandler` | [packages/components/src/handler.ts:6, 25]() |
| **Opik** | Custom OTel Exporter (`getOpikTracer`) | [packages/components/src/handler.ts:150-184]() |
| **LangWatch** | `LangWatch` SDK | [packages/components/src/handler.ts:32]() |

Sources: [packages/components/src/handler.ts:4-32]()

---

## Evaluation Tracing

For specialized evaluation pipelines and benchmarking, Flowise includes execution trace utilities:
- `EvaluationRunTracer`: Traces standard evaluation runs across dataset items [packages/components/src/handler.ts:29]().
- `EvaluationRunTracerLlama`: Specialized tracer for LlamaIndex evaluation runs [packages/components/src/handler.ts:30]().

Sources: [packages/components/src/handler.ts:29-30]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/evaluation/EvaluationRunner.ts](packages/components/evaluation/EvaluationRunner.ts)
- [packages/server/src/Interface.Evaluation.ts](packages/server/src/Interface.Evaluation.ts)
- [packages/server/src/controllers/apikey/index.ts](packages/server/src/controllers/apikey/index.ts)
- [packages/server/src/controllers/dataset/index.ts](packages/server/src/controllers/dataset/index.ts)
- [packages/server/src/controllers/evaluations/index.ts](packages/server/src/controllers/evaluations/index.ts)
- [packages/server/src/controllers/evaluators/index.ts](packages/server/src/controllers/evaluators/index.ts)
- [packages/server/src/database/entities/ApiKey.ts](packages/server/src/database/entities/ApiKey.ts)
- [packages/server/src/services/apikey/index.ts](packages/server/src/services/apikey/index.ts)
- [packages/server/src/services/dataset/index.ts](packages/server/src/services/dataset/index.ts)
- [packages/server/src/services/evaluations/CostCalculator.ts](packages/server/src/services/evaluations/CostCalculator.ts)
- [packages/server/src/services/evaluations/EvaluatorRunner.ts](packages/server/src/services/evaluations/EvaluatorRunner.ts)
- [packages/server/src/services/evaluations/index.ts](packages/server/src/services/evaluations/index.ts)
- [packages/server/src/services/evaluator/index.ts](packages/server/src/services/evaluator/index.ts)
- [packages/server/src/utils/stripProtectedFields.ts](packages/server/src/utils/stripProtectedFields.ts)
- [packages/server/src/utils/validateKey.ts](packages/server/src/utils/validateKey.ts)
- [packages/ui/src/views/apikey/index.jsx](packages/ui/src/views/apikey/index.jsx)
- [packages/ui/src/views/evaluations/CreateEvaluationDialog.jsx](packages/ui/src/views/evaluations/CreateEvaluationDialog.jsx)
- [packages/ui/src/views/evaluations/EvalsResultDialog.jsx](packages/ui/src/views/evaluations/EvalsResultDialog.jsx)
- [packages/ui/src/views/evaluations/EvaluationResult.jsx](packages/ui/src/views/evaluations/EvaluationResult.jsx)
- [packages/ui/src/views/evaluations/EvaluationResultSideDrawer.jsx](packages/ui/src/views/evaluations/EvaluationResultSideDrawer.jsx)
- [packages/ui/src/views/evaluations/index.jsx](packages/ui/src/views/evaluations/index.jsx)

</details>



The purpose and scope of this document is to comprehensively detail the Evaluation Framework in Flowise. This includes automated regression testing, datasets management, heuristic and LLM-based evaluators, token/cost computation, tracing, and the associated UI layers.

## Core Architecture

The evaluation lifecycle is managed by the `EvaluationRunner` which orchestrates execution across multiple chatflows and dataset rows.

### EvaluationRunner
The `EvaluationRunner` is the primary execution engine. It iterates through dataset rows, sends questions to the prediction API, and collects metrics such as latency and token usage.

- **Metric Collection**: It uses a static `metrics` Map to store execution metadata keyed by a unique request ID `[packages/components/evaluation/EvaluationRunner.ts:8-8]()`.
- **Execution Flow**: For each row in a dataset, it triggers an HTTP POST request to `/api/v1/prediction/:chatflowId` with a special header `X-Flowise-Evaluation: true` `[packages/components/evaluation/EvaluationRunner.ts:127-139]()`.
- **Cost Integration**: After execution, it retrieves token usage from `agentFlowExecutedData` and calculates costs using the `CostCalculator` `[packages/components/evaluation/EvaluationRunner.ts:146-167]()`.
- **Cleanup**: Metrics are retrieved and then purged from the static map via `getAndDeleteMetrics` to prevent memory leaks `[packages/components/evaluation/EvaluationRunner.ts:29-69]()`.

Sources: `[packages/components/evaluation/EvaluationRunner.ts:8-69]`, `[packages/components/evaluation/EvaluationRunner.ts:127-167]()`

### EvaluatorRunner
The `EvaluatorRunner` handles the logic for "Simple Evaluators" (non-LLM). It processes the `actualOutput` against defined criteria.

- **Numeric Evaluators**: Compares metrics like `responseLength` or latency against thresholds using operators like `Greater Than` or `Less Than` `[packages/server/src/services/evaluations/EvaluatorRunner.ts:53-67]()`.
- **JSON Evaluators**: Validates if the output is a valid JSON string (`IsValidJSON`, `IsNotValidJSON`) `[packages/server/src/services/evaluations/EvaluatorRunner.ts:68-89]()`.
- **Text Evaluators**: Performs string matching including `StartsWith`, `ContainsAny`, `ContainsAll`, and their inverse operations `[packages/server/src/services/evaluations/EvaluatorRunner.ts:90-162]()`.

Sources: `[packages/server/src/services/evaluations/EvaluatorRunner.ts:53-162]()`

### EvaluationRunTracer
The `EvaluationRunTracer` is a LangChain-compatible callback handler that captures granular metrics during the execution of a flow.

- **Token Counting**: It uses `tiktoken` to estimate token counts for providers that do not return usage metadata. It falls back to the `cl100k_base` encoding for non-OpenAI models `[packages/components/evaluation/EvaluationRunTracer.ts:108-131]()`.
- **Provider Detection**: It normalizes provider names (e.g., mapping `BedrockChat` to `awsChatBedrock`) to ensure consistent cost lookups `[packages/components/evaluation/EvaluationRunTracer.ts:67-78]()`.
- **Latency Tracking**: It calculates elapsed time for each run type (chain, tool, llm) and stores them as metrics `[packages/components/evaluation/EvaluationRunTracer.ts:137-144]()`.

Sources: `[packages/components/evaluation/EvaluationRunTracer.ts:67-144]()`

### Cost Calculation
The `CostCalculator` utility transforms raw token counts into monetary values based on model-specific pricing.

- **Logic**: It checks for `cost_values` in the metric object. If `total_price` is provided (for flat-rate models), it uses that; otherwise, it calculates based on `input_cost` and `output_cost` per 1000 tokens `[packages/server/src/services/evaluations/CostCalculator.ts:28-44]()`.
- **Formatting**: Costs below $0.01 are displayed as `$ <0.01` via the `formatCost` function to ensure UI readability `[packages/server/src/services/evaluations/CostCalculator.ts:52-57]()`.

Sources: `[packages/server/src/services/evaluations/CostCalculator.ts:28-57]()`

### Data Flow: Evaluation Execution

The following diagram illustrates the interaction between the UI, the Server Service, and the Component-level Runners.

| Entity | Role |
| --- | --- |
| `CreateEvaluationDialog` | React component for the main evaluation setup view. |
| `evaluationsService` | Server-side service managing DB persistence and runner invocation. |
| `EvaluationRunner` | Component-level class that performs the actual HTTP requests to the flow. |
| `EvaluatorRunner` | Logic for heuristic-based pass/fail grading. |

**Evaluation Execution Sequence**

```mermaid
sequenceDiagram
    participant UI as "CreateEvaluationDialog [ui]"
    participant SVC as "evaluationsService [server]"
    participant ER as "EvaluationRunner [components]"
    participant API as "Prediction API [/api/v1/prediction]"
    participant DB as "TypeORM (Evaluation/Run)"

    UI->>SVC: "createEvaluation(body)"
    SVC->>DB: "Save Evaluation (Status: PENDING)"
    SVC->>ER: "runEvaluations(data)"
    loop "For each Dataset Row"
        ER->>API: "POST /api/v1/prediction/:id"
        API-->>ER: "Return AI Response + Metadata"
        ER->>ER: "addMetrics(uuid, tokens/latency)"
    end
    ER-->>SVC: "Return Results"
    SVC->>SVC: "runAdditionalEvaluators()"
    SVC->>DB: "Save EvaluationRun & Update Status"
```
Sources: `[packages/server/src/services/evaluations/index.ts:65-118]()`, `[packages/components/evaluation/EvaluationRunner.ts:89-118]()`, `[packages/server/src/services/evaluations/EvaluatorRunner.ts:13-30]()`.

## User Interface Components

The evaluation UI is divided into configuration, monitoring, and detailed result analysis.

### CreateEvaluationDialog
A multi-step stepper component used to initiate new runs.
- **Step 1: Datasets**: Selection of Chatflows/Agentflows and the Dataset to test against `[packages/ui/src/views/evaluations/CreateEvaluationDialog.jsx:136-137]()`.
- **Step 2: Evaluators**: Selection of simple heuristic evaluators (e.g., "Contains All") `[packages/ui/src/views/evaluations/CreateEvaluationDialog.jsx:79-81]()`.
- **Step 3: LLM Graded Metrics**: Configuration for LLM-based grading, including model selection and credentials `[packages/ui/src/views/evaluations/CreateEvaluationDialog.jsx:92-105]()`.

### EvaluationResult & SideDrawer
The results are displayed in a tabular format with expandable details.
- **EvaluationResult**: Displays high-level metrics (Latency, Tokens, Cost) and charts `[packages/ui/src/views/evaluations/EvaluationResult.jsx:91-100]()`.
- **EvaluationResultSideDrawer**: Provides a deep dive into a specific row's performance. It displays the specific AI output for each flow compared in the evaluation, along with specific error chips if the execution failed `[packages/ui/src/views/evaluations/EvaluationResultSideDrawer.jsx:94-143]()`.
- **EvalsResultDialog**: A full-screen view for side-by-side comparison of multiple flows across the entire dataset `[packages/ui/src/views/evaluations/EvalsResultDialog.jsx:64-117]()`.

## Technical Implementation Details

### Integration with Chatflow Execution
Evaluations execute the actual flow endpoints to ensure environmental fidelity.

- **Identification**: The `X-Flowise-Evaluation` header signals the server that this request is part of an evaluation `[packages/components/evaluation/EvaluationRunner.ts:127-128]()`.
- **Tracing**: Each row execution is assigned a unique `evaluationRunId` (UUID) passed in the request body, which allows the `EvaluationRunner` to correlate asynchronous metrics back to the specific test case `[packages/components/evaluation/EvaluationRunner.ts:123-139]()`.
- **Model Configs**: During execution, the system can extract model configurations (e.g., provider, model name) to ensure costs are calculated against the correct pricing tier `[packages/components/evaluation/EvaluationRunner.ts:153-167]()`.

### Entity Space Mapping

The following diagram maps UI concepts to the underlying Code Entities and Database Models.

```mermaid
graph TD
    subgraph "Natural Language / UI Space"
        CED["CreateEvaluationDialog"]
        EVR["EvaluationResult"]
        ERSD["EvaluationResultSideDrawer"]
    end

    subgraph "Code Entity Space"
        ES["evaluationsService (packages/server/src/services/evaluations/index.ts)"]
        ER["EvaluationRunner (packages/components/evaluation/EvaluationRunner.ts)"]
        ERT["EvaluationRunTracer (packages/components/evaluation/EvaluationRunTracer.ts)"]
        CC["CostCalculator (packages/server/src/services/evaluations/CostCalculator.ts)"]
        EVRR["EvaluatorRunner (packages/server/src/services/evaluations/EvaluatorRunner.ts)"]
        DS["datasetService (packages/server/src/services/dataset/index.ts)"]
    end

    subgraph "Database Space (TypeORM Entities)"
        E_TBL[("Evaluation (packages/server/src/database/entities/Evaluation.ts)")]
        ER_TBL[("EvaluationRun (packages/server/src/database/entities/EvaluationRun.ts)")]
        DR_TBL[("DatasetRow (packages/server/src/database/entities/DatasetRow.ts)")]
        EV_TBL[("Evaluator (packages/server/src/database/entities/Evaluator.ts)")]
    end

    CED -- "Triggers createEvaluation()" --> ES
    ES -- "Instantiates" --> ER
    ER -- "Uses for LangChain events" --> ERT
    ER -- "Invokes calculateCost()" --> CC
    ES -- "Invokes runAdditionalEvaluators()" --> EVRR
    ES -- "Fetches Dataset via" --> DS
    ES -- "Saves to" --> E_TBL
    ES -- "Saves to" --> ER_TBL
    EVR -- "Fetches from" --> E_TBL
    ERSD -- "Fetches from" --> ER_TBL
    DS -- "Reads from" --> DR_TBL
    EVRR -- "Fetches criteria from" --> EV_TBL
```
Sources: `[packages/server/src/services/evaluations/index.ts:1-22]()`, `[packages/server/src/services/evaluations/CostCalculator.ts:6-20]()`, `[packages/server/src/services/evaluations/EvaluatorRunner.ts:13-25]()`, `[packages/components/evaluation/EvaluationRunner.ts:7-15]()`, `[packages/components/evaluation/EvaluationRunTracer.ts:6-15]()`.

### Evaluator Types Table

| Type | Operators | Usage |
| --- | --- | --- |
| **Text** | `StartsWith`, `ContainsAny`, `DoesNotContainAll` | Validating keywords or specific phrases in the LLM response `[packages/server/src/services/evaluations/EvaluatorRunner.ts:90-162]()`. |
| **JSON** | `IsValidJSON`, `IsNotValidJSON` | Ensuring structured output formats are maintained `[packages/server/src/services/evaluations/EvaluatorRunner.ts:68-89]()`. |
| **Numeric** | `Greater Than`, `Less Than`, `Equal` | Benchmarking latency (ms) or response length (characters) `[packages/server/src/services/evaluations/EvaluatorRunner.ts:53-67]()`. |

Sources: `[packages/server/src/services/evaluations/EvaluatorRunner.ts:53-162]()`

---

# Page: Marketplace & Export/Import

# Marketplace & Export/Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/marketplaces/chatflows/Context Chat Engine.json](packages/server/marketplaces/chatflows/Context Chat Engine.json)
- [packages/server/marketplaces/chatflows/Conversational Retrieval QA Chain.json](packages/server/marketplaces/chatflows/Conversational Retrieval QA Chain.json)
- [packages/server/marketplaces/chatflows/Local QnA.json](packages/server/marketplaces/chatflows/Local QnA.json)

</details>



This section covers the mechanisms for distributing, moving, and managing data within Flowise. This includes the Marketplace for pre-built templates, the Export/Import system for workspace portability, and the Document Store for centralized vector data management.

## System Overview

Flowise provides a robust set of features to handle the lifecycle of chatflows and related entities. While the canvas allows for manual creation, these systems enable users to leverage community knowledge, migrate between environments, and manage large-scale document ingestion.

### High-Level Interaction Diagram

The following diagram illustrates how the Marketplace, Export/Import service (`exportImportService`), and Document Store (`documentStoreService`) interact with core database entities (`databaseEntities`).

"Marketplace & Data Management Flow"
```mermaid
graph TD
    subgraph "Marketplace_Space"
        MP_JSON["JSON Templates"] -- "Import" --> CF_ENTITY["ChatFlow Entity"]
    end

    subgraph "Export_Import_Space"
        UI_EXP["ProfileSection UI"] -- "Trigger" --> EXP_SRV["exportImportService"]
        EXP_SRV -- "Fetch/Save" --> DB_ENTITIES["databaseEntities"]
        DB_ENTITIES -- "Serialize" --> EXP_JSON["ExportData.json"]
    end

    subgraph "Document_Store_Space"
        DS_UI["DocumentStoreDetail UI"] -- "Configure" --> DS_SRV["documentStoreService"]
        DS_SRV -- "Load/Split" --> DS_CHUNKS["DocumentStoreFileChunk"]
        DS_CHUNKS -- "Upsert" --> VS_PROV["Vector Store Providers"]
    end

    CF_ENTITY --> DB_ENTITIES["databaseEntities"]
    DB_ENTITIES --> DS_SRV["documentStoreService"]
```
Sources: [packages/server/src/services/export-import/index.ts:48-64](), [packages/server/src/services/documentstore/index.ts:110-113](), [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx:57-71](), [packages/server/src/utils/index.ts:51-51]()

---

## Marketplace & Template Flows

The Marketplace serves as a repository of pre-configured chatflow templates. These templates demonstrate best practices for various use cases like RAG (Retrieval Augmented Generation), SQL agents, and conversational chains.

*   **Storage**: Templates are stored as static JSON files within the server package (e.g., `packages/server/marketplaces/`).
*   **Preview**: Users can preview the node structure and configuration before importing using the `MarketplaceCanvas` component.
*   **Import**: Importing a template creates a new `ChatFlow` entity in the user's workspace, duplicating the node logic and layout defined in the JSON file.

For details on template structure and the marketplace UI, see [Marketplace & Template Flows](#11.1).

**Key Components:**
*   `MarketplaceTable`: UI component for listing available templates.
*   `MarketplaceCanvas`: Specialized canvas component for viewing template structures.
*   `marketplacesService`: Server-side logic for retrieving templates and custom templates [packages/server/src/services/export-import/index.ts:26-26]().

Sources: [packages/server/src/services/export-import/index.ts:135-135]()

---

## Document Store

The Document Store is a centralized feature for managing unstructured data. Unlike standard RAG flows where loaders are tied to a specific chatflow, the Document Store allows for persistent document management that can be reused across multiple flows.

*   **Workflow**: Loaders (e.g., `pdfFile`, `docxFile`) ingest data [packages/server/src/Interface.DocumentStore.ts:197-208](), which is then processed by Text Splitters into chunks.
*   **Persistence**: Chunks are stored in the `DocumentStoreFileChunk` entity [packages/server/src/Interface.DocumentStore.ts:34-41]() before being pushed to a Vector Store.
*   **Status Management**: Stores transition through states like `EMPTY_SYNC`, `SYNCING`, `STALE`, and `UPSERTED` [packages/server/src/Interface.DocumentStore.ts:9-17]().

For details on the document store lifecycle and vector integration, see [Document Store](#11.2).

**Code Reference:**
*   `documentStoreService`: Core logic for CRUD and document processing [packages/server/src/services/documentstore/index.ts:60-108]().
*   `DocumentStoreDTO`: Data transfer object for store configuration and entity conversion [packages/server/src/Interface.DocumentStore.ts:228-248]().
*   `documentStoreController`: Express controller handling API requests for stores and chunks [packages/server/src/controllers/documentstore/index.ts:11-43]().

"Document Store Entity Mapping"
```mermaid
classDiagram
    class DocumentStore {
        +String id
        +String name
        +String loaders
        +String vectorStoreConfig
        +DocumentStoreStatus status
    }
    class DocumentStoreFileChunk {
        +String id
        +String docId
        +String storeId
        +String pageContent
        +String metadata
    }
    class DocumentStoreService {
        +createDocumentStore()
        +deleteLoaderFromDocumentStore()
        +getDocumentStoreFileChunks()
    }
    DocumentStore "1" --> "*" DocumentStoreFileChunk : "contains"
    DocumentStoreService ..> DocumentStore : "manages"
```
Sources: [packages/server/src/services/documentstore/index.ts:110-113](), [packages/server/src/Interface.DocumentStore.ts:19-32](), [packages/server/src/Interface.DocumentStore.ts:34-41]()

---

## Export & Import

Flowise supports full workspace portability through the `exportImportService`. This allows users to backup their entire environment or migrate specific assets between local and production instances.

*   **Scope**: Supports `ChatFlow`, `AgentFlow`, `Assistant`, `Tool`, `Variable`, and `DocumentStore` entities [packages/server/src/services/export-import/index.ts:48-64]().
*   **Mechanism**: The system generates a single `ExportData.json` containing serialized versions of database entities [packages/server/src/services/export-import/index.ts:93-94]().
*   **Selective Export**: The UI allows users to select specific categories of data to include in the export bundle [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx:57-71]().

For details on the export utility and API endpoints, see [Export & Import](#11.3).

**Code Reference:**
*   `exportImportService`: Handles the aggregation and parsing of workspace data [packages/server/src/services/export-import/index.ts:94-135]().
*   `ExportInput`: Type definition for selecting which entities to export [packages/server/src/services/export-import/index.ts:32-46]().
*   `exportData` (UI): Utility function to sanitize data before export [packages/ui/src/utils/exportImport.js:108-130]().

"Export Service Logic"
```mermaid
graph LR
    subgraph "UI_Layer"
        UI["ProfileSection.jsx"] -- "onExport(selectedData)" --> U_UTIL["exportImport.js"]
    end
    subgraph "Service_Layer"
        U_UTIL -- "POST /api/v1/export" --> S["exportData()"]
        S --> CFS["chatflowService"]
        S --> TS["toolsService"]
        S --> DSS["documentStoreService"]
        S --> VS["variableService"]
    end
    subgraph "Output"
        CFS & TS & DSS & VS --> JSON["ExportData.json"]
    end
```
Sources: [packages/server/src/services/export-import/index.ts:94-135](), [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx:153-163](), [packages/ui/src/utils/exportImport.js:108-130]()

---

## Child Pages

| Page | Description |
| --- | --- |
| [Marketplace & Template Flows](#11.1) | Detailed guide on pre-built templates and the marketplace UI. |
| [Document Store](#11.2) | Technical deep-dive into document ingestion, chunking, and vector storage. |
| [Export & Import](#11.3) | Guide on the export/import service, data serialization, and workspace sharing. |

---

# Page: Marketplace & Template Flows

# Marketplace & Template Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/chatmodels/AzureChatOpenAI/AzureChatOpenAI_LlamaIndex.ts](packages/components/nodes/chatmodels/AzureChatOpenAI/AzureChatOpenAI_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/ChatAnthropic/ChatAnthropic_LlamaIndex.ts](packages/components/nodes/chatmodels/ChatAnthropic/ChatAnthropic_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI_LlamaIndex.ts](packages/components/nodes/chatmodels/ChatOpenAI/ChatOpenAI_LlamaIndex.ts)
- [packages/components/nodes/embeddings/OpenAIEmbedding/OpenAIEmbedding_LlamaIndex.ts](packages/components/nodes/embeddings/OpenAIEmbedding/OpenAIEmbedding_LlamaIndex.ts)
- [packages/components/nodes/engine/ChatEngine/ContextChatEngine.ts](packages/components/nodes/engine/ChatEngine/ContextChatEngine.ts)
- [packages/components/nodes/engine/ChatEngine/SimpleChatEngine.ts](packages/components/nodes/engine/ChatEngine/SimpleChatEngine.ts)
- [packages/components/nodes/engine/QueryEngine/QueryEngine.ts](packages/components/nodes/engine/QueryEngine/QueryEngine.ts)
- [packages/components/nodes/engine/SubQuestionQueryEngine/SubQuestionQueryEngine.ts](packages/components/nodes/engine/SubQuestionQueryEngine/SubQuestionQueryEngine.ts)
- [packages/components/nodes/engine/SubQuestionQueryEngine/subQueryEngine.svg](packages/components/nodes/engine/SubQuestionQueryEngine/subQueryEngine.svg)
- [packages/components/nodes/tools/QueryEngineTool/QueryEngineTool.ts](packages/components/nodes/tools/QueryEngineTool/QueryEngineTool.ts)
- [packages/components/nodes/tools/QueryEngineTool/queryEngineTool.svg](packages/components/nodes/tools/QueryEngineTool/queryEngineTool.svg)
- [packages/components/nodes/vectorstores/Faiss/Faiss.ts](packages/components/nodes/vectorstores/Faiss/Faiss.ts)
- [packages/components/nodes/vectorstores/Pinecone/Pinecone_LlamaIndex.ts](packages/components/nodes/vectorstores/Pinecone/Pinecone_LlamaIndex.ts)
- [packages/components/nodes/vectorstores/SimpleStore/SimpleStore.ts](packages/components/nodes/vectorstores/SimpleStore/SimpleStore.ts)
- [packages/server/marketplaces/chatflows/Context Chat Engine.json](packages/server/marketplaces/chatflows/Context Chat Engine.json)
- [packages/server/marketplaces/chatflows/Conversational Retrieval QA Chain.json](packages/server/marketplaces/chatflows/Conversational Retrieval QA Chain.json)
- [packages/server/marketplaces/chatflows/Local QnA.json](packages/server/marketplaces/chatflows/Local QnA.json)
- [packages/server/marketplaces/chatflows/Query Engine.json](packages/server/marketplaces/chatflows/Query Engine.json)
- [packages/server/marketplaces/chatflows/SubQuestion Query Engine.json](packages/server/marketplaces/chatflows/SubQuestion Query Engine.json)

</details>



The Marketplace system in Flowise provides users with a repository of pre-built, production-ready chatflow and agentflow templates. These templates serve as starting points for common AI use cases, such as Documents Q&A (RAG), local LLM interaction via Ollama, and complex query engines.

## Template Storage & Structure

Marketplace templates are stored as static JSON files within the server package. Each JSON file represents a serialized version of a Flowise graph, including node positions, internal parameters, and connection metadata.

- **Storage Location**: Templates are organized by type in `packages/server/marketplaces/`.
- **Chatflows**: Found in `packages/server/marketplaces/chatflows/`. Notable examples include:
    - `Conversational Retrieval QA Chain.json`: A RAG template using Mistral and FAISS [packages/server/marketplaces/chatflows/Conversational Retrieval QA Chain.json:1-5]().
    - `Local QnA.json`: A template utilizing Ollama and local embeddings [packages/server/marketplaces/chatflows/Local QnA.json:1-5]().
    - `Query Engine.json`: A stateless LlamaIndex-based engine [packages/server/marketplaces/chatflows/Query Engine.json:1-5]().
- **Metadata**: Each template contains a `description`, `usecases`, `framework` (e.g., Langchain, LlamaIndex), and the `nodes` array defining the visual graph [packages/server/marketplaces/chatflows/Conversational Retrieval QA Chain.json:2-5]().

### Marketplace Data Flow

The following diagram illustrates how templates move from the server's filesystem to the user's workspace via the API.

**Template Import Sequence**
```mermaid
sequenceDiagram
    participant User as "MarketplaceUIComponent"
    participant MktAPI as "marketplacesApi"
    participant Server as "MarketplaceService"
    participant DB as "ChatFlowTable"

    User->>MktAPI: "getAllTemplatesFromMarketplaces()"
    MktAPI->>Server: "GET /api/v1/marketplaces/templates"
    Server-->>User: "Returns JSON list of templates"
    User->>User: "Select Template (MarketplaceCanvas Preview)"
    User->>MktAPI: "Import Template"
    MktAPI->>Server: "POST /api/v1/chatflows (with template JSON)"
    Server->>DB: "INSERT INTO chat_flow (flowData, name)"
    DB-->>User: "Redirect to /canvas/:id"
```
Sources: [packages/ui/src/views/marketplaces/index.jsx:94](), [packages/ui/src/views/marketplaces/index.jsx:77-80]()

## UI Components

The Marketplace is managed through a dedicated view (`Marketplace`) that supports both built-in templates and custom templates shared within a workspace.

### MarketplaceTable & ItemCard
The main landing page for the marketplace (`packages/ui/src/views/marketplaces/index.jsx`) uses a toggleable view system [packages/ui/src/views/marketplaces/index.jsx:96]():
- **Card View**: Uses `ItemCard` to display templates. It dynamically resolves icons for the nodes contained within the template to provide a visual summary [packages/ui/src/ui-component/cards/ItemCard.jsx:34-40](). For `Agentflow` templates, it specifically maps `AGENTFLOW_ICONS` [packages/ui/src/views/agentflows/index.jsx:157-160]().
- **List View**: Uses `MarketplaceTable` for a dense, sortable representation of available flows [packages/ui/src/views/marketplaces/index.jsx:37]().

### Marketplace Filtering & Search
The UI implements a multi-criteria filtering system to help users find specific templates:
- **Badge Filter**: Filter by "POPULAR" or "NEW" [packages/ui/src/views/marketplaces/index.jsx:63]().
- **Type Filter**: Filter by "Chatflow", "AgentflowV2", or "Tool" [packages/ui/src/views/marketplaces/index.jsx:64]().
- **Framework Filter**: Filter by "Langchain" or "LlamaIndex" [packages/ui/src/views/marketplaces/index.jsx:65]().
- **Usecase Filter**: Dynamic filtering based on the `usecases` array defined in the JSON files [packages/ui/src/views/marketplaces/index.jsx:87-90]().

Sources: [packages/ui/src/views/marketplaces/index.jsx:155-200](), [packages/ui/src/ui-component/cards/ItemCard.jsx:110-135]()

## Import & Export Mechanism

The transition from a Marketplace template to a functional user workspace involves stripping sensitive data and re-mapping credentials.

### Exporting as Template
Users can export their own chatflows as templates via the `FlowListMenu` [packages/ui/src/ui-component/button/FlowListMenu.jsx:145-151]().
- **Utility**: The `generateExportFlowData` function is used to prepare the JSON by removing local identifiers [packages/ui/src/ui-component/button/FlowListMenu.jsx:34]().
- **Dialog**: This triggers the `ExportAsTemplateDialog` [packages/ui/src/ui-component/button/FlowListMenu.jsx:39]().

### Importing into Workspace
When a marketplace template is imported:
1. The UI fetches the JSON and loads it into the canvas.
2. **Credential Sanitization**: Marketplace templates do not contain API keys. They define `credentialNames` (e.g., `openAIApi`) which prompt the user to "Connect Credential" in their own environment [packages/server/marketplaces/chatflows/Conversational Retrieval QA Chain.json:26-31]().
3. **Node Initialization**: Upon import, nodes like `conversationalRetrievalQAChain` are instantiated with the template's default parameters [packages/server/marketplaces/chatflows/Local QnA.json:88-92]().

**Entity Relationship: Marketplace to Workspace**
```mermaid
erDiagram
    MARKETPLACE_JSON ||--o{ ChatFlow : "imported_to"
    ChatFlow ||--o{ ChatMessage : "logs"
    ChatFlow }o--o{ Credential : "references"
    
    MARKETPLACE_JSON {
        string description
        array usecases
        array nodes
        string framework
    }
    ChatFlow {
        uuid id
        string name
        json flowData
        string type
    }
    Credential {
        uuid id
        string name
        string credentialName
    }
```
Sources: [packages/server/marketplaces/chatflows/Conversational Retrieval QA Chain.json:1-31](), [packages/ui/src/views/chatflows/index.jsx:108-115](), [packages/ui/src/ui-component/button/FlowListMenu.jsx:180-186]()

## Custom Templates
Flowise supports "Custom Templates," which are user-created flows marked for reuse across the organization.
- **Sharing**: Users can share custom templates using the `ShareWithWorkspaceDialog` [packages/ui/src/views/marketplaces/index.jsx:45]().
- **Discovery**: The frontend calls `marketplacesApi.getAllCustomTemplates` to populate the custom templates tab [packages/ui/src/views/marketplaces/index.jsx:102]().
- **Management**: The `Marketplace` component manages the active tab state (Built-in vs Custom) and triggers the appropriate API requests [packages/ui/src/views/marketplaces/index.jsx:143-148]().

Sources: [packages/ui/src/views/marketplaces/index.jsx:117-131](), [packages/ui/src/views/marketplaces/index.jsx:143-148]()

---

# Page: Document Store

# Document Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api-documentation/src/yml/swagger.yml](packages/api-documentation/src/yml/swagger.yml)
- [packages/server/src/Interface.DocumentStore.ts](packages/server/src/Interface.DocumentStore.ts)
- [packages/server/src/controllers/documentstore/index.ts](packages/server/src/controllers/documentstore/index.ts)
- [packages/server/src/routes/documentstore/index.ts](packages/server/src/routes/documentstore/index.ts)
- [packages/server/src/services/documentstore/index.ts](packages/server/src/services/documentstore/index.ts)
- [packages/ui/src/api/documentstore.js](packages/ui/src/api/documentstore.js)
- [packages/ui/src/ui-component/cards/DocumentStoreCard.jsx](packages/ui/src/ui-component/cards/DocumentStoreCard.jsx)
- [packages/ui/src/ui-component/table/DocumentStoreTable.jsx](packages/ui/src/ui-component/table/DocumentStoreTable.jsx)
- [packages/ui/src/views/docstore/AddDocStoreDialog.jsx](packages/ui/src/views/docstore/AddDocStoreDialog.jsx)
- [packages/ui/src/views/docstore/DeleteDocStoreDialog.jsx](packages/ui/src/views/docstore/DeleteDocStoreDialog.jsx)
- [packages/ui/src/views/docstore/DocStoreAPIDialog.jsx](packages/ui/src/views/docstore/DocStoreAPIDialog.jsx)
- [packages/ui/src/views/docstore/DocumentStoreDetail.jsx](packages/ui/src/views/docstore/DocumentStoreDetail.jsx)
- [packages/ui/src/views/docstore/index.jsx](packages/ui/src/views/docstore/index.jsx)

</details>



The Document Store is a centralized management system for ingestion, processing, and synchronization of documents within Flowise. It allows users to decouple document loading and chunking from the execution of chatflows, providing a persistent repository for processed text chunks and their associated vector store configurations.

## Overview and Purpose

The Document Store serves as a middleware layer between raw data sources (Loaders) and vector databases. It provides:
*   **Persistent Chunk Storage**: Storing text chunks and metadata in the primary database.
*   **Preview & Refinement**: A UI for previewing how splitters will chunk documents before upserting to a vector store.
*   **Vector Store Integration**: Managing the synchronization between stored chunks and external vector databases.
*   **Status Tracking**: Monitoring the synchronization state (e.g., `SYNC`, `STALE`, `UPSERTING`) of documents.

### Data Flow Diagram

The following diagram illustrates the flow of data from a document loader through the Document Store and into a Vector Store.

```mermaid
graph TD
    subgraph "UI Layer [packages/ui/src/views/docstore/]"
        DS_Detail["DocumentStoreDetail.jsx"]
        LCP["LoaderConfigPreviewChunks.jsx"]
        VSC["VectorStoreConfigure.jsx"]
    end

    subgraph "Server Layer [packages/server/src/]"
        Controller["documentStoreController"]
        Service["documentStoreService"]
    end

    subgraph "Persistence Layer [packages/server/src/database/entities/]"
        DB_Store["DocumentStore Entity"]
        DB_Chunks["DocumentStoreFileChunk Entity"]
        VS["External Vector Store"]
    end

    DS_Detail -->|"/api/v1/document-store/store/:id"| Controller
    LCP -->|"/api/v1/document-store/loader/preview"| Controller
    VSC -->|"/api/v1/document-store/vectorstore/insert"| Controller
    
    Controller --> Service
    
    Service -->|Manage Metadata| DB_Store
    Service -->|Store Chunks| DB_Chunks
    Service -->|Upsert Vectors| VS
```
Sources: [packages/server/src/services/documentstore/index.ts:60-80](), [packages/ui/src/views/docstore/DocumentStoreDetail.jsx:127-187](), [packages/server/src/routes/documentstore/index.ts:1-84]()

---

## Technical Implementation

### Interface and Data Structures
The Document Store is governed by `IDocumentStore` and related interfaces defined in `packages/server/src/Interface.DocumentStore.ts`.

| Interface / Class | File | Purpose |
| --- | --- | --- |
| `DocumentStoreStatus` | [packages/server/src/Interface.DocumentStore.ts:9-17]() | Enum for store states: `EMPTY_SYNC`, `SYNC`, `SYNCING`, `STALE`, `NEW`, `UPSERTING`, `UPSERTED`. |
| `IDocumentStore` | [packages/server/src/Interface.DocumentStore.ts:19-32]() | Core interface defining metadata and configuration JSON strings (loaders, vectorStoreConfig, etc). |
| `IDocumentStoreLoader` | [packages/server/src/Interface.DocumentStore.ts:55-70]() | Configuration for specific loaders and splitters attached to a store. |
| `DocumentStoreDTO` | [packages/server/src/Interface.DocumentStore.ts:228-248]() | Data Transfer Object for mapping between API and Database entities. |

Sources: [packages/server/src/Interface.DocumentStore.ts:9-248]()

### Server-Side Components

#### Document Store Service & Controller
The `documentStoreService` in [packages/server/src/services/documentstore/index.ts]() contains the core logic for managing the document lifecycle. Requests are received and validated by `documentStoreController` in [packages/server/src/controllers/documentstore/index.ts]().

*   **`createDocumentStore`**: Initializes a new store entry in the database using the `AppDataSource` repository [packages/server/src/services/documentstore/index.ts:60-80]().
*   **`deleteLoaderFromDocumentStore`**: Removes a loader and its associated chunks from the store, and deletes physical files from storage if applicable [packages/server/src/services/documentstore/index.ts:115-175]().

#### API Routes
The Document Store functionality is exposed via the router configured in [packages/server/src/routes/documentstore/index.ts]().

*   **POST `/loader/preview`**: Triggers a temporary chunking preview via `documentStoreController.previewFileChunks` [packages/server/src/routes/documentstore/index.ts:41]().
*   **POST `/vectorstore/insert`**: Initiates the upsert process to a vector store [packages/server/src/routes/documentstore/index.ts:64]().
*   **GET `/chunks/:storeId/:fileId/:pageNo`**: Retrieves paginated chunks for a specific document [packages/server/src/routes/documentstore/index.ts:61]().

Sources: [packages/server/src/routes/documentstore/index.ts:1-84](), [packages/server/src/controllers/documentstore/index.ts:11-170](), [packages/server/src/services/documentstore/index.ts:60-175]()

---

## UI Components

### DocumentStoreDetail
The main view for an individual Document Store (`/document-stores/:storeId`) implemented in [packages/ui/src/views/docstore/DocumentStoreDetail.jsx](). It lists all loaders (files, web scrapers, etc.) associated with the store and displays their current status [packages/ui/src/views/docstore/DocumentStoreDetail.jsx:127-146](). It allows users to add new loaders via `DocumentLoaderListDialog` [packages/ui/src/views/docstore/DocumentStoreDetail.jsx:181-187]().

### LoaderConfigPreviewChunks
Located at `/document-stores/:storeId/:name`, this component allows users to configure a Document Loader and a Text Splitter. It provides a "Preview" button that calls the backend API endpoint [packages/ui/src/api/documentstore.js:17]() to visualize how the text will be divided into chunks.

### VectorStoreConfigure
A configuration wizard used to link the Document Store to a Vector Store and an Embedding provider. It allows users to select components like Pinecone or Chroma and provide necessary parameters via `documentsApi` [packages/ui/src/api/documentstore.js:22-32]().

### ShowStoredChunks
A paginated view (`/document-stores/chunks/:storeId/:fileId`) that displays the actual `pageContent` and `metadata` of chunks stored in the database for a specific loader using client API calls [packages/ui/src/api/documentstore.js:16]().

Sources: [packages/ui/src/views/docstore/DocumentStoreDetail.jsx:1-190](), [packages/ui/src/api/documentstore.js:1-61]()

---

## Code Entity Mapping

This diagram maps Natural Language concepts to specific classes and functions in the codebase.

```mermaid
classDiagram
    class documentStoreService {
        +createDocumentStore(newDocumentStore, orgId)
        +getAllDocumentStores(workspaceId, page, limit)
        +deleteLoaderFromDocumentStore(storeId, docId, orgId, workspaceId, usageCacheManager)
    }
    class documentStoreController {
        +createDocumentStore(req, res, next)
        +getAllDocumentStores(req, res, next)
        +deleteLoaderFromDocumentStore(req, res, next)
        +getDocumentStoreById(req, res, next)
        +getDocumentStoreFileChunks(req, res, next)
    }
    class DocumentStore {
        +id: string
        +name: string
        +loaders: string
        +vectorStoreConfig: string
        +status: DocumentStoreStatus
    }
    class DocumentStoreFileChunk {
        +id: string
        +pageContent: string
        +metadata: string
        +docId: string
        +storeId: string
    }

    documentStoreController ..> documentStoreService : "invokes"
    documentStoreService ..> DocumentStore : "persists"
    documentStoreService ..> DocumentStoreFileChunk : "manages chunks"
```
Sources: [packages/server/src/services/documentstore/index.ts:1-175](), [packages/server/src/controllers/documentstore/index.ts:11-170]()

---

## Vector Store Integration and Upsert

The Document Store integrates with the vector store upsert process by acting as a provider of documents.

1.  **Configuration**: The user selects a Vector Store node and an Embedding node in the `VectorStoreConfigure` UI.
2.  **Execution**: When `insertIntoVectorStore` is triggered via [packages/server/src/routes/documentstore/index.ts:64]() and handled by `documentStoreController`, the service:
    *   Retrieves all `DocumentStoreFileChunk` records for the specific store [packages/server/src/services/documentstore/index.ts:110-113]().
    *   Converts these database records into LangChain `Document` objects [packages/server/src/services/documentstore/index.ts:1-1]().
    *   Initializes the Vector Store node dynamically using the component nodes registry.
    *   Calls the upsert method on the initialized vector store component, passing the documents and configurations.
3.  **Persistence**: The vector store configuration (node name and inputs) is saved back to the `DocumentStore` entity's configuration fields.

Sources: [packages/server/src/services/documentstore/index.ts:1-113](), [packages/server/src/routes/documentstore/index.ts:64]()

---

# Page: Export & Import

# Export & Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metrics/prometheus/prometheus.config.yml](metrics/prometheus/prometheus.config.yml)
- [packages/server/src/controllers/assistants/index.ts](packages/server/src/controllers/assistants/index.ts)
- [packages/server/src/controllers/chatflows/index.ts](packages/server/src/controllers/chatflows/index.ts)
- [packages/server/src/controllers/export-import/index.ts](packages/server/src/controllers/export-import/index.ts)
- [packages/server/src/controllers/tools/index.ts](packages/server/src/controllers/tools/index.ts)
- [packages/server/src/controllers/variables/index.ts](packages/server/src/controllers/variables/index.ts)
- [packages/server/src/routes/chatflows/index.ts](packages/server/src/routes/chatflows/index.ts)
- [packages/server/src/routes/export-import/index.ts](packages/server/src/routes/export-import/index.ts)
- [packages/server/src/routes/oauth2/templates.ts](packages/server/src/routes/oauth2/templates.ts)
- [packages/server/src/services/assistants/index.ts](packages/server/src/services/assistants/index.ts)
- [packages/server/src/services/chatflows/index.ts](packages/server/src/services/chatflows/index.ts)
- [packages/server/src/services/export-import/index.ts](packages/server/src/services/export-import/index.ts)
- [packages/server/src/services/tools/index.ts](packages/server/src/services/tools/index.ts)
- [packages/server/src/services/variables/index.ts](packages/server/src/services/variables/index.ts)
- [packages/server/src/utils/sanitizeFlowData.ts](packages/server/src/utils/sanitizeFlowData.ts)
- [packages/server/src/utils/stripProtectedFields.test.ts](packages/server/src/utils/stripProtectedFields.test.ts)
- [packages/ui/src/api/chatflows.js](packages/ui/src/api/chatflows.js)
- [packages/ui/src/api/exportimport.js](packages/ui/src/api/exportimport.js)
- [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx](packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx)
- [packages/ui/src/utils/exportImport.js](packages/ui/src/utils/exportImport.js)

</details>



The Export & Import system in Flowise provides a comprehensive mechanism for backing up, migrating, and sharing entire workspace configurations. This includes Chatflows, Agentflows, Tools, Credentials, Variables, and historical data like Chat Messages and Feedbacks. The system is implemented through a combination of a dedicated server-side service, RESTful API endpoints, and UI utilities that handle file serialization and multi-tenancy sharing.

Sources: [packages/server/src/services/export-import/index.ts:1-46](), [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx:57-71]()

## System Architecture

The export/import lifecycle spans from the React UI (where users select data categories) to the Express server (which orchestrates data retrieval across multiple TypeORM entities).

### Data Flow Overview

The following diagram illustrates the flow of data during an Export and Import operation, mapping UI actions to backend service methods.

**Export & Import Data Flow**

```mermaid
graph TD
    subgraph "UI Space [packages/ui]"
        A["ProfileSection/ExportDialog"] -- "calls" --> B["exportImport.js"]
        B -- "POST /api/v1/export-import/export" --> C["exportimport.js"]
    end

    subgraph "Server Space [packages/server]"
        C -- "triggers" --> D["exportImportController"]
        D -- "calls" --> E["exportImportService.exportData"]
        E -- "queries" --> F["TypeORM Entities"]
        F -- "ChatFlow, Tool, Variable" --> E
        E -- "returns JSON" --> D
        D -- "Response" --> C
    end

    subgraph "Storage"
        F -- "Read/Write" --> G["DataSource"]
    end

    subgraph "Import Flow"
        H["ProfileSection/ImportDialog"] -- "Upload JSON" --> I["exportImportService.importData"]
        I -- "Entity.create()" --> G
    end
```

Sources: [packages/server/src/services/export-import/index.ts:94-145](), [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx:73-169]()

## Server-Side Implementation

The core logic resides in `exportImportService`, which interacts with various domain services to aggregate data.

### Supported Entities
The system supports a wide range of entities for export, defined in the `ExportInput` and `ExportData` types:
- **Flows**: `AgentFlow`, `AgentFlowV2`, `ChatFlow`, `AssistantFlow`.
- **Assistants**: `AssistantCustom`, `AssistantOpenAI`, `AssistantAzure`.
- **Components**: `Tool`, `Variable`, `CustomTemplate`.
- **Data**: `ChatMessage`, `ChatMessageFeedback`, `Execution`, `DocumentStore`, `DocumentStoreFileChunk`.

Sources: [packages/server/src/services/export-import/index.ts:32-64]()

### Key Functions

| Function | File Path | Description |
| --- | --- | --- |
| `exportData` | `packages/server/src/services/export-import/index.ts` | Aggregates all requested entities for a specific `activeWorkspaceId` into a single JSON object. |
| `importData` | `packages/server/src/services/export-import/index.ts` | Iterates through the JSON payload, re-assigns UUIDs to prevent collisions, and persists entities to the database using `EntityManager`. |
| `convertExportInput` | `packages/server/src/services/export-import/index.ts` | Validates and sanitizes the incoming request body into a typed `ExportInput`. |

Sources: [packages/server/src/services/export-import/index.ts:66-91](), [packages/server/src/services/export-import/index.ts:94-150]()

## API Endpoints

The `exportImportRouter` defines the REST interface. All endpoints are protected by RBAC permissions and handled by `exportImportController`.

| Method | Endpoint | Controller Logic |
| --- | --- | --- |
| `POST` | `/export` | `exportImportController.exportData` |
| `POST` | `/import` | `exportImportController.importData` |

Sources: [packages/server/src/routes/export-import/index.ts:1-12](), [packages/server/src/controllers/export-import/index.ts:6-93]()

## UI Utilities and Dialogs

### exportImport.js
The UI package uses `packages/ui/src/utils/exportImport.js` to sanitize data before export and handle client-side serialization:
- **Sanitization**: Functions like `sanitizeChatflow`, `sanitizeTool`, and `sanitizeVariable` remove sensitive or redundant fields (e.g., `workspaceId`) and ensure `flowData` is correctly stringified.
- **Serialization**: The `exportData` utility function aggregates these sanitized objects into a structure matching the server's `ExportData` type.

Sources: [packages/ui/src/utils/exportImport.js:4-130]()

### ExportDialog & ImportDialog
Located in the `ProfileSection`, these components provide the user interface for selection.
- `ExportDialog`: Allows users to toggle checkboxes for specific data categories defined in `dataToExport` (e.g., "Agentflows", "Tools", "Variables").
- `ImportDialog`: Displays a loading state during the import API call to indicate processing.

Sources: [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx:57-202]()

## Sharing and Workspace Integration

Flowise supports sharing items across workspaces via specific UI dialogs and backend logic.

### Code-to-Entity Mapping

The following diagram maps high-level concepts to their specific class implementations in the codebase.

**Export/Import Entity Mapping**

```mermaid
classDiagram
    class exportImportService {
        +exportData(exportInput, workspaceId)
        +importData(importData, orgId, workspaceId, subId)
    }
    class chatflowService {
        +getAllChatflows(type, workspaceId)
    }
    class toolsService {
        +getAllTools(workspaceId)
    }
    class variableService {
        +getAllVariables(workspaceId)
    }
    class ChatFlow {
        +String id
        +String name
        +String flowData
        +String type
    }
    class Tool {
        +String id
        +String name
        +String schema
        +String func
    }
    class Variable {
        +String id
        +String name
        +String value
    }

    exportImportService ..> chatflowService : uses
    exportImportService ..> toolsService : uses
    exportImportService ..> variableService : uses
    chatflowService --> ChatFlow : manages
    toolsService --> Tool : manages
    variableService --> Variable : manages
```

Sources: [packages/server/src/services/export-import/index.ts:4-28](), [packages/server/src/database/entities/ChatFlow.ts:1-10](), [packages/server/src/database/entities/Tool.ts:1-10](), [packages/server/src/database/entities/Variable.ts:1-10]()

## Security and Validation

The import/export process includes several safety checks:
1. **Workspace Isolation**: Exported items are queried strictly by `activeWorkspaceId`. Imported items are reassigned the `workspaceId` of the current session to ensure multi-tenant integrity.
2. **Sanitization**: The `sanitizeNullBytes` utility is used to clean string inputs during the import process to prevent database errors related to invalid characters.
3. **Input Validation**: `convertExportInput` ensures that the export request body contains valid boolean flags for each entity type before proceeding with database queries.

Sources: [packages/server/src/services/export-import/index.ts:1-100](), [packages/server/src/controllers/export-import/index.ts:6-50]()

---

# Page: Retrieval & Output Processing

# Retrieval & Output Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/retrievers/CohereRerankRetriever/Cohere.svg](packages/components/nodes/retrievers/CohereRerankRetriever/Cohere.svg)
- [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerank.ts](packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerank.ts)
- [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts](packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts)
- [packages/components/nodes/retrievers/EmbeddingsFilterRetriever/EmbeddingsFilterRetriever.ts](packages/components/nodes/retrievers/EmbeddingsFilterRetriever/EmbeddingsFilterRetriever.ts)
- [packages/components/nodes/retrievers/EmbeddingsFilterRetriever/compressionRetriever.svg](packages/components/nodes/retrievers/EmbeddingsFilterRetriever/compressionRetriever.svg)
- [packages/components/nodes/retrievers/HydeRetriever/HydeRetriever.ts](packages/components/nodes/retrievers/HydeRetriever/HydeRetriever.ts)
- [packages/components/nodes/retrievers/LLMFilterRetriever/LLMFilterCompressionRetriever.ts](packages/components/nodes/retrievers/LLMFilterRetriever/LLMFilterCompressionRetriever.ts)
- [packages/components/nodes/retrievers/LLMFilterRetriever/llmFilterRetriever.svg](packages/components/nodes/retrievers/LLMFilterRetriever/llmFilterRetriever.svg)
- [packages/components/nodes/retrievers/MultiQueryRetriever/MultiQueryRetriever.ts](packages/components/nodes/retrievers/MultiQueryRetriever/MultiQueryRetriever.ts)
- [packages/components/nodes/retrievers/MultiQueryRetriever/multiQueryRetriever.svg](packages/components/nodes/retrievers/MultiQueryRetriever/multiQueryRetriever.svg)
- [packages/components/nodes/retrievers/RRFRetriever/RRFRetriever.ts](packages/components/nodes/retrievers/RRFRetriever/RRFRetriever.ts)
- [packages/components/nodes/retrievers/RRFRetriever/ReciprocalRankFusion.ts](packages/components/nodes/retrievers/RRFRetriever/ReciprocalRankFusion.ts)
- [packages/components/nodes/retrievers/SimilarityThresholdRetriever/SimilarityThresholdRetriever.ts](packages/components/nodes/retrievers/SimilarityThresholdRetriever/SimilarityThresholdRetriever.ts)
- [packages/components/nodes/vectorstores/VectorStoreUtils.ts](packages/components/nodes/vectorstores/VectorStoreUtils.ts)

</details>



The **Retrieval & Output Processing** layer in Flowise manages how data is fetched from external sources (Retrieval Augmented Generation) and how LLM responses are formatted, validated, and secured before reaching the end user. This system bridges the gap between raw vector data and structured, usable application outputs.

### System Overview

The pipeline typically follows a flow from a user query through a retriever, into a prompt template, and finally through an output parser.

```mermaid
graph TD
    subgraph "Retrieval_Phase"
    A["User Input"] --> B["Retriever Node"]
    B --> C["VectorStore / External Source"]
    C --> D["Relevant Documents"]
    end

    subgraph "Processing_Phase"
    D --> E["Prompt Template"]
    E --> F["LLM / Chat Model"]
    F --> G["Output Parser"]
    G --> H["Structured JSON / List / Text"]
    end

    subgraph "Infrastructure"
    F -.-> I["Cache (Redis/InMemory)"]
    A -.-> J["Moderation (OpenAI/Simple)"]
    end
```
**Sources:** [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts:112-144](), [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:70-97]()

---

## 12.1 Retrievers & RAG Pipeline

Retrievers are responsible for finding relevant information to provide context to the LLM. Flowise implements various advanced RAG (Retrieval Augmented Generation) patterns beyond simple similarity search.

### Key Retriever Types
*   **Re-ranking:** Nodes like `CohereRerankRetriever_Retrievers` use the `CohereRerank` compressor to re-order initial search results based on semantic relevance [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts:8-30]().
*   **Query Transformation:** `HydeRetriever_Retrievers` (Hypothetical Document Embeddings) generates a "fake" answer to improve vector search [packages/components/nodes/retrievers/HydeRetriever/HydeRetriever.ts:8-27](), while `RRFRetriever_Retrievers` uses `ReciprocalRankFusion` to combine results from multiple generated queries [packages/components/nodes/retrievers/RRFRetriever/RRFRetriever.ts:9-29]().
*   **Filtering:** `LLMFilterCompressionRetriever_Retrievers` uses `LLMChainExtractor` to prune irrelevant content from retrieved documents [packages/components/nodes/retrievers/LLMFilterRetriever/LLMFilterCompressionRetriever.ts:8-29]().
*   **Thresholding:** `SimilarityThresholdRetriever_Retrievers` filters results based on a minimum similarity score using `ScoreThresholdRetriever` [packages/components/nodes/retrievers/SimilarityThresholdRetriever/SimilarityThresholdRetriever.ts:6-26]().
*   **Embeddings Filter:** `EmbeddingsFilterRetriever_Retrievers` uses a document compressor (`EmbeddingsFilter`) to drop documents unrelated to the query based on a `similarityThreshold` [packages/components/nodes/retrievers/EmbeddingsFilterRetriever/EmbeddingsFilterRetriever.ts:8-28]().

### Code-to-System Mapping: Retrieval Logic
This diagram maps the internal class implementations to the logical RAG pipeline.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
    Input[""How do I reset my password?""]
    end

    subgraph "Code_Entity_Space"
    Retriever["CohereRerankRetriever_Retrievers"]
    Compressor["CohereRerank"]
    BaseRetriever["VectorStoreRetriever"]
    Utils["resolveVectorStoreOrRetriever"]
    
    Retriever -->|init| Compressor
    Retriever -->|wraps| BaseRetriever
    BaseRetriever -->|configures| Utils
    Compressor -->|calls| API["axios.post(COHERE_API_URL)"]
    end

    Input --> Retriever
```
**Sources:** [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts:8-110](), [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerank.ts:6-56](), [packages/components/nodes/vectorstores/VectorStoreUtils.ts:4-51]()

For details on specific implementations and vector store utilities, see **[Retrievers & RAG Pipeline](#12.1)**.

---

## 12.2 Output Parsers & Prompt Templates

Output parsers ensure that LLM responses adhere to specific formats, such as JSON or CSV, making them suitable for programmatic consumption or UI rendering.

### Structured Output Parsing
Flowise provides several ways to handle structured data:
1.  **Standard Parser:** The `StructuredOutputParser` class uses a `datagrid` UI to define properties and types, utilizing `jsonrepair` to handle malformed LLM outputs [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:8-84]().
2.  **List Parsers:** `CustomListOutputParser` and `CSVListOutputParser` for handling arrays of strings or comma-separated values.

### Prompt Templates
Prompt templates act as the blueprint for instructions. For instance, the `MultiQueryRetriever_Retrievers` uses a specific `defaultPrompt` to instruct the LLM to generate 3 alternative versions of a user question to overcome similarity search limitations [packages/components/nodes/retrievers/MultiQueryRetriever/MultiQueryRetriever.ts:5-20]().

For details on schema definitions and text splitting strategies, see **[Output Parsers & Prompt Templates](#12.2)**.

---

## 12.3 Caching & Moderation

Caching and Moderation nodes act as middleware for the LLM execution process to improve performance and ensure safety.

### LLM Caching
Flowise supports several caching backends to store LLM responses, reducing latency and costs:
*   **In-Memory:** `InMemoryCache` for ephemeral storage.
*   **Distributed:** Backends like Redis and Upstash are supported for persistent, shared caching. Upstash integration is represented by its branding assets in the codebase [packages/components/nodes/memory/UpstashRedisBackedChatMemory/upstash.svg:1-31]().

### Moderation
Moderation nodes intercept inputs and outputs to prevent harmful content.
*   **SimplePromptModeration:** Checks for blacklisted keywords or patterns.
*   **OpenAIModeration:** Leverages OpenAI's moderation endpoint to flag categories like hate speech or self-harm.

### Code-to-System Mapping: Output & Safety
This diagram shows how output processing and safety nodes relate to the core interfaces.

```mermaid
graph TD
    subgraph "Execution_Context"
    INode["INode Interface"]
    end

    subgraph "Processing_Nodes"
    Parser["StructuredOutputParser"]
    Repair["jsonrepair"]
    Zod["z.object(convertSchemaToZod)"]
    
    INode -->|init| Parser
    Parser -->|uses| Zod
    Parser -->|cleans output| Repair
    end
```
**Sources:** [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:8-28](), [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:75-84]()

For details on cache configuration and moderation categories, see **[Caching & Moderation](#12.3)**.

---

# Page: Retrievers & RAG Pipeline

# Retrievers & RAG Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/AWSCredential.credential.ts](packages/components/credentials/AWSCredential.credential.ts)
- [packages/components/credentials/GoogleAuth.credential.ts](packages/components/credentials/GoogleAuth.credential.ts)
- [packages/components/nodes/chatmodels/AWSBedrock/AWSChatBedrock.ts](packages/components/nodes/chatmodels/AWSBedrock/AWSChatBedrock.ts)
- [packages/components/nodes/chatmodels/ChatAnthropic/ChatAnthropic.ts](packages/components/nodes/chatmodels/ChatAnthropic/ChatAnthropic.ts)
- [packages/components/nodes/chatmodels/ChatGoogleVertexAI/ChatGoogleVertexAI.ts](packages/components/nodes/chatmodels/ChatGoogleVertexAI/ChatGoogleVertexAI.ts)
- [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts](packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts)
- [packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts](packages/components/nodes/embeddings/GoogleGenerativeAIEmbedding/GoogleGenerativeAIEmbedding.ts)
- [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts](packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts)
- [packages/components/nodes/llms/AWSBedrock/AWSBedrock.ts](packages/components/nodes/llms/AWSBedrock/AWSBedrock.ts)
- [packages/components/nodes/llms/GoogleVertexAI/GoogleVertexAI.ts](packages/components/nodes/llms/GoogleVertexAI/GoogleVertexAI.ts)
- [packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.svg](packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.svg)
- [packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.ts](packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.ts)
- [packages/components/nodes/retrievers/CohereRerankRetriever/Cohere.svg](packages/components/nodes/retrievers/CohereRerankRetriever/Cohere.svg)
- [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerank.ts](packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerank.ts)
- [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts](packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts)
- [packages/components/nodes/retrievers/EmbeddingsFilterRetriever/EmbeddingsFilterRetriever.ts](packages/components/nodes/retrievers/EmbeddingsFilterRetriever/EmbeddingsFilterRetriever.ts)
- [packages/components/nodes/retrievers/EmbeddingsFilterRetriever/compressionRetriever.svg](packages/components/nodes/retrievers/EmbeddingsFilterRetriever/compressionRetriever.svg)
- [packages/components/nodes/retrievers/HydeRetriever/HydeRetriever.ts](packages/components/nodes/retrievers/HydeRetriever/HydeRetriever.ts)
- [packages/components/nodes/retrievers/LLMFilterRetriever/LLMFilterCompressionRetriever.ts](packages/components/nodes/retrievers/LLMFilterRetriever/LLMFilterCompressionRetriever.ts)
- [packages/components/nodes/retrievers/LLMFilterRetriever/llmFilterRetriever.svg](packages/components/nodes/retrievers/LLMFilterRetriever/llmFilterRetriever.svg)
- [packages/components/nodes/retrievers/MultiQueryRetriever/MultiQueryRetriever.ts](packages/components/nodes/retrievers/MultiQueryRetriever/MultiQueryRetriever.ts)
- [packages/components/nodes/retrievers/MultiQueryRetriever/multiQueryRetriever.svg](packages/components/nodes/retrievers/MultiQueryRetriever/multiQueryRetriever.svg)
- [packages/components/nodes/retrievers/RRFRetriever/RRFRetriever.ts](packages/components/nodes/retrievers/RRFRetriever/RRFRetriever.ts)
- [packages/components/nodes/retrievers/RRFRetriever/ReciprocalRankFusion.ts](packages/components/nodes/retrievers/RRFRetriever/ReciprocalRankFusion.ts)
- [packages/components/nodes/retrievers/SimilarityThresholdRetriever/SimilarityThresholdRetriever.ts](packages/components/nodes/retrievers/SimilarityThresholdRetriever/SimilarityThresholdRetriever.ts)
- [packages/components/nodes/tools/AWSDynamoDBKVStorage/AWSDynamoDBKVStorage.ts](packages/components/nodes/tools/AWSDynamoDBKVStorage/AWSDynamoDBKVStorage.ts)
- [packages/components/nodes/vectorstores/VectorStoreUtils.ts](packages/components/nodes/vectorstores/VectorStoreUtils.ts)
- [packages/components/src/anthropicUtils.ts](packages/components/src/anthropicUtils.ts)
- [packages/components/src/awsToolsUtils.ts](packages/components/src/awsToolsUtils.ts)
- [packages/components/src/google-utils.ts](packages/components/src/google-utils.ts)

</details>



The Retrieval-Augmented Generation (RAG) pipeline in Flowise provides the architecture to connect static Large Language Models with dynamic, external data stores. This system handles document loading, text splitting, embedding generation, vector storage, and sophisticated retrieval patterns—including reranking, multi-query expansion, hybrid search, and contextual compression.

---

## 1. RAG Pipeline Architecture & Data Flow

The RAG pipeline operates across two distinct phases: the **Ingestion Phase (Upsert)** where raw data is indexed, and the **Retrieval Phase (Query)** where user prompts fetch relevant context.

### Ingestion Phase (Upsert)
1. **Document Loading**: Raw data from files, websites, or cloud storage (e.g., S3) is ingested via document loader nodes.
2. **Text Splitting**: Documents are segmented into fixed or recursive chunks using text splitter components.
3. **Embedding Generation**: Chunks are converted into numeric vector representations using embedding models like `AWSBedrockEmbedding_Embeddings` [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:8-28]() or `GoogleVertexAIEmbedding_Embeddings` [packages/components/nodes/embeddings/GoogleVertexAIEmbedding/GoogleVertexAIEmbedding.ts:26-46]().
4. **Vector Storage**: Vectors and their associated metadata are persisted in vector databases (Pinecone, Qdrant, Chroma, pgvector, etc.).

### Retrieval Phase (Query)
1. **Query Formulation**: The user input is processed, potentially transformed via query expansion (`MultiQueryRetriever`) or hypothetical document generation (`HydeRetriever`).
2. **Vector Search & Resolution**: The `resolveVectorStoreOrRetriever` utility translates vector store configurations into queryable `BaseRetriever` objects with similarity or MMR search criteria [packages/components/nodes/vectorstores/VectorStoreUtils.ts:4-51]().
3. **Compression & Reranking**: Retrieved documents pass through compression chains or rerankers (e.g., `CohereRerank`, `LLMFilterCompressionRetriever`) to filter out noise and sort by semantic relevance.

### System Mapping: Natural Language to RAG Code Entities
This diagram maps abstract RAG operations to the concrete code entities and classes executed within the runtime.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLQ["User_Natural_Language_Query"]
    end

    subgraph "Code_Entity_Space"
        NLQ --> TR["RetrieverNode_Init"]
        TR --> VSU["resolveVectorStoreOrRetriever"]
        VSU --> VSR["VectorStoreRetriever"]
        VSR --> BR["BaseRetriever._getRelevantDocuments"]
        BR --> COMP["ContextualCompressionRetriever / CohereRerank"]
        COMP --> LLM["LLMContext_Injection"]
    end
```
Sources: [packages/components/nodes/vectorstores/VectorStoreUtils.ts:4-51](), [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts:112-144]()

---

## 2. Retriever Implementations

Flowise includes a comprehensive suite of advanced retriever nodes that wrap standard vector store retrievers with custom algorithms.

### Summary of Retriever Components

| Retriever Name | Implementation Node / Class | Core Logic & Mechanism |
| :--- | :--- | :--- |
| **Cohere Rerank** | `CohereRerankRetriever_Retrievers` | Wraps a `BaseRetriever` with `ContextualCompressionRetriever` and `CohereRerank` to re-order documents by relevance score [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts:8-30](). |
| **HyDE** | `HydeRetriever_Retrievers` | Uses an LLM to generate a hypothetical document answering the query, then uses that document for vector similarity search [packages/components/nodes/retrievers/HydeRetriever/HydeRetriever.ts:8-28](). |
| **RRF (Reciprocal Rank Fusion)** | `RRFRetriever_Retrievers` | Generates multiple synthetic queries, retrieves results for each, and fuses them using Reciprocal Rank Fusion [packages/components/nodes/retrievers/RRFRetriever/RRFRetriever.ts:9-30](). |
| **LLM Filter** | `LLMFilterCompressionRetriever_Retrievers` | Evaluates individual retrieved documents using an LLM chain extractor, filtering out irrelevant chunks [packages/components/nodes/retrievers/LLMFilterRetriever/LLMFilterCompressionRetriever.ts:8-30](). |
| **Similarity Threshold** | `SimilarityThresholdRetriever_Retrievers` | Filters out retrieved documents whose similarity score falls below a configured threshold percentage [packages/components/nodes/retrievers/SimilarityThresholdRetriever/SimilarityThresholdRetriever.ts:6-26](). |
| **MultiQuery** | `MultiQueryRetriever_Retrievers` | Expands a single user query into multiple distinct variations via an LLM to cast a wider net over the vector store [packages/components/nodes/retrievers/MultiQueryRetriever/MultiQueryRetriever.ts:8-30](). |
| **Embeddings Filter** | `EmbeddingsFilterRetriever_Retrievers` | Employs an embedding model to compute semantic similarity between the query and documents, dropping low-scoring chunks locally without extra LLM overhead [packages/components/nodes/retrievers/EmbeddingsFilterRetriever/EmbeddingsFilterRetriever.ts:8-30](). |
| **AWS Bedrock KB** | `AWSBedrockKBRetriever_Retrievers` | Integrates directly with AWS Bedrock Knowledge Bases managed retrieval APIs [packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.ts:8-30](). |
| **Extract Metadata** | `ExtractMetadataRetriever_Retrievers` | Extracts and structures metadata fields from retrieved document chunks for downstream filtering or display [packages/components/nodes/retrievers/ExtractMetadataRetriever/ExtractMetadataRetriever.ts:8-30](). |
| **Vector Store to Document** | `VectorStoreToDocument_Retrievers` | Converts a raw `VectorStore` instance directly into a document stream or text array output [packages/components/nodes/retrievers/VectorStoreToDocument/VectorStoreToDocument.ts:8-30](). |

### Detailed Implementation: Cohere Rerank
The `CohereRerankRetriever_Retrievers` initializes a `ContextualCompressionRetriever` combining a `baseCompressor` (`CohereRerank`) and a `baseRetriever` [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts:124-129](). During execution, it sends the retrieved document chunks and query to Cohere's reranking API and returns documents sorted by `relevance_score` [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerank.ts:19-55]().

### Detailed Implementation: Reciprocal Rank Fusion (RRF)
The `ReciprocalRankFusion` class generates `queryCount` synthetic variations of a prompt using an underlying language model [packages/components/nodes/retrievers/RRFRetriever/ReciprocalRankFusion.ts:15-62](). It then queries the vector store for each variation and aggregates ranks using the formula:
$$\text{Score} = \sum \frac{1}{\text{rank} + k}$$
where $k$ is a smoothing constant (typically 60), ensuring documents appearing across multiple query results are prioritized [packages/components/nodes/retrievers/RRFRetriever/ReciprocalRankFusion.ts:64-95]().

Sources: [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts:8-144](), [packages/components/nodes/retrievers/HydeRetriever/HydeRetriever.ts:8-176](), [packages/components/nodes/retrievers/RRFRetriever/ReciprocalRankFusion.ts:15-95](), [packages/components/nodes/retrievers/LLMFilterRetriever/LLMFilterCompressionRetriever.ts:8-30](), [packages/components/nodes/retrievers/SimilarityThresholdRetriever/SimilarityThresholdRetriever.ts:6-26](), [packages/components/nodes/retrievers/MultiQueryRetriever/MultiQueryRetriever.ts:8-30](), [packages/components/nodes/retrievers/EmbeddingsFilterRetriever/EmbeddingsFilterRetriever.ts:8-30](), [packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.ts:8-30]()

---

## 3. Vector Store Utilities & Configuration

The `VectorStoreUtils.ts` module provides helper functions to standardize how vector stores expose themselves as retrievers across different database integrations [packages/components/nodes/vectorstores/VectorStoreUtils.ts:4-51]().

### `resolveVectorStoreOrRetriever`
This function evaluates node outputs and input parameters to return either a configured `VectorStoreRetriever` or the raw `VectorStore` instance [packages/components/nodes/vectorstores/VectorStoreUtils.ts:4-51]().
- **Similarity Search**: Configures standard top-$k$ nearest neighbor retrieval [packages/components/nodes/vectorstores/VectorStoreUtils.ts:40-45]().
- **Max Marginal Relevance (MMR)**: When `searchType` is set to `mmr`, it configures `fetchK` and `lambda` search kwargs to balance result relevance and diversity [packages/components/nodes/vectorstores/VectorStoreUtils.ts:23-37]().
- **Metadata Filtering**: Injects runtime metadata filters unless pre-configured in `vectorStore.lc_kwargs` [packages/components/nodes/vectorstores/VectorStoreUtils.ts:16-17]().

### `addMMRInputParams`
Appends standard MMR configuration parameters (`searchType`, `fetchK`, `lambda`) to node definitions dynamically during component initialization [packages/components/nodes/vectorstores/VectorStoreUtils.ts:53-95]().

Sources: [packages/components/nodes/vectorstores/VectorStoreUtils.ts:4-95]()

---

## 4. AWS Bedrock Integrations in RAG

Flowise supports AWS Bedrock for both embedding generation and managed knowledge retrieval.

### AWS Bedrock Embedding
The `AWSBedrockEmbedding_Embeddings` class wraps `BedrockEmbeddings` from `@langchain/aws` and interacts with the `BedrockRuntimeClient` [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:1-28]().
- **Credential Resolution**: Uses `getAWSCredentialConfig` to handle explicit AWS API credentials or fallback to default environment chains, supporting STS AssumeRole ARNs [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:150-153]().
- **Input Types**: Configures required input types (`search_document` vs. `search_query`) for Cohere embedding models v3 and higher [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:67-95]().

### AWS Bedrock Knowledge Base Retriever
The `AWSBedrockKBRetriever_Retrievers` node connects directly to managed AWS Bedrock Knowledge Bases, executing server-side vector search and retrieval without requiring a separate vector database node in the Flowise canvas [packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.ts:8-45]().

Sources: [packages/components/nodes/embeddings/AWSBedrockEmbedding/AWSBedrockEmbedding.ts:1-165](), [packages/components/nodes/retrievers/AWSBedrockKBRetriever/AWSBedrockKBRetriever.ts:8-45]()

---

# Page: Output Parsers & Prompt Templates

# Output Parsers & Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/UpstashVectorApi.credential.ts](packages/components/credentials/UpstashVectorApi.credential.ts)
- [packages/components/nodes/memory/BufferMemory/memory.svg](packages/components/nodes/memory/BufferMemory/memory.svg)
- [packages/components/nodes/memory/BufferWindowMemory/memory.svg](packages/components/nodes/memory/BufferWindowMemory/memory.svg)
- [packages/components/nodes/memory/ConversationSummaryMemory/memory.svg](packages/components/nodes/memory/ConversationSummaryMemory/memory.svg)
- [packages/components/nodes/memory/DynamoDb/dynamodb.svg](packages/components/nodes/memory/DynamoDb/dynamodb.svg)
- [packages/components/nodes/memory/UpstashRedisBackedChatMemory/upstash.svg](packages/components/nodes/memory/UpstashRedisBackedChatMemory/upstash.svg)
- [packages/components/nodes/outputparsers/CSVListOutputParser/CSVListOutputParser.ts](packages/components/nodes/outputparsers/CSVListOutputParser/CSVListOutputParser.ts)
- [packages/components/nodes/outputparsers/CSVListOutputParser/csv.svg](packages/components/nodes/outputparsers/CSVListOutputParser/csv.svg)
- [packages/components/nodes/outputparsers/CustomListOutputParser/CustomListOutputParser.ts](packages/components/nodes/outputparsers/CustomListOutputParser/CustomListOutputParser.ts)
- [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts](packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts)
- [packages/components/nodes/outputparsers/StructuredOutputParserAdvanced/StructuredOutputParserAdvanced.ts](packages/components/nodes/outputparsers/StructuredOutputParserAdvanced/StructuredOutputParserAdvanced.ts)
- [packages/components/nodes/outputparsers/StructuredOutputParserAdvanced/structure.svg](packages/components/nodes/outputparsers/StructuredOutputParserAdvanced/structure.svg)
- [packages/components/nodes/prompts/ChatPromptTemplate/ChatPromptTemplate.ts](packages/components/nodes/prompts/ChatPromptTemplate/ChatPromptTemplate.ts)
- [packages/components/nodes/prompts/ChatPromptTemplate/prompt.svg](packages/components/nodes/prompts/ChatPromptTemplate/prompt.svg)
- [packages/components/nodes/prompts/FewShotPromptTemplate/FewShotPromptTemplate.ts](packages/components/nodes/prompts/FewShotPromptTemplate/FewShotPromptTemplate.ts)
- [packages/components/nodes/prompts/FewShotPromptTemplate/prompt.svg](packages/components/nodes/prompts/FewShotPromptTemplate/prompt.svg)
- [packages/components/nodes/prompts/PromptTemplate/PromptTemplate.ts](packages/components/nodes/prompts/PromptTemplate/PromptTemplate.ts)
- [packages/components/nodes/prompts/PromptTemplate/prompt.svg](packages/components/nodes/prompts/PromptTemplate/prompt.svg)
- [packages/components/nodes/retrievers/HydeRetriever/hyderetriever.svg](packages/components/nodes/retrievers/HydeRetriever/hyderetriever.svg)
- [packages/components/nodes/retrievers/PromptRetriever/promptretriever.svg](packages/components/nodes/retrievers/PromptRetriever/promptretriever.svg)
- [packages/components/nodes/retrievers/SimilarityThresholdRetriever/similaritythreshold.svg](packages/components/nodes/retrievers/SimilarityThresholdRetriever/similaritythreshold.svg)
- [packages/components/nodes/retrievers/VectorStoreRetriever/vectorretriever.svg](packages/components/nodes/retrievers/VectorStoreRetriever/vectorretriever.svg)
- [packages/components/nodes/textsplitters/CharacterTextSplitter/CharacterTextSplitter.ts](packages/components/nodes/textsplitters/CharacterTextSplitter/CharacterTextSplitter.ts)
- [packages/components/nodes/textsplitters/CharacterTextSplitter/textsplitter.svg](packages/components/nodes/textsplitters/CharacterTextSplitter/textsplitter.svg)
- [packages/components/nodes/textsplitters/CodeTextSplitter/CodeTextSplitter.ts](packages/components/nodes/textsplitters/CodeTextSplitter/CodeTextSplitter.ts)
- [packages/components/nodes/textsplitters/CodeTextSplitter/codeTextSplitter.svg](packages/components/nodes/textsplitters/CodeTextSplitter/codeTextSplitter.svg)
- [packages/components/nodes/textsplitters/HtmlToMarkdownTextSplitter/HtmlToMarkdownTextSplitter.ts](packages/components/nodes/textsplitters/HtmlToMarkdownTextSplitter/HtmlToMarkdownTextSplitter.ts)
- [packages/components/nodes/textsplitters/HtmlToMarkdownTextSplitter/htmlToMarkdownTextSplitter.svg](packages/components/nodes/textsplitters/HtmlToMarkdownTextSplitter/htmlToMarkdownTextSplitter.svg)
- [packages/components/nodes/textsplitters/MarkdownTextSplitter/MarkdownTextSplitter.ts](packages/components/nodes/textsplitters/MarkdownTextSplitter/MarkdownTextSplitter.ts)
- [packages/components/nodes/textsplitters/MarkdownTextSplitter/markdownTextSplitter.svg](packages/components/nodes/textsplitters/MarkdownTextSplitter/markdownTextSplitter.svg)
- [packages/components/nodes/textsplitters/RecursiveCharacterTextSplitter/RecursiveCharacterTextSplitter.ts](packages/components/nodes/textsplitters/RecursiveCharacterTextSplitter/RecursiveCharacterTextSplitter.ts)
- [packages/components/nodes/textsplitters/RecursiveCharacterTextSplitter/textsplitter.svg](packages/components/nodes/textsplitters/RecursiveCharacterTextSplitter/textsplitter.svg)
- [packages/components/nodes/vectorstores/Supabase/filterParser.ts](packages/components/nodes/vectorstores/Supabase/filterParser.ts)
- [packages/components/nodes/vectorstores/Upstash/upstash.svg](packages/components/nodes/vectorstores/Upstash/upstash.svg)
- [packages/components/src/secureZodParser.ts](packages/components/src/secureZodParser.ts)
- [packages/server/marketplaces/chatflows/Advanced Structured Output Parser.json](packages/server/marketplaces/chatflows/Advanced Structured Output Parser.json)

</details>



This page documents the implementation and data flow of output parsers, prompt templates, and text splitters within Flowise. These components are essential for structuring LLM interactions, ensuring consistent data formats, and managing large text inputs.

Sources: `packages/components/nodes/prompts/PromptTemplate/PromptTemplate.ts:1-74`(), `packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:1-100`(), `packages/components/nodes/textsplitters/RecursiveCharacterTextSplitter/RecursiveCharacterTextSplitter.ts:1-78`()

## Overview of Prompt Templates

Prompt templates are used to create reproducible and dynamic prompts for Language Models. Flowise implements several specialized nodes to handle basic text prompts, chat-specific message structures, and few-shot learning patterns.

### Prompt Template Implementations

| Node Name | Class Name | Purpose | Sources |
| --- | --- | --- | --- |
| **Prompt Template** | `PromptTemplate_Prompts` | Standard f-string template for LLMs. | [packages/components/nodes/prompts/PromptTemplate/PromptTemplate.ts:5-72]() |
| **Chat Prompt Template** | `ChatPromptTemplate_Prompts` | Structured template for ChatModels using System and Human messages. | [packages/components/nodes/prompts/ChatPromptTemplate/ChatPromptTemplate.ts:31-164]() |
| **Few Shot Prompt Template** | `FewShotPromptTemplate_Prompts` | Template that includes specific examples to guide LLM behavior. | [packages/components/nodes/prompts/FewShotPromptTemplate/FewShotPromptTemplate.ts:6-116]() |

Sources: `packages/components/nodes/prompts/PromptTemplate/PromptTemplate.ts:5-72]`, `packages/components/nodes/prompts/ChatPromptTemplate/ChatPromptTemplate.ts:31-164]`, `packages/components/nodes/prompts/FewShotPromptTemplate/FewShotPromptTemplate.ts:6-116`()

### Data Flow: Chat Prompt Template
The `ChatPromptTemplate` node transforms raw strings into LangChain message objects via its `init` method [packages/components/nodes/prompts/ChatPromptTemplate/ChatPromptTemplate.ts:99-163](). It supports dynamic injection of message history via JavaScript execution [packages/components/nodes/prompts/ChatPromptTemplate/ChatPromptTemplate.ts:131-135](). The transformation handles brace formatting using `transformBracesWithColon` [packages/components/nodes/prompts/ChatPromptTemplate/ChatPromptTemplate.ts:108-109]() and sandboxed execution via `executeJavaScriptCode` [packages/components/nodes/prompts/ChatPromptTemplate/ChatPromptTemplate.ts:132-134]().

Title: Prompt Resolution Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpaceUI"
        A["systemMessagePromptString"]
        B["humanMessagePromptString"]
        C["messageHistoryCodeJS"]
    end

    subgraph "CodeEntitySpaceServer"
        D["ChatPromptTemplate_Prompts.init"]
        E["transformBracesWithColon"]
        F["executeJavaScriptCode"]
        G["ChatPromptTemplate.fromMessages"]
        H["SystemMessagePromptTemplate"]
        I["HumanMessagePromptTemplate"]
    end

    A --> D
    B --> D
    C --> F
    F --> G
    D --> E
    E --> G
    G --> H
    G --> I
```
Sources: `packages/components/nodes/prompts/ChatPromptTemplate/ChatPromptTemplate.ts:99-163]`, `packages/components/nodes/prompts/ChatPromptTemplate/ChatPromptTemplate.ts:2-3`()

## Output Parsers

Output parsers are responsible for taking the raw string output from an LLM and transforming it into a structured format (JSON, List, etc.). Flowise extends standard LangChain parsers with features like `jsonrepair` to handle malformed LLM responses [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:83]() and an `autofix` flag for retry logic [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:91]().

Sources: `packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:1-100]`, `packages/components/nodes/outputparsers/StructuredOutputParserAdvanced/StructuredOutputParserAdvanced.ts:1-87`()

### Structured Output Parsers

Flowise provides two primary ways to define JSON structures:

1. **Structured Output Parser**: Uses a UI `datagrid` to define properties, types (string, number, boolean), and descriptions. It uses `convertSchemaToZod` to generate the underlying validation [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:8-98]().
2. **Advanced Structured Output Parser**: Uses a Zod schema string for complex validation and nested objects [packages/components/nodes/outputparsers/StructuredOutputParserAdvanced/StructuredOutputParserAdvanced.ts:8-84]().

Sources: `packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:8-98]`, `packages/components/nodes/outputparsers/StructuredOutputParserAdvanced/StructuredOutputParserAdvanced.ts:8-84`()

### Secure Zod Parsing
The `AdvancedStructuredOutputParser` utilizes a custom `SecureZodSchemaParser` to convert strings like `z.object({ name: z.string() })` into executable Zod schemas without using dangerous `eval()` calls [packages/components/nodes/outputparsers/StructuredOutputParserAdvanced/StructuredOutputParserAdvanced.ts:61-62](), [packages/components/src/secureZodParser.ts:6-42]().

#### Secure Zod Logic
The parser implements a whitelist of allowed types and modifiers:
- **Allowed Types**: `string`, `number`, `int`, `boolean`, `date`, `object`, `array`, `enum` [packages/components/src/secureZodParser.ts:7-15]().
- **Allowed Modifiers**: `optional`, `max`, `min`, `describe`, `default` [packages/components/src/secureZodParser.ts:16-21]().

Title: Zod Schema Parsing Flow
```mermaid
graph TD
    subgraph "UISchemaInputNaturalLanguage"
        Z["zObjectTitleZString"]
    end

    subgraph "SecureZodSchemaParserCodeEntity"
        P1["cleanSchemaString"]
        P2["parseSchemaStructure"]
        P3["splitProperties"]
        P4["buildZodSchema"]
    end

    subgraph "OutputEntitySpace"
        ZOD["zZodObject"]
    end

    Z --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> ZOD
```
Sources: `packages/components/src/secureZodParser.ts:6-42]`, `packages/components/nodes/outputparsers/StructuredOutputParserAdvanced/StructuredOutputParserAdvanced.ts:56-83`()

### List Parsers
- **CSV List Output Parser**: Inherits from `BaseOutputParser` and splits output by commas [packages/components/nodes/outputparsers/CSVListOutputParser/CSVListOutputParser.ts:10-50]().
- **Custom List Output Parser**: Allows defining a custom separator and an expected list length [packages/components/nodes/outputparsers/CustomListOutputParser/CustomListOutputParser.ts:10-68]().

Sources: `packages/components/nodes/outputparsers/CSVListOutputParser/CSVListOutputParser.ts:10-50]`, `packages/components/nodes/outputparsers/CustomListOutputParser/CustomListOutputParser.ts:10-68`()

## Text Splitters

Text splitters are used to break down large documents into manageable chunks for vector store ingestion.

| Node Name | Class Name | Logic | Sources |
| --- | --- | --- | --- |
| **Recursive Character Text Splitter** | `RecursiveCharacterTextSplitter_TextSplitters` | Splits by a list of characters (default: `\n\n`, `\n`, ` `) recursively. | [packages/components/nodes/textsplitters/RecursiveCharacterTextSplitter/RecursiveCharacterTextSplitter.ts:5-76]() |
| **Character Text Splitter** | `CharacterTextSplitter_TextSplitters` | Splits based on a single specific character. | [packages/components/nodes/textsplitters/CharacterTextSplitter/CharacterTextSplitter.ts:5-68]() |
| **Code Text Splitter** | `CodeTextSplitter_TextSplitters` | Splits based on language-specific syntax using `extraLanguageSeparators`. | [packages/components/nodes/textsplitters/CodeTextSplitter/CodeTextSplitter.ts:10-192]() |
| **Markdown Text Splitter** | `MarkdownTextSplitter_TextSplitters` | Splits by Markdown headers (H1-H6) via the `splitByHeaders` method. | [packages/components/nodes/textsplitters/MarkdownTextSplitter/MarkdownTextSplitter.ts:5-172]() |

Sources: `packages/components/nodes/textsplitters/RecursiveCharacterTextSplitter/RecursiveCharacterTextSplitter.ts:5-76]`, `packages/components/nodes/textsplitters/CharacterTextSplitter/CharacterTextSplitter.ts:5-68]`, `packages/components/nodes/textsplitters/CodeTextSplitter/CodeTextSplitter.ts:10-192]`, `packages/components/nodes/textsplitters/MarkdownTextSplitter/MarkdownTextSplitter.ts:5-172`()

### Implementation Details
The `RecursiveCharacterTextSplitter` allows users to override default separators by providing a JSON array or object in the `separators` input field [packages/components/nodes/textsplitters/RecursiveCharacterTextSplitter/RecursiveCharacterTextSplitter.ts:58-70]().

Sources: `packages/components/nodes/textsplitters/RecursiveCharacterTextSplitter/RecursiveCharacterTextSplitter.ts:55-75`()

## Integration in Chains

Output parsers and prompt templates are typically injected into an `LLMChain`. In marketplace templates, the `outputParser` and `prompt` are linked to the `LLMChain` via input anchors [packages/server/marketplaces/chatflows/Advanced Structured Output Parser.json:34-63]().

Title: Chain and Parser Integration
```mermaid
graph LR
    subgraph "ChainComponents"
        LLM["BaseLanguageModel"]
        Prompt["BasePromptTemplate"]
        Parser["BaseLLMOutputParser"]
    end

    subgraph "ExecutionNode"
        Chain["LLMChain"]
    end

    LLM --> Chain
    Prompt --> Chain
    Parser --> Chain
    Chain -->|"calls parse"| Parser
```
Sources: `packages/server/marketplaces/chatflows/Advanced Structured Output Parser.json:34-63]`, `packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:78-84`()

---

# Page: Caching & Moderation

# Caching & Moderation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/RedisCacheApi.credential.ts](packages/components/credentials/RedisCacheApi.credential.ts)
- [packages/components/credentials/RedisCacheUrlApi.credential.ts](packages/components/credentials/RedisCacheUrlApi.credential.ts)
- [packages/components/credentials/UpstashRedisApi.credential.ts](packages/components/credentials/UpstashRedisApi.credential.ts)
- [packages/components/nodes/cache/InMemoryCache/InMemoryCache.ts](packages/components/nodes/cache/InMemoryCache/InMemoryCache.ts)
- [packages/components/nodes/cache/InMemoryCache/InMemoryEmbeddingCache.ts](packages/components/nodes/cache/InMemoryCache/InMemoryEmbeddingCache.ts)
- [packages/components/nodes/cache/InMemoryCache/Memory.svg](packages/components/nodes/cache/InMemoryCache/Memory.svg)
- [packages/components/nodes/cache/MomentoCache/Momento.svg](packages/components/nodes/cache/MomentoCache/Momento.svg)
- [packages/components/nodes/cache/MomentoCache/MomentoCache.ts](packages/components/nodes/cache/MomentoCache/MomentoCache.ts)
- [packages/components/nodes/cache/RedisCache/RedisCache.ts](packages/components/nodes/cache/RedisCache/RedisCache.ts)
- [packages/components/nodes/cache/RedisCache/RedisEmbeddingsCache.ts](packages/components/nodes/cache/RedisCache/RedisEmbeddingsCache.ts)
- [packages/components/nodes/cache/RedisCache/redis.svg](packages/components/nodes/cache/RedisCache/redis.svg)
- [packages/components/nodes/cache/UpstashRedisCache/Upstash.svg](packages/components/nodes/cache/UpstashRedisCache/Upstash.svg)
- [packages/components/nodes/cache/UpstashRedisCache/UpstashRedisCache.ts](packages/components/nodes/cache/UpstashRedisCache/UpstashRedisCache.ts)
- [packages/components/nodes/moderation/Moderation.ts](packages/components/nodes/moderation/Moderation.ts)
- [packages/components/nodes/moderation/OpenAIModeration/OpenAIModeration.ts](packages/components/nodes/moderation/OpenAIModeration/OpenAIModeration.ts)
- [packages/components/nodes/moderation/OpenAIModeration/OpenAIModerationRunner.ts](packages/components/nodes/moderation/OpenAIModeration/OpenAIModerationRunner.ts)
- [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModeration.ts](packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModeration.ts)
- [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModerationRunner.ts](packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModerationRunner.ts)
- [packages/components/nodes/moderation/SimplePromptModeration/moderation.svg](packages/components/nodes/moderation/SimplePromptModeration/moderation.svg)
- [packages/components/nodes/outputparsers/OutputParserHelpers.ts](packages/components/nodes/outputparsers/OutputParserHelpers.ts)
- [packages/components/nodes/vectorstores/Redis/Redis.ts](packages/components/nodes/vectorstores/Redis/Redis.ts)
- [packages/server/src/CachePool.ts](packages/server/src/CachePool.ts)

</details>



Caching and Moderation nodes provide critical infrastructure for optimizing LLM performance and ensuring safety within Flowise chatflows. Caching mechanisms reduce latency and API costs by storing previously generated responses or embeddings, while Moderation nodes act as gatekeepers to intercept and validate user inputs before they reach the language model.

Sources: [packages/components/nodes/cache/RedisCache/RedisCache.ts:1-108](), [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModeration.ts:1-61]()

## LLM Caching

LLM Caching nodes allow the system to store the results of model generations. When a duplicate prompt is encountered, the system retrieves the cached response instead of making a new request to the AI provider.

### Redis Cache Implementations
Flowise provides two primary Redis-based caching nodes: one for LLM responses and one for vector embeddings.

*   **Redis Cache (`RedisCache`)**: Uses `ioredis` to store serialized `Generation` objects [packages/components/nodes/cache/RedisCache/RedisCache.ts:1-108](). It implements custom `lookup` and `update` logic to handle multi-generation responses and connection health checks via `client.ping()` [packages/components/nodes/cache/RedisCache/RedisCache.ts:54-102]().
*   **Redis Embeddings Cache (`RedisEmbeddingsCache`)**: Caches generated embeddings to avoid recomputing high-dimensional vectors for identical text chunks [packages/components/nodes/cache/RedisCache/RedisEmbeddingsCache.ts:10-115](). It utilizes `RedisByteStore` and a custom `CacheBackedEmbeddings` class to manage the lifecycle of embedding vectors [packages/components/nodes/cache/RedisCache/RedisEmbeddingsCache.ts:103-113](). It also supports a `namespace` to partition cached vectors [packages/components/nodes/cache/RedisCache/RedisEmbeddingsCache.ts:54-60]().

Sources: [packages/components/nodes/cache/RedisCache/RedisCache.ts:1-108](), [packages/components/nodes/cache/RedisCache/RedisEmbeddingsCache.ts:10-115]()

### Other Cache Providers
*   **Upstash Redis Cache**: A serverless Redis implementation using `@langchain/community/caches/upstash_redis` [packages/components/nodes/cache/UpstashRedisCache/UpstashRedisCache.ts:1-48]().
*   **Momento Cache**: A distributed, serverless cache that integrates via the Momento SDK and LangChain's `MomentoCache` [packages/components/nodes/cache/MomentoCache/MomentoCache.ts:1-55](). It defaults to a TTL of 24 hours [packages/components/nodes/cache/MomentoCache/MomentoCache.ts:47-47]().
*   **InMemory Cache**: Stores data in the server's local memory. This is non-persistent and is cleared upon application restart [packages/components/nodes/cache/InMemoryCache/InMemoryCache.ts:5-44](). It leverages the `CachePool` from the execution options to share state within a chatflow session [packages/components/nodes/cache/InMemoryCache/InMemoryCache.ts:30-41]().

Sources: [packages/components/nodes/cache/UpstashRedisCache/UpstashRedisCache.ts:1-48](), [packages/components/nodes/cache/MomentoCache/MomentoCache.ts:1-55](), [packages/components/nodes/cache/InMemoryCache/InMemoryCache.ts:5-44]()

### Cache Data Flow
The following diagram illustrates how the `RedisCache` node interacts with the LLM, LangChain cache classes, and the Redis backend using code entity mappings.

**LLM Caching Execution Sequence**
```mermaid
sequenceDiagram
    participant LLM as "BaseChatModel"
    participant RC as "RedisCache"
    participant LC as "LangchainRedisCache"
    participant R as "Redis"

    LLM->>RC: "init(nodeData, _, options)"
    RC->>LC: "new LangchainRedisCache(client)"
    LLM->>LC: "lookup(prompt, llmKey)"
    LC->>R: "get(hash(prompt_llmKey_idx))"
    R-->>LC: "Serialized Generation"
    LC-->>LLM: "return generations"
    
    Note over LLM, R: "If Cache Miss"
    LLM->>LC: "update(prompt, llmKey, value)"
    LC->>R: "set(key, JSON.stringify(value), 'PX', ttl)"
```
Sources: [packages/components/nodes/cache/RedisCache/RedisCache.ts:48-107](), [packages/components/nodes/cache/RedisCache/RedisCache.ts:146-146](), [packages/server/src/CachePool.ts:7-44]()

## Moderation Systems

Moderation nodes are designed to inspect user input and throw errors if the content violates defined policies. This prevents harmful or irrelevant prompts from consuming LLM resources.

### Simple Prompt Moderation
The `SimplePromptModeration` node provides two modes of operation via its runner:
1.  **Literal Matching**: Checks if the input contains any exact strings (case-insensitive) defined in a "Deny List" [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModerationRunner.ts:32-38]().
2.  **Semantic Similarity**: If a `BaseChatModel` is provided, it asks the model to compare the user input against the deny list to detect variations or semantically similar prompts using a specific comparison prompt [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModerationRunner.ts:20-31]().

### OpenAI Moderation
The `OpenAIModeration` node utilizes OpenAI's dedicated moderation endpoint to check for categories like hate speech, self-harm, or violence [packages/components/nodes/moderation/OpenAIModeration/OpenAIModeration.ts:6-54]().

Sources: [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModerationRunner.ts:20-38](), [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModeration.ts:7-61]()

### Moderation Execution Pipeline
Moderation is handled via the `Moderation` interface and the specific runner implementations.

**Moderation Logic Space**
```mermaid
classDiagram
    class Moderation {
        <<interface>>
        +checkForViolations(input: string) Promise~string~
    }
    class SimplePromptModerationRunner {
        -denyList: string
        -moderationErrorMessage: string
        -model: BaseChatModel
        +checkForViolations(input: string) Promise~string~
    }
    class OpenAIModerationRunner {
        -apiKey: string
        +checkForViolations(input: string) Promise~string~
    }
    
    Moderation <|.. SimplePromptModerationRunner
    Moderation <|.. OpenAIModerationRunner

    class SimplePromptModeration {
        +init(nodeData: INodeData) Promise~SimplePromptModerationRunner~
    }
    SimplePromptModeration ..> SimplePromptModerationRunner : "instantiates"
```
Sources: [packages/components/nodes/moderation/Moderation.ts:1-12](), [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModerationRunner.ts:5-41](), [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModeration.ts:7-61]()

## Technical Implementation Details

### Cache Key Generation
For both `RedisCache` and `InMemoryCache`, keys are generated by hashing the prompt and the LLM key (which typically includes model parameters) using the `object-hash` library [packages/components/nodes/cache/RedisCache/RedisCache.ts:146-146](), [packages/components/nodes/cache/InMemoryCache/InMemoryCache.ts:46-46](). `RedisEmbeddingsCache` uses `sha256` for its keys [packages/components/nodes/cache/RedisCache/RedisEmbeddingsCache.ts:171-171]().

Sources: [packages/components/nodes/cache/RedisCache/RedisCache.ts:146-146](), [packages/components/nodes/cache/InMemoryCache/InMemoryCache.ts:46-46]()

### Serialization
`RedisCache` handles the serialization of LangChain `Generation` and `ChatGeneration` objects. It maps stored messages back to chat messages using `mapStoredMessageToChatMessage` during retrieval to maintain the original message types (Human, AI, System) [packages/components/nodes/cache/RedisCache/RedisCache.ts:147-165]().

Sources: [packages/components/nodes/cache/RedisCache/RedisCache.ts:147-165]()

### Cache Pool Management
The `CachePool` class manages in-memory caches for LLM responses and embeddings. In `MODE=QUEUE`, it uses a central Redis client to synchronize state across distributed worker processes [packages/server/src/CachePool.ts:7-44](). It provides methods like `addLLMCache` and `getLLMCache` to persist `Map` objects representing the cache for specific `chatflowid`s [packages/server/src/CachePool.ts:91-100](), [packages/server/src/CachePool.ts:145-157](). It also handles `ssoTokenCache` and `activeMCPCache` [packages/server/src/CachePool.ts:51-84](), [packages/server/src/CachePool.ts:123-139]().

Sources: [packages/server/src/CachePool.ts:7-185]()

### Credential Integration
Caching nodes require external credentials. The `RedisCache` and `RedisEmbeddingsCache` nodes support both a direct connection URL or individual host/port/user/password fields via `redisCacheUrlApi` and `redisCacheApi` credentials [packages/components/nodes/cache/RedisCache/RedisCache.ts:29-35](), [packages/components/credentials/RedisCacheApi.credential.ts:3-46]().

Sources: [packages/components/nodes/cache/RedisCache/RedisCache.ts:29-35](), [packages/components/credentials/RedisCacheApi.credential.ts:3-46]()

### Output Parser Integration
While not a cache or moderation node directly, `OutputParserHelpers.ts` plays a role in the pipeline by injecting format instructions into prompts. The `injectOutputParser` function modifies the prompt template of an `LLMChain` (or `ChatPromptTemplate`) to include a `{format_instructions}` variable, ensuring the LLM output is compatible with the expected schema [packages/components/nodes/outputparsers/OutputParserHelpers.ts:16-46]().

Sources: [packages/components/nodes/outputparsers/OutputParserHelpers.ts:16-46]()

| Feature | Node Name | Implementation Class |
| :--- | :--- | :--- |
| **LLM Cache** | `redisCache` | `RedisCache` [packages/components/nodes/cache/RedisCache/RedisCache.ts:8]() |
| **Embedding Cache** | `redisEmbeddingsCache` | `RedisEmbeddingsCache` [packages/components/nodes/cache/RedisCache/RedisEmbeddingsCache.ts:10]() |
| **Simple Moderation** | `inputModerationSimple` | `SimplePromptModerationRunner` [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModerationRunner.ts:5]() |
| **OpenAI Moderation** | `inputModerationOpenAI` | `OpenAIModerationRunner` [packages/components/nodes/moderation/OpenAIModeration/OpenAIModerationRunner.ts:2]() |
| **In-Memory Pool** | N/A | `CachePool` [packages/server/src/CachePool.ts:7]() |

Sources: [packages/components/nodes/cache/RedisCache/RedisCache.ts:1-167](), [packages/components/nodes/cache/RedisCache/RedisEmbeddingsCache.ts:1-181](), [packages/components/nodes/moderation/SimplePromptModeration/SimplePromptModerationRunner.ts:1-41](), [packages/server/src/CachePool.ts:1-195](), [packages/components/nodes/cache/InMemoryCache/InMemoryCache.ts:5-63]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/agentflow/package.json](packages/agentflow/package.json)
- [packages/components/package.json](packages/components/package.json)
- [packages/components/src/Interface.ts](packages/components/src/Interface.ts)
- [packages/components/src/utils.ts](packages/components/src/utils.ts)
- [packages/observe/package.json](packages/observe/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/src/Interface.ts](packages/server/src/Interface.ts)
- [packages/server/src/database/entities/Assistant.ts](packages/server/src/database/entities/Assistant.ts)
- [packages/server/src/database/entities/ChatFlow.ts](packages/server/src/database/entities/ChatFlow.ts)
- [packages/server/src/database/entities/ChatMessage.ts](packages/server/src/database/entities/ChatMessage.ts)
- [packages/server/src/database/entities/ChatMessageFeedback.ts](packages/server/src/database/entities/ChatMessageFeedback.ts)
- [packages/server/src/database/entities/Credential.ts](packages/server/src/database/entities/Credential.ts)
- [packages/server/src/database/entities/Tool.ts](packages/server/src/database/entities/Tool.ts)
- [packages/server/src/database/entities/Variable.ts](packages/server/src/database/entities/Variable.ts)
- [packages/server/src/database/entities/index.ts](packages/server/src/database/entities/index.ts)
- [packages/server/src/database/migrations/mariadb/index.ts](packages/server/src/database/migrations/mariadb/index.ts)
- [packages/server/src/database/migrations/mysql/index.ts](packages/server/src/database/migrations/mysql/index.ts)
- [packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts](packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts)
- [packages/server/src/database/migrations/postgres/index.ts](packages/server/src/database/migrations/postgres/index.ts)
- [packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts](packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts)
- [packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts](packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts)
- [packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts](packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts)
- [packages/server/src/database/migrations/sqlite/index.ts](packages/server/src/database/migrations/sqlite/index.ts)
- [packages/server/src/enterprise/controllers/account.controller.ts](packages/server/src/enterprise/controllers/account.controller.ts)
- [packages/server/src/enterprise/routes/account.route.ts](packages/server/src/enterprise/routes/account.route.ts)
- [packages/server/src/index.ts](packages/server/src/index.ts)
- [packages/server/src/routes/index.ts](packages/server/src/routes/index.ts)
- [packages/server/src/utils/constants.ts](packages/server/src/utils/constants.ts)
- [packages/server/src/utils/index.ts](packages/server/src/utils/index.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/api/account.api.js](packages/ui/src/api/account.api.js)
- [packages/ui/src/api/feedback.js](packages/ui/src/api/feedback.js)
- [packages/ui/src/routes/MainRoutes.jsx](packages/ui/src/routes/MainRoutes.jsx)
- [packages/ui/src/utils/genericHelper.js](packages/ui/src/utils/genericHelper.js)
- [packages/ui/src/views/organization/index.jsx](packages/ui/src/views/organization/index.jsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This glossary defines codebase-specific terms, technical jargon, and domain concepts used throughout the Flowise monorepo. It serves as a reference for engineers to understand the underlying implementation and data flow of the system.

## Core System Concepts

### Chatflow
A Directed Acyclic Graph (DAG) representing a linear or branching conversational workflow. Chatflows are the legacy execution model in Flowise, typically used for RAG (Retrieval Augmented Generation) and simple LLM chains.
*   **Implementation**: Defined by the `ChatFlow` entity [packages/server/src/database/entities/ChatFlow.ts:11-11]().
*   **Execution**: Traversed and executed using `buildChatflow` [packages/server/src/utils/buildChatflow.ts:1-22]().

### Agentflow
A stateful graph execution model that allows for loops, conditional branching, and multi-agent orchestration. Unlike Chatflows, Agentflows can maintain internal state across nodes and use a domain-driven modular architecture.
*   **Implementation**: Handled by the `@flowiseai/agentflow` package [packages/agentflow/package.json:2-4]() and the `executeAgentFlow` function [packages/server/src/utils/buildChatflow.ts:72-72]().
*   **Execution**: Orchestrated via `buildAgentGraph` [packages/server/src/utils/buildChatflow.ts:67-67]() and `executeAgentFlow` [packages/server/src/utils/buildAgentflow.ts:170-172]().

### NodesPool
A singleton registry that dynamically loads and manages all available component nodes from the `packages/components` directory during server initialization.
*   **Initialization**: Managed in `App.initDatabase` [packages/server/src/index.ts:97-100]().
*   **Storage**: Scans for exported node classes and stores them in `this.nodesPool.componentNodes` [packages/server/src/index.ts:141-142]().

### Credentials
Encrypted configuration data (API keys, secrets) required by nodes to interact with external providers (e.g., OpenAI, Anthropic).
*   **Storage**: Encrypted using AES-256 via `crypto-js` [packages/server/src/utils/index.ts:43-44]().
*   **Entity**: Defined in the `Credential` entity [packages/server/src/database/entities/Credential.ts:1-1]() and managed in `databaseEntities` [packages/server/src/utils/index.ts:99-99]().

---

## Technical Mapping: Natural Language to Code Entities

The following diagram maps high-level system concepts to their specific class and file representations within the codebase.

**Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TheWorkflow"]
        B["APlugin"]
        C["APISecret"]
        D["TheEngine"]
    end

    subgraph "CodeEntitySpace"
        A1["ChatFlowEntity"]
        A2["AgentflowPackage"]
        B1["INodeInterface"]
        B2["NodesPoolClass"]
        C1["CredentialEntity"]
        C2["getEncryptionKey"]
        D1["AppClass"]
        D2["QueueManager"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
```
Sources: [packages/server/src/database/entities/ChatFlow.ts:11-11](), [packages/server/src/index.ts:63-79](), [packages/server/src/utils/index.ts:95-106](), [packages/components/src/Interface.ts:150-164](), [packages/server/src/index.ts:25-25]()

---

## Execution & Infrastructure Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Queue Mode** | A distributed execution mode where tasks are offloaded to Redis/BullMQ workers. | `MODE.QUEUE` [packages/server/src/index.ts:137-137]() |
| **AbortControllerPool** | Manages the cancellation of long-running LLM requests or stream interruptions. | `AbortControllerPool` [packages/server/src/index.ts:66-66]() |
| **CachePool** | In-memory storage for managing session-specific data and LLM caching. | `CachePool` [packages/server/src/index.ts:67-67]() |
| **SSEStreamer** | Server-Sent Events utility used to stream LLM tokens and execution logs to the UI. | `SSEStreamer` [packages/server/src/index.ts:71-71]() |
| **Identity Manager** | Manages authentication, identity providers, and user sessions. | `IdentityManager` [packages/server/src/index.ts:72-72]() |
| **UsageCacheManager** | Tracks and caches resource usage for quota enforcement. | `UsageCacheManager` [packages/server/src/index.ts:76-76]() |

Sources: [packages/server/src/index.ts:64-79](), [packages/server/src/index.ts:137-137]()

---

## Data Flow Diagram: Request Lifecycle

This diagram traces an incoming prediction request through the execution engines to the final response.

**Request Execution Flow**
```mermaid
sequenceDiagram
    participant API as "flowiseApiV1Router"
    participant Engine as "buildChatflow / executeAgentFlow"
    participant Pool as "NodesPool"
    participant DB as "AppDataSource"
    participant Provider as "ExternalAISDK"

    API->>DB: "Fetch ChatFlow Entity"
    DB-->>API: "Flow JSON Data"
    API->>Pool: "Get Node Instances"
    Pool-->>API: "Loaded INode Classes"
    API->>Engine: "Execute Graph (BFS or State Graph)"
    Engine->>DB: "Get Encrypted Credentials"
    DB-->>Engine: "Encrypted Data"
    Engine->>Engine: "decryptCredentialData()"
    Engine->>Provider: "Invoke SDK (@langchain/openai)"
    Provider-->>Engine: "LLM Response / Stream"
    Engine-->>API: "Final Output"
    API->>DB: "Save ChatMessage Entity"
```
Sources: [packages/server/src/index.ts:29-29](), [packages/server/src/utils/buildChatflow.ts:43-52](), [packages/server/src/utils/index.ts:95-106](), [packages/server/src/index.ts:86-100](), [packages/server/src/utils/buildAgentflow.ts:170-172]()

---

## Component Domain Jargon

### INode Interface
The base contract that every component in `packages/components` must implement. It defines the node's inputs, outputs, and execution logic (`init` or `run`).
*   **Definition**: `INode` in `Interface.ts` [packages/components/src/Interface.ts:150-164]().

### NodeVM Sandbox
A secure execution environment using `vm2` for running custom JavaScript code while restricting access to sensitive Node.js built-ins.
*   **Whitelisting**: Controlled via `availableDependencies` [packages/components/src/utils.ts:55-114]() and `defaultAllowBuiltInDep` [packages/components/src/utils.ts:118-118]().

### MCP (Model Context Protocol)
A protocol integration allowing Flowise to connect with external tool servers.
*   **Implementation**: Managed via packages like `@modelcontextprotocol/sdk` [packages/server/package.json:68-68]() and integrated in `CustomMcpServer` entities [packages/server/src/utils/index.ts:105-105]().

### Variable Resolution
The system that replaces placeholders like `{{question}}` or `{{$vars.name}}` with actual runtime values.
*   **Logic**: Handled in `resolveVariables` [packages/server/src/utils/buildChatflow.ts:52-52]() and `replaceInputsWithConfig` [packages/server/src/utils/buildChatflow.ts:55-55]().

Sources: [packages/components/src/Interface.ts:150-164](), [packages/components/src/utils.ts:55-121](), [packages/server/package.json:97-97](), [packages/server/src/utils/index.ts:105-105]()

---

## Abbreviations

*   **RAG**: Retrieval Augmented Generation.
*   **BFS**: Breadth-First Search (used for Chatflow traversal) [packages/server/src/utils/index.ts:155-207]().
*   **SSE**: Server-Sent Events [packages/server/src/index.ts:131-135]().
*   **MCP**: Model Context Protocol [packages/server/package.json:97-97]().
*   **OTEL**: OpenTelemetry (used for system observability) [packages/server/src/index.ts:21-21]().
*   **HITL**: Human-In-The-Loop (supported in Agentflows via `IHumanInput`) [packages/server/src/utils/buildAgentflow.ts:10-10]().

Sources:
- [packages/server/src/index.ts:1-166]()
- [packages/server/src/utils/index.ts:1-213]()
- [packages/components/src/Interface.ts:1-213]()
- [packages/components/src/utils.ts:55-127]()
- [packages/server/src/utils/buildChatflow.ts:1-202]()
- [packages/server/src/utils/buildAgentflow.ts:1-203]()
- [packages/agentflow/package.json:1-40]()