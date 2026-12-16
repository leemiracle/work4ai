<!-- source: DeepWiki mcp.deepwiki.com · repo dolthub/dolt · page 3 SQL Engine · fetched 2026-11-19 -->

# SQL Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/engine/sqlengine.go](go/cmd/dolt/commands/engine/sqlengine.go)
- [go/cmd/dolt/commands/sql.go](go/cmd/dolt/commands/sql.go)
- [go/cmd/dolt/commands/sqlserver/server.go](go/cmd/dolt/commands/sqlserver/server.go)
- [go/cmd/dolt/commands/sqlserver/sqlserver.go](go/cmd/dolt/commands/sqlserver/sqlserver.go)
- [go/cmd/dolt/dolt.go](go/cmd/dolt/dolt.go)
- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/libraries/doltcore/sqle/database.go](go/libraries/doltcore/sqle/database.go)
- [go/libraries/doltcore/sqle/database_provider.go](go/libraries/doltcore/sqle/database_provider.go)
- [go/libraries/doltcore/sqle/dsess/database_session_state.go](go/libraries/doltcore/sqle/dsess/database_session_state.go)
- [go/libraries/doltcore/sqle/dsess/session.go](go/libraries/doltcore/sqle/dsess/session.go)
- [go/libraries/doltcore/sqle/dsess/session_cache.go](go/libraries/doltcore/sqle/dsess/session_cache.go)
- [go/libraries/doltcore/sqle/dsess/session_state_adapter.go](go/libraries/doltcore/sqle/dsess/session_state_adapter.go)
- [go/libraries/doltcore/sqle/dsess/transactions.go](go/libraries/doltcore/sqle/dsess/transactions.go)
- [go/libraries/doltcore/sqle/dsess/variables.go](go/libraries/doltcore/sqle/dsess/variables.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go](go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_harness.go](go/libraries/doltcore/sqle/enginetest/dolt_harness.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_queries.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_transaction_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_transaction_queries.go)
- [go/libraries/doltcore/sqle/system_variables.go](go/libraries/doltcore/sqle/system_variables.go)
- [go/libraries/doltcore/sqle/tables.go](go/libraries/doltcore/sqle/tables.go)

</details>



## Purpose and Scope

The SQL Engine provides MySQL-compatible SQL access to Dolt's versioned data model. It bridges between SQL semantics and Dolt's version control primitives, allowing users to query and modify data using standard SQL while maintaining full version control history.

This document covers the architecture of Dolt's SQL engine layer, including query execution, session management, and integration with Go-MySQL-Server (GMS).

