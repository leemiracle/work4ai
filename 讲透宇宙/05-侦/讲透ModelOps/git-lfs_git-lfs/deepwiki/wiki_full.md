# Page: Overview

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

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/command_clean.go](commands/command_clean.go)
- [commands/command_filter_process.go](commands/command_filter_process.go)
- [commands/command_logs.go](commands/command_logs.go)
- [commands/command_smudge.go](commands/command_smudge.go)
- [config/version.go](config/version.go)
- [debian/changelog](debian/changelog)
- [git-lfs.go](git-lfs.go)
- [lfs/lfs.go](lfs/lfs.go)
- [lfs/pointer.go](lfs/pointer.go)
- [lfs/pointer_test.go](lfs/pointer_test.go)
- [rpm/SPECS/git-lfs.spec](rpm/SPECS/git-lfs.spec)
- [script/update-version](script/update-version)
- [script/windows-installer/inno-setup-git-lfs-installer.iss](script/windows-installer/inno-setup-git-lfs-installer.iss)
- [versioninfo.json](versioninfo.json)

</details>



## Introduction

This page explains the fundamental concepts of Git LFS (Large File Storage), a Git extension designed to manage large files more efficiently. Git LFS replaces large files in the Git repository with small pointer files, while storing the file contents elsewhere. This document covers the core concepts necessary to understand how Git LFS works and interacts with Git.

