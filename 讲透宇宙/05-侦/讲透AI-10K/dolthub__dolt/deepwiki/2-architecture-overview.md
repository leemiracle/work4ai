<!-- source: DeepWiki mcp.deepwiki.com · repo dolthub/dolt · page 2 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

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
- [go/libraries/doltcore/diff/diff_stat.go](go/libraries/doltcore/diff/diff_stat.go)
- [go/libraries/doltcore/doltdb/doltdb_test.go](go/libraries/doltcore/doltdb/doltdb_test.go)
- [go/libraries/doltcore/doltdb/durable/artifact_index.go](go/libraries/doltcore/doltdb/durable/artifact_index.go)
- [go/libraries/doltcore/doltdb/durable/index.go](go/libraries/doltcore/doltdb/durable/index.go)
- [go/libraries/doltcore/doltdb/durable/table.go](go/libraries/doltcore/doltdb/durable/table.go)
- [go/libraries/doltcore/doltdb/root_val.go](go/libraries/doltcore/doltdb/root_val.go)
- [go/libraries/doltcore/doltdb/table.go](go/libraries/doltcore/doltdb/table.go)
- [go/libraries/doltcore/doltdb/table_test.go](go/libraries/doltcore/doltdb/table_test.go)
- [go/libraries/doltcore/merge/merge.go](go/libraries/doltcore/merge/merge.go)
- [go/libraries/doltcore/merge/merge_test.go](go/libraries/doltcore/merge/merge_test.go)
- [go/libraries/doltcore/remotestorage/chunk_store.go](go/libraries/doltcore/remotestorage/chunk_store.go)
- [go/libraries/doltcore/schema/tag.go](go/libraries/doltcore/schema/tag.go)
- [go/libraries/doltcore/sqle/database.go](go/libraries/doltcore/sqle/database.go)
- [go/libraries/doltcore/sqle/database_provider.go](go/libraries/doltcore/sqle/database_provider.go)
- [go/libraries/doltcore/sqle/dsess/database_session_state.go](go/libraries/doltcore/sqle/dsess/database_session_state.go)
- [go/libraries/doltcore/sqle/dsess/session.go](go/libraries/doltcore/sqle/dsess/session.go)
- [go/libraries/doltcore/sqle/dsess/session_cache.go](go/libraries/doltcore/sqle/dsess/session_cache.go)
- [go/libraries/doltcore/sqle/dsess/session_state_adapter.go](go/libraries/doltcore/sqle/dsess/session_state_adapter.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go](go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_harness.go](go/libraries/doltcore/sqle/enginetest/dolt_harness.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_queries.go)
- [go/libraries/doltcore/sqle/tables.go](go/libraries/doltcore/sqle/tables.go)
- [go/libraries/doltcore/table/editor/creation/external_build_index.go](go/libraries/doltcore/table/editor/creation/external_build_index.go)
- [go/store/chunks/chunk_store.go](go/store/chunks/chunk_store.go)
- [go/store/chunks/chunk_store_common_test.go](go/store/chunks/chunk_store_common_test.go)
- [go/store/chunks/memory_store.go](go/store/chunks/memory_store.go)
- [go/store/chunks/test_utils.go](go/store/chunks/test_utils.go)
- [go/store/constants/version.go](go/store/constants/version.go)
- [go/store/nbs/benchmarks/block_store_benchmarks.go](go/store/nbs/benchmarks/block_store_benchmarks.go)
- [go/store/nbs/benchmarks/file_block_store.go](go/store/nbs/benchmarks/file_block_store.go)
- [go/store/nbs/benchmarks/null_block_store.go](go/store/nbs/benchmarks/null_block_store.go)
- [go/store/nbs/generational_chunk_store.go](go/store/nbs/generational_chunk_store.go)
- [go/store/nbs/nbs_metrics_wrapper.go](go/store/nbs/nbs_metrics_wrapper.go)
- [go/store/nbs/store.go](go/store/nbs/store.go)
- [go/store/nbs/store_test.go](go/store/nbs/store_test.go)
- [go/store/prolly/sort/external.go](go/store/prolly/sort/external.go)
- [go/store/types/format.go](go/store/types/format.go)
- [go/store/types/value_store.go](go/store/types/value_store.go)

</details>



## Purpose and Scope

