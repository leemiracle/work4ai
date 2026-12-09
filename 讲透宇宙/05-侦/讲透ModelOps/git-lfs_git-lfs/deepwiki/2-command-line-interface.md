<!-- source: DeepWiki mcp.deepwiki.com · repo git-lfs/git-lfs · page 2 Command Line Interface · fetched 2026-11-28 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/command_checkout.go](commands/command_checkout.go)
- [commands/command_clone.go](commands/command_clone.go)
- [commands/command_env.go](commands/command_env.go)
- [commands/command_fetch.go](commands/command_fetch.go)
- [commands/command_pre_push.go](commands/command_pre_push.go)
- [commands/command_prune.go](commands/command_prune.go)
- [commands/command_pull.go](commands/command_pull.go)
- [commands/command_push.go](commands/command_push.go)
- [commands/commands.go](commands/commands.go)
- [commands/uploader.go](commands/uploader.go)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config/delayed_environment.go](config/delayed_environment.go)
- [config/environment.go](config/environment.go)
- [config/environment_test.go](config/environment_test.go)
- [config/fetcher.go](config/fetcher.go)
- [config/git_fetcher.go](config/git_fetcher.go)
- [config/map_fetcher.go](config/map_fetcher.go)
- [config/os_fetcher.go](config/os_fetcher.go)
- [docs/proposals/ntlm.md](docs/proposals/ntlm.md)
- [lfs/gitfilter_smudge.go](lfs/gitfilter_smudge.go)

</details>



