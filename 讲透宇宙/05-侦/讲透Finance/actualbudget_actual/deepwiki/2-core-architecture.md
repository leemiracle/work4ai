<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/methods.test.ts](packages/api/methods.test.ts)
- [packages/api/methods.ts](packages/api/methods.ts)
- [packages/api/models.ts](packages/api/models.ts)
- [packages/desktop-client/e2e/data/ynab5-demo-budget.json](packages/desktop-client/e2e/data/ynab5-demo-budget.json)
- [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx](packages/desktop-client/src/components/banksync/EditSyncAccount.tsx)
- [packages/desktop-client/src/components/banksync/FieldMapping.tsx](packages/desktop-client/src/components/banksync/FieldMapping.tsx)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx)
- [packages/docs/docs/api/reference.md](packages/docs/docs/api/reference.md)
- [packages/loot-core/src/server/accounts/link.ts](packages/loot-core/src/server/accounts/link.ts)
- [packages/loot-core/src/server/accounts/sync.test.ts](packages/loot-core/src/server/accounts/sync.test.ts)
- [packages/loot-core/src/server/accounts/sync.ts](packages/loot-core/src/server/accounts/sync.ts)
- [packages/loot-core/src/server/api-models.ts](packages/loot-core/src/server/api-models.ts)
- [packages/loot-core/src/server/api.test.ts](packages/loot-core/src/server/api.test.ts)
- [packages/loot-core/src/server/api.ts](packages/loot-core/src/server/api.ts)
- [packages/loot-core/src/server/budgetfiles/app.ts](packages/loot-core/src/server/budgetfiles/app.ts)
- [packages/loot-core/src/server/budgetfiles/backups.ts](packages/loot-core/src/server/budgetfiles/backups.ts)
- [packages/loot-core/src/server/importers/ynab4.ts](packages/loot-core/src/server/importers/ynab4.ts)
- [packages/loot-core/src/server/importers/ynab5-types.ts](packages/loot-core/src/server/importers/ynab5-types.ts)
- [packages/loot-core/src/server/importers/ynab5.test.ts](packages/loot-core/src/server/importers/ynab5.test.ts)
- [packages/loot-core/src/server/importers/ynab5.ts](packages/loot-core/src/server/importers/ynab5.ts)
- [packages/loot-core/src/server/main.ts](packages/loot-core/src/server/main.ts)
- [packages/loot-core/src/server/server-config.ts](packages/loot-core/src/server/server-config.ts)
- [packages/loot-core/src/types/api-handlers.ts](packages/loot-core/src/types/api-handlers.ts)
- [packages/sync-server/src/app-pluggyai/app-pluggyai.js](packages/sync-server/src/app-pluggyai/app-pluggyai.js)
- [packages/sync-server/src/app-pluggyai/pluggyai-service.js](packages/sync-server/src/app-pluggyai/pluggyai-service.js)

</details>



This document explains the overall system architecture of Actual, including its local-first design philosophy, package organization, and core communication patterns. It provides a high-level view of how the major components interact and how data flows through the system.