This document provides a high-level overview of Dolt's architecture, explaining how the major components fit together to provide a version-controlled SQL database. It covers the layered architecture, core components, and key system flows. For specific details about individual subsystems, see:
- SQL Engine details: [SQL Engine](#3)
- Version control operations: [Version Control System](#4)
- Storage implementation: [Storage System](#5)
- CLI interface: [CLI Interface](#6)

## Layered Architecture

Dolt's architecture is organized into distinct layers, each with specific responsibilities:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["dolt CLI<br/>go/cmd/dolt/dolt.go"]
        SQLClients["MySQL Clients<br/>mysql, JDBC, etc."]
    end
    
    subgraph "SQL Engine Layer"
        Provider["DoltDatabaseProvider<br/>database_provider.go"]
        Database["Database<br/>database.go"]
        Session["DoltSession<br/>dsess/session.go"]
        Tables["DoltTable<br/>tables.go"]
    end
    
    subgraph "Version Control Layer"
        DoltDB["DoltDB<br/>doltdb/doltdb.go"]
        Commit["Commit<br/>datas/commit.go"]
        WorkingSet["WorkingSet<br/>doltdb/workingset.go"]
        RootValue["RootValue<br/>doltdb/root_val.go"]
    end
    
    subgraph "Storage Layer"
        ChunkStore["ChunkStore<br/>store/chunks"]
        NBS["NomsBlockStore<br/>store/nbs/store.go"]
        ProllyTree["Prolly Trees<br/>store/prolly"]
    end
    
    CLI --> Provider
    SQLClients --> Provider
    Provider --> Database
    Database --> Session
    Database --> Tables
    Tables --> DoltDB
    Session --> DoltDB
    DoltDB --> Commit
    DoltDB --> WorkingSet
    DoltDB --> RootValue
    RootValue --> ProllyTree
    ProllyTree --> ChunkStore
    ChunkStore --> NBS
```

**Sources**: [go/cmd/dolt/dolt.go:224-226](), [go/libraries/doltcore/sqle/database_provider.go:55-101](), [go/libraries/doltcore/sqle/database.go:76-88](), [go/libraries/doltcore/sqle/dsess/session.go:48-75](), [go/store/nbs/store.go:97-154]()

### Layer Responsibilities

| Layer | Primary Components | Responsibility |
|-------|-------------------|----------------|
| **User Interface** | CLI, SQL Clients | User interaction, command parsing, connection management |
| **SQL Engine** | Provider, Database, Session, Tables | SQL query processing, transaction management, GMS integration |
| **Version Control** | DoltDB, Commit, WorkingSet, RootValue | Git-like versioning, branch management, commit history |
| **Storage** | ChunkStore, NBS, Prolly Trees | Content-addressable storage, efficient diffs, data persistence |

## Core Components and Their Relationships

### SQL Engine Components

```mermaid
graph TB
    Provider["DoltDatabaseProvider"]
    Database["Database"]
    Session["DoltSession"]
    Table["DoltTable"]
    SessionCache["SessionCache"]
    
    Provider -->|"manages"| Database
    Session -->|"uses"| Provider
    Session -->|"caches"| SessionCache
    Database -->|"provides"| Table
    Database -->|"has"| DoltDB["DoltDB"]
    Session -->|"tracks state"| DBState["DatabaseSessionState"]
    
    DBState -->|"per database"| BranchState["branchState"]
    BranchState -->|"working"| WorkingRoot["Working Root"]
    BranchState -->|"staged"| StagedRoot["Staged Root"]
    BranchState -->|"head"| HeadCommit["HEAD Commit"]
```

**DoltDatabaseProvider** (`DoltDatabaseProvider` struct in [go/libraries/doltcore/sqle/database_provider.go:55-101]()): The top-level component that manages all databases. It maintains:
- A map of database names to `SqlDatabase` instances [go/libraries/doltcore/sqle/database_provider.go:68]()
- Database locations on the filesystem [go/libraries/doltcore/sqle/database_provider.go:67]()
- SQL functions and table functions [go/libraries/doltcore/sqle/database_provider.go:69-70]()
- A cache of git remote `DoltDB` instances [go/libraries/doltcore/sqle/database_provider.go:99]()

**Database** (`Database` struct in [go/libraries/doltcore/sqle/database.go:76-88]()): Represents a single Dolt database with version control capabilities. Key fields:
- `ddb`: The underlying `*doltdb.DoltDB` instance [go/libraries/doltcore/sqle/database.go:80]()
- `rsr`: Repository state reader for reading current branch/head [go/libraries/doltcore/sqle/database.go:77]()
- `revision`: Optional revision specifier (branch name, commit hash, etc.) [go/libraries/doltcore/sqle/database.go:84]()

**DoltSession** (`DoltSession` struct in [go/libraries/doltcore/sqle/dsess/session.go:48-75]()): Manages per-connection state. Contains:
- `dbStates`: Map of database names to `DatabaseSessionState` [go/libraries/doltcore/sqle/dsess/session.go:65]()
- `provider`: Reference to the `DoltDatabaseProvider` [go/libraries/doltcore/sqle/dsess/session.go:49]()
- `tempTables`: Session-specific temporary tables [go/libraries/doltcore/sqle/dsess/session.go:66]()
- `branchController`: Branch permission management [go/libraries/doltcore/sqle/dsess/session.go:63]()

**Sources**: [go/libraries/doltcore/sqle/database_provider.go:55-101](), [go/libraries/doltcore/sqle/database.go:76-88](), [go/libraries/doltcore/sqle/dsess/session.go:48-75]()

### Version Control Components

```mermaid
graph TB
    DoltDB["DoltDB"]
    Commit["Commit"]
    WorkingSet["WorkingSet"]
    RootValue["RootValue"]
    ValueReadWriter["ValueReadWriter"]
    
    DoltDB -->|"uses"| ValueReadWriter
    DoltDB -->|"resolves"| Commit
    DoltDB -->|"manages"| WorkingSet
    WorkingSet -->|"working"| RootValue
    WorkingSet -->|"staged"| RootValue
    Commit -->|"root"| RootValue
    RootValue -->|"tables"| TableMap["Map of Tables"]
```

**DoltDB**: The central version control component that coordinates access to commits, branches, and roots. It manages the `WorkingSet`, which represents the mutable state of a branch, including the working root (uncommitted changes) and staged root.

**Commit**: Immutable commit objects containing a root hash referencing a `RootValue`, parent commit references, and metadata (author, message, timestamp).

**RootValue**: An immutable snapshot of the entire database at a point in time, containing all tables and their schemas.

**Sources**: [go/libraries/doltcore/sqle/database.go:80](), [go/libraries/doltcore/sqle/dsess/session.go:176-200]()

### Storage Layer Components

```mermaid
graph TB
    ChunkStore["chunks.ChunkStore<br/>interface"]
    NBS["NomsBlockStore"]
    TableFile["TableFile"]
    MemTable["memTable"]
    Manifest["manifest"]
    
    NBS -->|"implements"| ChunkStore
    NBS -->|"writes to"| MemTable
    NBS -->|"reads from"| TableFile
    NBS -->|"manages"| Manifest
    
    TableFile -->|"stored in"| LocalFS["Local FS<br/>.dolt/noms"]
    TableFile -->|"or"| S3["S3/GCS/Azure"]
    
    MemTable -->|"flushes to"| TableFile
    Manifest -->|"tracks"| TableFile
```

**NomsBlockStore** (NBS) (`NomsBlockStore` struct in [go/store/nbs/store.go:97-154]()): The primary chunk storage implementation. It manages `memTable` for buffering writes and `TableFile` for persistent storage.

**memTable**: In-memory write buffer that accumulates chunks before flushing to disk [go/store/nbs/store.go:112]().

**Manifest**: Tracks the current set of table files and the root hash of the chunk graph [go/store/nbs/store.go:99]().

**Sources**: [go/store/nbs/store.go:97-154](), [go/store/nbs/store.go:63-77]()

## SQL Query Execution Flow

This diagram shows how a SQL query flows through the system:

```mermaid
sequenceDiagram
    participant Client as MySQL Client
    participant Session as DoltSession
    participant Provider as DoltDatabaseProvider
    participant Database as Database
    participant Table as DoltTable
    participant DoltDB as DoltDB
    participant Root as RootValue
    participant NBS as NomsBlockStore
    
    Client->>Session: Execute Query
    
    Session->>Provider: SessionDatabase()<br/>database_provider.go
    Provider->>Database: Return Database instance
    
    Session->>Database: GetDoltDBTableInsensitiveWithRoot()
    Note over Database: database.go:121-123
    
    Database->>Session: Get DatabaseSessionState
    Note over Session: lookupDbState()<br/>session.go:176-200
    
    Database->>Table: NewDoltTable()
    Note over Table: tables.go:223-232
    
    Table->>Root: GetTable()
    
    Note over Table: Query execution<br/>LookupForExpressions()
    Note over Table: tables.go:117-221
    
    Table->>NBS: Read chunks
    NBS->>Table: Return data
    
    Table->>Client: Return rows
```

**Key Steps**:

1. **Session State Lookup** ([go/libraries/doltcore/sqle/dsess/session.go:176-200]()): `DoltSession.lookupDbState` retrieves the `branchState` for the requested database and revision.

2. **Database Resolution** ([go/libraries/doltcore/sqle/database_provider.go:164-169]()): `DoltDatabaseProvider` provides access to session-specific database instances.

3. **Table Resolution** ([go/libraries/doltcore/sqle/database.go:121-128]()): `TableResolver` (embedded in `Database`) handles name resolution against a specific `RootValue`.

4. **Table Access** ([go/libraries/doltcore/sqle/tables.go:223-232]()): `NewDoltTable` instantiates a `DoltTable` which implements the `sql.Table` interface, mapping Dolt's internal schema to GMS types.

5. **Optimized Lookups** ([go/libraries/doltcore/sqle/tables.go:117-221]()): `LookupForExpressions` attempts to use cached strict lookups from the `SessionCache` to speed up equality queries.

**Sources**: [go/libraries/doltcore/sqle/dsess/session.go:176-200](), [go/libraries/doltcore/sqle/database.go:121-128](), [go/libraries/doltcore/sqle/tables.go:117-232]()

## Integration with Go-MySQL-Server (GMS)

Dolt integrates with [go-mysql-server](https://github.com/dolthub/go-mysql-server) to provide MySQL protocol compatibility:

```mermaid
graph TB
    subgraph "GMS Framework"
        Engine["gms.Engine"]
        Analyzer["Analyzer"]
        Catalog["Catalog"]
    end
    
    subgraph "Dolt Implementation"
        Provider["DoltDatabaseProvider<br/>implements sql.MutableDatabaseProvider"]
        Database["Database<br/>implements sql.Database"]
        Table["DoltTable<br/>implements sql.Table"]
    end
    
    subgraph "Dolt Extensions"
        Functions["dolt_* functions<br/>dfunctions/"]
        Procedures["dolt_* procedures<br/>dprocedures/"]
        SystemTables["dolt_* system tables<br/>dtables/"]
    end
    
    Engine --> Analyzer
    Analyzer --> Catalog
    Catalog --> Provider
    Provider --> Database
    Database --> Table
    
    Engine --> Functions
    Engine --> Procedures
    Database --> SystemTables
```

**GMS Interface Implementations**:

- `sql.DatabaseProvider`: [go/libraries/doltcore/sqle/database_provider.go:138]()
- `sql.Database`: [go/libraries/doltcore/sqle/database.go:94]()
- `sql.VersionedDatabase`: Enables `AS OF` queries [go/libraries/doltcore/sqle/database.go:104]()
- `sql.Table`: [go/libraries/doltcore/sqle/tables.go:87]()

**Dolt-Specific Extensions**:

1. **Functions**: `dolt_version()` and others are registered via `dfunctions` [go/cmd/dolt/dolt.go:196]().
2. **Procedures**: Version control operations like `dolt_add` and `dolt_commit` are exposed as stored procedures [go/libraries/doltcore/sqle/database.go:48]().
3. **System Tables**: Tables like `dolt_log` and `dolt_status` provide access to the version control metadata [go/libraries/doltcore/sqle/database.go:50]().

**Sources**: [go/libraries/doltcore/sqle/database_provider.go:138-144](), [go/libraries/doltcore/sqle/database.go:90-113](), [go/libraries/doltcore/sqle/tables.go:85-103]()

## CLI and Server Execution Paths

Dolt can run in two modes, each with different initialization paths:

### CLI Mode

Entry point: [go/cmd/dolt/dolt.go:224-227]()

Key steps:
1. Parse command-line arguments using `globalArgParser` [go/cmd/dolt/dolt.go:179]().
2. Execute the specific command (e.g., `SqlCmd` for `dolt sql`) [go/cmd/dolt/commands/sql.go:132]().
3. Commands requiring database access load the environment using `env` logic [go/cmd/dolt/dolt.go:160-167]().

### Server Mode

Entry point: [go/cmd/dolt/commands/sqlserver/server.go:106-123]()

Key steps:
1. Validate configuration and initialize logging [go/cmd/dolt/commands/sqlserver/server.go:128-184]().
2. Initialize the `SqlEngine` via the `ProviderFactory` [go/cmd/dolt/commands/sqlserver/server.go:90-96]().
3. Start the MySQL-compatible server listener [go/cmd/dolt/commands/sqlserver/server.go:106]().

**Sources**: [go/cmd/dolt/dolt.go:178-227](), [go/cmd/dolt/commands/sql.go:119-146](), [go/cmd/dolt/commands/sqlserver/server.go:81-123]()

## Multi-Database and Revision Support

Dolt supports accessing multiple databases simultaneously and querying specific historical revisions:

- **Revision Databases**: Syntax like `db/branch` allows selecting a specific branch or commit as a database [go/libraries/doltcore/sqle/dsess/session.go:177-195]().
- **Revision Type**: Databases can be of type `RevisionTypeBranch`, `RevisionTypeCommit`, or `RevisionTypeTag` [go/libraries/doltcore/sqle/database.go:190-192]().
- **Branch Revisioning**: `Database.WithBranchRevision` creates a new database handle pinned to a specific branch [go/libraries/doltcore/sqle/database.go:158-166]().

**Sources**: [go/libraries/doltcore/sqle/dsess/session.go:176-200](), [go/libraries/doltcore/sqle/database.go:158-192]()

---