This document provides a comprehensive overview of the Git LFS command-line interface, its architecture, main commands, and execution flow. For information about how Git LFS integrates with Git filters, see [Git Integration](#4).

## Command Architecture and Registration

Git LFS implements a command-line interface using the Cobra command framework, which enables a structured approach to command registration and execution. Each command is registered during initialization and follows a consistent pattern for parsing arguments, validating input, and executing operations.

```mermaid
graph TD
    CLI["git lfs command"] --> Cobra["Command Parser\n(cobra)"]
    Cobra --> CommandRegistry["Command Registry\nRegisterCommand()"]
    
    CommandRegistry --> FetchCmd["fetch command"]
    CommandRegistry --> PushCmd["push command"]
    CommandRegistry --> PullCmd["pull command"] 
    CommandRegistry --> CheckoutCmd["checkout command"]
    CommandRegistry --> CloneCmd["clone command"]
    CommandRegistry --> PruneCmd["prune command"]
    CommandRegistry --> TrackCmd["track command"]
    
    FetchCmd & PushCmd & PullCmd & CheckoutCmd --> Setup["setupRepository()"]
    
    Setup --> Config["cfg: Configuration"]
    Config --> GitConfig["cfg.Git: Git Config"]
    Config --> OsConfig["cfg.Os: Environment"]
    
    FetchCmd & PullCmd --> DLQueue["Download Queue"]
    PushCmd --> ULQueue["Upload Queue"]
    
    DLQueue & ULQueue --> TransferQueue["TransferQueue"]
    TransferQueue --> Manifest["Transfer Manifest"]
    Manifest --> Adapters["Transfer Adapters"]
    
    FetchCmd & PushCmd & PullCmd --> Scanner["GitScanner"]
    Scanner --> Pointers["LFS Pointers"]
    
    Adapters --> API["LFS API Client"]
    API --> Remote["Remote LFS Server"]
```

Sources: [commands/commands.go:27-45](), [commands/command_fetch.go:453-464](), [commands/command_push.go:170-177]()

### Command Registration Pattern

Commands are registered through an initialization pattern where each command file has an `init()` function that registers the command using `RegisterCommand`. For example, the fetch command:

```mermaid
graph LR
    Init["init() function"] --> Register["RegisterCommand()"]
    Register --> Name["Command Name\n(e.g., 'fetch')"]
    Register --> Handler["Command Handler\n(e.g., fetchCommand)"]
    Register --> FlagSetup["Flag Setup Function\n(defines command options)"]
```

Sources: [commands/command_fetch.go:453-464]()

### Command Execution Flow

When a Git LFS command is executed, it follows a common execution pattern:

```mermaid
sequenceDiagram
    participant User
    participant Command as LFS Command
    participant Setup as Repository Setup
    participant Scanner as Git Scanner
    participant Queue as Transfer Queue
    participant Server as LFS Server
    
    User->>Command: git lfs command
    Command->>Setup: setupRepository()
    Setup-->>Command: Repository context
    
    alt fetch/pull command
        Command->>Scanner: Scan references
        Scanner-->>Command: LFS pointers
        Command->>Queue: Create download queue
        Command->>Queue: Add transfers
        Queue->>Server: Batch API request
        Server-->>Queue: Download URLs
        Queue->>Server: Download objects
        Server-->>Queue: Object content
        Queue-->>Command: Downloaded files
    else push command
        Command->>Scanner: Scan references
        Scanner-->>Command: LFS pointers
        Command->>Queue: Create upload queue
        Command->>Queue: Add transfers
        Queue->>Server: Batch API request
        Server-->>Queue: Upload URLs
        Queue->>Server: Upload objects
        Server-->>Queue: Upload confirmation
        Queue-->>Command: Upload status
    end
    
    Command-->>User: Command output
```

Sources: [commands/commands.go:309-360](), [commands/command_fetch.go:90-180](), [commands/command_push.go:37-89]()

## Core Commands

Git LFS provides several essential commands for managing large files in Git repositories:

### Fetch Command

The fetch command downloads LFS objects from a remote repository:

```
git lfs fetch [options] [remote] [refs...]
```

Key options:
- `--recent` - Fetch objects from recent refs
- `--all` - Fetch all LFS objects
- `--include`/`--exclude` - Filter paths
- `--prune` - Prune old objects after fetching

The command identifies pointers in the specified refs (or current ref by default), and downloads the corresponding objects from the remote server.

Sources: [commands/command_fetch.go:90-180]()

### Push Command

The push command uploads LFS objects to a remote repository:

```
git lfs push [options] [remote] [refs...]
```

Key options:
- `--all` - Push all objects
- `--object-id` - Push specific objects by OID
- `--dry-run` - Show what would be pushed without pushing

The push command scans Git references to identify LFS pointers, uploads the corresponding large files to the server, and ensures they're available for others to fetch.

Sources: [commands/command_push.go:25-177](), [commands/uploader.go:21-47]()

### Pull Command

The pull command combines fetch and checkout operations:

```
git lfs pull [options] [remote]
```

Key options:
- `--include`/`--exclude` - Filter paths to pull

Pull downloads LFS objects and updates the working directory in a single operation.

Sources: [commands/command_pull.go:19-158]()

### Checkout Command

The checkout command updates working files with contents from LFS objects:

```
git lfs checkout [options] [files...]
```

Key options:
- `--to` - Checkout to specific path
- `--base`/`--ours`/`--theirs` - Conflict resolution options

Checkout is useful for updating the working directory or resolving merge conflicts involving LFS objects.

Sources: [commands/command_checkout.go:24-174]()

### Clone Command

The clone command clones a Git repository and sets up LFS:

```
git lfs clone [options] [repository] [directory]
```

It supports all standard Git clone options plus initializes LFS for the new repository.

Sources: [commands/command_clone.go:24-173]()

### Prune Command

The prune command removes old LFS objects from local storage:

```
git lfs prune [options]
```

Key options:
- `--dry-run` - Show what would be pruned without removing
- `--verify-remote` - Verify objects exist on remote before pruning
- `--recent` - Include recent objects in pruning

Prune helps manage local storage by removing objects that are no longer referenced.

Sources: [commands/command_prune.go:39-617]()

## Repository and Configuration Setup

Commands typically begin by setting up the repository context and loading configuration:

```mermaid
graph TD
    Command["Command Handler"] --> Setup["setupRepository()"]
    Setup --> CheckInRepo["requireInRepo()"]
    Setup --> CheckBare["Check if bare repo"]
    Setup --> VerifyVersion["verifyRepositoryVersion()"]
    Setup --> ChangeDir["changeToWorkingCopy()"]
    
    Setup --> Access["Access Configuration"]
    Access --> GitConfig["Git Configuration\n.gitconfig, .lfsconfig"]
    Access --> EnvConfig["Environment Variables\nGIT_LFS_*"]
```

Sources: [commands/commands.go:309-360](), [config/config.go:30-79]()

## Error Handling and Output

Git LFS uses a consistent approach to error handling and user output:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `Error()` | Print error without exiting | [commands/commands.go:201-207]() |
| `Print()` | Print formatted message | [commands/commands.go:211-217]() |
| `Exit()` | Print error and exit | [commands/commands.go:220-223]() |
| `ExitWithError()` | Exit with detailed error | [commands/commands.go:227-229]() |

For long-running operations, Git LFS provides progress reporting through `tasklog.Logger` and `tq.Meter`.

Sources: [commands/commands.go:199-267](), [commands/command_fetch.go:71-75]()

## Transfer System Integration

Commands that transfer data (fetch, push, pull) use the Transfer Queue system:

```mermaid
graph TD
    Command["Command\nfetch/push/pull"] --> TransferQueue["TransferQueue\ntq.NewTransferQueue()"]
    TransferQueue --> Manifest["Manifest\ngetTransferManifest()"]
    Manifest --> Endpoints["Endpoints\nGetEndpoint()"]
    Manifest --> Adapters["Transfer Adapters"]
    
    Command --> Scanner["GitScanner\nlfs.NewGitScanner()"]
    Scanner --> Pointers["LFS Pointers\nlfs.WrappedPointer"]
    
    TransferQueue --> Add["Add transfers\nqueue.Add()"]
    TransferQueue --> Wait["Wait for completion\nqueue.Wait()"]
    TransferQueue --> Errors["Handle errors\nqueue.Errors()"]
```

Sources: [commands/commands.go:47-68](), [commands/command_fetch.go:377-417](), [commands/command_push.go:37-89]()

## Configuration System

The Configuration system provides access to Git and environment configuration:

```mermaid
graph TD
    Config["Configuration\nconfig.Configuration"] --> GitEnv["Git Environment\ncfg.Git"]
    Config --> OsEnv["OS Environment\ncfg.Os"]
    
    GitEnv --> GitConfig["Git Config\n.gitconfig"]
    GitEnv --> LfsConfig["LFS Config\n.lfsconfig"]
    
    OsEnv --> EnvVars["Environment Variables\nGIT_LFS_*"]
    
    Config --> Filesystem["Filesystem\ncfg.Filesystem()"]
    Config --> Remote["Remote\ncfg.Remote()"]
    Config --> CurrentRef["CurrentRef\ncfg.CurrentRef()"]
```

Sources: [config/config.go:30-79](), [config/environment.go:8-127]()

## Summary

Git LFS's command-line interface is built on a modular architecture with consistent patterns for command registration, execution, and error handling. Commands follow a common flow of setting up repository context, executing command-specific logic, and managing transfers of large files between the local repository and remote server.

Sources: [commands/commands.go:1-545](), [config/config.go:1-673](), [commands/command_fetch.go:1-465](), [commands/command_push.go:1-178]()

---

