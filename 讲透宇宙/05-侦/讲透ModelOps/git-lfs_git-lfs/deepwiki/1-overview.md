<!-- source: DeepWiki mcp.deepwiki.com · repo git-lfs/git-lfs · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.ruby-version](.ruby-version)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALLING.md](INSTALLING.md)
- [Makefile](Makefile)
- [README.md](README.md)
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
- [config/version.go](config/version.go)
- [debian/changelog](debian/changelog)
- [docs/README.md](docs/README.md)
- [docs/howto/release-git-lfs.md](docs/howto/release-git-lfs.md)
- [docs/spec.md](docs/spec.md)
- [git-lfs.go](git-lfs.go)
- [git-lfs_windows.go](git-lfs_windows.go)
- [git-lfs_windows_arm64.go](git-lfs_windows_arm64.go)
- [lfs/gitfilter_smudge.go](lfs/gitfilter_smudge.go)
- [lfs/lfs.go](lfs/lfs.go)
- [rpm/SPECS/git-lfs.spec](rpm/SPECS/git-lfs.spec)
- [script/build-git](script/build-git)
- [script/macos/manifest.json](script/macos/manifest.json)
- [script/update-version](script/update-version)
- [script/windows-installer/inno-setup-git-lfs-installer.iss](script/windows-installer/inno-setup-git-lfs-installer.iss)
- [versioninfo.json](versioninfo.json)

</details>



Git LFS (Large File Storage) is an extension for Git designed to handle large binary files efficiently. It works by replacing large files in the Git repository with text-based pointer files, while storing the actual file content on a remote server. This approach allows repositories to maintain reasonable sizes and performance, even when managing large assets like graphics, videos, and datasets.

This page provides a high-level overview of Git LFS's architecture, core concepts, and workflows. For specific installation instructions, see [Installation and Setup](#1.2), and for details on the command-line interface, see [Command Line Interface](#2).

## Core Concepts

### Pointers and Objects

The central concept in Git LFS is the separation of metadata (tracked in Git) from large file content (stored separately):

1. **Pointer Files**: Small text files stored in the Git repository that reference a large file. They contain the object ID (OID), file size, and version information.
2. **LFS Objects**: The actual content of large files, stored in the Git LFS server or local cache.

Pointer files have a standardized format:

```
version https://git-lfs.github.com/spec/v1
oid sha256:4d7a214614ab2935c943f9e0ff69d22eadbb8f32b1258daaa5e2ca24d17e2393
size 12345
```

Sources: [docs/spec.md:9-58](), [lfs/lfs.go:106-130]()

### Clean and Smudge Filters

Git LFS integrates with Git's filter system to intercept operations that deal with large files:

1. **Clean Filter**: Converts a large file to a pointer file when adding to Git (e.g., during `git add`)
2. **Smudge Filter**: Converts a pointer file back to the actual content when checking out files (e.g., during `git checkout`)
3. **Filter Process**: An optimization that keeps a long-running process instead of starting a new process for each file

Sources: [lfs/gitfilter_smudge.go:18-59]()

### File Locking

Git LFS provides an optional file locking mechanism to prevent concurrent edits of binary files, which can't be easily merged:

1. Files can be marked as "lockable"
2. Users must acquire a lock before editing lockable files
3. Locks are stored on the Git LFS server

Sources: [commands/commands.go:93-110]()

## Architecture Overview

Git LFS consists of several key components that work together to provide its functionality:

```mermaid
graph TD
    subgraph "Command Layer"
        CLI["Command Line Interface"]
        Commands["Command Processor"]
    end

    subgraph "Git Integration"
        Filter["Git Filter Process"]
        GitScanner["Git Repository Scanner"]
        Hooks["Git Hooks"]
    end

    subgraph "Core Systems"
        Pointer["Pointer System"]
        TransferQueue["Transfer Queue"]
        LockingSystem["Locking System"]
        Config["Configuration"]
    end

    subgraph "External Systems"
        GitRepo["Git Repository"]
        LFSStorage["LFS Object Storage"]
        Server["LFS Server API"]
    end

    CLI --> Commands
    Commands --> GitScanner
    Commands --> TransferQueue
    Commands --> Pointer
    Commands --> LockingSystem
    
    GitScanner --> GitRepo
    Filter --> Pointer
    Filter --> TransferQueue
    Hooks --> Commands
    
    TransferQueue --> Server
    TransferQueue --> LFSStorage
    
    Config --> Commands
    Config --> TransferQueue
    Config --> LockingSystem
```

Sources: [commands/commands.go](), [commands/uploader.go]()

### Component Descriptions

