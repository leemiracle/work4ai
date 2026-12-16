<!-- source: DeepWiki mcp.deepwiki.com · repo dolthub/dolt · page 4 Version Control System · fetched 2026-11-19 -->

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

