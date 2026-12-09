<!-- source: DeepWiki mcp.deepwiki.com · repo pachyderm/pachyderm · page 3 Pachyderm File System (PFS) · fetched 2026-11-28 -->

# Pachyderm File System (PFS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/pfs.go](src/client/pfs.go)
- [src/client/pps.go](src/client/pps.go)
- [src/pfs/pfs.pb.go](src/pfs/pfs.pb.go)
- [src/pfs/pfs.proto](src/pfs/pfs.proto)
- [src/server/pachyderm_test.go](src/server/pachyderm_test.go)
- [src/server/pfs/cmds/cmds.go](src/server/pfs/cmds/cmds.go)
- [src/server/pfs/pretty/pretty.go](src/server/pfs/pretty/pretty.go)
- [src/server/pfs/server/api_server.go](src/server/pfs/server/api_server.go)
- [src/server/pfs/server/testing/server_test.go](src/server/pfs/server/testing/server_test.go)
- [src/server/pfs/server/val_server.go](src/server/pfs/server/val_server.go)
- [src/server/pps/cmds/cmds.go](src/server/pps/cmds/cmds.go)
- [src/server/pps/pretty/pretty.go](src/server/pps/pretty/pretty.go)
- [src/server/pps/server/api_server.go](src/server/pps/server/api_server.go)

</details>



The Pachyderm File System (PFS) is the versioned data storage layer of the Pachyderm platform. It provides Git-like versioning semantics for large-scale data, allowing users to track changes, branch data, and maintain provenance while working with any file type or size. PFS forms the foundation for Pachyderm's data processing capabilities.

