<!-- source: DeepWiki mcp.deepwiki.com · repo pachyderm/pachyderm · page 2 Core Components · fetched 2026-11-28 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/client.go](src/client/client.go)
- [src/client/pfs.go](src/client/pfs.go)
- [src/client/portforwarder.go](src/client/portforwarder.go)
- [src/client/pps.go](src/client/pps.go)
- [src/internal/cmdutil/env.go](src/internal/cmdutil/env.go)
- [src/internal/pachd/preflight.go](src/internal/pachd/preflight.go)
- [src/server/cmd/pachctl/cmd/cmd.go](src/server/cmd/pachctl/cmd/cmd.go)
- [src/server/cmd/pachctl/main.go](src/server/cmd/pachctl/main.go)
- [src/server/cmd/pachd/main.go](src/server/cmd/pachd/main.go)
- [src/server/cmd/worker/main.go](src/server/cmd/worker/main.go)
- [src/server/pachyderm_test.go](src/server/pachyderm_test.go)
- [src/server/pfs/cmds/cmds.go](src/server/pfs/cmds/cmds.go)
- [src/server/pfs/pretty/pretty.go](src/server/pfs/pretty/pretty.go)
- [src/server/pfs/server/api_server.go](src/server/pfs/server/api_server.go)
- [src/server/pfs/server/server.go](src/server/pfs/server/server.go)
- [src/server/pfs/server/testing/server_test.go](src/server/pfs/server/testing/server_test.go)
- [src/server/pfs/server/val_server.go](src/server/pfs/server/val_server.go)
- [src/server/pps/cmds/cmds.go](src/server/pps/cmds/cmds.go)
- [src/server/pps/pretty/pretty.go](src/server/pps/pretty/pretty.go)
- [src/server/pps/server/api_server.go](src/server/pps/server/api_server.go)
- [src/server/pps/server/server.go](src/server/pps/server/server.go)
- [src/server/pps/server/worker_rc.go](src/server/pps/server/worker_rc.go)

</details>



