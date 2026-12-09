<!-- source: DeepWiki mcp.deepwiki.com · repo git-lfs/git-lfs · page 5 Configuration · fetched 2026-11-28 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [lfs/config.go](lfs/config.go)
- [lfs/config_test.go](lfs/config_test.go)

</details>



## Introduction

The Git LFS configuration system governs all aspects of how Git LFS behaves, including how it transfers files, which remotes it uses, and how it handles various operations. It integrates with Git's existing configuration architecture while adding LFS-specific settings and behaviors.

For information about endpoint URL configuration, see [URL Configuration](#5.3). For credential and authentication settings, see [Authentication](#5.2).

## Configuration Sources and Hierarchy

Git LFS reads configuration from multiple sources in order of precedence (highest to lowest):

1. **OS Environment Variables**: Override Git configuration settings
2. **Repository-specific `.git/config`**: Local repository settings
3. **Repository `.lfsconfig`**: LFS-specific settings in the repository
4. **Global user's `.gitconfig`**: User-specific settings
5. **System-wide Git configuration**: System defaults for all users

```mermaid
graph TD
    Command["Git LFS Command"] --> Config["Configuration"]
    Config --> GitEnv["Git Environment"]
    Config --> OsEnv["OS Environment"]
    GitEnv --> GitFetcher["Git Fetcher"]
    OsEnv --> OsFetcher["OS Fetcher"]
    GitFetcher --> SystemConfig["System .gitconfig"]
    GitFetcher --> GlobalConfig["User .gitconfig"]
    GitFetcher --> LfsConfig[".lfsconfig"]
    GitFetcher --> LocalConfig["Repository .git/config"]
    OsFetcher --> EnvVars["Environment Variables"]
```

Sources: [config/config.go:30-60](), [config/config.go:62-89]()

## Core Configuration Components

The configuration system consists of several layered components that work together to provide access to settings:

```mermaid
classDiagram
    class Configuration {
        +Os Environment
        +Git Environment
        +BasicTransfersOnly() bool
        +TusTransfersAllowed() bool
        +Remote() string
        +PushRemote() string
        +Remotes() []string
        +Extensions() map[string]Extension
    }
    
    class Environment {
        +Get(key string) (string, bool)
        +GetAll(key string) []string
        +Bool(key string, def bool) bool
        +Int(key string, def int) int
        +All() map[string][]string
    }
    
    class Fetcher {
        +Get(key string) (string, bool)
        +GetAll(key string) []string
        +All() map[string][]string
    }
    
    Configuration --> Environment : contains
    Environment --> Fetcher : uses
```

1. **`Configuration` struct**: The main configuration object that coordinates access to all settings
2. **`Environment` interface**: Provides typed access to configuration values with conversion utilities
3. **`Fetcher` interface**: Low-level interface for retrieving raw configuration values from various sources
4. **Implementations**:
   - `OsFetcher`: Accesses environment variables
   - `GitFetcher`: Accesses Git configuration files
   - `mapFetcher`: In-memory configuration (primarily for testing)

Sources: [config/config.go:30-60](), [config/environment.go:14-46](), [config/fetcher.go:3-22]()

## Common Configuration Settings

### Basic Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `lfs.url` | string | - | Default endpoint for LFS API |
| `lfs.pushurl` | string | - | Endpoint for LFS push operations |
| `lfs.basictransfersonly` | bool | false | Only use basic HTTP transfers |
| `lfs.tustransfers` | bool | false | Use TUS protocol for transfers |
| `lfs.skipdownloaderrors` | bool | false | Skip errors during downloads |
| `lfs.transfer.batchSize` | int | 0 | Batch size for transfers |

Sources: [config/config.go:182-196](), [config/config.go:334-336]()

### Fetch and Prune Settings

Git LFS has specific configuration for fetch and prune operations managed by the `FetchPruneConfig` struct:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `lfs.fetchrecentrefsdays` | int | 7 | Days of recent refs to fetch |
| `lfs.fetchrecentremoterefs` | bool | true | Fetch recent remote refs |
| `lfs.fetchrecentcommitsdays` | int | 0 | Days of recent commits to fetch |
| `lfs.fetchrecentalways` | bool | false | Always fetch recent |
| `lfs.pruneoffsetdays` | int | 3 | Additional days to keep objects |
| `lfs.pruneverifyremotealways` | bool | false | Always verify with remote before pruning |
| `lfs.pruneremotetocheck` | string | "origin" | Remote to check for verification |

Sources: [lfs/config.go:6-30](), [lfs/config.go:32-49]()

### Remote Configuration

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `remote.lfsdefault` | string | - | Default remote for LFS operations |
| `branch.<name>.remote` | string | - | Remote for specific branch |
| `remote.lfspushdefault` | string | - | Default remote for push operations |
| `remote.pushdefault` | string | - | Git default push remote |
| `lfs.remote.autodetect` | bool | false | Auto-detect remote |
| `lfs.remote.searchall` | bool | false | Search all remotes for objects |

Sources: [config/config.go:227-286]()

## Configuration Access Flow

The configuration system uses lazy loading and thread-safe access to improve performance:

```mermaid
sequenceDiagram
    participant Client as "Git LFS Command"
    participant Config as "Configuration"
    participant GitEnv as "Git Environment"
    participant Fetcher as "Git Fetcher"
    
    Client->>Config: Bool("lfs.basictransfersonly", false)
    Config->>GitEnv: Bool("lfs.basictransfersonly", false)
    GitEnv->>GitEnv: Load() (lazy loading)
    GitEnv->>Fetcher: readGitConfig()
    Fetcher-->>GitEnv: configuration values
    GitEnv->>Fetcher: Get("lfs.basictransfersonly")
    Fetcher-->>GitEnv: "true"
    GitEnv->>GitEnv: Convert to bool
    GitEnv-->>Config: true
    Config-->>Client: true
```

Sources: [config/delayed_environment.go:1-69](), [config/config.go:527-542]()

## Remote Selection Logic

Git LFS uses sophisticated logic to determine which remote to use for operations:

```mermaid
flowchart TD
    Start["Remote() called"] --> CurrentBranch["Get current branch"]
    CurrentBranch --> BranchRemote{"branch.<name>.remote\ndefined?"}
    BranchRemote -->|Yes| UseBranchRemote["Use branch.<name>.remote"]
    BranchRemote -->|No| LfsDefault{"remote.lfsdefault\ndefined?"}
    LfsDefault -->|Yes| UseLfsDefault["Use remote.lfsdefault"]
    LfsDefault -->|No| SingleRemote{"Only one remote\ndefined?"}
    SingleRemote -->|Yes| UseSingleRemote["Use that remote"]
    SingleRemote -->|No| UseOrigin["Use 'origin'"]
```

For push operations, a similar but distinct logic applies, checking additional settings like `branch.<name>.pushRemote`, `remote.lfspushdefault`, and `remote.pushDefault`.

Sources: [config/config.go:241-263](), [config/config.go:265-287]()

## Environment Variable Overrides

Several environment variables can override Git config:

| Environment Variable | Corresponding Git Config | Description |
|---------------------|--------------------------|-------------|
| `GIT_LFS_SKIP_DOWNLOAD_ERRORS` | `lfs.skipdownloaderrors` | Skip errors during downloads |
| `GIT_LFS_SET_LOCKABLE_READONLY` | `lfs.setlockablereadonly` | Set lockable files as read-only |
| `GIT_LFS_FORCE_PROGRESS` | `lfs.forceprogress` | Force progress output |
| `GIT_COMMITTER_NAME` | `user.name` | Committer name |
| `GIT_COMMITTER_EMAIL` | `user.email` | Committer email |
| `GIT_AUTHOR_NAME` | `user.name` | Author name |
| `GIT_AUTHOR_EMAIL` | `user.email` | Author email |

Sources: [config/config.go:334-344](), [config/config.go:571-606]()

## Extension Configuration

Git LFS supports extensions for custom filtering:

| Setting | Type | Description |
|---------|------|-------------|
| `lfs.extension.<name>.clean` | string | Command to run for clean filter |
| `lfs.extension.<name>.smudge` | string | Command to run for smudge filter |
| `lfs.extension.<name>.priority` | int | Priority of extension (higher = run first) |

Sources: [config/git_fetcher.go:52-81]()

## Security Considerations

Git LFS includes security mechanisms to prevent loading unsafe configuration from untrusted sources:

- Only specific keys are considered safe in `.lfsconfig` files
- Unsafe keys are ignored with a warning
- The safe keys list is defined in the code

Sources: [config/git_fetcher.go:95-110](), [config/git_fetcher.go:186-195]()

## File System and Repository Settings

Git LFS configuration also controls how it interacts with the file system:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `lfs.storage` | string | - | Custom LFS storage location |
| `core.sharedrepository` | string | "umask" | Repository permissions model |
| `core.hooksPath` | string | - | Custom hooks directory |

The `core.sharedrepository` setting can be set to values like "group", "all", or octal permission values to control file permissions.

Sources: [config/config.go:91-121](), [config/config.go:432-452](), [config/config.go:346-364]()

## Examples

### Basic Configuration

```bash
# Set default LFS endpoint
git config lfs.url https://lfs.example.com/repo

# Configure transfer behavior
git config lfs.basictransfersonly true

# Set file permissions
git config core.sharedrepository group
```

### Remote Configuration

```bash
# Set specific remote for LFS
git config remote.origin.lfsurl https://lfs.example.com/repo

# Set default LFS remote
git config remote.lfsdefault upstream

# Configure push remote
git config remote.lfspushdefault production
```

### Fetch and Prune Configuration

```bash
# Configure fetch behavior
git config lfs.fetchrecentrefsdays 14
git config lfs.fetchrecentcommitsdays 7
git config lfs.pruneoffsetdays 3
git config lfs.pruneverifyremotealways true
```

### File Path Configuration

```bash
# Set custom storage location
git config lfs.storage /path/to/lfs/objects

# Set custom hooks path (Git 2.9.0+)
git config core.hooksPath /path/to/hooks
```

---

