<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 10 Git Engine · fetched 2026-11-13 -->

# Git Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/execution/create.go](app/api/controller/execution/create.go)
- [app/api/controller/githook/controller.go](app/api/controller/githook/controller.go)
- [app/api/controller/githook/extender.go](app/api/controller/githook/extender.go)
- [app/api/controller/githook/git.go](app/api/controller/githook/git.go)
- [app/api/controller/githook/post_receive.go](app/api/controller/githook/post_receive.go)
- [app/api/controller/githook/pre_receive.go](app/api/controller/githook/pre_receive.go)
- [app/api/controller/githook/pre_receive_process.go](app/api/controller/githook/pre_receive_process.go)
- [app/api/controller/githook/pre_receive_scan_secrets.go](app/api/controller/githook/pre_receive_scan_secrets.go)
- [app/api/controller/githook/print.go](app/api/controller/githook/print.go)
- [app/api/controller/githook/update.go](app/api/controller/githook/update.go)
- [app/api/controller/githook/wire.go](app/api/controller/githook/wire.go)
- [app/api/controller/repo/list_commit_tags.go](app/api/controller/repo/list_commit_tags.go)
- [app/api/controller/util.go](app/api/controller/util.go)
- [app/services/protection/rule_push.go](app/services/protection/rule_push.go)
- [app/services/protection/set_push.go](app/services/protection/set_push.go)
- [app/services/protection/verify_push.go](app/services/protection/verify_push.go)
- [git/api/blob.go](git/api/blob.go)
- [git/api/branch.go](git/api/branch.go)
- [git/api/cat-file.go](git/api/cat-file.go)
- [git/api/last_commit_cache.go](git/api/last_commit_cache.go)
- [git/api/service_pack.go](git/api/service_pack.go)
- [git/api/submodule.go](git/api/submodule.go)
- [git/api/tag.go](git/api/tag.go)
- [git/blob.go](git/blob.go)
- [git/command/builder.go](git/command/builder.go)
- [git/command/command.go](git/command/command.go)
- [git/command/option.go](git/command/option.go)
- [git/command/parser.go](git/command/parser.go)
- [git/command/parser_test.go](git/command/parser_test.go)
- [git/commit.go](git/commit.go)
- [git/hook/cli_core.go](git/hook/cli_core.go)
- [git/interface.go](git/interface.go)
- [git/mapping.go](git/mapping.go)
- [git/parser/lfs_pointers.go](git/parser/lfs_pointers.go)
- [git/parser/raw_object.go](git/parser/raw_object.go)
- [git/parser/raw_object_test.go](git/parser/raw_object_test.go)
- [git/pre_receive_pre_processor.go](git/pre_receive_pre_processor.go)
- [types/git.go](types/git.go)

</details>



The Git Engine is the core subsystem responsible for abstracting all interactions with the underlying Git binary and repository storage. It provides a clean, type-safe Go interface for high-level repository operations while managing the complexities of process execution, argument sanitization, and raw Git object parsing.

The engine is architected in layers, moving from high-level domain services to low-level command builders that interface directly with the `git` executable.

## Architecture Overview

The Git Engine follows a layered approach to isolate the rest of the application from Git's CLI-heavy nature:

1.  **Service Layer (`git.Service`)**: The entry point for the application. It handles parameter mapping and repository path resolution.
2.  **API Layer (`api.Git`)**: Implements specific Git logic (e.g., listing commits, creating tags) by combining multiple low-level Git commands [git/commit.go:92-110]().
3.  **Command Layer (`command.Command`)**: A robust builder pattern for executing Git commands. It handles argument validation and prevents command injection [git/command/command.go:36-62]().
4.  **Parser Layer (`parser`)**: Responsible for turning raw Git output (like `cat-file` or `diff` streams) into structured Go types [git/api/cat-file.go:233-241]().

### Component Relationship

The following diagram illustrates how a high-level request (like fetching a commit) flows through the system entities.