For information about processing data stored in PFS, see [Pipeline Processing System (PPS)](#4). For details on how authentication and authorization are applied to PFS resources, see [Authentication and Authorization](#5).

## Architecture Overview

PFS is built as a distributed system with a client-server architecture. The core components include:

```mermaid
graph TD
    Client["Client API"]
    PFSServer["PFS API Server"]
    Storage["Storage Server"]
    PostgreSQL[(PostgreSQL DB)]
    ObjectStorage[("Object Storage\n(S3, GCS, etc.)")]
    
    Client -->|"gRPC Requests"| PFSServer
    PFSServer -->|"Stores Metadata"| PostgreSQL
    PFSServer -->|"Delegates Storage Operations"| Storage
    Storage -->|"Stores File Data"| ObjectStorage
    
    subgraph "PFS Components"
        PFSServer
        Storage
    end
```

**Key Components:**

1. **Client API**: Provides programmatic access to PFS operations
2. **PFS API Server**: Implements the PFS gRPC interface, validates requests, and manages transactions
3. **Storage Server**: Handles the actual data storage and retrieval operations
4. **PostgreSQL DB**: Stores metadata about repos, commits, branches, and files
5. **Object Storage**: Stores the actual file content (can be S3, GCS, Azure Blob, or local storage)

Sources: [src/server/pfs/server/api_server.go:37-77](). [src/client/pfs.go:13-16]().

## Core Data Model

PFS organizes data in a hierarchical structure with several key concepts:

```mermaid
graph TD
    Project["Project"]
    Repo["Repository"]
    Branch["Branch"]
    Commit["Commit"]
    File["File"]
    
    Project -->|"contains"| Repo
    Repo -->|"contains"| Branch
    Branch -->|"points to"| Commit
    Commit -->|"parent of"| Commit
    Commit -->|"contains"| File
    
    subgraph "Data Hierarchy"
        Project
        Repo
        Branch
        Commit
        File
    end
```

**Key Concepts:**

1. **Project**: Top-level organizational unit containing repositories
2. **Repository (Repo)**: Container for versioned data, similar to a Git repository
3. **Branch**: Named reference to a specific commit
4. **Commit**: Immutable snapshot of data at a point in time
5. **File**: Individual data object stored within a commit

Sources: [src/pfs/pfs.proto:20-63](). [src/server/pfs/pretty/pretty.go:26-39]().

### Projects

Projects are the top-level organizational unit in Pachyderm. Each project can contain multiple repositories and provides a way to group related data.

### Repositories

Repositories (repos) are the fundamental storage unit in PFS. They're similar to Git repositories but designed for data instead of code. Each repo exists within a project (by default, the "default" project).

Repos can have several types:
- **User repos**: Standard repositories created by users (default type)
- **Spec repos**: System repositories containing pipeline specifications
- **Meta repos**: System repositories containing metadata

Sources: [src/pfs/pfs.proto:20-24](). [src/server/pfs/cmds/cmds.go:83-89]().

### Commits

Commits represent immutable snapshots of data at a point in time. Creating a commit is a multi-step process:

1. Start a commit with `StartCommit`
2. Write data to the commit using `PutFile`
3. Finalize the commit with `FinishCommit`

Once a commit is finished, it becomes immutable, and its data is guaranteed to be durable. Commits support a hierarchical structure with parent-child relationships.

```mermaid
sequenceDiagram
    participant Client
    participant PFS
    participant Storage
    
    Client->>PFS: StartCommit(repo, branch)
    PFS->>Client: commitID
    
    Client->>PFS: PutFile(commitID, "file1", data)
    PFS->>Storage: Store file data
    
    Client->>PFS: PutFile(commitID, "file2", data)
    PFS->>Storage: Store file data
    
    Client->>PFS: FinishCommit(commitID)
    PFS->>Storage: Finalize storage
    PFS->>Client: Success
```

Sources: [src/server/pfs/cmds/cmds.go:356-370](). [src/client/pfs.go:218-243]().

### Branches

Branches are references to specific commits, similar to Git branches. They provide a way to build linear chains of commits and create more intuitive access patterns. When a commit is started on a branch, the previous head of the branch is used as the parent of the commit.

Sources: [src/pfs/pfs.proto:41-44](). [src/server/pfs/cmds/cmds.go:383-433]().

### Files

Files are the actual data objects stored in PFS. Unlike many traditional file systems, PFS is optimized for append operations and can handle files of any type or size. Files are immutable once their containing commit is finished.

Sources: [src/pfs/pfs.proto:59-63]().

## Commit Lifecycle

The commit lifecycle in PFS involves several states and operations:

```mermaid
stateDiagram-v2
    [*] --> STARTED: StartCommit
    STARTED --> STARTED: PutFile/DeleteFile
    STARTED --> FINISHING: FinishCommit
    FINISHING --> FINISHED: Background Processing
    FINISHED --> [*]
    
    note right of STARTED
        Files can be added or deleted
        Data is not yet durable
    end note
    
    note right of FINISHING
        System is finalizing storage
        No more modifications allowed
    end note
    
    note right of FINISHED
        Data is immutable
        Guaranteed durable
    end note
```

Sources: [src/pfs/pfs.proto:134-144](). [src/server/pfs/server/api_server.go:278-299]().

## Provenance and Data Lineage

PFS tracks the relationships between commits across repositories through provenance. This creates a directed acyclic graph (DAG) that captures data lineage.

```mermaid
graph LR
    A["Input Repo\nCommit A"] -->|"provenance"| C["Output Repo\nCommit C"]
    B["Input Repo\nCommit B"] -->|"provenance"| C
    
    C -->|"subvenance"| A
    C -->|"subvenance"| B
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Types of Provenance:**
- **Direct Provenance**: Immediate inputs to a commit
- **Provenance**: Transitive closure of all inputs
- **Subvenance**: Reverse relationship (outputs depending on this commit)

Provenance is particularly important for pipeline processing, where output commits have provenance relationships with their input commits, forming a complete history of how data was transformed.

Sources: [src/pfs/pfs.proto:102-108](). [src/server/pps/api_server.go:664-695]().

## Commit Sets

Commit sets are collections of related commits across repositories. They typically represent the inputs and outputs of a particular job or operation, allowing Pachyderm to track related commits as a single atomic unit.

```mermaid
graph TD
    CS["CommitSet ID: abc123"]
    
    IR1["Input Repo 1\nCommit X"]
    IR2["Input Repo 2\nCommit Y"]
    OR["Output Repo\nCommit Z"]
    
    CS -->|"contains"| IR1
    CS -->|"contains"| IR2
    CS -->|"contains"| OR
    
    IR1 -->|"provenance"| OR
    IR2 -->|"provenance"| OR
```

Sources: [src/server/pfs/server/api_server.go:367-382](). [src/pfs/pfs.proto:376-384]().

## Storage Implementation

PFS uses a content-addressable storage system for file data, providing efficient storage and deduplication. The implementation involves several layers:

```mermaid
graph TD
    PFS["PFS API"]
    CS["Commit Store"]
    FS["FileSet Service"]
    CAS["Content Addressable Storage"]
    OS[("Object Storage")]
    
    PFS -->|"writes/reads"| CS
    CS -->|"manages"| FS
    FS -->|"stores in"| CAS
    CAS -->|"persists to"| OS
    
    subgraph "Storage Layers"
        CS
        FS
        CAS
    end
```

Files are broken into chunks and stored based on their content hash, allowing for efficient storage and deduplication across commits and repositories.

Sources: [src/server/pfs/server/api_server.go:50-76]().

## API Operations

PFS provides a comprehensive set of operations for managing data:

### Repository Operations
- **CreateRepo**: Create a new repository
- **InspectRepo**: Get information about a repository
- **ListRepo**: List all repositories
- **DeleteRepo**: Delete a repository

### Commit Operations
- **StartCommit**: Begin a new commit
- **FinishCommit**: Complete a commit, making it immutable
- **InspectCommit**: Get information about a commit
- **ListCommit**: List commits in a repository
- **SquashCommit**: Combine multiple commits
- **DropCommit**: Delete a commit

### File Operations
- **PutFile**: Write data to a file in a commit
- **GetFile**: Read data from a file
- **InspectFile**: Get information about a file
- **ListFile**: List files in a commit
- **GlobFile**: Find files matching a pattern
- **WalkFile**: Traverse the file hierarchy

### Branch Operations
- **CreateBranch**: Create a new branch pointing to a commit
- **InspectBranch**: Get information about a branch
- **ListBranch**: List branches in a repository
- **DeleteBranch**: Delete a branch

Sources: [src/client/pfs.go:97-157](). [src/client/pfs.go:218-327](). [src/server/pfs/server/api_server.go:126-145]().

## Authorization Model

PFS integrates with Pachyderm's authorization system to control access to repositories and their contents. The main permissions include:

| Permission | Description |
|------------|-------------|
| REPO_READ  | Allows reading from a repository |
| REPO_WRITE | Allows writing to a repository |
| REPO_DELETE | Allows deleting a repository |
| REPO_INSPECT_FILE | Allows viewing file metadata |
| REPO_LIST_FILE | Allows listing files in a repository |

Sources: [src/server/pfs/server/val_server.go:39-53](). [src/server/pfs/server/val_server.go:56-96]().

## Integration with Other Components

PFS is tightly integrated with other Pachyderm components:

1. **Pipeline Processing System (PPS)**: Uses PFS for input and output data
2. **Transactions**: Supports atomic operations across multiple PFS calls
3. **S3 Gateway**: Provides S3-compatible access to PFS data
4. **FUSE**: Allows mounting PFS as a local filesystem

Sources: [src/server/pachyderm_test.go:143-202](). [src/server/pfs/server/api_server.go:131-236]().

## Common Use Patterns

### Creating and Using a Repository

```mermaid
sequenceDiagram
    participant Client
    participant PFS
    
    Client->>PFS: CreateRepo("project", "mydata")
    PFS->>Client: Success
    
    Client->>PFS: StartCommit("project", "mydata", "master")
    PFS->>Client: commitID
    
    Client->>PFS: PutFile(commitID, "file1.csv", data)
    PFS->>Client: Success
    
    Client->>PFS: FinishCommit(commitID)
    PFS->>Client: Success
    
    Client->>PFS: GetFile("project", "mydata", "master", "file1.csv")
    PFS->>Client: file data
```

### Creating a Branch with Provenance

```mermaid
sequenceDiagram
    participant Client
    participant PFS
    
    Client->>PFS: CreateBranch("project", "output", "master", "", "", [provBranches])
    PFS->>Client: Success
    
    Note over Client,PFS: PFS automatically creates commits<br>on "output" when commits on<br>provenance branches are created
```

Sources: [src/server/pachyderm_test.go:125-141]().

## Performance Considerations

When working with PFS, consider the following performance characteristics:

1. **Put operations**: PFS is optimized for append operations
2. **Large files**: PFS can efficiently handle large files by chunking
3. **Many small files**: Consider using a tar stream to add many small files at once

Sources: [src/server/pachyderm_test.go:513-574]().

## Conclusion

The Pachyderm File System (PFS) provides a robust, versioned storage layer for data with Git-like semantics but designed for large-scale data processing. It forms the foundation of Pachyderm's data processing capabilities and integrates tightly with the Pipeline Processing System (PPS) to enable end-to-end data workflows.

---