For installation information, see [Installation and Setup](#1.2).

## Pointers and Objects

Git LFS operates on a simple principle: large files are replaced by small text files called "pointers" in the Git repository, while the actual file content is stored as "LFS objects" in a separate storage location.

### LFS Pointers

An LFS pointer is a small text file with a specific format that contains metadata about the large file:

```
version https://git-lfs.github.com/spec/v1
oid sha256:4d7a214614ab2935c943f9e0ff69d22eadbb8f32b1258daaa5e2ca24d17e2393
size 12345
```

The pointer includes:
- `version`: The Git LFS spec version
- `oid`: Object ID (SHA-256 hash of the file content)
- `size`: Size of the original file in bytes

In the codebase, pointers are represented by the `Pointer` struct:

```mermaid
classDiagram
    class Pointer {
        +String Version
        +String Oid
        +Int64 Size
        +String OidType
        +PointerExtension[] Extensions
        +Boolean Canonical
    }
    class PointerExtension {
        +String Name
        +Int Priority
        +String Oid
        +String OidType
    }
    Pointer "1" -- "many" PointerExtension : contains
```

Sources: [lfs/pointer.go:34-41](), [lfs/pointer.go:43-49]()

### LFS Objects

LFS objects are the actual contents of the large files. These are stored:
1. In a local LFS object cache on the user's system
2. On a remote LFS server for sharing between team members

Objects are identified by their OID (Object ID), which is a SHA-256 hash of the file's contents.

## Clean and Smudge Filters

Git LFS integrates with Git's filter system to handle the conversion between regular files and LFS pointers:

```mermaid
graph TD
    subgraph "Adding Files to Git"
        A["Large File"] --> |"Clean Filter"| B["LFS Pointer"]
        A --> |"Store"| C["LFS Object Cache"]
        B --> |"Commit"| D["Git Repository"]
    end
    
    subgraph "Checking Out Files"
        E["LFS Pointer"] --> |"Smudge Filter"| F["Large File"]
        G["LFS Object Cache"] --> |"Provide Content"| F
        H["Remote LFS Server"] --> |"Download if needed"| G
    end
```

### Clean Filter

The clean filter runs when you stage a file (via `git add`). For files tracked by Git LFS:

1. Git passes the file content to the clean filter
2. The clean filter:
   - Calculates the SHA-256 hash of the file
   - Creates a pointer file with this hash and the file size
   - Stores the original file in the LFS object cache
   - Returns the pointer content to Git, which stores it in the index

Sources: [commands/command_clean.go:27-91]()

### Smudge Filter

The smudge filter runs when you check out a file. For LFS-tracked files:

1. Git passes the file content (usually a pointer) to the smudge filter
2. The smudge filter:
   - Checks if the file is a valid LFS pointer
   - If it is, looks for the corresponding object in the LFS cache
   - If found, returns the object content
   - If not found, downloads it from the remote or returns the pointer (based on configuration)

Sources: [commands/command_smudge.go:86-147]()

### Filter Process

Git LFS also supports Git's more efficient filter process protocol, which uses a single long-running process to handle multiple files:

```mermaid
sequenceDiagram
    participant Git
    participant FilterProcess as "Git LFS Filter Process"
    participant Cache as "LFS Object Cache"
    participant Remote as "Remote LFS Server"
    
    Git->>FilterProcess: Start single process
    
    Git->>FilterProcess: "clean" command with file content
    FilterProcess->>Cache: Store file content
    FilterProcess-->>Git: Return pointer
    
    Git->>FilterProcess: "smudge" command with pointer
    FilterProcess->>Cache: Look for object
    
    alt Object in cache
        Cache-->>FilterProcess: Return object content
        FilterProcess-->>Git: Return object content
    else Object not in cache
        FilterProcess->>Remote: Download object
        Remote-->>FilterProcess: Object content
        FilterProcess->>Cache: Store object
        FilterProcess-->>Git: Return object content
    end
```

Sources: [commands/command_filter_process.go:39-247]()

## Object Transfer System

The transfer system manages the upload and download of LFS objects between the local system and remote servers:

```mermaid
graph TD
    TQ["TransferQueue"] --> |"Manages"| Batch["Batch Transfers"]
    TQ --> |"Uses"| Adapters["Transfer Adapters"]
    Adapters --> HTTP["HTTP/HTTPS"]
    Adapters --> TUS["TUS Protocol"]
    Adapters --> SSH["SSH"]
    Adapters --> Custom["Custom Adapters"]
    
    Command["Git LFS Command"] --> |"Creates"| TQ
    TQ --> |"Uploads/Downloads"| Remote["Remote LFS Storage"]
```

The transfer system includes:

1. **Transfer Queue**: Orchestrates the transfer of multiple objects efficiently
2. **Transfer Adapters**: Implement specific transfer protocols (HTTP, SSH, etc.)
3. **Batch API**: Communicates with LFS servers to get upload/download URLs

When Git LFS needs to download objects during checkout or upload them during push, it creates a Transfer Queue to manage these operations.

Sources: [commands/command_filter_process.go:106-113](), [commands/command_smudge.go:127-128]()

## LFS Processing Flow

Let's look at the complete flow of how Git LFS processes files:

```mermaid
graph TD
    subgraph "Git Add (Clean)"
        Add["git add file.psd"] --> GitCleanFilter["Git calls clean filter"]
        GitCleanFilter --> LFSClean["Git LFS clean"]
        LFSClean --> HashFile["Calculate file hash"]
        HashFile --> CreatePointer["Create pointer file"]
        CreatePointer --> StoreObject["Store original in LFS cache"]
        StoreObject --> ReturnPointer["Return pointer to Git"]
    end
    
    subgraph "Git Checkout (Smudge)"
        Checkout["git checkout"] --> GitSmudgeFilter["Git calls smudge filter"]
        GitSmudgeFilter --> LFSSmudge["Git LFS smudge"]
        LFSSmudge --> ParsePointer["Parse pointer file"]
        ParsePointer --> CheckCache["Check LFS cache for object"]
        CheckCache --> DownloadIfNeeded["Download object if needed"]
        DownloadIfNeeded --> ReturnContent["Return file content to Git"]
    end
    
    subgraph "Git Push"
        Push["git push"] --> ScanRefs["Scan Git references for LFS pointers"]
        ScanRefs --> IdentifyObjects["Identify LFS objects to upload"]
        IdentifyObjects --> CheckServer["Check which objects server needs"]
        CheckServer --> UploadObjects["Upload missing objects"]
        UploadObjects --> GitPush["Git pushes commits with pointers"]
    end
```

## Pointer Format Details

The pointer format is strictly defined to ensure compatibility across different Git LFS implementations:

```
version https://git-lfs.github.com/spec/v1
oid sha256:4d7a214614ab2935c943f9e0ff69d22eadbb8f32b1258daaa5e2ca24d17e2393
size 12345
```

Git LFS has evolved over time, and the pointer format has had different versions:

```
v1Aliases = [
    "http://git-media.io/v/2",            // alpha
    "https://hawser.github.com/spec/v1",  // pre-release
    "https://git-lfs.github.com/spec/v1", // public launch
]
```

The current version is `https://git-lfs.github.com/spec/v1`, but older versions are still supported for backward compatibility.

Sources: [lfs/pointer.go:21-27]()

### Pointer Extensions

Pointers can also include extensions, which provide additional metadata:

```
version https://git-lfs.github.com/spec/v1
ext-0-foo sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff
oid sha256:4d7a214614ab2935c943f9e0ff69d22eadbb8f32b1258daaa5e2ca24d17e2393
size 12345
```

Extensions have a priority number and a name, and they're sorted by priority when encoded.

Sources: [lfs/pointer.go:43-49](), [lfs/pointer.go:76-78]()

## Object Storage

Git LFS objects are stored in specific locations:

1. **Local Object Cache**: Where Git LFS stores objects on your local system
2. **Local Reference Directory**: Optional additional locations to check for objects
3. **Remote LFS Storage**: Server-side storage for sharing objects with a team

The local storage path is typically:
- `{repo}/.git/lfs/objects/` for normal repositories
- `{repo}/.git/modules/{name}/lfs/objects/` for submodules

When Git LFS needs an object, it:
1. Checks the local object cache
2. Checks any configured reference directories 
3. Downloads from the remote if necessary

Sources: [lfs/lfs.go:111-130]()

## Integration with Git Processes

Git LFS integrates with Git through several mechanisms:

1. **Git Attributes**: The `.gitattributes` file defines which files Git LFS should manage
2. **Git Filters**: Git LFS registers clean and smudge filters to process files
3. **Git Hooks**: Git LFS installs hooks like `pre-push` to handle LFS operations during Git actions

### Gitattributes Configuration

Files are designated for Git LFS handling through patterns in `.gitattributes`:

```
*.psd filter=lfs diff=lfs merge=lfs -text
assets/**/*.png filter=lfs diff=lfs merge=lfs -text
```

This tells Git to apply the LFS filters to these files.

## Summary

Git LFS solves the problem of managing large files in Git by:

1. Replacing large files with small pointer files in the Git repository
2. Storing the actual file content separately in an LFS object store
3. Using Git's filter system to convert between pointers and actual files
4. Providing a transfer system to move objects between local and remote storage

This approach keeps Git repositories lightweight and performant while still allowing effective version control of large files.

Sources: [rpm/SPECS/git-lfs.spec:20-23]()

---

# Page: Installation and Setup

# Installation and Setup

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
- [commands/command_track.go](commands/command_track.go)
- [commands/command_untrack.go](commands/command_untrack.go)
- [config/version.go](config/version.go)
- [debian/changelog](debian/changelog)
- [docs/README.md](docs/README.md)
- [docs/howto/release-git-lfs.md](docs/howto/release-git-lfs.md)
- [docs/spec.md](docs/spec.md)
- [git-lfs.go](git-lfs.go)
- [git-lfs_windows.go](git-lfs_windows.go)
- [git-lfs_windows_arm64.go](git-lfs_windows_arm64.go)
- [git/attribs.go](git/attribs.go)
- [git/ls_files.go](git/ls_files.go)
- [lfs/lfs.go](lfs/lfs.go)
- [rpm/SPECS/git-lfs.spec](rpm/SPECS/git-lfs.spec)
- [script/build-git](script/build-git)
- [script/macos/manifest.json](script/macos/manifest.json)
- [script/update-version](script/update-version)
- [script/windows-installer/inno-setup-git-lfs-installer.iss](script/windows-installer/inno-setup-git-lfs-installer.iss)
- [t/t-install-custom-hooks-path-unsupported.sh](t/t-install-custom-hooks-path-unsupported.sh)
- [t/t-install-custom-hooks-path.sh](t/t-install-custom-hooks-path.sh)
- [t/t-post-commit.sh](t/t-post-commit.sh)
- [t/t-track.sh](t/t-track.sh)
- [t/t-untrack.sh](t/t-untrack.sh)
- [tools/filetools.go](tools/filetools.go)
- [tools/filetools_test.go](tools/filetools_test.go)
- [tools/iotools.go](tools/iotools.go)
- [versioninfo.json](versioninfo.json)

</details>



This page provides a detailed guide on how to install Git LFS (Large File Storage) and set it up in a Git repository. It covers installation across various platforms, setup procedures, and verification steps. For information about configuring Git LFS after installation, see [Configuration](#5).

## System Requirements

Git LFS requires Git version 2.0.0 or newer, although Git 2.35.0 or later is recommended for better performance due to its improved sparse checkout support. Git LFS is available on the following platforms:

| Operating System | Architectures | Package Formats | Installation Methods |
|------------------|---------------|-----------------|----------------------|
| Linux            | amd64, 386, arm, arm64, ppc64le, s390x, loong64, riscv64 | .deb, .rpm, .tar.gz | Packagecloud, Binary Package, Source |
| macOS            | amd64, arm64 | .zip | Homebrew, Binary Package, Source |
| Windows          | amd64, 386, arm64 | .zip, .exe (installer) | Git for Windows, Chocolatey, Binary Package, Source |
| FreeBSD          | amd64, 386 | .tar.gz | Binary Package, Source |

Sources: [README.md:12-47](), [Makefile:210-226]()

## Installation Process Overview

The diagram below outlines the Git LFS installation and setup workflow:

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckReq["Check System Requirements"]
    CheckReq --> ChooseMethod["Choose Installation Method"]
    
    ChooseMethod --> Linux["Linux Installation"]
    ChooseMethod --> MacOS["macOS Installation"]
    ChooseMethod --> Windows["Windows Installation"]
    ChooseMethod --> Binary["Binary Package Installation"]
    ChooseMethod --> Source["Source Build Installation"]
    
    Linux --> PackageCloud["Package Repository Setup"]
    PackageCloud --> AptInstall["apt-get/apt Install\n(Debian/Ubuntu)"]
    PackageCloud --> YumInstall["yum/dnf Install\n(RHEL/Fedora)"]
    
    MacOS --> Homebrew["Homebrew Install"]
    
    Windows --> GitForWindows["Git for Windows\n(included)"]
    Windows --> Chocolatey["Chocolatey Install"]
    
    Binary --> DownloadBinary["Download Binary Package"]
    DownloadBinary --> RunInstallScript["Run install.sh Script"]
    
    Source --> GetSource["Get Source Code"]
    GetSource --> BuildSource["Build with Make"]
    BuildSource --> InstallBinary["Install Binary"]
    
    AptInstall --> PostInstall["Post-Installation Setup"]
    YumInstall --> PostInstall
    Homebrew --> PostInstall
    GitForWindows --> PostInstall
    Chocolatey --> PostInstall
    RunInstallScript --> PostInstall
    InstallBinary --> PostInstall
    
    PostInstall --> GlobalInstall["Global LFS Install\n(git lfs install)"]
    GlobalInstall --> PerRepoSetup["Per-Repository Setup"]
    
    PerRepoSetup --> InitRepo["Initialize Repository\n(git init/clone)"]
    InitRepo --> TrackFiles["Track Files\n(git lfs track)"]
    TrackFiles --> CommitAttrs["Commit .gitattributes"]
    CommitAttrs --> UseGitCommands["Use Git Commands\n(add, commit, push)"]
    
    UseGitCommands --> End["Installation Complete"]
```

Sources: [README.md:15-56](), [INSTALLING.md:1-22]()

## Platform-Specific Installation

### Linux

#### Debian/Ubuntu and Derivatives

```bash
# Add the packagecloud repository
curl -s https://packagecloud.io/install/repositories/github/git-lfs/script.deb.sh | sudo bash
# Install Git LFS
sudo apt install git-lfs
```

#### RHEL/CentOS/Fedora and Derivatives

```bash
# Add the packagecloud repository
curl -s https://packagecloud.io/install/repositories/github/git-lfs/script.rpm.sh | sudo bash
# Install Git LFS
sudo yum install git-lfs
```

Sources: [INSTALLING.md:1-22](), [rpm/SPECS/git-lfs.spec:1-15](), [.github/workflows/release.yml:167-207]()

### macOS

```bash
# Install using Homebrew
brew install git-lfs
```

Sources: [README.md:24-26](), [.github/workflows/release.yml:97-131]()

### Windows

Git LFS is included in Git for Windows. Alternatively, you can use Chocolatey:

```bash
# Install using Chocolatey
choco install git-lfs
```

Or download and run the installer from the [releases page](https://github.com/git-lfs/git-lfs/releases).

Sources: [README.md:27-31](), [script/windows-installer/inno-setup-git-lfs-installer.iss:1-254](), [.github/workflows/release.yml:10-96]()

### From Binary Packages

1. Download the appropriate binary package from the [releases page](https://github.com/git-lfs/git-lfs/releases)
2. Extract the package
3. Run the installation script:

```bash
./install.sh
```

The script will:
- Install Git LFS binaries to your system's executable path
- Run `git lfs install` to set up the required Git configuration

Sources: [README.md:32-47](), [Makefile:358-374]()

### From Source

1. Ensure you have the latest version of Go, GNU make, and a standard Unix-compatible build environment
2. On Windows, install `goversioninfo` with:
   ```bash
   go install github.com/josephspurrier/goversioninfo/cmd/goversioninfo@latest
   ```
3. Run `make` to build the binary
4. Place the `git-lfs` binary from the `bin` directory on your system's executable path
5. Run `git lfs install` to perform required global configuration

Sources: [README.md:48-55](), [Makefile:1-320](), [CONTRIBUTING.md:134-151]()

## Post-Installation Setup

### Global Git LFS Configuration

After installing Git LFS, you need to set it up globally:

```bash
git lfs install
```

This command:
- Configures Git LFS filters in your global Git configuration
- Sets up Git hooks (pre-push, post-checkout, post-commit, post-merge)
- Makes Git aware of the LFS system

Sources: [commands/command_track.go:38-47](), [t/t-install-custom-hooks-path.sh:10-20]()

### Git LFS Architecture

The following diagram illustrates how Git LFS integrates with Git:

```mermaid
flowchart TD
    GitRepo["Git Repository"] --> GitLFSConfig["Git LFS Configuration"]
    
    GitLFSConfig --> GitAttributes[".gitattributes\n*.ext filter=lfs diff=lfs merge=lfs -text"]
    GitLFSConfig --> GitConfig["Git Config\nfilter.lfs.process, filter.lfs.clean, filter.lfs.smudge"]
    GitLFSConfig --> GitHooks["Git Hooks\npre-push, post-checkout, post-commit, post-merge"]
    
    GitAttributes --> GitWorkflow["Git Workflow"]
    GitConfig --> GitWorkflow
    GitHooks --> GitWorkflow
    
    GitWorkflow --> Add["git add\n(Stage File)"]
    Add --> CleanFilter["LFS Clean Filter\n1. Calculate file hash\n2. Store file in .git/lfs/objects\n3. Create pointer file"]
    CleanFilter --> GitIndex["Git Index\n(Stores Pointer)"]
    
    GitWorkflow --> Checkout["git checkout\n(Get File)"]
    Checkout --> SmudgeFilter["LFS Smudge Filter\n1. Read pointer file\n2. Retrieve object from cache or remote\n3. Output file content"]
    SmudgeFilter --> WorkingCopy["Working Copy\n(Contains Actual File)"]
    
    GitWorkflow --> Push["git push\n(Upload to Remote)"]
    Push --> PrePushHook["Pre-Push Hook\n1. Identify LFS objects\n2. Upload objects to LFS server\n3. Push pointers to Git server"]
    PrePushHook --> RemoteRepo["Remote Repository"]
    RemoteRepo --> GitServer["Git Server\n(Stores Pointers)"]
    RemoteRepo --> LFSServer["LFS Server\n(Stores Actual Files)"]
```

Sources: [docs/spec.md:7-177](), [git/attribs.go:1-230](), [lfs/lfs.go:1-130]()

## Tracking Files with Git LFS

### Basic Tracking

To track files with Git LFS:

1. Navigate to your Git repository
2. Tell Git LFS which files to track using patterns:

```bash
# Track all PSD files
git lfs track "*.psd"
```

3. Commit the `.gitattributes` file that was modified:

```bash
git add .gitattributes
git commit -m "Track *.psd files using Git LFS"
```

4. Add and commit files as normal:

```bash
git add large-file.psd
git commit -m "Add large PSD file"
git push origin main
```

Sources: [commands/command_track.go:37-250](), [git/attribs.go:102-179](), [README.md:81-141]()

### Advanced Tracking Options

Git LFS provides several options for tracking files:

```bash
# Track files with space in the pattern
git lfs track "*.zip"

# Track files with the lockable flag (for binary files that can't be merged)
git lfs track --lockable "*.psd"

# Track a specific file explicitly
git lfs track --filename "specific-file.bin"

# List what's being tracked
git lfs track

# List tracked files with verbose output
git lfs track --verbose

# Show tracked patterns in JSON format
git lfs track --json
```

Sources: [commands/command_track.go:27-36](), [commands/command_track.go:120-168](), [t/t-track.sh:1-56]()

### Untracking Files

To stop tracking files with Git LFS:

```bash
git lfs untrack "*.psd"
git add .gitattributes
git commit -m "Stop tracking PSD files with Git LFS"
```

Sources: [commands/command_untrack.go:13-72](), [t/t-untrack.sh:1-24]()

## Verifying the Installation

To verify that Git LFS is properly installed and configured:

```bash
# Check Git LFS version
git lfs version

# See environment information
git lfs env

# List tracked patterns
git lfs track

# List LFS files in your repository
git lfs ls-files
```

Sources: [lfs/lfs.go:18-92](), [commands/command_track.go:259-309]()

## Troubleshooting

### Common Issues

1. **Missing PATH entry**: Ensure the Git LFS binary is in your PATH. On Windows in particular, you may need to restart your command shell so PATH changes take effect.

2. **Permission issues**: Make sure you have the necessary permissions to install Git LFS or to modify the repository.

3. **Git not found**: Git LFS requires Git to be installed and available in your PATH.

4. **LFS objects not uploading**: Check your Git remote configuration and ensure you have the necessary permissions to push to the repository.

5. **Path with spaces**: If you're tracking files in paths with spaces, use the proper quoting: `git lfs track "path with spaces/*.ext"`.

### Getting Help

For more detailed help:

```bash
git lfs help
git lfs help <command>
```

Sources: [commands/command_track.go:194-206](), [tools/filetools.go:358-372]()

## Upgrading and Uninstalling

### Upgrading

To upgrade Git LFS, use the same method you used for installation:

- Linux (Debian/Ubuntu): `sudo apt-get update && sudo apt-get install git-lfs`
- Linux (RHEL/CentOS/Fedora): `sudo yum update git-lfs`
- macOS: `brew upgrade git-lfs`
- Windows (Chocolatey): `choco upgrade git-lfs`
- Binary: Download the latest package and run the installer script

### Uninstalling

To uninstall Git LFS:

1. Remove the Git LFS hooks and configuration:

```bash
git lfs uninstall
```

2. Remove the Git LFS package:

- Linux (Debian/Ubuntu): `sudo apt-get remove git-lfs`
- Linux (RHEL/CentOS/Fedora): `sudo yum remove git-lfs`
- macOS: `brew uninstall git-lfs`
- Windows (Chocolatey): `choco uninstall git-lfs`

Sources: [README.md:143-157](), [script/windows-installer/inno-setup-git-lfs-installer.iss:233-254]()

---

# Page: Command Line Interface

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

# Page: Core Commands

# Core Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/command_checkout.go](commands/command_checkout.go)
- [commands/command_clean.go](commands/command_clean.go)
- [commands/command_clone.go](commands/command_clone.go)
- [commands/command_env.go](commands/command_env.go)
- [commands/command_fetch.go](commands/command_fetch.go)
- [commands/command_filter_process.go](commands/command_filter_process.go)
- [commands/command_logs.go](commands/command_logs.go)
- [commands/command_pre_push.go](commands/command_pre_push.go)
- [commands/command_prune.go](commands/command_prune.go)
- [commands/command_pull.go](commands/command_pull.go)
- [commands/command_push.go](commands/command_push.go)
- [commands/command_smudge.go](commands/command_smudge.go)
- [commands/commands.go](commands/commands.go)
- [commands/uploader.go](commands/uploader.go)
- [lfs/gitfilter_smudge.go](lfs/gitfilter_smudge.go)
- [lfs/pointer.go](lfs/pointer.go)
- [lfs/pointer_test.go](lfs/pointer_test.go)

</details>



Git LFS (Large File Storage) provides several core commands that handle the critical operations of tracking, pushing, pulling, fetching, and managing large files. This document describes the main commands that form the backbone of the Git LFS system.

For information about tracking files with Git LFS, see [Track and Untrack Commands](#2.2).

## Command Overview

Git LFS extends Git with several commands that handle large files. These commands fall into four main categories:

1. **Transfer Commands** - `push`, `pull`, and `fetch` move large files between repositories
2. **Filter Commands** - `clean`, `smudge`, and `filter-process` convert between pointers and content
3. **Git Hook Commands** - `pre-push` integrates with Git push operations
4. **Workspace Commands** - `checkout` updates the working directory

```mermaid
flowchart TD
    subgraph "User Commands"
        Push["git lfs push"]
        Pull["git lfs pull"]
        Fetch["git lfs fetch"]
        Checkout["git lfs checkout"]
        Clone["git lfs clone"]
        Prune["git lfs prune"]
    end

    subgraph "Git Integration"
        PrePush["git lfs pre-push"]
        Clean["git lfs clean"]
        Smudge["git lfs smudge"]
        FilterProcess["git lfs filter-process"]
    end

    Push --> TransferQueue
    Pull --> TransferQueue
    Fetch --> TransferQueue
    PrePush --> Push
    
    Pull --> Checkout
    Clone --> Pull
    
    Clean --> PointerCreation
    Smudge --> ContentRetrieval
    FilterProcess --> Clean
    FilterProcess --> Smudge
    
    TransferQueue --> RemoteStorage
    ContentRetrieval --> LocalStorage
    PointerCreation --> LocalStorage
    Prune --> LocalStorage

    subgraph "Storage"
        RemoteStorage["Remote LFS Store"]
        LocalStorage["Local LFS Object Cache"]
    end
```

Sources: [commands/commands.go:47-146](), [commands/command_push.go:25-37](), [commands/command_pull.go:19-33](), [commands/command_fetch.go:90-116](), [commands/command_checkout.go:24-31](), [commands/command_clean.go:15-27](), [commands/command_smudge.go:85-101](), [commands/command_filter_process.go:39-82]()

## Transfer Commands

Git LFS provides three main commands for transferring large files:

### push

`git lfs push` uploads Git LFS objects to a remote server. It has several forms:

```
git lfs push <remote> <ref>...
git lfs push <remote> --all
git lfs push <remote> --object-id <oid>...
git lfs push <remote> --stdin
```

The push command calculates which Git LFS objects to send by comparing the range of commits between the local and remote Git servers, then uploads the objects that don't exist on the remote.

```mermaid
sequenceDiagram
    participant User
    participant GitLFS as "Git LFS"
    participant LocalStorage as "Local LFS Storage"
    participant Remote as "Remote LFS Server"
    
    User->>GitLFS: git lfs push <remote> <ref>
    GitLFS->>GitLFS: Find LFS objects in ref 
    loop For each object
        GitLFS->>LocalStorage: Get object content
        GitLFS->>Remote: Check if object exists
        alt Object doesn't exist
            GitLFS->>Remote: Upload object
        end
    end
    GitLFS->>User: Return success/failure
```

Sources: [commands/command_push.go:25-37](), [commands/command_push.go:90-102](), [commands/uploader.go:21-61]()

### pull

`git lfs pull` downloads Git LFS objects from a remote and updates the working copy. It's a combination of `git lfs fetch` followed by `git lfs checkout`.

```
git lfs pull [--include=<paths>] [--exclude=<paths>]
```

Pull scans all Git LFS pointers in the current ref, downloads any missing objects from the remote, and then replaces pointers in the working directory with the actual content.

```mermaid
sequenceDiagram
    participant User
    participant GitLFS as "Git LFS"
    participant Git as "Git Repository"
    participant Remote as "Remote LFS Server"
    participant WorkingDir as "Working Directory"
    
    User->>GitLFS: git lfs pull
    GitLFS->>Git: Scan current ref for LFS pointers
    loop For each LFS pointer
        GitLFS->>LocalStorage: Check if object exists locally
        alt Object missing
            GitLFS->>Remote: Download object
            Remote->>LocalStorage: Store object
        end
        GitLFS->>WorkingDir: Replace pointer with content
    end
    GitLFS->>User: Return success/failure
```

Sources: [commands/command_pull.go:19-33](), [commands/command_pull.go:35-117]()

### fetch

`git lfs fetch` downloads Git LFS objects from a remote without updating the working copy.

```
git lfs fetch [--recent] [--all] [--include=<paths>] [--exclude=<paths>]
```

Fetch allows you to download objects for specific refs, recently modified files, or all objects in the repository. It's useful for pre-downloading content before checking it out.

```mermaid
flowchart TD
    Start["`git lfs fetch`"] --> ParseArgs[Parse arguments]
    ParseArgs --> ScanRefs[Scan specified refs for pointers]
    ScanRefs --> CreateQueue[Create transfer queue]
    
    CreateQueue --> IterateObjects{More objects?}
    IterateObjects -->|Yes| CheckExists[Check if object exists locally]
    CheckExists -->|Missing| QueueDownload[Add to download queue]
    QueueDownload --> IterateObjects
    CheckExists -->|Exists| IterateObjects
    
    IterateObjects -->|No| ProcessQueue[Process download queue]
    ProcessQueue --> End[Return result]
    
    subgraph "Options"
        AllFlag["--all: All objects"]
        RecentFlag["--recent: Recent refs"]
        IncludeFlag["--include: Include paths"]
        ExcludeFlag["--exclude: Exclude paths"]
    end
    
    AllFlag -.-> ParseArgs
    RecentFlag -.-> ParseArgs
    IncludeFlag -.-> ParseArgs
    ExcludeFlag -.-> ParseArgs
```

Sources: [commands/command_fetch.go:90-116](), [commands/command_fetch.go:202-210](), [commands/command_fetch.go:377-417]()

## Filter Commands

Git LFS integrates with Git's filter system to convert between actual content and pointers. There are three main filter commands:

### clean

`git lfs clean` is called by Git's clean filter process to convert a file to a pointer. When you stage a file that matches a Git LFS pattern, Git passes the file content to `git lfs clean`, which:

1. Calculates the SHA-256 hash of the file content
2. Stores the content in the Git LFS object cache
3. Returns a pointer file to Git

```mermaid
sequenceDiagram
    participant Git
    participant GitLFS as "Git LFS Clean"
    participant ObjectCache as "LFS Object Cache"
    
    Git->>GitLFS: Pass file content via stdin
    GitLFS->>GitLFS: Calculate file hash (OID)
    GitLFS->>ObjectCache: Store file content
    GitLFS->>Git: Return pointer via stdout
    Git->>Git: Store pointer in Git object database
```

Sources: [commands/command_clean.go:15-27](), [commands/command_clean.go:93-111]()

### smudge

`git lfs smudge` is called by Git's smudge filter process to convert a pointer back to its content. When you check out a file that matches a Git LFS pattern, Git passes the pointer to `git lfs smudge`, which:

1. Parses the pointer to get the object ID
2. Looks for the object in the local Git LFS cache
3. If not found locally, downloads it from the remote
4. Returns the file content to Git

```mermaid
sequenceDiagram
    participant Git
    participant GitLFS as "Git LFS Smudge"
    participant ObjectCache as "LFS Object Cache"
    participant Remote as "Remote LFS Server"
    
    Git->>GitLFS: Pass pointer via stdin
    GitLFS->>GitLFS: Parse pointer to get OID
    GitLFS->>ObjectCache: Check if object exists locally
    
    alt Object exists locally
        ObjectCache->>GitLFS: Return file content
    else Object missing
        GitLFS->>Remote: Download object
        Remote->>ObjectCache: Store object
        ObjectCache->>GitLFS: Return file content
    end
    
    GitLFS->>Git: Return content via stdout
    Git->>Git: Write content to working directory
```

Sources: [commands/command_smudge.go:32-84](), [commands/command_smudge.go:85-101](), [lfs/gitfilter_smudge.go:18-59](), [lfs/gitfilter_smudge.go:61-106]()

### filter-process

`git lfs filter-process` implements Git's filter protocol for more efficient processing of multiple files. Instead of starting a new process for each file (as with `clean` and `smudge`), `filter-process` stays running and handles multiple files in a single process.

```mermaid
flowchart TD
    Start["`git lfs filter-process`"] --> SetupRepo[Setup repository]
    SetupRepo --> NegotiateCapabilities[Negotiate capabilities with Git]
    NegotiateCapabilities --> ReadCommand{Read command from Git}
    
    ReadCommand -->|clean| ProcessClean[Process clean command]
    ProcessClean --> EncodePointer[Create and store LFS object]
    EncodePointer --> WritePointer[Write pointer to Git]
    WritePointer --> ReadCommand
    
    ReadCommand -->|smudge| ProcessSmudge[Process smudge command]
    ProcessSmudge --> CheckDelay{Can delay?}
    CheckDelay -->|Yes| DelayedSmudge[Add to delayed queue]
    CheckDelay -->|No| ImmediateSmudge[Smudge immediately]
    DelayedSmudge --> ReadCommand
    ImmediateSmudge --> ReadCommand
    
    ReadCommand -->|list_available_blobs| ProcessList[Process list command]
    ProcessList --> CheckBatchQueue[Check transfer queue]
    CheckBatchQueue --> WriteAvailablePaths[Write available paths to Git]
    WriteAvailablePaths --> ReadCommand
    
    ReadCommand -->|EOF| End[Terminate process]
```

Sources: [commands/command_filter_process.go:39-82](), [commands/command_filter_process.go:83-173](), [commands/command_filter_process.go:249-397]()

## Git Hook Commands

### pre-push

`git lfs pre-push` is a Git hook that runs before `git push` to handle LFS objects. It:

1. Reads information about the refs being pushed from stdin
2. Identifies Git LFS objects that need to be uploaded
3. Uploads them to the remote server
4. Allows the Git push to continue once the upload is complete

```mermaid
sequenceDiagram
    participant Git
    participant PrePush as "Git LFS Pre-Push"
    participant Push as "Git LFS Push"
    participant Remote as "Remote LFS Server"
    
    Git->>PrePush: Run pre-push hook with remote info
    Git->>PrePush: Send ref data via stdin
    PrePush->>PrePush: Parse ref information
    PrePush->>Push: Upload LFS objects
    
    Push->>Push: Scan for LFS objects in pushed refs
    loop For each LFS object
        Push->>Remote: Check if object exists
        alt Object doesn't exist
            Push->>Remote: Upload object
        end
    end
    
    Push->>PrePush: Return result
    PrePush->>Git: Return success/failure
```

Sources: [commands/command_pre_push.go:19-42](), [commands/command_pre_push.go:67-96]()

## Workspace Commands

### checkout

`git lfs checkout` updates the working directory by replacing Git LFS pointers with their corresponding file contents. It can operate on specific paths or the entire repository.

```
git lfs checkout [<ref>] [--] [<paths>...]
```

Checkout also supports resolving merge conflicts with the following options:
- `--to=<path>` - Writes the content to a specific path
- `--base` - Checkout the base/common version of a conflicted file
- `--ours` - Checkout our version of a conflicted file
- `--theirs` - Checkout their version of a conflicted file

```mermaid
flowchart TD
    Start["`git lfs checkout`"] --> CheckArgs[Check arguments]
    CheckArgs --> ConflictResolution{Resolving conflict?}
    
    ConflictResolution -->|Yes| GetStage[Get stage information]
    GetStage --> FetchSpecificObject[Fetch specific object]
    FetchSpecificObject --> WriteToPath[Write to target path]
    
    ConflictResolution -->|No| ScanPointers[Scan current ref for LFS pointers]
    ScanPointers --> IteratePointers{More pointers?}
    IteratePointers -->|Yes| ProcessPointer[Process pointer]
    ProcessPointer --> FetchContent[Fetch content if needed]
    FetchContent --> ReplacePointer[Replace pointer with content]
    ReplacePointer --> IteratePointers
    
    IteratePointers -->|No| End[Return result]
```

Sources: [commands/command_checkout.go:24-31](), [commands/command_checkout.go:32-92](), [commands/command_checkout.go:94-126]()

## File Management Commands

### clone

`git lfs clone` is a wrapper around `git clone` that also handles Git LFS objects. It:

1. Performs a regular Git clone
2. Changes to the newly created repository
3. Sets up Git LFS for the repository
4. Performs a Git LFS pull to download objects

```mermaid
flowchart TD
    Start["`git lfs clone [url] [dir]`"] --> ExecuteGitClone[Execute git clone]
    ExecuteGitClone --> ChangeToCloneDir[Change to cloned directory]
    ChangeToCloneDir --> SetupRepo[Setup Git LFS in repository]
    
    SetupRepo --> CheckNoCheckout{--no-checkout or --bare?}
    CheckNoCheckout -->|Yes| FetchOnly[Fetch LFS objects only]
    CheckNoCheckout -->|No| PullLFS[Pull LFS objects]
    
    PullLFS --> CheckRecursive{--recursive?}
    CheckRecursive -->|Yes| ProcessSubmodules[Process submodules]
    
    FetchOnly --> InstallHooks[Install Git LFS hooks]
    PullLFS --> InstallHooks
    ProcessSubmodules --> InstallHooks
    
    InstallHooks --> End[Return result]
```

Sources: [commands/command_clone.go:24-42](), [commands/command_clone.go:43-73](), [commands/command_clone.go:106-130]()

### prune

`git lfs prune` deletes old or unreferenced Git LFS objects from the local cache to free up disk space.

```
git lfs prune [--dry-run] [--verbose] [--verify-remote]
```

Prune identifies which objects to keep by:
1. Scanning all local Git LFS objects
2. Building a list of objects referenced by the repository
3. Optionally verifying with the remote which objects are safe to delete
4. Deleting objects that aren't referenced and don't exist on the remote

```mermaid
flowchart TD
    Start["`git lfs prune`"] --> ParseArgs[Parse arguments]
    ParseArgs --> ScanLocal[Scan local LFS objects]
    ScanLocal --> ScanRetained[Scan repository for retained objects]
    
    ScanRetained --> FindPrunable[Find prunable objects]
    FindPrunable --> VerifyRemote{Verify with remote?}
    
    VerifyRemote -->|Yes| CheckRemote[Check objects on remote]
    CheckRemote --> FilterVerified[Filter verified prunable]
    FilterVerified --> DryRun{Dry run?}
    
    VerifyRemote -->|No| DryRun
    
    DryRun -->|Yes| ReportOnly[Report objects that would be pruned]
    DryRun -->|No| DeleteObjects[Delete prunable objects]
    
    ReportOnly --> End[Return result]
    DeleteObjects --> End
```

Sources: [commands/command_prune.go:40-63](), [commands/command_prune.go:81-229](), [commands/command_prune.go:419-456]()

## Git LFS Pointer Format

Git LFS uses pointers to reference large files. A pointer is a small text file that Git stores in the repository instead of the actual file content. The pointer format is:

```
version https://git-lfs.github.com/spec/v1
oid sha256:<OID>
size <size>
```

Where:
- `<OID>` is the SHA-256 hash of the file content
- `<size>` is the size of the file in bytes

Pointers are processed by Git's filter system and converted to/from actual content by the `clean` and `smudge` commands.

```mermaid
graph TD
    subgraph "Git Repository"
        GitObject["Git Object (.git/objects)"]
    end
    
    subgraph "Git LFS"
        Pointer["LFS Pointer File<br>Contains: OID, Size"]
        LFSObject["LFS Object<br>(.git/lfs/objects)"]
    end
    
    subgraph "Working Directory"
        WorkingFile["Working File"]
    end
    
    WorkingFile -->|git add<br>Clean Filter| Pointer
    Pointer -->|git checkout<br>Smudge Filter| WorkingFile
    
    Pointer -.->|references| LFSObject
    GitObject -->|contains| Pointer
```

Sources: [lfs/pointer.go:33-41](), [lfs/pointer.go:57-59](), [lfs/pointer.go:65-83](), [lfs/pointer.go:116-150]()

## Command Implementation Architecture

Git LFS commands follow a common implementation pattern:

```mermaid
classDiagram
    class Command {
        +Name: string
        +Run(args []string): void
        +Register(): void
    }
    
    class GitFilter {
        +Clean(io.Reader, string, int64): *Pointer
        +Smudge(io.Writer, *Pointer, string): int64
    }
    
    class TransferQueue {
        +Add(name, path, oid string, size int64)
        +Watch(): chan *Transfer
        +Wait()
    }
    
    class GitScanner {
        +ScanRefs(refs []string): error
        +ScanAll(): error
        +ScanCurrentRef(): error
    }
    
    class Pointer {
        +Oid: string
        +Size: int64
        +Extensions: []PointerExtension
        +Encode(io.Writer): int
    }
    
    Command --> GitFilter: uses
    Command --> TransferQueue: creates
    Command --> GitScanner: uses
    GitFilter --> Pointer: creates/reads
    TransferQueue --> Transfer: manages
    
    class Transfer {
        +Name: string
        +Path: string
        +Oid: string
        +Size: int64
    }
```

Sources: [commands/commands.go:47-83](), [commands/command_push.go:37-92](), [commands/command_fetch.go:377-417](), [commands/command_pull.go:35-117](), [lfs/pointer.go:57-90]()

## Command Execution Flow

When a Git LFS command is executed, it generally follows this flow:

```mermaid
sequenceDiagram
    participant User
    participant CommandRunner as "Command Runner"
    participant Repository as "Git Repository"
    participant ConfigLoader as "Config Loader"
    participant ApiClient as "API Client"
    participant TransferSystem as "Transfer System"
    
    User->>CommandRunner: git lfs <command> [args]
    CommandRunner->>ConfigLoader: Load configuration
    CommandRunner->>Repository: Setup repository
    CommandRunner->>ApiClient: Initialize API client
    
    alt Transfer Command
        CommandRunner->>Repository: Scan for LFS objects
        CommandRunner->>TransferSystem: Create transfer queue
        CommandRunner->>TransferSystem: Add objects to queue
        CommandRunner->>TransferSystem: Process queue
    else Filter Command
        CommandRunner->>CommandRunner: Process stdin
        CommandRunner->>Repository: Read/write LFS objects
    end
    
    CommandRunner->>User: Return result
```

Sources: [commands/commands.go:47-83](), [commands/command_push.go:37-92](), [commands/command_fetch.go:90-116](), [commands/command_pull.go:19-33]()

## Integration with Git Processes

Git LFS integrates with Git by installing several components:

1. **Git Filters** - Clean and smudge filters for handling LFS pointers
2. **Git Hooks** - Pre-push hook to handle LFS objects during push
3. **Git Config** - Configuration settings that tell Git to use LFS

The following diagram shows how Git LFS components integrate with Git:

```mermaid
flowchart TD
    subgraph "Git Commands"
        GitAdd["`git add`"]
        GitCheckout["`git checkout`"]
        GitPush["`git push`"]
        GitClone["`git clone`"]
    end
    
    subgraph "Git LFS Commands"
        LFSClean["`git lfs clean`"]
        LFSSmudge["`git lfs smudge`"]
        LFSFilterProcess["`git lfs filter-process`"]
        LFSPrePush["`git lfs pre-push`"]
        LFSPush["`git lfs push`"]
        LFSFetch["`git lfs fetch`"]
        LFSCheckout["`git lfs checkout`"]
        LFSClone["`git lfs clone`"]
    end
    
    GitConfig{".gitattributes<br>Git config"}
    
    GitAdd -->|Filter| GitConfig
    GitConfig -->|"*.png filter=lfs"| LFSClean
    LFSClean --> LFSFilterProcess
    
    GitCheckout -->|Filter| GitConfig
    GitConfig -->|"*.png filter=lfs"| LFSSmudge
    LFSSmudge --> LFSFilterProcess
    
    GitPush -->|Hook| LFSPrePush
    LFSPrePush --> LFSPush
    
    GitClone --> GitCheckout
    LFSClone --> LFSFetch
    LFSFetch --> LFSCheckout
```

Sources: [commands/command_clean.go:93-111](), [commands/command_smudge.go:149-170](), [commands/command_filter_process.go:39-82](), [commands/command_pre_push.go:19-42]()

## Conclusion

The core commands of Git LFS provide a comprehensive system for managing large files in Git repositories. By understanding how these commands work and interact, you can effectively use Git LFS to handle large files while keeping your Git repository lean and efficient.

For more information about:
- Tracking and untracking files, see [Track and Untrack Commands](#2.2)
- The transfer system, see [Transfer System](#3)
- Git integration, see [Git Integration](#4)
- Configuration options, see [Configuration](#5)

---

# Page: Track and Untrack Commands

# Track and Untrack Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/command_track.go](commands/command_track.go)
- [commands/command_untrack.go](commands/command_untrack.go)
- [git/attribs.go](git/attribs.go)
- [git/ls_files.go](git/ls_files.go)
- [t/t-install-custom-hooks-path-unsupported.sh](t/t-install-custom-hooks-path-unsupported.sh)
- [t/t-install-custom-hooks-path.sh](t/t-install-custom-hooks-path.sh)
- [t/t-post-commit.sh](t/t-post-commit.sh)
- [t/t-track.sh](t/t-track.sh)
- [t/t-untrack.sh](t/t-untrack.sh)
- [tools/filetools.go](tools/filetools.go)
- [tools/filetools_test.go](tools/filetools_test.go)
- [tools/iotools.go](tools/iotools.go)

</details>



## Purpose and Scope

This page documents the `git lfs track` and `git lfs untrack` commands, which are used to configure which files should be managed by Git LFS. These commands modify the `.gitattributes` file to specify file patterns that Git LFS will automatically intercept during normal Git operations. For information about checking the status of tracked files, see [Status and ls-files Commands](#2.3).

## Track Command

The `track` command designates files matching the specified pattern(s) to be managed by Git LFS. It writes these patterns to the `.gitattributes` file with the appropriate Git attributes.

### Basic Usage

```
git lfs track "*.psd"    # Track all PSD files
git lfs track            # List currently tracked patterns
```

When run without arguments, the command lists all the patterns currently being tracked by Git LFS.

### Command Options

| Option | Description |
|--------|-------------|
| `--lockable` / `-l` | Make the pattern lockable (files become read-only when not locked) |
| `--not-lockable` | Remove the lockable attribute from the pattern |
| `--verbose` / `-v` | Show verbose output including affected files |
| `--dry-run` / `-d` | Preview results without making changes |
| `--no-modify-attrs` | Don't modify the `.gitattributes` file (used with `--dry-run`) |
| `--filename` | Treat pattern as a literal filename, not a glob pattern |
| `--json` | Output results in JSON format |

### Tracking Process

When a pattern is tracked:

1. Git LFS adds an entry to the `.gitattributes` file with the appropriate attributes
2. Files already in the repository matching the pattern are marked as modified
3. If the pattern is marked as lockable, matching files become read-only until locked

The entry in `.gitattributes` looks like:

```
*.psd filter=lfs diff=lfs merge=lfs -text
```

For lockable files, the entry includes the `lockable` attribute:

```
*.psd filter=lfs diff=lfs merge=lfs -text lockable
```

### Track Command Flow

```mermaid
flowchart TD
    cmd["git lfs track [pattern]"] --> trackCommand
    
    subgraph "Command Processing"
        trackCommand["trackCommand()"] -->|"No args"| listPatterns["listPatterns()"]
        trackCommand -->|"With args"| processArgs["Process Arguments"]
        processArgs --> readAttribs["Read Attributes"]
        readAttribs --> processPatterns["Process Patterns"]
        processPatterns --> updateAttribs["Update .gitattributes"]
        updateAttribs --> updateFiles["Update File Permissions"]
        
        listPatterns --> getAllPatterns["getAllKnownPatterns()"]
    end
    
    subgraph "Git Attributes System"
        readAttribs --> getAttrPaths["GetAttributePaths()"]
        getAllPatterns --> getAttrPaths
        getAttrPaths --> attrStruct["AttributePath struct"]
    end
    
    subgraph "File Operations"
        processPatterns --> trimPrefix["TrimCurrentPrefix()"]
        updateFiles --> setWriteFlag["SetFileWriteFlag()"]
    end
```

Sources: [commands/command_track.go:37-250](), [git/attribs.go:20-116](), [tools/filetools.go:514-519]()

## Untrack Command

The `untrack` command removes patterns from Git LFS tracking by modifying the `.gitattributes` file.

### Basic Usage

```
git lfs untrack "*.psd"    # Stop tracking PSD files in Git LFS
```

### Untrack Process

When a pattern is untracked:

1. Git LFS reads the `.gitattributes` file
2. It removes lines containing the specified pattern with `filter=lfs`
3. It writes the updated content back to `.gitattributes`

This doesn't convert existing LFS pointers back to normal files - it only stops tracking new files matching the pattern.

### Pattern Handling

```mermaid
flowchart LR
    subgraph "Track Pattern Processing"
        trackPattern["Pattern (*.jpg)"] --> cleanPattern["Clean Pattern"]
        cleanPattern --> escapePattern["Escape Pattern"]
        escapePattern --> buildAttrLine["Build Attribute Line"]
        buildAttrLine --> writeAttrs["Write to .gitattributes"]
    end
    
    subgraph "Untrack Pattern Processing"
        untrackPattern["Pattern (*.jpg)"] --> readAttrs["Read .gitattributes"]
        readAttrs --> filterLines["Filter Lines"]
        filterLines -->|"Remove matching patterns"| rewriteAttrs["Rewrite .gitattributes"]
    end
    
    subgraph "Repository Files"
        writeAttrs --> attrsFile[".gitattributes File"]
        rewriteAttrs --> attrsFile
    end
```

Sources: [commands/command_untrack.go:14-68](), [tools/filetools.go:514-519]()

## Pattern Handling

Both commands handle patterns consistently, allowing for proper interaction between tracking and untracking:

### Pattern Normalization

Patterns are cleaned using `TrimCurrentPrefix` to handle relative paths consistently. This removes the leading `./` or `.\` (depending on platform) from the pattern if present.

### Pattern Escaping

Special characters in patterns are escaped properly:
- Spaces become `[[:space:]]`
- `#` becomes `\#`
- Other glob characters are escaped as needed

This ensures patterns with special characters work correctly in the `.gitattributes` file.

Sources: [commands/command_track.go:353-391](), [commands/command_untrack.go:59-68]()

## Lockable Files

The track command can mark files as lockable using the `--lockable` flag:

1. Lockable files become read-only when not locked
2. This prevents multiple people from editing the same binary file simultaneously
3. Files must be locked using `git lfs lock` before editing

To make files lockable:
```
git lfs track --lockable "*.psd"
```

To remove the lockable attribute:
```
git lfs track --not-lockable "*.psd"
```

Sources: [commands/command_track.go:106-116](), [commands/command_track.go:231-234](), [tools/filetools.go:419-446]()

## Examples

### Tracking Different File Types

```bash
# Track all PSD files
git lfs track "*.psd"

# Track all files in a directory
git lfs track "images/*"

# Track a specific file (using --filename for literal path)
git lfs track --filename "path with spaces.psd"

# Make files lockable
git lfs track --lockable "*.psd"
```

### Listing Tracked Patterns

```bash
# List all tracked patterns
git lfs track

# List in JSON format
git lfs track --json
```

Sample output:
```
Listing tracked patterns
    *.psd (.gitattributes)
    *.png [lockable] (.gitattributes)
```

### Untracking Files

```bash
# Stop tracking PSD files
git lfs untrack "*.psd"
```

## Implementation Details

### Attribute Sources

Git LFS checks for `.gitattributes` files in multiple locations:
- Repository-specific `.gitattributes` in various directories
- Global Git attributes (from `core.attributesfile` setting)
- System Git attributes

The track and untrack commands only modify the repository-specific `.gitattributes` file in the current directory.

Sources: [git/attribs.go:50-114](), [commands/command_track.go:260-327]()

### File Permission Handling

For lockable files, Git LFS:
1. Makes files read-only when committed but not locked
2. Makes files writable when locked
3. Uses appropriate permission bits based on the operating system

This is handled by `SetFileWriteFlag` which modifies the file permissions properly on both Unix-like systems and Windows.

Sources: [tools/filetools.go:419-446](), [commands/command_track.go:231-237]()

### Existing File Handling

When tracking a new pattern, Git LFS:
1. Identifies files already in the repository matching the pattern
2. Updates their timestamps so Git recognizes them as modified
3. This enables them to be properly converted to LFS pointers on the next commit

Sources: [commands/command_track.go:183-228]()

## Related Information

- For managing locked files, see [Lock and Unlock Commands](#2.5)
- For checking tracked file status, see [Status and ls-files Commands](#2.3)
- For understanding how Git LFS filters work, see [Git Filters](#4.1)

---

# Page: Status and ls-files Commands

# Status and ls-files Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/command_fsck.go](commands/command_fsck.go)
- [commands/command_ls_files.go](commands/command_ls_files.go)
- [commands/command_status.go](commands/command_status.go)

</details>



This document details the Git LFS status inspection commands: `git lfs status` and `git lfs ls-files`. These commands provide visibility into the LFS objects in your repository, helping you understand which files are being tracked by Git LFS and their current state.

For information about tracking files with Git LFS, see [Track and Untrack Commands](#2.2).

## Command Overview

```mermaid
flowchart TD
    User[User] -->|"git lfs status"| StatusCommand["Status Command\n(command_status.go)"]
    User -->|"git lfs ls-files"| LsFilesCommand["ls-files Command\n(command_ls_files.go)"]
    
    StatusCommand --> ScanIndex["scanIndex()\nFinds staged and unstaged changes"]
    StatusCommand --> StatusScanRefRange["statusScanRefRange()\nShows objects to be pushed"]
    
    LsFilesCommand --> GitScanner["NewGitScanner()\nScans repository for LFS pointers"]
    
    ScanIndex --> DiffIndexScanner["lfs.NewDiffIndexScanner()\nScans Git index diffs"]
    StatusScanRefRange --> GitScanner
    
    GitScanner --> ScanIndex["ScanIndex()\nScans Git index"]
    GitScanner --> ScanTree["ScanTree()\nScans Git tree"]
    GitScanner --> ScanAll["ScanAll()\nScans all references"]
    GitScanner --> ScanRefRange["ScanRefRange()\nScans between references"]
    GitScanner --> ScanRefWithDeleted["ScanRefWithDeleted()\nIncludes deleted files"]
    
    subgraph "Output Formats"
        NormalOutput["Human-readable output"]
        PorcelainOutput["Porcelain output (--porcelain)"]
        JsonOutput["JSON output (--json)"]
    end
    
    StatusCommand --> NormalOutput
    StatusCommand --> PorcelainOutput
    StatusCommand --> JsonOutput
    LsFilesCommand --> NormalOutput
    LsFilesCommand --> JsonOutput
```

Sources: [commands/command_status.go:24-91](), [commands/command_ls_files.go:37-180]()

## Status Command

The `git lfs status` command shows the state of Git LFS objects in your repository, similar to `git status` but specifically for LFS objects.

### Basic Usage

```
git lfs status
```

This displays:
1. Objects to be pushed to the remote
2. Objects staged for commit
3. Objects not staged for commit

### Output Format Options

The command supports three output formats:

| Flag | Description |
|------|-------------|
| (default) | Human-readable format showing object status with LFS/Git indicators |
| `--porcelain` or `-p` | Machine-readable format for scripts, similar to `git status --porcelain` |
| `--json` or `-j` | JSON format for stable script integration |

### Human-readable Output Example

```
On branch main
Objects to be pushed to origin/main:
	file1.psd (4a1...ae3)
	
Objects to be committed:
	file2.psd (LFS: 3b2...7d1 -> LFS: 9c5...2e4)
	file3.mov (LFS: 8e7...1f9)
	
Objects not staged for commit:
	file4.zip (LFS: 7d2...9a6 -> File: ca3...4b2)
```

The output includes OID (Object ID) information and indicates whether files are tracked in LFS or Git.

Sources: [commands/command_status.go:52-90](), [commands/command_status.go:228-254](), [commands/command_status.go:64-84]()

## ls-files Command

The `git lfs ls-files` command lists all Git LFS objects in the repository. It's useful for seeing what files are being managed by Git LFS.

### Basic Usage

```
git lfs ls-files
```

This lists all LFS objects in the current branch with their OIDs and checkout status.

### Output Format

The default output format is:
```
<short-oid> <status-marker> <filename> [(size)]
```

- `<short-oid>`: First 10 characters of the object ID (use `--long` for full OID)
- `<status-marker>`: `*` if the file is properly checked out, `-` otherwise
- `<filename>`: Path to the file
- `(size)`: Optional file size (when using `--size`)

### Command Options

| Flag | Description |
|------|-------------|
| `--long` or `-l` | Shows full OIDs (64 characters) instead of truncated ones |
| `--size` or `-s` | Shows the size of each object |
| `--name-only` or `-n` | Shows only filenames |
| `--all` or `-a` | Shows all LFS objects in history |
| `--deleted` | Shows deleted LFS objects |
| `--json` or `-j` | Outputs in JSON format |
| `--include=<paths>` | Only includes files that match the specified pathspec |
| `--exclude=<paths>` | Excludes files that match the specified pathspec |
| `--debug` or `-d` | Shows detailed debug information |

The command can also accept Git references to inspect:
```
git lfs ls-files <ref>
git lfs ls-files <ref1> <ref2>  # Shows LFS objects between ref1 and ref2
```

Sources: [commands/command_ls_files.go:37-180](), [commands/command_ls_files.go:17-25](), [commands/command_ls_files.go:197-207]()

## Command Data Flow

```mermaid
flowchart TD
    subgraph "Status Command Flow"
        StatusCmd["git lfs status"] --> SetupWorkingCopy["setupWorkingCopy()"]
        SetupWorkingCopy --> GetCurrentRef["git.CurrentRef()"]
        GetCurrentRef --> ScannerCreate["lfs.NewPointerScanner()"]
        
        ScannerCreate --> FormatCheck{Format?}
        FormatCheck -->|Default| StatusScanRefRange["statusScanRefRange()\nShows pushable objects"]
        FormatCheck -->|Porcelain| PorcelainFormat["porcelainStagedPointers()"]
        FormatCheck -->|JSON| JSONFormat["jsonStagedPointers()"]
        
        StatusScanRefRange --> ScanIndex["scanIndex()\nFinds staged/unstaged"]
        ScanIndex --> FormatOutput["Format and print results"]
    end
    
    subgraph "ls-files Command Flow"
        LsFilesCmd["git lfs ls-files"] --> SetupRepo["setupRepository()"]
        SetupRepo --> DetermineRef["Determine reference to scan"]
        DetermineRef --> CreateScanner["lfs.NewGitScanner()"]
        
        CreateScanner --> ScanMode{Scan Mode?}
        ScanMode -->|Default| ScanIndexTree["ScanIndex() and/or ScanTree()"]
        ScanMode -->|All History| ScanAllRefs["ScanAll()"]
        ScanMode -->|With Deleted| ScanWithDeleted["ScanRefWithDeleted()"]
        ScanMode -->|Ref Range| ScanRange["ScanRefRange()"]
        
        ScanIndexTree --> FormatLsFiles["Format and print results"]
        ScanAllRefs --> FormatLsFiles
        ScanWithDeleted --> FormatLsFiles
        ScanRange --> FormatLsFiles
    end
```

Sources: [commands/command_status.go:24-91](), [commands/command_ls_files.go:37-180](), [commands/command_status.go:173-217]()

## Internal Structure

### Status Command Internal Components

```mermaid
graph TD
    StatusCommand["statusCommand()"] --> ScanIndex["scanIndex()"]
    StatusCommand --> StatusScanRefRange["statusScanRefRange()"]
    StatusCommand --> FormatBlobInfo["formatBlobInfo()"]
    
    ScanIndex --> NewDiffIndexScanner["lfs.NewDiffIndexScanner()"]
    ScanIndex --> DrainScanner["drainScanner()"]
    
    FormatBlobInfo --> BlobInfoFrom["blobInfoFrom()"]
    FormatBlobInfo --> BlobInfoTo["blobInfoTo()"]
    BlobInfoFrom --> BlobInfo["blobInfo()"]
    BlobInfoTo --> BlobInfo
    
    StatusScanRefRange --> GitScanner["lfs.NewGitScanner()"]
    GitScanner --> ScanRefRange["ScanRefRange()"]
    
    PorcelainFormat["porcelainStagedPointers()"] --> ScanIndex
    PorcelainFormat --> PorcelainStatusLine["porcelainStatusLine()"]
    
    JSONFormat["jsonStagedPointers()"] --> ScanIndex
    JSONFormat --> BlobInfoFrom
```

Sources: [commands/command_status.go:93-171](), [commands/command_status.go:173-226](), [commands/command_status.go:228-254]()

### ls-files Command Internal Components

```mermaid
graph TD
    LsFilesCommand["lsFilesCommand()"] --> GitScanner["lfs.NewGitScanner()"]
    LsFilesCommand --> FileExistsOfSize["fileExistsOfSize()"]
    LsFilesCommand --> LsFilesMarker["lsFilesMarker()"]
    
    GitScanner --> ScanIndex["ScanIndex()"]
    GitScanner --> ScanAll["ScanAll()"]
    GitScanner --> ScanRefWithDeleted["ScanRefWithDeleted()"]
    GitScanner --> ScanRefRange["ScanRefRange()"]
    GitScanner --> ScanTree["ScanTree()"]
    
    LsFilesCommand --> FormatOutput["Format output based on flags"]
    FormatOutput --> NormalOutput["Print OID, marker, filename"]
    FormatOutput --> JSONOutput["Encode to JSON"]
    FormatOutput --> DebugOutput["Print detailed debug info"]
    
    FileExistsOfSize --> LsFilesMarker
```

Sources: [commands/command_ls_files.go:183-194](), [commands/command_ls_files.go:85-137]()

## Usage Examples

### Status Command Examples

1. Basic status check:
   ```
   git lfs status
   ```

2. Machine-readable format for scripts:
   ```
   git lfs status --porcelain
   ```
   
3. JSON output for programmatic use:
   ```
   git lfs status --json
   ```

### ls-files Command Examples

1. List all LFS objects in current branch:
   ```
   git lfs ls-files
   ```

2. Show full OIDs and file sizes:
   ```
   git lfs ls-files --long --size
   ```

3. List all LFS objects in repository history:
   ```
   git lfs ls-files --all
   ```

4. List LFS objects in a specific commit:
   ```
   git lfs ls-files <commit-sha>
   ```

5. List LFS objects between two references:
   ```
   git lfs ls-files <ref1> <ref2>
   ```

6. List only specific file types:
   ```
   git lfs ls-files --include="*.psd" --exclude="test/*"
   ```

Sources: [commands/command_status.go:368-373](), [commands/command_ls_files.go:197-207]()

## Relationship to Other Git LFS Components

```mermaid
flowchart TD
    subgraph "User Interface"
        StatusCommand["git lfs status"]
        LsFilesCommand["git lfs ls-files"]
    end
    
    subgraph "Git Integration"
        GitScanner["GitScanner\n(Scans Git objects)"]
        DiffIndexScanner["DiffIndexScanner\n(Scans Git index)"]
        PointerScanner["PointerScanner\n(Examines pointers)"]
    end
    
    subgraph "LFS Storage"
        ObjectStorage["LFS Object Storage"]
    end
    
    StatusCommand --> PointerScanner
    StatusCommand --> DiffIndexScanner
    StatusCommand --> GitScanner
    LsFilesCommand --> GitScanner
    
    GitScanner --> PointerSystem["Pointer System"]
    PointerScanner --> PointerSystem
    
    PointerSystem --> ObjectStorage
    
    GitScanner --> GitAPI["Git API\n(git.CurrentRef, git.ResolveRef, etc.)"]
    DiffIndexScanner --> GitAPI
```

Sources: [commands/command_status.go:39-42](), [commands/command_ls_files.go:85-138]()

## Key Concepts

### Status Indicators

The `git lfs status` command uses status indicators to show the state of files:

| Status | Meaning |
|--------|---------|
| `A` | Addition (new file) |
| `M` | Modification (changed file) |
| `D` | Deletion (removed file) |
| `R` | Rename (file renamed) |
| `C` | Copy (file copied) |

The command also indicates whether a file is stored in LFS or Git:

| Storage | Meaning |
|---------|---------|
| `LFS` | File is stored as an LFS pointer |
| `Git` | File is stored directly in Git |
| `File` | File exists in the working directory |

Sources: [commands/command_status.go:325-332](), [commands/command_status.go:142-146]()

### ls-files Markers

The `git lfs ls-files` command uses markers to indicate file checkout status:

| Marker | Meaning |
|--------|---------|
| `*` | File is properly checked out and has correct size |
| `-` | File is not properly checked out or has incorrect size |

Sources: [commands/command_ls_files.go:183-194]()

## Implementation Details

Both commands use the Git scanning infrastructure from the Git LFS core to examine the repository state:

1. **GitScanner**: Scans git objects to find LFS pointers
2. **DiffIndexScanner**: Specifically scans the git index for changes
3. **PointerScanner**: Examines git objects to determine if they are LFS pointers

The `status` command builds separate lists of staged and unstaged changes by using `DiffIndexScanner` with different parameters, while the `ls-files` command uses `GitScanner` with different scan modes depending on command line options.

Sources: [commands/command_status.go:173-197](), [commands/command_ls_files.go:85-169]()

---

# Page: Migrate Command

# Migrate Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/command_migrate.go](commands/command_migrate.go)
- [commands/command_migrate_export.go](commands/command_migrate_export.go)
- [commands/command_migrate_import.go](commands/command_migrate_import.go)
- [commands/command_migrate_info.go](commands/command_migrate_info.go)
- [git/githistory/rewriter.go](git/githistory/rewriter.go)
- [git/githistory/rewriter_test.go](git/githistory/rewriter_test.go)
- [t/fixtures/migrate.sh](t/fixtures/migrate.sh)
- [t/t-migrate-export.sh](t/t-migrate-export.sh)
- [t/t-migrate-fixup.sh](t/t-migrate-fixup.sh)
- [t/t-migrate-import.sh](t/t-migrate-import.sh)
- [t/t-migrate-info.sh](t/t-migrate-info.sh)

</details>



Git LFS provides a powerful `migrate` command that helps convert files in your Git history between regular Git storage and LFS storage. This command enables you to move large files into LFS tracking (import), convert LFS-tracked files back to regular Git files (export), or analyze your repository to identify migration candidates (info).

The migrate command is a history rewriting operation that can modify your Git repository's commit history. It's important to understand both its capabilities and implications before use.

## Command Structure

The `migrate` command consists of three primary subcommands, each with specific purposes:

```mermaid
flowchart TD
    migrate["git lfs migrate"]
    import["import: Convert regular Git files to LFS pointers"]
    export["export: Convert LFS pointers back to regular Git files"]
    info["info: Analyze repository for migration without changes"]
    
    migrate --> import
    migrate --> export
    migrate --> info
```

Sources: [commands/command_migrate.go:19-66](commands/command_migrate.go), [commands/command_migrate.go:389-423](commands/command_migrate.go)

## Core Functionality

The `migrate` command operates by rewriting Git history. It traverses the commit graph and applies transformations to specified files based on patterns you provide:

```mermaid
flowchart TD
    subgraph "Migration Process"
        start["Start migration"] --> config["Setup repository and parse options"]
        config --> filter["Apply filepath filters (include/exclude)"]
        filter --> refs["Determine refs to migrate"]
        refs --> rewrite["Rewrite Git history"]
        rewrite --> update["Update refs (if enabled)"]
        update --> finish["Complete"]
    end
    
    subgraph "Rewriting Process"
        traverse["Traverse commit history"] --> transform["Transform blobs (files)"]
        transform --> blob{"Is LFS pointer?"}
        blob -->|Yes| handle["Handle according to mode"]
        blob -->|No| check["Check filters"]
        check --> convert["Convert if needed"]
        handle --> update_tree["Update tree entries"]
        convert --> update_tree
        update_tree --> newcommit["Create new commit"]
    end
```

Sources: [commands/command_migrate.go:68-82](commands/command_migrate.go), [git/githistory/rewriter.go:195-330](git/githistory/rewriter.go)

## Common Options

All migrate subcommands support these common options:

| Option | Description |
|--------|-------------|
| `--include=<path>` | Include paths matching this pattern |
| `--exclude=<path>` | Exclude paths matching this pattern |
| `--include-ref=<ref>` | Include refs matching this pattern |
| `--exclude-ref=<ref>` | Exclude refs matching this pattern |
| `--everything` | Migrate all local references |
| `--skip-fetch` | Skip fetching from remotes |
| `--yes` | Don't prompt for answers |

Sources: [commands/command_migrate.go:19-66](commands/command_migrate.go), [commands/command_migrate.go:410-419](commands/command_migrate.go)

## Import Subcommand

The `import` subcommand converts regular Git files to LFS pointers. This is useful when you want to move large files out of your Git history and into LFS storage.

### Architecture of Import Operation

```mermaid
graph TD
    subgraph "Import Process"
        start["Start Import"] --> checkWC["Check working copy clean"]
        checkWC --> installHooks["Install Git LFS hooks"]
        installHooks --> decision{"--no-rewrite or regular?"}
        decision -->|No Rewrite| noRW["Process individual files<br>without history rewrite"]
        decision -->|Regular| getRewriter["Set up history rewriter"]
        getRewriter --> filter["Apply filepath filters"]
        filter --> gf["Set up Git filter"]
        gf --> migrate["Rewrite Git history"]
        migrate --> checkout["Checkout working copy"]
        noRW --> checkout
    end
```

Sources: [commands/command_migrate_import.go:26-265](commands/command_migrate_import.go)

### Import Command Options

| Option | Description |
|--------|-------------|
| `--above=<size>` | Only import files above specified size |
| `--object-map=<file>` | Write map of old to new object IDs |
| `--no-rewrite` | Add LFS objects without rewriting history |
| `--fixup` | Fix up existing LFS pointers that aren't tracked properly |
| `--message=<msg>` | Custom commit message with `--no-rewrite` |
| `--verbose` | Show verbose output |

Sources: [commands/command_migrate_import.go:36-65](commands/command_migrate_import.go), [commands/command_migrate_import.go:397-403](commands/command_migrate_import.go)

### Example Usage

```
# Import all files over 100KB to LFS
git lfs migrate import --above=100KB

# Import only PNG files
git lfs migrate import --include="*.png"

# Import files from main branch, but not from other branches
git lfs migrate import main

# Fix up LFS pointers that are improperly tracked
git lfs migrate import --fixup
```

## Export Subcommand

The `export` subcommand converts LFS pointers back to regular Git files. This is useful when you want to stop tracking certain files with LFS.

### Architecture of Export Operation

```mermaid
graph TD
    subgraph "Export Process"
        start["Start Export"] --> checkWC["Check working copy clean"]
        checkWC --> setupDB["Set up object database"]
        setupDB --> rewriter["Set up history rewriter"]
        rewriter --> filter["Check for file patterns"]
        filter --> tracked["Track patterns from filter"]
        tracked --> opts["Configure rewrite options"]
        opts --> download["Download LFS objects if needed"]
        download --> rewrite["Rewrite Git history"]
        rewrite --> checkout["Checkout working copy if needed"]
        checkout --> prune["Prune LFS objects"]
    end
```

Sources: [commands/command_migrate_export.go:20-175](commands/command_migrate_export.go)

### Export Command Options

| Option | Description |
|--------|-------------|
| `--object-map=<file>` | Write map of old to new object IDs |
| `--remote=<name>` | Download objects from specified remote |
| `--verbose` | Show verbose output |

Sources: [commands/command_migrate_export.go:405-408](commands/command_migrate.go), [commands/command_migrate_export.go:113-120](commands/command_migrate_export.go)

### Example Usage

```
# Export all PNG files from LFS back to regular Git
git lfs migrate export --include="*.png"

# Export all LFS files from specific refs
git lfs migrate export --include="*" main feature-branch

# Export everything, fetching objects from 'origin'
git lfs migrate export --everything --remote=origin --include="*"
```

## Info Subcommand

The `info` subcommand analyzes your repository to show which files would be migrated, without actually changing anything. This is useful for planning migrations.

### Architecture of Info Operation

```mermaid
graph TD
    subgraph "Info Process"
        start["Start Info"] --> setupDB["Set up object database"]
        setupDB --> rewriter["Set up history rewriter"]
        rewriter --> exts["Initialize file extension tracking"]
        exts --> parseSize["Parse size constraints"]
        parseSize --> pointers["Configure pointer handling"]
        pointers --> fixup{"Using --fixup?"}
        fixup -->|Yes| validateArgs["Validate no conflicting args"]
        fixup -->|No| continue["Continue"]
        validateArgs --> continue
        continue --> scan["Scan repository history"]
        scan --> display["Display results"]
    end
```

Sources: [commands/command_migrate_info.go:60-205](commands/command_migrate_info.go)

### Info Command Options

| Option | Description |
|--------|-------------|
| `--above=<size>` | Only show files above specified size |
| `--top=<n>` | Only show top n entries |
| `--unit=<unit>` | Unit to display file sizes in (KB, MB, etc.) |
| `--pointers=<mode>` | How to handle LFS pointers (follow, no-follow, ignore) |
| `--fixup` | Show objects that need fixing up |

Sources: [commands/command_migrate_info.go:31-57](commands/command_migrate_info.go), [commands/command_migrate_info.go:390-396](commands/command_migrate.go)

### Example Usage

```
# Show all files larger than 1MB
git lfs migrate info --above=1MB

# Show only top 10 largest files
git lfs migrate info --top=10 --unit=MB

# Ignore LFS pointers in analysis
git lfs migrate info --pointers=ignore

# Find objects that need fixing up
git lfs migrate info --fixup
```

## The Fixup Option

The `--fixup` option (available for import and info subcommands) helps identify and fix cases where files are declared as LFS-tracked in `.gitattributes` but don't actually have proper LFS pointers in the Git repository.

This can happen if:
- `.gitattributes` was added after some files were committed
- Files were committed without the Git LFS filters installed
- The Git LFS hooks were bypassed during commit

When used with `import`, it will convert affected files to proper LFS pointers without changing other files.

Sources: [commands/command_migrate_import.go:144-171](commands/command_migrate_import.go), [t/t-migrate-fixup.sh:6-237](t/t-migrate-fixup.sh)

## Internal Implementation

The migrate command uses a Git history rewriter to traverse and transform the Git repository history:

```mermaid
graph TD
    subgraph "History Rewriting"
        cmd["migrate command"] --> setup["Setup repository"]
        setup --> options["Parse rewrite options"]
        options --> rewriter["Create githistory.Rewriter"]
        rewriter --> commits["Get commits to migrate"]
        commits --> process["Process each commit"]
        process --> callback["Apply blob/tree callbacks"]
        callback --> create["Create new commit"]
        create --> cache["Cache mapping of old to new SHAs"]
        cache --> next["Process next commit"]
        next --> |More commits| process
        next --> |Done| update["Update references"]
    end
```

The rewriting process:
1. Identifies commits to rewrite based on included/excluded refs
2. Processes each commit in reverse topological order
3. For each commit, rewrites its tree and blobs according to provided filters
4. Creates new commits with the same metadata but with new trees
5. Updates Git references to point to the new commits

Sources: [git/githistory/rewriter.go:195-332](git/githistory/rewriter.go), [commands/command_migrate.go:68-82](commands/command_migrate.go)

## Best Practices

1. **Always make a backup** before running migrate commands that modify history
2. **Use the info subcommand first** to understand what will be affected
3. **Use specific include/exclude patterns** to target only the files you need
4. **Be cautious with shared repositories** - rewriting history will affect all users
5. **Communicate with team members** before performing migrations on shared repositories
6. **Consider the --no-rewrite option** for import if you don't need to modify history
7. **Use --fixup** to correct LFS pointer issues without changing other files

## Relationship with Other System Components

The migrate command interacts with several other parts of the Git LFS system:

```mermaid
graph TD
    migrate["Migrate Command"] --> rewriter["Git History Rewriter"]
    migrate --> scanner["Git Scanner"]
    migrate --> filter["Filepath Filter"]
    migrate --> lfsfilter["LFS Filter"]
    
    rewriter --> objdb["Git Object Database"]
    scanner --> gitapi["Git API"]
    lfsfilter --> clean["Clean Filter"]
    lfsfilter --> smudge["Smudge Filter"]
    
    objdb --> filesystem["Filesystem"]
    gitapi --> git["Git"]
    clean --> objcache["LFS Object Cache"]
    smudge --> objcache
```

Sources: [commands/command_migrate.go:68-82](commands/command_migrate.go), [git/githistory/rewriter.go:17-40](git/githistory/rewriter.go)

## Limitations and Considerations

1. **History Rewriting**: All migrate commands (except when using `--no-rewrite`) rewrite Git history, which can cause problems for collaborators

2. **Working Copy**: The migrate command requires a clean working copy to avoid conflicts

3. **Remote Repositories**: By default, migrate doesn't affect remote repositories - you need to push the rewritten history

4. **Large Repositories**: For very large repositories, migrations can be time and resource-intensive

5. **LFS Configuration**: Make sure Git LFS is properly configured before and after migration

6. **Symlinked .gitattributes**: The migrate command will fail if `.gitattributes` is a symlink instead of a regular file

Sources: [commands/command_migrate.go:337-387](commands/command_migrate.go), [commands/command_migrate_import.go:414-476](commands/command_migrate_import.go)

## Summary

The `git lfs migrate` command provides powerful tools for managing the transition between regular Git storage and Git LFS. Whether you're moving large files into LFS, converting back to regular Git storage, or just analyzing your repository, the migrate command offers a flexible and comprehensive solution.

Understanding the different subcommands and options allows you to tailor migrations to your specific needs while minimizing disruption to your workflow.

---

# Page: Lock and Unlock Commands

# Lock and Unlock Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/command_lock.go](commands/command_lock.go)
- [commands/command_locks.go](commands/command_locks.go)
- [commands/command_unlock.go](commands/command_unlock.go)
- [commands/lockverifier.go](commands/lockverifier.go)
- [locking/api.go](locking/api.go)
- [locking/api_test.go](locking/api_test.go)
- [locking/locks.go](locking/locks.go)
- [locking/locks_test.go](locking/locks_test.go)

</details>



This page documents the file locking capabilities of Git LFS that help prevent concurrent modifications to files that are difficult to merge, such as binary assets. The lock and unlock commands allow users to manage file locks in a Git repository to coordinate changes, particularly for non-text files like images, videos, and other binary assets.

## Overview of File Locking in Git LFS

Git LFS file locking provides a mechanism to prevent multiple users from simultaneously editing the same file. This is especially important for binary files where traditional Git merge tools are ineffective.

### Key Concepts

```mermaid
flowchart TD
    subgraph "Lock Command Flow"
        User1["User"] -->|"git lfs lock file.psd"| LockCmd["Lock Command"]
        LockCmd --> CheckPath["Resolve relative path"]
        CheckPath --> SendLock["Create lock on server"]
        SendLock --> Cache["Update local lock cache"]
    end
    
    subgraph "Unlock Command Flow"
        User2["User"] -->|"git lfs unlock file.psd"| UnlockCmd["Unlock Command"]
        UnlockCmd --> FindLock["Find lock ID for path"]
        FindLock --> CheckModified["Check if file is modified"]
        CheckModified --> RemoveLock["Remove lock on server"]
        RemoveLock --> UpdateCache["Update local lock cache"]
    end
```

Sources: [commands/command_lock.go:21-73](), [commands/command_unlock.go:48-136](), [locking/locks.go:101-138](), [locking/locks.go:150-194]()

## Lock Command

The `git lfs lock` command allows you to lock a file, preventing others from modifying it until you unlock it.

### Command Syntax

```
git lfs lock <path> [--remote=<name>] [--json]
```

Options:
- `--remote, -r <name>`: Specify which remote to use for lock operations
- `--json, -j`: Output results in JSON format for scripting

### How the Lock Command Works

```mermaid
sequenceDiagram
    participant User
    participant LockCmd as "Lock Command"
    participant Client as "Lock Client"
    participant API as "LFS API Server"
    
    User->>LockCmd: git lfs lock file.psd
    LockCmd->>Client: lockPath(file.psd)
    Note over LockCmd,Client: Convert to canonical path
    LockCmd->>Client: LockFile(path)
    Client->>API: POST /locks
    Note over Client,API: Send lock request with path & ref
    API->>Client: Return lock response
    Client->>Client: Add to cache
    Client->>User: Display result
```

Sources: [commands/command_lock.go:21-73](), [locking/locks.go:101-138](), [locking/api.go:62-87]()

### Path Resolution

The lock command accepts file paths relative to the current working directory and converts them to repository-relative paths for locking. It resolves paths using the following rules:

1. If path is absolute, use as is
2. If path is relative, combine with current working directory
3. Convert to be relative to repository root
4. Convert to use forward slashes for consistency, regardless of OS

Sources: [commands/command_lock.go:97-140]()

## Unlock Command

The `git lfs unlock` command removes a lock, allowing others to modify the file.

### Command Syntax

```
git lfs unlock <path> [--remote=<name>] [--force] [--json]
git lfs unlock --id=<id> [--remote=<name>] [--force] [--json]
```

Options:
- `--remote, -r <name>`: Specify which remote to use
- `--force, -f`: Forcibly remove another user's lock
- `--id, -i <id>`: Unlock by lock ID instead of file path
- `--json, -j`: Output results in JSON format

### How the Unlock Command Works

```mermaid
sequenceDiagram
    participant User
    participant UnlockCmd as "Unlock Command"
    participant Client as "Lock Client"
    participant API as "LFS API Server"
    
    User->>UnlockCmd: git lfs unlock file.psd [--force]
    Note over UnlockCmd: Check args - path or ID
    alt Unlock by path
        UnlockCmd->>Client: lockPath(file.psd)
        UnlockCmd->>UnlockCmd: unlockAbortIfFileModified(path)
        UnlockCmd->>Client: LockIdFromPath(path)
    else Unlock by ID
        UnlockCmd->>Client: unlockAbortIfFileModifiedById(id)
    end
    UnlockCmd->>Client: UnlockFileById(id, force)
    Client->>API: POST /locks/{id}/unlock
    API->>Client: Return unlock response
    Client->>Client: Remove from cache
    Client->>User: Display result
```

Sources: [commands/command_unlock.go:48-136](), [locking/locks.go:150-194](), [locking/api.go:113-142]()

### Preventing Unlock of Modified Files

The unlock command prevents unlocking files that have uncommitted changes, as this would allow other users to lock and modify the file while local changes are still pending. This check can be bypassed with the `--force` flag.

Sources: [commands/command_unlock.go:138-181]()

## Lock API Integration

The lock and unlock commands interact with a Git LFS server that implements the locking API. 

### API Endpoints

| Command | HTTP Method | Endpoint | Description |
|---------|-------------|----------|-------------|
| Lock    | POST        | /locks   | Create a new lock |
| Unlock  | POST        | /locks/{id}/unlock | Remove an existing lock |
| List    | GET         | /locks   | List locks matching criteria |
| Verify  | POST        | /locks/verify | Verify locks for push operations |

Sources: [locking/api.go:62-87](), [locking/api.go:113-142](), [locking/api.go:210-238](), [locking/api.go:279-301]()

### Lock API Data Model

```mermaid
classDiagram
    class Lock {
        Id string
        Path string
        Owner User
        LockedAt time.Time
    }
    
    class User {
        Name string
    }
    
    class LockRequest {
        Path string
        Ref lockRef
    }
    
    class LockResponse {
        Lock Lock
        Message string
    }
    
    class UnlockRequest {
        Force bool
        Ref lockRef
    }
    
    class UnlockResponse {
        Lock Lock
        Message string
    }
    
    Lock "1" --> "1" User : has owner
    LockResponse --> Lock : contains
    UnlockResponse --> Lock : contains
```

Sources: [locking/locks.go:197-208](), [locking/api.go:30-60](), [locking/api.go:90-111](), [locking/api.go:304-308]()

## Listing Locks

Git LFS provides a command to list existing locks in a repository.

### Command Syntax

```
git lfs locks [--path=<path>] [--id=<id>] [--limit=<n>] [--local] [--verify] [--json]
```

Options:
- `--path, -p <path>`: Filter locks matching a particular path
- `--id, -i <id>`: Filter locks matching a particular ID
- `--limit, -l <n>`: Maximum number of locks to display
- `--local`: Only list locally cached locks owned by the current user
- `--verify`: Verify lock ownership on server and mark own locks
- `--json, -j`: Output in JSON format

### Lock List Display

When listing locks, Git LFS displays:
1. The locked path
2. The owner's name
3. The lock ID

When using the `--verify` option, locks owned by the current user are prefixed with "O" to differentiate them from locks owned by others.

```mermaid
flowchart TD
    subgraph "Lock List Command Flow"
        User["User"] -->|"git lfs locks"| ListCmd["Locks Command"]
        ListCmd --> Filters["Apply filters"]
        
        Filters --> Verify{"--verify?"}
        Verify -->|Yes| VerifiableLocks["SearchLocksVerifiable()"]
        Verify -->|No| RegularLocks["SearchLocks()"]
        
        RegularLocks --> DisplayLocks["Display lock list"]
        VerifiableLocks --> MarkOwned["Mark owned locks"]
        MarkOwned --> DisplayLocks
    end
```

Sources: [commands/command_locks.go:20-132](), [locking/locks.go:210-240](), [locking/locks.go:242-320]()

## Lock Verification During Push

Git LFS automatically verifies locks during `git push` operations to prevent pushing changes to locked files that are owned by other users.

```mermaid
flowchart TD
    subgraph "Lock Verification Flow"
        Push["git push"] --> PrePush["Pre-Push Hook"]
        PrePush --> LockVerifier["Create Lock Verifier"]
        LockVerifier --> VerifyRefs["Verify locks for refs"]
        VerifyRefs --> SearchLocks["SearchLocksVerifiable"]
        SearchLocks --> CheckLocks{"Locked by others?"}
        CheckLocks -->|Yes| Block["Block push"]
        CheckLocks -->|No| Allow["Allow push"]
    end
```

Sources: [commands/lockverifier.go:26-171]()

## Lock Caching

Git LFS maintains a local cache of locks to improve performance and provide offline operation capabilities. This cache is updated during lock and unlock operations.

### Cache Structure

```mermaid
flowchart TD
    subgraph "Lock Cache Structure"
        LockClient["Lock Client"] --> LockCacher["Lock Cacher Interface"]
        LockCacher --> FileCache["File-based Cache"]
        FileCache --> CacheFile["Cache files by ref"]
        
        subgraph "Cache Operations"
            Add["Add(lock)"]
            Remove["RemoveById/RemoveByPath"]
            List["Locks()"]
            Save["Save()"]
        end
    end
```

Sources: [locking/locks.go:32-39](), [locking/locks.go:75-94](), [locking/locks.go:435-506]()

## Best Practices for Using File Locks

1. **Lock Before Editing**: Always lock files before making changes to avoid conflicts
2. **Unlock After Committing**: Unlock files after committing changes to allow others to work on them
3. **Use Verification**: Enable lock verification to prevent accidental changes to locked files
4. **Be Selective**: Only lock files that truly need exclusive access (typically binary files)
5. **Periodic Cleanup**: Regularly list and clean up stale locks

## Implementation Details

### LockClient Structure

The core of the locking system is the `Client` structure in the `locking` package:

```mermaid
classDiagram
    class Client {
        Remote string
        RemoteRef *git.Ref
        client lockClient
        cache LockCacher
        cacheDir string
        cfg *Configuration
        LocalWorkingDir string
        LocalGitDir string
        SetLockableFilesReadOnly bool
    }
    
    class lockClient {
        <<interface>>
        Lock(remote, lockReq) 
        Unlock(ref, remote, id, force)
        Search(remote, searchReq)
        SearchVerifiable(remote, vreq)
    }
    
    class httpLockClient {
        *lfsapi.Client
    }
    
    class LockCacher {
        <<interface>>
        Add(Lock)
        RemoveByPath(string)
        RemoveById(string)
        Locks() []Lock
        Clear()
        Save()
    }
    
    Client --> lockClient : uses
    Client --> LockCacher : uses
    httpLockClient ..|> lockClient : implements
```

Sources: [locking/locks.go:42-58](), [locking/api.go:15-20](), [locking/locks.go:32-39]()

### Error Handling

The locking system handles several specific error conditions:

1. **Lock ambiguity**: When multiple locks match a path (`ErrLockAmbiguous`)
2. **No matching locks**: When no locks match a path (`ErrNoMatchingLocks`)
3. **Server errors**: When the server returns an error message
4. **Authentication errors**: When credentials are invalid or missing

Sources: [locking/locks.go:23-30](), [locking/locks.go:388-417]()

## Related Pages

For more information about Git LFS's command line interface, see [Command Line Interface](#2).

For information about how Git LFS integrates with Git, see [Git Integration](#4).

---

# Page: Transfer System

# Transfer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [creds/creds.go](creds/creds.go)
- [creds/creds_test.go](creds/creds_test.go)
- [errors/types.go](errors/types.go)
- [lfsapi/auth.go](lfsapi/auth.go)
- [lfsapi/auth_test.go](lfsapi/auth_test.go)
- [lfsapi/client.go](lfsapi/client.go)
- [lfsapi/lfsapi.go](lfsapi/lfsapi.go)
- [lfshttp/standalone/standalone.go](lfshttp/standalone/standalone.go)
- [t/t-credentials-protect.sh](t/t-credentials-protect.sh)
- [tq/adapterbase.go](tq/adapterbase.go)
- [tq/api.go](tq/api.go)
- [tq/api_test.go](tq/api_test.go)
- [tq/basic_download.go](tq/basic_download.go)
- [tq/basic_upload.go](tq/basic_upload.go)
- [tq/custom.go](tq/custom.go)
- [tq/custom_test.go](tq/custom_test.go)
- [tq/manifest.go](tq/manifest.go)
- [tq/manifest_test.go](tq/manifest_test.go)
- [tq/ssh.go](tq/ssh.go)
- [tq/transfer.go](tq/transfer.go)
- [tq/transfer_queue.go](tq/transfer_queue.go)
- [tq/transfer_queue_test.go](tq/transfer_queue_test.go)
- [tq/transfer_test.go](tq/transfer_test.go)
- [tq/tus_upload.go](tq/tus_upload.go)

</details>



The Transfer System in Git LFS is responsible for efficiently transferring large files between local repositories and remote storage. It handles the complex tasks of uploading and downloading large objects, including authentication, concurrency management, retry logic, progress reporting, and supporting multiple transfer protocols.

For information about how Git LFS integrates with Git, see [Git Integration](#4). For details on how Git LFS formats and processes pointers, see [Pointer System](#4.1).

## Architecture Overview

The Transfer System is built around the `TransferQueue`, which orchestrates the entire transfer process. It interfaces with the Batch API to obtain transfer URLs and authentication details, then delegates the actual transfers to specialized adapters.

```mermaid
graph TD
    subgraph "Core Components"
        TQ["TransferQueue"]
        Manifest["Manifest"]
        BatchClient["BatchClient"]
    end
    
    subgraph "Transfer Adapters"
        BasicDownload["basicDownloadAdapter"]
        BasicUpload["basicUploadAdapter"]
        TusUpload["tusUploadAdapter"]
        CustomAdapter["customAdapter"]
        SSHAdapter["SSHAdapter"]
    end
    
    subgraph "Supporting Systems"
        API["LFS API Client"]
        Auth["Authentication"]
        Creds["Credential System"]
    end
    
    CLI["Git LFS Command"] --> TQ
    TQ --> Manifest
    TQ --> BatchClient
    Manifest --> BasicDownload
    Manifest --> BasicUpload
    Manifest --> TusUpload
    Manifest --> CustomAdapter
    Manifest --> SSHAdapter
    
    BatchClient --> API
    API --> Auth
    Auth --> Creds
    
    BasicDownload --> API
    BasicUpload --> API
    TusUpload --> API
    SSHAdapter --> SSH["SSH Client"]
```

Sources: [tq/transfer_queue.go](), [tq/manifest.go](), [tq/api.go]()

## Transfer Queue

The `TransferQueue` is the central orchestrator for all transfers in Git LFS. It manages:

1. Collecting transfers into batches for efficiency
2. Getting transfer information from the server through the Batch API
3. Selecting appropriate transfer adapters
4. Managing worker concurrency
5. Handling retries with exponential backoff
6. Reporting progress

```mermaid
graph TD
    subgraph "Transfer Queue Flow"
        Add["Add(transfer)"] --> Remember["remember(transfer)"]
        Add --> Incoming["incoming channel"]
        Incoming --> CollectBatches["collectBatches()"]
        CollectBatches --> EnqueueBatch["enqueueAndCollectRetriesFor(batch)"]
        EnqueueBatch --> BatchAPI["Batch API Request"]
        BatchAPI --> SelectAdapter["useAdapter(name)"]
        EnqueueBatch --> AddToAdapter["addToAdapter(transfers)"]
        AddToAdapter --> Adapter["Selected Adapter"]
        Adapter --> Results["TransferResults"]
        Results --> HandleResult["handleTransferResult()"]
        HandleResult -->|"Success"| Complete["Mark Complete"]
        HandleResult -->|"Error"| Retry["Retry Logic"]
        Retry -->|"Can Retry"| Incoming
        Retry -->|"Cannot Retry"| Error["Error Handling"]
    end
```

The key elements of `TransferQueue` include:

- **Batching**: Groups transfers for efficiency via the `collectBatches` method
- **Worker Pool**: Manages concurrent transfers (default: 8)
- **Retry Mechanism**: Implements exponential backoff with configurable limits
- **Progress Reporting**: Reports progress through callbacks

Sources: [tq/transfer_queue.go:184-215](), [tq/transfer_queue.go:437-505](), [tq/transfer_queue.go:541-689]()

## Transfer Adapters

The Transfer System supports multiple transfer protocols through its adapter architecture. All adapters implement the `Adapter` interface:

```mermaid
classDiagram
    class Adapter {
        <<interface>>
        +Name() string
        +Direction() Direction
        +Begin(cfg AdapterConfig, cb ProgressCallback) error
        +Add(transfers []*Transfer) chan TransferResult
        +End()
    }
    
    class adapterBase {
        +name string
        +direction Direction
        +transferImpl transferImplementation
        +Begin()
        +Add()
        +End()
        +worker()
    }
    
    class basicDownloadAdapter {
        +DoTransfer()
        +download()
    }
    
    class basicUploadAdapter {
        +DoTransfer()
    }
    
    class tusUploadAdapter {
        +DoTransfer()
    }
    
    class customAdapter {
        +path string
        +args string
        +DoTransfer()
        +exchangeMessage()
    }
    
    class SSHAdapter {
        +DoTransfer()
        +upload()
        +download()
    }
    
    Adapter <|.. adapterBase
    adapterBase <|-- basicDownloadAdapter
    adapterBase <|-- basicUploadAdapter
    adapterBase <|-- tusUploadAdapter
    adapterBase <|-- customAdapter
    adapterBase <|-- SSHAdapter
```

The system includes the following built-in adapters:

1. **Basic**: Simple HTTP transfers using standard GET/PUT operations
2. **TUS**: Resumable uploads using the TUS protocol
3. **Custom**: External process-based transfers for extensibility
4. **SSH**: Git LFS SSH protocol for direct SSH transfers

Sources: [tq/transfer.go:223-253](), [tq/adapterbase.go:20-35](), [tq/basic_download.go:19-22](), [tq/basic_upload.go:23-26](), [tq/tus_upload.go:20-23](), [tq/custom.go:24-31](), [tq/ssh.go:151-155]()

## Transfer Process

A typical transfer follows this sequence:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant TQ as "TransferQueue"
    participant Batch as "BatchClient"
    participant Server as "LFS Server"
    participant Adapter as "Transfer Adapter"
    
    Client->>TQ: Add(transfer)
    TQ->>TQ: Collect into batch
    TQ->>Batch: Batch(transfers)
    Batch->>Server: POST /objects/batch
    Server-->>Batch: URLs, auth info, actions
    Batch-->>TQ: BatchResponse
    TQ->>TQ: Select adapter
    TQ->>Adapter: Add(transfers)
    Adapter->>Server: Transfer data
    Server-->>Adapter: Response
    Adapter-->>TQ: TransferResult
    TQ-->>Client: Complete via Watch channel
```

### Upload Process

1. Client adds transfers to the queue with `Add()`
2. Queue collects transfers into batches
3. Queue gets upload URLs from the server via `Batch()`
4. Queue selects an appropriate adapter
5. Adapter uploads objects using the provided URLs
6. Queue verifies uploads and reports completion

### Download Process

1. Client adds transfers to the queue with `Add()`
2. Queue collects transfers into batches
3. Queue gets download URLs from the server via `Batch()`
4. Queue selects an appropriate adapter
5. Adapter downloads objects using the provided URLs
6. Queue verifies downloads and updates the local cache
7. Queue moves objects to their final location

Sources: [tq/transfer_queue.go:357-390](), [tq/api.go:45-56](), [tq/transfer_queue.go:699-739]()

## Batch API

The Batch API is central to the transfer process, allowing the client to efficiently request transfer information for multiple objects at once:

```mermaid
graph TD
    subgraph "batchRequest"
        Operation["operation: upload/download"]
        Objects["objects: array of transfers"]
        Adapters["transfers: available adapters"]
    end
    
    subgraph "BatchResponse"
        ResObjects["objects: array with actions"]
        ResAdapter["transfer: selected adapter"]
    end
    
    BatchClient["BatchClient"] --> BatchRequest["POST /objects/batch"]
    BatchRequest --> BatchResponse["Process response"]
    BatchResponse --> HandleObjects["Process object actions"]
```

The Batch API provides several key benefits:

- Groups multiple objects into a single request to reduce connection overhead
- Allows the server to select the optimal transfer adapter
- Provides authentication information for all transfers
- Returns object-specific URLs and actions

Sources: [tq/api.go:38-56](), [tq/api.go:68-120]()

## Retry Mechanism

Git LFS includes a sophisticated retry system for handling transient failures:

```mermaid
graph TD
    Error["Transfer Error"] --> IsRetriable{"Is Retriable?"}
    IsRetriable -->|"Yes"| UnderLimit{"Under Retry Limit?"}
    IsRetriable -->|"No"| Fail["Fail Transfer"]
    
    UnderLimit -->|"Yes"| Delay["Calculate Delay"]
    UnderLimit -->|"No"| Fail
    
    Delay --> ScheduleRetry["Schedule Retry"]
    ScheduleRetry --> RetryQueue["Retry Queue"]
    RetryQueue --> ProcessBatch["Process in Next Batch"]
```

The retry system includes:

- **Exponential Backoff**: Base delay doubles with each retry (starting at 250ms)
- **Maximum Retries**: Configurable maximum retry count (default: 8)
- **Maximum Delay**: Configurable maximum delay between retries (default: 10s)
- **Server-Controlled Delays**: Supports Retry-After headers
- **Error Classification**: Different handling for different error types

Sources: [tq/transfer_queue.go:23-82](), [tq/transfer_queue.go:799-1051](), [errors/types.go:177-204]()

## Authentication

The transfer system integrates with Git LFS's authentication system to securely access remote repositories:

```mermaid
graph TD
    Request["Transfer Request"] --> NeedsAuth{"Needs Auth?"}
    NeedsAuth -->|"Yes"| GetCreds["Get Credentials"]
    NeedsAuth -->|"No"| Execute["Execute Transfer"]
    
    GetCreds --> CredSources["Credential Sources"]
    CredSources --> Netrc["Netrc File"]
    CredSources --> GitCred["Git Credential"]
    CredSources --> Cache["Credential Cache"]
    CredSources --> AskPass["Git AskPass"]
    
    Netrc --> SetAuth["Set Auth Header"]
    GitCred --> SetAuth
    Cache --> SetAuth
    AskPass --> SetAuth
    
    SetAuth --> Execute
    Execute --> Result{"Success?"}
    
    Result -->|"Yes"| ApproveCreds["Approve Credentials"]
    Result -->|"No"| RejectCreds["Reject Credentials"]
```

The authentication process:

1. Checks if authentication is needed for the request
2. Uses various credential sources to obtain credentials
3. Sets appropriate authorization headers
4. Approves or rejects credentials based on the response
5. Caches successful credentials for reuse

Sources: [lfsapi/auth.go:25-43](), [lfsapi/auth.go:70-104](), [creds/creds.go:19-36](), [creds/creds.go:133-185]()

## Manifest

The `Manifest` manages available transfer adapters and their configuration:

```mermaid
graph TD
    subgraph "Manifest"
        Config["Configuration"]
        AdapterReg["Adapter Registry"]
        Factory["Adapter Factory"]
    end
    
    Config --> MaxRetries["maxRetries"]
    Config --> MaxDelay["maxRetryDelay"]
    Config --> Concurrency["concurrentTransfers"]
    Config --> BasicOnly["basicTransfersOnly"]
    
    AdapterReg --> DownloadAdapters["downloadAdapterFuncs"]
    AdapterReg --> UploadAdapters["uploadAdapterFuncs"]
    
    Factory --> NewAdapter["NewAdapter()"]
    Factory --> NewAdapterOrDefault["NewAdapterOrDefault()"]
    
    External["External Config"] --> Config
    NewAdapter --> AdapterReg
    NewAdapterOrDefault --> AdapterReg
```

The `Manifest` provides:

- Registration of transfer adapters
- Configuration of transfer parameters
- Selection of appropriate adapters
- Creation of adapter instances

Sources: [tq/manifest.go:20-38](), [tq/manifest.go:129-148](), [tq/manifest.go:296-337]()

## Configuration

The Transfer System is highly configurable through Git config:

| Configuration | Default | Description |
|---------------|---------|-------------|
| `lfs.concurrenttransfers` | 8 | Number of concurrent transfers |
| `lfs.basictransfersonly` | false | Use only basic HTTP adapter |
| `lfs.transfer.maxretries` | 8 | Maximum number of retries per object |
| `lfs.transfer.maxretrydelay` | 10 | Maximum retry delay in seconds |
| `lfs.tustransfers` | false | Enable TUS protocol for uploads |
| `lfs.customtransfer.<name>.path` | - | Path to custom transfer adapter |
| `lfs.customtransfer.<name>.args` | - | Arguments for custom adapter |
| `lfs.customtransfer.<name>.concurrent` | true | Whether adapter supports concurrency |
| `lfs.customtransfer.<name>.direction` | both | Transfer direction (upload, download, both) |
| `lfs.standalonetransferagent` | - | Custom transfer adapter for all transfers |

Sources: [tq/manifest.go:187-261](), [tq/custom.go:354-399]()

## Custom Transfer Adapters

Git LFS supports custom transfer adapters for extending its capabilities:

```mermaid
sequenceDiagram
    participant LFS as "Git LFS"
    participant Custom as "Custom Adapter"
    
    LFS->>Custom: init {"event":"init","operation":"download","remote":"origin","concurrent":true}
    Custom-->>LFS: {"event":"init"}
    
    LFS->>Custom: download {"event":"download","oid":"abc123","size":123,"action":{...}}
    Custom-->>LFS: {"event":"progress","oid":"abc123","bytesSoFar":50,"bytesSinceLast":50}
    Custom-->>LFS: {"event":"complete","oid":"abc123","path":"/tmp/file"}
    
    LFS->>Custom: terminate {"event":"terminate"}
```

Custom adapters:
- Are external processes that communicate via line-delimited JSON
- Can implement any transfer protocol
- Can provide progress updates
- Have a defined lifecycle (init, transfer, terminate)

Sources: [tq/custom.go:64-110](), [tq/custom.go:259-340]()

## Basic HTTP Adapter Implementation

The basic HTTP adapters implement straightforward HTTP transfers:

### Download

The `basicDownloadAdapter` works as follows:
1. Creates a temporary file to save the download
2. Attempts to resume a partial download if possible
3. Makes an HTTP request with Range header if resuming
4. Streams the download to a temporary file
5. Verifies the SHA-256 hash of the downloaded content
6. Moves the file to its final location

### Upload

The `basicUploadAdapter` works as follows:
1. Opens the file to upload
2. Sets appropriate headers (Content-Length, Content-Type)
3. Streams the file content to the server
4. Handles authentication if needed
5. Verifies the upload was successful

Sources: [tq/basic_download.go:40-263](), [tq/basic_upload.go:44-156]()

## Performance Considerations

The Transfer System includes several optimizations:

1. **Batch Processing**: Reduces API overhead by grouping transfers
2. **Concurrency**: Parallel transfers with configurable limits
3. **Sorting**: Processes smallest objects first to maximize throughput (see `batch.Less` and `batch.Swap`)
4. **Resumable Transfers**: Can resume interrupted downloads
5. **Worker Pooling**: Reuses connections and resources
6. **Retry Management**: Exponential backoff with configurable limits
7. **Credential Caching**: Reduces authentication overhead

Sources: [tq/transfer_queue.go:84-139](), [tq/transfer_queue.go:437-505](), [tq/basic_download.go:40-157]()

## Error Handling

The Transfer System includes sophisticated error handling:

1. **Retriable Errors**: Automatically retried with backoff
2. **Authentication Errors**: Prompt for credentials and retry
3. **Rate Limiting**: Respect server-provided `Retry-After` headers
4. **Corruption Detection**: Verify object integrity after transfer
5. **Non-existence Errors**: Report clearly when objects don't exist

Sources: [tq/transfer_queue.go:1020-1051](), [errors/types.go:177-204]()

## Integration with Other Git LFS Components

The Transfer System integrates with several other Git LFS components:

1. **Command Line Interface**: Commands like `fetch`, `push`, and `pull` use the Transfer System
2. **Pointer System**: Translates between pointers and actual content using the Transfer System
3. **Filter Process**: Uses the Transfer System during smudge operations
4. **Progress Reporting**: Reports transfer progress to the user interface
5. **Locking System**: Verifies locks before transfers

The Transfer System is central to Git LFS's ability to efficiently manage large files while keeping the Git repository lightweight.

Sources: [tq/transfer_queue.go:302-334]()

---

# Page: Transfer Queue

# Transfer Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [errors/types.go](errors/types.go)
- [lfshttp/standalone/standalone.go](lfshttp/standalone/standalone.go)
- [tq/adapterbase.go](tq/adapterbase.go)
- [tq/api.go](tq/api.go)
- [tq/api_test.go](tq/api_test.go)
- [tq/basic_download.go](tq/basic_download.go)
- [tq/basic_upload.go](tq/basic_upload.go)
- [tq/custom.go](tq/custom.go)
- [tq/custom_test.go](tq/custom_test.go)
- [tq/manifest.go](tq/manifest.go)
- [tq/manifest_test.go](tq/manifest_test.go)
- [tq/ssh.go](tq/ssh.go)
- [tq/transfer.go](tq/transfer.go)
- [tq/transfer_queue.go](tq/transfer_queue.go)
- [tq/transfer_queue_test.go](tq/transfer_queue_test.go)
- [tq/transfer_test.go](tq/transfer_test.go)
- [tq/tus_upload.go](tq/tus_upload.go)

</details>



## Purpose and Overview

The Transfer Queue is a critical component of Git LFS that manages the asynchronous upload and download of large files between the local Git repository and remote storage. It handles batching, authentication, concurrency, progress reporting, and error recovery with automatic retries. 

For information about the specific transfer adapters that implement different transfer protocols, see [Transfer Adapters](#3.2). For details on creating custom transfer mechanisms, see [Custom Transfer Adapters](#3.3).

## Architecture

```mermaid
classDiagram
    class TransferQueue {
        -direction: Direction
        -client: *tqClient
        -adapter: Adapter
        -manifest: Manifest
        -transfers: map[string]*objects
        -batchSize: int
        -incoming: chan *objectTuple
        -errorc: chan error
        -rc: *retryCounter
        -wait: *abortableWaitGroup
        +Add(name, path, oid string, size int64, missing bool, err error)
        +Wait()
        +collectBatches()
        +enqueueAndCollectRetriesFor(batch batch)
        +addToAdapter(endpoint, transfers)
    }

    class objectTuple {
        +Name: string
        +Path: string
        +Oid: string
        +Size: int64
        +Missing: bool
        +ReadyTime: time.Time
        +retryLaterTime: time.Time
        +ToTransfer(): *Transfer
    }

    class batch {
        +Concat(other batch, size int): (left, right batch, minWait time.Duration)
        +ToTransfers(): []*Transfer
        +Len(), Less(), Swap() 
    }

    class retryCounter {
        +MaxRetries: int
        +MaxRetryDelay: int
        -count: map[string]int
        +Increment(oid string): int
        +CanRetry(oid string): (int, bool)
        +ReadyTime(oid string): time.Time
    }

    class abortableWaitGroup {
        -wq: sync.WaitGroup
        -counter: int
        -abort: bool
        +Add(delta int)
        +Done()
        +Abort()
        +Wait()
    }

    TransferQueue --> retryCounter: manages retries
    TransferQueue --> batch: processes in batches
    batch --> objectTuple: contains
    TransferQueue --> abortableWaitGroup: tracks completion
    TransferQueue "1" *-- "*" objectTuple: queues
```

Sources: [tq/transfer_queue.go:184-215](). [tq/transfer_queue.go:23-82](). [tq/transfer_queue.go:84-139](). [tq/transfer_queue.go:141-182]().

## Transfer Queue Workflow

The Transfer Queue follows a producer-consumer pattern with batching for efficiency:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Queue as "TransferQueue"
    participant Batch as "Batch API"
    participant Adapter as "Transfer Adapter"
    participant Remote as "Remote Storage"

    User->>Queue: Add(oid, size, path...)
    Queue->>Queue: remember(objectTuple)
    Queue->>Queue: incoming <- objectTuple
    
    Note over Queue: Collector Goroutine
    Queue->>Queue: collectBatches()
    Queue->>Queue: next = append(next, objectTuple)
    Queue->>Batch: Batch(transfers)
    Batch-->>Queue: BatchResponse(objects, actions)
    
    Queue->>Queue: useAdapter(adapterName)
    Queue->>Adapter: Add(transfers...)
    
    Adapter->>Remote: DoTransfer(transfer)
    Remote-->>Adapter: Result
    Adapter-->>Queue: TransferResult
    
    Queue->>Queue: handleTransferResult(result)
    
    User->>Queue: Wait()
    Queue-->>User: Complete
```

Sources: [tq/transfer_queue.go:357-390](). [tq/transfer_queue.go:437-505](). [tq/transfer_queue.go:530-641](). [tq/transfer_queue.go:683-689](). 

## Core Components

### TransferQueue

The `TransferQueue` is the central orchestrator that manages the transfer process. It receives transfer requests, batches them for efficiency, interacts with the Git LFS API to get transfer details, distributes work to appropriate transfer adapters, and handles retries for failed transfers.

Key properties:
- `direction`: Specifies whether this queue is for uploads or downloads
- `batchSize`: Number of transfers processed in a single batch (defaults to 100)
- `transfers`: Map of OIDs to `objects` being transferred
- `adapter`: The transfer adapter currently in use
- `manifest`: Registry of available transfer adapters
- `rc`: Retry counter that tracks retry attempts per object

Key methods:
- `Add()`: Adds a new transfer to the queue
- `Wait()`: Waits for all transfers to complete
- `collectBatches()`: Groups transfers into batches for efficient processing
- `enqueueAndCollectRetriesFor()`: Processes a batch and collects failed transfers for retry

Sources: [tq/transfer_queue.go:184-215](). [tq/transfer_queue.go:302-346](). [tq/transfer_queue.go:437-505]().

### objectTuple and objects

`objectTuple` represents a single file to be transferred, with its metadata and current state:

```go
type objectTuple struct {
    Name, Path, Oid string
    Size            int64
    Missing         bool
    ReadyTime       time.Time
    retryLaterTime  time.Time
}
```

The `objects` type maintains a list of `objectTuple`s with the same OID (supporting deduplication) and tracks completion status.

Sources: [tq/transfer_queue.go:222-255](). [tq/transfer_queue.go:249-264]().

### Batching Mechanism

The queue processes transfers in batches for efficiency. The `batch` type implements the `sort.Interface` to order objects by size, ensuring larger objects start first to optimize worker utilization.

The batching process:
1. Collects transfers from the `incoming` channel until batch size is reached
2. Sorts the batch by size (largest first)
3. Makes a Batch API call to get transfer details
4. Passes transfers to the appropriate adapter
5. Collects results and handles retries

Sources: [tq/transfer_queue.go:84-139](). [tq/transfer_queue.go:437-505]().

### Retry System

Transfer Queue implements a sophisticated retry system with exponential backoff:

```mermaid
flowchart TD
    A["Transfer Fails"] --> B{"Is Error Retriable?"}
    B -->|"Yes"| C{"Retry Count < MaxRetries?"}
    B -->|"No"| D["Report Error\nMark as Failed"]
    
    C -->|"Yes"| E["Increment Retry Count"]
    C -->|"No"| D
    
    E --> F["Calculate Backoff Time"]
    F --> G["Set ReadyTime"]
    G --> H["Add to Retry Batch"]
    
    H --> I["Process Next Batch"]
    I --> J["When ReadyTime Reached\nRetry Transfer"]
```

The `retryCounter` manages retry attempts per OID and calculates backoff delays using exponential backoff. Failed transfers may be retried immediately or scheduled for later retry, depending on the error type.

Key components:
- `retryCounter.Increment()`: Increments the retry count for an OID
- `retryCounter.CanRetry()`: Checks if more retries are allowed
- `retryCounter.ReadyTime()`: Calculates when the next retry should occur
- `TransferQueue.canRetryObject()`: Determines if an error is retriable for a specific object

Sources: [tq/transfer_queue.go:23-82](). [tq/transfer_queue.go:1020-1051](). [errors/types.go:179-204]().

## Queue Lifecycle

### Queue Initialization

The `NewTransferQueue` function creates a new queue with specified options:

```go
func NewTransferQueue(dir Direction, manifest Manifest, remote string, options ...Option) *TransferQueue {
    // Initialize queue with default values
    // Start background collector goroutine
    // Return queue ready for use
}
```

Options control behavior such as batch size, progress reporting, and dry-run mode.

Sources: [tq/transfer_queue.go:302-346]().

### Adding Transfers

Objects are added to the queue using the `Add` method:

```go
queue.Add(name, path, oid, size, missing, nil)
```

When an object is added:
1. It's wrapped in an `objectTuple`
2. The queue checks if this OID is already being transferred (deduplication)
3. If unique, it's sent to the `incoming` channel for batching
4. If duplicate, no additional transfer is queued, but the object's metadata is saved for notification

Sources: [tq/transfer_queue.go:357-390](). [tq/transfer_queue.go:396-414]().

### Batch Processing

The core of the queue's functionality happens in the `collectBatches` method, which runs as a goroutine and:

1. Collects objects from the `incoming` channel into batches
2. Makes API requests to get transfer details using `enqueueAndCollectRetriesFor`
3. Uses transfer adapters to perform actual transfers
4. Collects results and handles retries
5. Continues until all transfers are complete

Sources: [tq/transfer_queue.go:437-505](). [tq/transfer_queue.go:530-641]().

### Adapter Selection and Usage

The queue selects and uses transfer adapters based on server response:

1. The Batch API response specifies which transfer adapter to use
2. The queue gets the adapter from its manifest (or creates a new one)
3. The adapter is initialized with configuration and callbacks
4. Transfers are passed to the adapter for processing

Sources: [tq/transfer_queue.go:878-902](). [tq/transfer_queue.go:701-739]().

### Error Handling and Retries

The queue handles transfer errors with a sophisticated retry system:

1. When a transfer fails, the queue checks if the error is retriable
2. If retriable, it's added to a retry batch with an appropriate delay
3. Non-retriable errors are reported immediately
4. Objects that exceed their retry limit are marked as failed

Sources: [tq/transfer_queue.go:797-876](). [tq/transfer_queue.go:1020-1051]().

## Integration with Transfer Adapters

The Transfer Queue delegates actual transfer operations to adapter implementations:

```mermaid
flowchart TD
    subgraph "Transfer Queue System"
        TQ["TransferQueue"]
        Manifest["Manifest"]
        TQ --"Gets adapter from"--> Manifest
        
        subgraph "Transfer Adapters"
            BasicHTTP["Basic HTTP Adapter"]
            TUS["TUS Adapter (Resumable)"]
            SSH["SSH Adapter"]
            Custom["Custom Adapters"]
        end
        
        TQ --"Uses"---> BasicHTTP
        TQ --"Uses"---> TUS
        TQ --"Uses"---> SSH
        TQ --"Uses"---> Custom
    end
    
    Remote["Remote LFS Server"]
    
    BasicHTTP --"HTTP/HTTPS"--> Remote
    TUS --"HTTP/HTTPS with TUS protocol"--> Remote
    SSH --"SSH protocol"--> Remote
    Custom --"Custom protocol"--> Remote
```

The key integration points:
1. During queue initialization, the manifest provides adapter registry
2. After batch API response, appropriate adapter is selected based on server's preference
3. The queue calls `adapter.Add()` with a batch of transfers
4. Results flow back through callback mechanism

Sources: [tq/manifest.go:20-41](). [tq/transfer.go:223-253](). [tq/transfer_queue.go:878-902]().

## Performance Considerations

The Transfer Queue incorporates several optimizations:

1. **Batching**: Groups multiple transfers into batches to reduce API overhead
2. **Concurrent Transfers**: Processes multiple transfers simultaneously (configurable)
3. **Transfer Ordering**: Processes larger files first to maximize worker utilization
4. **Adaptive Retries**: Uses exponential backoff for retries to avoid overwhelming servers
5. **Deduplication**: Prevents redundant transfers of the same object

The queue can be tuned with several configuration options:
- `lfs.concurrenttransfers`: Controls how many transfers run concurrently
- `lfs.transfer.maxretries`: Maximum number of retry attempts per object
- `lfs.transfer.maxretrydelay`: Maximum delay between retries (in seconds)

Sources: [tq/manifest.go:211-240](). [tq/transfer_queue.go:84-139]().

## Conclusion

The Transfer Queue is a sophisticated component that handles the complexities of transferring large files efficiently, reliably, and securely. It balances efficiency with fault tolerance through its batching and retry mechanisms, while providing hooks for progress reporting and supporting multiple transfer protocols through adapters.

Understanding the Transfer Queue is essential for anyone looking to extend or customize Git LFS's transfer capabilities, or to diagnose and troubleshoot transfer issues.

---

# Page: Transfer Adapters

# Transfer Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom-transfers.md](docs/custom-transfers.md)
- [errors/types.go](errors/types.go)
- [lfshttp/standalone/standalone.go](lfshttp/standalone/standalone.go)
- [tq/adapterbase.go](tq/adapterbase.go)
- [tq/api.go](tq/api.go)
- [tq/api_test.go](tq/api_test.go)
- [tq/basic_download.go](tq/basic_download.go)
- [tq/basic_upload.go](tq/basic_upload.go)
- [tq/custom.go](tq/custom.go)
- [tq/custom_test.go](tq/custom_test.go)
- [tq/manifest.go](tq/manifest.go)
- [tq/manifest_test.go](tq/manifest_test.go)
- [tq/ssh.go](tq/ssh.go)
- [tq/transfer.go](tq/transfer.go)
- [tq/transfer_queue.go](tq/transfer_queue.go)
- [tq/transfer_queue_test.go](tq/transfer_queue_test.go)
- [tq/transfer_test.go](tq/transfer_test.go)
- [tq/tus_upload.go](tq/tus_upload.go)

</details>



## Purpose and Overview

This document explains the transfer adapter system in Git LFS, which provides the mechanisms for uploading and downloading large files between clients and LFS servers. Transfer adapters are responsible for the actual file transfer operations, with different adapter types optimized for different scenarios and protocols.

For information about the overall transfer process and queue management, see [Transfer System](#3). For details on custom transfer implementations, see [Custom Transfer Adapters](#3.3).

## Transfer Adapter Architecture

The transfer adapter system uses a pluggable architecture that allows Git LFS to support multiple transfer protocols while maintaining a consistent interface for the rest of the system.

```mermaid
graph TD
    Client["Git LFS Client"] --> TQ["TransferQueue"]
    TQ --> BatchAPI["Batch API Client"]
    TQ --> Manifest["Manifest"]
    
    Manifest --> AdapterTypes["Adapter Registry"]
    AdapterTypes --> BasicAdapter["Basic HTTP Adapter"]
    AdapterTypes --> TUSAdapter["TUS Adapter"]
    AdapterTypes --> SSHAdapter["SSH Adapter"]
    AdapterTypes --> CustomAdapter["Custom Adapters"]
    
    TQ -- "selects and uses" --> Adapters["Transfer Adapter"]
    
    Adapters --> BasicAdapter
    Adapters --> TUSAdapter
    Adapters --> SSHAdapter
    Adapters --> CustomAdapter
    
    BasicAdapter -- "HTTP" --> LFSServer["LFS Server"]
    TUSAdapter -- "TUS Protocol" --> LFSServer
    SSHAdapter -- "SSH Protocol" --> LFSServer
    CustomAdapter -- "Custom Protocol" --> LFSServer
```

Sources: [tq/manifest.go:20-378](), [tq/transfer.go:223-235]()

### Key Components

1. **Manifest**: Maintains the registry of available transfer adapters and handles adapter creation.
2. **Adapters**: Implement the transfer functionality for specific protocols.
3. **TransferQueue**: Orchestrates the transfer process and communicates with adapters.

The system is designed to be extensible, allowing for both built-in adapter types and custom implementations.

## Adapter Interface

All transfer adapters implement a common interface, defined in the `Adapter` interface:

```mermaid
classDiagram
    class Adapter {
        +Name() string
        +Direction() Direction
        +Begin(cfg AdapterConfig, cb ProgressCallback) error
        +Add(transfers ...*Transfer) ~chan TransferResult
        +End()
    }
    class Direction {
        Upload
        Download
        Checkout
    }
    Direction <.. Adapter
```

Sources: [tq/transfer.go:15-22](), [tq/transfer.go:223-253]()

### Key Methods

- **Name()**: Returns the adapter's unique name (e.g., "basic", "tus")
- **Direction()**: Indicates whether the adapter handles uploads or downloads
- **Begin()**: Initializes the adapter for a batch of transfers
- **Add()**: Adds one or more transfers to be processed by the adapter
- **End()**: Signals that all transfers have been added and cleans up resources

## Built-in Adapter Types

Git LFS includes several built-in adapter types for different transfer scenarios:

### Basic HTTP Adapter

The default adapter that uses simple HTTP requests for both uploads and downloads.

- **Upload**: Uses HTTP PUT requests with content-length specified
- **Download**: Uses HTTP GET requests with support for resuming via Range headers
- **Key Advantages**: Widely compatible, simple implementation

Sources: [tq/basic_upload.go:1-245](), [tq/basic_download.go:1-288]()

### TUS Adapter

Implements the [tus.io](http://tus.io) protocol for resumable uploads.

- **Protocol**: TUS 1.0.0 (resumable upload protocol)
- **Key Advantage**: Allows interrupted uploads to be resumed from where they left off
- **Usage**: Only used for uploads (not downloads)

Sources: [tq/tus_upload.go:1-172]()

### SSH Adapter

Transfers files over SSH using a custom Git LFS protocol.

- **Protocol**: Custom Git LFS SSH protocol
- **Advantages**: Works directly over SSH without requiring HTTP services
- **Usage**: Both uploads and downloads

Sources: [tq/ssh.go:1-430]()

### Custom Adapters

External processes that implement the Git LFS custom transfer protocol.

- **Implementation**: External executables that communicate via stdin/stdout
- **Protocol**: Line-delimited JSON messages
- **Flexibility**: Can use any transfer mechanism (FTP, cloud storage APIs, etc.)

Sources: [tq/custom.go:1-408](), [docs/custom-transfers.md:1-320]()

## Adapter Selection Process

When a transfer operation is initiated, the adapter is selected through the following process:

```mermaid
sequenceDiagram
    participant Client as "Git LFS Client"
    participant TQ as "TransferQueue"
    participant API as "LFS API Server" 
    participant Manifest as "Manifest"
    participant Adapter as "Selected Adapter"
    
    Client->>TQ: Add(oid, size, path)
    activate TQ
    TQ->>API: Batch Request(oids, adapter names)
    API->>TQ: Batch Response(objects, adapter name)
    
    TQ->>Manifest: NewAdapterOrDefault(adapter name)
    Manifest->>TQ: Return adapter instance
    
    TQ->>Adapter: Begin()
    TQ->>Adapter: Add(transfers)
    Adapter-->>TQ: Transfer results
    TQ->>Client: Complete notification
    deactivate TQ
```

Sources: [tq/api.go:38-52](), [tq/transfer_queue.go:301-334](), [tq/transfer_queue.go:878-896]()

### Standalone Transfer Agents

In some cases, transfer adapters can operate without requiring the LFS API server to provide transfer actions:

- **Configuration**: Set via `lfs.standalonetransferagent` or `lfs.<url>.standalonetransferagent`
- **Use Case**: Local file system transfers or custom adapters that don't need server coordination
- **Implementation**: Uses a custom transfer adapter configured to work independently

Sources: [tq/manifest.go:163-166](), [tq/manifest.go:223-227](), [lfshttp/standalone/standalone.go:25-320]()

## AdapterBase Implementation

Most adapters build on the `adapterBase` which handles common functionality:

- Worker management and concurrency
- Authentication handling
- Retry logic
- Progress reporting

```mermaid
classDiagram
    class adapterBase {
        +fs *Filesystem
        +name string
        +direction Direction
        +transferImpl transferImplementation
        +apiClient *lfsapi.Client
        +remote string
        +Name() string
        +Direction() Direction
        +Begin() error
        +Add() ~chan TransferResult
        +End()
    }
    
    class basicUploadAdapter {
        +tempDir() string
        +WorkerStarting() object
        +WorkerEnding()
        +DoTransfer() error
    }
    
    class tusUploadAdapter {
        +WorkerStarting() object
        +WorkerEnding()
        +DoTransfer() error
    }
    
    class SSHAdapter {
        +WorkerStarting() object
        +WorkerEnding()
        +DoTransfer() error
        +upload() error
        +download() error
    }
    
    adapterBase <|-- basicUploadAdapter
    adapterBase <|-- tusUploadAdapter 
    adapterBase <|-- SSHAdapter
```

Sources: [tq/adapterbase.go:16-256]()

## Configuration Options

Transfer adapters can be configured through Git config settings:

### Global Options

- `lfs.concurrenttransfers`: Number of concurrent transfers (default: 8)
- `lfs.basictransfersonly`: Use only the basic adapter (default: false)
- `lfs.tustransfers`: Enable TUS adapter for uploads (default: false)
- `lfs.standalonetransferagent`: Use a standalone transfer agent

### Retry Options

- `lfs.transfer.maxretries`: Maximum number of retries (default: 8)
- `lfs.transfer.maxretrydelay`: Maximum delay between retries in seconds (default: 10)

### Custom Adapter Options

- `lfs.customtransfer.<name>.path`: Path to the custom transfer executable
- `lfs.customtransfer.<name>.args`: Arguments to pass to the executable
- `lfs.customtransfer.<name>.concurrent`: Whether to run multiple instances (default: true)
- `lfs.customtransfer.<name>.direction`: Transfer direction ("upload", "download", or "both")

Sources: [tq/manifest.go:213-229](), [tq/custom.go:367-398]()

## Transfer Adapter Registration

Transfer adapters are registered with the manifest during initialization:

```mermaid
sequenceDiagram
    participant Manifest
    participant ConfigureBasic as "configureBasicAdapter"
    participant ConfigureTUS as "configureTusAdapter"
    participant ConfigureSSH as "configureSSHAdapter"
    participant ConfigureCustom as "configureCustomAdapters"
    
    Manifest->>ConfigureBasic: Register basic adapters
    ConfigureBasic->>Manifest: Register basic download adapter
    ConfigureBasic->>Manifest: Register basic upload adapter
    
    Manifest->>ConfigureTUS: Register TUS adapter
    ConfigureTUS->>Manifest: Register TUS upload adapter
    
    Manifest->>ConfigureSSH: Register SSH adapters
    ConfigureSSH->>Manifest: Register SSH download adapter
    ConfigureSSH->>Manifest: Register SSH upload adapter
    
    Manifest->>ConfigureCustom: Register custom adapters
    ConfigureCustom->>Manifest: Register custom download adapters
    ConfigureCustom->>Manifest: Register custom upload adapters
```

Sources: [tq/manifest.go:254-260](), [tq/basic_download.go:265-278](), [tq/basic_upload.go:213-226](), [tq/tus_upload.go:158-171](), [tq/ssh.go:418-429](), [tq/custom.go:353-399]()

## Adapter Usage in Transfer Queue

The TransferQueue uses adapters as follows:

1. The queue gathers transfers into batches
2. It sends batch requests to the LFS API to determine how to process each object
3. Based on the API response, it selects an appropriate adapter
4. It initializes the adapter and sends transfers to it
5. It handles failures, retries, and reports progress

Sources: [tq/transfer_queue.go:184-987](), [tq/transfer_queue.go:601-645](), [tq/transfer_queue.go:878-896]()

## Error Handling and Retries

Transfer adapters include sophisticated error handling and retry mechanisms:

- **Retriable errors**: Network issues, temporary server errors (5xx)
- **Non-retriable errors**: Authentication failures, permanent server errors (4xx)
- **Retry strategy**: Exponential backoff with configurable limits
- **Retry-After support**: Respects server-provided retry delay

```mermaid
flowchart TD
    Start["Transfer Start"] --> Attempt["Attempt Transfer"]
    Attempt --> Check{"Success?"}
    Check -- "Yes" --> Complete["Transfer Complete"]
    Check -- "No" --> Retriable{"Retriable Error?"}
    Retriable -- "No" --> Fail["Transfer Failed"]
    Retriable -- "Yes" --> MaxRetries{"Max Retries\nReached?"}
    MaxRetries -- "Yes" --> Fail
    MaxRetries -- "No" --> RetryAfter{"Has Retry-After\nHeader?"}
    RetryAfter -- "Yes" --> WaitServer["Wait Server-Specified Time"]
    RetryAfter -- "No" --> WaitBackoff["Wait With Exponential Backoff"]
    WaitServer --> Retry["Increment Retry Count"]
    WaitBackoff --> Retry
    Retry --> Attempt
```

Sources: [tq/transfer_queue.go:1019-1050](), [errors/types.go:179-204](), [errors/types.go:406-440]()

## Summary

Transfer adapters provide the actual implementation for moving files between Git LFS clients and servers. The system's pluggable architecture allows for different transfer mechanisms to be used based on requirements, server capabilities, and configuration. Built-in adapters cover the most common use cases, while the custom adapter protocol enables extending Git LFS to work with any transport mechanism.

---

# Page: Custom Transfer Adapters

# Custom Transfer Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom-transfers.md](docs/custom-transfers.md)

</details>



## Purpose and Scope

Custom Transfer Adapters in Git LFS provide a mechanism to extend and customize how large files are transferred between Git repositories and storage backends. These adapters enable alternative transfer methods beyond the standard HTTP-based transfers, allowing for specialized protocols, enterprise storage solutions, or custom integration with existing infrastructure.

This document explains how to implement, configure, and use custom transfer adapters in Git LFS. For information about the general transfer system and standard transfer adapters, see [Transfer System](#3) and [Transfer Adapters](#3.2).

## Overview of Custom Transfer Adapters

Git LFS supports extending its transfer capabilities by allowing external processes to handle file transfers. These custom transfer adapters are standalone executables that communicate with Git LFS through a defined protocol over standard input/output streams. This enables integration with virtually any storage or transfer system, including NFS, specialized cloud storage, or proprietary enterprise storage solutions.

```mermaid
graph TD
    GitLFS["Git LFS Command"] --> CommandAPI["Commands API"]
    CommandAPI --> TransferQueue["Transfer Queue"]
    TransferQueue --> TransferManifest["Transfer Manifest"]
    TransferManifest --> AdapterSelection{"Adapter Selection"}
    AdapterSelection -->|"Standard"| StandardAdapters["Standard Adapters"]
    AdapterSelection -->|"Custom"| CustomAdapters["Custom Adapters"]
    StandardAdapters --> BasicHTTP["Basic HTTP"]
    StandardAdapters --> TUS["TUS Protocol"]
    CustomAdapters --> CustomProcess["Custom Process"]
    CustomProcess --> StdinStdout["stdin/stdout Protocol"]
    CustomProcess --> ExternalStorage["External Storage System"]
```

**Diagram: Custom Transfer Adapters in Git LFS Architecture**

Sources: [docs/custom-transfers.md:3-15]()

## Transfer Type Selection

When Git LFS decides which transfer method to use, it follows a specific process to determine whether to use a custom transfer adapter:

```mermaid
flowchart TD
    Start["Start Transfer"] --> Config{"Check Configuration"}
    Config -->|"Has standalonetransferagent"| DirectUse["Use Custom Adapter\nDirect Mode"]
    Config -->|"No standalonetransferagent"| APIRequest["LFS API Request\nw/ Supported Transfer Types"]
    APIRequest --> ServerResponse["Server Response\nw/ Selected Transfer Type"]
    ServerResponse --> TypeCheck{"Is Custom Type?"}
    TypeCheck -->|"Yes"| UseCustom["Use Custom Adapter\nw/ Server Actions"]
    TypeCheck -->|"No"| UseStandard["Use Standard Adapter"]
```

**Diagram: Transfer Type Selection Process**

Sources: [docs/custom-transfers.md:17-40]()

There are two ways custom transfer adapters can be selected:

1. **API-based selection**: The Git LFS client advertises supported transfer types (including custom types) to the LFS server. The server then selects one and provides appropriate action URLs and headers.

2. **Standalone mode**: Using the `lfs.standalonetransferagent` or `lfs.<url>.standalonetransferagent` configuration, Git LFS can be instructed to use a custom adapter directly without contacting the API server.

Sources: [docs/custom-transfers.md:24-40]()

## Configuring Custom Transfer Adapters

To define a custom transfer adapter, you need to configure it in Git's configuration system under a settings group named `lfs.customtransfer.<name>`:

| Configuration | Description |
|---------------|-------------|
| `lfs.customtransfer.<name>.path` | Path to the executable that implements the custom transfer protocol |
| `lfs.customtransfer.<name>.args` | Optional arguments to pass to the executable |
| `lfs.customtransfer.<name>.concurrent` | Whether to invoke multiple instances of the process in parallel (default: true) |
| `lfs.customtransfer.<name>.direction` | Specifies transfer direction support: `download`, `upload`, or `both` (default) |

Example configuration:

```
[lfs "customtransfer.myAdapter"]
    path = /path/to/custom/adapter
    args = --option value
    concurrent = true
    direction = both
```

Sources: [docs/custom-transfers.md:42-76]()

### Transfer Type Naming

Each custom transfer adapter must have a unique name that identifies the transfer approach. This name is used:

1. By the client to advertise support for the transfer method to the server
2. By the server to select the transfer method and provide appropriate transfer URLs
3. In the Git configuration to define the custom transfer settings

The name should reflect the underlying transfer mechanism (e.g., "nfs", "s3", "azure") rather than a specific configuration or instance.

Sources: [docs/custom-transfers.md:77-92]()

## Custom Transfer Protocol

The Git LFS client communicates with custom transfer processes using a line-delimited JSON protocol over stdin/stdout. This protocol handles transfer requests, progress reporting, and completion status, but does not transmit the actual file content over these streams.

```mermaid
sequenceDiagram
    participant GitLFS as "Git LFS"
    participant Adapter as "Custom Transfer Process"
    
    Note over GitLFS,Adapter: Stage 1: Initiation
    GitLFS->>Adapter: Init Message (JSON)
    Adapter->>GitLFS: Acknowledge (JSON)
    
    Note over GitLFS,Adapter: Stage 2: Transfers (0..N)
    loop For each object
        alt Upload Operation
            GitLFS->>Adapter: Upload Request (JSON)
            opt Progress Reporting
                Adapter->>GitLFS: Progress Update (JSON)
                Adapter->>GitLFS: Progress Update (JSON)
            end
            Adapter->>GitLFS: Completion (JSON)
        else Download Operation
            GitLFS->>Adapter: Download Request (JSON)
            opt Progress Reporting
                Adapter->>GitLFS: Progress Update (JSON)
                Adapter->>GitLFS: Progress Update (JSON)
            end
            Adapter->>GitLFS: Completion with Path (JSON)
        end
    end
    
    Note over GitLFS,Adapter: Stage 3: Termination
    GitLFS->>Adapter: Terminate Message (JSON)
```

**Diagram: Custom Transfer Protocol Flow**

Sources: [docs/custom-transfers.md:93-285]()

### Protocol Stages

The custom transfer protocol consists of three stages:

#### 1. Initiation Stage

At the start of a transfer session, Git LFS sends an initialization message to the custom transfer process:

```json
{
  "event": "init",
  "operation": "download",
  "remote": "origin",
  "concurrent": true,
  "concurrenttransfers": 3
}
```

The process should respond with an empty JSON object `{}` on success, or an error object if initialization fails.

Sources: [docs/custom-transfers.md:118-153]()

#### 2. Transfer Operations Stage

After initialization, Git LFS sends a series of transfer requests, each requiring completion before the next is sent.

For **uploads**, the request includes:
- The object ID (`oid`)
- File size
- Path to the source file
- Action details from the LFS API (or null for standalone adapters)

For **downloads**, the request includes:
- The object ID (`oid`)
- File size
- Action details from the LFS API (or null for standalone adapters)

The transfer process should handle the transfer and respond with completion status, including any error details if the transfer failed.

During transfers, the process can report progress by sending progress messages with byte counts.

Sources: [docs/custom-transfers.md:154-274]()

#### 3. Termination Stage

When all transfers are complete, Git LFS sends a terminate message:

```json
{ "event": "terminate" }
```

The process should clean up and exit with a zero status code.

Sources: [docs/custom-transfers.md:276-285]()

## Implementing a Custom Transfer Adapter

To implement a custom transfer adapter, you need to create an executable that:

1. Follows the line-delimited JSON protocol
2. Responds appropriately to each message type
3. Handles the actual file transfers to/from the external storage system
4. Reports progress and completion status correctly

### Key Implementation Considerations

1. **Error Handling**: Specific transfer errors should be reported in the completion message for that transfer, not by terminating the process. Fatal errors unrelated to specific transfers should cause the process to exit with a non-zero status code.

2. **File Management**: For downloads, the adapter must create a temporary file and provide its path in the completion message. Git LFS will then move this file into its object store.

3. **Verification**: Custom adapters don't need to verify content SHA; Git LFS handles verification before storing downloaded content.

4. **Progress Reporting**: While optional, progress reporting allows Git LFS to show transfer progress to users.

Sources: [docs/custom-transfers.md:286-302]()

## Relationship to the Verify Action

Custom transfer adapters only handle upload and download operations. The "verify" action that may be returned by the LFS API is still processed through the standard API client in Git LFS, not through the custom transfer adapter.

This separation ensures that verification (which often notifies systems other than the content store) is handled consistently regardless of the transfer method used.

Sources: [docs/custom-transfers.md:293-302]()

## Example Use Cases

Custom transfer adapters are particularly useful for:

1. **Enterprise Storage Integration**: Connecting to specialized storage systems like enterprise storage arrays, object stores, or content delivery networks
2. **Alternative Protocols**: Using protocols other than HTTP, such as NFS, SMB, or proprietary protocols
3. **Enhanced Performance**: Implementing optimized transfer methods with features like multi-part uploads, chunking, or parallel transfers
4. **Security Requirements**: Meeting specific security or compliance requirements that need custom authentication or encryption methods

The flexibility of the custom transfer system allows Git LFS to be extended to work with virtually any storage backend, making it adaptable to a wide range of enterprise and specialized environments.

---

# Page: Git Integration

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

# Page: Git Filters

# Git Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/command_clean.go](commands/command_clean.go)
- [commands/command_filter_process.go](commands/command_filter_process.go)
- [commands/command_logs.go](commands/command_logs.go)
- [commands/command_smudge.go](commands/command_smudge.go)
- [lfs/pointer.go](lfs/pointer.go)
- [lfs/pointer_test.go](lfs/pointer_test.go)

</details>



This document explains Git filters in Git LFS, which form the core mechanism that enables large file management. Git filters intercept files as they move between the working directory and Git repository, replacing large files with lightweight pointers.

For information about how Git LFS scans repositories to find LFS objects, see [Git Scanner](#4.2).

## Overview of Git Filters

Git LFS leverages Git's filter system to handle large files efficiently. When a file is tracked by Git LFS, three filter mechanisms can be invoked:

1. **Clean Filter**: Converts large files to pointers during staging (triggered by `git add`)
2. **Smudge Filter**: Converts pointers back to files during checkout (triggered by `git checkout`) 
3. **Filter Process**: A single persistent process that handles both operations efficiently (Git 2.11+)

These filters allow Git to store lightweight pointers in the repository while the actual file content is stored in the LFS object storage.

### Git Filter Architecture

```mermaid
flowchart TB
    Git["Git"] --> |"file content"| GitFilter["Git Filter System"]
    
    subgraph "Git LFS Filters"
        GitFilter --> |"clean"| CleanFilter["Clean Filter\n(command_clean.go)"]
        GitFilter --> |"smudge"| SmudgeFilter["Smudge Filter\n(command_smudge.go)"]
        GitFilter --> |"filter-process"| FilterProcess["Filter Process\n(command_filter_process.go)"]
        
        CleanFilter --> GitFilter["GitFilter\n(lfs/gitfilter.go)"]
        SmudgeFilter --> GitFilter
        FilterProcess --> GitFilter
    end
    
    GitFilter --> Pointer["Pointer System\n(lfs/pointer.go)"]
    GitFilter --> TQ["Transfer Queue"]
    
    TQ --> RemoteStorage["Remote LFS Storage"]
    GitFilter --> LocalCache["Local LFS Cache"]
```

Sources: 
- [commands/command_clean.go]()
- [commands/command_smudge.go]()
- [commands/command_filter_process.go]()
- [lfs/pointer.go]()

## Clean Filter

The clean filter converts large files in the working directory to LFS pointers before they're committed to the repository.

### Clean Filter Process

```mermaid
sequenceDiagram
    participant Git
    participant CleanCmd as "clean command\n(command_clean.go)"
    participant GitFilter as "GitFilter\n(Clean method)"
    participant PointerSys as "Pointer System"
    participant LocalCache as "LFS Local Cache"
    
    Git->>CleanCmd: File content via stdin
    CleanCmd->>GitFilter: Call Clean()
    GitFilter->>GitFilter: Hash file content
    GitFilter->>PointerSys: Create pointer
    GitFilter->>LocalCache: Store original file
    GitFilter->>CleanCmd: Return pointer
    CleanCmd->>Git: Pointer to stdin
```

When the clean filter runs:

1. Git invokes `git-lfs clean` with file content on stdin
2. The clean command (`commands/command_clean.go`) processes the content
3. The content is hashed to generate an Object ID (OID)
4. The original file is stored in the local LFS cache directory 
5. A pointer is created with the OID and file size
6. The pointer is returned to Git for storage in the repository

Sources:
- [commands/command_clean.go:27-91]()
- [commands/command_clean.go:93-112]()

### Implementation Details

The clean filter is implemented in the `clean` function:

```
clean(gf *lfs.GitFilter, to io.Writer, from io.Reader, fileName string, fileSize int64) (*lfs.Pointer, error)
```

If the content is already a pointer (detected during the clean operation), it's passed through unchanged instead of being processed again.

Sources:
- [commands/command_clean.go:27-91]()

## Smudge Filter

The smudge filter converts LFS pointers back to their original file content during checkout operations.

### Smudge Filter Process

```mermaid
sequenceDiagram
    participant Git
    participant SmudgeCmd as "smudge command\n(command_smudge.go)"
    participant GitFilter as "GitFilter\n(Smudge method)"
    participant PointerSys as "Pointer System"
    participant LocalCache as "LFS Local Cache"
    participant TQ as "Transfer Queue"
    participant Remote as "Remote LFS Server"
    
    Git->>SmudgeCmd: Pointer content via stdin
    SmudgeCmd->>PointerSys: Decode pointer
    
    alt Object in local cache
        PointerSys->>LocalCache: Check for object
        LocalCache->>SmudgeCmd: Return file content
    else Object not in cache
        PointerSys->>LocalCache: Check for object
        LocalCache->>TQ: Download object
        TQ->>Remote: Request object
        Remote->>TQ: Return object content
        TQ->>LocalCache: Store object
        LocalCache->>SmudgeCmd: Return file content
    end
    
    SmudgeCmd->>Git: File content to stdout
```

When the smudge filter runs:

1. Git invokes `git-lfs smudge` with pointer content on stdin
2. The pointer is parsed to extract the OID and size
3. Git LFS checks if the file is already in the local cache
4. If found, the file content is returned from the cache
5. If not found, the file is downloaded from the LFS server
6. The content is returned to Git for placement in the working directory

Sources:
- [commands/command_smudge.go:100-147]()
- [commands/command_smudge.go:149-169]()

### Implementation Details

The smudge filter is implemented in the `smudge` function:

```
smudge(gf *lfs.GitFilter, to io.Writer, from io.Reader, filename string, skip bool, filter *filepathfilter.Filter) (int64, error)
```

The filter supports a "skip" mode that passes pointers through unchanged, which is useful for operations that don't need the actual file content.

Sources:
- [commands/command_smudge.go:100-147]() 
- [commands/command_smudge.go:19-22]()

## Filter Process

The filter process is an optimization introduced in Git 2.11 that handles both clean and smudge operations through a single long-running process.

### Filter Process Architecture

```mermaid
flowchart TD
    Git["Git"] -->|"Start once"| FP["filter-process\n(command_filter_process.go)"]
    
    FP --> Scanner["FilterProcessScanner"]
    Scanner -->|"Parse commands"| Handler["Command Handler"]
    
    Handler --> CleanOp["Clean Operation"]
    Handler --> SmudgeOp["Smudge Operation"]
    Handler --> ListOp["list_available_blobs"]
    
    CleanOp --> |"Same as Clean Filter"| CP["Process as Clean"]
    SmudgeOp --> SD{"can-delay=1?"}
    
    SD -->|"Yes"| Delayed["Delayed Smudge"]
    SD -->|"No"| Direct["Direct Smudge"]
    
    Delayed --> Queue["Add to TransferQueue"]
    Direct --> |"Same as Smudge Filter"| SP["Process as Smudge"]
    
    ListOp --> Available["Return Available Files"]
    
    Queue --> Available
```

The filter process works as follows:

1. Git starts the process with `git-lfs filter-process`
2. Git communicates with the process using a packet-based protocol
3. For each file, Git sends a command (`clean`, `smudge`, or `list_available_blobs`)
4. Git LFS processes the file and sends back the result
5. The process remains running for the entire Git operation
6. This eliminates the overhead of starting a new process for each file

Sources:
- [commands/command_filter_process.go:39-247]()

### Delayed Smudge

A key feature of the filter process is "delayed smudge", which defers downloading large files until they're needed:

1. When a pointer file is encountered, Git LFS adds it to a transfer queue but returns the pointer
2. Git reports which files are actually needed using the `list_available_blobs` command
3. Git LFS then downloads only the needed files
4. This significantly improves checkout performance in large repositories

Sources:
- [commands/command_filter_process.go:117-136]()
- [commands/command_filter_process.go:32-97]()

## Pointer Format

Git LFS pointers are text files with a specific format that are stored in the Git repository instead of the large file content.

### Pointer Structure

The `Pointer` struct defined in `lfs/pointer.go` represents an LFS pointer:

```mermaid
classDiagram
    class Pointer {
        Version: string
        Oid: string
        Size: int64
        OidType: string
        Extensions: []*PointerExtension
        Canonical: bool
    }
    
    class PointerExtension {
        Name: string
        Priority: int
        Oid: string
        OidType: string
    }
    
    Pointer "1" --> "0..*" PointerExtension : contains
```

A standard pointer looks like:

```
version https://git-lfs.github.com/spec/v1
oid sha256:4d7a214614ab2935c943f9e0ff69d22eadbb8f32b1258daaa5e2ca24d17e2393
size 12345
```

Sources:
- [lfs/pointer.go:34-41]()
- [lfs/pointer.go:44-49]()

### Pointer Operations

Git LFS provides functions for working with pointers:

| Function | Purpose |
|----------|---------|
| `EncodePointer()` | Converts a Pointer struct to text format |
| `DecodePointer()` | Parses text format into a Pointer struct |
| `DecodeFrom()` | Decodes a pointer and returns original content if not a pointer |
| `NewPointer()` | Creates a new Pointer struct |

Sources:
- [lfs/pointer.go:88-90]()
- [lfs/pointer.go:116-119]()
- [lfs/pointer.go:121-150]()
- [lfs/pointer.go:57-59]()

## Git Configuration Integration

Git LFS integrates with Git's filter system through configuration settings.

### Git Configuration Settings

Git LFS registers the following filter configurations in Git:

```
git config --global filter.lfs.clean "git-lfs clean -- %f"
git config --global filter.lfs.smudge "git-lfs smudge -- %f"
git config --global filter.lfs.process "git-lfs filter-process"
git config --global filter.lfs.required true
```

### File Tracking with .gitattributes

Files are tracked by Git LFS by adding patterns to the `.gitattributes` file:

```
*.png filter=lfs diff=lfs merge=lfs -text
*.jpg filter=lfs diff=lfs merge=lfs -text
```

This configuration tells Git to apply the `lfs` filter (which invokes Git LFS) to matching files.

## Error Handling

Git filters handle various error conditions:

1. **Not a pointer**: When a file doesn't contain a valid pointer format
2. **Missing objects**: When the referenced LFS object isn't available locally
3. **Download errors**: When an object can't be downloaded from the remote server

For download errors, Git LFS can be configured to either fail or continue with the pointer in place, using the `GIT_LFS_SKIP_SMUDGE` environment variable or `--skip` flag.

Sources:
- [commands/command_filter_process.go:187-192]()
- [commands/command_smudge.go:133-146]()

## Performance Considerations

The Git filter system is performance-critical since it processes every tracked file. Several optimizations are implemented:

1. **Filter Process**: Eliminates process creation overhead
2. **Delayed Smudge**: Defers downloads until needed
3. **Local Caching**: Avoids redundant downloads
4. **Batch API**: Groups multiple object requests together

These optimizations significantly improve performance, especially for large repositories with many LFS objects.

Sources:
- [commands/command_filter_process.go:39-247]()
- [commands/command_filter_process.go:107-113]()

## Integration with Other Systems

Git filters integrate with other components of Git LFS:

```mermaid
flowchart TD
    GitFilters["Git Filters"] --> TransferQueue["Transfer Queue\n(tq package)"]
    GitFilters --> PointerSystem["Pointer System\n(lfs/pointer.go)"]
    GitFilters --> GitScanner["Git Scanner\n(4.2)"]
    GitFilters --> Configuration["Configuration System\n(5)"]
    
    TransferQueue --> TransferAdapter["Transfer Adapters\n(3.2)"]
    TransferAdapter --> RemoteStorage["Remote LFS Storage"]
    
    PointerSystem --> LocalCache["Local LFS Cache"]
```

The Git filter system serves as the entry point for Git LFS operations, connecting the Git repository with both local cache and remote storage.

Sources:
- [commands/command_filter_process.go:106-114]()
- [commands/command_filter_process.go:63-64]()

## Conclusion

Git filters are the foundation of Git LFS, enabling it to handle large files efficiently by intercepting file content as it moves between Git and the working directory. Understanding these filters is essential for both using Git LFS effectively and extending its functionality.

---

# Page: Git Scanner

# Git Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/command_dedup.go](commands/command_dedup.go)
- [git/git.go](git/git.go)
- [git/git_test.go](git/git_test.go)
- [lfs/diff_index_scanner.go](lfs/diff_index_scanner.go)
- [lfs/gitscanner.go](lfs/gitscanner.go)
- [lfs/gitscanner_catfilebatch.go](lfs/gitscanner_catfilebatch.go)
- [lfs/gitscanner_catfilebatchcheck.go](lfs/gitscanner_catfilebatchcheck.go)
- [lfs/gitscanner_catfilebatchcheckscanner_test.go](lfs/gitscanner_catfilebatchcheckscanner_test.go)
- [lfs/gitscanner_index.go](lfs/gitscanner_index.go)
- [lfs/gitscanner_log.go](lfs/gitscanner_log.go)
- [lfs/gitscanner_refs.go](lfs/gitscanner_refs.go)
- [lfs/gitscanner_tree.go](lfs/gitscanner_tree.go)
- [lfs/lfs_test.go](lfs/lfs_test.go)
- [lfs/scanner.go](lfs/scanner.go)
- [lfs/scanner_git_test.go](lfs/scanner_git_test.go)
- [lfs/scanner_test.go](lfs/scanner_test.go)
- [t/cmd/util/testutils.go](t/cmd/util/testutils.go)
- [t/t-fetch-recent.sh](t/t-fetch-recent.sh)
- [t/t-prune-worktree.sh](t/t-prune-worktree.sh)
- [t/t-prune.sh](t/t-prune.sh)

</details>



The Git Scanner is a core component of Git LFS responsible for finding LFS pointers within a Git repository. It provides a flexible architecture for scanning different parts of a repository such as branches, commits, trees, and the working copy. This page documents the Git Scanner architecture, its various scanning methods, and how they work together to locate and process LFS pointers.

For information about how Git LFS integrates with Git filters, see [Git Filters](#4.1).

## Architecture Overview

The Git Scanner provides a unified interface for discovering LFS pointers throughout a Git repository. It encapsulates multiple scanning strategies and allows the caller to filter results by path patterns.

```mermaid
classDiagram
    class GitScanner {
        Filter *filepathfilter.Filter
        cfg *config.Configuration
        mode ScanningMode
        skipDeletedBlobs bool
        commitsOnly bool
        foundPointer GitScannerFoundPointer
        remote string
        skippedRefs []string
        foundLockable GitScannerFoundLockable
        potentialLockables GitScannerSet
        
        ScanRefs()
        ScanRefRange()
        ScanRefWithDeleted()
        ScanRef()
        ScanAll()
        ScanTree()
        ScanIndex()
        ScanUnpushed()
        ScanStashed()
        ScanPreviousVersions()
        ScanLFSFiles()
    }

    class WrappedPointer {
        Sha1 string
        Name string
        SrcName string
        Status string
        *Pointer
    }

    class StringChannelWrapper {
        Results chan string
        Wait() error
    }

    class PointerChannelWrapper {
        Results chan *WrappedPointer
        Wait() error
    }

    class TreeBlobChannelWrapper {
        Results chan git.TreeBlob
        Wait() error
    }

    GitScanner --> WrappedPointer : produces
    GitScanner --> StringChannelWrapper : uses
    GitScanner --> PointerChannelWrapper : uses
    GitScanner --> TreeBlobChannelWrapper : uses
```

Sources: [lfs/gitscanner.go:22-36](), [lfs/scanner.go:22-31](), [lfs/scanner.go:67-76](), [lfs/scanner.go:82-91](), [lfs/scanner.go:95-104]()

## Scanning Modes

Git Scanner supports different scanning modes to control what parts of a repository are examined. Each mode serves specific use cases such as push, fetch, or status reporting.

```mermaid
graph TD
    GitScanner[GitScanner]
    ScanRefsMode["ScanRefsMode
    (Default Mode)"]
    ScanAllMode["ScanAllMode
    (Scan entire repository)"]
    ScanRangeToRemoteMode["ScanRangeToRemoteMode
    (For push operations)"]
    
    GitScanner --- ScanRefsMode
    GitScanner --- ScanAllMode
    GitScanner --- ScanRangeToRemoteMode
    
    subgraph "Main Scanning Methods"
        ScanRefs["ScanRefs()
        Multiple include/exclude refs"]
        ScanRefRange["ScanRefRange()
        Single include/exclude ref"]
        ScanRefWithDeleted["ScanRefWithDeleted()
        Include deleted objects"]
        ScanRef["ScanRef()
        Current ref only"]
        ScanAll["ScanAll()
        Entire repository"]
        ScanTree["ScanTree()
        Single tree at ref"]
        ScanLFSFiles["ScanLFSFiles()
        LFS files in index/HEAD"]
        ScanIndex["ScanIndex()
        Git index"]
        ScanUnpushed["ScanUnpushed()
        Unpushed objects"]
        ScanStashed["ScanStashed()
        Stashed objects"]
        ScanPreviousVersions["ScanPreviousVersions()
        Historical objects"]
    end
    
    GitScanner --> ScanRefs
    GitScanner --> ScanRefRange
    GitScanner --> ScanRefWithDeleted
    GitScanner --> ScanRef
    GitScanner --> ScanAll
    GitScanner --> ScanTree
    GitScanner --> ScanLFSFiles
    GitScanner --> ScanIndex
    GitScanner --> ScanUnpushed
    GitScanner --> ScanStashed
    GitScanner --> ScanPreviousVersions
```

Sources: [lfs/gitscanner.go:45-51](), [lfs/gitscanner.go:74-94](), [lfs/gitscanner.go:99-110](), [lfs/gitscanner.go:116-126](), [lfs/gitscanner.go:149-151](), [lfs/gitscanner.go:154-168](), [lfs/gitscanner.go:189-204](), [lfs/gitscanner.go:209-219](), [lfs/gitscanner.go:224-236](), [lfs/gitscanner.go:240-251](), [lfs/gitscanner.go:254-265](), [lfs/gitscanner.go:271-282](), [lfs/gitscanner.go:285-296]()

## Scanning Process Flow

When a GitScanner method is called, it follows a consistent pattern to discover and process LFS pointers:

```mermaid
sequenceDiagram
    participant Caller
    participant GitScanner
    participant Scanner as Low-level Scanner
    participant Git as Git Command
    participant Callback
    
    Caller->>GitScanner: Create with callback
    Caller->>GitScanner: Call scanning method (e.g., ScanRefs)
    GitScanner->>Scanner: Initialize appropriate scanner
    Scanner->>Git: Execute Git command (e.g., rev-list)
    Git-->>Scanner: Return SHA list
    
    loop For each SHA
        Scanner->>Git: git cat-file (check object type/size)
        Git-->>Scanner: Object info
        
        alt Object is small blob
            Scanner->>Git: Get object content
            Git-->>Scanner: Object content
            Scanner->>Scanner: Check for LFS pointer
            
            alt Is LFS pointer
                Scanner->>Callback: Call with pointer
            end
        end
    end
    
    GitScanner-->>Caller: Return
```

Sources: [lfs/gitscanner.go:74-94](), [lfs/gitscanner_refs.go:68-116](), [lfs/scanner.go:38-63]()

## Key Components

### GitScanner

The main entry point that provides a high-level scanning API. It accepts a callback function that will be invoked for each LFS pointer found.

### Scanning Backends

Different specialized scanners are used depending on what needs to be examined:

```mermaid
graph TD
    subgraph "Scanner Components"
        RefScanner["Reference Scanner
        (scan branches, tags)"]
        TreeScanner["Tree Scanner
        (scan directory trees)"]
        LogScanner["Log Scanner
        (scan commit history)"]
        IndexScanner["Index Scanner
        (scan staging area)"]
        DiffIndexScanner["Diff Index Scanner
        (scan working copy changes)"]
        CatFileBatch["Cat File Batch
        (read Git objects)"]
    end
    
    GitScanner --> RefScanner
    GitScanner --> TreeScanner
    GitScanner --> LogScanner
    GitScanner --> IndexScanner
    GitScanner --> DiffIndexScanner
    
    RefScanner --> CatFileBatch
    TreeScanner --> CatFileBatch
    LogScanner --> CatFileBatch
    IndexScanner --> CatFileBatch
    
    CatFileBatch --> LFSPointers[("LFS Pointers")]
```

Sources: [lfs/gitscanner_refs.go:68-75](), [lfs/gitscanner_tree.go:17-40](), [lfs/gitscanner_log.go:137-172](), [lfs/gitscanner_index.go:12-107](), [lfs/diff_index_scanner.go:104-144]()

### Channel Wrappers

The scanning process uses channels to handle asynchronous processing of Git objects:

1. `StringChannelWrapper`: Passes SHA strings between components
2. `PointerChannelWrapper`: Passes LFS pointers once discovered
3. `TreeBlobChannelWrapper`: Passes tree blob information

### Git Integration

The scanner relies heavily on Git commands executed via the `git` package. Key commands include:

- `git rev-list`: Lists commit SHAs based on various criteria
- `git cat-file`: Retrieves object content and metadata
- `git ls-tree`: Lists tree contents
- `git diff-index`: Shows changes between index and tree

## Pointer Discovery Process

The process of finding LFS pointers involves:

1. **Identify candidate blobs**: Use Git commands to find blob objects of a reasonable size
2. **Filter by size cutoff**: Skip large blobs (typically > 1024 bytes) as they're unlikely to be LFS pointers
3. **Check content**: Read the blob content and check for the LFS pointer format
4. **Process pointers**: For valid pointers, call the callback function with pointer information

```mermaid
flowchart TD
    Start([Start]) --> GitCommand["Run appropriate Git command
    (rev-list, ls-tree, etc.)"]
    GitCommand --> BlobList["Get list of blob SHAs"]
    
    BlobList --> FilterCheck{Size < cutoff?}
    FilterCheck -->|Yes| ReadContent["Read blob content"]
    FilterCheck -->|No| Skip["Skip (unlikely to be pointer)"]
    
    ReadContent --> PointerCheck{Is LFS pointer?}
    PointerCheck -->|Yes| CreatePointer["Create WrappedPointer
    with metadata"]
    PointerCheck -->|No| Continue["Continue to next blob"]
    
    CreatePointer --> Callback["Call scanner callback
    with pointer"]
    
    Skip --> NextBlob["Next blob"]
    Continue --> NextBlob
    Callback --> NextBlob
    
    NextBlob --> Done{More blobs?}
    Done -->|Yes| FilterCheck
    Done -->|No| End([End])
```

Sources: [lfs/scanner.go:10-20](), [lfs/gitscanner_catfilebatch.go:25-67](), [lfs/gitscanner_catfilebatchcheck.go:14-119]()

## Scanner Initialization

GitScanner uses several initialization patterns:

1. `NewGitScanner`: Create a standard scanner for most operations
2. `NewGitScannerForPush`: Create a specialized scanner for push operations that also handles lockable files

```go
// Example: Creating and using a GitScanner
scanner := NewGitScanner(config, func(p *WrappedPointer, err error) {
    if err != nil {
        // Handle error
        return
    }
    // Process pointer
    processLFSPointer(p)
})

// Scan all LFS pointers in the HEAD reference
if err := scanner.ScanRef("HEAD", nil); err != nil {
    // Handle error
}
```

Sources: [lfs/gitscanner.go:53-57](), [lfs/gitscanner.go:64-72]()

## Filtering Results

The scanner uses a path filter to include or exclude paths:

```go
// Example: Creating a scanner with a path filter
filter := filepathfilter.New([]string{"*.png", "*.jpg"}, nil, filepathfilter.GitAttributes)
scanner := NewGitScanner(config, callback)
scanner.Filter = filter

// Now scanner will only find pointers in PNG and JPG files
scanner.ScanRef("HEAD", nil)
```

Sources: [lfs/gitscanner.go:23](), [lfs/gitscanner_refs.go:101-103]()

## Integration with the Rest of Git LFS

The GitScanner is a core component used by many Git LFS commands:

1. **Checkout**: Scans to find what needs to be pulled
2. **Fetch/Pull**: Scans to determine which objects to download
3. **Push**: Scans to determine which objects to upload
4. **Prune**: Scans to determine which objects are referenced and which can be deleted
5. **Status**: Scans to show LFS objects in the repository

Sources: [commands/command_dedup.go:68-91]()

## Best Practices

1. **Use appropriate scanning method**: Choose the most specific scanning method for your needs to minimize unnecessary work
2. **Handle errors properly**: Always check for errors in callbacks and after scanning operations
3. **Use filters wisely**: Narrow scans with path filters when only specific file types are of interest
4. **Avoid tight loops**: The scanning process is I/O bound; avoid putting it in tight loops

Sources: [lfs/gitscanner.go:74-94](), [lfs/gitscanner.go:99-110](), [lfs/gitscanner.go:116-126]()

## Conclusion

The Git Scanner system provides a robust mechanism for discovering LFS pointers throughout a Git repository. Its flexible architecture supports different scanning strategies optimized for various use cases while presenting a consistent interface to the rest of the Git LFS system. Understanding how the GitScanner works is essential for comprehending how Git LFS tracks and manages large files within a Git repository.

---

# Page: Prune System

# Prune System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [git/git.go](git/git.go)
- [git/git_test.go](git/git_test.go)
- [lfs/config.go](lfs/config.go)
- [lfs/config_test.go](lfs/config_test.go)
- [lfs/lfs_test.go](lfs/lfs_test.go)
- [lfs/scanner_git_test.go](lfs/scanner_git_test.go)
- [t/cmd/util/testutils.go](t/cmd/util/testutils.go)
- [t/t-fetch-recent.sh](t/t-fetch-recent.sh)
- [t/t-prune-worktree.sh](t/t-prune-worktree.sh)
- [t/t-prune.sh](t/t-prune.sh)

</details>



The Git LFS Prune System manages the lifecycle of LFS objects in your local repository. It identifies and removes (prunes) LFS objects that are no longer needed, helping to reduce disk space usage. This page explains how the pruning mechanism works, the criteria used to determine which objects should be retained or deleted, and how to configure pruning behavior.

For information about general Git LFS configuration, see [Configuration](#5).

## Overview

Git LFS stores large files outside of Git's normal storage mechanism. While Git automatically performs garbage collection to clean up unreferenced objects in its own storage, LFS objects must be managed separately. The Prune System fills this role by providing a way to clean up LFS objects that are no longer needed locally.

```mermaid
flowchart TD
    subgraph "Git LFS Prune System"
        Start["git lfs prune command"] --> CheckConfig["Load prune configuration"]
        CheckConfig --> ScanRefs["Scan Git references"]
        ScanRefs --> IdentifyRetainable["Identify objects to retain"]
        IdentifyRetainable --> VerifyRemote["Verify with remote (optional)"]
        VerifyRemote --> DeleteUnneeded["Delete unneeded objects"]
    end

    subgraph "Retention Criteria"
        RC1["Referenced by recent commits"]
        RC2["Referenced by recent refs"]
        RC3["Not yet pushed to remote"]
        RC4["Not excluded by filters"]
        RC5["Referenced in worktrees"]
    end

    IdentifyRetainable --- RC1
    IdentifyRetainable --- RC2
    IdentifyRetainable --- RC3
    IdentifyRetainable --- RC4
    IdentifyRetainable --- RC5
```

Sources: [lfs/config.go:6-50]()

## Prune Configuration

The `FetchPruneConfig` structure in the LFS codebase controls how pruning behaves. These settings determine which objects should be retained and which can be safely removed.

```mermaid
classDiagram
    class FetchPruneConfig {
        FetchRecentRefsDays int
        FetchRecentRefsIncludeRemotes bool
        FetchRecentCommitsDays int
        FetchRecentAlways bool
        PruneOffsetDays int
        PruneVerifyRemoteAlways bool
        PruneVerifyUnreachableAlways bool
        PruneRemoteName string
        PruneRecent bool
        PruneForce bool
    }
```

| Configuration | Default | Purpose |
|---------------|---------|---------|
| `lfs.fetchrecentrefsdays` | 7 | Number of days to look back for references |
| `lfs.fetchrecentremoterefs` | true | Whether to include remote references when fetching recent |
| `lfs.fetchrecentcommitsdays` | 0 | Number of days to look back for commits |
| `lfs.fetchrecentalways` | false | Whether to always fetch recent |
| `lfs.pruneoffsetdays` | 3 | Additional days to add to retention window |
| `lfs.pruneverifyremotealways` | false | Always verify with remote before pruning |
| `lfs.pruneverifyunreachablealways` | false | Verify all objects with remote |
| `lfs.pruneremotetocheck` | "origin" | Name of remote to check |

Sources: [lfs/config.go:6-50](), [lfs/config_test.go:10-45]()

## Pruning Decision Process

Git LFS uses a multi-step process to determine which objects should be retained and which should be pruned.

```mermaid
flowchart TD
    Start["Prune Process"] --> ScanObjects["Scan local LFS objects"]
    ScanObjects --> ScanRefs["Scan Git references"]
    ScanRefs --> Check1{"Referenced by HEAD?"}
    Check1 -->|Yes| Retain["Retain object"]
    Check1 -->|No| Check2{"Referenced by recent refs?"}
    Check2 -->|Yes| Retain
    Check2 -->|No| Check3{"Referenced by recent commits?"}
    Check3 -->|Yes| Retain
    Check3 -->|No| Check4{"Not yet pushed to remote?"}
    Check4 -->|Yes| Retain
    Check4 -->|No| Check5{"Excluded by fetch filter?"}
    Check5 -->|No| Retain
    Check5 -->|Yes| Check6{"Referenced elsewhere not excluded?"}
    Check6 -->|Yes| Retain
    Check6 -->|No| Check7{"Referenced by worktree?"}
    Check7 -->|Yes| Retain
    Check7 -->|No| Delete["Delete object"]
```

Sources: [t/t-prune.sh:5-97](), [t/t-prune.sh:187-513]()

## Time-Based Retention

Git LFS prune uses multiple time windows to determine which objects to retain or delete. The diagram below illustrates how these windows interact:

```mermaid
gantt
    title "Git LFS Prune Time Windows"
    dateFormat  YYYY-MM-DD
    
    section Time Windows
    Today                         :milestone, m1, 2023-01-01, 0d
    PruneOffsetDays (3 days)      :po, 2022-12-29, 3d
    FetchRecentRefsDays (7 days)  :fr, 2022-12-25, 7d
    FetchRecentCommitsDays (0-N days) :fc, after fr, 7d
```

1. **Recent References Window**: Objects referenced by any Git reference (branches, tags) within `FetchRecentRefsDays` (default 7) days are retained.

2. **Recent Commits Window**: Objects referenced in commits made within `FetchRecentCommitsDays` (default 0, meaning disabled) days are retained.

3. **Prune Offset**: `PruneOffsetDays` (default 3) adds additional time to the retention windows, ensuring objects aren't pruned immediately after falling outside the recent windows.

Sources: [lfs/config.go:6-50](), [t/t-prune.sh:354-513]()

## Retention Criteria in Detail

Git LFS uses the following criteria to determine whether to retain or prune an object:

1. **HEAD Reference**: Objects referenced by the current HEAD are always retained.

2. **Recent References**: Objects referenced by branches or tags that have been created or updated within `FetchRecentRefsDays` days are retained.

3. **Recent Commits**: Objects referenced in commits made within `FetchRecentCommitsDays` days are retained.

4. **Unpushed Objects**: Objects that have not yet been pushed to the remote repository are retained (unless forced with `--force`).

5. **Excluded Paths**: Objects in paths that match `lfs.fetchexclude` patterns may be pruned unless also referenced by paths that don't match the exclusion patterns.

6. **Worktrees**: Objects referenced in Git worktrees are retained.

Sources: [t/t-prune.sh:98-185](), [t/t-prune-worktree.sh:7-139]()

## Pruning with Worktrees

Git LFS prune is aware of worktrees and will retain objects that are referenced in any worktree. This includes:

1. Objects referenced by the HEAD of any worktree
2. Objects staged in the index of any worktree
3. Objects referenced by active branches in worktrees

When a worktree is removed using `git worktree remove` or `git worktree prune`, those objects become candidates for pruning in future prune operations.

```mermaid
flowchart TD
    MainRepo["Main Repository"] --- WorktreeA["Worktree A"]
    MainRepo --- WorktreeB["Worktree B"]
    
    subgraph "Prune System"
        PS["git lfs prune"] --> ScanMain["Scan main repo HEAD/index"]
        PS --> ScanWT["Scan worktree HEADs/indexes"]
        ScanMain --> Retain["Determine objects to retain"]
        ScanWT --> Retain
        Retain --> Prune["Prune unreferenced objects"]
    end
```

Sources: [t/t-prune-worktree.sh:7-139](), [git/git.go:905-1012]()

## Remote Verification

Git LFS can verify with the remote repository before pruning to ensure that all pruned objects exist on the remote. This can be enabled with either:

- `--verify-remote` flag when running `git lfs prune`
- Setting `lfs.pruneverifyremotealways` to true

This verification provides an extra safety check to prevent accidental data loss in cases where objects might not have been properly pushed.

Sources: [t/t-prune.sh:515-580]()

## Common Usage

### Basic Pruning

```
git lfs prune
```

This command will prune objects according to the default configuration, removing any objects that are:
- Not referenced by the current HEAD
- Not referenced by recent branches or tags
- Not referenced by recent commits
- Already pushed to the remote repository
- Not excluded by path filters

### Dry Run

```
git lfs prune --dry-run
```

Shows what would be pruned without actually deleting any files.

### Force Pruning

```
git lfs prune --force
```

Forces pruning of all objects, including those that haven't been pushed to the remote.

### Verbose Output

```
git lfs prune --verbose
```

Shows detailed information about what's being pruned and retained.

Sources: [t/t-prune.sh:5-97](), [t/t-prune.sh:354-513]()

## Implementation Details

The prune system interacts with several Git LFS subsystems:

1. **Git Scanner**: Used to scan Git references and commits to identify LFS objects that should be retained.

2. **LFS Filesystem**: Manages the actual storage and deletion of LFS objects.

3. **Git API**: Interfaces with Git to get information about references, commits, and worktrees.

4. **Configuration System**: Reads prune-related settings from Git config.

```mermaid
flowchart TD
    PruneCmd["git lfs prune command"] --> GitScanner["Git Scanner"]
    PruneCmd --> Config["Configuration System"]
    PruneCmd --> LFSStorage["LFS Storage System"]
    
    GitScanner --> GitAPI["Git API"]
    GitAPI --> GitRefs["Git References"]
    GitAPI --> GitCommits["Git Commit History"]
    GitAPI --> GitWorktrees["Git Worktrees"]
    
    Config --> PruneSettings["Prune Settings"]
    
    PruneCmd --> RetentionLogic["Object Retention Logic"]
    RetentionLogic --> DeleteObj["Delete Unneeded Objects"]
    DeleteObj --> LFSStorage
```

Sources: [git/git.go:1-1282](), [t/cmd/util/testutils.go:1-540]()

## Best Practices

1. **Regular Pruning**: Run `git lfs prune` periodically to keep your repository size manageable.

2. **Dry Run First**: Use `--dry-run` to preview what would be pruned before actually deleting objects.

3. **Verify with Remote**: For important repositories, use `--verify-remote` to ensure objects exist on the remote before pruning.

4. **Configure Retention Windows**: Adjust retention settings based on your workflow:
   - For fast-moving projects, you might want shorter retention windows
   - For projects with long release cycles, consider longer retention windows

5. **Be Careful with Force**: The `--force` option can delete objects that haven't been pushed to the remote, so use it with caution.

Sources: [t/t-prune.sh:5-97](), [t/t-prune.sh:98-185](), [t/t-prune.sh:187-352]()

---

# Page: Configuration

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

# Page: Configuration Sources

# Configuration Sources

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

</details>



This page explains the sources of configuration data used by Git LFS, how they are organized, prioritized, and accessed throughout the system. It describes the configuration hierarchy, precedence rules, and the underlying implementation that powers Git LFS's configuration system.

For information about specific configuration options and their meanings, see [Configuration](#5).

## Overview

Git LFS uses configuration from multiple sources to control its behavior. The configuration system is designed to be flexible, allowing settings to be specified at different levels (system, global, local, environment) with a clear precedence order. This enables both system-wide defaults and repository-specific customizations.

```mermaid
graph TD
    User[("User")] -->|"modifies"| GitConfig["Git Config Files"]
    User -->|"sets"| EnvVars["Environment Variables"]
    
    subgraph "Configuration Sources"
        GitConfig -->|"highest priority"| LocalGit[".git/config"]
        GitConfig -->|"repository override"| LFSConfig[".lfsconfig"]
        GitConfig -->|"worktree specific"| WorktreeConfig["worktree config"]
        GitConfig -->|"user specific"| GlobalGit["~/.gitconfig"]
        GitConfig -->|"lowest git priority"| SystemGit["/etc/gitconfig"]
        EnvVars -->|"can override git config"| OSEnv["OS Environment"]
    end
    
    subgraph "Configuration Consumers"
        Config["Configuration Object"] -->|"uses"| GitEnv["Git Environment"]
        Config -->|"uses"| OsEnv["OS Environment"]
        
        GitEnv -.->|"reads from"| GitConfig
        OsEnv -.->|"reads from"| EnvVars
        
        Commands["Git LFS Commands"] -->|"access"| Config
    end
```

Sources: [config/config.go:30-60](config/config.go:30-60), [config/config.go:62-89](config/config.go:62-89)

## Configuration Sources

Git LFS obtains its configuration from two primary sources:

1. **Git Configuration**: Settings stored in various Git configuration files
2. **OS Environment Variables**: Settings provided via environment variables

### Git Configuration Files

Git LFS reads configuration from the standard Git configuration files in the following order (increasing precedence):

1. **System-wide** (`/etc/gitconfig`)
2. **Global/User** (`~/.gitconfig` or `~/.config/git/config`)
3. **Local Repository** (`.git/config`)
4. **Worktree** (when using Git worktrees)
5. **LFS-specific** (`.lfsconfig` file in repository root)

```mermaid
flowchart TD
    subgraph "Git Configuration Precedence"
        direction LR
        System["/etc/gitconfig"] -->|"overridden by"| Global["~/.gitconfig"]
        Global -->|"overridden by"| Local[".git/config"]
        Local -->|"overridden by"| Worktree["worktree config"]
        Local -->|"can be overridden by"| LFSConfig[".lfsconfig"]
    end
    
    subgraph "Configuration Loading"
        GitConfigSources["Git Config Sources"] -->|"loaded by"| GitConfig["git.Configuration"]
        GitConfig -->|"read by"| ReadGitConfig["readGitConfig()"]
        ReadGitConfig -->|"creates"| GitFetcher["GitFetcher"]
        GitFetcher -->|"wrapped by"| GitEnvironment["Git Environment"]
    end
    
    GitEnvironment -->|"accessed via"| Config["Configuration.Git"]
```

Sources: [config/config.go:75-87](config/config.go:75-87), [config/git_fetcher.go:19-114](config/git_fetcher.go:19-114)

### Environment Variables

Git LFS can be configured through environment variables, which generally take precedence over Git configuration. There are two types:

1. **LFS-specific variables**: Usually prefixed with `GIT_LFS_`
2. **Git variables**: Such as `GIT_AUTHOR_NAME` or `GIT_COMMITTER_EMAIL`

Example environment variables:
- `GIT_LFS_SKIP_DOWNLOAD_ERRORS`: Skip errors during downloads
- `GIT_LFS_FORCE_PROGRESS`: Always show progress output
- `GIT_LFS_SET_LOCKABLE_READONLY`: Set lockable files as read-only
- `GIT_COMMITTER_DATE`: Override the date used for commits

Sources: [config/config.go:334-340](config/config.go:334-340), [config/config.go:572-637](config/config.go:572-637), [config/os_fetcher.go:20-55](config/os_fetcher.go:20-55)

## Configuration Architecture

The configuration system in Git LFS is built around several key abstractions that work together:

```mermaid
classDiagram
    class Fetcher {
        <<interface>>
        +Get(key: string) (string, bool)
        +GetAll(key: string) []string
        +All() map[string][]string
    }
    
    class Environment {
        <<interface>>
        +Get(key: string) (string, bool)
        +GetAll(key: string) []string
        +Bool(key: string, def: bool) bool
        +Int(key: string, def: int) int
        +All() map[string][]string
    }
    
    class Configuration {
        +Os: Environment
        +Git: Environment
        +gitConfig: *git.Configuration
        +Remote() string
        +PushRemote() string
        +BasicTransfersOnly() bool
        +Extensions() map[string]Extension
    }
    
    class GitFetcher {
        -vals: map[string][]string
        +Get(key: string) (string, bool)
        +GetAll(key: string) []string
        +All() map[string][]string
    }
    
    class OsFetcher {
        -vals: map[string]*string
        +Get(key: string) (string, bool)
        +GetAll(key: string) []string
        +All() map[string][]string
    }
    
    Configuration --> "1" Environment : Os
    Configuration --> "1" Environment : Git
    Environment --> "1" Fetcher : uses
    Fetcher <|.. GitFetcher : implements
    Fetcher <|.. OsFetcher : implements
```

Sources: [config/fetcher.go:3-22](config/fetcher.go:3-22), [config/environment.go:8-47](config/environment.go:8-47), [config/config.go:30-60](config/config.go:30-60)

### Key Components

1. **Fetcher Interface**: Defines a common way to retrieve raw configuration values:
   - `Get(key)`: Returns a single value for a key
   - `GetAll(key)`: Returns all values for a key
   - `All()`: Returns all key-value pairs

2. **Environment Interface**: Extends Fetcher to provide type conversion:
   - `Bool(key, default)`: Convert string value to boolean
   - `Int(key, default)`: Convert string value to integer

3. **Configuration Struct**: The main configuration container:
   - Contains separate environments for Git and OS settings
   - Provides numerous helper methods for specific configuration values
   - Manages caching and loading of configuration

Sources: [config/environment.go:8-47](config/environment.go:8-47), [config/config.go:30-60](config/config.go:30-60)

## Configuration Loading

Git LFS uses lazy loading for configuration to improve performance. Configuration is only loaded when it's first accessed, and the results are cached for subsequent uses.

```mermaid
sequenceDiagram
    participant Client as "LFS Command"
    participant Config as "Configuration"
    participant GitEnv as "Git Environment"
    participant OSEnv as "OS Environment"
    participant GitConfig as "git.Configuration"
    participant GitFetcher as "GitFetcher"
    
    Client->>Config: Get("lfs.url")
    Config->>GitEnv: Get("lfs.url")
    
    alt First Access
        GitEnv->>GitEnv: Load()
        GitEnv->>GitConfig: Sources()
        GitConfig-->>GitEnv: ConfigSources[]
        GitEnv->>Config: readGitConfig(sources)
        Config->>GitFetcher: Create with config values
        GitFetcher-->>Config: Fetcher instance
        Config->>GitEnv: Create with Fetcher
    end
    
    GitEnv->>GitFetcher: Get("lfs.url")
    GitFetcher-->>GitEnv: value, ok
    GitEnv-->>Config: value, ok
    Config-->>Client: value, ok
```

The `delayedEnvironment` and `readGitConfig` functions are key parts of the lazy loading mechanism:

- `delayedEnvironment`: Wraps an environment loader that's only called when first needed
- `readGitConfig`: Parses Git configuration sources into a usable form

Sources: [config/delayed_environment.go:7-68](config/delayed_environment.go:7-68), [config/config.go:123-132](config/config.go:123-132)

## Accessing Configuration

The Configuration struct provides various methods to access configuration values:

1. **Direct Access**:
   ```go
   // Access Git config
   val, ok := cfg.Git.Get("lfs.url")
   
   // Access environment variable
   val, ok := cfg.Os.Get("GIT_LFS_PROGRESS")
   ```

2. **Type Conversions**:
   ```go
   // Get boolean with default
   val := cfg.Git.Bool("lfs.skipdownloaderrors", false)
   
   // Get integer with default
   val := cfg.Git.Int("lfs.fetchrecursesubmodules", 0)
   ```

3. **Convenience Methods**:
   ```go
   // Check if basic transfers only mode is enabled
   if cfg.BasicTransfersOnly() {
       // ...
   }
   
   // Get the appropriate remote
   remote := cfg.Remote()
   ```

Sources: [config/config.go:182-192](config/config.go:182-192), [config/environment.go:58-80](config/environment.go:58-80)

## Key Configuration Settings

Git LFS provides numerous configuration settings to customize its behavior. The tables below list some of the most commonly used settings:

### Transfer Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `lfs.url` | Base URL for LFS API calls | Remote URL + "/info/lfs" |
| `lfs.pushurl` | URL for LFS push operations | Value of `lfs.url` |
| `lfs.basictransfersonly` | Use only basic HTTP transfers | `false` |
| `lfs.tustransfers` | Enable TUS protocol transfers | `false` |
| `lfs.transfer.batchSize` | Number of files in a batch | `0` (determined by server) |

### Remote Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `remote.lfsdefault` | Default remote for LFS operations | - |
| `remote.lfspushdefault` | Default remote for LFS push operations | - |
| `lfs.remote.autodetect` | Automatically detect remotes | `false` |
| `lfs.remote.searchall` | Search all remotes for objects | `false` |

### Filtering Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `lfs.fetchinclude` | Paths to include when fetching | - |
| `lfs.fetchexclude` | Paths to exclude when fetching | - |
| `lfs.skipdownloaderrors` | Skip download errors | `false` |
| `lfs.setlockablereadonly` | Set lockable files as read-only | `true` |

Sources: [config/config.go:182-340](config/config.go:182-340)

## Case Sensitivity and Key Handling

Git LFS follows Git's convention for configuration key case sensitivity:

1. For two-part keys (e.g., `lfs.url`), lookups are case-insensitive
2. For three-or-more-part keys (e.g., `remote.origin.url`), the middle part is case-sensitive

This special handling is implemented in the `caseFoldKey` method:

```go
// Simplified version of the actual code
func caseFoldKey(key string) string {
    parts := strings.Split(key, ".")
    
    // If less than 3 parts, fold the entire key
    if len(parts) < 3 {
        return strings.ToLower(key)
    }
    
    // For 3+ parts, only fold the first and last parts
    last := len(parts) - 1
    return strings.ToLower(parts[0]) + "." + 
           strings.Join(parts[1:last], ".") + "." + 
           strings.ToLower(parts[last])
}
```

This allows remote names, URLs, and branch names (which are often in the middle part of the key) to remain case-sensitive while still providing case-insensitive lookup for the configuration key type and property.

Sources: [config/git_fetcher.go:156-175](config/git_fetcher.go:156-175)

## Safe and Unsafe Keys

For security reasons, Git LFS considers some configuration keys "unsafe" when loaded from the `.lfsconfig` file (which could be maliciously modified in a repository):

```go
var safeKeys = []string{
    "lfs.allowincompletepush",
    "lfs.fetchexclude",
    "lfs.fetchinclude",
    "lfs.gitprotocol",
    "lfs.locksverify",
    "lfs.pushurl",
    "lfs.skipdownloaderrors",
    "lfs.url",
}
```

Keys not in this list are ignored when loaded from `.lfsconfig` to prevent security issues.

Sources: [config/git_fetcher.go:177-195](config/git_fetcher.go:177-195)

## Configuration Example

Here's an example of how Git LFS loads and uses configuration:

1. A Git LFS command is executed
2. The `Configuration` object is initialized with empty OS and Git environments
3. When configuration is first accessed, Git configuration files are scanned
4. Values are loaded from System, Global, Local, Worktree, and .lfsconfig files
5. Environment variables are checked for any overrides
6. The resulting configuration is used to control Git LFS behavior

Sources: [config/config.go:62-89](config/config.go:62-89), [config/config.go:123-132](config/config.go:123-132)

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [creds/creds.go](creds/creds.go)
- [creds/creds_test.go](creds/creds_test.go)
- [lfsapi/auth.go](lfsapi/auth.go)
- [lfsapi/auth_test.go](lfsapi/auth_test.go)
- [lfsapi/client.go](lfsapi/client.go)
- [lfsapi/lfsapi.go](lfsapi/lfsapi.go)
- [t/t-credentials-protect.sh](t/t-credentials-protect.sh)

</details>



This page documents the authentication system in Git LFS, which handles credential management and authentication with remote LFS servers. Git LFS supports multiple authentication methods and credential sources to securely communicate with LFS API endpoints.

For information about URL configuration, see [URL Configuration](#5.3).

## Overview

Git LFS uses a flexible credential and authentication system that:

1. Supports multiple authentication modes (Basic, Negotiate)
2. Integrates with Git's credential system
3. Provides credential caching to minimize prompts
4. Handles various credential sources (.netrc files, environment variables, credential helpers)
5. Implements secure credential handling practices

```mermaid
flowchart TD
    subgraph "Authentication Flow"
        Request["HTTP Request"] --> CheckAuth["Check if Authentication Required"]
        CheckAuth -- "Auth Required" --> GetCreds["Get Credentials"]
        CheckAuth -- "No Auth" --> Send["Send Request"]
        
        GetCreds --> CacheLookup["Check Credential Cache"]
        CacheLookup -- "Found" --> SetAuth["Set Authorization Header"]
        CacheLookup -- "Not Found" --> CredsFlow["Try Credential Sources"]
        
        CredsFlow --> NetRC["1. Try .netrc"]
        NetRC --> AskPass["2. Try GIT_ASKPASS"]
        AskPass --> GitCred["3. Try git credential"]
        
        GitCred --> SetAuth
        SetAuth --> Send
        
        Send --> Response["Receive Response"]
        Response -- "Auth Error" --> Reject["Reject Credentials"]
        Response -- "Success" --> Approve["Approve Credentials"]
        
        Reject --> Retry["Retry with new Auth Mode?"]
        Retry -- "Yes" --> GetCreds
        Retry -- "No" --> Error["Return Error"]
        
        Approve --> Cache["Cache Credentials"]
        Cache --> Success["Return Response"]
    end
```

Sources: [lfsapi/auth.go:26-104](), [creds/creds.go:148-185]()

## Authentication Process

When Git LFS makes HTTP requests to a server, it follows this process to authenticate:

1. Determine if authentication is required based on previous responses and configuration
2. Look for existing authentication in the request (token parameter or Authorization header)
3. Try to get credentials from various sources in order:
   - .netrc file
   - Memory cache (if enabled)
   - Git credential helpers
   - Ask pass program (if configured)
4. Add credentials to the request as an Authorization header
5. Send the request
6. Based on the response:
   - On success, approve the credentials (cache them)
   - On auth failure, reject the credentials and possibly retry

The authentication process is primarily handled by the `Client.doWithAuth` method in the `lfsapi` package.

```mermaid
sequenceDiagram
    participant App as "Git LFS Command"
    participant Client as "LFS API Client"
    participant CredHelpers as "Credential Helpers"
    participant Server as "LFS Server"
    
    App->>Client: Make HTTP Request
    Client->>Client: Check if auth needed
    
    alt Authentication required
        Client->>CredHelpers: Attempt to get credentials
        CredHelpers-->>Client: Return credentials
        Client->>Client: Add auth header
    end
    
    Client->>Server: Send HTTP request
    
    alt Auth failure (401)
        Server-->>Client: 401 Unauthorized
        Client->>CredHelpers: Reject credentials
        Client->>Client: Try different auth mode
        Client->>CredHelpers: Get new credentials
        Client->>Server: Retry with new auth
    else Success
        Server-->>Client: 200 OK
        Client->>CredHelpers: Approve credentials
    end
    
    Client-->>App: Return response
```

Sources: [lfsapi/auth.go:63-104](), [lfsapi/auth.go:26-43]()

## Credential Sources

Git LFS supports multiple credential sources, tried in the following order:

| Credential Source | Description | Priority |
|------------------|-------------|----------|
| URL embedded | Username/password embedded in the LFS URL | 1 |
| Existing Auth Header | Request already has an Authorization header | 2 |
| .netrc file | Credentials stored in ~/.netrc or %HOME%\_netrc | 3 |
| Credential Cache | In-memory cache of previously used credentials | 4 |
| GIT_ASKPASS | External program configured by GIT_ASKPASS env var | 5 |
| Git Credential Helper | Standard Git credential helper mechanism | 6 |

The `CredentialHelper` interface defined in the `creds` package provides three key operations:

```go
type CredentialHelper interface {
    Fill(Creds) (Creds, error)
    Reject(Creds) error
    Approve(Creds) error
}
```

Sources: [creds/creds.go:30-36](), [creds/creds.go:148-185]()

### Credential Context

The `CredentialHelperContext` manages the set of credential helpers and orchestrates the process of obtaining credentials. It initializes different helpers based on the environment and configuration:

```mermaid
classDiagram
    class CredentialHelperContext {
        +netrcCredHelper *netrcCredentialHelper
        +commandCredHelper *commandCredentialHelper
        +askpassCredHelper *AskPassCredentialHelper
        +cachingCredHelper *credentialCacher
        +GetCredentialHelper(helper, url) CredentialHelperWrapper
        +SetWWWAuthHeaders(headers)
        +SetStateFields(fields)
    }
    
    class CredentialHelperWrapper {
        +CredentialHelper
        +Input Creds
        +Url *url.URL
        +Creds Creds
        +FillCreds() error
    }
    
    class CredentialHelper {
        <<interface>>
        +Fill(Creds) (Creds, error)
        +Reject(Creds) error
        +Approve(Creds) error
    }
    
    CredentialHelperContext --> CredentialHelperWrapper : creates
    CredentialHelperWrapper --> CredentialHelper : contains
```

Sources: [creds/creds.go:88-142](), [creds/creds.go:22-51]()

### Credential Helpers Implementation

Git LFS implements several credential helpers:

1. **Netrc Credential Helper**: Reads credentials from the user's .netrc file
2. **Command Credential Helper**: Uses Git's credential helper commands
3. **AskPass Credential Helper**: Uses an external program to prompt for credentials
4. **Credential Cacher**: Provides in-memory caching of credentials

For efficiency, multiple credential helpers can be chained together through the `CredentialHelpers` type, which tries each helper in sequence until one succeeds.

Sources: [creds/creds.go:466-585](), [creds/creds.go:187-320](), [creds/creds.go:409-465]()

## Authentication Modes

Git LFS supports different authentication modes which are selected based on server responses and URL configuration:

| Mode | Description | Header Format |
|------|-------------|--------------|
| Basic | Standard username/password authentication | `Basic base64(username:password)` |
| Negotiate | NTLM/Kerberos authentication | `Negotiate <token>` |
| None | No authentication required | None |

The authentication mode for a URL is determined by:

1. The `lfs.{url}.access` Git config setting
2. WWW-Authenticate/LFS-Authenticate headers in server responses
3. Previous authentication attempts

When a server returns a 401 status, Git LFS examines the authentication headers to determine the appropriate authentication mode to use for the next attempt.

Sources: [lfsapi/auth.go:341-376](), [lfsapi/auth_test.go:25-57]()

## Authentication Flow Examples

### Basic Authentication Flow

This example shows how Git LFS handles basic authentication:

```mermaid
sequenceDiagram
    participant Client as "LFS Client"
    participant Git as "Git Credential Helper"
    participant Server as "LFS Server"
    
    Client->>Server: Request without auth
    Server-->>Client: 401 Unauthorized<br>WWW-Authenticate: Basic
    
    Client->>Client: Set access mode to Basic
    Client->>Git: git credential fill
    Git-->>Client: username/password
    
    Client->>Server: Request with Basic auth
    Server-->>Client: 200 OK
    
    Client->>Git: git credential approve
```

Sources: [lfsapi/auth.go:63-104](), [lfsapi/auth_test.go:59-116]()

### Authentication with URL Credentials

When credentials are embedded in the Git remote URL or LFS URL:

```mermaid
flowchart TD
    Start["Request to https://user:pass@example.com"] --> ParseURL["Parse URL"]
    ParseURL --> CheckCreds["Check for credentials in URL"]
    CheckCreds -- "Found" --> SetAuth["Set Authorization header<br>Basic dXNlcjpwYXNz"]
    CheckCreds -- "Not found" --> TryHelpers["Try credential helpers"]
    SetAuth --> SendRequest["Send request"]
```

Sources: [lfsapi/auth.go:285-307](), [lfsapi/auth.go:195-238]()

## Security Considerations

Git LFS includes several security features in its credential handling:

1. **Credential Protection**: Prevents credential injection through validation of credential values
2. **Secure Credential Approval**: Only approves credentials on successful requests
3. **Credential Rejection**: Automatically rejects credentials that fail authentication
4. **Warning for Embedded Credentials**: Issues warnings when credentials are embedded in URLs 

The system also includes protection against malicious inputs, rejecting credentials that contain newlines, carriage returns, or null bytes that could be used for command injection.

Sources: [creds/creds.go:61-86](), [lfsapi/auth.go:294-307](), [t/t-credentials-protect.sh:14-146]()

## Configuration Options

The authentication system can be configured through Git config settings:

| Setting | Description | Default |
|---------|-------------|---------|
| `lfs.cachecredentials` | Enable/disable credential caching | `true` |
| `credential.helper` | Git credential helper to use | System default |
| `credential.usehttppath` | Include path in credential context | `false` |
| `credential.{url}.usehttppath` | Include path for specific URL | `false` |
| `credential.protectProtocol` | Protect against CR in credential values | `true` |
| `credential.{url}.skipwwwauth` | Skip using WWW-Auth headers | `false` |
| `lfs.{url}.access` | Authentication mode for URL | auto-detect |
| `GIT_ASKPASS` | Program to use for credential prompting | none |
| `GIT_TERMINAL_PROMPT` | Enable/disable Git terminal prompting | `true` |

These settings can be configured globally or per-repository to customize authentication behavior.

Sources: [creds/creds.go:93-133](), [creds/creds.go:147-166](), [lfsapi/auth_test.go:380-591]()

## Integration with Git Authentication

Git LFS leverages Git's existing credential system, which allows it to:

1. Use the same credentials as Git operations
2. Support all credential helpers configured for Git
3. Benefit from Git's secure credential handling
4. Share credential caching with Git

This integration means that users typically don't need to configure separate authentication for Git LFS.

Sources: [creds/creds.go:349-408](), [lfsapi/auth.go:129-193]()

---

# Page: URL Configuration

# URL Configuration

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
- [creds/creds.go](creds/creds.go)
- [creds/creds_test.go](creds/creds_test.go)
- [docs/proposals/ntlm.md](docs/proposals/ntlm.md)
- [lfsapi/auth.go](lfsapi/auth.go)
- [lfsapi/auth_test.go](lfsapi/auth_test.go)
- [lfsapi/client.go](lfsapi/client.go)
- [lfsapi/lfsapi.go](lfsapi/lfsapi.go)
- [t/t-credentials-protect.sh](t/t-credentials-protect.sh)

</details>



## Purpose and Scope

This document explains how to configure Git LFS to communicate with different LFS servers using various URL-based settings. It covers endpoint determination, authentication methods, and credential handling for LFS operations. For general configuration information, see [Configuration Sources](#5.1), and for authentication details, see [Authentication](#5.2).

## Endpoint Determination

Git LFS needs to determine which URL to use when interacting with remote LFS servers. The system follows a hierarchical approach to endpoint determination.

```mermaid
flowchart TD
    Start["Determine Endpoint"] --> SpecificURL{{"Is specific LFS URL configured?"}}
    SpecificURL -- "Yes" --> UseSpecificURL["Use configured LFS URL"]
    SpecificURL -- "No" --> GitRemoteURL["Use Git remote URL + /info/lfs"]
    
    UseSpecificURL --> OperationCheck{{"Is operation-specific URL configured?"}}
    GitRemoteURL --> OperationCheck
    
    OperationCheck -- "Yes" --> UseOperationURL["Use operation-specific URL"]
    OperationCheck -- "No" --> UseBasicURL["Use basic endpoint URL"]
    
    UseOperationURL --> AuthMethod["Determine Authentication Method"]
    UseBasicURL --> AuthMethod
    
    AuthMethod --> EndpointComplete["Return Final Endpoint Configuration"]
```

Sources: [config/config.go:235-287](), [lfsapi/auth.go:199-238]()

### Default Remote Determination

Git LFS follows this sequence to determine which Git remote to use for operations:

1. Use the currently tracked remote branch (`branch.<name>.remote`)
2. Use the value of `remote.lfsdefault` if configured
3. Use the only remote if only one exists
4. Use "origin" as a fallback

For push operations, the remote is determined by:

1. Use the push remote for the current branch (`branch.<name>.pushRemote`)
2. Use the value of `remote.lfspushdefault` if configured
3. Use the value of `remote.pushDefault` if configured
4. Fall back to the fetch remote determined above

Sources: [config/config.go:235-287]()

### URL Configuration Structure

Git LFS uses the following configuration key format for URL-specific settings:

```
lfs.<url>.<setting>
```

Where:
- `<url>` is the URL or URL pattern to match
- `<setting>` is the specific setting to configure for that URL

For example:
```
lfs.https://example.com.access = basic
lfs.https://example.com/specific/path.access = ntlm
```

Sources: [config/git_fetcher.go:156-175]()

## Authentication Methods

Git LFS supports multiple authentication methods for communicating with remote servers. The authentication mode is determined through configuration or auto-detection based on server responses.

```mermaid
flowchart TD
    Request["HTTP Request"] --> ConfiguredAccess{{"Is access mode configured?"}}
    
    ConfiguredAccess -- "Yes" --> UseConfigured["Use configured access mode"]
    ConfiguredAccess -- "No" --> TryDefault["Try with default access"]
    
    TryDefault --> AuthResponse{{"Server response?"}}
    UseConfigured --> MakeRequest["Make authenticated request"]
    
    AuthResponse -- "401 Unauthorized" --> CheckWWWAuth["Check WWW-Authenticate header"]
    AuthResponse -- "Success" --> Success["Request successful"]
    
    CheckWWWAuth --> AuthHeader{{"WWW-Authenticate header?"}}
    
    AuthHeader -- "Basic" --> SetBasic["Set access mode to Basic"]
    AuthHeader -- "NTLM" --> SetNTLM["Set access mode to NTLM"]
    AuthHeader -- "Negotiate" --> SetNegotiate["Set access mode to Negotiate"]
    AuthHeader -- "None/Other" --> SetBasic
    
    SetBasic --> Retry["Retry with new access mode"]
    SetNTLM --> Retry
    SetNegotiate --> Retry
    
    Retry --> MakeRequest
    MakeRequest --> Success
```

Sources: [lfsapi/auth.go:23-43](), [lfsapi/auth.go:345-376]()

### Access Modes

Git LFS supports the following access modes:

| Access Mode | Description |
| ----------- | ----------- |
| `basic` | Basic authentication with username/password |
| `ntlm` | NTLM authentication for Windows environments |
| `negotiate` | Negotiate authentication protocol |
| `none` | No authentication |

Access modes can be configured globally or per URL:

```
# Global setting
git config lfs.access basic

# URL-specific setting
git config lfs.https://example.com.access ntlm
```

Sources: [lfsapi/auth.go:342-376](), [docs/proposals/ntlm.md]()

## Credentials Management

Git LFS integrates with Git's credential management system while adding additional features for credential caching and special handling of URL components.

```mermaid
flowchart TD
    Start["Fill Credentials"] --> HasAuth{{"Request already has auth?"}}
    HasAuth -- "Yes" --> Skip["Skip credential lookup"]
    HasAuth -- "No" --> AccessMode{{"Access mode?"}}
    
    AccessMode -- "None" --> Skip
    AccessMode -- "Basic/NTLM/Negotiate" --> LookupCreds["Look up credentials"]
    
    LookupCreds --> CredSource{{"Credential sources"}}
    
    CredSource --> Netrc["Check .netrc file"]
    CredSource --> Cache["Check credential cache"]
    CredSource --> AskPass["Try Git askpass"]
    CredSource --> Helper["Use Git credential helper"]
    
    Netrc --> CredFound{{"Credentials found?"}}
    Cache --> CredFound
    AskPass --> CredFound
    Helper --> CredFound
    
    CredFound -- "Yes" --> ApplyCreds["Apply credentials to request"]
    CredFound -- "No" --> NoAuth["Proceed without auth"]
    
    ApplyCreds --> Complete["Complete request preparation"]
    Skip --> Complete
    NoAuth --> Complete
```

Sources: [creds/creds.go:148-185](), [lfsapi/auth.go:151-181]()

### URL Path in Credentials

By default, Git LFS only includes the hostname in credential requests. You can configure Git LFS to include the path component of the URL in credential requests with:

```
git config credential.usehttppath true
```

This can be configured globally or per-host with:

```
git config credential.https://example.com.usehttppath true
```

When enabled, credential helpers will receive both the hostname and path, allowing different credentials for different repositories on the same host.

Sources: [creds/creds.go:154-156]()

### Credential Caching

Git LFS includes an in-memory credential cache to avoid repeated credential helper calls during a single Git LFS session. This cache is enabled by default and can be disabled with:

```
git config lfs.cachecredentials false
```

This is separate from Git's own credential caching, which persists between commands.

Sources: [creds/creds.go:123-126](), [creds/creds.go:413-456]()

## URL-Specific Configuration Options

Beyond access modes, Git LFS supports several other URL-specific configuration options:

| Option | Description | Example |
| ------ | ----------- | ------- |
| `lfs.<url>.access` | Authentication mode for URL | `lfs.https://example.com.access=basic` |
| `lfs.<url>.sshtransfer` | SSH transfer preference | `lfs.git@example.com.sshtransfer=always` |
| `credential.<url>.usehttppath` | Include path in credential lookups | `credential.https://example.com.usehttppath=true` |
| `credential.<url>.skipwwwauth` | Skip WWW-Auth headers from creds | `credential.https://example.com.skipwwwauth=true` |
| `credential.<url>.protectProtocol` | Protect against protocol attacks | `credential.https://example.com.protectProtocol=false` |

Sources: [lfsapi/lfsapi.go:64-76](), [creds/creds.go:154-159](), [t/t-credentials-protect.sh]()

## Protocol Security

Git LFS includes protection against credential leaking through maliciously crafted URLs. By default, URLs with carriage returns (`\r`) in path components are rejected to prevent credential protocol attacks. This can be disabled (not recommended) with:

```
git config credential.protectProtocol false
```

URLs with line feeds (`\n`) or null bytes (`\0`) are always rejected for security reasons.

Sources: [creds/creds.go:61-86](), [t/t-credentials-protect.sh]()

## Example Configurations

Here are some common URL configuration patterns:

### Using Different Authentication for Different Servers

```
# Default to no authentication
git config lfs.access none

# Use basic auth for GitHub
git config lfs.https://github.com.access basic

# Use NTLM for enterprise server
git config lfs.https://enterprise.example.com.access ntlm
```

### Using Different Endpoints for the Same Repository

```
# Set custom endpoint for uploads
git config lfs.https://github.com/user/repo.git/info/lfs.access basic
git config lfs.pushurl https://uploads.example.com/user/repo/lfs

# Set different endpoint for downloads
git config lfs.url https://downloads.example.com/user/repo/lfs
```

Sources: [config/config.go:151-160](), [lfsapi/auth.go:342-376]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.ruby-version](.ruby-version)
- [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALLING.md](INSTALLING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [debian/rules](debian/rules)
- [docs/README.md](docs/README.md)
- [docs/howto/release-git-lfs.md](docs/howto/release-git-lfs.md)
- [docs/spec.md](docs/spec.md)
- [git-lfs_windows.go](git-lfs_windows.go)
- [git-lfs_windows_arm64.go](git-lfs_windows_arm64.go)
- [script/build-git](script/build-git)
- [script/macos/manifest.json](script/macos/manifest.json)

</details>



This document provides essential information for developers who want to contribute to Git LFS. It covers setting up a development environment, building from source, understanding the project structure, testing your changes, and the contribution workflow. For specific details on the release process, see [Release Process](#6.3).

## Development Environment Setup

### Prerequisites

Git LFS is written in Go and requires the following tools:

- Latest version of Go 
- GNU Make
- Standard Unix-compatible build environment
- Git

On Windows, you'll also need:
- `goversioninfo` tool: Install with `go install github.com/josephspurrier/goversioninfo/cmd/goversioninfo@latest`

For building official releases and certain tasks:
- Ruby (for packagecloud and script support)
- Asciidoctor (for generating man pages)
- GNU gettext tools (for localization support)

### Getting the Source Code

To set up your development environment:

```bash
git clone git@github.com:git-lfs/git-lfs.git
cd git-lfs
```

Sources: [README.md:48-55](), [CONTRIBUTING.md:112-141]()

## Building Git LFS

### Basic Build

To build Git LFS, run:

```bash
make
```

This will:
1. Generate man page content (`commands/mancontent_gen.go`)
2. Process translations (`tr/tr_gen.go`)
3. Produce a `git-lfs` binary (or `git-lfs.exe` on Windows) in the `bin` directory

The default build target produces a binary for your current platform.

### Build System Overview

Git LFS uses a comprehensive Makefile-based build system that handles:

- Cross-platform builds
- Man page generation
- Localization
- Testing
- Release packaging

#### Build System Architecture

```mermaid
flowchart TD
    Make["make Command"] --> Build["Default Build Target"]
    Build --> Compile["Compile Go Code"]
    Build --> GenManPages["Generate Man Pages"]
    Build --> GenTr["Generate Translations"]
    
    Make --> Test["make test"]
    Test --> GoTests["Go Unit Tests"]
    
    Make --> Integration["make integration"]
    Integration --> ShellTests["Shell Integration Tests"]
    
    Make --> Platform["Platform-specific Builds"]
    Platform --> Darwin["macOS: bin/git-lfs-darwin-*"]
    Platform --> Linux["Linux: bin/git-lfs-linux-*"]
    Platform --> Windows["Windows: bin/git-lfs-windows-*.exe"]
    
    Make --> Release["make release"]
    Release --> ReleaseArtifacts["Release Artifacts in bin/releases/"]
```

Sources: [Makefile:1-148](), [Makefile:208-325]()

### Common Make Targets

| Target | Description |
|--------|-------------|
| `make` | Build for current platform |
| `make test` | Run Go tests |
| `make test-race` | Run tests with race detector |
| `make integration` | Run shell integration tests |
| `make man` | Generate man pages |
| `make fmt` | Format Go code |
| `make vendor` | Update vendored dependencies |
| `make release` | Build all release artifacts |

You can specify packages to test with the `PKGS` variable:

```bash
make PKGS="config lfsapi" test
```

Sources: [Makefile:564-599](), [CONTRIBUTING.md:143-151]()

### Cross-platform Builds

Git LFS can be built for multiple platforms:

```bash
make bin/git-lfs-darwin-amd64    # macOS (Intel)
make bin/git-lfs-darwin-arm64    # macOS (Apple Silicon)
make bin/git-lfs-linux-amd64     # Linux (64-bit)
make bin/git-lfs-windows-amd64.exe # Windows (64-bit)
```

The full list of supported platforms is defined in the `BUILD_TARGETS` variable in the Makefile.

Sources: [Makefile:209-226](), [Makefile:286-315]()

## Development Workflow

### Git Workflow and Branching Strategy

Git LFS follows these branching conventions:

- `main` is the primary development branch
- Feature development should be done in branches based off of `main`
- For releases, a `release-vX.Y` branch is created from `main`
- Bug fixes for older releases may be cherry-picked to release branches

```mermaid
flowchart TD
    Clone["1. Clone Repository"] --> Setup["2. Set Up Environment: make"]
    Setup --> CreateBranch["3. Create Feature Branch: git checkout -b feature main"]
    CreateBranch --> Implementation["4. Implement Changes"]
    Implementation --> Test["5. Run Tests: make test"]
    Test --> Pass{"Tests Pass?"}
    Pass -- No --> Implementation
    Pass -- Yes --> PR["6. Create Pull Request to main"]
    PR --> Review["7. Code Review"]
    Review --> Approved{"Approved?"}
    Approved -- No --> Implementation
    Approved -- Yes --> Merge["8. Merge to main"]
```

Sources: [CONTRIBUTING.md:51-76]()

### Testing Your Changes

Before submitting changes, ensure all tests pass:

```bash
make test          # runs Go tests
cd t && make test  # runs shell integration tests
script/cibuild     # runs everything with verbose output
```

The test suite includes:
- Go unit tests
- Shell integration tests
- Race condition tests
- Formatting checks

Sources: [CONTRIBUTING.md:143-151](), [Makefile:564-599]()

## Project Structure

### Key Packages

The Git LFS codebase is organized into these main packages:

| Package | Description |
|---------|-------------|
| `commands` | Command-line interface and API implementation |
| `config` | Configuration management |
| `creds` | Credential handling |
| `errors` | Error types and handling |
| `filepathfilter` | Pattern matching for paths |
| `fs` | Filesystem abstraction |
| `git` | Git interaction |
| `lfs` | Core LFS functionality |
| `lfsapi` | API client implementation |
| `locking` | File locking system |
| `ssh` | SSH support |
| `tq` | Transfer queue for downloads/uploads |
| `tr` | Translations and localization |

Sources: [Makefile:143-166]()

### Component Architecture

```mermaid
graph TD
    CLI["git-lfs CLI"] --> CommandsAPI["commands.Commands"]
    
    CommandsAPI --> GitScanner["git.GitScanner"]
    CommandsAPI --> TransferQueue["tq.TransferQueue"]
    CommandsAPI --> PointerSystem["lfs.PointerScanner"]
    CommandsAPI --> LockingSystem["locking.Client"]
    CommandsAPI --> MigrationSystem["git.githistory.Rewriter"]
    
    GitScanner --> GitAPI["git Package"]
    
    TransferQueue --> Manifest["tq.Manifest"]
    Manifest --> Adapters["tq.Adapter Interface"]
    Adapters --> BasicHTTP["tq.BasicAdapter"]
    Adapters --> TUSAdapter["tq.TusAdapter"] 
    Adapters --> CustomAdapter["tq.CustomAdapter"]
    
    Configuration["config.Configuration"] --> CommandsAPI
    Configuration --> LFSAPI["lfsapi.Client"]
    Configuration --> TransferQueue
    
    LFSAPI --> CredManager["creds.CredentialHelper"]
```

Sources: [Makefile:143-166]()

### Key Files and Directories

| Path | Description |
|------|-------------|
| `git-lfs.go` | Main entry point |
| `commands/` | Command implementations |
| `docs/` | Documentation and specifications |
| `t/` | Integration tests |
| `bin/` | Build outputs |
| `debian/` | Debian packaging |
| `rpm/` | RPM packaging |
| `script/` | Build and maintenance scripts |
| `.github/workflows/` | CI/CD workflows |

Sources: [.gitignore:1-45](), [Makefile:143-166]()

## Contributing to Git LFS

### Feature Requests and Pull Requests

Feature requests and pull requests should align with Git LFS principles:

- Git LFS is intended for end users, not Git experts
- It should fit into the standard Git workflow with minimal configuration
- Features should avoid risk of data loss
- Features should be generally applicable rather than for specialized use cases

The contribution process:

1. Fork and clone the repository
2. Configure and install dependencies: `make`
3. Create a new branch: `git checkout -b my-branch-name main`
4. Make your changes and add tests
5. Ensure tests pass: `make test`
6. Push to your fork and submit a pull request to `main`

Sources: [CONTRIBUTING.md:10-32](), [CONTRIBUTING.md:55-76]()

### Code Style and Quality

- Follow the [Go style guide](https://github.com/golang/go/wiki/CodeReviewComments)
- Write tests for new functionality
- Update documentation as necessary including man pages
- Keep changes focused and independent
- Write clear commit messages
- Add rationale for changes in pull request descriptions

The project uses GitHub Actions for continuous integration, which runs:
- Go tests on multiple platforms and Go versions
- Integration tests with different Git versions
- Build verification for all supported platforms
- Package building for Linux distributions

Sources: [CONTRIBUTING.md:65-76](), [.github/workflows/ci.yml:1-189]()

### Updating Dependencies

To update third-party packages:

1. Update `go.mod` and ensure `go.sum` is up-to-date (via `go mod tidy` or `make go.sum`)
2. Commit the changes
3. Submit a pull request

Dependencies are vendored and can be updated with `make vendor`.

Sources: [CONTRIBUTING.md:153-159]()

## Release Process

Git LFS follows semantic versioning with a well-defined release process. For detailed information on creating releases, see [Release Process](#6.3).

The release process is automated using GitHub Actions workflows. Releases involve:

- Building binaries for all supported platforms
- Signing Windows executables and macOS packages
- Building Linux packages for multiple distributions
- Publishing to packagecloud.io
- Creating GitHub releases with appropriate artifacts

Sources: [.github/workflows/release.yml:1-208](), [docs/howto/release-git-lfs.md:1-607]()

## Additional Resources

- [Git LFS Specification](docs/spec.md) - Details on how Git LFS works
- [API Documentation](docs/api) - Server API specifications
- [Man Pages](docs/man) - Command reference

Sources: [docs/README.md:1-18]()

<Human: Can you describe the CI/CD process that Git LFS uses? An emphasis on how they ensure quality through automated workflows would be helpful. Also, for the diagrams, please make sure text in the boxes is in square brackets after the node name to avoid syntax errors.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.ruby-version](.ruby-version)
- [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALLING.md](INSTALLING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [debian/rules](debian/rules)
- [docs/README.md](docs/README.md)
- [docs/howto/release-git-lfs.md](docs/howto/release-git-lfs.md)
- [docs/spec.md](docs/spec.md)
- [git-lfs_windows.go](git-lfs_windows.go)
- [git-lfs_windows_arm64.go](git-lfs_windows_arm64.go)
- [script/build-git](script/build-git)
- [script/macos/manifest.json](script/macos/manifest.json)

</details>



This document provides a detailed explanation of the Git LFS build system, how to compile the software from source, and how the different platform-specific builds are managed. It covers the various build targets, configuration options, and the continuous integration and release processes. For information about testing the software, see [Testing](#6.2).

## Overview

Git LFS uses a Make-based build system to compile the Go source code, generate documentation, and create release packages for multiple platforms. The build system supports cross-compilation for a wide range of operating systems and architectures, including Linux, macOS, Windows, and FreeBSD.

### Key Components

```mermaid
flowchart TD
    subgraph "Build System Components"
        Makefile["Makefile"] --> GoCompiler["Go Compiler (go build)"]
        Makefile --> ManGenerator["Man Page Generator (asciidoctor)"]
        Makefile --> L10n["Localization (msgfmt, xgotext)"]
        Makefile --> ResourceCompiler["Resource Compiler (goversioninfo)"]
        Makefile --> Release["Release Packaging"]
        
        GoCompiler --> BuildTargets["Platform-specific Builds"]
        ManGenerator --> Documentation["Man Pages & HTML Docs"]
        L10n --> Translations["Translation Files (.mo)"]
        ResourceCompiler --> WindowsResources["Windows Resource Files (.syso)"]
        Release --> ReleaseArtifacts["Release Archives (.zip, .tar.gz)"]
        Release --> Packages["Linux Packages (.deb, .rpm)"]
    end
```

Sources: [Makefile:1-744]()

## Build Prerequisites

To build Git LFS from source, you need:

1. **Go**: The latest stable version of Go (currently supported: 1.23.x and 1.24.x)
2. **GNU Make**: For running the build recipes
3. **Asciidoctor**: For generating man pages (optional)
4. **Gettext Tools**: For localization support (optional)
5. **Platform-specific tools**:
   - For Windows: goversioninfo (via `go install github.com/josephspurrier/goversioninfo/cmd/goversioninfo@latest`)
   - For signing: Various signing tools depending on platform

### Environment Variables

The build system uses several environment variables to control the build process:

| Variable | Purpose | Default |
|----------|---------|---------|
| `GO` | Go binary to use | `go` |
| `GOTOOLCHAIN` | Control Go's version management | `local` |
| `GOOS` | Target operating system | *current OS* |
| `GOARCH` | Target architecture | *current architecture* |
| `VERSION` | Git LFS version | Output of `git describe HEAD` |
| `GIT_LFS_SHA` | Git commit SHA | Output of `git rev-parse --short HEAD` |
| `FORCE_LOCALIZE` | Force regeneration of localization files | Empty (disabled) |

Sources: [Makefile:1-66](), [.github/workflows/ci.yml:4-4](), [.github/workflows/release.yml:6-6]()

## Basic Build Process

The basic build process is straightforward for local development:

```mermaid
flowchart TD
    A["Make"] --> B["Generate Man Content (go generate)"]
    A --> C["Generate Localization Files"]
    B --> D["Compile Git LFS (go build)"]
    C --> D
    D --> E["Output Binary (bin/git-lfs)"]
```

To build Git LFS from source:

1. Clone the repository: `git clone https://github.com/git-lfs/git-lfs.git`
2. Run make: `make`
3. The binary will be created at `bin/git-lfs`

Sources: [Makefile:323-324](), [README.md:48-55]()

## Cross-Compilation

One of the most powerful features of the Git LFS build system is its support for cross-compilation to multiple platforms and architectures. The `Makefile` defines build targets for all supported combinations.

```mermaid
flowchart TD
    subgraph "Cross-Compilation Targets"
        Build["make build"]
        Build --> DarwinAMD64["bin/git-lfs-darwin-amd64"]
        Build --> DarwinARM64["bin/git-lfs-darwin-arm64"]
        Build --> LinuxAMD64["bin/git-lfs-linux-amd64"]
        Build --> LinuxARM["bin/git-lfs-linux-arm"]
        Build --> LinuxARM64["bin/git-lfs-linux-arm64"]
        Build --> LinuxPPC64le["bin/git-lfs-linux-ppc64le"]
        Build --> LinuxRISCV64["bin/git-lfs-linux-riscv64"]
        Build --> LinuxS390x["bin/git-lfs-linux-s390x"]
        Build --> LinuxLoong64["bin/git-lfs-linux-loong64"]
        Build --> Linux386["bin/git-lfs-linux-386"]
        Build --> FreeBSDAMD64["bin/git-lfs-freebsd-amd64"]
        Build --> FreeBSD386["bin/git-lfs-freebsd-386"]
        Build --> WinAMD64["bin/git-lfs-windows-amd64.exe"]
        Build --> Win386["bin/git-lfs-windows-386.exe"]
        Build --> WinARM64["bin/git-lfs-windows-arm64.exe"]
    end
```

To build for a specific platform, you can run one of the platform-specific targets:

```bash
# For macOS ARM64
make bin/git-lfs-darwin-arm64

# For Windows AMD64
make bin/git-lfs-windows-amd64.exe
```

Sources: [Makefile:209-226](), [Makefile:286-315]()

## Windows-Specific Build Process

Building for Windows includes additional steps to embed version information and resources:

1. Generate `resource.syso` file using `goversioninfo`
2. Use this resource when building the Windows executable

```mermaid
flowchart TD
    A["make bin/git-lfs-windows-*.exe"] --> B["Generate resource.syso"]
    B --> C["Compile with Windows-specific flags"]
    C --> D["Sign binary (if credentials available)"]
    D --> E["Output Windows executable"]
```

The resource file is generated from `versioninfo.json` and includes Windows-specific metadata and icons.

Sources: [Makefile:310-315](), [Makefile:333-340](), [git-lfs_windows.go:1-6](), [git-lfs_windows_arm64.go:1-6]()

## Documentation Generation

Git LFS automatically generates man pages during the build process:

1. Source files are in Asciidoctor format in `docs/man/*.adoc`
2. The build process converts these to roff and HTML formats
3. The content is also embedded in the binary for the `help` command

```mermaid
flowchart TD
    A["Source (.adoc files)"] --> B["go generate commands"]
    A --> C["asciidoctor (man page generation)"]
    B --> D["commands/mancontent_gen.go"]
    C --> E["man/man1/*.1, man/man5/*.5, man/html/*.html"]
    D --> F["Embedded help in binary"]
```

Sources: [Makefile:230-237](), [Makefile:721-744]()

## Localization System

Git LFS supports localization through gettext-compatible message catalogs:

1. Source strings are extracted to PO files using `xgotext`
2. Translators edit the PO files with translations
3. The build compiles PO files to MO files using `msgfmt`
4. Translations are embedded in the binary through generated code

```mermaid
flowchart TD
    A["Source code with translatable strings"] --> B["xgotext extraction"]
    B --> C["PO files (po/*.po)"]
    C --> D["msgfmt compilation"]
    D --> E["MO files (po/build/*.mo)"]
    E --> F["go generate tr"]
    F --> G["tr/tr_gen.go"]
    G --> H["Embedded translations in binary"]
```

Sources: [Makefile:115-130](), [Makefile:240-266]()

## Release Process

The release process is more complex and involves creating distribution packages for all supported platforms:

```mermaid
flowchart TD
    A["git tag"] --> B["GitHub Actions Release Workflow"]
    B --> C["Build for all platforms"]
    C --> D["Package as .zip/.tar.gz"]
    B --> E["Build Linux packages"]
    E --> F["Generate .deb packages"]
    E --> G["Generate .rpm packages"]
    B --> H["Code signing"]
    H --> I["Sign Windows binaries"]
    H --> J["Sign and notarize macOS binaries"]
    D --> K["Generate SHA256 checksums"]
    K --> L["GitHub Release with artifacts"]
    F --> M["Upload to packagecloud.io"]
    G --> M
```

The complete release process is coordinated through GitHub Actions in the `.github/workflows/release.yml` file, which automates build, signing, and publishing steps.

Sources: [.github/workflows/release.yml:1-207](), [Makefile:357-388](), [docs/howto/release-git-lfs.md:1-595]()

## Continuous Integration

Git LFS uses GitHub Actions for continuous integration testing across multiple platforms:

```mermaid
flowchart TD
    A["git push"] --> B["GitHub Actions CI Workflow"]
    B --> C["Linux build"]
    B --> D["macOS build"]
    B --> E["Windows build"]
    B --> F["Multiple Go versions"]
    B --> G["Multiple Git versions"]
    C --> H["Run tests"]
    D --> H
    E --> H
    F --> H
    G --> H
    B --> I["Build Linux packages"]
```

The CI process ensures that changes work across all supported platforms and configurations.

Sources: [.github/workflows/ci.yml:1-189]()

## Build Configuration Options

The Makefile supports several configuration options that can be passed as variables:

| Option | Description | Example |
|--------|-------------|---------|
| `DWARF` | Include DWARF debugging info | `make DWARF=YesPlease` |
| `VENDOR` | Set vendor string | `make VENDOR="Custom Build"` |
| `LDFLAGS` | Extra linker flags | `make LDFLAGS="-static"` |
| `GC_FLAGS` | Extra compiler flags | `make GC_FLAGS="-N -l"` |
| `PKGS` | Specific packages to build/test | `make PKGS="config lfsapi" test` |

Sources: [Makefile:30-53](), [Makefile:564-599]()

## Docker-based Builds for Linux Packages

Git LFS uses Docker containers to build Linux packages in a consistent environment:

```mermaid
flowchart TD
    A["./docker/run_dockers.bsh"] --> B["Pull build-dockers images"]
    B --> C["Run containers for each distro"]
    C --> D["Build binary in each container"]
    D --> E["Create .deb packages"]
    D --> F["Create .rpm packages"]
    E --> G["Output to ./repos directory"]
    F --> G
```

The Docker-based build system handles the complexity of building for multiple Linux distributions with different dependencies and package formats.

Sources: [Makefile:442-444](), [.github/workflows/release.yml:173-207]()

## Debian/Ubuntu Packaging

Git LFS includes configuration for Debian packaging in the `debian/` directory:

```mermaid
flowchart TD
    A["debian/rules"] --> B["dh_auto_build"]
    B --> C["Build Git LFS binary"]
    B --> D["Generate man pages"]
    C --> E["Install to debian/git-lfs/usr/bin/"]
    D --> F["Install to debian/git-lfs/usr/share/man/"]
    E --> G["Create .deb package"]
    F --> G
```

The Debian packaging uses debhelper with the golang buildsystem to handle Go-specific build requirements.

Sources: [debian/rules:1-64]()

## Advanced Usage and Troubleshooting

### Common Build Issues

1. **Go version compatibility**: Git LFS requires a recent version of Go. If you encounter errors, ensure you're using a supported version.
2. **Missing dependencies**: Some build targets require additional tools (asciidoctor, msgfmt, etc.). Install these if you need the related functionality.
3. **Windows resource compilation**: Windows builds require the goversioninfo tool. Install it with `go install github.com/josephspurrier/goversioninfo/cmd/goversioninfo@latest`.

### Building Specific Components

If you're only interested in specific aspects of Git LFS, you can build just those components:

```bash
# Build only the binary
make bin/git-lfs

# Generate only the man pages
make man

# Build just the localization files
make trgen
```

Sources: [Makefile:230-248](), [Makefile:721-744]()

## Conclusion

The Git LFS build system is a comprehensive setup that handles building, testing, and packaging across multiple platforms. It uses modern Go build techniques, supports cross-compilation, and includes tooling for documentation generation and localization.

For developers contributing to Git LFS, understanding this build system is essential for testing changes and creating releases. The Makefile provides a consistent interface for various build tasks, making it straightforward to build and test the software across different environments.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [git/git.go](git/git.go)
- [git/git_test.go](git/git_test.go)
- [lfs/lfs_test.go](lfs/lfs_test.go)
- [lfs/scanner_git_test.go](lfs/scanner_git_test.go)
- [script/cibuild](script/cibuild)
- [t/Makefile](t/Makefile)
- [t/cmd/lfstest-count-tests.go](t/cmd/lfstest-count-tests.go)
- [t/cmd/lfstest-genrandom.go](t/cmd/lfstest-genrandom.go)
- [t/cmd/lfstest-nanomtime.go](t/cmd/lfstest-nanomtime.go)
- [t/cmd/lfstest-testutils.go](t/cmd/lfstest-testutils.go)
- [t/cmd/util/testutils.go](t/cmd/util/testutils.go)
- [t/fixtures/templates/HEAD](t/fixtures/templates/HEAD)
- [t/fixtures/templates/info/exclude](t/fixtures/templates/info/exclude)
- [t/t-alternates.sh](t/t-alternates.sh)
- [t/t-env.sh](t/t-env.sh)
- [t/t-fetch-recent.sh](t/t-fetch-recent.sh)
- [t/t-prune-worktree.sh](t/t-prune-worktree.sh)
- [t/t-prune.sh](t/t-prune.sh)
- [t/t-submodule.sh](t/t-submodule.sh)
- [t/t-worktree.sh](t/t-worktree.sh)
- [t/testenv.sh](t/testenv.sh)
- [t/testhelpers.sh](t/testhelpers.sh)
- [t/testlib.sh](t/testlib.sh)

</details>



This page documents the testing framework used in Git LFS. It covers how tests are organized, how to run them, and how to write new tests. For information about building the project, see [Build System](#6.1).

## Testing Architecture Overview

The Git LFS testing system uses a comprehensive approach with multiple test types:

```mermaid
graph TD
    A["Git LFS Codebase"] --> B["Tests"]
    B --> C["Go Unit Tests<br>(*_test.go files)"]
    B --> D["Shell Integration Tests<br>(t/t-*.sh files)"]
    D --> E["Test Library<br>(t/testlib.sh)"]
    E --> F["Environment Setup<br>(t/testenv.sh)"]
    E --> G["Helper Functions<br>(t/testhelpers.sh)"]
    D --> H["Test Utilities<br>(t/cmd/*)"]
    H --> I["lfstest-gitserver<br>(HTTP Server)"]
    H --> J["lfstest-testutils<br>(Repository Management)"]
    H --> K["lfstest-count-tests<br>(Test Tracking)"]
    H --> L["Other Test<br>Utilities"]
    C --> M["testutils package<br>(t/cmd/util/testutils.go)"]
```

Sources: [t/testlib.sh](), [t/testenv.sh](), [t/testhelpers.sh](), [t/Makefile]()

## Test Types

### Go Unit Tests

Go unit tests follow standard Go testing patterns and are located alongside the code they test with `_test.go` suffixes. They focus on testing individual functions and packages in isolation.

Example from `git/git_test.go`:

```go
func TestRefString(t *testing.T) {
    // Test that Ref.Refspec() returns the correct string representation
    const sha = "0000000000000000000000000000000000000000"
    for s, r := range map[string]*Ref{
        "refs/heads/master": {
            Name: "master",
            Type: RefTypeLocalBranch,
            Sha:  sha,
        },
        // More test cases...
    } {
        assert.Equal(t, s, r.Refspec())
    }
}
```

Sources: [git/git_test.go:16-47](), [lfs/lfs_test.go:14-71]()

### Shell Integration Tests

Shell integration tests verify end-to-end functionality by executing Git LFS commands in a controlled environment. These tests use a custom testing framework defined in `testlib.sh` and are located in the `t/` directory with names like `t-*.sh`.

Example from `t/t-alternates.sh`:

```bash
begin_test "alternates (single)"
(
  set -e

  # Setup repository with alternate
  reponame="alternates-single-alternate"
  setup_remote_repo_with_file "$reponame" "a.txt"
  pushd "$TRASHDIR" > /dev/null
    clone_repo "$reponame" "${reponame}_alternate"
  popd > /dev/null
  rm -rf .git/lfs/objects
  
  # Configure alternate
  alternate="$TRASHDIR/${reponame}_alternate/.git/objects"
  echo "$(native_path "$alternate")" > .git/objects/info/alternates

  # Test and verify
  GIT_TRACE=1 git lfs fetch origin main 2>&1 | tee fetch.log
  [ "0" -eq "$(grep -c "sending batch of size 1" fetch.log)" ]
)
end_test
```

Sources: [t/t-alternates.sh:5-24](), [t/t-fetch-recent.sh:21-72]()

## Test Execution Flow

The following diagram illustrates the typical flow of an integration test:

```mermaid
sequenceDiagram
    participant "Test Script" as Test
    participant "Test Library<br>(testlib.sh)" as Lib
    participant "Environment<br>(testenv.sh)" as Env
    participant "Helper Functions<br>(testhelpers.sh)" as Helpers
    participant "Git LFS" as LFS
    participant "Git Server<br>(lfstest-gitserver)" as Server
    
    Test->>Lib: begin_test "test name"
    Lib->>Env: Setup test environment
    Env->>Server: Start test server if needed
    Test->>Helpers: setup_remote_repo, clone_repo, etc.
    Test->>LFS: Execute Git LFS commands
    LFS->>Server: Interact with server
    Test->>Helpers: assert_local_object, etc.
    Test->>Lib: end_test
    Lib->>Env: Cleanup
```

Sources: [t/testlib.sh:57-123]()

## Test Environment

Tests run in a carefully controlled environment set up by `testenv.sh` and `testlib.sh`. The environment includes:

```mermaid
graph TD
    A["Test Environment"] --> B["TRASHDIR<br>(Temporary Working Directory)"]
    B --> C["Test Repository<br>(Created by clone_repo)"]
    C --> D[".git Directory"]
    C --> E["Working Directory"]
    A --> F["REMOTEDIR<br>(t/remote)"]
    F --> G["Remote Repository<br>(.git)"]
    F --> H["Git Server<br>(lfstest-gitserver)"]
    F --> I["Test Credentials<br>(creds/)"]
    A --> J["TESTHOME<br>(t/remote/home)"]
    J --> K["Git Config"]
```

The environment provides:

1. **Temporary Directories**:
   - `TRASHDIR`: Main temporary directory for each test
   - `REMOTEDIR`: Directory for remote repositories
   - `TESTHOME`: Fake home directory for Git configuration

2. **Git Server**:
   - A test Git LFS server running via `lfstest-gitserver`
   - Server URLs stored in environment variables and files

3. **Environment Variables**:
   - `GIT_LFS_FORCE_PROGRESS=1`: Forces progress output
   - `GIT_CONFIG_NOSYSTEM=1`: Ignores system Git config
   - `GIT_TERMINAL_PROMPT=0`: Disables Git prompts

Sources: [t/testenv.sh:8-176](), [t/setup.sh:66-95]()

## Running Tests

### Running All Tests

To run the complete test suite:

```bash
make test
```

This executes both Go unit tests and shell integration tests.

### Running Shell Tests Only

To run only the shell integration tests:

```bash
cd t
make
```

### Running Specific Tests

To run a specific integration test file:

```bash
cd t
prove t-fetch-recent.sh
```

To run specific Go tests:

```bash
go test ./git
```

### CI/CD Testing

The `script/cibuild` script is used for running tests in CI environments. It:

1. Ensures a consistent environment
2. Builds Git LFS and test utilities
3. Runs Go unit tests
4. Runs shell integration tests with parallel execution
5. Checks for code formatting issues

Sources: [script/cibuild:1-47](), [t/Makefile:1-68]()

## Writing Tests

### Shell Integration Tests

New shell integration tests should:

1. Be placed in the `t/` directory with filenames like `t-feature.sh`
2. Use the `begin_test` and `end_test` functions from `testlib.sh`
3. Set `-e` inside the test subshell to ensure errors cause test failure
4. Use helper functions from `testhelpers.sh` where appropriate

Basic test structure:

```bash
begin_test "test name"
(
  set -e
  
  # Setup - create repositories and files
  setup_remote_repo "repo-name"
  clone_repo "repo-name" "local-repo"
  
  # Test operations
  git lfs track "*.dat"
  echo "content" > file.dat
  git add file.dat
  git commit -m "Add file"
  git push origin main
  
  # Verify results
  assert_local_object "$(calc_oid "content")" 7
  assert_server_object "repo-name" "$(calc_oid "content")"
)
end_test
```

Sources: [t/testlib.sh:1-124](), [t/testhelpers.sh:1-943]()

### Go Unit Tests

Go unit tests should:

1. Be placed alongside the code they test with `_test.go` suffix
2. Use the `testing` package and Go testing conventions
3. Use the `assert` package for assertions
4. Use test utilities from `t/cmd/util/testutils.go` for tests that need Git repositories

Example for a simple function test:

```go
func TestMyFunction(t *testing.T) {
    result := MyFunction("input")
    assert.Equal(t, "expected", result)
}
```

Example for a test that requires a Git repository:

```go
func TestWithRepo(t *testing.T) {
    repo := test.NewRepo(t)
    repo.Pushd()
    defer func() {
        repo.Popd()
        repo.Cleanup()
    }()
    
    // Test with the repository
}
```

Sources: [git/git_test.go:74-151](), [lfs/scanner_git_test.go:19-109](), [t/cmd/util/testutils.go:59-203]()

## Test Utilities

### Shell Test Helpers

The `testhelpers.sh` file provides numerous helper functions:

| Category | Functions | Purpose |
|---|---|---|
| Repository Management | `setup_remote_repo`, `clone_repo` | Create and clone test repositories |
| Object Verification | `assert_local_object`, `refute_local_object` | Verify LFS object presence locally |
| Server Verification | `assert_server_object`, `refute_server_object` | Verify LFS object presence on server |
| Pointer Verification | `assert_pointer`, `refute_pointer` | Verify pointer file contents |
| Path Handling | `native_path`, `canonical_path` | Normalize paths across platforms |
| Content Generation | `calc_oid`, `pointer` | Generate test content and pointers |

Sources: [t/testhelpers.sh:10-353]()

### Go Test Utilities

The `t/cmd/util/testutils.go` package provides a framework for managing test repositories in Go tests:

| Component | Purpose |
|---|---|
| `Repo` struct | Represents a test Git repository |
| `NewRepo()` | Creates a new test repository |
| `AddCommits()` | Adds commits with specified content |
| `Pushd()` / `Popd()` | Changes working directory |
| `Cleanup()` | Cleans up after tests |

Sources: [t/cmd/util/testutils.go:59-176](), [lfs/scanner_git_test.go:91-108]()

### Command-line Test Utilities

Several command-line utilities support the test infrastructure:

| Utility | Purpose |
|---|---|
| `lfstest-gitserver` | HTTP server that simulates a Git LFS server |
| `lfstest-testutils` | Manages test repositories and adds commits |
| `lfstest-count-tests` | Tracks running tests to coordinate resources |
| `lfstest-realpath` | Resolves symbolic links for path canonicalization |
| `lfstest-customadapter` | Custom transfer adapter for testing |
| `lfstest-genrandom` | Generates random content for test files |

Sources: [t/cmd/lfstest-count-tests.go:1-286](), [t/cmd/lfstest-testutils.go:1-88](), [t/cmd/lfstest-genrandom.go:1-73]()

## Cross-Platform Testing

Git LFS tests run on multiple platforms (Linux, macOS, Windows) with platform-specific handling:

- `testenv.sh` detects the operating system and sets `IS_WINDOWS` and `IS_MAC` variables
- Path handling functions like `native_path` normalize paths across platforms
- Windows-specific tests use `MSYS_NO_PATHCONV=1` to prevent path rewriting
- Some tests check the Git version and skip if unsupported features are used

Sources: [t/testenv.sh:6-26](), [t/t-worktree.sh:5-127]()

## Conclusion

The Git LFS testing system provides comprehensive coverage through a combination of unit tests and integration tests. By using both Go and shell scripts, it can test individual components in isolation as well as end-to-end functionality.

When contributing to Git LFS, you should:
1. Add appropriate tests for new features
2. Ensure existing tests pass on all supported platforms
3. Follow the established testing patterns and conventions

This testing framework helps maintain the stability and reliability of Git LFS across different environments and use cases.

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.ruby-version](.ruby-version)
- [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALLING.md](INSTALLING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/run_dockers.bsh](docker/run_dockers.bsh)
- [docs/README.md](docs/README.md)
- [docs/howto/release-git-lfs.md](docs/howto/release-git-lfs.md)
- [docs/spec.md](docs/spec.md)
- [git-lfs_windows.go](git-lfs_windows.go)
- [git-lfs_windows_arm64.go](git-lfs_windows_arm64.go)
- [rpm/INSTALL.md](rpm/INSTALL.md)
- [script/build-git](script/build-git)
- [script/macos/manifest.json](script/macos/manifest.json)
- [script/packagecloud.rb](script/packagecloud.rb)
- [script/upload](script/upload)

</details>



This document details the process for creating and publishing official Git LFS releases. It covers version naming conventions, build processes for different platforms, artifact signing, and release publication steps.

## Version Naming Conventions

Git LFS follows Semantic Versioning standards:

- **MAJOR** releases (e.g., v3.0.0) contain breaking changes to the API or command-line interface that could break existing scripts. These typically occur every 2-4 years.

- **MINOR** releases (e.g., v3.1.0) add new features, bug fixes, and other medium-sized changes. These are released approximately every 2-6 months.

- **PATCH** releases (e.g., v3.1.1) contain critical bug fixes without new features. They are amended to a MINOR release "series" and released as needed.

Sources: [docs/howto/release-git-lfs.md:10-21]()

## Release Artifacts

Each tagged Git LFS release produces multiple artifacts:

```mermaid
flowchart TD
    A["Git LFS Release"] --> B["Platform-Specific Binaries"]
    A --> C["Source Code Archive"]
    A --> D["Signature Files"]
    
    B --> BA["macOS (zip)"]
    B --> BB["Windows (zip + installer)"]
    B --> BC["Linux (tar.gz)"]
    B --> BD["FreeBSD (tar.gz)"]
    
    BC --> BCA["Linux Packages"]
    BCA --> BCAA["RPM Packages"]
    BCA --> BCAB["DEB Packages"]
    
    D --> DA["SHA-256 Hashes"]
    D --> DB["Multiple Hash Types"]
```

The specific artifacts include:

| Type | Format | Platforms/Architectures |
|------|--------|-------------------------|
| Binary Archives | .tar.gz, .zip | Darwin (amd64, arm64)<br>Linux (386, amd64, arm, arm64, ppc64le, riscv64, s390x, loong64)<br>FreeBSD (386, amd64)<br>Windows (386, amd64, arm64) |
| Windows Installer | .exe | Windows (includes all architectures) |
| Linux Packages | .deb, .rpm | Various distributions defined in `script/packagecloud.rb` |
| Source Code | .tar.gz | Platform-independent |
| Hash Files | .asc | SHA-256 and other cryptographic hashes |

All archives include the binary, README.md, CHANGELOG.md, and man pages.

Sources: [docs/howto/release-git-lfs.md:25-56](), [Makefile:358-373](), [Makefile:378]()

## Release Process Overview

```mermaid
flowchart TD
    A["Prepare Release"] --> B["Create Release Branch"]
    B --> C["Update Changelog<br/>(script/changelog)"]
    C --> D["Update Version Numbers<br/>(script/update-version)"]
    D --> E["Create and Merge PR"]
    E --> F["Create GPG-Signed Tag"]
    F --> G["Push Tag to GitHub"]
    G --> H["Automated Build Process<br/>(GitHub Actions)"]
    
    H --> I["Download Release Assets"]
    I --> J["Create Draft Release<br/>(script/upload)"]
    J --> K["Finalize and Sign<br/>(script/upload --finalize)"]
    K --> L["Publish Release"]
    L --> M["Update Website and<br/>Package Repositories"]
```

Sources: [docs/howto/release-git-lfs.md:69-212](), [.github/workflows/release.yml:1-207]()

## Release Preparation

Before creating a release:

1. Ensure the Go version in the `git-lfs/build-dockers` repository is updated
2. Create a release branch:
   - For MAJOR/MINOR: branch from `main` as `release-next`
   - For PATCH: use existing `release-M.N` branch with cherry-picked fixes
3. Run `script/changelog` to generate CHANGELOG content
4. Run `script/update-version vM.N.P` to update version numbers
5. Create a PR with these changes and the `release` label
6. Merge the PR after review

Sources: [docs/howto/release-git-lfs.md:77-146]()

## Automated Build Process

The build process is triggered when a tag is pushed to GitHub:

```mermaid
flowchart TD
    A["git tag -s vM.N.P"] --> B["git push origin vM.N.P"]
    B --> C["GitHub Actions<br/>(.github/workflows/release.yml)"]
    
    C --> D1["build-windows job"]
    C --> D2["build-macos job"] 
    C --> D3["build-main job"]
    C --> D4["build-docker job"]
    C --> D5["build-docker-arm job"]
    
    D1 --> E1["Makefile:release-windows-stage-1<br/>Makefile:release-windows-stage-2<br/>Makefile:release-windows-stage-3"]
    D2 --> E2["Makefile:release-darwin"]
    D3 --> E3["Makefile:release"]
    D4 --> E4["docker/run_dockers.bsh"]
    D5 --> E5["docker/run_dockers.bsh --arch=arm64"]
    
    E1 --> F1["Windows binaries and installer"]
    E2 --> F2["macOS signed binaries"]
    E3 --> F3["Main platform binaries"]
    E4 --> F4["Linux RPM/DEB packages"]
    E5 --> F5["Linux ARM RPM/DEB packages"]
    
    F1 --> G["Upload artifacts"]
    F2 --> G
    F3 --> G
    F4 --> H["PackageCloud repository<br/>(script/packagecloud.rb)"]
    F5 --> H
```

Sources: [.github/workflows/release.yml:8-207](), [docs/howto/release-git-lfs.md:226-246]()

### Platform-Specific Build Details

#### Windows Build Process

Windows builds run in three stages:

1. **Stage 1**: Build Windows binaries (x64, x86, arm64)
   ```
   make GOOS=windows X=.exe GOARCH=amd64
   make GOOS=windows X=.exe GOARCH=386
   make GOOS=windows X=.exe GOARCH=arm64
   ```

2. **Stage 2**: Create Windows installer using InnoSetup
   ```
   iscc.exe script/windows-installer/inno-setup-git-lfs-installer.iss
   ```

3. **Stage 3**: Package all artifacts

Windows executables are signed using Azure Trusted Signing service.

Sources: [.github/workflows/release.yml:9-92](), [Makefile:448-513]()

#### macOS Build Process

The macOS process builds for both Intel and Apple Silicon:

1. Build binaries for amd64 and arm64
   ```
   make bin/releases/git-lfs-darwin-amd64-$(VERSION).zip
   make bin/releases/git-lfs-darwin-arm64-$(VERSION).zip
   ```

2. Sign binaries with Developer ID certificate using `codesign`
3. Notarize binaries with Apple

Sources: [.github/workflows/release.yml:97-131](), [Makefile:517-538]()

#### Linux Build Process

Linux packages are built using Docker containers:

1. The `run_dockers.bsh` script builds packages in containers for different distributions
2. Packages are uploaded to PackageCloud with `script/packagecloud.rb`
3. Separate jobs run for amd64 and arm64 architectures

Sources: [.github/workflows/release.yml:173-206](), [docker/run_dockers.bsh:1-108](), [script/packagecloud.rb:1-65]()

## Artifact Generation Details

```mermaid
flowchart TD
    A["Makefile:VERSION=$(shell git describe HEAD)"] --> B["Makefile:BUILD_TARGETS"]
    
    B --> C1["bin/git-lfs-darwin-amd64<br/>bin/git-lfs-darwin-arm64"]
    B --> C2["bin/git-lfs-linux-*<br/>(multiple architectures)"]
    B --> C3["bin/git-lfs-freebsd-*"]
    B --> C4["bin/git-lfs-windows-*.exe"]
    
    C1 --> D1["Makefile:RELEASE_TARGETS<br/>bin/releases/git-lfs-darwin-*-$(VERSION).zip"]
    C2 --> D2["Makefile:RELEASE_TARGETS<br/>bin/releases/git-lfs-linux-*-$(VERSION).tar.gz"]
    C3 --> D3["Makefile:RELEASE_TARGETS<br/>bin/releases/git-lfs-freebsd-*-$(VERSION).tar.gz"]
    C4 --> D4["Makefile:RELEASE_TARGETS<br/>bin/releases/git-lfs-windows-*-$(VERSION).zip"]
    
    D1 --> E["Makefile:release"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F["shasum -a 256 $(RELEASE_TARGETS)"]
```

Sources: [Makefile:1-45](), [Makefile:358-388]()

## Publishing the Release

After the automated build process completes:

1. Download the release assets from GitHub Actions artifacts
2. Run the upload script to create a draft release:
   ```
   script/upload --skip-verify vM.N.P
   ```
3. Finalize the release with GPG signatures for hash files:
   ```
   script/upload --finalize vM.N.P
   ```
4. Publish the release on GitHub
5. Close the milestone for the current release
6. Update the website configuration in `git-lfs/git-lfs.github.com`
7. If needed, update the Homebrew formula:
   ```
   brew bump-formula-pr --url https://github.com/git-lfs/git-lfs/releases/download/vM.N.P/git-lfs-vM.N.P.tar.gz --sha256 <SHA-256> git-lfs
   ```

Sources: [docs/howto/release-git-lfs.md:226-295](), [script/upload:325-370]()

## Special Release Types

### PATCH Releases

For PATCH releases:

1. Create or checkout the `release-M.N` branch
2. Cherry-pick specific commits from `main`:
   ```
   git cherry-pick -m1 <SHA-1>
   ```
3. Follow the standard release process from that branch

Sources: [docs/howto/release-git-lfs.md:297-339]()

### Security Releases

For security fixes:

1. Create a draft security advisory and request a CVE
2. Use a private fork to develop the fix
3. Create PRs for both `main` and the release branch
4. Publish the security advisory after the fix is ready
5. Follow the standard release process
6. Add a security banner to the Git LFS website
7. Create an announcement in the discussions forum

For embargoed security releases, additional steps are required to build privately before public release.

Sources: [docs/howto/release-git-lfs.md:341-413]()

## Verification

Releases are verified using cryptographic signatures:

1. The `script/upload --finalize` command adds GPG signatures to hash files
2. The resulting files (`sha256sums.asc` and `hashes.asc`) are published with the release
3. Users can verify downloads using:
   ```
   gpg -d sha256sums.asc | shasum -a 256 -c
   ```

Sources: [docs/howto/release-git-lfs.md:246-262](), [script/upload:285-309](), [README.md:57-77]()

## Key Tools in the Release Process

| Tool | Purpose |
|------|---------|
| `script/changelog` | Generate changelog entries from Git history |
| `script/update-version` | Update version numbers in various files |
| `make release` | Build all release artifacts |
| `docker/run_dockers.bsh` | Build Linux packages in Docker containers |
| `script/packagecloud.rb` | Upload packages to PackageCloud |
| `script/upload` | Create/update GitHub releases and upload assets |
| `.github/workflows/release.yml` | GitHub Actions workflow definition |

Sources: [docs/howto/release-git-lfs.md:82-596](), [.github/workflows/release.yml:1-207]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [lfshttp/cookies.go](lfshttp/cookies.go)

</details>



This document outlines the third-party dependencies used by Git LFS, their purposes, and how they integrate with different components of the system. For information about building Git LFS from source, see [Build System](#6.1).

## Overview

Git LFS uses Go modules for dependency management, with all dependencies and their versions specified in the `go.mod` file and verified via checksums in the `go.sum` file. The codebase has been designed to use dependencies in a modular way, isolating them to specific components where possible.

```mermaid
graph TD
    GoMod["go.mod"] -->|"Declares"| DirectDeps["Direct Dependencies"]
    GoMod -->|"Specifies"| GoVersion["Go Version (1.23+)"]
    GoSum["go.sum"] -->|"Verifies"| AllDeps["All Dependencies (Direct + Indirect)"]
    
    DirectDeps -->|"Used by"| GitLFSCode["Git LFS Codebase"]
    AllDeps -->|"Integrity Check"| BuildProcess["Build Process"]
```

Sources: [go.mod](), [go.sum]()

## Core Dependencies by Category

Git LFS dependencies are organized into functional categories based on their purpose within the system.

### Command Line Interface

| Dependency | Purpose | Usage in Git LFS |
|------------|---------|------------------|
| github.com/spf13/cobra | Command-line framework | Defining commands, flags, and CLI structure |
| github.com/mattn/go-isatty | Terminal detection | Determining if output should be formatted for terminal |
| github.com/olekukonko/ts | Terminal size detection | Formatting output to fit terminal dimensions |

### Git Integration

| Dependency | Purpose | Usage in Git LFS |
|------------|---------|------------------|
| github.com/git-lfs/gitobj/v2 | Git object handling | Reading and writing Git objects |
| github.com/git-lfs/pktline | Git protocol implementation | Communication with Git processes |
| github.com/git-lfs/wildmatch/v2 | Pattern matching | Processing .gitattributes patterns |

### HTTP and Authentication

| Dependency | Purpose | Usage in Git LFS |
|------------|---------|------------------|
| github.com/avast/retry-go | HTTP retry logic | Automatically retrying failed HTTP requests |
| github.com/dpotapov/go-spnego | SPNEGO auth protocol | Negotiate authentication with servers |
| github.com/git-lfs/go-netrc | .netrc parsing | Reading credentials from .netrc files |
| github.com/ssgelm/cookiejarparser | Cookie jar handling | Managing HTTP cookies for authentication |
| golang.org/x/net | Extended networking | Enhanced HTTP client capabilities |

### Utilities and Helpers

| Dependency | Purpose | Usage in Git LFS |
|------------|---------|------------------|
| github.com/jmhodges/clock | Clock abstraction | Time-based operations with testing support |
| github.com/leonelquinteros/gotext | Internationalization | Translating UI messages |
| github.com/pkg/errors | Error handling | Enhanced error context throughout codebase |
| github.com/rubyist/tracerx | Debugging | Trace logging in verbose mode |
| github.com/xeipuuv/gojsonschema | JSON validation | Validating API responses |
| golang.org/x/sync | Synchronization | Coordinating concurrent operations |
| golang.org/x/sys | System operations | Low-level OS interactions |

Sources: [go.mod:5-25]()

## Integration with Git LFS Architecture

The following diagram shows how key dependencies interact with major components of the Git LFS system:

```mermaid
graph TD
    subgraph "Command System"
        CLI["CLI Layer"] -->|"Uses"| Cobra["github.com/spf13/cobra"]
        CLI -->|"Terminal Detection"| Isatty["github.com/mattn/go-isatty"]
        CLI -->|"I18N Support"| Gotext["github.com/leonelquinteros/gotext"]
        CLI -->|"Commands API"| CommandsAPI["Commands API"]
    end
    
    subgraph "Git Integration Layer"
        GitAPI["Git API"] -->|"Object Handling"| GitObj["github.com/git-lfs/gitobj/v2"]
        GitAPI -->|"Protocol"| PktLine["github.com/git-lfs/pktline"]
        GitScanner["GitScanner"] -->|"Uses"| GitAPI
        GitScanner -->|"Pattern Matching"| Wildmatch["github.com/git-lfs/wildmatch/v2"]
    end
    
    subgraph "HTTP System"
        LFSAPI["LFS API Client"] -->|"HTTP Client"| HTTPClient["lfshttp.Client"]
        HTTPClient -->|"Cookie Handling"| CookieParser["github.com/ssgelm/cookiejarparser"]
        HTTPClient -->|"Auth"| Netrc["github.com/git-lfs/go-netrc"]
        HTTPClient -->|"SPNEGO"| Spnego["github.com/dpotapov/go-spnego"]
        HTTPClient -->|"Retries"| RetryGo["github.com/avast/retry-go"]
        HTTPClient -->|"Enhanced Network"| XNet["golang.org/x/net"]
    end
    
    subgraph "Transfer System"
        TransferQueue["TransferQueue"] -->|"Concurrent Ops"| XSync["golang.org/x/sync"]
        TransferQueue -->|"HTTP API"| LFSAPI
        TransferQueue -->|"Errors"| Errors["github.com/pkg/errors"]
    end
    
    CommandsAPI --> GitScanner
    CommandsAPI --> TransferQueue
```

Sources: [go.mod]()

## HTTP Client Dependencies in Detail

The HTTP client is a key component with several dependencies. This diagram shows how these dependencies are integrated:

```mermaid
graph TD
    HTTPClient["lfshttp.Client"] -->|"Cookie Support"| CookieHandler["Cookie Handler"]
    HTTPClient -->|"Authentication"| CredHandler["Credential Handler"]
    HTTPClient -->|"Resilience"| RetryHandler["Retry Handler"]
    
    CookieHandler -->|"Parse Cookie Files"| CookieParser["github.com/ssgelm/cookiejarparser"]
    CredHandler -->|"Read .netrc"| Netrc["github.com/git-lfs/go-netrc"]
    CredHandler -->|"Negotiate Auth"| SPNEGO["github.com/dpotapov/go-spnego"]
    RetryHandler -->|"Automatic Retries"| RetryGo["github.com/avast/retry-go"]
    
    subgraph "Cookie Processing"
        CookieParser -->|"Used in"| GetCookieJar["getCookieJarForHost()"]
        GetCookieJar -->|"Called by"| DoWithAuth["DoWithAuth()"]
    end
```

Sources: [lfshttp/cookies.go:1-26]()

## Example: Cookie Jar Integration

The following code example illustrates how Git LFS uses the `cookiejarparser` dependency to handle cookies in HTTP requests:

```go
// From lfshttp/cookies.go
func getCookieJarForHost(c *Client, host string) (http.CookieJar, error) {
    cookieFile, _ := c.uc.Get("http", fmt.Sprintf("https://%v", host), "cookieFile")

    cookieFilePath, err := tools.ExpandPath(cookieFile, false)
    if err != nil {
        return nil, err
    }

    return cookiejarparser.LoadCookieJarFile(cookieFilePath)
}
```

This function loads a cookie jar file for a specific host, enabling Git LFS to maintain authentication state across HTTP requests.

Sources: [lfshttp/cookies.go:17-26]()

## Direct vs. Indirect Dependencies

Git LFS distinguishes between direct dependencies (explicitly imported in code) and indirect dependencies (required by direct dependencies but not directly used):

```mermaid
graph TD
    GitLFS["Git LFS"] -->|"Direct Dependencies"| DirectDeps["Direct Dependencies"]
    DirectDeps -->|"Indirect Dependencies"| IndirectDeps["Indirect Dependencies"]
    
    subgraph "Direct Dependencies Examples"
        DirectDeps --> Cobra["github.com/spf13/cobra"]
        DirectDeps --> GitObj["github.com/git-lfs/gitobj/v2"]
        DirectDeps --> RetryGo["github.com/avast/retry-go"]
    end
    
    subgraph "Indirect Dependencies Examples"
        IndirectDeps --> Pflag["github.com/spf13/pflag"]
        IndirectDeps --> Mousetrap["github.com/inconshreveable/mousetrap"]
        IndirectDeps --> SSPI["github.com/alexbrainman/sspi"]
    end
```

Sources: [go.mod:5-25](), [go.mod:27-44]()

## Development and Testing Dependencies

Some dependencies are primarily used during development and testing:

| Dependency | Purpose |
|------------|---------|
| github.com/stretchr/testify | Testing framework for assertions and mocks |
| github.com/jmhodges/clock | Clock abstraction to facilitate time-based testing |

## Dependency Management Practices

Git LFS follows these practices for dependency management:

1. Direct dependencies are explicitly listed in `go.mod` with specific versions
2. Indirect dependencies are tracked but not directly managed
3. Dependencies are updated periodically for security and bug fixes
4. Breaking changes in dependencies might require code changes in Git LFS

```mermaid
graph LR
    GitLFS["Git LFS"] -->|"Depends On"| Cobra["github.com/spf13/cobra v1.7.0"]
    Cobra -->|"Depends On"| Pflag["github.com/spf13/pflag v1.0.5"]
    
    GitLFS -->|"Depends On"| GitObj["github.com/git-lfs/gitobj/v2 v2.1.1"]
    
    UpdateProcess["Dependency Update Process"] -->|"Updates"| GoMod["go.mod"]
    SecurityPatches["Security Patches"] -->|"Trigger"| UpdateProcess
```

Sources: [go.mod]()

## Conclusion

Git LFS's dependency model balances functionality with maintainability, using well-established libraries where appropriate while minimizing unnecessary dependencies. Understanding these dependencies is important for contributors who want to modify or extend Git LFS functionality.

For information about building Git LFS from source, including dependency resolution during the build process, see [Build System](#6.1).