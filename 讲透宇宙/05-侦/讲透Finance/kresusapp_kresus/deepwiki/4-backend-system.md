<!-- source: DeepWiki mcp.deepwiki.com · repo kresusapp/kresus · page 4 Backend System · fetched 2026-11-12 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/controllers/accesses.ts](server/controllers/accesses.ts)
- [server/controllers/accounts.ts](server/controllers/accounts.ts)
- [server/controllers/all.ts](server/controllers/all.ts)
- [server/controllers/budgets.ts](server/controllers/budgets.ts)
- [server/controllers/routes.ts](server/controllers/routes.ts)
- [server/lib/accounts-manager.ts](server/lib/accounts-manager.ts)
- [tests/fixtures/checking.ofx](tests/fixtures/checking.ofx)
- [tests/server/import.js](tests/server/import.js)

</details>



## Purpose and Scope

The Backend System encompasses the server-side architecture of Kresus, including the REST API layer, business logic, and external service integrations. This document covers the Node.js/Express server implementation that handles user requests, manages financial data, and coordinates with external banking providers.

For information about the data models and database schema, see [Data Models](#4.3). For details about client-side architecture and state management, see [Frontend System](#5).

## Architecture Overview

The backend is organized in a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "HTTP Layer"
        EXPRESS["Express Server"]
        ROUTES["routes.ts<br/>Route Definitions"]
    end
    
    subgraph "Controller Layer"
        ALL_CTRL["all.ts<br/>Data Import/Export"]
        ACCESS_CTRL["accesses.ts<br/>Bank Access Management"]
        ACCOUNT_CTRL["accounts.ts<br/>Account Operations"]
        BUDGET_CTRL["budgets.ts<br/>Budget Management"]
    end
    
    subgraph "Business Logic Layer"
        ACCOUNT_MGR["accounts-manager.ts<br/>AccountManager Class"]
        ASYNC_QUEUE["AsyncQueue<br/>Operation Serialization"]
        SESSION_MGR["SessionManager<br/>2FA Handling"]
    end
    
    subgraph "External Integration"
        WOOB_PROVIDER["getProvider()<br/>Bank Providers"]
        BANK_VENDORS["bank-vendors.ts<br/>Bank Metadata"]
    end
    
    subgraph "Data Layer"
        TYPEORM["TypeORM Models"]
        DATABASE[("Database")]
    end
    
    EXPRESS --> ROUTES
    ROUTES --> ALL_CTRL
    ROUTES --> ACCESS_CTRL
    ROUTES --> ACCOUNT_CTRL
    ROUTES --> BUDGET_CTRL
    
    ALL_CTRL --> TYPEORM
    ACCESS_CTRL --> ACCOUNT_MGR
    ACCOUNT_CTRL --> ACCOUNT_MGR
    
    ACCOUNT_MGR --> ASYNC_QUEUE
    ACCOUNT_MGR --> SESSION_MGR
    ACCOUNT_MGR --> WOOB_PROVIDER
    ACCOUNT_MGR --> BANK_VENDORS
    
    TYPEORM --> DATABASE
    WOOB_PROVIDER --> DATABASE
```

The system processes requests through a clear request-response pipeline where controllers validate input, delegate to business logic, and return formatted responses.

Sources: [server/controllers/routes.ts:1-243](), [server/lib/accounts-manager.ts:1-50](), [server/controllers/all.ts:1-100]()

## API Layer Architecture

The REST API is built using Express.js with a systematic approach to route definition and request handling:

```mermaid
graph LR
    subgraph "Route System"
        ROUTES_DEF["RoutesDescriptor<br/>routes.ts:49"]
        NAMESPACE["api namespace<br/>routes.ts:21"]
    end
    
    subgraph "Request Types"
        IDENT_REQ["IdentifiedRequest<br/>routes.ts:23"]
        PRELOAD_REQ["PreloadedRequest<br/>routes.ts:30"]
    end
    
    subgraph "Controllers"
        ACCESSES["accesses.ts<br/>Access CRUD"]
        ACCOUNTS["accounts.ts<br/>Account CRUD"]
        ALL["all.ts<br/>Data Operations"]
        BUDGETS["budgets.ts<br/>Budget Operations"]
    end
    
    ROUTES_DEF --> IDENT_REQ
    IDENT_REQ --> PRELOAD_REQ
    PRELOAD_REQ --> ACCESSES
    PRELOAD_REQ --> ACCOUNTS
    PRELOAD_REQ --> ALL
    PRELOAD_REQ --> BUDGETS
```

### Key API Endpoints

| Endpoint | Method | Controller Function | Purpose |
|----------|--------|-------------------|---------|
| `/api/all` | GET | `all.all` | Load all user data |
| `/api/all/export` | POST | `all.export_` | Export encrypted backup |
| `/api/accesses` | POST | `accesses.create` | Create bank access |
| `/api/accesses/poll` | GET | `accesses.poll` | Poll all accounts |
| `/api/accesses/:id/fetch/transactions` | POST | `accesses.fetchTransactions` | Fetch latest transactions |

The request handling follows a consistent pattern using `IdentifiedRequest` and `PreloadedRequest` interfaces that ensure user authentication and resource preloading.

Sources: [server/controllers/routes.ts:51-235](), [server/controllers/accesses.ts:19-37](), [server/controllers/all.ts:197-207]()

## Business Logic Layer

The core business logic is centralized in the `AccountManager` class, which coordinates all financial data operations:

```mermaid
graph TB
    subgraph "AccountManager Class"
        SYNC_ACCOUNTS["syncAccounts()<br/>accounts-manager.ts:496"]
        SYNC_TRANSACTIONS["syncTransactions()<br/>accounts-manager.ts:582"]
        RESYNC_BALANCE["resyncAccountBalance()<br/>accounts-manager.ts:455"]
    end
    
    subgraph "Supporting Components"
        ASYNC_QUEUE["AsyncQueue<br/>Operation Serialization"]
        GLOBAL_CONTEXT["GLOBAL_CONTEXT<br/>Session Management"]
        SESSION_MGR["SessionManager<br/>2FA Handling"]
    end
    
    subgraph "External Providers"
        POLL_ACCOUNTS["pollAccounts()<br/>accounts-manager.ts:183"]
        POLL_TRANSACTIONS["pollTransactions()<br/>accounts-manager.ts:389"]
        GET_PROVIDER["getProvider(access)"]
    end
    
    SYNC_ACCOUNTS --> ASYNC_QUEUE
    SYNC_TRANSACTIONS --> ASYNC_QUEUE
    RESYNC_BALANCE --> ASYNC_QUEUE
    
    SYNC_ACCOUNTS --> POLL_ACCOUNTS
    SYNC_TRANSACTIONS --> POLL_TRANSACTIONS
    
    POLL_ACCOUNTS --> GLOBAL_CONTEXT
    POLL_TRANSACTIONS --> GLOBAL_CONTEXT
    GLOBAL_CONTEXT --> SESSION_MGR
    
    POLL_ACCOUNTS --> GET_PROVIDER
    POLL_TRANSACTIONS --> GET_PROVIDER
```

### Account Synchronization Process

The `syncAccounts` method implements sophisticated account matching and merging logic:

1. **Poll External Accounts**: Fetches account data from bank providers
2. **Diff Analysis**: Uses `diffAccounts()` to identify new, existing, and orphaned accounts
3. **Perfect Matches**: Updates existing accounts with latest balances
4. **New Accounts**: Creates accounts for unknown provider accounts
5. **Orphan Handling**: Marks database accounts not found at provider as orphaned
6. **Auto-Merge**: Optionally merges duplicate candidates based on settings

Sources: [server/lib/accounts-manager.ts:496-580](), [server/lib/accounts-manager.ts:183-245]()

## Data Flow Architecture

Request processing follows a consistent pattern through the backend layers:

```mermaid
sequenceDiagram
    participant CLIENT as "Client Request"
    participant ROUTE as "routes.ts"
    participant CTRL as "Controller"
    participant MGR as "AccountManager"
    participant PROVIDER as "External Provider"
    participant DB as "Database"
    
    CLIENT->>ROUTE: "POST /api/accesses/:id/fetch/transactions"
    ROUTE->>CTRL: "accesses.fetchTransactions()"
    CTRL->>MGR: "syncTransactions(userId, access, ...)"
    MGR->>PROVIDER: "pollTransactions()"
    PROVIDER-->>MGR: "ProviderTransaction[]"
    MGR->>DB: "Transaction.bulkCreate()"
    DB-->>MGR: "Created transactions"
    MGR-->>CTRL: "AccountsAndTransactions"
    CTRL-->>ROUTE: "JSON response"
    ROUTE-->>CLIENT: "HTTP 200 + data"
    
    Note over MGR,PROVIDER: "Handles 2FA with UserActionResponse"
    Note over MGR,DB: "Applies deduplication and rule engine"
```

### Error Handling and Retries

The system implements robust error handling with automatic retries for transient failures:

- **Connection Errors**: Automatically retried up to `MAX_PROVIDER_RETRIES` times
- **User Actions**: 2FA requests return `UserActionResponse` objects
- **Status Tracking**: Provider fetch status stored in `Access.fetchStatus`

Sources: [server/lib/accounts-manager.ts:146-179](), [server/controllers/accesses.ts:232-305]()

## Data Import/Export System

The `all.ts` controller provides comprehensive data management capabilities:

```mermaid
graph TB
    subgraph "Export System"
        GET_ALL_DATA["getAllData()<br/>all.ts:110"]
        EXPORT_FUNC["export_()<br/>all.ts:251"]
        ENCRYPT_DATA["encryptData()<br/>all.ts:212"]
    end
    
    subgraph "Import System"
        IMPORT_DATA["importData()<br/>all.ts:363"]
        APPLY_RENAMINGS["applyRenamings()<br/>all.ts:302"]
        PARSE_DATE["parseDate()<br/>all.ts:320"]
    end
    
    subgraph "Data Types"
        ALL_DATA["AllData interface<br/>all.ts:70"]
        ACCESS_REMAP["AccessRemapping<br/>all.ts:345"]
        STARTUP_TASKS["STARTUP_TASKS<br/>all.ts:92"]
    end
    
    GET_ALL_DATA --> ALL_DATA
    EXPORT_FUNC --> GET_ALL_DATA
    EXPORT_FUNC --> ENCRYPT_DATA
    
    IMPORT_DATA --> APPLY_RENAMINGS
    IMPORT_DATA --> PARSE_DATE
    IMPORT_DATA --> ACCESS_REMAP
    IMPORT_DATA --> STARTUP_TASKS
```

### Import Processing Pipeline

The import system handles complex data migration scenarios:

1. **Schema Migration**: Applies field renamings for backward compatibility
2. **Access Matching**: Matches imported accesses against existing credentials
3. **Account Deduplication**: Uses `diffAccount()` to identify duplicate accounts
4. **Transaction Processing**: Implements sophisticated duplicate detection
5. **Relationship Mapping**: Maintains referential integrity during ID remapping

Sources: [server/controllers/all.ts:363-468](), [server/controllers/all.ts:302-318](), [server/controllers/all.ts:110-195]()

## External Provider Integration

The backend integrates with external banking services through a provider abstraction:

```mermaid
graph LR
    subgraph "Provider Interface"
        GET_PROVIDER["getProvider(access)"]
        FETCH_ACCOUNTS["fetchAccounts()"]
        FETCH_TRANSACTIONS["fetchTransactions()"]
    end
    
    subgraph "Provider Types"
        WOOB_PROVIDER["Woob Provider"]
        MANUAL_PROVIDER["Manual Provider"]
        OFX_PROVIDER["OFX Provider"]
    end
    
    subgraph "Data Normalization"
        NORMALIZE_ACCOUNT["normalizeAccount()<br/>accounts-manager.ts:80"]
        NORMALIZE_TRANSACTION["normalizeTransaction()<br/>accounts-manager.ts:315"]
    end
    
    GET_PROVIDER --> WOOB_PROVIDER
    GET_PROVIDER --> MANUAL_PROVIDER
    GET_PROVIDER --> OFX_PROVIDER
    
    FETCH_ACCOUNTS --> NORMALIZE_ACCOUNT
    FETCH_TRANSACTIONS --> NORMALIZE_TRANSACTION
```

### Provider Response Handling

Providers return either data values or user action requests for 2FA scenarios:

- **Value Response**: `{ kind: 'value', value: T[] }`
- **User Action Response**: `{ kind: 'user_action', ...actionData }`

The system gracefully handles both response types, storing session state for multi-step authentication flows.

Sources: [server/lib/accounts-manager.ts:76-106](), [server/lib/accounts-manager.ts:315-387](), [server/controllers/accesses.ts:87-92]()

---

