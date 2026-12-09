<!-- source: DeepWiki mcp.deepwiki.com · repo git-lfs/git-lfs · page 4 Git Integration · fetched 2026-11-28 -->

# Git Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/command_clean.go](commands/command_clean.go)
- [commands/command_filter_process.go](commands/command_filter_process.go)
- [commands/command_logs.go](commands/command_logs.go)
- [commands/command_smudge.go](commands/command_smudge.go)
- [git/git.go](git/git.go)
- [git/git_test.go](git/git_test.go)
- [lfs/lfs_test.go](lfs/lfs_test.go)
- [lfs/pointer.go](lfs/pointer.go)
- [lfs/pointer_test.go](lfs/pointer_test.go)
- [lfs/scanner_git_test.go](lfs/scanner_git_test.go)
- [t/cmd/util/testutils.go](t/cmd/util/testutils.go)
- [t/t-fetch-recent.sh](t/t-fetch-recent.sh)
- [t/t-prune-worktree.sh](t/t-prune-worktree.sh)
- [t/t-prune.sh](t/t-prune.sh)

</details>



This page explains how Git LFS integrates with Git to handle large files efficiently. Git LFS uses several integration points with Git to intercept large files, store them outside the Git repository, and replace them with lightweight pointer files. 

For information about the LFS storage system and transfer mechanisms, see [Transfer System](#3).

## Core Integration Mechanisms

Git LFS integrates with Git through several key mechanisms:

```mermaid
graph TD
    subgraph "Git Commands"
        GitAdd["git add"]
        GitCheckout["git checkout"]
        GitClone["git clone"]
        GitFetch["git fetch"]
    end
    
    subgraph "Git LFS Integration Points"
        Filters["Git Filters"]
        RefHandling["Reference Handling"]
        RepoOps["Repository Operations"]
        GitCmd["Git Command Execution"]
        PtrSystem["Pointer System"]
        Config["Configuration"]
    end
    
    GitAdd --> Filters
    GitCheckout --> Filters
    Filters -->|"Clean"| PtrSystem
    Filters -->|"Smudge"| PtrSystem
    GitFetch --> RefHandling
    GitClone --> RepoOps
    PtrSystem -->|"Store/Retrieve"| Objects["LFS Object Storage"]
    Config --> Filters
    GitCmd -->|"Execute with\nLFS disabled"| Git["Git"]
```

Sources: 
- [git/git.go:1-138]()
- [commands/command_smudge.go:1-32]()
- [commands/command_filter_process.go:1-48]()

## Git Filter System

Git LFS leverages Git's content filtering system to intercept files during file operations. This filtering happens through three primary mechanisms:

### Clean and Smudge Filters

The Git filter system operates through two main operations:

1. **Clean Filter**: Runs during staging (`git add`) to convert large files to pointers
   - Receives file content from Git
   - Calculates SHA-256 hash
   - Stores original file in LFS storage
   - Returns pointer file to Git for committing

2. **Smudge Filter**: Runs during checkout to convert pointers back to content
   - Receives pointer file from Git
   - Fetches actual content from LFS storage
   - Returns content to Git for writing to working directory

```mermaid
sequenceDiagram
    participant Git as "Git"
    participant GitLFS as "Git LFS Filter"
    participant Storage as "LFS Storage"
    
    Note over Git,GitLFS: Clean Process (git add)
    Git->>GitLFS: Send file content
    GitLFS->>Storage: Store content
    GitLFS->>Git: Return pointer file
    
    Note over Git,GitLFS: Smudge Process (git checkout)
    Git->>GitLFS: Send pointer file
    GitLFS->>Storage: Request content
    Storage->>GitLFS: Return content
    GitLFS->>Git: Return original file
```

Sources:
- [commands/command_clean.go:25-91]()
- [commands/command_smudge.go:25-147]()

### Filter-Process Protocol

Git 2.11+ introduced a more efficient filter protocol that Git LFS implements:

- Uses a single long-running process instead of invoking filter for each file
- Supports streaming data without temporary files
- Allows delayed smudge operations for better performance 
- Handles both clean and smudge operations in one process

The filter-process implementation handles negotiation with Git about capabilities and processes file content in a streaming fashion.

Sources:
- [commands/command_filter_process.go:34-216]()

## Git References and Repository Architecture

Git LFS interacts extensively with Git's reference system and repository architecture.

### Reference Types

Git LFS defines and handles different types of Git references:

```mermaid
classDiagram
    class Ref {
        +String Name
        +RefType Type
        +String Sha
        +Refspec() String
    }
    
    class RefType {
        <<enumeration>>
        RefTypeLocalBranch
        RefTypeRemoteBranch
        RefTypeLocalTag
        RefTypeHEAD
        RefTypeOther
        +Prefix() (String, bool)
    }
    
    Ref --> RefType
```

Sources:
- [git/git.go:31-46]()
- [git/git.go:103-126]()

### Reference Operations

Git LFS provides functions for working with references including:

- `ResolveRef(ref string)`: Resolves a reference name to a full `Ref` struct with SHA
- `CurrentRef()`: Gets the current HEAD reference
- `CurrentRemoteRef()`: Gets the remote reference for the current branch
- `LocalRefs()`: Lists all local branches and tags

Sources:
- [git/git.go:341-377]()
- [git/git.go:379-429]()
- [git/git.go:507-542]()

### Repository Inspection

Git LFS needs to navigate Git repositories to function properly:

- `RootDir()`: Finds the root directory of a Git repository
- `GitDir()`: Finds the `.git` directory
- `GitCommonDir()`: Finds the common `.git` directory (for worktrees)
- `GetAllWorktrees()`: Lists all worktrees in a repository

This functionality allows Git LFS to operate correctly regardless of where commands are run within a repository.

Sources:
- [git/git.go:797-905]()
- [git/git.go:907-1090]()

## Git Command Execution

Git LFS frequently needs to execute Git commands and process their output:

### Command Execution Functions

Git LFS provides several utility functions for running Git commands:

- `git()`: Runs Git with LFS filters enabled
- `gitNoLFS()`: Runs Git with LFS filters disabled
- Variants like `gitSimple()`, `gitBuffered()` for different output handling

When Git LFS runs Git commands, it typically disables LFS filters to avoid circular dependencies:

```go
// Prepend Git config instructions to disable Git LFS filter
func gitConfigNoLFS(args ...string) []string {
    return append([]string{
        "-c", fmt.Sprintf("filter.lfs.smudge=%v", filterOverride),
        "-c", fmt.Sprintf("filter.lfs.clean=%v", filterOverride),
        "-c", "filter.lfs.process=",
        "-c", "filter.lfs.required=false",
    }, args...)
}
```

Sources:
- [git/git.go:180-212]()
- [git/git.go:219-234]()

## Pointer System

The pointer system is central to Git LFS's operation. A pointer is a small text file stored in Git that references a large file stored in LFS.

### Pointer Structure

A pointer is formatted as a simple text file:

```
version https://git-lfs.github.com/spec/v1
oid sha256:4d7a214614ab2935c943f9e0ff69d22eadbb8f32b1258daaa5e2ca24d17e2393
size 12345
```

The pointer structure includes:
- Version information
- OID (SHA-256 hash) of the file
- Size of the file
- Optional extension information

```mermaid
classDiagram
    class Pointer {
        +String Version
        +String Oid
        +int64 Size
        +String OidType
        +PointerExtension[] Extensions
        +bool Canonical
        +Encode(writer) (int, error)
        +Encoded() String
    }
    
    class PointerExtension {
        +String Name
        +int Priority
        +String Oid
        +String OidType
    }
    
    Pointer --> PointerExtension
```

Sources:
- [lfs/pointer.go:20-59]()
- [lfs/pointer.go:65-91]()

### Pointer Operations

Git LFS provides functions for working with pointers:

- `DecodePointer()`: Parses a pointer from content
- `EncodePointer()`: Creates pointer text from a pointer object
- `DecodeFrom()`: Decodes a pointer from a reader and returns the remainder

Sources:
- [lfs/pointer.go:116-150]()
- [lfs/pointer.go:88-90]()

## Prune System

Git LFS provides functionality to clean up unnecessary objects from the local storage:

### Prune Operation

The prune system:
1. Scans the Git repository for all references to LFS objects
2. Identifies objects that are no longer referenced
3. Removes local objects based on retention policies

The prune behavior is controlled by Git configuration settings:

- `lfs.pruneoffsetdays`: Additional days to retain objects beyond their last reference
- `lfs.fetchrecentrefsdays`: Days to retain objects for recent references
- `lfs.fetchrecentcommitsdays`: Days to retain objects for recent commits

Sources:
- [t/t-prune.sh:3-96]()
- [t/t-prune-worktree.sh:7-227]()

## Integration with Git Configuration

Git LFS reads and sets Git configuration options to control its behavior:

### Configuration Operations

- Reading configuration from Git using `git config` commands
- Setting LFS-specific configuration values
- Respecting Git configuration hierarchy (local, global, system)

### LFS-Specific Configuration

Git LFS defines many configuration settings:

| Configuration | Purpose | Default |
|---------------|---------|---------|
| `lfs.url` | URL for LFS server endpoint | Derived from Git remote |
| `lfs.pushurl` | URL for LFS push operations | Same as `lfs.url` |
| `lfs.fetchrecentrefsdays` | Days to consider refs recent | 7 |
| `lfs.fetchrecentcommitsdays` | Days to consider commits recent | 0 |
| `lfs.fetchexclude` | Paths to exclude from fetching | None |
| `lfs.pruneoffsetdays` | Additional retention days | 3 |
| `lfs.skipsmudge` | Skip smudge filter on checkout | false |
| `lfs.largefilewarning` | Show warnings for large files | true (for Git < 2.34.0) |

Sources:
- [git/git.go:383-429]()
- [commands/command_smudge.go:153-156]()
- [commands/command_filter_process.go:63-64]()
- [t/t-fetch-recent.sh:80-202]()

## How Git Integration Works in Practice

When a user interacts with a Git repository containing LFS objects, the integration works as follows:

1. During **checkout**:
   - Git reads pointer files from the repository
   - Git invokes the LFS smudge filter
   - LFS recognizes pointers and fetches actual content
   - Original files appear in the working directory

2. During **staging** (git add):
   - Git passes file content to the LFS clean filter
   - LFS checks if files match tracking patterns
   - If tracked, LFS stores content and returns a pointer
   - Git commits the pointer file

3. During **push/fetch**:
   - Git pushes/fetches pointer files normally
   - Git LFS hooks or post-operations transfer actual content

This integration allows Git to maintain its efficient handling of repository history while LFS handles the large binary content separately.

Sources:
- [git/git.go:200-213]()
- [commands/command_smudge.go:86-147]()
- [commands/command_clean.go:27-91]()
- [commands/command_filter_process.go:74-215]()

---