For detailed information about specific subsystems, see:
- Handler registry and application initialization: [Server Core & Handler System](#2.1)
- API communication patterns and mutation handling: [API Layer & Client Communication](#2.2)
- CRDT-based synchronization: [Synchronization & Cloud Storage](#2.3)
- Database abstraction and operations: [Database Layer & Operations](#2.5)
- Message-based undo/redo: [Undo/Redo System](#2.6)

## Monorepo Package Structure

Actual uses a Yarn workspaces monorepo containing several primary packages. The `loot-core` package serves as the central business logic layer, consumed by all client applications and the sync server.

**Package Organization**

```mermaid
graph TB
    subgraph "Client Applications"
        Web["@actual-app/web<br/>React UI"]
        Desktop["desktop-electron<br/>Electron wrapper"]
        API_PKG["@actual-app/api<br/>Node.js API package"]
    end
    
    subgraph "Core Business Logic"
        LootCore["loot-core<br/>Platform-agnostic logic<br/>src/server/main.ts"]
        CRDT["@actual-app/crdt<br/>Merkle clock + protocol buffers"]
    end
    
    subgraph "Backend Services"
        SyncServer["@actual-app/sync-server<br/>Sync + bank integration"]
    end
    
    Web --> LootCore
    Desktop --> Web
    Desktop --> SyncServer
    API_PKG --> LootCore
    LootCore --> CRDT
    SyncServer --> CRDT
    
    style LootCore fill:none
    style CRDT fill:none
```

**Sources:** [packages/loot-core/src/server/main.ts:1-43](), [packages/api/methods.ts:1-21]()

## Local-First Architecture

Actual implements a **local-first architecture** where the complete application logic and data reside on the client. The optional sync server exists solely for multi-device synchronization and bank integration, not as a required backend service.

**Core Architectural Principles**

```mermaid
graph LR
    subgraph "Client-Side (loot-core)"
        DB["SQLite Database<br/>packages/loot-core/src/server/db.ts"]
        Logic["Business Logic<br/>src/server/main.ts"]
        API_Layer["API Layer<br/>src/server/api.ts"]
    end
    
    subgraph "Sync Server"
        SyncDB["Server SQLite"]
        BankAPI["Bank Integration<br/>GoCardless/SimpleFin"]
    end
    
    Logic --> DB
    API_Layer --> Logic
    
    DB -.Sync via CRDT.-> SyncDB
    Logic -.Bank sync.-> BankAPI
    
    style DB fill:none
    style Logic fill:none
```

**Sources:** [packages/loot-core/src/server/main.ts:11-43](), [packages/loot-core/src/server/accounts/sync.ts:105-213]()

### Database Implementation Strategy

The system uses different SQLite implementations based on the execution environment. The database abstraction layer provides a unified interface across these implementations:

- **Browser:** `sql.js` with `absurd-sql` for IndexedDB persistence.
- **Node.js/Electron/API:** `better-sqlite3` for native SQLite.

**Sources:** [packages/loot-core/src/server/main.ts:6-6](), [packages/loot-core/src/server/main.ts:188-188]()

## Handler-Based Communication Pattern

All operations in Actual flow through a **handler registry pattern**. Handlers are asynchronous functions registered in a central `handlers` object, invoked via the `runHandler()` function.

**Handler System Architecture**

```mermaid
graph TB
    subgraph "Client Layer"
        ClientCall["send('api/load-budget', args)"]
    end
    
    subgraph "Connection Layer"
        Connection["#platform/server/connection<br/>init()"]
    end
    
    subgraph "Handler Registry (main.ts)"
        HandlersObj["handlers: Handlers<br/>Line 50"]
        RunHandler["runHandler(handler, args)"]
    end
    
    subgraph "Implementation Apps"
        AccountsApp["accounts/app.ts"]
        BudgetApp["budget/app.ts"]
        SyncApp["sync/app.ts"]
    end
    
    ClientCall --> Connection
    Connection --> HandlersObj
    HandlersObj --> RunHandler
    RunHandler --> AccountsApp
    RunHandler --> BudgetApp
    RunHandler --> SyncApp
    
    style HandlersObj fill:none
    style RunHandler fill:none
```

**Sources:** [packages/loot-core/src/server/main.ts:50-153](), [packages/loot-core/src/server/mutators.ts:27-27]()

### Handler Registration Process

Handlers are registered through a modular app composition pattern:

1. **Core handlers** (undo, redo, query) are defined directly in `main.ts` [packages/loot-core/src/server/main.ts:52-95]().
2. **API handlers** are installed via `installAPI(handlers)` [packages/loot-core/src/server/main.ts:127-127]().
3. **Module handlers** are combined from specialized sub-apps (e.g., `authApp`, `budgetApp`, `transactionsApp`) using `app.combine(...)` [packages/loot-core/src/server/main.ts:131-153]().

**Sources:** [packages/loot-core/src/server/main.ts:50-153](), [packages/loot-core/src/server/api.ts:86-86]()

## Data Flow Architecture

All data modifications flow through a mutation context that ensures consistency and triggers synchronization.

### Mutation Context System

Two wrapper patterns control database modifications:

1.  **`mutator()` wrapper**: Used for core operations that support undo/redo. It wraps functions to track changes and manage the undo history [packages/loot-core/src/server/main.ts:52-58]().
2.  **`withMutation()` wrapper**: Used specifically in API handlers. It disables undo (`undoDisabled: true`) and triggers a `sync-event` to notify other connected clients (like the UI) when data changes [packages/loot-core/src/server/api.ts:57-84]().

**Sources:** [packages/loot-core/src/server/api.ts:57-84](), [packages/loot-core/src/server/main.ts:52-58]()

## Application Initialization

The system provides two initialization paths for different use cases.

### `initApp()` - Client Mode
Used by browser and Electron applications to initialize with full UI and connection support. It initializes SQLite, sets up document directories, loads encryption keys, and starts the connection listener [packages/loot-core/src/server/main.ts:187-228]().

### `init()` - Headless/API Mode
Used by the programmatic API. It allows configuring the data directory and server URL directly via an `InitConfig` object [packages/loot-core/src/server/main.ts:255-279]().

**Sources:** [packages/loot-core/src/server/main.ts:187-279](), [packages/api/methods.ts:38-40]()

## Programmatic API Surface

The `@actual-app/api` package provides a high-level wrapper around the handler system, allowing Node.js and browser scripts to interact with Actual budgets.

| Method | Description | Source |
|--------|-------------|--------|
| `loadBudget` | Opens a local budget file by ID | [packages/api/methods.ts:38-40]() |
| `downloadBudget` | Downloads a budget from the sync server | [packages/api/methods.ts:42-47]() |
| `aqlQuery` | Runs an Actual Query Language (AQL) query | [packages/api/methods.ts:135-137]() |
| `addTransactions` | Adds transactions to a specific account | [packages/api/methods.ts:163-177]() |
| `batchBudgetUpdates` | Batches multiple budget operations for performance | [packages/api/methods.ts:118-125]() |

**Sources:** [packages/api/methods.ts:1-260](), [packages/loot-core/src/server/api.ts:129-242]()

---

