<!-- source: DeepWiki mcp.deepwiki.com · repo dolthub/dolt · page 7 Remote Operations · fetched 2026-11-19 -->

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