This document provides a comprehensive overview of the main components that comprise the Pachyderm system. It explains the core architectural building blocks, their responsibilities, and how they interact with each other. For a high-level introduction to Pachyderm, see [Pachyderm Overview](#1).

## System Architecture

Pachyderm follows a microservice architecture built on Kubernetes. The main components work together to provide versioned data storage, processing pipelines, and authentication.

```mermaid
graph TD
    subgraph "Client Layer"
        pachctl["pachctl CLI"]
        client["Client Libraries"]
    end

    subgraph "Control Plane"
        pachd["pachd Server"]
        pachd -->|hosts| pfs["PFS Service"]
        pachd -->|hosts| pps["PPS Service"]
        pachd -->|hosts| auth["Auth Service"]
        pachd -->|hosts| txn["Transaction Service"]
    end

    subgraph "Data Plane"
        pps -->|creates| worker["Worker Pods"]
        worker -->|process| data["Data"]
    end

    subgraph "Storage Layer"
        pfs -->|stores metadata| postgres[(PostgreSQL)]
        pfs -->|stores data| objstore[(Object Storage)]
    end

    pachctl -->|makes requests to| pachd
    client -->|makes requests to| pachd
```

Sources: [src/server/cmd/pachd/main.go:45-96](), [src/server/pfs/server/api_server.go:37-77](), [src/server/pps/server/api_server.go:107-134]()

## pachd Server

The pachd (Pachyderm daemon) server is the central component that provides access to all Pachyderm services. It runs in a Kubernetes pod and hosts multiple services including PFS, PPS, Auth, and Transaction services.

### Modes of Operation

The pachd server can run in different modes to support various deployment scenarios:

| Mode | Description |
|------|-------------|
| `full` | Default mode that includes all services |
| `enterprise` | Runs the Enterprise Server for license management |
| `sidecar` | Runs only PFS, Auth, and a minimal version of PPS |
| `paused` | Runs all APIs except PFS and PPS; used for database backups |

```mermaid
flowchart LR
    client["Client Request"]
    pachd["pachd Server"]
    
    client --> pachd
    
    subgraph "pachd Services"
        pfs["PFS API Server"]
        pps["PPS API Server"]
        auth["Auth API Server"]
        transaction["Transaction API Server"]
        admin["Admin API Server"]
    end
    
    pachd --> pfs
    pachd --> pps
    pachd --> auth
    pachd --> transaction
    pachd --> admin
```

Sources: [src/server/cmd/pachd/main.go:45-96](), [src/client/client.go:100-151]()

## Pachyderm File System (PFS)

PFS is a versioned file system that provides Git-like semantics. It manages repositories, commits, branches, and files.

### Key Components

- **Repository**: The top-level data storage unit, similar to a Git repository
- **Commit**: An immutable snapshot of data in a repository
- **Branch**: A pointer to a specific commit, often used to create data lineage
- **File**: A data object stored within a commit

```mermaid
graph TD
    subgraph "PFS Data Model"
        project["Project"]
        repo["Repository"]
        branch["Branch"]
        commit["Commit"]
        file["File"]
        
        project -->|contains| repo
        repo -->|contains| branch
        repo -->|contains| commit
        branch -->|points to| commit
        commit -->|parent of| commit
        commit -->|contains| file
    end
    
    subgraph "PFS API Server"
        apiServer["apiServer"]
        commitStore["commitStore"]
        filesetCache["filesetCache"]
    end
    
    apiServer -->|uses| commitStore
    apiServer -->|uses| filesetCache
    apiServer -->|manages| project
```

Sources: [src/server/pfs/server/api_server.go:37-77](), [src/client/pfs.go:13-76]()

## Pipeline Processing System (PPS)

PPS manages data processing pipelines. It creates and schedules jobs, monitors their execution, and updates the output repositories.

### Key Components

- **Pipeline**: A specification for processing data, including input/output repos and transformation code
- **Job**: A specific execution of a pipeline for a given set of input commits
- **Datum**: The smallest unit of parallelism; a subset of input data processed independently

```mermaid
graph TD
    subgraph "PPS Control Plane"
        apiServer["PPS API Server"]
        pipelineManager["Pipeline Manager"]
        jobManager["Job Manager"]
    end
    
    subgraph "PPS Data Plane"
        pipeline["Pipeline"]
        job["Job"]
        datum["Datum"]
        worker["Worker Pod"]
    end
    
    apiServer -->|creates| pipeline
    apiServer -->|creates| job
    job -->|divided into| datum
    worker -->|processes| datum
    
    pipelineManager -->|manages lifecycle of| pipeline
    jobManager -->|tracks state of| job
```

Sources: [src/server/pps/server/api_server.go:107-134](), [src/client/pps.go:18-77]()

## Worker System

Workers are specialized pods that execute the data processing code. They are created by PPS for each pipeline or job.

### Worker Components

- **User Container**: Runs the user-defined transformation code
- **Sidecar Container**: Manages data access and communicates with pachd

```mermaid
graph TD
    subgraph "Worker Pod"
        userContainer["User Container"]
        sidecarContainer["Sidecar Container"]
        
        userContainer -->|processes| data
        sidecarContainer -->|manages| data
        sidecarContainer -->|communicates with| pachd
    end
    
    subgraph "Volumes"
        inputVolume["Input Volume (/pfs/input)"]
        outputVolume["Output Volume (/pfs/out)"]
    end
    
    userContainer -->|reads from| inputVolume
    userContainer -->|writes to| outputVolume
    sidecarContainer -->|mounts| inputVolume
    sidecarContainer -->|mounts| outputVolume
```

Sources: [src/server/cmd/worker/main.go:38-61](), [src/server/pps/server/worker_rc.go:28-94]()

## Authentication and Authorization

Pachyderm includes a comprehensive auth system that controls access to repositories, pipelines, and other resources.

```mermaid
graph TD
    request["Client Request"]
    interceptor["Auth Interceptor"]
    serviceAPI["Service API"]
    
    request -->|passes through| interceptor
    interceptor -->|checks auth| serviceAPI
    
    subgraph "Auth System"
        roleBinding["Role Binding"]
        permission["Permission"]
        resource["Protected Resource"]
    end
    
    interceptor -->|verifies| roleBinding
    roleBinding -->|grants| permission
    permission -->|to access| resource
```

Sources: [src/server/pps/server/api_server.go:329-422]()

## Transaction System

The transaction system allows multiple operations to be executed atomically across different Pachyderm subsystems.

```mermaid
graph TD
    client["Client"]
    txnAPI["Transaction API"]
    txnManager["Transaction Manager"]
    
    client -->|starts| txnAPI
    txnAPI -->|creates| txnManager
    
    subgraph "Transaction Execution"
        txnManager -->|executes| pfsOp["PFS Operation"]
        txnManager -->|executes| ppsOp["PPS Operation"]
        txnManager -->|executes| authOp["Auth Operation"]
    end
    
    txnManager -->|commits or aborts| transaction
```

Sources: [src/client/client.go:100-151]()

## Client Interfaces

Pachyderm provides two main interfaces for interacting with the system:

### pachctl CLI

The command-line interface for Pachyderm, allowing users to manage repositories, pipelines, and other resources.

```mermaid
graph LR
    user["User"]
    pachctl["pachctl CLI"]
    client["API Client"]
    pachd["pachd Server"]
    
    user -->|uses| pachctl
    pachctl -->|uses| client
    client -->|sends requests to| pachd
    
    subgraph "pachctl Commands"
        createRepo["create repo"]
        putFile["put file"]
        createPipeline["create pipeline"]
        listJob["list job"]
    end
    
    pachctl -->|provides| createRepo
    pachctl -->|provides| putFile
    pachctl -->|provides| createPipeline
    pachctl -->|provides| listJob
```

Sources: [src/server/cmd/pachctl/cmd/cmd.go:314-355](), [src/server/pfs/cmds/cmds.go:61-101](), [src/server/pps/cmds/cmds.go:61-85]()

### Client Library

A programmatic interface for interacting with Pachyderm, available in multiple languages.

```mermaid
graph TD
    application["Application"]
    apiClient["API Client"]
    pachd["pachd Server"]
    
    application -->|uses| apiClient
    apiClient -->|sends requests to| pachd
    
    subgraph "API Client Components"
        pfsClient["PFS Client"]
        ppsClient["PPS Client"]
        authClient["Auth Client"]
        txnClient["Transaction Client"]
    end
    
    apiClient -->|includes| pfsClient
    apiClient -->|includes| ppsClient
    apiClient -->|includes| authClient
    apiClient -->|includes| txnClient
```

Sources: [src/client/client.go:100-151](), [src/client/pfs.go:13-76](), [src/client/pps.go:18-77]()

## Storage System

Pachyderm uses a combination of object storage and relational databases to store data and metadata.

```mermaid
graph TD
    pachd["pachd Server"]
    
    subgraph "Storage Components"
        postgres[(PostgreSQL)]
        objectStore[(Object Storage)]
    end
    
    pachd -->|stores metadata in| postgres
    pachd -->|stores file data in| objectStore
    
    subgraph "Object Storage Backends"
        s3["Amazon S3"]
        gcs["Google Cloud Storage"]
        azure["Azure Blob Storage"]
        local["Local Storage"]
    end
    
    objectStore -->|can be| s3
    objectStore -->|can be| gcs
    objectStore -->|can be| azure
    objectStore -->|can be| local
```

Sources: [src/server/pfs/server/api_server.go:56-76]()

## Component Interactions

The following diagram illustrates how the components interact during a typical workflow:

```mermaid
sequenceDiagram
    participant Client as Client (pachctl/API)
    participant Pachd as pachd Server
    participant PFS as PFS Service
    participant PPS as PPS Service
    participant Storage as Object Storage
    participant Worker as Worker Pod
    
    Client->>Pachd: Create repository
    Pachd->>PFS: CreateRepo request
    PFS->>Storage: Initialize storage
    
    Client->>Pachd: Put file in commit
    Pachd->>PFS: PutFile request
    PFS->>Storage: Store file data
    
    Client->>Pachd: Create pipeline
    Pachd->>PPS: CreatePipeline request
    PPS->>Pachd: Create worker pods
    
    PPS->>Worker: Schedule job
    Worker->>PFS: Get input data
    PFS->>Storage: Retrieve file data
    Storage->>Worker: Return file data
    Worker->>Worker: Process data
    Worker->>PFS: Store output data
    PFS->>Storage: Store processed data
```

Sources: [src/server/pachyderm_test.go:143-234](), [src/server/pps/server/api_server.go:107-134]()

This document provides an overview of Pachyderm's core components and their interactions. For more detailed information about specific components, refer to their dedicated wiki pages:

- [Pachyderm File System (PFS)](#3)
- [Pipeline Processing System (PPS)](#4)
- [Authentication and Authorization](#5)

---