*   For SQL server configuration and deployment, see [SQL Server and Configuration](#3.1).
*   For session state and transaction handling, see [Session and Transaction Management](#3.2).
*   For query parsing and execution details, see [Query Processing and Execution](#3.3).
*   For indexing strategies, see [Indexes and Query Optimization](#3.4).
*   For informational and history tables, see [System Tables and Functions](#3.5).
*   For version control via SQL, see [Stored Procedures](#3.6).
*   For data synchronization, see [Replication and Read Replicas](#3.7).

---

## Architecture Overview

The SQL Engine layer sits between user-facing interfaces (CLI, MySQL clients) and Dolt's storage layer. It adapts GMS, a MySQL-compatible SQL engine written in Go, to work with Dolt's content-addressable storage and version control primitives.

### High-Level Component Diagram

```mermaid
graph TB
    Client["MySQL Client / CLI"]
    
    subgraph "SQL Engine Layer"
        SqlEngine["SqlEngine<br/>(gms.Engine wrapper)"]
        Provider["DoltDatabaseProvider<br/>(sql.DatabaseProvider)"]
        Session["DoltSession<br/>(sql.Session)"]
        Database["Database<br/>(sql.Database)"]
        Table["DoltTable<br/>(sql.Table)"]
    end
    
    subgraph "GMS Layer"
        Parser["Parser (Vitess)"]
        Analyzer["Analyzer"]
        Executor["RowExec Engine"]
    end
    
    subgraph "Dolt Data Layer"
        DoltDB["DoltDB"]
        RootValue["RootValue"]
        ProllyTree["Prolly Trees"]
    end
    
    Client --> SqlEngine
    SqlEngine --> Parser
    Parser --> Analyzer
    Analyzer --> Executor
    Executor --> Provider
    Provider --> Session
    Provider --> Database
    Database --> Table
    Table --> DoltDB
    DoltDB --> RootValue
    RootValue --> ProllyTree
    
    Session -.manages.-> Database
```

Sources: [go/libraries/doltcore/sqle/database.go:76-113](), [go/libraries/doltcore/sqle/database_provider.go:55-93](), [go/cmd/dolt/commands/engine/sqlengine.go:59-65]()

---

## Core Components

### SqlEngine

The `SqlEngine` struct wraps GMS's `*gms.Engine` and coordinates the overall SQL execution environment [go/cmd/dolt/commands/engine/sqlengine.go:59-66](). It is created and configured during server startup or CLI command initialization [go/cmd/dolt/commands/engine/sqlengine.go:110-114]().

**Key Responsibilities:**
- Initialize and configure GMS engine with Dolt-specific components [go/cmd/dolt/commands/engine/sqlengine.go:180-200]().
- Register custom Dolt functions and procedures [go/libraries/doltcore/sqle/database_provider.go:38-41]().
- Manage database provider lifecycle and background threads [go/cmd/dolt/commands/engine/sqlengine.go:159-160]().
- Coordinate session creation via `sessionFactory` [go/cmd/dolt/commands/engine/sqlengine.go:68-68]().

Sources: [go/cmd/dolt/commands/engine/sqlengine.go:59-114](), [go/cmd/dolt/commands/sqlserver/server.go:81-96]()

### DoltDatabaseProvider

The `DoltDatabaseProvider` implements GMS's `sql.DatabaseProvider` interface and manages the collection of databases available to the SQL engine [go/libraries/doltcore/sqle/database_provider.go:138-144]().

**Key Types:**
- `DoltDatabaseProvider`: Main provider implementation [go/libraries/doltcore/sqle/database_provider.go:55-101]().
- Database registry: `map[string]dsess.SqlDatabase` [go/libraries/doltcore/sqle/database_provider.go:68-68]().
- Database locations: `map[string]filesys.Filesys` [go/libraries/doltcore/sqle/database_provider.go:67-67]().

**Responsibilities:**
- Load and cache database instances from the filesystem [go/libraries/doltcore/sqle/database_provider.go:163-170]().
- Handle database creation/drop operations and hooks [go/libraries/doltcore/sqle/database_provider.go:97-98]().
- Manage revision databases (e.g., `mydb/branch1`) via `SessionDatabase` [go/libraries/doltcore/sqle/dsess/session.go:164-172]().
- Coordinate dropped database tracking via `droppedDatabaseManager` [go/libraries/doltcore/sqle/database_provider.go:74-74]().

Sources: [go/libraries/doltcore/sqle/database_provider.go:55-170](), [go/libraries/doltcore/sqle/dsess/session.go:138-146]()

### DoltSession

The `DoltSession` implements `sql.Session` and maintains per-connection state including transaction context, working set modifications, and database-specific state [go/libraries/doltcore/sqle/dsess/session.go:48-75]().

**Key Fields:**
- `dbStates: map[string]*DatabaseSessionState`: Per-database session state [go/libraries/doltcore/sqle/dsess/session.go:65-65]().
- `tempTables: map[string]map[string]sql.Table`: Session-scoped temporary tables [go/libraries/doltcore/sqle/dsess/session.go:66-66]().
- `branchController: *branch_control.Controller`: Branch permissions and access control [go/libraries/doltcore/sqle/dsess/session.go:63-63]().
- `dbCache: *DatabaseCache`: Caching for resolved database states [go/libraries/doltcore/sqle/dsess/session.go:64-64]().

Sources: [go/libraries/doltcore/sqle/dsess/session.go:48-135](), [go/libraries/doltcore/sqle/dsess/database_session_state.go:1-50]()

### Database

The `Database` struct implements `sql.Database` and represents a specific database at a specific revision [go/libraries/doltcore/sqle/database.go:76-88]().

**Key Fields:**
- `ddb: *doltdb.DoltDB`: Underlying Dolt database storage [go/libraries/doltcore/sqle/database.go:80-80]().
- `rsr: env.RepoStateReader`: Reads repository state (current branch, HEAD) [go/libraries/doltcore/sqle/database.go:77-77]().
- `revision: string`: Branch/commit/tag specification [go/libraries/doltcore/sqle/database.go:84-84]().
- `revType: dsess.RevisionType`: Type of revision (branch, commit, etc.) [go/libraries/doltcore/sqle/database.go:87-87]().

Sources: [go/libraries/doltcore/sqle/database.go:76-113](), [go/libraries/doltcore/sqle/database.go:158-166]()

### DoltTable

The `DoltTable` struct implements `sql.Table` and provides SQL access to a Dolt table's data and schema [go/libraries/doltcore/sqle/tables.go:86-103]().

**Structure:**

```mermaid
graph TB
    DoltTable["DoltTable"]
    
    subgraph "Schema"
        DoltSchema["schema.Schema<br/>(Dolt schema)"]
        SQLSchema["sql.PrimaryKeySchema<br/>(GMS schema)"]
    end
    
    subgraph "Data Access"
        LockedRoot["lockedToRoot<br/>(RootValue)"]
        ProjectedCols["projectedCols<br/>(column subset)"]
    end
    
    DoltTable --> DoltSchema
    DoltTable --> SQLSchema
    DoltTable --> LockedRoot
    DoltTable --> ProjectedCols
```

**Key Methods:**
- `LookupForExpressions`: Optimized index lookup for queries [go/libraries/doltcore/sqle/tables.go:117-221]().
- `TableName`: Returns the qualified name including the database schema [go/libraries/doltcore/sqle/tables.go:105-107]().

Sources: [go/libraries/doltcore/sqle/tables.go:86-113](), [go/libraries/doltcore/sqle/tables.go:223-250]()

---

## Query Execution Flow

### Query Path Through Components

```mermaid
sequenceDiagram
    participant Client
    participant SqlEngine
    participant Parser
    participant Analyzer
    participant Session
    participant Provider
    participant Database
    participant Table
    
    Client->>SqlEngine: SQL Query String
    SqlEngine->>Parser: Parse SQL
    Parser->>Analyzer: AST
    Analyzer->>Session: Get Current Context
    Analyzer->>Provider: Resolve Database
    Provider->>Database: Get Database Instance
    Database->>Table: Load DoltTable
    Table-->>Analyzer: sql.Rows
    Analyzer-->>Client: Result Set
```

Sources: [go/libraries/doltcore/sqle/database.go:121-128](), [go/libraries/doltcore/sqle/tables.go:117-162]()

### Table Access Resolution

The table access pattern determines how queries are routed between temporary, system, and user tables.

**Resolution Priority:**
1. Temporary tables (session-scoped) [go/libraries/doltcore/sqle/dsess/session.go:66-66]()
2. System tables (dolt_* tables) [go/libraries/doltcore/sqle/database.go:62-62]()
3. User tables (persisted in RootValue) [go/libraries/doltcore/sqle/database.go:121-128]()

Sources: [go/libraries/doltcore/sqle/database.go:61-67](), [go/libraries/doltcore/sqle/dsess/session.go:158-172]()

---

## Transaction Model

### Transaction Types

Dolt supports two transaction models that coexist:
1. **SQL Transactions**: Standard ACID transactions with `BEGIN/COMMIT/ROLLBACK` [go/libraries/doltcore/sqle/dsess/session.go:79-79]().
2. **Dolt Commits**: Version control commits that persist to the commit graph [go/libraries/doltcore/sqle/dsess/session.go:74-75]().

### Optimistic Concurrency Control

Dolt uses optimistic locking with hash-based conflict detection. Transactions are isolated by operating on specific `RootValue` instances. If the base hash of the database has changed between the start and end of a transaction, a conflict is detected [go/libraries/doltcore/sqle/dsess/transactions.go:1-100]().

Sources: [go/libraries/doltcore/sqle/dsess/transactions.go:1-100](), [go/cmd/dolt/commands/engine/sqlengine.go:128-133]()

---

## Integration Points

### Go-MySQL-Server (GMS) Integration

Dolt integrates with GMS by implementing its core interfaces.

| GMS Interface | Dolt Implementation | Purpose |
|--------------|---------------------|---------|
| `sql.DatabaseProvider` | `DoltDatabaseProvider` | Database registry [go/libraries/doltcore/sqle/database_provider.go:138-138]() |
| `sql.Database` | `Database` | Database operations [go/libraries/doltcore/sqle/database.go:94-94]() |
| `sql.Table` | `DoltTable` | Table data access [go/libraries/doltcore/sqle/tables.go:86-86]() |
| `sql.Session` | `DoltSession` | Session state [go/libraries/doltcore/sqle/dsess/session.go:77-77]() |

Sources: [go/libraries/doltcore/sqle/database_provider.go:138-144](), [go/libraries/doltcore/sqle/database.go:90-113]()

### Engine Configuration

The `SqlEngine` is configured via `SqlEngineConfig`, which defines behavior for read-only modes, server user/password, and system variable overrides [go/cmd/dolt/commands/engine/sqlengine.go:73-105]().

Sources: [go/cmd/dolt/commands/engine/sqlengine.go:73-105](), [go/cmd/dolt/commands/sqlserver/server.go:81-96]()

---