**Git Operation Flow**
```mermaid
graph TD
    subgraph "Controller Space"
        C["app/api/controller/repo/GetCommit"]
    end

    subgraph "Service Space"
        S["git.Service.GetCommit"]
        M["git.mapCommit"]
    end

    subgraph "API Space"
        A["api.Git.GetCommitFromRev"]
        CF["api.CatFileBatch"]
    end

    subgraph "Command Space"
        CB["command.New('cat-file')"]
        CR["command.Command.Run"]
    end

    C --> S
    S --> A
    A --> CF
    CF --> CB
    CB --> CR
    CR -- "Executes" --> GIT["/usr/bin/git"]
    A -- "Raw Bytes" --> P["git/parser.Object"]
    P --> M
    M --> S
```
Sources: [git/commit.go:92-110](), [git/api/cat-file.go:44-49](), [git/command/command.go:129-143]()

## Command Execution and Safety

All Git operations are executed via the `command` package. This package enforces security and correctness by using a `builder` that knows which flags are valid for specific Git sub-commands [git/command/builder.go:46-290]().

*   **Argument Validation**: Prevents malicious positional arguments (e.g., arguments starting with `-` that could be interpreted as flags) [git/command/builder.go:55-68]().
*   **Environment Management**: Injects necessary environment variables like `GIT_CONFIG_COUNT` for operation-specific configurations [git/command/command.go:64-70]().
*   **Process Lifecycle**: Manages `stdin/stdout` pipes and ensures processes are killed if the context is cancelled [git/command/command.go:166-176]().

Sources: [git/command/command.go:75-84](), [git/command/builder.go:25-30]()

## Core Abstractions

### Git Interface and Operations
The `git.Interface` defines the full contract for Git operations, including repository management, content browsing (trees, blobs, submodules), and history traversal [git/interface.go:24-133](). It also includes specialized services for diffing, merging, and revert operations [git/interface.go:96-113]().

For details, see [Git Interface and Operations](#10.1).

### Shared Repository Pattern
For operations that require a temporary workspace (like merges or complex commits), the engine uses the `SharedRepo` pattern. This creates a temporary bare repository that uses the source repository as an "alternate" object store to avoid expensive data copying.

*   **Alternates**: Uses `objects/info/alternates` to link to the source repo.
*   **Index Management**: Supports reading/writing to a temporary Git index without touching the main repository.

### Git Hooks and Protection
Gitness enforces policies at the Git protocol level using `pre-receive` and `post-receive` hooks. The `githook.Controller` manages these hooks, performing critical checks such as:
*   **Secret Scanning**: Using `scanSecrets` to detect sensitive data in incoming commits [app/api/controller/githook/pre_receive_scan_secrets.go:36-64]().
*   **Object Processing**: Validating file size limits and committer identity matching via `processObjects` [app/api/controller/githook/pre_receive_process.go:31-42]().
*   **Branch Protection**: Enforcing rules before references are updated [app/api/controller/githook/pre_receive.go:163-171]().

For details, see [Git Hooks and Push Protection](#10.2).

## Data Mapping

The engine maintains a strict separation between internal Git types and the API types used by the rest of the application. The `mapping.go` file contains the logic to convert between `api` types and the `git` package types [git/mapping.go:1-242]().

| Internal Type | API Type | Purpose |
| :--- | :--- | :--- |
| `git.Commit` | `types.Commit` | Represents a Git commit with Author/Committer info [git/commit.go:46-56](), [types/git.go:92-104]() |
| `git.Signature` | `types.Signature` | Identity and timestamp for Git actors [git/commit.go:62-65](), [types/git.go:129-132]() |
| `sha.SHA` | `sha.SHA` | Type-safe wrapper for 40-character hex strings [git/sha/sha.go]() |

**Entity Relationship: Code to Logic**
```mermaid
classDiagram
    class GitInterface {
        <<interface>>
        +GetCommit()
        +Diff()
        +Merge()
        +ScanSecrets()
    }
    class GithookController {
        +PreReceive()
        +PostReceive()
        +processObjects()
        +scanSecrets()
    }
    class RestrictedGIT {
        <<interface>>
        +IsAncestor()
        +ScanSecrets()
        +ProcessPreReceiveObjects()
    }
    class CommandBuilder {
        +New(name)
        +Run(ctx)
    }

    GithookController --> RestrictedGIT : uses for quarantine data
    GitInterface <|.. GitService : implements
    GitService --> CommandBuilder : uses
    GithookController --> GitReporter : reports events
```
Sources: [git/interface.go:24-133](), [app/api/controller/githook/controller.go:47-67](), [app/api/controller/githook/git.go:29-41](), [git/commit.go:92-110]()

---

