<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 8 Data Persistence · fetched 2026-11-13 -->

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

