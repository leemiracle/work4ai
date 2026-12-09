<!-- source: DeepWiki mcp.deepwiki.com · repo pachyderm/pachyderm · page 1 Pachyderm Overview · fetched 2026-11-28 -->

# Pachyderm Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/client/pfs.go](src/client/pfs.go)
- [src/client/pps.go](src/client/pps.go)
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



Pachyderm is a container-based data processing platform that provides versioned data storage and automated data pipelines built on Kubernetes. It combines features of data versioning similar to Git with containerized data processing to enable reproducible data science and machine learning workflows.

This document provides an overview of Pachyderm's architecture, core components, and key concepts. For detailed information about specific components, please refer to their respective wiki pages: [Pachyderm File System (PFS)](#3), [Pipeline Processing System (PPS)](#4), [Authentication and Authorization](#5), and [Deployment and Configuration](#6).

## Architecture Overview

Pachyderm consists of several core components that work together to provide data versioning, processing, and lineage tracking capabilities.

```mermaid
graph TD
    subgraph "Client Tools"
        pachctl["pachctl CLI"]
        client["Pachyderm Client Library"]
        S3Client["S3 Client"]
    end

    subgraph "Core Services"
        pachd["pachd Server"]
        
        subgraph "Control Plane"
            PFS["PFS (File System)"]
            PPS["PPS (Pipeline System)"]
            Auth["Auth Service"]
            Transaction["Transaction Service"]
        end
        
        subgraph "Data Plane"
            Workers["Worker Pods"]
        end
    end
    
    subgraph "Storage"
        PostgreSQL[(PostgreSQL)]
        ObjectStorage[("Object Storage")]
    end
    
    subgraph "Infrastructure"
        Kubernetes["Kubernetes"]
    end
    
    pachctl -->|"API Requests"| pachd
    client -->|"API Requests"| pachd
    S3Client -->|"S3 API"| pachd
    
    pachd --> PFS
    pachd --> PPS
    pachd --> Auth
    pachd --> Transaction
    
    PFS -->|"Metadata"| PostgreSQL
    PFS -->|"Data"| ObjectStorage
    
    PPS -->|"Creates"| Workers
    Workers -->|"Process"| ObjectStorage
    
    Kubernetes -->|"Orchestrates"| pachd
    Kubernetes -->|"Schedules"| Workers
```

Sources: [src/server/pachyderm_test.go:1-130](), [src/server/pfs/server/api_server.go:1-50](), [src/server/pps/server/api_server.go:1-130](), [README.md:1-57]()

The architecture consists of:

1. **Client Tools**: Applications interact with Pachyderm using the CLI (`pachctl`), client libraries, or S3-compatible API
2. **pachd Server**: The primary daemon that serves all Pachyderm APIs
3. **Control Plane**: Services managing the file system, pipelines, auth, and transactions
4. **Data Plane**: Worker pods that execute user code to process data
5. **Storage Layer**: Uses PostgreSQL for metadata and object storage for data
6. **Infrastructure**: Runs on Kubernetes for container orchestration

## Core Components

### Pachyderm File System (PFS)

PFS is the data versioning layer of Pachyderm that provides Git-like semantics for large datasets. It enables immutable, versioned data storage with concepts like repositories, commits, and branches.

```mermaid
graph TD
    Project["Project"] -->|"Contains"| Repo["Repository"]
    Repo -->|"Contains"| Commit["Commit"]
    Repo -->|"References"| Branch["Branch"]
    Branch -->|"Points to"| Commit
    Commit -->|"Parent of"| Commit
    Commit -->|"Contains"| File["File"]
    Commit -->|"Has"| Provenance["Provenance"]
    
    subgraph "Storage Details"
        File -->|"Stored as"| FileSet["FileSet"]
        FileSet -->|"Uses"| ContentAddressable["Content-Addressable Storage"]
        ContentAddressable -->|"Stored in"| ObjectStorage["Object Storage"]
    end
```

Sources: [src/server/pfs/server/api_server.go:126-368](), [src/client/pfs.go:14-90](), [src/server/pfs/pretty/pretty.go:20-103]()

Key PFS concepts:

- **Project**: Top-level organizational unit (added in v2.5.0)
- **Repository**: Collection of versioned files and directories
- **Commit**: Immutable snapshot of files at a specific point in time
- **Branch**: Pointer to a specific commit
- **File**: Any piece of data stored in a repository
- **Provenance**: Tracks the lineage of data across commits

### Pipeline Processing System (PPS)

PPS is Pachyderm's data transformation engine that processes data from PFS repositories through containerized workloads.

```mermaid
graph TD
    subgraph "PPS Control"
        Pipeline["Pipeline"] -->|"Contains"| Transform["Transform"]
        Pipeline -->|"Specifies"| Input["Input"]
        Pipeline -->|"Creates"| Job["Job"]
    end
    
    subgraph "Execution"
        Job -->|"Processes"| Datum["Datum"]
        Job -->|"Creates"| OutputCommit["Output Commit"]
        Datum -->|"Processed by"| Worker["Worker Pod"]
    end
    
    subgraph "Workers"
        Worker -->|"Contains"| UserContainer["User Container"]
        Worker -->|"Contains"| SidecarContainer["Sidecar Container"]
    end
    
    Input -->|"References"| PFSRepo["PFS Repository"]
    OutputCommit -->|"Written to"| OutputRepo["Output Repository"]
```

