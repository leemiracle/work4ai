# Page: Dolt Overview

# Dolt Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [go/cmd/dolt/commands/add.go](go/cmd/dolt/commands/add.go)
- [go/cmd/dolt/commands/branch.go](go/cmd/dolt/commands/branch.go)
- [go/cmd/dolt/commands/checkout.go](go/cmd/dolt/commands/checkout.go)
- [go/cmd/dolt/commands/commit.go](go/cmd/dolt/commands/commit.go)
- [go/cmd/dolt/commands/engine/sqlengine.go](go/cmd/dolt/commands/engine/sqlengine.go)
- [go/cmd/dolt/commands/merge.go](go/cmd/dolt/commands/merge.go)
- [go/cmd/dolt/commands/reset.go](go/cmd/dolt/commands/reset.go)
- [go/cmd/dolt/commands/sql.go](go/cmd/dolt/commands/sql.go)
- [go/cmd/dolt/commands/sqlserver/server.go](go/cmd/dolt/commands/sqlserver/server.go)
- [go/cmd/dolt/commands/sqlserver/sqlserver.go](go/cmd/dolt/commands/sqlserver/sqlserver.go)
- [go/cmd/dolt/commands/status.go](go/cmd/dolt/commands/status.go)
- [go/cmd/dolt/dolt.go](go/cmd/dolt/dolt.go)
- [go/libraries/doltcore/dtestutils/testcommands/multienv.go](go/libraries/doltcore/dtestutils/testcommands/multienv.go)
- [go/libraries/doltcore/env/actions/branch.go](go/libraries/doltcore/env/actions/branch.go)
- [go/libraries/doltcore/env/actions/checkout.go](go/libraries/doltcore/env/actions/checkout.go)
- [go/libraries/doltcore/env/actions/commit.go](go/libraries/doltcore/env/actions/commit.go)
- [go/libraries/doltcore/env/actions/reset.go](go/libraries/doltcore/env/actions/reset.go)
- [go/libraries/doltcore/env/actions/staged.go](go/libraries/doltcore/env/actions/staged.go)
- [go/libraries/doltcore/env/environment.go](go/libraries/doltcore/env/environment.go)
- [go/libraries/doltcore/env/multi_repo_env.go](go/libraries/doltcore/env/multi_repo_env.go)
- [go/libraries/doltcore/env/multi_repo_env_test.go](go/libraries/doltcore/env/multi_repo_env_test.go)
- [go/libraries/doltcore/env/repo_state.go](go/libraries/doltcore/env/repo_state.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go](go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_checkout_helpers.go](go/libraries/doltcore/sqle/dprocedures/dolt_checkout_helpers.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_reset.go](go/libraries/doltcore/sqle/dprocedures/dolt_reset.go)
- [integration-tests/bats/branch.bats](integration-tests/bats/branch.bats)
- [integration-tests/bats/default-values.bats](integration-tests/bats/default-values.bats)
- [integration-tests/bats/tableplus.bats](integration-tests/bats/tableplus.bats)

</details>



## Purpose and Scope

This document provides a high-level introduction to Dolt's architecture and core components. Dolt is a SQL database that combines MySQL-compatible SQL capabilities with Git-like version control. This overview explains how Dolt's dual interfaces (CLI and SQL) work, the major architectural layers, and how data flows through the system.

For detailed terminology and concepts (commits, branches, RootValue, etc.), see [Key Concepts and Terminology](#1.1). For architecture deep-dives, see [Architecture Overview](#2).

## What is Dolt?

Dolt is a version-controlled relational database that provides:
- **MySQL-compatible SQL interface**: Connect via standard MySQL clients and execute SQL queries [README.md:8-10]().
- **Git-like CLI**: Use commands like `dolt add`, `dolt commit`, `dolt branch`, `dolt merge` to version control your data [README.md:48-91]().
- **Content-addressable storage**: All data is stored in a Merkle DAG with efficient diffing capabilities [README.md:5-6]().

The system operates in two primary modes:
1. **CLI mode**: Direct command-line interaction for version control operations via `doltcmd.DoltCommand` [go/cmd/dolt/dolt.go:178]().
2. **SQL Server mode**: MySQL protocol server for SQL queries and version control via SQL procedures [go/cmd/dolt/commands/sqlserver/server.go:106-109]().

Sources: [go/cmd/dolt/dolt.go](), [README.md](), [go/cmd/dolt/commands/sqlserver/server.go]()

## Dual Interface Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI<br/>(dolt commands)"]
        MySQLClient["MySQL Client<br/>(mysql, TablePlus, etc.)"]
    end
    
    subgraph "Command Layer"
        DoltCommand["doltcmd.DoltCommand<br/>(cli.Command implementations)"]
        SqlServerCmd["sqlserver.SqlServerCmd<br/>(go/cmd/dolt/commands/sqlserver/sqlserver.go)"]
    end
    
    subgraph "Execution Layer"
        Actions["env/actions<br/>(commit, merge, checkout)"]
        SqlEngine["engine.SqlEngine<br/>(go/cmd/dolt/commands/engine/sqlengine.go)"]
        Server["sqlserver.Serve<br/>(go/cmd/dolt/commands/sqlserver/server.go)"]
    end
    
    subgraph "Data Layer"
        DoltDB["doltdb.DoltDB<br/>(go/libraries/doltcore/doltdb/doltdb.go)"]
        DoltEnv["env.DoltEnv<br/>(go/libraries/doltcore/env/environment.go)"]
    end
    
    CLI --> DoltCommand
    MySQLClient --> Server
    
    DoltCommand --> Actions
    SqlServerCmd --> Server
    Server --> SqlEngine
    
    Actions --> DoltEnv
    SqlEngine --> DoltDB
    
    DoltEnv --> DoltDB
```

**CLI Interface**: Implemented via `cli.Command` interface with Git-like commands defined in `go/cmd/dolt/commands` package [go/cmd/dolt/dolt.go:42-50](). Each command (e.g., `CommitCmd` [go/cmd/dolt/commands/commit.go:62](), `MergeCmd` [go/cmd/dolt/commands/merge.go:64]()) operates on `env.DoltEnv` which provides access to the underlying `doltdb.DoltDB` [go/libraries/doltcore/env/environment.go:82-105]().

**SQL Interface**: The `sql-server` command starts a server that implements the MySQL wire protocol [go/cmd/dolt/commands/sqlserver/server.go:106-123](). SQL queries are executed by the `engine.SqlEngine` which packages the context necessary to run queries against Dolt databases [go/cmd/dolt/commands/engine/sqlengine.go:59-66]().

Sources: [go/cmd/dolt/dolt.go:72-94](), [go/cmd/dolt/commands/sql.go:119-121](), [go/cmd/dolt/commands/sqlserver/server.go:106-109](), [go/cmd/dolt/commands/engine/sqlengine.go:59-66](), [go/libraries/doltcore/env/environment.go:82-105]()

## System Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["dolt CLI"]
        SQLClients["MySQL Clients"]
    end
    
    subgraph "SQL Engine Layer"
        Provider["DoltDatabaseProvider<br/>(sqle.DoltDatabaseProvider)"]
        Engine["SqlEngine<br/>(engine.SqlEngine)"]
        Session["DoltSession<br/>(dsess.DoltSession)"]
    end
    
    subgraph "Version Control Layer"
        Commands["Version Control Actions<br/>(env/actions)"]
        DoltDB["DoltDB<br/>(doltdb.DoltDB)"]
        MultiEnv["MultiRepoEnv<br/>(env.MultiRepoEnv)"]
    end
    
    subgraph "Storage Layer"
        ChunkStore["ChunkStore<br/>(go/store/chunks/chunk_store.go)"]
        NBS["NomsBlockStore<br/>(go/store/nbs/nbs.go)"]
    end
    
    CLI --> Commands
    SQLClients --> Engine
    
    Engine --> Provider
    Provider --> DoltDB
    
    Commands --> MultiEnv
    MultiEnv --> DoltDB
    
    DoltDB --> ChunkStore
    ChunkStore --> NBS
```

Dolt's architecture consists of four primary layers:

1. **SQL Engine Layer**: Orchestrated by `engine.SqlEngine` [go/cmd/dolt/commands/engine/sqlengine.go:59](), which manages the `DoltDatabaseProvider` [go/cmd/dolt/commands/engine/sqlengine.go:60](). It handles session creation via `dsess.DoltSession` [go/cmd/dolt/commands/engine/sqlengine.go:68](). For details, see [SQL Engine](#3).

2. **Version Control Layer**: Provides Git-like semantics through `doltdb.DoltDB`. The `env.MultiRepoEnv` manages multiple repository environments simultaneously [go/libraries/doltcore/env/multi_repo_env.go:49-54](). Operations like branch renaming [go/libraries/doltcore/env/actions/branch.go:36]() or deletion [go/libraries/doltcore/env/actions/branch.go:146]() are implemented in `env/actions`. For details, see [Version Control System](#4).

3. **Storage Layer**: Uses content-addressable storage. Data is stored in chunks via `ChunkStore` and the `NomsBlockStore` (NBS) implementation [go/libraries/doltcore/env/multi_repo_env.go:32](). For details, see [Storage System](#5).

4. **Application Layer**: Users interact via CLI commands (defined in `go/cmd/dolt/commands`) or MySQL clients connecting to `sqlserver` [go/cmd/dolt/commands/sqlserver/server.go:106](). For details, see [CLI Interface](#6).

Sources: [go/cmd/dolt/commands/engine/sqlengine.go:59-66](), [go/libraries/doltcore/env/multi_repo_env.go:49-54](), [go/libraries/doltcore/env/environment.go:82-105](), [go/libraries/doltcore/env/actions/branch.go:36-82]()

## Core Component Interactions

### SQL Query Execution Flow

SQL queries are processed by the `SqlEngine` which integrates `go-mysql-server` (GMS) with Dolt's storage [go/cmd/dolt/commands/engine/sqlengine.go:25-27](). When a query is executed, the engine uses a `sessionFactory` to produce a `dsess.DoltSession` [go/cmd/dolt/commands/engine/sqlengine.go:68](), which tracks the state of the connection, including the current working set and roots for the active database.

Sources: [go/cmd/dolt/commands/engine/sqlengine.go:59-70](), [go/cmd/dolt/commands/sql.go:115-117]()

### Version Control Workflow

```mermaid
graph LR
    Working["Working Root<br/>(uncommitted)"]
    Staged["Staged Root<br/>(dolt add)"]
    Commit["Commit<br/>(dolt commit)"]
    Branch["Branch Ref<br/>(refs/heads/main)"]
    
    Working -->|"dolt add"| Staged
    Staged -->|"dolt commit"| Commit
    Commit --> Branch
    
    Branch -.->|"dolt checkout"| Working
```

**Version Control Operations**: The working state is maintained in the `env.DoltEnv` [go/libraries/doltcore/env/environment.go:82](). When `dolt commit` is executed via the CLI, it calls `performCommit` [go/cmd/dolt/commands/commit.go:100](), which interacts with the SQL engine to execute a `DOLT_COMMIT` stored procedure [go/cmd/dolt/commands/commit.go:163](). Similarly, `dolt checkout` is exposed via the `doltCheckout` stored procedure [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:55]().

Sources: [go/cmd/dolt/commands/commit.go:100-191](), [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:55-61](), [go/libraries/doltcore/env/environment.go:82-105]()

## Database and Session Management

**Multi-Database Support**: `env.MultiRepoEnv` allows Dolt to serve multiple databases from a single directory [go/libraries/doltcore/env/multi_repo_env.go:150-157](). Each database is identified by a name, typically derived from its directory name [go/libraries/doltcore/env/multi_repo_env.go:181]().

**Session State**: `dsess.DoltSession` maintains the per-connection state, including transaction metadata and the roots for each database being accessed [go/cmd/dolt/commands/engine/sqlengine.go:68](). This enables features like revision-qualified queries (e.g., `SELECT * FROM mydb/mybranch.mytable`).

Sources: [go/libraries/doltcore/env/multi_repo_env.go:49-54](), [go/cmd/dolt/commands/engine/sqlengine.go:59-70]()

## Storage Model

Dolt's storage is built on the `NomsBlockStore` (NBS) [go/libraries/doltcore/env/multi_repo_env.go:32](). This layer manages chunks of data, providing content-addressability. Higher-level structures like Prolly trees are built on top of these chunks to represent tables and indexes efficiently. The `doltdb.DoltDB` class acts as the primary entry point for interacting with this versioned storage [go/libraries/doltcore/env/environment.go:119-124]().

Sources: [go/libraries/doltcore/env/environment.go:119-124](), [go/libraries/doltcore/env/multi_repo_env.go:32-33]()

## Summary

Dolt provides a unique combination of SQL database and version control capabilities through:

1. **Dual interfaces**: CLI for version control operations, SQL for queries and data manipulation [README.md:5-15]().
2. **Layered architecture**: SQL Engine (`SqlEngine`) → Version Control (`DoltDB`) → Storage (`NBS`).
3. **Git-like Workflow**: Support for branching, merging, and commits both via CLI and SQL [README.md:51-91]().
4. **MySQL compatibility**: Standard MySQL protocol and SQL syntax provided by `sql-server` [go/cmd/dolt/commands/sqlserver/server.go:106-109]().

For details on core terminology, see [Key Concepts and Terminology](#1.1).

Sources: [README.md](), [go/cmd/dolt/dolt.go](), [go/cmd/dolt/commands/engine/sqlengine.go]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/show.go](go/cmd/dolt/commands/show.go)
- [go/gen/fb/serial/tag.go](go/gen/fb/serial/tag.go)
- [go/gen/fb/serial/workingset.go](go/gen/fb/serial/workingset.go)
- [go/libraries/doltcore/diff/diff_stat.go](go/libraries/doltcore/diff/diff_stat.go)
- [go/libraries/doltcore/doltdb/commit.go](go/libraries/doltcore/doltdb/commit.go)
- [go/libraries/doltcore/doltdb/doltdb.go](go/libraries/doltcore/doltdb/doltdb.go)
- [go/libraries/doltcore/doltdb/doltdb_test.go](go/libraries/doltcore/doltdb/doltdb_test.go)
- [go/libraries/doltcore/doltdb/durable/artifact_index.go](go/libraries/doltcore/doltdb/durable/artifact_index.go)
- [go/libraries/doltcore/doltdb/durable/index.go](go/libraries/doltcore/doltdb/durable/index.go)
- [go/libraries/doltcore/doltdb/durable/table.go](go/libraries/doltcore/doltdb/durable/table.go)
- [go/libraries/doltcore/doltdb/hooksdatabase.go](go/libraries/doltcore/doltdb/hooksdatabase.go)
- [go/libraries/doltcore/doltdb/root_val.go](go/libraries/doltcore/doltdb/root_val.go)
- [go/libraries/doltcore/doltdb/table.go](go/libraries/doltcore/doltdb/table.go)
- [go/libraries/doltcore/doltdb/table_test.go](go/libraries/doltcore/doltdb/table_test.go)
- [go/libraries/doltcore/doltdb/workingset.go](go/libraries/doltcore/doltdb/workingset.go)
- [go/libraries/doltcore/merge/merge.go](go/libraries/doltcore/merge/merge.go)
- [go/libraries/doltcore/merge/merge_test.go](go/libraries/doltcore/merge/merge_test.go)
- [go/libraries/doltcore/ref/branch_ref.go](go/libraries/doltcore/ref/branch_ref.go)
- [go/libraries/doltcore/ref/ref.go](go/libraries/doltcore/ref/ref.go)
- [go/libraries/doltcore/ref/ref_spec.go](go/libraries/doltcore/ref/ref_spec.go)
- [go/libraries/doltcore/ref/ref_spec_pattern.go](go/libraries/doltcore/ref/ref_spec_pattern.go)
- [go/libraries/doltcore/ref/ref_spec_pattern_test.go](go/libraries/doltcore/ref/ref_spec_pattern_test.go)
- [go/libraries/doltcore/ref/ref_spec_test.go](go/libraries/doltcore/ref/ref_spec_test.go)
- [go/libraries/doltcore/ref/ref_test.go](go/libraries/doltcore/ref/ref_test.go)
- [go/libraries/doltcore/ref/remote_ref.go](go/libraries/doltcore/ref/remote_ref.go)
- [go/libraries/doltcore/ref/workingset_ref.go](go/libraries/doltcore/ref/workingset_ref.go)
- [go/libraries/doltcore/schema/tag.go](go/libraries/doltcore/schema/tag.go)
- [go/libraries/doltcore/sqle/database_provider_test.go](go/libraries/doltcore/sqle/database_provider_test.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_branch.go](go/libraries/doltcore/sqle/dprocedures/dolt_branch.go)
- [go/libraries/doltcore/table/editor/creation/external_build_index.go](go/libraries/doltcore/table/editor/creation/external_build_index.go)
- [go/serial/tag.fbs](go/serial/tag.fbs)
- [go/serial/workingset.fbs](go/serial/workingset.fbs)
- [go/store/constants/version.go](go/store/constants/version.go)
- [go/store/datas/commit.go](go/store/datas/commit.go)
- [go/store/datas/commit_test.go](go/store/datas/commit_test.go)
- [go/store/datas/database.go](go/store/datas/database.go)
- [go/store/datas/database_common.go](go/store/datas/database_common.go)
- [go/store/datas/database_test.go](go/store/datas/database_test.go)
- [go/store/datas/dataset.go](go/store/datas/dataset.go)
- [go/store/datas/dataset_test.go](go/store/datas/dataset_test.go)
- [go/store/datas/ref_closure.go](go/store/datas/ref_closure.go)
- [go/store/datas/refmap.go](go/store/datas/refmap.go)
- [go/store/datas/tag.go](go/store/datas/tag.go)
- [go/store/datas/tag_test.go](go/store/datas/tag_test.go)
- [go/store/datas/workingset.go](go/store/datas/workingset.go)
- [go/store/prolly/sort/external.go](go/store/prolly/sort/external.go)
- [go/store/types/format.go](go/store/types/format.go)
- [integration-tests/bats/fetch.bats](integration-tests/bats/fetch.bats)

</details>



This document defines the core concepts and terminology used throughout Dolt. It explains how Git-like version control concepts map to database structures and introduces the key data structures that make Dolt work.

## Purpose and Scope

This page introduces the fundamental building blocks of Dolt:
- **Version Control Primitives**: commits, branches, working sets, and how they differ from standard Git.
- **Data Structures**: `RootValue`, `Table`, `Commit`, and `WorkingSet`.
- **Content Addressing**: How hashes are used to identify and retrieve data.
- **SQL Integration**: How version control concepts appear in SQL contexts.

---

## Git Concepts Mapped to Database Concepts

Dolt adapts Git's version control model to work with structured database tables instead of unstructured files.

| Git Concept | Dolt Concept | Description |
|-------------|--------------|-------------|
| Repository | `DoltDB` | A versioned database instance wrapping a `datas.Database` [go/libraries/doltcore/doltdb/doltdb.go:128-142](). |
| Working Directory | Working Root | The current uncommitted state of all tables [go/libraries/doltcore/doltdb/doltdb.go:51](). |
| Staging Area | Staged Root | Tables staged for the next commit [go/libraries/doltcore/doltdb/doltdb.go:52](). |
| Commit | `Commit` | A snapshot of all tables at a point in time [go/libraries/doltcore/doltdb/commit.go:48-53](). |
| Branch | `BranchRef` | A named pointer to a commit [go/libraries/doltcore/ref/branch_ref.go]() |
| Tag | `TagRef` | An immutable named pointer to a commit [go/store/datas/tag.go:35-40]() |
| File | `Table` | A versioned database table with schema and rows [go/libraries/doltcore/doltdb/table.go:67-70](). |
| Merge Conflict | Artifacts | Conflicting row changes stored in an artifact index [go/libraries/doltcore/doltdb/table.go:136-138](). |

**Sources:** [go/libraries/doltcore/doltdb/doltdb.go:48-53](), [go/libraries/doltcore/doltdb/table.go:67-70](), [go/libraries/doltcore/doltdb/commit.go:48-53](), [go/store/datas/tag.go:35-40]()

---

## Diagram: Code Entity Relationships

The following diagram bridges the natural language concepts to the specific Go structs and interfaces used in the Dolt codebase.

```mermaid
graph TB
    subgraph "Version Control Layer"
        BranchRef["ref.BranchRef"]
        WorkingSetRef["ref.WorkingSetRef"]
        Commit["doltdb.Commit"]
        DatasCommit["datas.Commit"]
    end
    
    subgraph "Data Snapshot Layer"
        RootValue["doltdb.RootValue (Interface)"]
        WorkingSet["doltdb.WorkingSet (Struct)"]
    end
    
    subgraph "Table Layer"
        Table["doltdb.Table"]
        DurableTable["durable.Table (Interface)"]
        Schema["schema.Schema"]
        Index["durable.Index (Interface)"]
    end
    
    subgraph "Storage Layer"
        ProllyMap["prolly.Map"]
        NodeStore["tree.NodeStore"]
        ChunkStore["chunks.ChunkStore"]
    end
    
    BranchRef --> Commit
    Commit --> DatasCommit
    WorkingSetRef --> WorkingSet
    
    DatasCommit -- "GetCommittedValue" --> RootValue
    WorkingSet -- "WorkingRoot()" --> RootValue
    WorkingSet -- "StagedRoot()" --> RootValue
    
    RootValue -- "GetTable()" --> Table
    Table --> DurableTable
    DurableTable -- "GetSchema()" --> Schema
    DurableTable -- "GetTableRows()" --> Index
    
    Index -- "ProllyMapFromIndex" --> ProllyMap
    ProllyMap --> NodeStore
    NodeStore --> ChunkStore
```
**Sources:** [go/libraries/doltcore/doltdb/doltdb.go:128-167](), [go/libraries/doltcore/doltdb/root_val.go:59-132](), [go/libraries/doltcore/doltdb/commit.go:48-53](), [go/libraries/doltcore/doltdb/table.go:67-70](), [go/libraries/doltcore/doltdb/durable/index.go:36-58]()

---

## RootValue: Database Snapshots

A `RootValue` is the entry point for a database snapshot. It is an interface that abstracts the underlying storage of tables and metadata.

### Key RootValue Responsibilities
- **Table Management**: Resolving names to `*doltdb.Table` objects via `GetTable` [go/libraries/doltcore/doltdb/root_val.go:87]().
- **Foreign Keys**: Managing the `ForeignKeyCollection` for the entire snapshot [go/libraries/doltcore/doltdb/root_val.go:85]().
- **Schema Namespaces**: Supporting multiple database schemas via `GetDatabaseSchemas` [go/libraries/doltcore/doltdb/root_val.go:80]().
- **Feature Versioning**: Tracking the `FeatureVersion` to ensure codebase compatibility with the data format [go/libraries/doltcore/doltdb/root_val.go:81-82]().

**Sources:** [go/libraries/doltcore/doltdb/root_val.go:59-132]()

---

## Commits: Versioned Snapshots

A `doltdb.Commit` wraps a `datas.Commit` [go/libraries/doltcore/doltdb/commit.go:48-53](). It represents a permanent, immutable point in history.

### Commit Structure and Data Flow
When a commit is created via `NewCommitForValue` [go/store/datas/commit.go:89-95](), Dolt performs the following:
1. **Root Serialization**: The `RootValue` is serialized and written to the `ValueReadWriter` [go/store/datas/commit.go:177-180]().
2. **Ancestry Closure**: A `parents_closure` is generated to allow sub-O(n) common ancestor calculations [go/store/datas/commit.go:49-57]().
3. **Flatbuffer Encoding**: The commit metadata (author, committer, message, timestamp) is encoded into a `serial.Commit` message [go/store/datas/commit.go:106-161]().

```mermaid
graph LR
    subgraph "doltdb.Commit"
        DC["datas.Commit"]
        Parents["[]*datas.Commit"]
    end

    DC -- "Addr()" --> Hash["hash.Hash"]
    DC -- "Height()" --> Height["uint64"]
    DC -- "NomsValue()" --> Msg["serial.Message (Flatbuffer)"]
    
    Msg --> Meta["Author/Committer/Desc"]
    Msg --> RootHash["RootValue Address"]
    Msg --> ParentAddrs["Parent Addresses"]
```
**Sources:** [go/store/datas/commit.go:66-70](), [go/store/datas/commit.go:106-161](), [go/libraries/doltcore/doltdb/commit.go:123-132]()

---

## WorkingSet: Uncommitted State

The `WorkingSet` tracks the state of a branch that is currently being modified. Unlike a `Commit`, a `WorkingSet` is mutable and updated frequently during SQL transactions.

- **Working Root**: The "dirty" state of the database containing all uncommitted changes [go/libraries/doltcore/doltdb/doltdb.go:51]().
- **Staged Root**: The state representing changes that have been "added" but not yet "committed" [go/libraries/doltcore/doltdb/doltdb.go:52]().

### SQL Session Interaction
In a SQL context, the `DoltSession` manages the transition of these roots. A SQL `COMMIT` updates the `WorkingRoot` in the `WorkingSet`, while a `dolt_commit` stored procedure creates a new `Commit` and updates the `HEAD` of the branch [go/libraries/doltcore/sqle/dprocedures/dolt_branch.go:95-113]().

**Sources:** [go/libraries/doltcore/doltdb/doltdb.go:145-147](), [go/libraries/doltcore/doltdb/workingset.go:179-181]()

---

## Tables: Schema and Data

A `doltdb.Table` is a container for a `durable.Table` [go/libraries/doltcore/doltdb/table.go:67-70]().

### Components of a Table
1. **Primary Index**: A `durable.Index` (typically a Prolly Tree) containing the row data [go/libraries/doltcore/doltdb/table.go:75-81]().
2. **Secondary Indexes**: A `durable.IndexSet` containing all non-primary indexes [go/libraries/doltcore/doltdb/table.go:75-81]().
3. **Schema**: The `schema.Schema` defining column tags and types [go/libraries/doltcore/doltdb/table.go:75-81]().
4. **Artifacts**: A `durable.ArtifactIndex` storing merge conflicts and constraint violations [go/libraries/doltcore/doltdb/table.go:136-138]().

**Sources:** [go/libraries/doltcore/doltdb/table.go:67-98](), [go/libraries/doltcore/doltdb/durable/index.go:36-58]()

---

## Prolly Trees: The Core Data Structure

Dolt uses **Prolly Trees** (Probabilistic B-Trees) for its storage layer. They are implemented via `prolly.Map` and wrapped in the `durable.Index` interface [go/libraries/doltcore/doltdb/durable/index.go:174-176]().

### Why Prolly Trees?
- **Content-Addressable**: Every node in the tree is identified by the hash of its content.
- **Structural Sharing**: If two versions of a table share rows, they will share the same physical chunks in storage.
- **Efficient Diffs**: Comparing two trees is efficient due to structural similarity.
- **Deterministic**: The same set of key-value pairs always results in the same tree structure and root hash.

**Sources:** [go/libraries/doltcore/doltdb/durable/index.go:174-205](), [go/store/datas/database_common.go:86-101]()

---

## Terminology Summary Table

| Term | Code Entity | Description |
|------|-------------|-------------|
| **DoltDB** | `doltdb.DoltDB` | High-level wrapper for the versioned database [go/libraries/doltcore/doltdb/doltdb.go:128](). |
| **NodeStore** | `tree.NodeStore` | Interface for reading/writing Prolly Tree nodes to the chunk store [go/store/datas/database_common.go:40](). |
| **ValueReadWriter** | `types.ValueReadWriter` | Interface for persisting Noms values (Commits, Roots) [go/libraries/doltcore/doltdb/doltdb.go:130](). |
| **AddressMap** | `prolly.AddressMap` | A specialized Prolly Map used to map names (like table names) to hashes [go/store/datas/database_common.go:86](). |
| **Dataset** | `datas.Dataset` | A Noms-level primitive representing a named lineage of values [go/store/datas/dataset.go:35-40](). |
| **Tag** | `datas.Tag` | An immutable reference to a specific commit [go/store/datas/tag.go:35-40](). |

**Sources:** [go/libraries/doltcore/doltdb/doltdb.go:128-142](), [go/store/datas/dataset.go:35-40](), [go/store/datas/database_common.go:37-41](), [go/store/datas/tag.go:35-40]()

---

# Page: Architecture Overview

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

# Page: SQL Engine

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

# Page: SQL Server and Configuration

# SQL Server and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/engine/sqlengine.go](go/cmd/dolt/commands/engine/sqlengine.go)
- [go/cmd/dolt/commands/sql.go](go/cmd/dolt/commands/sql.go)
- [go/cmd/dolt/commands/sqlserver/command_line_config.go](go/cmd/dolt/commands/sqlserver/command_line_config.go)
- [go/cmd/dolt/commands/sqlserver/server.go](go/cmd/dolt/commands/sqlserver/server.go)
- [go/cmd/dolt/commands/sqlserver/sqlserver.go](go/cmd/dolt/commands/sqlserver/sqlserver.go)
- [go/cmd/dolt/dolt.go](go/cmd/dolt/dolt.go)
- [go/cmd/dolt/doltversion/version.go](go/cmd/dolt/doltversion/version.go)
- [go/libraries/doltcore/servercfg/serverconfig.go](go/libraries/doltcore/servercfg/serverconfig.go)
- [go/libraries/doltcore/servercfg/testdata/minver_validation.txt](go/libraries/doltcore/servercfg/testdata/minver_validation.txt)
- [go/libraries/doltcore/servercfg/yaml_config.go](go/libraries/doltcore/servercfg/yaml_config.go)
- [go/libraries/doltcore/servercfg/yaml_config_test.go](go/libraries/doltcore/servercfg/yaml_config_test.go)
- [go/libraries/doltcore/sqle/mysql_file_handler/file_handler.go](go/libraries/doltcore/sqle/mysql_file_handler/file_handler.go)
- [go/libraries/utils/file/sync.go](go/libraries/utils/file/sync.go)
- [integration-tests/bats/branch-control.bats](integration-tests/bats/branch-control.bats)
- [integration-tests/bats/caching_sha2_password.bats](integration-tests/bats/caching_sha2_password.bats)
- [integration-tests/bats/cli-hosted.bats](integration-tests/bats/cli-hosted.bats)
- [integration-tests/bats/config.bats](integration-tests/bats/config.bats)
- [integration-tests/bats/create-views.bats](integration-tests/bats/create-views.bats)
- [integration-tests/bats/deleted-branches.bats](integration-tests/bats/deleted-branches.bats)
- [integration-tests/bats/helper/query-server-common.bash](integration-tests/bats/helper/query-server-common.bash)
- [integration-tests/bats/multidb.bats](integration-tests/bats/multidb.bats)
- [integration-tests/bats/push.bats](integration-tests/bats/push.bats)
- [integration-tests/bats/remotes-sql-server.bats](integration-tests/bats/remotes-sql-server.bats)
- [integration-tests/bats/replication-multidb.bats](integration-tests/bats/replication-multidb.bats)
- [integration-tests/bats/sql-branch.bats](integration-tests/bats/sql-branch.bats)
- [integration-tests/bats/sql-create-database.bats](integration-tests/bats/sql-create-database.bats)
- [integration-tests/bats/sql-create-tables.bats](integration-tests/bats/sql-create-tables.bats)
- [integration-tests/bats/sql-load-data.bats](integration-tests/bats/sql-load-data.bats)
- [integration-tests/bats/sql-multi-db.bats](integration-tests/bats/sql-multi-db.bats)
- [integration-tests/bats/sql-privs.bats](integration-tests/bats/sql-privs.bats)
- [integration-tests/bats/sql-server-config-file-generation.bats](integration-tests/bats/sql-server-config-file-generation.bats)
- [integration-tests/bats/sql-server.bats](integration-tests/bats/sql-server.bats)
- [integration-tests/bats/sql-shell.bats](integration-tests/bats/sql-shell.bats)
- [integration-tests/bats/sql-warning-detail.expect](integration-tests/bats/sql-warning-detail.expect)
- [integration-tests/bats/sql-warning-summary.expect](integration-tests/bats/sql-warning-summary.expect)
- [integration-tests/bats/sql.bats](integration-tests/bats/sql.bats)

</details>



## Overview

The `dolt sql-server` component provides a MySQL-compatible SQL server that exposes Dolt databases over the network. This page covers server configuration, startup procedures, privilege management, and runtime behavior.

For information about session and transaction management within the SQL server, see [Session and Transaction Management](3.2). For details on how SQL queries are processed, see [Query Processing and Execution](3.3).

## Server Architecture

The SQL server consists of several cooperating components that handle request processing, database management, and version control integration.

### Core Components

```mermaid
graph TB
    subgraph "CLI Entry Point"
        SqlServerCmd["SqlServerCmd<br/>(commands/sqlserver/sqlserver.go)"]
    end
    
    subgraph "Server Controller"
        Controller["svcs.Controller<br/>Service orchestrator"]
        ValidateConfig["ValidateConfig<br/>Config validation"]
        InitLogging["InitLogging<br/>Logger setup"]
        MetricsServer["MetricsServer<br/>Prometheus metrics"]
        RemotesServer["RemotesServer<br/>DoltHub integration"]
        SQLServer["SQLServer<br/>MySQL protocol handler"]
    end
    
    subgraph "SQL Engine"
        SqlEngine["SqlEngine<br/>(engine/sqlengine.go)"]
        GMSEngine["gms.Engine<br/>go-mysql-server"]
        Analyzer["analyzer.Analyzer<br/>Query analysis"]
    end
    
    subgraph "Database Layer"
        DoltDatabaseProvider["DoltDatabaseProvider<br/>(sqle/database_provider.go)"]
        Database["Database<br/>Per-database instance"]
        DoltSession["DoltSession<br/>Session state"]
    end
    
    subgraph "Configuration"
        YAMLConfig["YAMLConfig<br/>(servercfg/yaml_config.go)"]
        ServerConfig["ServerConfig<br/>Runtime config"]
        CLIFlags["CLI Flags"]
        EnvVars["Environment Variables"]
    end
    
    SqlServerCmd --> Controller
    SqlServerCmd --> YAMLConfig
    CLIFlags --> ServerConfig
    EnvVars --> ServerConfig
    YAMLConfig --> ServerConfig
    
    Controller --> ValidateConfig
    Controller --> InitLogging
    Controller --> MetricsServer
    Controller --> RemotesServer
    Controller --> SQLServer
    
    SQLServer --> SqlEngine
    SqlEngine --> GMSEngine
    SqlEngine --> DoltDatabaseProvider
    GMSEngine --> Analyzer
    
    DoltDatabaseProvider --> Database
    SQLServer --> DoltSession
    DoltSession --> Database
```

Sources: [go/cmd/dolt/commands/sqlserver/sqlserver.go:1-100](), [go/cmd/dolt/commands/sqlserver/server.go:81-96](), [go/libraries/doltcore/servercfg/yaml_config.go:152-170](), [go/cmd/dolt/commands/sqlserver/command_line_config.go:33-66]()

### Configuration Flow

Configuration sources are merged with a defined precedence order. Later sources override earlier ones.

```mermaid
graph LR
    subgraph "Configuration Sources"
        Defaults["Default Values"]
        YAMLFile["YAML Config File<br/>--config flag"]
        CLI["CLI Flags<br/>--host, --port, etc"]
        Env["Environment Variables<br/>DOLT_*"]
    end
    
    subgraph "Configuration Processing"
        Parse["parseConfigAndStartServer<br/>(sqlserver.go)"]
        Merge["Merge Config Layers"]
        Validate["ValidateConfig<br/>(servercfg)"]
    end
    
    subgraph "Runtime Config"
        ServerConfig["ServerConfig"]
        ListenerCfg["ListenerConfig<br/>host, port"]
        BehaviorCfg["BehaviorConfig<br/>read_only, autocommit"]
        UserCfg["UserConfig<br/>name, password"]
        PerformanceCfg["PerformanceConfig<br/>query_parallelism"]
        MetricsCfg["MetricsConfig<br/>labels, host, port"]
    end
    
    Defaults --> Merge
    YAMLFile --> Merge
    CLI --> Merge
    Env --> Merge
    
    Merge --> Parse
    Parse --> Validate
    Validate --> ServerConfig
    
    ServerConfig --> ListenerCfg
    ServerConfig --> BehaviorCfg
    ServerConfig --> UserCfg
    ServerConfig --> PerformanceCfg
    ServerConfig --> MetricsCfg
```

Sources: [go/cmd/dolt/commands/sqlserver/sqlserver.go:110-150](), [go/libraries/doltcore/servercfg/yaml_config.go:152-175](), [go/cmd/dolt/commands/sqlserver/command_line_config.go:110-189]()

## Configuration Options

### YAML Configuration File

The server accepts a YAML configuration file via the `--config` flag. The YAML structure is organized into logical sections mapped in `YAMLConfig` [go/libraries/doltcore/servercfg/yaml_config.go:152]().

**YAML Configuration Structure:**

| Section | Fields | Description |
|---------|--------|-------------|
| `listener` | `host`, `port`, `max_connections`, `read_timeout_millis`, `write_timeout_millis`, `socket`, `tls_key`, `tls_cert`, `ca_cert`, `require_secure_transport`, `require_client_cert`, `allow_cleartext_passwords` | Network listener settings [go/libraries/doltcore/servercfg/yaml_config.go:83-106]() |
| `behavior` | `read_only`, `autocommit`, `dolt_transaction_commit`, `disable_client_multi_statements`, `event_scheduler`, `auto_gc_behavior`, `branch_activity_tracking` | Server behavior flags [go/libraries/doltcore/servercfg/yaml_config.go:53-74]() |
| `user` | `name`, `password` | Superuser credentials [go/libraries/doltcore/servercfg/yaml_config.go:77-80]() |
| `performance` | `query_parallelism` | Performance tuning [go/libraries/doltcore/servercfg/yaml_config.go:109-112]() |
| `data_dir` | (string) | Path to database directory [go/libraries/doltcore/servercfg/yaml_config.go:161-161]() |
| `cfg_dir` | (string) | Path to configuration directory [go/libraries/doltcore/servercfg/yaml_config.go:162-162]() |
| `privilege_file` | (string) | Path to privileges database [go/libraries/doltcore/servercfg/yaml_config.go:165-165]() |
| `branch_control_file` | (string) | Path to branch control database [go/libraries/doltcore/servercfg/yaml_config.go:166-166]() |
| `system_variables` | (map) | MySQL system variables [go/libraries/doltcore/servercfg/yaml_config.go:168-168]() |
| `metrics` | `labels`, `host`, `port`, `tls_cert`, `tls_key`, `tls_ca`, `jwks`, `jwt_required_for_localhost` | Prometheus metrics configuration [go/libraries/doltcore/servercfg/yaml_config.go:114-123]() |
| `remotesapi` | `port`, `read_only` | Remote API settings [go/libraries/doltcore/servercfg/yaml_config.go:125-128]() |
| `mcp_server` | `port`, `user`, `password`, `database` | Multi-Cloud Protocol server settings [go/libraries/doltcore/servercfg/yaml_config.go:139-144]() |

Sources: [go/libraries/doltcore/servercfg/yaml_config.go:52-175](), [integration-tests/bats/sql-server.bats:28-44]()

### CLI Flags

Command-line flags override YAML configuration values. These are parsed into a `commandLineServerConfig` struct [go/cmd/dolt/commands/sqlserver/command_line_config.go:33]().

**Common CLI Flags:**

| Flag | Type | Description | Default |
|------|------|-------------|---------|
| `--host`, `-H` | string | Host address to bind to | `localhost` |
| `--port`, `-P` | int | Port to listen on | `3306` |
| `--config` | string | Path to YAML config file | none |
| `--timeout`, `-t` | int | Connection timeout in seconds | `28800` |
| `--readonly`, `-r` | bool | Start server in read-only mode | `false` |
| `--loglevel`, `-l` | string | Logging level (trace, debug, info, etc.) | `info` |
| `--logformat` | string | Log format (text, json) | `text` |
| `--max-connections` | int | Maximum concurrent connections | `100` |
| `--data-dir` | string | Path to database directory | current directory |
| `--socket` | string | Unix socket file path | none |
| `--skip-root-user-initialization` | bool | Do not create the default `root@localhost` user | `false` |
| `--allow-cleartext-passwords` | bool | Allow cleartext passwords over insecure connections | `false` |
| `--privilege-file` | string | Path to the privilege database file | `.doltcfg/privileges.db` |
| `--branch-control-file` | string | Path to the branch control database file | `.doltcfg/branch_control.db` |
| `--event-scheduler` | string | Event scheduler status (ON, OFF, DISABLED) | `OFF` |
| `--mcp-port` | int | Port for the Multi-Cloud Protocol server | none |
| `--mcp-user` | string | Username for MCP server authentication | none |
| `--mcp-password` | string | Password for MCP server authentication | none |
| `--mcp-database` | string | Database for MCP server operations | none |

Sources: [go/cmd/dolt/commands/sqlserver/command_line_config.go:83-105](), [go/cmd/dolt/commands/sqlserver/sqlserver.go:40-63]()

### Configuration Precedence

Configuration values are applied in this order (later overrides earlier):

1. **Default Values** - Defined in `DefaultCommandLineServerConfig()` [go/cmd/dolt/commands/sqlserver/command_line_config.go:83-105]()
2. **YAML Configuration** - Values from the file provided to `--config` [go/libraries/doltcore/servercfg/yaml_config.go:152-175]()
3. **Environment Variables** - `DOLT_ROOT_HOST` and `DOLT_ROOT_PASSWORD` specifically for root user initialization [integration-tests/bats/sql-privs.bats:105-133]()
4. **CLI Flags** - Command-line arguments [go/cmd/dolt/commands/sqlserver/command_line_config.go:110-189]()

## Server Lifecycle

The server initialization and execution are managed by a `svcs.Controller` [go/cmd/dolt/commands/sqlserver/server.go:111-114]().

### Initialization Sequence

```mermaid
graph TD
    Start["Serve function called<br/>(server.go:106)"]
    
    subgraph "Service Registration"
        RegisterValidate["Register ValidateConfigStep"]
        RegisterLog["Register InitLogging"]
        RegisterHeartbeat["Register HeartbeatService"]
        RegisterFailsafes["Register InitFailsafes"]
        RegisterMetrics["Register MetricsServer"]
        RegisterRemotes["Register RemotesServer"]
        RegisterSQL["Register SQLServer"]
    end
    
    subgraph "Service Initialization"
        ValidateConf["ValidateConfig.InitF<br/>servercfg.ValidateConfig"]
        InitLog["InitLogging.InitF<br/>logrus.SetLevel"]
        InitHeartbeat["HeartbeatService.InitF<br/>Sends server heartbeat"]
        InitFailsafes["InitFailsafes.InitF<br/>Sets DoltEnv failsafes"]
        StartMetrics["MetricsServer.StartF<br/>Prometheus HTTP server"]
        StartRemotes["RemotesServer.StartF<br/>gRPC server"]
        StartSQL["SQLServer.StartF<br/>MySQL protocol listener"]
    end
    
    subgraph "SQL Server Setup"
        CreateEngine["NewSqlEngine<br/>(sqlengine.go:110)"]
        InitProvider["DoltDatabaseProvider<br/>Load databases"]
        InitPrivs["mysql_db.LoadPrivilegeData<br/>Load privilege file"]
        CreateListener["server.NewServer<br/>MySQL listener"]
    end
    
    Start --> RegisterValidate
    RegisterValidate --> RegisterLog
    RegisterLog --> RegisterHeartbeat
    RegisterHeartbeat --> RegisterFailsafes
    RegisterFailsafes --> RegisterMetrics
    RegisterMetrics --> RegisterRemotes
    RegisterRemotes --> RegisterSQL
    
    RegisterSQL --> ValidateConf
    ValidateConf --> InitLog
    InitLog --> InitHeartbeat
    InitHeartbeat --> InitFailsafes
    InitFailsafes --> StartMetrics
    StartMetrics --> StartRemotes
    StartRemotes --> StartSQL
    
    StartSQL --> CreateEngine
    CreateEngine --> InitProvider
    InitProvider --> InitPrivs
    InitPrivs --> CreateListener
```

Sources: [go/cmd/dolt/commands/sqlserver/server.go:106-200](), [go/cmd/dolt/commands/engine/sqlengine.go:110-157]()

### Unix Sockets vs TCP

Dolt supports both TCP and Unix domain sockets. On non-Windows systems, a socket file (e.g., `dolt.<PORT>.sock`) is often used in tests to ensure isolation [integration-tests/bats/helper/query-server-common.bash:45-51]().

- **TCP:** Controlled by `--host` and `--port` flags [go/cmd/dolt/commands/sqlserver/sqlserver.go:40-41]().
- **Unix Socket:** Controlled by the `--socket` flag [go/cmd/dolt/commands/sqlserver/sqlserver.go:54]().

Sources: [go/cmd/dolt/commands/sqlserver/command_line_config.go:113-119](), [integration-tests/bats/helper/query-server-common.bash:45-51]()

## Privilege Management

Dolt uses a persistent privilege system stored in a SQLite database, separate from the version-controlled data.

### User and Privilege Storage

- **Privilege File:** Typically `privileges.db` located in the `.doltcfg` directory. This path can be configured using `--privilege-file` or the `privilege_file` YAML field [go/cmd/dolt/commands/sql.go:89-91]().
- **Root Initialization:** On the first run, Dolt creates a `root@localhost` superuser if no users exist [integration-tests/bats/sql-privs.bats:59-69](). This can be skipped with `--skip-root-user-initialization` [integration-tests/bats/sql-privs.bats:169-183]().
- **Environment Overrides:** `DOLT_ROOT_HOST` and `DOLT_ROOT_PASSWORD` can set the initial root credentials [integration-tests/bats/sql-privs.bats:105-117]().

### SQL-based User Management

Users and permissions are managed via standard SQL:
- `CREATE USER 'user'@'host' IDENTIFIED BY 'password';`
- `GRANT ALL PRIVILEGES ON *.* TO 'user'@'host';`
- `DROP USER 'root'@'localhost';`

Sources: [integration-tests/bats/sql-privs.bats:59-99](), [integration-tests/bats/sql.bats:43-60]()

## Multi-Database Setup

Dolt can serve multiple databases from a single `sql-server` instance using the `--data-dir` flag [go/cmd/dolt/commands/sql.go:85]().

### Data Directory Structure

When `--data-dir` is provided, Dolt treats each subdirectory containing a `.dolt` folder as a separate SQL database [integration-tests/bats/sql.bats:102-129]().

```mermaid
graph TB
    DataDir["Data Directory (--data-dir)"]
    DB1["db1/ (.dolt/)"]
    DB2["db2/ (.dolt/)"]
    DB3["db3/ (.dolt/)"]
    
    DataDir --> DB1
    DataDir --> DB2
    DataDir --> DB3
    
    subgraph "SQL Interface"
        ShowDBs["SHOW DATABASES"]
        UseDB["USE db1"]
    end
    
    DB1 -.-> ShowDBs
    DB2 -.-> ShowDBs
    DB3 -.-> ShowDBs
```

Sources: [integration-tests/bats/sql.bats:97-129](), [integration-tests/bats/helper/query-server-common.bash:130-140]()

### Dynamic Database Operations

In multi-database mode, `CREATE DATABASE` and `DROP DATABASE` commands physically create or remove directories and initialize Dolt repositories within the data directory [integration-tests/bats/sql-server.bats:116-119]().

Sources: [integration-tests/bats/sql-server.bats:95-119](), [go/libraries/doltcore/servercfg/yaml_config.go:161-161]()

## Committer Identity

When running as a server, Dolt must determine the author/committer for version control operations (e.g., `dolt_commit`).

1. **Default:** Uses the Dolt configuration (`dolt config`) of the user running the server process [integration-tests/bats/sql-server.bats:56-67]().
2. **Override:** SQL procedures like `dolt_commit` accept an `--author` flag to explicitly set the identity [integration-tests/bats/sql-server.bats:69-74]().

Sources: [integration-tests/bats/sql-server.bats:56-74]()

---

# Page: Session and Transaction Management

# Session and Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/libraries/doltcore/sqle/database.go](go/libraries/doltcore/sqle/database.go)
- [go/libraries/doltcore/sqle/database_provider.go](go/libraries/doltcore/sqle/database_provider.go)
- [go/libraries/doltcore/sqle/dsess/auto_increment_tracker.go](go/libraries/doltcore/sqle/dsess/auto_increment_tracker.go)
- [go/libraries/doltcore/sqle/dsess/database_session_state.go](go/libraries/doltcore/sqle/dsess/database_session_state.go)
- [go/libraries/doltcore/sqle/dsess/globalstate.go](go/libraries/doltcore/sqle/dsess/globalstate.go)
- [go/libraries/doltcore/sqle/dsess/sequence_tracker.go](go/libraries/doltcore/sqle/dsess/sequence_tracker.go)
- [go/libraries/doltcore/sqle/dsess/session.go](go/libraries/doltcore/sqle/dsess/session.go)
- [go/libraries/doltcore/sqle/dsess/session_cache.go](go/libraries/doltcore/sqle/dsess/session_cache.go)
- [go/libraries/doltcore/sqle/dsess/session_state_adapter.go](go/libraries/doltcore/sqle/dsess/session_state_adapter.go)
- [go/libraries/doltcore/sqle/dsess/transactions.go](go/libraries/doltcore/sqle/dsess/transactions.go)
- [go/libraries/doltcore/sqle/dsess/variables.go](go/libraries/doltcore/sqle/dsess/variables.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go](go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_harness.go](go/libraries/doltcore/sqle/enginetest/dolt_harness.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_queries.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_transaction_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_transaction_queries.go)
- [go/libraries/doltcore/sqle/globalstate/global_state.go](go/libraries/doltcore/sqle/globalstate/global_state.go)
- [go/libraries/doltcore/sqle/globalstate/sequence_tracker.go](go/libraries/doltcore/sqle/globalstate/sequence_tracker.go)
- [go/libraries/doltcore/sqle/globalstate/sequences/doc.go](go/libraries/doltcore/sqle/globalstate/sequences/doc.go)
- [go/libraries/doltcore/sqle/globalstate/sequences/state.go](go/libraries/doltcore/sqle/globalstate/sequences/state.go)
- [go/libraries/doltcore/sqle/resolve/resolve_tables.go](go/libraries/doltcore/sqle/resolve/resolve_tables.go)
- [go/libraries/doltcore/sqle/resolve/search_path.go](go/libraries/doltcore/sqle/resolve/search_path.go)
- [go/libraries/doltcore/sqle/system_variables.go](go/libraries/doltcore/sqle/system_variables.go)
- [go/libraries/doltcore/sqle/tables.go](go/libraries/doltcore/sqle/tables.go)

</details>



## Purpose and Scope

This document describes how Dolt manages SQL sessions and transactions, including state tracking across multiple branches, transaction isolation with optimistic locking, and session persistence. For information about the SQL engine itself, see [SQL Engine](#3). For storage-level transaction primitives, see [Chunk Storage (NBS)](#5.2).

## Overview

Dolt's session management extends standard SQL session behavior to support version control operations. Each session maintains independent state for multiple databases and branches simultaneously, enabling features like revision-qualified database access (e.g., `mydb/branch1`) and multi-branch queries within a single connection.

**Key Responsibilities:**
- Track working, staged, and head `RootValue` snapshots per branch.
- Manage transaction isolation with optimistic locking via compare-and-swap (CAS).
- Support concurrent access to multiple branch states through `DatabaseSessionState`.
- Persist session state for server restarts.
- Handle temporary tables and session-specific configuration.

Sources: [go/libraries/doltcore/sqle/dsess/session.go:48-75](), [go/libraries/doltcore/sqle/dsess/database_session_state.go:61-82]()

## Core Components

### DoltSession Structure

```mermaid
graph TB
    DoltSession["DoltSession"]
    BaseSession["sql.BaseSession"]
    DatabaseCache["DatabaseCache"]
    DbStates["map[string]*DatabaseSessionState"]
    TempTables["map[string]map[string]sql.Table"]
    Provider["DoltDatabaseProvider"]
    BranchController["branch_control.Controller"]
    GCSafepointController["gcctx.GCSafepointController"]
    BranchActivityTracker["doltdb.BranchActivityTracker"]
    
    DoltSession --> BaseSession
    DoltSession --> DatabaseCache
    DoltSession --> DbStates
    DoltSession --> TempTables
    DoltSession --> Provider
    DoltSession --> BranchController
    DoltSession --> GCSafepointController
    DoltSession --> BranchActivityTracker
    
    DbStates --> DatabaseSessionState["DatabaseSessionState"]
    DatabaseSessionState --> BranchStates["map[string]*branchState"]
    BranchStates --> BranchState["branchState"]
    BranchState --> WorkingRoot["workingSet.WorkingRoot()"]
    BranchState --> StagedRoot["workingSet.StagedRoot()"]
    BranchState --> HeadCommit["headCommit"]
```

**DoltSession** ([go/libraries/doltcore/sqle/dsess/session.go:48-75]()) wraps a standard `sql.BaseSession` with Dolt-specific state:

- `dbStates map[string]*DatabaseSessionState`: Per-database state indexed by base name.
- `dbCache *DatabaseCache`: Caches database instances for performance.
- `tempTables map[string]map[string]sql.Table`: Session-scoped temporary tables.
- `branchController *branch_control.Controller`: Enforces branch permissions.
- `globalsConf config.ReadWriteConfig`: Session-specific system variables.
- `gcSafepointController *gcctx.GCSafepointController`: Manages garbage collection safepoints.
- `branchActivityTracker *doltdb.BranchActivityTracker`: Tracks branch activity.

**DatabaseSessionState** ([go/libraries/doltcore/sqle/dsess/database_session_state.go:61-82]()) manages state for a single database:

- `heads map[string]*branchState`: Branch states indexed by branch name (case-insensitive).
- `checkedOutRevSpec string`: Currently checked out branch/revision.
- `headCache map[string]*SessionCache`: Query optimization caches persisting across transactions.
- `Err error`: Terminal error state, if any.

**branchState** ([go/libraries/doltcore/sqle/dsess/database_session_state.go:102-124]()) maintains the three-level snapshot hierarchy for a branch:

- `workingSet *doltdb.WorkingSet`: Tracks the current working and staged roots.
- `headCommit *doltdb.Commit`: The commit object representing the branch HEAD.
- `headRoot doltdb.RootValue`: Root value used when a database is tied to a detached root rather than a commit.

Sources: [go/libraries/doltcore/sqle/dsess/session.go:48-136](), [go/libraries/doltcore/sqle/dsess/database_session_state.go:61-124]()

### Session Factory and Initialization

Sessions are created by `NewDoltSession` ([go/libraries/doltcore/sqle/dsess/session.go:102-135]()):

1. Extracts user credentials from configuration (`config.UserNameKey`, `config.UserEmailKey`).
2. Initializes empty `dbStates` and `tempTables` maps.
3. Sets up `branchController` for permission checks.
4. Configures session-specific global variables using the `dolt_sql_server` prefix.
5. Initializes `gcSafepointController` and `branchActivityTracker`.

Database state is lazily initialized when first accessed via `lookupDbState` ([go/libraries/doltcore/sqle/dsess/session.go:176-243]()).

Sources: [go/libraries/doltcore/sqle/dsess/session.go:102-135](), [go/libraries/doltcore/sqle/database_provider.go:163-180]()

## Session Lifecycle

### Session Creation and Context

The session lifecycle follows this pattern:

1. **Creation**: `NewDoltSession` initializes the session with configuration-derived credentials.
2. **Lazy State Loading**: Database state is created on first access via `lookupDbState`.
3. **Initial State Resolution**: `InitialDBState` ([go/libraries/doltcore/sqle/dsess/database_session_state.go:31-51]()) loads the working set and HEAD commit for the current branch.
4. **State Caching**: Branch states are cached in memory for the session duration.

Sessions are associated with SQL contexts via `DSessFromSess(ctx.Session)` ([go/libraries/doltcore/sqle/dsess/session.go:154-156]()).

Sources: [go/libraries/doltcore/sqle/dsess/session.go:154-243](), [go/libraries/doltcore/sqle/database.go:140-142]()

### Session Persistence

`DoltSession` implements `sql.PersistableSession` ([go/libraries/doltcore/sqle/dsess/session.go:78]()) for server restart recovery:

**PersistSession** ([go/libraries/doltcore/sqle/dsess/session.go:406-431]()):
- Invokes the `writeSessProv` function to serialize session state.
- Captures global variables and persistable session settings.

**ValidateSession** ([go/libraries/doltcore/sqle/dsess/session.go:433-456]()):
- Checks if the session is in a terminal error state via `validateErr`.
- Returns `validateErr` if set (used by cluster mode to put a session into a terminal error state).

Sources: [go/libraries/doltcore/sqle/dsess/session.go:406-456]()

## Transaction Management

### Optimistic Locking with Compare-and-Swap

Dolt uses optimistic concurrency control based on hash-addressed storage. Transactions do not acquire locks during execution; instead, they validate at commit time using compare-and-swap (CAS) operations.

```mermaid
sequenceDiagram
    participant Session1
    participant Session2
    participant Database
    participant Storage
    
    Session1->>Database: BEGIN (read working set hash #abc123)
    Session2->>Database: BEGIN (read working set hash #abc123)
    
    Session1->>Session1: Modify data (build new root #def456)
    Session2->>Session2: Modify data (build new root #789abc)
    
    Session1->>Database: COMMIT
    Database->>Storage: CAS: set working set to #def456 if current=#abc123
    Storage-->>Database: Success
    Database-->>Session1: OK
    
    Session2->>Database: COMMIT
    Database->>Storage: CAS: set working set to #789abc if current=#abc123
    Storage-->>Database: Failure (current=#def456)
    Database-->>Session2: Error: ErrRetryTransaction
```

The transaction flow:

1. **Transaction Start**: `NewDoltTransaction` ([go/libraries/doltcore/sqle/dsess/transactions.go:103-128]()) captures the current Noms root hash for all databases in the transaction.
2. **Modifications**: All changes build a new `RootValue` without modifying existing data.
3. **Commit Attempt**: `Commit` ([go/libraries/doltcore/sqle/dsess/transactions.go:176-179]()) uses CAS to atomically update the working set reference.
4. **Conflict Handling**: If CAS fails (someone else committed), the transaction returns `ErrRetryTransaction` ([go/libraries/doltcore/sqle/dsess/transactions.go:44]()).

Sources: [go/libraries/doltcore/sqle/dsess/transactions.go:103-179](), [go/libraries/doltcore/sqle/dsess/session.go:281-315]()

### Working Set Updates

The session maintains a three-level snapshot hierarchy per branch:

- **Working Root**: Uncommitted changes from `INSERT`/`UPDATE`/`DELETE` operations.
- **Staged Root**: Changes explicitly added via `CALL dolt_add(table)`.
- **HEAD Commit**: The last committed state in the branch history.

Key operations:
- `SetWorkingRoot` ([go/libraries/doltcore/sqle/dsess/session.go:351-368]()): Updates the working root in the session state and marks it as dirty.
- `Flush` ([go/libraries/doltcore/sqle/dsess/session.go:370-404]()): Persists dirty working sets to the database using CAS.

Sources: [go/libraries/doltcore/sqle/dsess/session.go:351-404](), [go/libraries/doltcore/sqle/dsess/database_session_state.go:150-152]()

### Transaction Isolation

Dolt provides **snapshot isolation** for all supported transaction levels:

- Transactions read from a consistent `RootValue` snapshot captured at `BEGIN`.
- `DoltTransaction` ([go/libraries/doltcore/sqle/dsess/transactions.go:86-90]()) stores `dbStartPoints` which map database names to their root hashes at the start of the transaction.
- `READ UNCOMMITTED` behavior is not supported; Dolt always ensures consistent snapshot reads.

Sources: [go/libraries/doltcore/sqle/dsess/transactions.go:86-128](), [go/libraries/doltcore/sqle/dsess/session.go:281-315]()

### SQL Transactions vs Dolt Commits

Dolt distinguishes between SQL transactions and Dolt version control commits:

| Aspect | SQL Transaction (`COMMIT`) | Dolt Commit (`dolt_commit`) |
|--------|-------------------------|---------------------------|
| **Primary Goal** | Atomicity of SQL operations | Creation of a persistent history point |
| **Data Targeted** | `WorkingSet` working root | `WorkingSet` staged root -> Commit Object |
| **Concurrency** | CAS on Working Set hash | CAS on Branch Head hash |
| **Implementation** | `DoltTransaction.Commit` | `doltCommit` transactionWrite func |
| **Retry Logic** | Up to 5 retries ([go/libraries/doltcore/sqle/dsess/transactions.go:41]()) | Handled via merge logic if heads diverge |

**Dolt Commit Flow** ([go/libraries/doltcore/sqle/dsess/transactions.go:182-189]()):
1. `doltCommit` is a `transactionWrite` function that updates the working set and commits a pending commit atomically.
2. It validates constraints and conflicts unless overridden by system variables like `@@dolt_allow_commit_conflicts` ([go/libraries/doltcore/sqle/dsess/variables.go:46]()).

Sources: [go/libraries/doltcore/sqle/dsess/transactions.go:41-53](), [go/libraries/doltcore/sqle/dsess/transactions.go:182-218](), [go/libraries/doltcore/sqle/dsess/variables.go:40-85]()

## Multi-Branch Session State

### Revision-Qualified Database Access

Dolt sessions support accessing multiple branch states simultaneously through revision-qualified database names (e.g., `mydb/feature-branch`).

```mermaid
graph TD
    Query["SELECT * FROM `mydb/feature1`.t"]
    SplitRevisionDbName["doltdb.SplitRevisionDbName(dbName)"]
    DoltDatabaseProvider["DoltDatabaseProvider"]
    DoltSession["DoltSession"]
    SessionDatabase["DoltDatabaseProvider.SessionDatabase(ctx, dbName)"]
    LookupDbState["DoltSession.lookupDbState(ctx, dbName)"]
    InitialDBState["SqlDatabase.InitialDBState(ctx)"]
    BranchState["branchState"]

    Query --> SplitRevisionDbName
    SplitRevisionDbName --> BaseName[("baseName: mydb")]
    SplitRevisionDbName --> Revision[("revision: feature1")]

    BaseName --> LookupDbState
    Revision --> LookupDbState

    LookupDbState --> DoltSession
    LookupDbState --> SessionDatabase
    SessionDatabase --> InitialDBState
    InitialDBState --> BranchState
    BranchState --> DoltSession
```

The `lookupDbState` method ([go/libraries/doltcore/sqle/dsess/session.go:176-243]()) handles this resolution:
1. It splits the requested name into a base name and revision.
2. If the revision is specified, it bypasses the session's currently checked-out branch.
3. It loads the `InitialDbState` ([go/libraries/doltcore/sqle/dsess/database_session_state.go:31-51]()) for that specific revision.

Sources: [go/libraries/doltcore/sqle/dsess/session.go:176-243](), [go/libraries/doltcore/sqle/dsess/database_session_state.go:31-51]()

### Session Cache

Each `DatabaseSessionState` manages a `headCache` ([go/libraries/doltcore/sqle/dsess/database_session_state.go:70-73]()) which contains `SessionCache` objects.

**SessionCache** ([go/libraries/doltcore/sqle/dsess/session_cache.go]()) optimizes performance across transactions:
- **Strict Lookup Cache**: Caches `StrictLookup` results for table schemas to speed up index lookups ([go/libraries/doltcore/sqle/tables.go:165-173]()).
- **Auto-Increment Tracker**: Tracks the next auto-increment value for tables within the session ([go/libraries/doltcore/sqle/dsess/auto_increment_tracker.go]()).

Sources: [go/libraries/doltcore/sqle/dsess/database_session_state.go:70-73](), [go/libraries/doltcore/sqle/tables.go:165-173]()

## Temporary Tables

Temporary tables are session-scoped and stored in `DoltSession.tempTables` ([go/libraries/doltcore/sqle/dsess/session.go:66]()).

- They are organized by database name and table name.
- They do not participate in Dolt's version control (no commits or branches).
- They are cleared when the session is closed.

Sources: [go/libraries/doltcore/sqle/dsess/session.go:66]()

---

# Page: Query Processing and Execution

# Query Processing and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/libraries/doltcore/merge/fulltext_rebuild.go](go/libraries/doltcore/merge/fulltext_rebuild.go)
- [go/libraries/doltcore/sqle/database.go](go/libraries/doltcore/sqle/database.go)
- [go/libraries/doltcore/sqle/database_provider.go](go/libraries/doltcore/sqle/database_provider.go)
- [go/libraries/doltcore/sqle/dsess/database_session_state.go](go/libraries/doltcore/sqle/dsess/database_session_state.go)
- [go/libraries/doltcore/sqle/dsess/session.go](go/libraries/doltcore/sqle/dsess/session.go)
- [go/libraries/doltcore/sqle/dsess/session_cache.go](go/libraries/doltcore/sqle/dsess/session_cache.go)
- [go/libraries/doltcore/sqle/dsess/session_state_adapter.go](go/libraries/doltcore/sqle/dsess/session_state_adapter.go)
- [go/libraries/doltcore/sqle/dsess/table_writer.go](go/libraries/doltcore/sqle/dsess/table_writer.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_schema_diff.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_schema_diff.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go](go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_harness.go](go/libraries/doltcore/sqle/enginetest/dolt_harness.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_queries.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_transaction_commit_test.go](go/libraries/doltcore/sqle/enginetest/dolt_transaction_commit_test.go)
- [go/libraries/doltcore/sqle/enginetest/validation.go](go/libraries/doltcore/sqle/enginetest/validation.go)
- [go/libraries/doltcore/sqle/expranalysis/expranalysis.go](go/libraries/doltcore/sqle/expranalysis/expranalysis.go)
- [go/libraries/doltcore/sqle/index/dolt_index_test.go](go/libraries/doltcore/sqle/index/dolt_index_test.go)
- [go/libraries/doltcore/sqle/index/index_reader.go](go/libraries/doltcore/sqle/index/index_reader.go)
- [go/libraries/doltcore/sqle/index/prolly_index_iter.go](go/libraries/doltcore/sqle/index/prolly_index_iter.go)
- [go/libraries/doltcore/sqle/index/prolly_row_iter.go](go/libraries/doltcore/sqle/index/prolly_row_iter.go)
- [go/libraries/doltcore/sqle/index/secondary_iter.go](go/libraries/doltcore/sqle/index/secondary_iter.go)
- [go/libraries/doltcore/sqle/index/testutils.go](go/libraries/doltcore/sqle/index/testutils.go)
- [go/libraries/doltcore/sqle/indexed_dolt_table.go](go/libraries/doltcore/sqle/indexed_dolt_table.go)
- [go/libraries/doltcore/sqle/kvexec/builder.go](go/libraries/doltcore/sqle/kvexec/builder.go)
- [go/libraries/doltcore/sqle/kvexec/count_agg_test.go](go/libraries/doltcore/sqle/kvexec/count_agg_test.go)
- [go/libraries/doltcore/sqle/kvexec/lookup_join.go](go/libraries/doltcore/sqle/kvexec/lookup_join.go)
- [go/libraries/doltcore/sqle/kvexec/lookup_join_test.go](go/libraries/doltcore/sqle/kvexec/lookup_join_test.go)
- [go/libraries/doltcore/sqle/kvexec/merge_join.go](go/libraries/doltcore/sqle/kvexec/merge_join.go)
- [go/libraries/doltcore/sqle/rows.go](go/libraries/doltcore/sqle/rows.go)
- [go/libraries/doltcore/sqle/tables.go](go/libraries/doltcore/sqle/tables.go)
- [go/libraries/doltcore/sqle/temp_table.go](go/libraries/doltcore/sqle/temp_table.go)
- [go/libraries/doltcore/sqle/writer/prolly_fk_indexer.go](go/libraries/doltcore/sqle/writer/prolly_fk_indexer.go)
- [go/libraries/doltcore/sqle/writer/prolly_index_writer.go](go/libraries/doltcore/sqle/writer/prolly_index_writer.go)
- [go/libraries/doltcore/sqle/writer/prolly_index_writer_keyless.go](go/libraries/doltcore/sqle/writer/prolly_index_writer_keyless.go)
- [go/libraries/doltcore/sqle/writer/prolly_table_writer.go](go/libraries/doltcore/sqle/writer/prolly_table_writer.go)
- [go/libraries/doltcore/sqle/writer/prolly_write_session.go](go/libraries/doltcore/sqle/writer/prolly_write_session.go)
- [go/libraries/doltcore/sqle/writer/schema_cache.go](go/libraries/doltcore/sqle/writer/schema_cache.go)
- [go/libraries/doltcore/table/table_iterator.go](go/libraries/doltcore/table/table_iterator.go)
- [go/libraries/doltcore/table/table_iterator_test.go](go/libraries/doltcore/table/table_iterator_test.go)
- [go/store/prolly/benchmark/benchmark_batch_writes_test.go](go/store/prolly/benchmark/benchmark_batch_writes_test.go)
- [go/store/prolly/map_diff_key_range_test.go](go/store/prolly/map_diff_key_range_test.go)
- [go/store/prolly/map_diff_test.go](go/store/prolly/map_diff_test.go)
- [go/store/prolly/map_merge_test.go](go/store/prolly/map_merge_test.go)
- [go/store/prolly/map_range_diff_test.go](go/store/prolly/map_range_diff_test.go)
- [go/store/prolly/sort/external_test.go](go/store/prolly/sort/external_test.go)
- [go/store/prolly/tuple_range_iter.go](go/store/prolly/tuple_range_iter.go)
- [go/store/prolly/tuple_range_iter_test.go](go/store/prolly/tuple_range_iter_test.go)
- [go/store/prolly/tuple_range_test.go](go/store/prolly/tuple_range_test.go)
- [go/store/skip/list.go](go/store/skip/list.go)
- [go/store/skip/list_bench_test.go](go/store/skip/list_bench_test.go)
- [go/store/skip/list_test.go](go/store/skip/list_test.go)
- [go/store/val/extended_comparator.go](go/store/val/extended_comparator.go)
- [go/store/val/keyless_tuple.go](go/store/val/keyless_tuple.go)

</details>



## Purpose and Scope

This document describes how SQL queries are processed and executed in Dolt, covering the flow from query parsing through result generation. It focuses on the integration between go-mysql-server (GMS) and Dolt's versioned storage layer, including table access patterns, data iteration, and write operations.

For information about SQL server configuration and startup, see [SQL Server and Configuration](#3.1). For session state and transaction management, see [Session and Transaction Management](#3.2). For index selection and optimization strategies, see [Indexes and Query Optimization](#3.4).

## Architecture Overview

Dolt's SQL engine is built on `go-mysql-server` (GMS), a MySQL-compatible SQL engine. Dolt provides custom implementations of GMS interfaces (`sql.Database`, `sql.Table`, `sql.Index`) to integrate GMS's query processing with Dolt's versioned storage.

**Query Execution Flow Diagram**

```mermaid
sequenceDiagram
    participant Client as "MySQL Client"
    participant Server as "sql-server"
    participant Engine as "gms.Engine"
    participant Session as "DoltSession"
    participant Provider as "DoltDatabaseProvider"
    participant DB as "Database"
    participant Table as "DoltTable"
    participant Index as "DoltIndex"
    participant Prolly as "prolly.Map"
    participant Storage as "ChunkStore"
    
    Client->>Server: "SQL Query"
    Server->>Engine: "Parse & Analyze"
    Engine->>Session: "GetCurrentDatabase()"
    Session->>Session: "Check SessionCache"
    Engine->>Provider: "Database(dbName)"
    Provider->>DB: "Return Database"
    
    Engine->>DB: "GetTableInsensitive(tableName)"
    DB->>Table: "Load from RootValue"
    Table->>Table: "Load Schema & Indexes"
    
    alt "Index Scan"
        Engine->>Index: "LookupPartitions(ranges)"
        Index->>Index: "Convert to Prolly ranges"
        Index->>Prolly: "IterRange(prollyRange)"
    else "Full Scan"
        Table->>Prolly: "IterAll()"
    end
    
    Prolly->>Storage: "Read chunks"
    Storage->>Prolly: "Return data"
    Prolly->>Table: "Tuples"
    Table->>Engine: "sql.Rows"
    Engine->>Client: "Result Set"
```

**Key Components:**

- **gms.Engine**: Coordinates query parsing (via Vitess sqlparser), analysis, optimization, and execution (via rowexec package).
- **DoltSession**: Implements `sql.Session` and `sql.PersistableSession`, tracks current `RootValue` and transaction state per database [go/libraries/doltcore/sqle/dsess/session.go:48-75]().
- **DoltDatabaseProvider**: Implements `sql.MutableDatabaseProvider`, manages database instances and resolves database names [go/libraries/doltcore/sqle/database_provider.go:55-93]().
- **Database**: Implements `sql.Database` and `sql.VersionedDatabase`, provides table access and manages database-level operations [go/libraries/doltcore/sqle/database.go:76-112]().
- **DoltTable**: Implements `sql.Table`, translates SQL operations to Prolly tree reads/writes [go/libraries/doltcore/sqle/tables.go:86-101]().
- **DoltIndex**: Implements `sql.Index`, providing indexed access to table data.

Sources: [go/libraries/doltcore/sqle/database.go:76-112](), [go/libraries/doltcore/sqle/tables.go:86-101](), [go/libraries/doltcore/sqle/dsess/session.go:48-75](), [go/libraries/doltcore/sqle/database_provider.go:55-93]()

## Query Processing Flow

### Parsing and Analysis

When a query arrives, GMS's parser converts the SQL text into an Abstract Syntax Tree (AST). The `analyzer.Analyzer` then processes this AST through multiple rule passes to produce an optimized logical query plan.

**Query Analysis Pipeline**

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["dolt sql -q 'SELECT...'"]
        Server["MySQL Protocol Connection"]
    end
    
    subgraph "go-mysql-server Parser"
        Parse["sqlparser.Parse(sql)"]
        AST["Abstract Syntax Tree"]
    end
    
    subgraph "Analyzer Passes"
        ResolveDB["resolveDatabase<br/>DoltDatabaseProvider.Database()"]
        ResolveTable["resolveTable<br/>Database.GetTableInsensitive()"]
        ResolveColumns["resolveColumns<br/>DoltTable.Schema()"]
        ValidateSchema["validateSchema"]
        PushdownPredicates["pushdownFilters"]
        IndexSelection["indexSelection<br/>DoltTable.GetIndexes()"]
    end
    
    subgraph "Logical Plan"
        OptimizedPlan["Optimized Query Plan"]
    end
    
    CLI --> Parse
    Server --> Parse
    Parse --> AST
    AST --> ResolveDB
    ResolveDB --> ResolveTable
    ResolveTable --> ResolveColumns
    ResolveColumns --> ValidateSchema
    ValidateSchema --> PushdownPredicates
    PushdownPredicates --> IndexSelection
    IndexSelection --> OptimizedPlan
```

**Analyzer Phases:**

1. **Database Resolution**: `DoltDatabaseProvider` returns the `Database` instance, checking session state for current database.
2. **Table Resolution**: `Database.GetDoltDBTableInsensitiveWithRoot` resolves table names [go/libraries/doltcore/sqle/database.go:121-123]().
3. **Column Resolution**: `DoltTable.Schema()` provides the SQL schema for column validation [go/libraries/doltcore/sqle/tables.go:99-102]().
4. **Schema Validation**: `Database.ValidateSchema` ensures rows fit within storage limits [go/libraries/doltcore/sqle/database.go:168-175]().
5. **Index Selection**: `DoltTable.LookupForExpressions` is used by the optimizer to determine if an index can satisfy equality filters [go/libraries/doltcore/sqle/tables.go:117-221]().

Sources: [go/libraries/doltcore/sqle/database.go:121-123](), [go/libraries/doltcore/sqle/database.go:168-175](), [go/libraries/doltcore/sqle/tables.go:117-221]()

### Table Resolution

`Database` implements `sql.TableResolver` to map SQL table names to table instances. The system supports system tables, diff tables, and user tables.

**Table Resolution Order**

```mermaid
graph TD
    GetTable["Database.GetDoltDBTableInsensitiveWithRoot"]
    CheckPrefix{"Table Name<br/>Prefix?"}
    
    CheckDiff["'dolt_diff_'<br/>prefix?"]
    CheckHistory["'dolt_history_'<br/>prefix?"]
    CheckSystem["System table?<br/>(dolt_log, etc.)"]
    CheckUser["User Table?"]
    
    CreateDiff["dtables.NewDiffTable()"]
    CreateSystem["Create system table"]
    CreateUser["sqle.NewDoltTable()"]
    
    GetTable --> CheckPrefix
    CheckPrefix --> CheckDiff
    CheckPrefix --> CheckHistory
    CheckPrefix --> CheckSystem
    CheckPrefix --> CheckUser
    
    CheckDiff -->|"Match"| CreateDiff
    CheckSystem -->|"Match"| CreateSystem
    CheckUser -->|"Found"| CreateUser
```

**Resolution Details:**

- **User Tables**: Regular tables loaded from `RootValue` via `NewDoltTable` [go/libraries/doltcore/sqle/tables.go:223-231]().
- **System Tables**: Tables like `dolt_log` or `dolt_branches` are resolved via internal logic in the `Database` resolution methods [go/libraries/doltcore/sqle/database.go:121-127]().
- **Index Lookups**: `DoltTable` provides `LookupForExpressions` to accelerate queries using indexes [go/libraries/doltcore/sqle/tables.go:117-221]().

Sources: [go/libraries/doltcore/sqle/tables.go:117-221](), [go/libraries/doltcore/sqle/tables.go:223-231](), [go/libraries/doltcore/sqle/database.go:121-127]()

### Query Execution

Once analysis completes, the `rowexec` package in GMS executes the plan. For table scans, `DoltTable` implements partitioning to enable parallel execution.

**Table Scan Execution Flow**

```mermaid
sequenceDiagram
    participant Executor as "rowexec.tableIter"
    participant Table as "DoltTable"
    participant PartitionIter as "sql.PartitionIter"
    participant Iterator as "prollyIndexIter"
    participant Prolly as "prolly.Map"
    participant Storage as "ChunkStore"
    
    Executor->>Table: "Partitions(ctx)"
    Note over Table: "Partition count based on<br/>rowCount and CPU"
    Table-->>Executor: "sql.PartitionIter"
    
    loop "For each partition"
        Executor->>Table: "PartitionRows(ctx, partition)"
        Table->>Iterator: "newProllyIndexIter()"
        Iterator->>Prolly: "IterRange(keyRange)"
        Prolly->>Storage: "Fetch chunks"
        Iterator-->>Table: "prollyIndexIter"
        Table-->>Executor: "sql.RowIter"
        
        loop "For each row"
            Executor->>Iterator: "Next(ctx)"
            Iterator-->>Executor: "sql.Row"
        end
    end
```

**Partition Calculation:**

`DoltTable` uses dynamic partitioning:
- `MinRowsPerPartition`: 1024 (prod), 2 (test) [go/libraries/doltcore/sqle/tables.go:64-83]().
- `MaxRowsPerPartition`: 32,768 [go/libraries/doltcore/sqle/tables.go:63]().

Sources: [go/libraries/doltcore/sqle/tables.go:60-83]()

## Table Access Layer

### DoltTable Implementation

`DoltTable` bridges GMS's SQL interface with Dolt's storage:

```mermaid
graph TB
    subgraph "DoltTable Structure"
        DT["DoltTable"]
        Fields["<b>Fields:</b><br/>tableName: string<br/>db: SqlDatabase<br/>sch: schema.Schema<br/>sqlSch: sql.PrimaryKeySchema<br/>lockedToRoot: RootValue"]
    end
    
    subgraph "Key Methods"
        Name["TableName() doltdb.TableName"]
        Schema["DatabaseSchema() sql.DatabaseSchema"]
        Lookup["LookupForExpressions() (sql.IndexLookup, ...)"]
        Partitions["Partitions(ctx) (sql.PartitionIter, error)"]
    end
    
    DT --> Fields
    DT --> Name
    DT --> Schema
    DT --> Lookup
    DT --> Partitions
```

`DoltTable` can be locked to a specific `RootValue` via `lockedToRoot`, ensuring that queries against historical data (e.g., `AS OF`) see a consistent snapshot [go/libraries/doltcore/sqle/tables.go:90]().

Sources: [go/libraries/doltcore/sqle/tables.go:88-111](), [go/libraries/doltcore/sqle/tables.go:117-221]()

## Write Operations

### Prolly Table Writers

Write operations (INSERT, UPDATE, DELETE) are handled by `prollyTableWriter`. This component maintains the primary index and all secondary indexes synchronously [go/libraries/doltcore/sqle/writer/prolly_table_writer.go:42-62]().

**prollyTableWriter Operation**

```mermaid
graph TB
    subgraph "Write Operation"
        Insert["Insert(ctx, sqlRow)"]
        Delete["Delete(ctx, sqlRow)"]
        Update["Update(ctx, oldRow, newRow)"]
    end
    
    subgraph "Internal Maintenance"
        Prim["primary indexWriter"]
        Sec["secondary map[string]indexWriter"]
        AI["AutoIncrementTracker"]
    end
    
    Insert --> AI
    Insert --> Prim
    Insert --> Sec
    
    Update --> Prim
    Update --> Sec
    
    Delete --> Prim
    Delete --> Sec
```

**Write Path Details:**

- **Auto-Increment**: The `AutoIncrementTracker` is used to generate and track next values during insertion. The `prollyTableWriter` tracks if an operation affects the auto-increment sequence [go/libraries/doltcore/sqle/writer/prolly_table_writer.go:54-57]().
- **Index Maintenance**: `Insert` calls validate key violations on both primary and secondary indexes before applying changes [go/libraries/doltcore/sqle/writer/prolly_table_writer.go:159-186]().
- **Secondary Indexes**: Secondary writers map index keys to primary keys and are loaded via `getSecondaryProllyIndexWriters` [go/libraries/doltcore/sqle/writer/prolly_table_writer.go:69-112]().

Sources: [go/libraries/doltcore/sqle/writer/prolly_table_writer.go:42-112](), [go/libraries/doltcore/sqle/writer/prolly_table_writer.go:159-186](), [go/libraries/doltcore/sqle/writer/prolly_index_writer.go:35-58]()

### Transaction Integration

Dolt uses an optimistic transaction model managed through `DoltSession` and `DatabaseSessionState`.

- **Session State**: `DatabaseSessionState` records the in-memory DB state for every branch head accessed by the session [go/libraries/doltcore/sqle/dsess/database_session_state.go:61-82]().
- **Branch State**: `branchState` tracks the specific `RootValue` and `writeSession` for a particular branch revision [go/libraries/doltcore/sqle/dsess/database_session_state.go:102-124]().
- **Caching**: The `SessionCache` persists across transactions for immutable data lookups [go/libraries/doltcore/sqle/dsess/database_session_state.go:70-73]().

Sources: [go/libraries/doltcore/sqle/dsess/database_session_state.go:61-124](), [go/libraries/doltcore/sqle/dsess/session.go:48-75]()

---

# Page: Indexes and Query Optimization

# Indexes and Query Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/libraries/doltcore/merge/fulltext_rebuild.go](go/libraries/doltcore/merge/fulltext_rebuild.go)
- [go/libraries/doltcore/schema/collation_comparator.go](go/libraries/doltcore/schema/collation_comparator.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_transaction_commit_test.go](go/libraries/doltcore/sqle/enginetest/dolt_transaction_commit_test.go)
- [go/libraries/doltcore/sqle/index/dolt_index.go](go/libraries/doltcore/sqle/index/dolt_index.go)
- [go/libraries/doltcore/sqle/index/index_reader.go](go/libraries/doltcore/sqle/index/index_reader.go)
- [go/libraries/doltcore/sqle/index/prolly_index_iter.go](go/libraries/doltcore/sqle/index/prolly_index_iter.go)
- [go/libraries/doltcore/sqle/index/prolly_row_iter.go](go/libraries/doltcore/sqle/index/prolly_row_iter.go)
- [go/libraries/doltcore/sqle/index/secondary_iter.go](go/libraries/doltcore/sqle/index/secondary_iter.go)
- [go/libraries/doltcore/sqle/indexed_dolt_table.go](go/libraries/doltcore/sqle/indexed_dolt_table.go)
- [go/libraries/doltcore/sqle/kvexec/builder.go](go/libraries/doltcore/sqle/kvexec/builder.go)
- [go/libraries/doltcore/sqle/kvexec/count_agg_test.go](go/libraries/doltcore/sqle/kvexec/count_agg_test.go)
- [go/libraries/doltcore/sqle/kvexec/lookup_join.go](go/libraries/doltcore/sqle/kvexec/lookup_join.go)
- [go/libraries/doltcore/sqle/kvexec/lookup_join_test.go](go/libraries/doltcore/sqle/kvexec/lookup_join_test.go)
- [go/libraries/doltcore/sqle/kvexec/merge_join.go](go/libraries/doltcore/sqle/kvexec/merge_join.go)
- [go/libraries/doltcore/sqle/rows.go](go/libraries/doltcore/sqle/rows.go)
- [go/libraries/doltcore/table/table_iterator.go](go/libraries/doltcore/table/table_iterator.go)
- [go/libraries/doltcore/table/table_iterator_test.go](go/libraries/doltcore/table/table_iterator_test.go)
- [go/store/prolly/benchmark/benchmark_batch_writes_test.go](go/store/prolly/benchmark/benchmark_batch_writes_test.go)
- [go/store/prolly/map_diff_key_range_test.go](go/store/prolly/map_diff_key_range_test.go)
- [go/store/prolly/map_diff_test.go](go/store/prolly/map_diff_test.go)
- [go/store/prolly/map_merge_test.go](go/store/prolly/map_merge_test.go)
- [go/store/prolly/map_range_diff_test.go](go/store/prolly/map_range_diff_test.go)
- [go/store/prolly/sort/external_test.go](go/store/prolly/sort/external_test.go)
- [go/store/prolly/tree/blob_builder.go](go/store/prolly/tree/blob_builder.go)
- [go/store/prolly/tree/blob_builder_test.go](go/store/prolly/tree/blob_builder_test.go)
- [go/store/prolly/tree/blob_builder_unescape_test.go](go/store/prolly/tree/blob_builder_unescape_test.go)
- [go/store/prolly/tree/node_store.go](go/store/prolly/tree/node_store.go)
- [go/store/prolly/tree/prolly_fields.go](go/store/prolly/tree/prolly_fields.go)
- [go/store/prolly/tree/prolly_fields_test.go](go/store/prolly/tree/prolly_fields_test.go)
- [go/store/prolly/tree/testutils.go](go/store/prolly/tree/testutils.go)
- [go/store/prolly/tuple_range_iter.go](go/store/prolly/tuple_range_iter.go)
- [go/store/prolly/tuple_range_iter_test.go](go/store/prolly/tuple_range_iter_test.go)
- [go/store/prolly/tuple_range_test.go](go/store/prolly/tuple_range_test.go)
- [go/store/skip/list.go](go/store/skip/list.go)
- [go/store/skip/list_bench_test.go](go/store/skip/list_bench_test.go)
- [go/store/skip/list_test.go](go/store/skip/list_test.go)
- [go/store/val/adaptive_value.go](go/store/val/adaptive_value.go)
- [go/store/val/codec.go](go/store/val/codec.go)
- [go/store/val/codec_test.go](go/store/val/codec_test.go)
- [go/store/val/extended_comparator.go](go/store/val/extended_comparator.go)
- [go/store/val/keyless_tuple.go](go/store/val/keyless_tuple.go)
- [go/store/val/tuple_builder.go](go/store/val/tuple_builder.go)
- [go/store/val/tuple_builder_test.go](go/store/val/tuple_builder_test.go)
- [go/store/val/tuple_compare.go](go/store/val/tuple_compare.go)
- [go/store/val/tuple_descriptor.go](go/store/val/tuple_descriptor.go)
- [go/store/val/value_store.go](go/store/val/value_store.go)

</details>



This page details the implementation of `DoltIndex`, the mechanics of index lookups in Prolly trees, and how Dolt optimizes SQL queries through projection mapping, range conversion, and adaptive storage handling.

## Index System Architecture

Dolt's index system bridges the gap between the SQL layer (Go-MySQL-Server) and the underlying content-addressed storage (Prolly trees). Every table in Dolt is fundamentally an index: a Primary Key index (the "clustered" storage) or a secondary index.

### Core Interface: DoltIndex
The `DoltIndex` interface in [go/libraries/doltcore/sqle/index/dolt_index.go:55-65]() extends the standard SQL engine interfaces to provide Dolt-specific metadata, such as the `schema.Schema` of the index and whether it represents a primary key.

```mermaid
classDiagram
    class DoltIndex {
        <<interface>>
        +Schema() schema.Schema
        +IndexSchema() schema.Schema
        +IsPrimaryKey() bool
        +coversColumnsByTag(s *durableIndexState, columns []uint64) bool
    }
    class doltIndex {
        -id string
        -columns []schema.Column
        -tableSch schema.Schema
        -indexSch schema.Schema
        -unique bool
        -comment string
        -vrw types.ValueReadWriter
        -ns tree.NodeStore
        -keyBld *val.TupleBuilder
        -order sql.IndexOrder
        -constrainedToLookupExpression bool
    }
    class CommitIndex {
        +CanSupportOrderBy(sql.Expression) bool
        +CanSupport(c *sql.Context, ranges ...sql.Range) bool
    }
    class BranchNameIndex {
        +ExtendedExpressions(ctx *sql.Context) []string
        +ExtendedColumnExpressionTypes(ctx *sql.Context) []sql.ColumnExpressionType
    }
    DoltIndex <|-- doltIndex
    DoltIndex <|-- CommitIndex
    doltIndex <|-- BranchNameIndex
    doltIndex <|-- CommitIndex
```
Sources: [go/libraries/doltcore/sqle/index/dolt_index.go:55-65](), [go/libraries/doltcore/sqle/index/dolt_index.go:161-176](), [go/libraries/doltcore/sqle/index/dolt_index.go:67-73](), [go/libraries/doltcore/sqle/index/dolt_index.go:87-93]()

## Index Lookups and Range Conversion

Query optimization begins with converting SQL expressions into physical boundaries for scanning Prolly trees.

### Range Logic
Dolt utilizes ranges to bound dimensions of the index.
- **Contiguous Scans**: A range is contiguous if it consists of equality restrictions followed by at most one non-equality restriction.
- **Physical Partitioning**: The system determines the start and end of the scan within the Prolly tree using `aboveStart` and `belowStop` logic to handle inclusive and exclusive boundaries.

### Indexed Table Access
When the optimizer selects an index, it wraps the table in an `IndexedDoltTable` [go/libraries/doltcore/sqle/indexed_dolt_table.go:28-33]().
1. **LookupBuilder**: Creates an `IndexScanBuilder` to prepare the scan [go/libraries/doltcore/sqle/indexed_dolt_table.go:50-61]().
2. **PartitionRows**: Generates a `sql.RowIter` that iterates only over the range defined by the index lookup [go/libraries/doltcore/sqle/indexed_dolt_table.go:71-87]().

Sources: [go/libraries/doltcore/sqle/indexed_dolt_table.go:28-87](), [go/libraries/doltcore/sqle/index/dolt_index.go:100-129]()

## Prolly Index Iterators and Projection Mapping

Dolt uses sophisticated mapping to transform raw Prolly tree tuples into SQL rows efficiently.

### Projection Mappings
The `projectionMappings` function in `prolly_row_iter.go` calculates how to extract fields from storage and place them in the output row. It produces three `val.OrdinalMapping` objects:
- `keyMap`: Indexes to read from the storage key tuple.
- `valMap`: Indexes to read from the storage value tuple.
- `ordMap`: The final destination index in the `sql.Row`.

### Iteration Flow
The `prollyIndexIter` [go/libraries/doltcore/sqle/index/prolly_index_iter.go:33-50]() performs the actual lookup:
1. It scans the **Secondary Index** Prolly map using a range.
2. For each entry, it extracts the Primary Key using a `pkMap` [go/libraries/doltcore/sqle/index/prolly_index_iter.go:104-107]().
3. It performs a point lookup in the **Primary Index** (clustered storage) [go/libraries/doltcore/sqle/index/prolly_index_iter.go:114-116]().
4. It applies the projection mappings to construct the final `sql.Row` via `rowFromTuples` [go/libraries/doltcore/sqle/index/prolly_index_iter.go:179-199]().

```mermaid
sequenceDiagram
    participant Iter as prollyIndexIter
    participant Sec as prolly.Map (Secondary)
    participant Pri as prolly.Map (Primary)
    
    Iter->>Sec: IterRange(rng)
    Sec-->>Iter: idxKey (val.Tuple)
    Note over Iter: pkMap.MapOrdinal() to build Primary Key
    Iter->>Pri: Get(pk)
    Pri-->>Iter: key, value (val.Tuple)
    Note over Iter: tree.GetField(keyDesc, idx, key, ns)
    Iter-->>Iter: return sql.Row
```
Sources: [go/libraries/doltcore/sqle/index/prolly_index_iter.go:99-121](), [go/libraries/doltcore/sqle/index/prolly_index_iter.go:179-199](), [go/store/prolly/tree/prolly_fields.go:42-183]()

## Tuple Handling and Adaptive Storage

To maintain performance while supporting large values (BLOBs/TEXT), Dolt uses a `TupleBuilder` with adaptive encoding.

### Tuple Construction
The `TupleBuilder` [go/store/val/tuple_builder.go:66-75]() manages the serialization of fields into `val.Tuple`. It calculates the `inlineSize` vs `outOfBandSize` to determine if a value should be stored out-of-band in the `ValueStore` [go/store/val/tuple_builder.go:115-157]().

### Adaptive Encodings
Adaptive values can represent inlined data or a 20-byte content address [go/store/val/adaptive_value.go:50-62]().
- **Inlined**: First byte is `0`.
- **Out-of-band**: First byte is a variable-length integer representing the size, followed by the hash address [go/store/val/adaptive_value.go:41-43]().

### Field Retrieval
The `tree.GetField` function [go/store/prolly/tree/prolly_fields.go:42-183]() handles the complexity of these encodings, automatically fetching data from the `NodeStore` for `BytesAddrEnc`, `JSONAddrEnc`, or `StringAdaptiveEnc`.

Sources: [go/store/val/tuple_builder.go:94-177](), [go/store/val/adaptive_value.go:28-50](), [go/store/prolly/tree/prolly_fields.go:42-183]()

## Query Optimization Strategies

### Covering Indexes
If an index contains all columns requested by a query, Dolt uses `prollyCoveringIndexIter` [go/libraries/doltcore/sqle/index/prolly_index_iter.go:210-225](). This avoids the expensive point lookup back into the primary index, as all data is available in the secondary index's keys.

### Join Optimization: Lookup Join
For joins, Dolt can use `lookupJoinKvIter`.
- It iterates through the "outer" (source) table.
- For each row, it builds a key for the "inner" (destination) table.
- It performs a targeted lookup in the inner table's index, significantly reducing the search space compared to a nested loop join.

### Specialized Versioning Indexes
Dolt implements virtual indexes for version control metadata:
- **CommitIndex**: Supports lookups on `to_commit` and `from_commit` columns in diff tables [go/libraries/doltcore/sqle/index/dolt_index.go:181-214]().
- **BranchNameIndex**: Supports virtual branch name lookups for system tables [go/libraries/doltcore/sqle/index/dolt_index.go:67-73]().

Sources: [go/libraries/doltcore/sqle/index/prolly_index_iter.go:210-252](), [go/libraries/doltcore/sqle/index/dolt_index.go:181-214](), [go/libraries/doltcore/sqle/index/dolt_index.go:67-85]()

## Key Implementation Summary

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `DoltIndex` | `go/libraries/doltcore/sqle/index/dolt_index.go` | Main interface for SQL-to-Dolt index integration. |
| `prollyIndexIter` | `go/libraries/doltcore/sqle/index/prolly_index_iter.go` | Handles secondary index scans with primary key lookups. |
| `TupleBuilder` | `go/store/val/tuple_builder.go` | Constructs tuples and manages out-of-band storage thresholds. |
| `NodeStore` | `go/store/prolly/tree/node_store.go` | Reads and writes prolly tree Nodes and content-addressed bytes. |
| `GetField` | `go/store/prolly/tree/prolly_fields.go` | Deserializes specific fields from tuples, handling adaptive storage. |

Sources: [go/libraries/doltcore/sqle/index/dolt_index.go:55-65](), [go/store/val/tuple_builder.go:66-75](), [go/store/prolly/tree/node_store.go:37-63](), [go/store/prolly/tree/prolly_fields.go:42-50]()

---

# Page: System Tables and Functions

# System Tables and Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/libraries/doltcore/doltdb/ignore.go](go/libraries/doltcore/doltdb/ignore.go)
- [go/libraries/doltcore/doltdb/system_table.go](go/libraries/doltcore/doltdb/system_table.go)
- [go/libraries/doltcore/merge/violations_prolly.go](go/libraries/doltcore/merge/violations_prolly.go)
- [go/libraries/doltcore/schema/reserved_tags.go](go/libraries/doltcore/schema/reserved_tags.go)
- [go/libraries/doltcore/sqle/database_test.go](go/libraries/doltcore/sqle/database_test.go)
- [go/libraries/doltcore/sqle/dfunctions/hashof.go](go/libraries/doltcore/sqle/dfunctions/hashof.go)
- [go/libraries/doltcore/sqle/dfunctions/hashof_table.go](go/libraries/doltcore/sqle/dfunctions/hashof_table.go)
- [go/libraries/doltcore/sqle/dfunctions/init.go](go/libraries/doltcore/sqle/dfunctions/init.go)
- [go/libraries/doltcore/sqle/dolt_procedures_diff_table.go](go/libraries/doltcore/sqle/dolt_procedures_diff_table.go)
- [go/libraries/doltcore/sqle/dolt_procedures_history_table.go](go/libraries/doltcore/sqle/dolt_procedures_history_table.go)
- [go/libraries/doltcore/sqle/dolt_schemas_diff_table.go](go/libraries/doltcore/sqle/dolt_schemas_diff_table.go)
- [go/libraries/doltcore/sqle/dolt_schemas_history_table.go](go/libraries/doltcore/sqle/dolt_schemas_history_table.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff_stat.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_diff_stat.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff_summary.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_diff_summary.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_log.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_log.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_log_test.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_log_test.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_patch.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_patch.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_preview_merge_conflicts.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_preview_merge_conflicts.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_preview_merge_conflicts_summary.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_preview_merge_conflicts_summary.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_query_diff.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_query_diff.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_reflog.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_reflog.go)
- [go/libraries/doltcore/sqle/dtables/blame_view.go](go/libraries/doltcore/sqle/dtables/blame_view.go)
- [go/libraries/doltcore/sqle/dtables/branches_table.go](go/libraries/doltcore/sqle/dtables/branches_table.go)
- [go/libraries/doltcore/sqle/dtables/column_diff_table.go](go/libraries/doltcore/sqle/dtables/column_diff_table.go)
- [go/libraries/doltcore/sqle/dtables/commit_ancestors_table.go](go/libraries/doltcore/sqle/dtables/commit_ancestors_table.go)
- [go/libraries/doltcore/sqle/dtables/commit_diff_table.go](go/libraries/doltcore/sqle/dtables/commit_diff_table.go)
- [go/libraries/doltcore/sqle/dtables/commits_table.go](go/libraries/doltcore/sqle/dtables/commits_table.go)
- [go/libraries/doltcore/sqle/dtables/conflicts_tables.go](go/libraries/doltcore/sqle/dtables/conflicts_tables.go)
- [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go](go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go)
- [go/libraries/doltcore/sqle/dtables/constraint_violations.go](go/libraries/doltcore/sqle/dtables/constraint_violations.go)
- [go/libraries/doltcore/sqle/dtables/constraint_violations_prolly.go](go/libraries/doltcore/sqle/dtables/constraint_violations_prolly.go)
- [go/libraries/doltcore/sqle/dtables/diff_iter.go](go/libraries/doltcore/sqle/dtables/diff_iter.go)
- [go/libraries/doltcore/sqle/dtables/diff_table.go](go/libraries/doltcore/sqle/dtables/diff_table.go)
- [go/libraries/doltcore/sqle/dtables/docs_table.go](go/libraries/doltcore/sqle/dtables/docs_table.go)
- [go/libraries/doltcore/sqle/dtables/ignore_table.go](go/libraries/doltcore/sqle/dtables/ignore_table.go)
- [go/libraries/doltcore/sqle/dtables/log_table.go](go/libraries/doltcore/sqle/dtables/log_table.go)
- [go/libraries/doltcore/sqle/dtables/query_catalog_table.go](go/libraries/doltcore/sqle/dtables/query_catalog_table.go)
- [go/libraries/doltcore/sqle/dtables/status_table.go](go/libraries/doltcore/sqle/dtables/status_table.go)
- [go/libraries/doltcore/sqle/dtables/unscoped_diff_table.go](go/libraries/doltcore/sqle/dtables/unscoped_diff_table.go)
- [go/libraries/doltcore/sqle/dtables/user_space_system_table.go](go/libraries/doltcore/sqle/dtables/user_space_system_table.go)
- [go/libraries/doltcore/sqle/dtables/versioned_table.go](go/libraries/doltcore/sqle/dtables/versioned_table.go)
- [go/libraries/doltcore/sqle/dtables/workspace_table.go](go/libraries/doltcore/sqle/dtables/workspace_table.go)
- [go/libraries/doltcore/sqle/enginetest/ddl_queries.go](go/libraries/doltcore/sqle/enginetest/ddl_queries.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_diff.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_diff.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_query_catalog.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_query_catalog.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_workspace.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_workspace.go)
- [go/libraries/doltcore/sqle/history_table.go](go/libraries/doltcore/sqle/history_table.go)
- [go/libraries/doltcore/sqle/integration_test/dolt_procedures_history_test.go](go/libraries/doltcore/sqle/integration_test/dolt_procedures_history_test.go)
- [go/libraries/doltcore/sqle/integration_test/dolt_schemas_history_diff_test.go](go/libraries/doltcore/sqle/integration_test/dolt_schemas_history_diff_test.go)
- [go/libraries/doltcore/sqle/procedures_table.go](go/libraries/doltcore/sqle/procedures_table.go)
- [go/libraries/doltcore/sqle/procedures_table_test.go](go/libraries/doltcore/sqle/procedures_table_test.go)
- [go/libraries/doltcore/sqle/schema_table.go](go/libraries/doltcore/sqle/schema_table.go)
- [go/libraries/doltcore/sqle/schema_table_test.go](go/libraries/doltcore/sqle/schema_table_test.go)
- [integration-tests/bats/blame-system-view.bats](integration-tests/bats/blame-system-view.bats)
- [integration-tests/bats/ignore.bats](integration-tests/bats/ignore.bats)
- [integration-tests/bats/query-catalog.bats](integration-tests/bats/query-catalog.bats)
- [integration-tests/bats/schema-export.bats](integration-tests/bats/schema-export.bats)
- [integration-tests/bats/system-tables.bats](integration-tests/bats/system-tables.bats)

</details>



This document describes Dolt's system tables and SQL functions that expose version control operations and metadata through standard SQL interfaces. System tables provide read-only access to version control state, commit history, diffs, and conflicts. SQL functions enable querying version control metadata directly in SQL expressions.

For information about stored procedures that perform version control operations (like `dolt_add()`, `dolt_commit()`, `dolt_merge()`), see [Stored Procedures](#3.6).

## Overview

Dolt exposes its version control functionality through three primary SQL mechanisms:

1. **System Tables** - Read-only tables with a `dolt_` prefix that expose version control metadata.
2. **Diff Tables** - Dynamic tables (prefixed with `dolt_diff_` or `dolt_commit_diff_`) that show differences between versions of user tables.
3. **SQL Functions** - Functions and table-valued functions (like `dolt_log()`) that return version control information.

All system tables are implemented as read-only virtual tables that query the underlying Dolt data structures. They can be queried like regular tables but cannot be modified directly through SQL `INSERT`, `UPDATE`, or `DELETE` statements, with the exception of specific "User Space" system tables like `dolt_docs`, `dolt_ignore`, or `dolt_schemas` [go/libraries/doltcore/doltdb/system_table.go:120-145]().

### System Table Categories

```mermaid
graph TB
    SystemTables["System Tables<br/>(dolt_ prefix)"]
    
    SystemTables --> VersionControl["Version Control State<br/>dolt_status, dolt_branches<br/>dolt_remotes, dolt_ignore"]
    SystemTables --> CommitHistory["Commit History<br/>dolt_log, dolt_commits<br/>dolt_commit_ancestors"]
    SystemTables --> DiffTables["Diff & History Tables<br/>dolt_diff_<table><br/>dolt_history_<table><br/>dolt_commit_diff_<table>"]
    SystemTables --> Conflicts["Conflict Tables<br/>dolt_conflicts<br/>dolt_constraint_violations"]
    SystemTables --> Schema["Schema Tables<br/>dolt_schemas<br/>dolt_procedures"]
    
    VersionControl --> StatusTable["dtables.StatusTable"]
    VersionControl --> BranchesTable["dtables.BranchesTable"]
    VersionControl --> IgnoreTable["dtables.UserSpaceSystemTable"]
    
    CommitHistory --> LogTable["dtables.LogTable"]
    CommitHistory --> CommitsTable["dtables.CommitsTable"]
    
    DiffTables --> DiffTable["dtables.DiffTable"]
    DiffTables --> HistoryTable["sqle.HistoryTable"]
    DiffTables --> CommitDiffTable["dtables.CommitDiffTable"]
    
    Conflicts --> ConflictsTable["dtables.ConflictsTable"]
    Conflicts --> ConstraintViolationsTable["dtables.ConstraintViolationsTable"]

    Schema --> SchemaTable["sqle.SchemaTable"]
    Schema --> ProceduresTable["sqle.ProceduresTable"]
```
**Sources:** [go/libraries/doltcore/doltdb/system_table.go:149-178](), [go/libraries/doltcore/sqle/dtables/diff_table.go:58-73](), [go/libraries/doltcore/sqle/history_table.go:60-68](), [go/libraries/doltcore/sqle/schema_table.go:46-48](), [go/libraries/doltcore/sqle/procedures_table.go:50-52]()

## Version Control System Tables

### dolt_status
The `dolt_status` table shows the current working set status, similar to `git status`. It displays which tables have staged changes, unstaged changes, or are new tables.

**Schema:** [go/libraries/doltcore/sqle/dtables/status_table.go:65-71]()
- `table_name` (TEXT): Name of the table.
- `staged` (BOOLEAN): Whether the table has staged changes.
- `status` (TEXT): Status of the table: 'new table', 'modified', 'deleted', 'conflict', etc.

**Implementation:** The `StatusTable` type queries the current working set and staged roots using `diff.GetStagedUnstagedTableDeltas` to determine modifications [go/libraries/doltcore/sqle/dtables/status_table.go:140-143]().

### dolt_branches
The `dolt_branches` table lists all branches in the repository with their latest commit information.

**Schema:** [integration-tests/bats/system-tables.bats:170-172]()
- `name` (VARCHAR): Branch name.
- `hash` (VARCHAR): Commit hash the branch points to.
- `latest_committer`, `latest_committer_email`, `latest_author`, `latest_author_email` (TEXT).
- `latest_commit_date` (DATETIME).
- `latest_commit_message` (TEXT).

### dolt_log
The `dolt_log` table provides commit history similar to `git log`. 

**Schema:** [integration-tests/bats/system-tables.bats:76-84]()
- `commit_hash` (VARCHAR).
- `committer` (VARCHAR).
- `email` (VARCHAR).
- `date` (DATETIME).
- `message` (TEXT).
- `commit_order` (BIGINT): Reflects topological order/height [integration-tests/bats/system-tables.bats:126-139]().

### dolt_ignore
The `dolt_ignore` table allows users to specify patterns for tables that should be ignored by Dolt version control operations (like `dolt add`).

**Schema:** [go/libraries/doltcore/sqle/dtables/ignore_table.go:24-29]()
- `pattern` (TEXT, PK): The name or pattern (supporting `*`, `?`, `%`, `_`) to match.
- `ignored` (BOOLEAN): Whether to ignore or specifically include the matching tables.

**Sources:** [go/libraries/doltcore/sqle/dtables/status_table.go:35-40](), [go/libraries/doltcore/doltdb/ignore.go:27-41](), [integration-tests/bats/ignore.bats:7-23]()

## Diff and History Tables

Dolt automatically creates dynamic diff and history tables for every user table.

### dolt_diff_<table>
Shows row-level changes between commits.

**Schema:** [go/libraries/doltcore/sqle/dtables/diff_table.go:41-51]()
- `to_<column>`: Column values in the "to" version.
- `from_<column>`: Column values in the "from" version.
- `to_commit`, `from_commit` (VARCHAR).
- `to_commit_date`, `from_commit_date` (DATETIME).
- `diff_type` (VARCHAR): 'added', 'modified', or 'removed'.

**Implementation:** `DiffTable` uses a `prollyDiffIter` which leverages `prolly.DiffMaps` to perform an efficient structural diff between two Prolly trees [go/libraries/doltcore/sqle/dtables/diff_iter.go:231-233](). The `DiffTable` also implements `sql.IndexedTable` and `sql.IndexAddressable` to allow for index pushdown, optimizing queries that filter on primary key columns or commit hashes [go/libraries/doltcore/sqle/dtables/diff_table.go:54-56](). It supports indexes on `to_commit` and `from_commit` for filtering, and on primary keys for efficient row lookups [go/libraries/doltcore/sqle/enginetest/dolt_queries_diff.go:49-50]().

### dolt_history_<table>
Shows the complete history of every row in a table.

**Schema:** [go/libraries/doltcore/sqle/history_table.go:188-215]()
- All original table columns.
- `commit_hash` (VARCHAR).
- `committer` (VARCHAR).
- `commit_date` (DATETIME).

**Implementation:** `HistoryTable` uses a `CommitItr` to traverse the commit graph and look up the table state at each commit [go/libraries/doltcore/sqle/history_table.go:170-184](). It supports index pushdown by mapping underlying table indexes to the history table [go/libraries/doltcore/sqle/history_table.go:104-113]().

### dolt_commit_diff_<table>
Shows differences introduced by a specific commit compared to its parent.

**Implementation:** Unlike the standard diff table, `CommitDiffTable` requires filters on `to_commit` and `from_commit` [go/libraries/doltcore/sqle/dtables/commit_diff_table.go:149-152](). It uses `sql.IndexAddressable` to capture these filters during query analysis [go/libraries/doltcore/sqle/dtables/commit_diff_table.go:158-194](). The `CommitDiffTable` also implements `sql.IndexedTable` and `sql.IndexAddressable` to allow for index pushdown, similar to `dolt_diff_<table>` [go/libraries/doltcore/sqle/dtables/commit_diff_table.go:59-61]().

**Sources:** [go/libraries/doltcore/sqle/dtables/diff_table.go:91-127](), [go/libraries/doltcore/sqle/history_table.go:70-102](), [go/libraries/doltcore/sqle/dtables/diff_iter.go:86-168](), [go/libraries/doltcore/sqle/dtables/commit_diff_table.go:40-56]()

## Conflict and Violation Tables

When a merge operation results in conflicts, Dolt stores details in specialized tables.

### dolt_conflicts_<table>
Detailed row conflicts where "our" version and "their" version both modified the same row.

**Schema:**
- `base_<column>`, `our_<column>`, `their_<column>`.
- `our_diff_type`, `their_diff_type`.

### dolt_constraint_violations_<table>
Details of rows that violate database constraints (FK, Unique, etc.) after a merge.

**Implementation:** `ConstraintViolationsTable` (for Prolly storage) iterates over a violations map stored in the table metadata [go/libraries/doltcore/sqle/dtables/constraint_violations_prolly.go:30-50]().

**Sources:** [go/libraries/doltcore/sqle/dtables/status_table.go:176-211](), [go/libraries/doltcore/doltdb/system_table.go:154-155]()

## Schema Tables

Dolt also provides system tables for managing database schemas and stored procedures.

### dolt_schemas
The `dolt_schemas` table stores definitions for views, triggers, and events.

**Schema:** [go/libraries/doltcore/sqle/schema_table.go:134-165]()
- `type` (VARCHAR, PK): Type of schema object (e.g., 'view', 'trigger', 'event').
- `name` (VARCHAR, PK): Name of the schema object.
- `fragment` (LONGTEXT): The SQL definition of the object.
- `extra` (JSON): Additional metadata, including `created_at` timestamp [go/libraries/doltcore/sqle/schema_table.go:41-43]().
- `sql_mode` (TEXT): The SQL mode under which the schema object was created.

**Implementation:** The `SchemaTable` wraps a `WritableDoltTable` [go/libraries/doltcore/sqle/schema_table.go:46-48](). It handles schema migrations for older versions of the `dolt_schemas` table, ensuring compatibility by adding new columns like `extra` and `sql_mode` if they are missing [go/libraries/doltcore/sqle/schema_table_test.go:48-107](). Direct modification of `dolt_schemas` via SQL `UPDATE` is prevented, returning an error [go/libraries/doltcore/sqle/schema_table.go:120-122]().

### dolt_procedures
The `dolt_procedures` table stores definitions for SQL stored procedures.

**Schema:** [go/libraries/doltcore/sqle/procedures_table.go:148-154]()
- `name` (VARCHAR, PK): Name of the stored procedure.
- `create_stmt` (VARCHAR): The `CREATE PROCEDURE` statement.
- `created_at` (TIMESTAMP): Timestamp of creation.
- `modified_at` (TIMESTAMP): Timestamp of last modification.
- `sql_mode` (VARCHAR): The SQL mode under which the procedure was created.

**Implementation:** Similar to `dolt_schemas`, `ProceduresTable` wraps a `WritableDoltTable` [go/libraries/doltcore/sqle/procedures_table.go:50-52](). It ensures the table exists and handles schema migrations to add new columns if necessary [go/libraries/doltcore/sqle/procedures_table.go:159-200]().

**Sources:** [go/libraries/doltcore/sqle/schema_table.go:134-165](), [go/libraries/doltcore/sqle/procedures_table.go:148-154]()

## System Table Resolution

System tables are resolved by checking for the `dolt_` prefix.

```mermaid
graph TD
    SQLQuery["SQL Query:<br/>SELECT * FROM dolt_log"]
    
    subgraph CodeEntitySpace["Code Entity Space"]
        DTB["doltdb.IsSystemTable()"]
        GEN["doltdb.GeneratedSystemTableNames()"]
        PRE["doltdb.GeneratedSystemTablePrefixes"]
        D_LOG_TVF["dtablefunctions.DoltLogTableFunction"]
        D_DIFF_TBL["dtables.DiffTable"]
        D_SCH_TBL["sqle.SchemaTable"]
        D_PROC_TBL["sqle.ProceduresTable"]
    end

    SQLQuery --> DTB
    DTB --> GEN
    DTB --> PRE
    
    GEN -->|"Matches 'dolt_log'"| D_LOG_TVF
    PRE -->|"Prefix 'dolt_diff_'"| D_DIFF_TBL
    GEN -->|"Matches 'dolt_schemas'"| D_SCH_TBL
    GEN -->|"Matches 'dolt_procedures'"| D_PROC_TBL
```

**Implementation Details:**
- **Namespace:** The `dolt` namespace is reserved [go/libraries/doltcore/doltdb/system_table.go:37-41]().
- **Generated Tables:** Tables like `dolt_diff_*` and `dolt_history_*` are generated dynamically for every user table [go/libraries/doltcore/doltdb/system_table.go:169-178]().
- **ReadOnly Check:** Most system tables are read-only, preventing users from dropping or altering them [go/libraries/doltcore/doltdb/system_table.go:43-102]().

**Sources:** [go/libraries/doltcore/doltdb/system_table.go:87-115](), [go/libraries/doltcore/sqle/dtables/diff_table.go:141-144]()

## SQL Functions and Table Functions

Dolt provides SQL functions for metadata access and Table-Valued Functions (TVFs) for complex history traversal.

### dolt_log()
A table-valued function that returns the commit log. It can take arguments to filter history (e.g., `dolt_log('main')`).

**Schema:** Matches the `dolt_log` system table [integration-tests/bats/system-tables.bats:92-106]().

**Implementation:** The `dolt_log()` table function is implemented by `dtablefunctions.DoltLogTableFunction` [go/libraries/doltcore/sqle/dtablefunctions/dolt_log.go:54-56](). It supports filtering by commit hash, branch name, or other commit metadata through its arguments [go/libraries/doltcore/sqle/dtablefunctions/dolt_log.go:178-200]().

### dolt_diff()
A table-valued function that returns the row-level differences for a specific table between two commits or branches.

**Schema:** Matches the `dolt_diff_<table>` system table, with `to_commit` and `from_commit` columns [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff.go:66-68]().

**Implementation:** The `dolt_diff()` table function is implemented by `dtablefunctions.DiffTableFunction` [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff.go:54-56](). It takes arguments for the table name and optional `from_commit` and `to_commit` references [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff.go:178-189](). It leverages the same underlying diffing logic as `dolt_diff_<table>` [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff.go:300-302]().

### dolt_patch()
A table-valued function that provides a unified patch format (similar to `git patch`) for changes between commits.

**Implementation:** Implemented in `dtablefunctions.DoltPatchTableFunction` [go/libraries/doltcore/sqle/dtablefunctions/dolt_patch.go:35-50]().

### dolt_diff_summary()
Returns a summary of changes (added, deleted, modified counts) between two roots.

**Implementation:** Implemented in `dtablefunctions.DoltDiffSummaryTableFunction` [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff_summary.go:35-50]().

### Revision Functions
- `hashof(ref)`: Returns the commit hash for a reference [go/libraries/doltcore/sqle/dfunctions/hashof.go:28-40]().
- `dolt_version()`: Returns the version of the Dolt binary.

**Sources:** [integration-tests/bats/system-tables.bats:92-106](), [go/libraries/doltcore/sqle/dtablefunctions/dolt_log.go:1-50](), [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff.go:1-50](), [go/libraries/doltcore/sqle/dfunctions/hashof.go:28-40]()

---

# Page: Stored Procedures

# Stored Procedures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/cli/arg_parser_helpers.go](go/cmd/dolt/cli/arg_parser_helpers.go)
- [go/cmd/dolt/cli/flags.go](go/cmd/dolt/cli/flags.go)
- [go/cmd/dolt/commands/admin/createchunk/createcommit.go](go/cmd/dolt/commands/admin/createchunk/createcommit.go)
- [go/cmd/dolt/commands/backup.go](go/cmd/dolt/commands/backup.go)
- [go/cmd/dolt/commands/cherry-pick.go](go/cmd/dolt/commands/cherry-pick.go)
- [go/cmd/dolt/commands/rebase.go](go/cmd/dolt/commands/rebase.go)
- [go/cmd/dolt/commands/schcmds/copy-tags.go](go/cmd/dolt/commands/schcmds/copy-tags.go)
- [go/cmd/dolt/commands/schcmds/schema.go](go/cmd/dolt/commands/schcmds/schema.go)
- [go/cmd/dolt/commands/stash.go](go/cmd/dolt/commands/stash.go)
- [go/gen/fb/serial/commit.go](go/gen/fb/serial/commit.go)
- [go/libraries/doltcore/cherry_pick/cherry_pick.go](go/libraries/doltcore/cherry_pick/cherry_pick.go)
- [go/libraries/doltcore/dconfig/date_parsing.go](go/libraries/doltcore/dconfig/date_parsing.go)
- [go/libraries/doltcore/doltdb/stash.go](go/libraries/doltcore/doltdb/stash.go)
- [go/libraries/doltcore/merge/action.go](go/libraries/doltcore/merge/action.go)
- [go/libraries/doltcore/rebase/rebase.go](go/libraries/doltcore/rebase/rebase.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_backup.go](go/libraries/doltcore/sqle/dprocedures/dolt_backup.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_cherry_pick.go](go/libraries/doltcore/sqle/dprocedures/dolt_cherry_pick.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_commit.go](go/libraries/doltcore/sqle/dprocedures/dolt_commit.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_merge.go](go/libraries/doltcore/sqle/dprocedures/dolt_merge.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go](go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_stash.go](go/libraries/doltcore/sqle/dprocedures/dolt_stash.go)
- [go/libraries/doltcore/sqle/dprocedures/init.go](go/libraries/doltcore/sqle/dprocedures/init.go)
- [go/libraries/doltcore/sqle/dtables/stashes_table.go](go/libraries/doltcore/sqle/dtables/stashes_table.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_cherry_pick.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_cherry_pick.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_rebase.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_rebase.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_stash.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_stash.go)
- [go/libraries/utils/gpg/sign.go](go/libraries/utils/gpg/sign.go)
- [go/libraries/utils/gpg/sign_test.go](go/libraries/utils/gpg/sign_test.go)
- [go/libraries/utils/gpg/testdata/private.pgp](go/libraries/utils/gpg/testdata/private.pgp)
- [go/serial/commit.fbs](go/serial/commit.fbs)
- [go/store/datas/commit_meta.go](go/store/datas/commit_meta.go)
- [go/store/datas/commit_options.go](go/store/datas/commit_options.go)
- [go/store/datas/fun_commit_hash.go](go/store/datas/fun_commit_hash.go)
- [go/store/datas/tag_meta.go](go/store/datas/tag_meta.go)
- [go/store/nbs/prune_grace.go](go/store/nbs/prune_grace.go)
- [go/store/nbs/prune_grace_test.go](go/store/nbs/prune_grace_test.go)
- [integration-tests/bats/backup.bats](integration-tests/bats/backup.bats)
- [integration-tests/bats/cherry-pick.bats](integration-tests/bats/cherry-pick.bats)
- [integration-tests/bats/commit_verification.bats](integration-tests/bats/commit_verification.bats)
- [integration-tests/bats/copy-tags.bats](integration-tests/bats/copy-tags.bats)
- [integration-tests/bats/helper/remotesrv-common.bash](integration-tests/bats/helper/remotesrv-common.bash)
- [integration-tests/bats/rebase.bats](integration-tests/bats/rebase.bats)
- [integration-tests/bats/sql-backup.bats](integration-tests/bats/sql-backup.bats)
- [integration-tests/bats/sql-cherry-pick.bats](integration-tests/bats/sql-cherry-pick.bats)
- [integration-tests/bats/stash.bats](integration-tests/bats/stash.bats)

</details>



## Purpose and Scope

This document describes the stored procedure system in Dolt, focusing on Dolt-specific system procedures that expose version control operations through SQL. These procedures allow users to perform Git-like operations such as `add`, `commit`, `merge`, and `rebase` directly via SQL commands. For information about system tables and functions (read-only operations), see [System Tables and Functions](#3.5). For details on transaction management and commits, see [Session and Transaction Management](#3.2).

## Overview

Dolt system procedures are built-in SQL procedures registered at engine initialization. They serve as the primary interface for managing the database's versioned state within a SQL session.

| Category | Purpose | Examples |
|----------|---------|----------|
| **Core VC** | Basic state transitions | `dolt_add`, `dolt_commit`, `dolt_checkout`, `dolt_reset` |
| **History & Merging** | Managing branches and merging | `dolt_merge`, `dolt_branch`, `dolt_tag`, `dolt_pull`, `dolt_push` |
| **Advanced VC** | Complex history manipulation | `dolt_rebase`, `dolt_cherry_pick`, `dolt_revert` |
| **Maintenance** | Repository health and backups | `dolt_gc`, `dolt_backup`, `dolt_verify_constraints` |

Sources: [go/libraries/doltcore/sqle/dprocedures/init.go:22-64]()

## Dolt System Procedures

### Registration and Discovery

Dolt system procedures are defined in the `dprocedures` package and registered in a global slice `DoltProcedures`. Each procedure is defined as a `sql.ExternalStoredProcedureDetails` struct, which specifies the procedure name, its return schema, and the underlying Go function implementation.

```mermaid
graph TB
    subgraph "Engine Initialization"
        Engine["SqlEngine"]
        Registry["DoltProcedures (init.go)"]
    end
    
    subgraph "Procedure Implementations"
        DoltAdd["dolt_add<br/>dprocedures.doltAdd"]
        DoltCommit["dolt_commit<br/>dprocedures.doltCommit"]
        DoltMerge["dolt_merge<br/>dprocedures.doltMerge"]
        DoltRebase["dolt_rebase<br/>dprocedures.doltRebase"]
        DoltCherryPick["dolt_cherry_pick<br/>dprocedures.doltCherryPick"]
        DoltBackup["dolt_backup<br/>dprocedures.doltBackup"]
    end
    
    subgraph "Registration Metadata"
        Schema["sql.Schema"]
        Function["sql.ExternalStoredProcedureFunction"]
        AdminOnly["AdminOnly Flag"]
    end
    
    Registry --> DoltAdd
    Registry --> DoltCommit
    Registry --> DoltMerge
    Registry --> DoltRebase
    Registry --> DoltCherryPick
    Registry --> DoltBackup
    
    DoltAdd --> Schema
    DoltAdd --> Function
    DoltBackup --> AdminOnly
```

Sources: [go/libraries/doltcore/sqle/dprocedures/init.go:22-64]()

### Procedure Execution Flow

Dolt procedures translate SQL arguments into internal command structures, often sharing logic with the Dolt CLI. They interact with the `dsess.DoltSession` to access the `WorkingSet` and `RootValue` of the database.

```mermaid
sequenceDiagram
    participant Client as "SQL Client"
    participant Engine as "SqlEngine"
    participant Session as "dsess.DoltSession"
    participant Proc as "dprocedures.doltMerge"
    participant Action as "merge.performMerge"
    participant WS as "doltdb.WorkingSet"
    
    Client->>Engine: CALL dolt_merge('feature')
    Engine->>Proc: Invoke(ctx, 'feature')
    Proc->>Session: DSessFromSess(ctx.Session)
    Proc->>Session: GetWorkingSet(ctx, dbName)
    Session-->>Proc: WorkingSet
    
    Proc->>Action: performMerge(ctx, sess, ws, ...)
    Action->>Action: Calculate Merge
    Action->>WS: Update Roots (Working/Staged)
    
    Proc->>Session: SetWorkingSet(ctx, dbName, ws)
    Proc->>Session: CommitWorkingSet(ctx, dbName, tx)
    
    Proc-->>Engine: sql.RowIter (hash, ff, conflicts)
    Engine-->>Client: Result Rows
```

Sources: [go/libraries/doltcore/sqle/dprocedures/dolt_merge.go:82-92](), [go/libraries/doltcore/sqle/dprocedures/dolt_merge.go:131-158](), [go/libraries/doltcore/sqle/dprocedures/dolt_merge.go:201-210]()

### Core Version Control Procedures

| Procedure | Purpose | Implementation |
|-----------|---------|----------------|
| `dolt_merge` | Merges changes from a branch/commit into HEAD | `doltMerge` [go/libraries/doltcore/sqle/dprocedures/dolt_merge.go:82]() |
| `dolt_rebase` | Replays commits from one branch onto another | `doltRebase` [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:179]() |
| `dolt_cherry_pick` | Applies changes from a single existing commit | `doltCherryPick` [go/libraries/doltcore/sqle/dprocedures/dolt_cherry_pick.go:57]() |
| `dolt_backup` | Manages server-side database backups | `doltBackup` [go/libraries/doltcore/sqle/dprocedures/dolt_backup.go:60]() |
| `dolt_commit` | Creates a new commit from staged changes | `doltCommit` [go/libraries/doltcore/sqle/dprocedures/dolt_commit.go:50]() |

## Advanced State Management

### Rebase and Interactive Plans
`dolt_rebase` is a complex, stateful procedure. It supports interactive rebasing by exposing a `dolt_rebase` system table that users can manipulate to change the rebase plan.

1. **Initialization**: When `dolt_rebase` is called, it generates a `RebasePlan` using `rebase.CreateDefaultRebasePlan` [go/libraries/doltcore/rebase/rebase.go:79]().
2. **Persistence**: The plan is stored in the `dolt_rebase` system table [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:65-89]().
3. **Execution**: The procedure iterates through `RebasePlanStep` items. Actions include `pick`, `squash`, `fixup`, `drop`, `reword`, and `edit` [go/libraries/doltcore/rebase/rebase.go:31-38]().
4. **Pausing**: If an `edit` action is encountered or a conflict occurs, the procedure returns a pause message, allowing the user to resolve issues before calling `dolt_rebase('--continue')` [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:116-131]().

Sources: [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:179-200](), [go/libraries/doltcore/rebase/rebase.go:54-65]()

### Cherry-Pick Operations
`dolt_cherry_pick` applies changes from a specific commit to the current HEAD.
- **Pre-flight Checks**: It requires a clean working set, verified by `cherry_pick.ErrCherryPickUncommittedChanges` [go/libraries/doltcore/cherry_pick/cherry_pick.go:30-31]().
- **Conflict Handling**: If the operation encounters data or schema conflicts, it returns a result containing conflict counts and stops, requiring manual resolution [go/libraries/doltcore/cherry_pick/cherry_pick.go:123-126]().
- **Verification**: It can trigger commit verification (tests) before finalizing the commit unless `--skip-verification` is used [go/libraries/doltcore/cherry_pick/cherry_pick.go:57-58]().

Sources: [go/libraries/doltcore/cherry_pick/cherry_pick.go:76-101](), [go/cmd/dolt/commands/cherry-pick.go:49-53]()

## Backup Procedures
The `dolt_backup` procedure manages database snapshots and synchronization to remote storage (S3, GCS, Filesystem).

- **Operations**: Supports `add`, `remove`/`rm`, `sync`, `sync-url`, and `restore` [go/libraries/doltcore/sqle/dprocedures/dolt_backup.go:99-129]().
- **Synchronization**: `doltBackupSync` uses the repository state to copy all roots to the backup location [go/libraries/doltcore/sqle/dprocedures/dolt_backup.go:164-183]().
- **Pruning**: Supports `–-prune-with-grace-period` to reclaim unreferenced storage files in `file://` backups [go/libraries/doltcore/sqle/dprocedures/dolt_backup.go:187-193]().

Sources: [go/libraries/doltcore/sqle/dprocedures/dolt_backup.go:60-98]()

## Error Handling

Stored procedures use standard Dolt error kinds to communicate version control state violations to the SQL client:

- **Dirty Working Set**: `ErrUncommittedChanges` (Merge) [go/libraries/doltcore/sqle/dprocedures/dolt_merge.go:56]() and `ErrRebaseUncommittedChanges` (Rebase) [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:93]().
- **Rebase Continuation**: `ErrRebaseUnstagedChanges` and `ErrRebaseUnresolvedConflicts` prevent a rebase from continuing if the user hasn't resolved issues [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:95-103]().
- **Data Conflicts**: `ErrRebaseDataConflict` provides a formatted message for rebase conflicts [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:143-147]().
- **Cherry-Pick**: `ErrCherryPickConflictsOrViolations` guides the user through resolution and `--continue` [go/cmd/dolt/commands/cherry-pick.go:49-53]().

## Architecture Mapping

The following diagram bridges the SQL procedure calls to the underlying internal logic.

```mermaid
graph TD
    subgraph "SQL Procedure Call"
        SQL_Merge["CALL dolt_merge('br')"]
        SQL_Rebase["CALL dolt_rebase('main')"]
        SQL_Backup["CALL dolt_backup('sync', 'b1')"]
    end

    subgraph "Go Implementation (dprocedures)"
        Proc_Merge["doltMerge"]
        Proc_Rebase["doltRebase"]
        Proc_Backup["doltBackup"]
    end

    subgraph "Logic Engines"
        Merge_Logic["merge.performMerge"]
        Rebase_Logic["rebase.ExecuteRebase"]
        Backup_Logic["actions.SyncRemote"]
    end

    subgraph "Session State"
        DSess["dsess.DoltSession"]
        WS["doltdb.WorkingSet"]
    end

    SQL_Merge --> Proc_Merge
    SQL_Rebase --> Proc_Rebase
    SQL_Backup --> Proc_Backup

    Proc_Merge --> Merge_Logic
    Proc_Rebase --> Rebase_Logic
    Proc_Backup --> Backup_Logic

    Merge_Logic --> DSess
    Rebase_Logic --> DSess
    DSess --> WS
```

Sources: [go/libraries/doltcore/sqle/dprocedures/dolt_merge.go:82](), [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:179](), [go/libraries/doltcore/sqle/dprocedures/dolt_backup.go:60]()

---

# Page: Replication and Read Replicas

# Replication and Read Replicas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/engine/utils.go](go/cmd/dolt/commands/engine/utils.go)
- [go/cmd/dolt/commands/sql_test.go](go/cmd/dolt/commands/sql_test.go)
- [go/cmd/dolt/commands/sqlserver/server_test.go](go/cmd/dolt/commands/sqlserver/server_test.go)
- [go/libraries/doltcore/creds/creds.go](go/libraries/doltcore/creds/creds.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_file_utils.go](go/libraries/doltcore/sqle/binlogreplication/binlog_file_utils.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_json_serialization.go](go/libraries/doltcore/sqle/binlogreplication/binlog_json_serialization.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_json_serialization_test.go](go/libraries/doltcore/sqle/binlogreplication/binlog_json_serialization_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_metadata_persistence.go](go/libraries/doltcore/sqle/binlogreplication/binlog_metadata_persistence.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_position_store.go](go/libraries/doltcore/sqle/binlogreplication/binlog_position_store.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_controller.go](go/libraries/doltcore/sqle/binlogreplication/binlog_primary_controller.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_hooks.go](go/libraries/doltcore/sqle/binlogreplication/binlog_primary_hooks.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_log_manager.go](go/libraries/doltcore/sqle/binlogreplication/binlog_primary_log_manager.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_streamer.go](go/libraries/doltcore/sqle/binlogreplication/binlog_primary_streamer.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_test.go](go/libraries/doltcore/sqle/binlogreplication/binlog_primary_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_producer.go](go/libraries/doltcore/sqle/binlogreplication/binlog_producer.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_applier.go](go/libraries/doltcore/sqle/binlogreplication/binlog_replica_applier.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_controller.go](go/libraries/doltcore/sqle/binlogreplication/binlog_replica_controller.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_event_producer.go](go/libraries/doltcore/sqle/binlogreplication/binlog_replica_event_producer.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_filtering.go](go/libraries/doltcore/sqle/binlogreplication/binlog_replica_filtering.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_replication_alltypes_test.go](go/libraries/doltcore/sqle/binlogreplication/binlog_replication_alltypes_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_replication_filters_test.go](go/libraries/doltcore/sqle/binlogreplication/binlog_replication_filters_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_replication_multidb_test.go](go/libraries/doltcore/sqle/binlogreplication/binlog_replication_multidb_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_replication_reconnect_test.go](go/libraries/doltcore/sqle/binlogreplication/binlog_replication_reconnect_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_replication_restart_test.go](go/libraries/doltcore/sqle/binlogreplication/binlog_replication_restart_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_replication_test.go](go/libraries/doltcore/sqle/binlogreplication/binlog_replication_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_row_serialization.go](go/libraries/doltcore/sqle/binlogreplication/binlog_row_serialization.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_type_serialization.go](go/libraries/doltcore/sqle/binlogreplication/binlog_type_serialization.go)
- [go/libraries/doltcore/sqle/binlogreplication/binlog_type_serialization_test.go](go/libraries/doltcore/sqle/binlogreplication/binlog_type_serialization_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/cmd_attributes_unix_test.go](go/libraries/doltcore/sqle/binlogreplication/cmd_attributes_unix_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/cmd_attributes_windows_test.go](go/libraries/doltcore/sqle/binlogreplication/cmd_attributes_windows_test.go)
- [go/libraries/doltcore/sqle/binlogreplication/system_variable_utils.go](go/libraries/doltcore/sqle/binlogreplication/system_variable_utils.go)
- [go/libraries/doltcore/sqle/cluster/assume_role.go](go/libraries/doltcore/sqle/cluster/assume_role.go)
- [go/libraries/doltcore/sqle/cluster/commithook.go](go/libraries/doltcore/sqle/cluster/commithook.go)
- [go/libraries/doltcore/sqle/cluster/commithook_test.go](go/libraries/doltcore/sqle/cluster/commithook_test.go)
- [go/libraries/doltcore/sqle/cluster/controller.go](go/libraries/doltcore/sqle/cluster/controller.go)
- [go/libraries/doltcore/sqle/cluster/dialprovider.go](go/libraries/doltcore/sqle/cluster/dialprovider.go)
- [go/libraries/doltcore/sqle/cluster/initdbhook.go](go/libraries/doltcore/sqle/cluster/initdbhook.go)
- [go/libraries/doltcore/sqle/cluster/interceptors.go](go/libraries/doltcore/sqle/cluster/interceptors.go)
- [go/libraries/doltcore/sqle/cluster/interceptors_test.go](go/libraries/doltcore/sqle/cluster/interceptors_test.go)
- [go/libraries/doltcore/sqle/cluster/jwks.go](go/libraries/doltcore/sqle/cluster/jwks.go)
- [go/libraries/doltcore/sqle/commit_hooks.go](go/libraries/doltcore/sqle/commit_hooks.go)
- [go/libraries/doltcore/sqle/commit_hooks_test.go](go/libraries/doltcore/sqle/commit_hooks_test.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_server_test.go](go/libraries/doltcore/sqle/enginetest/dolt_server_test.go)
- [go/libraries/doltcore/sqle/read_replica_database.go](go/libraries/doltcore/sqle/read_replica_database.go)
- [go/libraries/doltcore/sqle/replication.go](go/libraries/doltcore/sqle/replication.go)
- [go/libraries/doltcore/sqle/replication_test.go](go/libraries/doltcore/sqle/replication_test.go)
- [go/libraries/doltcore/sqlserver/dolt_server.go](go/libraries/doltcore/sqlserver/dolt_server.go)
- [go/performance/replicationbench/async_replica_test.go](go/performance/replicationbench/async_replica_test.go)
- [go/performance/replicationbench/replica_test.go](go/performance/replicationbench/replica_test.go)
- [go/performance/serverbench/bench_test.go](go/performance/serverbench/bench_test.go)
- [integration-tests/bats/replication.bats](integration-tests/bats/replication.bats)

</details>



This page documents Dolt's replication capabilities, including read replica databases, push-on-write replication, and MySQL-compatible binlog replication. These features enable deployment patterns where data is automatically synchronized between Dolt instances or between Dolt and MySQL, leveraging both Dolt's version-controlled storage and standard MySQL protocols.

---

## Overview

Dolt supports three primary replication modes:

| Mode | Protocol | Direction | Trigger | Use Case |
|------|----------|-----------|---------|----------|
| **Read Replica** | Dolt (NBS) | Remote → Local | Transaction start | Read-only followers that stay synchronized with a remote |
| **Push-on-Write** | Dolt (NBS) | Local → Remote | Commit | Automatic backup/replication on every commit |
| **Binlog Replication** | MySQL Binlog | MySQL $\leftrightarrow$ Dolt | Streamed | Compatibility with MySQL ecosystem; cross-engine replication |

Sources: [go/libraries/doltcore/sqle/read_replica_database.go:1-87](), [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_controller.go:53-84]()

---

## Read Replicas

### Concept

A read replica database is a Dolt database that automatically pulls updates from a configured remote at the start of each SQL transaction.

```mermaid
graph LR
    Remote["Remote Database<br/>(Source)"]
    Replica["ReadReplicaDatabase<br/>(Local)"]
    Client["SQL Client"]
    
    Remote -->|"Pull on TX start"| Replica
    Client -->|"Read queries"| Replica
    
    style Remote fill:none
    style Replica fill:none
    style Client fill:none
```

**Diagram: Read Replica Pull Flow**

Sources: [go/libraries/doltcore/sqle/read_replica_database.go:37-58]()

### Implementation Details

The `ReadReplicaDatabase` type wraps a regular `Database` and intercepts transaction initialization.

```mermaid
graph TB
    subgraph "Code Entity Space"
        RRD["ReadReplicaDatabase"]
        DDB["Database (embedded)"]
        SrcDB["srcDB (Remote DoltDB)"]
        Limiter["limiter"]
    end

    subgraph "Logic Flow"
        TxStart["Transaction Start"]
        ValidReplicaState["ValidReplicaState()"]
        PullFromRemote["PullFromRemote()"]
        ExpandWildcardBranchPattern["expandWildcardBranchPattern()"]
        PullBranches["pullBranches()"]
    end

    RRD -->|"embeds"| DDB
    RRD -->|"connects to"| SrcDB
    RRD -->|"serializes via"| Limiter
    
    TxStart --> ValidReplicaState
    ValidReplicaState --> PullFromRemote
    PullFromRemote --> ExpandWildcardBranchPattern
    ExpandWildcardBranchPattern --> PullBranches
```

**Diagram: Read Replica Implementation Architecture**

1.  **Validation**: `ValidReplicaState()` checks that `srcDB` (remote connection) is instantiated [go/libraries/doltcore/sqle/read_replica_database.go:100-103]().
2.  **Pull Trigger**: `PullFromRemote()` is called at transaction start. It checks system variables like `@@dolt_replicate_heads` and `@@dolt_replicate_all_heads` to determine the scope of the sync [go/libraries/doltcore/sqle/read_replica_database.go:116-223]().
3.  **Serialization**: A `limiter` ensures only one pull happens at a time across concurrent connections [go/libraries/doltcore/sqle/read_replica_database.go:86-87]().
4.  **Reference Comparison**: The system fetches remote refs and compares them with local refs to determine which branches need fast-forwarding [go/libraries/doltcore/sqle/read_replica_database.go:139-143]().

Sources: [go/libraries/doltcore/sqle/read_replica_database.go:38-115](), [go/libraries/doltcore/sqle/read_replica_database.go:116-223]()

---

## Push-on-Write Replication

Push-on-write is implemented via **commit hooks**. When a Dolt commit is created (via `dolt_commit` or CLI), the system triggers a push to the configured remote.

### Configuration Variables
| Variable | Description |
|----------|-------------|
| `@@dolt_replicate_to_remote` | Remote name to push to after each commit |
| `@@dolt_async_replication` | When `1`, push happens in a background goroutine |

Sources: [integration-tests/bats/replication.bats:62-78](), [go/libraries/doltcore/sqle/dsess/variables.go:47-54]()

### Commit Hook Implementation
The `commithook` struct manages the replication lifecycle. It can operate as a background thread via `Run()` and handles the actual data transfer to the `destDB` [go/libraries/doltcore/sqle/cluster/commithook.go:86-123]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        CommitHook["commithook"]
        DoltDB_Src["srcDB (Source DoltDB)"]
        DoltDB_Dest["destDB (Destination DoltDB)"]
        SqlContextFactory["SqlContextFactory"]
        BackgroundThreads["sql.BackgroundThreads"]
    end

    subgraph "Replication Flow"
        CommitTrigger["Dolt Commit (SQL or CLI)"]
        ExecuteHook["Execute() on CommitHook"]
        RunBackground["Run() on CommitHook"]
        ReplicateLoop["replicate() goroutine"]
        AttemptReplicate["attemptReplicate()"]
        PushToRemote["Push to Remote"]
    end

    CommitHook --> DoltDB_Src
    CommitHook --> DoltDB_Dest
    CommitHook --> SqlContextFactory

    CommitTrigger --> ExecuteHook
    ExecuteHook --> RunBackground
    RunBackground --> ReplicateLoop
    ReplicateLoop --> AttemptReplicate
    AttemptReplicate --> PushToRemote
    
    style CommitHook fill:none
    style DoltDB_Src fill:none
    style DoltDB_Dest fill:none
    style SqlContextFactory fill:none
    style BackgroundThreads fill:none
```
**Diagram: Push-on-Write Commit Hook**

The `commithook` is initialized with a source `DoltDB` (`srcDB`) and a function `destDBF` to create the destination `DoltDB` (`destDB`) [go/libraries/doltcore/sqle/cluster/commithook.go:100-114](). The `replicate` goroutine continuously checks for new commits on `srcDB` and pushes them to `destDB` [go/libraries/doltcore/sqle/cluster/commithook.go:140-186]().

Sources: [go/libraries/doltcore/sqle/cluster/commithook.go:36-79](), [go/libraries/doltcore/sqle/cluster/commithook.go:100-114](), [go/libraries/doltcore/sqle/cluster/commithook.go:140-186]()

---

## MySQL Binlog Replication

Dolt supports MySQL's binary log replication protocol, allowing it to act as either a **Primary** (source) or a **Replica** (sink).

### Dolt as Replica
The `DoltBinlogReplicaController` manages the replication lifecycle. It uses a `binlogReplicaApplier` to process incoming events [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_controller.go:58-66]().

```mermaid
graph TB
    subgraph "Replica Components"
        Controller["DoltBinlogReplicaController"]
        Applier["binlogReplicaApplier"]
        PosStore["binlogPositionStore"]
        Engine["gms.Engine"]
    end

    subgraph "Process Flow"
        StartReplica["StartReplica()"]
        ConnectAndStartStream["connectAndStartReplicationEventStream()"]
        ReplicaBinlogEventHandler["replicaBinlogEventHandler()"]
        ApplyEvent["applyEvent()"]
    end

    Controller --> Applier
    Applier --> Engine
    Applier --> PosStore

    StartReplica --> ConnectAndStartStream
    ConnectAndStartStream --> ReplicaBinlogEventHandler
    ReplicaBinlogEventHandler --> ApplyEvent
    ApplyEvent --> PosStore
```

**Diagram: Binlog Replica Component Mapping**

1.  **Connection**: The applier connects to the source using standard MySQL credentials and SSL settings [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_applier.go:147-181]().
2.  **Execution**: Replicated statements are executed by a special locked user `dolt-binlog-applier` with superuser privileges [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_controller.go:36-37]().
3.  **Persistence**: The replication state (GTIDs, positions) is saved to disk via `binlogPositionStore` to survive restarts [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_applier.go:48-50]().
4.  **Type Handling**: Data is serialized between Dolt's storage and MySQL's wire format using `typeSerializer` implementations for each `query.Type` [go/libraries/doltcore/sqle/binlogreplication/binlog_type_serialization.go:109-147]().

Sources: [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_controller.go:31-84](), [go/libraries/doltcore/sqle/binlogreplication/binlog_replica_applier.go:103-143](), [go/libraries/doltcore/sqle/binlogreplication/binlog_type_serialization.go:109-147]()

### Dolt as Primary
Dolt can serve binlog events to downstream MySQL or Dolt replicas. This requires enabling `@@log_bin`, `@@gtid_mode`, and `@@enforce_gtid_consistency` [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_test.go:33-38]().

```mermaid
graph TD
    subgraph "Primary Components"
        PrimaryController["DoltBinlogPrimaryController"]
        BinlogProducer["binlogProducer"]
        StreamerManager["binlogStreamerManager"]
        LogManager["binlogLogManager"]
    end

    subgraph "Process Flow"
        RegisterReplica["RegisterReplica()"]
        BinlogDumpGtid["BinlogDumpGtid()"]
        ValidateConfig["validateReplicationConfiguration()"]
        StartStream["StartStream()"]
        CalculateMissingGtids["calculateMissingGtids()"]
    end

    PrimaryController --> BinlogProducer
    PrimaryController --> StreamerManager
    BinlogProducer --> LogManager
    StreamerManager --> LogManager

    RegisterReplica --> ValidateConfig
    BinlogDumpGtid --> ValidateConfig
    BinlogDumpGtid --> CalculateMissingGtids
    BinlogDumpGtid --> StartStream
```

**Diagram: Binlog Primary Component Mapping**

1.  **Controller**: `DoltBinlogPrimaryController` implements the GMS interface for serving binlogs [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_controller.go:32-37]().
2.  **Streamer**: `binlogStreamerManager` handles the `COM_BINLOG_DUMP_GTID` command from replicas and streams events [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_controller.go:119-149]().
3.  **Validation**: The primary ensures that the replica's requested GTID set is compatible with available logs [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_controller.go:129-139]().

Sources: [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_controller.go:32-64](), [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_test.go:33-38]()

---

## Cluster Controller

The `cluster.Controller` is a central component for managing replication and cluster-related functionalities in Dolt. It orchestrates the behavior of a Dolt server when it's part of a cluster, determining its role (primary or standby) and managing replication clients and commit hooks.

```mermaid
graph TD
    subgraph "Cluster Controller"
        Controller["cluster.Controller"]
        Config["servercfg.ClusterConfig"]
        PersistentConfig["config.ReadWriteConfig"]
        Role["Role (Primary/Standby)"]
        ReplicationClients["replicationClients []*replicationServiceClient"]
        CommitHooks["commithooks []*commithook"]
        Interceptors["sinterceptor, cinterceptor"]
    end

    subgraph "Initialization"
        NewController["NewController()"]
        ApplyBootstrapConfig["applyBootstrapClusterConfig()"]
        GenerateKeys["ed25519.GenerateKey()"]
        SetupJWKS["standbyRemotesJWKS()"]
        CreateReplicationClients["replicationServiceClients()"]
    end

    NewController --> Controller
    NewController --> ApplyBootstrapConfig
    NewController --> GenerateKeys
    NewController --> SetupJWKS
    NewController --> CreateReplicationClients

    Controller --> Config
    Controller --> PersistentConfig
    Controller --> Role
    Controller --> ReplicationClients
    Controller --> CommitHooks
    Controller --> Interceptors
```

**Diagram: Cluster Controller Architecture**

The `Controller` is initialized by `NewController()` [go/libraries/doltcore/sqle/cluster/controller.go:164-180](). During initialization, it:
*   Applies bootstrap configuration to determine the server's initial `Role` (Primary or Standby) and `epoch` [go/libraries/doltcore/sqle/cluster/controller.go:169-171]().
*   Generates ED25519 keys for secure communication within the cluster [go/libraries/doltcore/sqle/cluster/controller.go:198-201]().
*   Sets up JSON Web Key Sets (JWKS) for authentication between nodes [go/libraries/doltcore/sqle/cluster/controller.go:213-215]().
*   Creates `replicationServiceClient` instances for each configured standby [go/libraries/doltcore/sqle/cluster/controller.go:217-220]().
*   Initializes `commithook` instances for each database to handle push-on-write replication [go/libraries/doltcore/sqle/cluster/controller.go:178]().
*   Sets up gRPC interceptors (`sinterceptor`, `cinterceptor`) to enforce role-based access control (e.g., rejecting writes on a Standby) [go/libraries/doltcore/sqle/cluster/controller.go:186-192]().

Sources: [go/libraries/doltcore/sqle/cluster/controller.go:101-143](), [go/libraries/doltcore/sqle/cluster/controller.go:164-220]()

---

## Configuration Summary

| Variable | Scope | Description |
|----------|-------|-------------|
| `server_id` | Global | Unique ID for the server in a replication topology [go/libraries/doltcore/sqle/binlogreplication/binlog_replication_test.go:79-81]() |
| `log_bin` | Global | Enables binary logging (Primary) [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_test.go:34]() |
| `gtid_mode` | Global | Enables GTID-based replication [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_test.go:36]() |
| `enforce_gtid_consistency` | Global | Ensures GTID consistency for replication [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_test.go:35]() |
| `dolt_read_replica_remote` | Global | Remote name for Dolt-native read replication [go/libraries/doltcore/sqle/dsess/variables.go:48]() |
| `dolt_replicate_to_remote` | Global | Remote name for push-on-write replication [go/libraries/doltcore/sqle/dsess/variables.go:47]() |
| `dolt_replicate_heads` | Global | Comma-separated list of branches to replicate (read replica) [go/libraries/doltcore/sqle/dsess/variables.go:52]() |
| `dolt_replicate_all_heads` | Global | Replicate all branches (read replica) [go/libraries/doltcore/sqle/dsess/variables.go:53]() |
| `dolt_async_replication` | Global | Perform push-on-write replication asynchronously [go/libraries/doltcore/sqle/dsess/variables.go:54]() |
| `dolt_read_replica_force_pull` | Global | Force pull on read replica even if no changes detected [go/libraries/doltcore/sqle/dsess/variables.go:49]() |

Sources: [go/libraries/doltcore/sqle/binlogreplication/binlog_primary_test.go:33-38](), [go/libraries/doltcore/sqle/dsess/variables.go:47-54]()

---

# Page: Version Control System

# Version Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/add.go](go/cmd/dolt/commands/add.go)
- [go/cmd/dolt/commands/branch.go](go/cmd/dolt/commands/branch.go)
- [go/cmd/dolt/commands/checkout.go](go/cmd/dolt/commands/checkout.go)
- [go/cmd/dolt/commands/commit.go](go/cmd/dolt/commands/commit.go)
- [go/cmd/dolt/commands/merge.go](go/cmd/dolt/commands/merge.go)
- [go/cmd/dolt/commands/reset.go](go/cmd/dolt/commands/reset.go)
- [go/cmd/dolt/commands/show.go](go/cmd/dolt/commands/show.go)
- [go/cmd/dolt/commands/status.go](go/cmd/dolt/commands/status.go)
- [go/gen/fb/serial/tag.go](go/gen/fb/serial/tag.go)
- [go/gen/fb/serial/workingset.go](go/gen/fb/serial/workingset.go)
- [go/libraries/doltcore/doltdb/commit.go](go/libraries/doltcore/doltdb/commit.go)
- [go/libraries/doltcore/doltdb/doltdb.go](go/libraries/doltcore/doltdb/doltdb.go)
- [go/libraries/doltcore/doltdb/hooksdatabase.go](go/libraries/doltcore/doltdb/hooksdatabase.go)
- [go/libraries/doltcore/doltdb/workingset.go](go/libraries/doltcore/doltdb/workingset.go)
- [go/libraries/doltcore/dtestutils/testcommands/multienv.go](go/libraries/doltcore/dtestutils/testcommands/multienv.go)
- [go/libraries/doltcore/env/actions/branch.go](go/libraries/doltcore/env/actions/branch.go)
- [go/libraries/doltcore/env/actions/checkout.go](go/libraries/doltcore/env/actions/checkout.go)
- [go/libraries/doltcore/env/actions/commit.go](go/libraries/doltcore/env/actions/commit.go)
- [go/libraries/doltcore/env/actions/reset.go](go/libraries/doltcore/env/actions/reset.go)
- [go/libraries/doltcore/env/actions/staged.go](go/libraries/doltcore/env/actions/staged.go)
- [go/libraries/doltcore/env/environment.go](go/libraries/doltcore/env/environment.go)
- [go/libraries/doltcore/env/multi_repo_env.go](go/libraries/doltcore/env/multi_repo_env.go)
- [go/libraries/doltcore/env/multi_repo_env_test.go](go/libraries/doltcore/env/multi_repo_env_test.go)
- [go/libraries/doltcore/env/repo_state.go](go/libraries/doltcore/env/repo_state.go)
- [go/libraries/doltcore/sqle/database_provider_test.go](go/libraries/doltcore/sqle/database_provider_test.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_branch.go](go/libraries/doltcore/sqle/dprocedures/dolt_branch.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go](go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_checkout_helpers.go](go/libraries/doltcore/sqle/dprocedures/dolt_checkout_helpers.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_reset.go](go/libraries/doltcore/sqle/dprocedures/dolt_reset.go)
- [go/serial/tag.fbs](go/serial/tag.fbs)
- [go/serial/workingset.fbs](go/serial/workingset.fbs)
- [go/store/datas/commit.go](go/store/datas/commit.go)
- [go/store/datas/commit_test.go](go/store/datas/commit_test.go)
- [go/store/datas/database.go](go/store/datas/database.go)
- [go/store/datas/database_common.go](go/store/datas/database_common.go)
- [go/store/datas/database_test.go](go/store/datas/database_test.go)
- [go/store/datas/dataset.go](go/store/datas/dataset.go)
- [go/store/datas/dataset_test.go](go/store/datas/dataset_test.go)
- [go/store/datas/ref_closure.go](go/store/datas/ref_closure.go)
- [go/store/datas/refmap.go](go/store/datas/refmap.go)
- [go/store/datas/tag.go](go/store/datas/tag.go)
- [go/store/datas/tag_test.go](go/store/datas/tag_test.go)
- [go/store/datas/workingset.go](go/store/datas/workingset.go)
- [integration-tests/bats/branch.bats](integration-tests/bats/branch.bats)
- [integration-tests/bats/default-values.bats](integration-tests/bats/default-values.bats)
- [integration-tests/bats/tableplus.bats](integration-tests/bats/tableplus.bats)

</details>



Dolt implements a Git-like version control system for database tables, enabling commits, branches, merges, and complete history tracking. This system adapts Git's workflow to databases, where commits capture snapshots of entire database states rather than file changes.

The version control layer manages data history through a three-state model (working, staged, head) and maintains a commit graph similar to Git's directed acyclic graph (DAG). All version control operations are accessible through both CLI commands (`dolt add`, `dolt commit`, etc.) and SQL stored procedures (`DOLT_ADD()`, `DOLT_COMMIT()`, etc.).

**Related Sections:**
- [Commits and History](#4.1) — Explain commit objects, commit metadata, commit graph traversal, WorkingSet management, and the relationship between SQL transactions and Dolt commits
- [Branches and Tags](#4.2) — Detail branch creation, checkout, deletion, upstream tracking, tag management, and revision databases (database/branch syntax)
- [Merge System](#4.3) — Describe Dolt's three-way merge algorithm, schema merge logic, data merge strategies, conflict detection, and constraint validation during merges
- [Diff and Conflict Resolution](#4.4) — Explain diff calculation, TableDelta structures, conflict representation in system tables, and user workflows for resolving conflicts and constraint violations
- [Rebase, Cherry-Pick, and Revert](#4.5) — Document the dolt rebase, cherry-pick, and revert operations, including their SQL stored procedure interfaces, conflict handling, and the rebase plan execution model

## Three-State Model

Dolt manages database state through three `RootValue` instances, analogous to Git's working directory, staging area, and HEAD. Each `RootValue` represents a complete snapshot of the database, including all tables, schemas, and constraints.

**Three-State Transition Diagram**

```mermaid
graph LR
    Working["WorkingRoot<br/>(RootValue)"]
    Staged["StagedRoot<br/>(RootValue)"]
    Head["HEAD<br/>(Commit)"]
    
    Working -- "dolt add / DOLT_ADD" --> Staged
    Staged -- "dolt commit / DOLT_COMMIT" --> Head
    Head -- "dolt checkout / DOLT_CHECKOUT" --> Working
    Head -- "dolt reset / DOLT_RESET" --> Staged
```

Sources: [go/libraries/doltcore/doltdb/doltdb.go:48-52](), [go/libraries/doltcore/env/actions/commit.go:88-112]()

### State Components

The working and staged states are managed via identifiers:

| Identifier | Type | Description |
|------|------|-------------|
| `WORKING` | `string` | Refers to the current uncommitted working root [go/libraries/doltcore/doltdb/doltdb.go:51]() |
| `STAGED` | `string` | Refers to the staged root ready for commit [go/libraries/doltcore/doltdb/doltdb.go:52]() |

The `DoltDB` struct provides the entry point for resolving these states into data.

Sources: [go/libraries/doltcore/doltdb/doltdb.go:48-53](), [go/libraries/doltcore/doltdb/doltdb.go:128-142]()

## Version Control Architecture

The version control system is implemented through several layers, bridging SQL operations to content-addressable storage.

**Version Control Architecture**

```mermaid
graph TD
    subgraph "Command Layer"
        CLI["CLI Commands<br/>CommitCmd, BranchCmd, MergeCmd"]
        SProcs["Stored Procedures<br/>dolt_commit, dolt_merge, dolt_checkout"]
    end

    subgraph "Actions Layer"
        Actions["env/actions<br/>CommitStagedProps, GetCommitStaged"]
    end

    subgraph "DoltDB Layer"
        DoltDB["doltdb.DoltDB"]
        Methods["NewPendingCommit(),<br/>Resolve(),<br/>NewBranchAtCommit()"]
    end

    subgraph "State Management"
        WorkingSet["WorkingSet<br/>(via dsess.DSess)"]
        RepoState["env.RepoState<br/>(current branch)"]
        Refs["ref.DoltRef<br/>(BranchRef, TagRef)"]
    end

    subgraph "Storage Layer"
        Database["datas.database<br/>(datasets, commits)"]
        ChunkStore["chunks.ChunkStore<br/>(NBS)"]
    end

    CLI --> SProcs
    SProcs --> Actions
    Actions --> Methods
    DoltDB --> Methods
    Methods --> WorkingSet
    Methods --> RepoState
    Methods --> Refs
    DoltDB --> Database
    Database --> ChunkStore
```

Sources: [go/cmd/dolt/commands/commit.go:84-95](), [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:55-61](), [go/libraries/doltcore/env/actions/commit.go:37-48](), [go/libraries/doltcore/doltdb/doltdb.go:128-142](), [go/store/datas/database_common.go:37-41]()

### Core Components

**DoltDB**
The `DoltDB` struct is the primary interface for version control operations. It wraps a `datas.Database` and provides methods for managing commits, branches, and resolving refs.
- Defined at [go/libraries/doltcore/doltdb/doltdb.go:128-142]().
- Uses a `commitCache` to speed up resolution of commit hashes [go/libraries/doltcore/doltdb/doltdb.go:141-141]().

**Commit**
The `Commit` type represents an immutable snapshot of the database.
- It contains a `types.Value` (the data snapshot) and tracks `height` and `addr` [go/store/datas/commit.go:66-70]().
- Commits are identified by a content-addressed `hash.Hash` [go/store/datas/commit.go:85-87]().

**References**
References (`ref.DoltRef`) map human-readable names to specific points in history.
- `BranchRef`: Points to the head of a branch [go/libraries/doltcore/env/actions/branch.go:37-38]().
- `TagRef`: Points to a specific immutable commit [go/store/datas/database_common.go:229-230]().

Sources: [go/libraries/doltcore/doltdb/doltdb.go:128-142](), [go/store/datas/commit.go:66-70](), [go/libraries/doltcore/env/actions/branch.go:37-38]()

## Commit Graph and History

Dolt maintains a directed acyclic graph (DAG) of commits. Each commit points to its parents, enabling history traversal and common ancestor calculation. For details, see [Commits and History](#4.1).

**Commit Graph Structure**

```mermaid
graph BT
    C1["Commit (Root: A)"]
    C2["Commit (Root: B)"]
    C3["Commit (Root: C)"]
    C4["Merge Commit (Root: D)"]
    
    Main["refs/heads/main"]
    Feature["refs/heads/feature"]
    
    C2 -->|parent| C1
    C3 -->|parent| C1
    C4 -->|parent 1| C2
    C4 -->|parent 2| C3
    
    Main -.->|HEAD| C4
    Feature -.->|HEAD| C3
```

Sources: [go/store/datas/commit.go:41-61](), [go/store/datas/commit.go:145-160]()

### Commit Metadata
Commits store rich metadata via `CommitMeta`, including author and committer identities, timestamps, and log messages.
- Author and Committer can be distinct [go/store/datas/commit.go:140-143]().
- Timestamps are stored in milliseconds [go/store/datas/commit.go:153-154]().

Sources: [go/store/datas/commit.go:130-160](), [go/libraries/doltcore/env/actions/commit.go:37-48]()

## Core Version Control Operations

### Record Changes (Commit)
The `performCommit` function in the CLI [go/cmd/dolt/commands/commit.go:100-110]() orchestrates the creation of a new commit by invoking the `DOLT_COMMIT` stored procedure.
- It validates staged changes and commit messages [go/libraries/doltcore/env/actions/commit.go:79-90]().
- It checks for data conflicts or constraint violations before allowing a commit [go/libraries/doltcore/env/actions/commit.go:142-156]().
For details, see [Commits and History](#4.1).

### Branch Management
Branches allow for isolated development histories.
- **Creation**: `CopyBranchOnDB` creates a new branch ref pointing at a specific commit [go/libraries/doltcore/env/actions/branch.go:93-128]().
- **Deletion**: `DeleteBranch` removes the reference and associated working sets [go/libraries/doltcore/env/actions/branch.go:146-166]().
- **Merging**: `DOLT_MERGE` incorporates changes from one branch into another, performing a three-way merge [go/cmd/dolt/commands/merge.go:130-140]().
For details, see [Branches and Tags](#4.2).

### Switching Context (Checkout)
`dolt checkout` updates the session state to a different branch or restores tables from a specific commit.
- The `doDoltCheckout` function [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:63-125]() handles branch switching.
- It can also restore individual tables from `HEAD` or a specific commit [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:154-162]().
For details, see [Branches and Tags](#4.2).

### Merging
Dolt's merge system handles combining divergent histories.
- The `dolt merge` command [go/cmd/dolt/commands/merge.go:91-196]() executes the `DOLT_MERGE` stored procedure.
- It performs a three-way merge, detecting and reporting conflicts.
For details, see [Merge System](#4.3).

### Diff and Conflict Resolution
Dolt provides mechanisms to view differences between states and resolve conflicts.
- Differences are calculated between `RootValue`s.
- Conflicts are stored in system tables and can be resolved by users.
For details, see [Diff and Conflict Resolution](#4.4).

### Rebase, Cherry-Pick, and Revert
Dolt supports advanced history manipulation operations.
- `dolt rebase` rewrites a series of commits onto a new base.
- `dolt cherry-pick` applies specific commits from one branch to another.
- `dolt revert` creates new commits that undo the changes of previous commits.
These operations are exposed via CLI commands and SQL stored procedures. For details, see [Rebase, Cherry-Pick, and Revert](#4.5).

## CLI and SQL Integration

Dolt version control features are exposed via a dual interface. CLI commands are often wrappers around SQL queries that execute version control stored procedures.

| CLI Command | SQL Stored Procedure | Action Implementation |
|-------------|----------------------|-----------------------|
| `dolt commit` | `DOLT_COMMIT()` | `actions.GetCommitStaged` [go/libraries/doltcore/env/actions/commit.go:79]() |
| `dolt checkout` | `DOLT_CHECKOUT()` | `dprocedures.doDoltCheckout` [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:63]() |
| `dolt branch` | `DOLT_BRANCH()` | `actions.CopyBranchOnDB` [go/libraries/doltcore/env/actions/branch.go:93]() |
| `dolt merge` | `DOLT_MERGE()` | `dprocedures.Merge` (invoked via SQL) [go/cmd/dolt/commands/merge.go:130]() |

Sources: [go/cmd/dolt/commands/commit.go:153-165](), [go/cmd/dolt/commands/checkout.go:143-149](), [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:55-61]()

---

# Page: Commits and History

# Commits and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/log.go](go/cmd/dolt/commands/log.go)
- [go/cmd/dolt/commands/log_graph.go](go/cmd/dolt/commands/log_graph.go)
- [go/cmd/dolt/commands/log_graph_test.go](go/cmd/dolt/commands/log_graph_test.go)
- [go/cmd/dolt/commands/read_tables.go](go/cmd/dolt/commands/read_tables.go)
- [go/cmd/dolt/commands/show.go](go/cmd/dolt/commands/show.go)
- [go/cmd/dolt/commands/utils.go](go/cmd/dolt/commands/utils.go)
- [go/gen/fb/serial/commit.go](go/gen/fb/serial/commit.go)
- [go/gen/fb/serial/tag.go](go/gen/fb/serial/tag.go)
- [go/gen/fb/serial/workingset.go](go/gen/fb/serial/workingset.go)
- [go/libraries/doltcore/dconfig/date_parsing.go](go/libraries/doltcore/dconfig/date_parsing.go)
- [go/libraries/doltcore/doltdb/commit.go](go/libraries/doltcore/doltdb/commit.go)
- [go/libraries/doltcore/doltdb/doltdb.go](go/libraries/doltcore/doltdb/doltdb.go)
- [go/libraries/doltcore/doltdb/hooksdatabase.go](go/libraries/doltcore/doltdb/hooksdatabase.go)
- [go/libraries/doltcore/doltdb/workingset.go](go/libraries/doltcore/doltdb/workingset.go)
- [go/libraries/doltcore/env/actions/commitwalk/commitwalk.go](go/libraries/doltcore/env/actions/commitwalk/commitwalk.go)
- [go/libraries/doltcore/env/actions/commitwalk/commitwalk_test.go](go/libraries/doltcore/env/actions/commitwalk/commitwalk_test.go)
- [go/libraries/doltcore/sqle/database_provider_test.go](go/libraries/doltcore/sqle/database_provider_test.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_branch.go](go/libraries/doltcore/sqle/dprocedures/dolt_branch.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_commit.go](go/libraries/doltcore/sqle/dprocedures/dolt_commit.go)
- [go/libraries/utils/gpg/sign.go](go/libraries/utils/gpg/sign.go)
- [go/libraries/utils/gpg/sign_test.go](go/libraries/utils/gpg/sign_test.go)
- [go/libraries/utils/gpg/testdata/private.pgp](go/libraries/utils/gpg/testdata/private.pgp)
- [go/serial/commit.fbs](go/serial/commit.fbs)
- [go/serial/tag.fbs](go/serial/tag.fbs)
- [go/serial/workingset.fbs](go/serial/workingset.fbs)
- [go/store/datas/commit.go](go/store/datas/commit.go)
- [go/store/datas/commit_meta.go](go/store/datas/commit_meta.go)
- [go/store/datas/commit_test.go](go/store/datas/commit_test.go)
- [go/store/datas/database.go](go/store/datas/database.go)
- [go/store/datas/database_common.go](go/store/datas/database_common.go)
- [go/store/datas/database_test.go](go/store/datas/database_test.go)
- [go/store/datas/dataset.go](go/store/datas/dataset.go)
- [go/store/datas/dataset_test.go](go/store/datas/dataset_test.go)
- [go/store/datas/fun_commit_hash.go](go/store/datas/fun_commit_hash.go)
- [go/store/datas/ref_closure.go](go/store/datas/ref_closure.go)
- [go/store/datas/refmap.go](go/store/datas/refmap.go)
- [go/store/datas/tag.go](go/store/datas/tag.go)
- [go/store/datas/tag_meta.go](go/store/datas/tag_meta.go)
- [go/store/datas/tag_test.go](go/store/datas/tag_test.go)
- [go/store/datas/workingset.go](go/store/datas/workingset.go)
- [integration-tests/bats/log.bats](integration-tests/bats/log.bats)

</details>



## Purpose and Scope

This document describes how Dolt manages commits and tracks history, including commit object structure, commit resolution, working set management, and the relationship between SQL transactions and Dolt commits. For information about branches and tags, see [Branches and Tags](#4.2). For merge operations and conflict resolution, see [Merge System](#4.3).

## Commit Object Structure

A Dolt commit is an immutable snapshot of a database at a specific point in time. Each commit contains metadata about the change and references to parent commits, forming a directed acyclic graph (DAG) of history.

### Commit Components

```mermaid
graph TB
    Commit["Commit Object (datas.Commit)"]
    Meta["CommitMeta (datas.CommitMeta)<br/>(author, committer, message)"]
    RootValue["RootValue (doltdb.RootValue)<br/>(database snapshot)"]
    Parents["Parent Commit Addrs (hash.Hash)"]
    Height["Commit Height (uint64)"]
    
    Commit --> Meta
    Commit --> RootValue
    Commit --> Parents
    Commit --> Height
    
    RootValue --> Tables["Table Data"]
    RootValue --> Schema["Schema Definitions"]
    RootValue --> ForeignKeys["Foreign Keys"]
    
    Parents --> Parent1["Parent 1 Hash"]
    Parents --> Parent2["Parent 2 Hash (merge)"]
```

**Sources:** [go/libraries/doltcore/doltdb/commit.go:48-53](), [go/store/datas/commit.go:66-70](), [go/libraries/doltcore/doltdb/doltdb.go:128-142]()

Each commit object contains:

| Component | Type | Description |
|-----------|------|-------------|
| `CommitMeta` | `*datas.CommitMeta` | Author, committer, timestamp, and commit message |
| `rootValue` | `hash.Hash` | Reference to the RootValue (database snapshot) |
| `parents` | `[]*datas.Commit` | List of parent commit objects |
| `height` | `uint64` | Number of commits from initial commit |
| `addr` | `hash.Hash` | Content-addressable hash of the commit |

**Sources:** [go/libraries/doltcore/doltdb/commit.go:48-53](), [go/store/datas/commit.go:66-70]()

### CommitMeta Structure

The `CommitMeta` contains human-readable information about who created the commit and when. Committer name and email are only written when they differ from the author to optimize storage and maintain hash stability for standard commits.

| Field | Description |
|-------|-------------|
| `Name` | Author's name |
| `Email` | Author's email address |
| `Timestamp` | Unix timestamp of commit creation (ms) |
| `Description` | Commit message |
| `UserTimestamp` | Optional user-specified timestamp |
| `Signature` | Optional GPG/SSH signature |

**Sources:** [go/store/datas/commit.go:145-157](), [go/store/datas/commit.go:106-161]()

## Commit Resolution

Dolt provides flexible ways to reference commits through `CommitSpec` objects, which resolve to specific commit hashes.

### CommitSpec System

```mermaid
graph LR
    Input["Commit Reference (string)"]
    
    Input --> Hash["Hash Spec<br/>abc123..."]
    Input --> Ref["Ref Spec<br/>main, feature"]
    Input --> Head["HEAD Spec"]
    
    Hash --> ParseHash["hash.MaybeParse()"]
    Ref --> ResolveRef["GetHashForRefStr()"]
    Head --> CurrentBranch["CWBHeadRef()"]
    
    ParseHash --> CommitHash["Commit Hash"]
    ResolveRef --> CommitHash
    CurrentBranch --> CommitHash
    
    CommitHash --> Ancestor["Ancestor Navigation<br/>^, ~"]
    Ancestor --> FinalCommit["Final Commit"]
```

**Sources:** [go/libraries/doltcore/doltdb/doltdb.go:459-545]()

### Resolution Process

The commit resolution process in `DoltDB.Resolve()` handles three types of commit specs. The resolution process tries multiple reference prefixes in order:
- `refs/heads/` (local branches)
- `refs/tags/` (tags)
- `refs/remotes/` (remote tracking branches)

**Sources:** [go/libraries/doltcore/doltdb/doltdb.go:467-516]()

## WorkingSet Management

The `WorkingSet` tracks the state of uncommitted changes. It maintains distinct root values that represent different stages of data modification.

### WorkingSet Components

```mermaid
graph TB
    WorkingSet["WorkingSet (datas.WorkingSetHead)"]
    
    WorkingSet --> WorkingAddr["Working Root Addr<br/>(unstaged changes)"]
    WorkingSet --> StagedAddr["Staged Root Addr<br/>(changes ready to commit)"]
    WorkingSet --> MergeState["MergeState (doltdb.MergeState)<br/>(active merge info)"]
    WorkingSet --> RebaseState["RebaseState (doltdb.RebaseState)<br/>(active rebase info)"]
    
    WorkingAddr --> WorkingRoot["Working Root Snapshot"]
    StagedAddr --> StagedRoot["Staged Root Snapshot"]
```

**Sources:** [go/libraries/doltcore/doltdb/workingset.go:58-80](), [go/libraries/doltcore/doltdb/workingset.go:129-151]()

### Three-Root System

| Root | Symbol | Description |
|------|--------|-------------|
| **Working Root** | `WORKING` | Contains all changes in the working directory, both staged and unstaged |
| **Staged Root** | `STAGED` | Contains only changes that have been explicitly staged with `dolt add` |
| **HEAD Root** | `HEAD` | The root value from the current commit (immutable) |

**Sources:** [go/libraries/doltcore/doltdb/doltdb.go:48-52](), [go/cmd/dolt/commands/utils.go:68-86]()

## Commit Creation Flow

Creating a commit involves several stages: validating changes, building the commit object with flatbuffers, and writing it to storage.

### Commit Creation Process

```mermaid
sequenceDiagram
    participant CLI as "dolt commit"
    participant DDB as "doltdb.DoltDB"
    participant DS as "datas.Database"
    participant VRW as "types.ValueReadWriter"
    
    CLI->>DDB: CommitWithParentCommits(ctx, root, parents, meta)
    DDB->>VRW: WriteValue(ctx, root)
    DDB->>DS: BuildNewCommit(ctx, ds, val, opts)
    DS->>DS: commit_flatbuffer(vaddr, opts, heights, pcaddr)
    DS->>VRW: WriteValue(ctx, SerialMessage)
    VRW-->>CLI: Return commit hash
```

**Sources:** [go/store/datas/commit.go:106-161](), [go/store/datas/commit.go:163-201](), [go/store/datas/database.go:73-87]()

### Key Commit Creation Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `NewCommitForValue` | [go/store/datas/commit.go:89-95]() | Entry point for creating a new commit object |
| `commit_flatbuffer` | [go/store/datas/commit.go:106-161]() | Serializes commit data into a Flatbuffer message |
| `WriteCommit` | [go/store/datas/database.go:89-91]() | Persists a pre-constructed commit to a dataset |
| `CommitWithWorkingSet` | [go/store/datas/database.go:127-128]() | Atomic update of both branch head and working set |

**Sources:** [go/store/datas/commit.go:89-161](), [go/store/datas/database.go:73-128]()

## History Traversal

Dolt supports Git-style history traversal, including parent navigation and common ancestor detection.

### Parent Resolution

The `Commit` object provides methods to navigate the DAG:

| Method | Returns | Use Case |
|--------|---------|----------|
| `GetParent(ctx, idx)` | `*OptionalCommit` | Access a specific parent by index |
| `ParentHashes(ctx)` | `[]hash.Hash` | Get addresses of all parent commits |
| `NumParents()` | `int` | Count parents (1 for normal, 2+ for merge) |
| `GetCommitClosure(ctx)`| `prolly.CommitClosure` | Materialized closure for fast traversal |

**Sources:** [go/libraries/doltcore/doltdb/commit.go:105-149](), [go/store/datas/commit.go:41-61]()

### Commit Cache

`DoltDB` maintains an LRU cache of materialized commits to speed up future commit resolutions, especially for history queries like `dolt_log`.

| Property | Value |
|----------|-------|
| Default Size | 1,048,576 entries |
| Key | `hash.Hash` |
| Value | `*OptionalCommit` |
| Config Env | `DOLT_COMMIT_CACHE_SIZE` |

**Sources:** [go/libraries/doltcore/doltdb/doltdb.go:60-72](), [go/libraries/doltcore/doltdb/doltdb.go:87-96]()

### Common Ancestor Finding

Finding common ancestors is critical for merge operations. Dolt uses a materialized `parents_closure` in the commit object to perform sub-O(n) calculations.

```go
// FindCommonAncestor finds merge base between two commits
ancestorAddr, ok, err := datas.FindCommonAncestor(ctx, c1, c2, vrw1, vrw2, ns1, ns2)
```

**Sources:** [go/store/datas/commit.go:49-57](), [go/libraries/doltcore/doltdb/commit.go:184-195]()

## SQL Transactions vs Dolt Commits

Dolt distinguishes between SQL transactions (ACID guarantees for session changes) and Dolt commits (persistent version control snapshots).

### Relationship Table

| Action | SQL Transaction | Dolt Commit |
|--------|----------------|-------------|
| **`COMMIT` (SQL)** | Persists session state to the `WorkingSet` | Does not create a version history entry |
| **`dolt_commit()`** | Creates a new `datas.Commit` object | Updates branch HEAD and creates immutable history |
| **Concurrency** | Optimistic locking on `WorkingSet` | Optimistic locking on branch `Dataset` head |

**Sources:** [go/store/datas/database_common.go:43-48](), [go/store/datas/database.go:127-128](), [go/libraries/doltcore/doltdb/doltdb.go:1011-1048]()

### Optimistic Locking

Dolt uses optimistic locking when updating the database root. If another process updates the root between a read and a write, the update fails with `ErrOptimisticLockFailed`.

**Sources:** [go/store/datas/database_common.go:43-44](), [go/store/datas/database.go:113-120]()

## Special Commit States

| State | Description |
|-------|-------------|
| **Ghost Commit** | Encountered in shallow clones where the commit data is missing but the hash is known. `datas.Commit.IsGhost()` [go/store/datas/commit.go:76-79]() returns true for such commits. |
| **Working/Staged** | Special identifiers (`doltdb.Working`, `doltdb.Staged`) used when a commit spec is expected but the user wants the current uncommitted state. `doltdb.IsWorkingSetRef()` [go/libraries/doltcore/doltdb/doltdb.go:145-147]() checks for these. |
| **MergeState** | Tracks in-progress merges, including source commit and unmergable tables. Represented by `doltdb.MergeState` [go/libraries/doltcore/doltdb/workingset.go:129-151](). |
| **RebaseState** | Tracks in-progress rebases, including the "onto" commit and current step. Represented by `doltdb.RebaseState` [go/libraries/doltcore/doltdb/workingset.go:58-80](). |

**Sources:** [go/libraries/doltcore/doltdb/doltdb.go:48-52](), [go/libraries/doltcore/doltdb/commit.go:35-36](), [go/libraries/doltcore/doltdb/workingset.go:58-80](), [go/libraries/doltcore/doltdb/workingset.go:129-151](), [go/store/datas/commit.go:76-79](), [go/libraries/doltcore/doltdb/doltdb.go:145-147]()

---

# Page: Branches and Tags

# Branches and Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/add.go](go/cmd/dolt/commands/add.go)
- [go/cmd/dolt/commands/branch.go](go/cmd/dolt/commands/branch.go)
- [go/cmd/dolt/commands/checkout.go](go/cmd/dolt/commands/checkout.go)
- [go/cmd/dolt/commands/commit.go](go/cmd/dolt/commands/commit.go)
- [go/cmd/dolt/commands/merge.go](go/cmd/dolt/commands/merge.go)
- [go/cmd/dolt/commands/reset.go](go/cmd/dolt/commands/reset.go)
- [go/cmd/dolt/commands/schcmds/schema_cmd_test.go](go/cmd/dolt/commands/schcmds/schema_cmd_test.go)
- [go/cmd/dolt/commands/show.go](go/cmd/dolt/commands/show.go)
- [go/cmd/dolt/commands/status.go](go/cmd/dolt/commands/status.go)
- [go/cmd/dolt/commands/tag.go](go/cmd/dolt/commands/tag.go)
- [go/gen/fb/serial/tag.go](go/gen/fb/serial/tag.go)
- [go/gen/fb/serial/workingset.go](go/gen/fb/serial/workingset.go)
- [go/libraries/doltcore/dbfactory/dirtodbname.go](go/libraries/doltcore/dbfactory/dirtodbname.go)
- [go/libraries/doltcore/doltdb/commit.go](go/libraries/doltcore/doltdb/commit.go)
- [go/libraries/doltcore/doltdb/commit_itr.go](go/libraries/doltcore/doltdb/commit_itr.go)
- [go/libraries/doltcore/doltdb/doltdb.go](go/libraries/doltcore/doltdb/doltdb.go)
- [go/libraries/doltcore/doltdb/hooksdatabase.go](go/libraries/doltcore/doltdb/hooksdatabase.go)
- [go/libraries/doltcore/doltdb/tag.go](go/libraries/doltcore/doltdb/tag.go)
- [go/libraries/doltcore/doltdb/workingset.go](go/libraries/doltcore/doltdb/workingset.go)
- [go/libraries/doltcore/dtestutils/testcommands/multienv.go](go/libraries/doltcore/dtestutils/testcommands/multienv.go)
- [go/libraries/doltcore/env/actions/branch.go](go/libraries/doltcore/env/actions/branch.go)
- [go/libraries/doltcore/env/actions/checkout.go](go/libraries/doltcore/env/actions/checkout.go)
- [go/libraries/doltcore/env/actions/commit.go](go/libraries/doltcore/env/actions/commit.go)
- [go/libraries/doltcore/env/actions/reset.go](go/libraries/doltcore/env/actions/reset.go)
- [go/libraries/doltcore/env/actions/staged.go](go/libraries/doltcore/env/actions/staged.go)
- [go/libraries/doltcore/env/actions/tag.go](go/libraries/doltcore/env/actions/tag.go)
- [go/libraries/doltcore/env/actions/workspace.go](go/libraries/doltcore/env/actions/workspace.go)
- [go/libraries/doltcore/env/environment.go](go/libraries/doltcore/env/environment.go)
- [go/libraries/doltcore/env/multi_repo_env.go](go/libraries/doltcore/env/multi_repo_env.go)
- [go/libraries/doltcore/env/multi_repo_env_test.go](go/libraries/doltcore/env/multi_repo_env_test.go)
- [go/libraries/doltcore/env/repo_state.go](go/libraries/doltcore/env/repo_state.go)
- [go/libraries/doltcore/ref/tag_ref.go](go/libraries/doltcore/ref/tag_ref.go)
- [go/libraries/doltcore/sqle/clusterdb/database.go](go/libraries/doltcore/sqle/clusterdb/database.go)
- [go/libraries/doltcore/sqle/database_provider_test.go](go/libraries/doltcore/sqle/database_provider_test.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_branch.go](go/libraries/doltcore/sqle/dprocedures/dolt_branch.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go](go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_checkout_helpers.go](go/libraries/doltcore/sqle/dprocedures/dolt_checkout_helpers.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_purge_dropped_databases.go](go/libraries/doltcore/sqle/dprocedures/dolt_purge_dropped_databases.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_reset.go](go/libraries/doltcore/sqle/dprocedures/dolt_reset.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_undrop.go](go/libraries/doltcore/sqle/dprocedures/dolt_undrop.go)
- [go/libraries/doltcore/sqle/dropped_databases.go](go/libraries/doltcore/sqle/dropped_databases.go)
- [go/libraries/doltcore/sqle/dsess/dolt_session_test.go](go/libraries/doltcore/sqle/dsess/dolt_session_test.go)
- [go/libraries/doltcore/sqle/dsess/session_db_provider.go](go/libraries/doltcore/sqle/dsess/session_db_provider.go)
- [go/libraries/doltcore/sqle/user_space_database.go](go/libraries/doltcore/sqle/user_space_database.go)
- [go/libraries/utils/errors/error_messages.go](go/libraries/utils/errors/error_messages.go)
- [go/serial/tag.fbs](go/serial/tag.fbs)
- [go/serial/workingset.fbs](go/serial/workingset.fbs)
- [go/store/datas/commit.go](go/store/datas/commit.go)
- [go/store/datas/commit_test.go](go/store/datas/commit_test.go)
- [go/store/datas/database.go](go/store/datas/database.go)
- [go/store/datas/database_common.go](go/store/datas/database_common.go)
- [go/store/datas/database_test.go](go/store/datas/database_test.go)
- [go/store/datas/dataset.go](go/store/datas/dataset.go)
- [go/store/datas/dataset_test.go](go/store/datas/dataset_test.go)
- [go/store/datas/ref_closure.go](go/store/datas/ref_closure.go)
- [go/store/datas/refmap.go](go/store/datas/refmap.go)
- [go/store/datas/tag.go](go/store/datas/tag.go)
- [go/store/datas/tag_test.go](go/store/datas/tag_test.go)
- [go/store/datas/workingset.go](go/store/datas/workingset.go)
- [integration-tests/bats/branch.bats](integration-tests/bats/branch.bats)
- [integration-tests/bats/db-revision-specifiers.bats](integration-tests/bats/db-revision-specifiers.bats)
- [integration-tests/bats/default-values.bats](integration-tests/bats/default-values.bats)
- [integration-tests/bats/tableplus.bats](integration-tests/bats/tableplus.bats)
- [integration-tests/bats/undrop.bats](integration-tests/bats/undrop.bats)

</details>



Branches and tags in Dolt are named references to commits, stored as datasets in the underlying storage layer. Branches point to the current head of a line of development and move forward with new commits, while tags are immutable markers for specific commits. Both are implemented using the reference system with prefixes `refs/heads/`, `refs/tags/`, and `refs/remotes/`.

## Reference System

Dolt uses a hierarchical reference namespace to organize branches, tags, and remote tracking branches. The `ref` package defines the core types for these references.

| Reference Type | Prefix | Code Entity | Description |
|---------------|--------|-------------|-------------|
| Local Branch | `refs/heads/` | `ref.BranchRef` | Local development branches |
| Remote Branch | `refs/remotes/` | `ref.RemoteRef` | Remote tracking branches |
| Tag | `refs/tags/` | `ref.TagRef` | Immutable commit markers |
| Working Set | `refs/workspaces/` | `ref.WorkingSetRef` | Internal refs for uncommitted state |

**Reference Resolution**

When resolving a reference string (e.g., "main"), Dolt tries multiple prefixes in order via the `doltdb.DoltDB` resolution logic. It can resolve branch names, tag names, short hashes, and special identifiers like `HEAD`, `WORKING`, or `STAGED`.

Sources:
- [go/libraries/doltcore/ref/ref.go:1-100]()
- [go/libraries/doltcore/doltdb/doltdb.go:48-52]()
- [go/libraries/doltcore/doltdb/doltdb.go:459-516]()

## Branch Data Model

**Branch Storage**

Branches are stored as entries in the database's dataset map. Each branch entry maps a dataset ID (e.g., `refs/heads/main`) to a commit hash. The `datas.Database` maintains this mapping, and `doltdb.DoltDB` wraps this access to provide higher-level branch operations.

**Code Entity Space: Branch and Reference Mapping**

```mermaid
flowchart TB
    subgraph DoltDB_Object["DoltDB Object (go/libraries/doltcore/doltdb/doltdb.go)"]
        db["datas.Database"]
        commitCache["lru.Cache"]
    end
    
    subgraph RefTypes["Reference Types (go/libraries/doltcore/ref)"]
        BranchRef["ref.BranchRef"]
        TagRef["ref.TagRef"]
        RemoteRef["ref.RemoteRef"]
    end
    
    subgraph Actions["Branch Logic (go/libraries/doltcore/env/actions/branch.go)"]
        CreateBranch["actions.CopyBranchOnDB"]
        DeleteBranch["actions.DeleteBranchOnDB"]
        RenameBranch["actions.RenameBranch"]
    end

    DoltDB_Object --> BranchRef
    DoltDB_Object --> TagRef
    CreateBranch --> DoltDB_Object
    DeleteBranch --> DoltDB_Object
    RenameBranch --> DeleteBranch
```

Sources:
- [go/libraries/doltcore/doltdb/doltdb.go:128-142]()
- [go/libraries/doltcore/doltdb/doltdb.go:1157-1178]()
- [go/libraries/doltcore/env/actions/branch.go:36-70]()
- [go/libraries/doltcore/ref/ref.go:20-50]()

## WorkingSet and Branch State

Each branch has an associated `WorkingSet` that tracks uncommitted state. The WorkingSet is stored separately from the branch commit and contains root values for the working and staged states.

**WorkingSet Structure**

| Root | Field | Description |
|------|-------|-------------|
| Working Root | `workingRoot` | Current uncommitted changes in the session |
| Staged Root | `stagedRoot` | Changes staged for next commit (via `dolt_add`) |
| HEAD Root | Commit's root | The committed state referenced by the branch |

The WorkingSet reference is derived from the branch reference using `ref.WorkingSetRefForHead()`. When a branch is deleted or renamed, its associated WorkingSet must also be managed to prevent orphaned state.

Sources:
- [go/libraries/doltcore/doltdb/workingset.go:35-50]()
- [go/libraries/doltcore/env/actions/branch.go:60-77]()
- [go/libraries/doltcore/env/actions/commit.go:82-88]()

## Branch Operations

### Creating and Managing Branches

Branch management is handled by the `actions` package and exposed via CLI commands or SQL stored procedures.

**Implementation Logic:**
1. **Creation**: `DoltDB.NewBranchAtCommit()` creates the branch reference and an initial WorkingSet [go/libraries/doltcore/doltdb/doltdb.go:1198-1232]().
2. **Deletion**: `actions.DeleteBranchOnDB` verifies if the branch is merged (unless forced) before removing the reference and associated WorkingSet [go/libraries/doltcore/env/actions/branch.go:168-197]().
3. **Renaming**: `actions.RenameBranch` copies the branch and its WorkingSet to a new name and then deletes the old ones [go/libraries/doltcore/env/actions/branch.go:36-82]().

**SQL Stored Procedures:**
- `CALL DOLT_BRANCH('new-branch')`: Handled by `dprocedures.doltBranch` [go/libraries/doltcore/sqle/dprocedures/dolt_branch.go:1-50]().
- `CALL DOLT_BRANCH('-d', 'old-branch')`: Deletes the branch.
- `CALL DOLT_BRANCH('-m', 'old-name', 'new-name')`: Renames the branch.

Sources:
- [go/cmd/dolt/commands/branch.go:124-145]()
- [go/libraries/doltcore/env/actions/branch.go:84-128]()
- [go/libraries/doltcore/sqle/dprocedures/dolt_branch.go:1-50]()

### Switching Branches (Checkout)

The checkout operation updates the session state to point to a different branch.

**Checkout Workflow (Code Entity Space):**

```mermaid
flowchart TD
    Proc["dprocedures.doltCheckout"] --> DoCheckout["dprocedures.doDoltCheckout"]
    DoCheckout --> BranchOrTrack{"Is Branch/Track?"}
    BranchOrTrack -- Yes --> checkoutNewBranch["dprocedures.checkoutNewBranch"]
    BranchOrTrack -- No --> checkoutExisting["dprocedures.checkoutExistingBranchWithWorkingSetFallback"]
    
    checkoutExisting --> Actions["actions.Checkout"]
    Actions --> UpdateSess["dsess.DSess.SetBranch"]
    
    subgraph Session_State["Session State (go/libraries/doltcore/sqle/dsess)"]
        DSess["DSess"]
        DbState["DatabaseSessionState"]
    end
    
    UpdateSess --> DbState
```

**Checkout Behavior:**
- **Branch Checkout**: Switches the current HEAD to the target branch. This involves updating the `HEAD` reference in the `RepoState` and the session's active `WorkingSet`.
- **Table Checkout**: Restores specific tables from a commit or branch without switching HEAD [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:156-161](). This is handled by `checkoutTablesFromCommit` or `checkoutTablesFromHead` [go/libraries/doltcore/sqle/dprocedures/dolt_checkout_helpers.go:1-100]().
- **New Branch**: The `-b` flag creates a new branch and switches to it simultaneously, calling `actions.CopyBranchOnDB` followed by a checkout [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:118-125]().

Sources:
- [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:63-125]()
- [go/cmd/dolt/commands/checkout.go:91-146]()
- [go/libraries/doltcore/env/actions/checkout.go:1-100]()
- [go/libraries/doltcore/sqle/dprocedures/dolt_checkout_helpers.go:1-100]()

## Tag Management

Tags are immutable references pointing to `Tag` objects. A Tag object contains the commit hash, tagger metadata, and an optional message.

**Implementation:**
- **Creation**: `DoltDB.NewTagAtCommit()` creates the tag reference [go/libraries/doltcore/doltdb/doltdb.go:679-695]().
- **Resolution**: `DoltDB.GetTagResolvers()` allows for efficient listing of tags without loading full commit history [go/libraries/doltcore/doltdb/doltdb.go:698-745]().

**SQL Usage:**
- `CALL DOLT_TAG('v1.0')`: Creates a tag.
- `SELECT * FROM dolt_tags`: System table for listing tags.

Sources:
- [go/libraries/doltcore/doltdb/doltdb.go:679-745]()
- [go/cmd/dolt/commands/tag.go:1-50]()
- [go/store/datas/tag.go:1-50]()

## Revision Databases

Dolt supports a unique "revision database" syntax allowing users to access any branch, tag, or commit as a virtual database.

**Syntax**: `database/branch` (e.g., `mydb/feature-branch`)

**Technical Flow**:
1. The SQL engine receives a `USE` command or a qualified table name.
2. `DoltDatabaseProvider` parses the name to see if it contains a revision specifier.
3. If a revision is found, the provider resolves the reference (branch/tag/commit) and returns a read-only `SqlDatabase` instance rooted at that specific point in time.

**Code Entity Space: Revision Database Resolution**

```mermaid
graph TD
    A[SQL Query: USE `mydb/mybranch`] --> B{dsess.DoltDatabaseProvider.Database}
    B --> C{Parse `mydb/mybranch`}
    C --> D{Is it a revision database?}
    D -- Yes --> E[Extract database name "mydb" and revision "mybranch"]
    E --> F[Resolve "mybranch" to a Commit via doltdb.Resolve]
    F --> G[Create Read-Only SqlDatabase for that Commit]
    G --> H[Return SqlDatabase]
    D -- No --> I[Normal database lookup]
    I --> H
```

Sources:
- [go/libraries/doltcore/doltdb/doltdb.go:459-516]()
- [go/libraries/doltcore/sqle/dsess/session_db_provider.go:1-100]()

## Upstream Tracking

Branches can track upstream branches (typically remote branches). This relationship is stored in the `RepoState` or `BranchConfig`.

**Branch Config Structure**:
```go
type BranchConfig struct {
	Merge  ref.MarshalableRef `json:"head"`
	Remote string             `json:"remote"`
}
```

This configuration is used by `dolt pull` and `dolt push` to determine default remote targets and by `dolt status` to calculate ahead/behind counts. The `RepoState` object, loaded by `env.LoadRepoState` [go/libraries/doltcore/env/repo_state.go:147-163](), holds these configurations. The `env.DoltEnv` [go/libraries/doltcore/env/environment.go:82-105]() provides access to the `RepoState`.

Sources:
- [go/libraries/doltcore/env/repo_state.go:65-69]()
- [go/libraries/doltcore/env/repo_state.go:147-163]()
- [go/libraries/doltcore/env/environment.go:82-105]()
- [go/cmd/dolt/commands/branch.go:152-156]()
- [go/cmd/dolt/commands/status.go:1-50]()

---

# Page: Merge System

# Merge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/inspect.go](go/cmd/dolt/commands/inspect.go)
- [go/cmd/dolt/commands/roots.go](go/cmd/dolt/commands/roots.go)
- [go/cmd/dolt/commands/schcmds/update-tag.go](go/cmd/dolt/commands/schcmds/update-tag.go)
- [go/libraries/doltcore/diff/diff_stat.go](go/libraries/doltcore/diff/diff_stat.go)
- [go/libraries/doltcore/doltdb/doltdb_test.go](go/libraries/doltcore/doltdb/doltdb_test.go)
- [go/libraries/doltcore/doltdb/durable/artifact_index.go](go/libraries/doltcore/doltdb/durable/artifact_index.go)
- [go/libraries/doltcore/doltdb/durable/index.go](go/libraries/doltcore/doltdb/durable/index.go)
- [go/libraries/doltcore/doltdb/durable/table.go](go/libraries/doltcore/doltdb/durable/table.go)
- [go/libraries/doltcore/doltdb/foreign_key_test.go](go/libraries/doltcore/doltdb/foreign_key_test.go)
- [go/libraries/doltcore/doltdb/root_val.go](go/libraries/doltcore/doltdb/root_val.go)
- [go/libraries/doltcore/doltdb/table.go](go/libraries/doltcore/doltdb/table.go)
- [go/libraries/doltcore/doltdb/table_test.go](go/libraries/doltcore/doltdb/table_test.go)
- [go/libraries/doltcore/merge/merge.go](go/libraries/doltcore/merge/merge.go)
- [go/libraries/doltcore/merge/merge_prolly_indexes.go](go/libraries/doltcore/merge/merge_prolly_indexes.go)
- [go/libraries/doltcore/merge/merge_prolly_rows.go](go/libraries/doltcore/merge/merge_prolly_rows.go)
- [go/libraries/doltcore/merge/merge_rows.go](go/libraries/doltcore/merge/merge_rows.go)
- [go/libraries/doltcore/merge/merge_schema.go](go/libraries/doltcore/merge/merge_schema.go)
- [go/libraries/doltcore/merge/merge_test.go](go/libraries/doltcore/merge/merge_test.go)
- [go/libraries/doltcore/merge/mutable_secondary_index.go](go/libraries/doltcore/merge/mutable_secondary_index.go)
- [go/libraries/doltcore/merge/schema_integration_test.go](go/libraries/doltcore/merge/schema_integration_test.go)
- [go/libraries/doltcore/merge/schema_merge_test.go](go/libraries/doltcore/merge/schema_merge_test.go)
- [go/libraries/doltcore/merge/violations_fk.go](go/libraries/doltcore/merge/violations_fk.go)
- [go/libraries/doltcore/merge/violations_fk_prolly.go](go/libraries/doltcore/merge/violations_fk_prolly.go)
- [go/libraries/doltcore/merge/violations_unique_prolly.go](go/libraries/doltcore/merge/violations_unique_prolly.go)
- [go/libraries/doltcore/schema/tag.go](go/libraries/doltcore/schema/tag.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_conflicts_resolve.go](go/libraries/doltcore/sqle/dprocedures/dolt_conflicts_resolve.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_merge.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_merge.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_schema_merge.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_schema_merge.go)
- [go/libraries/doltcore/sqle/index/key_builder.go](go/libraries/doltcore/sqle/index/key_builder.go)
- [go/libraries/doltcore/sqle/index/key_builder_test.go](go/libraries/doltcore/sqle/index/key_builder_test.go)
- [go/libraries/doltcore/table/editor/creation/external_build_index.go](go/libraries/doltcore/table/editor/creation/external_build_index.go)
- [go/libraries/doltcore/table/editor/creation/index.go](go/libraries/doltcore/table/editor/creation/index.go)
- [go/store/constants/version.go](go/store/constants/version.go)
- [go/store/prolly/sort/external.go](go/store/prolly/sort/external.go)
- [go/store/types/format.go](go/store/types/format.go)
- [integration-tests/bats/column_tags.bats](integration-tests/bats/column_tags.bats)
- [integration-tests/bats/commit.bats](integration-tests/bats/commit.bats)
- [integration-tests/bats/constraint-violations.bats](integration-tests/bats/constraint-violations.bats)
- [integration-tests/bats/merge.bats](integration-tests/bats/merge.bats)
- [integration-tests/bats/schema-conflicts.bats](integration-tests/bats/schema-conflicts.bats)
- [integration-tests/bats/sql-merge.bats](integration-tests/bats/sql-merge.bats)

</details>



## Purpose and Scope

This document details Dolt's three-way merge system, which combines changes from two divergent branches by finding their common ancestor and reconciling differences. The merge system handles both schema changes and data changes, detecting conflicts and constraint violations in the process.

For information about viewing merge conflicts after they occur, see **4.4 Diff and Conflict Resolution**. For details on commits and the commit graph that merges operate on, see **4.1 Commits and History**. For branch operations that trigger merges, see **4.2 Branches and Tags**.

---

## Overview: Three-Way Merge Algorithm

Dolt implements a three-way merge algorithm that operates on three root values:
- **Ancestor Root** (`ancRoot`): The common ancestor of both branches.
- **Our Root** (`ourRoot`): The current branch's root (left side).
- **Their Root** (`theirRoot`): The merging branch's root (right side).

The merge produces a new `RootValue` containing merged data, conflicts, constraint violations, and schema conflicts.

### Natural Language to Code Entity Space: Merge Core

The following diagram maps high-level merge concepts to their primary implementation entities in the Dolt codebase.

```mermaid
graph TB
    subgraph "Three-Way Merge Inputs"
        Ancestor["Ancestor Root<br/>(Common Base)"]
        Ours["Our Root<br/>(Current Branch)"]
        Theirs["Their Root<br/>(Merge Branch)"]
    end
    
    subgraph "Merge Implementation Entities"
        FindAncestor["doltdb.GetCommitAncestor()"]
        RootMerger["merge.RootMerger"]
        TableMerger["merge.TableMerger"]
        SchemaMerge["merge.SchemaMerge()"]
        DataMerge["merge.mergeProllyTable()"]
    end
    
    subgraph "Merge Result Structures"
        MergedRoot["doltdb.RootValue"]
        Result["merge.Result"]
        Artifacts["durable.ArtifactIndex"]
        Stats["merge.MergeStats"]
    end
    
    Ancestor --> FindAncestor
    Ours --> FindAncestor
    Theirs --> FindAncestor
    
    FindAncestor --> RootMerger
    RootMerger --> SchemaMerge
    RootMerger --> TableMerger
    TableMerger --> DataMerge
    
    DataMerge --> Result
    Result --> MergedRoot
    Result --> Artifacts
    Result --> Stats
```

**Sources:** [go/libraries/doltcore/merge/merge.go:56-87](), [go/libraries/doltcore/merge/merge.go:169-176](), [go/libraries/doltcore/merge/merge_rows.go:60-86](), [go/libraries/doltcore/merge/merge_rows.go:155-165]()

---

## Merge Pipeline

The merge system processes tables through a multi-stage pipeline coordinated by `MergeRoots` [go/libraries/doltcore/merge/merge.go:170]().

```mermaid
graph TD
    A["MergeRoots()"] --> B{"Merge Database Collations"};
    B --> C["GetTableDeltas()"];
    C --> D{"SchemaMerge()"};
    D --> E{"Validate Primary Keys<br/>ArePrimaryKeySetsDiffable()"};
    E --> F{"mergeProllyTable()"};
    F --> G{"threeWayDiffer()"};
    G --> H{"valueMerger.TryMerge()"};
    H --> I["uniqValidator"];
    H --> J["nullValidator"];
    H --> K["checkValidator"];
    H --> L["prollyParentSecDiffFkConstraintViolations()"];

    subgraph "Stage 1: Preparation"
        B;
        C;
    end

    subgraph "Stage 2: Schema Merge"
        D;
        E;
    end

    subgraph "Stage 3: Data Merge"
        F;
        G;
        H;
    end

    subgraph "Stage 4: Validation"
        I;
        J;
        K;
        L;
    end
```

**Sources:** [go/libraries/doltcore/merge/merge.go:169-210](), [go/libraries/doltcore/merge/merge_prolly_rows.go:57-107](), [go/libraries/doltcore/merge/merge_prolly_rows.go:149-220]()

---

## Schema Merging

Schema merging reconciles DDL changes using `SchemaMerge` [go/libraries/doltcore/merge/merge_schema.go:168](). It identifies conflicts in columns, indexes, and constraints.

### Schema Conflict Types
Dolt detects several types of schema conflicts, defined by `conflictKind` [go/libraries/doltcore/merge/merge_schema.go:34]():
- `TagCollision`: Same tag used for different column definitions [go/libraries/doltcore/merge/merge_schema.go:37]().
- `NameCollision`: Same column name used for different tags or incompatible types [go/libraries/doltcore/merge/merge_schema.go:38]().
- `DuplicateIndexColumnSet`: Multiple indexes covering the same set of columns [go/libraries/doltcore/merge/merge_schema.go:44-45]().
- `ModifyDeleteConflict`: Table modified on one branch and deleted on the other [go/libraries/doltcore/merge/merge_schema.go:56]().

**Sources:** [go/libraries/doltcore/merge/merge_schema.go:34-45](), [go/libraries/doltcore/merge/merge_schema.go:51-57]()

### Primary Key Validation
Dolt requires primary key sets to be diffable for a data merge to proceed. If primary keys have changed incompatibly since the ancestor, the merge aborts. This check is performed by `schema.ArePrimaryKeySetsDiffable` [go/libraries/doltcore/merge/merge_schema.go:190]().

**Sources:** [go/libraries/doltcore/merge/merge_schema.go:190-194](), [go/libraries/doltcore/merge/merge.go:32-34]()

---

## Data Merging with Prolly Trees

Data merging operates on Prolly Trees and uses a `threeWayDiffer` [go/libraries/doltcore/merge/merge_prolly_rows.go:161]() to reconcile row-level changes.

### Core Components

| Component | Role | Source |
|-----------|------|--------|
| `TableMerger` | Holds table-specific state (left, right, and ancestor tables/schemas). | [go/libraries/doltcore/merge/merge_rows.go:60-86]() |
| `valueMerger` | Handles cell-level merging and schema mapping between branches. | [go/libraries/doltcore/merge/merge_prolly_rows.go:82-83]() |
| `secondaryMerger` | Merges secondary index data into a `patchBuffer`. | [go/libraries/doltcore/merge/merge_prolly_rows.go:158]() |
| `conflictMerger` | Records data conflicts into the artifacts index. | [go/libraries/doltcore/merge/merge_prolly_rows.go:158]() |

**Sources:** [go/libraries/doltcore/merge/merge_rows.go:60-86](), [go/libraries/doltcore/merge/merge_prolly_rows.go:82-83](), [go/libraries/doltcore/merge/merge_prolly_rows.go:158]()

### Cell-Level Merge Logic
When both sides modify the same row, the system attempts to resolve changes at the column level:
1. If only one side changed a specific column, that change is accepted.
2. If both sides changed the same column to the same value, it is accepted.
3. If both sides changed the same column to different values, it results in a conflict (unless it is a JSON type that can be merged).

Adaptive encoding differences between branches (e.g., one branch uses adaptive storage for `TEXT` while the other does not) trigger a row rewrite via `LeftNeedsRewrite` or `RightNeedsRewrite` [go/libraries/doltcore/merge/merge_prolly_rows.go:98-104]().

**Sources:** [go/libraries/doltcore/merge/merge_prolly_rows.go:93-104](), [go/libraries/doltcore/merge/merge_prolly_rows.go:82-83]()

---

## Constraint Validation

During a merge, Dolt validates that the resulting data satisfies all database constraints.

### Unique and Null Validation
- `uniqValidator`: Checks for duplicate keys in unique indexes caused by the merge.
- `nullValidator`: Ensures that `NOT NULL` constraints are not violated, particularly when adding new non-nullable columns without default values [go/libraries/doltcore/merge/merge_schema.go:47]().

**Sources:** [go/libraries/doltcore/merge/merge_prolly_rows.go:211-212](), [go/libraries/doltcore/merge/merge_schema.go:47]()

### Foreign Key Validation
Foreign key violations are detected by diffing parent and child tables.
- `prollyParentSecDiffFkConstraintViolations`: Scans for dangling children when parent rows are removed or modified [go/libraries/doltcore/merge/violations_fk_prolly.go:39]().
- `prollyParentPriDiffFkConstraintViolations`: Used when parent secondary indexes are missing [go/libraries/doltcore/merge/violations_fk_prolly.go:134]().

**Sources:** [go/libraries/doltcore/merge/violations_fk_prolly.go:39-44](), [go/libraries/doltcore/merge/violations_fk_prolly.go:134-139]()

### Check Constraints
- `checkValidator`: Evaluates `CHECK` expressions against merged rows. If an expression evaluates to false, a constraint violation is recorded in the artifacts table [go/libraries/doltcore/merge/merge_prolly_rows.go:205]().

**Sources:** [go/libraries/doltcore/merge/merge_prolly_rows.go:205-208]()

---

## Conflict and Violation Artifacts

When automatic resolution fails, Dolt stores artifacts in the table using the `durable.ArtifactIndex` [go/libraries/doltcore/doltdb/table.go:136]().

### Natural Language to Code Entity Space: Artifacts

```mermaid
graph LR
    subgraph "Logical Artifacts"
        Conflict["Data Conflict"]
        Violation["Constraint Violation"]
    end

    subgraph "Implementation Entities"
        ArtifactIdx["durable.ArtifactIndex"]
        ConflictCount["ArtifactIndex.ConflictCount()"]
        ViolationCount["ArtifactIndex.ConstraintViolationCount()"]
        ArtEditor["prolly.ArtifactMap.Editor()"]
    end

    Conflict --> ArtifactIdx
    Violation --> ArtifactIdx
    ArtifactIdx --> ConflictCount
    ArtifactIdx --> ViolationCount
    ArtifactIdx --> ArtEditor
```

Data conflicts and constraint violations are accessible via system tables like `dolt_conflicts_<table>` and `dolt_constraint_violations_<table>`.

**Sources:** [go/libraries/doltcore/doltdb/table.go:136-165](), [go/libraries/doltcore/merge/merge_prolly_rows.go:196-197](), [go/libraries/doltcore/sqle/enginetest/dolt_queries_merge.go:100-104]()

---

## Special Merge Operations

### Fast-Forward Merge
If the current branch is a direct ancestor of the merge target, Dolt performs a fast-forward, simply moving the branch pointer to the target commit. This is indicated by `ErrFastForward` [go/libraries/doltcore/merge/merge.go:31]().

**Sources:** [go/libraries/doltcore/merge/merge.go:31]()

### Auto-Increment Merging
Dolt reconciles auto-increment counters by taking the maximum value from both sides of the merge to ensure new inserts do not collide with existing data from either branch [go/libraries/doltcore/merge/merge_prolly_rows.go:125-147]().

**Sources:** [go/libraries/doltcore/merge/merge_prolly_rows.go:125-147]()

---

# Page: Diff and Conflict Resolution

# Diff and Conflict Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/diff.go](go/cmd/dolt/commands/diff.go)
- [go/cmd/dolt/commands/diff_filter_test.go](go/cmd/dolt/commands/diff_filter_test.go)
- [go/cmd/dolt/commands/diff_output.go](go/cmd/dolt/commands/diff_output.go)
- [go/libraries/doltcore/diff/table_deltas.go](go/libraries/doltcore/diff/table_deltas.go)
- [go/libraries/doltcore/merge/violations_prolly.go](go/libraries/doltcore/merge/violations_prolly.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_diff.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff_stat.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_diff_stat.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_diff_summary.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_diff_summary.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_preview_merge_conflicts.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_preview_merge_conflicts.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_preview_merge_conflicts_summary.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_preview_merge_conflicts_summary.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_query_diff.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_query_diff.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_reflog.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_reflog.go)
- [go/libraries/doltcore/sqle/dtables/blame_view.go](go/libraries/doltcore/sqle/dtables/blame_view.go)
- [go/libraries/doltcore/sqle/dtables/branches_table.go](go/libraries/doltcore/sqle/dtables/branches_table.go)
- [go/libraries/doltcore/sqle/dtables/column_diff_table.go](go/libraries/doltcore/sqle/dtables/column_diff_table.go)
- [go/libraries/doltcore/sqle/dtables/commit_ancestors_table.go](go/libraries/doltcore/sqle/dtables/commit_ancestors_table.go)
- [go/libraries/doltcore/sqle/dtables/commit_diff_table.go](go/libraries/doltcore/sqle/dtables/commit_diff_table.go)
- [go/libraries/doltcore/sqle/dtables/commits_table.go](go/libraries/doltcore/sqle/dtables/commits_table.go)
- [go/libraries/doltcore/sqle/dtables/conflicts_tables.go](go/libraries/doltcore/sqle/dtables/conflicts_tables.go)
- [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go](go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go)
- [go/libraries/doltcore/sqle/dtables/constraint_violations.go](go/libraries/doltcore/sqle/dtables/constraint_violations.go)
- [go/libraries/doltcore/sqle/dtables/constraint_violations_prolly.go](go/libraries/doltcore/sqle/dtables/constraint_violations_prolly.go)
- [go/libraries/doltcore/sqle/dtables/diff_iter.go](go/libraries/doltcore/sqle/dtables/diff_iter.go)
- [go/libraries/doltcore/sqle/dtables/diff_secondary_iter.go](go/libraries/doltcore/sqle/dtables/diff_secondary_iter.go)
- [go/libraries/doltcore/sqle/dtables/diff_table.go](go/libraries/doltcore/sqle/dtables/diff_table.go)
- [go/libraries/doltcore/sqle/dtables/log_table.go](go/libraries/doltcore/sqle/dtables/log_table.go)
- [go/libraries/doltcore/sqle/dtables/unscoped_diff_table.go](go/libraries/doltcore/sqle/dtables/unscoped_diff_table.go)
- [go/libraries/doltcore/sqle/dtables/user_space_system_table.go](go/libraries/doltcore/sqle/dtables/user_space_system_table.go)
- [go/libraries/doltcore/sqle/dtables/workspace_table.go](go/libraries/doltcore/sqle/dtables/workspace_table.go)
- [go/libraries/doltcore/sqle/enginetest/ddl_queries.go](go/libraries/doltcore/sqle/enginetest/ddl_queries.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_diff.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_diff.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_workspace.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_workspace.go)
- [go/libraries/doltcore/sqle/enginetest/system_table_function_index_tests.go](go/libraries/doltcore/sqle/enginetest/system_table_function_index_tests.go)
- [go/libraries/doltcore/sqle/history_table.go](go/libraries/doltcore/sqle/history_table.go)
- [integration-tests/bats/blame-system-view.bats](integration-tests/bats/blame-system-view.bats)
- [integration-tests/bats/diff.bats](integration-tests/bats/diff.bats)
- [integration-tests/bats/diff.json](integration-tests/bats/diff.json)
- [integration-tests/bats/helper/sql-diff.bash](integration-tests/bats/helper/sql-diff.bash)
- [integration-tests/bats/helper/windows-compat.bash](integration-tests/bats/helper/windows-compat.bash)
- [integration-tests/bats/ignore.bats](integration-tests/bats/ignore.bats)
- [integration-tests/bats/json-diff.bats](integration-tests/bats/json-diff.bats)
- [integration-tests/bats/sql-diff.bats](integration-tests/bats/sql-diff.bats)

</details>



## Purpose and Scope

This document describes Dolt's diff calculation and conflict resolution systems. It covers how Dolt computes differences between commits, how conflicts are detected during merges, how conflicts are stored and represented in system tables, and the workflows for resolving them.

For information about the merge system that produces conflicts, see [4.3 Merge System](). For information about commits and version history, see [4.1 Commits and History]().

---

## Overview

Dolt's diff and conflict resolution system operates at two levels: **calculating diffs** between any two root values, and **detecting conflicts** when merging changes from multiple branches. When conflicts occur, they are stored as **artifacts** in special system tables that users can query and modify to resolve them.

### System Architecture Diagram

This diagram maps the natural language concepts of diff and merge to the specific code entities responsible for them.

```mermaid
graph TB
    subgraph "Diff Calculation (Code Space)"
        A["doltdb.RootValue (from)"]
        B["doltdb.RootValue (to)"]
        C["diff.TableDelta<br/>diff.TableDeltaSummary"]
        D["tree.ThreeWayDiffer<br/>prolly.DiffMaps"]
    end
    
    subgraph "Conflict Types (Code Space)"
        E["Data Conflicts<br/>DiffOpDivergentModifyConflict"]
        F["Schema Conflicts<br/>SchemaConflict"]
        G["Constraint Violations<br/>ArtifactTypeUniqueKeyViol"]
    end
    
    subgraph "Storage (System Tables)"
        H["DOLT_DIFF_&lt;table&gt;"]
        I["DOLT_CONFLICTS_&lt;table&gt;"]
        J["DOLT_CONSTRAINT_VIOLATIONS_&lt;table&gt;"]
    end
    
    subgraph "Resolution (Code Space)"
        K["dtables.ProllyConflictsTable"]
        L["dtablefunctions.DoltDiff"]
        M["dolt_commit"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    
    E --> I
    F --> I
    G --> J
    D --> H
    
    K --> M
    L --> H
```
Sources: [go/libraries/doltcore/diff/table_deltas.go:64-91](), [go/libraries/doltcore/sqle/dtables/diff_table.go:58-73](), [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:82-95]()

---

## Diff Calculation

### TableDelta Structures

Dolt represents differences between two versions of a table using the `TableDelta` and `TableDeltaSummary` types. These structures capture both schema changes and data changes.

| Field | Type | Description |
|-------|------|-------------|
| `FromName` | `doltdb.TableName` | Table name in the "from" root [go/libraries/doltcore/diff/table_deltas.go:65]() |
| `ToName` | `doltdb.TableName` | Table name in the "to" root [go/libraries/doltcore/diff/table_deltas.go:66]() |
| `DiffType` | `string` | One of: `added`, `modified`, `renamed`, `dropped` [go/libraries/doltcore/diff/table_deltas.go:46-51]() |
| `DataChange` | `bool` | Whether data rows changed [go/libraries/doltcore/diff/table_deltas.go:85]() |
| `SchemaChange` | `bool` | Whether schema changed [go/libraries/doltcore/diff/table_deltas.go:86]() |
| `AlterStmts` | `[]string` | SQL ALTER statements generated for schema changes [go/libraries/doltcore/diff/table_deltas.go:90]() |

Sources: [go/libraries/doltcore/diff/table_deltas.go:64-91](), [go/libraries/doltcore/diff/table_deltas.go:83-91]()

### Diff System Tables

Dolt exposes diffs via several system tables and table-valued functions:

1.  **`DOLT_DIFF_<table_name>`**: Shows row-level changes for a specific table across its history [go/libraries/doltcore/sqle/dtables/diff_table.go:91-116](). The `DiffTable` struct implements `sql.Table`, `sql.IndexedTable`, `sql.IndexAddressable`, and `sql.StatisticsTable` [go/libraries/doltcore/sqle/dtables/diff_table.go:53-56](). It uses `prollyDiffIter` to iterate over row differences [go/libraries/doltcore/sqle/dtables/diff_iter.go:37-57]().
2.  **`dolt_diff`**: A global system table showing which tables changed in each commit [go/libraries/doltcore/sqle/dtables/unscoped_diff_table.go:47-54](). This is implemented by `UnscopedDiffTable` [go/libraries/doltcore/sqle/dtables/unscoped_diff_table.go:47-54]().
3.  **`dolt_commit_diff_<table_name>`**: Compares a specific table between two specific commits [go/libraries/doltcore/sqle/dtables/commit_diff_table.go:40-56](). This is implemented by `CommitDiffTable` [go/libraries/doltcore/sqle/dtables/commit_diff_table.go:40-56]().
4.  **`dolt_history_<table_name>`**: Provides the full history of rows for a table, including commit metadata [go/libraries/doltcore/sqle/history_table.go:59-65]().

Sources: [go/libraries/doltcore/sqle/dtables/diff_table.go:91-116](), [go/libraries/doltcore/sqle/dtables/diff_table.go:53-56](), [go/libraries/doltcore/sqle/dtables/diff_iter.go:37-57](), [go/libraries/doltcore/sqle/dtables/unscoped_diff_table.go:47-54](), [go/libraries/doltcore/sqle/dtables/commit_diff_table.go:40-56](), [go/libraries/doltcore/sqle/history_table.go:59-65]()

### Diff Output Modes

The `dolt diff` command supports several visual modes for presenting row changes:

- **Row Mode**: Modified rows are shown as an "old" row (removed) and a "new" row (added) [go/cmd/dolt/commands/diff.go:90-91]().
- **Line Mode**: Modified rows are shown as a single row with `+` and `-` markers inside columns [go/cmd/dolt/commands/diff.go:90-91]().
- **In-Place Mode**: Side-by-side color-coded changes [go/cmd/dolt/commands/diff.go:90-91]().
- **Context Mode**: Adaptive mode using line mode for multi-line columns and row mode otherwise [go/cmd/dolt/commands/diff.go:90-91]().

The `diffWriter` interface [go/cmd/dolt/commands/diff_output.go:43-61]() abstracts these output formats, with `tabularDiffWriter` [go/cmd/dolt/commands/diff_output.go:87-90]() handling the default tabular output.

Sources: [go/cmd/dolt/commands/diff.go:47-62](), [go/cmd/dolt/commands/diff.go:90-91](), [go/cmd/dolt/commands/diff_output.go:64-75](), [go/cmd/dolt/commands/diff_output.go:43-61](), [go/cmd/dolt/commands/diff_output.go:87-90]()

---

## Conflict Detection and Representation

### Prolly Conflict Tables

When a merge results in data conflicts, Dolt populates `dolt_conflicts_<table_name>`. This table is backed by the `ProllyConflictsTable` implementation [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:82-95]().

The schema for a conflict table includes columns from the base, ours, and theirs versions of the row. The `GetConflictOffsets` function [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:173-206]() defines the layout of these columns for both keyed and keyless tables.

| Column Category | Prefix / Name | Description |
|-----------------|---------------|-------------|
| Base Version | `base_` | Values from the common ancestor [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:152-153]() |
| Our Version | `our_` | Values from the current branch [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:152-153]() |
| Their Version | `their_` | Values from the branch being merged [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:152-153]() |
| Diff Types | `our_diff_type` | Type of change on our side (modified/removed) [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:166-170]() |
| Metadata | `dolt_conflict_id` | Unique identifier for the conflict [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:166-170]() |

Sources: [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:152-196](), [go/libraries/doltcore/sqle/dtables/diff_table.go:41-51](), [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:82-95](), [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:173-206]()

### Constraint Violations

Constraint violations (Unique Key, Foreign Key, Check, Not Null) are stored as artifacts. These are represented via `ProllyConstraintViolationsTable` [go/libraries/doltcore/sqle/dtables/constraint_violations_prolly.go]().

The structure of a violation record:
- **Row Data**: The columns of the row that caused the violation.
- **`violation_type`**: Integer code indicating the type (e.g., Unique Key) [go/libraries/doltcore/sqle/dtables/constraint_violations.go]().
- **`violation_info`**: JSON blob containing metadata about the failed constraint (e.g., the name of the unique index) [go/libraries/doltcore/sqle/dtables/constraint_violations.go]().

Sources: [go/libraries/doltcore/sqle/dtables/constraint_violations.go](), [go/libraries/doltcore/sqle/dtables/constraint_violations_prolly.go]()

---

## Resolution Workflows

### Data Flow for Resolution

The following diagram illustrates how a user interacts with system tables to resolve conflicts in the code.

```mermaid
graph LR
    subgraph "User Workflow"
        U["SQL User"]
        Q["SELECT * FROM DOLT_CONFLICTS_t"]
    end

    subgraph "Code Entities"
        CI["dtables.prollyConflictRowIter"]
        CT["dtables.ProllyConflictsTable"]
        RD["sql.RowDeleter<br/>newProllyConflictDeleter"]
        RU["sql.RowUpdater<br/>newProllyConflictOurTableUpdater"]
    end

    subgraph "Storage"
        AM["prolly.ArtifactMap"]
        T["doltdb.Table"]
    end

    U --> Q
    Q --> CT
    CT --> CI
    U -- "DELETE FROM DOLT_CONFLICTS_t" --> RD
    U -- "UPDATE DOLT_CONFLICTS_t" --> RU
    RD --> AM
    RU --> T
```
Sources: [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:120-131](), [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:132-146]()

### Resolution Steps

1.  **Identify Conflicts**: Use `dolt_status` or query `dolt_conflicts_<table_name>` to find rows requiring attention.
2.  **Choose a Version**:
    -   **Manual Update**: Update the base table directly with the correct values.
    -   **Resolve Stored Procedure**: Call `dolt_conflicts_resolve` to bulk-accept `--ours` or `--theirs` [go/libraries/doltcore/sqle/dprocedures/dolt_conflicts_resolve.go]().
3.  **Clear Artifacts**: Once the base table is correct, the conflict must be removed from the system table:
    ```sql
    DELETE FROM dolt_conflicts_mytable WHERE dolt_conflict_id = '...';
    ```
    This removes the conflict entry from the `ArtifactMap` [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:128-130]().
4.  **Finalize**: After all conflicts and violations are cleared, the merge can be committed using `dolt_commit`.

Sources: [go/libraries/doltcore/sqle/dtables/conflicts_tables_prolly.go:97-131](), [go/libraries/doltcore/sqle/enginetest/dolt_queries_diff.go:29-57](), [go/libraries/doltcore/sqle/dprocedures/dolt_conflicts_resolve.go]()

---

# Page: Rebase, Cherry-Pick, and Revert

# Rebase, Cherry-Pick, and Revert

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/cherry-pick.go](go/cmd/dolt/commands/cherry-pick.go)
- [go/cmd/dolt/commands/rebase.go](go/cmd/dolt/commands/rebase.go)
- [go/cmd/dolt/commands/revert.go](go/cmd/dolt/commands/revert.go)
- [go/libraries/doltcore/cherry_pick/cherry_pick.go](go/libraries/doltcore/cherry_pick/cherry_pick.go)
- [go/libraries/doltcore/merge/action.go](go/libraries/doltcore/merge/action.go)
- [go/libraries/doltcore/rebase/rebase.go](go/libraries/doltcore/rebase/rebase.go)
- [go/libraries/doltcore/revert/revert.go](go/libraries/doltcore/revert/revert.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_cherry_pick.go](go/libraries/doltcore/sqle/dprocedures/dolt_cherry_pick.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_merge.go](go/libraries/doltcore/sqle/dprocedures/dolt_merge.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go](go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_revert.go](go/libraries/doltcore/sqle/dprocedures/dolt_revert.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_cherry_pick.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_cherry_pick.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_rebase.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_rebase.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_revert.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_revert.go)
- [integration-tests/bats/cherry-pick.bats](integration-tests/bats/cherry-pick.bats)
- [integration-tests/bats/commit_verification.bats](integration-tests/bats/commit_verification.bats)
- [integration-tests/bats/rebase.bats](integration-tests/bats/rebase.bats)
- [integration-tests/bats/revert.bats](integration-tests/bats/revert.bats)
- [integration-tests/bats/sql-cherry-pick.bats](integration-tests/bats/sql-cherry-pick.bats)

</details>



This page documents the Dolt version control operations **Rebase**, **Cherry-Pick**, and **Revert**. It covers their implementation in the Dolt codebase, particularly their SQL stored procedure interfaces, conflict handling mechanisms, and the internal execution models such as the rebase plan engine. These operations enable flexible history rewriting, selective commit application, and undoing changes, analogous to Git operations, but adapted for Dolt’s SQL version-controlled database framework.

---

## 1. Introduction and Scope

Dolt integrates Git-like version control directly into a SQL database environment, enabling rich version history, branching, and rewriting with familiar concepts. The operations **rebase**, **cherry-pick**, and **revert** are complex history-modifying procedures that allow users to:

- **Rebase**: Replay or reorder commits on top of another branch or base commit, optionally interactively editing, squashing, or dropping commits.
- **Cherry-Pick**: Apply the change(s) introduced by a single commit onto the current branch, independent of branch history.
- **Revert**: Undo the effects of a commit or series of commits by applying inverse changes.

Because Dolt implements these fully inside the SQL query engine and exposes them through stored procedures (`DOLT_REBASE`, `DOLT_CHERRY_PICK`, and `DOLT_REVERT`), the design involves careful session management, conflict detection and resolution, and transactional integrity.

---

## 2. Overview of Operations in Dolt

| Operation    | Purpose                                                     | CLI Command       | Stored Procedure     | Key Code Packages           |
|--------------|-------------------------------------------------------------|-------------------|---------------------|-----------------------------|
| Rebase       | Reapply commits on different base, with editing capabilities| `dolt rebase`     | `DOLT_REBASE`       | `rebase`, `dprocedures`     |
| Cherry-Pick  | Apply changes of a single commit onto current HEAD          | `dolt cherry-pick`| `DOLT_CHERRY_PICK`  | `cherry_pick`, `dprocedures`|
| Revert       | Undo changes introduced by commit(s)                        | `dolt revert`     | `DOLT_REVERT`       | `revert`, `dprocedures`     |

Each operation involves managing a *working set* (the current state with applied but uncommitted changes), staging area, and the commit graph.

---

## 3. Dolt Rebase Operation

### 3.1 Purpose and Behavior

A **rebase** rewrites commit history of the current branch by replaying commits (possibly reordered or edited) on top of another base (upstream) commit [go/cmd/dolt/commands/rebase.go:43-51](). It allows:
- Dropping, squashing, fixing up, rewording, or editing individual commits [go/libraries/doltcore/rebase/rebase.go:31-38]().
- Interactive and non-interactive modes.
- Pausing and resuming the process when encountering conflicts or during commit edit steps [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:116-121]().

### 3.2 SQL Stored Procedure Interface

The key method is the stored procedure `DOLT_REBASE` implemented in `go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go`.
- The procedure accepts command-line like arguments, e.g. `('main')`, `('--continue')`, `('-i', 'main')`, etc [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:204-220]().
- The procedure returns a two-column status with an integer code and a message string [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:40-51]().
- The associated system table `dolt_rebase` holds the interactive rebase plan with columns `rebase_order`, `action`, `commit_hash`, and `commit_message` [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:65-89]().

### 3.3 Rebase Plan and Execution

Internally, the rebase operation creates a **RebasePlan** (`rebase.RebasePlan`), which encodes the sequence of commits and actions to be replayed [go/libraries/doltcore/rebase/rebase.go:54-56](). The plan steps are represented as `RebasePlanStep` objects [go/libraries/doltcore/rebase/rebase.go:60-65]().
- **rebase_order**: Decimal to maintain ordering (precision 6,2) [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:69]().
- **action**: One of `pick`, `squash`, `fixup`, `drop`, `edit`, `reword` [go/libraries/doltcore/rebase/rebase.go:31-38]().
- **commit_hash** and **commit_message**: Target commit info.

The rebase plan is either generated automatically (default plan) via `CreateDefaultRebasePlan` [go/libraries/doltcore/rebase/rebase.go:79-110]() or edited interactively by the user.

### 3.4 Conflict Handling

- If conflicts occur during replay, the rebase halts and marks the working set with conflict information [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:143-147]().
- Conflict resolution is done using Dolt’s conflict resolution tables.
- After resolving conflicts, the user runs `dolt_rebase('--continue')` to resume [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:146]().

### 3.5 Errors and Session Controls

- Errors like uncommitted changes prevent operations from starting [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:93]().
- `ErrRebaseUncommittedChanges`, `ErrRebaseUnstagedChanges`, and `ErrRebaseUnresolvedConflicts` express precondition failures [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:91-103]().
- Session variables `@@autocommit` and `@@dolt_allow_commit_conflicts` must be configured to preserve conflicts for manual resolution [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:105-111]().

### Mermaid Diagram: Rebase Natural Language to Code Entities

```mermaid
graph LR
  subgraph NL_Space["Natural Language Concepts"]
    A["User calls dolt rebase or DOLT_REBASE()"]
    B["Interactive rebase plan editing"]
    C["Rebase pauses at conflicts or edits"]
    D["User resolves conflicts & continues"]
  end

  subgraph SQL_Procedures
    E["doltRebase() procedure"]
    F["dolt_rebase system table"]
  end

  subgraph Rebase_Pkg["rebase package"]
    G["RebasePlan and RebasePlanStep structs"]
    H["CreateDefaultRebasePlan()"]
    I["rebaseCommits()"]
    J["ValidateRebasePlan()"]
  end

  subgraph CLI["dolt rebase CLI command"]
    K["Exec() in RebaseCmd"]
    L["Editor integration for plan file"]
    M["Calls DOLT_REBASE via QueryEngine"]
  end

  A -->|calls| E
  B -->|updates| F
  F --> G
  G -->|stored in| F
  E -->|uses| H
  E -->|validates with| J
  E -->|executes with| I
  K --> M
  L --> F
  D --> E
```
**Sources:**
`go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:15-176`
`go/libraries/doltcore/rebase/rebase.go:15-180`
`go/cmd/dolt/commands/rebase.go:15-170`

---

## 4. Dolt Cherry-Pick Operation

### 4.1 Purpose and Behavior

The **cherry-pick** operation applies the changes introduced by a single existing commit onto the current HEAD [go/cmd/dolt/commands/cherry-pick.go:38](). It is useful for selectively transferring commits between branches.

### 4.2 SQL Stored Procedure Interface

- The `DOLT_CHERRY_PICK` stored procedure is implemented in `go/libraries/doltcore/sqle/dprocedures/dolt_cherry_pick.go`.
- It accepts parameters similar to the CLI command, supporting `--continue` and `--abort` [go/libraries/doltcore/sqle/dprocedures/dolt_cherry_pick.go:89-95]().
- Returns columns for the new commit hash and counts of `data_conflicts`, `schema_conflicts`, and `constraint_violations` [go/libraries/doltcore/sqle/dprocedures/dolt_cherry_pick.go:33-54]().

### 4.3 Conflict Handling and Commit Verification

- Cherry-pick requires a clean working set to start [go/libraries/doltcore/cherry_pick/cherry_pick.go:31]().
- If conflicts arise, the operation pauses, returning the counts of artifacts [go/libraries/doltcore/sqle/dprocedures/dolt_cherry_pick.go:133-138]().
- **Commit Verification**: If tests fail, the commit is paused. The user can fix tests, stage changes, and then run `--continue` [go/libraries/doltcore/cherry_pick/cherry_pick.go:151-160]().

### 4.4 Implementation Details

- Core logic resides in `cherry_pick/cherry_pick.go`. The `CherryPick()` function orchestrates applying the commit and merging changes [go/libraries/doltcore/cherry_pick/cherry_pick.go:76-170]().
- `CherryPickOptions` control behavior like `Amend`, `SkipVerification`, and `EmptyCommitHandling` [go/libraries/doltcore/cherry_pick/cherry_pick.go:34-58]().

### Mermaid Diagram: Cherry-Pick Flow From User to Commit

```mermaid
graph TD
  subgraph UserSpace["User Action"]
    A1["User runs dolt cherry-pick commit"]
    A2["User resolves conflicts if paused"]
    A3["User runs --continue or --abort"]
  end

  subgraph SQL_Proc["SQL Procedure"]
    P1["doltCherryPick()"]
  end

  subgraph Core["cherry_pick package"]
    C1["CherryPick() main function"]
    C2["merge.Merge() logic"]
    C3["Conflict detection"]
    C4["Commit verification (tests)"]
  end

  subgraph CLI["CLI cherry-pick command"]
    CLI1["Exec() in CherryPickCmd"]
    CLI2["Checks working set state"]
    CLI3["Calls DOLT_CHERRY_PICK"]
  end

  A1 --> CLI1
  CLI1 --> CLI3
  CLI3 --> P1
  P1 --> C1
  C1 --> C2
  C2 --> C3
  C3 -->|Conflicts| A2
  C3 -->|No conflicts| C4
  C4 -->|Fail| A2
  C4 -->|Pass| CommitCreated
  A2 -->|Resolved| P1
  A3 --> P1
```
**Sources:**
`go/libraries/doltcore/sqle/dprocedures/dolt_cherry_pick.go:15-142`
`go/libraries/doltcore/cherry_pick/cherry_pick.go:15-166`
`go/cmd/dolt/commands/cherry-pick.go:15-140`

---

## 5. Dolt Revert Operation

### 5.1 Purpose and Behavior

The **revert** operation undoes changes introduced by a commit by applying the inverse patch via a three-way merge [go/cmd/dolt/commands/revert.go:34-43]().
- Requires a clean working set.
- Supports multiple revisions, creating a separate commit for each revert [go/cmd/dolt/commands/revert.go:38-39]().

### 5.2 SQL Stored Procedure Interface

- The `DOLT_REVERT` procedure (implemented in `go/libraries/doltcore/sqle/dprocedures/dolt_revert.go`) exposes this operation.
- It returns counts of `data_conflicts`, `schema_conflicts`, and `constraint_violations` [go/cmd/dolt/commands/revert.go:182-198]().
- CLI implementation in `go/cmd/dolt/commands/revert.go` handles author identity and session variable setup (e.g., `@@dolt_allow_commit_conflicts = 1`) [go/cmd/dolt/commands/revert.go:144-153]().

---

## 6. Rebase Plan Execution Model

### 6.1 Core Concepts

The **rebase plan** dictates the sequence and action for each commit involved. Actions include:
- `pick`: Apply commit as is [go/libraries/doltcore/rebase/rebase.go:32]().
- `reword`: Apply commit, letting user edit the message [go/libraries/doltcore/rebase/rebase.go:37]().
- `edit`: Pause rebase and allow user to edit content [go/libraries/doltcore/rebase/rebase.go:36]().
- `squash` / `fixup`: Combine with previous commit [go/libraries/doltcore/rebase/rebase.go:33-34]().
- `drop`: Skip the commit [go/libraries/doltcore/rebase/rebase.go:35]().

### 6.2 Plan Storage and Interaction

- The plan is persisted in the `dolt_rebase` system table [go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go:65-89]().
- In interactive mode, the CLI opens the user's `$EDITOR` with a text representation of the plan, then updates the system table based on user changes [go/cmd/dolt/commands/rebase.go:164-180]().

### 6.3 Implementation Flow (Simplified)

```mermaid
sequenceDiagram
  participant User
  participant CLI
  participant SQLProc as DOLT_REBASE
  participant RebasePkg

  User->>CLI: dolt rebase -i <upstream>
  CLI->>SQLProc: CALL DOLT_REBASE(...)
  SQLProc->>RebasePkg: CreateDefaultRebasePlan()
  RebasePkg-->>SQLProc: Plan in dolt_rebase table
  SQLProc->>CLI: Plan Ready
  CLI->>User: Open EDITOR with plan
  User->>CLI: Save & Exit Editor
  CLI->>SQLProc: CALL DOLT_REBASE('--continue')
  SQLProc->>RebasePkg: rebaseCommits()
  RebasePkg-->>SQLProc: Success or Pause (Conflict/Edit)
  SQLProc->>CLI: Status Result
  CLI->>User: Print Status
```

---

## 7. Conflict Handling Across Operations

- Dolt uses conflict tables (e.g., `dolt_conflicts_<table>`) to represent conflicts at the SQL level.
- During rebase, cherry-pick, or revert, conflicts cause the operation to pause and store conflict metadata in the working set.
- Users resolve conflicts using `dolt add <table>` or the SQL `dolt_add()` procedure.
- After resolution, users call `--continue` to resume.
- The `AbortMerge` function in `go/libraries/doltcore/merge/action.go` is used to roll back to the `PreMergeWorkingRoot` if a user calls `--abort` [go/libraries/doltcore/merge/action.go:177-206]().

---

## 8. Summary of Key Code Artifacts

| Name                           | Purpose                                                    | Location                                   |
|--------------------------------|------------------------------------------------------------|--------------------------------------------|
| `dprocedures/dolt_rebase.go`   | SQL procedure for `DOLT_REBASE`, error & conflict handling | `go/libraries/doltcore/sqle/dprocedures/` |
| `rebase/rebase.go`             | Rebase plan struct, generation, validation, execution      | `go/libraries/doltcore/rebase/`            |
| `dprocedures/dolt_cherry_pick.go` | SQL procedure for cherry-pick                              | `go/libraries/doltcore/sqle/dprocedures/` |
| `cherry_pick/cherry_pick.go`   | Core cherry-pick algorithm and logic                        | `go/libraries/doltcore/cherry_pick/`       |
| `commands/rebase.go`            | CLI command for rebase with editor integration              | `go/cmd/dolt/commands/`                     |
| `commands/cherry-pick.go`      | CLI command for cherry-pick                                 | `go/cmd/dolt/commands/`                     |
| `commands/revert.go`           | CLI command for revert                                     | `go/cmd/dolt/commands/`                     |
| `merge/action.go`              | Low-level merge/abort logic used by these operations       | `go/libraries/doltcore/merge/`             |

**Sources:**
`go/libraries/doltcore/sqle/dprocedures/dolt_rebase.go`
`go/libraries/doltcore/rebase/rebase.go`
`go/libraries/doltcore/cherry_pick/cherry_pick.go`
`go/libraries/doltcore/merge/action.go`
`go/cmd/dolt/commands/rebase.go`
`go/cmd/dolt/commands/cherry-pick.go`
`go/cmd/dolt/commands/revert.go`

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/libraries/doltcore/remotestorage/chunk_store.go](go/libraries/doltcore/remotestorage/chunk_store.go)
- [go/store/chunks/chunk_store.go](go/store/chunks/chunk_store.go)
- [go/store/chunks/chunk_store_common_test.go](go/store/chunks/chunk_store_common_test.go)
- [go/store/chunks/memory_store.go](go/store/chunks/memory_store.go)
- [go/store/chunks/test_utils.go](go/store/chunks/test_utils.go)
- [go/store/datas/commit_closure.go](go/store/datas/commit_closure.go)
- [go/store/nbs/benchmarks/block_store_benchmarks.go](go/store/nbs/benchmarks/block_store_benchmarks.go)
- [go/store/nbs/benchmarks/file_block_store.go](go/store/nbs/benchmarks/file_block_store.go)
- [go/store/nbs/benchmarks/null_block_store.go](go/store/nbs/benchmarks/null_block_store.go)
- [go/store/nbs/generational_chunk_store.go](go/store/nbs/generational_chunk_store.go)
- [go/store/nbs/nbs_metrics_wrapper.go](go/store/nbs/nbs_metrics_wrapper.go)
- [go/store/nbs/store.go](go/store/nbs/store.go)
- [go/store/nbs/store_test.go](go/store/nbs/store_test.go)
- [go/store/prolly/address_map.go](go/store/prolly/address_map.go)
- [go/store/prolly/artifact_map.go](go/store/prolly/artifact_map.go)
- [go/store/prolly/commit_closure.go](go/store/prolly/commit_closure.go)
- [go/store/prolly/tree/chunker.go](go/store/prolly/tree/chunker.go)
- [go/store/prolly/tree/chunker_test.go](go/store/prolly/tree/chunker_test.go)
- [go/store/prolly/tree/diff.go](go/store/prolly/tree/diff.go)
- [go/store/prolly/tree/map.go](go/store/prolly/tree/map.go)
- [go/store/prolly/tree/merge.go](go/store/prolly/tree/merge.go)
- [go/store/prolly/tree/mutator.go](go/store/prolly/tree/mutator.go)
- [go/store/prolly/tree/node_cursor.go](go/store/prolly/tree/node_cursor.go)
- [go/store/prolly/tree/node_cursor_test.go](go/store/prolly/tree/node_cursor_test.go)
- [go/store/prolly/tuple_map.go](go/store/prolly/tuple_map.go)
- [go/store/prolly/tuple_range.go](go/store/prolly/tuple_range.go)
- [go/store/types/value_store.go](go/store/types/value_store.go)

</details>



## Purpose and Scope

The Storage System implements Dolt's content-addressed storage layer, which persists and retrieves data as immutable chunks. This document covers the chunk storage architecture, the NomsBlockStore (NBS) implementation, table file formats, manifest management, and remote storage capabilities.

For information about the logical data model (RootValue, Table, Index structures), see [Data Model](#5.1). For details on storage format differences (Noms vs Prolly), see [Prolly Trees and Storage Formats](#5.3). For garbage collection operations, see [Garbage Collection](#5.4).

---

## Content-Addressed Storage Overview

Dolt's storage system is built on content-addressed storage principles, where every piece of data is identified by a cryptographic hash of its contents. This provides several key properties:

| Property | Description |
|----------|-------------|
| **Immutability** | Once written, chunks cannot be modified; updates create new chunks |
| **Deduplication** | Identical content produces identical hashes, storing data only once |
| **Integrity** | Hash verification ensures data has not been corrupted |
| **Efficient Sharing** | Multiple structures can reference the same chunks |

### Chunk Representation

A chunk is the fundamental unit of storage in Dolt. The `chunks.Chunk` type encapsulates both the hash and data:

```go
type Chunk struct {
    hash hash.Hash  // 20-byte SHA-512/256 hash
    data []byte     // Raw chunk data
}
```

**Chunk Lifecycle:**

```mermaid
graph LR
    RawData["Raw Data[]byte"] --> |"chunks.NewChunk()"| Chunk["chunks.Chunk"]
    Chunk --> |"Hash()"| H["hash.Hash"]
    Store["ChunkStore"]
    Chunk --> |"Store.Put()"| Store
    Store --> |"Store.Get()"| Retrieved["chunks.Chunk"]
    
    Chunk --> |"snappy.Encode()"| Compressed["CompressedChunk"]
    Compressed --> |"append CRC32"| Persisted["Table File"]
```

**CompressedChunk Structure:**

When chunks are persisted to table files, they are compressed using Snappy and include a CRC32 checksum.

Sources: [go/store/chunks/chunk_store.go:74-139](), [go/store/nbs/store.go:169-174]()

---

## NomsBlockStore Architecture

The `NomsBlockStore` is Dolt's primary `ChunkStore` implementation for local and cloud storage. It manages an in-memory write buffer (`memTable`), a collection of table files (`tableSet`), and a manifest that tracks the current state.

### Code-to-System Mapping

```mermaid
graph TB
    subgraph "NomsBlockStore (go/store/nbs/store.go)"
        memTable["memTable (go/store/nbs/mem_table.go)<br/>In-memory write buffer"]
        tables["tableSet (go/store/nbs/table_set.go)<br/>{novel, upstream}"]
        manifest["manifest (go/store/nbs/manifest.go)<br/>State coordination"]
        persister["tablePersister<br/>Write table files"]
        conjoiner["conjoinStrategy<br/>Table merging"]
        hasCache["hasCache (lru.TwoQueueCache)<br/>LRU presence cache"]
    end
    
    subgraph "Storage Layer"
        novel["Novel Tables<br/>Recently written"]
        upstream["Upstream Tables<br/>From manifest"]
    end
    
    subgraph "Manifest System"
        manifestFile["manifest file<br/>Current state"]
        lockFile["lock file<br/>CAS coordination"]
    end
    
    memTable --> |"flush when full"| novel
    tables --> novel
    tables --> upstream
    manifest --> manifestFile
    manifest --> lockFile
    persister --> novel
    conjoiner --> |"merge small tables"| upstream
```

**NomsBlockStore Structure:**

The `NomsBlockStore` struct contains the following key fields:

| Field | Type | Purpose |
|-------|------|---------|
| `memtable` | `*memTable` | In-memory buffer for new chunks before flush [go/store/nbs/store.go:112]() |
| `tables` | `*tableSet` | Novel and upstream table files [go/store/nbs/store.go:98]() |
| `manifest` | `manifest` | Coordinates manifest updates with optimistic locking [go/store/nbs/store.go:99]() |
| `persister` | `tablePersister` | Interface for writing table files to storage [go/store/nbs/store.go:100]() |
| `conjoiner` | `conjoinStrategy` | Determines when to merge table files [go/store/nbs/store.go:102]() |
| `hasCache` | `*lru.TwoQueueCache` | LRU cache (100k entries) for chunk presence [go/store/nbs/store.go:116]() |
| `gcInProgress` | `bool` | Whether GC is currently running [go/store/nbs/store.go:134]() |
| `mu` | `sync.RWMutex` | Protects concurrent access to NBS state [go/store/nbs/store.go:131]() |

Sources: [go/store/nbs/store.go:97-154]()

---

## Write Path and MemTable

The `memTable` is an in-memory buffer that accumulates chunks before flushing to persistent storage. It uses a hash map for deduplication and tracks pending references for integrity checking.

```mermaid
graph TD
    Put["NomsBlockStore.Put()"] --> checkRefs["Check references<br/>via getAddrs"]
    checkRefs --> |"refs ok"| addToMem["Add to memTable.chunks"]
    addToMem --> checkSize{"memTable size<br/>> threshold?"}
    checkSize --> |yes| Flush["Flush to table file"]
    checkSize --> |no| Done["Done"]
    Flush --> newNovel["Create novel table"]
    newNovel --> clearMem["Clear memTable"]
```

When the `memTable` reaches its size threshold (default 128MB), it is flushed to a new table file. [go/store/nbs/store.go:71]()

Sources: [go/store/nbs/store.go:67-77](), [go/store/nbs/store_test.go:138-166]()

---

## Read Path and Lookup Hierarchy

Reads follow a hierarchical lookup pattern to minimize expensive storage I/O:

```mermaid
graph TD
    Get["NomsBlockStore.Get(hash)"] --> Cache["Check hasCache<br/>(LRU)"]
    Cache --> |miss| MemTable["Check memTable"]
    MemTable --> |not found| Novel["Check novel tables"]
    Novel --> |not found| Upstream["Check upstream tables"]
    Upstream --> |not found| NotFound["Return EmptyChunk"]
```

### Generational Storage

Dolt uses a `GenerationalNBS` to separate data into "old" and "new" generations, which is critical for efficient Garbage Collection and shallow clones.

| Generation | Code Entity | Role |
|------------|-------------|------|
| **Old Gen** | `oldGen *NomsBlockStore` | Stable, persisted data [go/store/nbs/generational_chunk_store.go:42]() |
| **New Gen** | `newGen *NomsBlockStore` | Active writes, recently added data [go/store/nbs/generational_chunk_store.go:43]() |
| **Ghost Gen** | `ghostGen *GhostBlockStore` | Metadata for missing chunks in shallow clones [go/store/nbs/generational_chunk_store.go:44]() |

Sources: [go/store/nbs/generational_chunk_store.go:41-73](), [go/store/nbs/store.go:217-234]()

---

## Remote Storage (DoltChunkStore)

The `DoltChunkStore` implements remote chunk access for push/pull operations with DoltHub or DoltLab. It uses a gRPC metadata API (`csClient`) and HTTP for bulk data transfer.

```mermaid
graph TB
    subgraph "DoltChunkStore (go/libraries/doltcore/remotestorage/chunk_store.go)"
        csClient["remotesapi.ChunkStoreServiceClient<br/>gRPC API"]
        httpFetcher["HTTPFetcher<br/>Bulk data transfer"]
        wb["WriteBuffer<br/>Local upload buffer"]
        cache["ChunkCache<br/>Local read cache"]
    end
    
    subgraph "Remote Infrastructure"
        gRPC["gRPC Metadata Service"]
        Blob["Object Storage (S3/GCS)"]
    end
    
    csClient --> |"GetRepoMetadata"| gRPC
    httpFetcher --> |"GET/PUT Chunks"| Blob
```

Sources: [go/libraries/doltcore/remotestorage/chunk_store.go:120-206]()

---

## Storage Sub-components

For detailed technical information, refer to the following child pages:

### [Data Model](#5.1)
Explains the `RootValue`, `Table`, and `Index` representations that sit on top of the storage layer. Durable indexes in Dolt are typically represented as Prolly Maps [go/store/prolly/tuple_map.go:32]().

### [Chunk Storage (NBS)](#5.2)
Details the `NomsBlockStore` architecture, table file formats, and the `ChunkJournal` [go/store/nbs/store.go:198]() used for fast local commits.

### [Prolly Trees and Storage Formats](#5.3)
Describes the `ProllyTree` data structure [go/store/prolly/tree/merge.go](), `NomsBinFormat` [go/store/types/value_store.go:78](), and how they enable structural sharing and efficient diffing [go/store/prolly/tuple_map.go:116]().

### [Garbage Collection](#5.4)
Details the `ChunkStoreGarbageCollector` interface [go/store/chunks/chunk_store.go:161]() and the process of identifying and removing unreferenced chunks from the store.

Sources: [go/store/nbs/store.go:160-162](), [go/store/types/value_store.go:75-87]()

---

# Page: Data Model

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/gen/fb/serial/fileidentifiers.go](go/gen/fb/serial/fileidentifiers.go)
- [go/gen/fb/serial/prolly.go](go/gen/fb/serial/prolly.go)
- [go/gen/fb/serial/schema.go](go/gen/fb/serial/schema.go)
- [go/libraries/doltcore/diff/diff_stat.go](go/libraries/doltcore/diff/diff_stat.go)
- [go/libraries/doltcore/doltdb/doltdb_test.go](go/libraries/doltcore/doltdb/doltdb_test.go)
- [go/libraries/doltcore/doltdb/durable/artifact_index.go](go/libraries/doltcore/doltdb/durable/artifact_index.go)
- [go/libraries/doltcore/doltdb/durable/index.go](go/libraries/doltcore/doltdb/durable/index.go)
- [go/libraries/doltcore/doltdb/durable/table.go](go/libraries/doltcore/doltdb/durable/table.go)
- [go/libraries/doltcore/doltdb/foreign_key_serialization.go](go/libraries/doltcore/doltdb/foreign_key_serialization.go)
- [go/libraries/doltcore/doltdb/root_val.go](go/libraries/doltcore/doltdb/root_val.go)
- [go/libraries/doltcore/doltdb/root_val_storage.go](go/libraries/doltcore/doltdb/root_val_storage.go)
- [go/libraries/doltcore/doltdb/table.go](go/libraries/doltcore/doltdb/table.go)
- [go/libraries/doltcore/doltdb/table_test.go](go/libraries/doltcore/doltdb/table_test.go)
- [go/libraries/doltcore/merge/keyless_integration_test.go](go/libraries/doltcore/merge/keyless_integration_test.go)
- [go/libraries/doltcore/merge/merge.go](go/libraries/doltcore/merge/merge.go)
- [go/libraries/doltcore/merge/merge_test.go](go/libraries/doltcore/merge/merge_test.go)
- [go/libraries/doltcore/schema/check_coll.go](go/libraries/doltcore/schema/check_coll.go)
- [go/libraries/doltcore/schema/check_coll_test.go](go/libraries/doltcore/schema/check_coll_test.go)
- [go/libraries/doltcore/schema/col_coll.go](go/libraries/doltcore/schema/col_coll.go)
- [go/libraries/doltcore/schema/col_coll_test.go](go/libraries/doltcore/schema/col_coll_test.go)
- [go/libraries/doltcore/schema/column.go](go/libraries/doltcore/schema/column.go)
- [go/libraries/doltcore/schema/encoding/integration_test.go](go/libraries/doltcore/schema/encoding/integration_test.go)
- [go/libraries/doltcore/schema/encoding/schema_marshaling.go](go/libraries/doltcore/schema/encoding/schema_marshaling.go)
- [go/libraries/doltcore/schema/encoding/schema_marshaling_test.go](go/libraries/doltcore/schema/encoding/schema_marshaling_test.go)
- [go/libraries/doltcore/schema/encoding/serialization.go](go/libraries/doltcore/schema/encoding/serialization.go)
- [go/libraries/doltcore/schema/index.go](go/libraries/doltcore/schema/index.go)
- [go/libraries/doltcore/schema/index_coll.go](go/libraries/doltcore/schema/index_coll.go)
- [go/libraries/doltcore/schema/index_test.go](go/libraries/doltcore/schema/index_test.go)
- [go/libraries/doltcore/schema/integration_test.go](go/libraries/doltcore/schema/integration_test.go)
- [go/libraries/doltcore/schema/schema.go](go/libraries/doltcore/schema/schema.go)
- [go/libraries/doltcore/schema/schema_impl.go](go/libraries/doltcore/schema/schema_impl.go)
- [go/libraries/doltcore/schema/schema_test.go](go/libraries/doltcore/schema/schema_test.go)
- [go/libraries/doltcore/schema/tag.go](go/libraries/doltcore/schema/tag.go)
- [go/libraries/doltcore/schema/typeinfo/common_test.go](go/libraries/doltcore/schema/typeinfo/common_test.go)
- [go/libraries/doltcore/schema/typeinfo/geometry.go](go/libraries/doltcore/schema/typeinfo/geometry.go)
- [go/libraries/doltcore/schema/typeinfo/geometry_collection.go](go/libraries/doltcore/schema/typeinfo/geometry_collection.go)
- [go/libraries/doltcore/schema/typeinfo/json.go](go/libraries/doltcore/schema/typeinfo/json.go)
- [go/libraries/doltcore/schema/typeinfo/linestring.go](go/libraries/doltcore/schema/typeinfo/linestring.go)
- [go/libraries/doltcore/schema/typeinfo/multilinestring.go](go/libraries/doltcore/schema/typeinfo/multilinestring.go)
- [go/libraries/doltcore/schema/typeinfo/multipoint.go](go/libraries/doltcore/schema/typeinfo/multipoint.go)
- [go/libraries/doltcore/schema/typeinfo/multipolygon.go](go/libraries/doltcore/schema/typeinfo/multipolygon.go)
- [go/libraries/doltcore/schema/typeinfo/point.go](go/libraries/doltcore/schema/typeinfo/point.go)
- [go/libraries/doltcore/schema/typeinfo/polygon.go](go/libraries/doltcore/schema/typeinfo/polygon.go)
- [go/libraries/doltcore/schema/typeinfo/typeinfo.go](go/libraries/doltcore/schema/typeinfo/typeinfo.go)
- [go/libraries/doltcore/schema/typeinfo/typeinfo_test.go](go/libraries/doltcore/schema/typeinfo/typeinfo_test.go)
- [go/libraries/doltcore/sqle/dtables/prolly_row_conv.go](go/libraries/doltcore/sqle/dtables/prolly_row_conv.go)
- [go/libraries/doltcore/sqle/sqlutil/convert.go](go/libraries/doltcore/sqle/sqlutil/convert.go)
- [go/libraries/doltcore/sqle/sqlutil/schema.go](go/libraries/doltcore/sqle/sqlutil/schema.go)
- [go/libraries/doltcore/table/editor/creation/external_build_index.go](go/libraries/doltcore/table/editor/creation/external_build_index.go)
- [go/serial/fileidentifiers.go](go/serial/fileidentifiers.go)
- [go/serial/generate.sh](go/serial/generate.sh)
- [go/serial/prolly.fbs](go/serial/prolly.fbs)
- [go/serial/schema.fbs](go/serial/schema.fbs)
- [go/store/cmd/noms/noms_show.go](go/store/cmd/noms/noms_show.go)
- [go/store/cmd/noms/splunk.pl](go/store/cmd/noms/splunk.pl)
- [go/store/config/resolver.go](go/store/config/resolver.go)
- [go/store/constants/version.go](go/store/constants/version.go)
- [go/store/prolly/sort/external.go](go/store/prolly/sort/external.go)
- [go/store/types/format.go](go/store/types/format.go)
- [go/store/types/geometry.go](go/store/types/geometry.go)
- [go/store/types/linestring.go](go/store/types/linestring.go)
- [go/store/types/noms_kind.go](go/store/types/noms_kind.go)
- [go/store/types/point.go](go/store/types/point.go)
- [go/store/types/polygon.go](go/store/types/polygon.go)
- [go/store/types/serial_message.go](go/store/types/serial_message.go)
- [go/store/types/value_decoder.go](go/store/types/value_decoder.go)
- [go/store/types/walk_refs.go](go/store/types/walk_refs.go)

</details>



## Purpose and Scope

This document explains Dolt's core data model: how database snapshots are represented, how tables and indexes are structured, and how schema and data are versioned together as immutable values. For information about the physical storage of these structures in chunks, see [Chunk Storage (NBS)](5.2). For details on the Prolly tree data structure used to store row data and indexes, see [Prolly Trees and Storage Formats](5.3).

## RootValue: The Database Snapshot

A `RootValue` represents a complete, immutable snapshot of a database at a specific point in time. Every commit in Dolt points to a `RootValue`, making it the fundamental unit of versioning.

### RootValue Structure

```mermaid
graph TB
    RootValueI["RootValue (Interface)"]
    RootValueImpl["rootValue (Implementation)"]
    RootValueStorage["rootValueStorage"]
    
    RootValueI --> RootValueImpl
    RootValueImpl --> RootValueStorage
    RootValueImpl --> FKC["ForeignKeyCollection"]
    RootValueImpl --> TablesMap["Tables Map<br/>(prolly.AddressMap)"]
    
    RootValueStorage --> FeatureVer["Feature Version"]
    RootValueStorage --> Collation["Database Collation"]
    RootValueStorage --> TableAddrs["Table Addresses"]
    
    TablesMap --> T1["Table 'users'"]
    TablesMap --> T2["Table 'orders'"]
    TablesMap --> T3["Table 'products'"]
    
    T1 --> Hash1["hash.Hash"]
    T2 --> Hash2["hash.Hash"]
    T3 --> Hash3["hash.Hash"]
```

The `RootValue` interface is defined in [go/libraries/doltcore/doltdb/root_val.go:59-132]() and contains methods for manipulating the database state, including:

- **Tables**: Access via `GetTable`, `PutTable`, and `IterTables` [go/libraries/doltcore/doltdb/root_val.go:87-113]().
- **Foreign Keys**: Managed via `GetForeignKeyCollection` and `PutForeignKeyCollection` [go/libraries/doltcore/doltdb/root_val.go:85-111]().
- **Feature Version**: Compatibility versioning via `GetFeatureVersion` [go/libraries/doltcore/doltdb/root_val.go:81-82]().
- **Collation**: Database-wide collation via `GetCollation` [go/libraries/doltcore/doltdb/root_val.go:72]().
- **Database Schemas**: Support for named schemas (Postgres compatibility) via `GetDatabaseSchemas` [go/libraries/doltcore/doltdb/root_val.go:79-80]().

Sources: [go/libraries/doltcore/doltdb/root_val.go:58-132]()

### Feature Versioning

The `DoltFeatureVersion` [go/libraries/doltcore/doltdb/root_val.go:56]() tracks data format compatibility. It is incremented when breaking changes are made to the internal storage representation.

```go
var DoltFeatureVersion FeatureVersion = 7
```

Sources: [go/libraries/doltcore/doltdb/root_val.go:51-56]()

## Table Structure

### Table Composition

A Dolt table combines schema, row data, indexes, and merge artifacts into a single versioned unit.

```mermaid
graph TB
    Table["Table (doltdb.Table)"]
    DurableTable["durable.Table (Interface)"]
    DoltTableImpl["doltTable (Implementation)"]
    
    Table --> DurableTable
    DurableTable --> DoltTableImpl
    
    DoltTableImpl --> Schema["Schema (schema.Schema)"]
    DoltTableImpl --> Rows["Row Data (durable.Index)"]
    DoltTableImpl --> IndexSet["Index Set (durable.IndexSet)"]
    DoltTableImpl --> Artifacts["Artifacts (durable.ArtifactIndex)"]
    DoltTableImpl --> AutoInc["Auto-Increment Value"]
    
    Rows --> PrimaryIdx["Primary Index (prolly.Map)"]
    
    IndexSet --> SecIdx1["Secondary Index (prolly.Map)"]
```

The `Table` struct [go/libraries/doltcore/doltdb/table.go:67-70]() is the primary high-level entry point. It wraps a `durable.Table` [go/libraries/doltcore/doltdb/durable/table.go:41-76](), which handles the underlying persistence using Flatbuffers.

Key components of a table include:
- **Schema**: Defined by the `schema.Schema` interface [go/libraries/doltcore/schema/schema.go:43-108]().
- **Rows**: The primary clustered index [go/libraries/doltcore/doltdb/durable/table.go:53-55]().
- **Indexes**: Secondary indexes stored in an `IndexSet` [go/libraries/doltcore/doltdb/durable/table.go:59-62]().
- **Artifacts**: Conflicts and constraint violations [go/libraries/doltcore/doltdb/durable/table.go:65-67]().

Sources: [go/libraries/doltcore/doltdb/table.go:67-70](), [go/libraries/doltcore/doltdb/durable/table.go:41-76](), [go/libraries/doltcore/schema/schema.go:43-108]()

### Schema Representation

The schema describes both the SQL-level definition and the physical storage layout. It is implemented by `schemaImpl` [go/libraries/doltcore/schema/schema_impl.go:41-50]().

```go
type schemaImpl struct {
	pkCols, nonPKCols, allCols *ColCollection
	indexCollection            IndexCollection
	checkCollection            CheckCollection
	pkOrdinals                 []int
	collation                  Collation
	contentHashedFields        []uint64
	comment                    string
	targetRowSize              uint16
}
```

- **ColCollection**: An ordered collection of `Column` objects [go/libraries/doltcore/schema/col_coll.go:50-70]().
- **Tags**: Every column is assigned a unique `uint64` tag. This allows columns to be renamed or reordered without breaking the link to the underlying data [go/libraries/doltcore/schema/schema.go:117-119]().
- **PK Ordinals**: An array of integers mapping the primary key columns to their positions in the `allCols` collection [go/libraries/doltcore/schema/schema_impl.go:45]().

Sources: [go/libraries/doltcore/schema/schema_impl.go:41-50](), [go/libraries/doltcore/schema/schema.go:43-108](), [go/libraries/doltcore/schema/col_coll.go:50-70]()

### Durable Index Representations

Dolt represents all data (primary rows and secondary indexes) as durable indexes. The `durable.Index` interface [go/libraries/doltcore/doltdb/durable/index.go:36-58]() abstracts the underlying map implementation.

#### Prolly Indexes
The standard implementation is `prollyIndex` [go/libraries/doltcore/doltdb/durable/index.go:174-176](), which wraps a `prolly.Map`.
- **Primary Index**: Maps primary key tuples to non-primary key value tuples.
- **Secondary Index**: Maps indexed column tuples (+ PK columns for uniqueness/lookup) to empty values or PKs.

#### Keyless Tables
For tables without a primary key, Dolt uses a "keyless" schema [go/libraries/doltcore/schema/schema.go:141-145](). In storage, these are represented by a hidden `keyless_hash_id` as the key and a `keyless_cardinality` (count of identical rows) in the value [go/libraries/doltcore/schema/encoding/serialization.go:37-39]().

Sources: [go/libraries/doltcore/doltdb/durable/index.go:36-58](), [go/libraries/doltcore/schema/schema.go:141-145](), [go/libraries/doltcore/schema/encoding/serialization.go:37-39]()

## Serialization and Persistence

Dolt uses Flatbuffers to serialize schemas and table structures for persistence in the `NomsBlockStore`.

### Schema Serialization
The `SerializeSchema` function [go/libraries/doltcore/schema/encoding/serialization.go:42-53]() converts a `schema.Schema` into a `serial.TableSchema` Flatbuffer message. This includes:
- Column definitions (name, tag, type, constraints) [go/libraries/doltcore/schema/encoding/serialization.go:57]().
- Index definitions [go/libraries/doltcore/schema/encoding/serialization.go:59]().
- Check constraints [go/libraries/doltcore/schema/encoding/serialization.go:60]().
- Table collation and comments [go/libraries/doltcore/schema/encoding/serialization.go:76-78]().

### Table Serialization
The `doltTable` implementation [go/libraries/doltcore/doltdb/durable/table.go:128-132]() manages the serialization of the `serial.Table` Flatbuffer [go/libraries/doltcore/doltdb/durable/table.go:163-197](). This message stores addresses (hashes) to:
- The serialized schema [go/libraries/doltcore/doltdb/durable/table.go:188]().
- The primary index root node [go/libraries/doltcore/doltdb/durable/table.go:189]().
- The secondary index set root node [go/libraries/doltcore/doltdb/durable/table.go:190]().
- The artifact index root node [go/libraries/doltcore/doltdb/durable/table.go:194]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        Table["SQL Table"]
        Rows["Data Rows"]
        Cols["Columns"]
    end

    subgraph "Code Entity Space"
        DoltTbl["doltdb.Table"]
        DurTbl["durable.Table"]
        Sch["schema.Schema"]
        PMap["prolly.Map"]
        FBTable["serial.Table (Flatbuffer)"]
        SerializeSchema["encoding.SerializeSchema()"]
        TableSchemaFileID["serial.TableSchemaFileID"]
    end

    Table --> DoltTbl
    DoltTbl --> DurTbl
    DurTbl -- "references" --> Sch
    DurTbl -- "references" --> PMap
    DurTbl -- "serializes to" --> FBTable
    Cols --> Sch
    Rows --> PMap
    Sch -- "serialized by" --> SerializeSchema
    SerializeSchema -- "produces" --> FBTable
    FBTable -- "identified by" --> TableSchemaFileID
```

Sources: [go/libraries/doltcore/schema/encoding/serialization.go:42-91](), [go/libraries/doltcore/doltdb/durable/table.go:128-197]()

## Data Types and TypeInfo

Dolt uses `TypeInfo` [go/libraries/doltcore/schema/typeinfo/typeinfo.go:41-62]() to bridge between SQL types and Noms/Prolly storage encodings.

- **Encoding**: Each type defines a `val.Encoding` [go/libraries/doltcore/schema/typeinfo/typeinfo.go:53]() for serialization into tuples.
- **SQL Conversion**: `FromSqlType` [go/libraries/doltcore/schema/typeinfo/typeinfo.go:65-71]() maps `go-mysql-server` types to Dolt's internal `TypeInfo`.
- **Special Types**: Dolt provides specialized implementations for complex types like Geometry [go/libraries/doltcore/schema/typeinfo/typeinfo.go:119-139](), JSON [go/libraries/doltcore/schema/typeinfo/typeinfo.go:188-192](), and Bit types [go/libraries/doltcore/schema/typeinfo/typeinfo.go:183-187]().

Sources: [go/libraries/doltcore/schema/typeinfo/typeinfo.go:41-192]()

## Versioning Schema and Data Together

Dolt versions the schema and data as a single atomic unit. This is achieved because the `RootValue` contains the hashes of `Table` objects, and each `Table` object contains the hash of its `Schema`.

1. **Schema Change**: Updating a table's schema (e.g., adding a column) creates a new `schema.Schema` object, which is serialized to a new hash. This results in a new `Table` hash, which in turn results in a new `RootValue` hash.
2. **Data Change**: Updating a row modifies the Prolly tree, resulting in a new root hash for the `prolly.Map`. This creates a new `Table` hash and a new `RootValue` hash.

Because every `Commit` points to a specific `RootValue` [go/libraries/doltcore/doltdb/root_val.go:58-59](), the entire state of the database—including the structure of every table—is perfectly preserved at every point in history.

```mermaid
graph TD
    Commit["Commit (datas.Commit)"]
    RootValue["RootValue (doltdb.RootValue)"]
    Table["Table (doltdb.Table)"]
    Schema["Schema (schema.Schema)"]
    ProllyMap["Prolly Map (prolly.Map)"]

    Commit -- "points to" --> RootValue
    RootValue -- "contains hash of" --> Table
    Table -- "contains hash of" --> Schema
    Table -- "contains hash of" --> ProllyMap

    subgraph "Change Operations"
        SchemaChange["Schema Change (e.g., ALTER TABLE)"]
        DataChange["Data Change (e.g., INSERT, UPDATE, DELETE)"]
    end

    SchemaChange -- "creates new" --> Schema
    DataChange -- "creates new" --> ProllyMap

    Schema -- "new hash leads to new" --> Table
    ProllyMap -- "new hash leads to new" --> Table
    Table -- "new hash leads to new" --> RootValue
    RootValue -- "new hash leads to new" --> Commit
```

Sources: [go/libraries/doltcore/doltdb/root_val.go:58-59](), [go/libraries/doltcore/doltdb/durable/table.go:41-50]()

---

# Page: Chunk Storage (NBS)

# Chunk Storage (NBS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/libraries/doltcore/remotestorage/chunk_store.go](go/libraries/doltcore/remotestorage/chunk_store.go)
- [go/store/chunks/chunk_store.go](go/store/chunks/chunk_store.go)
- [go/store/chunks/chunk_store_common_test.go](go/store/chunks/chunk_store_common_test.go)
- [go/store/chunks/memory_store.go](go/store/chunks/memory_store.go)
- [go/store/chunks/test_utils.go](go/store/chunks/test_utils.go)
- [go/store/nbs/archive.go](go/store/nbs/archive.go)
- [go/store/nbs/archive_build.go](go/store/nbs/archive_build.go)
- [go/store/nbs/archive_chunk_source.go](go/store/nbs/archive_chunk_source.go)
- [go/store/nbs/archive_reader.go](go/store/nbs/archive_reader.go)
- [go/store/nbs/archive_test.go](go/store/nbs/archive_test.go)
- [go/store/nbs/archive_writer.go](go/store/nbs/archive_writer.go)
- [go/store/nbs/aws_table_persister.go](go/store/nbs/aws_table_persister.go)
- [go/store/nbs/aws_table_persister_test.go](go/store/nbs/aws_table_persister_test.go)
- [go/store/nbs/benchmarks/block_store_benchmarks.go](go/store/nbs/benchmarks/block_store_benchmarks.go)
- [go/store/nbs/benchmarks/file_block_store.go](go/store/nbs/benchmarks/file_block_store.go)
- [go/store/nbs/benchmarks/null_block_store.go](go/store/nbs/benchmarks/null_block_store.go)
- [go/store/nbs/block_store_test.go](go/store/nbs/block_store_test.go)
- [go/store/nbs/bs_manifest.go](go/store/nbs/bs_manifest.go)
- [go/store/nbs/bs_persister.go](go/store/nbs/bs_persister.go)
- [go/store/nbs/chunk_source_adapter.go](go/store/nbs/chunk_source_adapter.go)
- [go/store/nbs/cmp_chunk_table_writer_test.go](go/store/nbs/cmp_chunk_table_writer_test.go)
- [go/store/nbs/conjoiner.go](go/store/nbs/conjoiner.go)
- [go/store/nbs/conjoiner_test.go](go/store/nbs/conjoiner_test.go)
- [go/store/nbs/dynamo_fake_test.go](go/store/nbs/dynamo_fake_test.go)
- [go/store/nbs/dynamo_manifest.go](go/store/nbs/dynamo_manifest.go)
- [go/store/nbs/dynamo_manifest_test.go](go/store/nbs/dynamo_manifest_test.go)
- [go/store/nbs/empty_chunk_source.go](go/store/nbs/empty_chunk_source.go)
- [go/store/nbs/file_manifest.go](go/store/nbs/file_manifest.go)
- [go/store/nbs/file_manifest_test.go](go/store/nbs/file_manifest_test.go)
- [go/store/nbs/file_table_persister.go](go/store/nbs/file_table_persister.go)
- [go/store/nbs/file_table_persister_test.go](go/store/nbs/file_table_persister_test.go)
- [go/store/nbs/file_table_reader.go](go/store/nbs/file_table_reader.go)
- [go/store/nbs/file_table_reader_test.go](go/store/nbs/file_table_reader_test.go)
- [go/store/nbs/generational_chunk_store.go](go/store/nbs/generational_chunk_store.go)
- [go/store/nbs/journal.go](go/store/nbs/journal.go)
- [go/store/nbs/journal_chunk_source.go](go/store/nbs/journal_chunk_source.go)
- [go/store/nbs/journal_index_record.go](go/store/nbs/journal_index_record.go)
- [go/store/nbs/journal_index_record_test.go](go/store/nbs/journal_index_record_test.go)
- [go/store/nbs/journal_record.go](go/store/nbs/journal_record.go)
- [go/store/nbs/journal_record_test.go](go/store/nbs/journal_record_test.go)
- [go/store/nbs/journal_test.go](go/store/nbs/journal_test.go)
- [go/store/nbs/journal_writer.go](go/store/nbs/journal_writer.go)
- [go/store/nbs/journal_writer_test.go](go/store/nbs/journal_writer_test.go)
- [go/store/nbs/manifest.go](go/store/nbs/manifest.go)
- [go/store/nbs/mem_table.go](go/store/nbs/mem_table.go)
- [go/store/nbs/mem_table_test.go](go/store/nbs/mem_table_test.go)
- [go/store/nbs/metadata.go](go/store/nbs/metadata.go)
- [go/store/nbs/nbs_metrics_wrapper.go](go/store/nbs/nbs_metrics_wrapper.go)
- [go/store/nbs/no_conjoin_bs_persister.go](go/store/nbs/no_conjoin_bs_persister.go)
- [go/store/nbs/root_tracker_test.go](go/store/nbs/root_tracker_test.go)
- [go/store/nbs/s3_fake_test.go](go/store/nbs/s3_fake_test.go)
- [go/store/nbs/sizes.go](go/store/nbs/sizes.go)
- [go/store/nbs/sizes_test.go](go/store/nbs/sizes_test.go)
- [go/store/nbs/store.go](go/store/nbs/store.go)
- [go/store/nbs/store_test.go](go/store/nbs/store_test.go)
- [go/store/nbs/table.go](go/store/nbs/table.go)
- [go/store/nbs/table_index.go](go/store/nbs/table_index.go)
- [go/store/nbs/table_index_test.go](go/store/nbs/table_index_test.go)
- [go/store/nbs/table_persister.go](go/store/nbs/table_persister.go)
- [go/store/nbs/table_persister_test.go](go/store/nbs/table_persister_test.go)
- [go/store/nbs/table_reader.go](go/store/nbs/table_reader.go)
- [go/store/nbs/table_reader_test.go](go/store/nbs/table_reader_test.go)
- [go/store/nbs/table_set.go](go/store/nbs/table_set.go)
- [go/store/nbs/table_set_test.go](go/store/nbs/table_set_test.go)
- [go/store/nbs/table_test.go](go/store/nbs/table_test.go)
- [go/store/nbs/testdata/0oa7mch34jg1rvghrnhr4shrp2fm4ftd.idx](go/store/nbs/testdata/0oa7mch34jg1rvghrnhr4shrp2fm4ftd.idx)
- [go/store/nbs/util.go](go/store/nbs/util.go)
- [go/store/types/value_store.go](go/store/types/value_store.go)
- [integration-tests/bats/archive.bats](integration-tests/bats/archive.bats)
- [integration-tests/go-sql-server-driver/gc_shutdown_panic_test.go](integration-tests/go-sql-server-driver/gc_shutdown_panic_test.go)

</details>



## Purpose and Scope

The Noms Block Store (NBS) is Dolt's content-addressable chunk storage layer, implementing the `chunks.ChunkStore` interface [go/store/nbs/store.go:81-83](). It manages the persistent storage and retrieval of chunks (binary blobs identified by their hash) using an optimized file-based storage format with efficient indexing, compression, and caching mechanisms.

This document details the architecture of NBS, including the `NomsBlockStore` implementation, table file formats, chunk journal, memTable buffering, and the mechanisms for conjoining and garbage collection.

## Architecture Overview

NBS organizes chunks into **table files**, **archive files**, or a **chunk journal**. New chunks are buffered in a **memTable** in memory [go/store/nbs/store.go:112](), then periodically flushed to create new storage files. A **manifest** tracks the current root hash and the set of active table files [go/store/nbs/store.go:63-65]().

### Natural Language to Code Entity Space: Core Components
The following diagram maps high-level storage concepts to the specific Go structs and interfaces in the `nbs` package.

```mermaid
graph TB
    subgraph "NomsBlockStore (Top-Level)"
        NBS["NomsBlockStore struct"]
        MT["memTable struct"]
        TS["tableSet struct"]
        MM["manifest interface"]
    end

    subgraph "Storage Entities"
        TR["tableReader interface"]
        CJ["ChunkJournal struct"]
        AR["archiveReader struct"]
    end

    subgraph "Persistence Layer"
        TP["tablePersister interface"]
        FTP["fsTablePersister struct"]
        ATP["awsTablePersister struct"]
    end

    NBS -->|"manages"| MT
    NBS -->|"manages"| TS
    NBS -->|"uses"| MM
    TS -->|"contains"| TR
    NBS -->|"uses"| TP
    TP <|-- FTP
    TP <|-- ATP
    TP <|-- CJ
    TR <|-- AR
```
**Sources**: [go/store/nbs/store.go:97-154](), [go/store/nbs/table_set.go:51-56](), [go/store/nbs/table_reader.go:160-165](), [go/store/nbs/journal.go:62-71]()

## Table File Format

NBS table files are the primary persistent storage unit. Each file contains snappy-compressed chunks followed by an index and a footer [go/store/nbs/table_reader.go:189-204]().

### File Structure and Indexing
The index allows for $O(\log N)$ lookups by using a prefix map and binary search.

```mermaid
graph LR
    subgraph "Table File Layout"
        Data["Compressed Chunk Data<br/>(Snappy or ZStd)"]
        Idx["Index Section"]
        Ftr["Footer"]
    end

    subgraph "Index Structure"
        PM["Prefix Map<br/>(uint64 prefix + ordinal)"]
        Lengths["Lengths<br/>(uint32 per chunk)"]
        Suffixes["Suffixes<br/>(12-byte suffix per chunk)"]
    end

    Data --> Idx
    Idx --> Ftr
    Idx --- PM
    Idx --- Lengths
    Idx --- Suffixes
```
**Sources**: [go/store/nbs/table_reader.go:54-80](), [go/store/nbs/table_reader.go:172-184](), [go/store/nbs/archive_reader.go:58-70]()

### Lookup Algorithm
1. **Prefix Search**: The reader extracts an 8-byte prefix from the requested hash and binary searches the `Prefix Map` [go/store/nbs/table_reader.go:207-220]().
2. **Suffix Verification**: For each matching prefix, the 12-byte suffix is compared to avoid collisions [go/store/nbs/table_reader.go:278-332]().
3. **Data Retrieval**: Once the ordinal is found, the `Lengths` array provides the size, and the offset is calculated by summing preceding lengths [go/store/nbs/table_reader.go:413-535]().

**Sources**: [go/store/nbs/table_reader.go:207-220](), [go/store/nbs/table_reader.go:278-332](), [go/store/nbs/table_reader.go:413-535]()

## Chunk Journal

The `ChunkJournal` is a specialized persistence abstraction that implements both `manifest` and `tablePersister` interfaces [go/store/nbs/journal.go:72-78](). It durably writes both memTable flushes and manifest updates to a single append-only file, reducing the overhead of creating many small table files.

### Journal Operation Flow
The journal maintains a `journalWriter` to manage concurrent access and a `reflogRingBuffer` for quick root history lookups [go/store/nbs/journal.go:62-71]().

```mermaid
sequenceDiagram
    participant NBS as NomsBlockStore
    participant CJ as ChunkJournal
    participant JW as journalWriter
    participant RR as reflogRingBuffer

    NBS->>CJ: Persist(memTable)
    CJ->>JW: write(chunks)
    JW->>JW: Update rangeIndex
    NBS->>CJ: UpdateManifest(root)
    CJ->>JW: commitRootHash(root)
    JW->>RR: push(root)
    JW->>JW: sync to disk
```
**Sources**: [go/store/nbs/journal.go:155-187](), [go/store/nbs/journal_writer.go:171-212](), [go/store/nbs/journal_writer.go:142-158]()

## Archive Format (ZStd)

The "Archive" format utilizes ZStd compression and dictionaries for higher storage efficiency [go/store/nbs/archive_reader.go:49-54]().

- **Dictionaries**: Multiple chunks can share a ZStd dictionary stored as a "byte span" within the archive [go/store/nbs/archive_writer.go:169-187]().
- **Archive Index**: Uses memory-mapped or fallback index readers to manage large datasets efficiently [go/store/nbs/archive_reader.go:51]().
- **Metadata**: Stores information about compression ratios and origin table files in JSON format [go/store/nbs/archive_reader.go:126-152]().
- **Workflow**: Writing an archive follows a strict stage sequence: `writeByteSpan` -> `stageZStdChunk` -> `finalizeByteSpans` -> `writeIndex` -> `writeMetadata` -> `writeFooter` [go/store/nbs/archive_writer.go:87-105]().

**Sources**: [go/store/nbs/archive_reader.go:15-37](), [go/store/nbs/archive_writer.go:85-104](), [go/store/nbs/archive_build.go:36-55]()

## Write Path and memTable

The `memTable` is an in-memory buffer (default 128MB) that stores chunks before they are flushed to disk [go/store/nbs/store.go:71]().

### Put Operation
1. **Dangling Ref Check**: NBS verifies that all child hashes of the chunk being put are already present in the store or the current memTable [go/store/nbs/table_set.go:357-378]().
2. **Buffering**: The chunk is added to the `memTable`.
3. **Flush**: When the `memTable` exceeds its size limit, NBS calls `tables.append()` to persist the data via the configured `tablePersister` [go/store/nbs/store.go:865-884]().

**Sources**: [go/store/nbs/store.go:916-965](), [go/store/nbs/table_set.go:47-50]()

## Conjoining and Table Set Management

The `tableSet` manages the collection of `novel` (recently written) and `upstream` (persisted) chunk sources [go/store/nbs/table_set.go:57-65]().

### Conjoin Strategy
To prevent performance degradation from having too many small table files, NBS uses a `conjoiner` [go/store/nbs/store.go:102]().
- **Threshold**: Triggered when the number of tables exceeds `defaultMaxTables` (256) [go/store/nbs/store.go:72]().
- **Process**: Small table files are read and rewritten into a single larger table file, and the manifest is updated atomically to reflect the change [go/store/nbs/store.go:305-376]().

**Sources**: [go/store/nbs/conjoiner.go](), [go/store/nbs/store.go:101-103]()

## Read Path and Caching

Reads check several layers of the storage hierarchy:
1. **memTable**: Check for chunks not yet persisted.
2. **hasCache**: An LRU cache (100k entries) for chunk presence [go/store/nbs/store.go:116, 167]().
3. **tableSet**: Iterates through active table files and the chunk journal [go/store/nbs/table_set.go:128-160]().

### Batch Reads (`GetMany`)
NBS optimizes bulk requests by:
- Sorting requested hashes by their physical offset in the table files [go/store/nbs/table_reader.go:413-430]().
- Coalescing adjacent reads into a single I/O operation if they fall within a specific block size [go/store/nbs/table_reader.go:432-443]().

**Sources**: [go/store/nbs/table_reader.go:413-535](), [go/store/nbs/store.go:203-219]()

## Garbage Collection (GC)

NBS supports online and offline garbage collection via the `ChunkStoreGarbageCollector` interface [go/store/nbs/store.go:161]().

- **Outstanding Reads**: NBS tracks `gcOutstandingReads` to ensure GC does not delete data while it is being accessed [go/store/nbs/store.go:130-132]().
- **Keeper Function**: During GC, a `keeperFunc` is provided to the `tableSet` to determine which chunks must be preserved [go/store/nbs/store.go:119]().
- **Finalization**: GC finalizes by swapping the `tableSet` with a new version containing only live chunks [go/store/types/value_store.go:89-96]().

**Sources**: [go/store/nbs/store.go:132-143](), [go/store/types/value_store.go:558-728]()

---

# Page: Prolly Trees and Storage Formats

# Prolly Trees and Storage Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/libraries/doltcore/merge/three_way_json_differ.go](go/libraries/doltcore/merge/three_way_json_differ.go)
- [go/libraries/doltcore/schema/collation_comparator.go](go/libraries/doltcore/schema/collation_comparator.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_json_diff.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_json_diff.go)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_json_diff_test.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_json_diff_test.go)
- [go/libraries/doltcore/sqle/dtablefunctions/init.go](go/libraries/doltcore/sqle/dtablefunctions/init.go)
- [go/libraries/doltcore/sqle/index/dolt_index.go](go/libraries/doltcore/sqle/index/dolt_index.go)
- [go/store/datas/commit_closure.go](go/store/datas/commit_closure.go)
- [go/store/prolly/address_map.go](go/store/prolly/address_map.go)
- [go/store/prolly/artifact_map.go](go/store/prolly/artifact_map.go)
- [go/store/prolly/commit_closure.go](go/store/prolly/commit_closure.go)
- [go/store/prolly/map_test.go](go/store/prolly/map_test.go)
- [go/store/prolly/message/address_map.go](go/store/prolly/message/address_map.go)
- [go/store/prolly/message/blob.go](go/store/prolly/message/blob.go)
- [go/store/prolly/message/commit_closure.go](go/store/prolly/message/commit_closure.go)
- [go/store/prolly/message/item_access.go](go/store/prolly/message/item_access.go)
- [go/store/prolly/message/merge_artifacts.go](go/store/prolly/message/merge_artifacts.go)
- [go/store/prolly/message/message.go](go/store/prolly/message/message.go)
- [go/store/prolly/message/prolly_map.go](go/store/prolly/message/prolly_map.go)
- [go/store/prolly/message/prolly_map_test.go](go/store/prolly/message/prolly_map_test.go)
- [go/store/prolly/message/serialize.go](go/store/prolly/message/serialize.go)
- [go/store/prolly/mutable_map_read_test.go](go/store/prolly/mutable_map_read_test.go)
- [go/store/prolly/mutable_map_write_test.go](go/store/prolly/mutable_map_write_test.go)
- [go/store/prolly/tree/blob_builder.go](go/store/prolly/tree/blob_builder.go)
- [go/store/prolly/tree/blob_builder_test.go](go/store/prolly/tree/blob_builder_test.go)
- [go/store/prolly/tree/blob_builder_unescape_test.go](go/store/prolly/tree/blob_builder_unescape_test.go)
- [go/store/prolly/tree/chunker.go](go/store/prolly/tree/chunker.go)
- [go/store/prolly/tree/chunker_test.go](go/store/prolly/tree/chunker_test.go)
- [go/store/prolly/tree/content_address_test.go](go/store/prolly/tree/content_address_test.go)
- [go/store/prolly/tree/diff.go](go/store/prolly/tree/diff.go)
- [go/store/prolly/tree/indexed_json_diff.go](go/store/prolly/tree/indexed_json_diff.go)
- [go/store/prolly/tree/json_chunker.go](go/store/prolly/tree/json_chunker.go)
- [go/store/prolly/tree/json_cursor.go](go/store/prolly/tree/json_cursor.go)
- [go/store/prolly/tree/json_diff.go](go/store/prolly/tree/json_diff.go)
- [go/store/prolly/tree/json_diff_test.go](go/store/prolly/tree/json_diff_test.go)
- [go/store/prolly/tree/json_diff_test_cases.go](go/store/prolly/tree/json_diff_test_cases.go)
- [go/store/prolly/tree/json_indexed_document.go](go/store/prolly/tree/json_indexed_document.go)
- [go/store/prolly/tree/json_indexed_document_test.go](go/store/prolly/tree/json_indexed_document_test.go)
- [go/store/prolly/tree/json_location.go](go/store/prolly/tree/json_location.go)
- [go/store/prolly/tree/json_scanner.go](go/store/prolly/tree/json_scanner.go)
- [go/store/prolly/tree/json_type_categories.go](go/store/prolly/tree/json_type_categories.go)
- [go/store/prolly/tree/map.go](go/store/prolly/tree/map.go)
- [go/store/prolly/tree/merge.go](go/store/prolly/tree/merge.go)
- [go/store/prolly/tree/mutator.go](go/store/prolly/tree/mutator.go)
- [go/store/prolly/tree/node.go](go/store/prolly/tree/node.go)
- [go/store/prolly/tree/node_builder.go](go/store/prolly/tree/node_builder.go)
- [go/store/prolly/tree/node_cursor.go](go/store/prolly/tree/node_cursor.go)
- [go/store/prolly/tree/node_cursor_test.go](go/store/prolly/tree/node_cursor_test.go)
- [go/store/prolly/tree/node_splitter.go](go/store/prolly/tree/node_splitter.go)
- [go/store/prolly/tree/node_store.go](go/store/prolly/tree/node_store.go)
- [go/store/prolly/tree/node_test.go](go/store/prolly/tree/node_test.go)
- [go/store/prolly/tree/prolly_fields.go](go/store/prolly/tree/prolly_fields.go)
- [go/store/prolly/tree/prolly_fields_test.go](go/store/prolly/tree/prolly_fields_test.go)
- [go/store/prolly/tree/testutils.go](go/store/prolly/tree/testutils.go)
- [go/store/prolly/tuple_map.go](go/store/prolly/tuple_map.go)
- [go/store/prolly/tuple_range.go](go/store/prolly/tuple_range.go)
- [go/store/prolly/utils_test.go](go/store/prolly/utils_test.go)
- [go/store/val/adaptive_value.go](go/store/val/adaptive_value.go)
- [go/store/val/codec.go](go/store/val/codec.go)
- [go/store/val/codec_test.go](go/store/val/codec_test.go)
- [go/store/val/tuple_builder.go](go/store/val/tuple_builder.go)
- [go/store/val/tuple_builder_test.go](go/store/val/tuple_builder_test.go)
- [go/store/val/tuple_compare.go](go/store/val/tuple_compare.go)
- [go/store/val/tuple_descriptor.go](go/store/val/tuple_descriptor.go)
- [go/store/val/value_store.go](go/store/val/value_store.go)

</details>



This document describes Dolt's Prolly tree data structure and storage format serialization. Prolly trees are probabilistic B-trees that provide content-addressed, ordered key-value storage with efficient diff and merge operations. They are the foundation of Dolt's modern storage format.

For information about the physical chunk storage mechanism (NBS), see [Chunk Storage (NBS)](#5.2). For information about the logical data structures (RootValue, Table, Index), see [Data Model](#5.1).

## Format Version Overview

Dolt uses two key versioning identifiers:

- **NomsBinFormat (NBF)**: The serialization format version, controlling how Noms values are encoded.
- **StorageVersion**: The on-disk NBS table file format version (currently "5").

The two primary NBF versions are:

| Format | NBF String | Description | Status |
|--------|-----------|-------------|--------|
| LD_1 | `__LD_1__` | Legacy Noms format using types.Map and Noms encoding | Deprecated, read-only |
| DOLT | `__DOLT__` | Modern format using Prolly trees and Flatbuffers | Current, read-write |

Sources: [go/store/val/codec.go:31-33](), [go/store/prolly/tree/node_store.go:211-217]()

## Prolly Tree Data Structure

Prolly trees (probabilistic B-trees) are the core data structure in Dolt's current storage format. They provide ordered key-value storage with content-addressed nodes that enable efficient diffing and merging.

### What is a Prolly Tree?

A Prolly tree is a variant of a B-tree where node boundaries are determined probabilistically based on content hashes rather than by counting keys.

- **Content-Addressed Nodes**: Each node's hash is derived from its encoded bytes [go/store/prolly/tree/node.go:160-167]().
- **Stable Chunking**: Small changes result in localized tree modifications.
- **Efficient Diffs**: Identical subtrees can be detected by comparing hashes [go/store/prolly/tuple_map.go:116-118]().
- **Merge-Friendly**: Three-way merges can skip unchanged subtrees [go/store/prolly/tuple_map.go:180-184]().

### Prolly Tree Node Structure

The `tree.Node` struct is the generic implementation of a Prolly tree node. It uses Flatbuffers (`serial.Message`) as the underlying buffer [go/store/prolly/tree/node.go:40-60]().

**Node Metadata Mapping**

```mermaid
classDiagram
    class Node {
        +atomic.Value nodeHash
        +atomic.Pointer subtrees
        +message.ItemAccess keys
        +message.ItemAccess values
        +serial.Message msg
        +uint16 count
        +uint16 level
        +HashOf() hash.Hash
        +IsLeaf() bool
        +GetKey(int) Item
        +GetValue(int) Item
    }
    Node --|> ItemAccess : uses
    Node --|> serial_Message : wraps
```

Sources: [go/store/prolly/tree/node.go:40-60](), [go/store/prolly/tree/node.go:123-132]()

### Chunk Boundary Determination

Prolly trees determine boundaries using a rolling hash over tuple content. This ensures that the same set of key-value pairs will always produce the same tree structure regardless of insertion order.

**Tree Construction Flow**

```mermaid
graph TD
    Iter["TupleIter.Next()"] --> Chunker["tree.Chunker.AddPair()"]
    Chunker --> Roll["Rolling Hash Calculation"]
    Roll --> Boundary{"Boundary Triggered?"}
    Boundary -->|Yes| NewNode["Finalize Node & Create Parent"]
    Boundary -->|No| Buffer["Buffer Item in Current Node"]
    NewNode --> Root["tree.Chunker.Done() returns Root Node"]
```

Sources: [go/store/prolly/tuple_map.go:67-94](), [go/store/prolly/tree/node.go:193-195]()

## Tuple Serialization Format

Dolt uses tuples (`val.Tuple`) as the fundamental unit for storage. Tuples are schema-less byte slices interpreted via a `val.TupleDesc` [go/store/val/tuple_descriptor.go:44-52]().

### Tuple Structure and Encodings

A `val.Type` consists of an `Encoding` and a nullability flag [go/store/val/codec.go:35-38](). Encodings are mapped to Flatbuffer constants.

**Supported Encodings (Partial List)**
- **Fixed Width**: `Int8Enc`, `Int64Enc`, `Float64Enc`, `Uint32Enc`, `YearEnc`, `DateEnc` [go/store/val/codec.go:78-107]().
- **Variable Width**: `StringEnc`, `ByteStringEnc`, `JSONEnc`, `DecimalEnc` [go/store/val/codec.go:152-164]().
- **Reference/Address**: `BytesAddrEnc`, `StringAddrEnc`, `JSONAddrEnc`, `GeomAddrEnc`, `ExtendedAddrEnc` [go/store/val/codec.go:109-121]().
- **Adaptive**: `StringAdaptiveEnc`, `BytesAdaptiveEnc`, `ExtendedAdaptiveEnc`, `GeomAdaptiveEnc`, `JsonAdaptiveEnc` [go/store/val/codec.go:123-134]().

Sources: [go/store/val/codec.go:35-38](), [go/store/val/codec.go:78-107](), [go/store/val/codec.go:109-121](), [go/store/val/codec.go:152-164](), [go/store/val/codec.go:123-134]()

### Adaptive Storage

For large values (BLOBs/TEXT/JSON/GEOMETRY), Dolt uses `val.AdaptiveValue`. This allows small values to be inlined directly in the tuple, while large values are stored out-of-band in the `ValueStore` and referenced by hash.

**Adaptive Value Decision Logic**

```mermaid
graph TD
    Input["Large Field Value"] --> TB["TupleBuilder.Build()"]
    TB --> CheckSize{"Total Tuple Size > Target?"}
    CheckSize -->|No| Inline["Inline Value"]
    CheckSize -->|Yes| OOB["Store in ValueStore & Reference"]
    OOB --> Write["ValueStore.WriteBytes()"]
    Write --> Hash["Store Hash in Tuple"]
```

Sources: [go/store/val/tuple_builder.go:105-172](), [go/store/val/value_store.go:35-44]()

### Tuple Descriptor and Builder

The `val.TupleDesc` provides methods to extract typed data from raw `val.Tuple` bytes [go/store/val/tuple_descriptor.go:180-194](). The `val.TupleBuilder` provides a fluent API to construct tuples [go/store/val/tuple_builder.go:66-85]().

**Code Entity Space: Tuple Construction**

| Code Entity | Role | Source |
| :--- | :--- | :--- |
| `val.TupleDesc` | Defines the schema/types of a tuple's fields | [go/store/val/tuple_descriptor.go:47]() |
| `val.TupleBuilder` | Buffers fields and calculates adaptive storage thresholds | [go/store/val/tuple_builder.go:66]() |
| `val.Tuple` | The final serialized byte slice | [go/store/prolly/tree/node.go:33]() |
| `val.ValueStore` | Interface for storing/reading out-of-band bytes | [go/store/val/value_store.go:35]() |

Sources: [go/store/val/tuple_descriptor.go:44-52](), [go/store/val/tuple_builder.go:66-85](), [go/store/val/value_store.go:35-44]()

## Prolly Maps and Artifacts

Dolt uses specialized Prolly tree wrappers for different types of data.

### prolly.Map

The standard key-value map used for primary indexes and secondary indexes. It wraps a `tree.StaticMap` [go/store/prolly/tuple_map.go:32-36]().

- **Primary Index**: Key = PK Tuples, Value = Non-PK Tuples.
- **Secondary Index**: Key = Indexed Columns + PK Tuples, Value = Empty (or covered columns).

Sources: [go/store/prolly/tuple_map.go:32-36](), [go/libraries/doltcore/sqle/index/dolt_index.go:152-179]()

### Indexed JSON Documents

Dolt stores JSON documents in a specialized Prolly tree structure called `IndexedJsonDocument` [go/store/prolly/tree/json_indexed_document.go:42-45](). This allows for efficient partial updates and lookups within large JSON documents without deserializing the entire document.

Each `IndexedJsonDocument` is a `tree.StaticJsonMap` where:
- **Leaf Nodes**: Contain substrings (chunks) of the original JSON document [go/store/prolly/tree/json_indexed_document.go:36-40]().
- **Non-Leaf Nodes**: Are address maps, using a `jsonLocation` as the key. This key corresponds to a nameable location within the JSON substring [go/store/prolly/tree/json_indexed_document.go:36-40]().

The `NodeStore` implements `CompareJsonAdaptiveValues` to compare `JsonAdaptiveEnc` values, delegating the work to `IndexedJsonDocument.Compare` [go/store/prolly/tree/node_store.go:241-243](). This comparison walks both documents chunk-by-chunk, applying MySQL's JSON ordering rules [go/store/prolly/tree/json_indexed_document.go:138-185]().

**Indexed JSON Document Structure**

```mermaid
graph TD
    A["IndexedJsonDocument"] --> B["StaticJsonMap"]
    B --> C["Root Node"]
    C --> D["Internal Node (Address Map)"]
    D --> E["jsonLocationKey"]
    D --> F["Address to Child Node"]
    C --> G["Leaf Node (JSON Substring)"]
    G --> H["JSON Bytes"]
```

Sources: [go/store/prolly/tree/json_indexed_document.go:36-45](), [go/store/prolly/tree/json_indexed_document.go:138-185](), [go/store/prolly/tree/node_store.go:241-243]()

## Efficient Diffs and Merges

Prolly trees enable efficient operations by comparing content hashes at each level of the tree.

### Diffing Maps

`DiffMaps` compares two `prolly.Map` instances. It uses `tree.DiffOrderedTrees` to perform a structural comparison [go/store/prolly/tuple_map.go:116-118]().

```mermaid
sequenceDiagram
    participant User
    participant Map as prolly.Map
    participant Tree as tree.DiffOrderedTrees
    User->>Map: DiffMaps(from, to)
    Map->>Tree: Diff ordered cursors
    Tree->>Tree: Compare node hashes
    Note over Tree: If hashes match, skip entire subtree
    Tree-->>User: Callback with tree.Diff (Added, Modified, Deleted)
```

Sources: [go/store/prolly/tuple_map.go:116-118](), [go/store/prolly/tuple_map.go:155-174]()

### Merging Maps

`MergeMaps` performs a three-way merge between `left`, `right`, and `base` maps [go/store/prolly/tuple_map.go:176-190]().

1. **Structural Merge**: `tree.MergeOrderedTrees` compares hashes of the three trees.
2. **Conflict Detection**: If `left` and `right` modified the same key differently relative to `base`, a collision occurs.
3. **Collision Handling**: A `tree.CollisionFn` is invoked to resolve or record the conflict [go/store/prolly/tuple_map.go:176-180]().

Sources: [go/store/prolly/tuple_map.go:176-190]()

## Key Functions and Implementation

### Field Extraction
`tree.GetField` and `tree.GetFieldValue` are the primary entry points for reading data out of a Prolly tree node for the SQL engine [go/store/prolly/tree/prolly_fields.go:42-183](), [go/store/prolly/tree/prolly_fields.go:199-263]().

### Mutation
`MutateMapWithTupleIter` applies a stream of changes to an existing map. It uses `tree.ApplyMutations` which creates a new tree root by path-copying only the affected nodes [go/store/prolly/tuple_map.go:96-114]().

### Node Store and Persistence
The `NodeStore` interface defines the contract for reading and writing Prolly tree nodes to the underlying chunk storage [go/store/prolly/tree/node_store.go:37-63](). It manages a `nodeCache` and interacts with the `ChunkStore` [go/store/prolly/tree/node_store.go:65-70]().

Sources: [go/store/prolly/tree/prolly_fields.go:42-263](), [go/store/prolly/tuple_map.go:96-114](), [go/store/prolly/tree/node_store.go:37-70]()

---

# Page: Garbage Collection

# Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/gc.go](go/cmd/dolt/commands/gc.go)
- [go/libraries/doltcore/doltdb/feature_version_test.go](go/libraries/doltcore/doltdb/feature_version_test.go)
- [go/libraries/doltcore/doltdb/gc_test.go](go/libraries/doltcore/doltdb/gc_test.go)
- [go/libraries/doltcore/merge/integration_test.go](go/libraries/doltcore/merge/integration_test.go)
- [go/libraries/doltcore/mvdata/engine_table_reader.go](go/libraries/doltcore/mvdata/engine_table_reader.go)
- [go/libraries/doltcore/mvdata/engine_table_writer.go](go/libraries/doltcore/mvdata/engine_table_writer.go)
- [go/libraries/doltcore/rebase/filter_branch_test.go](go/libraries/doltcore/rebase/filter_branch_test.go)
- [go/libraries/doltcore/sqle/auto_gc.go](go/libraries/doltcore/sqle/auto_gc.go)
- [go/libraries/doltcore/sqle/auto_gc_test.go](go/libraries/doltcore/sqle/auto_gc_test.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_gc.go](go/libraries/doltcore/sqle/dprocedures/dolt_gc.go)
- [go/libraries/doltcore/sqle/integration_test/database_revision_test.go](go/libraries/doltcore/sqle/integration_test/database_revision_test.go)
- [go/libraries/doltcore/sqle/integration_test/history_table_test.go](go/libraries/doltcore/sqle/integration_test/history_table_test.go)
- [go/performance/microsysbench/sysbench_test.go](go/performance/microsysbench/sysbench_test.go)
- [go/store/datas/pull/pull_table_file_writer.go](go/store/datas/pull/pull_table_file_writer.go)
- [go/store/datas/pull/pull_table_file_writer_cleanup_test.go](go/store/datas/pull/pull_table_file_writer_cleanup_test.go)
- [go/store/datas/pull/pull_table_file_writer_test.go](go/store/datas/pull/pull_table_file_writer_test.go)
- [go/store/nbs/byte_sink.go](go/store/nbs/byte_sink.go)
- [go/store/nbs/byte_sink_cleanup_test.go](go/store/nbs/byte_sink_cleanup_test.go)
- [go/store/nbs/byte_sink_test.go](go/store/nbs/byte_sink_test.go)
- [go/store/nbs/cmp_chunk_table_writer.go](go/store/nbs/cmp_chunk_table_writer.go)
- [go/store/nbs/gc_copier.go](go/store/nbs/gc_copier.go)
- [go/store/types/value_store_test.go](go/store/types/value_store_test.go)
- [integration-tests/bats/garbage_collection.bats](integration-tests/bats/garbage_collection.bats)
- [integration-tests/bats/json-new-fmt.bats](integration-tests/bats/json-new-fmt.bats)
- [integration-tests/bats/json.bats](integration-tests/bats/json.bats)
- [integration-tests/bats/merge-3way-schema-changes.bats](integration-tests/bats/merge-3way-schema-changes.bats)
- [integration-tests/bats/regression-tests.bats](integration-tests/bats/regression-tests.bats)
- [integration-tests/bats/spatial-index.bats](integration-tests/bats/spatial-index.bats)
- [integration-tests/bats/sql-delimiter.expect](integration-tests/bats/sql-delimiter.expect)
- [integration-tests/bats/sql-unique-error.expect](integration-tests/bats/sql-unique-error.expect)
- [integration-tests/bats/sql-use.expect](integration-tests/bats/sql-use.expect)
- [integration-tests/bats/sql-vertical-format.expect](integration-tests/bats/sql-vertical-format.expect)

</details>



## Purpose and Scope

This document describes Dolt's garbage collection (GC) system, which removes unreferenced chunks from the storage layer to reclaim disk space. The GC system uses a generational collection approach with coordination between active database sessions to ensure consistency.

Dolt's GC is "online," meaning it can run while the database is actively serving queries. It manages data in the NomsBlockStore (NBS) layer by identifying reachable chunks and copying them into new table files while discarding unreachable ones.

---

## Generational Architecture

Dolt implements a **generational garbage collection** strategy that separates chunks into multiple generations based on their age and reachability status. This approach minimizes the disruption to active operations while still allowing efficient collection of unreferenced data.

### Generational ChunkStore Structure

```mermaid
graph TB
    subgraph GenerationalNBS["GenerationalNBS (nbs.GenerationalNBS)"]
        OldGen["oldGen (nbs.NomsBlockStore)<br/>Long-lived chunks"]
        NewGen["newGen (nbs.NomsBlockStore)<br/>Recently written chunks"]
        GhostGen["ghostGen (nbs.GhostBlockStore)<br/>Ghost commit references"]
    end
    
    subgraph GCOps["GC Operations (nbs.NomsBlockStore)"]
        BeginGC["BeginGC()"]
        EndGC["EndGC()"]
    end
    
    Client["Client Operations (SQL/CLI)"]
    
    Client -->|Read/Write| OldGen
    Client -->|Read/Write| NewGen
    Client -->|Ghost refs| GhostGen
    
    BeginGC -->|Set keeperFunc| OldGen
    EndGC -->|Swap Manifest| OldGen
```

**Sources:** [go/store/nbs/gc_copier.go:195-210](), [go/store/nbs/cmp_chunk_table_writer.go:34-67]()

The storage layer maintains three separate generations:
- **oldGen**: Contains established chunks from previous GC cycles. This is the primary target for collection.
- **newGen**: Receives newly written chunks and live chunks copied from oldGen during GC.
- **ghostGen**: Stores references to ghost commits for shallow clone support, preventing their hashes from being collected even if the data isn't present locally.

---

## GC State Machine

The `ValueStore` maintains a state machine that coordinates GC phases with active read and write operations.

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> NoGC
    NoGC --> OldGen: transitionToOldGenGC()
    OldGen --> NewGen: transitionToNewGenGC()
    NewGen --> Finalizing: transitionToFinalizingGC()
    Finalizing --> NoGC: transitionToNoGC()
    
    OldGen --> NoGC: Error/Cancel
    NewGen --> NoGC: Error/Cancel
    Finalizing --> NoGC: Error/Cancel
    
    note right of NoGC: Normal operation
    note right of OldGen: Mark phase - identifying live chunks in old generation
    note right of NewGen: Sweep phase - copying live chunks to new tables
    note right of Finalizing: Blocking phase - waiting for outstanding reads to finish
```

**Sources:** [go/store/types/value_store_test.go:201-236]()

### State Definitions

| State | Constant | Description |
|-------|----------|-------------|
| `gcState_NoGC` | `0` | No garbage collection in progress. |
| `gcState_OldGen` | `1` | Collecting from old generation; mark phase. |
| `gcState_NewGen` | `2` | Processing new generation; sweep phase. |
| `gcState_Finalizing` | `3` | Waiting for outstanding reads to finish before manifest swap. |

**Sources:** [go/store/types/value_store_test.go:205-236]()

---

## GC Modes and CLI

Dolt supports different levels of thoroughness for garbage collection, exposed via the `dolt gc` command and `DOLT_GC()` stored procedure.

### Command Options
The `dolt gc` command (implemented in `GarbageCollectionCmd`) supports several flags:
- `--shallow`: Performs a faster GC by only looking at recent data. [go/cmd/dolt/commands/gc.go:45-45]()
- `--full`: A thorough collection of both old and new generations. [go/cmd/dolt/commands/gc.go:47-47]()
- `--archive-level`: Controls the compression/archiving of collected chunks (e.g., `SimpleArchive`). [go/cmd/dolt/commands/gc.go:132-132]()
- `--incremental-file-size`: Sets a threshold size for output files. [go/cmd/dolt/commands/gc.go:144-149]()

### SQL Stored Procedure
The `dolt_gc` stored procedure (implemented in `dprocedures.doltGC`) allows running GC over a SQL connection. [go/libraries/doltcore/sqle/dprocedures/dolt_gc.go:60-69]()

**Sources:** [go/cmd/dolt/commands/gc.go:35-51](), [go/libraries/doltcore/sqle/dprocedures/dolt_gc.go:60-69]()

---

## Mark and Sweep Implementation

Dolt's GC identifies reachable chunks and copies them to new storage using a `gcCopier`.

### Mark and Sweep Sequence

```mermaid
sequenceDiagram
    participant VS as ValueStore
    participant NBS as NomsBlockStore
    participant GCC as gcCopier
    participant GW as GenericTableWriter
    
    VS->>NBS: BeginGC(keeper, mode)
    Note over NBS: Set keeperFunc to track live hashes
    
    loop For each live chunk
        VS->>GCC: addChunk(ctx, chunk)
        GCC->>GW: AddChunk(chunk)
    end
    
    VS->>GCC: copyTablesToDir(ctx)
    GCC->>GW: Finish()
    GW-->>GCC: New table file name
    GCC->>NBS: (Persist new table files)
    
    VS->>NBS: EndGC(mode)
    Note over NBS: Swap manifest to include new tables, exclude old ones
```

**Sources:** [go/store/nbs/gc_copier.go:56-59](), [go/store/nbs/gc_copier.go:77-146](), [go/store/nbs/cmp_chunk_table_writer.go:176-205]()

### The gcCopier
The `gcCopier` (and its variant `rotatingGCCopier`) manages the writing of live chunks into new table files. It uses a `GenericTableWriter` (like `CmpChunkTableWriter`) to buffer and compress chunks before persisting them. [go/store/nbs/gc_copier.go:32-35](), [go/store/nbs/gc_copier.go:195-210]()

### The Table Writer
`CmpChunkTableWriter` implements the `GenericTableWriter` interface, writing snappy-compressed chunks to a table file sink and generating a block address hash upon completion. [go/store/nbs/cmp_chunk_table_writer.go:82-89](), [go/store/nbs/cmp_chunk_table_writer.go:125-173]()

---

## Coordination and Safepoints

To maintain consistency, GC must coordinate with active SQL sessions. This is handled by a `SafepointController`.

### Safepoint Controllers
Dolt provides different strategies for stopping world operations during GC finalization:
1. **killConnectionsSafepointController**: The default behavior. It kills all other active connections and invalidates the current session right before the manifest swap. [go/libraries/doltcore/sqle/dprocedures/dolt_gc.go:76-81](), [go/libraries/doltcore/sqle/dprocedures/dolt_gc.go:120-164]()
2. **sessionAwareSafepointController**: A more graceful approach that waits for sessions to reach a "safepoint" where they aren't holding references to chunks about to be collected. [go/libraries/doltcore/sqle/dprocedures/dolt_gc.go:169-177](), [go/libraries/doltcore/sqle/dprocedures/dolt_gc.go:194-196]()

**Sources:** [go/libraries/doltcore/sqle/dprocedures/dolt_gc.go:76-164](), [go/libraries/doltcore/sqle/dprocedures/dolt_gc.go:169-206]()

---

## Automatic Garbage Collection

Dolt includes an `AutoGCController` that can automatically trigger GC based on database activity or system conditions.

### Auto GC Scheduling
- **loadAvgGCScheduler**: Delays automatic GC until the system load average drops below a specific threshold (default 0.5). [go/libraries/doltcore/sqle/auto_gc.go:51-51](), [go/libraries/doltcore/sqle/auto_gc.go:65-79]()
- **Post Commit Hooks**: Automatic GC is often triggered by hooks that run after a SQL commit. [go/libraries/doltcore/sqle/auto_gc.go:88-92]()

### Background Worker
The `AutoGCController` runs a background thread (`gcBgThread`) that accumulates GC requests and executes them one at a time using the configured scheduler. [go/libraries/doltcore/sqle/auto_gc.go:160-210]()

**Sources:** [go/libraries/doltcore/sqle/auto_gc.go:93-114](), [go/libraries/doltcore/sqle/auto_gc.go:160-210]()

---

## GC Testing and Reliability

Dolt includes extensive integration tests to ensure GC does not corrupt data, including checks for blob types, conflicts, and constraint violations.

### Key Test Scenarios
- **Data Retention**: Verifies that committed and uncommitted data reachable from the root is preserved while unreferenced data is reclaimed. [integration-tests/bats/garbage_collection.bats:142-173]()
- **Conflict/Violation Preservation**: Ensures that chunks required for `dolt_conflicts` and `dolt_constraint_violations` are not collected. [integration-tests/bats/garbage_collection.bats:206-242]()
- **NBS Cache Integrity**: Tests like `testGarbageCollectionHasCacheDataCorruptionBugFix` verify that the NBS `hasCache` is properly managed during GC to prevent dangling references. [go/libraries/doltcore/doltdb/gc_test.go:166-200]()

**Sources:** [integration-tests/bats/garbage_collection.bats:1-245](), [go/libraries/doltcore/doltdb/gc_test.go:43-164]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/cli/arg_parser_helpers.go](go/cmd/dolt/cli/arg_parser_helpers.go)
- [go/cmd/dolt/cli/command.go](go/cmd/dolt/cli/command.go)
- [go/cmd/dolt/cli/command_test.go](go/cmd/dolt/cli/command_test.go)
- [go/cmd/dolt/cli/documentation_helper.go](go/cmd/dolt/cli/documentation_helper.go)
- [go/cmd/dolt/cli/flags.go](go/cmd/dolt/cli/flags.go)
- [go/cmd/dolt/commands/admin/createchunk/createcommit.go](go/cmd/dolt/commands/admin/createchunk/createcommit.go)
- [go/cmd/dolt/commands/commands_test.go](go/cmd/dolt/commands/commands_test.go)
- [go/cmd/dolt/commands/dump_docs.go](go/cmd/dolt/commands/dump_docs.go)
- [go/cmd/dolt/commands/engine/sqlengine.go](go/cmd/dolt/commands/engine/sqlengine.go)
- [go/cmd/dolt/commands/gen_zsh_comp.go](go/cmd/dolt/commands/gen_zsh_comp.go)
- [go/cmd/dolt/commands/init.go](go/cmd/dolt/commands/init.go)
- [go/cmd/dolt/commands/init_test.go](go/cmd/dolt/commands/init_test.go)
- [go/cmd/dolt/commands/schcmds/copy-tags.go](go/cmd/dolt/commands/schcmds/copy-tags.go)
- [go/cmd/dolt/commands/schcmds/schema.go](go/cmd/dolt/commands/schcmds/schema.go)
- [go/cmd/dolt/commands/sql.go](go/cmd/dolt/commands/sql.go)
- [go/cmd/dolt/commands/sqlserver/server.go](go/cmd/dolt/commands/sqlserver/server.go)
- [go/cmd/dolt/commands/sqlserver/sqlserver.go](go/cmd/dolt/commands/sqlserver/sqlserver.go)
- [go/cmd/dolt/dolt.go](go/cmd/dolt/dolt.go)
- [go/libraries/doltcore/sqle/dprocedures/init.go](go/libraries/doltcore/sqle/dprocedures/init.go)
- [go/store/datas/commit_options.go](go/store/datas/commit_options.go)
- [integration-tests/bats/copy-tags.bats](integration-tests/bats/copy-tags.bats)

</details>



## Purpose and Scope

This document describes the architecture and implementation of Dolt's command-line interface (CLI). It covers the command structure, execution flow, argument parsing, environment initialization, and the interaction between CLI commands and the underlying SQL engine.

Dolt's CLI provides a Git-like interface for database operations while internally leveraging SQL stored procedures for many operations, ensuring consistency between CLI and SQL interfaces.

- For details on specific version control commands (`dolt commit`, `dolt merge`, etc.), see [Core Version Control Commands](#6.1).
- For SQL-related commands (`dolt sql`, `dolt sql-server`), see [SQL Commands](#6.2).
- For configuration management, see [Configuration and Profiles](#6.3).
- For data movement, see [Data Import, Export, and Table Commands](#6.4).

---

## Command Structure and Registration

### Command Interface

All Dolt CLI commands implement the `cli.Command` interface, defined in [go/cmd/dolt/cli/command.go:79-90](). This interface requires methods for name, description, documentation, argument parsing, and execution. Commands that manage their own signal handling (like `dolt sql`) implement `cli.SignalCommand` [go/cmd/dolt/cli/command.go:94-99]().

**Command Categories by Initialization Requirements**

```mermaid
graph TB
    AllCommands["cli.Command"]
    
    subgraph "Initialization Categories"
        WithCliCtx["Commands with CliContext<br/>(initCliContext returns true)"]
        WithoutCliCtx["commandsWithoutCliCtx<br/>clone, login, version, config, init"]
        
        WithGlobalArgs["supportsGlobalArgs<br/>(most subcommands)"]
        WithoutGlobalArgs["commandsWithoutGlobalArgSupport<br/>init, clone, sql-server, version"]
        
        WithDBLoad["needsDBLoad<br/>(most commands)"]
        WithoutDBLoad["commandsSkippingDBLoad<br/>fsck, init"]
        
        WithWriteAccess["needsWriteAccess<br/>(most commands)"]
        WithoutWriteAccess["commandsWithoutCurrentDirWrites<br/>version, config, profile"]
    end
    
    AllCommands --> WithCliCtx
    AllCommands --> WithoutCliCtx
    
    WithCliCtx --> WithGlobalArgs
    WithCliCtx --> WithoutGlobalArgs
    
    WithCliCtx --> WithDBLoad
    WithCliCtx --> WithoutDBLoad
    
    WithCliCtx --> WithWriteAccess
    WithCliCtx --> WithoutWriteAccess
```
Sources: [go/cmd/dolt/dolt.go:72-177](), [go/cmd/dolt/cli/command.go:79-90]()

### Command Registration and Metadata

Commands are registered in static lists in `go/cmd/dolt/dolt.go` to determine their lifecycle behavior:

- `commandsWithoutCliCtx`: [go/cmd/dolt/dolt.go:72-94]() - Commands that operate outside of a specific database context or initialize their own.
- `commandsWithoutGlobalArgSupport`: [go/cmd/dolt/dolt.go:96-109]() - Commands that do not support global flags like `--host` or `--user`.
- `commandsWithoutCurrentDirWrites`: [go/cmd/dolt/dolt.go:112-116]() - Read-only commands that do not require file system write locks.
- `commandsSkippingDBLoad`: [go/cmd/dolt/dolt.go:121-125]() - Commands like `init` and `fsck` that must run before or despite a database loading failure.
- `commandsSkippingIORedirect`: [go/cmd/dolt/dolt.go:129-131]() - Commands like `transfer` that communicate over stdio directly.

---

## Main Entry Point and Execution Flow

### Bootstrap and Execution Lifecycle

The `main()` function in [go/cmd/dolt/dolt.go:224-227]() triggers the command execution process. The flow involves parsing debug flags, resolving the data directory, and setting up the SQL engine.

**Command Execution Pipeline**

```mermaid
graph TD
    Start["main()"]
    ParseDebug["Parse Debug Flags<br/>--prof, --pprof-server, --chdir"]
    ResolveDir["resolveDataDirDeeply()<br/>Find .dolt directory"]
    LoadEnv["env.LoadWithoutDB()<br/>Initialize DoltEnv"]
    MREnv["env.MultiEnvForDirectory()<br/>Load all DBs in path"]
    LateBind["buildLateBinder()<br/>Setup QueryEngine factory"]
    CreateCtx["cli.NewCliContext()<br/>Bind Env and Engine"]
    ExecCmd["doltcmd.DoltCommand.Exec()<br/>Invoke subcommand"]
    
    Start --> ParseDebug
    ParseDebug --> ResolveDir
    ResolveDir --> LoadEnv
    LoadEnv --> MREnv
    MREnv --> LateBind
    LateBind --> CreateCtx
    CreateCtx --> ExecCmd
```
Sources: [go/cmd/dolt/dolt.go:224-227](), [go/cmd/dolt/cli/command.go:85]()

### Profiling and Debugging Flags

Dolt includes built-in support for Go's standard profiling tools directly via CLI flags:

| Flag | Description | Code Reference |
|------|-------------|----------------|
| `--prof` | Enables cpu, mem, blocking, or trace profiling | [go/cmd/dolt/dolt.go:208]() |
| `--pprof-server` | Starts a net/http/pprof server | [go/cmd/dolt/dolt.go:205]() |
| `--chdir` | Changes the working directory before execution | [go/cmd/dolt/dolt.go:206]() |
| `--jaeger` | Enables OpenTelemetry tracing with Jaeger | [go/cmd/dolt/dolt.go:207]() |

---

## Global Arguments and Environment

### Global Arg Parser

The `globalArgParser` [go/cmd/dolt/dolt.go:179]() handles arguments that precede subcommands. These primarily facilitate connecting to a running `dolt sql-server` rather than reading local files.

**Key Global Flags:**
- `--host`, `--port`, `--user`, `--password`: Used to route CLI commands over the MySQL wire protocol to a server [go/cmd/dolt/cli/flags.go:46,72,73,98]().
- `--use-db`: Manually specifies the database connection context [go/cmd/dolt/commands/sql.go:98]().

### Environment Initialization (`DoltEnv`)

The `env.DoltEnv` struct is the primary container for a database's state on disk. Commands like `init` check for existing data directories [go/cmd/dolt/commands/init.go:97-100]() or running servers [go/cmd/dolt/commands/init.go:102-106]() before proceeding.

---

## CLI to SQL Translation

A core design principle of Dolt is that CLI commands should behave identically to SQL operations. Many CLI commands are thin wrappers around SQL queries or stored procedures.

### The Queryist Interface

Commands interact with data via the `cli.Queryist` interface [go/cmd/dolt/cli/command.go:103-106](). This allows the same command code to run:
1. **Locally**: Using an in-process `SqlEngine` [go/cmd/dolt/commands/engine/sqlengine.go:59-66]().
2. **Remotely**: Connecting via a MySQL driver to a `dolt sql-server` [go/cmd/dolt/commands/sqlserver/server.go:106-123]().

### Stored Procedure Mapping

CLI subcommands often construct SQL strings to invoke Dolt's internal logic. These procedures are registered in the `dprocedures` package.

**Example: SQL Translation Diagram**

```mermaid
graph LR
    User["User: 'dolt add -A'"]
    AddCmd["commands.AddCmd.Exec()"]
    ProcCall["SQL: 'CALL DOLT_ADD('-A')'"]
    Engine["engine.SqlEngine"]
    DoltProc["dprocedures.doltAdd()"]
    
    User --> AddCmd
    AddCmd --> ProcCall
    ProcCall --> Engine
    Engine --> DoltProc
```
Sources: [go/libraries/doltcore/sqle/dprocedures/init.go:23](), [go/cmd/dolt/commands/engine/sqlengine.go:59-66]()

---

## Documentation and Help

Dolt uses a structured documentation system to ensure consistency between the CLI help output and online documentation.

- `CommandDocumentationContent`: Stores short/long descriptions and synopses [go/cmd/dolt/cli/command.go:116-120]().
- `CommandDocumentation`: A templated structure that handles format injection (Markdown vs. Terminal) [go/cmd/dolt/cli/documentation_helper.go:113-124]().
- `ArgParser`: Handles flag definition and automated help text generation for options [go/cmd/dolt/cli/arg_parser_helpers.go:55-72]().
- `DumpDocsCmd`: A hidden command used to generate the CLI reference documentation in Markdown format [go/cmd/dolt/commands/dump_docs.go:40-44]().

Sources: [go/cmd/dolt/cli/documentation_helper.go:43-55](), [go/cmd/dolt/commands/sql.go:56-73]()

---

# Page: Core Version Control Commands

# Core Version Control Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/add.go](go/cmd/dolt/commands/add.go)
- [go/cmd/dolt/commands/blame.go](go/cmd/dolt/commands/blame.go)
- [go/cmd/dolt/commands/branch.go](go/cmd/dolt/commands/branch.go)
- [go/cmd/dolt/commands/checkout.go](go/cmd/dolt/commands/checkout.go)
- [go/cmd/dolt/commands/commit.go](go/cmd/dolt/commands/commit.go)
- [go/cmd/dolt/commands/diff.go](go/cmd/dolt/commands/diff.go)
- [go/cmd/dolt/commands/diff_filter_test.go](go/cmd/dolt/commands/diff_filter_test.go)
- [go/cmd/dolt/commands/diff_output.go](go/cmd/dolt/commands/diff_output.go)
- [go/cmd/dolt/commands/filter-branch.go](go/cmd/dolt/commands/filter-branch.go)
- [go/cmd/dolt/commands/log.go](go/cmd/dolt/commands/log.go)
- [go/cmd/dolt/commands/log_graph.go](go/cmd/dolt/commands/log_graph.go)
- [go/cmd/dolt/commands/log_graph_test.go](go/cmd/dolt/commands/log_graph_test.go)
- [go/cmd/dolt/commands/merge.go](go/cmd/dolt/commands/merge.go)
- [go/cmd/dolt/commands/read_tables.go](go/cmd/dolt/commands/read_tables.go)
- [go/cmd/dolt/commands/reset.go](go/cmd/dolt/commands/reset.go)
- [go/cmd/dolt/commands/stash.go](go/cmd/dolt/commands/stash.go)
- [go/cmd/dolt/commands/status.go](go/cmd/dolt/commands/status.go)
- [go/cmd/dolt/commands/utils.go](go/cmd/dolt/commands/utils.go)
- [go/libraries/doltcore/diff/table_deltas.go](go/libraries/doltcore/diff/table_deltas.go)
- [go/libraries/doltcore/doltdb/stash.go](go/libraries/doltcore/doltdb/stash.go)
- [go/libraries/doltcore/dtestutils/testcommands/multienv.go](go/libraries/doltcore/dtestutils/testcommands/multienv.go)
- [go/libraries/doltcore/env/actions/branch.go](go/libraries/doltcore/env/actions/branch.go)
- [go/libraries/doltcore/env/actions/checkout.go](go/libraries/doltcore/env/actions/checkout.go)
- [go/libraries/doltcore/env/actions/commit.go](go/libraries/doltcore/env/actions/commit.go)
- [go/libraries/doltcore/env/actions/commitwalk/commitwalk.go](go/libraries/doltcore/env/actions/commitwalk/commitwalk.go)
- [go/libraries/doltcore/env/actions/commitwalk/commitwalk_test.go](go/libraries/doltcore/env/actions/commitwalk/commitwalk_test.go)
- [go/libraries/doltcore/env/actions/reset.go](go/libraries/doltcore/env/actions/reset.go)
- [go/libraries/doltcore/env/actions/staged.go](go/libraries/doltcore/env/actions/staged.go)
- [go/libraries/doltcore/env/environment.go](go/libraries/doltcore/env/environment.go)
- [go/libraries/doltcore/env/multi_repo_env.go](go/libraries/doltcore/env/multi_repo_env.go)
- [go/libraries/doltcore/env/multi_repo_env_test.go](go/libraries/doltcore/env/multi_repo_env_test.go)
- [go/libraries/doltcore/env/repo_state.go](go/libraries/doltcore/env/repo_state.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go](go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_checkout_helpers.go](go/libraries/doltcore/sqle/dprocedures/dolt_checkout_helpers.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_reset.go](go/libraries/doltcore/sqle/dprocedures/dolt_reset.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_stash.go](go/libraries/doltcore/sqle/dprocedures/dolt_stash.go)
- [go/libraries/doltcore/sqle/dtables/stashes_table.go](go/libraries/doltcore/sqle/dtables/stashes_table.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_stash.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_stash.go)
- [go/libraries/doltcore/sqle/logictest/dolt/doltharness.go](go/libraries/doltcore/sqle/logictest/dolt/doltharness.go)
- [go/libraries/doltcore/sqle/show_create_table.go](go/libraries/doltcore/sqle/show_create_table.go)
- [go/libraries/doltcore/sqle/testutil.go](go/libraries/doltcore/sqle/testutil.go)
- [integration-tests/bats/blame.bats](integration-tests/bats/blame.bats)
- [integration-tests/bats/branch.bats](integration-tests/bats/branch.bats)
- [integration-tests/bats/default-values.bats](integration-tests/bats/default-values.bats)
- [integration-tests/bats/diff.bats](integration-tests/bats/diff.bats)
- [integration-tests/bats/diff.json](integration-tests/bats/diff.json)
- [integration-tests/bats/filter-branch.bats](integration-tests/bats/filter-branch.bats)
- [integration-tests/bats/json-diff.bats](integration-tests/bats/json-diff.bats)
- [integration-tests/bats/log.bats](integration-tests/bats/log.bats)
- [integration-tests/bats/multiple-tables.bats](integration-tests/bats/multiple-tables.bats)
- [integration-tests/bats/reset.bats](integration-tests/bats/reset.bats)
- [integration-tests/bats/sql-add.bats](integration-tests/bats/sql-add.bats)
- [integration-tests/bats/sql-checkout.bats](integration-tests/bats/sql-checkout.bats)
- [integration-tests/bats/sql-commit.bats](integration-tests/bats/sql-commit.bats)
- [integration-tests/bats/sql-reset.bats](integration-tests/bats/sql-reset.bats)
- [integration-tests/bats/sql-status.bats](integration-tests/bats/sql-status.bats)
- [integration-tests/bats/stash.bats](integration-tests/bats/stash.bats)
- [integration-tests/bats/status.bats](integration-tests/bats/status.bats)
- [integration-tests/bats/tableplus.bats](integration-tests/bats/tableplus.bats)

</details>



This page documents Dolt's core version control commands, which provide Git-like version control functionality for database data. These commands manage branches, commits, working/staged changes, and enable inspection and navigation of commit history.

For SQL-based version control operations via stored procedures, see [Stored Procedures](3.6). For remote operations (clone, fetch, pull, push), see [Clone, Fetch, Pull, and Push](7.1).

## Command Architecture

Dolt's version control commands are implemented as CLI commands in `go/cmd/dolt/commands/` and delegate core logic to `go/libraries/doltcore/env/actions/` or directly to SQL stored procedures.

### Command Invocation Diagram
This diagram maps the natural language CLI commands to their primary code entry points and the underlying SQL procedures they invoke.

```mermaid
graph TB
    CLI["dolt CLI Command"]
    
    subgraph "Command Classes (go/cmd/dolt/commands/)"
        CommitCmd["CommitCmd"]
        MergeCmd["MergeCmd"]
        BranchCmd["BranchCmd"]
        CheckoutCmd["CheckoutCmd"]
        DiffCmd["DiffCmd"]
        LogCmd["LogCmd"]
        AddCmd["AddCmd"]
        ResetCmd["ResetCmd"]
        RevertCmd["RevertCmd"]
        StashCmd["StashCmd"]
        BlameCmd["BlameCmd"]
        StatusCommand["StatusCommand"]
    end

    subgraph "SQL Procedures & Functions (go/libraries/doltcore/sqle/dprocedures/)"
        P_Commit["dolt_commit()"]
        P_Merge["dolt_merge()"]
        P_Branch["dolt_branch()"]
        P_Checkout["dolt_checkout()"]
        P_Add["dolt_add()"]
        P_Reset["dolt_reset()"]
        P_Revert["dolt_revert()"]
        P_Stash["dolt_stash()"]
        F_Log["dolt_log()"]
        F_Status["dolt_status()"]
        F_Blame["dolt_blame_<tablename>()"]
    end

    CLI --> CommitCmd
    CLI --> MergeCmd
    CLI --> BranchCmd
    CLI --> CheckoutCmd
    CLI --> DiffCmd
    CLI --> LogCmd
    CLI --> AddCmd
    CLI --> ResetCmd
    CLI --> RevertCmd
    CLI --> StashCmd
    CLI --> BlameCmd
    CLI --> StatusCommand

    CommitCmd -- "Exec() calls" --> P_Commit
    MergeCmd -- "Exec() calls" --> P_Merge
    BranchCmd -- "Exec() calls" --> P_Branch
    CheckoutCmd -- "Exec() calls" --> P_Checkout
    AddCmd -- "Exec() calls" --> P_Add
    ResetCmd -- "Exec() calls" --> P_Reset
    RevertCmd -- "Exec() calls" --> P_Revert
    StashCmd -- "Exec() calls" --> P_Stash
    LogCmd -- "Exec() calls" --> F_Log
    StatusCommand -- "Exec() calls" --> F_Status
    BlameCmd -- "Exec() calls" --> F_Blame
    DiffCmd -- "Exec() calls" --> F_Log
```
Sources: [go/cmd/dolt/commands/commit.go:62-84](), [go/cmd/dolt/commands/merge.go:64-91](), [go/cmd/dolt/commands/branch.go:69-106](), [go/cmd/dolt/commands/diff.go:270-334](), [go/cmd/dolt/commands/log.go:93-95](), [go/cmd/dolt/commands/add.go:67-112](), [go/cmd/dolt/commands/reset.go:40-82](), [go/cmd/dolt/commands/stash.go:40-82](), [go/cmd/dolt/commands/blame.go:17-45](), [go/cmd/dolt/commands/status.go:57-110]()

## WorkingSet State Model

All version control commands operate on a `WorkingSet`, which maintains roots representing different states. The `DoltEnv` structure manages this state for the CLI.

```mermaid
graph LR
    subgraph "DoltEnv (go/libraries/doltcore/env/environment.go)"
        doltDB["*doltdb.DoltDB"]
        repoState["*env.RepoState"]
        config["*env.DoltCliConfig"]
    end

    subgraph "WorkingSet (go/libraries/doltcore/doltdb/workingset.go)"
        WorkingRoot["Working Root<br/>(Uncommitted changes)"]
        StagedRoot["Staged Root<br/>(Changes ready for commit)"]
        HeadRef["HEAD Ref<br/>(Current branch tip)"]
    end
    
    doltDB -- "Manages" --> WorkingRoot
    doltDB -- "Manages" --> StagedRoot
    doltDB -- "Manages" --> HeadRef

    HeadRef -. "points to" .-> CommitGraph["Commit Graph"]
    WorkingRoot -. "derived from" .-> CommitGraph
    StagedRoot -. "derived from" .-> CommitGraph
```
Sources: [go/libraries/doltcore/env/environment.go:82-105]()

## dolt add

Stages table changes from the working root to the staged root.

**Command Structure:** `AddCmd` in `go/cmd/dolt/commands/add.go`.
The `AddCmd` struct defines the command's behavior [go/cmd/dolt/commands/add.go:67-112]().

**Implementation Details:**
- The command parses arguments using `argparser.ArgParser` [go/cmd/dolt/commands/add.go:90-112]().
- It invokes the `DOLT_ADD` stored procedure via the `Queryist` [go/cmd/dolt/commands/add.go:160-227]().
- The core logic for staging tables is handled in `addTablesToStagedRoot` [go/cmd/dolt/commands/add.go:327-424](). This function uses `actions.StageTables` [go/libraries/doltcore/env/actions/staged.go:17-45]() to update the `StagedRoot`.

Sources: [go/cmd/dolt/commands/add.go:67-112](), [go/libraries/doltcore/env/actions/staged.go:17-45](), [go/cmd/dolt/commands/add.go:160-227](), [go/cmd/dolt/commands/add.go:327-424]()

## dolt commit

Records changes to the repository by creating a new commit object.

**Command Structure:** `CommitCmd` struct [go/cmd/dolt/commands/commit.go:62-84]().

**Commit Workflow:**
- **Argument Parsing:** `performCommit` [go/cmd/dolt/commands/commit.go:100-191]() parses command-line arguments.
- **Commit Message:** If not provided via `-m`, an editor is opened to get the commit message [go/cmd/dolt/commands/commit.go:130-150]().
- **SQL Procedure Call:** A SQL query is constructed to call the `DOLT_COMMIT` stored procedure [go/cmd/dolt/commands/commit.go:152-157](), which is then executed by the `Queryist` [go/cmd/dolt/commands/commit.go:163-167]().
- **Core Logic:** The `actions.GetCommitStaged` function [go/libraries/doltcore/env/actions/commit.go:77-191]() is responsible for creating the pending commit.
- **Validation:** The system checks for data conflicts [go/libraries/doltcore/env/actions/commit.go:143-149](), constraint violations [go/libraries/doltcore/env/actions/commit.go:150-156](), and schema conflicts [go/libraries/doltcore/env/actions/commit.go:158-163]() before committing.
- **Verification:** It runs commit verification tests if configured via the `dolt_commit_verification_groups` system variable [go/libraries/doltcore/env/actions/commit.go:51-75]().

| Flag | Description | Code Reference |
|---|---|---|
| `-m` | Commit message | [go/cmd/dolt/commands/commit.go:130]() |
| `--amend` | Amend previous commit | [go/cmd/dolt/commands/commit.go:133]() |
| `--author` | Override author | [go/libraries/doltcore/env/actions/commit.go:45]() |
| `--date` | Specify commit date | [go/cmd/dolt/commands/commit.go:56]() |
| `--allow-empty` | Allow empty commit | [go/libraries/doltcore/env/actions/commit.go:39]() |
| `--skip-empty` | Skip commit if no changes | [go/libraries/doltcore/env/actions/commit.go:40]() |
| `--force` | Force commit despite conflicts/violations | [go/libraries/doltcore/env/actions/commit.go:42]() |

Sources: [go/cmd/dolt/commands/commit.go:100-191](), [go/libraries/doltcore/env/actions/commit.go:35-191]()

## dolt checkout

Switches branches or restores tables.

**Command Structure:** `CheckoutCmd` in `go/cmd/dolt/commands/checkout.go` [go/cmd/dolt/commands/checkout.go:66]().

**Logic Flow:**
- The CLI command's `Exec` method calls the `doltCheckout` stored procedure [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:54-60]().
- The `doDoltCheckout` function [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:63-115]() handles argument parsing and determines the checkout type.
- If a new branch is requested (e.g., `dolt checkout -b <newbranch>`), it calls `checkoutNewBranch` [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:119-124]().
- For table restoration (e.g., `dolt checkout -- <table>`), it uses `checkoutTablesFromHead` [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:157-161]() or `checkoutTablesFromCommit` [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:195-199]().
- Branch switching logic is handled by `checkoutExistingBranchWithWorkingSetFallback` [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:180-185]().

Sources: [go/libraries/doltcore/sqle/dprocedures/dolt_checkout.go:54-238]()

## dolt branch

Manages branch lifecycle: list, create, or delete.

**Command Structure:** `BranchCmd` struct [go/cmd/dolt/commands/branch.go:69]().

**Implementation Details:**
- The `Exec` method [go/cmd/dolt/commands/branch.go:106-146]() dispatches to sub-functions based on flags.
- **Creation:** `createBranch` [go/cmd/dolt/commands/branch.go:142]() internally calls `actions.CopyBranchOnDB` [go/libraries/doltcore/env/actions/branch.go:93-128]().
- **Deletion:** `deleteBranches` [go/cmd/dolt/commands/branch.go:130]() internally calls `actions.DeleteBranch` [go/libraries/doltcore/env/actions/branch.go:146-166](). It validates if the branch is merged into its upstream or HEAD before deletion unless forced [go/libraries/doltcore/env/actions/branch.go:199-229]().
- **Renaming:** `moveBranch` [go/cmd/dolt/commands/branch.go:126]() internally calls `actions.RenameBranch` [go/libraries/doltcore/env/actions/branch.go:36-82]().
- **Listing:** `printBranches` [go/cmd/dolt/commands/branch.go:134]() retrieves branch information from the session and formatted output via `branchMeta` [go/cmd/dolt/commands/branch.go:148-156]().

Sources: [go/cmd/dolt/commands/branch.go:106-146](), [go/libraries/doltcore/env/actions/branch.go:36-184]()

## dolt merge

Incorporates changes from named commits into the current branch.

**Command Structure:** `MergeCmd` struct [go/cmd/dolt/commands/merge.go:64]().

**Merge Logic:**
- The `Exec` method [go/cmd/dolt/commands/merge.go:91-196]() validates arguments using `validateDoltMergeArgs` [go/cmd/dolt/commands/merge.go:199-210]().
- It invokes the `DOLT_MERGE` stored procedure by constructing and executing a SQL query [go/cmd/dolt/commands/merge.go:130-135]().
- It supports standard flags like `--squash`, `--no-ff`, and `--ff-only` [go/cmd/dolt/commands/merge.go:55-58]().
- Conflicts are detected during the procedure call; if `@@dolt_force_transaction_commit` is set, merges with conflicts are persisted to the working set [go/cmd/dolt/commands/merge.go:116-120]().

Sources: [go/cmd/dolt/commands/merge.go:91-196](), [go/libraries/doltcore/merge/merge.go:17-43]()

## dolt diff

Shows changes between commits, or between a commit and the working tree.

**Command Structure:** `DiffCmd` struct [go/cmd/dolt/commands/diff.go:270]().

**Diff Engine Space Mapping:**
This diagram associates diff concepts with the internal structures used to calculate and display them.

```mermaid
graph LR
    DiffCmd["DiffCmd (CLI)"]
    Queryist["cli.Queryist"]
    SQLContext["*sql.Context"]
    DoltDB["*doltdb.DoltDB"]
    TableDelta["diff.TableDelta"]
    DiffOutput["diff_output.go"]

    DiffCmd -- "Executes SQL query via" --> Queryist
    Queryist -- "Operates within" --> SQLContext
    SQLContext -- "Accesses" --> DoltDB
    DoltDB -- "Calculates diffs using" --> TableDelta
    TableDelta -- "Formatted by" --> DiffOutput
```
Sources: [go/cmd/dolt/commands/diff.go:64-91](), [go/libraries/doltcore/diff/table_deltas.go:17-45]()

**Diff Modes:**
- **Tabular:** Default human-readable table [go/cmd/dolt/commands/diff.go:60]().
- **SQL:** Generates SQL statements to transform data [go/cmd/dolt/commands/diff.go:61]().
- **JSON:** Machine-readable diff format [go/cmd/dolt/commands/diff.go:62]().
- **Display Modes:** Controls how modified rows are presented in tabular output: `row`, `line`, `in-place`, and `context` [go/cmd/dolt/commands/diff.go:91]().

Sources: [go/cmd/dolt/commands/diff.go:47-91](), [integration-tests/bats/diff.bats:75-147]()

## dolt log

Shows the commit history starting from the specified revision.

**Implementation:**
- The `LogCmd` struct defines the command [go/cmd/dolt/commands/log.go:66]().
- The `logWithLoggerFunc` method [go/cmd/dolt/commands/log.go:97-119]() constructs a SQL query against the `dolt_log()` table function [go/cmd/dolt/commands/log.go:198-208]().
- Revisions are collected and parsed via `collectRevisions` [go/cmd/dolt/commands/log.go:121-168]().
- Supports filtering by table names [go/cmd/dolt/commands/log.go:170-188]().

Sources: [go/cmd/dolt/commands/log.go:38-64](), [go/cmd/dolt/commands/log.go:97-119]()

## dolt status

Displays the state of the working set and staged changes.

**Implementation:**
- The `StatusCommand` struct defines the command [go/cmd/dolt/commands/status.go:57]().
- The `Exec` method queries the `dolt_status` system table to identify modified, added, and deleted tables [go/cmd/dolt/commands/status.go:91-110]().
- It identifies conflicts by checking for tables with data or schema conflicts [go/cmd/dolt/commands/status.go:150-180]().

Sources: [go/cmd/dolt/commands/status.go:57-110]()

## dolt reset

Resets the current HEAD, staged, and/or working roots.

**Implementation:**
- The `ResetCmd` struct defines the command [go/cmd/dolt/commands/reset.go:40]().
- It constructs and executes a SQL query to call the `dolt_reset` stored procedure [go/libraries/doltcore/sqle/dprocedures/dolt_reset.go:17-45]().
- **Hard Reset:** Resets working, staged, and HEAD to the specified commit [go/libraries/doltcore/env/actions/reset.go:32-93]().
- **Mixed Reset:** Updates HEAD and staged to the specified commit, leaving working changes intact [go/libraries/doltcore/env/actions/reset.go:95-156]().
- **Soft Reset:** Only updates the HEAD reference [go/libraries/doltcore/env/actions/reset.go:158-184]().

Sources: [go/cmd/dolt/commands/reset.go:40-82](), [go/libraries/doltcore/env/actions/reset.go:32-184]()

## dolt stash

Saves changes in the working set and staged root to a stash stack.

**Implementation:**
- The `StashCmd` struct defines the command [go/cmd/dolt/commands/stash.go:40]().
- Subcommands like `push`, `pop`, `apply`, `list`, `drop`, and `clear` are supported [go/cmd/dolt/commands/stash.go:40-82]().
- The internal implementation utilizes the `dolt_stash` stored procedure [go/libraries/doltcore/sqle/dprocedures/dolt_stash.go:17-45]().

Sources: [go/cmd/dolt/commands/stash.go:40-82](), [go/libraries/doltcore/sqle/dprocedures/dolt_stash.go:17-45]()

## dolt blame

Shows what revision and author last modified each row of a table.

**Implementation:**
- The `BlameCmd` struct defines the command [go/cmd/dolt/commands/blame.go:17]().
- It executes a SQL query against the `dolt_blame_<tablename>` system table to retrieve attribution metadata for each row [go/cmd/dolt/commands/blame.go:17-45]().

Sources: [go/cmd/dolt/commands/blame.go:17-45]()

---

# Page: SQL Commands

# SQL Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/cli/cli_context.go](go/cmd/dolt/cli/cli_context.go)
- [go/cmd/dolt/cli/credentials.go](go/cmd/dolt/cli/credentials.go)
- [go/cmd/dolt/commands/engine/sqlengine.go](go/cmd/dolt/commands/engine/sqlengine.go)
- [go/cmd/dolt/commands/profile.go](go/cmd/dolt/commands/profile.go)
- [go/cmd/dolt/commands/sql.go](go/cmd/dolt/commands/sql.go)
- [go/cmd/dolt/commands/sqlserver/queryist_utils.go](go/cmd/dolt/commands/sqlserver/queryist_utils.go)
- [go/cmd/dolt/commands/sqlserver/server.go](go/cmd/dolt/commands/sqlserver/server.go)
- [go/cmd/dolt/commands/sqlserver/sqlserver.go](go/cmd/dolt/commands/sqlserver/sqlserver.go)
- [go/cmd/dolt/commands/version.go](go/cmd/dolt/commands/version.go)
- [go/cmd/dolt/dolt.go](go/cmd/dolt/dolt.go)
- [go/libraries/doltcore/diff/diff.go](go/libraries/doltcore/diff/diff.go)
- [go/libraries/doltcore/doltdb/envvars.go](go/libraries/doltcore/doltdb/envvars.go)
- [go/libraries/doltcore/env/paths.go](go/libraries/doltcore/env/paths.go)
- [go/libraries/doltcore/env/paths_test.go](go/libraries/doltcore/env/paths_test.go)
- [go/libraries/doltcore/table/table_writer.go](go/libraries/doltcore/table/table_writer.go)
- [go/libraries/doltcore/table/typed/json/json_diff_writer.go](go/libraries/doltcore/table/typed/json/json_diff_writer.go)
- [go/libraries/doltcore/table/untyped/sqlexport/sql_diff_writer.go](go/libraries/doltcore/table/untyped/sqlexport/sql_diff_writer.go)
- [go/libraries/doltcore/table/untyped/tabular/fixedwidth_conflict_tablewriter.go](go/libraries/doltcore/table/untyped/tabular/fixedwidth_conflict_tablewriter.go)
- [go/libraries/doltcore/table/untyped/tabular/fixedwidth_diff_tablewriter.go](go/libraries/doltcore/table/untyped/tabular/fixedwidth_diff_tablewriter.go)
- [go/libraries/doltcore/table/untyped/tabular/fixedwidth_tablewriter.go](go/libraries/doltcore/table/untyped/tabular/fixedwidth_tablewriter.go)
- [go/libraries/doltcore/table/untyped/tabular/fixedwidth_tablewriter_test.go](go/libraries/doltcore/table/untyped/tabular/fixedwidth_tablewriter_test.go)
- [go/libraries/doltcore/table/untyped/tabular/stringwidth.go](go/libraries/doltcore/table/untyped/tabular/stringwidth.go)
- [go/libraries/utils/iohelp/read.go](go/libraries/utils/iohelp/read.go)
- [go/libraries/utils/iohelp/read_test.go](go/libraries/utils/iohelp/read_test.go)
- [go/libraries/utils/set/strset.go](go/libraries/utils/set/strset.go)
- [go/libraries/utils/set/strset_test.go](go/libraries/utils/set/strset_test.go)
- [integration-tests/bats/helper/common.bash](integration-tests/bats/helper/common.bash)
- [integration-tests/bats/helper/local-remote.bash](integration-tests/bats/helper/local-remote.bash)
- [integration-tests/bats/no-repo.bats](integration-tests/bats/no-repo.bats)
- [integration-tests/bats/profile.bats](integration-tests/bats/profile.bats)
- [integration-tests/bats/remotes-aws.bats](integration-tests/bats/remotes-aws.bats)
- [integration-tests/bats/remotes-file-system.bats](integration-tests/bats/remotes-file-system.bats)
- [integration-tests/bats/remotes-localbs.bats](integration-tests/bats/remotes-localbs.bats)
- [integration-tests/bats/show.bats](integration-tests/bats/show.bats)
- [integration-tests/bats/sql-local-remote.bats](integration-tests/bats/sql-local-remote.bats)

</details>



## Purpose and Scope

This document describes the `dolt sql` and `dolt sql-server` commands, which provide SQL interfaces to Dolt databases. These commands allow direct SQL query execution and server deployment, complementing the version control commands covered in [Core Version Control Commands](#6.1).

The `dolt sql` command executes SQL queries either interactively or in batch mode, while `dolt sql-server` starts a MySQL-compatible server. Both commands support connecting to local or remote Dolt databases and share common configuration patterns for database access, user authentication, and privilege management.

For information about SQL engine internals and query processing, see [SQL Engine](#3). For SQL-based version control operations using stored procedures like `DOLT_COMMIT()`, see [System Tables and Functions](#3.5).

---

## Command Architecture

### Command Dispatch and SQL Context

```mermaid
graph TB
    subgraph "CLI Entry Point"
        Main["main()<br/>dolt.go:225"]
        ArgParse["globalArgParser<br/>dolt.go:180"]
        SubCmd["Subcommand Selection<br/>dolt.go:548"]
    end
    
    subgraph "SQL Commands"
        SqlCmd["dolt sql<br/>commands.SqlCmd"]
        SqlServerCmd["dolt sql-server<br/>sqlserver.SqlServerCmd"]
    end
    
    subgraph "Context Building"
        BuildLateBinder["buildLateBinder()<br/>dolt.go:612"]
        CliCtx["cli.CliContext<br/>dolt.go:527"]
        QueryEngine["cliCtx.QueryEngine()<br/>cli/cli_context.go:124"]
    end
    
    subgraph "Execution Paths"
        LocalMode["Local Mode<br/>NewSqlEngine()<br/>engine/sqlengine.go:110"]
        RemoteMode["Remote Mode<br/>BuildConnectionStringQueryist<br/>sqlserver package"]
        ServerMode["Server Mode<br/>Serve()<br/>sqlserver/server.go:106"]
    end
    
    subgraph "SQL Execution"
        Queryist["cli.Queryist<br/>sql.Context"]
        SqlEngine["SqlEngine Struct<br/>engine/sqlengine.go:59"]
    end
    
    Main --> ArgParse
    ArgParse --> SubCmd
    SubCmd --> SqlCmd
    SubCmd --> SqlServerCmd
    
    SqlCmd --> BuildLateBinder
    BuildLateBinder --> CliCtx
    CliCtx --> QueryEngine
    
    QueryEngine --> LocalMode
    QueryEngine --> RemoteMode
    
    SqlServerCmd --> ServerMode
    
    LocalMode --> Queryist
    RemoteMode --> Queryist
    ServerMode --> SqlEngine
    
    Queryist --> SqlEngine
```

Sources: [go/cmd/dolt/dolt.go:225-568](), [go/cmd/dolt/dolt.go:612-767](), [go/cmd/dolt/commands/sql.go:119-134](), [go/cmd/dolt/commands/engine/sqlengine.go:59-65](), [go/cmd/dolt/cli/cli_context.go:124-149]()

The CLI dispatches to SQL commands through the main entry point, which parses global arguments and determines whether to execute queries locally, connect to a remote server, or start a new server. The `buildLateBinder` function [go/cmd/dolt/dolt.go:612-767]() makes this decision based on the presence of `--host` flag and local server detection.

---

## The `dolt sql` Command

### Single Query Execution

The `dolt sql` command executes SQL queries against Dolt databases. When invoked with the `-q` or `--query` flag, it executes a single query and exits [go/cmd/dolt/commands/sql.go:78-78]():

```bash
dolt sql -q "SELECT * FROM table"
dolt sql --query "CREATE TABLE test (id INT PRIMARY KEY)"
```

The command supports reading queries from multiple sources:
- Command line via `-q` flag: `dolt sql -q "SELECT 1"` [go/cmd/dolt/commands/sql.go:148-148]()
- Standard input: `dolt sql < queries.sql` [go/cmd/dolt/commands/sql.go:60-60]()
- File input via `-f` flag: `dolt sql -f script.sql` [go/cmd/dolt/commands/sql.go:156-156]()
- Interactive mode (see below)

### Interactive Shell Mode

When invoked without the `-q` flag, `dolt sql` enters an interactive shell [go/cmd/dolt/commands/sql.go:58-58]().

```mermaid
graph TB
    subgraph "Interactive Shell Implementation"
        ShellStart["dolt sql<br/>(no -q flag)"]
        InitSess["NewSqlEngine()<br/>engine/sqlengine.go:110"]
        Welcome["welcomeMsg<br/>sql.go:109"]
        Prompt["Readline Loop<br/>ishell/readline"]
        ExecStmt["SqlCmd.Exec()<br/>sql.go:193"]
        HandleSignal["InstallsSignalHandlers()<br/>sql.go:125"]
    end
    
    ShellStart --> InitSess
    InitSess --> Welcome
    Welcome --> Prompt
    Prompt --> ExecStmt
    ExecStmt --> Prompt
    HandleSignal -.->|Intercept Ctrl-C| ExecStmt
```

Sources: [go/cmd/dolt/commands/sql.go:109-112](), [go/cmd/dolt/commands/sql.go:125-130](), [go/cmd/dolt/commands/engine/sqlengine.go:110-114]()

The interactive shell provides:
- **Signal Handling**: The shell installs its own signal handlers so `Ctrl-C` cancels a running query without exiting the shell [go/cmd/dolt/commands/sql.go:125-127]().
- **Result Display**: Tables formatted for terminal width. Binary data is printed as hex by default in interactive mode [go/cmd/dolt/commands/sql.go:102-103]().
- **Multi-line Editing**: Statements must be terminated with `;` [go/cmd/dolt/commands/sql.go:110-110]().

### Batch Mode

The `-b` or `--batch` flag was historically used to enable more efficient processing for large SQL imports [go/cmd/dolt/commands/sql.go:154-154](). In modern Dolt versions, this flag is a no-op as the engine handles batching automatically via `LOAD DATA` or multi-row inserts.

---

## The `dolt sql-server` Command

### Server Startup and Configuration

The `dolt sql-server` command starts a MySQL-compatible server [go/cmd/dolt/commands/sqlserver/server.go:106-123]().

```mermaid
graph TB
    subgraph "sql-server Service Architecture"
        Serve["Serve()<br/>server.go:106"]
        Controller["svcs.Controller<br/>server.go:112"]
        
        subgraph "Registered Services"
            Validate["ValidateConfigStep<br/>server.go:129"]
            Logging["InitLogging<br/>server.go:138"]
            Failsafes["InitFailsafes<br/>server.go:189"]
            Heartbeat["HeartbeatService<br/>server.go:186"]
        end
    end
    
    Serve --> Controller
    Controller --> Validate
    Controller --> Logging
    Controller --> Failsafes
    Controller --> Heartbeat
```

Sources: [go/cmd/dolt/commands/sqlserver/server.go:106-123](), [go/cmd/dolt/commands/sqlserver/server.go:129-134](), [go/cmd/dolt/commands/sqlserver/server.go:138-183](), [go/cmd/dolt/commands/sqlserver/server.go:189-195]()

### Configuration Sources

Server configuration can come from three sources:

1. **Command-line flags**: e.g., `--host`, `--port`, `--loglevel` [go/cmd/dolt/commands/sqlserver/sqlserver.go:40-46]().
2. **YAML configuration file**: Via `--config <file>` [go/cmd/dolt/commands/sqlserver/sqlserver.go:48-48]().
3. **Default values**: Provided by `DefaultCommandLineServerConfig()` [go/cmd/dolt/commands/sqlserver/sqlserver.go:85-85]().

### Server Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Log Level** | trace, debug, info, warning, error, fatal | `dsess.DoltLogLevel` [go/cmd/dolt/commands/sqlserver/server.go:156-156]() |
| **Log Format** | `text` or `json` | `servercfg.LogFormat` [go/cmd/dolt/commands/sqlserver/server.go:145-147]() |
| **Read-Only Mode** | Disables database modification | `readonlyFlag` [go/cmd/dolt/commands/sqlserver/sqlserver.go:44-44]() |
| **Auto-GC** | Background garbage collection | `behavior.auto_gc_behavior.enabled` [go/cmd/dolt/commands/sqlserver/sqlserver.go:119-119]() |
| **Dolt Commit on SQL Commit** | SQL transaction commits automatically create a Dolt commit with a generated message | `behavior.dolt_transaction_commit` [go/cmd/dolt/commands/sqlserver/sqlserver.go:117-117]() |
| **Unix Socket** | Listen for connections on a Unix domain socket | `socketFlag` [go/cmd/dolt/commands/sqlserver/sqlserver.go:54-54]() |

Sources: [go/cmd/dolt/commands/sqlserver/server.go:145-147](), [go/cmd/dolt/commands/sqlserver/server.go:156-156](), [go/cmd/dolt/commands/sqlserver/sqlserver.go:44-44](), [go/cmd/dolt/commands/sqlserver/sqlserver.go:54-54](), [go/cmd/dolt/commands/sqlserver/sqlserver.go:117-117](), [go/cmd/dolt/commands/sqlserver/sqlserver.go:119-119]()

---

## Connection Options

### Detection of Local vs Remote

Dolt CLI determines the execution mode during command startup. When `dolt sql` is executed, it first checks if a SQL server is running locally. If a server is detected (e.g., by checking for `sql-server.info` file in the `.dolt` directory), the `dolt sql` command will attempt to connect to it as a client. Otherwise, it will start a local SQL engine instance directly. The `--host` and `--port` flags can explicitly direct `dolt sql` to connect to a remote server.

```mermaid
graph TB
    subgraph "Execution Mode Decision"
        Start["dolt sql"]
        HasHost{"--host set?"}
        LocalServerInfo{"sql-server.info<br/>exists in .dolt dir?"}
        
        Remote["Remote Mode<br/>Connect to Server"]
        Local["Local Mode<br/>Direct Engine Access"]
    end
    
    Start --> HasHost
    HasHost -->|Yes| Remote
    HasHost -->|No| LocalServerInfo
    LocalServerInfo -->|Yes| Remote
    LocalServerInfo -->|No| Local
```

Sources: [go/cmd/dolt/dolt.go:634-648](), [go/cmd/dolt/commands/sql.go:64-64](), [integration-tests/bats/sql-local-remote.bats:106-122]()

### User Authentication and Privilege Files

User authentication is managed through privilege files. The location is determined by:
1. `--privilege-file`: Explicit file path [go/cmd/dolt/commands/sql.go:89-89]().
2. `--doltcfg-dir`: Directory containing `privileges.db` [go/cmd/dolt/commands/sql.go:87-87]().
3. Default: `.doltcfg/privileges.db` [go/cmd/dolt/commands/sql.go:88-91]().

The `SqlEngine` is initialized with these paths to load user grants and branch control permissions [go/cmd/dolt/commands/engine/sqlengine.go:77-78]().

Sources: [go/cmd/dolt/commands/sql.go:87-91](), [go/cmd/dolt/commands/engine/sqlengine.go:77-78]()

---

## Output Formats

The `--result-format` (or `-r`) flag controls output formatting for query results [go/cmd/dolt/commands/sql.go:149-149]().

### Supported Formats

| Format | Flag Value | Description |
|--------|------------|-------------|
| **Tabular** | `tabular` | ASCII table (default for interactive) |
| **CSV** | `csv` | Comma-separated values |
| **JSON** | `json` | JSON array of objects |
| **Vertical** | `vertical` | One field per line (`\G` style) |
| **Parquet** | `parquet` | Apache Parquet format |

Sources: [go/cmd/dolt/commands/sql.go:149-149]()

---

## Multi-Database Support

Dolt supports serving multiple repositories from a single data directory.

- **`--data-dir`**: Specifies the directory where the server loads Dolt databases [go/cmd/dolt/commands/sql.go:85-85]().
- **`MultiRepoEnv`**: The server uses `env.MultiEnvForDirectory` to discover and load all Dolt repositories within the data directory [go/cmd/dolt/commands/sqlserver/server.go:197-202]().
- **Cross-Database Queries**: Users can query across repositories using the database name as a prefix: `SELECT * FROM db1.table1 JOIN db2.table2` [integration-tests/bats/sql-local-remote.bats:131-135]().

Sources: [go/cmd/dolt/commands/sql.go:85-85](), [go/cmd/dolt/commands/sqlserver/server.go:197-202](), [integration-tests/bats/sql-local-remote.bats:131-135]()

---

## Internal SQL Engine Integration

Dolt uses a specialized `SqlEngine` struct to wrap the Go-MySQL-Server engine and Dolt-specific session management.

```mermaid
graph LR
    subgraph "SqlEngine Structure"
        Engine["gms.Engine<br/>engine/sqlengine.go:63"]
        Provider["DoltDatabaseProvider<br/>engine/sqlengine.go:60"]
        SessFactory["sessionFactory<br/>engine/sqlengine.go:62"]
    end
    
    subgraph "Initialization"
        NewEngine["NewSqlEngine()<br/>engine/sqlengine.go:110"]
        CollectDBs["CollectDBs()<br/>engine/sqlengine.go:154"]
        ApplyRepl["ApplyReplicationConfig()<br/>engine/sqlengine.go:161"]
    end
    
    NewEngine --> CollectDBs
    CollectDBs --> ApplyRepl
    ApplyRepl --> Provider
    Provider --> Engine
```

Sources: [go/cmd/dolt/commands/engine/sqlengine.go:59-65](), [go/cmd/dolt/commands/engine/sqlengine.go:110-185]()

Key functions:
- **`NewSqlEngine`**: Orchestrates the setup of the provider, replication, cluster config, and the core GMS engine [go/cmd/dolt/commands/engine/sqlengine.go:110-185]().
- **`CollectDBs`**: Scans the environment for available Dolt databases [go/cmd/dolt/commands/engine/sqlengine.go:154-154]().
- **`ApplyReplicationConfig`**: Injects replication logic if configured [go/cmd/dolt/commands/engine/sqlengine.go:161-161]().

---

## Special Commands: `filter-branch`

The `dolt filter-branch` command is a specialized SQL-integrated tool that rewrites commit history by replaying commits and applying SQL queries to each root [go/cmd/dolt/dolt.go:80-80]().

- **Replay Logic**: It traverses history and applies changes via the SQL engine.
- **SQL Execution**: For each commit, it executes the provided SQL string against the `RootValue` of that commit to produce a new root.

Sources: [go/cmd/dolt/dolt.go:80-80]()

---

# Page: Configuration and Profiles

# Configuration and Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/cli/credentials.go](go/cmd/dolt/cli/credentials.go)
- [go/cmd/dolt/commands/config.go](go/cmd/dolt/commands/config.go)
- [go/cmd/dolt/commands/config_test.go](go/cmd/dolt/commands/config_test.go)
- [go/cmd/dolt/commands/credcmds/check.go](go/cmd/dolt/commands/credcmds/check.go)
- [go/cmd/dolt/commands/credcmds/import.go](go/cmd/dolt/commands/credcmds/import.go)
- [go/cmd/dolt/commands/login.go](go/cmd/dolt/commands/login.go)
- [go/cmd/dolt/commands/profile.go](go/cmd/dolt/commands/profile.go)
- [go/cmd/dolt/commands/version.go](go/cmd/dolt/commands/version.go)
- [go/libraries/doltcore/credentialhelper/credential_helper.go](go/libraries/doltcore/credentialhelper/credential_helper.go)
- [go/libraries/doltcore/credentialhelper/credential_helper_test.go](go/libraries/doltcore/credentialhelper/credential_helper_test.go)
- [go/libraries/doltcore/dbfactory/grpc.go](go/libraries/doltcore/dbfactory/grpc.go)
- [go/libraries/doltcore/dbfactory/grpcreresolve/balancer.go](go/libraries/doltcore/dbfactory/grpcreresolve/balancer.go)
- [go/libraries/doltcore/dbfactory/grpcreresolve/balancer_test.go](go/libraries/doltcore/dbfactory/grpcreresolve/balancer_test.go)
- [go/libraries/doltcore/doltdb/envvars.go](go/libraries/doltcore/doltdb/envvars.go)
- [go/libraries/doltcore/env/config.go](go/libraries/doltcore/env/config.go)
- [go/libraries/doltcore/env/config_test.go](go/libraries/doltcore/env/config_test.go)
- [go/libraries/doltcore/env/grpc_dial_provider.go](go/libraries/doltcore/env/grpc_dial_provider.go)
- [go/libraries/doltcore/env/grpc_dial_provider_test.go](go/libraries/doltcore/env/grpc_dial_provider_test.go)
- [go/libraries/doltcore/env/paths.go](go/libraries/doltcore/env/paths.go)
- [go/libraries/doltcore/env/paths_test.go](go/libraries/doltcore/env/paths_test.go)
- [go/libraries/doltcore/grpcendpoint/config.go](go/libraries/doltcore/grpcendpoint/config.go)
- [go/libraries/utils/config/config_hierarchy.go](go/libraries/utils/config/config_hierarchy.go)
- [go/libraries/utils/config/keys.go](go/libraries/utils/config/keys.go)
- [integration-tests/bats/config-home.bats](integration-tests/bats/config-home.bats)
- [integration-tests/bats/helper/common.bash](integration-tests/bats/helper/common.bash)
- [integration-tests/bats/helper/local-remote.bash](integration-tests/bats/helper/local-remote.bash)
- [integration-tests/bats/no-repo.bats](integration-tests/bats/no-repo.bats)
- [integration-tests/bats/profile.bats](integration-tests/bats/profile.bats)
- [integration-tests/bats/remotes-aws.bats](integration-tests/bats/remotes-aws.bats)
- [integration-tests/bats/remotes-file-system.bats](integration-tests/bats/remotes-file-system.bats)
- [integration-tests/bats/remotes-localbs.bats](integration-tests/bats/remotes-localbs.bats)
- [integration-tests/bats/show.bats](integration-tests/bats/show.bats)
- [integration-tests/bats/sql-local-remote.bats](integration-tests/bats/sql-local-remote.bats)

</details>



## Purpose and Scope

This page documents Dolt's configuration system and profile management, focusing on CLI usage and internal implementation. It covers:

- The `dolt config` command and the `ConfigHierarchy` implementation.
- Profile management via `dolt profile` and credential management via `dolt login`.
- Global vs. local configuration resolution.
- Environment variables affecting Dolt's behavior.
- The `dolt version` command and automated version check logic.

---

## Configuration System Architecture

Dolt's configuration system is built around a hierarchy where local settings override global settings. This is implemented via the `ConfigHierarchy` class in `go/libraries/utils/config/config_hierarchy.go` [go/libraries/utils/config/config_hierarchy.go]().

### Configuration Sources and Resolution

The CLI resolves configuration by searching through multiple layers. The resolution logic is encapsulated in `DoltCliConfig` [go/libraries/doltcore/env/config.go:68-73]().

| Source | File Path / Implementation | Priority |
|:---|:---|:---|
| **CLI Flags** | `argparser.ArgParseResults` | 1 (Highest) |
| **Env Vars** | `os.Getenv` | 2 |
| **Local Config** | `.dolt/config.json` | 3 |
| **Global Config** | `~/.dolt/config_global.json` | 4 (Lowest) |

### Code Entity Space: Configuration Resolution

The following diagram maps the natural language configuration concepts to the specific Go entities responsible for managing them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["'dolt config --global user.name'"]
        Hierarchy["Configuration Hierarchy"]
        ProfileData["Profile Settings"]
        RemoteCreds["Remote Credentials"]
    end

    subgraph "Code Entity Space"
        DoltEnv["env.DoltEnv"]
        CliConfig["env.DoltCliConfig"]
        CfgHier["config.ConfigHierarchy"]
        LoginCmd["commands.LoginCmd"]
        GRPCDial["env.GRPCDialProvider"]
    end

    UserCmd --> DoltEnv
    DoltEnv --> CliConfig
    CliConfig --> CfgHier
    Hierarchy --> CfgHier
    ProfileData --> CliConfig
    RemoteCreds --> LoginCmd
    RemoteCreds --> GRPCDial
```
**Sources:** [go/libraries/doltcore/env/config.go:68-120](), [go/cmd/dolt/commands/login.go:60-100](), [go/libraries/doltcore/env/grpc_dial_provider.go:66-84]()

---

## Configuration Files and Locations

### Global and Local Config
Dolt utilizes JSON-based configuration files managed by `config.FileConfig`.
- **Global:** Located at `$HOME/.dolt/config_global.json`. The path is retrieved via `getGlobalCfgPath` [go/libraries/doltcore/env/config.go:107-117]().
- **Local:** Located at `.dolt/config.json` within a repository. It is loaded only if the `.dolt` directory exists [go/libraries/doltcore/env/config.go:98-105]().

### The .doltcfg Directory
The `.doltcfg` directory (distinct from `.dolt`) is often used to manage server-wide metadata such as privileges and branch control files when running in `sql-server` mode. The location can be overridden via the `--doltcfg-dir` flag [go/cmd/dolt/commands/profile.go:50]().

**Sources:** [go/libraries/doltcore/env/config.go:30-65](), [go/cmd/dolt/commands/profile.go:50]()

---

## The dolt config Command

The `dolt config` command provides the interface to modify `DoltCliConfig`. It supports `add`, `set`, `list`, `get`, and `unset` operations [go/cmd/dolt/commands/config.go:30-38]().

### Supported Configuration Variables
Dolt supports several core variables that influence version control and remote behavior:
- `user.name` and `user.email`: Identity for commit objects [go/cmd/dolt/commands/config.go:62-64]().
- `core.editor`: The editor launched for commit messages [go/cmd/dolt/commands/config.go:50]().
- `push.autoSetupRemote`: Automatically sets upstream tracking on push [go/cmd/dolt/commands/config.go:72]().
- `remotesapi.credential_helper`: An external executable to provide headers for remote requests [go/cmd/dolt/commands/config.go:70]().

### Key Implementation Functions
- `LoadDoltCliConfig`: Initializes the `ConfigHierarchy` by loading local and global files [go/libraries/doltcore/env/config.go:95-120]().
- `GetNameAndEmail`: Helper to extract commit identity, returning errors if `user.name` or `user.email` are missing [go/libraries/doltcore/env/config.go:228-246]().

**Sources:** [go/cmd/dolt/commands/config.go:40-83](), [go/libraries/doltcore/env/config.go:95-246]()

---

## Profile Management

Dolt profiles allow users to save sets of CLI arguments (like `--user`, `--password`, `--use-db`) under a name and invoke them using `dolt --profile <name> <command>`.

### Profile Operations
- `dolt profile add <name>`: Encodes flags into the global config [go/cmd/dolt/commands/profile.go:118-168]().
- `dolt profile remove <name>`: Deletes the profile from the global config [go/cmd/dolt/commands/profile.go:170-200]().
- `default` profile: A special profile that alters behavior for all commands that do not specify a profile [go/cmd/dolt/commands/profile.go:59-60]().

### Code Entity Space: Profile Execution Flow

```mermaid
sequenceDiagram
    participant CLI as Dolt CLI (main)
    participant Prof as commands.ProfileCmd
    participant Env as env.DoltEnv
    participant CFG as config_global.json

    CLI->>Prof: Detect --profile <name>
    Prof->>Env: GetConfig(GlobalConfig)
    Env->>CFG: Read "profile" key
    CFG-->>Prof: JSON Profile Data
    Prof->>Prof: Decode & Inject Args
    Prof-->>CLI: Updated Arg List
    CLI->>CLI: Execute Command with Injected Flags
```
**Sources:** [go/cmd/dolt/commands/profile.go:97-116](), [integration-tests/bats/profile.bats:32-44]()

---

## Credential Management

Dolt handles remote authentication through a combination of the `dolt login` command and `GRPCDialProvider`.

### dolt login
The `login` command facilitates authentication with DoltHub or DoltLab. It can generate new credentials or use existing ones [go/cmd/dolt/commands/login.go:142-148]().
- **New Credentials:** `actions.NewCredsFile` creates a new keypair and saves it to the user's credentials directory [go/cmd/dolt/commands/login.go:164-166]().
- **Endpoints:** The command uses `auth-endpoint` and `login-url` which can be configured globally via `creds.add_url` [go/cmd/dolt/commands/login.go:106-123]().

### GRPCDialProvider
This component manages gRPC connections to remotes. It retrieves credentials from the environment or configuration:
- `getRPCCredsFromOSEnv`: Uses `DOLT_REMOTE_PASSWORD` for authentication [go/libraries/doltcore/env/grpc_dial_provider.go:202-217]().
- `getCredentialHelper`: Invokes the configured `remotesapi.credential_helper` to obtain dynamic headers [go/libraries/doltcore/env/grpc_dial_provider.go:168-179]().

**Sources:** [go/cmd/dolt/commands/login.go:48-92](), [go/libraries/doltcore/env/grpc_dial_provider.go:131-166]()

---

## Versioning and Updates

The `dolt version` command displays the binary version and checks for updates.

### Implementation Details
- **Feature Version:** The `--feature` flag displays the repository's feature version, read via `wr.GetFeatureVersion` [go/cmd/dolt/commands/version.go:122-142]().
- **Storage Format:** The `--verbose` flag displays the `NomsBinFormat` of the current repository [go/cmd/dolt/commands/version.go:113-120]().
- **Update Warning:** Dolt checks for new releases on GitHub. This is throttled to once per week using `version_check.txt` in the home directory [go/cmd/dolt/commands/version.go:147-170]().

### Update Check Logic
```mermaid
flowchart TD
    Start["dolt version"] --> PrintVer["Print dolt version X.Y.Z"]
    PrintVer --> CheckDisabled{"versioncheck.disabled == 'true'?"}
    CheckDisabled -->|Yes| End["Exit"]
    CheckDisabled -->|No| LoadCache["Load version_check.txt"]
    LoadCache --> TimeCheck{"Last Modified > 7 days?"}
    TimeCheck -->|Yes| Fetch["Fetch Latest Release from GitHub"]
    TimeCheck -->|No| Compare["Compare Current vs Latest"]
    Fetch --> Save["Save Latest to version_check.txt"]
    Save --> Compare
    Compare -->|Outdated| Warn["Print 'Warning: you are on an old version'"]
    Compare -->|Up-to-date| End
```
**Sources:** [go/cmd/dolt/commands/version.go:89-205](), [integration-tests/bats/no-repo.bats:122-186]()

---

## Environment Variables

Dolt behavior can be modified by several environment variables:

| Variable | Description |
|:---|:---|
| `DOLT_ROOT_PATH` | Changes the directory where Dolt looks for global configuration [integration-tests/bats/helper/common.bash:144]() |
| `DOLT_CLI_PASSWORD` | Provides a password for CLI operations to avoid interactive prompts [integration-tests/bats/helper/common.bash:85]() |
| `DOLT_SILENCE_USER_REQ_FOR_TESTING` | Skips the check for missing `user.name`/`user.email` in tests [integration-tests/bats/helper/common.bash:86]() |
| `DOLT_REMOTE_PASSWORD` | Used by `GRPCDialProvider` for remote authentication [go/libraries/doltcore/env/grpc_dial_provider.go:207-208]() |
| `DOLT_CONTEXT_VALIDATION_ENABLED` | Enables internal context validation checks [integration-tests/bats/helper/common.bash:9]() |

**Sources:** [integration-tests/bats/helper/common.bash:9-10](), [integration-tests/bats/helper/common.bash:85-86](), [go/libraries/doltcore/env/grpc_dial_provider.go:207-208]()

---

# Page: Data Import, Export, and Table Commands

# Data Import, Export, and Table Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/cnfcmds/cat.go](go/cmd/dolt/commands/cnfcmds/cat.go)
- [go/cmd/dolt/commands/cnfcmds/resolve.go](go/cmd/dolt/commands/cnfcmds/resolve.go)
- [go/cmd/dolt/commands/dump.go](go/cmd/dolt/commands/dump.go)
- [go/cmd/dolt/commands/ls.go](go/cmd/dolt/commands/ls.go)
- [go/cmd/dolt/commands/schcmds/export.go](go/cmd/dolt/commands/schcmds/export.go)
- [go/cmd/dolt/commands/schcmds/import.go](go/cmd/dolt/commands/schcmds/import.go)
- [go/cmd/dolt/commands/schcmds/show.go](go/cmd/dolt/commands/schcmds/show.go)
- [go/cmd/dolt/commands/tblcmds/cp.go](go/cmd/dolt/commands/tblcmds/cp.go)
- [go/cmd/dolt/commands/tblcmds/export.go](go/cmd/dolt/commands/tblcmds/export.go)
- [go/cmd/dolt/commands/tblcmds/import.go](go/cmd/dolt/commands/tblcmds/import.go)
- [go/cmd/dolt/commands/tblcmds/import_test.go](go/cmd/dolt/commands/tblcmds/import_test.go)
- [go/cmd/dolt/commands/tblcmds/mv.go](go/cmd/dolt/commands/tblcmds/mv.go)
- [go/cmd/dolt/commands/tblcmds/rm.go](go/cmd/dolt/commands/tblcmds/rm.go)
- [go/libraries/doltcore/doltdb/feature_version_test.go](go/libraries/doltcore/doltdb/feature_version_test.go)
- [go/libraries/doltcore/doltdb/gc_test.go](go/libraries/doltcore/doltdb/gc_test.go)
- [go/libraries/doltcore/env/actions/infer_schema.go](go/libraries/doltcore/env/actions/infer_schema.go)
- [go/libraries/doltcore/env/actions/infer_schema_test.go](go/libraries/doltcore/env/actions/infer_schema_test.go)
- [go/libraries/doltcore/merge/integration_test.go](go/libraries/doltcore/merge/integration_test.go)
- [go/libraries/doltcore/mvdata/data_loc.go](go/libraries/doltcore/mvdata/data_loc.go)
- [go/libraries/doltcore/mvdata/data_loc_test.go](go/libraries/doltcore/mvdata/data_loc_test.go)
- [go/libraries/doltcore/mvdata/data_mover.go](go/libraries/doltcore/mvdata/data_mover.go)
- [go/libraries/doltcore/mvdata/engine_table_reader.go](go/libraries/doltcore/mvdata/engine_table_reader.go)
- [go/libraries/doltcore/mvdata/engine_table_writer.go](go/libraries/doltcore/mvdata/engine_table_writer.go)
- [go/libraries/doltcore/mvdata/file_data_loc.go](go/libraries/doltcore/mvdata/file_data_loc.go)
- [go/libraries/doltcore/mvdata/pipeline.go](go/libraries/doltcore/mvdata/pipeline.go)
- [go/libraries/doltcore/mvdata/stream_data_loc.go](go/libraries/doltcore/mvdata/stream_data_loc.go)
- [go/libraries/doltcore/rebase/filter_branch_test.go](go/libraries/doltcore/rebase/filter_branch_test.go)
- [go/libraries/doltcore/schema/typeinfo/typeconverter.go](go/libraries/doltcore/schema/typeinfo/typeconverter.go)
- [go/libraries/doltcore/sqle/auto_gc.go](go/libraries/doltcore/sqle/auto_gc.go)
- [go/libraries/doltcore/sqle/auto_gc_test.go](go/libraries/doltcore/sqle/auto_gc_test.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_gc.go](go/libraries/doltcore/sqle/dprocedures/dolt_gc.go)
- [go/libraries/doltcore/sqle/dtables/schema_conflicts_table.go](go/libraries/doltcore/sqle/dtables/schema_conflicts_table.go)
- [go/libraries/doltcore/sqle/integration_test/database_revision_test.go](go/libraries/doltcore/sqle/integration_test/database_revision_test.go)
- [go/libraries/doltcore/sqle/integration_test/history_table_test.go](go/libraries/doltcore/sqle/integration_test/history_table_test.go)
- [go/libraries/doltcore/sqle/sqlfmt/row_fmt.go](go/libraries/doltcore/sqle/sqlfmt/row_fmt.go)
- [go/libraries/doltcore/sqle/sqlfmt/row_fmt_test.go](go/libraries/doltcore/sqle/sqlfmt/row_fmt_test.go)
- [go/libraries/doltcore/sqle/sqlfmt/schema_fmt.go](go/libraries/doltcore/sqle/sqlfmt/schema_fmt.go)
- [go/libraries/doltcore/table/typed/json/reader.go](go/libraries/doltcore/table/typed/json/reader.go)
- [go/libraries/doltcore/table/typed/json/reader_test.go](go/libraries/doltcore/table/typed/json/reader_test.go)
- [go/libraries/doltcore/table/typed/json/writer.go](go/libraries/doltcore/table/typed/json/writer.go)
- [go/libraries/doltcore/table/typed/parquet/reader.go](go/libraries/doltcore/table/typed/parquet/reader.go)
- [go/libraries/doltcore/table/typed/parquet/writer.go](go/libraries/doltcore/table/typed/parquet/writer.go)
- [go/libraries/doltcore/table/typed/parquet/writer_test.go](go/libraries/doltcore/table/typed/parquet/writer_test.go)
- [go/libraries/doltcore/table/untyped/csv/file_info.go](go/libraries/doltcore/table/untyped/csv/file_info.go)
- [go/libraries/doltcore/table/untyped/csv/file_info_test.go](go/libraries/doltcore/table/untyped/csv/file_info_test.go)
- [go/libraries/doltcore/table/untyped/csv/line.go](go/libraries/doltcore/table/untyped/csv/line.go)
- [go/libraries/doltcore/table/untyped/csv/line_test.go](go/libraries/doltcore/table/untyped/csv/line_test.go)
- [go/libraries/doltcore/table/untyped/csv/reader.go](go/libraries/doltcore/table/untyped/csv/reader.go)
- [go/libraries/doltcore/table/untyped/csv/reader_test.go](go/libraries/doltcore/table/untyped/csv/reader_test.go)
- [go/libraries/doltcore/table/untyped/csv/writer.go](go/libraries/doltcore/table/untyped/csv/writer.go)
- [go/libraries/doltcore/table/untyped/csv/writer_test.go](go/libraries/doltcore/table/untyped/csv/writer_test.go)
- [go/libraries/doltcore/table/untyped/sqlexport/batch_sqlwriter.go](go/libraries/doltcore/table/untyped/sqlexport/batch_sqlwriter.go)
- [go/libraries/doltcore/table/untyped/sqlexport/sqlwriter.go](go/libraries/doltcore/table/untyped/sqlexport/sqlwriter.go)
- [go/libraries/doltcore/table/untyped/sqlexport/sqlwriter_test.go](go/libraries/doltcore/table/untyped/sqlexport/sqlwriter_test.go)
- [go/libraries/doltcore/table/untyped/xlsx/marshaling.go](go/libraries/doltcore/table/untyped/xlsx/marshaling.go)
- [go/libraries/doltcore/table/untyped/xlsx/marshaling_test.go](go/libraries/doltcore/table/untyped/xlsx/marshaling_test.go)
- [go/libraries/doltcore/table/untyped/xlsx/reader.go](go/libraries/doltcore/table/untyped/xlsx/reader.go)
- [go/performance/microsysbench/sysbench_test.go](go/performance/microsysbench/sysbench_test.go)
- [go/store/types/value_store_test.go](go/store/types/value_store_test.go)
- [integration-tests/bats/README.md](integration-tests/bats/README.md)
- [integration-tests/bats/dump.bats](integration-tests/bats/dump.bats)
- [integration-tests/bats/export-tables.bats](integration-tests/bats/export-tables.bats)
- [integration-tests/bats/helper/escaped-characters.csv](integration-tests/bats/helper/escaped-characters.csv)
- [integration-tests/bats/import-append-tables.bats](integration-tests/bats/import-append-tables.bats)
- [integration-tests/bats/import-create-tables.bats](integration-tests/bats/import-create-tables.bats)
- [integration-tests/bats/import-replace-tables.bats](integration-tests/bats/import-replace-tables.bats)
- [integration-tests/bats/import-tables.bats](integration-tests/bats/import-tables.bats)
- [integration-tests/bats/import-update-tables.bats](integration-tests/bats/import-update-tables.bats)
- [integration-tests/bats/schema-import.bats](integration-tests/bats/schema-import.bats)
- [integration-tests/bats/sql-batch.bats](integration-tests/bats/sql-batch.bats)
- [integration-tests/bats/types.bats](integration-tests/bats/types.bats)

</details>



This page documents Dolt's capabilities for importing and exporting data, as well as managing table schemas and data through the command-line interface. It covers the `dolt table import/export`, `dolt dump`, and `dolt schema import/export` commands, detailing their functionality, supported data formats (CSV, JSON, Parquet, SQL), and underlying implementation.

## Architecture and Data Flow

Data movement in Dolt is centered around the `mvdata` package, which abstracts data sources and destinations. The system uses a pipeline architecture to read from a source, optionally map schemas, and write to a destination.

### Code Entity Mapping
The following diagram illustrates how CLI commands map to internal implementation entities.

**Data Movement Component Mapping**
```mermaid
graph TD
    subgraph "CLI Layer"
        IMPORT_CMD["dolt table import (tblcmds.ImportCmd)"]
        EXPORT_CMD["dolt table export (tblcmds.ExportCmd)"]
        DUMP_CMD["dolt dump (commands.DumpCmd)"]
        SCH_IMPORT_CMD["dolt schema import (schcmds.ImportCmd)"]
        SCH_EXPORT_CMD["dolt schema export (schcmds.ExportCmd)"]
    end

    subgraph "mvdata Orchestration"
        DL["mvdata.DataLocation"]
        DM["mvdata.DataMover"]
        PIPE["mvdata.Pipeline"]
        CSV_OPTS["mvdata.CsvOptions"]
        JSON_OPTS["mvdata.JSONOptions"]
        PARQUET_OPTS["mvdata.ParquetOptions"]
        ENGINE_WRITER["mvdata.SqlEngineTableWriter"]
    end

    subgraph "I/O Layer"
        CSV_R["csv.Reader"]
        CSV_W["csv.Writer"]
        JSON_R["json.Reader"]
        JSON_W["json.Writer"]
        PAR_R["parquet.Reader"]
        PAR_W["parquet.Writer"]
        SQL_W["sqlexport.SqlExportWriter"]
        BATCH_SQL_W["sqlexport.BatchSqlExportWriter"]
        XLSX_R["xlsx.Reader"]
    end

    IMPORT_CMD --> DL
    IMPORT_CMD --> CSV_OPTS
    IMPORT_CMD --> JSON_OPTS
    IMPORT_CMD --> PARQUET_OPTS
    IMPORT_CMD --> ENGINE_WRITER
    EXPORT_CMD --> DL
    DUMP_CMD --> DL
    DUMP_CMD --> SQL_W
    DUMP_CMD --> BATCH_SQL_W
    SCH_IMPORT_CMD --> DL
    SCH_IMPORT_CMD --> CSV_OPTS
    DL --> PIPE
    PIPE --> DM
    DM --> CSV_R
    DM --> CSV_W
    DM --> JSON_R
    DM --> JSON_W
    DM --> PAR_R
    DM --> PAR_W
    DM --> SQL_W
    DM --> BATCH_SQL_W
    DM --> XLSX_R
```
Sources: [go/libraries/doltcore/mvdata/data_mover.go:35-73](), [go/cmd/dolt/commands/tblcmds/import.go:102-130](), [go/cmd/dolt/commands/dump.go:79-109](), [go/libraries/doltcore/mvdata/engine_table_writer.go:54-71]()

## Data Import

The `dolt table import` command supports four primary operations:
1.  **Create (`-c`)**: Creates a new table. Requires a primary key specification via `--pk` or an external schema file. [go/cmd/dolt/commands/tblcmds/import.go:58]()
2.  **Update (`-u`)**: Updates existing rows based on primary key matches. [go/cmd/dolt/commands/tblcmds/import.go:59]()
3.  **Append (`-a`)**: Adds new rows. Fails on primary key collisions unless `--continue` is used. [go/cmd/dolt/commands/tblcmds/import.go:61]()
4.  **Replace (`-r`)**: Overwrites the data in an existing table while preserving the schema. [go/cmd/dolt/commands/tblcmds/import.go:60]()

The `dolt table import` command is implemented by the `tblcmds.ImportCmd` struct. It parses arguments using `argparser.ArgParser` and executes the import logic within its `Exec` method [go/cmd/dolt/commands/tblcmds/import.go:117-130]().

### Supported Formats
The `dolt table import` command supports various file formats, inferred from the file extension or explicitly specified using `--file-type` [go/cmd/dolt/commands/tblcmds/import.go:69]().
*   **CSV**: Comma Separated Values. Delimiter can be specified with `--delim` [go/cmd/dolt/commands/tblcmds/import.go:70]().
*   **JSON**: JSON format. The expected format is an object with a `"rows"` key containing an array of objects [go/cmd/dolt/commands/tblcmds/import.go:79-91]().
*   **JSONL**: JSON Lines, where each line is a JSON object representing a row [go/cmd/dolt/commands/tblcmds/import.go:93-100]().
*   **Parquet**: Columnar storage format.
*   **XLSX**: Excel spreadsheet format.

### Schema Inference and Mapping
When creating tables from files without a provided SQL schema, Dolt performs type inference.
*   **Implementation**: `mvdata.InferSchema` scans the input file via a `table.ReadCloser` to determine column types [go/libraries/doltcore/mvdata/data_mover.go:119-125]().
*   **Primary Keys**: For formats like JSON or Parquet, the user must provide a `.sql` schema file using `--schema` [go/cmd/dolt/commands/tblcmds/import.go:64]() or use the `--pk` flag [go/cmd/dolt/commands/tblcmds/import.go:68](). If no primary key is explicitly defined, the first column in the import file is used [go/cmd/dolt/commands/tblcmds/import.go:106-107]().
*   **Mapping**: A mapping file can be used to map fields between the file being imported and the destination table [go/cmd/dolt/commands/tblcmds/import.go:65]().

### SQL Engine Table Writer
Dolt uses `SqlEngineTableWriter` to import rows through the SQL engine, ensuring that constraints like Foreign Keys are validated during import [go/libraries/doltcore/mvdata/engine_table_writer.go:89-105]().
*   **Statistics**: It tracks `Additions`, `Modifications`, `SameVal` (no effect), and `Deletions` [go/libraries/doltcore/mvdata/engine_table_writer.go:37-43]().
*   **Foreign Keys**: Foreign key checks can be disabled using `--disable-fk-checks` [go/cmd/dolt/commands/tblcmds/import.go:73](), which executes `SET FOREIGN_KEY_CHECKS = 0` within the import session [go/libraries/doltcore/mvdata/engine_table_writer.go:118-123]().

### Data Flow for Import
```mermaid
sequenceDiagram
    participant CLI as "tblcmds.ImportCmd.Exec()"
    participant ENV as "env.DoltEnv"
    participant SQL_ENGINE as "sqle.Engine"
    participant MV_DATA as "mvdata.SqlEngineTableWriter"
    participant SCHEMA_INF as "mvdata.InferSchema"
    participant DOLT_DB as "doltdb.DoltDB"

    CLI->>ENV: GetWorkingWithVErr()
    CLI->>SQL_ENGINE: NewSqlEngineForEnv()
    alt CreateOp without --schema
        CLI->>SCHEMA_INF: InferSchema()
        SCHEMA_INF-->>CLI: inferredSchema
    end
    CLI->>MV_DATA: NewSqlEngineTableWriter()
    CLI->>MV_DATA: WriteRows(inputChannel)
    loop For each row in channel
        MV_DATA->>SQL_ENGINE: Execute Insert/Update Node
        SQL_ENGINE->>DOLT_DB: Write to Prolly Tree
    end
    MV_DATA-->>CLI: AppliedEditStats
    CLI->>MV_DATA: Commit()
    CLI-->>CLI: Print Results
```
Sources: [go/libraries/doltcore/mvdata/engine_table_writer.go:107-224](), [go/libraries/doltcore/mvdata/data_mover.go:119-168](), [go/cmd/dolt/commands/tblcmds/import.go:117-130]()

## Data Export and Dump

### Table Export
`dolt table export` writes a single table to a file or `stdout`. It is implemented by `tblcmds.ExportCmd`.
*   **Supported Formats**: CSV, JSON, JSONL, Parquet, SQL.
*   **SQL Export**: Utilizes `sqlexport.SqlExportWriter` to generate `INSERT` statements [go/libraries/doltcore/table/untyped/sqlexport/sqlwriter.go:111-116](). It can also include `DROP TABLE IF EXISTS` and `CREATE TABLE` statements [go/libraries/doltcore/table/untyped/sqlexport/sqlwriter.go:131-138]().

### Database Dump
The `dolt dump` command exports all non-system tables in the working set [go/cmd/dolt/commands/dump.go:127-130]().
*   **SQL Dump**: Generates a `.sql` file with `CREATE DATABASE`, `CREATE TABLE`, and `INSERT` statements [go/cmd/dolt/commands/dump.go:161-185]().
*   **Batching**: By default, it batches multiple rows into a single `INSERT` statement for performance [go/cmd/dolt/commands/dump.go:103]().
*   **Schema-Only**: The `--schema-only` flag allows exporting just the DDL [go/cmd/dolt/commands/dump.go:106]().
*   **Foreign Keys**: Dumps typically include `SET FOREIGN_KEY_CHECKS=0` and `SET UNIQUE_CHECKS=0` headers to facilitate loading [integration-tests/bats/dump.bats:66-72]().

### SQL Serialization Logic
The `sqlfmt` package handles conversion to SQL strings:
*   **Row to Insert**: `sqlfmt.SqlRowAsInsertStmt` creates a full `INSERT INTO ... VALUES (...)` string [go/libraries/doltcore/sqle/sqlfmt/row_fmt.go:157-176]().
*   **Row to Tuple**: `sqlfmt.SqlRowAsTupleString` generates just the `(val1, val2, ...)` part [go/libraries/doltcore/sqle/sqlfmt/row_fmt.go:187-220]().
*   **Diff to SQL**: `sqlfmt.GenerateDataDiffStatement` generates `INSERT`, `UPDATE`, or `DELETE` statements based on a `diff.ChangeType` [go/libraries/doltcore/sqle/sqlfmt/schema_fmt.go:32-59]().

Sources: [go/cmd/dolt/commands/dump.go:97-109](), [go/libraries/doltcore/table/untyped/sqlexport/sqlwriter.go:36-47](), [go/libraries/doltcore/sqle/sqlfmt/row_fmt.go:157-176]()

## Schema Import and Export

### Schema Import
`dolt schema import` updates table structures from SQL or data files without importing rows.
*   **Implementation**: `mvdata.SchAndTableNameFromFile` parses a `CREATE TABLE` statement from a file using `sqlutil.ParseCreateTableStatement` [go/libraries/doltcore/mvdata/data_mover.go:100-113]().

### Schema Export
`dolt schema export` outputs the DDL for a table.
*   **Patch Generation**: `sqlfmt.GenerateSqlPatchSchemaStatements` can generate the necessary `ALTER TABLE` statements to transition between two `TableDelta` states [go/libraries/doltcore/sqle/sqlfmt/schema_fmt.go:65-95]().

## Implementation Details

### AppliedEditStats
The `AppliedEditStats` struct tracks the outcome of row operations during import [go/libraries/doltcore/mvdata/engine_table_writer.go:37-43]():
*   `Additions`: New rows inserted.
*   `Modifications`: Existing rows updated with different values.
*   `SameVal`: Rows where the update had no effect (values matched).
*   `Deletions`: Rows removed.

### Formatting Utilities
*   **QuoteIdentifier**: Quotes SQL identifiers (like table/column names) using the session's schema formatter [go/libraries/doltcore/sqle/sqlfmt/row_fmt.go:40-43]().
*   **SqlColToStr**: Converts a specific SQL column value to its string representation [go/libraries/doltcore/sqle/sqlfmt/row_fmt.go:224-236]().

Sources: [go/libraries/doltcore/mvdata/engine_table_writer.go:37-43](), [go/libraries/doltcore/sqle/sqlfmt/row_fmt.go:40-43](), [go/libraries/doltcore/mvdata/data_mover.go:100-113]()

---

# Page: Remote Operations

# Remote Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/clone.go](go/cmd/dolt/commands/clone.go)
- [go/cmd/dolt/commands/fetch.go](go/cmd/dolt/commands/fetch.go)
- [go/cmd/dolt/commands/pull.go](go/cmd/dolt/commands/pull.go)
- [go/cmd/dolt/commands/push.go](go/cmd/dolt/commands/push.go)
- [go/cmd/dolt/commands/remote.go](go/cmd/dolt/commands/remote.go)
- [go/libraries/doltcore/env/actions/clone.go](go/libraries/doltcore/env/actions/clone.go)
- [go/libraries/doltcore/env/actions/remotes.go](go/libraries/doltcore/env/actions/remotes.go)
- [go/libraries/doltcore/env/remotes.go](go/libraries/doltcore/env/remotes.go)
- [go/libraries/doltcore/ref/branch_ref.go](go/libraries/doltcore/ref/branch_ref.go)
- [go/libraries/doltcore/ref/ref.go](go/libraries/doltcore/ref/ref.go)
- [go/libraries/doltcore/ref/ref_spec.go](go/libraries/doltcore/ref/ref_spec.go)
- [go/libraries/doltcore/ref/ref_spec_pattern.go](go/libraries/doltcore/ref/ref_spec_pattern.go)
- [go/libraries/doltcore/ref/ref_spec_pattern_test.go](go/libraries/doltcore/ref/ref_spec_pattern_test.go)
- [go/libraries/doltcore/ref/ref_spec_test.go](go/libraries/doltcore/ref/ref_spec_test.go)
- [go/libraries/doltcore/ref/ref_test.go](go/libraries/doltcore/ref/ref_test.go)
- [go/libraries/doltcore/ref/remote_ref.go](go/libraries/doltcore/ref/remote_ref.go)
- [go/libraries/doltcore/ref/workingset_ref.go](go/libraries/doltcore/ref/workingset_ref.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_fetch.go](go/libraries/doltcore/sqle/dprocedures/dolt_fetch.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_pull.go](go/libraries/doltcore/sqle/dprocedures/dolt_pull.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_push.go](go/libraries/doltcore/sqle/dprocedures/dolt_push.go)
- [go/store/chunks/tablefilestore.go](go/store/chunks/tablefilestore.go)
- [go/store/datas/pull/clone.go](go/store/datas/pull/clone.go)
- [integration-tests/bats/fetch.bats](integration-tests/bats/fetch.bats)
- [integration-tests/bats/pull.bats](integration-tests/bats/pull.bats)
- [integration-tests/bats/remotes.bats](integration-tests/bats/remotes.bats)
- [integration-tests/bats/sql-fetch.bats](integration-tests/bats/sql-fetch.bats)
- [integration-tests/bats/sql-pull.bats](integration-tests/bats/sql-pull.bats)
- [integration-tests/bats/sql-push.bats](integration-tests/bats/sql-push.bats)

</details>



Remote operations in Dolt enable users to collaborate and share database content through remote repositories. This page documents the key remote operations including managing remotes, cloning repositories, and synchronizing changes between repositories using fetch, pull, and push.

For details on synchronization commands, see [Clone, Fetch, Pull, and Push](#7.1). For information about storage backends and authentication, see [Remote Storage Types](#7.2).

## Remote Operations Overview

Dolt's remote operations enable collaboration and data synchronization across repositories. Remote operations include:

- **Clone**: Create a local copy of a remote repository.
- **Fetch**: Download objects and refs from a remote without merging.
- **Pull**: Fetch and merge changes from a remote into the current branch.
- **Push**: Upload local commits to a remote repository.
- **Remote Management**: Add, remove, and configure remote endpoints.

Remote operations in Dolt work at two levels:
1. **User Commands**: High-level CLI commands and SQL procedures that manipulate branches and commits.
2. **Storage Layer**: Low-level chunk transfer using gRPC for metadata and HTTP for bulk data.

**High-Level Remote Operation Flow**

```mermaid
flowchart TD
    subgraph "Local Environment"
        LocalDB["Local DoltDB"]
        WorkingSet["Working Set"]
        Staged["Staged Changes"]
    end
    
    subgraph "Remote Operations"
        Clone["dolt clone"]
        Fetch["dolt fetch"]
        Pull["dolt pull"]
        Push["dolt push"]
    end
    
    subgraph "Remote Environment"
        RemoteDB["Remote DoltDB"]
    end
    
    Clone -->|"actions.CloneRemote"| RemoteDB
    Clone -->|"actions.EnvForClone"| LocalDB
    
    Fetch -->|"dolt_fetch()"| RemoteDB
    Fetch -->|"Updates remote refs"| LocalDB
    
    Pull -->|"dolt_pull()"| RemoteDB
    Pull -->|"Merges into"| WorkingSet
    
    Push -->|"actions.Push"| RemoteDB
    Push -->|"Updates refs"| RemoteDB
    
    WorkingSet -->|"dolt add"| Staged
    Staged -->|"dolt commit"| LocalDB
```

Sources:
- [go/cmd/dolt/commands/clone.go:40-51]()
- [go/cmd/dolt/commands/pull.go:39-50]()
- [go/cmd/dolt/commands/push.go:41-57]()
- [go/cmd/dolt/commands/fetch.go:33-45]()
- [go/libraries/doltcore/env/actions/remotes.go:49-106]()

## Remote Storage Architecture

Dolt's remote operations are built on a chunk-based storage layer that separates metadata operations from bulk data transfer. This architecture minimizes server load and maximizes throughput for large data transfers.

### Synchronization Logic

The core synchronization logic is handled by the `Puller`, which manages the transfer of chunks between a source and sink `ChunkStore`.

- **Puller**: Orchestrates the transfer of data between repositories.
- **Clone Logic**: The `Clone` function [go/store/datas/pull/clone.go:37-61]() initiates a full data copy, verifying that the source is a `TableFileStore`.
- **Chunk Transfer**: `Push` operations use `PullChunks` [go/libraries/doltcore/env/actions/remotes.go:71-71]() to move data from the local `srcDB` to the destination `destDB`.

**Data Transfer Component Architecture**

```mermaid
graph TD
    CLI["CLI Commands<br/>(clone, fetch, push)"]
    Actions["actions.Push / actions.FetchRefSpecs"]
    DoltDB["doltdb.DoltDB"]
    TFS["chunks.TableFileStore"]
    Remote["env.Remote"]

    CLI --> Actions
    Actions --> DoltDB
    DoltDB --> TFS
    Actions --> Remote
    Remote -->|"GetRemoteDB()"| DoltDB
```

Sources:
- [go/store/datas/pull/clone.go:37-61]()
- [go/libraries/doltcore/env/actions/remotes.go:49-79]()
- [go/libraries/doltcore/env/remotes.go:105-122]()

### Network Resilience

Dolt includes mechanisms for handling network issues during remote operations. During cloning, `clone` [go/store/datas/pull/clone.go:98-212]() handles concurrent table file downloads (limited to 3) and reports progress through `TableFileEvent` [go/store/datas/pull/clone.go:73-77]().

Sources:
- [go/store/datas/pull/clone.go:96-98]()
- [go/store/datas/pull/clone.go:73-77]()

## Managing Remotes

Remotes are references to external Dolt repositories. They are defined by a `Remote` struct [go/libraries/doltcore/env/remotes.go:79-84]().

### Adding and Removing Remotes
Remotes are managed via the `dolt remote` command [go/cmd/dolt/commands/remote.go:77-87](). The `Remote` object contains the name, URL, and fetch specifications used to map remote branches to local tracking branches [go/libraries/doltcore/env/remotes.go:86-88]().

### Remote URLs
The URL parameter supports schemes for `http`, `https`, `aws`, `gs`, and `file` [go/cmd/dolt/commands/remote.go:46-58](). Local filesystem remotes use the `file://` scheme [integration-tests/bats/remotes.bats:36-36]().

Sources:
- [go/cmd/dolt/commands/remote.go:39-68]()
- [go/libraries/doltcore/env/remotes.go:79-88]()
- [integration-tests/bats/remotes.bats:209-233]()

## Synchronization Operations

### Cloning
Cloning initializes a new database and pulls all data from a remote [go/cmd/dolt/commands/clone.go:40-47](). It uses `actions.EnvForClone` to prepare the local environment [go/libraries/doltcore/env/actions/clone.go:62-105]() and `actions.CloneRemote` to perform the data transfer [go/libraries/doltcore/env/actions/clone.go:179-183]().

### Fetching and Pulling
`fetch` downloads objects and updates remote tracking branches (e.g., `refs/remotes/origin/main`) [go/cmd/dolt/commands/fetch.go:33-40](). `pull` performs a fetch and then merges the result into the current branch [go/cmd/dolt/commands/pull.go:41-46](). The CLI implementation uses `constructInterpolatedDoltPullQuery` [go/cmd/dolt/commands/pull.go:140-143]() to execute the operation via SQL.

### Pushing
`push` uploads local commits to a remote. The `Push` function [go/libraries/doltcore/env/actions/remotes.go:54-106]() checks if a fast-forward is possible before calling `PullChunks` to transfer the data to the destination.

For details, see [Clone, Fetch, Pull, and Push](#7.1).

Sources:
- [go/cmd/dolt/commands/clone.go:111-200]()
- [go/cmd/dolt/commands/fetch.go:33-45]()
- [go/cmd/dolt/commands/pull.go:41-50]()
- [go/libraries/doltcore/env/actions/remotes.go:54-106]()

## SQL Interface

Dolt exposes remote operations through SQL stored procedures, allowing version control actions to be performed over standard database connections.

| SQL Procedure | Description |
|---------------|-------------|
| `dolt_push` | Pushes changes to a remote [go/cmd/dolt/commands/push.go:150-183]() |
| `dolt_pull` | Pulls changes from a remote [go/libraries/doltcore/sqle/dprocedures/dolt_pull.go:60-70]() |
| `dolt_fetch` | Fetches changes from a remote [go/cmd/dolt/commands/fetch.go:134-159]() |
| `dolt_remote` | Manages remote configurations [go/cmd/dolt/commands/remote.go:128-131]() |

Sources:
- [go/cmd/dolt/commands/push.go:150-183]()
- [go/libraries/doltcore/sqle/dprocedures/dolt_pull.go:60-70]()
- [go/cmd/dolt/commands/fetch.go:134-159]()
- [integration-tests/bats/remotes.bats:162-166]()

---

# Page: Clone, Fetch, Pull, and Push

# Clone, Fetch, Pull, and Push

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/clone.go](go/cmd/dolt/commands/clone.go)
- [go/cmd/dolt/commands/fetch.go](go/cmd/dolt/commands/fetch.go)
- [go/cmd/dolt/commands/pull.go](go/cmd/dolt/commands/pull.go)
- [go/cmd/dolt/commands/push.go](go/cmd/dolt/commands/push.go)
- [go/cmd/dolt/commands/read_tables_test.go](go/cmd/dolt/commands/read_tables_test.go)
- [go/cmd/dolt/commands/remote.go](go/cmd/dolt/commands/remote.go)
- [go/cmd/dolt/commands/remote_test.go](go/cmd/dolt/commands/remote_test.go)
- [go/cmd/dolt/commands/transfer.go](go/cmd/dolt/commands/transfer.go)
- [go/libraries/doltcore/dbfactory/git_remote.go](go/libraries/doltcore/dbfactory/git_remote.go)
- [go/libraries/doltcore/dbfactory/git_remote_test.go](go/libraries/doltcore/dbfactory/git_remote_test.go)
- [go/libraries/doltcore/dbfactory/ssh.go](go/libraries/doltcore/dbfactory/ssh.go)
- [go/libraries/doltcore/dbfactory/ssh_test.go](go/libraries/doltcore/dbfactory/ssh_test.go)
- [go/libraries/doltcore/env/actions/clone.go](go/libraries/doltcore/env/actions/clone.go)
- [go/libraries/doltcore/env/actions/remotes.go](go/libraries/doltcore/env/actions/remotes.go)
- [go/libraries/doltcore/env/git_remote_url.go](go/libraries/doltcore/env/git_remote_url.go)
- [go/libraries/doltcore/env/git_remote_url_test.go](go/libraries/doltcore/env/git_remote_url_test.go)
- [go/libraries/doltcore/env/remotes.go](go/libraries/doltcore/env/remotes.go)
- [go/libraries/doltcore/remotesrv/dbcache.go](go/libraries/doltcore/remotesrv/dbcache.go)
- [go/libraries/doltcore/remotesrv/grpc.go](go/libraries/doltcore/remotesrv/grpc.go)
- [go/libraries/doltcore/remotesrv/http.go](go/libraries/doltcore/remotesrv/http.go)
- [go/libraries/doltcore/remotesrv/interceptors.go](go/libraries/doltcore/remotesrv/interceptors.go)
- [go/libraries/doltcore/remotesrv/server.go](go/libraries/doltcore/remotesrv/server.go)
- [go/libraries/doltcore/remotestorage/error.go](go/libraries/doltcore/remotestorage/error.go)
- [go/libraries/doltcore/remotestorage/retry.go](go/libraries/doltcore/remotestorage/retry.go)
- [go/libraries/doltcore/remotestorage/retrying_interceptor.go](go/libraries/doltcore/remotestorage/retrying_interceptor.go)
- [go/libraries/doltcore/remotestorage/stats.go](go/libraries/doltcore/remotestorage/stats.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_clone.go](go/libraries/doltcore/sqle/dprocedures/dolt_clone.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_fetch.go](go/libraries/doltcore/sqle/dprocedures/dolt_fetch.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_pull.go](go/libraries/doltcore/sqle/dprocedures/dolt_pull.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_push.go](go/libraries/doltcore/sqle/dprocedures/dolt_push.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_remote.go](go/libraries/doltcore/sqle/dprocedures/dolt_remote.go)
- [go/libraries/doltcore/sqle/remotesrv.go](go/libraries/doltcore/sqle/remotesrv.go)
- [go/libraries/utils/gitauth/cmd_unix.go](go/libraries/utils/gitauth/cmd_unix.go)
- [go/libraries/utils/gitauth/cmd_windows.go](go/libraries/utils/gitauth/cmd_windows.go)
- [go/libraries/utils/gitauth/normalize.go](go/libraries/utils/gitauth/normalize.go)
- [go/libraries/utils/gitauth/normalize_test.go](go/libraries/utils/gitauth/normalize_test.go)
- [go/store/blobstore/internal/git/runner.go](go/store/blobstore/internal/git/runner.go)
- [go/store/chunks/tablefilestore.go](go/store/chunks/tablefilestore.go)
- [go/store/datas/pull/clone.go](go/store/datas/pull/clone.go)
- [go/store/datas/pull/fetch_stats.go](go/store/datas/pull/fetch_stats.go)
- [go/store/datas/pull/pull_chunk_fetcher.go](go/store/datas/pull/pull_chunk_fetcher.go)
- [go/store/datas/pull/pull_chunk_fetcher_test.go](go/store/datas/pull/pull_chunk_fetcher_test.go)
- [go/store/datas/pull/pull_chunk_tracker.go](go/store/datas/pull/pull_chunk_tracker.go)
- [go/store/datas/pull/pull_chunk_tracker_test.go](go/store/datas/pull/pull_chunk_tracker_test.go)
- [go/store/datas/pull/puller.go](go/store/datas/pull/puller.go)
- [go/store/nbs/chunk_fetcher.go](go/store/nbs/chunk_fetcher.go)
- [go/utils/remotesrv/main.go](go/utils/remotesrv/main.go)
- [integration-tests/bats/helper/git-ssh-common.bash](integration-tests/bats/helper/git-ssh-common.bash)
- [integration-tests/bats/pull.bats](integration-tests/bats/pull.bats)
- [integration-tests/bats/remotes-git.bats](integration-tests/bats/remotes-git.bats)
- [integration-tests/bats/remotes-push-pull.bats](integration-tests/bats/remotes-push-pull.bats)
- [integration-tests/bats/remotes.bats](integration-tests/bats/remotes.bats)
- [integration-tests/bats/remotesrv.bats](integration-tests/bats/remotesrv.bats)
- [integration-tests/bats/sql-fetch.bats](integration-tests/bats/sql-fetch.bats)
- [integration-tests/bats/sql-pull.bats](integration-tests/bats/sql-pull.bats)
- [integration-tests/bats/sql-push.bats](integration-tests/bats/sql-push.bats)
- [integration-tests/bats/sql-remotes-git.bats](integration-tests/bats/sql-remotes-git.bats)
- [integration-tests/bats/sql-server-remotesrv.bats](integration-tests/bats/sql-server-remotesrv.bats)
- [integration-tests/bats/ssh-pid-leak.bats](integration-tests/bats/ssh-pid-leak.bats)
- [integration-tests/bats/ssh-transfer.bats](integration-tests/bats/ssh-transfer.bats)

</details>



This page describes Dolt's remote synchronization operations: cloning repositories, fetching updates from remotes, pulling and merging changes, and pushing local commits to remote repositories. These operations enable collaborative workflows similar to Git by synchronizing content-addressable storage (NBS) and reference pointers across network boundaries.

For information about configuring remotes themselves, see [Remote Storage Types](#7.2). For SQL-based replication features, see [Replication and Read Replicas](#3.7).

## Overview

Dolt provides four primary operations for synchronizing with remote repositories:

| Operation | Purpose | Equivalent Git Command |
|-----------|---------|----------------------|
| **Clone** | Create a local copy of a remote repository | `git clone` |
| **Fetch** | Download objects and refs from a remote without merging | `git fetch` |
| **Pull** | Fetch from a remote and merge into the current branch | `git pull` |
| **Push** | Upload local commits and refs to a remote | `git push` |

These operations are available both through the CLI (`dolt clone`, `dolt fetch`, `dolt pull`, `dolt push`) and SQL stored procedures (`dolt_clone()`, `dolt_fetch()`, `dolt_pull()`, `dolt_push()`).

### Synchronization Flow
The following diagram illustrates how data flows between the Natural Language space (CLI commands) and the Code Entity space (storage and refs).

```mermaid
graph TB
    subgraph "Natural Language Commands"
        [CloneCmd] -- "dolt clone" --> Clone["dolt clone"]
        [FetchCmd] -- "dolt fetch" --> Fetch["dolt fetch"]
        [PullCmd] -- "dolt pull" --> Pull["dolt pull"]
        [PushCmd] -- "dolt push" --> Push["dolt push"]
    end

    subgraph "Code Entity Space (Local)"
        LocalDB["*doltdb.DoltDB (Local)"]
        WorkingSet["*doltdb.WorkingSet"]
        LocalRefs["ref.BranchRef"]
        RemoteTrackingRefs["ref.RemoteRef"]
    end

    subgraph "Code Entity Space (Remote)"
        RemoteDB["*doltdb.DoltDB (Remote)"]
        RemoteHeads["Remote Branch Heads"]
    end

    Clone -->|"actions.CloneRemote()"| RemoteDB
    Clone -->|"actions.EnvForClone()"| LocalDB
    
    Fetch -->|"actions.FetchRefSpecs()"| RemoteDB
    Fetch -->|"Updates"| RemoteTrackingRefs
    
    Pull -->|"dprocedures.doDoltPull()"| Fetch
    Pull -->|"actions.Merge()"| LocalRefs
    
    Push -->|"actions.DoPush()"| RemoteDB
    Push -->|"actions.Push()"| LocalDB
    Push -->|"Update"| RemoteHeads
```
Sources: [go/cmd/dolt/commands/clone.go:40-51](), [go/cmd/dolt/commands/fetch.go:33-45](), [go/cmd/dolt/commands/pull.go:39-50](), [go/cmd/dolt/commands/push.go:41-57](), [go/libraries/doltcore/sqle/dprocedures/dolt_pull.go:73-82]()

## Clone Operation

Clone creates a complete copy of a remote repository, including all branches, tags, and history.

### CLI Command Structure

```bash
dolt clone [options] <remote-url> [<directory>]
```

**Key Options:**
- `--remote <name>` - Name for the remote (default: `origin`) [go/cmd/dolt/commands/clone.go:112]()
- `--branch <branch>` or `-b <branch>` - Clone a specific branch [go/cmd/dolt/commands/clone.go:113]()
- `--depth <n>` - Create a shallow clone with limited history [go/cmd/dolt/commands/clone.go:161]()
- `--single-branch` - Clone only one branch [go/cmd/dolt/commands/clone.go:114]()

### Clone Architecture

The clone process involves initializing a new environment and then pulling data.

```mermaid
graph TB
    subgraph "CLI Layer"
        CloneCmd["CloneCmd.Exec()"]
    end
    
    subgraph "Action Layer"
        CloneRemote["actions.CloneRemote()"]
        EnvForClone["actions.EnvForClone()"]
    end
    
    subgraph "Data Transfer"
        SrcDB["*doltdb.DoltDB (Remote)"]
        DestDB["*doltdb.DoltDB (Local)"]
        PullChunks["DoltDB.PullChunks()"]
    end
    
    subgraph "Storage Layer"
        TableFileStore["chunks.TableFileStore"]
        NBS["nbs.NBSCompressedChunkStore"]
    end
    
    CloneCmd -->|"1. Setup Env"| EnvForClone
    EnvForClone -->|"2. Execute"| CloneRemote
    
    CloneRemote -->|"Chunk Request"| SrcDB
    SrcDB -->|"Transfer"| PullChunks
    PullChunks -->|"Write"| TableFileStore
```
Sources: [go/cmd/dolt/commands/clone.go:111-182](), [go/libraries/doltcore/env/actions/clone.go:62-105](), [go/libraries/doltcore/env/actions/clone.go:179-182]()

### Full Clone vs Shallow Clone

**Full Clone** (default):
- Creates a complete local copy with all history.
- Progress is reported via `pull.TableFileEvent` channel in `clonePrint()` [go/libraries/doltcore/env/actions/clone.go:107-168]().

**Shallow Clone** (when `--depth` is specified):
- Fetches only the specified depth of commit history [go/cmd/dolt/commands/clone.go:161-164]().
- Uses `ghost chunks` to represent commits beyond the depth limit. Requesting these during subsequent operations returns `nbs.ErrGhostChunkRequested` [go/libraries/doltcore/env/actions/remotes.go:73-75]().

## Fetch Operation

Fetch downloads commits, branches, and tags from a remote without modifying the working set. It updates remote-tracking branches (`refs/remotes/<remote>/*`).

### Fetch Workflow
The `dolt fetch` command is primarily a wrapper around the `dolt_fetch()` SQL stored procedure [go/cmd/dolt/commands/fetch.go:132-159]().

```mermaid
sequenceDiagram
    participant CLI as dolt fetch
    participant Proc as dprocedures.DoltFetch
    participant Actions as actions.FetchRefSpecs
    participant Remote as Remote DoltDB
    participant Puller as pull.Puller
    
    CLI->>Proc: call dolt_fetch(...)
    Proc->>Actions: FetchRefSpecs()
    Actions->>Remote: GetHeadRefs()
    Remote-->>Actions: List of branches
    Actions->>Puller: NewPuller(hashes)
    Puller->>Remote: PullChunks()
    Remote-->>Puller: Chunk Data
    Actions->>Actions: Update remote tracking refs
```
Sources: [go/libraries/doltcore/env/actions/remotes.go:197-198](), [go/libraries/doltcore/sqle/dprocedures/dolt_fetch.go:28-35](), [go/store/datas/pull/puller.go:66-149]()

### Pruning
The `--prune` flag allows removing remote-tracking refs that no longer exist on the remote. This is handled by passing the prune mode to `FetchRefSpecs` [go/cmd/dolt/commands/fetch.go:138-140](), [go/libraries/doltcore/sqle/dprocedures/dolt_pull.go:194-198]().

## Pull Operation

Pull combines fetch with merge - it downloads changes from a remote and integrates them into the current branch.

### Pull Architecture
Dolt pull is implemented as a sequence of SQL operations to ensure consistency with the SQL engine's transaction model.

```mermaid
graph TB
    subgraph "CLI"
        PullCmd["PullCmd.Exec()"]
    end
    
    subgraph "SQL Engine"
        DoltPullProc["dprocedures.doDoltPull()"]
        DoltMergeProc["dprocedures.doltMerge()"]
    end
    
    subgraph "State Management"
        DSess["dsess.DSess"]
        WorkingSet["doltdb.WorkingSet"]
    end
    
    PullCmd -->|"SQL Call"| DoltPullProc
    DoltPullProc -->|"1. Fetch"| ActionsFetch["actions.FetchRefSpecs()"]
    DoltPullProc -->|"2. Integrate"| DoltMergeProc
    DoltMergeProc -->|"Update"| WorkingSet
```
Sources: [go/cmd/dolt/commands/pull.go:79-147](), [go/libraries/doltcore/sqle/dprocedures/dolt_pull.go:73-201]()

### Pull Behavior
- **Fast-forward**: If the local branch is behind the remote, the branch pointer is moved forward using `FastForwardWithWorkspaceCheck()` [go/libraries/doltcore/env/actions/remotes.go:95]().
- **Merge**: If branches have diverged, a three-way merge is performed.
- **Conflicts**: If conflicts occur, pull will persist them to the working set, requiring manual resolution [go/cmd/dolt/commands/pull.go:148-160]().

## Push Operation

Push uploads local commits to a remote repository and updates remote branch refs.

### Push Modes
Push supports two primary update modes defined in `ref.UpdateMode` [go/libraries/doltcore/env/actions/remotes.go:81-103]():

1.  **FastForwardOnly**: The default mode. Rejects the push if the remote has diverged from the local branch. Validated via `destDB.CanFastForward()` [go/libraries/doltcore/env/actions/remotes.go:56-64]().
2.  **ForceUpdate**: Overwrites the remote branch regardless of history. Triggered by the `--force` flag [go/libraries/doltcore/env/actions/remotes.go:82-87]().

### Data Flow in Push
```mermaid
sequenceDiagram
    participant Local as Local DoltDB
    participant Push as actions.Push()
    participant Remote as Remote DoltDB
    
    Push->>Remote: CanFastForward?
    Remote-->>Push: Yes/No
    Push->>Remote: PullChunks(srcDB, commitHash)
    Note over Local,Remote: Transfers missing chunks via NBS
    Push->>Remote: SetHeadAndWorkingSetToCommit() (if Force)
    Push->>Local: SetHeadToCommit(remoteRef)
```
Sources: [go/libraries/doltcore/env/actions/remotes.go:54-106](), [go/libraries/doltcore/env/actions/remotes.go:151-164]()

## The Remotesrv Server

`remotesrv` is a reference implementation of a Dolt remote server, providing a gRPC interface for chunk storage and reference management. It is used in integration tests to simulate remote operations [integration-tests/bats/remotes.bats:12](), [integration-tests/bats/sql-server-remotesrv.bats:46]().

### Key Components
- **RemoteChunkStore**: Implements `remotesapi.ChunkStoreServiceServer` [go/libraries/doltcore/remotesrv/grpc.go:48-68]().
- **DBCache**: Manages local filesystem databases being served [go/libraries/doltcore/remotesrv/dbcache.go:1-15]().
- **HTTP Handler**: Handles the actual chunk data upload/download via HTTP PUT/GET [go/libraries/doltcore/remotesrv/http.go:1-25]().

### Download/Upload Protocol
1.  **GetDownloadLocations**: Client requests locations for a set of chunk hashes [go/libraries/doltcore/remotesrv/grpc.go:165]().
2.  **Sealing**: The server "seals" URLs with tokens to authorize access [go/libraries/doltcore/remotesrv/grpc.go:218]().
3.  **Transfer**: Client performs HTTP operations directly against the returned URLs.

Sources: [go/libraries/doltcore/remotesrv/grpc.go:104-144](), [go/libraries/doltcore/remotesrv/grpc.go:165-231](), [go/utils/remotesrv/main.go:1-20]()

## Implementation Details

### Upstream Tracking
Tracking information is stored in the repository state. When `--set-upstream` is used, `DoPush` updates the branch configuration [go/libraries/doltcore/env/actions/remotes.go:132-143](). The `dolt checkout` command can automatically set up upstream tracking if a remote branch with a matching name exists and the `-b` flag is not used [integration-tests/bats/remotes.bats:50-52](). If multiple remotes have branches with matching names, it will fail [integration-tests/bats/remotes.bats:83-86]().

### Puller and Stats
The `pull.Puller` class is the core engine for moving chunks between databases [go/store/datas/pull/puller.go:48-62](). It uses `PullTableFileWriter` to buffer and write table files to the sink store [go/store/datas/pull/puller.go:115-122]().

```go
type Puller struct {
    waf           WalkAddrs
    srcChunkStore nbs.NBSCompressedChunkStore
    sinkDBCS      chunks.ChunkStore
    hashes        hash.HashSet
    wr            *PullTableFileWriter
    statsCh       chan Stats
}
```
Sources: [go/store/datas/pull/puller.go:48-62](), [go/store/datas/pull/puller.go:183-255]()

### SSH Transfer
Dolt supports SSH for remote operations, leveraging providers that implement `dbfactory.GRPCDialProvider`. This allows cloning, fetching, pulling, and pushing over SSH by establishing a gRPC tunnel. The SSH configuration is managed through the user's environment and config [go/libraries/doltcore/dbfactory/ssh.go:1-30]().

```mermaid
graph TD
    Client["Dolt Client (CLI/SQL)"]
    GRPCDialProvider["dbfactory.GRPCDialProvider"]
    SSHClient["SSH Client"]
    RemoteDoltDB["Remote DoltDB (via gRPC)"]

    Client -->|Requests Remote Op| GRPCDialProvider
    GRPCDialProvider -->|Establishes Connection| SSHClient
    SSHClient -->|Proxies gRPC Calls| RemoteDoltDB
```
Sources: [go/libraries/doltcore/dbfactory/ssh.go:1-50](), [go/libraries/doltcore/env/remotes.go:105-122]()

---

# Page: Remote Storage Types

# Remote Storage Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/gen/proto/dolt/services/remotesapi/v1alpha1/chunkstore.pb.go](go/gen/proto/dolt/services/remotesapi/v1alpha1/chunkstore.pb.go)
- [go/gen/proto/dolt/services/remotesapi/v1alpha1/credentials.pb.go](go/gen/proto/dolt/services/remotesapi/v1alpha1/credentials.pb.go)
- [go/gen/proto/dolt/services/replicationapi/v1alpha1/replication.pb.go](go/gen/proto/dolt/services/replicationapi/v1alpha1/replication.pb.go)
- [go/libraries/doltcore/dbfactory/aws.go](go/libraries/doltcore/dbfactory/aws.go)
- [go/libraries/doltcore/dbfactory/aws_test.go](go/libraries/doltcore/dbfactory/aws_test.go)
- [go/libraries/doltcore/dbfactory/factory.go](go/libraries/doltcore/dbfactory/factory.go)
- [go/libraries/doltcore/dbfactory/file.go](go/libraries/doltcore/dbfactory/file.go)
- [go/libraries/doltcore/dbfactory/gs.go](go/libraries/doltcore/dbfactory/gs.go)
- [go/libraries/doltcore/dbfactory/mem.go](go/libraries/doltcore/dbfactory/mem.go)
- [go/libraries/doltcore/dbfactory/testdata/alt_creds_file](go/libraries/doltcore/dbfactory/testdata/alt_creds_file)
- [go/libraries/doltcore/dbfactory/testdata/basic_config_file](go/libraries/doltcore/dbfactory/testdata/basic_config_file)
- [go/libraries/doltcore/dbfactory/testdata/basic_creds_file](go/libraries/doltcore/dbfactory/testdata/basic_creds_file)
- [go/libraries/doltcore/remotestorage/chunk_fetcher.go](go/libraries/doltcore/remotestorage/chunk_fetcher.go)
- [go/libraries/doltcore/remotestorage/internal/pool/pool.go](go/libraries/doltcore/remotestorage/internal/pool/pool.go)
- [go/libraries/doltcore/remotestorage/internal/pool/pool_test.go](go/libraries/doltcore/remotestorage/internal/pool/pool_test.go)
- [go/libraries/doltcore/remotestorage/internal/ranges/ranges.go](go/libraries/doltcore/remotestorage/internal/ranges/ranges.go)
- [go/libraries/doltcore/remotestorage/internal/ranges/ranges_test.go](go/libraries/doltcore/remotestorage/internal/ranges/ranges_test.go)
- [go/libraries/doltcore/remotestorage/internal/reliable/grpc_state_machine_struct.go](go/libraries/doltcore/remotestorage/internal/reliable/grpc_state_machine_struct.go)
- [go/libraries/doltcore/remotestorage/internal/reliable/http.go](go/libraries/doltcore/remotestorage/internal/reliable/http.go)
- [go/libraries/doltcore/remotestorage/internal/reliable/http_test.go](go/libraries/doltcore/remotestorage/internal/reliable/http_test.go)
- [go/libraries/doltcore/remotestorage/internal/reliable/timeout_controller.go](go/libraries/doltcore/remotestorage/internal/reliable/timeout_controller.go)
- [go/libraries/doltcore/remotestorage/internal/reliable/timeout_controller_test.go](go/libraries/doltcore/remotestorage/internal/reliable/timeout_controller_test.go)
- [go/store/blobstore/git_blobstore.go](go/store/blobstore/git_blobstore.go)
- [go/store/blobstore/git_blobstore_chunked_checkandput_test.go](go/store/blobstore/git_blobstore_chunked_checkandput_test.go)
- [go/store/blobstore/git_blobstore_chunked_get_test.go](go/store/blobstore/git_blobstore_chunked_get_test.go)
- [go/store/blobstore/git_blobstore_chunked_put_test.go](go/store/blobstore/git_blobstore_chunked_put_test.go)
- [go/store/blobstore/git_blobstore_helpers_test.go](go/store/blobstore/git_blobstore_helpers_test.go)
- [go/store/blobstore/git_blobstore_multipart_test.go](go/store/blobstore/git_blobstore_multipart_test.go)
- [go/store/blobstore/git_blobstore_test.go](go/store/blobstore/git_blobstore_test.go)
- [go/store/blobstore/git_refs.go](go/store/blobstore/git_refs.go)
- [go/store/blobstore/internal/git/api.go](go/store/blobstore/internal/git/api.go)
- [go/store/blobstore/internal/git/errors.go](go/store/blobstore/internal/git/errors.go)
- [go/store/blobstore/internal/git/impl.go](go/store/blobstore/internal/git/impl.go)
- [go/store/blobstore/internal/git/impl_test.go](go/store/blobstore/internal/git/impl_test.go)
- [go/store/nbs/benchmarks/main.go](go/store/nbs/benchmarks/main.go)
- [go/store/nbs/frag/main.go](go/store/nbs/frag/main.go)
- [go/store/nbs/git_blobstore_empty_remote_test.go](go/store/nbs/git_blobstore_empty_remote_test.go)
- [go/store/nbs/git_blobstore_read_smoke_test.go](go/store/nbs/git_blobstore_read_smoke_test.go)
- [go/store/nbs/single_blob_bs_persister.go](go/store/nbs/single_blob_bs_persister.go)
- [go/store/nbs/stats_test.go](go/store/nbs/stats_test.go)
- [go/store/spec/spec.go](go/store/spec/spec.go)
- [go/store/spec/spec_test.go](go/store/spec/spec_test.go)
- [go/store/testutils/gitrepo/gitrepo.go](go/store/testutils/gitrepo/gitrepo.go)
- [go/store/testutils/gitrepo/gitrepo_test.go](go/store/testutils/gitrepo/gitrepo_test.go)
- [go/utils/remotesrv/cscache.go](go/utils/remotesrv/cscache.go)
- [proto/dolt/services/remotesapi/v1alpha1/chunkstore.proto](proto/dolt/services/remotesapi/v1alpha1/chunkstore.proto)

</details>



This document describes the different types of remote storage backends supported by Dolt for synchronizing data between repositories. Remote storage types define where and how Dolt stores chunk data and manifests when pushing to or pulling from a remote repository.

For information about the operations performed on remotes (clone, fetch, pull, push), see [Clone, Fetch, Pull, and Push](#7.1).

---

## Overview of Supported Remote Types

Dolt supports multiple remote storage backends, each identified by a URL scheme. The following table summarizes the supported types:

| Remote Type | URL Scheme | Manifest Storage | Chunk Storage | Primary Use Case |
|-------------|------------|------------------|---------------|------------------|
| DoltHub/DoltLab | `http://`, `https://` | Remote API | Remote API | Hosted Dolt services |
| AWS S3 | `aws://[table]:[bucket]/[path]` | DynamoDB | S3 | Cloud storage on AWS |
| Google Cloud Storage | `gs://[bucket]/[path]` | Blobstore | GCS | Cloud storage on GCP |
| Local Filesystem | `file:///[path]` | Local manifest file | Local filesystem | Local or network-mounted storage |
| SSH Remote | `ssh://[user]@[host]:[port]/[path]` | Remote Dolt process | Remote Dolt process | Direct server-to-server transfer |
| Git Remote | `git+ssh://`, `https://` (Git) | Git repository | Git repository | Version control integration |

Sources: [go/store/spec/spec.go:153-167](), [go/libraries/doltcore/dbfactory/aws.go:136-164](), [go/libraries/doltcore/dbfactory/file.go:81-173]()

---

## Remote Type Architecture

```mermaid
graph TB
    subgraph "Remote URL"
        URL["url.URL"]
    end
    
    subgraph "DBFactory Selection"
        AWSF["AWSFactory"]
        GSF["GSFactory"]
        FileF["FileFactory"]
        SSHF["SSHRemoteFactory"]
        GitF["GitRemoteFactory"]
    end
    
    subgraph "Storage Implementation"
        AWSStore["nbs.NewAWSStore<br/>S3 + DynamoDB"]
        GCSStore["nbs.NewGCSStore<br/>GCSBlobstore"]
        LocalStore["nbs.NewLocalStore<br/>fsTablePersister"]
        SSHCS["remotestorage.DoltChunkStore<br/>via SMUX/gRPC"]
        GitStore["blobstore.GitBlobstore"]
    end
    
    URL --> AWSF
    URL --> GSF
    URL --> FileF
    URL --> SSHF
    URL --> GitF
    
    AWSF --> AWSStore
    GSF --> GCSStore
    FileF --> LocalStore
    SSHF --> SSHCS
    GitF --> GitStore
```

**Natural Language to Code Entity Space: Factory Dispatch**

Sources: [go/libraries/doltcore/dbfactory/aws.go:112-134](), [go/libraries/doltcore/dbfactory/file.go:81-173](), [go/libraries/doltcore/dbfactory/factory.go:27-44]()

---

## DoltHub and DoltLab Remotes

DoltHub and DoltLab remotes use HTTP/HTTPS with a gRPC-based API for chunk storage and retrieval. These are the primary hosted Dolt services.

### URL Format
```
http://hostname:port/organization/repository
https://hostname/organization/repository
```

### API Operations
The communication is defined by the `remotesapi.ChunkStoreServiceClient` gRPC interface [go/gen/proto/dolt/services/remotesapi/v1alpha1/chunkstore.pb.go:1936-1941](). It includes methods for repository metadata, chunk presence checks, and location negotiation.

Key RPCs:
- `GetRepoMetadata`: Returns NBF version and features like `FEATURE_STREAM_CHUNK_LOCATIONS` [go/gen/proto/dolt/services/remotesapi/v1alpha1/chunkstore.pb.go:122-130]().
- `StreamChunkLocations`: Preferred streaming method for locating chunks in table files [proto/dolt/services/remotesapi/v1alpha1/chunkstore.proto:41-45]().
- `Commit`: Updates the remote manifest with a new root hash [proto/dolt/services/remotesapi/v1alpha1/chunkstore.proto:55-55]().

### Pipelined Chunk Fetching
The `ChunkFetcher` struct [go/libraries/doltcore/remotestorage/chunk_fetcher.go:70-85]() manages high-performance downloads from remotes. It uses an `errgroup` to parallelize location retrieval and actual byte fetching. It implements range coalescing and hedging via `StreamingRangeDownload` [go/libraries/doltcore/remotestorage/internal/reliable/http.go:110-110]().

Sources: [go/gen/proto/dolt/services/remotesapi/v1alpha1/chunkstore.proto:23-62](), [go/libraries/doltcore/remotestorage/chunk_fetcher.go:97-154](), [go/libraries/doltcore/remotestorage/internal/reliable/http.go:72-86]()

---

## AWS S3 Remotes

AWS remotes use Amazon S3 for chunk storage and DynamoDB for manifest management.

### URL Format
```
aws://[dynamo-table]:[s3-bucket]/[database-name]
```

### Implementation
The `AWSFactory` creates an `nbs.NomsBlockStore` using `nbs.NewAWSStore` [go/libraries/doltcore/dbfactory/aws.go:163-163](). It requires:
1. **DynamoDB**: Stores the manifest (root hash and table file list).
2. **S3**: Stores the `.table` files.

### Authentication
AWS credentials can be sourced from multiple providers:
- **Role**: IAM role of the instance [go/store/spec/spec.go:87-88]().
- **Env**: `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` [go/store/spec/spec.go:90-91]().
- **File**: Credentials file (e.g., `~/.aws/credentials`) [go/store/spec/spec.go:93-94]().

Sources: [go/libraries/doltcore/dbfactory/aws.go:40-109](), [go/store/spec/spec.go:69-83]()

---

## SSH Remotes and Transfer Protocol

SSH remotes allow Dolt to synchronize data directly with another Dolt installation over SSH without requiring a dedicated server process like `remotesrv`.

### Architecture: The `transfer` Command
When a client connects via `ssh://`, Dolt spawns a remote process: `dolt transfer`.

```mermaid
sequenceDiagram
    participant Client as Dolt Client
    participant SSH as SSH Subprocess
    participant Server as dolt transfer (Remote)
    
    Client->>SSH: exec "dolt transfer"
    SSH->>Server: Start Process
    Note over Client,Server: SMUX Multiplexing over Stdin/Stdout
    Client->>Server: gRPC (ChunkStoreService)
    Client->>Server: HTTP (Table File GET/POST)
    Server->>Server: Access Local NBS
    Server-->>Client: Data Stream
```

**SSH Transfer Data Flow**

### Implementation Details
- **Multiplexing**: Uses `smux` to run gRPC and HTTP/2 over a single SSH pipe.
- **Protocol**: The `transfer` command starts an internal server that listens on a `smux.Listener`.
- **Authentication**: Relies on standard SSH keys and configuration.

Sources: [go/libraries/doltcore/dbfactory/ssh.go:146-177](), [go/libraries/doltcore/dbfactory/ssh.go:111-125]()

---

## Local Filesystem Remotes

Local remotes are used when the remote URL points to a path on the local disk or a mounted network drive.

### Implementation
The `FileFactory` handles `file://` URLs. It uses an in-process `singletons` cache to ensure that multiple references to the same local path share the same `datas.Database` instance [go/libraries/doltcore/dbfactory/file.go:159-172]().

### Chunk Journaling
Local stores can optionally use a `ChunkJournal`, which provides faster small-write performance by appending to a journal file before conjoining into larger `.table` files [go/libraries/doltcore/dbfactory/file.go:208-213]().

Sources: [go/libraries/doltcore/dbfactory/file.go:46-78](), [go/libraries/doltcore/dbfactory/file.go:181-215]()

---

## Git Remotes and Caching

Dolt can use a Git repository as a "Blobstore" to store its internal Noms chunks. This allows Dolt to leverage Git's distributed version control capabilities for its underlying data.

### GitBlobstore Implementation
The `GitBlobstore` struct [go/store/blobstore/git_blobstore.go:274-274]() is a `Blobstore` implementation backed by a Git repository's object database. It stores Dolt keys as paths within the tree of a specific Git ref (e.g., `refs/dolt/data`).

```mermaid
graph TD
    A[Dolt Database] --> B{Noms Chunks}
    B --> C[GitBlobstore]
    C --> D[Git Repository Object Database]
    D -- "Git Ref (e.g., refs/dolt/data)" --> E[Git Tree]
    E -- "Paths (keys)" --> F[Git Blobs (chunk data)]
```

**GitBlobstore Data Flow**

### Caching and Performance
- **Local Cache**: Dolt creates a local bare Git repository as an object cache for the remote to avoid redundant network transfers.
- **Immutable Cache**: Once a non-manifest key (a chunk/table file) is cached, it is treated as immutable and its mapping is not overwritten by later fetches [go/store/blobstore/git_blobstore.go:271-272]().
- **Multipart Uploads**: To handle Git's limitations on large blobs, `GitBlobstore` can split table files into multiple parts. The `chunkPartRef` and `chunkPartSlice` structs [go/store/blobstore/git_blobstore.go:42-51]() manage these parts.
- **Atomic Updates**: Manifest updates are performed via a Git commit and push workflow. The `writeMu` mutex [go/store/blobstore/git_blobstore.go:282-284]() serializes these operations.
- **Ref Naming**: The `GitBlobstore` uses a `remoteRef` (the actual ref on the remote Git repo), a `remoteTrackingRef` (a local ref tracking the remote's state), and a `localRef` (a local ref for writes) [go/store/blobstore/git_blobstore.go:276-281]().

Sources: [go/store/blobstore/git_blobstore.go:265-295](), [go/store/blobstore/git_blobstore_test.go:135-178](), [go/store/blobstore/internal/git/impl.go:31-39]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/markdown-templates/dep-bump.md](.github/markdown-templates/dep-bump.md)
- [.github/workflows/bump-dependency.yaml](.github/workflows/bump-dependency.yaml)
- [.github/workflows/cd-create-release-notes.yaml](.github/workflows/cd-create-release-notes.yaml)
- [.github/workflows/cd-push-docker-image.yaml](.github/workflows/cd-push-docker-image.yaml)
- [.github/workflows/cd-release.yaml](.github/workflows/cd-release.yaml)
- [.github/workflows/ci-bats-macos.yaml](.github/workflows/ci-bats-macos.yaml)
- [.github/workflows/ci-bats-unix-remote.yaml](.github/workflows/ci-bats-unix-remote.yaml)
- [.github/workflows/ci-bats-unix.yaml](.github/workflows/ci-bats-unix.yaml)
- [.github/workflows/ci-bats-windows.yaml](.github/workflows/ci-bats-windows.yaml)
- [.github/workflows/ci-binlog-tests.yaml](.github/workflows/ci-binlog-tests.yaml)
- [.github/workflows/ci-check-repo.yaml](.github/workflows/ci-check-repo.yaml)
- [.github/workflows/ci-compatibility-tests.yaml](.github/workflows/ci-compatibility-tests.yaml)
- [.github/workflows/ci-go-race-tests.yaml](.github/workflows/ci-go-race-tests.yaml)
- [.github/workflows/ci-go-tests.yaml](.github/workflows/ci-go-tests.yaml)
- [.github/workflows/ci-sql-server-integration-tests.yaml](.github/workflows/ci-sql-server-integration-tests.yaml)
- [.github/workflows/import-perf.yaml](.github/workflows/import-perf.yaml)
- [.github/workflows/merge-perf.yaml](.github/workflows/merge-perf.yaml)
- [.github/workflows/sysbench-perf.yaml](.github/workflows/sysbench-perf.yaml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/serverDockerfile](docker/serverDockerfile)
- [docker/serverREADME.md](docker/serverREADME.md)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_test_run.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_test_run.go)
- [go/libraries/doltcore/sqle/dtables/tests_table.go](go/libraries/doltcore/sqle/dtables/tests_table.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_test_table.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_test_table.go)
- [go/utils/prepr/prepr.sh](go/utils/prepr/prepr.sh)
- [integration-tests/bats/docker-entrypoint.bats](integration-tests/bats/docker-entrypoint.bats)
- [integration-tests/bats/dolt-test-run.bats](integration-tests/bats/dolt-test-run.bats)
- [integration-tests/bats/query-diff.bats](integration-tests/bats/query-diff.bats)
- [integration-tests/bats/sql-export.bats](integration-tests/bats/sql-export.bats)

</details>



This document provides an overview of Dolt's development workflows, testing infrastructure, and build processes. It covers how to set up a development environment, run tests, and understand the testing architecture that ensures Dolt's correctness as both a version-controlled database and a MySQL-compatible SQL engine.

For detailed information about specific testing frameworks and tools, see:
- Testing infrastructure and test harness details: [Testing Infrastructure](#8.1)
- Build system, dependencies, and CI/CD pipeline: [Build and CI/CD](#8.2)

## Development Environment Setup

Dolt is written in Go and requires Go 1.23 or later. The project uses Go modules for dependency management, with all dependencies declared in [go/go.mod:1-211]() and their cryptographic hashes in [go/go.sum:1-915]().

**Key Dependencies:**
- `github.com/dolthub/go-mysql-server` - The SQL engine that Dolt integrates with.
- `github.com/dolthub/vitess` - MySQL protocol and parsing libraries.
- Cloud storage SDKs for AWS S3, GCS, and Azure Blob Storage.
- Prometheus client for metrics.
- Various testing and development tools.

**Directory Structure for Testing:**
```
go/
├── cmd/dolt/                          # CLI entry points
├── libraries/doltcore/sqle/enginetest/ # GMS enginetest integration
└── libraries/doltcore/sqle/           # SQL engine implementation

integration-tests/
└── bats/                              # Shell-based integration tests
    ├── *.bats                         # Test suites
    └── helper/                        # Test utilities
```

Sources: [go/go.mod:1-211](), [go/go.sum:1-100]()

## Testing Architecture

Dolt employs a multi-layered testing strategy that validates both its version control functionality and SQL engine compatibility:

**Test Layer Association**
```mermaid
graph TB
    subgraph "Test Layers"
        UnitTests["Unit Tests<br/>(go test)"]
        EngineTests["Enginetest Suite<br/>(GMS Canonical Tests)"]
        IntegrationTests["Integration Tests<br/>(BATS)"]
    end
    
    subgraph "Test Targets"
        DoltCore["Dolt Core<br/>doltcore/*"]
        SQLEngine["SQL Engine<br/>sqle/*"]
        CLI["CLI Commands<br/>cmd/dolt/*"]
        Server["SQL Server<br/>sqlserver"]
    end
    
    subgraph "Test Infrastructure"
        DoltHarness["DoltHarness<br/>dolt_harness.go"]
        GMSEnginetest["go-mysql-server/enginetest"]
        BATSHelpers["BATS Helpers<br/>helper/*.bash"]
    end
    
    UnitTests --> DoltCore
    UnitTests --> SQLEngine
    
    EngineTests --> DoltHarness
    DoltHarness --> GMSEnginetest
    DoltHarness --> SQLEngine
    DoltHarness --> DoltCore
    
    IntegrationTests --> BATSHelpers
    BATSHelpers --> CLI
    BATSHelpers --> Server
```

Sources: [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:1-100](), [integration-tests/bats/sql.bats:1-50]()

### Unit Tests

Standard Go unit tests scattered throughout the codebase test individual packages and functions. These tests are run with `go test ./...` and follow Go testing conventions. CI workflows like [.github/workflows/ci-go-tests.yaml:31-67]() automate this across Linux, macOS, and Windows, including race detection [.github/workflows/ci-go-tests.yaml:52-58]().

### Enginetest Integration

The most critical testing component is the integration with the `go-mysql-server` (GMS) `enginetest` framework. This validates that Dolt behaves identically to MySQL for a comprehensive suite of SQL queries.

**Enginetest Flow**
```mermaid
graph LR
    subgraph "GMS Enginetest Flow"
        TestCase["Test Case<br/>(queries.QueryTest)"]
        Harness["sql.Harness<br/>Interface"]
        DoltHarness["DoltHarness<br/>Implementation"]
    end
    
    subgraph "Dolt Components"
        Engine["gms.Engine"]
        Provider["DoltDatabaseProvider"]
        Database["Database"]
        Session["DoltSession"]
    end
    
    TestCase --> Harness
    Harness --> DoltHarness
    
    DoltHarness --> |"NewEngine"| Engine
    DoltHarness --> |"NewDatabases"| Provider
    DoltHarness --> |"NewContext"| Session
    
    Engine --> Provider
    Provider --> Database
    Session --> Database
```

Sources: [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:49-98](), [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:49-115]()

### BATS Integration Tests

BATS (Bash Automated Testing System) tests validate end-to-end workflows from the CLI and SQL server perspectives. These tests are executed in Unix environments [.github/workflows/ci-bats-unix.yaml:117-134]() and Windows environments [.github/workflows/ci-bats-windows.yaml:135-137]().

**Key Test Suites:**
- [integration-tests/bats/sql.bats:1-100]() - Core SQL functionality via `dolt sql` command.
- [integration-tests/bats/sql-server.bats:1-100]() - SQL server mode and multi-client scenarios.
- [integration-tests/bats/docker-entrypoint.bats:97-104]() - Validates the Docker image and `docker-entrypoint.sh` logic.

Sources: [integration-tests/bats/sql.bats:4-36](), [integration-tests/bats/docker-entrypoint.bats:34-46]()

## Running Tests

### Running Enginetest Suite

The enginetest suite runs through standard Go testing:

```bash
# Run all enginetest suites
cd go/libraries/doltcore/sqle/enginetest
go test -v

# Run a specific test suite
go test -run TestQueries -v
```

**Key Test Functions:**
- `newDoltHarness(t)` - Creates a fresh test harness for each test [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:50]().
- `TestQueries(t)` - Entry point for the canonical query test suite [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:49-53]().

### Running BATS Integration Tests

BATS tests are run from the `integration-tests/bats` directory:

```bash
# Run all BATS tests
cd integration-tests/bats
bats .
```

**Helper Functions:**
- `setup_common()` - Initializes test environment [integration-tests/bats/sql.bats:4]().
- `run_container()` - Helper in `docker-entrypoint.bats` to spin up a Dolt container and wait for readiness [integration-tests/bats/docker-entrypoint.bats:34-46]().

## Continuous Integration and Docker

Dolt uses GitHub Actions for its CI/CD pipeline, covering everything from code formatting to performance benchmarking.

### CI Workflows
- **Formatting and Generation**: [.github/workflows/ci-check-repo.yaml:25-50]() verifies code formatting, `go vet`, and repository standards. Protobuf/Flatbuffers generation is verified in [.github/workflows/ci-check-repo.yaml:50-61]().
- **Cross-Platform Tests**: Tests are run on Linux, macOS, and Windows [.github/workflows/ci-go-tests.yaml:25]().
- **Integration Tests**: Comprehensive BATS tests run on Unix [.github/workflows/ci-bats-unix.yaml:1-134]() and Windows [.github/workflows/ci-bats-windows.yaml:1-142]().
- **SQL Server Integration Tests**: Dedicated workflow for `go-sql-server-driver` integration tests [.github/workflows/ci-sql-server-integration-tests.yaml:31-33]().
- **Performance Benchmarking**: Dedicated workflows for merge performance [.github/workflows/merge-perf.yaml:49-90]() and release profiling [.github/workflows/cd-release.yaml:30-47]().
- **Dependency Management**: Automated dependency bumping via [.github/workflows/bump-dependency.yaml:1-150]().

### Docker Deployment
Dolt provides a Docker implementation for running as a SQL server.
- **Dockerfile**: [docker/serverDockerfile:1-85]() defines a multi-stage build that can either download a released binary or build from source.
- **Entrypoint**: [docker/docker-entrypoint.sh:1-121]() manages initial database setup, environment variable parsing (e.g., `DOLT_ROOT_PASSWORD`), and execution of initialization scripts.

For more details on the build process and CI/CD, see [Build and CI/CD](#8.2).

Sources: [.github/workflows/ci-check-repo.yaml:1-61](), [docker/serverDockerfile:1-85](), [docker/docker-entrypoint.sh:1-121](), [.github/workflows/ci-sql-server-integration-tests.yaml:1-33](), [.github/workflows/merge-perf.yaml:1-92](), [.github/workflows/cd-release.yaml:30-47](), [.github/workflows/bump-dependency.yaml:1-150]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-mysql-client-tests.yaml](.github/workflows/ci-mysql-client-tests.yaml)
- [go/cmd/dolt/commands/ci/ci.go](go/cmd/dolt/commands/ci/ci.go)
- [go/cmd/dolt/commands/ci/destroy.go](go/cmd/dolt/commands/ci/destroy.go)
- [go/cmd/dolt/commands/ci/dolt_test_step_run.go](go/cmd/dolt/commands/ci/dolt_test_step_run.go)
- [go/cmd/dolt/commands/ci/dolt_test_step_view.go](go/cmd/dolt/commands/ci/dolt_test_step_view.go)
- [go/cmd/dolt/commands/ci/export.go](go/cmd/dolt/commands/ci/export.go)
- [go/cmd/dolt/commands/ci/import.go](go/cmd/dolt/commands/ci/import.go)
- [go/cmd/dolt/commands/ci/init.go](go/cmd/dolt/commands/ci/init.go)
- [go/cmd/dolt/commands/ci/ls.go](go/cmd/dolt/commands/ci/ls.go)
- [go/cmd/dolt/commands/ci/remove.go](go/cmd/dolt/commands/ci/remove.go)
- [go/cmd/dolt/commands/ci/run.go](go/cmd/dolt/commands/ci/run.go)
- [go/cmd/dolt/commands/ci/view.go](go/cmd/dolt/commands/ci/view.go)
- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/libraries/doltcore/dtestutils/sql_server_driver/cmd.go](go/libraries/doltcore/dtestutils/sql_server_driver/cmd.go)
- [go/libraries/doltcore/dtestutils/sql_server_driver/cmd_unix.go](go/libraries/doltcore/dtestutils/sql_server_driver/cmd_unix.go)
- [go/libraries/doltcore/dtestutils/sql_server_driver/cmd_windows.go](go/libraries/doltcore/dtestutils/sql_server_driver/cmd_windows.go)
- [go/libraries/doltcore/dtestutils/sql_server_driver/server.go](go/libraries/doltcore/dtestutils/sql_server_driver/server.go)
- [go/libraries/doltcore/env/actions/dolt_ci/schema.go](go/libraries/doltcore/env/actions/dolt_ci/schema.go)
- [go/libraries/doltcore/env/actions/dolt_ci/utils.go](go/libraries/doltcore/env/actions/dolt_ci/utils.go)
- [go/libraries/doltcore/env/actions/dolt_ci/workflow_config.go](go/libraries/doltcore/env/actions/dolt_ci/workflow_config.go)
- [go/libraries/doltcore/env/actions/dolt_ci/workflow_manager.go](go/libraries/doltcore/env/actions/dolt_ci/workflow_manager.go)
- [go/libraries/doltcore/sqle/alter_modify_preserves_encoding_test.go](go/libraries/doltcore/sqle/alter_modify_preserves_encoding_test.go)
- [go/libraries/doltcore/sqle/database.go](go/libraries/doltcore/sqle/database.go)
- [go/libraries/doltcore/sqle/database_provider.go](go/libraries/doltcore/sqle/database_provider.go)
- [go/libraries/doltcore/sqle/dsess/database_session_state.go](go/libraries/doltcore/sqle/dsess/database_session_state.go)
- [go/libraries/doltcore/sqle/dsess/session.go](go/libraries/doltcore/sqle/dsess/session.go)
- [go/libraries/doltcore/sqle/dsess/session_cache.go](go/libraries/doltcore/sqle/dsess/session_cache.go)
- [go/libraries/doltcore/sqle/dsess/session_state_adapter.go](go/libraries/doltcore/sqle/dsess/session_state_adapter.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go](go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_harness.go](go/libraries/doltcore/sqle/enginetest/dolt_harness.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_queries.go)
- [go/libraries/doltcore/sqle/mysql_file_handler/file_handler.go](go/libraries/doltcore/sqle/mysql_file_handler/file_handler.go)
- [go/libraries/doltcore/sqle/tables.go](go/libraries/doltcore/sqle/tables.go)
- [go/libraries/utils/file/sync.go](go/libraries/utils/file/sync.go)
- [integration-tests/bats/branch-control.bats](integration-tests/bats/branch-control.bats)
- [integration-tests/bats/ci.bats](integration-tests/bats/ci.bats)
- [integration-tests/bats/config.bats](integration-tests/bats/config.bats)
- [integration-tests/bats/create-views.bats](integration-tests/bats/create-views.bats)
- [integration-tests/bats/deleted-branches.bats](integration-tests/bats/deleted-branches.bats)
- [integration-tests/bats/helper/query-server-common.bash](integration-tests/bats/helper/query-server-common.bash)
- [integration-tests/bats/multidb.bats](integration-tests/bats/multidb.bats)
- [integration-tests/bats/push.bats](integration-tests/bats/push.bats)
- [integration-tests/bats/remotes-sql-server.bats](integration-tests/bats/remotes-sql-server.bats)
- [integration-tests/bats/replication-multidb.bats](integration-tests/bats/replication-multidb.bats)
- [integration-tests/bats/sql-branch.bats](integration-tests/bats/sql-branch.bats)
- [integration-tests/bats/sql-create-database.bats](integration-tests/bats/sql-create-database.bats)
- [integration-tests/bats/sql-create-tables.bats](integration-tests/bats/sql-create-tables.bats)
- [integration-tests/bats/sql-load-data.bats](integration-tests/bats/sql-load-data.bats)
- [integration-tests/bats/sql-multi-db.bats](integration-tests/bats/sql-multi-db.bats)
- [integration-tests/bats/sql-privs.bats](integration-tests/bats/sql-privs.bats)
- [integration-tests/bats/sql-server.bats](integration-tests/bats/sql-server.bats)
- [integration-tests/bats/sql-shell.bats](integration-tests/bats/sql-shell.bats)
- [integration-tests/bats/sql-warning-detail.expect](integration-tests/bats/sql-warning-detail.expect)
- [integration-tests/bats/sql-warning-summary.expect](integration-tests/bats/sql-warning-summary.expect)
- [integration-tests/bats/sql.bats](integration-tests/bats/sql.bats)
- [integration-tests/compatibility/README.md](integration-tests/compatibility/README.md)
- [integration-tests/compatibility/runner.sh](integration-tests/compatibility/runner.sh)
- [integration-tests/compatibility/test_files/2_0_breaking_versions.txt](integration-tests/compatibility/test_files/2_0_breaking_versions.txt)
- [integration-tests/compatibility/test_files/2_0_forward_compatible_versions.txt](integration-tests/compatibility/test_files/2_0_forward_compatible_versions.txt)
- [integration-tests/compatibility/test_files/backward_compatible_versions.txt](integration-tests/compatibility/test_files/backward_compatible_versions.txt)
- [integration-tests/compatibility/test_files/bats/2_0_breaking/2_0_breaking.bats](integration-tests/compatibility/test_files/bats/2_0_breaking/2_0_breaking.bats)
- [integration-tests/compatibility/test_files/bats/bidirectional/bidirectional_compat.bats](integration-tests/compatibility/test_files/bats/bidirectional/bidirectional_compat.bats)
- [integration-tests/compatibility/test_files/bats/bidirectional_remote/bidirectional_remote_compat.bats](integration-tests/compatibility/test_files/bats/bidirectional_remote/bidirectional_remote_compat.bats)
- [integration-tests/compatibility/test_files/bats/compatibility.bats](integration-tests/compatibility/test_files/bats/compatibility.bats)
- [integration-tests/compatibility/test_files/bats/geom_types_compatibility.bats](integration-tests/compatibility/test_files/bats/geom_types_compatibility.bats)
- [integration-tests/compatibility/test_files/bats/helper/compat-common.bash](integration-tests/compatibility/test_files/bats/helper/compat-common.bash)
- [integration-tests/compatibility/test_files/bats/types_compatibility.bats](integration-tests/compatibility/test_files/bats/types_compatibility.bats)
- [integration-tests/compatibility/test_files/forward_compatible_versions.txt](integration-tests/compatibility/test_files/forward_compatible_versions.txt)
- [integration-tests/compatibility/test_files/setup_repo.sh](integration-tests/compatibility/test_files/setup_repo.sh)
- [integration-tests/compatibility/test_files/setup_repo_2_0_breaking.sh](integration-tests/compatibility/test_files/setup_repo_2_0_breaking.sh)
- [integration-tests/go-sql-server-driver/auto_gc_test.go](integration-tests/go-sql-server-driver/auto_gc_test.go)
- [integration-tests/go-sql-server-driver/clone_no_conjoin_test.go](integration-tests/go-sql-server-driver/clone_no_conjoin_test.go)
- [integration-tests/go-sql-server-driver/concurrent_gc_test.go](integration-tests/go-sql-server-driver/concurrent_gc_test.go)
- [integration-tests/go-sql-server-driver/concurrent_writes_test.go](integration-tests/go-sql-server-driver/concurrent_writes_test.go)
- [integration-tests/go-sql-server-driver/full_gc_no_conjoin_test.go](integration-tests/go-sql-server-driver/full_gc_no_conjoin_test.go)
- [integration-tests/go-sql-server-driver/gc_incremental_test.go](integration-tests/go-sql-server-driver/gc_incremental_test.go)
- [integration-tests/go-sql-server-driver/gc_oldgen_conjoin_test.go](integration-tests/go-sql-server-driver/gc_oldgen_conjoin_test.go)
- [integration-tests/go-sql-server-driver/main_test.go](integration-tests/go-sql-server-driver/main_test.go)
- [integration-tests/go-sql-server-driver/repro_10331_test.go](integration-tests/go-sql-server-driver/repro_10331_test.go)
- [integration-tests/go-sql-server-driver/sql_server_commit_concurrency_test.go](integration-tests/go-sql-server-driver/sql_server_commit_concurrency_test.go)
- [integration-tests/go-sql-server-driver/sql_server_max_conns_test.go](integration-tests/go-sql-server-driver/sql_server_max_conns_test.go)
- [integration-tests/go-sql-server-driver/sqlserver_info_test.go](integration-tests/go-sql-server-driver/sqlserver_info_test.go)
- [integration-tests/go-sql-server-driver/testdef.go](integration-tests/go-sql-server-driver/testdef.go)
- [integration-tests/go-sql-server-driver/tests/README.md](integration-tests/go-sql-server-driver/tests/README.md)
- [integration-tests/go-sql-server-driver/tests/sql-server-cluster.yaml](integration-tests/go-sql-server-driver/tests/sql-server-cluster.yaml)
- [integration-tests/go-sql-server-driver/tests/sql-server-config.yaml](integration-tests/go-sql-server-driver/tests/sql-server-config.yaml)
- [integration-tests/go-sql-server-driver/tests/sql-server-orig.yaml](integration-tests/go-sql-server-driver/tests/sql-server-orig.yaml)
- [integration-tests/mysql-client-tests/Dockerfile](integration-tests/mysql-client-tests/Dockerfile)
- [integration-tests/mysql-client-tests/custom-version-string-test.bats](integration-tests/mysql-client-tests/custom-version-string-test.bats)
- [integration-tests/mysql-client-tests/helpers.bash](integration-tests/mysql-client-tests/helpers.bash)
- [integration-tests/mysql-client-tests/java/pom.xml](integration-tests/mysql-client-tests/java/pom.xml)
- [integration-tests/mysql-client-tests/mariadb-binlog.bats](integration-tests/mysql-client-tests/mariadb-binlog.bats)
- [integration-tests/mysql-client-tests/mysql-client-tests-entrypoint.sh](integration-tests/mysql-client-tests/mysql-client-tests-entrypoint.sh)
- [integration-tests/mysql-client-tests/mysql-client-tests.bats](integration-tests/mysql-client-tests/mysql-client-tests.bats)
- [integration-tests/mysql-client-tests/python/custom-version-string-test.py](integration-tests/mysql-client-tests/python/custom-version-string-test.py)
- [integration-tests/mysql-client-tests/python/python-replication-test.py](integration-tests/mysql-client-tests/python/python-replication-test.py)
- [integration-tests/mysql-client-tests/rust/Cargo.toml](integration-tests/mysql-client-tests/rust/Cargo.toml)
- [integration-tests/mysql-client-tests/rust/rust-toolchain.toml](integration-tests/mysql-client-tests/rust/rust-toolchain.toml)
- [integration-tests/mysql-client-tests/rust/src/mysql_connector_test.rs](integration-tests/mysql-client-tests/rust/src/mysql_connector_test.rs)

</details>



## Purpose and Scope

This document describes Dolt's testing infrastructure, including the `DoltHarness` test framework for SQL engine tests, integration with `go-mysql-server`'s `enginetest` suite, BATS-based integration tests, and specialized driver/compatibility tests. This page covers how tests are structured, executed, and how test environments are initialized and managed.

For information about CI/CD workflows and automated test execution, see [CI/CD Workflows](8.2).

---

## Test Architecture Overview

Dolt's testing strategy employs a multi-layered approach combining unit tests, SQL engine tests, and integration tests. The test infrastructure ensures compatibility with MySQL behavior while validating Dolt's version control semantics.

**Test Infrastructure Layers**

```mermaid
graph TB
    subgraph "Unit Tests"
        UnitTests["Go Unit Tests<br/>Table, Schema, Merge logic"]
    end
    
    subgraph "SQL Engine Tests"
        DoltHarness["DoltHarness<br/>go/libraries/doltcore/sqle/enginetest/dolt_harness.go"]
        GMSEnginetest["go-mysql-server<br/>enginetest suite"]
        DoltTests["Dolt-specific<br/>test suites"]
        
        DoltHarness --> GMSEnginetest
        DoltHarness --> DoltTests
    end
    
    subgraph "Integration Tests"
        BATS["BATS Tests<br/>integration-tests/bats/"]
        MySQLClient["MySQL Client Tests<br/>integration-tests/mysql-client-tests/"]
        Compat["Compatibility Tests<br/>integration-tests/compatibility/"]
        SQLServerDriver["go-sql-server-driver<br/>integration-tests/go-sql-server-driver/"]
    end
    
    subgraph "Test Databases"
        TestSetup["setup.SetupScript<br/>Test data initialization"]
        MultiRepo["MultiRepoEnv<br/>go/libraries/doltcore/env/multi_repo_env.go"]
    end
    
    DoltHarness --> TestSetup
    DoltHarness --> MultiRepo
    BATS --> CLI["Dolt CLI"]
    SQLServerDriver --> Server["Dolt SQL Server"]
    
    style DoltHarness fill:#e1f5ff
    style GMSEnginetest fill:#ffe1e1
    style BATS fill:#e8f5e9
```

Sources: [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:48-52](), [integration-tests/mysql-client-tests/mysql-client-tests.bats:4-12](), [integration-tests/compatibility/runner.sh:66-76]()

---

## DoltHarness Test Framework

The `DoltHarness` struct is the primary test harness for Dolt's SQL engine tests. It implements the `enginetest.Harness` interface from `go-mysql-server`, allowing Dolt to reuse the extensive MySQL compatibility test suite while adding Dolt-specific tests.

### DoltHarness Structure

```mermaid
graph LR
    subgraph "DoltHarness Components"
        DH["DoltHarness<br/>go/libraries/doltcore/sqle/enginetest/dolt_harness.go"]
        Provider["DoltDatabaseProvider<br/>go/libraries/doltcore/sqle/database_provider.go"]
        Engine["gms.Engine<br/>github.com/dolthub/go-mysql-server"]
        Session["DoltSession<br/>go/libraries/doltcore/sqle/dsess/session.go"]
        MultiRepo["MultiRepoEnv<br/>go/libraries/doltcore/env/multi_repo_env.go"]
        
        DH --> Provider
        DH --> Engine
        DH --> Session
        DH --> MultiRepo
    end
    
    subgraph "Interface Implementation"
        GMSHarness["enginetest.Harness<br/>GMS interface"]
        GMSEngine["NewEngine()"]
        GMSContext["NewContext()"]
        GMSSetup["Setup()"]
    end
    
    DH -.implements.-> GMSHarness
    GMSHarness --> GMSEngine
    GMSHarness --> GMSContext
    GMSHarness --> GMSSetup
```

Sources: [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:49-126]()

### Key DoltHarness Methods

| Method | Purpose | Key Implementation Details |
|--------|---------|---------------------------|
| `NewEngine(t *testing.T)` | Creates a new SQL engine for tests | Initializes `DoltDatabaseProvider` [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:300-302](), `DoltSession` [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:303-305](), and `gms.Engine` [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:306-308]() with test-specific configuration. |
| `NewContext(harness)` | Creates a test context | Sets up session with test database state and working sets [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:334-334]() |
| `Setup(setupData...)` | Initializes test databases | Executes SQL scripts to populate test data [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:163-171]() |

Sources: [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:163-171](), [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:300-308](), [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:334-334]()

---

## SQL Engine and Driver Tests

### Engine Compatibility Tests
Dolt runs the full `go-mysql-server` `enginetest` suite to ensure MySQL wire-protocol and execution compatibility. The `TestQueries` function [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:48-52]() executes the GMS `enginetest.TestQueries` suite. Specialized tests like `TestSchemaOverrides` [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:99-102]() and `TestAutoIncrementTrackerLockMode` [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:173-176]() validate Dolt's handling of complex SQL features.

### Adaptive Encoding Tests
The `TestSchemaOverridesWithAdaptiveEncoding` function [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:105-111]() specifically enables adaptive encoding for schema override tests. This validates how Dolt handles large BLOBs and TEXT fields by moving large values out-of-band into the chunk store when they exceed tuple size limits [go/libraries/doltcore/sqle/tables.go:169-172]().

### go-sql-server-driver Tests
The `integration-tests/go-sql-server-driver` suite uses a YAML-based test definition [integration-tests/go-sql-server-driver/testdef.go:37-55]() to test complex server scenarios:
- **Cluster Replication:** Validates primary/standby roles, epochs, and replication status using configurations like `sql-server-cluster.yaml` [integration-tests/go-sql-server-driver/tests/sql-server-cluster.yaml:1-70]().
- **Automatic GC:** Tests that the server correctly triggers garbage collection during background operations, as seen in `auto_gc_test.go` [integration-tests/go-sql-server-driver/auto_gc_test.go:32-73]().
- **Concurrency:** Validates simultaneous writes and commits across multiple connections, with tests like `concurrent_gc_test.go` [integration-tests/go-sql-server-driver/concurrent_gc_test.go:1-100]().

Sources: [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:48-52](), [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:99-102](), [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:105-111](), [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:173-176](), [go/libraries/doltcore/sqle/tables.go:169-172](), [integration-tests/go-sql-server-driver/testdef.go:37-55](), [integration-tests/go-sql-server-driver/tests/sql-server-cluster.yaml:1-70](), [integration-tests/go-sql-server-driver/auto_gc_test.go:32-73](), [integration-tests/go-sql-server-driver/concurrent_gc_test.go:1-100]()

---

## BATS Integration Tests

BATS (Bash Automated Testing System) tests validate Dolt's CLI behavior and server functionality through shell-based integration tests.

### SQL Server Integration
BATS tests in `sql-server.bats` exercise the `dolt sql-server` command, verifying listener configurations, system variables like `innodb_autoinc_lock_mode` [integration-tests/bats/sql-server.bats:28-44](), and authentication for local dolt client connections [integration-tests/bats/sql-server.bats:56-74](). It also tests server-side version control operations like `dolt_clone` [integration-tests/bats/sql-server.bats:95-119]().

### MySQL Client Compatibility
The `mysql-client-tests.bats` suite starts a Dolt SQL server and runs client tests in multiple languages to ensure cross-language compatibility [integration-tests/mysql-client-tests/mysql-client-tests.bats:4-12]().

| Client/Language | Test Implementation |
|-----------------|---------------------|
| Go | `sql-driver-mysql-test` [integration-tests/mysql-client-tests/mysql-client-tests.bats:72-74]() |
| Python | `mysql.connector`, `pymysql`, `sqlalchemy` [integration-tests/mysql-client-tests/mysql-client-tests.bats:80-94]() |
| Java | `mysql-connector-j`, `mariadb-java-client` [integration-tests/mysql-client-tests/mysql-client-tests.bats:117-131]() |
| Node.js | `mysql`, `knex`, `mariadb` [integration-tests/mysql-client-tests/node/workbenchTests/index.js:1-92]() |
| C/C++ | `mysql-client-test`, `mariadb-connector-test` [integration-tests/mysql-client-tests/mysql-client-tests.bats:146-164]() |
| ORM Tests | Django, GORM, Hibernate, Prisma, Sequelize [integration-tests/mysql-client-tests/mysql-client-tests.bats:228-252]() |

Sources: [integration-tests/bats/sql-server.bats:28-44](), [integration-tests/bats/sql-server.bats:56-74](), [integration-tests/mysql-client-tests/mysql-client-tests.bats:4-12](), [integration-tests/mysql-client-tests/mysql-client-tests.bats:72-74](), [integration-tests/mysql-client-tests/mysql-client-tests.bats:80-94](), [integration-tests/mysql-client-tests/mysql-client-tests.bats:117-131](), [integration-tests/mysql-client-tests/mysql-client-tests.bats:146-164](), [integration-tests/mysql-client-tests/mysql-client-tests.bats:228-252]()

---

## Compatibility and Version Testing

Dolt maintains a rigorous compatibility suite to ensure that new versions of Dolt can read old repositories and vice versa.

### Compatibility Test Types

- **Backward Compatibility:** Verifies that the current version of Dolt can operate on repositories created by older versions [integration-tests/compatibility/runner.sh:66-76]().
- **Forward Compatibility:** Verifies that older versions of Dolt can read repositories created by the current version [integration-tests/compatibility/runner.sh:137-188]().
- **Bidirectional Remote:** Tests pushing and pulling data between different Dolt versions [integration-tests/compatibility/runner.sh:95-111]().

Sources: [integration-tests/compatibility/runner.sh:66-76](), [integration-tests/compatibility/runner.sh:95-111](), [integration-tests/compatibility/runner.sh:137-188](), [integration-tests/compatibility/test_files/backward_compatible_versions.txt:1-10]()

---

## Test Utility: sql_server_driver

The `sql_server_driver` package provides a programmatic way to control `dolt sql-server` instances from Go tests.

**System Interaction Diagram**

```mermaid
sequenceDiagram
    participant Test as Go Test
    participant Driver as DoltUser<br/>(go/libraries/doltcore/dtestutils/sql_server_driver/cmd.go)
    participant Proc as OS Process
    participant DB as SQL DB
    
    Test->>Driver: NewDoltUser()
    Driver->>Proc: dolt config --global ...
    Test->>Driver: MakeRepoStore()
    Test->>Driver: StartSqlServer()
    Driver->>Proc: dolt sql-server --port=X
    Proc-->>Driver: Log Output
    Driver->>Driver: wait_for_connection(X)
    Test->>DB: sql.Open("mysql", DSN)
    DB-->>Test: *sql.DB
```

Sources: [go/libraries/doltcore/dtestutils/sql_server_driver/cmd.go:81-100](), [go/libraries/doltcore/dtestutils/sql_server_driver/cmd.go:278-281]()

- **DoltUser:** Manages a temporary `DOLT_ROOT_PATH` and global config for isolated test environments [go/libraries/doltcore/dtestutils/sql_server_driver/cmd.go:74-76]().
- **SqlServer:** Handles the lifecycle of the `sql-server` process, including starting, stopping, log capture, and port management [go/libraries/doltcore/dtestutils/sql_server_driver/cmd.go:207-224]().

Sources: [go/libraries/doltcore/dtestutils/sql_server_driver/cmd.go:74-76](), [go/libraries/doltcore/dtestutils/sql_server_driver/cmd.go:207-224]()

---

# Page: Build and CI/CD

# Build and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/benchmark-runner-tests/action.yaml](.github/actions/benchmark-runner-tests/action.yaml)
- [.github/markdown-templates/dep-bump.md](.github/markdown-templates/dep-bump.md)
- [.github/scripts/merge-perf/data.py](.github/scripts/merge-perf/data.py)
- [.github/scripts/merge-perf/setup.sh](.github/scripts/merge-perf/setup.sh)
- [.github/scripts/performance-benchmarking/get-dolt-dolt-job-json.sh](.github/scripts/performance-benchmarking/get-dolt-dolt-job-json.sh)
- [.github/scripts/performance-benchmarking/get-dolt-profile-job-json.sh](.github/scripts/performance-benchmarking/get-dolt-profile-job-json.sh)
- [.github/scripts/performance-benchmarking/get-mysql-dolt-job-json.sh](.github/scripts/performance-benchmarking/get-mysql-dolt-job-json.sh)
- [.github/scripts/performance-benchmarking/run-benchmarks.sh](.github/scripts/performance-benchmarking/run-benchmarks.sh)
- [.github/scripts/sql-correctness/get-dolt-correctness-job-json.sh](.github/scripts/sql-correctness/get-dolt-correctness-job-json.sh)
- [.github/scripts/sql-correctness/run-correctness.sh](.github/scripts/sql-correctness/run-correctness.sh)
- [.github/workflows/bump-dependency.yaml](.github/workflows/bump-dependency.yaml)
- [.github/workflows/cd-create-release-notes.yaml](.github/workflows/cd-create-release-notes.yaml)
- [.github/workflows/cd-push-docker-image.yaml](.github/workflows/cd-push-docker-image.yaml)
- [.github/workflows/cd-release-pgo.yaml](.github/workflows/cd-release-pgo.yaml)
- [.github/workflows/cd-release.yaml](.github/workflows/cd-release.yaml)
- [.github/workflows/ci-bats-macos.yaml](.github/workflows/ci-bats-macos.yaml)
- [.github/workflows/ci-bats-unix-remote.yaml](.github/workflows/ci-bats-unix-remote.yaml)
- [.github/workflows/ci-bats-unix.yaml](.github/workflows/ci-bats-unix.yaml)
- [.github/workflows/ci-bats-windows.yaml](.github/workflows/ci-bats-windows.yaml)
- [.github/workflows/ci-benchmark-runner-tests.yaml](.github/workflows/ci-benchmark-runner-tests.yaml)
- [.github/workflows/ci-binlog-tests.yaml](.github/workflows/ci-binlog-tests.yaml)
- [.github/workflows/ci-check-correctness.yaml](.github/workflows/ci-check-correctness.yaml)
- [.github/workflows/ci-check-repo.yaml](.github/workflows/ci-check-repo.yaml)
- [.github/workflows/ci-compatibility-tests.yaml](.github/workflows/ci-compatibility-tests.yaml)
- [.github/workflows/ci-go-race-tests.yaml](.github/workflows/ci-go-race-tests.yaml)
- [.github/workflows/ci-go-tests.yaml](.github/workflows/ci-go-tests.yaml)
- [.github/workflows/ci-sql-server-integration-tests.yaml](.github/workflows/ci-sql-server-integration-tests.yaml)
- [.github/workflows/email-report.yaml](.github/workflows/email-report.yaml)
- [.github/workflows/import-benchmarks-pull-report.yaml](.github/workflows/import-benchmarks-pull-report.yaml)
- [.github/workflows/import-perf.yaml](.github/workflows/import-perf.yaml)
- [.github/workflows/k8s-benchmark-latency.yaml](.github/workflows/k8s-benchmark-latency.yaml)
- [.github/workflows/k8s-dolt-profile.yaml](.github/workflows/k8s-dolt-profile.yaml)
- [.github/workflows/k8s-fuzzer.yaml](.github/workflows/k8s-fuzzer.yaml)
- [.github/workflows/k8s-sql-correctness.yaml](.github/workflows/k8s-sql-correctness.yaml)
- [.github/workflows/merge-perf-pr.yaml](.github/workflows/merge-perf-pr.yaml)
- [.github/workflows/merge-perf.yaml](.github/workflows/merge-perf.yaml)
- [.github/workflows/nightly-performance-benchmarks-email-report.yaml](.github/workflows/nightly-performance-benchmarks-email-report.yaml)
- [.github/workflows/performance-benchmarks-email-report.yaml](.github/workflows/performance-benchmarks-email-report.yaml)
- [.github/workflows/performance-benchmarks-pull-report.yaml](.github/workflows/performance-benchmarks-pull-report.yaml)
- [.github/workflows/pull-report.yaml](.github/workflows/pull-report.yaml)
- [.github/workflows/sql-correctness.yaml](.github/workflows/sql-correctness.yaml)
- [.github/workflows/sql-regressions.yaml](.github/workflows/sql-regressions.yaml)
- [.github/workflows/sysbench-benchmarks-pull-report.yaml](.github/workflows/sysbench-benchmarks-pull-report.yaml)
- [.github/workflows/sysbench-perf.yaml](.github/workflows/sysbench-perf.yaml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/serverDockerfile](docker/serverDockerfile)
- [docker/serverREADME.md](docker/serverREADME.md)
- [go/Godeps/LICENSES](go/Godeps/LICENSES)
- [go/Godeps/update.sh](go/Godeps/update.sh)
- [go/Godeps/verify.sh](go/Godeps/verify.sh)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_test_run.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_test_run.go)
- [go/libraries/doltcore/sqle/dtables/tests_table.go](go/libraries/doltcore/sqle/dtables/tests_table.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_test_table.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_test_table.go)
- [go/performance/continuous_integration/SysbenchDockerfile](go/performance/continuous_integration/SysbenchDockerfile)
- [go/performance/continuous_integration/SysbenchDockerfile.dockerignore](go/performance/continuous_integration/SysbenchDockerfile.dockerignore)
- [go/performance/continuous_integration/mysqld.cnf](go/performance/continuous_integration/mysqld.cnf)
- [go/performance/continuous_integration/sysbench-runner-tests-entrypoint.sh](go/performance/continuous_integration/sysbench-runner-tests-entrypoint.sh)
- [go/performance/utils/benchmark_runner/constants.go](go/performance/utils/benchmark_runner/constants.go)
- [go/performance/utils/benchmark_runner/doltgres.go](go/performance/utils/benchmark_runner/doltgres.go)
- [go/performance/utils/benchmark_runner/doltgres_server_config.go](go/performance/utils/benchmark_runner/doltgres_server_config.go)
- [go/performance/utils/benchmark_runner/postgres.go](go/performance/utils/benchmark_runner/postgres.go)
- [go/performance/utils/benchmark_runner/run_test.go](go/performance/utils/benchmark_runner/run_test.go)
- [go/performance/utils/benchmark_runner/sysbench.go](go/performance/utils/benchmark_runner/sysbench.go)
- [go/performance/utils/benchmark_runner/sysbench_config_test.go](go/performance/utils/benchmark_runner/sysbench_config_test.go)
- [go/performance/utils/benchmark_runner/tpcc.go](go/performance/utils/benchmark_runner/tpcc.go)
- [go/utils/3pdeps/ICU4C_LICENSE](go/utils/3pdeps/ICU4C_LICENSE)
- [go/utils/3pdeps/MIMALLOC_LICENSE](go/utils/3pdeps/MIMALLOC_LICENSE)
- [go/utils/3pdeps/main.go](go/utils/3pdeps/main.go)
- [go/utils/devbuild/README.md](go/utils/devbuild/README.md)
- [go/utils/devbuild/build.sh](go/utils/devbuild/build.sh)
- [go/utils/prepr/prepr.sh](go/utils/prepr/prepr.sh)
- [go/utils/publishrelease/buildindocker.sh](go/utils/publishrelease/buildindocker.sh)
- [go/utils/publishrelease/buildpgobinaries.sh](go/utils/publishrelease/buildpgobinaries.sh)
- [go/utils/rpmbuild/SOURCES/.gitignore](go/utils/rpmbuild/SOURCES/.gitignore)
- [integration-tests/DataDumpLoadDockerfile](integration-tests/DataDumpLoadDockerfile)
- [integration-tests/bats/docker-entrypoint.bats](integration-tests/bats/docker-entrypoint.bats)
- [integration-tests/bats/dolt-test-run.bats](integration-tests/bats/dolt-test-run.bats)
- [integration-tests/bats/query-diff.bats](integration-tests/bats/query-diff.bats)
- [integration-tests/bats/sql-export.bats](integration-tests/bats/sql-export.bats)
- [integration-tests/bats/tzdata.bats](integration-tests/bats/tzdata.bats)
- [integration-tests/bats/tzdataDockerfile](integration-tests/bats/tzdataDockerfile)
- [integration-tests/go-sql-server-driver/go.mod](integration-tests/go-sql-server-driver/go.mod)
- [integration-tests/go-sql-server-driver/go.sum](integration-tests/go-sql-server-driver/go.sum)
- [integration-tests/go-sql-server-driver/remotesapi_auth_test.go](integration-tests/go-sql-server-driver/remotesapi_auth_test.go)

</details>



This document describes Dolt's build process, dependency management, and GitHub Actions-based CI/CD infrastructure. The system automates testing across multiple platforms, performance benchmarking on Kubernetes, Docker image generation, and the release process.

## Build Process and Dependencies

Dolt is a Go project that utilizes `go.mod` for dependency management. The build process typically involves compiling the core `dolt` binary along with utility binaries.

### Core Binaries
The primary binaries built during CI and development are:
*   **dolt**: The main CLI tool and SQL server [go/cmd/dolt/main.go]().
*   **remotesrv**: A reference implementation of a Dolt remote server [go/utils/remotesrv/main.go]().
*   **noms**: Tooling for inspecting the underlying storage layer [go/store/cmd/noms/main.go]().

### Dependency Verification
Dolt maintains a strict record of third-party licenses in `go/Godeps/LICENSES` [go/Godeps/LICENSES:1-140](). This file is automatically updated by the `3pdeps` tool during the `ci-check-repo.yaml` workflow [go/utils/3pdeps/main.go:1-100](). The `Godeps/verify.sh` script ensures that the current dependencies match the recorded licenses and that no unauthorized licenses are introduced [.github/workflows/ci-check-repo.yaml:33]().

**Sources:** [.github/workflows/ci-bats-unix.yaml:71-75](), [.github/workflows/ci-check-repo.yaml:128-139](), [go/Godeps/LICENSES:1-140](), [go/utils/3pdeps/main.go:1-100]()

## CI/CD Pipeline Architecture

Dolt's CI/CD system is implemented using GitHub Actions workflows. The architecture bridges local code changes to production-ready releases and performance reports.

### Pipeline Flow Diagram

```mermaid
graph TB
    subgraph "Triggers"
        PR["Pull Request"]
        Dispatch["Repository Dispatch"]
        Manual["Workflow Dispatch"]
    end
    
    subgraph "Verification & Quality"
        CheckRepo["ci-check-repo.yaml<br/>Format, Licenses, Generated Code"]
        GoTests["ci-go-tests.yaml<br/>Unit & Integration Tests"]
    end
    
    subgraph "Integration Testing"
        BatsUnix["ci-bats-unix.yaml<br/>BATS on Ubuntu"]
        BatsWin["ci-bats-windows.yaml<br/>BATS on Windows"]
        BatsMac["ci-bats-macos.yaml<br/>BATS on macOS"]
        SQLServer["ci-sql-server-integration-tests.yaml"]
        BinlogTests["ci-binlog-tests.yaml<br/>Binlog Replication Tests"]
        CompatibilityTests["ci-compatibility-tests.yaml<br/>MySQL Compatibility"]
    end
    
    subgraph "Performance & Benchmarking"
        K8sBench["K8s Benchmarks<br/>Sysbench, TPCC, Correctness"]
        MergePerf["merge-perf.yaml<br/>Merge Performance"]
        ImportPerf["import-perf.yaml<br/>Import Performance"]
        SysbenchPerf["sysbench-perf.yaml<br/>Sysbench Performance"]
        SQLRegressions["sql-regressions.yaml<br/>SQL Regression Tests"]
    end
    
    subgraph "Release & Deployment"
        Release["cd-release.yaml<br/>Trigger Release"]
        Docker["cd-push-docker-image.yaml<br/>Publish to DockerHub"]
        ReleasePGO["cd-release-pgo.yaml<br/>PGO Release"]
    end

    PR --> CheckRepo
    PR --> GoTests
    PR --> BatsUnix
    PR --> BatsWin
    PR --> BatsMac
    PR --> SQLServer
    PR --> BinlogTests
    PR --> CompatibilityTests
    PR --> SQLRegressions
    
    CheckRepo -->|Success| Merge["Merge to main"]
    GoTests -->|Success| Merge
    BatsUnix -->|Success| Merge
    BatsWin -->|Success| Merge
    BatsMac -->|Success| Merge
    SQLServer -->|Success| Merge
    BinlogTests -->|Success| Merge
    CompatibilityTests -->|Success| Merge
    SQLRegressions -->|Success| Merge
    
    Merge --> Dispatch
    Dispatch --> K8sBench
    Dispatch --> MergePerf
    Dispatch --> ImportPerf
    Dispatch --> SysbenchPerf
    Manual --> Release
    Release --> Docker
    Manual --> ReleasePGO
```

**Sources:** [.github/workflows/ci-bats-unix.yaml:1-10](), [.github/workflows/ci-go-tests.yaml:1-10](), [.github/workflows/cd-release.yaml:1-13](), [.github/workflows/ci-check-repo.yaml:1-5]()

## Continuous Integration Workflows

### Go Unit and Race Testing
The `ci-go-tests.yaml` workflow executes the Go test suite across Ubuntu, macOS, and Windows [.github/workflows/ci-go-tests.yaml:25]().
*   **Race Detection**: On Ubuntu, tests are run with the `-race` flag to detect concurrency issues [.github/workflows/ci-go-tests.yaml:54-58]().
*   **Package Filtering**: Certain packages like `binlogreplication` are skipped as they run in specialized jobs [.github/workflows/ci-go-tests.yaml:45-48]().
*   **MSYS2 Support**: The workflow handles `PATH` configuration for Windows builds using MSYS2 for certain tools [.github/workflows/ci-go-tests.yaml:39-41]().

### BATS Integration Testing
Behavioral Automated Test Suite (BATS) tests are used for end-to-end CLI and SQL integration testing.
*   **Unix Environment**: `ci-bats-unix.yaml` sets up a complex environment including Python, Java/Maven (for Parquet tests), and Hadoop [.github/workflows/ci-bats-unix.yaml:67-116]().
*   **Remote Engine**: Tests are executed against both the local engine and a `remote-engine` (dolt sql-server) configuration [.github/workflows/ci-bats-unix.yaml:129-134]().
*   **AWS Integration**: If credentials are present, the workflow runs tests against AWS S3 and DynamoDB remotes [.github/workflows/ci-bats-unix.yaml:39-60]().
*   **Docker Entrypoint Tests**: `integration-tests/bats/docker-entrypoint.bats` specifically tests the Docker entrypoint script, including environment variable parsing and database initialization logic [integration-tests/bats/docker-entrypoint.bats:1-203]().

**Sources:** [.github/workflows/ci-go-tests.yaml:15-96](), [.github/workflows/ci-bats-unix.yaml:15-134](), [integration-tests/bats/docker-entrypoint.bats:1-203]()

## Performance Benchmarking Infrastructure

Dolt utilizes a sophisticated benchmarking infrastructure that offloads heavy workloads to a Kubernetes cluster.

### Kubernetes Benchmarking Flow
The benchmarking process is triggered via `repository_dispatch` and utilizes shell scripts to generate Kubernetes Job manifests.

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant Script as "get-dolt-dolt-job-json.sh<br/>get-mysql-dolt-job-json.sh"
    participant K8s as "Kubernetes Cluster<br/>(performance-benchmarking namespace)"
    participant S3 as "AWS S3<br/>(performance-benchmarking-github-actions-results)"
    participant PR as "Pull Request Comment"

    GHA->>Script: Pass versions & params (FROM_VERSION, TO_VERSION)
    Script->>GHA: Return K8s Job JSON
    GHA->>K8s: kubectl apply -f job.json
    Note over K8s: Run Sysbench/TPCC/Profile<br/>against Dolt versions or MySQL
    K8s->>S3: Upload results.log, HTML reports
    K8s->>GHA: Dispatch "pull-report"
    GHA->>S3: Fetch results.log
    GHA->>PR: Post Markdown table with performance metrics
```
**Title: Performance Benchmarking Workflow**

### Key Benchmarking Components
*   **Job Generation**: Scripts like `get-dolt-dolt-job-json.sh` [.github/scripts/performance-benchmarking/get-dolt-dolt-job-json.sh:1-135]() and `get-mysql-dolt-job-json.sh` [.github/scripts/performance-benchmarking/get-mysql-dolt-job-json.sh:1-130]() construct K8s Job specifications. These include specific resource limits (e.g., 7 CPUs) and environment variables like `GOMAXPROCS` and `GOEXPERIMENT=greenteagc` [.github/scripts/performance-benchmarking/get-dolt-dolt-job-json.sh:87-88]().
*   **Test Suites**: Benchmarks include `oltp_read_only`, `oltp_point_select`, and `tpcc` [.github/scripts/performance-benchmarking/get-dolt-dolt-job-json.sh:41-51]().
*   **Execution**: The `run-benchmarks.sh` script orchestrates the creation of Kubernetes jobs, handling environment variables and job naming conventions [.github/scripts/performance-benchmarking/run-benchmarks.sh:1-133]().

**Sources:** [.github/scripts/performance-benchmarking/get-dolt-dolt-job-json.sh:1-135](), [.github/scripts/performance-benchmarking/run-benchmarks.sh:1-133](), [.github/scripts/performance-benchmarking/get-mysql-dolt-job-json.sh:1-130]()

## Code Generation (Protobuf and Flatbuffers)

Dolt uses both Protocol Buffers and Flatbuffers for serialized data structures. The `ci-check-repo.yaml` workflow ensures that the generated Go code is in sync with the `.proto` and `.fbs` definitions.

*   **Verification**: The workflow runs `bazel run //:update` in the `proto` directory and checks for git diffs [.github/workflows/ci-check-repo.yaml:50-61]().
*   **Automation**: If a PR is from the main repository and formatting or code generation is out of date, the `format` job automatically runs `format_repo.sh`, updates `Godeps/LICENSES`, and commits the changes back to the branch [.github/workflows/ci-check-repo.yaml:91-157]().

**Sources:** [.github/workflows/ci-check-repo.yaml:50-61](), [.github/workflows/ci-check-repo.yaml:120-157]()

## Docker and Deployment

Dolt provides official Docker images for running Dolt as a server.

### Docker Entrypoint
The `docker/docker-entrypoint.sh` script manages the initialization of the Dolt container:
*   **Initialization**: It handles the creation of the initial database, users, and permissions based on environment variables like `DOLT_DATABASE`, `DOLT_USER`, and `DOLT_ROOT_PASSWORD` [docker/docker-entrypoint.sh:145-176]().
*   **Config Loading**: It searches for YAML or JSON configuration files in `/etc/dolt/servercfg.d` [docker/docker-entrypoint.sh:185-205]().
*   **Logging**: The script includes custom logging functions (`_mysql_log`, `mysql_note`, `mysql_warn`, `mysql_error`) for consistent output [docker/docker-entrypoint.sh:20-64]().

### Docker Testing
Docker images are tested using BATS in `integration-tests/bats/docker-entrypoint.bats`. These tests verify that:
*   Reserved keywords are handled correctly in database and user names [integration-tests/bats/docker-entrypoint.bats:126-146]().
*   The root user and host grants are correctly applied [integration-tests/bats/docker-entrypoint.bats:116-123]().
*   Invalid configurations (like setting `DOLT_USER=root`) are rejected [integration-tests/bats/docker-entrypoint.bats:97-104]().

**Sources:** [docker/docker-entrypoint.sh:1-224](), [integration-tests/bats/docker-entrypoint.bats:1-203]()

## Release Automation

The release process is triggered manually via the `cd-release.yaml` workflow [.github/workflows/cd-release.yaml:4-13]().

1.  **Version Input**: A SemVer version is provided (e.g., `1.0.0`) and formatted [.github/workflows/cd-release.yaml:23-28]().
2.  **Performance Baseline**: The workflow triggers a "profile" benchmark to establish a performance baseline for the new version [.github/workflows/cd-release.yaml:30-47]().
3.  **Artifact Creation**: Downstream workflows handle the compilation of binaries for various OS/Arch combinations and the pushing of Docker images.

**Sources:** [.github/workflows/cd-release.yaml:1-47]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/show.go](go/cmd/dolt/commands/show.go)
- [go/gen/fb/serial/tag.go](go/gen/fb/serial/tag.go)
- [go/gen/fb/serial/workingset.go](go/gen/fb/serial/workingset.go)
- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/libraries/doltcore/diff/diff_stat.go](go/libraries/doltcore/diff/diff_stat.go)
- [go/libraries/doltcore/doltdb/commit.go](go/libraries/doltcore/doltdb/commit.go)
- [go/libraries/doltcore/doltdb/doltdb.go](go/libraries/doltcore/doltdb/doltdb.go)
- [go/libraries/doltcore/doltdb/doltdb_test.go](go/libraries/doltcore/doltdb/doltdb_test.go)
- [go/libraries/doltcore/doltdb/durable/artifact_index.go](go/libraries/doltcore/doltdb/durable/artifact_index.go)
- [go/libraries/doltcore/doltdb/durable/index.go](go/libraries/doltcore/doltdb/durable/index.go)
- [go/libraries/doltcore/doltdb/durable/table.go](go/libraries/doltcore/doltdb/durable/table.go)
- [go/libraries/doltcore/doltdb/foreign_key_test.go](go/libraries/doltcore/doltdb/foreign_key_test.go)
- [go/libraries/doltcore/doltdb/hooksdatabase.go](go/libraries/doltcore/doltdb/hooksdatabase.go)
- [go/libraries/doltcore/doltdb/root_val.go](go/libraries/doltcore/doltdb/root_val.go)
- [go/libraries/doltcore/doltdb/table.go](go/libraries/doltcore/doltdb/table.go)
- [go/libraries/doltcore/doltdb/table_test.go](go/libraries/doltcore/doltdb/table_test.go)
- [go/libraries/doltcore/doltdb/workingset.go](go/libraries/doltcore/doltdb/workingset.go)
- [go/libraries/doltcore/merge/keyless_integration_test.go](go/libraries/doltcore/merge/keyless_integration_test.go)
- [go/libraries/doltcore/merge/merge.go](go/libraries/doltcore/merge/merge.go)
- [go/libraries/doltcore/merge/merge_prolly_indexes.go](go/libraries/doltcore/merge/merge_prolly_indexes.go)
- [go/libraries/doltcore/merge/merge_prolly_rows.go](go/libraries/doltcore/merge/merge_prolly_rows.go)
- [go/libraries/doltcore/merge/merge_rows.go](go/libraries/doltcore/merge/merge_rows.go)
- [go/libraries/doltcore/merge/merge_schema.go](go/libraries/doltcore/merge/merge_schema.go)
- [go/libraries/doltcore/merge/merge_test.go](go/libraries/doltcore/merge/merge_test.go)
- [go/libraries/doltcore/merge/mutable_secondary_index.go](go/libraries/doltcore/merge/mutable_secondary_index.go)
- [go/libraries/doltcore/merge/schema_integration_test.go](go/libraries/doltcore/merge/schema_integration_test.go)
- [go/libraries/doltcore/merge/schema_merge_test.go](go/libraries/doltcore/merge/schema_merge_test.go)
- [go/libraries/doltcore/merge/violations_fk.go](go/libraries/doltcore/merge/violations_fk.go)
- [go/libraries/doltcore/merge/violations_fk_prolly.go](go/libraries/doltcore/merge/violations_fk_prolly.go)
- [go/libraries/doltcore/merge/violations_unique_prolly.go](go/libraries/doltcore/merge/violations_unique_prolly.go)
- [go/libraries/doltcore/remotestorage/chunk_store.go](go/libraries/doltcore/remotestorage/chunk_store.go)
- [go/libraries/doltcore/schema/check_coll.go](go/libraries/doltcore/schema/check_coll.go)
- [go/libraries/doltcore/schema/check_coll_test.go](go/libraries/doltcore/schema/check_coll_test.go)
- [go/libraries/doltcore/schema/col_coll.go](go/libraries/doltcore/schema/col_coll.go)
- [go/libraries/doltcore/schema/col_coll_test.go](go/libraries/doltcore/schema/col_coll_test.go)
- [go/libraries/doltcore/schema/collation_comparator.go](go/libraries/doltcore/schema/collation_comparator.go)
- [go/libraries/doltcore/schema/encoding/schema_marshaling.go](go/libraries/doltcore/schema/encoding/schema_marshaling.go)
- [go/libraries/doltcore/schema/encoding/schema_marshaling_test.go](go/libraries/doltcore/schema/encoding/schema_marshaling_test.go)
- [go/libraries/doltcore/schema/index.go](go/libraries/doltcore/schema/index.go)
- [go/libraries/doltcore/schema/index_coll.go](go/libraries/doltcore/schema/index_coll.go)
- [go/libraries/doltcore/schema/index_test.go](go/libraries/doltcore/schema/index_test.go)
- [go/libraries/doltcore/schema/integration_test.go](go/libraries/doltcore/schema/integration_test.go)
- [go/libraries/doltcore/schema/schema.go](go/libraries/doltcore/schema/schema.go)
- [go/libraries/doltcore/schema/schema_impl.go](go/libraries/doltcore/schema/schema_impl.go)
- [go/libraries/doltcore/schema/schema_test.go](go/libraries/doltcore/schema/schema_test.go)
- [go/libraries/doltcore/schema/tag.go](go/libraries/doltcore/schema/tag.go)
- [go/libraries/doltcore/sqle/database.go](go/libraries/doltcore/sqle/database.go)
- [go/libraries/doltcore/sqle/database_provider.go](go/libraries/doltcore/sqle/database_provider.go)
- [go/libraries/doltcore/sqle/database_provider_test.go](go/libraries/doltcore/sqle/database_provider_test.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_branch.go](go/libraries/doltcore/sqle/dprocedures/dolt_branch.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_conflicts_resolve.go](go/libraries/doltcore/sqle/dprocedures/dolt_conflicts_resolve.go)
- [go/libraries/doltcore/sqle/dsess/database_session_state.go](go/libraries/doltcore/sqle/dsess/database_session_state.go)
- [go/libraries/doltcore/sqle/dsess/session.go](go/libraries/doltcore/sqle/dsess/session.go)
- [go/libraries/doltcore/sqle/dsess/session_cache.go](go/libraries/doltcore/sqle/dsess/session_cache.go)
- [go/libraries/doltcore/sqle/dsess/session_state_adapter.go](go/libraries/doltcore/sqle/dsess/session_state_adapter.go)
- [go/libraries/doltcore/sqle/dsess/transactions.go](go/libraries/doltcore/sqle/dsess/transactions.go)
- [go/libraries/doltcore/sqle/dsess/variables.go](go/libraries/doltcore/sqle/dsess/variables.go)
- [go/libraries/doltcore/sqle/dtables/prolly_row_conv.go](go/libraries/doltcore/sqle/dtables/prolly_row_conv.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go](go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_harness.go](go/libraries/doltcore/sqle/enginetest/dolt_harness.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_queries.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_merge.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_merge.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_schema_merge.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_schema_merge.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_transaction_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_transaction_queries.go)
- [go/libraries/doltcore/sqle/index/dolt_index.go](go/libraries/doltcore/sqle/index/dolt_index.go)
- [go/libraries/doltcore/sqle/index/key_builder.go](go/libraries/doltcore/sqle/index/key_builder.go)
- [go/libraries/doltcore/sqle/index/key_builder_test.go](go/libraries/doltcore/sqle/index/key_builder_test.go)
- [go/libraries/doltcore/sqle/system_variables.go](go/libraries/doltcore/sqle/system_variables.go)
- [go/libraries/doltcore/sqle/tables.go](go/libraries/doltcore/sqle/tables.go)
- [go/libraries/doltcore/table/editor/creation/external_build_index.go](go/libraries/doltcore/table/editor/creation/external_build_index.go)
- [go/libraries/doltcore/table/editor/creation/index.go](go/libraries/doltcore/table/editor/creation/index.go)
- [go/serial/tag.fbs](go/serial/tag.fbs)
- [go/serial/workingset.fbs](go/serial/workingset.fbs)
- [go/store/chunks/chunk_store.go](go/store/chunks/chunk_store.go)
- [go/store/chunks/chunk_store_common_test.go](go/store/chunks/chunk_store_common_test.go)
- [go/store/chunks/memory_store.go](go/store/chunks/memory_store.go)
- [go/store/chunks/test_utils.go](go/store/chunks/test_utils.go)
- [go/store/constants/version.go](go/store/constants/version.go)
- [go/store/datas/commit.go](go/store/datas/commit.go)
- [go/store/datas/commit_test.go](go/store/datas/commit_test.go)
- [go/store/datas/database.go](go/store/datas/database.go)
- [go/store/datas/database_common.go](go/store/datas/database_common.go)
- [go/store/datas/database_test.go](go/store/datas/database_test.go)
- [go/store/datas/dataset.go](go/store/datas/dataset.go)
- [go/store/datas/dataset_test.go](go/store/datas/dataset_test.go)
- [go/store/datas/ref_closure.go](go/store/datas/ref_closure.go)
- [go/store/datas/refmap.go](go/store/datas/refmap.go)
- [go/store/datas/tag.go](go/store/datas/tag.go)
- [go/store/datas/tag_test.go](go/store/datas/tag_test.go)
- [go/store/datas/workingset.go](go/store/datas/workingset.go)
- [go/store/nbs/benchmarks/block_store_benchmarks.go](go/store/nbs/benchmarks/block_store_benchmarks.go)
- [go/store/nbs/benchmarks/file_block_store.go](go/store/nbs/benchmarks/file_block_store.go)
- [go/store/nbs/benchmarks/null_block_store.go](go/store/nbs/benchmarks/null_block_store.go)
- [go/store/nbs/generational_chunk_store.go](go/store/nbs/generational_chunk_store.go)
- [go/store/nbs/nbs_metrics_wrapper.go](go/store/nbs/nbs_metrics_wrapper.go)
- [go/store/nbs/store.go](go/store/nbs/store.go)
- [go/store/nbs/store_test.go](go/store/nbs/store_test.go)
- [go/store/prolly/sort/external.go](go/store/prolly/sort/external.go)
- [go/store/prolly/tree/blob_builder.go](go/store/prolly/tree/blob_builder.go)
- [go/store/prolly/tree/blob_builder_test.go](go/store/prolly/tree/blob_builder_test.go)
- [go/store/prolly/tree/blob_builder_unescape_test.go](go/store/prolly/tree/blob_builder_unescape_test.go)
- [go/store/prolly/tree/node_store.go](go/store/prolly/tree/node_store.go)
- [go/store/prolly/tree/prolly_fields.go](go/store/prolly/tree/prolly_fields.go)
- [go/store/prolly/tree/prolly_fields_test.go](go/store/prolly/tree/prolly_fields_test.go)
- [go/store/prolly/tree/testutils.go](go/store/prolly/tree/testutils.go)
- [go/store/types/format.go](go/store/types/format.go)
- [go/store/types/value_store.go](go/store/types/value_store.go)
- [go/store/val/adaptive_value.go](go/store/val/adaptive_value.go)
- [go/store/val/codec.go](go/store/val/codec.go)
- [go/store/val/codec_test.go](go/store/val/codec_test.go)
- [go/store/val/tuple_builder.go](go/store/val/tuple_builder.go)
- [go/store/val/tuple_builder_test.go](go/store/val/tuple_builder_test.go)
- [go/store/val/tuple_compare.go](go/store/val/tuple_compare.go)
- [go/store/val/tuple_descriptor.go](go/store/val/tuple_descriptor.go)
- [go/store/val/value_store.go](go/store/val/value_store.go)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts essential for understanding Dolt's implementation. It maps high-level version control and database concepts to their specific implementations in the Dolt source code.

## Core Version Control Concepts

### RootValue
The `RootValue` is the top-level object representing the entire state of a database at a specific point in time [go/libraries/doltcore/doltdb/root_val.go:58-59](). It acts as a container for all tables, schemas, foreign keys, and views [go/libraries/doltcore/doltdb/root_val.go:40-50](). In the storage layer, it is the value pointed to by every Dolt commit [go/libraries/doltcore/doltdb/root_val.go:57-58]().

### Working Set
A `WorkingSet` represents the uncommitted state of the database, including the `Working` root (current session state) and the `Staged` root (changes prepared for the next commit) [go/libraries/doltcore/doltdb/doltdb.go:47-52]().

### Commit
A `Commit` is an immutable snapshot of a `RootValue` with associated metadata (author, timestamp, message) and parent pointers, forming a Directed Acyclic Graph (DAG) [go/libraries/doltcore/doltdb/commit.go:1-20](). Dolt caches materialized commits in an LRU cache `commitCache` to speed up log traversal [go/libraries/doltcore/doltdb/doltdb.go:140-142]().

### Noms Bin Format (NBF)
The `NomsBinFormat` defines the serialization format used for chunks in storage [go/libraries/doltcore/sqle/tables.go:96-96](). It ensures compatibility across different versions of Dolt storage.

**Natural Language to Code Entity Space: Versioning**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database Snapshot"]
        B["Branch Head"]
        C["Uncommitted Changes"]
    end

    subgraph "Code Entity Space"
        A --> RV["doltdb.RootValue (Interface)"]
        B --> DS["dsess.DatabaseSessionState"]
        C --> WS["doltdb.WorkingSet"]
        
        RV --> DT["doltdb.Table"]
        DS --> BS["dsess.branchState"]
        WS --> WR["doltdb.Working (RootValue)"]
        WS --> SR["doltdb.Staged (RootValue)"]
    end
```
Sources: [go/libraries/doltcore/doltdb/root_val.go:58-59](), [go/libraries/doltcore/sqle/dsess/session.go:176-180](), [go/libraries/doltcore/doltdb/doltdb.go:47-52]()

---

## SQL Engine Integration

### DoltSession
`DoltSession` is the implementation of `sql.Session` used by Dolt [go/libraries/doltcore/sqle/dsess/session.go:48-48](). It manages session-local state, including the `DatabaseCache` and `DatabaseSessionState` for each active database [go/libraries/doltcore/sqle/dsess/session.go:64-66]().

### DatabaseSessionState
This structure tracks the state of a database within a specific session, including the current transaction, checked-out branch, and session-local caches [go/libraries/doltcore/sqle/dsess/session.go:176-180]().

### DoltTable
The `DoltTable` struct implements the `sql.Table` interface for the `go-mysql-server` engine [go/libraries/doltcore/sqle/tables.go:88-88](). It provides access to the underlying `prolly.Map` row data and handles schema overrides [go/libraries/doltcore/sqle/tables.go:92-94]().

### TableResolver
An interface used to resolve table names to `*doltdb.Table` objects [go/libraries/doltcore/doltdb/doltdb.go:98-104](). It handles case-insensitive resolution and "non-local" tables (tables that might exist on other branches/revisions) [go/libraries/doltcore/sqle/database.go:115-127]().

**Natural Language to Code Entity Space: SQL Execution**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["SQL Query"]
        S["User Session"]
        T["SQL Table"]
    end

    subgraph "Code Entity Space"
        Q --> GMS["go-mysql-server (External Engine)"]
        S --> DS["dsess.DoltSession"]
        T --> DT["sqle.DoltTable"]
        
        DS --> DP["sqle.DoltDatabaseProvider"]
        DP --> DB["sqle.Database"]
        DB --> TR["sqle.TableResolver"]
        DT --> DM["durable.Index (Prolly Map)"]
    end
```
Sources: [go/libraries/doltcore/sqle/dsess/session.go:48-48](), [go/libraries/doltcore/sqle/tables.go:88-88](), [go/libraries/doltcore/sqle/database_provider.go:55-55](), [go/libraries/doltcore/sqle/database.go:76-76]()

---

## Storage and Data Structures

### Prolly Tree
A probabilistic B-Tree (Prolly Tree) used as the primary data structure for storing rows and indexes [go/store/prolly/tree/prolly_fields.go:1-20](). Prolly trees are content-addressed and balanced based on the hash of the data, which makes them highly efficient for structural equality checks and diff operations [go/libraries/doltcore/merge/merge_prolly_rows.go:84-90]().

### NomsBlockStore (NBS)
The `NomsBlockStore` is the core content-addressable chunk store [go/store/nbs/store.go:97-97](). It manages the `memtable` (in-memory buffer), `tables` (on-disk chunk sources), and the `manifest` (metadata tracking current root and table files) [go/store/nbs/store.go:98-100]().

### Chunk
The fundamental unit of storage in Dolt, identified by a 20-byte hash [go/store/nbs/store.go:167-167](). Chunks are immutable and stored in NBS.

### Tuple
A serialized sequence of fields representing a row or a key in a Prolly Tree [go/store/val/tuple_descriptor.go:1-20](). Tuples are governed by a `TupleDescriptor` which defines the types and order of fields.

| Term | Implementation | Role |
| :--- | :--- | :--- |
| **Row Data** | `durable.ProllyMap` | High-level map interface for row storage [go/libraries/doltcore/merge/merge_prolly_rows.go:77-80]() |
| **Node Store** | `tree.NodeStore` | Cache and loader for Prolly Tree nodes [go/libraries/doltcore/doltdb/doltdb.go:131-131]() |
| **Manifest** | `nbs.manifest` | Tracks the root hash and active table files [go/store/nbs/store.go:99-99]() |
| **MemTable** | `nbs.memTable` | Buffers new chunks before flushing to disk [go/store/nbs/store.go:112-112]() |

Sources: [go/store/nbs/store.go:97-112](), [go/libraries/doltcore/doltdb/doltdb.go:131-131](), [go/store/val/tuple_descriptor.go:1-20]()

---

## Merging and Diffs

### Three-Way Merge
The algorithm used to combine changes from a `left` branch and a `right` branch based on a common `ancestor` (anc) [go/libraries/doltcore/merge/merge_prolly_rows.go:57-63]().

### TableMerger
A helper struct that manages the state of a merge for a specific table, including schema merging and conflict detection [go/libraries/doltcore/merge/merge_prolly_rows.go:59-59]().

### Conflict
A state where the same row was modified in incompatible ways on both branches being merged. Conflicts are stored in a special "artifacts" index within the table [go/libraries/doltcore/merge/merge_prolly_rows.go:192-196]().

**Data Flow: Three-Way Merge Execution**

```mermaid
graph TD
    A["Anc (Ancestor)"] --> Diff["threeWayDiffer"]
    L["Left (Ours)"] --> Diff
    R["Right (Theirs)"] --> Diff
    
    Diff --> PM["primaryMerger"]
    PM --> PB["patchBuffer"]
    
    subgraph "Validation"
        PB --> CV["checkValidator"]
        PB --> UV["uniqValidator"]
        PB --> NV["nullValidator"]
    end
    
    CV --> ME["mergeProllyTableData"]
    UV --> ME
    NV --> ME
    
    ME --> RT["Result Table"]
```
Sources: [go/libraries/doltcore/merge/merge_prolly_rows.go:149-221]()

---

## Jargon and Abbreviations

*   **GMS**: `go-mysql-server`. The SQL engine Dolt integrates with.
*   **NBF**: `Noms Bin Format`. The binary serialization version [go/libraries/doltcore/sqle/tables.go:96-96]().
*   **PK**: `Primary Key`.
*   **VRW**: `ValueReadWriter`. An interface for reading and writing Noms values [go/libraries/doltcore/doltdb/doltdb.go:130-130]().
*   **NS**: `NodeStore`. The storage layer for Prolly tree nodes [go/libraries/doltcore/doltdb/doltdb.go:131-131]().
*   **AS OF**: A SQL syntax extension used to query the database at a specific point in history (commit hash, branch, or timestamp) [go/libraries/doltcore/sqle/enginetest/dolt_queries.go:63-74]().

Sources: [go/libraries/doltcore/doltdb/doltdb.go:130-131](), [go/libraries/doltcore/sqle/enginetest/dolt_queries.go:63-74]()