| Component | Description | Key Files |
|-----------|-------------|-----------|
| Command Line Interface | Provides the user interface for Git LFS commands | [git-lfs.go](), [commands/*.go]() |
| Command Processor | Processes Git LFS commands and coordinates other components | [commands/commands.go]() |
| Git Scanner | Scans Git repositories for LFS pointers | [commands/command_fetch.go:182-240]() |
| Transfer Queue | Manages upload and download of LFS objects | [commands/uploader.go](), [commands/command_fetch.go:377-451]() |
| Pointer System | Creates and parses LFS pointer files | [lfs/lfs.go]() |
| Locking System | Manages file locks to prevent concurrent edits | [commands/commands.go:93-110]() |
| Configuration | Manages LFS settings from Git config and environment | [config/version.go]() |

Sources: [commands/commands.go](), [lfs/lfs.go]()

## Workflows

Git LFS has several key workflows that describe how it handles files throughout the Git lifecycle:

### File Tracking Workflow

```mermaid
sequenceDiagram
    participant User
    participant Git as "Git"
    participant LFS as "Git LFS"
    participant Repo as "Git Repository"
    participant Storage as "LFS Storage"
    
    User->>Git: git lfs track "*.psd"
    Git->>Repo: Update .gitattributes
    Note over Repo: Adds "*.psd filter=lfs diff=lfs merge=lfs"
    
    User->>Git: git add large.psd
    Git->>LFS: Invoke Clean Filter
    LFS->>Storage: Store file content
    Note over Storage: Creates object in .git/lfs/objects
    LFS->>Git: Return pointer file
    Git->>Repo: Store pointer in index
    
    User->>Git: git commit
    Git->>Repo: Commit pointer file
```

Sources: [README.md:80-102]()

### Checkout Workflow

```mermaid
flowchart TD
    GitCheckout["git checkout"] --> FilterProcess["Filter Process"]
    FilterProcess --> IsLFSPointer{"Is LFS Pointer?"}
    
    IsLFSPointer -->|Yes| ObjectExists{"Object in local cache?"}
    IsLFSPointer -->|No| ReturnFile["Return original file"]
    
    ObjectExists -->|Yes| ReturnObject["Return object from cache"]
    ObjectExists -->|No| Download["Download object"]
    
    Download --> TransferQueue["Transfer Queue"]
    TransferQueue --> DownloadObject["Download from Remote"]
    DownloadObject --> StoreInCache["Store in local cache"]
    StoreInCache --> ReturnObject
```

Sources: [commands/command_checkout.go:24-92](), [commands/command_pull.go:35-117]()

### Push Workflow

When pushing to a remote, Git LFS uploads the large files referenced by pointers:

```mermaid
flowchart TD
    GitPush["git push"] --> PrePushHook["pre-push hook"]
    PrePushHook --> ScanRefs["Scan refs for LFS pointers"]
    ScanRefs --> FindNew["Find new LFS objects"]
    
    FindNew --> TransferQueue["Transfer Queue"]
    TransferQueue --> Batch["Batch API request"]
    Batch --> Upload["Upload objects to LFS server"]
    
    Upload --> Success["Complete push"]
```

Sources: [commands/command_push.go:25-89](), [commands/command_pre_push.go:42-65](), [commands/uploader.go:21-47]()

### Pull Workflow

When pulling from a remote, Git LFS downloads the large files that are needed:

```mermaid
flowchart TD
    GitPull["git pull"] --> GitMerge["Git merge"]
    GitMerge --> Checkout["Git checkout"]
    Checkout --> SmudgeFilter["Smudge filter"]
    
    SmudgeFilter --> IsLFSPointer{"Is LFS pointer?"}
    IsLFSPointer -->|No| ReturnOriginal["Return original content"]
    IsLFSPointer -->|Yes| ObjectExists{"Object exists locally?"}
    
    ObjectExists -->|Yes| ReturnObject["Return object content"]
    ObjectExists -->|No| Download["Download object"]
    
    Download --> TransferQueue["Transfer Queue"]
    TransferQueue --> DownloadObject["Download from LFS server"]
    DownloadObject --> StoreObject["Store in local cache"]
    StoreObject --> ReturnObject
```

Sources: [commands/command_pull.go:35-117]()

## Configuration and Settings

Git LFS configuration is managed through Git's configuration system with several scopes:

1. **System**: Global to all users on the system
2. **Global**: User-specific settings
3. **Local**: Repository-specific settings
4. **Environment Variables**: Can override Git config settings

Key configuration categories include:

| Category | Description | Example Settings |
|----------|-------------|------------------|
| URL Configuration | Configure endpoints for different remotes | `lfs.url`, `lfs.[remote].url` |
| Authentication | Configure credentials for accessing LFS servers | `lfs.access`, credential helpers |
| Transfer Settings | Configure how transfers are performed | `lfs.concurrenttransfers`, `lfs.basictransferonly` |
| Inclusion/Exclusion | Configure which files to include/exclude | `lfs.fetchinclude`, `lfs.fetchexclude` |

Sources: [config/version.go](), [commands/command_env.go:11-56]()

## Integration with Git

Git LFS integrates with Git in several ways:

1. **Git Attributes**: Uses `.gitattributes` to mark which files should be managed by LFS
2. **Git Filters**: Uses Git's filter system (clean, smudge) to convert between large files and pointers
3. **Git Hooks**: Installs hooks (e.g., pre-push) to process LFS objects during Git operations
4. **Git Config**: Uses Git's configuration system for settings

Sources: [commands/commands.go:145-162](), [commands/command_pre_push.go]()

## Transfer System

Git LFS uses a transfer queue to manage uploads and downloads of LFS objects:

```mermaid
graph TD
    subgraph "Transfer System"
        TransferQueue["Transfer Queue"]
        Manifest["Transfer Manifest"]
        Adapters["Transfer Adapters"]
    end
    
    subgraph "Adapter Types"
        Basic["Basic HTTP"]
        TUS["TUS Protocol"]
        SSH["SSH"]
        Custom["Custom Adapters"]
    end
    
    TransferQueue --> Manifest
    Manifest --> Adapters
    Adapters --> Basic
    Adapters --> TUS
    Adapters --> SSH
    Adapters --> Custom
    
    subgraph "API Interactions"
        Batch["Batch API"]
        Objects["Objects API"]
        Locks["Locks API"]
    end
    
    TransferQueue --> Batch
    Batch --> Objects
```

Sources: [commands/command_fetch.go:377-451](), [commands/uploader.go:122-128]()

## Summary

Git LFS provides a robust solution for managing large files in Git repositories by:

1. Storing text pointers in Git instead of large binary files
2. Moving large file content to dedicated LFS storage
3. Downloading files only when needed
4. Providing a seamless integration with standard Git workflows

This approach allows teams to work with large assets while maintaining Git's performance benefits for code management.

---