Sources: [src/server/pps/server/api_server.go:73-440](), [src/client/pps.go:18-252](), [src/server/pps/pretty/pretty.go:25-190]()

Key PPS concepts:

- **Pipeline**: Specification for data processing, including input data, transformation code, and parameters
- **Job**: Instance of a pipeline executing on a specific commit
- **Datum**: Atomic unit of work processed independently (can be a single file or group of files)
- **Worker**: Kubernetes pod that executes pipeline code
- **Transform**: User code that processes data (Docker image and commands)

### Projects

Projects are Pachyderm's top-level organizational units, introduced in version 2.5.0. They help organize repositories and pipelines into logical groups.

```mermaid
graph TD
    Project["Project"] -->|"Contains"| Repo["Repository"]
    Project -->|"Contains"| Pipeline["Pipeline"]
    User["User"] -->|"Has permissions on"| Project
    Repo -->|"Input to"| Pipeline
    Pipeline -->|"Output to"| Repo
```

Sources: [CHANGELOG.md:24-71](), [src/server/pfs/server/val_server.go:20-50]()

### Auth and Permissions

Pachyderm's authentication and authorization system controls access to resources with a role-based access control (RBAC) model.

```mermaid
graph TD
    User["User"] -->|"Has"| Role["Role"]
    Role -->|"Has"| Permission["Permission"]
    Permission -->|"Controls access to"| Resource["Resource"]
    
    subgraph "Resources"
        Project["Project"]
        Repo["Repository"]
        Pipeline["Pipeline"]
    end
    
    Resource -->|"Includes"| Project
    Resource -->|"Includes"| Repo
    Resource -->|"Includes"| Pipeline
```

Sources: [src/server/pps/server/api_server.go:330-422](), [src/server/pfs/server/val_server.go:20-155]()

## Data Flow and Workflow

The following diagram illustrates how data flows through a typical Pachyderm workflow:

```mermaid
sequenceDiagram
    participant Client as Client
    participant PFS as Pachyderm File System
    participant PPS as Pipeline Processing System
    participant Worker as Worker Pods
    
    Client->>PFS: Create Repo
    Client->>PFS: Start Commit
    Client->>PFS: Put File
    Client->>PFS: Finish Commit
    
    PFS->>PPS: Trigger Pipeline (data driven)
    PPS->>Worker: Create Worker Pods
    Worker->>PFS: Read Input Data
    Worker->>Worker: Process Data
    Worker->>PFS: Write Output to Commit
    PPS->>PFS: Finish Output Commit
    
    Client->>PFS: Read Results
```

Sources: [src/server/pachyderm_test.go:143-295](), [src/server/pps/server/api_server.go:108-250]()

## Key Concepts and Operations

### Core Lifecycle

Pachyderm's typical workflow involves:

1. **Data Ingestion**: Creating repos and commits to store data
2. **Pipeline Definition**: Creating pipelines that specify how to process data
3. **Processing**: Automatic or manual triggering of jobs to process data
4. **Results**: Accessing processed data from output repos

### Data Processing Model

Pachyderm's processing model has several unique characteristics:

1. **Data-Driven Pipelines**: Pipelines automatically trigger when input data changes
2. **Parallelization**: Data is processed in parallel across multiple workers
3. **Containerization**: User code runs in containers, ensuring reproducibility
4. **Incremental Processing**: Only process new or changed data (datums)

### Client Interaction

Users interact with Pachyderm primarily through:

1. **pachctl CLI**: Command-line interface for all operations
2. **Client Libraries**: Programmatic access in Go, Python, etc.
3. **HTTP/gRPC API**: Direct API access
4. **S3 Gateway**: S3-compatible interface for data access

## Repository Structure

The following table shows the main packages in the Pachyderm codebase:

| Package | Description |
|---------|-------------|
| `src/pfs` | Pachyderm File System protocol definitions |
| `src/pps` | Pipeline Processing System protocol definitions |
| `src/auth` | Authentication and authorization system |
| `src/internal/client` | Client library implementation |
| `src/server/pfs` | PFS server implementation |
| `src/server/pps` | PPS server implementation |
| `src/server/transaction` | Transaction system implementation |

Sources: [src/client/pfs.go:1-100](), [src/client/pps.go:1-100](), [src/server/pfs/server/api_server.go:1-50](), [src/server/pps/server/api_server.go:1-50]()

## Conclusion

Pachyderm provides a comprehensive platform for data versioning and processing, built on Kubernetes. Its core components (PFS, PPS, Projects, Auth) work together to enable reproducible, scalable data workflows.

By combining Git-like data versioning with containerized processing, Pachyderm enables data scientists and engineers to create reproducible, scalable data pipelines while maintaining complete data lineage.

---

