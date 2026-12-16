<!-- source: DeepWiki mcp.deepwiki.com · repo dolthub/dolt · page 1 Dolt Overview · fetched 2026-11-19 -->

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

