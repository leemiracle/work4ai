<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 1 Overview · fetched 2026-11-19 -->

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

