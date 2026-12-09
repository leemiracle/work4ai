# Page: Pachyderm Overview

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

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [proto-docs.json](proto-docs.json)
- [proto-docs.md](proto-docs.md)
- [python-sdk/pachyderm_sdk/api/pfs/__init__.py](python-sdk/pachyderm_sdk/api/pfs/__init__.py)
- [python-sdk/pachyderm_sdk/api/pjs/__init__.py](python-sdk/pachyderm_sdk/api/pjs/__init__.py)
- [python-sdk/pachyderm_sdk/api/pps/__init__.py](python-sdk/pachyderm_sdk/api/pps/__init__.py)
- [src/internal/jsonschema/BUILD.bazel](src/internal/jsonschema/BUILD.bazel)
- [src/internal/jsonschema/pfs_v2/CommitInfo.schema.json](src/internal/jsonschema/pfs_v2/CommitInfo.schema.json)
- [src/internal/jsonschema/pfs_v2/CommitSetInfo.schema.json](src/internal/jsonschema/pfs_v2/CommitSetInfo.schema.json)
- [src/internal/jsonschema/pps_v2/PipelineInfo.schema.json](src/internal/jsonschema/pps_v2/PipelineInfo.schema.json)
- [src/internal/jsonschema/pps_v2/PipelineInfos.schema.json](src/internal/jsonschema/pps_v2/PipelineInfos.schema.json)
- [src/openapi/pachyderm_api.swagger.json](src/openapi/pachyderm_api.swagger.json)
- [src/pfs/pfs.pb.go](src/pfs/pfs.pb.go)
- [src/pfs/pfs.pb.validate.go](src/pfs/pfs.pb.validate.go)
- [src/pfs/pfs.pb.zap.go](src/pfs/pfs.pb.zap.go)
- [src/pfs/pfs.proto](src/pfs/pfs.proto)
- [src/pjs/pjs.pb.go](src/pjs/pjs.pb.go)
- [src/pjs/pjs.pb.validate.go](src/pjs/pjs.pb.validate.go)
- [src/pjs/pjs.pb.zap.go](src/pjs/pjs.pb.zap.go)
- [src/pjs/pjs.proto](src/pjs/pjs.proto)
- [src/pps/pps.pb.go](src/pps/pps.pb.go)
- [src/pps/pps.pb.validate.go](src/pps/pps.pb.validate.go)
- [src/pps/pps.pb.zap.go](src/pps/pps.pb.zap.go)
- [src/pps/pps.proto](src/pps/pps.proto)
- [src/server/pps/server/api_server_test.go](src/server/pps/server/api_server_test.go)
- [src/typescript/pfs/pfs.pb.ts](src/typescript/pfs/pfs.pb.ts)
- [src/typescript/pjs/pjs.pb.ts](src/typescript/pjs/pjs.pb.ts)
- [src/typescript/pps/pps.pb.ts](src/typescript/pps/pps.pb.ts)

</details>



This page introduces the fundamental concepts in Pachyderm, a data versioning and pipeline system that enables data engineering teams to automate complex data transformations. Understanding these concepts is essential for working with Pachyderm effectively. For information about deployment and configuration, see [Deployment and Configuration](#6).

## Data Organization

Pachyderm organizes data through a hierarchical structure of projects, repositories, commits, branches, and files - similar to Git but optimized for data.

### Data Versioning Concepts

```mermaid
graph TD
    Project["Project"] -->|"contains"| Repo["Repository"]
    Repo -->|"contains"| Commit["Commit"]
    Repo -->|"has"| Branch["Branch"]
    Branch -->|"points to"| Commit
    Commit -->|"parent of"| Commit2["Commit"]
    Commit -->|"contains"| File["File"]
    Commit -->|"has"| Provenance["Provenance"]
    Commit -->|"has"| Subvenance["Subvenance"]
```

Sources: [src/pfs/pfs.proto:19-104](), [src/pfs/pfs.pb.go:387-447]()

#### Projects

Projects are the top-level organizational unit in Pachyderm, providing a way to group related repositories and pipelines. Projects help with organization, access control, and logical separation of workloads.

```go
message Project {
  string name = 1;
}
```

Sources: [src/pfs/pfs.proto:262-264]()

#### Repositories

Repositories (repos) are versioned collections of data. Unlike Git repositories that store code, Pachyderm repositories store data files. Each repository belongs to a project.

```go
message Repo {
  string name = 1;
  string type = 2;
  Project project = 3;
}
```

Sources: [src/pfs/pfs.proto:20-24](), [src/pfs/pfs.pb.go:387-447]()

#### Commits

Commits are immutable snapshots of a repository at a specific point in time. They form the foundation of Pachyderm's data versioning system. Each commit has:
- A unique ID
- A parent commit (except for the first commit in a repo)
- A reference to the repository it belongs to
- A collection of files

```go
message Commit {
  Repo repo = 3;
  string id = 2;
  // only used by the client
  Branch branch = 1;
}
```

Sources: [src/pfs/pfs.proto:168-173](), [src/pfs/pfs.pb.go:647-707]()

#### Branches

Branches are pointers to specific commits in a repository. They provide a way to name and track particular states of your data. A branch always points to the head of a sequence of commits.

```go
message Branch {
  Repo repo = 1;
  string name = 2;
}
```

Sources: [src/pfs/pfs.proto:41-44](), [src/pfs/pfs.pb.go:521-574]()

#### Files

Files are the actual data stored in a repository. Each file has a path and belongs to a specific commit. Files in Pachyderm are immutable; modifying a file creates a new file in a new commit.

```go
message File {
  Commit commit = 1;
  string path = 2;
  string datum = 3;
}
```

Sources: [src/pfs/pfs.proto:59-63](), [src/pfs/pfs.pb.go:646-707]()

## Data Processing

Pachyderm processes data through pipelines, which automatically respond to new data and create reproducible results.

### Pipeline Processing Model

```mermaid
graph TD
    PPSMaster["PPS Master"] -->|"spawns"| PipelineCtrl["Pipeline Controller"]
    PipelineCtrl -->|"creates"| Worker["Worker Pods"]
    Worker -->|"contains"| UserContainer["User Container"]
    Worker -->|"contains"| SidecarContainer["Sidecar Container"]
    UserContainer -->|"runs"| Transform["Transform"]
    Worker -->|"processes"| Datum["Datum"]
    PipelineCtrl -->|"manages"| PipelineState["Pipeline State"]
    PipelineState -->|"includes"| States["STARTING/RUNNING/RESTARTING/FAILURE/PAUSED/STANDBY"]
    Datum -->|"has"| DatumState["UNKNOWN/FAILED/SUCCESS/SKIPPED/STARTING/RECOVERED"]
```

Sources: [src/pps/pps.proto:26-43](), [src/pps/pps.pb.go:566-618](), [src/pps/pps.pb.go:102-131](), [src/pps/pps.pb.go:212-290]()

#### Pipelines

Pipelines define data transformations that automatically process data from input repositories and produce output in an output repository. Pipelines are the core processing unit in Pachyderm.

```go
message Pipeline {
  pfs_v2.Project project = 2;
  string name = 1 [(validate.rules).string.min_bytes = 1];
}
```

Sources: [src/pps/pps.proto:334-337](), [src/pps/pps.pb.go:910-965]()

#### Jobs

Jobs are the execution of a pipeline on a specific set of input data. When a pipeline is triggered (by new data in an input repository or by a schedule), a job is created to process that data.

```go
message Job {
  Pipeline pipeline = 1;
  string id = 2;
}
```

Sources: [src/pps/pps.proto:69-71](), [src/pps/pps.pb.go:910-965]()

#### Datums

Datums are the atomic units of work in a pipeline. A datum is a set of files that are processed together as a single unit of work. The pipeline's input specification (glob patterns, joins, etc.) defines how input data is divided into datums.

```go
message Datum {
  // ID is the hash computed from all the files
  Job job = 1;
  string id = 2;
}
```

Sources: [src/pps/pps.proto:177-181](), [src/pps/pps.pb.go:102-131]()

#### Transforms

Transforms define how pipelines process data. They specify:
- The container image to use
- Commands to run
- Environment variables
- Resource requirements
- And other execution parameters

```go
message Transform {
  string image = 1;
  repeated string cmd = 2;
  repeated string err_cmd = 3;
  map<string, string> env = 4;
  // ... other fields omitted for brevity
}
```

Sources: [src/pps/pps.proto:26-43](), [src/pps/pps.pb.go:566-618]()

## Data Flow

Pachyderm implements a data-driven workflow where changes to data automatically trigger processing pipelines.

### End-to-End Data Flow

```mermaid
graph LR
    InputRepo["Input Repository"] -->|"new commit"| PFS["PFS Service"]
    PFS -->|"detects changes"| PPS["PPS Service"]
    PPS -->|"creates"| Job["Job"]
    Job -->|"processes"| Datums["Datums"]
    Datums -->|"read from"| PFSInput["PFS Input"]
    Datums -->|"write to"| PFSOutput["PFS Output"]
    PFSOutput -->|"stored in"| OutputRepo["Output Repository"]
    OutputRepo -->|"can trigger"| NextPipeline["Next Pipeline"]
```

Sources: [src/pps/pps.proto:100-127](), [src/pps/pps.pb.go:1090-1129]()

### Input Specification

Pipelines can receive data from various input sources:

#### PFS Input

The most common input type, reading data from Pachyderm repositories.

```go
message PFSInput {
  string project = 14;
  string name = 1;
  string repo = 2;
  string branch = 3;
  string glob = 5;  // Pattern to select files
  // ... other fields omitted for brevity
}
```

Sources: [src/pps/pps.proto:100-127](), [src/pps/pps.pb.go:1090-1129]()

#### Other Input Types

Pachyderm supports several advanced input patterns:

- **Cross Inputs**: Cartesian product of multiple inputs
- **Join Inputs**: Inner/outer join of multiple inputs on a key
- **Group Inputs**: Group files across inputs by a pattern
- **Union Inputs**: Process files from any of several inputs
- **Cron Inputs**: Trigger pipelines on a schedule

```go
message Input {
  PFSInput pfs = 1;
  repeated Input join = 2;
  repeated Input group = 3;
  repeated Input cross = 4;
  repeated Input union = 5;
  CronInput cron = 6;
}
```

Sources: [src/pps/pps.proto:143-151](), [src/pps/pps.pb.go:1153-1176]()

## Advanced Concepts

### Provenance and Data Lineage

Provenance tracks the relationships between commits across repositories, showing which input data produced which output data. Pachyderm automatically tracks this information, enabling:

- Reproducibility: recreate results from the exact same inputs
- Debugging: trace outputs back to their inputs
- Impact analysis: understand what downstream results would be affected by changing an input

```go
message CommitInfo {
  // ... other fields omitted for brevity
  repeated Commit direct_provenance = 13;
  repeated Commit direct_subvenance = 15;
  // ... other fields omitted for brevity
}
```

Sources: [src/pfs/pfs.proto:206-237](), [src/pfs/pfs.pb.go:745-815]()

### Datum Processing States

Datums pass through various states during processing:

- **UNKNOWN**: Initial state or not part of a job
- **STARTING**: Datum is about to be processed
- **SUCCESS**: Successfully processed
- **FAILED**: Processing failed
- **SKIPPED**: Skipped due to unchanged inputs
- **RECOVERED**: Recovered from a previous run

Sources: [src/pps/pps.pb.go:102-131]()

### Pipeline States

Pipelines transition through different states:

- **STARTING**: Pipeline has been created but not fully initialized
- **RUNNING**: Pipeline is operational and processing data
- **RESTARTING**: Pipeline is restarting after an error
- **FAILURE**: Pipeline has encountered unrecoverable errors
- **PAUSED**: Pipeline has been explicitly paused by a user
- **STANDBY**: Pipeline is operational but has no data to process
- **CRASHING**: Pipeline's workers are failing to start properly

Sources: [src/pps/pps.pb.go:212-290]()

## Data Access

Pachyderm provides multiple ways to access data:

### File API

Access individual files through the PFS File API, which provides operations like getting, putting, listing, and inspecting files.

Sources: [src/pfs/pfs.proto:850-886]()

### S3 Gateway

Access Pachyderm data through an S3-compatible API, allowing standard S3 clients to read and write data to Pachyderm repositories.

Sources: [src/pfs/pfs.proto:874-877]()

### FUSE Mount

Mount Pachyderm repositories directly to a local filesystem using FUSE, allowing you to work with Pachyderm data as if it were local files.

### FileSet API

Low-level API for efficiently working with collections of files.

Sources: [src/pfs/pfs.proto:897-912]()

## Summary

Pachyderm provides a robust platform for data versioning and processing by combining Git-like data versioning with automatic, containerized data processing. Key concepts include:

- **Data Versioning**: Projects, repositories, commits, branches, and files
- **Data Processing**: Pipelines, jobs, datums, and transforms
- **Data Flow**: Input specifications, provenance, and data lineage
- **Data Access**: Multiple APIs for interacting with your data

Understanding these concepts provides the foundation needed to effectively use Pachyderm to automate and version your data transformations.

Sources: [README.md:12-23](), [src/pfs/pfs.proto](), [src/pps/pps.proto]()

---

# Page: Core Components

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

# Page: pachd Server

# pachd Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/helm/examples/local-dev-values.yaml](etc/helm/examples/local-dev-values.yaml)
- [etc/helm/pachyderm/Chart.yaml](etc/helm/pachyderm/Chart.yaml)
- [etc/helm/pachyderm/templates/_helpers.tpl](etc/helm/pachyderm/templates/_helpers.tpl)
- [etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml](etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml)
- [etc/helm/pachyderm/templates/console/deployment.yaml](etc/helm/pachyderm/templates/console/deployment.yaml)
- [etc/helm/pachyderm/templates/console/secret.yaml](etc/helm/pachyderm/templates/console/secret.yaml)
- [etc/helm/pachyderm/templates/console/service.yaml](etc/helm/pachyderm/templates/console/service.yaml)
- [etc/helm/pachyderm/templates/etcd/statefulset.yaml](etc/helm/pachyderm/templates/etcd/statefulset.yaml)
- [etc/helm/pachyderm/templates/pachd/deployment.yaml](etc/helm/pachyderm/templates/pachd/deployment.yaml)
- [etc/helm/pachyderm/templates/pachd/service.yaml](etc/helm/pachyderm/templates/pachd/service.yaml)
- [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml](etc/helm/pachyderm/templates/pgbouncer/deployment.yaml)
- [etc/helm/pachyderm/templates/proxy/deployment.yaml](etc/helm/pachyderm/templates/proxy/deployment.yaml)
- [etc/helm/pachyderm/templates/tests/test-connection.yaml](etc/helm/pachyderm/templates/tests/test-connection.yaml)
- [etc/helm/pachyderm/values.schema.json](etc/helm/pachyderm/values.schema.json)
- [etc/helm/pachyderm/values.yaml](etc/helm/pachyderm/values.yaml)
- [etc/helm/test/local_test.go](etc/helm/test/local_test.go)
- [etc/testing/opa-constraints.yaml](etc/testing/opa-constraints.yaml)
- [etc/testing/opa-policies/limts-and-requests.yaml](etc/testing/opa-policies/limts-and-requests.yaml)
- [etc/testing/opa-policies/required-probes.yaml](etc/testing/opa-policies/required-probes.yaml)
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



The pachd server is the primary server component of Pachyderm. It functions as a unified API gateway for all Pachyderm services and orchestrates the core data versioning and data processing functionality. This document describes the architecture, components, deployment modes, and interactions of the pachd server within the Pachyderm ecosystem. For specific details about the Pipeline Processing System (PPS) or Pachyderm File System (PFS), see their respective pages: [Pipeline Processing System](#4) and [Pachyderm File System](#3).

## Overview

pachd is a stateless service that implements multiple gRPC API servers to handle requests from clients and coordinates with backend storage systems and worker pods to execute data processing pipelines. It integrates several core subsystems:

- Pachyderm File System (PFS) for data versioning and storage
- Pipeline Processing System (PPS) for data transformation and pipeline execution
- Authentication and Authorization system
- Transaction system for atomic operations
- Admin services for cluster management

```mermaid
graph TD
    Client["Client Applications"] -->|"API Requests"| Pachd["pachd Server"]
    Pachd -->|"Manages"| Storage["Storage Layer"]
    Pachd -->|"Coordinates"| Workers["Worker Pods"]
    Storage --> PostgreSQL[("PostgreSQL")]
    Storage --> Etcd[("etcd")]
    Storage --> ObjStore["Object Storage"]
```

Sources: [src/server/cmd/pachd/main.go:54-96](), [src/client/client.go:100-156]()

## Architecture

The pachd server is designed as a collection of API services that share a common transaction environment and storage backends. Each API service is responsible for a specific domain of functionality.

### Core Components

```mermaid
graph TD
    Client["Client Applications"] -->|"API Requests"| pachd["API Gateway"]

    subgraph "pachd Server"
        pachd -->|"File Operations"| PFS["PFS Service"]
        pachd -->|"Pipeline Operations"| PPS["PPS Service"]
        pachd -->|"Auth Checks"| Auth["Auth Service"]
        pachd -->|"Transaction Mgmt"| Txn["Transaction Service"]
        pachd -->|"Admin Operations"| Admin["Admin Service"]
        pachd -->|"S3 API"| S3G["S3 Gateway"]
    end
    
    PFS -->|"Store Metadata"| PostgreSQL[("PostgreSQL")]
    PFS -->|"Coordinate"| etcd[("etcd")]
    PFS -->|"Store Files"| ObjStore["Object Storage"]
    
    PPS -->|"Store Pipeline/Job Metadata"| PostgreSQL
    PPS -->|"Coordinate"| etcd
    PPS -->|"Create/Manage"| Workers["Worker Pods"]
    
    Auth -->|"Store Auth Info"| PostgreSQL
    
    Txn -->|"Coordinate Transactions"| PostgreSQL
    
    Workers -->|"Read Input"| ObjStore
    Workers -->|"Write Output"| ObjStore
```

Sources: [src/server/pfs/server/api_server.go:37-76](), [src/server/pps/server/api_server.go:107-134]()

#### PFS API Server

The PFS API Server implements the Pachyderm File System functionality. It manages repositories, commits, branches, and files in Pachyderm's versioned file system.

Key capabilities include:
- Creating and managing repositories
- Creating and managing commits (atomic changes to repositories)
- File operations (put, get, list, delete)
- Commit operations (start, finish, inspect, list)
- Branch operations

The PFS API Server stores metadata in PostgreSQL and file data in the configured object storage backend.

#### PPS API Server

The PPS API Server implements the Pipeline Processing System functionality. It manages pipelines, jobs, and datums (units of work).

Key capabilities include:
- Creating and managing pipelines
- Creating and monitoring jobs
- Tracking datum processing
- Scheduling worker pods on Kubernetes
- Reporting job and pipeline status

The PPS API Server stores pipeline and job metadata in PostgreSQL and coordinates with Kubernetes to create and manage worker pods.

#### Auth Service

The Auth Service handles authentication and authorization for all operations in Pachyderm. It supports:
- User authentication
- Permission management
- Access controls for repositories, pipelines, and projects

#### Transaction Service

The Transaction Service provides support for atomic operations across multiple API calls. It ensures that a sequence of operations either all succeed or all fail.

#### Admin Service

The Admin Service provides administrative functionality for managing the Pachyderm cluster, including:
- Cluster information and statistics
- Inspecting and debugging cluster state
- Performing system-wide operations

#### S3 Gateway

The S3 Gateway exposes Pachyderm data via an S3-compatible API, allowing S3 clients to interact with data stored in Pachyderm.

Sources: [src/server/pps/server/server.go:1-78](), [src/server/pfs/server/server.go:1-25]()

### Request Handling

When a client sends a request to pachd, it goes through several processing stages:

```mermaid
flowchart TD
    Client["Client"] -->|"gRPC Request"| Server["gRPC Server"]
    Server -->|"Intercept"| Auth["Auth Interceptor"]
    Auth -->|"Authenticate/Authorize"| APIServer["API Server Handler"]
    APIServer -->|"Create Transaction"| TxnEnv["Transaction Environment"]
    TxnEnv -->|"Execute Operation"| Storage["Storage Layer"]
    Storage -->|"Return Result"| TxnEnv
    TxnEnv -->|"Commit/Abort Transaction"| APIServer
    APIServer -->|"Format Response"| Server
    Server -->|"gRPC Response"| Client
```

1. **Authentication and Authorization**: Requests are authenticated and authorized through the auth interceptor
2. **Transaction Management**: Operations are executed within a transaction context
3. **Storage Integration**: Data operations interact with the storage layer (PostgreSQL, etcd, object storage)
4. **Response Formation**: Results are formatted and returned to the client

Sources: [src/server/pps/server/api_server.go:348-433]()

## Deployment Modes

pachd can be deployed in different modes depending on the desired functionality:

```mermaid
graph TD
    subgraph "Full Mode"
        FullPFS["PFS Service"]
        FullPPS["PPS Service"]
        FullAuth["Auth Service"]
        FullTxn["Transaction Service"]
        FullAdmin["Admin Service"]
        FullS3["S3 Gateway"]
    end
    
    subgraph "Sidecar Mode"
        SidecarPFS["PFS Service"]
        SidecarAuth["Auth Service"]
        SidecarPPS["Limited PPS"]
    end
    
    subgraph "Enterprise Mode"
        EntAuth["Auth Service"]
        EntLicense["License Service"]
        EntAdmin["Admin Service"]
    end
    
    subgraph "Paused Mode"
        PausedAuth["Auth Service"]
        PausedTxn["Transaction Service"]
        PausedAdmin["Admin Service"]
    end
```

Sources: [src/server/cmd/pachd/main.go:26-96]()

### Full Mode

Full mode includes all pachd services and is the default deployment mode. It provides the complete Pachyderm functionality including PFS, PPS, Auth, Transaction, Admin, and S3 Gateway services.

### Sidecar Mode

Sidecar mode runs only PFS, Auth, and a stripped-down version of PPS. This mode is designed for specific deployment scenarios where not all Pachyderm services are needed.

### Enterprise Mode

Enterprise mode runs the Enterprise Server, providing the enterprise features of Pachyderm such as advanced auth capabilities and license management.

### Paused Mode

Paused mode runs all APIs except PFS and PPS. It is intended to enable database backups and maintenance while keeping the cluster accessible for non-data operations.

## Pipeline Processing

A key responsibility of pachd is coordinating pipeline execution through worker pods. The following diagram illustrates the interaction between pachd and worker pods:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Pachd as "pachd Server"
    participant PPS as "PPS Service"
    participant Worker as "Worker Pod"
    participant Storage as "Storage"

    Client->>Pachd: "Create Pipeline/Job"
    Pachd->>PPS: "Process Request"
    PPS->>Worker: "Create Worker Pod"
    Worker->>Storage: "Read Input Data"
    Worker->>Worker: "Process Datum"
    Worker->>Storage: "Write Output Data"
    Worker->>PPS: "Report Job Status"
    PPS->>Pachd: "Update Job State"
    Pachd->>Client: "Return Job Info"
```

When a pipeline is created or a job is started:

1. pachd's PPS service creates worker pods in Kubernetes
2. Worker pods process datums by reading input data from the storage layer
3. Worker pods write output data back to the storage layer
4. Worker pods report job status back to pachd
5. pachd updates the job state and provides status information to clients

Sources: [src/server/pps/server/worker_rc.go:66-456](), [src/server/cmd/worker/main.go:40-54]()

## Server Initialization

The pachd server is initialized through a series of steps:

```mermaid
sequenceDiagram
    participant Main as "main.go"
    participant PachdFull as "pachd.FullMode"
    participant ServiceEnv as "ServiceEnvironment"
    participant APIServer as "API Servers"
    participant Storage as "Storage Layer"

    Main->>PachdFull: "Start Full Mode"
    PachdFull->>ServiceEnv: "Initialize Environment"
    ServiceEnv->>ServiceEnv: "Connect to PostgreSQL"
    ServiceEnv->>ServiceEnv: "Connect to etcd"
    ServiceEnv->>ServiceEnv: "Initialize Object Storage"
    PachdFull->>APIServer: "Create API Servers"
    APIServer->>Storage: "Initialize Connections"
    PachdFull->>PachdFull: "Start gRPC Server"
    PachdFull->>PachdFull: "Register API Services"
    PachdFull->>Main: "Server Running"
```

1. The main function in `pachd/main.go` starts the appropriate mode (full, sidecar, enterprise, etc.)
2. The mode initializes the service environment, connecting to PostgreSQL, etcd, and object storage
3. API servers are created for PFS, PPS, Auth, etc.
4. The gRPC server is started, and the API services are registered
5. The server begins handling client requests

Sources: [src/server/cmd/pachd/main.go:40-96]()

## Configuration

pachd is configured through Kubernetes resources, primarily via the Helm chart. Key configuration options include:

| Configuration Area | Description | Values File Reference |
|-------------------|-------------|----------------------|
| Storage Backend | Configures which storage system to use | `deployTarget` |
| PostgreSQL | Database connection configuration | `global.postgresql.*` |
| Security | TLS, authentication, service accounts | `global.customCaCerts`, `global.securityContexts` |
| Resource Allocation | CPU, memory limits/requests | `pachd.resources.*` |
| Worker Configuration | Worker image, resource limits | `pachd.worker.*` |
| Storage Configuration | S3, GCS, Azure settings | `pachd.storage.*` |

The configuration is applied through the Helm values file and mounted as environment variables and configuration files in the pachd container.

Sources: [etc/helm/pachyderm/values.yaml:7-62](), [etc/helm/pachyderm/templates/pachd/deployment.yaml:6-30]()

## PPS API Server Architecture

The PPS API Server is one of the most complex components of pachd. It's responsible for managing pipelines and jobs:

```mermaid
classDiagram
    class apiServer {
        -pps.UnsafeAPIServer
        -etcdPrefix: string
        -env: Env
        -txnEnv: *TransactionEnv
        -namespace: string
        -workerImage: string
        -workerSidecarImage: string
        -workerImagePullPolicy: string
        -storageRoot: string
        -storageBackend: string
        -storageHostPath: string
        -imagePullSecrets: string
        -workerUsesRoot: bool
        -workerGrpcPort: uint16
        -port: uint16
        -peerPort: uint16
        -pipelines: col.PostgresCollection
        -jobs: col.PostgresCollection
        +validateInput()
        +authorizePipelineOp()
        +UpdateJobState()
        +InspectJob()
        +InspectJobSet()
        +ListJobSet()
        +ListJob()
    }
```

The PPS API Server maintains state in PostgreSQL collections (`pipelines` and `jobs`) and coordinates with Kubernetes to create and manage worker pods. It provides methods for creating and inspecting pipelines, starting and managing jobs, and tracking job and datum processing progress.

Sources: [src/server/pps/server/api_server.go:107-134](), [src/server/pps/server/api_server.go:425-464]()

## Client Interaction

Clients interact with pachd through a gRPC API exposed via the APIClient interface. The main client implementations are:

1. **pachctl CLI**: The command-line interface for interacting with Pachyderm
2. **Language clients**: Client libraries for various programming languages
3. **Console**: The web UI for Pachyderm, which interacts with pachd APIs

The client API is organized into several subsystems:

| API | Description |
|-----|-------------|
| PfsAPIClient | File system operations (repositories, commits, files) |
| PpsAPIClient | Pipeline operations (pipelines, jobs, datums) |
| AuthAPIClient | Authentication and authorization |
| TransactionAPIClient | Atomic transactions |
| AdminAPIClient | Cluster administration |
| DebugClient | Debugging and troubleshooting |

Sources: [src/client/client.go:70-151](), [src/client/pfs.go:1-30](), [src/client/pps.go:17-76]()

## Summary

The pachd server is the central component of Pachyderm, providing a unified API for data versioning, pipeline processing, and cluster management. It:

1. Serves as the API gateway for client requests
2. Manages data through the Pachyderm File System (PFS)
3. Orchestrates data processing through the Pipeline Processing System (PPS)
4. Coordinates with storage backends (PostgreSQL, etcd, and object storage)
5. Manages worker pods for executing data transformations
6. Provides authentication, authorization, and transaction support

Its modular architecture allows for different deployment modes and configuration options to suit various operational requirements.

Sources: [src/server/cmd/pachd/main.go:40-96](), [src/server/pfs/server/api_server.go:37-76](), [src/server/pps/server/api_server.go:107-134]()

---

# Page: pachctl CLI

# pachctl CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jupyter-extension/.dockerignore](jupyter-extension/.dockerignore)
- [jupyter-extension/Dockerfile](jupyter-extension/Dockerfile)
- [jupyter-extension/jupyterlab_pachyderm/env.py](jupyter-extension/jupyterlab_pachyderm/env.py)
- [src/client/client.go](src/client/client.go)
- [src/client/portforwarder.go](src/client/portforwarder.go)
- [src/enterprise/enterprise.pb.go](src/enterprise/enterprise.pb.go)
- [src/enterprise/enterprise.proto](src/enterprise/enterprise.proto)
- [src/internal/cmdutil/env.go](src/internal/cmdutil/env.go)
- [src/internal/config/config.pb.go](src/internal/config/config.pb.go)
- [src/internal/config/config.proto](src/internal/config/config.proto)
- [src/internal/pachd/preflight.go](src/internal/pachd/preflight.go)
- [src/internal/testutil/BUILD.bazel](src/internal/testutil/BUILD.bazel)
- [src/server/auth/server/testing/BUILD.bazel](src/server/auth/server/testing/BUILD.bazel)
- [src/server/auth/server/testing/config_test.go](src/server/auth/server/testing/config_test.go)
- [src/server/auth/server/testing/oidc_test.go](src/server/auth/server/testing/oidc_test.go)
- [src/server/cmd/pachctl/cmd/cmd.go](src/server/cmd/pachctl/cmd/cmd.go)
- [src/server/cmd/pachctl/main.go](src/server/cmd/pachctl/main.go)
- [src/server/cmd/pachd/main.go](src/server/cmd/pachd/main.go)
- [src/server/cmd/worker/main.go](src/server/cmd/worker/main.go)
- [src/server/config/cmds.go](src/server/config/cmds.go)
- [src/server/config/cmds_test.go](src/server/config/cmds_test.go)
- [src/server/enterprise/cmds/cmds.go](src/server/enterprise/cmds/cmds.go)
- [src/server/enterprise/server/api_server.go](src/server/enterprise/server/api_server.go)
- [src/server/license/cmds/cmds.go](src/server/license/cmds/cmds.go)
- [src/server/license/server/api_server.go](src/server/license/server/api_server.go)
- [src/server/pfs/cmds/cmds_test.go](src/server/pfs/cmds/cmds_test.go)
- [src/server/pfs/cmds/mount_unix.go](src/server/pfs/cmds/mount_unix.go)
- [src/server/pfs/fuse/fuse.go](src/server/pfs/fuse/fuse.go)
- [src/server/pfs/fuse/fuse_test.go](src/server/pfs/fuse/fuse_test.go)
- [src/server/pfs/fuse/loopback.go](src/server/pfs/fuse/loopback.go)
- [src/server/pfs/fuse/options.go](src/server/pfs/fuse/options.go)
- [src/server/pfs/server/server.go](src/server/pfs/server/server.go)
- [src/server/pps/cmds/cmds_test.go](src/server/pps/cmds/cmds_test.go)
- [src/server/pps/server/server.go](src/server/pps/server/server.go)
- [src/server/pps/server/worker_rc.go](src/server/pps/server/worker_rc.go)
- [src/server/transaction/cmds/cmds.go](src/server/transaction/cmds/cmds.go)
- [src/server/transaction/cmds/cmds_test.go](src/server/transaction/cmds/cmds_test.go)
- [src/server/transaction/server/api_server.go](src/server/transaction/server/api_server.go)

</details>



pachctl is the primary command-line interface for interacting with Pachyderm clusters. It provides a comprehensive set of commands that allow users to manage repositories, pipelines, files, jobs, and other Pachyderm resources. This document focuses on the pachctl tool itself - how to install it, configure it, and understand its command structure.

For details about specific operations with repositories and files, see [Pachyderm File System (PFS)](#3). For working with pipelines and jobs, see [Pipeline Processing System (PPS)](#4).

## Where pachctl Fits in the Architecture

The pachctl CLI is a client application that connects to the pachd server, which is the central component of Pachyderm. Users interact with Pachyderm by issuing commands through pachctl, which translates them into API calls to pachd.

```mermaid
graph TD
    User["User"] -->|"Uses"| PachCTL["pachctl CLI"]
    PachCTL -->|"API Requests"| PachD["pachd Server"]
    
    subgraph "Pachyderm Cluster"
        PachD -->|"Manages"| PFS["PFS Service"]
        PachD -->|"Manages"| PPS["PPS Service"]
        PachD -->|"Uses"| Auth["Auth Service"]
        PachD -->|"Uses"| Transaction["Transaction Service"]
        PachD -->|"Exposes"| S3G["S3 Gateway"]
    end
```

Sources: [src/server/cmd/pachctl/cmd/cmd.go:315-356](). [src/client/client.go:100-151]().

## Installation and Configuration

### Installation

The pachctl CLI can be installed on various platforms. Refer to the Pachyderm documentation for detailed installation instructions.

### Configuration and Contexts

pachctl uses contexts to manage connections to different Pachyderm clusters. A context stores cluster connection details including:

- pachd address
- Authentication credentials  
- Active project
- Port forwarding settings

```mermaid
graph TD
    PachConfig["pachctl config"] -->|"Create"| Connect["connect"]
    PachConfig -->|"Manage"| Context["Contexts"]
    
    Context -->|"View"| GetContext["get context"]
    Context -->|"Set"| SetContext["set context"] 
    Context -->|"List"| ListContext["list contexts"]
    Context -->|"Switch"| ActiveContext["set active-context"]
    
    Connect -->|"Creates"| NewContext["New Context"]
    NewContext -->|"Sets as"| ActiveContext
```

Sources: [src/server/config/cmds.go:56-107](). [src/server/config/cmds.go:153-201]().

#### Managing Contexts

```bash
# Connect to a new cluster (creates and sets an active context)
pachctl connect localhost:30650

# List available contexts
pachctl config list contexts

# Get current active context
pachctl config get active-context

# Switch active context
pachctl config set active-context my-context

# View a specific context's details
pachctl config get context my-context
```

Sources: [src/server/config/cmds.go:245-270](). [src/server/config/cmds.go:178-201]().

### Port Forwarding

For Kubernetes deployments, pachctl can forward local ports to the Pachyderm services:

```bash
pachctl port-forward
```

This command forwards multiple services:
- pachd (default: 30650)
- OIDC callback (default: 30657)
- S3 gateway (default: 30600)
- Identity service (default: 30658)
- Console service (default: 4000)

Sources: [src/server/cmd/pachctl/cmd/cmd.go:570-686](). [src/client/portforwarder.go:166-168]().

## Command Structure

The pachctl CLI commands are organized into a hierarchical structure based on both functionality and object types.

```mermaid
graph TD
    Pachctl["pachctl"]
    
    Admin["Administration Commands"]
    Actions["Commands by Action"]
    Other["Other Commands"]
    
    Pachctl --> Admin
    Pachctl --> Actions
    Pachctl --> Other
    
    Admin --> Auth["auth"]
    Admin --> Enterprise["enterprise"]
    Admin --> Extract["extract"]
    Admin --> GC["garbage-collect"]
    Admin --> Restore["restore"]
    
    Actions --> Create["create"]
    Actions --> Delete["delete"]
    Actions --> List["list"]
    Actions --> Inspect["inspect"]
    Actions --> Update["update"]
    Actions --> Get["get"]
    Actions --> Put["put"]
    Actions --> Copy["copy"]
    Actions --> Glob["glob"]
    Actions --> Diff["diff"]
    
    Create --> CreateProject["project"]
    Create --> CreateRepo["repo"]
    Create --> CreateBranch["branch"]
    Create --> CreatePipeline["pipeline"]
    
    List --> ListProject["project"]
    List --> ListRepo["repo"]
    List --> ListBranch["branch"]
    List --> ListFile["file"]
    List --> ListJob["job"]
    List --> ListPipeline["pipeline"]
```

Sources: [src/server/cmd/pachctl/cmd/cmd.go:883-902](). [src/server/cmd/pachctl/cmd/cmd.go:923-997]().

### Common Command Flags

Most pachctl commands support the following flags:

| Flag | Description |
|------|-------------|
| `-v, --verbose` | Output verbose logs |
| `--no-color` | Turn off colors in output |
| `--rpc-timeout` | If non-zero, perform operations with this timeout |
| `--project` | Specify the project for operations (when not using the active project) |
| `-o, --output` | Output format (e.g., json) |
| `--raw` | Disable pretty printing for machine processing |

Sources: [src/server/cmd/pachctl/cmd/cmd.go:353-356]().

## Shell Mode

The pachctl CLI includes an interactive shell mode that enhances usability:

```bash
pachctl shell
```

In shell mode, you can:
- Run pachctl commands without typing "pachctl" prefix
- Use enhanced tab completion for commands and resources
- Access command history

Sources: [src/server/cmd/pachctl/cmd/cmd.go:489-506]().

### Tab Completion

You can enable tab completion for pachctl in your regular shell:

```bash
# For bash
pachctl completion bash --install

# For zsh
pachctl completion zsh --install
```

Sources: [src/server/cmd/pachctl/cmd/cmd.go:704-725]().

## Transaction Support

Pachyderm supports transactions for executing multiple operations atomically. The transaction commands allow you to:

```bash
# Start a transaction
pachctl transaction start

# List transactions 
pachctl transaction list

# Finish (commit) a transaction
pachctl transaction finish

# Abort a transaction
pachctl transaction delete
```

When a transaction is active, commands that modify state are added to the transaction instead of being executed immediately.

Sources: [src/server/transaction/cmds/cmds.go]().

## Version Management

Check version information for both client and server:

```bash
pachctl version
```

This command displays the versions of pachctl (client) and pachd (server), which is useful for troubleshooting compatibility issues.

Sources: [src/server/cmd/pachctl/cmd/cmd.go:363-468]().

## Mount PFS Repositories (FUSE)

On Unix-based systems, you can mount Pachyderm repositories as local filesystems:

```bash
pachctl mount /path/to/mount-point
```

This uses FUSE to expose the repository data as if it were a local directory, allowing for seamless file operations.

Sources: [src/server/pfs/fuse/fuse.go:27-169](). [src/server/pfs/cmds/mount_unix.go:59-96]().

## Debugging Commands

For troubleshooting, pachctl provides various debugging commands:

```bash
# Get verbose logs
pachctl --verbose <command>

# Check pachd connectivity
pachctl version

# Get system information
pachctl debug info
```

Sources: [src/server/cmd/pachctl/cmd/cmd.go:345-350]().

## Command Execution Flow

The following diagram illustrates how pachctl commands are processed and executed:

```mermaid
sequenceDiagram
    participant User
    participant PachCTL as "pachctl CLI"
    participant PachD as "pachd Server"
    participant Services as "PFS/PPS/Auth Services"

    User->>PachCTL: Execute command
    PachCTL->>PachCTL: Parse arguments
    PachCTL->>PachCTL: Load configuration
    PachCTL->>PachCTL: Create API client
    
    alt Has transaction
        PachCTL->>PachD: Add to transaction
    else No transaction
        PachCTL->>PachD: Execute API call
        PachD->>Services: Process request
        Services->>PachD: Return result
        PachD->>PachCTL: Return response
    end
    
    PachCTL->>User: Display result
```

Sources: [src/server/cmd/pachctl/cmd/cmd.go:315-356](). [src/client/client.go:228-234]().

## pachctl Component Architecture

The pachctl CLI is composed of several modular components that handle different aspects of functionality:

```mermaid
graph TD
    PachctlCmd["PachctlCmd()"]-->|"Creates"| RootCmd["Root Command"]
    RootCmd-->|"Adds"| SubCommands["Subcommands"]
    
    SubCommands-->PFSCmds["PFS Commands"]
    SubCommands-->PPSCmds["PPS Commands"]
    SubCommands-->AuthCmds["Auth Commands"]
    SubCommands-->ConfigCmds["Config Commands"]
    SubCommands-->TxnCmds["Transaction Commands"]
    SubCommands-->UtilityCmds["Utility Commands"]
    
    RootCmd-->|"Uses"| ClientInit["Client Initialization"]
    ClientInit-->|"Creates"| APIClient["API Client"]
    APIClient-->|"Connects to"| Pachd["pachd Server"]
    
    ClientInit-->|"Uses"| Config["Configuration"]
    Config-->|"Manages"| Contexts["Contexts"]
    Config-->|"Sets"| ActiveContext["Active Context"]
```

Sources: [src/server/cmd/pachctl/cmd/cmd.go:315-906](). [src/client/client.go:100-151]().

## Execution Environment

The pachctl CLI can be used in various environments:

- **Local Development**: Direct connection to Pachyderm
- **Kubernetes**: Using port forwarding or in-cluster networking
- **Scripts/Automation**: Used in CI/CD pipelines or automation scripts
- **Jupyter Notebooks**: Via Pachyderm's Jupyter extension

Sources: [jupyter-extension/Dockerfile:11](). [jupyter-extension/jupyterlab_pachyderm/env.py:5-10]().

## Functionality by Subsystem

While the detailed documentation for each subsystem is available in their respective pages, here's a summary of what pachctl can do with each Pachyderm component:

| Subsystem | Key Operations |
|-----------|----------------|
| Projects | Create, list, inspect, delete projects |
| Repositories | Create, list, inspect, delete repos |
| Files | Put, get, list, delete files |
| Commits | Start, finish, list, inspect commits |
| Branches | Create, delete, list branches |
| Pipelines | Create, update, start, stop, delete pipelines |
| Jobs | List, inspect, restart, stop jobs |
| Auth | Login, logout, set permissions, whoami |
| Config | Manage contexts, settings |
| Transactions | Start, finish, abort transactions |

Sources: [src/server/cmd/pachctl/cmd/cmd.go:883-886](). [src/server/pfs/cmds/cmds_test.go](). [src/server/pps/cmds/cmds_test.go]().

---

# Page: Pachyderm File System (PFS)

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

# Page: PFS Data Model

# PFS Data Model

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



This document describes the data model of the Pachyderm File System (PFS), which is the versioned data storage layer of Pachyderm. It explains the core concepts, structures, and relationships that form the foundation of data management in Pachyderm. For information about the PFS API and operations, see [PFS API](#3.2).

## Core Data Model Overview

Pachyderm's file system implements a versioned data model that draws inspiration from Git but is specifically designed for large-scale data processing. The data model consists of a hierarchy of components that organize and track data.

```mermaid
graph TD
    subgraph "Pachyderm File System Hierarchy"
        Project["Project"] -->|contains| Repo["Repository"]
        Repo -->|contains| Branch["Branch"]
        Branch -->|points to| Commit["Commit"]
        Commit -->|parent of| Commit
        Commit -->|contains| File["File"]
    end
```

Sources: [src/pfs/pfs.proto:19-74](), [src/client/pfs.go:13-91]()

## Projects

Projects are the top-level organizational units in Pachyderm, providing a way to group related repositories. Each repository belongs to exactly one project.

- Every Pachyderm installation has a default project named `default`
- Projects have metadata such as description and creation time
- Projects serve as a namespace for repositories

```mermaid
classDiagram
    class Project {
        name: string
    }
    
    class ProjectInfo {
        project: Project
        description: string
        createdAt: Timestamp
        authInfo: AuthInfo
    }
    
    Project <-- ProjectInfo
```

Sources: [src/pfs/pfs.proto:19-24](), [src/server/pfs/pretty/pretty.go:153-181]()

## Repositories

Repositories (repos) are the primary storage units that contain file data. Repositories exist within projects and are comparable to Git repositories but are optimized for large-scale data storage.

Key characteristics:
- Each repository belongs to one project
- Repositories have a name and type (most commonly "user" type)
- Repositories track size information
- System repositories (with types like "spec" and "meta") support internal operations

```mermaid
classDiagram
    class Repo {
        name: string
        type: string
        project: Project
    }
    
    class RepoInfo {
        repo: Repo
        created: Timestamp
        sizeBytesUpperBound: int64
        description: string
        branches: Branch[]
        details: Details
        metadata: map<string, string>
    }
    
    class Details {
        sizeBytes: int64
    }
    
    Project <-- Repo
    Repo <-- RepoInfo
    Details <-- RepoInfo
```

Sources: [src/pfs/pfs.proto:20-85](), [src/server/pfs/pretty/pretty.go:47-72]()

## Commits

Commits are atomic transactions on the data in repositories, representing immutable snapshots of files at specific points in time. Commits are the foundation of data versioning in Pachyderm.

### Commit Structure

Commits have:
- A unique ID
- A parent commit (forming a commit history)
- A state (STARTED, READY, FINISHING, FINISHED)
- A reference to a repository
- Optional branch association
- File data contained within the commit
- Provenance and subvenance information for tracking data lineage

```mermaid
classDiagram
    class Commit {
        repo: Repo
        id: string
        branch: Branch
    }
    
    class CommitInfo {
        commit: Commit
        origin: CommitOrigin
        description: string
        parentCommit: Commit
        childCommits: Commit[]
        started: Timestamp
        finished: Timestamp
        sizeBytes: int64
        provenance: Commit[]
        subvenance: Commit[]
        directProvenance: Branch[]
        branch: Branch
        state: CommitState
    }
    
    class CommitState {
        <<enumeration>>
        COMMIT_STATE_UNKNOWN
        STARTED
        READY
        FINISHING
        FINISHED
    }
    
    Repo <-- Commit
    Branch <-- Commit
    Commit <-- CommitInfo
    CommitState <-- CommitInfo
```

Sources: [src/pfs/pfs.proto:135-180](), [src/pfs/pfs.proto:205-252]()

### Commit Lifecycle

Commits follow a specific lifecycle that ensures data consistency:

```mermaid
stateDiagram-v2
    [*] --> STARTED: StartCommit
    STARTED --> READY: All provenant commits finish
    READY --> FINISHING: FinishCommit
    FINISHING --> FINISHED: Processing completes
    FINISHED --> [*]
```

During the commit lifecycle:

1. A commit is created using `StartCommit` in a STARTED state
2. Files can be added, modified, or deleted while the commit is open
3. The commit transitions to READY when all its provenant commits have been finished
4. `FinishCommit` is called to seal the commit, making it immutable
5. After processing completes, the commit moves to FINISHED state

Sources: [src/server/pfs/server/api_server.go:255-299](), [src/pfs/pfs.proto:135-144]()

### CommitSets

CommitSets group related commits across different repositories, which enables atomic operations across multiple repositories. For example, a pipeline that reads from one repo and writes to another creates a CommitSet containing both input and output commits.

```mermaid
graph TD
    CommitSet["CommitSet (ID)"] -->|contains| Commit1["Commit in Repo A"]
    CommitSet -->|contains| Commit2["Commit in Repo B"]
    CommitSet -->|contains| Commit3["Commit in Repo C"]
```

Sources: [src/server/pfs/server/api_server.go:356-389]()

## Branches

Branches are references to commits, similar to Git branches. They provide a more convenient way to build linear chains of commits and support continuous data processing pipelines.

Key characteristics:
- Branches point to specific commits (called the "head" of the branch)
- Branches can have provenance and subvenance relationships with other branches
- Branches can have triggers that automatically advance the branch under certain conditions
- The "master" branch is commonly used as the main line of development

```mermaid
classDiagram
    class Branch {
        repo: Repo
        name: string
    }
    
    class BranchInfo {
        branch: Branch
        head: Commit
        provenance: Branch[]
        subvenance: Branch[]
        directProvenance: Branch[]
        trigger: Trigger
        metadata: map<string, string>
        createdBy: string
        createdAt: Timestamp
        updatedAt: Timestamp
    }
    
    class Trigger {
        branch: string
        all: bool
        rateLimitSpec: string
        size: string
        commits: int64
        cronSpec: string
    }
    
    Repo <-- Branch
    Branch <-- BranchInfo
    Trigger <-- BranchInfo
```

Sources: [src/pfs/pfs.proto:41-44](), [src/pfs/pfs.proto:102-119](), [src/pfs/pfs.proto:121-142]()

## Files

Files are the actual data stored in the Pachyderm File System. Files exist within commits and can represent regular files or directories.

```mermaid
classDiagram
    class File {
        commit: Commit
        path: string
        datum: string
    }
    
    class FileInfo {
        file: File
        fileType: FileType
        committed: Timestamp
        sizeBytes: int64
        hash: string
    }
    
    class FileType {
        <<enumeration>>
        RESERVED
        FILE
        DIR
    }
    
    Commit <-- File
    File <-- FileInfo
    FileType <-- FileInfo
```

Sources: [src/pfs/pfs.proto:59-63](), [src/pfs/pfs.pb.go:85-105]()

### FileSets

FileSets are the underlying storage mechanism for files in Pachyderm. They group related files together and provide efficient storage and retrieval of file data.

```mermaid
graph TD
    subgraph "Storage Layers"
        FileSet["FileSet"] -->|stores| Files["Files"]
        FileSet -->|uses| ContentAddressable["Content-Addressable Storage"]
        ContentAddressable -->|stores in| ObjectStorage["Object Storage"]
    end
```

Sources: [src/server/pfs/server/api_server.go:73-75]()

## Data Lineage (Provenance)

Pachyderm tracks data lineage through provenance and subvenance relationships between commits and branches. This enables tracking data sources and downstream effects of changes.

### Commit Provenance

Provenance tracks the upstream dependencies of a commit:

```mermaid
graph TD
    subgraph "Commit Provenance Example"
        C1["Repo1/Commit1"] -->|provenance of| C3["Repo3/Commit3"]
        C2["Repo2/Commit2"] -->|provenance of| C3
        C3 -->|subvenance of| C1
        C3 -->|subvenance of| C2
    end
```

- **Provenance**: Commits that the current commit depends on
- **Subvenance**: Commits that depend on the current commit
- **Direct Provenance**: Immediate dependencies (typically via branches)

Sources: [src/pfs/pfs.proto:205-252](), [src/server/pfs/server/api_server.go:663-695]()

## Operations on the Data Model

The main operations on the PFS data model include:

### Repository Operations
- Create Repository
- Inspect Repository
- List Repositories
- Delete Repository

### Commit Operations
- Start Commit
- Finish Commit
- Inspect Commit
- List Commits
- Squash Commit
- Drop Commit

### Branch Operations
- Create Branch
- Inspect Branch
- List Branches
- Delete Branch

### File Operations
- Put File
- Get File
- Inspect File
- List File
- Delete File
- Walk File
- Glob File

These operations are implemented in the PFS API (see [PFS API](#3.2) for details on the specific API methods).

Sources: [src/server/pfs/cmds/cmds.go:93-574](), [src/server/pfs/server/api_server.go:127-389]()

## Typical Workflow

A typical workflow using the PFS data model follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant PFS
    
    User->>PFS: CreateRepo("myproject", "myrepo")
    User->>PFS: StartCommit("myproject", "myrepo", "master")
    activate PFS
    PFS-->>User: commit (STARTED state)
    User->>PFS: PutFile(commit, "file1.txt", data)
    User->>PFS: PutFile(commit, "file2.txt", data)
    User->>PFS: FinishCommit("myproject", "myrepo", "master", commitID)
    deactivate PFS
    
    Note over User,PFS: Later...
    
    User->>PFS: StartCommit("myproject", "myrepo", "master")
    activate PFS
    PFS-->>User: new commit (STARTED state)
    User->>PFS: PutFile(commit, "file3.txt", data)
    User->>PFS: DeleteFile(commit, "file1.txt")
    User->>PFS: FinishCommit("myproject", "myrepo", "master", commitID)
    deactivate PFS
    
    User->>PFS: GetFile(commit, "file2.txt")
    PFS-->>User: file data
```

Sources: [src/client/pfs.go:98-238](), [src/client/pfs.go:267-327]()

## Architectural Placement

The PFS data model sits at the foundation of Pachyderm's architecture:

```mermaid
graph TD
    subgraph "Pachyderm Architecture"
        Client["Client Applications"] -->|uses| PFS["PFS (Data Model)"]
        PPS["Pipeline Processing System"] -->|reads/writes| PFS
        PFS -->|stores metadata| Database["PostgreSQL"]
        PFS -->|stores data| Storage["Object Storage"]
    end
```

The data model is the foundation for both data storage and processing within Pachyderm, enabling versioned data management and lineage tracking that supports the pipeline system.

Sources: [src/server/pfs/server/api_server.go:37-77]()

---

# Page: PFS API

# PFS API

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



The Pachyderm File System (PFS) API provides the core interfaces for interacting with Pachyderm's versioned data storage system. This document covers the structure and capabilities of the PFS API, including its endpoints, data types, and common usage patterns. For information about the underlying file system concepts, see [PFS Data Model](#3.1).

## Overview

The PFS API is a gRPC-based API that allows users and applications to:

- Manage repositories, projects, and branches
- Create and manage commits
- Store, retrieve, and organize files
- Control file versioning

It serves as the foundation for Pachyderm's data-centric workflows, enabling version control for large datasets similar to how Git manages code.

```mermaid
graph TD
    subgraph "PFS API Components"
        API["PFS API Server"]
        DB[(Postgres DB)]
        Storage["Storage Backend"]
    end

    Client["Client Application"] -->|"gRPC Requests"| API
    API -->|"Store Metadata"| DB
    API -->|"Store File Data"| Storage
    
    subgraph "Core Operations"
        RepoOps["Repository Operations"]
        CommitOps["Commit Operations"]
        FileOps["File Operations"]
        BranchOps["Branch Operations"]
    end
    
    API --- RepoOps
    API --- CommitOps
    API --- FileOps
    API --- BranchOps
```

Sources: [src/server/pfs/server/api_server.go:37-77](), [src/client/pfs.go:1-20]()

## Data Types

The PFS API operates with several core data types that represent the structure of your data:

### Project

Projects are top-level organizational units that contain repositories. They help manage access controls and provide logical separation between different workloads.

### Repository (Repo)

Repositories are the fundamental storage units in PFS. They contain versioned files and their history, similar to Git repositories but designed for data.

### Commit

Commits represent atomic snapshots of repository data at specific points in time. They provide versioning capabilities and tracking of data lineage.

### Branch

Branches are named references to commits, allowing you to easily work with specific versions of your data.

### File

Files are the actual data objects stored in PFS. They exist within the context of a specific commit.

```mermaid
classDiagram
    class Project {
        +string name
    }
    
    class Repo {
        +Project project
        +string name
        +string type
    }
    
    class Branch {
        +Repo repo
        +string name
    }
    
    class Commit {
        +Repo repo
        +string id
        +Branch branch
    }
    
    class File {
        +Commit commit
        +string path
    }
    
    Project "1" --> "many" Repo: contains
    Repo "1" --> "many" Branch: has
    Branch "1" --> "1" Commit: points to
    Commit "1" --> "many" File: contains
    Commit "many" --> "1" Commit: parent of
```

Sources: [src/pfs/pfs.proto:20-63](), [src/client/pfs.go:13-91]()

## API Operations

The PFS API is organized into several categories of operations:

### Repository Operations

| Operation | Description |
|-----------|-------------|
| CreateRepo | Creates a new repository |
| InspectRepo | Returns information about a repository |
| ListRepo | Lists all repositories |
| DeleteRepo | Deletes a repository |

### Commit Operations

| Operation | Description |
|-----------|-------------|
| StartCommit | Begins a new commit to a branch |
| FinishCommit | Finalizes a commit, making its changes permanent |
| InspectCommit | Returns information about a commit |
| ListCommit | Lists commits in a repository |
| SquashCommit | Combines multiple commits into one |
| DropCommit | Deletes a commit |

### Branch Operations

| Operation | Description |
|-----------|-------------|
| CreateBranch | Creates a new branch |
| ListBranch | Lists branches in a repository |
| DeleteBranch | Deletes a branch |

### File Operations

| Operation | Description |
|-----------|-------------|
| PutFile | Writes data to a file |
| GetFile | Reads data from a file |
| InspectFile | Returns information about a file |
| ListFile | Lists files in a commit |
| WalkFile | Traverses a directory structure |
| GlobFile | Lists files matching a pattern |

Sources: [src/server/pfs/server/api_server.go:126-423](), [src/client/pfs.go:97-327](), [src/server/pfs/cmds/cmds.go:78-550]()

## Transaction Flow

The PFS API supports transactions for operations that need to be atomic. Many operations can be executed within a transaction context, ensuring consistency across related changes.

```mermaid
sequenceDiagram
    participant Client
    participant TxnEnv as "Transaction Environment"
    participant PFS as "PFS API Server"
    participant DB as "Postgres Database"
    participant Storage as "Storage Backend"
    
    Client->>TxnEnv: StartTransaction
    TxnEnv-->>Client: TransactionContext
    
    Client->>PFS: CreateRepo(context, request)
    PFS->>TxnEnv: WithTransaction(context, function)
    TxnEnv->>DB: Begin Transaction
    TxnEnv->>PFS: CreateRepoInTransaction(context, txnCtx, request)
    PFS->>DB: Insert Repo Metadata
    PFS-->>TxnEnv: Return result
    TxnEnv->>DB: Commit Transaction
    TxnEnv-->>PFS: Return result
    PFS-->>Client: Response
    
    Note over Client, Storage: Similar flow for other transactional operations
```

Sources: [src/server/pfs/server/api_server.go:126-150](), [src/server/pfs/server/api_server.go:255-276]()

## Authentication and Authorization

The PFS API integrates with Pachyderm's authentication system to control access to repositories and their data:

```mermaid
flowchart TD
    Client["Client Request"] -->|"With Auth Token"| AuthCheck["Authorization Check"]
    
    subgraph "PFS API Server"
        AuthCheck -->|"Check Permissions"| Val["Validated API Server"]
        Val -->|"If Authorized"| Op["Perform Operation"]
        Val -->|"If Unauthorized"| Err["Return Error"]
    end
    
    Op -->|"Create/Update/Read"| Resources["PFS Resources"]
    Err -->|"Access Denied"| Client
    
    subgraph "Resources"
        Resources --> Repos["Repositories"]
        Resources --> Commits["Commits"]
        Resources --> Files["Files"]
    end
```

PFS API operations require specific permissions, such as:
- REPO_READ for reading repository data
- REPO_WRITE for creating commits and writing files
- REPO_DELETE for deleting repositories

Sources: [src/server/pfs/server/val_server.go:17-119]()

## Client Usage

Clients interact with the PFS API through the Pachyderm client library, which provides idiomatic methods for all PFS operations:

```mermaid
flowchart TD
    subgraph "Client Application"
        App["Application Code"]
        Client["Pachyderm Client"]
    end
    
    subgraph "PFS API Server"
        APIServer["PFS API Server"]
        Auth["Auth Checks"]
        Logic["Business Logic"]
        Storage["Storage Interactions"]
    end
    
    App -->|"Call Methods"| Client
    Client -->|"gRPC Requests"| APIServer
    APIServer -->|"Validate"| Auth
    Auth -->|"If Authorized"| Logic
    Logic -->|"Read/Write"| Storage
    Storage -->|"Results"| Logic
    Logic -->|"Response"| APIServer
    APIServer -->|"gRPC Response"| Client
    Client -->|"Return Results"| App
```

Here's an example of how to use the client to create a repository, start a commit, add files, and finish the commit:

1. Create a client
2. Create a repository
3. Start a commit on a branch
4. Put files into the commit
5. Finish the commit
6. Read files from the commit

Sources: [src/client/pfs.go:97-327]()

## Error Handling

The PFS API returns structured errors through gRPC status codes with detailed error messages. Common errors include:

| Error Type | Description | Typical Cause |
|------------|-------------|---------------|
| NotFound | Resource not found | Repository, commit, or file doesn't exist |
| AlreadyExists | Resource already exists | Attempt to create duplicate repository |
| PermissionDenied | Insufficient permissions | User lacks required auth permissions |
| InvalidArgument | Invalid request parameters | Malformed repository name or path |
| Unavailable | Service unavailable | Database or storage system issues |

Sources: [src/server/pfs/server/api_server.go:126-150](), [src/client/pfs.go:97-327]()

## Integration with Other Components

The PFS API is part of Pachyderm's broader architecture and integrates with other components:

```mermaid
graph TD
    Client["Client Applications"]
    PPS["Pipeline Processing System"]
    Auth["Authentication System"]
    
    Client -->|"Data Operations"| PFS["PFS API"]
    PPS -->|"Read/Write Data"| PFS
    PFS -->|"Verify Access"| Auth
    
    PFS -->|"Store/Retrieve"| Storage["Storage Backend"]
    PFS -->|"Metadata"| DB[(Postgres DB)]
    
    subgraph "PFS Internals"
        RepoMgmt["Repository Management"]
        CommitMgmt["Commit Management"]
        FileMgmt["File Management"]
    end
    
    PFS --- RepoMgmt
    PFS --- CommitMgmt
    PFS --- FileMgmt
```

The PFS API is heavily used by the Pipeline Processing System (PPS) to:
- Read input data from repositories
- Write output data to pipeline-specific repositories
- Track data lineage through commits

Sources: [src/server/pachyderm_test.go:435-465]()

## Best Practices

When working with the PFS API, consider these best practices:

1. **Use transactions** for operations that need to be atomic
2. **Finish commits** promptly to make data available
3. **Leverage branches** for evolving datasets
4. **Structure repositories** logically by dataset type
5. **Use projects** to organize related repositories
6. **Consider access control** early in your design

Sources: [src/server/pachyderm_test.go:127-204]()

## Common Use Cases

The PFS API supports various data management patterns:

1. **Data Ingestion**: Creating commits to store new data
2. **Data Versioning**: Tracking changes to datasets over time
3. **Data Access**: Reading versioned data for analysis
4. **Data Organization**: Structuring files in repositories
5. **Data Lineage**: Tracking the origin and evolution of data

Sources: [src/server/pachyderm_test.go:360-424]()

---

# Page: FUSE Integration

# FUSE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jupyter-extension/.dockerignore](jupyter-extension/.dockerignore)
- [jupyter-extension/Dockerfile](jupyter-extension/Dockerfile)
- [jupyter-extension/jupyterlab_pachyderm/env.py](jupyter-extension/jupyterlab_pachyderm/env.py)
- [src/server/pfs/cmds/cmds_test.go](src/server/pfs/cmds/cmds_test.go)
- [src/server/pfs/cmds/mount_unix.go](src/server/pfs/cmds/mount_unix.go)
- [src/server/pfs/fuse/fuse.go](src/server/pfs/fuse/fuse.go)
- [src/server/pfs/fuse/fuse_test.go](src/server/pfs/fuse/fuse_test.go)
- [src/server/pfs/fuse/loopback.go](src/server/pfs/fuse/loopback.go)
- [src/server/pfs/fuse/options.go](src/server/pfs/fuse/options.go)
- [src/server/pps/cmds/cmds_test.go](src/server/pps/cmds/cmds_test.go)
- [src/server/transaction/cmds/util.go](src/server/transaction/cmds/util.go)

</details>



This page documents Pachyderm's FUSE (Filesystem in Userspace) integration, which allows users to mount Pachyderm File System (PFS) repositories as local directories on their machine. This enables direct interaction with Pachyderm data using standard file system operations and tools.

For information about accessing PFS data via S3-compatible interfaces, see [S3 Gateway](#3.4).

## Overview

The FUSE integration provides a bridge between Pachyderm's versioned data storage and your local file system. When you mount a PFS repository, you can:

- Browse repository contents using standard file browsers and commands
- Read files directly without explicit download steps
- Edit files in place (with write permission enabled)
- Use local tools and applications with Pachyderm data

```mermaid
flowchart TD
    subgraph "User's Machine"
        UserTools["Local Applications"]
        LocalFS["Local File System"]
        FUSEMount["FUSE Mount Point"]
    end

    subgraph "Pachyderm Cluster"
        PFS["Pachyderm File System (PFS)"]
        ObjectStore["Object Storage"]
    end

    UserTools --> LocalFS
    LocalFS --> FUSEMount
    FUSEMount <--> |"Translates file operations"|PFS
    PFS --> ObjectStore
```

Sources: [src/server/pfs/fuse/fuse.go:24-30](), [src/server/pfs/cmds/mount_unix.go:66-95]()

## Architecture

The FUSE integration consists of several components that work together to provide seamless file system access to Pachyderm repositories.

```mermaid
flowchart TD
    subgraph "FUSE Integration Architecture"
        Mount["Mount(c, project, target, opts)"]
        LoopbackRoot["loopbackRoot
        - Files and state management
        - Path translation"]
        LoopbackNode["loopbackNode
        - File operations
        - Directory operations"]
        FuseServer["FUSE Server"]
        FS["Filesystem Operations
        - Read/Write files
        - Create/Delete directories
        - Permissions"]
    end

    subgraph "Pachyderm Components"
        API["Pachyderm API Client"]
        PFS["PFS Service"]
    end

    CLI["pachctl mount command"] --> Mount
    Mount --> LoopbackRoot
    Mount --> FuseServer
    LoopbackRoot --> LoopbackNode
    LoopbackNode --> FS
    FS <--> API
    API <--> PFS
```

Sources: [src/server/pfs/fuse/fuse.go:24-169](), [src/server/pfs/fuse/loopback.go:58-77](), [src/server/pfs/cmds/mount_unix.go:60-161]()

### Key Components

#### Mount Function

The `Mount` function is the main entry point that configures and starts the FUSE mount. It connects to the Pachyderm API, sets up repository mapping, and maintains the file system state.

#### Loopback Implementation

The FUSE integration uses a loopback file system approach:

- `loopbackRoot`: Manages the root of the mounted file system and tracks file states
- `loopbackNode`: Implements filesystem node operations (read, write, etc.)
- File operations are translated between the local mount and Pachyderm's repository structure

#### File State Management

Files in the mount can be in different states:

- `meta`: Only metadata is available locally (no content)
- `full`: Complete file content is available locally
- `dirty`: File has been modified and needs to be synchronized back to Pachyderm

Sources: [src/server/pfs/fuse/loopback.go:29-36](), [src/server/pfs/fuse/fuse.go:24-169]()

## Using FUSE Mount

### Mounting Repositories

You can mount Pachyderm repositories using the `pachctl mount` command:

```
pachctl mount <path/to/mount/point>
```

By default, this mounts all repositories in the default project in read-only mode.

#### Mount Options

You can customize your mount with various options:

| Option | Description |
|--------|-------------|
| `--write` or `-w` | Enable write access to repositories |
| `--debug` or `-d` | Enable debug messages |
| `--repos` or `-r` | Specify repositories and branches/commits to mount |
| `--project` | Project in which repos are located |

Example with specific repositories:

```
pachctl mount /path/to/mount --repos "repo1@branch1+w,repo2@master" --write
```

The repository specification format is:
```
repo[@branch=commit][+w]
```
Where:
- `repo` is the repository name
- `branch` is an optional branch name (defaults to "master")
- `commit` is an optional commit ID
- `+w` indicates write permission for this specific repository

Sources: [src/server/pfs/cmds/mount_unix.go:66-95](), [src/server/pfs/cmds/mount_unix.go:30-57]()

### Repository Options

The mount system allows fine-grained control over how repositories are mounted:

```mermaid
classDiagram
    class Options {
        +Fuse *fs.Options
        +Write bool
        +RepoOptions map[string]*RepoOptions
        +Unmount chan struct{}
    }
    
    class RepoOptions {
        +Name string
        +File *pfs.File
        +Write bool
    }
    
    Options --> RepoOptions : contains
```

You can configure:
- Which repositories to mount
- Which branches or commits to mount
- Whether the mount is read-only or read-write
- File-specific path mounting (mounting only a subdirectory or specific file)

Sources: [src/server/pfs/fuse/options.go:13-29](), [src/server/pfs/fuse/options.go:32-47]()

### Unmounting

To unmount a specific mount point:

```
pachctl unmount /path/to/mount/point
```

To unmount all Pachyderm FUSE mounts:

```
pachctl unmount --all
```

Sources: [src/server/pfs/cmds/mount_unix.go:104-158]()

## Working with Mounted Repositories

### Reading Files

Once mounted, you can use standard file system operations to access PFS data:

```bash
# List repositories
ls /path/to/mount

# List files in a repository
ls /path/to/mount/repo1

# Read a file
cat /path/to/mount/repo1/path/to/file
```

When a file is accessed, its content is downloaded from Pachyderm and cached locally.

### Writing Files

If write access is enabled, you can modify files on the mount:

```bash
# Create a new file
echo "content" > /path/to/mount/repo1/new-file

# Edit an existing file
nano /path/to/mount/repo1/existing-file

# Create a directory
mkdir -p /path/to/mount/repo1/new/directory

# Delete a file
rm /path/to/mount/repo1/file-to-delete
```

When the mount is unmounted, modified files are uploaded back to Pachyderm.

Sources: [src/server/pfs/fuse/fuse_test.go:146-267](), [src/server/pfs/fuse/loopback.go:579-665]()

### Special Considerations

#### Branch and Commit Mounting

You can mount specific branches or commits:

```
pachctl mount /mnt --repos "repo@branch" 
pachctl mount /mnt --repos "repo@branch=commit-id"
```

When mounting a specific commit, all files are read-only, even with the `--write` flag.

#### File Path Mounting

You can mount a specific subdirectory or file from a repository:

```
pachctl mount /mnt --repos "repo@branch:/path/to/dir"
```

This will only make that specific subdirectory available in the mount.

Sources: [src/server/pfs/fuse/fuse_test.go:443-495](), [src/server/pfs/cmds/mount_unix.go:30-57]()

## Performance Considerations

### Lazy Loading

The FUSE integration uses lazy loading to optimize performance:
- Initially, only file metadata is loaded (not content)
- File content is downloaded only when accessed
- Directory structure is created as needed

This approach minimizes initial mount time and reduces memory usage.

### Caching

Files accessed through the mount are cached locally to improve read performance for subsequent accesses. This is particularly beneficial when repeatedly accessing the same files.

Sources: [src/server/pfs/fuse/loopback.go:578-665]()

## Limitations and Platform Considerations

### Write Limitations

- You cannot mount output branches in write mode (branches with provenance)
- You cannot mount specific commits in write mode
- Write operations may fail if you don't have appropriate permissions

### Platform Support

- FUSE integration is supported on Linux and macOS
- Windows is not supported as it doesn't use FUSE
- Some cloud environments may have restrictions that prevent FUSE mounts

### Performance Considerations

- Large files (>1GB) may experience slower access times
- Operations on many small files may be slower than with native file systems
- Network latency can impact performance, especially for write operations

Sources: [src/server/pfs/fuse/options.go:92-119](), [src/server/pfs/fuse/fuse_test.go:73-85]()

## Integration with Jupyter

Pachyderm provides a Jupyter extension that leverages FUSE integration to make PFS data available within Jupyter Notebooks. This allows data scientists to directly work with Pachyderm data in their notebooks.

```mermaid
flowchart TD
    subgraph "Jupyter Environment"
        Notebooks["Jupyter Notebooks"]
        JupyterExt["Pachyderm Jupyter Extension"]
        PFSMount["PFS Mount at /pfs"]
    end

    subgraph "Pachyderm"
        PachClient["Pachyderm Client"]
        PFS["Pachyderm File System"]
    end

    Notebooks --> JupyterExt
    JupyterExt --> PachClient
    PachClient --> PFS
    JupyterExt --> PFSMount
    PFSMount <--> PFS
```

The Jupyter extension:
- Uses the environment variable `PFS_MOUNT_DIR` (default: `/pfs`) to specify where to mount PFS
- Allows notebook users to browse and manipulate Pachyderm data directly
- Integrates with Pachyderm's authentication system

Sources: [jupyter-extension/Dockerfile:3-19](), [jupyter-extension/jupyterlab_pachyderm/env.py:1-21]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Mount fails with permission errors | Ensure you have the necessary file system permissions at the mount point |
| "FUSE device not found" error | Make sure FUSE is installed on your system (`apt-get install fuse` on Debian/Ubuntu) |
| Files not appearing in mount | Verify that your repository exists and contains files |
| Write operations fail | Check if you're mounting with `--write` flag and have appropriate permissions |
| Mount performance is slow | Consider mounting specific subdirectories instead of entire repositories |

### Checking Mount Status

To check if your FUSE mount is working correctly:

```bash
mount | grep pfs
```

This will show all active Pachyderm FUSE mounts on your system.

Sources: [src/server/pfs/cmds/mount_unix.go:114-117]()

## Use Cases

### Local Development with Pachyderm Data

Developers can mount Pachyderm repositories to directly work with data files during development without having to export/import data.

### Data Exploration and Analysis

Data scientists can mount repositories to explore datasets using familiar tools and perform analysis without downloading data locally.

### Integration with Local Tools

Applications that require file system access can work directly with Pachyderm data through the FUSE mount.

### Efficient File Editing

For text files or code stored in Pachyderm, the FUSE mount provides a convenient way to make edits using preferred text editors or IDEs.

---

# Page: S3 Gateway

# S3 Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/pfs/s3/auth.go](src/server/pfs/s3/auth.go)
- [src/server/pfs/s3/bucket.go](src/server/pfs/s3/bucket.go)
- [src/server/pfs/s3/driver.go](src/server/pfs/s3/driver.go)
- [src/server/pfs/s3/error.go](src/server/pfs/s3/error.go)
- [src/server/pfs/s3/master_test.go](src/server/pfs/s3/master_test.go)
- [src/server/pfs/s3/multipart.go](src/server/pfs/s3/multipart.go)
- [src/server/pfs/s3/object.go](src/server/pfs/s3/object.go)
- [src/server/pfs/s3/s3.go](src/server/pfs/s3/s3.go)
- [src/server/pfs/s3/service.go](src/server/pfs/s3/service.go)
- [src/server/pfs/s3/util_test.go](src/server/pfs/s3/util_test.go)
- [src/server/pfs/s3/worker_test.go](src/server/pfs/s3/worker_test.go)

</details>



The S3 Gateway provides an Amazon S3-compatible API for accessing data stored in the Pachyderm File System (PFS). This allows users to interact with Pachyderm repositories using standard S3 client libraries and tools, without needing to use the Pachyderm API or CLI directly. 

For more information about the underlying Pachyderm File System, see [PFS Data Model](#3.1).

## Architecture

The S3 Gateway integrates with Pachyderm's file system (PFS) by mapping S3 operations to corresponding PFS operations. It runs as a service within Pachyderm and translates S3 API requests into equivalent Pachyderm operations.

```mermaid
graph TD
    subgraph "Client Applications"
        S3Clients["S3 Clients"]
        S3CLI["S3 CLI Tools"]
        Apps["Applications using S3 SDKs"]
    end

    subgraph "S3 Gateway"
        Router["HTTP Router"]
        Controller["S3 Controller"]
        Driver["Driver\n(Master or Worker)"]
        Auth["Auth Handler"]
    end

    subgraph "Pachyderm File System"
        PFS["PFS API"]
        Repos["Repositories"]
        Branches["Branches"]
        Commits["Commits"]
    end

    S3Clients -->|"S3 API\nRequests"| Router
    S3CLI -->|"S3 API\nRequests"| Router
    Apps -->|"S3 API\nRequests"| Router
    
    Router -->|"Routes Requests"| Controller
    Controller -->|"Validates Requests"| Auth
    Controller -->|"Maps S3 to PFS"| Driver
    Driver -->|"PFS API Calls"| PFS
    
    PFS --> Repos
    Repos --> Branches
    Branches --> Commits
```

Sources: [src/server/pfs/s3/s3.go:80-110](), [src/server/pfs/s3/s3.go:123-175]()

### Key Components

The S3 Gateway consists of several key components:

1. **HTTP Router**: Routes incoming S3 API requests to the appropriate handlers
2. **S3 Controller**: Processes S3 API requests and translates them to PFS operations
3. **Driver**: Defines how S3 buckets map to PFS repositories and branches
4. **Auth Handler**: Manages authentication and authorization of S3 requests

```mermaid
classDiagram
    class controller {
        +project string
        +repo string
        +maxAllowedParts int
        +driver Driver
        +clientFactory ClientFactory
        +requestClient(r *http.Request)
        +GetObject()
        +PutObject()
        +ListObjects()
        +CreateBucket()
        +DeleteBucket()
    }

    class Driver {
        <<interface>>
        +listBuckets()
        +bucket()
        +bucketCapabilities()
        +canModifyBuckets()
    }

    class MasterDriver {
        +listBuckets()
        +bucket()
        +bucketCapabilities()
        +canModifyBuckets()
    }

    class WorkerDriver {
        +inputBuckets []*Bucket
        +outputBucket *Bucket
        +namesMap map[string]*Bucket
        +listBuckets()
        +bucket()
        +bucketCapabilities()
        +canModifyBuckets()
    }

    class S3Server {
        +Server *http.Server
        +routerMap map[string]*mux.Router
        +ContainsRouter()
        +AddRouter()
        +RemoveRouter()
    }

    Driver <|.. MasterDriver
    Driver <|.. WorkerDriver
    controller --> Driver
    S3Server --> controller
```

Sources: [src/server/pfs/s3/s3.go:25-58](), [src/server/pfs/s3/driver.go:21-34](), [src/server/pfs/s3/driver.go:44-143](), [src/server/pfs/s3/driver.go:145-228]()

## Driver Types

The S3 Gateway has two primary operational modes, implemented as different drivers:

### Master Driver

The Master Driver is used in the main Pachyderm daemon (pachd) and provides access to all repositories and branches in the system. It allows users to:

- View all repositories as S3 buckets
- Create new repositories as S3 buckets
- Access historical commits through versioning support

In Master mode, buckets follow a specific naming convention to map to PFS repositories and branches:

`[commitID.]branchName.repoName[.projectName]`

For example:
- `master.myrepo` - the `master` branch of repository `myrepo` in the default project
- `develop.myrepo` - the `develop` branch of repository `myrepo` in the default project
- `master.myrepo.myproject` - the `master` branch of `myrepo` in project `myproject`
- `abc123.master.myrepo` - specific commit `abc123` in the `master` branch of `myrepo`

Sources: [src/server/pfs/s3/driver.go:44-143](), [src/server/pfs/s3/driver.go:72-115]()

### Worker Driver

The Worker Driver is used in Pachyderm worker pods and provides limited access to specific repositories:

- Input repositories (read-only)
- Output repository (write-only)
- Custom bucket naming without the branch.repo convention

This enables pipeline code to read inputs and write outputs using standard S3 clients, simplifying development and enabling language-agnostic data processing.

Sources: [src/server/pfs/s3/driver.go:145-228](), [src/server/pfs/s3/worker_test.go:224-290]()

## Bucket Operations

The S3 Gateway implements standard S3 bucket operations, mapping them to corresponding PFS operations:

| S3 Operation | PFS Equivalent | Notes |
|--------------|----------------|-------|
| ListBuckets | ListRepo + ListBranch | Lists all available repositories and branches as buckets |
| CreateBucket | CreateRepo + CreateBranch | Creates a new repository and branch |
| DeleteBucket | DeleteBranch + DeleteRepo | Deletes a branch and if it's the last branch, the repo |
| GetBucketVersioning | - | Returns versioning status (always enabled for Master Driver) |

Sources: [src/server/pfs/s3/bucket.go:37-301](), [src/server/pfs/s3/service.go:13-26]()

## Object Operations

The S3 Gateway implements standard S3 object operations, mapping them to corresponding PFS file operations:

| S3 Operation | PFS Equivalent | Notes |
|--------------|----------------|-------|
| ListObjects | GlobFile | Lists files within a repository |
| GetObject | GetFile | Retrieves file contents |
| PutObject | PutFile | Writes file contents |
| DeleteObject | DeleteFile | Removes a file |
| CopyObject | CopyFile | Copies files between locations |

Sources: [src/server/pfs/s3/object.go:20-216](), [src/server/pfs/s3/bucket.go:53-141]()

### Multipart Upload Support

The S3 Gateway supports multipart uploads for handling large files efficiently:

```mermaid
sequenceDiagram
    participant Client as "S3 Client"
    participant Gateway as "S3 Gateway"
    participant PFS as "PFS"
    
    Client->>Gateway: InitMultipart (bucket, key)
    Gateway->>PFS: Create .keep file in multipart repo
    Gateway->>Client: Return uploadID
    
    loop For each part
        Client->>Gateway: UploadMultipartChunk (bucket, key, uploadID, partNumber)
        Gateway->>PFS: PutFile in multipart repo
        Gateway->>Client: Return ETag
    end
    
    Client->>Gateway: CompleteMultipart (bucket, key, uploadID, parts)
    Gateway->>PFS: Assemble parts into final file
    Gateway->>PFS: Copy to target location
    Gateway->>PFS: Delete multipart data
    Gateway->>Client: Return completion status
```

Sources: [src/server/pfs/s3/multipart.go:153-382]()

## Authentication

The S3 Gateway integrates with Pachyderm's authentication system:

- When Pachyderm auth is enabled, the S3 access key is used as the Pachyderm auth token
- When Pachyderm auth is disabled, any credentials are accepted
- Secret keys are not used for authentication (but many S3 clients require one to be specified)

```mermaid
sequenceDiagram
    participant Client as "S3 Client"
    participant Gateway as "S3 Gateway"
    participant Auth as "Pachyderm Auth"
    
    Client->>Gateway: S3 Request with AccessKey
    Gateway->>Auth: WhoAmI request with AccessKey as token
    
    alt Auth Enabled and Valid
        Auth->>Gateway: Valid user info
        Gateway->>Client: Process request with user permissions
    else Auth Disabled
        Auth->>Gateway: Auth not activated error
        Gateway->>Client: Process request without auth checks
    else Invalid Auth
        Auth->>Gateway: Auth error
        Gateway->>Client: Authentication failed response
    end
```

Sources: [src/server/pfs/s3/auth.go:16-53]()

## Limitations and Differences from S3

The S3 Gateway implementation has some differences from standard S3:

1. **Versioning**:
   - Versioning is always enabled in Master mode and cannot be disabled
   - Versioning is not supported in Worker mode

2. **Multipart Operations**:
   - Each part (except the last) must be at least 5MB, as per S3 specifications

3. **Unsupported Features**:
   - ListObjectVersions is not implemented
   - Bucket policies, ACLs, and lifecycle rules are not supported
   - CORS configuration is not supported

Sources: [src/server/pfs/s3/bucket.go:248-254](), [src/server/pfs/s3/multipart.go:260-263]()

## Usage with S3 Clients

S3 Gateway can be used with any standard S3 client. Here are configuration guidelines:

- **Endpoint**: The Pachyderm S3 Gateway address (e.g., `http://localhost:30600`)
- **Access Key**: Your Pachyderm auth token (when auth is enabled)
- **Secret Key**: Can be set to any value (not used for authentication)
- **Region**: Can be any value (not used)
- **Path Style**: Must be enabled (the S3 Gateway does not support virtual-hosted style URLs)

Many S3 clients require both access and secret keys even though the S3 Gateway only uses the access key for authentication.

Sources: [src/server/pfs/s3/s3.go:80-93]()

## Examples of S3 Gateway Bucket Capabilities

The behavior of the S3 Gateway differs between Master and Worker modes and depends on whether buckets are for input or output:

| Driver Mode | Bucket Type | Read Access | Write Access | Version Support |
|-------------|-------------|-------------|--------------|-----------------|
| Master      | All Buckets | Yes         | Yes          | Yes             |
| Worker      | Input Bucket| Yes         | No           | No              |
| Worker      | Output Bucket| No          | Yes          | No              |

Sources: [src/server/pfs/s3/driver.go:127-139](), [src/server/pfs/s3/driver.go:209-225]()

## Error Handling

The S3 Gateway translates PFS errors into appropriate S3 errors to maintain S3 API compatibility:

| PFS Error | S3 Equivalent |
|-----------|---------------|
| RepoNotFound | NoSuchBucket |
| BranchNotFound | NoSuchBucket |
| FileNotFound | NoSuchKey |
| InvalidPathError | InvalidFilePath |
| WriteToOutputBranchError | WriteToOutputBranch |

Sources: [src/server/pfs/s3/error.go:10-33]()

## Implementation Details

The S3 Gateway is built using:

1. The "s2" library - A Go-based S3 server implementation
2. Gorilla Mux - For HTTP routing
3. Pachyderm's PFS client - For interacting with the Pachyderm file system

The implementation is designed to be stateless, with each request creating a new Pachyderm client using the provided client factory.

Sources: [src/server/pfs/s3/s3.go:93-109](), [src/server/pfs/s3/s3.go:60-77]()

---

# Page: Pipeline Processing System (PPS)

# Pipeline Processing System (PPS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto-docs.json](proto-docs.json)
- [proto-docs.md](proto-docs.md)
- [python-sdk/pachyderm_sdk/api/pfs/__init__.py](python-sdk/pachyderm_sdk/api/pfs/__init__.py)
- [python-sdk/pachyderm_sdk/api/pjs/__init__.py](python-sdk/pachyderm_sdk/api/pjs/__init__.py)
- [python-sdk/pachyderm_sdk/api/pps/__init__.py](python-sdk/pachyderm_sdk/api/pps/__init__.py)
- [src/client/option.go](src/client/option.go)
- [src/client/pfs_file.go](src/client/pfs_file.go)
- [src/internal/client/pfs.go](src/internal/client/pfs.go)
- [src/internal/client/pps.go](src/internal/client/pps.go)
- [src/internal/jsonschema/BUILD.bazel](src/internal/jsonschema/BUILD.bazel)
- [src/internal/jsonschema/pfs_v2/CommitInfo.schema.json](src/internal/jsonschema/pfs_v2/CommitInfo.schema.json)
- [src/internal/jsonschema/pfs_v2/CommitSetInfo.schema.json](src/internal/jsonschema/pfs_v2/CommitSetInfo.schema.json)
- [src/internal/jsonschema/pps_v2/PipelineInfo.schema.json](src/internal/jsonschema/pps_v2/PipelineInfo.schema.json)
- [src/internal/jsonschema/pps_v2/PipelineInfos.schema.json](src/internal/jsonschema/pps_v2/PipelineInfos.schema.json)
- [src/internal/ppsutil/util.go](src/internal/ppsutil/util.go)
- [src/openapi/pachyderm_api.swagger.json](src/openapi/pachyderm_api.swagger.json)
- [src/pfs/pfs.pb.validate.go](src/pfs/pfs.pb.validate.go)
- [src/pfs/pfs.pb.zap.go](src/pfs/pfs.pb.zap.go)
- [src/pjs/pjs.pb.go](src/pjs/pjs.pb.go)
- [src/pjs/pjs.pb.validate.go](src/pjs/pjs.pb.validate.go)
- [src/pjs/pjs.pb.zap.go](src/pjs/pjs.pb.zap.go)
- [src/pjs/pjs.proto](src/pjs/pjs.proto)
- [src/pps/pps.pb.go](src/pps/pps.pb.go)
- [src/pps/pps.pb.validate.go](src/pps/pps.pb.validate.go)
- [src/pps/pps.pb.zap.go](src/pps/pps.pb.zap.go)
- [src/pps/pps.proto](src/pps/pps.proto)
- [src/server/pps/server/api_server_test.go](src/server/pps/server/api_server_test.go)
- [src/server/pps/server/infra_driver.go](src/server/pps/server/infra_driver.go)
- [src/server/pps/server/kube_driver.go](src/server/pps/server/kube_driver.go)
- [src/server/pps/server/master.go](src/server/pps/server/master.go)
- [src/server/pps/server/monitor.go](src/server/pps/server/monitor.go)
- [src/server/pps/server/pipeline_controller.go](src/server/pps/server/pipeline_controller.go)
- [src/server/pps/server/pipeline_state_driver.go](src/server/pps/server/pipeline_state_driver.go)
- [src/server/pps/server/poller.go](src/server/pps/server/poller.go)
- [src/server/pps/server/s3g_sidecar.go](src/server/pps/server/s3g_sidecar.go)
- [src/server/pps/server/s3g_sidecar_test.go](src/server/pps/server/s3g_sidecar_test.go)
- [src/server/worker/common/common.go](src/server/worker/common/common.go)
- [src/server/worker/common/common.pb.go](src/server/worker/common/common.pb.go)
- [src/server/worker/common/common.proto](src/server/worker/common/common.proto)
- [src/server/worker/datum/datum.go](src/server/worker/datum/datum.go)
- [src/server/worker/datum/iterator.go](src/server/worker/datum/iterator.go)
- [src/server/worker/datum/iterator_bench_test.go](src/server/worker/datum/iterator_bench_test.go)
- [src/server/worker/datum/iterator_test.go](src/server/worker/datum/iterator_test.go)
- [src/server/worker/datum/option.go](src/server/worker/datum/option.go)
- [src/server/worker/driver/driver.go](src/server/worker/driver/driver.go)
- [src/server/worker/driver/driver_test.go](src/server/worker/driver/driver_test.go)
- [src/server/worker/driver/driver_unix.go](src/server/worker/driver/driver_unix.go)
- [src/server/worker/driver/driver_windows.go](src/server/worker/driver/driver_windows.go)
- [src/server/worker/logs/logger.go](src/server/worker/logs/logger.go)
- [src/server/worker/pipeline/service/BUILD.bazel](src/server/worker/pipeline/service/BUILD.bazel)
- [src/server/worker/pipeline/service/service.go](src/server/worker/pipeline/service/service.go)
- [src/server/worker/pipeline/transform/common_test.go](src/server/worker/pipeline/transform/common_test.go)
- [src/server/worker/pipeline/transform/registry.go](src/server/worker/pipeline/transform/registry.go)
- [src/server/worker/pipeline/transform/status.go](src/server/worker/pipeline/transform/status.go)
- [src/server/worker/pipeline/transform/transform_test.go](src/server/worker/pipeline/transform/transform_test.go)
- [src/server/worker/pipeline/transform/worker.go](src/server/worker/pipeline/transform/worker.go)
- [src/server/worker/stats/stats_test.go](src/server/worker/stats/stats_test.go)
- [src/typescript/pfs/pfs.pb.ts](src/typescript/pfs/pfs.pb.ts)
- [src/typescript/pjs/pjs.pb.ts](src/typescript/pjs/pjs.pb.ts)
- [src/typescript/pps/pps.pb.ts](src/typescript/pps/pps.pb.ts)

</details>



The Pipeline Processing System (PPS) is the core component of Pachyderm responsible for executing data transformations. It manages the lifecycle of pipelines, schedules and executes jobs, and coordinates the worker processes that run user code on data. This document explains the architecture and operations of PPS, focusing on its internal components and how they interact.

For information about creating and managing pipelines from a user perspective, see [Pipeline Concepts](#4.1) and [Pipeline Specification](#4.2).

## Architecture Overview

PPS consists of several key components that work together to process data through user-defined pipelines:

```mermaid
graph TD
    subgraph "PPS Control Plane"
        PPSMaster["ppsMaster"] -->|"Spawns & Manages"| PipelineCtrl["pipelineController"]
        PPSMaster -->|"Manages"| Poller["Pipeline Poller"]
        PPSMaster -->|"Monitors"| PodPoller["Pod Poller"]
        PipelineCtrl -->|"Controls"| KubeDriver["InfraDriver (Kubernetes)"]
        PipelineCtrl -->|"Updates"| StateDriver["PipelineStateDriver"]
    end

    subgraph "State Management"
        StateDriver -->|"Reads/Writes"| PipelineInfo["PipelineInfo DB"]
        StateDriver -->|"Manages"| States["Pipeline States"]
        States --> STARTING["STARTING"]
        States --> RUNNING["RUNNING"]
        States --> RESTARTING["RESTARTING"]
        States --> FAILURE["FAILURE"]
        States --> PAUSED["PAUSED"]
        States --> STANDBY["STANDBY"]
        States --> CRASHING["CRASHING"]
    end

    subgraph "Pipeline Execution"
        KubeDriver -->|"Creates"| Workers["Worker Pods"]
        Workers -->|"Contains"| UserContainer["User Container"]
        Workers -->|"Contains"| SidecarContainer["Sidecar Container"]
        SidecarContainer --> S3G["S3 Gateway (optional)"]
        Workers -->|"Process"| Datums["Datums"]
    end

    subgraph "Resource Access"
        Workers -->|"Reads From"| PFSInput["PFS Input Data"]
        Workers -->|"Writes To"| PFSOutput["PFS Output Repo"]
    end
```

Sources: [src/server/pps/server/master.go:138-225](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/master.go), [src/server/pps/server/pipeline_controller.go:214-257](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go)

### Key Components

1. **PPS Master**: The central controller that manages the entire PPS subsystem. It spawns pipeline controllers and manages various monitors.

2. **Pipeline Controller**: Manages individual pipeline lifecycles, handling state transitions, scaling operations, and resource management.

3. **Infrastructure Driver**: Abstracts interactions with Kubernetes to create and manage pipeline worker resources.

4. **Pipeline State Driver**: Handles state transitions and persistence for pipelines.

5. **Worker Pods**: The Kubernetes pods that execute user code on data chunks (datums).

Sources: [src/server/pps/server/master.go:104-136](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/master.go), [src/server/pps/server/pipeline_controller.go:214-257](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go)

## Pipeline Lifecycle

A pipeline goes through various states throughout its lifetime. The Pipeline Controller monitors and manages these state transitions:

```mermaid
stateDiagram-v2
    [*] --> STARTING: CreatePipeline
    
    STARTING --> RUNNING: Resources Ready
    STARTING --> STANDBY: Autoscaling & No Input
    STARTING --> PAUSED: Pipeline Stopped
    
    RUNNING --> STANDBY: No Commits to Process
    RUNNING --> CRASHING: Worker Failures
    RUNNING --> PAUSED: User Stops Pipeline
    RUNNING --> RESTARTING: RC Missing
    
    STANDBY --> RUNNING: New Commit Arrives
    STANDBY --> PAUSED: User Stops Pipeline
    
    CRASHING --> RUNNING: Workers Healthy
    CRASHING --> PAUSED: User Stops Pipeline
    
    PAUSED --> RUNNING: User Starts Pipeline
    PAUSED --> STANDBY: Autoscaling & Started
    
    RESTARTING --> RUNNING: Resources Recreated
    
    RUNNING --> FAILURE: Unrecoverable Error
    STANDBY --> FAILURE: Unrecoverable Error
    CRASHING --> FAILURE: Unrecoverable Error
    RESTARTING --> FAILURE: Unrecoverable Error
    
    FAILURE --> [*]: Pipeline Deleted
    PAUSED --> [*]: Pipeline Deleted
    RUNNING --> [*]: Pipeline Deleted
    STANDBY --> [*]: Pipeline Deleted
```

Sources: [src/pps/pps.proto:212-252](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto), [src/server/pps/server/pipeline_controller.go:389-486](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go)

### Pipeline State Descriptions

| State | Description |
|-------|-------------|
| `PIPELINE_STARTING` | Initial state after pipeline creation. PipelineInfo and spec commit exist, but resources may not be fully created. |
| `PIPELINE_RUNNING` | Pipeline is running normally with all required resources created. |
| `PIPELINE_RESTARTING` | Pipeline is restarting after an error. In exponential backoff before retry. |
| `PIPELINE_FAILURE` | Pipeline has encountered unrecoverable errors and won't be retried. Requires manual intervention. |
| `PIPELINE_PAUSED` | Pipeline has been explicitly stopped by the user. |
| `PIPELINE_STANDBY` | Pipeline is functional but has no data to process. Used with auto-scaling to save resources. |
| `PIPELINE_CRASHING` | Pipeline's workers are failing or unable to come up. May resolve itself. |

Sources: [src/pps/pps.proto:212-252](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

## Job Execution Flow

When a new commit is created in a pipeline's input repository, PPS creates and executes a job to process that data:

```mermaid
sequenceDiagram
    participant PFS as "PFS System"
    participant PPS as "PPS Master"
    participant PC as "Pipeline Controller"
    participant Monitor as "Pipeline Monitor"
    participant Worker as "Worker Pods"
    participant Output as "Output Repository"
    
    PFS->>PPS: New Commit Notification
    Note over PPS,PC: If pipeline in STANDBY
    Monitor->>PC: Wake Pipeline (STANDBY->RUNNING)
    PC->>Worker: Scale Up Workers
    
    PPS->>+Worker: Create Job
    Worker->>Worker: Load JobInfo
    Worker->>Worker: Wait for Input Commits Ready
    Worker->>Worker: Update Job State to RUNNING
    
    Note over Worker: Process Datums
    Worker->>Worker: Create Parallel Datums
    Worker->>Worker: Create Datum Sets
    Worker->>Worker: Process Datum Sets
    
    alt No errors during processing
        Worker->>Output: Store Output
        Worker->>PPS: Update Job Stats
        Worker->>-PPS: Set Job to SUCCESS
    else Errors during processing
        Worker->>PPS: Set Job to FAILURE
    end
```

Sources: [src/server/worker/driver/driver.go:106-204](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/driver/driver.go), [src/server/worker/pipeline/transform/registry.go:106-204](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/pipeline/transform/registry.go), [src/server/pps/server/monitor.go:86-241](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/monitor.go)

### Job States

Jobs progress through various states during execution:

| State | Description |
|-------|-------------|
| `JOB_CREATED` | Initial state when job is created |
| `JOB_STARTING` | Job is starting but not yet processing data |
| `JOB_RUNNING` | Job is actively processing datums |
| `JOB_EGRESSING` | Job is egressing data to external storage |
| `JOB_FINISHING` | Job is completing successful execution |
| `JOB_SUCCESS` | Job has completed successfully |
| `JOB_FAILURE` | Job has failed due to errors |
| `JOB_KILLED` | Job was manually stopped |
| `JOB_UNRUNNABLE` | Job cannot run due to upstream pipeline failures |

Sources: [src/pps/pps.proto:32-45](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

## Worker Architecture

Workers are the components responsible for executing user code on datums. Each worker runs in a Kubernetes pod with at least two containers:

```mermaid
graph TD
    subgraph "Worker Pod"
        User["User Container"]
        Sidecar["Sidecar Container"]
        
        Sidecar -->|"Manages"| InputData["Input Data"]
        Sidecar -->|"Monitors"| User
        Sidecar -->|"Collects"| Logs["User Logs"]
        
        User -->|"Reads"| InputDir["/pfs/inputRepo"]
        User -->|"Writes"| OutputDir["/pfs/out"]
        
        subgraph "Optional Components"
            S3Gateway["S3 Gateway"]
            Sidecar -->|"May run"| S3Gateway
            S3Gateway -->|"Serves"| S3API["S3 API"]
        end
    end
    
    subgraph "Kubernetes"
        ResourceMgmt["Resource Management"]
        ResourceMgmt -->|"Applies"| ResourceLimits["Resource Limits"]
        ResourceLimits -->|"Constrains"| User
        ResourceLimits -->|"Constrains"| Sidecar
    end
    
    subgraph "Storage"
        InputData -->|"Fetched from"| PFS["PFS Storage"]
        OutputDir -->|"Committed to"| PFS
    end
```

Sources: [src/server/worker/driver/driver.go:58-102](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/driver/driver.go), [src/server/pps/server/s3g_sidecar.go:35-107](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/s3g_sidecar.go)

### Worker Components

1. **User Container**: Executes the user-defined code on input data.

2. **Sidecar Container**: Manages the worker's lifecycle, including:
   - Fetching input data
   - Monitoring the user container
   - Collecting logs
   - Uploading output data

3. **S3 Gateway (Optional)**: Provides S3-compatible API access to pipeline data when `s3: true` is specified in input repository configurations.

Sources: [src/server/worker/driver/driver.go:63-102](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/driver/driver.go), [src/server/pps/server/s3g_sidecar.go:35-107](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/s3g_sidecar.go)

## Datum Processing

Datums are the basic units of parallelization in Pachyderm. The system distributes datums across available workers for processing:

```mermaid
graph TD
    subgraph "Datum Flow"
        Input["Input Repositories"] -->|"Create"| DI["Datum Iterator"]
        DI -->|"Partitions"| DS["Datum Sets"]
        DS -->|"Assigned to"| Workers["Worker Pods"]
        Workers -->|"Process each"| Datums["Individual Datums"]
        Datums -->|"Output combines to"| Job["Job Output"]
    end
    
    subgraph "Datum States"
        D_Unknown["UNKNOWN"]
        D_Starting["STARTING"]
        D_Skipped["SKIPPED"]
        D_Success["SUCCESS"]
        D_Failed["FAILED"]
        D_Recovered["RECOVERED"]
    end
    
    subgraph "Datum Processing Steps"
        Workers -->|"Step 1"| Download["Download Input"]
        Download -->|"Step 2"| Process["Process Datum"]
        Process -->|"Step 3"| Upload["Upload Output"]
    end
```

Sources: [src/server/worker/datum/datum.go:1-20](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/datum/datum.go), [src/server/worker/datum/iterator.go:27-35](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/datum/iterator.go), [src/pps/pps.proto:102-131](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

### Datum-Related Concepts

1. **Datum**: A logical unit of data to be processed together, such as a single file or a group of files.

2. **Datum Set**: A collection of datums that are processed together for efficiency.

3. **Datum Iterator**: Iterates through input repositories to identify and create datums.

4. **Datum States**:
   - `UNKNOWN`: Initial or not part of a job
   - `STARTING`: Datum processing is starting
   - `SKIPPED`: Datum was skipped (output already exists)
   - `SUCCESS`: Datum processed successfully
   - `FAILED`: Datum processing failed
   - `RECOVERED`: Datum recovered from a previous failure

Sources: [src/pps/pps.proto:102-131](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto), [src/server/worker/datum/iterator.go:27-35](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/datum/iterator.go)

## S3 Gateway Integration

PPS includes a feature to serve pipeline data through an S3-compatible API, allowing tools that use S3 to directly access data:

```mermaid
graph TD
    subgraph "S3 Gateway System"
        S3Master["s3gSidecar (Master)"] -->|"Watches"| Jobs["Jobs"]
        S3Master -->|"Creates per-job"| K8sService["Kubernetes Service"]
        
        Worker["Worker Pod"] -->|"Runs"| S3Instance["s3gSidecar (Instance)"]
        S3Instance -->|"Serves"| S3API["S3 API"]
        
        Client["S3 Client"] -->|"Connects to"| K8sService
        K8sService -->|"Routes to"| S3API
    end
    
    subgraph "Data Access Paths"
        S3API -->|"Input Data"| InputPath["http://<pipeline>-s3.<namespace>/<job-id>.<input>/*"]
        S3API -->|"Output Data"| OutputPath["http://<pipeline>-s3.<namespace>/<job-id>.out/*"]
    end
```

Sources: [src/server/pps/server/s3g_sidecar.go:35-164](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/s3g_sidecar.go), [src/pps/pps.proto:100-127](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

### S3 Gateway Features

1. **Per-Job S3 Endpoints**: Each job gets its own S3 endpoint for accessing input and output data.

2. **Input Repository Access**: When a PFS input has `s3: true` set, the data is served via S3 API rather than mounted.

3. **S3 Output Mode**: When `s3_out: true` is set on a pipeline, workers provide an S3 endpoint for writing output data.

Sources: [src/server/pps/server/s3g_sidecar.go:35-107](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/s3g_sidecar.go), [src/pps/pps.proto:100-127](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

## Pipeline Monitoring System

PPS includes multiple monitoring subsystems to ensure pipelines operate correctly:

```mermaid
graph TD
    subgraph "PPS Monitoring"
        Master["PPS Master"]
        
        Master -->|"Starts"| PipelinePoller["Pipeline Poller"]
        Master -->|"Starts"| PodPoller["Pod Poller"]
        Master -->|"Starts"| PipelineWatcher["Pipeline Watcher"]
        
        PipelineCtrl["Pipeline Controller"] -->|"Starts"| PipelineMonitor["Pipeline Monitor"]
        PipelineCtrl -->|"Starts when needed"| CrashingMonitor["Crashing Monitor"]
        
        PipelinePoller -->|"Polls"| PipelinesDB["Pipelines Collection"]
        PodPoller -->|"Polls"| K8sPods["Kubernetes Pods"]
        PipelineWatcher -->|"Watches"| PipelineEvents["Pipeline Events"]
        
        PipelineMonitor -->|"Manages"| Standby["Standby Mode"]
        PipelineMonitor -->|"Creates"| CronCommits["Cron Commits"]
        
        CrashingMonitor -->|"Checks"| WorkerHealth["Worker Health"]
        CrashingMonitor -->|"Recovers from"| CrashState["CRASHING State"]
    end
```

Sources: [src/server/pps/server/poller.go:26-72](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/poller.go), [src/server/pps/server/monitor.go:28-62](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/monitor.go)

### Monitoring Components

1. **Pipeline Poller**: Periodically checks the state of pipelines and triggers updates.

2. **Pod Poller**: Monitors Kubernetes pods for worker status changes.

3. **Pipeline Watcher**: Watches for changes to pipeline specifications.

4. **Pipeline Monitor**: Manages pipeline-specific features:
   - Standby mode activation/deactivation based on input commits
   - Cron input processing
   - Job monitoring

5. **Crashing Monitor**: Specifically watches pipelines in the CRASHING state to detect when they recover.

Sources: [src/server/pps/server/poller.go:26-72](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/poller.go), [src/server/pps/server/monitor.go:86-258](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/monitor.go)

## Autoscaling

PPS includes an autoscaling system that scales workers up when there's work to do and down when idle:

```mermaid
graph TD
    subgraph "Autoscaling System"
        Monitor["Pipeline Monitor"] -->|"Monitors"| Commits["Input Commits"]
        
        Commits -->|"New commit"| ScaleUp["Scale Up Pipeline"]
        ScaleUp -->|"Sets"| Running["PIPELINE_RUNNING"]
        
        Monitor -->|"No commits"| ScaleDown["Scale Down Pipeline"]
        ScaleDown -->|"Sets"| Standby["PIPELINE_STANDBY"]
        
        Running -->|"Creates"| WorkerPods["Worker Pods (parallelism)"]
        Standby -->|"Scales to"| ZeroWorkers["0 Worker Pods"]
    end
```

Sources: [src/server/pps/server/monitor.go:86-241](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/monitor.go), [src/server/pps/server/pipeline_controller.go:388-474](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go)

### Autoscaling Process

1. When a pipeline has `autoscaling: true` set, it begins in the STANDBY state with zero workers.

2. When a new commit arrives on an input repository, the pipeline transitions to RUNNING and scales up workers.

3. After processing all available commits, the pipeline returns to STANDBY and scales down workers.

4. The `scaleUpInterval` property controls the minimum time between scale-up operations to prevent rapid scaling.

Sources: [src/server/pps/server/monitor.go:102-233](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/monitor.go), [src/server/pps/server/pipeline_controller.go:591-607](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go)

## Key Interfaces and Data Structures

### Driver Interfaces

PPS uses two main driver interfaces to abstract underlying infrastructure:

1. **InfraDriver**: Manages Kubernetes resources for pipelines
   - Creates and updates ReplicationControllers
   - Creates pipeline resources
   - Manages worker scaling

2. **PipelineStateDriver**: Manages pipeline state
   - Fetches pipeline state
   - Sets state with transactions
   - Manages state transitions

Sources: [src/server/pps/server/pipeline_controller.go:61-85](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go), [src/server/worker/driver/driver.go:58-90](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/driver/driver.go)

### Core Data Structures

| Structure | Description |
|-----------|-------------|
| `Pipeline` | Reference to a pipeline (project and name) |
| `PipelineInfo` | Complete pipeline specification and status |
| `Job` | Reference to a specific job (pipeline and ID) |
| `JobInfo` | Complete job details including status |
| `Transform` | Defines the user code to execute |
| `PFSInput` | Specifies a PFS repository input configuration |
| `DatumSetSpec` | Controls how datums are grouped for processing |

Sources: [src/pps/pps.proto:334-486](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto), [src/pps/pps.proto:274-319](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

## Conclusion

The Pipeline Processing System (PPS) is the core data processing engine within Pachyderm. It manages the complete lifecycle of pipelines - from creation to execution to scaling and monitoring. By breaking down processing into pipelines and datums, PPS enables efficient parallel processing of data while maintaining a consistent and reliable execution environment.

For more detailed information about specific aspects of the PPS system, refer to the related wiki pages:
- [Pipeline Concepts](#4.1)
- [Pipeline Specification](#4.2)
- [Pipeline Controller](#4.3)
- [Worker Architecture](#4.4)

---

# Page: Pipeline Concepts

# Pipeline Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto-docs.json](proto-docs.json)
- [proto-docs.md](proto-docs.md)
- [python-sdk/pachyderm_sdk/api/pfs/__init__.py](python-sdk/pachyderm_sdk/api/pfs/__init__.py)
- [python-sdk/pachyderm_sdk/api/pjs/__init__.py](python-sdk/pachyderm_sdk/api/pjs/__init__.py)
- [python-sdk/pachyderm_sdk/api/pps/__init__.py](python-sdk/pachyderm_sdk/api/pps/__init__.py)
- [src/internal/jsonschema/BUILD.bazel](src/internal/jsonschema/BUILD.bazel)
- [src/internal/jsonschema/pfs_v2/CommitInfo.schema.json](src/internal/jsonschema/pfs_v2/CommitInfo.schema.json)
- [src/internal/jsonschema/pfs_v2/CommitSetInfo.schema.json](src/internal/jsonschema/pfs_v2/CommitSetInfo.schema.json)
- [src/internal/jsonschema/pps_v2/PipelineInfo.schema.json](src/internal/jsonschema/pps_v2/PipelineInfo.schema.json)
- [src/internal/jsonschema/pps_v2/PipelineInfos.schema.json](src/internal/jsonschema/pps_v2/PipelineInfos.schema.json)
- [src/openapi/pachyderm_api.swagger.json](src/openapi/pachyderm_api.swagger.json)
- [src/pfs/pfs.pb.validate.go](src/pfs/pfs.pb.validate.go)
- [src/pfs/pfs.pb.zap.go](src/pfs/pfs.pb.zap.go)
- [src/pjs/pjs.pb.go](src/pjs/pjs.pb.go)
- [src/pjs/pjs.pb.validate.go](src/pjs/pjs.pb.validate.go)
- [src/pjs/pjs.pb.zap.go](src/pjs/pjs.pb.zap.go)
- [src/pjs/pjs.proto](src/pjs/pjs.proto)
- [src/pps/pps.go](src/pps/pps.go)
- [src/pps/pps.pb.go](src/pps/pps.pb.go)
- [src/pps/pps.pb.validate.go](src/pps/pps.pb.validate.go)
- [src/pps/pps.pb.zap.go](src/pps/pps.pb.zap.go)
- [src/pps/pps.proto](src/pps/pps.proto)
- [src/server/pps/server/api_server_test.go](src/server/pps/server/api_server_test.go)
- [src/typescript/pfs/pfs.pb.ts](src/typescript/pfs/pfs.pb.ts)
- [src/typescript/pjs/pjs.pb.ts](src/typescript/pjs/pjs.pb.ts)
- [src/typescript/pps/pps.pb.ts](src/typescript/pps/pps.pb.ts)

</details>



This page explains the fundamental concepts within Pachyderm's Pipeline Processing System (PPS), including pipeline specifications, jobs, datums, and workers. It covers how pipelines are defined, how they process data, and how they interact with the Pachyderm File System (PFS). For detailed information about pipeline specifications, see [Pipeline Specification](#4.2).

## Overview of Pipelines

A pipeline in Pachyderm is a data transformation that takes data from one or more input repositories and processes it to create output in a corresponding output repository. Pipelines are defined using a specification that describes what code to run, what data to process, and how to parallelize the work.

```mermaid
graph TD
    subgraph "Pipeline System"
        Pipeline["Pipeline Definition"] --> |"Creates"| PipelineController["Pipeline Controller"]
        PipelineController --> |"Manages"| Workers["Worker Pods"]
        Pipeline --> |"Reads from"| InputRepo["Input Repositories"]
        Pipeline --> |"Writes to"| OutputRepo["Output Repository"]
        Workers --> |"Process"| Datums["Datums (Data Units)"]
        Workers --> |"Create"| OutputFiles["Output Files"]
        OutputFiles --> OutputRepo
    end
    
    subgraph "Execution"
        InputRepo --> |"Triggers"| Jobs["Pipeline Jobs"]
        Jobs --> |"Distributes work to"| Workers
    end
```

Sources: [src/pps/pps.proto:426-429](), [src/pps/pps.proto:402-420]()

## Pipeline Specification

A pipeline is defined by a specification, which includes:

1. **Transform**: Defines the container image and commands to run
2. **Input**: Specifies where to get input data
3. **Parallelism**: Controls how much parallel processing should occur
4. **Resource Specifications**: Defines CPU, memory, and GPU requirements
5. **Output Repository**: Where processed data is stored

```mermaid
graph TD
    subgraph "Pipeline Specification"
        Transform["Transform<br>(Image, Commands)"]
        Input["Input<br>(PFS, Cron, Join, Cross, Union, Group)"]
        ParallelismSpec["ParallelismSpec<br>(Worker Parallelism)"]
        ResourceSpec["ResourceSpec<br>(CPU, Memory, GPU)"]
        OutputBranch["Output Branch"]
        DatumSetSpec["Datum Set Specification"]
        SchedulingSpec["Scheduling Specification"]
    end
    
    CreatePipeline["CreatePipelineRequest"] --> Transform
    CreatePipeline --> Input
    CreatePipeline --> ParallelismSpec
    CreatePipeline --> ResourceSpec
    CreatePipeline --> OutputBranch
    CreatePipeline --> DatumSetSpec
    CreatePipeline --> SchedulingSpec
```

Sources: [src/pps/pps.proto:733-780](), [src/pps/pps.proto:239-254](), [src/pps/pps.proto:257-263](), [src/pps/pps.proto:365-380]()

## Pipeline States

Pipelines can exist in different states throughout their lifecycle:

| State | Description |
|-------|-------------|
| PIPELINE_STARTING | Pipeline has been created but not yet picked up by a PPS server |
| PIPELINE_RUNNING | Pipeline is fully functional with a service and RC |
| PIPELINE_RESTARTING | Pipeline is restarting after an error, with exponential backoff |
| PIPELINE_FAILURE | Pipeline has encountered unrecoverable errors |
| PIPELINE_PAUSED | Pipeline has been explicitly paused by the user |
| PIPELINE_STANDBY | Pipeline is functional but there are no commits to process |
| PIPELINE_CRASHING | Pipeline's workers are crashing or failing to come up |

```mermaid
stateDiagram-v2
    [*] --> "PIPELINE_STARTING": Create Pipeline
    "PIPELINE_STARTING" --> "PIPELINE_RUNNING": Setup Complete
    "PIPELINE_RUNNING" --> "PIPELINE_STANDBY": No Input
    "PIPELINE_STANDBY" --> "PIPELINE_RUNNING": New Input
    "PIPELINE_RUNNING" --> "PIPELINE_RESTARTING": Error
    "PIPELINE_RESTARTING" --> "PIPELINE_RUNNING": Retry Success
    "PIPELINE_RESTARTING" --> "PIPELINE_FAILURE": Unrecoverable Error
    "PIPELINE_RUNNING" --> "PIPELINE_PAUSED": User Pause
    "PIPELINE_PAUSED" --> "PIPELINE_RUNNING": User Resume
    "PIPELINE_RUNNING" --> "PIPELINE_CRASHING": Worker Failures
    "PIPELINE_CRASHING" --> "PIPELINE_RUNNING": Workers Stable
```

Sources: [src/pps/pps.proto:339-363](), [src/pps/pps.pb.go:212-263]()

## Pipeline Types

Pachyderm supports different types of pipelines for different use cases:

| Type | Description |
|------|-------------|
| PIPELINE_TYPE_TRANSFORM | Standard data processing pipeline |
| PIPELINE_TYPE_SPOUT | Pipeline that ingests data from external sources |
| PIPELINE_TYPE_SERVICE | Pipeline that runs continuously and can serve requests |

Sources: [src/pps/pps.proto:424-429](), [src/pps/pps.pb.go:396-446]()

## Input Types

Pipelines can process data from various input sources and compositions:

### PFS Input

Reads data from a Pachyderm File System repository.

```
Input: {
  pfs: {
    repo: "data",
    branch: "master",
    glob: "/*",
    name: "data"
  }
}
```

### Cron Input

Generates time-based data inputs.

```
Input: {
  cron: {
    name: "tick",
    spec: "0 * * * *",  // Every hour
    repo: "tick",
  }
}
```

### Composition Inputs

- **Join**: Combines files with matching paths from different inputs
- **Group**: Groups files with the same group key
- **Cross**: Creates the cross product of inputs
- **Union**: Unions files from multiple inputs

```mermaid
graph TD
    subgraph "Input Types"
        PFSInput["PFS Input<br>(Repository Data)"]
        CronInput["Cron Input<br>(Time-Based)"]
        
        subgraph "Composition Inputs"
            JoinInput["Join Input<br>(Match on Key)"]
            GroupInput["Group Input<br>(Group by Key)"]
            CrossInput["Cross Input<br>(Cross Product)"]
            UnionInput["Union Input<br>(Combine All)"]
        end
    end
    
    Input --> PFSInput
    Input --> CronInput
    Input --> JoinInput
    Input --> GroupInput
    Input --> CrossInput
    Input --> UnionInput
```

Sources: [src/pps/pps.proto:100-128](), [src/pps/pps.proto:130-140](), [src/pps/pps.proto:143-151]()

## Transform

The transform specifies how to process data. It includes:

- **Image**: The Docker image containing the processing code
- **Cmd**: The command to run
- **Env**: Environment variables
- **Secrets**: Kubernetes secrets for secure data access
- **User**: User to run the command as
- **Working Directory**: Directory to run the command in

```
Transform: {
  image: "example/transform:latest",
  cmd: ["python", "/code/process.py"],
  env: {"DEBUG": "true"},
  working_dir: "/code"
}
```

Sources: [src/pps/pps.proto:26-43]()

## Jobs

Jobs are created when pipelines need to process new input data. They represent a specific execution of a pipeline's transform on a specific set of input data.

### Job States

| State | Description |
|-------|-------------|
| JOB_CREATED | Job has been created but not started |
| JOB_STARTING | Job is initializing |
| JOB_RUNNING | Job is processing data |
| JOB_FAILURE | Job failed due to errors |
| JOB_SUCCESS | Job successfully completed |
| JOB_KILLED | Job was killed by user |
| JOB_EGRESSING | Job is exporting data via egress |
| JOB_FINISHING | Job is finishing up |
| JOB_UNRUNNABLE | Job cannot be run due to configuration issues |

```mermaid
stateDiagram-v2
    [*] --> "JOB_CREATED": Create Job
    "JOB_CREATED" --> "JOB_STARTING": Setup Starting
    "JOB_CREATED" --> "JOB_UNRUNNABLE": Setup Failure
    "JOB_STARTING" --> "JOB_RUNNING": Processing Data
    "JOB_RUNNING" --> "JOB_EGRESSING": Processing Complete
    "JOB_EGRESSING" --> "JOB_FINISHING": Egress Complete
    "JOB_FINISHING" --> "JOB_SUCCESS": Job Complete
    "JOB_RUNNING" --> "JOB_FAILURE": Error
    "JOB_RUNNING" --> "JOB_KILLED": User Kill
```

Sources: [src/pps/pps.proto:70-81](), [src/pps/pps.pb.go:32-72]()

### Job Info

A `JobInfo` structure contains all the metadata about a job, including its:
- Pipeline and job ID
- State, statistics, and timestamps
- Input details and output commit
- Processing stats (datums processed, skipped, failed)

Sources: [src/pps/pps.proto:274-320]()

## Datums

Datums are the logical units of data that a pipeline processes. They are generated from the input specification and are processed independently.

### Datum Creation

The input specification determines how data is split into datums:

1. For a simple PFS input with glob pattern `/*`, each matching file becomes a separate datum
2. For input compositions like cross, join, or group, datums are created according to the composition rules

```mermaid
graph TD
    subgraph "Datum Creation"
        Input["Input Specification"] --> DatumGen["Datum Generator"]
        DatumGen --> Datums["List of Datums"]
        Datums --> |"Processed by"| Workers["Worker Pods"]
    end
    
    subgraph "Datum States"
        InitialState["UNKNOWN"] --> Processing["STARTING"]
        Processing --> Success["SUCCESS"]
        Processing --> Failure["FAILED"]
        Processing --> Skip["SKIPPED"]
        Failure --> Recovery["RECOVERED"]
    end
```

Sources: [src/pps/pps.proto:177-181](), [src/pps/pps.proto:102-190](), [src/server/pps/server/api_server_test.go:133-297]()

### Datum States

| State | Description |
|-------|-------------|
| UNKNOWN | Datum state is unknown or not part of a job |
| FAILED | Datum processing failed |
| SUCCESS | Datum processing succeeded |
| SKIPPED | Datum was skipped (e.g., due to incremental processing) |
| STARTING | Datum is starting to be processed |
| RECOVERED | Datum recovered after a failure |

Sources: [src/pps/pps.proto:183-190](), [src/pps/pps.pb.go:102-131]()

### Datum Set Specification

The `DatumSetSpec` controls how datums are batched for processing:

- **number**: Number of datums per set
- **size_bytes**: Target size for each datum set
- **per_worker**: How many datum sets to create per worker

This allows for efficient processing of large numbers of small datums.

Sources: [src/pps/pps.proto:703-719]()

## Workers

Workers are the Kubernetes pods that execute the pipeline's transform on datums. A pipeline can have multiple workers for parallel processing.

### Worker States

| State | Description |
|-------|-------------|
| WORKER_STATE_UNKNOWN | Worker state is unknown |
| POD_RUNNING | Worker pod is running |
| POD_SUCCESS | Worker pod completed successfully |
| POD_FAILED | Worker pod failed |

Sources: [src/pps/pps.proto:322-327](), [src/pps/pps.pb.go:160-183]()

### Worker Architecture

```mermaid
graph TD
    subgraph "Worker Architecture"
        Worker["Worker Pod"] --> UserContainer["User Container<br>(Transform Code)"]
        Worker --> SidecarContainer["Sidecar Container<br>(Pachyderm Services)"]
        
        UserContainer --> |"Processes"| Datum["Datum"]
        SidecarContainer --> |"Provides"| S3Gateway["S3 Gateway"]
        SidecarContainer --> |"Manages"| InputData["Input Data"]
        SidecarContainer --> |"Manages"| OutputData["Output Data"]
        
        InputData --> |"Mounted at"| PFSInput["/pfs/input"]
        OutputData --> |"Mounted at"| PFSOutput["/pfs/out"]
    end
```

Sources: [src/pps/pps.proto:329-332]()

## Parallelism and Resources

### Parallelism Specification

Controls how many workers to use for a pipeline:

- **constant**: A fixed number of workers
- If not specified (zero), Pachyderm will choose the number of workers automatically

Sources: [src/pps/pps.proto:160-167]()

### Resource Specification

Defines the resources each worker needs:

- **cpu**: Number of CPUs (can be fractional)
- **memory**: Amount of memory with SI suffixes (M, K, G, etc.)
- **gpu**: GPU type and number
- **disk**: Amount of ephemeral storage

```
ResourceSpec: {
  cpu: 1.5,
  memory: "4G",
  gpu: {
    type: "nvidia.com/gpu",
    number: 1
  },
  disk: "10G"
}
```

Sources: [src/pps/pps.proto:237-254](), [src/pps/pps.proto:257-263]()

## Advanced Concepts

### Egress

Exports the results of a pipeline to external storage or database:

- **Object Storage**: Export to S3, GCS, or other object storage
- **SQL Database**: Export to a SQL database

Sources: [src/pps/pps.proto:52-58]()

### Services

Pipelines can expose services that respond to external requests:

- **internal_port**: Port that the user code listens on
- **external_port**: Port to expose the service externally

Sources: [src/pps/pps.proto:89-94]()

### Scheduling

Controls how worker pods are scheduled in Kubernetes:

- **node_selector**: Controls which nodes can run pipeline pods
- **priority_class_name**: Sets the Kubernetes priority class
- **tolerations**: Allows pods to be scheduled on nodes with matching taints

Sources: [src/pps/pps.proto:721-725](), [src/pps/pps.proto:366-380]()

### Spouts

A special type of pipeline that ingests data from external sources continuously:

- Creates a service for external data producers
- Data pushed to the spout becomes available in output repositories

Sources: [src/pps/pps.proto:96-98]()

## Interaction with PFS

Pipelines are tightly integrated with the Pachyderm File System:

1. Each pipeline automatically creates an output repository
2. Pipelines process data from input repositories
3. Commits to input repositories trigger pipeline jobs
4. Pipeline outputs create commits in the output repository

```mermaid
graph TD
    subgraph "PFS Integration"
        InputCommit["Input Commit"] --> |"Triggers"| Job["Pipeline Job"]
        Job --> |"Creates"| OutputCommit["Output Commit"]
        
        InputRepo["Input Repository"] --> |"Contains"| InputCommit
        OutputRepo["Output Repository"] --> |"Contains"| OutputCommit
        
        Pipeline["Pipeline"] --> |"Reads from"| InputRepo
        Pipeline --> |"Writes to"| OutputRepo
    end
```

Sources: [src/pps/pps.proto:274-320](), [src/pps/pps.proto:100-128]()

---

# Page: Pipeline Specification

# Pipeline Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jupyter-extension/.dockerignore](jupyter-extension/.dockerignore)
- [jupyter-extension/Dockerfile](jupyter-extension/Dockerfile)
- [jupyter-extension/jupyterlab_pachyderm/env.py](jupyter-extension/jupyterlab_pachyderm/env.py)
- [proto-docs.json](proto-docs.json)
- [proto-docs.md](proto-docs.md)
- [python-sdk/pachyderm_sdk/api/pfs/__init__.py](python-sdk/pachyderm_sdk/api/pfs/__init__.py)
- [python-sdk/pachyderm_sdk/api/pjs/__init__.py](python-sdk/pachyderm_sdk/api/pjs/__init__.py)
- [python-sdk/pachyderm_sdk/api/pps/__init__.py](python-sdk/pachyderm_sdk/api/pps/__init__.py)
- [src/internal/jsonschema/BUILD.bazel](src/internal/jsonschema/BUILD.bazel)
- [src/internal/jsonschema/pfs_v2/CommitInfo.schema.json](src/internal/jsonschema/pfs_v2/CommitInfo.schema.json)
- [src/internal/jsonschema/pfs_v2/CommitSetInfo.schema.json](src/internal/jsonschema/pfs_v2/CommitSetInfo.schema.json)
- [src/internal/jsonschema/pps_v2/PipelineInfo.schema.json](src/internal/jsonschema/pps_v2/PipelineInfo.schema.json)
- [src/internal/jsonschema/pps_v2/PipelineInfos.schema.json](src/internal/jsonschema/pps_v2/PipelineInfos.schema.json)
- [src/openapi/pachyderm_api.swagger.json](src/openapi/pachyderm_api.swagger.json)
- [src/pfs/pfs.pb.validate.go](src/pfs/pfs.pb.validate.go)
- [src/pfs/pfs.pb.zap.go](src/pfs/pfs.pb.zap.go)
- [src/pjs/pjs.pb.go](src/pjs/pjs.pb.go)
- [src/pjs/pjs.pb.validate.go](src/pjs/pjs.pb.validate.go)
- [src/pjs/pjs.pb.zap.go](src/pjs/pjs.pb.zap.go)
- [src/pjs/pjs.proto](src/pjs/pjs.proto)
- [src/pps/pps.pb.go](src/pps/pps.pb.go)
- [src/pps/pps.pb.validate.go](src/pps/pps.pb.validate.go)
- [src/pps/pps.pb.zap.go](src/pps/pps.pb.zap.go)
- [src/pps/pps.proto](src/pps/pps.proto)
- [src/server/pfs/cmds/cmds_test.go](src/server/pfs/cmds/cmds_test.go)
- [src/server/pfs/cmds/mount_unix.go](src/server/pfs/cmds/mount_unix.go)
- [src/server/pfs/fuse/fuse.go](src/server/pfs/fuse/fuse.go)
- [src/server/pfs/fuse/fuse_test.go](src/server/pfs/fuse/fuse_test.go)
- [src/server/pfs/fuse/loopback.go](src/server/pfs/fuse/loopback.go)
- [src/server/pfs/fuse/options.go](src/server/pfs/fuse/options.go)
- [src/server/pps/cmds/cmds_test.go](src/server/pps/cmds/cmds_test.go)
- [src/server/pps/server/api_server_test.go](src/server/pps/server/api_server_test.go)
- [src/typescript/pfs/pfs.pb.ts](src/typescript/pfs/pfs.pb.ts)
- [src/typescript/pjs/pjs.pb.ts](src/typescript/pjs/pjs.pb.ts)
- [src/typescript/pps/pps.pb.ts](src/typescript/pps/pps.pb.ts)

</details>



This document provides a comprehensive reference for Pachyderm pipeline specifications, which are the configuration blueprints that define how data processing occurs in Pachyderm. A pipeline specification determines what code runs, which data is processed, how resources are allocated, and various other processing behaviors. For pipeline concepts and architectural overview, see [Pipeline Concepts](#4.1).

## Pipeline Specification Overview

A pipeline specification is defined as a JSON or YAML document that configures how Pachyderm should process data. When you create a pipeline, Pachyderm translates this specification into Kubernetes resources that perform the actual data processing.

```mermaid
graph TD
    subgraph "Pipeline Specification"
        PS["Pipeline Specification"]
        PS --> P["Pipeline Name/Project"]
        PS --> I["Input Configuration"]
        PS --> T["Transform Configuration"]
        PS --> PR["Parallelism"]
        PS --> RS["Resource Specifications"]
        PS --> AF["Advanced Features"]

        I --> PFS["PFS Input"]
        I --> JOIN["Join Input"]
        I --> UNION["Union Input"]
        I --> CROSS["Cross Input"]
        I --> CRON["Cron Input"]

        T --> IMG["Container Image"]
        T --> CMD["Commands"]
        T --> ENV["Environment"]
        T --> SEC["Secrets"]

        AF --> EGR["Egress"]
        AF --> DS["Datum Processing"]
        AF --> SRV["Service"]
        AF --> SPT["Spout"]
    end

    PS --creates--> K8S["Kubernetes Resources"]
    K8S --spawns--> WP["Worker Pods"]
    WP --processes--> DT["Datums"]
    WP --outputs to--> PFSOUT["PFS Output Repository"]
```

Sources: [src/pps/pps.proto:733-781](), [src/pps/pps.proto:143-151]()

## Basic Pipeline Structure

A basic pipeline specification requires at minimum:

1. A pipeline name (and optionally a project)
2. An input definition
3. A transform specification

Here's a minimal pipeline specification example:

```json
{
  "pipeline": {
    "name": "example-pipeline",
    "project": {"name": "default"}
  },
  "input": {
    "pfs": {
      "repo": "input-repo",
      "glob": "/*",
      "branch": "master"
    }
  },
  "transform": {
    "image": "alpine:latest",
    "cmd": ["sh"],
    "stdin": ["cp /pfs/input-repo/* /pfs/out"]
  }
}
```

Sources: [src/pps/pps.proto:733-781](), [src/server/pps/cmds/cmds_test.go:151-169]()

## Pipeline Name and Project

```yaml
pipeline:
  name: "my-pipeline"
  project:
    name: "my-project"
```

The `pipeline` field specifies the name of the pipeline and the project it belongs to. The project field is optional - if omitted, the pipeline will be created in the "default" project.

Sources: [src/pps/pps.proto:334-337]()

## Input Configuration

Pipelines process data from one or more inputs. Pachyderm offers several input types to accommodate various data processing patterns.

### PFS Input

The most common input type reads data from a Pachyderm File System (PFS) repository.

```yaml
input:
  pfs:
    name: "input-name"      # Optional name for the input
    project: "project-name" # Project containing the repo
    repo: "repo-name"       # Repository name
    branch: "master"        # Branch to use
    glob: "/*"              # Pattern to match files
    join_on: "/$1"          # Optional pattern for joining multiple inputs
    lazy: false             # Whether data should be downloaded lazily
```

Sources: [src/pps/pps.proto:100-128]()

### Cron Input

Cron inputs generate data on a specified schedule.

```yaml
input:
  cron:
    name: "tick"
    project: "project-name"
    repo: "tick-repo"
    spec: "0 * * * *"         # Cron schedule specification
    overwrite: true           # Whether new ticks should overwrite old ones
```

Sources: [src/pps/pps.proto:130-140]()

### Complex Input Types

Pachyderm supports combining inputs in various ways:

```mermaid
graph TD
    subgraph "Input Combinations"
        JOIN["Join Input"]
        UNION["Union Input"]
        CROSS["Cross Input"]
        GROUP["Group Input"]
    end

    subgraph "Behaviors"
        JOIN -->|"Combines files<br>with matching names"| JB["Join Behavior"]
        UNION -->|"Processes each input<br>independently"| UB["Union Behavior"]
        CROSS -->|"Processes every<br>combination of datums"| CB["Cross Behavior"]
        GROUP -->|"Groups files<br>by pattern"| GB["Group Behavior"]
    end
```

#### Join Input

Join inputs combine files from multiple inputs that share matching patterns.

```yaml
input:
  join:
    - pfs:
        repo: "images"
        glob: "/*.png"
        join_on: "/$1"
    - pfs:
        repo: "labels"
        glob: "/*.json"
        join_on: "/$1"
```

Sources: [src/pps/pps.proto:144-147]()

#### Union Input

Union inputs process files from multiple inputs independently.

```yaml
input:
  union:
    - pfs:
        repo: "data-source-1"
        glob: "/*"
    - pfs:
        repo: "data-source-2"
        glob: "/*"
```

#### Cross Input

Cross inputs process every combination of datums from multiple inputs.

```yaml
input:
  cross:
    - pfs:
        repo: "parameters"
        glob: "/*"
    - pfs:
        repo: "data"
        glob: "/*"
```

#### Group Input

Group inputs group files by a pattern.

```yaml
input:
  pfs:
    repo: "data"
    glob: "/*/*/*"
    group_by: "/*/[^/]*"
```

Sources: [src/pps/pps.proto:143-151]()

## Transform Configuration

The transform section defines how to process input data. It specifies the container image, commands, environment variables, and other settings for the worker pods.

```yaml
transform:
  image: "ubuntu:20.04"                # Container image to run
  cmd: ["python", "/code/process.py"]  # Command to execute
  stdin: ["echo 'processing data'"]    # Commands to pipe to stdin
  err_cmd: ["python", "/code/error.py"] # Command to run on error
  env:                                  # Environment variables
    KEY1: "value1"
    KEY2: "value2"
  secrets:                              # Kubernetes secrets to mount
    - name: "my-secret"
      key: "secret-key"
      mount_path: "/secrets/my-secret"
      env_var: "SECRET_ENV"
  image_pull_secrets: ["regcred"]       # For private container registries
  working_dir: "/workspace"             # Working directory in container
  user: "1000"                          # User to run the container as
  accept_return_code: [0, 1]            # Acceptable exit codes
  debug: false                          # Enable debug mode
  memory_volume: false                  # Whether to use a memory volume for /pfs
  datum_batching: false                 # Whether to enable datum batching
```

Sources: [src/pps/pps.proto:26-43]()

## Resource Management

### Parallelism Specification

Controls how many pods will process data in parallel.

```yaml
parallelism_spec:
  constant: 4  # Number of worker pods to use
```

Sources: [src/pps/pps.proto:160-167]()

### Resource Specification

Defines CPU, memory, and GPU resources for worker pods.

```yaml
resource_requests:
  cpu: 1       # CPU cores
  memory: "2G" # Memory
  disk: "10G"  # Disk space
  gpu:
    type: "nvidia.com/gpu"
    number: 1

resource_limits:
  cpu: 2
  memory: "4G"
  disk: "20G"
  gpu:
    type: "nvidia.com/gpu"
    number: 1
```

Sources: [src/pps/pps.proto:237-255](), [src/pps/pps.proto:257-263]()

### Scheduling Specification

Provides control over pod placement in the Kubernetes cluster.

```yaml
scheduling_spec:
  node_selector:
    "cloud.google.com/gke-accelerator": "nvidia-tesla-k80"
  priority_class_name: "high-priority"
```

Sources: [src/pps/pps.proto:721-725]()

### Tolerations

Tolerations allow pods to be scheduled onto nodes with matching taints.

```yaml
tolerations:
  - key: "gpu"
    operator: "Equal"
    value: "true"
    effect: "NoSchedule"
```

Sources: [src/pps/pps.proto:367-380]()

## Datum Processing

Datums are the logical units of work in Pachyderm. A datum is a unit of input data defined by the glob pattern and input structure.

### Datum Set Specification

Controls how datums are batched for processing.

```yaml
datum_set_spec:
  number: 100             # Number of datums per set
  size_bytes: 104857600   # Target size of each datum set (100MB)
  per_worker: 10          # Number of datum sets per worker
```

Sources: [src/pps/pps.proto:703-719]()

### Datum Timeout and Retries

Controls timeout behavior and retries for failed datums.

```yaml
datum_timeout: "1h"    # Maximum time a datum can take to process
datum_tries: 3         # Number of times to retry a failed datum
```

Sources: [src/pps/pps.proto:733-781]()

## Egress Configuration

Egress defines where pipeline results are sent after processing completes.

```yaml
egress:
  URL: "s3://bucket/path"  # Legacy URL-based egress
  # OR
  object_storage:          # Object storage egress
    url: "s3://bucket/path"
    secret: "aws-secret"
  # OR
  sql_database:            # SQL database egress
    url: "postgres://user:password@host:port/database"
    file_format: "csv"
```

Sources: [src/pps/pps.proto:52-59]()

## Special Pipeline Types

### Service Pipelines

Service pipelines expose an API rather than processing data.

```yaml
pipeline:
  name: "my-service"
service:
  internal_port: 8080
  external_port: 30080
  type: "NodePort"
```

Sources: [src/pps/pps.proto:89-94]()

### Spout Pipelines

Spout pipelines ingest data from external sources rather than PFS.

```yaml
pipeline:
  name: "my-spout"
spout:
  service:
    internal_port: 8080
    external_port: 30080
transform:
  image: "my-spout-image"
  cmd: ["python", "spout.py"]
```

Sources: [src/pps/pps.proto:96-98]()

### TF Job Pipelines

TF Job pipelines run TensorFlow distributed jobs on Kubernetes.

```yaml
pipeline:
  name: "my-tf-job"
tf_job: |
  {
    "apiVersion": "kubeflow.org/v1",
    "kind": "TFJob",
    "spec": {
      "tfReplicaSpecs": {
        "Worker": {
          "replicas": 2,
          "template": {
            "spec": {
              "containers": [
                {
                  "name": "tensorflow",
                  "image": "tensorflow/tensorflow:2.0.0"
                }
              ]
            }
          }
        }
      }
    }
  }
```

Sources: [src/pps/pps.proto:45-50]()

## Advanced Configuration

### Pod Patch

Allows fine-grained control over the pod specification using a JSON patch.

```yaml
pod_patch: |
  [
    {
      "op": "add",
      "path": "/spec/containers/0/resources/limits/nvidia.com/gpu",
      "value": 1
    }
  ]
```

Sources: [src/pps/pps.proto:733-781]()

### Metadata

Adds Kubernetes annotations and labels to the pipeline pods.

```yaml
metadata:
  annotations:
    "example.com/annotation": "value"
  labels:
    "example.com/label": "value"
```

Sources: [src/pps/pps.proto:83-87]()

## Practical Example: Data Processing Pipeline

Here's a complete example of a pipeline that processes images:

```yaml
pipeline:
  name: "image-processor"
  project:
    name: "computer-vision"
input:
  pfs:
    repo: "raw-images"
    glob: "/**/*.jpg"
    branch: "master"
transform:
  image: "opencv-python:latest"
  cmd: ["python", "/scripts/process.py"]
  env:
    MODEL_TYPE: "fast"
    THRESHOLD: "0.75"
  working_dir: "/workspace"
  secrets:
    - name: "model-key"
      key: "api-key"
      env_var: "MODEL_API_KEY"
parallelism_spec:
  constant: 4
resource_requests:
  cpu: 2
  memory: "4G"
  gpu:
    type: "nvidia.com/gpu"
    number: 1
resource_limits:
  cpu: 4
  memory: "8G"
  gpu:
    type: "nvidia.com/gpu"
    number: 1
datum_timeout: "10m"
job_timeout: "4h"
datum_tries: 2
scheduling_spec:
  node_selector:
    "cloud.google.com/gke-accelerator": "nvidia-tesla-t4"
```

Sources: [src/server/pps/cmds/cmds_test.go:404-369](), [src/server/pps/cmds/cmds_test.go:583-595]()

## Pipeline Specification in the Pachyderm System

The pipeline specification integrates with the larger Pachyderm system as shown:

```mermaid
graph TD
    subgraph "Control Plane"
        PipelineCRD["CreatePipelineRequest"]
        PFS["Pachyderm File System"]
        PachD["Pachd Server"]
        PipelineController["Pipeline Controller"]
    end

    subgraph "Data Plane"
        Workers["Worker Pods"]
        ObjectStorage["Object Storage"]
    end

    subgraph "Workflow"
        User["User"]
        User -->|"pachctl create pipeline"| CLI["pachctl CLI"]
        CLI -->|"API Request"| PachD
        PachD -->|"Create Spec Commit"| PFS
        PachD -->|"Notify of Spec Change"| PipelineController
        PipelineController -->|"Create/Update"| Workers
        Workers -->|"Read Input Data"| PFS
        Workers -->|"Write Output Data"| PFS
        PFS -->|"Store Data"| ObjectStorage
    end
```

Sources: [src/server/pps/server/api_server_test.go:133-196](), [src/pps/pps.proto:403-486]()

## Pipeline States

After creating a pipeline, Pachyderm manages its lifecycle through several potential states:

```mermaid
stateDiagram-v2
    [*] --> PIPELINE_STARTING: Create Pipeline
    PIPELINE_STARTING --> PIPELINE_RUNNING: Workers Ready
    PIPELINE_RUNNING --> PIPELINE_STANDBY: No Data to Process
    PIPELINE_STANDBY --> PIPELINE_RUNNING: New Data Available
    PIPELINE_RUNNING --> PIPELINE_CRASHING: Worker Failures
    PIPELINE_CRASHING --> PIPELINE_RUNNING: Workers Recovered
    PIPELINE_RUNNING --> PIPELINE_RESTARTING: Error Occurred
    PIPELINE_RESTARTING --> PIPELINE_RUNNING: Restart Complete
    PIPELINE_RESTARTING --> PIPELINE_FAILURE: Unrecoverable Error
    PIPELINE_RUNNING --> PIPELINE_PAUSED: User Paused
    PIPELINE_PAUSED --> PIPELINE_RUNNING: User Resumed
```

Sources: [src/pps/pps.proto:339-364](), [src/server/pps/cmds/cmds_test.go:496-539]()

## Conclusion

The pipeline specification is the blueprint for data processing in Pachyderm. By configuring the components described in this document, you can create sophisticated data processing workflows that are scalable, maintainable, and reproducible.

For more details about pipeline concepts and how they relate to the broader Pachyderm architecture, see [Pipeline Concepts](#4.1). To understand how workers execute pipeline code, see [Worker Architecture](#4.4).

---

# Page: Pipeline Controller

# Pipeline Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/option.go](src/client/option.go)
- [src/client/pfs.go](src/client/pfs.go)
- [src/client/pfs_file.go](src/client/pfs_file.go)
- [src/client/pps.go](src/client/pps.go)
- [src/internal/client/pfs.go](src/internal/client/pfs.go)
- [src/internal/client/pps.go](src/internal/client/pps.go)
- [src/internal/ppsutil/util.go](src/internal/ppsutil/util.go)
- [src/server/pachyderm_test.go](src/server/pachyderm_test.go)
- [src/server/pfs/cmds/cmds.go](src/server/pfs/cmds/cmds.go)
- [src/server/pfs/pretty/pretty.go](src/server/pfs/pretty/pretty.go)
- [src/server/pfs/server/api_server.go](src/server/pfs/server/api_server.go)
- [src/server/pfs/server/testing/server_test.go](src/server/pfs/server/testing/server_test.go)
- [src/server/pfs/server/val_server.go](src/server/pfs/server/val_server.go)
- [src/server/pps/cmds/cmds.go](src/server/pps/cmds/cmds.go)
- [src/server/pps/pretty/pretty.go](src/server/pps/pretty/pretty.go)
- [src/server/pps/server/api_server.go](src/server/pps/server/api_server.go)
- [src/server/pps/server/infra_driver.go](src/server/pps/server/infra_driver.go)
- [src/server/pps/server/kube_driver.go](src/server/pps/server/kube_driver.go)
- [src/server/pps/server/master.go](src/server/pps/server/master.go)
- [src/server/pps/server/monitor.go](src/server/pps/server/monitor.go)
- [src/server/pps/server/pipeline_controller.go](src/server/pps/server/pipeline_controller.go)
- [src/server/pps/server/pipeline_state_driver.go](src/server/pps/server/pipeline_state_driver.go)
- [src/server/pps/server/poller.go](src/server/pps/server/poller.go)
- [src/server/pps/server/s3g_sidecar.go](src/server/pps/server/s3g_sidecar.go)
- [src/server/pps/server/s3g_sidecar_test.go](src/server/pps/server/s3g_sidecar_test.go)
- [src/server/worker/common/common.go](src/server/worker/common/common.go)
- [src/server/worker/common/common.pb.go](src/server/worker/common/common.pb.go)
- [src/server/worker/common/common.proto](src/server/worker/common/common.proto)
- [src/server/worker/datum/datum.go](src/server/worker/datum/datum.go)
- [src/server/worker/datum/iterator.go](src/server/worker/datum/iterator.go)
- [src/server/worker/datum/iterator_bench_test.go](src/server/worker/datum/iterator_bench_test.go)
- [src/server/worker/datum/iterator_test.go](src/server/worker/datum/iterator_test.go)
- [src/server/worker/datum/option.go](src/server/worker/datum/option.go)
- [src/server/worker/driver/driver.go](src/server/worker/driver/driver.go)
- [src/server/worker/driver/driver_test.go](src/server/worker/driver/driver_test.go)
- [src/server/worker/driver/driver_unix.go](src/server/worker/driver/driver_unix.go)
- [src/server/worker/driver/driver_windows.go](src/server/worker/driver/driver_windows.go)
- [src/server/worker/logs/logger.go](src/server/worker/logs/logger.go)
- [src/server/worker/pipeline/service/BUILD.bazel](src/server/worker/pipeline/service/BUILD.bazel)
- [src/server/worker/pipeline/service/service.go](src/server/worker/pipeline/service/service.go)
- [src/server/worker/pipeline/transform/common_test.go](src/server/worker/pipeline/transform/common_test.go)
- [src/server/worker/pipeline/transform/registry.go](src/server/worker/pipeline/transform/registry.go)
- [src/server/worker/pipeline/transform/status.go](src/server/worker/pipeline/transform/status.go)
- [src/server/worker/pipeline/transform/transform_test.go](src/server/worker/pipeline/transform/transform_test.go)
- [src/server/worker/pipeline/transform/worker.go](src/server/worker/pipeline/transform/worker.go)
- [src/server/worker/stats/stats_test.go](src/server/worker/stats/stats_test.go)

</details>



The Pipeline Controller is a core component of Pachyderm's Pipeline Processing System (PPS) responsible for managing the lifecycle of individual pipelines. It handles state transitions, worker scaling, resource management, and monitoring of pipelines to ensure they operate correctly. The Pipeline Controller bridges the gap between Pachyderm's abstract pipeline concepts and the actual Kubernetes resources that execute pipeline code.

For information about how to create pipelines, see [Pipeline Specification](#4.2). For details on how workers execute pipeline code, see [Worker Architecture](#4.4).

## Architecture Overview

The Pipeline Controller operates within a master-worker pattern, where a central PPS Master process supervises multiple Pipeline Controllers, each responsible for a specific pipeline.

```mermaid
graph TD
    subgraph "Control Plane"
        PPSMaster[PPS Master] -->|Creates & Manages| PC[Pipeline Controller]
        PC -->|Manages| KR[Kubernetes Resources]
        PC -->|Updates| PS[Pipeline State]
        PC -->|Monitors| PP[Pipeline & Pods]
    end
    
    subgraph "Data Plane"
        KR -->|Creates| WP[Worker Pods]
        WP -->|Process| Data[Data]
        WP -->|Reads/Writes| Storage[Object Storage]
    end
    
    subgraph "Side Effects"
        PC -->|Applies| SE1["Kubernetes Resources"]
        PC -->|Applies| SE2["Finish Commits"]
        PC -->|Applies| SE3["Restart"]
        PC -->|Applies| SE4["Scale Workers"]
        PC -->|Applies| SE5["Pipeline Monitor"]
        PC -->|Applies| SE6["Crash Monitor"]
    end
```

Sources: [src/server/pps/server/pipeline_controller.go:108-118](), [src/server/pps/server/master.go:104-136]()

## Pipeline Controller Components

### pcManager and pipelineController

The `pcManager` maintains a registry of all active Pipeline Controllers, while each `pipelineController` instance is responsible for managing a single pipeline.

```mermaid
classDiagram
    class ppsMaster {
        -masterCtx: context.Context
        -env: Env
        -etcdPrefix: string
        -pcMgr: *pcManager
        -kd: InfraDriver
        -sd: PipelineStateDriver
        -eventCh: chan *pipelineEvent
        +run()
        +startPipelinePoller()
        +startPipelinePodsPoller()
        +startPipelineWatcher()
    }
    
    class pcManager {
        -sync.Mutex
        -pcs: map[pipelineKey]*pipelineController
    }
    
    class pipelineController {
        -ctx: context.Context
        -cancel: context.CancelFunc
        -pipeline: *pps.Pipeline
        -pendingStepTime: time.Time
        -m: *ppsMaster
        -stepMu: sync.Mutex
        -bumpedAfterStep: bool
        +Start(time.Time)
        +Bump(time.Time)
        -step(): error
        -tryFinish()
    }
    
    ppsMaster --> pcManager: manages
    pcManager --> pipelineController: manages multiple
```

Sources: [src/server/pps/server/master.go:44-73](), [src/server/pps/server/pipeline_controller.go:44-53]()

### Side Effects

The Pipeline Controller implements a side effect pattern to manage state-changing operations. Each side effect represents a discrete operation that can be applied to a pipeline, such as creating Kubernetes resources or scaling workers.

```mermaid
graph TD
    PC["pipelineController"] --> SE["sideEffect"]
    
    subgraph "Side Effects"
        SE --> KR["KUBERNETES_RESOURCES"]
        SE --> FC["FINISH_COMMITS"]
        SE --> RE["RESTART"]
        SE --> SW["SCALE_WORKERS"]
        SE --> PM["PIPELINE_MONITOR"]
        SE --> CM["CRASH_MONITOR"]
    end
    
    subgraph "Toggle States"
        SE --> NONE["NONE"]
        SE --> UP["UP"]
        SE --> DOWN["DOWN"]
    end
```

Sources: [src/server/pps/server/pipeline_controller.go:55-84](), [src/server/pps/server/pipeline_controller.go:108-118]()

## Pipeline Controller Lifecycle

### Initialization and Event Flow

1. The PPS Master starts and initializes the `pcManager`
2. Pipeline events are generated by:
   - Pipeline poller - periodically checks for pipeline changes
   - Pipeline pods poller - monitors Kubernetes pod status
   - Pipeline watcher - watches for pipeline database updates
3. Events are sent to the master's event channel
4. The master dispatches events to the appropriate Pipeline Controller
5. The Pipeline Controller processes the event and applies necessary side effects

```mermaid
sequenceDiagram
    participant PPSMaster
    participant pcManager
    participant pipelineController
    participant Kubernetes
    
    PPSMaster->>PPSMaster: Initialize
    PPSMaster->>pcManager: Create
    PPSMaster->>PPSMaster: Start pollers and watchers
    
    loop Event Processing
        PPSMaster->>PPSMaster: Receive pipeline event
        PPSMaster->>pcManager: Get/Create controller for pipeline
        
        alt New Controller
            pcManager->>pipelineController: Create new controller
            pipelineController->>pipelineController: Start()
        else Existing Controller
            pcManager->>pipelineController: Bump(timestamp)
        end
        
        pipelineController->>pipelineController: step()
        pipelineController->>Kubernetes: Apply changes
    end
```

Sources: [src/server/pps/server/master.go:186-225](), [src/server/pps/server/pipeline_controller.go:108-118]()

### Pipeline Controller Step Execution

The `step()` method is the core of the Pipeline Controller, responsible for determining and applying the appropriate side effects based on the pipeline's current state.

```mermaid
flowchart TD
    Start["Start step()"] --> GetInfo["Get pipeline info"]
    GetInfo --> CheckRC["Check RC status"]
    
    CheckRC --> DetermineState["Determine pipeline state"]
    DetermineState --> DetermineSideEffects["Determine side effects"]
    
    DetermineSideEffects --> ApplySideEffects["Apply side effects"]
    ApplySideEffects --> UpdateState["Update pipeline state"]
    
    UpdateState --> Done["Return"]
```

Sources: [src/server/pps/server/pipeline_controller.go:123-250]()

## Pipeline States and Transitions

The Pipeline Controller manages several pipeline states and handles transitions between them based on events and conditions.

```mermaid
stateDiagram-v2
    [*] --> STARTING
    
    STARTING --> RUNNING: Resources created successfully
    STARTING --> CRASHING: Resource creation failed
    
    RUNNING --> RESTARTING: Restart requested
    RUNNING --> PAUSED: Pause requested
    RUNNING --> STANDBY: No active jobs
    RUNNING --> CRASHING: Worker failures
    
    RESTARTING --> STARTING
    
    PAUSED --> RUNNING: Unpause requested
    
    STANDBY --> RUNNING: New job created
    
    CRASHING --> STARTING: Issue resolved
    
    FAILURE --> [*]
```

Sources: [src/server/pps/server/pipeline_controller.go:158-178](), [src/server/pps/server/master.go:186-225]()

## Monitoring and Recovery

The Pipeline Controller implements two types of monitoring:

1. **Pipeline Monitoring** - For running pipelines, checks for changes in output repos and manages standby state
2. **Crash Monitoring** - For crashing pipelines, checks if issues are resolved to transition back to running state

```mermaid
graph TD
    PC["pipelineController"] --> PM["startMonitor()"]
    PC --> CM["startCrashingMonitor()"]
    
    PM --> MF["monitorPipeline()"]
    CM --> CMF["monitorCrashingPipeline()"]
    
    MF --> CS["Check for state changes"]
    MF --> CJ["Check for new jobs"]
    MF --> SS["Manage standby state"]
    
    CMF --> CI["Check if issues resolved"]
    CMF --> TR["Transition to STARTING if resolved"]
```

Sources: [src/server/pps/server/monitor.go:36-59](), [src/server/pps/server/pipeline_controller.go:158-178]()

## Worker Pod Management

The Pipeline Controller manages worker pods through Kubernetes, scaling them up and down based on workload and pipeline configuration.

```mermaid
graph TD
    PC["pipelineController"] --> SCW["scaleUpWorkersForPipeline()"]
    PC --> SDW["scaleDownWorkersForPipeline()"]
    
    SCW --> CR["Create RC if needed"]
    SCW --> US["Update RC scale"]
    
    SDW --> DS["Scale down RC"]
    SDW --> DR["Delete RC if needed"]
    
    CR --> KA["Kubernetes API"]
    US --> KA
    DS --> KA
    DR --> KA
    
    KA --> WP["Worker Pods"]
```

Sources: [src/server/pps/server/pipeline_controller.go:300-400]()

## Worker Architecture

Workers process data according to the pipeline specification. Each worker pod includes:

1. A user container that runs the user's code
2. A sidecar container that manages file system operations and serves the S3 gateway

```mermaid
graph TD
    WP["Worker Pod"] --> UC["User Container"]
    WP --> SC["Sidecar Container"]
    
    UC --> TF["Transform Code"]
    UC --> FS["File System Access"]
    
    SC --> S3G["S3 Gateway"]
    SC --> DM["Datum Management"]
    
    TF --> DM
    FS --> DM
    
    DM --> Storage["Object Storage"]
```

Sources: [src/server/worker/pipeline/transform/registry.go:32-63](), [src/server/worker/pipeline/transform/worker.go:14-30]()

## Integration with PFS (Pachyderm File System)

The Pipeline Controller coordinates with PFS to manage commits and data processing:

1. Monitors input repositories for new commits
2. Creates output commits when processing is complete
3. Manages datum processing across file sets

```mermaid
graph TD
    PC["Pipeline Controller"] --> MC["Monitor Commits"]
    PC --> JC["Job Creation"]
    PC --> FC["Finish Commits"]
    
    MC --> PFS["PFS API"]
    JC --> PFS
    FC --> PFS
    
    PFS --> Repos["Repositories"]
    PFS --> Commits["Commits"]
    PFS --> FileSets["FileSets"]
```

Sources: [src/server/pps/server/api_server.go:434-454](), [src/server/pfs/server/api_server.go:257-299]()

## Relationship with Other Pachyderm Components

The Pipeline Controller is part of Pachyderm's Pipeline Processing System and interacts with several other components.

```mermaid
graph TD
    Client["Client (pachctl)"] -->|"CreatePipeline()| API["PPS API Server"]
    
    API --> Master["PPS Master"]
    Master --> PC["Pipeline Controllers"]
    
    PC --> PFS["PFS API"]
    PC --> K8s["Kubernetes API"]
    
    PFS --> Storage["Storage Layer"]
    K8s --> Workers["Worker Pods"]
    
    Workers --> Storage
```

Sources: [src/server/pps/server/api_server.go:107-134](), [src/server/pps/server/master.go:136-164]()

## Error Handling and Recovery

The Pipeline Controller implements several mechanisms for error handling and recovery:

1. **Retriable errors** - Temporary issues that can be retried
2. **Step error tracking** - Tracks errors during pipeline steps
3. **Crash monitoring** - Monitors and recovers from pipeline crashes
4. **Backoff** - Uses exponential backoff for retries

```mermaid
graph TD
    Error["Error occurs"] --> Classify["Classify error"]
    
    Classify --> Retriable["Retriable error"]
    Classify --> NonRetriable["Non-retriable error"]
    
    Retriable --> Retry["Retry with backoff"]
    NonRetriable --> Crash["Set pipeline to CRASHING"]
    
    Crash --> Monitor["Start crash monitor"]
    Monitor --> Check["Check if resolved"]
    
    Check --> Yes["Issue resolved?"]
    Yes -->|Yes| Restart["Restart pipeline"]
    Yes -->|No| Continue["Continue monitoring"]
```

Sources: [src/server/pps/server/master.go:83-102](), [src/server/pps/server/monitor.go:36-59]()

## Summary

The Pipeline Controller is a critical component in Pachyderm's architecture, responsible for managing the lifecycle of pipelines from creation to termination. It bridges the abstract pipeline concept with concrete Kubernetes resources, manages state transitions, scales workers, and ensures reliable data processing. Through its monitoring and recovery mechanisms, it provides resilience against failures and maintains the health of the pipeline system.

---

# Page: Worker Architecture

# Worker Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/client.go](src/client/client.go)
- [src/client/option.go](src/client/option.go)
- [src/client/pfs_file.go](src/client/pfs_file.go)
- [src/client/portforwarder.go](src/client/portforwarder.go)
- [src/internal/client/pfs.go](src/internal/client/pfs.go)
- [src/internal/client/pps.go](src/internal/client/pps.go)
- [src/internal/cmdutil/env.go](src/internal/cmdutil/env.go)
- [src/internal/pachd/preflight.go](src/internal/pachd/preflight.go)
- [src/internal/ppsutil/util.go](src/internal/ppsutil/util.go)
- [src/server/cmd/pachctl/cmd/cmd.go](src/server/cmd/pachctl/cmd/cmd.go)
- [src/server/cmd/pachctl/main.go](src/server/cmd/pachctl/main.go)
- [src/server/cmd/pachd/main.go](src/server/cmd/pachd/main.go)
- [src/server/cmd/worker/main.go](src/server/cmd/worker/main.go)
- [src/server/pfs/server/server.go](src/server/pfs/server/server.go)
- [src/server/pps/server/infra_driver.go](src/server/pps/server/infra_driver.go)
- [src/server/pps/server/kube_driver.go](src/server/pps/server/kube_driver.go)
- [src/server/pps/server/master.go](src/server/pps/server/master.go)
- [src/server/pps/server/monitor.go](src/server/pps/server/monitor.go)
- [src/server/pps/server/pipeline_controller.go](src/server/pps/server/pipeline_controller.go)
- [src/server/pps/server/pipeline_state_driver.go](src/server/pps/server/pipeline_state_driver.go)
- [src/server/pps/server/poller.go](src/server/pps/server/poller.go)
- [src/server/pps/server/s3g_sidecar.go](src/server/pps/server/s3g_sidecar.go)
- [src/server/pps/server/s3g_sidecar_test.go](src/server/pps/server/s3g_sidecar_test.go)
- [src/server/pps/server/server.go](src/server/pps/server/server.go)
- [src/server/pps/server/worker_rc.go](src/server/pps/server/worker_rc.go)
- [src/server/worker/common/common.go](src/server/worker/common/common.go)
- [src/server/worker/common/common.pb.go](src/server/worker/common/common.pb.go)
- [src/server/worker/common/common.proto](src/server/worker/common/common.proto)
- [src/server/worker/datum/datum.go](src/server/worker/datum/datum.go)
- [src/server/worker/datum/iterator.go](src/server/worker/datum/iterator.go)
- [src/server/worker/datum/iterator_bench_test.go](src/server/worker/datum/iterator_bench_test.go)
- [src/server/worker/datum/iterator_test.go](src/server/worker/datum/iterator_test.go)
- [src/server/worker/datum/option.go](src/server/worker/datum/option.go)
- [src/server/worker/driver/driver.go](src/server/worker/driver/driver.go)
- [src/server/worker/driver/driver_test.go](src/server/worker/driver/driver_test.go)
- [src/server/worker/driver/driver_unix.go](src/server/worker/driver/driver_unix.go)
- [src/server/worker/driver/driver_windows.go](src/server/worker/driver/driver_windows.go)
- [src/server/worker/logs/logger.go](src/server/worker/logs/logger.go)
- [src/server/worker/pipeline/service/BUILD.bazel](src/server/worker/pipeline/service/BUILD.bazel)
- [src/server/worker/pipeline/service/service.go](src/server/worker/pipeline/service/service.go)
- [src/server/worker/pipeline/transform/common_test.go](src/server/worker/pipeline/transform/common_test.go)
- [src/server/worker/pipeline/transform/registry.go](src/server/worker/pipeline/transform/registry.go)
- [src/server/worker/pipeline/transform/status.go](src/server/worker/pipeline/transform/status.go)
- [src/server/worker/pipeline/transform/transform_test.go](src/server/worker/pipeline/transform/transform_test.go)
- [src/server/worker/pipeline/transform/worker.go](src/server/worker/pipeline/transform/worker.go)
- [src/server/worker/stats/stats_test.go](src/server/worker/stats/stats_test.go)

</details>



This document describes the architecture of Pachyderm workers - the components responsible for executing user code within pipelines. Workers handle datum processing, interact with storage systems, and coordinate job execution. For information about the Pipeline Processing System (PPS) as a whole, see [Pipeline Processing System (PPS)](#4).

## Overview

Workers are the execution units in Pachyderm that process data in a pipeline. Each pipeline creates a Kubernetes ReplicationController (RC) that manages a set of worker pods. These pods execute the user-defined code on data units called "datums" and handle the pipeline processing lifecycle.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Control Plane"
        PipelineMaster["PPS Master"] --> PipelineController["Pipeline Controller"]
        PipelineController -->|"Creates/Manages"| WorkerRC["Worker RC"]
    end
    
    subgraph "Worker Pod"
        WorkerRC -->|"Deploys"| InitContainer["Init Container"]
        WorkerRC -->|"Deploys"| UserContainer["User Container"]
        WorkerRC -->|"Deploys"| SidecarContainer["Sidecar Container"]
        
        UserContainer -->|"Processes"| Datums["Datums"]
        UserContainer -->|"Uses"| DriverAPI["Worker Driver API"]
        
        SidecarContainer -->|"Provides"| Storage["Storage Service"]
        SidecarContainer -->|"Provides"| S3Gateway["S3 Gateway"]
        SidecarContainer -->|"Reports"| ETCD["etcd (status)"]
    end
    
    subgraph "Storage Layer"
        Storage -->|"Interacts with"| PFS["Pachyderm File System"]
        S3Gateway -->|"Exposes"| S3API["S3-Compatible API"]
    end
```

Sources: [src/server/pps/server/worker_rc.go:65-498], [src/server/cmd/worker/main.go:40-188], [src/server/pps/server/master.go:104-136]

## Worker Pod Structure

Worker pods consist of three containers that work together to execute pipeline code:

### Container Components

```mermaid
graph TD
    subgraph "Worker Pod"
        direction LR
        InitContainer["Init Container\n(prepares environment)"]
        UserContainer["User Container\n(runs user code)"]
        SidecarContainer["Sidecar Container\n(pachd in sidecar mode)"]
        
        InitContainer -->|"Sets up"| SharedVolumes["Shared Volumes"]
        
        UserContainer -->|"Accesses"| SharedVolumes
        UserContainer -->|"Executes"| UserCode["User Code"]
        UserContainer -->|"Reports"| Metrics["Worker Metrics"]
        
        SidecarContainer -->|"Provides"| Storage["Storage Service"]
        SidecarContainer -->|"Provides"| Auth["Auth Service"]
        SidecarContainer -->|"Provides"| S3Gateway["S3 Gateway"]
        SidecarContainer -->|"Accesses"| SharedVolumes
        SidecarContainer -->|"Registers in"| ETCD["etcd (for discovery)"]
    end
```

### Container Responsibilities

| Container | Image | Purpose |
|-----------|-------|---------|
| Init Container | `WorkerImage` | Initializes the storage volumes and environment |
| User Container | User-provided image or `DefaultUserImage` | Runs the user code that processes datums |
| Sidecar Container | `WorkerSidecarImage` | Runs pachd in sidecar mode, providing storage, auth, and S3 gateway services |

Both containers share common environment variables, including storage configuration, Pachyderm root path, pipeline information, and authentication details.

Sources: [src/server/pps/server/worker_rc.go:128-573], [src/server/cmd/worker/main.go:96-164]

## Worker Registration and Discovery

When a worker starts, it registers itself in etcd, allowing other components to discover it:

```mermaid
sequenceDiagram
    participant Worker
    participant ETCD
    participant PachD as "Pipeline Controller"
    
    Worker->>Worker: Initialize Worker
    Worker->>ETCD: Acquire Lease
    ETCD-->>Worker: Lease Granted
    Worker->>ETCD: Write Worker IP with Lease
    Worker->>Worker: Start Worker API Server
    
    loop KeepAlive
        Worker->>ETCD: Renew Lease
        ETCD-->>Worker: Lease Renewed
    end
    
    PachD->>ETCD: Query Workers
    ETCD-->>PachD: Return Worker IPs
    PachD->>Worker: Connect and Communicate
```

The worker writes its IP address to etcd with a lease, ensuring the entry is automatically removed if the worker becomes unavailable. This allows the pipeline controller to discover active workers.

Sources: [src/server/cmd/worker/main.go:128-164], [src/server/worker/server/worker_server.go]

## Worker Lifecycle

### 1. Creation

The pipeline controller creates a Kubernetes ReplicationController (RC) for the pipeline, which manages worker pods:

```mermaid
graph TD
    PipelineController["Pipeline Controller"] -->|"Creates"| WorkerRC["Worker RC\n(defined in worker_rc.go)"]
    WorkerRC -->|"Spawns"| WorkerPods["Worker Pods"]
    
    subgraph "Worker Creation"
        direction LR
        WorkerPods -->|"Initialize"| RegisterWorker["Register in etcd"]
        RegisterWorker -->|"Start"| WorkerServer["Worker API Server"]
        WorkerServer -->|"Ready for"| ProcessDatums["Process Datums"]
    end
```

The worker pods are created with configuration derived from the pipeline specification, including resource requests/limits, environment variables, volumes, security contexts, and service account settings.

Sources: [src/server/pps/server/worker_rc.go:129-596], [src/server/cmd/worker/main.go:40-164]

### 2. Processing

Workers operate in two main phases:

#### Preprocessing Phase

```mermaid
graph TD
    PreprocessingWorker["Preprocessing Worker"] -->|"Executes"| DatumPreprocessing["Datum Tasks"]
    DatumPreprocessing -->|"Creates"| DatumFilesets["Datum Filesets"]
    DatumFilesets -->|"Ready for"| Processing["Processing Phase"]
```

During preprocessing, workers prepare datum filesets for processing by:
- Creating file sets that represent input datums
- Organizing them for efficient access

#### Processing Phase

```mermaid
graph TD
    ProcessingWorker["Processing Worker"] -->|"Fetches"| DatumQueue["Datum Queue"]
    DatumQueue -->|"Processes"| Datums["Individual Datums"]
    Datums -->|"Executes"| UserCode["User Code\n(on each datum)"]
    UserCode -->|"Produces"| OutputFileset["Output Fileset"]
    OutputFileset -->|"Commits to"| OutputRepo["Output Repository"]
```

Workers process datums by:
1. Fetching datums from the preprocessing phase
2. Executing user code on each datum
3. Collecting outputs
4. Committing results to the output repository

Sources: [src/server/worker/pipeline/transform/worker.go:31-249], [src/server/worker/pipeline/transform/registry.go:106-174]

### 3. Monitoring and Scaling

The pipeline controller monitors worker pods and scales them based on pipeline configuration:

```mermaid
graph TD
    PipelineController["Pipeline Controller"] -->|"Monitors"| WorkerPods["Worker Pods"]
    
    WorkerPods -->|"Status"| ScaleDecision["Scaling Decision"]
    
    ScaleDecision -->|"Autoscaling Enabled"| ScaleBasedOnWorkload["Scale Based on Workload"]
    ScaleDecision -->|"Pipeline Paused"| ScaleDown["Scale Down to 0"]
    ScaleDecision -->|"Pipeline Running"| ScaleToParallelism["Scale to Parallelism"]
    ScaleDecision -->|"Pipeline Standby"| ScaleDown
```

For autoscaling pipelines, workers will scale up when there's work to do and scale down when idle or in standby mode.

Sources: [src/server/pps/server/pipeline_controller.go:394-447], [src/server/pps/server/monitor.go:86-241]

## Crashing Detection and Recovery

Pachyderm has a sophisticated mechanism for detecting and recovering from worker crashes:

```mermaid
graph TD
    CrashingMonitor["Crashing Monitor"] -->|"Monitors"| WorkerPodStatus["Worker Pod Status"]
    WorkerPodStatus -->|"Detects Crash"| SetState["Set Pipeline State to CRASHING"]
    
    SetState -->|"Starts"| CrashingRecovery["Crashing Recovery Process"]
    CrashingRecovery -->|"Checks"| ReadyReplicas["Ready Replicas Count"]
    
    ReadyReplicas -->|"Sufficient"| TransitionToRunning["Transition to RUNNING State"]
    ReadyReplicas -->|"Insufficient"| ContinueMonitoring["Continue Monitoring"]
```

When worker pods crash, the crashing monitor detects this and sets the pipeline state to CRASHING. It then monitors the worker pods until enough are ready again, at which point it transitions the pipeline back to the RUNNING state.

Sources: [src/server/pps/server/monitor.go:258-288], [src/server/pps/server/pipeline_controller.go:399-411]

## S3 Gateway Integration

Pachyderm provides an S3-compatible gateway for pipelines that need to interact with S3 storage:

```mermaid
graph TD
    S3GatewaySidecar["S3 Gateway Sidecar"] -->|"Provides"| S3API["S3-Compatible API"]
    
    subgraph "S3 Gateway Architecture"
        S3API -->|"Used by"| UserCode["User Code"]
        S3API -->|"Translates to"| PFSOperations["PFS Operations"]
        
        S3GatewayServer["S3 Gateway Server"] -->|"Listens on"| S3GatewayPort["S3 Gateway Port"]
        S3GatewayServer -->|"Creates"| K8sService["Kubernetes Service"]
        K8sService -->|"Exposes"| S3GatewayPort
    end
    
    PFSOperations -->|"Access"| InputData["Input Data"]
    PFSOperations -->|"Write"| OutputData["Output Data"]
```

The S3 Gateway Sidecar:
1. Runs in the worker sidecar container
2. Creates a Kubernetes service for each pipeline
3. Provides an S3-compatible API for user code
4. Translates S3 operations to PFS operations

Sources: [src/server/pps/server/s3g_sidecar.go:35-107], [src/server/pps/server/worker_rc.go:268-276]

## Worker Driver Interface

The Worker Driver is a critical interface that abstracts common worker operations:

```mermaid
graph TD
    UserCode["User Code"] -->|"Uses"| WorkerDriver["Worker Driver Interface"]
    
    subgraph "Worker Driver Services"
        WorkerDriver -->|"Provides"| RunUserCode["Run User Code"]
        WorkerDriver -->|"Provides"| DatumAccess["Datum Access"]
        WorkerDriver -->|"Provides"| PFSClient["PFS Client"]
        WorkerDriver -->|"Provides"| StateManagement["State Management"]
        WorkerDriver -->|"Provides"| TaskServices["Task Services"]
    end
    
    RunUserCode -->|"Executes"| UserProcess["User Process"]
    DatumAccess -->|"Manages"| InputDir["Input Directory"]
    PFSClient -->|"Interacts with"| Storage["Storage System"]
    StateManagement -->|"Updates"| JobState["Job State"]
    TaskServices -->|"Enables"| DatumProcessing["Datum Processing"]
```

The Worker Driver:
1. Manages the execution of user code
2. Provides access to datums
3. Interfaces with the storage system
4. Handles state management
5. Provides task processing services

Sources: [src/server/worker/driver/driver.go:63-110], [src/server/worker/driver/driver.go:290-595]

## Datum Processing Flow

Datums are the atomic units of work in Pachyderm pipelines. Here's how they're processed:

```mermaid
graph TD
    DatumQueue["Datum Queue"] -->|"Provides"| DatumIterator["Datum Iterator"]
    DatumIterator -->|"Iterates"| IndividualDatum["Individual Datum"]
    
    subgraph "Datum Processing"
        IndividualDatum -->|"1. Prepare"| SetupEnvironment["Setup Environment"]
        SetupEnvironment -->|"2. Execute"| RunUserCode["Run User Code"]
        RunUserCode -->|"3. Collect"| GatherOutput["Gather Output"]
        GatherOutput -->|"4. Store"| StoreResults["Store Results"]
    end
    
    StoreResults -->|"Writes to"| OutputRepo["Output Repository"]
    StoreResults -->|"Updates"| JobState["Job State"]
```

The datum processing workflow:
1. The worker obtains a datum from the iterator
2. Sets up the environment for processing (datums are isolated from each other)
3. Executes the user code on the datum
4. Collects and stores the results
5. Updates the job state

Sources: [src/server/worker/datum/datum.go], [src/server/worker/datum/iterator.go:27-40], [src/server/worker/pipeline/transform/worker.go:250-276]

## Error Handling and Recovery

Pachyderm workers implement robust error handling and recovery mechanisms:

```mermaid
graph TD
    UserCode["User Code"] -->|"May Encounter"| Errors["Errors"]
    
    Errors -->|"Transient"| RetryLogic["Retry Logic"]
    Errors -->|"Permanent"| FailJob["Fail Job"]
    Errors -->|"Unrunnable"| MarkUnrunnable["Mark Job Unrunnable"]
    
    RetryLogic -->|"Backoff"| RetryExecution["Retry Execution"]
    FailJob -->|"Update"| JobState["Job State=FAILURE"]
    MarkUnrunnable -->|"Update"| JobStateUnrunnable["Job State=UNRUNNABLE"]
```

Types of errors handled:
1. Transient errors - retried with backoff
2. Permanent errors - fail the job
3. Unrunnable conditions - mark the job as unrunnable

Sources: [src/server/worker/pipeline/transform/registry.go:63-81], [src/server/worker/pipeline/transform/worker.go:157-199]

## Conclusion

The worker architecture in Pachyderm provides a flexible, scalable system for executing user code on data. Workers are deployed as Kubernetes pods with specialized containers, each serving a specific role in the data processing pipeline. They handle datum iteration, processing, storage integration, and error recovery, forming the backbone of Pachyderm's data processing capabilities.

Sources: [src/server/pps/server/worker_rc.go], [src/server/cmd/worker/main.go], [src/server/worker/pipeline/transform/registry.go]

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/auth/auth.go](src/auth/auth.go)
- [src/auth/auth.pb.go](src/auth/auth.pb.go)
- [src/auth/auth.proto](src/auth/auth.proto)
- [src/client/transaction.gen.go](src/client/transaction.gen.go)
- [src/client/transaction.go](src/client/transaction.go)
- [src/internal/client/transaction.gen.go](src/internal/client/transaction.gen.go)
- [src/internal/middleware/auth/interceptor.go](src/internal/middleware/auth/interceptor.go)
- [src/internal/testpachd/mock_pachd.go](src/internal/testpachd/mock_pachd.go)
- [src/server/auth/cmds/cmds.go](src/server/auth/cmds/cmds.go)
- [src/server/auth/cmds/cmds_test.go](src/server/auth/cmds/cmds_test.go)
- [src/server/auth/server/api_server.go](src/server/auth/server/api_server.go)
- [src/server/auth/server/oidc.go](src/server/auth/server/oidc.go)
- [src/server/auth/server/roles.go](src/server/auth/server/roles.go)
- [src/server/auth/server/testing/admin_test.go](src/server/auth/server/testing/admin_test.go)
- [src/server/auth/server/testing/auth_test.go](src/server/auth/server/testing/auth_test.go)
- [src/server/auth/testing/auth.go](src/server/auth/testing/auth.go)

</details>



This document describes Pachyderm's authentication and authorization system, which controls access to Pachyderm resources and provides secure user identity management. The auth system is a critical component that ensures only authorized users can access specific resources within a Pachyderm cluster.

## System Architecture

The authentication and authorization system in Pachyderm consists of several key components that work together to secure the cluster.

```mermaid
graph TD
    subgraph "Client Side"
        Client["Client Applications"] -->|"Uses"| PachCTL["pachctl CLI"]
        PachCTL -->|"Auth Commands"| AuthAPI["Auth API"]
    end
    
    subgraph "Server Side"
        AuthAPI -->|"Requests"| APIServer["auth.APIServer"]
        APIServer -->|"Stores Auth Data"| Postgres[(PostgreSQL)]
        APIServer -->|"Stores OIDC States"| ETCD[(etcd)]
        APIServer -->|"Authenticates via"| OIDC["OIDC Provider"]
        
        GRPCInterceptor["Auth gRPC Interceptor"] -->|"Enforces"| Permissions["Permission Checks"]
        Permissions -->|"Consults"| APIServer
        
        APIServer -->|"Manages"| RoleBindings["Role Bindings"]
        APIServer -->|"Manages"| TokenManagement["Token Management"]
        APIServer -->|"Manages"| Groups["Group Membership"]
    end
    
    Client -->|"API Requests"| GRPCInterceptor
    GRPCInterceptor -->|"Allowed Requests"| Services["Pachyderm Services"]
```

**Sources:** 
- [src/server/auth/server/api_server.go:41-93](). Architecture of the apiServer struct
- [src/internal/middleware/auth/interceptor.go:1-89](). gRPC interceptor for auth enforcement
- [src/auth/auth.go:18-60](). User types and prefixes

## Authentication

Authentication is the process of verifying a user's identity. Pachyderm supports several authentication methods.

### User Types

Pachyderm recognizes different types of users, each with a specific prefix:

| Prefix | Type | Description |
|--------|------|-------------|
| `user:` | External User | User authenticated via an identity provider |
| `robot:` | Robot User | Automated user for programmatic access |
| `pipeline:` | Pipeline | A PPS pipeline with specific permissions |
| `pach:` | System User | Internal Pachyderm system user |
| `internal:` | Internal User | User for background tasks |
| `group:` | Group | A collection of users |

Special users include:
- `pach:root` - The root admin user created at auth activation

**Sources:**
- [src/auth/auth.go:18-59](). User prefix constants
- [src/server/auth/server/api_server.go:473-505](). Root user setup during activation 

### OIDC Authentication Flow

Pachyderm integrates with OpenID Connect (OIDC) providers for user authentication:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "pachctl CLI"
    participant AuthSvc as "Auth Service"
    participant OIDC as "OIDC Provider"
    participant ETCD as "etcd"
    
    User->>CLI: pachctl auth login
    CLI->>AuthSvc: GetOIDCLogin()
    AuthSvc->>ETCD: Store state token
    AuthSvc->>CLI: Return login URL and state
    CLI->>User: Display URL and open browser
    User->>OIDC: Authenticate with provider
    OIDC->>AuthSvc: Callback with auth code
    AuthSvc->>OIDC: Exchange code for token
    OIDC->>AuthSvc: Return ID token with claims
    AuthSvc->>ETCD: Store user email in session
    AuthSvc->>AuthSvc: Generate Pachyderm token
    User->>CLI: pachctl auth login continues
    CLI->>AuthSvc: Authenticate(oidc_state)
    AuthSvc->>CLI: Return Pachyderm token
    CLI->>User: Stores token in config
```

**Sources:**
- [src/server/auth/server/oidc.go:31-328](). OIDC authentication implementation
- [src/server/auth/cmds/cmds.go:30-52](). Client-side OIDC login process
- [src/server/auth/cmds/cmds.go:282-341](). Login command implementation

### Token Management

After authentication, users receive a token that they use for subsequent requests:

- **Auth Tokens**: Created during login or via `get-robot-token`
- **Token Storage**: Securely stored in PostgreSQL
- **Token Revocation**: Tokens can be revoked using `pachctl auth revoke`
- **Token Expiration**: Tokens can have optional TTL (Time-To-Live)

**Sources:**
- [src/server/auth/cmds/cmds.go:412-464](). Robot token generation
- [src/server/auth/cmds/cmds.go:466-517](). Token revocation
- [src/server/auth/server/api_server.go:578-644](). Token authentication

## Authorization

Authorization determines what actions authenticated users can perform on resources.

### Role-Based Access Control Model

Pachyderm implements role-based access control (RBAC):

```mermaid
graph TD
    subgraph "Authorization Model"
        Principal["Principal (user/robot/pipeline)"] -->|"Assigned to"| RoleBinding["Role Binding"]
        RoleBinding -->|"References"| Role["Role"]
        Role -->|"Contains"| Permissions["Permissions"]
        RoleBinding -->|"Applies to"| Resource["Resource"]
        Resource -->|"Types include"| ResourceTypes["Cluster/Project/Repo/etc."]
    end
```

**Sources:**
- [src/server/auth/server/roles.go:1-35](). Role definitions
- [src/auth/auth.go:60-118](). Role constants
- [src/server/auth/server/authorize.go](). Role authorization implementation

### Built-in Roles

Pachyderm provides several built-in roles:

| Role | Level | Description |
|------|-------|-------------|
| `clusterAdmin` | Cluster | Full access to all APIs |
| `repoOwner` | Repo | Read, write, and modify repo role bindings |
| `repoWriter` | Repo | Read from and write to a repo |
| `repoReader` | Repo | Read from a repo |
| `projectOwner` | Project | Manage project role bindings and delete resources |
| `projectWriter` | Project | Create resources in a project |
| `projectViewer` | Project | View resources in a project |
| `projectCreator` | Cluster | Create new projects |

**Sources:**
- [src/server/auth/server/roles.go:37-324](). Role definitions and permissions
- [src/auth/auth.go:60-118](). Role constant definitions

### Permissions

Permissions are fine-grained capabilities that control specific operations. Roles are composed of multiple permissions. The permission enum in the codebase defines over 100 specific permissions, such as:

- `REPO_READ` - Read access to repositories
- `REPO_WRITE` - Write access to repositories
- `CLUSTER_AUTH_ACTIVATE` - Ability to activate auth
- `PROJECT_MODIFY_BINDINGS` - Modify project role bindings

**Sources:**
- [src/auth/auth.proto:149-356](). Permission enum definition
- [src/internal/middleware/auth/interceptor.go:22-252](). Permission requirements for API endpoints

### Role Bindings

Role bindings associate principals with roles on specific resources:

```mermaid
graph TD
    subgraph "Role Binding Example"
        RB["Role Binding"] -->|"Resource"| Repo["Repository: myrepo"]
        RB -->|"Entries"| E1["Entry 1"]
        RB -->|"Entries"| E2["Entry 2"]
        E1 -->|"Principal"| P1["user:alice@example.com"]
        E1 -->|"Roles"| R1["repoOwner"]
        E2 -->|"Principal"| P2["robot:jenkins"]
        E2 -->|"Roles"| R2["repoWriter"]
    end
```

**Sources:**
- [src/auth/auth.proto:137-146](). RoleBinding message definition
- [src/server/auth/server/api_server.go:646-802](). Role binding evaluation logic

## Authorization Flow

When a client makes an API request, the authorization process follows this flow:

```mermaid
sequenceDiagram
    participant Client
    participant Interceptor as "Auth Interceptor"
    participant Auth as "Auth Service"
    
    Client->>Interceptor: API Request with Token
    Interceptor->>Auth: Extract token, authenticate user
    Auth->>Interceptor: Return user info if token valid
    Interceptor->>Auth: Authorize(user, resource, permission)
    
    Auth->>Auth: Check cluster role bindings
    alt Has required permission at cluster level
        Auth->>Interceptor: Authorized
    else Needs resource-level check
        Auth->>Auth: Check project role bindings (if applicable)
        Auth->>Auth: Check resource role bindings
        Auth->>Interceptor: Return authorization decision
    end
    
    Interceptor->>Client: Allow/deny request
```

**Sources:**
- [src/server/auth/server/api_server.go:646-689](). Role binding evaluation
- [src/server/auth/server/api_server.go:728-755](). Authorize implementation
- [src/internal/middleware/auth/interceptor.go:255-400](). gRPC interceptor logic

## Activating Authentication

The auth system starts in a deactivated state and must be explicitly activated. Upon activation, a root token is generated that grants admin access to the cluster.

```bash
# Basic activation
pachctl auth activate

# Activation with custom root token
pachctl auth activate --supply-root-token

# Activation with OIDC configuration
pachctl auth activate --issuer http://identity-provider:1658/ \
  --client-id pachd \
  --redirect http://pachyderm:30657/authorization-code/callback
```

**Sources:**
- [src/server/auth/cmds/cmds.go:64-240](). Auth activation command
- [src/server/auth/server/api_server.go:447-471](). Activate implementation

## Command Line Interface

The auth system is managed through the `pachctl auth` commands:

### Authentication Commands

```bash
# Log in to Pachyderm
pachctl auth login

# Show current user
pachctl auth whoami

# Create a robot token
pachctl auth get-robot-token myrobot

# Log out
pachctl auth logout
```

### Authorization Commands

```bash
# Check permissions on a repo
pachctl auth check repo myrepo

# Get role bindings for a repo
pachctl auth get repo myrepo

# Set role bindings for a repo
pachctl auth set repo myrepo repoWriter user:alice@example.com

# Check permissions on a project
pachctl auth check project myproject

# Get role bindings for a project
pachctl auth get project myproject

# Set role bindings for a project
pachctl auth set project myproject projectWriter user:bob@example.com
```

**Sources:**
- [src/server/auth/cmds/cmds.go:282-341](). Login command
- [src/server/auth/cmds/cmds.go:386-410](). Whoami command
- [src/server/auth/cmds/cmds.go:577-647](). Check repo command
- [src/server/auth/cmds/cmds.go:616-647](). Set repo role binding command
- [src/server/auth/cmds/cmds.go:649-676](). Get repo role binding command

## Group Management

Pachyderm supports user groups for simplified permission management:

```bash
# Get groups for current user
pachctl auth get-groups

# Get groups for a specific user
pachctl auth get-groups user:alice@example.com
```

OIDC identity providers can automatically populate group membership based on claims in the ID token.

**Sources:**
- [src/server/auth/cmds/cmds.go:519-551](). Get groups command
- [src/server/auth/server/oidc.go:369-370](). Syncing group membership from ID token
- [src/server/auth/server/api_server.go:400-404](). Group membership implementation

## Integration with Pachyderm Components

The auth system integrates with other Pachyderm components:

1. **PFS (Pachyderm File System)**: Controls access to repositories and files
2. **PPS (Pipeline Processing System)**: Manages pipeline permissions
3. **Transactions**: Supports auth operations as part of atomic transactions

**Sources:**
- [src/client/transaction.go:230-266](). Auth client in transaction builder
- [src/server/auth/server/api_server.go:929-982](). Auth integration with pipelines
- [src/server/auth/server/api_server.go:157-195](). Auth bootstrap environment

## Conclusion

Pachyderm's authentication and authorization system provides a robust security layer for controlling access to resources. The system supports OIDC-based authentication, role-based access control, and fine-grained permissions, making it suitable for enterprise deployments with complex security requirements.

For more advanced use cases and enterprise features, see the Enterprise documentation.

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/auth/auth.go](src/auth/auth.go)
- [src/auth/auth.pb.go](src/auth/auth.pb.go)
- [src/auth/auth.proto](src/auth/auth.proto)
- [src/client/transaction.gen.go](src/client/transaction.gen.go)
- [src/client/transaction.go](src/client/transaction.go)
- [src/internal/client/transaction.gen.go](src/internal/client/transaction.gen.go)
- [src/internal/middleware/auth/interceptor.go](src/internal/middleware/auth/interceptor.go)
- [src/internal/testpachd/mock_pachd.go](src/internal/testpachd/mock_pachd.go)
- [src/server/auth/cmds/cmds.go](src/server/auth/cmds/cmds.go)
- [src/server/auth/cmds/cmds_test.go](src/server/auth/cmds/cmds_test.go)
- [src/server/auth/server/api_server.go](src/server/auth/server/api_server.go)
- [src/server/auth/server/oidc.go](src/server/auth/server/oidc.go)
- [src/server/auth/server/roles.go](src/server/auth/server/roles.go)
- [src/server/auth/server/testing/admin_test.go](src/server/auth/server/testing/admin_test.go)
- [src/server/auth/server/testing/auth_test.go](src/server/auth/server/testing/auth_test.go)
- [src/server/auth/testing/auth.go](src/server/auth/testing/auth.go)

</details>



This page documents the authentication system in Pachyderm, which manages user identity verification and token-based access. Authentication determines who you are, while for information about controlling what those authenticated identities can do, see [Authorization](#5.2).

## Overview

Pachyderm's authentication system allows users to securely access the platform using either OIDC (OpenID Connect) integration with identity providers or through robot tokens for automated processes. When enabled, authentication ensures that all interactions with Pachyderm are properly identified and authenticated before being authorized to access resources.

```mermaid
graph TD
    subgraph "Authentication System"
        Auth["Auth Service"]
        OIDC["OIDC Integration"]
        TokenMgmt["Token Management"]
        Sessions["Session Management"]
    end

    User["User"] -->|"1. Login request"| Auth
    Auth -->|"2. Redirect to"| OIDC
    OIDC -->|"3. Verify identity"| IdP["Identity Provider"]
    IdP -->|"4. Return credentials"| OIDC
    OIDC -->|"5. Create session"| Sessions
    Sessions -->|"6. Generate token"| TokenMgmt
    TokenMgmt -->|"7. Return token"| User
    
    Robot["Robot/Pipeline"] -->|"Request token"| Auth
    Auth -->|"Generate robot token"| TokenMgmt
    TokenMgmt -->|"Return token"| Robot
    
    User -->|"API requests with token"| ApiServer["Pachyderm API Server"]
    Robot -->|"API requests with token"| ApiServer
    ApiServer -->|"Validate token"| Auth
```

Sources:
- [src/server/auth/server/api_server.go:1-200]()
- [src/server/auth/server/oidc.go:1-50]()
- [src/auth/auth.go:17-118]()

## Authentication Architecture

The Pachyderm authentication system revolves around the Auth service, which is implemented as a gRPC server that manages user identities, authentication tokens, and integrates with OIDC providers for identity verification.

```mermaid
classDiagram
    class APIServer {
        +authConfig
        +roleBindings
        +members
        +groups
        +oidcStates
        +configCache
        +clusterRoleBindingCache
        +Activate()
        +Deactivate()
        +Authenticate()
        +WhoAmI()
        +GetRobotToken()
        +RevokeAuthToken()
    }
    
    class OIDCConfig {
        +Issuer string
        +ClientId string
        +ClientSecret string
        +RedirectUri string
        +Scopes []string
        +LocalhostIssuer bool
        +UserAccessibleIssuerHost string
    }
    
    class TokenInfo {
        +Subject string
        +Expiration Timestamp
        +HashedToken string
    }
    
    class AuthInterceptor {
        +UnaryInterceptor()
        +StreamInterceptor()
    }
    
    APIServer --> OIDCConfig : uses
    APIServer --> TokenInfo : manages
    AuthInterceptor --> APIServer : validates tokens through
```

Sources:
- [src/server/auth/server/api_server.go:60-130]()
- [src/server/auth/server/oidc.go:60-120]()
- [src/internal/middleware/auth/interceptor.go:10-65]()

## Authentication Methods

Pachyderm supports multiple authentication methods to accommodate different use cases and security requirements.

### OIDC Authentication

OpenID Connect (OIDC) is the primary authentication method for human users. It allows Pachyderm to delegate authentication to external identity providers like Google, GitHub, Okta, or any custom OIDC-compliant provider.

The OIDC authentication flow works as follows:

```mermaid
sequenceDiagram
    participant User
    participant Pachctl as "pachctl CLI"
    participant Pachd as "pachd Auth Service"
    participant IdP as "Identity Provider"
    
    User->>Pachctl: pachctl auth login
    Pachctl->>Pachd: GetOIDCLogin()
    Pachd->>Pachctl: Return login URL and state token
    Pachctl->>User: Display login URL
    User->>IdP: Visit login URL
    IdP->>User: Prompt for credentials
    User->>IdP: Provide credentials
    IdP->>Pachd: Redirect with auth code
    Pachd->>IdP: Exchange code for ID token
    IdP->>Pachd: Return ID token
    Pachd->>Pachd: Validate token and extract email
    Pachd->>Pachd: Generate Pachyderm token
    User->>Pachctl: Authenticate(state)
    Pachctl->>Pachd: Authenticate(state)
    Pachd->>Pachctl: Return Pachyderm token
    Pachctl->>User: Store token in config
```

Sources:
- [src/server/auth/server/oidc.go:130-240]()
- [src/server/auth/server/oidc.go:340-408]()
- [src/server/auth/cmds/cmds.go:30-50]()
- [src/server/auth/cmds/cmds.go:282-341]()

### Robot Tokens

Robot tokens provide a way to authenticate automated processes or services without requiring interactive login. These tokens can be created with specific permissions and optionally with expiration times.

```mermaid
sequenceDiagram
    participant Admin
    participant Pachctl as "pachctl CLI"
    participant Pachd as "pachd Auth Service"
    
    Admin->>Pachctl: pachctl auth get-robot-token robot-name [--ttl duration]
    Pachctl->>Pachd: GetRobotToken(robot-name, ttl)
    Pachd->>Pachd: Generate token for robot:robot-name
    Pachd->>Pachctl: Return token
    Pachctl->>Admin: Display token
```

Sources:
- [src/server/auth/cmds/cmds.go:412-464]()
- [src/server/auth/server/api_server.go:4000-4100]() 

## User Identity Types

Pachyderm manages different types of user identities, each with a specific prefix that indicates its source and type.

| Prefix | Type | Description |
|--------|------|-------------|
| `user:` | Human User | Users authenticated via OIDC with an identity provider |
| `robot:` | Robot User | Automated processes with API tokens |
| `pipeline:` | Pipeline | Pachyderm pipelines that access data |
| `pach:` | System User | Internal Pachyderm system users |
| `internal:` | Background Process | Services running background tasks |
| `group:` | User Group | Collection of users for access control |

Special users include:
- `pach:root`: The root user created when auth is activated, with super-admin privileges

Sources:
- [src/auth/auth.go:18-118]()

## Activating Authentication

Authentication is initially disabled in a fresh Pachyderm cluster. It must be explicitly activated, which creates the initial root token and sets up the basic role bindings.

```mermaid
sequenceDiagram
    participant Admin
    participant Pachctl as "pachctl CLI"
    participant Pachd as "pachd Auth Service"
    
    Admin->>Pachctl: pachctl auth activate
    Pachctl->>Pachd: Activate()
    Pachd->>Pachd: Check if already activated
    Pachd->>Pachd: Generate root token
    Pachd->>Pachd: Create cluster role binding for pach:root
    Pachd->>Pachd: Setup OIDC if configured
    Pachd->>Pachctl: Return root token
    Pachctl->>Admin: Display and store root token
```

**Important Note**: The root token shown during activation is the only way to administrate the cluster if other authentication methods fail. It should be securely stored and not lost.

Sources:
- [src/server/auth/server/api_server.go:450-505]()
- [src/server/auth/cmds/cmds.go:64-240]()

## Token Management

Pachyderm uses tokens for authentication after a user's identity has been established. These tokens are stored securely and can be managed through the API.

### Token Structure and Storage

Authentication tokens in Pachyderm are securely stored using hashing. The actual token is never stored directly; instead, a hash of the token is stored along with the associated subject (username) and expiration time.

```mermaid
graph TD
    Token["Authentication Token"]
    subgraph "Token Storage"
        TokenInfo["TokenInfo {
            subject: string
            expiration: timestamp
            hashed_token: string
        }"]
    end
    
    Token -->|"SHA256 hash"| TokenInfo
    PostgreSQL[(PostgreSQL)] --- TokenInfo
```

Sources:
- [src/auth/auth.proto:90-98]()
- [src/server/auth/server/api_server.go:500-510]()

### Token Revocation

Tokens can be revoked individually or for an entire user at once.

```mermaid
sequenceDiagram
    participant User
    participant Pachctl as "pachctl CLI"
    participant Pachd as "pachd Auth Service"
    
    User->>Pachctl: pachctl auth revoke --token <token>
    Pachctl->>Pachd: RevokeAuthToken(token)
    Pachd->>Pachd: Delete token from storage
    Pachd->>Pachctl: Return success
    
    User->>Pachctl: pachctl auth revoke --user <username>
    Pachctl->>Pachd: RevokeAuthTokensForUser(username)
    Pachd->>Pachd: Delete all tokens for user
    Pachd->>Pachctl: Return success
```

Sources:
- [src/server/auth/cmds/cmds.go:467-517]()
- [src/server/auth/server/api_server.go:4200-4300]()

## OIDC Configuration

Pachyderm can be configured to use OpenID Connect (OIDC) for authentication, allowing users to log in with their existing identity provider accounts.

### Setting Up OIDC

To configure OIDC, you need to set up the following components:

1. An OIDC provider (e.g., Google, GitHub, Okta)
2. Client ID and secret for your Pachyderm instance
3. Redirect URI for the callback after authentication
4. Scope settings to determine what information is requested

The configuration is stored in the authentication server and can be updated via API calls.

```mermaid
graph TD
    subgraph "OIDC Configuration"
        OIDCConfig["OIDCConfig {
            issuer: string
            client_id: string
            client_secret: string
            redirect_uri: string
            scopes: [string]
            require_email_verified: bool
            localhost_issuer: bool
            user_accessible_issuer_host: string
        }"]
    end
    
    SetConfiguration["SetConfiguration API"] -->|"Updates"| OIDCConfig
    GetConfiguration["GetConfiguration API"] -->|"Retrieves"| OIDCConfig
    OIDCConfig -->|"Used by"| AuthService["Auth Service"]
```

Sources:
- [src/auth/auth.proto:60-78]()
- [src/server/auth/server/oidc.go:43-64]()
- [src/server/auth/cmds/cmds.go:130-185]()

### OIDC Login Flow

The OIDC login process involves several steps to securely authenticate a user and create a Pachyderm session:

1. User initiates login through the CLI or API
2. Pachyderm generates a state token and redirects to the identity provider
3. User authenticates with the identity provider
4. Identity provider redirects back to Pachyderm with an authorization code
5. Pachyderm exchanges the code for an ID token
6. Pachyderm validates the ID token and extracts the user's email
7. A Pachyderm session token is generated and returned to the user

During this process, Pachyderm maintains state information in a collection to track the authentication flow and prevent CSRF attacks.

Sources:
- [src/server/auth/server/oidc.go:130-240]()
- [src/server/auth/server/oidc.go:340-408]()
- [src/server/auth/cmds/cmds.go:282-341]()

## Group Membership

Pachyderm supports group-based access control, where users can be members of groups, and permissions can be assigned to groups rather than individual users.

Groups are primarily populated from the OIDC provider's `groups` claim, but can also be managed manually:

```mermaid
graph TD
    User["User (user:email)"]
    Group["Group (group:name)"]
    IdP["Identity Provider"]
    
    IdP -->|"groups claim"| OIDC["OIDC Authentication"]
    OIDC -->|"syncGroupMembership()"| Group
    User -->|"ModifyMembers API"| Group
    Group -->|"GetGroups API"| User
```

Sources:
- [src/server/auth/server/oidc.go:363-370]()
- [src/server/auth/cmds/cmds.go:519-557]()

## Command Line Interface

The `pachctl` command line tool provides several commands for managing authentication:

| Command | Description |
|---------|-------------|
| `pachctl auth activate` | Activate authentication on the cluster |
| `pachctl auth deactivate` | Disable authentication on the cluster |
| `pachctl auth login` | Log in to Pachyderm with your identity provider |
| `pachctl auth logout` | Log out by removing your local auth token |
| `pachctl auth whoami` | Display your current authenticated identity |
| `pachctl auth get-robot-token` | Generate a token for a robot user |
| `pachctl auth revoke` | Revoke an auth token or all tokens for a user |
| `pachctl auth get-groups` | List groups the current or specified user belongs to |
| `pachctl auth check repo` | Check permissions on a repository |
| `pachctl auth get repo` | Get role bindings for a repository |
| `pachctl auth set repo` | Modify role bindings for a repository |

Sources:
- [src/server/auth/cmds/cmds.go:64-676]()

## Authentication Interceptor

All API requests to Pachyderm are processed through an authentication interceptor, which validates the auth token and sets up the authentication context for subsequent authorization checks.

```mermaid
graph TD
    Request["gRPC Request"]
    Request -->|"With auth token header"| Interceptor["Auth Interceptor"]
    Interceptor -->|"Extract token"| Validation["Token Validation"]
    Validation -->|"If valid"| Context["Add auth info to context"]
    Context -->|"Pass to"| Handler["API Handler"]
    Validation -->|"If invalid"| Error["Return auth error"]
```

The interceptor applies different authentication requirements based on the specific API endpoint being called. Some endpoints, like health checks and authentication itself, don't require authentication.

Sources:
- [src/internal/middleware/auth/interceptor.go:1-117]()

## API Reference

The Authentication system exposes the following key API endpoints:

| API Endpoint | Description |
|--------------|-------------|
| `Activate` | Enable authentication on the cluster |
| `Deactivate` | Disable authentication on the cluster |
| `Authenticate` | Exchange OIDC credentials for a Pachyderm token |
| `WhoAmI` | Get information about the currently authenticated user |
| `GetRobotToken` | Generate a token for a robot user |
| `RevokeAuthToken` | Invalidate a specific auth token |
| `RevokeAuthTokensForUser` | Invalidate all tokens for a user |
| `GetOIDCLogin` | Get login URL for OIDC authentication |
| `GetConfiguration` | Retrieve OIDC configuration |
| `SetConfiguration` | Update OIDC configuration |
| `GetGroups` | List groups for the current user |
| `GetGroupsForPrincipal` | List groups for a specific user |
| `ModifyMembers` | Update group membership |

Sources:
- [src/auth/auth.proto:30-568]()
- [src/server/auth/server/api_server.go:60-140]()

---

# Page: Authorization

# Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/auth/auth.go](src/auth/auth.go)
- [src/auth/auth.pb.go](src/auth/auth.pb.go)
- [src/auth/auth.proto](src/auth/auth.proto)
- [src/client/transaction.gen.go](src/client/transaction.gen.go)
- [src/client/transaction.go](src/client/transaction.go)
- [src/internal/client/transaction.gen.go](src/internal/client/transaction.gen.go)
- [src/internal/middleware/auth/interceptor.go](src/internal/middleware/auth/interceptor.go)
- [src/internal/testpachd/mock_pachd.go](src/internal/testpachd/mock_pachd.go)
- [src/server/auth/cmds/cmds.go](src/server/auth/cmds/cmds.go)
- [src/server/auth/cmds/cmds_test.go](src/server/auth/cmds/cmds_test.go)
- [src/server/auth/server/api_server.go](src/server/auth/server/api_server.go)
- [src/server/auth/server/oidc.go](src/server/auth/server/oidc.go)
- [src/server/auth/server/roles.go](src/server/auth/server/roles.go)
- [src/server/auth/server/testing/admin_test.go](src/server/auth/server/testing/admin_test.go)
- [src/server/auth/server/testing/auth_test.go](src/server/auth/server/testing/auth_test.go)
- [src/server/auth/testing/auth.go](src/server/auth/testing/auth.go)

</details>



This document describes Pachyderm's role-based access control (RBAC) system, which governs what actions users and services can perform on various resources within a Pachyderm cluster. For information about user authentication, see [Authentication](#5.1).

## Overview

Pachyderm's authorization system is based on three key concepts:

1. **Resources** - Objects that can be protected (repositories, projects, clusters)
2. **Principals** - Entities that can access resources (users, pipelines, robots)
3. **Roles** - Collections of permissions granted to principals on resources

The authorization system enables you to grant specific sets of permissions to users and services by assigning roles at different resource levels.

```mermaid
flowchart TD
    subgraph "Authorization Components"
        Resource["Resource"]
        Principal["Principal"]
        Role["Role"]
        Permission["Permission"]
        
        Role -->|"contains many"| Permission
        Resource -->|"has"| RoleBinding["Role Binding"]
        Principal -->|"assigned via"| RoleBinding
        Role -->|"granted through"| RoleBinding
    end
```

Sources: [src/auth/auth.go:60-117](), [src/server/auth/server/roles.go:38-168]()

## Resource Types

Pachyderm's authorization system covers several levels of resources:

```mermaid
flowchart TD
    Cluster["Cluster"]
    Project["Project"]
    Repo["Repository"]
    Job["Job"]
    Secret["Secret"]

    Cluster -->|"contains"| Project
    Project -->|"contains"| Repo
    Repo -->|"generates"| Job
    Cluster -->|"contains"| Secret
```

Each resource type has its own set of applicable roles and permissions.

Sources: [src/auth/auth.proto:404-410]()

## Principals and Subjects

Pachyderm uses a structured naming system for different types of principals:

| Principal Type | Prefix | Example | Description |
|----------------|--------|---------|-------------|
| User | `user:` | `user:alice@example.com` | User authenticated via identity provider |
| Robot | `robot:` | `robot:my-robot` | Programmatic access account |
| Pipeline | `pipeline:` | `pipeline:project/name` | Service account for pipelines |
| Internal | `internal:` | `internal:worker` | Service account for internal components |
| Pachyderm | `pach:` | `pach:root` | System users (like the root user) |
| Group | `group:` | `group:developers` | Collection of other principals |

The system also includes a special principal `allClusterUsers` that represents all authenticated users.

Sources: [src/auth/auth.go:18-55](), [src/auth/auth.go:95-96]()

## Roles and Permissions

Roles are collections of permissions that can be assigned to principals. Pachyderm defines several built-in roles:

```mermaid
flowchart TD
    subgraph "Cluster Roles"
        ClusterAdmin["clusterAdmin"]
        OIDCAppAdmin["oidcAppAdmin"]
        IDPAdmin["idpAdmin"]
        IdentityAdmin["identityAdmin"]
        Debugger["debugger"]
        LicenseAdmin["licenseAdmin"]
        SecretAdmin["secretAdmin"]
    end

    subgraph "Project Roles"
        ProjectCreator["projectCreator"]
        ProjectOwner["projectOwner"]
        ProjectWriter["projectWriter"]
        ProjectViewer["projectViewer"]
    end

    subgraph "Repository Roles"
        RepoOwner["repoOwner"]
        RepoWriter["repoWriter"]
        RepoReader["repoReader"]
    end

    RepoReader -->|"inherits"| RepoWriter
    RepoWriter -->|"inherits"| RepoOwner
    ProjectViewer -->|"inherits"| ProjectWriter
    ProjectWriter -->|"inherits"| ProjectOwner
```

Sources: [src/server/auth/server/roles.go:38-168](), [src/auth/auth.go:60-117]()

### Repository Roles

Repository roles control access to repositories:

| Role | Permissions | Description |
|------|-------------|-------------|
| `repoReader` | REPO_READ, REPO_INSPECT_COMMIT, etc. | Can view files, commits, and branches |
| `repoWriter` | All reader permissions + REPO_WRITE, etc. | Can also create commits and write files |
| `repoOwner` | All writer permissions + REPO_MODIFY_BINDINGS, etc. | Can also manage access and delete the repo |

Sources: [src/server/auth/server/roles.go:38-83]()

### Project Roles

Project roles control access to projects and resources within them:

| Role | Permissions | Description |
|------|-------------|-------------|
| `projectViewer` | PROJECT_LIST_REPO, etc. | Can view resources in the project |
| `projectWriter` | All viewer permissions + PROJECT_CREATE_REPO, etc. | Can create repos and pipelines |
| `projectOwner` | All writer permissions + PROJECT_MODIFY_BINDINGS, etc. | Can manage access and delete resources |
| `projectCreator` | CLUSTER_CREATE_PROJECT | Can create new projects |

Sources: [src/server/auth/server/roles.go:267-321]()

### Cluster Roles

Cluster roles control access to cluster-wide resources:

| Role | Description |
|------|-------------|
| `clusterAdmin` | Full access to all cluster resources and operations |
| `oidcAppAdmin` | Can manage OIDC applications |
| `idpAdmin` | Can manage identity providers |
| `identityAdmin` | Can configure the identity service |
| `debugger` | Can produce debug dumps |
| `licenseAdmin` | Can manage enterprise licenses |
| `secretAdmin` | Can manage secrets |

Sources: [src/server/auth/server/roles.go:84-136]()

## Role Bindings

Role bindings connect principals to roles on specific resources. They are stored in a collection within the Pachyderm database.

```mermaid
flowchart TD
    subgraph "Role Binding Example"
        Resource["Resource
        (e.g., Repo 'foo')"]
        
        Principal1["Principal
        (e.g., 'user:alice')"]
        
        Principal2["Principal
        (e.g., 'robot:build')"]
        
        Role1["Role
        (e.g., 'repoOwner')"]
        
        Role2["Role
        (e.g., 'repoWriter')"]
        
        Resource -->|"has role binding"| RoleBinding["RoleBinding
        {
            'user:alice': ['repoOwner'],
            'robot:build': ['repoWriter'] 
        }"]
        
        Principal1 -->|"assigned"| Role1
        Principal2 -->|"assigned"| Role2
    end
```

Sources: [src/auth/auth.proto:142-146]()

## Authorization Flow

When a request is made to Pachyderm, the authorization system evaluates whether the principal has the necessary permissions:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Interceptor as "Auth Interceptor"
    participant APIServer as "API Server"
    participant RoleBindings as "Role Bindings"
    
    Client->>Interceptor: API Request + Auth Token
    Interceptor->>Interceptor: Extract subject from token
    
    alt Auth disabled
        Interceptor->>APIServer: Allow request
    else Auth enabled
        Interceptor->>APIServer: Check required permissions
        APIServer->>RoleBindings: Get relevant role bindings
        
        par Evaluate permissions
            APIServer->>APIServer: Check cluster roles
            APIServer->>APIServer: Check project roles (if applicable)
            APIServer->>APIServer: Check resource-specific roles
        end
        
        alt Has permission
            APIServer->>Client: Process request and return result
        else Lacks permission
            APIServer->>Client: Return "not authorized" error
        end
    end
```

Sources: [src/internal/middleware/auth/interceptor.go:1-189](), [src/server/auth/server/api_server.go:634-770]()

## Authorization Implementation

The authorization logic is implemented in the `evaluateRoleBindingInTransaction` method in the API server:

```mermaid
flowchart TD
    Request["Authorize Request"] --> EvalRoleBinding["evaluateRoleBindingInTransaction()"]
    EvalRoleBinding --> SpecRepo{"Is it a spec repo?"}
    
    SpecRepo -->|"Yes"| EvalSpecRepo["Add all users as repoReader"]
    SpecRepo -->|"No"| SkipSpec["Skip special handling"]
    
    EvalSpecRepo --> CheckCluster["Check cluster role bindings"]
    SkipSpec --> CheckCluster
    
    CheckCluster --> Satisfied{"All permissions\nsatisfied?"}
    
    Satisfied -->|"Yes"| ReturnAuthorized["Return authorized response"]
    Satisfied -->|"No"| CheckProject{"Is it a repo?"}
    
    CheckProject -->|"Yes"| EvalProject["Check project role bindings"]
    CheckProject -->|"No"| SkipProject["Skip project check"]
    
    EvalProject --> CheckResource["Check resource-specific role bindings"]
    SkipProject --> CheckResource
    
    CheckResource --> FinalCheck{"All permissions\nsatisfied?"}
    
    FinalCheck -->|"Yes"| ReturnAuthorized
    FinalCheck -->|"No"| ReturnUnauthorized["Return unauthorized response"]
```

Sources: [src/server/auth/server/api_server.go:634-770]()

## Managing Role Bindings

### Command-Line Interface

Pachyderm provides CLI commands to manage role bindings:

```
# Check permissions on a repo
pachctl auth check repo my-repo

# Get role bindings for a repo
pachctl auth get repo my-repo

# Set a role binding for a user on a repo
pachctl auth set repo my-repo repoWriter user:alice@example.com

# Remove a role binding
pachctl auth set repo my-repo none user:alice@example.com
```

Sources: [src/server/auth/cmds/cmds.go:577-647]()

### Programmatic API

Role bindings can also be managed programmatically:

```go
// Check permissions
permissions, err := client.GetPermissions(client.Ctx(), &auth.GetPermissionsRequest{
    Resource: repo.AuthResource(),
})

// Modify role binding
_, err := client.ModifyRoleBinding(client.Ctx(), &auth.ModifyRoleBindingRequest{
    Resource:  repo.AuthResource(),
    Principal: "user:alice@example.com",
    Roles:     []string{auth.RepoWriterRole},
})
```

Sources: [src/server/auth/cmds/cmds.go:577-647](), [src/server/auth/server/api_server.go:856-917]()

## Authorization Storage

Role bindings are stored in a PostgreSQL database collection, which is accessed through the `roleBindings` collection in the API server:

```mermaid
flowchart TD
    subgraph "Storage"
        API["Auth API Server"] -->|"Read/Write"| Collection["roleBindings Collection"]
        Collection -->|"Stores in"| PostgreSQL[(PostgreSQL)]
        
        API -->|"Caches"| Cache["clusterRoleBindingCache"]
    end
```

For performance reasons, cluster role bindings are cached in memory to avoid database lookups for every authorization check.

Sources: [src/server/auth/server/api_server.go:71-78](), [src/server/auth/server/api_server.go:106-130]()

## Authorization in Transactions

Pachyderm supports executing operations within transactions, where multiple operations succeed or fail together. Authorization checks are also supported within transactions:

```mermaid
flowchart TD
    subgraph "Transaction Authorization"
        TxnContext["Transaction Context"] -->|"Contains"| WhoAmI["WhoAmI()"]
        APIServer["API Server"] -->|"Uses"| AuthorizeInTxn["AuthorizeInTransaction()"]
        AuthorizeInTxn -->|"Gets principal from"| WhoAmI
        AuthorizeInTxn -->|"Evaluates"| RoleBindings["Role Bindings"]
        AuthorizeInTxn -->|"Returns"| AuthResponse["Authorized/Unauthorized"]
    end
```

Transaction-specific authorization functions like `AuthorizeInTransaction`, `CheckRepoIsAuthorizedInTransaction`, etc., ensure proper permission checking within transaction contexts.

Sources: [src/server/auth/server/api_server.go:727-754](), [src/client/transaction.go:1-78]()

## Special Authorization Cases

### Pipeline Authorization

Pipelines have special authorization handling:

1. Pipelines get automatic `repoReader` access to input repositories
2. Pipelines get automatic `repoWriter` access to their output repositories
3. For cron inputs, pipelines get `repoWriter` access to source repositories

Methods like `AddPipelineReaderToRepoInTransaction` handle these special cases.

Sources: [src/server/auth/server/api_server.go:933-957]()

### Cluster-Wide Authorization

Some operations require cluster-wide permissions, checked via methods like `checkClusterIsAuthorized`. This ensures that only administrators can perform sensitive operations like activating auth or managing enterprise licenses.

Sources: [src/internal/middleware/auth/interceptor.go:33-91]()

## Authorization Debugging

You can troubleshoot authorization issues using:

1. The `pachctl auth check` command to see what permissions a user has
2. The `pachctl auth get` command to view existing role bindings
3. Server logs, which contain authorization decisions and errors

For security reasons, error messages sent to clients contain minimal details, while more detailed information is available in server logs.

Sources: [src/server/auth/cmds/cmds.go:577-713]()

---

# Page: Deployment and Configuration

# Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [etc/helm/examples/local-dev-values.yaml](etc/helm/examples/local-dev-values.yaml)
- [etc/helm/pachyderm/Chart.yaml](etc/helm/pachyderm/Chart.yaml)
- [etc/helm/pachyderm/templates/_helpers.tpl](etc/helm/pachyderm/templates/_helpers.tpl)
- [etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml](etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml)
- [etc/helm/pachyderm/templates/console/deployment.yaml](etc/helm/pachyderm/templates/console/deployment.yaml)
- [etc/helm/pachyderm/templates/console/secret.yaml](etc/helm/pachyderm/templates/console/secret.yaml)
- [etc/helm/pachyderm/templates/console/service.yaml](etc/helm/pachyderm/templates/console/service.yaml)
- [etc/helm/pachyderm/templates/etcd/statefulset.yaml](etc/helm/pachyderm/templates/etcd/statefulset.yaml)
- [etc/helm/pachyderm/templates/pachd/deployment.yaml](etc/helm/pachyderm/templates/pachd/deployment.yaml)
- [etc/helm/pachyderm/templates/pachd/service.yaml](etc/helm/pachyderm/templates/pachd/service.yaml)
- [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml](etc/helm/pachyderm/templates/pgbouncer/deployment.yaml)
- [etc/helm/pachyderm/templates/proxy/deployment.yaml](etc/helm/pachyderm/templates/proxy/deployment.yaml)
- [etc/helm/pachyderm/templates/tests/test-connection.yaml](etc/helm/pachyderm/templates/tests/test-connection.yaml)
- [etc/helm/pachyderm/values.schema.json](etc/helm/pachyderm/values.schema.json)
- [etc/helm/pachyderm/values.yaml](etc/helm/pachyderm/values.yaml)
- [etc/helm/test/local_test.go](etc/helm/test/local_test.go)
- [etc/kubernetes-prometheus/manifests-all.yaml](etc/kubernetes-prometheus/manifests-all.yaml)
- [etc/testing/circle/build.sh](etc/testing/circle/build.sh)
- [etc/testing/circle/deploy_test.sh](etc/testing/circle/deploy_test.sh)
- [etc/testing/circle/helm-values.yaml](etc/testing/circle/helm-values.yaml)
- [etc/testing/circle/install.sh](etc/testing/circle/install.sh)
- [etc/testing/circle/kube_debug.sh](etc/testing/circle/kube_debug.sh)
- [etc/testing/circle/rootless_test.sh](etc/testing/circle/rootless_test.sh)
- [etc/testing/circle/start-minikube.sh](etc/testing/circle/start-minikube.sh)
- [etc/testing/circle/upload_stats.sh](etc/testing/circle/upload_stats.sh)
- [etc/testing/examples.sh](etc/testing/examples.sh)
- [etc/testing/gatekeeper.yaml](etc/testing/gatekeeper.yaml)
- [etc/testing/lint.sh](etc/testing/lint.sh)
- [etc/testing/opa-constraints.yaml](etc/testing/opa-constraints.yaml)
- [etc/testing/opa-policies/limts-and-requests.yaml](etc/testing/opa-policies/limts-and-requests.yaml)
- [etc/testing/opa-policies/required-probes.yaml](etc/testing/opa-policies/required-probes.yaml)

</details>



This document provides detailed information on deploying and configuring Pachyderm across various environments. It covers Helm-based deployment options, configuration parameters, storage backend choices, cloud provider-specific settings, and post-deployment steps. For information on using the deployed system, see [Key Concepts](#1.1).

## Deployment Architecture

The following diagram illustrates the components deployed in a typical Pachyderm cluster and how they relate to each other:

```mermaid
graph TD
    Client["Client Applications"] -->|"Uses"| PachCTL["pachctl CLI"]
    PachCTL -->|"API Requests"| PachdServer["pachd Server"]

    subgraph "Kubernetes Cluster"
        PachdServer -->|"Uses"| ETCD["etcd StatefulSet"]
        PachdServer -->|"Uses"| PostgreSQL["PostgreSQL StatefulSet"]
        PachdServer -->|"Uses"| PGBouncer["PG Bouncer Deployment"]
        
        ConsoleUI["Console Deployment"] -->|"API Requests"| PachdServer
        
        PachydermProxy["Pachyderm Proxy"] -->|"Routes to"| PachdServer
        PachydermProxy -->|"Routes to"| ConsoleUI
        
        subgraph "Services"
            PachdService["pachd Service"] -->|"Exposes"| PachdServer
            ETCDService["etcd Service"] -->|"Exposes"| ETCD
            PGBouncerService["pg-bouncer Service"] -->|"Exposes"| PGBouncer
            ConsoleService["console Service"] -->|"Exposes"| ConsoleUI
            ProxyService["pachyderm-proxy Service"] -->|"Exposes"| PachydermProxy
        end
    end

    subgraph "Storage"
        PachdServer -->|"Writes to"| ObjectStorage["Object Storage"]
        ObjectStorage -->|"Can be"| S3Storage["S3 Storage"]
        ObjectStorage -->|"Can be"| GCSStorage["GCS Storage"]
        ObjectStorage -->|"Can be"| AzureStorage["Azure Blob Storage"]
        ObjectStorage -->|"Can be"| LocalStorage["Local Storage"]
    end
```

Sources: [etc/helm/pachyderm/Chart.yaml](), [etc/helm/pachyderm/values.yaml](), [etc/helm/pachyderm/templates/pachd/deployment.yaml](), [etc/helm/pachyderm/templates/etcd/statefulset.yaml](), [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml](), [etc/helm/pachyderm/templates/console/deployment.yaml]()

## Deployment Methods

### Helm Chart Deployment

The primary and recommended method to deploy Pachyderm is using the Helm chart located in the repository. This method provides extensive customization options through the values.yaml file.

Basic installation with default settings:

```bash
helm install pachyderm etc/helm/pachyderm --set deployTarget=<target>
```

Where `<target>` must be one of: `LOCAL`, `GOOGLE`, `AMAZON`, `MICROSOFT`, or `CUSTOM`.

For more complex configurations, create a custom values file:

```bash
helm install pachyderm etc/helm/pachyderm -f my-values.yaml
```

### Local Development Deployment

For local development and testing, Pachyderm provides convenience commands in the Makefile:

```bash
make launch-dev
```

This command deploys Pachyderm to a local Kubernetes cluster with development-friendly settings. It uses the values file in [etc/helm/examples/local-dev-values.yaml:1-33]().

Sources: [Makefile:172-178]()

## Configuration Options

### Helm Configuration Flow

The following diagram illustrates how configuration from the `values.yaml` file flows to the deployed Kubernetes resources:

```mermaid
graph TD
    ValuesYAML["values.yaml"] -->|"Applied to"| HelmChart["Helm Chart"]
    HelmChart -->|"Creates"| K8sResources["Kubernetes Resources"]

    subgraph "Main Configuration Sections"
        ValuesYAML --> DeployTarget["deployTarget (Storage Type)"]
        ValuesYAML --> GlobalConfig["global (PostgreSQL, Image Settings)"]
        ValuesYAML --> PachdConfig["pachd (Main Server Config)"]
        ValuesYAML --> ETCDConfig["etcd (Metadata Storage)"]
        ValuesYAML --> ConsoleConfig["console (Web UI)"]
        ValuesYAML --> IngressConfig["ingress (External Access)"]
    end

    DeployTarget -->|"Determines"| StorageBackend["Storage Backend"]
    GlobalConfig -->|"Configures"| PGSettings["PostgreSQL Settings"]
    GlobalConfig -->|"Configures"| ImageSettings["Image Registry Settings"]
    
    PachdConfig -->|"Creates"| PachdDeployment["pachd Deployment"]
    PachdConfig -->|"Creates"| PachdService["pachd Service"]
    PachdConfig -->|"Sets"| ResourceLimits["Resource Limits"]
    PachdConfig -->|"Sets"| StorageDetails["Storage Details"]
    
    ETCDConfig -->|"Creates"| ETCDStatefulSet["etcd StatefulSet"]
    ETCDConfig -->|"Creates"| ETCDService["etcd Service"]
    
    ConsoleConfig -->|"Creates"| ConsoleDeployment["Console Deployment"]
    ConsoleConfig -->|"Creates"| ConsoleService["Console Service"]
    
    IngressConfig -->|"Creates"| IngressResource["Ingress Resource"]
```

Sources: [etc/helm/pachyderm/values.yaml](), [etc/helm/pachyderm/values.schema.json](), [etc/helm/pachyderm/templates/_helpers.tpl]()

### Storage Configuration

The most important configuration setting is the `deployTarget`, which determines the storage backend used by Pachyderm. This is processed by the helper function `pachyderm.storageBackend` in [etc/helm/pachyderm/templates/_helpers.tpl:7-24]().

```mermaid
graph TD
    DeployTarget["deployTarget Setting"] -->|"Determines"| StorageBackend["Storage Backend"]
    
    StorageBackend -->|"Option 1"| LOCAL["LOCAL"]
    StorageBackend -->|"Option 2"| AMAZON["AMAZON (S3)"]
    StorageBackend -->|"Option 3"| GOOGLE["GOOGLE (GCS)"]
    StorageBackend -->|"Option 4"| MICROSOFT["MICROSOFT (Azure)"]
    StorageBackend -->|"Option 5"| CUSTOM["CUSTOM"]

    LOCAL -->|"Requires"| HostPathConfig["pachd.storage.local.hostPath"]
    
    AMAZON -->|"Requires"| S3Config["pachd.storage.amazon.*"]
    S3Config -->|"Setting"| S3Bucket["bucket"]
    S3Config -->|"Setting"| S3Region["region"]
    S3Config -->|"Setting"| S3Creds["id & secret"]
    
    GOOGLE -->|"Requires"| GCSConfig["pachd.storage.google.*"]
    GCSConfig -->|"Setting"| GCSBucket["bucket"]
    GCSConfig -->|"Setting"| GCSCred["cred (Service Account JSON)"]
    
    MICROSOFT -->|"Requires"| AzureConfig["pachd.storage.microsoft.*"]
    AzureConfig -->|"Setting"| AzureContainer["container"]
    AzureConfig -->|"Setting"| AzureCreds["id & secret"]
    
    CUSTOM -->|"Requires"| StorageURLConfig["pachd.storage.storageURL"]
```

Sources: [etc/helm/pachyderm/values.yaml:7-8](), [etc/helm/pachyderm/templates/pachd/deployment.yaml:53-56](), [etc/helm/pachyderm/templates/pachd/deployment.yaml:105-118]()

#### Storage Configuration Examples

Below are examples of storage configuration for different environments:

##### Local Storage (Development)

```yaml
deployTarget: LOCAL
pachd:
  storage:
    local:
      hostPath: /var/pachyderm-data
```

##### Amazon S3

```yaml
deployTarget: AMAZON
pachd:
  storage:
    storageURL: s3://my-bucket?region=us-west-2
    amazon:
      bucket: my-bucket
      region: us-west-2
      id: AKIAIOSFODNN7EXAMPLE
      secret: wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
```

##### Google Cloud Storage

```yaml
deployTarget: GOOGLE
pachd:
  storage:
    google:
      bucket: my-gcs-bucket
```

##### Azure Blob Storage

```yaml
deployTarget: MICROSOFT
pachd:
  storage:
    microsoft:
      container: my-container
      id: my-account-name
      secret: my-account-key
```

### PostgreSQL Configuration

PostgreSQL settings are configured in the `global.postgresql` section of values.yaml:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `postgresqlUsername` | Username for PostgreSQL | `pachyderm` |
| `postgresqlPassword` | Password for PostgreSQL user | `insecure-user-password` |
| `postgresqlDatabase` | Database name | `pachyderm` |
| `postgresqlHost` | PostgreSQL hostname | `postgres` |
| `postgresqlPort` | PostgreSQL port | `5432` |
| `postgresqlSSL` | SSL mode for PostgreSQL connections | `prefer` |

Sources: [etc/helm/pachyderm/values.yaml:9-44](), [etc/helm/pachyderm/templates/pachd/deployment.yaml:61-82](), [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml]()

### ETCD Configuration

ETCD is configured in the `etcd` section:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `dynamicNodes` | Number of ETCD replicas | `1` |
| `storageClass` | Kubernetes storage class | `""` |
| `storageSize` | Size of storage volumes | `10Gi` |
| `resources.requests` | Resource requests | `{}` |
| `resources.limits` | Resource limits | `{}` |

Sources: [etc/helm/pachyderm/values.yaml:571-620](), [etc/helm/pachyderm/templates/etcd/statefulset.yaml]()

### Console (Web UI) Configuration

The Console UI is configured in the `console` section:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enabled` | Enable/disable Console | `true` |
| `image.repository` | Console image repository | `pachyderm/haberdashery` |
| `image.tag` | Console image tag | `Chart.AppVersion` |
| `service.type` | Service type | `ClusterIP` |
| `config.oauthClientID` | OAuth client ID | `console` |

Sources: [etc/helm/pachyderm/values.yaml:523-563](), [etc/helm/pachyderm/templates/console/deployment.yaml](), [etc/helm/pachyderm/templates/console/service.yaml]()

### Authentication and Authorization

To enable authentication:

```yaml
pachd:
  activateAuth: true
  oauthClientID: "pachd"
```

For more advanced authentication including external identity providers, see [Authentication](#5.1).

Sources: [etc/helm/pachyderm/templates/pachd/deployment.yaml:231-287]()

### Ingress Configuration

To expose Pachyderm externally with an ingress:

```yaml
ingress:
  enabled: true
  host: "pachd.example.com"
  tls:
    enabled: true
    secretName: "pachd-tls-cert"
```

Sources: [etc/helm/pachyderm/values.yaml:621-638]()

## Deployment Patterns

Common deployment patterns for different environments:

```mermaid
graph TD
    subgraph "Local Development"
        LocalK8s["Minikube/Kind"] --> LocalDeploy["Helm with LOCAL target"]
        LocalDeploy --> MinioDeploy["Minio for Object Storage"]
        LocalDeploy --> LocalPG["Local PostgreSQL"]
        LocalDeploy --> LocalETCD["Local etcd"]
    end
    
    subgraph "AWS Production"
        EKS["Amazon EKS"] --> AWSHelmDeploy["Helm with AMAZON target"]
        AWSHelmDeploy --> S3Storage["S3 Bucket"]
        AWSHelmDeploy --> RDSOption["Amazon RDS PostgreSQL"]
        AWSHelmDeploy --> EKSLoadBalancer["ELB/ALB for Ingress"]
    end
    
    subgraph "GCP Production"
        GKE["Google GKE"] --> GCPHelmDeploy["Helm with GOOGLE target"]
        GCPHelmDeploy --> GCSStorage["GCS Bucket"]
        GCPHelmDeploy --> CloudSQLOption["Cloud SQL PostgreSQL"]
        GCPHelmDeploy --> GCPIngress["GCP Load Balancer"]
    end
    
    subgraph "Azure Production"
        AKS["Azure AKS"] --> AzureHelmDeploy["Helm with MICROSOFT target"]
        AzureHelmDeploy --> AzureBlobStorage["Azure Blob Storage"]
        AzureHelmDeploy --> AzureDBOption["Azure Database for PostgreSQL"]
        AzureHelmDeploy --> AzureLoadBalancer["Azure Load Balancer"]
    end
```

### Cloud Provider-Specific Configurations

#### AWS (EKS) Deployment

```yaml
deployTarget: AMAZON
pachd:
  storage:
    amazon:
      bucket: my-pachyderm-data
      region: us-west-2
  service:
    type: LoadBalancer
etcd:
  storageClass: "gp2"  # AWS EBS storage class
  storageSize: 500Gi   # Recommended size for AWS
```

The Makefile provides helper commands for setting up AWS resources:
```bash
make amazon-cluster
```

Sources: [Makefile:340-360]()

#### Google Cloud (GKE) Deployment

```yaml
deployTarget: GOOGLE
pachd:
  storage:
    google:
      bucket: my-pachyderm-data
  service:
    type: LoadBalancer
etcd:
  storageClass: "standard"  # GCE Persistent Disk
  storageSize: 50Gi         # Recommended for GCP
```

The Makefile provides helper commands for setting up GCP resources:
```bash
make google-cluster
```

Sources: [Makefile:340-348]()

#### Azure (AKS) Deployment

```yaml
deployTarget: MICROSOFT
pachd:
  storage:
    microsoft:
      container: my-pachyderm-container
  service:
    type: LoadBalancer
etcd:
  storageClass: "managed-premium"  # Azure Disk
  storageSize: 256Gi               # Recommended for Azure
```

The Makefile provides helper commands for setting up Azure resources:
```bash
make microsoft-cluster
```

Sources: [Makefile:376-381]()

## Advanced Configuration

### Resource Requirements

Set resource requirements for components:

```yaml
pachd:
  resources:
    requests:
      cpu: "2"
      memory: "4G"
    limits:
      cpu: "4"
      memory: "8G"
etcd:
  resources:
    requests:
      cpu: "1"
      memory: "2G"
    limits:
      cpu: "2"
      memory: "4G"
```

### TLS Configuration

Enable TLS for secure communication:

```yaml
pachd:
  tls:
    enabled: true
    secretName: "pachd-tls-cert"
```

### Cloud SQL Auth Proxy

For Google Cloud SQL:

```yaml
cloudsqlAuthProxy:
  enabled: true
  connectionName: "my-project:us-central1:my-postgres-instance"
  port: 5432
  iamLogin: false
```

Sources: [etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml]()

### Integration with HPE Determined

Pachyderm can be integrated with HPE Determined for machine learning:

```yaml
determined:
  enabled: true
  detVersion: "0.38.0"
  integrations:
    pachyderm:
      address: "grpc://pachd.default.svc.cluster.local:30650"
```

Sources: [etc/helm/pachyderm/values.yaml:64-496]()

## Post-Deployment Steps

### Verifying the Deployment

After deploying Pachyderm, verify the installation:

1. Check that all pods are running:
   ```bash
   kubectl get pods
   ```

2. Configure the `pachctl` CLI:
   ```bash
   # For LoadBalancer service type
   pachctl config update context <context-name> --pachd-address=<external-ip>:650
   
   # For NodePort service type
   pachctl config update context <context-name> --pachd-address=<node-ip>:30650
   ```

3. Verify that you can communicate with the cluster:
   ```bash
   pachctl version
   ```

### Troubleshooting

Common troubleshooting steps:

1. Check pod logs:
   ```bash
   kubectl logs -l app=pachd
   kubectl logs -l app=etcd
   ```

2. Validate Helm configuration:
   ```bash
   helm get values pachyderm
   ```

3. Check PersistentVolume status:
   ```bash
   kubectl get pv,pvc
   ```

4. Debug networking issues:
   ```bash
   kubectl get services
   kubectl describe service pachd
   ```

Sources: [etc/testing/circle/kube_debug.sh]()

## Summary

Pachyderm's deployment and configuration system is built around Kubernetes and Helm, offering flexibility for various environments from local development to large-scale cloud deployments. The key considerations for a successful deployment are:

1. Selecting the appropriate storage backend for your environment
2. Sizing the resources correctly for your workload
3. Configuring networking and access based on your requirements
4. Setting up authentication and authorization if needed

For additional details on using the deployed Pachyderm system, refer to subsequent sections on the Pachyderm File System ([PFS](#3)) and Pipeline Processing System ([PPS](#4)).

---

# Page: Helm Deployment

# Helm Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/helm/examples/local-dev-values.yaml](etc/helm/examples/local-dev-values.yaml)
- [etc/helm/pachyderm/Chart.yaml](etc/helm/pachyderm/Chart.yaml)
- [etc/helm/pachyderm/templates/_helpers.tpl](etc/helm/pachyderm/templates/_helpers.tpl)
- [etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml](etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml)
- [etc/helm/pachyderm/templates/console/deployment.yaml](etc/helm/pachyderm/templates/console/deployment.yaml)
- [etc/helm/pachyderm/templates/console/secret.yaml](etc/helm/pachyderm/templates/console/secret.yaml)
- [etc/helm/pachyderm/templates/console/service.yaml](etc/helm/pachyderm/templates/console/service.yaml)
- [etc/helm/pachyderm/templates/etcd/statefulset.yaml](etc/helm/pachyderm/templates/etcd/statefulset.yaml)
- [etc/helm/pachyderm/templates/pachd/deployment.yaml](etc/helm/pachyderm/templates/pachd/deployment.yaml)
- [etc/helm/pachyderm/templates/pachd/service.yaml](etc/helm/pachyderm/templates/pachd/service.yaml)
- [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml](etc/helm/pachyderm/templates/pgbouncer/deployment.yaml)
- [etc/helm/pachyderm/templates/proxy/deployment.yaml](etc/helm/pachyderm/templates/proxy/deployment.yaml)
- [etc/helm/pachyderm/templates/tests/test-connection.yaml](etc/helm/pachyderm/templates/tests/test-connection.yaml)
- [etc/helm/pachyderm/values.schema.json](etc/helm/pachyderm/values.schema.json)
- [etc/helm/pachyderm/values.yaml](etc/helm/pachyderm/values.yaml)
- [etc/helm/test/local_test.go](etc/helm/test/local_test.go)
- [etc/testing/opa-constraints.yaml](etc/testing/opa-constraints.yaml)
- [etc/testing/opa-policies/limts-and-requests.yaml](etc/testing/opa-policies/limts-and-requests.yaml)
- [etc/testing/opa-policies/required-probes.yaml](etc/testing/opa-policies/required-probes.yaml)

</details>



This page documents how to deploy Pachyderm on Kubernetes using Helm, the package manager for Kubernetes. Helm simplifies the installation, upgrade, and management of Pachyderm by managing its complex deployment configurations. For information about non-Helm deployment methods, see [Manual Deployment](#6.2).

## Overview of Pachyderm's Helm Chart

Pachyderm provides an official Helm chart that packages all necessary Kubernetes resources required to deploy a fully functional Pachyderm cluster. The chart allows customization through a comprehensive set of configuration values.

```mermaid
graph TD
    subgraph "Pachyderm Helm Chart Structure"
        HC["pachyderm Chart"] --> VY["values.yaml<br>Default Configuration"]
        HC --> CY["Chart.yaml<br>Metadata & Dependencies"]
        HC --> TF["templates/<br>K8s Resource Templates"]
        
        TF --> PDT["pachd/<br>Core Service Templates"]
        TF --> EDT["etcd/<br>Metadata Storage Templates"]
        TF --> PGBT["pgbouncer/<br>Connection Pooler"]
        TF --> CST["console/<br>UI Templates"]
        TF --> PT["proxy/<br>Gateway Templates"]
        TF --> HT["_helpers.tpl<br>Helper Functions"]
        
        CY --> DEP["Dependencies<br>postgresql, loki-stack"]
    end
```

Sources:
- [etc/helm/pachyderm/Chart.yaml]()
- [etc/helm/pachyderm/values.yaml]()
- [etc/helm/pachyderm/templates/_helpers.tpl]()

## Prerequisites

Before deploying Pachyderm using Helm, ensure you have:

1. A Kubernetes cluster (v1.16.0+)
2. Helm (v3.x+) installed
3. kubectl configured to communicate with your cluster
4. Access to object storage (for non-local deployments)
5. Storage classes configured on your cluster (for persistent volumes)

## Components Deployed by the Helm Chart

When you deploy Pachyderm using Helm, the following components are created in your Kubernetes cluster:

```mermaid
graph TD
    subgraph "Pachyderm Deployment Architecture"
        CH["Helm Chart<br>pachyderm"]
        
        subgraph "Core Components"
            PD["pachd<br>Main Service"]
            PW["pachw<br>Worker Pods"]
            ETD["etcd<br>Metadata Storage"]
            PG["PostgreSQL<br>Database"]
            PGB["pg-bouncer<br>Connection Pooler"]
        end
        
        subgraph "Optional Components"
            CS["console<br>Web UI"]
            LK["loki<br>Logging"]
            CSQL["cloudsql-auth-proxy<br>For GCP"]
            PRX["pachyderm-proxy<br>Ingress Gateway"]
        end
        
        CH --> PD
        CH --> ETD
        CH --> PG
        CH --> PGB
        CH --> CS
        CH --> LK
        CH --> CSQL
        CH --> PRX
        CH --> PW
        
        PD --> PW
        PG --> PGB --> PD
        ETD --> PD
        LK --> PD
    end
```

Sources:
- [etc/helm/pachyderm/templates/pachd/deployment.yaml]()
- [etc/helm/pachyderm/templates/etcd/statefulset.yaml]()
- [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml]()
- [etc/helm/pachyderm/templates/console/deployment.yaml]()

## Basic Deployment

### Adding the Pachyderm Helm Repository

```bash
helm repo add pachyderm https://helm.pachyderm.com
helm repo update
```

### Simple Installation Command

```bash
helm install pachyderm pachyderm/pachyderm --set deployTarget=<STORAGE_PROVIDER>
```

Replace `<STORAGE_PROVIDER>` with one of: `GOOGLE`, `AMAZON`, `MICROSOFT`, `MINIO`, `CUSTOM`, or `LOCAL`.

## Key Configuration Parameters

The Pachyderm Helm chart offers extensive configuration options defined in the `values.yaml` file. Below are the key parameters you'll likely need to adjust.

### Storage Backend Configuration

The `deployTarget` parameter is mandatory and must be set to one of the supported storage providers:

```yaml
# Deploy Target configures the storage backend to use and cloud provider
# settings (storage classes, etc). It must be one of GOOGLE, AMAZON,
# MINIO, MICROSOFT, CUSTOM or LOCAL.
deployTarget: "AMAZON"
```

For each storage provider, specific configuration is required in the values file. For example, for AWS S3:

```yaml
pachd:
  storage:
    amazon:
      bucket: "my-pachyderm-bucket"
      id: "AKIAIOSFODNN7EXAMPLE"
      region: "us-west-2"
      secret: "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
```

Sources:
- [etc/helm/pachyderm/values.yaml:4-7]()
- [etc/helm/pachyderm/templates/_helpers.tpl:7-24]()

### PostgreSQL Configuration

Pachyderm uses PostgreSQL for storing metadata. You can use an external PostgreSQL instance or have the Helm chart deploy one for you:

```yaml
global:
  postgresql:
    postgresqlUsername: "pachyderm"
    postgresqlPassword: "your-secure-password"
    postgresqlDatabase: "pachyderm"
    # If using external database:
    postgresqlHost: "your-postgres-host"
    postgresqlPort: "5432"
```

Sources:
- [etc/helm/pachyderm/values.yaml:9-44]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:61-88]()

### etcd Configuration

etcd is used by Pachyderm for distributed coordination:

```yaml
etcd:
  dynamicNodes: 3           # Number of etcd nodes
  storageClass: "standard"  # Storage class for persistent volumes
  storageSize: "10Gi"       # Storage size for each etcd node
  resources:                # Resource requests and limits
    requests:
      cpu: "1"
      memory: "2G"
```

Sources:
- [etc/helm/pachyderm/values.yaml:571-620]()
- [etc/helm/pachyderm/templates/etcd/statefulset.yaml]()

### pachd Configuration

The core Pachyderm daemon (pachd) has numerous configuration options:

```yaml
pachd:
  replicas: 1               # Number of pachd replicas
  resources:                # Resource requests and limits
    requests:
      cpu: "1"
      memory: "2G"
  storage:
    uploadConcurrencyLimit: 100
    putFileConcurrencyLimit: 100
```

Sources:
- [etc/helm/pachyderm/values.yaml:808-870]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml]()

### pachw Worker Configuration

The pachw controller creates worker pods for handling storage operations:

```yaml
pachw:
  inheritFromPachd: true   # Inherit config from pachd
  maxReplicas: 10          # Maximum number of worker replicas
  minReplicas: 1           # Minimum number of worker replicas
```

Sources:
- [etc/helm/pachyderm/values.yaml:787-807]()

### Console (Web UI) Configuration

The Pachyderm Console provides a web interface:

```yaml
console:
  enabled: true
  resources:
    requests:
      cpu: "250m"
      memory: "512Mi"
```

Sources:
- [etc/helm/pachyderm/values.yaml:523-555]()
- [etc/helm/pachyderm/templates/console/deployment.yaml]()

### Ingress Configuration

For exposing Pachyderm services externally:

```yaml
ingress:
  enabled: true
  host: "pachyderm.example.com"
  annotations:
    kubernetes.io/ingress.class: nginx
  tls:
    enabled: true
    secretName: "pachyderm-tls-secret"
```

Sources:
- [etc/helm/pachyderm/values.yaml:621-638]()

## Deployment Scenarios

### Local Development Deployment

For local development or testing, you can use the `LOCAL` storage backend:

```yaml
deployTarget: "LOCAL"

etcd:
  storageSize: "10Gi"

pachd:
  storage:
    local:
      hostPath: "/var/pachyderm"  # Host path for storage
```

Example values file for local development:

```yaml
deployTarget: "LOCAL"

pachd:
  resources:
    requests:
      cpu: "250m"
      memory: "512M"
  service:
    type: NodePort
  metrics:
    enabled: false

etcd:
  service:
    type: NodePort

postgresql:
  service:
    type: NodePort
```

Sources:
- [etc/helm/examples/local-dev-values.yaml]()

### Cloud Provider Deployment

The configuration differs based on the cloud provider:

#### AWS Deployment

```yaml
deployTarget: "AMAZON"

etcd:
  storageClass: "gp2"
  storageSize: "500Gi"  # AWS recommends 500GB for 1,500 IOPS

pachd:
  storage:
    amazon:
      bucket: "my-pachyderm-bucket"
      id: "<AWS-ACCESS-KEY>"
      region: "us-west-2"
      secret: "<AWS-SECRET-KEY>"
```

#### GCP Deployment

```yaml
deployTarget: "GOOGLE"

etcd:
  storageClass: "standard-rwo"
  storageSize: "50Gi"  # GCP recommends 50GB for 1,500 IOPS

pachd:
  storage:
    google:
      bucket: "my-pachyderm-bucket"
```

#### Azure Deployment

```yaml
deployTarget: "MICROSOFT"

etcd:
  storageClass: "managed-premium"
  storageSize: "256Gi"  # Azure recommends 256GB for 1,100 IOPS

pachd:
  storage:
    microsoft:
      container: "my-pachyderm-container"
      id: "<AZURE-STORAGE-ACCOUNT>"
      secret: "<AZURE-STORAGE-KEY>"
```

Sources:
- [etc/helm/pachyderm/values.yaml:598-608]()

## Helm Deployment Process Flow

The following diagram illustrates the process flow when deploying Pachyderm with Helm:

```mermaid
sequenceDiagram
    participant User
    participant Helm
    participant K8s as Kubernetes API
    participant Components
    
    User->>Helm: helm install pachyderm -f values.yaml
    
    Helm->>K8s: Create Namespace (if not exists)
    Helm->>K8s: Deploy Secrets and ConfigMaps
    
    Helm->>K8s: Deploy PostgreSQL (if enabled)
    K8s->>Components: Create PostgreSQL StatefulSet
    
    Helm->>K8s: Deploy etcd
    K8s->>Components: Create etcd StatefulSet
    
    Helm->>K8s: Deploy pgbouncer
    K8s->>Components: Create pgbouncer Deployment
    
    Helm->>K8s: Deploy pachd
    K8s->>Components: Create pachd Deployment
    
    Helm->>K8s: Deploy console (if enabled)
    K8s->>Components: Create console Deployment
    
    Helm->>K8s: Deploy loki logging (if enabled)
    K8s->>Components: Create loki stack
    
    Helm->>K8s: Run post-install tests
    K8s->>Components: Create test pod
    Components->>User: Status of deployment
```

Sources:
- [etc/helm/pachyderm/templates/tests/test-connection.yaml]()

## Verifying Deployment

After deployment, you can verify that the Pachyderm cluster is running properly:

```bash
kubectl get pods
```

You should see pods for:
- `pachd-*`
- `etcd-*`
- `postgres-*`
- `pg-bouncer-*`
- `console-*` (if enabled)

The Helm chart includes a test pod that verifies connectivity to pachd:

```bash
helm test pachyderm
```

Sources:
- [etc/helm/pachyderm/templates/tests/test-connection.yaml]()

## Upgrading Pachyderm

To upgrade an existing Pachyderm deployment:

1. Update the Helm repository:
   ```bash
   helm repo update
   ```

2. Upgrade the deployment:
   ```bash
   helm upgrade pachyderm pachyderm/pachyderm --values values.yaml
   ```

## Security Considerations

The Helm chart provides several security-related configuration options:

### TLS Configuration

```yaml
pachd:
  tls:
    enabled: true
    secretName: "pachd-tls-secret"

ingress:
  tls:
    enabled: true
    secretName: "ingress-tls-secret"
```

### Pod Security Contexts

```yaml
global:
  securityContexts:
    enabled: true  # Set to false on OpenShift
```

Sources:
- [etc/helm/pachyderm/values.yaml:58-60]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:518-538]()
- [etc/testing/opa-constraints.yaml]()

## Loki Logging Integration

Pachyderm can deploy and integrate with Loki for logging:

```yaml
pachd:
  lokiDeploy: true
  lokiLogging: true
```

Sources:
- [etc/helm/pachyderm/values.yaml:842-843]()

## Custom Configuration with values.yaml

For advanced deployments, create a custom `values.yaml` file with your specific configuration. The complete list of configuration options can be found in the default `values.yaml` file in the chart.

```bash
helm install pachyderm pachyderm/pachyderm -f custom-values.yaml
```

## Common Issues and Troubleshooting

1. **Storage Backend Configuration**: Ensure your `deployTarget` is correctly set and any required cloud provider credentials are properly configured.

2. **Resource Constraints**: If pods are stuck in pending state, check if your cluster has sufficient resources for the requests specified in your values.

3. **Permissions**: Ensure your Kubernetes cluster has the necessary permissions to create the required resources.

4. **Connectivity Issues**: If components can't communicate, check the services and network policies.

## Configuration Reference

The Pachyderm Helm chart offers numerous configuration options. Refer to the chart's `values.yaml` file for a complete list of available parameters with descriptions and default values.

```yaml
# Key configuration categories:
# - deployTarget: Storage backend configuration
# - global: Global settings (PostgreSQL, image registry, etc.)
# - etcd: etcd configuration
# - pachd: Pachyderm daemon configuration
# - console: Web UI configuration
# - ingress: Ingress configuration
# - loki-stack: Logging configuration
```

Sources:
- [etc/helm/pachyderm/values.yaml]()
- [etc/helm/pachyderm/values.schema.json]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/helm/examples/local-dev-values.yaml](etc/helm/examples/local-dev-values.yaml)
- [etc/helm/pachyderm/Chart.yaml](etc/helm/pachyderm/Chart.yaml)
- [etc/helm/pachyderm/templates/_helpers.tpl](etc/helm/pachyderm/templates/_helpers.tpl)
- [etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml](etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml)
- [etc/helm/pachyderm/templates/console/deployment.yaml](etc/helm/pachyderm/templates/console/deployment.yaml)
- [etc/helm/pachyderm/templates/console/secret.yaml](etc/helm/pachyderm/templates/console/secret.yaml)
- [etc/helm/pachyderm/templates/console/service.yaml](etc/helm/pachyderm/templates/console/service.yaml)
- [etc/helm/pachyderm/templates/etcd/statefulset.yaml](etc/helm/pachyderm/templates/etcd/statefulset.yaml)
- [etc/helm/pachyderm/templates/pachd/deployment.yaml](etc/helm/pachyderm/templates/pachd/deployment.yaml)
- [etc/helm/pachyderm/templates/pachd/service.yaml](etc/helm/pachyderm/templates/pachd/service.yaml)
- [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml](etc/helm/pachyderm/templates/pgbouncer/deployment.yaml)
- [etc/helm/pachyderm/templates/proxy/deployment.yaml](etc/helm/pachyderm/templates/proxy/deployment.yaml)
- [etc/helm/pachyderm/templates/tests/test-connection.yaml](etc/helm/pachyderm/templates/tests/test-connection.yaml)
- [etc/helm/pachyderm/values.schema.json](etc/helm/pachyderm/values.schema.json)
- [etc/helm/pachyderm/values.yaml](etc/helm/pachyderm/values.yaml)
- [etc/helm/test/local_test.go](etc/helm/test/local_test.go)
- [etc/testing/opa-constraints.yaml](etc/testing/opa-constraints.yaml)
- [etc/testing/opa-policies/limts-and-requests.yaml](etc/testing/opa-policies/limts-and-requests.yaml)
- [etc/testing/opa-policies/required-probes.yaml](etc/testing/opa-policies/required-probes.yaml)
- [src/enterprise/enterprise.pb.go](src/enterprise/enterprise.pb.go)
- [src/enterprise/enterprise.proto](src/enterprise/enterprise.proto)
- [src/internal/config/config.pb.go](src/internal/config/config.pb.go)
- [src/internal/config/config.proto](src/internal/config/config.proto)
- [src/internal/testutil/BUILD.bazel](src/internal/testutil/BUILD.bazel)
- [src/server/auth/server/testing/BUILD.bazel](src/server/auth/server/testing/BUILD.bazel)
- [src/server/auth/server/testing/config_test.go](src/server/auth/server/testing/config_test.go)
- [src/server/auth/server/testing/oidc_test.go](src/server/auth/server/testing/oidc_test.go)
- [src/server/config/cmds.go](src/server/config/cmds.go)
- [src/server/config/cmds_test.go](src/server/config/cmds_test.go)
- [src/server/enterprise/cmds/cmds.go](src/server/enterprise/cmds/cmds.go)
- [src/server/enterprise/server/api_server.go](src/server/enterprise/server/api_server.go)
- [src/server/license/cmds/cmds.go](src/server/license/cmds/cmds.go)
- [src/server/license/server/api_server.go](src/server/license/server/api_server.go)
- [src/server/transaction/cmds/cmds.go](src/server/transaction/cmds/cmds.go)
- [src/server/transaction/cmds/cmds_test.go](src/server/transaction/cmds/cmds_test.go)
- [src/server/transaction/server/api_server.go](src/server/transaction/server/api_server.go)

</details>



This document provides a comprehensive overview of the configuration options available for deploying and configuring Pachyderm using Helm. It covers the structure of the configuration values, component-specific settings, and best practices for tailoring Pachyderm to different environments. For information on how to deploy Pachyderm, see [Helm Deployment](#6.1), and for cloud-specific deployment considerations, see [Cloud Provider Deployments](#6.3).

## Configuration Architecture

Pachyderm uses a hierarchical configuration system primarily defined through Helm values. These configuration options control everything from basic deployment parameters to detailed component-specific settings.

### Configuration Flow

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        A["values.yaml"] --> |Base Values| C
        B["User Override values.yaml"] --> |Override Values| C
        C["Merged Configuration"]
    end

    subgraph "Helm Templates"
        C --> D["Template Processing"]
        D --> E1["pachd Deployment"]
        D --> E2["etcd StatefulSet"]
        D --> E3["PostgreSQL Deployment"]
        D --> E4["Console Deployment"]
        D --> E5["Other Resources"]
    end

    subgraph "Runtime Configuration"
        E1 --> F1["pachd Environment Variables"]
        E2 --> F2["etcd Parameters"]
        E3 --> F3["PostgreSQL Configuration"]
        E4 --> F4["Console Environment Variables"]
        E5 --> F5["Other Configurations"]
    end

    F1 --> G["Runtime Behavior"]
    F2 --> G
    F3 --> G
    F4 --> G
    F5 --> G
```

Sources:
- [etc/helm/pachyderm/values.yaml:1-887]()
- [etc/helm/pachyderm/Chart.yaml:1-67]()
- [etc/helm/pachyderm/templates/_helpers.tpl:1-188]()

## Core Configuration Options

### Deploy Target

The `deployTarget` parameter is a fundamental configuration setting that determines the storage backend and cloud provider settings.

```mermaid
flowchart TD
    A["deployTarget"] --> B{"Value?"}
    B -->|"GOOGLE"| C1["Google Cloud Storage"]
    B -->|"AMAZON"| C2["Amazon S3"]
    B -->|"MICROSOFT"| C3["Azure Blob Storage"]
    B -->|"MINIO"| C4["MinIO Object Storage"]
    B -->|"LOCAL"| C5["Local Storage"]
    B -->|"CUSTOM"| C6["Custom Storage Backend"]
```

Sources:
- [etc/helm/pachyderm/values.yaml:4-7]()
- [etc/helm/pachyderm/templates/_helpers.tpl:7-24]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:53-56]()

### Global Configuration

The `global` section contains configuration options that affect multiple components:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `global.postgresql.postgresqlUsername` | Username for PostgreSQL | `"pachyderm"` |
| `global.postgresql.postgresqlPassword` | Password for PostgreSQL | `"insecure-user-password"` |
| `global.postgresql.postgresqlDatabase` | Database name | `"pachyderm"` |
| `global.postgresql.postgresqlHost` | PostgreSQL host | `"postgres"` |
| `global.postgresql.postgresqlPort` | PostgreSQL port | `"5432"` |
| `global.postgresql.postgresqlSSL` | SSL mode for PostgreSQL | `"prefer"` |
| `global.imagePullSecrets` | Image pull secrets for private repositories | `[]` |
| `global.customCaCerts` | Enable custom CA certificates | `false` |
| `global.proxy` | HTTP/S proxy server address | `""` |
| `global.noProxy` | Comma-separated list of destinations to bypass proxy | `""` |
| `global.securityContexts.enabled` | Enable security contexts | `true` |
| `global.image.registry` | Image registry | `"docker.io/"` |

Sources:
- [etc/helm/pachyderm/values.yaml:9-63]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:62-68]()
- [etc/helm/pachyderm/values.schema.json:546-622]()

## Component Configuration

### pachd Configuration

The `pachd` section contains configuration for the main Pachyderm daemon:

```mermaid
flowchart TD
    subgraph "pachd Configuration"
        A["pachd"] --> B1["Resources"]
        A --> B2["Storage"]
        A --> B3["Networking"]
        A --> B4["Security"]
        A --> B5["Metrics"]
        
        B1 --> C1["CPU/Memory Limits"]
        B1 --> C2["Replicas"]
        
        B2 --> D1["Storage Backend"]
        B2 --> D2["Storage Parameters"]
        
        B3 --> E1["Service Type"]
        B3 --> E2["Ports"]
        
        B4 --> F1["TLS"]
        B4 --> F2["Authentication"]
        
        B5 --> G1["Prometheus"]
        B5 --> G2["Loki Logging"]
    end
```

Key configuration options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `pachd.enabled` | Enable pachd | `true` |
| `pachd.replicas` | Number of pachd replicas | `1` |
| `pachd.image.repository` | pachd image repository | `"pachyderm/pachd"` |
| `pachd.image.tag` | pachd image tag | Same as chart appVersion |
| `pachd.resources` | Resource requests and limits | `{}` |
| `pachd.tls.enabled` | Enable TLS | `false` |
| `pachd.logLevel` | Log level | `"info"` |
| `pachd.metrics.enabled` | Enable metrics | `true` |

Sources:
- [etc/helm/pachyderm/values.yaml:808-879]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:1-573]()
- [etc/helm/pachyderm/values.schema.json:665-716]()

### etcd Configuration

The `etcd` section configures the metadata storage component:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `etcd.dynamicNodes` | Number of etcd nodes | `1` |
| `etcd.image.repository` | etcd image repository | `"pachyderm/etcd"` |
| `etcd.image.tag` | etcd image tag | `"v3.5.12"` |
| `etcd.storageClass` | Storage class for etcd PVCs | `""` |
| `etcd.storageSize` | Storage size for etcd | `"10Gi"` |
| `etcd.resources` | Resource requests and limits | `{}` |
| `etcd.maxTxnOps` | Maximum transaction operations | `10000` |
| `etcd.inMemory` | Use in-memory storage (not for production) | `false` |

Sources:
- [etc/helm/pachyderm/values.yaml:571-619]()
- [etc/helm/pachyderm/templates/etcd/statefulset.yaml:1-144]()
- [etc/helm/pachyderm/values.schema.json:477-544]()

### Console Configuration

The `console` section configures the Pachyderm web UI:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `console.enabled` | Enable console | `true` |
| `console.image.repository` | Console image repository | `"pachyderm/haberdashery"` |
| `console.image.tag` | Console image tag | Same as chart appVersion |
| `console.resources` | Resource requests and limits | `{}` |
| `console.config.graphqlPort` | GraphQL port | `4000` |
| `console.config.pachdAddress` | pachd address | `"pachd-peer:30653"` |
| `console.config.oauthClientID` | OAuth client ID | `"console"` |

Sources:
- [etc/helm/pachyderm/values.yaml:523-569]()
- [etc/helm/pachyderm/templates/console/deployment.yaml:1-171]()
- [etc/helm/pachyderm/templates/console/service.yaml:1-30]()
- [etc/helm/pachyderm/values.schema.json:68-152]()

### PostgreSQL Configuration

PostgreSQL configuration is primarily handled through the `global.postgresql` section and the PostgreSQL Helm subchart:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `global.postgresql.postgresqlUsername` | Username for PostgreSQL | `"pachyderm"` |
| `global.postgresql.postgresqlPassword` | Password for PostgreSQL | `"insecure-user-password"` |
| `global.postgresql.postgresqlPostgresPassword` | PostgreSQL root password | `"insecure-root-password"` |
| `global.postgresql.postgresqlAuthType` | Authentication type | `"md5"` |
| `global.postgresql.postgresqlDatabase` | Database name | `"pachyderm"` |
| `global.postgresql.postgresqlHost` | PostgreSQL host | `"postgres"` |
| `global.postgresql.postgresqlPort` | PostgreSQL port | `"5432"` |
| `global.postgresql.postgresqlSSL` | SSL mode | `"prefer"` |

Sources:
- [etc/helm/pachyderm/values.yaml:10-45]()
- [etc/helm/pachyderm/values.schema.json:566-607]()
- [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml:1-175]()

## Storage Configuration

Pachyderm supports multiple storage backends, configured primarily through the `deployTarget` parameter and component-specific storage settings.

```mermaid
flowchart TD
    A["Storage Configuration"] --> B["Deploy Target"]
    B --> C1["LOCAL"]
    B --> C2["AMAZON"]
    B --> C3["GOOGLE"]
    B --> C4["MICROSOFT"]
    B --> C5["MINIO"]
    B --> C6["CUSTOM"]

    A --> D["Component Storage"]
    D --> E1["pachd Storage"]
    D --> E2["etcd Storage"]
    D --> E3["PostgreSQL Storage"]
    D --> E4["Loki Storage"]
    
    E1 --> F1["Storage Backend"]
    E1 --> F2["Storage URL"]
    E1 --> F3["Storage Parameters"]
    
    E2 --> G1["Storage Class"]
    E2 --> G2["Storage Size"]
    E2 --> G3["In-Memory Option"]
    
    E3 --> H1["PVC Storage"]
    E3 --> H2["External DB"]
    
    E4 --> I1["Persistence"]
    E4 --> I2["Retention"]
```

Sources:
- [etc/helm/pachyderm/values.yaml:4-7]()
- [etc/helm/pachyderm/values.yaml:571-619]()
- [etc/helm/pachyderm/templates/_helpers.tpl:7-24]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:53-56]()

### Storage Backends

Each deploy target configures appropriate defaults for the corresponding storage backend:

| Deploy Target | Storage Backend | Description |
|---------------|----------------|-------------|
| `GOOGLE` | Google Cloud Storage | For deployments on Google Cloud Platform |
| `AMAZON` | Amazon S3 | For deployments on Amazon Web Services |
| `MICROSOFT` | Azure Blob Storage | For deployments on Microsoft Azure |
| `MINIO` | MinIO | For MinIO object storage (often used for local testing) |
| `LOCAL` | Local Storage | For local development (not for production) |
| `CUSTOM` | Custom | For custom storage configurations |

Sources:
- [etc/helm/pachyderm/values.yaml:4-7]()
- [etc/helm/pachyderm/templates/_helpers.tpl:7-24]()
- [etc/helm/test/local_test.go:1-87]()

## Security Configuration

### Authentication and Authorization

Pachyderm provides several authentication methods, primarily configured through the `oidc` section:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `oidc.mockIDP` | Enable mock identity provider (for testing) | Depends on deployment |
| `oidc.upstreamIDPs` | Configuration for upstream identity providers | `[]` |
| `oidc.issuerURI` | OIDC issuer URI | Dynamically generated |
| `oidc.userAccessibleOauthIssuerHost` | User-accessible OAuth issuer host | Dynamically generated |

Sources:
- [etc/helm/pachyderm/templates/_helpers.tpl:57-156]()
- [src/server/auth/server/testing/oidc_test.go:1-66]()
- [src/server/auth/server/testing/config_test.go:1-178]()

### TLS Configuration

TLS can be configured for various components:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `pachd.tls.enabled` | Enable TLS for pachd | `false` |
| `pachd.tls.secretName` | Secret containing TLS certificates | Required if TLS enabled |
| `ingress.tls.enabled` | Enable TLS for ingress | `false` |
| `ingress.tls.secretName` | Secret containing TLS certificates | `""` |
| `proxy.tls.enabled` | Enable TLS for proxy | `false` |
| `proxy.tls.secretName` | Secret containing TLS certificates | `""` |

Sources:
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:209-218]()
- [etc/helm/pachyderm/templates/_helpers.tpl:39-45]()
- [etc/helm/pachyderm/values.yaml:631-638]()

### Security Contexts

Security contexts can be enabled globally:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `global.securityContexts.enabled` | Enable security contexts | `true` |

When enabled, appropriate security contexts are applied to all pods:

```yaml
securityContext:
  runAsUser: 65532
  runAsGroup: 65532
  fsGroup: 65532
  runAsNonRoot: true
  seccompProfile:
    type: RuntimeDefault
```

Sources:
- [etc/helm/pachyderm/values.yaml:58-61]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:518-538]()
- [etc/testing/opa-constraints.yaml:1-15]()

## CLI Configuration

The `pachctl` CLI tool uses configuration stored typically in `~/.pachyderm/config.json`:

```mermaid
flowchart TD
    A["pachctl config"] --> B1["get"]
    A --> B2["set"]
    A --> B3["list"]
    A --> B4["delete"]
    A --> B5["update"]
    A --> B6["import-kube"]
    
    B1 --> C1["active-context"]
    B1 --> C2["context"]
    B1 --> C3["metrics"]
    
    B2 --> D1["active-context"]
    B2 --> D2["context"]
    B2 --> D3["metrics"]
    
    B3 --> E1["context"]
    
    B4 --> F1["context"]
    
    B5 --> G1["context"]
    
    C2 --> H["Context Properties"]
    D2 --> H
    G1 --> H
    
    H --> I1["pachd-address"]
    H --> I2["cluster-name"]
    H --> I3["auth-info"]
    H --> I4["server-cas"]
    H --> I5["namespace"]
    H --> I6["project"]
```

Sources:
- [src/server/config/cmds.go:1-611]()
- [src/server/config/cmds_test.go:1-178]()
- [src/internal/config/config.proto:1-32]()
- [src/internal/config/config.pb.go:1-148]()

## Transactions Configuration

Transactions allow for atomic operations across multiple Pachyderm objects:

```mermaid
flowchart TD
    A["pachctl transaction"] --> B1["start"]
    A --> B2["stop"]
    A --> B3["finish"]
    A --> B4["delete"]
    A --> B5["list"]
    A --> B6["inspect"]
    
    B1 --> C["Active Transaction"]
    B2 --> C
    
    C --> D1["create repo"]
    C --> D2["delete repo"]
    C --> D3["start commit"]
    C --> D4["finish commit"]
    C --> D5["delete commit"]
    C --> D6["create branch"]
    C --> D7["delete branch"]
    C --> D8["create pipeline"]
    C --> D9["update pipeline"]
    
    B3 --> E["Execute Transaction"]
    B4 --> F["Delete Transaction"]
    B5 --> G["List Transactions"]
    B6 --> H["Transaction Details"]
```

Sources:
- [src/server/transaction/cmds/cmds.go:1-68]()
- [src/server/transaction/cmds/cmds_test.go:1-63]()
- [src/server/transaction/server/api_server.go:1-84]()

## Advanced Configuration

### pachw Worker Configuration

The `pachw` section configures a pool of pachd instances running in 'pachw' mode to handle storage-related tasks:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `pachw.inheritFromPachd` | Inherit configuration from pachd | `true` |
| `pachw.maxReplicas` | Maximum number of replicas | `1` |
| `pachw.minReplicas` | Minimum number of replicas | `0` |
| `pachw.resources` | Resource requests and limits | Inherited from pachd |

Sources:
- [etc/helm/pachyderm/values.yaml:787-807]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:57-60]()

### Determined AI Integration

Pachyderm provides integration with Determined AI for machine learning workflows:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `determined.enabled` | Enable Determined AI integration | `false` |
| `determined.detVersion` | Determined version | `"0.38.0"` |
| `determined.imageRegistry` | Image registry for Determined | `"determinedai"` |
| `determined.defaultImages.cpuImage` | Default CPU image | `"determinedai/pytorch-ngc:0.38.0"` |
| `determined.defaultImages.gpuImage` | Default GPU image | `"determinedai/pytorch-ngc:0.38.0"` |
| `determined.enterpriseEdition` | Use enterprise edition | `false` |

Sources:
- [etc/helm/pachyderm/values.yaml:64-106]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:297-305]()
- [etc/helm/pachyderm/values.schema.json:157-380]()

### Logging Configuration

Logging is primarily configured through the Loki stack:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `pachd.lokiDeploy` | Deploy a Pachyderm-specific Loki instance | `true` |
| `pachd.lokiLogging` | Enable Loki logging | `true` |
| `pachd.lokiHost` | External Loki host (if not using internal) | `""` |
| `pachd.lokiPort` | External Loki port | `0` |
| `loki-stack.loki.persistence.enabled` | Enable Loki persistence | `true` |
| `loki-stack.loki.persistence.size` | Size of Loki PVC | `"10Gi"` |
| `loki-stack.loki.config.limits_config.retention_period` | Log retention period | `"24h"` |

Sources:
- [etc/helm/pachyderm/values.yaml:842-849]()
- [etc/helm/pachyderm/values.yaml:640-773]()
- [etc/helm/pachyderm/templates/pachd/deployment.yaml:87-100]()
- [etc/helm/pachyderm/values.schema.json:717-823]()

## Conclusion

This document has provided an overview of the key configuration options available for Pachyderm. For deployment-specific instructions, please refer to [Helm Deployment](#6.1) and [Cloud Provider Deployments](#6.3). For authentication-specific configuration, see [Authentication and Authorization](#5.1).

Remember that the default values are designed for a basic deployment and should be adjusted based on your specific production requirements, especially for resource allocations, security settings, and storage configurations.

---

# Page: Cloud Provider Deployments

# Cloud Provider Deployments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/deploy/cloudfront/bucket-policy-secure.json.template](etc/deploy/cloudfront/bucket-policy-secure.json.template)
- [etc/deploy/cloudfront/bucket-policy.json.template](etc/deploy/cloudfront/bucket-policy.json.template)
- [etc/deploy/cloudfront/distribution-secure.json.template](etc/deploy/cloudfront/distribution-secure.json.template)
- [etc/deploy/cloudfront/distribution.json.template](etc/deploy/cloudfront/distribution.json.template)
- [etc/deploy/cloudfront/secure-cloudfront.sh](etc/deploy/cloudfront/secure-cloudfront.sh)
- [etc/helm/examples/local-dev-values.yaml](etc/helm/examples/local-dev-values.yaml)
- [etc/helm/pachyderm/Chart.yaml](etc/helm/pachyderm/Chart.yaml)
- [etc/helm/pachyderm/templates/_helpers.tpl](etc/helm/pachyderm/templates/_helpers.tpl)
- [etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml](etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml)
- [etc/helm/pachyderm/templates/console/deployment.yaml](etc/helm/pachyderm/templates/console/deployment.yaml)
- [etc/helm/pachyderm/templates/console/secret.yaml](etc/helm/pachyderm/templates/console/secret.yaml)
- [etc/helm/pachyderm/templates/console/service.yaml](etc/helm/pachyderm/templates/console/service.yaml)
- [etc/helm/pachyderm/templates/etcd/statefulset.yaml](etc/helm/pachyderm/templates/etcd/statefulset.yaml)
- [etc/helm/pachyderm/templates/pachd/deployment.yaml](etc/helm/pachyderm/templates/pachd/deployment.yaml)
- [etc/helm/pachyderm/templates/pachd/service.yaml](etc/helm/pachyderm/templates/pachd/service.yaml)
- [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml](etc/helm/pachyderm/templates/pgbouncer/deployment.yaml)
- [etc/helm/pachyderm/templates/proxy/deployment.yaml](etc/helm/pachyderm/templates/proxy/deployment.yaml)
- [etc/helm/pachyderm/templates/tests/test-connection.yaml](etc/helm/pachyderm/templates/tests/test-connection.yaml)
- [etc/helm/pachyderm/values.schema.json](etc/helm/pachyderm/values.schema.json)
- [etc/helm/pachyderm/values.yaml](etc/helm/pachyderm/values.yaml)
- [etc/helm/test/local_test.go](etc/helm/test/local_test.go)
- [etc/kube/push-to-minikube.sh](etc/kube/push-to-minikube.sh)
- [etc/kube/start-minikube-vm.sh](etc/kube/start-minikube-vm.sh)
- [etc/reset.py](etc/reset.py)
- [etc/testing/opa-constraints.yaml](etc/testing/opa-constraints.yaml)
- [etc/testing/opa-policies/limts-and-requests.yaml](etc/testing/opa-policies/limts-and-requests.yaml)
- [etc/testing/opa-policies/required-probes.yaml](etc/testing/opa-policies/required-probes.yaml)

</details>



This document provides comprehensive instructions for deploying Pachyderm on various cloud providers. It covers the specific configurations, storage options, and recommended settings for Amazon Web Services (AWS), Google Cloud Platform (GCP), Microsoft Azure, and custom deployment targets. For information about Helm deployment in general, see [Helm Deployment](#6.1), and for detailed configuration options, see [Configuration Options](#6.2).

## Overview of Cloud Deployment Architecture

Pachyderm can be deployed on multiple cloud platforms using Helm. Each deployment requires specific configuration of the storage backend, Kubernetes cluster settings, and network/security parameters appropriate for the target environment.

```mermaid
flowchart TD
    subgraph "Helm Deployment"
        ValuesFile["values.yaml"]
        HelmCmd["helm install/upgrade"]
    end
    
    subgraph "Cloud Provider Infrastructure"
        K8s["Kubernetes Cluster"]
        Storage["Object Storage"]
        DB["PostgreSQL Database"]
        Network["Network/Security"]
    end
    
    subgraph "Pachyderm Components"
        Pachd["pachd"]
        Etcd["etcd"]
        Console["Console"]
        Workers["Worker Pods"]
    end
    
    ValuesFile -->|"configures"| HelmCmd
    HelmCmd -->|"deploys to"| K8s
    K8s -->|"runs"| Pachd
    K8s -->|"runs"| Etcd
    K8s -->|"runs"| Console
    K8s -->|"schedules"| Workers
    
    Pachd -->|"uses"| Storage
    Pachd -->|"uses"| DB
    Pachd -->|"configures"| Network
```

Sources: [etc/helm/pachyderm/values.yaml:1-7](), [etc/helm/pachyderm/templates/_helpers.tpl:7-24]()

## Common Configuration Parameters

Regardless of the cloud provider, several common configuration parameters must be set in your `values.yaml` file:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `deployTarget` | Target platform: "AMAZON", "GOOGLE", "MICROSOFT", "CUSTOM", or "LOCAL" | `""` (Required) |
| `etcd.storageClass` | Storage class for etcd data | `""` |
| `etcd.storageSize` | Size of etcd volume | `10Gi` |
| `global.postgresql.postgresqlHost` | PostgreSQL host | `postgres` |
| `global.postgresql.postgresqlPort` | PostgreSQL port | `5432` |
| `global.postgresql.postgresqlUsername` | PostgreSQL username | `pachyderm` |
| `global.postgresql.postgresqlPassword` | PostgreSQL password | `insecure-user-password` |
| `pachd.storage.backend` | Storage backend (defaults based on deployTarget) | Derived from deployTarget |
| `global.imagePullSecrets` | Image pull secrets for private registries | `[]` |

Sources: [etc/helm/pachyderm/values.yaml:7-67](), [etc/helm/pachyderm/templates/_helpers.tpl:7-24]()

## Storage Configuration by Cloud Provider

Each cloud provider requires specific storage configuration. The `deployTarget` value automatically sets the appropriate storage backend, but additional configuration is needed:

```mermaid
flowchart LR
    subgraph "Storage Configuration"
        deployTarget{"deployTarget"}
        
        deployTarget -->|"AMAZON"| S3["Amazon S3"]
        deployTarget -->|"GOOGLE"| GCS["Google Cloud Storage"]
        deployTarget -->|"MICROSOFT"| Azure["Azure Blob Storage"]
        deployTarget -->|"LOCAL"| Local["Local Storage (hostPath)"]
        deployTarget -->|"CUSTOM"| Custom["Custom Storage URL"]
        
        subgraph "Amazon S3 Configuration"
            S3Region["region"]
            S3Bucket["bucket"]
            S3Credentials["id/secret"]
            S3Endpoint["endpoint (optional)"]
        end
        
        subgraph "Google Cloud Storage Configuration"
            GCSBucket["bucket"]
            GCSSvcAcct["service account"]
        end
        
        subgraph "Azure Blob Storage Configuration"
            AzureContainer["container"]
            AzureCredentials["connection string/account URL"]
        end
    end
```

Sources: [etc/helm/pachyderm/values.yaml:4-7](), [etc/helm/pachyderm/values.yaml:809-876](), [etc/helm/pachyderm/templates/_helpers.tpl:7-24]()

## AWS Deployment Configuration

### Storage Configuration for AWS

For AWS deployments, you need to configure S3 storage along with the proper IAM permissions:

```yaml
deployTarget: AMAZON
pachd:
  storage:
    amazon:
      bucket: your-bucket-name
      region: us-west-2
      # For credentials - either use id/secret:
      id: AKIAIOSFODNN7EXAMPLE
      secret: wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
      # Or use IAM roles and leave id/secret blank
```

You can also use CloudFront for secure access to your S3 bucket:

```mermaid
flowchart TD
    User["User/Client"]
    CloudFront["CloudFront Distribution"]
    S3["S3 Bucket"]
    Pachyderm["Pachyderm Cluster"]
    
    User -->|"Authenticated request"| CloudFront
    CloudFront -->|"Secured access"| S3
    Pachyderm -->|"Uses signed URLs"| CloudFront
    Pachyderm -->|"Reads/Writes data"| S3
```

Sources: [etc/deploy/cloudfront/secure-cloudfront.sh:1-157](), [etc/deploy/cloudfront/bucket-policy-secure.json.template:1-15]()

### EKS Cluster Configuration

For AWS deployments, it's recommended to use EKS for the Kubernetes cluster with the following specifications:

| Resource | Recommendation | Notes |
|----------|---------------|-------|
| Kubernetes Version | >= 1.16 | As per Helm chart requirements |
| Node Instance Type | m5.xlarge (minimum) | For production deployments |
| Node Count | 3+ | For high availability |
| Storage Class for etcd | gp3 | Higher IOPS than gp2 |
| etcd Storage Size | 500Gi | Recommended for production workloads |

Sources: [etc/helm/pachyderm/values.yaml:602-608](), [etc/helm/pachyderm/Chart.yaml:33]()

## GCP Deployment Configuration

### Storage Configuration for GCP

For GCP deployments, configure Google Cloud Storage:

```yaml
deployTarget: GOOGLE
pachd:
  storage:
    google:
      bucket: your-gcs-bucket-name
      # Service account credentials can be provided in a few ways:
      # 1. Using service account JSON (not recommended for production)
      # 2. Using workload identity (recommended)
      # 3. Using GKE node service account permissions
```

You can create the necessary GCS resources using the following steps, which the `reset.py` script performs automatically in development environments:

```mermaid
sequenceDiagram
    participant User
    participant GCP
    participant Pachyderm
    
    User->>GCP: Create GKE cluster
    User->>GCP: Create GCS bucket
    User->>GCP: Setup service account
    User->>GCP: Grant permissions
    User->>Pachyderm: Deploy with Helm
    Pachyderm->>GCP: Authenticate to GCS
    Pachyderm->>GCP: Store/retrieve data
```

Sources: [etc/reset.py:97-140](), [etc/helm/pachyderm/values.yaml:809-876]()

### GKE Cluster Configuration

For GCP deployments, use GKE with the following recommended configuration:

| Resource | Recommendation | Notes |
|----------|---------------|-------|
| Kubernetes Version | >= 1.16 | As per Helm chart requirements |
| Machine Type | n2-standard-8 (minimum) | For production workloads |
| Node Count | 3+ | For high availability |
| Storage Class for etcd | premium-rwo | SSD-backed storage |
| etcd Storage Size | 50Gi | Minimum for good performance |

Sources: [etc/reset.py:116-118](), [etc/helm/pachyderm/values.yaml:602-608]()

## Azure Deployment Configuration

### Storage Configuration for Azure

For Azure deployments, configure Azure Blob Storage:

```yaml
deployTarget: MICROSOFT
pachd:
  storage:
    microsoft:
      # Using connection string
      container: your-container-name
      connection_string: your-connection-string
      
      # OR using account URL (do not use both methods)
      # container: your-container-name
      # account_url: your-account-url
      # credential: your-credential
```

Sources: [etc/helm/pachyderm/values.yaml:302-314]()

### AKS Cluster Configuration

For Azure deployments, use AKS with the following recommended configuration:

| Resource | Recommendation | Notes |
|----------|---------------|-------|
| Kubernetes Version | >= 1.16 | As per Helm chart requirements |
| VM Size | Standard_D8s_v3 (minimum) | For production workloads |
| Node Count | 3+ | For high availability |
| Storage Class for etcd | managed-premium | SSD-backed storage |
| etcd Storage Size | 256Gi | Recommended for Azure |

Sources: [etc/helm/pachyderm/values.yaml:602-608]()

## Database Configuration Options

Pachyderm requires PostgreSQL for metadata storage. You can configure it in several ways:

1. **In-cluster PostgreSQL**:
   ```yaml
   postgresql:
     enabled: true
   global:
     postgresql:
       postgresqlUsername: pachyderm
       postgresqlPassword: securepassword
   ```

2. **Cloud Provider Managed PostgreSQL**:
   ```yaml
   postgresql:
     enabled: false
   global:
     postgresql:
       postgresqlHost: your-managed-postgresql.hostname
       postgresqlPort: "5432"
       postgresqlUsername: pachyderm
       postgresqlPassword: securepassword
       postgresqlDatabase: pachyderm
   ```

3. **Google Cloud SQL proxy**:
   ```yaml
   postgresql:
     enabled: false
   cloudsqlAuthProxy:
     enabled: true
     connectionName: project:region:instance
     port: 5432
   global:
     postgresql:
       postgresqlHost: pg-bouncer
       postgresqlPort: "5432"
   ```

Sources: [etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml:1-81](), [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml:1-176](), [etc/helm/pachyderm/values.yaml:10-44]()

## Local/Development Deployment

For local or development environments, you can use:

```yaml
deployTarget: LOCAL
pachd:
  storage:
    local:
      hostPath: /var/pachyderm
  service:
    type: NodePort
```

The local deployment uses a host path for storage and exposes services via NodePort. This is primarily intended for testing and development:

```mermaid
flowchart TD
    subgraph "Minikube/Docker Desktop"
        K8s["Kubernetes"]
        HostPath["Host Path Storage</br>/var/pachyderm"]
        
        subgraph "Pachyderm Pods"
            Pachd["pachd"]
            Etcd["etcd"]
            Postgres["PostgreSQL"]
        end
        
        K8s -->|"runs"| Pachd
        K8s -->|"runs"| Etcd
        K8s -->|"runs"| Postgres
        Pachd -->|"stores data"| HostPath
    end
    
    User["User/Client"]
    User -->|"NodePort 30650"| Pachd
```

Sources: [etc/kube/start-minikube-vm.sh:1-123](), [etc/helm/examples/local-dev-values.yaml:1-33](), [etc/kube/push-to-minikube.sh:1-28]()

## Advanced Deployment Options

### Security Configuration

Pachyderm can be deployed with various security configurations:

1. **TLS Configuration**:
   ```yaml
   pachd:
     tls:
       enabled: true
       secretName: pachd-tls-cert
   ```

2. **Authentication**:
   ```yaml
   pachd:
     activateAuth: true
     oauthClientID: pachd
   ```

3. **Identity Providers**:
   ```yaml
   oidc:
     mockIDP: false
     upstreamIDPs:
     - id: github
       name: GitHub
       type: github
   ```

Sources: [etc/helm/pachyderm/templates/pachd/deployment.yaml:211-261](), [etc/helm/pachyderm/values.yaml:187-202]()

### Ingress Configuration

For exposing Pachyderm externally with custom domains and TLS:

```yaml
ingress:
  enabled: true
  host: pachyderm.example.com
  tls:
    enabled: true
    secretName: pachyderm-tls-cert
```

Sources: [etc/helm/pachyderm/values.yaml:621-637]()

### Monitoring and Logging

Pachyderm includes built-in support for monitoring and logging:

```yaml
pachd:
  lokiDeploy: true
  lokiLogging: true
  metrics:
    enabled: true
```

Sources: [etc/helm/pachyderm/values.yaml:842-854](), [etc/helm/pachyderm/values.yaml:640-766]()

## Troubleshooting Cloud Deployments

Common issues and solutions for cloud deployments:

| Issue | Potential Cause | Solution |
|-------|----------------|----------|
| Cannot access storage | Incorrect credentials or permissions | Verify IAM roles/permissions |
| etcd failures | Insufficient IOPS or disk space | Increase storage size or use higher-performance storage class |
| Pod OOM errors | Insufficient memory requests/limits | Increase resource settings |
| Slow performance | Network limitations | Check for throttling or use dedicated network paths |
| Authentication failures | Misconfigured identity providers | Check identity provider settings and secret values |

Sources: [etc/helm/pachyderm/templates/pachd/deployment.yaml:469-498](), [etc/helm/pachyderm/values.yaml:862-876]()

## Customizing Worker Resources

For pipeline workers on different cloud providers, you can customize resources:

```yaml
pachd:
  worker:
    resources:
      requests:
        cpu: 1
        memory: 2G
      limits:
        cpu: 2
        memory: 4G
  defaultPipelineCPURequest: 1
  defaultPipelineMemoryRequest: 2G
```

Sources: [etc/helm/pachyderm/templates/pachd/deployment.yaml:383-394]()

## Deployment Target Matrix

This table summarizes the key components needed for each cloud provider:

| Cloud Provider | Kubernetes Service | Storage Service | Database Options |
|----------------|-------------------|----------------|------------------|
| AWS | EKS | S3 | RDS PostgreSQL, Aurora |
| GCP | GKE | GCS | Cloud SQL, standalone PostgreSQL |
| Azure | AKS | Azure Blob Storage | Azure Database for PostgreSQL |
| Local | Minikube, K3s, Docker Desktop | Host Path | In-cluster PostgreSQL |

Sources: [etc/helm/pachyderm/templates/_helpers.tpl:7-24](), [etc/helm/pachyderm/values.yaml:4-7]()

## Migration Between Cloud Providers

When migrating between cloud providers, ensure:

1. Data is backed up from the source provider
2. A new cluster is provisioned on the target provider
3. Storage configuration is updated appropriately
4. Database is migrated with schemas and data
5. Authentication settings are reconfigured

For detailed migration instructions, refer to the Pachyderm documentation.

---

# Page: Transactions

# Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/enterprise/enterprise.pb.go](src/enterprise/enterprise.pb.go)
- [src/enterprise/enterprise.proto](src/enterprise/enterprise.proto)
- [src/internal/config/config.pb.go](src/internal/config/config.pb.go)
- [src/internal/config/config.proto](src/internal/config/config.proto)
- [src/internal/testutil/BUILD.bazel](src/internal/testutil/BUILD.bazel)
- [src/server/auth/server/testing/BUILD.bazel](src/server/auth/server/testing/BUILD.bazel)
- [src/server/auth/server/testing/config_test.go](src/server/auth/server/testing/config_test.go)
- [src/server/auth/server/testing/oidc_test.go](src/server/auth/server/testing/oidc_test.go)
- [src/server/config/cmds.go](src/server/config/cmds.go)
- [src/server/config/cmds_test.go](src/server/config/cmds_test.go)
- [src/server/enterprise/cmds/cmds.go](src/server/enterprise/cmds/cmds.go)
- [src/server/enterprise/server/api_server.go](src/server/enterprise/server/api_server.go)
- [src/server/license/cmds/cmds.go](src/server/license/cmds/cmds.go)
- [src/server/license/server/api_server.go](src/server/license/server/api_server.go)
- [src/server/transaction/cmds/cmds.go](src/server/transaction/cmds/cmds.go)
- [src/server/transaction/cmds/cmds_test.go](src/server/transaction/cmds/cmds_test.go)
- [src/server/transaction/server/api_server.go](src/server/transaction/server/api_server.go)

</details>



Pachyderm's transaction system enables users to group multiple operations into a single atomic unit. This ensures that a series of related operations either all succeed or all fail together, maintaining data consistency. Transactions are particularly useful when creating interdependent objects like repositories, branches, and pipelines.

## Purpose and Scope

This document explains Pachyderm's transaction system, including its architecture, commands, workflows, and usage patterns. It covers:

- Transaction concepts and capabilities
- Transaction lifecycle and state management
- Transaction CLI commands
- Transaction API architecture
- Best practices for using transactions

## Transaction Concepts

Transactions in Pachyderm allow you to batch together multiple operations and execute them atomically. This is particularly useful when you need to create dependent objects or make coordinated changes across multiple Pachyderm resources.

### Supported Operations

The following operations can be included in transactions:

- Repository operations: create repo, delete repo
- Commit operations: start commit, finish commit, delete commit
- Branch operations: create branch, delete branch
- Pipeline operations: create pipeline, update pipeline

When a transaction is active, any of these commands are stored in the transaction rather than being executed immediately. This allows you to build up a series of operations and then execute them together.

Sources: [src/server/transaction/cmds/cmds.go:30-44]()

### Transaction Architecture

```mermaid
graph TD
    Client["Client Application"]
    Pachctl["pachctl CLI"]
    TransactionService["Transaction Service"]
    ConfigStore["Client Config Store"]
    DB[(PostgreSQL Database)]
    
    Client -->|"Uses"| Pachctl
    Pachctl -->|"1. Start Transaction"| TransactionService
    Pachctl -->|"2. Store Transaction ID"| ConfigStore
    TransactionService -->|"Create Transaction Record"| DB
    
    Pachctl -->|"3. Issue Commands\n(while transaction active)"| TransactionService
    TransactionService -->|"Append to Transaction"| DB
    
    Pachctl -->|"4. Finish Transaction"| TransactionService
    TransactionService -->|"Execute Commands Atomically"| OtherServices
    
    subgraph "Other Services"
        OtherServices["PFS, PPS, etc."]
    end
```

Sources: [src/server/transaction/server/api_server.go:1-83](), [src/server/transaction/cmds/cmds.go:18-296]()

## Transaction Lifecycle

### Transaction States and Flow

```mermaid
stateDiagram-v2
    [*] --> NoTransaction
    NoTransaction --> Active: start transaction
    
    Active --> Stopped: stop transaction
    Stopped --> Active: resume transaction
    
    Active --> [*]: finish transaction
    Active --> [*]: delete transaction
    Stopped --> [*]: delete transaction
```

A transaction in Pachyderm moves through several states:

1. **No Transaction** - No active transaction is in progress
2. **Active** - A transaction has been started and is actively collecting operations
3. **Stopped** - A transaction has been stopped (paused) and operations are no longer collected

From any state with an existing transaction, you can either finish the transaction (executing all operations) or delete it (discarding all operations).

Sources: [src/server/transaction/cmds/cmds.go:83-176](), [src/server/transaction/cmds/cmds.go:268-295]()

### Transaction Storage

Transactions are stored in two places:

1. **Server-side**: Transaction information, including all pending operations, is stored in PostgreSQL. Each transaction has a unique ID.

2. **Client-side**: The active transaction ID is stored in the Pachyderm user's configuration. This allows the `pachctl` CLI to know which transaction to append operations to.

```mermaid
graph TD
    subgraph "Client Configuration"
        ClientConfig["Context"]
        ActiveTransaction["active_transaction field\n(stores transaction ID)"]
    end
    
    subgraph "Server Storage"
        DB[(PostgreSQL)]
        TransactionTable["Transaction Records\n(ID, operations, status)"]
    end
    
    ClientConfig --> ActiveTransaction
    ActiveTransaction -->|"References"| TransactionTable
    DB -->|"Contains"| TransactionTable
```

Sources: [src/internal/config/config.proto:70-73](), [src/internal/config/config.pb.go:410-428]()

## Transaction Commands

The primary interface for working with transactions is through the `pachctl` command-line tool.

### Basic Transaction Workflow

Here's the typical workflow for using transactions:

1. Start a transaction: `pachctl start transaction`
2. Issue Pachyderm commands that will be included in the transaction
3. Finish the transaction: `pachctl finish transaction`

### Transaction Command Reference

| Command | Description |
|---------|-------------|
| `pachctl start transaction` | Starts a new transaction |
| `pachctl stop transaction` | Stops collecting operations in the current transaction |
| `pachctl resume transaction <ID>` | Sets an existing transaction as active |
| `pachctl finish transaction [ID]` | Executes all operations in the transaction |
| `pachctl delete transaction [ID]` | Cancels and deletes the transaction |
| `pachctl inspect transaction [ID]` | Shows details about the transaction |
| `pachctl list transaction` | Lists all existing transactions |

Sources: [src/server/transaction/cmds/cmds.go:48-295]()

## Transaction API Architecture

The transaction system consists of client and server components:

```mermaid
graph TD
    subgraph "Client Components"
        PachctlCLI["pachctl CLI"]
        ConfigFile["~/.pachyderm/config.json"]
    end
    
    subgraph "Server Components"
        APIServer["Transaction API Server"]
        Driver["Transaction Driver"]
        PG[(PostgreSQL)]
    end
    
    subgraph "Other Pachyderm Services"
        PFS["PFS Service"]
        PPS["PPS Service"]
    end
    
    PachctlCLI -->|"1. Start Transaction"| APIServer
    APIServer -->|"2. Create Transaction"| Driver
    Driver -->|"3. Store Transaction"| PG
    
    PachctlCLI -->|"4. Store txn ID"| ConfigFile
    PachctlCLI -->|"5. Add Operations"| APIServer
    APIServer -->|"6. Append Operations"| Driver
    Driver -->|"7. Update Transaction"| PG
    
    PachctlCLI -->|"8. Finish Transaction"| APIServer
    APIServer -->|"9. Execute Operations"| Driver
    Driver -->|"10. Execute Operations"| PFS
    Driver -->|"11. Execute Operations"| PPS
```

### API Server Implementation

The transaction API server implements the following methods:

- `BatchTransaction`: Executes multiple operations in a single request
- `StartTransaction`: Creates a new transaction
- `InspectTransaction`: Retrieves information about a transaction
- `DeleteTransaction`: Deletes a transaction
- `ListTransaction`: Lists all transactions
- `FinishTransaction`: Executes all operations in a transaction
- `AppendRequest`: Adds an operation to an existing transaction

Sources: [src/server/transaction/server/api_server.go:18-83]()

## Transaction State Management

Transactions are tied to the client context configuration. Each Pachyderm context can have an active transaction, which is stored in the `active_transaction` field of the context configuration.

```mermaid
graph TD
    subgraph "Config File Structure"
        Config["Config"]
        ConfigV2["ConfigV2"]
        Contexts["Contexts Map"]
        ActiveContext["Active Context"]
        Context["Context"]
        ActiveTransaction["active_transaction field"]
    end
    
    Config -->|"Contains"| ConfigV2
    ConfigV2 -->|"Contains"| Contexts
    ConfigV2 -->|"References"| ActiveContext
    Contexts -->|"Contains"| Context
    Context -->|"Contains"| ActiveTransaction
```

When a transaction is started, the transaction ID is stored in the active context's `active_transaction` field. This allows commands to automatically add operations to the active transaction until it is finished or deleted.

Sources: [src/internal/config/config.proto:70-73](), [src/internal/config/config.pb.go:410-428]()

## Usage Examples

### Basic Transaction Example

```bash
# Start a transaction
pachctl start transaction

# Create a repo and branch (these operations are collected but not executed)
pachctl create repo myrepo
pachctl create branch myrepo@mybranch

# Finish the transaction (executing both operations atomically)
pachctl finish transaction
```

### Transaction with Stop and Resume

```bash
# Start a transaction
pachctl start transaction

# Add some operations
pachctl create repo repo1

# Stop the transaction (pause collecting operations)
pachctl stop transaction

# Operations here are executed immediately (not part of the transaction)
pachctl create repo temp-repo

# Resume the transaction
pachctl resume transaction <transaction-id>

# Add more operations to the transaction
pachctl create repo repo2

# Finish the transaction (only repo1 and repo2 are created atomically)
pachctl finish transaction
```

Sources: [src/server/transaction/cmds/cmds_test.go:16-49]()

## Best Practices

1. **Keep transactions focused** - Include only logically related operations that need to be executed atomically.

2. **Avoid long-running transactions** - Transactions tie up resources and can lead to conflicts if they remain open too long.

3. **Inspect before finishing** - Use `pachctl inspect transaction` to verify the operations that will be executed.

4. **Handle errors appropriately** - If a transaction fails, understand which operations succeeded and which failed.

5. **Clean up unused transactions** - Delete transactions that are no longer needed to avoid cluttering your environment.

## Conclusion

Pachyderm's transaction system provides a powerful way to ensure atomicity and consistency when performing multiple operations. By grouping related operations together, you can maintain a consistent state in your data pipelines and avoid partial updates that might lead to inconsistency.

---

# Page: Administration and Debugging

# Administration and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [etc/kubernetes-prometheus/manifests-all.yaml](etc/kubernetes-prometheus/manifests-all.yaml)
- [etc/testing/circle/build.sh](etc/testing/circle/build.sh)
- [etc/testing/circle/deploy_test.sh](etc/testing/circle/deploy_test.sh)
- [etc/testing/circle/helm-values.yaml](etc/testing/circle/helm-values.yaml)
- [etc/testing/circle/install.sh](etc/testing/circle/install.sh)
- [etc/testing/circle/kube_debug.sh](etc/testing/circle/kube_debug.sh)
- [etc/testing/circle/rootless_test.sh](etc/testing/circle/rootless_test.sh)
- [etc/testing/circle/start-minikube.sh](etc/testing/circle/start-minikube.sh)
- [etc/testing/circle/upload_stats.sh](etc/testing/circle/upload_stats.sh)
- [etc/testing/examples.sh](etc/testing/examples.sh)
- [etc/testing/gatekeeper.yaml](etc/testing/gatekeeper.yaml)
- [etc/testing/lint.sh](etc/testing/lint.sh)
- [src/client/admin.go](src/client/admin.go)
- [src/client/debug.go](src/client/debug.go)
- [src/enterprise/enterprise.pb.go](src/enterprise/enterprise.pb.go)
- [src/enterprise/enterprise.proto](src/enterprise/enterprise.proto)
- [src/internal/config/config.pb.go](src/internal/config/config.pb.go)
- [src/internal/config/config.proto](src/internal/config/config.proto)
- [src/internal/testutil/BUILD.bazel](src/internal/testutil/BUILD.bazel)
- [src/server/admin/cmds/cmds.go](src/server/admin/cmds/cmds.go)
- [src/server/admin/server/api_server.go](src/server/admin/server/api_server.go)
- [src/server/auth/cmds/configure.go](src/server/auth/cmds/configure.go)
- [src/server/auth/server/testing/BUILD.bazel](src/server/auth/server/testing/BUILD.bazel)
- [src/server/auth/server/testing/config_test.go](src/server/auth/server/testing/config_test.go)
- [src/server/auth/server/testing/oidc_test.go](src/server/auth/server/testing/oidc_test.go)
- [src/server/config/cmds.go](src/server/config/cmds.go)
- [src/server/config/cmds_test.go](src/server/config/cmds_test.go)
- [src/server/debug/cmds/cmds.go](src/server/debug/cmds/cmds.go)
- [src/server/debug/server/server.go](src/server/debug/server/server.go)
- [src/server/debug/server/server_test.go](src/server/debug/server/server_test.go)
- [src/server/enterprise/cmds/cmds.go](src/server/enterprise/cmds/cmds.go)
- [src/server/enterprise/server/api_server.go](src/server/enterprise/server/api_server.go)
- [src/server/license/cmds/cmds.go](src/server/license/cmds/cmds.go)
- [src/server/license/server/api_server.go](src/server/license/server/api_server.go)
- [src/server/transaction/cmds/cmds.go](src/server/transaction/cmds/cmds.go)
- [src/server/transaction/cmds/cmds_test.go](src/server/transaction/cmds/cmds_test.go)
- [src/server/transaction/server/api_server.go](src/server/transaction/server/api_server.go)

</details>



This document covers the tools and commands available for administering and debugging a Pachyderm cluster. It explains how to inspect cluster state, collect diagnostic information, manage configurations, and troubleshoot common issues in a Pachyderm deployment.

## Cluster Administration

Pachyderm provides several commands and APIs for cluster administration tasks such as inspecting cluster state, managing configurations, and restarting components.

### Inspecting Cluster State

You can inspect the state of your Pachyderm cluster using the `pachctl inspect cluster` command, which provides information about the cluster ID, deployment ID, and other metadata.

```bash
pachctl inspect cluster
```

For more detailed information in a structured format:

```bash
pachctl inspect cluster --output json
```

Sources: [src/server/admin/cmds/cmds.go:16-74](), [src/client/admin.go:1-28]()

### Cluster Restart

When necessary, you can restart all Pachyderm pods using the admin API:

```bash
pachctl restart cluster --reason "Brief explanation of restart reason"
```

This operation schedules all Pachyderm pods to restart as soon as possible. Note that all ongoing work will be lost.

Sources: [src/server/admin/cmds/cmds.go:50-71](), [src/server/admin/server/api_server.go:175-196]()

## Debug Tools

Pachyderm includes a comprehensive set of debugging tools to help diagnose and troubleshoot issues.

### Debug Architecture

```mermaid
graph TD
    Client["pachctl debug commands"]
    DebugClient["debug.DebugClient"]
    DebugServer["debugServer (implements debug.DebugServer)"]
    
    subgraph "Debugging Components"
        Profile["Profile Collection (CPU, heap, etc.)"]
        Binary["Binary Collection"]
        Dump["Dump Generation"]
        Logs["Log Collection"]
        Trace["Trace Collection"]
    end
    
    Client -->|"RPC calls"| DebugClient
    DebugClient -->|"gRPC"| DebugServer
    DebugServer -->|"implements"| Profile
    DebugServer -->|"implements"| Binary
    DebugServer -->|"implements"| Dump
    DebugServer -->|"implements"| Logs
    DebugServer -->|"implements"| Trace
    
    Profile -->|"collects from"| PachdPods["Pachd & Worker Pods"]
    Binary -->|"collects from"| PachdPods
    Dump -->|"collects from"| PachdPods
    Logs -->|"collects from"| PachdPods
    Logs -->|"integrates with"| Loki["Loki (if configured)"]
```

Sources: [src/server/debug/server/server.go:65-108](), [src/server/debug/cmds/cmds.go:27-394]()

### Debug Dumps

The debug dump functionality creates a comprehensive archive of diagnostic information from a Pachyderm cluster:

```bash
pachctl debug dump output.tgz
```

This collects:
- Version information
- Database dumps
- Source repositories
- Helm configuration
- Profiles (CPU, memory, etc.)
- Logs
- Kubernetes resource descriptions

For a customized set of debugging information:

```bash
pachctl debug template > debug-template.yaml
# Edit debug-template.yaml to customize
pachctl debug dump --template debug-template.yaml output.tgz
```

Sources: [src/server/debug/cmds/cmds.go:107-195](), [src/server/debug/server/server.go:111-204]()

### Profiling

You can collect performance profiles of Pachyderm components:

```bash
# Collect a CPU profile from pachd
pachctl debug profile cpu --pachd cpu.tgz

# Collect a heap profile from a specific worker
pachctl debug profile heap --worker worker-pod-name heap.tgz

# Collect a profile from a specific pipeline
pachctl debug profile goroutine --pipeline pipeline-name goroutine.tgz
```

Available profile types include:
- `cpu` - CPU utilization profile (requires duration)
- `heap` - Memory allocation profile
- `goroutine` - Running goroutines
- `block` - Blocking operations
- `mutex` - Mutex contention

Sources: [src/server/debug/cmds/cmds.go:39-77](), [src/server/debug/server/server.go:792-907]()

### Binary Collection

For advanced debugging, you can retrieve the binaries running in Pachyderm pods:

```bash
pachctl debug binary --pachd pachd-binary.tgz
pachctl debug binary --worker worker-pod-name worker-binary.tgz
```

Sources: [src/server/debug/cmds/cmds.go:79-105](), [src/server/debug/server/server.go:909-928]()

### Log Level Adjustment

You can dynamically change log levels to get more detailed information for troubleshooting:

```bash
# Set pachd logs to debug level for 5 minutes
pachctl debug log-level debug --duration 5m

# Set gRPC logs to info level for 10 minutes
pachctl debug log-level info --grpc --duration 10m
```

Sources: [src/server/debug/cmds/cmds.go:267-316]()

### Go Traces

For advanced debugging of performance issues:

```bash
pachctl debug trace trace-output.out
```

This will collect a Go execution trace, which can be analyzed with the Go trace tools.

Sources: [src/server/debug/cmds/cmds.go:318-387]()

## Configuration Management

Pachyderm uses contexts to manage connections to different clusters. This section covers how to manage these configurations.

### Configuration Architecture

```mermaid
graph TD
    subgraph "Client Configuration"
        ConfigFile["~/.pachyderm/config.json"]
        Contexts["Contexts Map"]
        ActiveContext["Active Context"]
        EnterpriseContext["Enterprise Context"]
    end
    
    subgraph "Context Contents"
        PachdAddress["pachd_address"]
        ClusterName["cluster_name"]
        AuthInfo["auth_info"]
        Namespace["namespace"]
        Project["project"]
        ServerCAs["server_cas"]
        ClusterDeploymentID["cluster_deployment_id"]
    end
    
    ConfigFile -->|"contains"| Contexts
    ConfigFile -->|"references"| ActiveContext
    ConfigFile -->|"references"| EnterpriseContext
    Contexts -->|"contains"| Context1["Context 1"]
    Contexts -->|"contains"| Context2["Context 2"]
    Context1 -->|"contains"| PachdAddress
    Context1 -->|"contains"| ClusterName
    Context1 -->|"contains"| AuthInfo
    Context1 -->|"contains"| Namespace
    Context1 -->|"contains"| Project
    Context1 -->|"contains"| ServerCAs
    Context1 -->|"contains"| ClusterDeploymentID
    
    PachctlCmd["pachctl Commands"] -->|"reads/writes"| ConfigFile
    PachctlCmd -->|"uses active context for"| PachydermCluster["Pachyderm Cluster"]
```

Sources: [src/server/config/cmds.go:10-611](), [src/internal/config/config.proto:1-171]()

### Managing Contexts

Connect to a Pachyderm cluster:

```bash
pachctl connect host:port
# Or with an alias
pachctl connect host:port --alias my-cluster
```

List available contexts:

```bash
pachctl config list context
```

Get the active context:

```bash
pachctl config get active-context
```

Set the active context:

```bash
pachctl config set active-context my-cluster
```

Get information about a specific context:

```bash
pachctl config get context my-cluster
```

Update a context:

```bash
pachctl config update context my-cluster --pachd-address newhost:port
pachctl config update context my-cluster --project myproject
```

Delete a context:

```bash
pachctl config delete context my-cluster
```

Sources: [src/server/config/cmds.go:55-178](), [src/server/config/cmds.go:245-497]()

### Managing Metrics

You can enable or disable metrics collection:

```bash
# Check current metrics setting
pachctl config get metrics

# Enable metrics
pachctl config set metrics true

# Disable metrics
pachctl config set metrics false
```

Sources: [src/server/config/cmds.go:114-151]()

## Transaction Management

Transactions allow you to perform multiple operations atomically. This section covers commands for managing transactions.

### Transaction Commands

Start a new transaction:

```bash
pachctl start transaction
```

Stop modifying the current transaction:

```bash
pachctl stop transaction
```

Execute and clear the current transaction:

```bash
pachctl finish transaction
```

Cancel and delete a transaction:

```bash
pachctl delete transaction
```

Inspect transaction details:

```bash
pachctl inspect transaction
```

List transactions:

```bash
pachctl list transaction
```

Sources: [src/server/transaction/cmds/cmds.go:18-330](), [src/server/transaction/server/api_server.go:1-83]()

## Troubleshooting

This section covers common troubleshooting scenarios and techniques.

### Debugging Connectivity Issues

If you're having trouble connecting to your Pachyderm cluster:

1. Verify the active context:
   ```bash
   pachctl config get active-context
   ```

2. Inspect the context configuration:
   ```bash
   pachctl config get context <context-name>
   ```

3. Check if the cluster is accessible:
   ```bash
   pachctl version
   ```

4. Inspect the cluster state:
   ```bash
   pachctl inspect cluster
   ```

### Kubernetes Debugging

Pachyderm runs on Kubernetes, so many issues can be diagnosed using Kubernetes tools:

```bash
# Get all Pachyderm pods
kubectl get pods -l suite=pachyderm

# Get logs from pachd pod
kubectl logs -l app=pachd

# Describe pachd pod
kubectl describe pod -l app=pachd
```

For a comprehensive dump of Kubernetes resources:

```bash
pachctl debug dump kube-debug.tgz
```

Sources: [etc/testing/circle/kube_debug.sh:1-62]()

### Common Issues and Solutions

#### Pipelines Stuck in Starting State

If pipelines are stuck in a starting state:

1. Check the worker pods:
   ```bash
   kubectl get pods -l app=pipeline
   ```

2. Examine the worker logs:
   ```bash
   kubectl logs <worker-pod-name>
   ```

3. Collect a debug dump focused on the pipeline:
   ```bash
   pachctl debug dump --pipeline <pipeline-name> pipeline-debug.tgz
   ```

#### Cluster Performance Issues

For performance issues:

1. Collect CPU profiles from pachd:
   ```bash
   pachctl debug profile cpu --pachd --duration 2m cpu-profile.tgz
   ```

2. Check resource utilization:
   ```bash
   kubectl top pods -l suite=pachyderm
   ```

3. Monitor Pachyderm metrics (if enabled):
   ```bash
   curl http://<minikube-ip>:30656/metrics
   ```

#### Database Issues

For database-related issues:

1. Include database information in a debug dump:
   ```bash
   pachctl debug dump --database db-debug.tgz
   ```

2. Check PostgreSQL logs:
   ```bash
   kubectl logs postgres-0
   ```

Sources: [src/server/debug/server/server.go:375-389]()

## Additional Resources

- For information about auth-related debugging, see Authentication and Authorization
- For pipeline debugging, see Pipeline Processing System (PPS)
- For deployment issues, see Deployment and Configuration

## Appendix: Key Components

### Admin API Server

The Admin API Server provides administrative functions for managing Pachyderm clusters.

| Method | Description |
|--------|-------------|
| `InspectCluster` | Returns information about the Pachyderm cluster, including ID, deployment ID, metadata, and version compatibility |
| `RestartPachyderm` | Schedules all Pachyderm pods to restart as soon as possible |

Sources: [src/server/admin/server/api_server.go:1-196]()

### Debug Server

The Debug Server provides comprehensive debugging capabilities.

| Method | Description |
|--------|-------------|
| `Profile` | Collects performance profiles (CPU, heap, etc.) |
| `Binary` | Collects binary executables from Pachyderm components |
| `DumpV2` | Generates comprehensive debugging archives |
| `SetLogLevel` | Adjusts log verbosity levels |
| `Trace` | Collects Go execution traces |

Sources: [src/server/debug/server/server.go:65-944]()

### Debug Commands

The pachctl debug commands interface with the Debug Server.

| Command | Description |
|---------|-------------|
| `debug profile` | Collects performance profiles |
| `debug binary` | Collects binary executables |
| `debug template` | Creates a customizable debugging template |
| `debug dump` | Collects comprehensive debugging information |
| `debug log-level` | Adjusts log levels |
| `debug trace` | Collects Go execution traces |
| `debug analyze` | Analyzes debug dumps |

Sources: [src/server/debug/cmds/cmds.go:27-394]()

### Configuration Commands

The pachctl config commands manage Pachyderm configurations.

| Command | Description |
|---------|-------------|
| `config get` | Gets configuration values |
| `config set` | Sets configuration values |
| `config update` | Updates configurations |
| `config delete` | Deletes configurations |
| `config list` | Lists configurations |
| `connect` | Connects to a Pachyderm cluster |

Sources: [src/server/config/cmds.go:55-576]()

---

# Page: Admin API

# Admin API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/admin.go](src/client/admin.go)
- [src/client/debug.go](src/client/debug.go)
- [src/server/admin/cmds/cmds.go](src/server/admin/cmds/cmds.go)
- [src/server/admin/server/api_server.go](src/server/admin/server/api_server.go)
- [src/server/auth/cmds/configure.go](src/server/auth/cmds/configure.go)
- [src/server/debug/cmds/cmds.go](src/server/debug/cmds/cmds.go)
- [src/server/debug/server/server.go](src/server/debug/server/server.go)
- [src/server/debug/server/server_test.go](src/server/debug/server/server_test.go)

</details>



The Admin API provides administrative functionality for managing a Pachyderm cluster. It offers cluster-level operations such as inspecting cluster state, retrieving cluster metadata, and restarting the Pachyderm service. This document describes the Admin API's purpose, architecture, and usage.

For information about debugging functionality, see [Debug Tools](#8.2).

## Overview

The Admin API is part of the Pachyderm control plane that provides system administrators with critical capabilities for managing and inspecting their Pachyderm deployments. The API provides operations for retrieving cluster information and performing administrative actions that affect the entire cluster.

```mermaid
graph TD
    subgraph "Client Tools"
        CLI["pachctl CLI"]
        Clients["API Clients"]
    end

    subgraph "Pachyderm Control Plane"
        AdminAPI["Admin API Service"]
        Other["Other Pachyderm Services<br>(PFS, PPS, Auth, etc.)"]
    end

    subgraph "Storage"
        DB[("PostgreSQL")]
    end

    CLI -->|"admin commands"| AdminAPI
    Clients -->|"Admin API calls"| AdminAPI
    AdminAPI -->|"reads/writes"| DB
    AdminAPI <-->|"interacts with"| Other
```

Sources: [src/server/admin/server/api_server.go:1-34](), [src/server/admin/cmds/cmds.go:1-20]()

## API Functionality

The Admin API provides the following core functionality:

### Cluster Inspection

The `InspectCluster` operation provides detailed information about the Pachyderm cluster, including:

- Cluster ID and deployment ID
- Version compatibility information
- Proxy configuration
- Metadata about the cluster
- Warning messages (if applicable)
- Restart information

### Cluster Management

The API offers management operations including:

- `RestartPachyderm` - Schedules all Pachyderm pods to restart with a provided reason

```mermaid
graph TD
    subgraph "Admin API Operations"
        Inspect["InspectCluster<br>Gets cluster information"]
        Restart["RestartPachyderm<br>Schedules a cluster restart"]
    end

    subgraph "Cluster Information Components"
        ClusterInfo["ClusterInfo"]
        ClusterInfo --> Id["Cluster ID"]
        ClusterInfo --> DeployId["Deployment ID"]
        ClusterInfo --> Proxy["Proxy Settings"]
        ClusterInfo --> Metadata["Cluster Metadata"]
        ClusterInfo --> Warnings["Warning Messages"]
        ClusterInfo --> RestartInfo["Restart Status"]
    end

    Inspect --> ClusterInfo
    Restart -->|"schedules"| RestartEvent["Restart Event<br>in Database"]
```

Sources: [src/server/admin/server/api_server.go:95-173](), [src/server/admin/server/api_server.go:175-196]()

## Architecture

The Admin API is implemented as a gRPC service within the `pachd` server. It interacts with the database to store and retrieve cluster metadata and restart information.

### Admin API Server Implementation

The Admin API service is implemented by the `apiServer` struct in `src/server/admin/server/api_server.go`. The server is initialized with dependencies provided through the `Env` struct, which includes:

| Dependency | Description |
|------------|-------------|
| ClusterID | Unique identifier for the cluster |
| Config | Pachyderm configuration |
| PFSServer | Reference to the PFS API server |
| Paused | Flag indicating if the cluster is paused |
| DB | Database connection |

```mermaid
classDiagram
    class APIServer {
        <<interface>>
        +InspectCluster(req) ClusterInfo
        +RestartPachyderm(req) Response
    }
    
    class apiServer {
        -clusterInfo *admin.ClusterInfo
        -pfsServer pfs.APIServer
        -db *pachsql.DB
        +InspectCluster(req) ClusterInfo
        +RestartPachyderm(req) Response
    }
    
    class Env {
        +ClusterID string
        +Config *pachconfig.Configuration
        +PFSServer pfs.APIServer
        +Paused bool
        +DB *pachsql.DB
    }
    
    APIServer <|.. apiServer : implements
    apiServer o-- Env : initialized with
```

Sources: [src/server/admin/server/api_server.go:34-84]()

## Key Operations

### InspectCluster

The `InspectCluster` operation retrieves detailed information about the Pachyderm cluster. It also includes version compatibility checks between the client and server.

Key behaviors:
- Includes core cluster information (ID, deployment ID, proxy settings)
- Validates client/server version compatibility and provides warnings
- Verifies the specified project exists (if provided in the request)
- Retrieves cluster metadata from the database
- Checks for pending restarts

```mermaid
sequenceDiagram
    participant Client
    participant AdminAPI as "Admin API"
    participant DB as "PostgreSQL DB"
    participant PFS as "PFS Service"

    Client->>AdminAPI: InspectCluster(ClientVersion)
    Note over AdminAPI: Prepare basic ClusterInfo
    
    alt Client sent version info
        AdminAPI->>AdminAPI: Check version compatibility
        Note over AdminAPI: Add warnings if versions incompatible
    end
    
    alt Request includes project
        AdminAPI->>PFS: InspectProject(project)
        Note over AdminAPI: Add warning if project check fails
    end
    
    AdminAPI->>DB: GetClusterMetadata()
    DB-->>AdminAPI: Return metadata
    
    AdminAPI->>DB: ShouldRestart()
    DB-->>AdminAPI: Return restart status
    
    AdminAPI-->>Client: Return ClusterInfo
```

Sources: [src/server/admin/server/api_server.go:96-173](), [src/client/admin.go:9-28]()

### RestartPachyderm

The `RestartPachyderm` operation schedules all Pachyderm pods to restart. This is useful for applying configuration changes or recovering from certain error states.

Key behaviors:
- Records the user who initiated the restart
- Records the reason for the restart
- Writes the restart information to the database
- Does not perform the restart immediately but schedules it

Sources: [src/server/admin/server/api_server.go:175-196](), [src/server/admin/cmds/cmds.go:50-72]()

## Accessing the Admin API

### CLI Access

The Admin API can be accessed through the `pachctl` command-line interface using the following commands:

```
# Get information about the cluster
pachctl inspect cluster

# Restart the Pachyderm cluster
pachctl restart cluster --reason "applying configuration changes"
```

The CLI commands are implemented in `src/server/admin/cmds/cmds.go`.

Sources: [src/server/admin/cmds/cmds.go:16-74]()

### Programmatic Access

Applications can access the Admin API programmatically using the Pachyderm client library:

```go
// Create a Pachyderm client
client, err := pachclient.NewOnUserMachine(context.Background(), false)
if err != nil {
    // Handle error
}
defer client.Close()

// Get cluster information
clusterInfo, err := client.InspectCluster()
if err != nil {
    // Handle error
}

// Alternatively, send client version for compatibility check
clusterInfo, err := client.InspectClusterWithVersion(version.Version)
```

Sources: [src/client/admin.go:9-28]()

## Version Compatibility

One key feature of the Admin API is its ability to check version compatibility between clients and the server. When a client calls `InspectCluster` with its version information, the server performs compatibility checks and provides warnings if:

- The client is too old compared to the server
- The server is too old compared to the client
- Either the client or server is running a preview version

This helps administrators identify potential compatibility issues before they cause problems.

Sources: [src/server/admin/server/api_server.go:100-129]()

## Error Handling

The Admin API provides detailed error information for various failure scenarios:

- Version incompatibility warnings
- Project existence verification failures
- Database access errors

These errors are returned as warnings in the `ClusterInfo` response, allowing clients to display them to users.

Sources: [src/server/admin/server/api_server.go:109-169]()

## Integration with Other Components

The Admin API integrates with other Pachyderm components:

- **PFS Service**: To verify project existence
- **PostgreSQL Database**: To store and retrieve cluster metadata and restart information
- **Authentication System**: To record the identity of users initiating administrative actions

Sources: [src/server/admin/server/api_server.go:134-140](), [src/server/admin/server/api_server.go:143-170](), [src/server/admin/server/api_server.go:177-186]()

---

# Page: Debug Tools

# Debug Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [etc/kubernetes-prometheus/manifests-all.yaml](etc/kubernetes-prometheus/manifests-all.yaml)
- [etc/testing/circle/build.sh](etc/testing/circle/build.sh)
- [etc/testing/circle/deploy_test.sh](etc/testing/circle/deploy_test.sh)
- [etc/testing/circle/helm-values.yaml](etc/testing/circle/helm-values.yaml)
- [etc/testing/circle/install.sh](etc/testing/circle/install.sh)
- [etc/testing/circle/kube_debug.sh](etc/testing/circle/kube_debug.sh)
- [etc/testing/circle/rootless_test.sh](etc/testing/circle/rootless_test.sh)
- [etc/testing/circle/start-minikube.sh](etc/testing/circle/start-minikube.sh)
- [etc/testing/circle/upload_stats.sh](etc/testing/circle/upload_stats.sh)
- [etc/testing/examples.sh](etc/testing/examples.sh)
- [etc/testing/gatekeeper.yaml](etc/testing/gatekeeper.yaml)
- [etc/testing/lint.sh](etc/testing/lint.sh)
- [src/client/admin.go](src/client/admin.go)
- [src/client/debug.go](src/client/debug.go)
- [src/server/admin/cmds/cmds.go](src/server/admin/cmds/cmds.go)
- [src/server/admin/server/api_server.go](src/server/admin/server/api_server.go)
- [src/server/auth/cmds/configure.go](src/server/auth/cmds/configure.go)
- [src/server/debug/cmds/cmds.go](src/server/debug/cmds/cmds.go)
- [src/server/debug/server/server.go](src/server/debug/server/server.go)
- [src/server/debug/server/server_test.go](src/server/debug/server/server_test.go)

</details>



This page documents Pachyderm's debugging tools, which help developers and system administrators diagnose issues in Pachyderm deployments. These tools provide capabilities for collecting diagnostics, profiling system performance, analyzing logs, and more.

For information about the Admin API that provides cluster management operations, see [Admin API](#8.1).

## Overview of Debug Tools

Pachyderm provides a comprehensive set of debugging tools accessible through the `pachctl debug` command family. These tools allow you to:

- Collect comprehensive system dumps of your Pachyderm cluster
- Generate performance profiles of specific components
- Extract binary files for analysis
- Adjust log levels dynamically for enhanced troubleshooting
- Collect trace information for detailed program execution analysis
- Analyze debug dumps from a local environment

Sources: [src/server/debug/cmds/cmds.go:389-393](), [src/server/debug/server/server.go:65-108]()

## Debug Architecture

Pachyderm's debug system follows a client-server architecture where the `pachctl` CLI acts as the client, communicating with the debug server component running within pachd.

```mermaid
flowchart TD
    User(["User"])
    subgraph "Client Side"
        PachCTL["pachctl CLI"]
        DebugCmds["debug commands"]
    end
    
    subgraph "Server Side"
        DebugServer["Debug Server"]
        DumpFS["DumpFS"]
        Tasks["Debug Tasks"]
        
        subgraph "Debug Data Collectors"
            SysInfo["System Info"]
            Profiles["Performance Profiles"]
            Binaries["Binaries"]
            Logs["Logs & LokiLogs"]
            Database["Database Info"]
            PipelineInfo["Pipeline Data"]
            HelmData["Helm Release Info"]
        end
    end
    
    User -->|"invokes"| PachCTL
    PachCTL -->|"executes"| DebugCmds
    DebugCmds -->|"gRPC requests"| DebugServer
    DebugServer -->|"manages"| Tasks
    Tasks -->|"collect data via"| DumpFS
    DumpFS -->|"writes to"| SysInfo
    DumpFS -->|"writes to"| Profiles
    DumpFS -->|"writes to"| Binaries
    DumpFS -->|"writes to"| Logs
    DumpFS -->|"writes to"| Database
    DumpFS -->|"writes to"| PipelineInfo
    DumpFS -->|"writes to"| HelmData
    DebugServer -->|"streams results to"| DebugCmds
    DebugCmds -->|"writes to file"| User
```

Sources: [src/server/debug/server/server.go:65-108](), [src/server/debug/cmds/cmds.go:28-45]()

## Debug Commands

Pachyderm provides various debug commands through the `pachctl debug` interface. Below are the key commands and their functionality:

### Debug Dump

The `debug dump` command collects a comprehensive set of diagnostic information from a Pachyderm cluster:

```
pachctl debug dump <output-file>
```

This command gathers information about:
- System components (Pachd, workers, etc.)
- Database state
- Helm configuration
- Input repositories
- Pipeline configurations
- Pod descriptions and logs
- CPU and memory profiles
- Binary files

You can customize the dump by providing a template file:

```
pachctl debug template > custom-template.yaml
pachctl debug dump -t custom-template.yaml output.tgz
```

Sources: [src/server/debug/cmds/cmds.go:133-195](), [src/server/debug/server/server.go:328-744]()

### Profiling

The `debug profile` command collects performance profiles from Pachyderm components:

```
pachctl debug profile <profile-type> <output-file>
```

Available profile types include:
- `heap` - Memory allocation profile
- `cpu` - CPU usage profile
- `goroutine` - Goroutine stack traces
- `block` - Blocking operations profile
- `mutex` - Mutex contention profile

You can target specific components with flags:
- `--pachd` - Profile the pachd server
- `--pipeline=<name>` - Profile a specific pipeline
- `--worker=<worker-pod>` - Profile a specific worker pod

Sources: [src/server/debug/cmds/cmds.go:39-77](), [src/server/debug/server/server.go:792-839]()

### Binary Collection

The `debug binary` command extracts binary files from Pachyderm components for analysis:

```
pachctl debug binary <output-file>
```

This is useful for examining the exact binaries running in your deployment or for debugging issues related to binary compatibility.

Sources: [src/server/debug/cmds/cmds.go:79-105](), [src/server/debug/server/server.go:909-924]()

### Log Level Management

The `debug log-level` command allows dynamic adjustment of logging verbosity:

```
pachctl debug log-level <level>
```

Where `<level>` can be:
- `debug` - Most verbose logging
- `info` - Standard information logging
- `warn` - Warning messages only
- `error` - Error messages only

Options include:
- `--duration` - How long to maintain the specified log level
- `--grpc` - Set the gRPC log level instead of the Pachyderm log level
- `--recursive` - Apply to all Pachyderm pods or just pachd

Sources: [src/server/debug/cmds/cmds.go:267-316]()

### Trace Collection

The `debug trace` command captures detailed Go execution traces:

```
pachctl debug trace [output-file]
```

This is useful for analyzing detailed program execution flow and performance bottlenecks.

Sources: [src/server/debug/cmds/cmds.go:318-387]()

### Debug Analysis

The `debug analyze` command starts a local server to analyze a debug dump:

```
pachctl debug analyze <dump-file>
```

This allows you to explore the contents of a debug dump through a local server interface.

Sources: [src/server/debug/cmds/cmds.go:250-265]()

### Local Dump Collection

The `debug local` command collects debugging information without connecting to a Pachyderm server:

```
pachctl debug local <template>
```

This is useful in scenarios where Pachyderm isn't installed or accessible.

Sources: [src/server/debug/cmds/cmds.go:197-248]()

## Debug Data Flows

The following diagram illustrates how debug data is collected and processed:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "pachctl CLI"
    participant Debug as "Debug Server"
    participant Pods as "Pachyderm Pods"
    participant K8s as "Kubernetes API"
    participant Storage as "Temporary Storage"
    participant Archive as "Archive (.tgz)"
    
    User->>CLI: pachctl debug dump output.tgz
    CLI->>Debug: DumpV2(request)
    
    Debug->>Pods: Collect profiles
    Debug->>Pods: Extract binaries
    Debug->>K8s: Collect pod logs
    Debug->>K8s: Describe resources
    Debug->>Debug: Collect database info
    
    Pods-->>Debug: Profile data
    Pods-->>Debug: Binary data
    K8s-->>Debug: Log data
    K8s-->>Debug: Resource descriptions
    
    Debug->>Storage: Write data as files
    Storage->>Archive: Package as tar archive
    Debug->>CLI: Stream archive chunks
    CLI->>User: Write to output.tgz
```

Sources: [src/server/debug/server/server.go:672-744](), [src/server/debug/cmds/cmds.go:171-191]()

## Debug Template Structure

Debug templates allow customization of what information is collected during a debug dump. Below is an example of a template structure:

```mermaid
classDiagram
    class DumpV2Request {
        +System system
        +bool InputRepos
        +Pipeline[] Pipelines
        +Defaults defaults
        +StarlarkScript[] StarlarkScripts
    }
    
    class System {
        +bool Helm
        +bool Database
        +bool Version
        +App[] Describes
        +App[] Logs
        +App[] LokiLogs
        +App[] Profiles
        +App[] Binaries
    }
    
    class App {
        +string Name
        +Pipeline Pipeline
        +Pod[] Pods
        +ProfileArgs ProfileArgs
        +LokiArgs LokiArgs
    }
    
    class Pipeline {
        +string Project
        +string Name
    }
    
    class Pod {
        +string Name
        +string IP
        +string[] Containers
    }
    
    class ProfileArgs {
        +Profile[] Profiles
    }
    
    class Profile {
        +string Name
        +Duration Duration
    }
    
    DumpV2Request --> System
    DumpV2Request --> "0..*" Pipeline
    System --> "0..*" App
    App --> "0..1" Pipeline
    App --> "0..*" Pod
    App --> "0..1" ProfileArgs
    ProfileArgs --> "0..*" Profile
```

Sources: [src/server/debug/server/server.go:115-167]()

## Implementation Details

### Debug Server

The Debug Server is implemented in the `debugServer` struct which provides the core functionality for collecting and processing debug information.

Key components:
- `DumpV2` - Main method for collecting and streaming debug information
- `Profile` - Collects performance profiles
- `Binary` - Extracts binary files
- Collection helpers for various data sources (logs, Helm, database, etc.)

The server uses a task-based approach where each collection task is executed concurrently, and results are aggregated into a single archive.

Sources: [src/server/debug/server/server.go:87-96](), [src/server/debug/server/server.go:328-744]()

### DumpFS Abstraction

Pachyderm uses a `DumpFS` abstraction to handle writing debug data to a filesystem structure, which is later archived:

```
// DumpFS is a simplified filesystem interface for writing debug data
type DumpFS interface {
    Write(path string, writer func(w io.Writer) error) error
    WithPrefix(prefix string) DumpFS
}
```

This abstraction allows the system to organize debug data in a structured manner before archiving it.

Sources: [src/server/debug/server/server.go:746-770]()

### Task Management

Debug collection is organized around tasks that are executed concurrently:

```mermaid
flowchart TD
    DumpV2["DumpV2 Request"]
    Tasks["Create Tasks"]
    Execute["Execute Tasks Concurrently"]
    
    subgraph "Task Types"
        Repos["Collect Input Repos"]
        Pipelines["Collect Pipelines"]
        Helm["Collect Helm Info"]
        DB["Collect Database"]
        Version["Collect Version"]
        Describes["Collect Describes"]
        Logs["Collect Logs"]
        LokiLogs["Collect Loki Logs"]
        Profiles["Collect Profiles"]
        Binaries["Collect Binaries"]
        Defaults["Collect Defaults"]
        Starlark["Run Starlark Scripts"]
    end
    
    Archive["Archive Results"]
    Stream["Stream to Client"]
    
    DumpV2 --> Tasks
    Tasks --> Execute
    
    Execute --> Repos
    Execute --> Pipelines
    Execute --> Helm
    Execute --> DB
    Execute --> Version
    Execute --> Describes
    Execute --> Logs
    Execute --> LokiLogs
    Execute --> Profiles
    Execute --> Binaries
    Execute --> Defaults
    Execute --> Starlark
    
    Repos --> Archive
    Pipelines --> Archive
    Helm --> Archive
    DB --> Archive
    Version --> Archive
    Describes --> Archive
    Logs --> Archive
    LokiLogs --> Archive
    Profiles --> Archive
    Binaries --> Archive
    Defaults --> Archive
    Starlark --> Archive
    
    Archive --> Stream
```

Sources: [src/server/debug/server/server.go:358-429](), [src/server/debug/server/server.go:672-744]()

## Common Debugging Scenarios

### Troubleshooting Pipeline Failures

To collect diagnostic information when a pipeline is failing:

```
# Get a debug template
pachctl debug template > template.yaml

# Edit template.yaml to focus on the failing pipeline
# ...

# Collect the debug information
pachctl debug dump -t template.yaml pipeline-debug.tgz
```

### Performance Investigation

To investigate performance issues:

```
# Collect CPU profiles from pachd
pachctl debug profile cpu --pachd --duration 60s cpu-profile.tgz

# Collect heap profiles from a specific pipeline
pachctl debug profile heap --pipeline=my-pipeline heap-profile.tgz

# Collect execution traces
pachctl debug trace trace-data.tgz
```

### Enhanced Logging for Troubleshooting

To temporarily increase log verbosity for troubleshooting:

```
# Set debug log level for 10 minutes
pachctl debug log-level debug --duration 10m

# Set debug log level for gRPC communications
pachctl debug log-level debug --grpc --duration 5m
```

## Integration with External Tools

The debug system provides outputs compatible with standard analysis tools:

| Debug Command | Output Format | Compatible Tools |
|---------------|---------------|------------------|
| `debug profile cpu` | pprof | go tool pprof, Speedscope |
| `debug profile heap` | pprof | go tool pprof, pprof UI |
| `debug trace` | Go trace | go tool trace |
| `debug dump` | tar archive | Standard archive tools |
| `debug binary` | binary | objdump, nm, strings |

Sources: [src/server/debug/cmds/cmds.go:378-382]()

## Starlark Scripting Support

Pachyderm's debug system supports Starlark scripting for custom debug operations, particularly useful for the `debug local` command:

```
# Using a built-in Starlark script
pachctl debug local template-with-starlark.yaml

# The template may contain starlark scripts like:
# starlarkScripts:
# - source:
#     builtin: "collect_k8s_resources"
#   timeout: "60s"
```

This feature allows for extensible debug operations without requiring code changes.

Sources: [src/server/debug/cmds/cmds.go:216-235]()

## Conclusion

Pachyderm's debug tools provide a comprehensive suite of capabilities for diagnosing and resolving issues in your Pachyderm deployment. By leveraging these tools, you can collect detailed diagnostic information, profile performance, analyze logs, and troubleshoot complex problems efficiently.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/main.yml](.circleci/main.yml)
- [Dockerfile.go-rabbitmq-spout](Dockerfile.go-rabbitmq-spout)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [Makefile](Makefile)
- [etc/kube/push-to-minikube.sh](etc/kube/push-to-minikube.sh)
- [etc/kube/start-minikube-vm.sh](etc/kube/start-minikube-vm.sh)
- [etc/kubernetes-prometheus/manifests-all.yaml](etc/kubernetes-prometheus/manifests-all.yaml)
- [etc/reset.py](etc/reset.py)
- [etc/testing/circle/build.sh](etc/testing/circle/build.sh)
- [etc/testing/circle/deploy_test.sh](etc/testing/circle/deploy_test.sh)
- [etc/testing/circle/helm-values.yaml](etc/testing/circle/helm-values.yaml)
- [etc/testing/circle/install.sh](etc/testing/circle/install.sh)
- [etc/testing/circle/kube_debug.sh](etc/testing/circle/kube_debug.sh)
- [etc/testing/circle/rootless_test.sh](etc/testing/circle/rootless_test.sh)
- [etc/testing/circle/start-minikube.sh](etc/testing/circle/start-minikube.sh)
- [etc/testing/circle/upload_stats.sh](etc/testing/circle/upload_stats.sh)
- [etc/testing/examples.sh](etc/testing/examples.sh)
- [etc/testing/gatekeeper.yaml](etc/testing/gatekeeper.yaml)
- [etc/testing/lint.sh](etc/testing/lint.sh)
- [examples/spouts/go-rabbitmq-spout/Dockerfile](examples/spouts/go-rabbitmq-spout/Dockerfile)
- [examples/spouts/go-rabbitmq-spout/Makefile](examples/spouts/go-rabbitmq-spout/Makefile)
- [examples/spouts/go-rabbitmq-spout/README.md](examples/spouts/go-rabbitmq-spout/README.md)
- [examples/spouts/go-rabbitmq-spout/source/go.mod](examples/spouts/go-rabbitmq-spout/source/go.mod)
- [examples/spouts/go-rabbitmq-spout/source/go.sum](examples/spouts/go-rabbitmq-spout/source/go.sum)
- [examples/spouts/go-rabbitmq-spout/source/main.go](examples/spouts/go-rabbitmq-spout/source/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [private/apt/apt.lock.json](private/apt/apt.lock.json)
- [src/auth/BUILD.bazel](src/auth/BUILD.bazel)
- [src/server/auth/server/BUILD.bazel](src/server/auth/server/BUILD.bazel)
- [src/testing/cmds/go-test-results/Dockerfile](src/testing/cmds/go-test-results/Dockerfile)

</details>



This page provides a comprehensive guide for developers working on or extending the Pachyderm codebase. It covers the development environment setup, build system, testing infrastructure, deployment options, and contribution workflow. For information about using Pachyderm as a data platform, see [Pachyderm Overview](#1).

## Development Environment Setup

Setting up a proper development environment is the first step to contributing to Pachyderm. The codebase requires several tools and dependencies to build and test effectively.

```mermaid
flowchart TD
    subgraph "Required Tools"
        Go["Go 1.23.1+"]
        Docker["Docker"]
        Kubectl["kubectl"]
        Minikube["Minikube"]
        Helm["Helm"]
        Make["Make"]
        Protobuf["Protobuf Compiler"]
        Bazel["Bazel"]
    end

    subgraph "Development Workflow"
        Clone["Clone Repository"] --> Install["Install Dependencies"]
        Install --> Build["Build Components"]
        Build --> Deploy["Deploy to Local Cluster"]
        Deploy --> Test["Run Tests"]
        Test --> Modify["Make Changes"]
        Modify --> Build
    end

    Go --> Build
    Docker --> Build
    Make --> Build
    Protobuf --> Build
    Bazel --> Build
    Kubectl --> Deploy
    Minikube --> Deploy
    Helm --> Deploy
```

Sources: [go.mod:1-386](). [Makefile:1-470](). [etc/testing/circle/install.sh:1-71]().

### Prerequisites

The following tools are required for Pachyderm development:

| Tool | Version | Purpose |
|------|---------|---------|
| Go | 1.23.1+ | Programming language |
| Docker | Latest | Container runtime |
| kubectl | v1.29.2+ | Kubernetes CLI |
| Minikube | v1.32.0+ | Local Kubernetes |
| Helm | v3.14+ | Package manager |
| Make | Latest | Build automation |
| Bazel | Latest | Build system |
| Protobuf | Latest | Protocol buffers |

Sources: [go.mod:3](). [etc/testing/circle/install.sh:30-45](). [Makefile:394]().

### Environment Setup Steps

1. **Clone the repository**:
   ```bash
   git clone https://github.com/pachyderm/pachyderm.git
   cd pachyderm
   ```

2. **Install Go dependencies**:
   The project uses Go modules for dependency management. Dependencies are defined in `go.mod` and will be downloaded automatically when building.

3. **Install system dependencies**:
   The following packages are required for development:
   ```bash
   sudo apt-get install -y pkg-config fuse conntrack pv shellcheck moreutils
   ```

4. **Install development tools**:
   - `kubectl`: For interacting with Kubernetes clusters
   - `minikube`: For local Kubernetes development
   - Various scripts are available in `etc/testing/circle/install.sh` to help with tool installation

Sources: [etc/testing/circle/install.sh:10-26](). [etc/testing/circle/install.sh:29-45]().

## Build System

Pachyderm uses both Make and Bazel as build systems. Make provides a simpler interface for common tasks, while Bazel offers more precise control and reproducibility.

```mermaid
flowchart TD
    subgraph "Build System Components"
        Make["Makefile"]
        Bazel["Bazel Build"]
        Go["Go Build"]
        Docker["Docker Build"]
    end

    subgraph "Build Artifacts"
        PachctlBin["pachctl Binary"]
        PachdImage["pachd Docker Image"]
        WorkerImage["worker Docker Image"]
        ProtoGen["Generated Proto Code"]
    end

    Make -->|"make install"| PachctlBin
    Make -->|"make docker-build"| PachdImage
    Make -->|"make docker-build"| WorkerImage
    Make -->|"make proto"| ProtoGen
    
    Bazel -->|"bazel build //..."| PachctlBin
    Bazel -->|"bazel run //:make_proto"| ProtoGen
    
    Go --> PachctlBin
    Docker --> PachdImage
    Docker --> WorkerImage
```

Sources: [Makefile:41-48](). [Makefile:93-100](). [Makefile:220-222](). [MODULE.bazel:1-30]().

### Make Targets

The Makefile contains numerous targets for different purposes:

| Target | Description |
|--------|-------------|
| `install` | Builds and installs the pachctl CLI |
| `install-clean` | Removes existing pachctl binary and reinstalls |
| `docker-build` | Builds Docker images for pachd and worker |
| `docker-build-amd` | Builds Docker images for AMD architecture |
| `docker-build-arm` | Builds Docker images for ARM architecture |
| `proto` | Generates code from protobuf definitions |
| `launch-dev` | Deploys Pachyderm to local Kubernetes |
| `launch-dev-vm` | Sets up a Minikube VM and deploys Pachyderm |
| `clean-launch` | Removes Pachyderm deployment |
| `release` | Creates a release of Pachyderm |

Sources: [Makefile:41-61](). [Makefile:93-106](). [Makefile:149-185](). [Makefile:220-222]().

### Building with Make

The most common build tasks are:

1. **Building pachctl**:
   ```bash
   make install
   ```
   This compiles the pachctl binary and installs it in your GOPATH/bin.

2. **Building Docker images**:
   ```bash
   make docker-build
   ```
   This builds the Docker images for pachd and worker with the tag `local`.

3. **Generating protobuf code**:
   ```bash
   make proto
   ```
   This generates Go code from protobuf definitions.

Sources: [Makefile:41-48](). [Makefile:93-100](). [Makefile:220-222]().

### Building with Bazel

Bazel is used for more precise and reproducible builds. The `MODULE.bazel` file defines the Bazel module and its dependencies.

1. **Building all targets**:
   ```bash
   bazel build //...
   ```

2. **Running tests**:
   ```bash
   bazel test //...
   ```

3. **Generating protobuf code**:
   ```bash
   bazel run //:make_proto
   ```

Sources: [MODULE.bazel:1-30](). [MODULE.bazel:24-30]().

## Testing Infrastructure

Pachyderm has a comprehensive testing infrastructure that includes unit tests, integration tests, and end-to-end tests.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        EndToEndTests["End-to-End Tests"]
        CISystem["CI System (CircleCI)"]
        NightlyTests["Nightly Tests"]
    end

    subgraph "Testing Commands"
        TestCmd["make test"]
        TestPPSCmd["make test-pps"]
        TestAuthCmd["make test-auth"]
        TestLintCmd["make lint"]
    end

    UnitTests --> TestCmd
    IntegrationTests --> TestCmd
    TestCmd --> CISystem
    TestPPSCmd --> CISystem
    TestAuthCmd --> CISystem
    TestLintCmd --> CISystem
    CISystem --> NightlyTests
```

Sources: [Makefile:224-302](). [.circleci/config.yml:190-244](). [.circleci/main.yml:90-288]().

### Test Categories

Pachyderm's tests are organized into several categories:

| Category | Description | Command |
|----------|-------------|---------|
| Unit Tests | Tests for individual components | `go test ./src/...` |
| Integration Tests | Tests across components | `make test-pps`, etc. |
| End-to-End Tests | Full system tests | `make test` |
| Linting | Code quality checks | `make lint` |

Sources: [Makefile:224-302](). [etc/testing/lint.sh:1-28]().

### Running Tests

1. **Running all tests**:
   ```bash
   make test
   ```
   This runs all the tests, including integration tests that require a running Kubernetes cluster.

2. **Running specific test categories**:
   ```bash
   make test-pps      # Tests the pipeline system
   make test-auth     # Tests the authentication system
   make test-worker   # Tests the worker component
   ```

3. **Running linters**:
   ```bash
   make lint
   ```
   This runs code linters to check for style issues and potential bugs.

Sources: [Makefile:224-302](). [etc/testing/lint.sh:1-28]().

### CI/CD Pipeline

Pachyderm uses CircleCI for continuous integration and delivery. The pipeline is defined in `.circleci/config.yml` and `.circleci/main.yml`.

The CI pipeline includes:
- Building and testing on multiple platforms
- Linting and static code analysis
- Integration testing with Kubernetes
- Artifact publishing (for releases)
- Nightly builds and tests

Sources: [.circleci/config.yml:190-244](). [.circleci/main.yml:90-288]().

## Deployment for Development

Pachyderm offers several options for deploying a development environment, with Minikube being the most common for local development.

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Minikube["Minikube Development"]
        DockerDesktop["Docker Desktop K8s"]
        GCP["GCP Development"]
        Base["Base Deployment"]
    end

    subgraph "Deployment Process"
        BuildImages["Build Images"]
        PushImages["Push Images"]
        DeployHelm["Deploy with Helm"]
        PortForward["Port Forwarding"]
        ConfigPachctl["Configure pachctl"]
    end

    Minikube --> BuildImages
    DockerDesktop --> BuildImages
    GCP --> BuildImages
    Base --> BuildImages
    
    BuildImages --> PushImages
    PushImages --> DeployHelm
    DeployHelm --> PortForward
    PortForward --> ConfigPachctl
```

Sources: [etc/reset.py:36-261](). [etc/kube/start-minikube-vm.sh:1-123](). [Makefile:149-185]().

### Local Development with Minikube

Minikube is the recommended environment for local development:

1. **Starting Minikube**:
   ```bash
   make launch-dev-vm
   ```
   This starts a Minikube VM and sets up the necessary resources.

2. **Deploying Pachyderm**:
   ```bash
   make launch-dev
   ```
   This deploys Pachyderm to the Minikube cluster.

3. **Resetting the environment**:
   ```bash
   python etc/reset.py --target minikube
   ```
   This script resets the Minikube environment and redeploys Pachyderm.

Sources: [etc/kube/start-minikube-vm.sh:1-123](). [Makefile:149-185](). [etc/reset.py:64-96]().

### Other Deployment Options

The `etc/reset.py` script supports different deployment targets:

1. **Base deployment**:
   ```bash
   python etc/reset.py --target base
   ```
   For Docker Desktop Kubernetes or other local Kubernetes setups.

2. **GCP deployment**:
   ```bash
   python etc/reset.py --target gcp
   ```
   For deploying to Google Cloud Platform.

Sources: [etc/reset.py:36-261](). [etc/reset.py:97-139](). [etc/reset.py:246-261]().

### Pushing Images to Minikube

When developing with Minikube, you need to push your Docker images to the Minikube VM:

```bash
./etc/kube/push-to-minikube.sh pachyderm/pachd:local
./etc/kube/push-to-minikube.sh pachyderm/worker:local
```

This script tunnels the Docker images into Minikube's Docker daemon.

Sources: [etc/kube/push-to-minikube.sh:1-35](). [etc/kube/start-minikube-vm.sh:80-90]().

## Contribution Workflow

The typical development workflow for contributing to Pachyderm involves several steps:

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        Fork["Fork Repository"]
        Clone["Clone Repository"]
        Branch["Create Branch"]
        Develop["Make Changes"]
        Test["Run Tests"]
        Push["Push Changes"]
        PR["Create Pull Request"]
        Review["Code Review"]
        Merge["Merge"]
    end

    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Test
    Test -->|"Failed"| Develop
    Test -->|"Passed"| Push
    Push --> PR
    PR --> Review
    Review -->|"Changes Requested"| Develop
    Review -->|"Approved"| Merge
```

### Development Lifecycle

1. **Fork and clone the repository**:
   Fork the Pachyderm repository on GitHub and clone your fork.

2. **Create a feature branch**:
   Create a new branch for your feature or bugfix.

3. **Make changes**:
   Implement your changes, following the coding style and practices.

4. **Build and test**:
   Use the build system to compile your changes and run tests:
   ```bash
   make install
   make test
   ```

5. **Push changes and create a pull request**:
   Push your changes to your fork and create a pull request on GitHub.

6. **Code review**:
   Address feedback from code reviews and make necessary changes.

7. **Merge**:
   Once approved, your changes will be merged into the main codebase.

### Best Practices

- Follow Go coding standards and Pachyderm's code style
- Write comprehensive tests for your changes
- Keep commits focused and provide clear commit messages
- Update documentation to reflect your changes
- Run linters to ensure code quality

## Release Process

Pachyderm has a structured release process for creating and publishing new versions.

```mermaid
flowchart TD
    subgraph "Release Types"
        CustomRelease["Custom Release"]
        ReleaseCandidate["Release Candidate"]
        PointRelease["Point Release"]
    end

    subgraph "Release Process"
        PrepChangelog["Prepare Changelog"]
        TagRelease["Tag Release"]
        BuildArtifacts["Build Artifacts"]
        PublishImages["Publish Docker Images"]
        PublishPachctl["Publish pachctl Binaries"]
        PublishHelm["Publish Helm Charts"]
    end

    CustomRelease --> TagRelease
    ReleaseCandidate --> TagRelease
    PointRelease --> PrepChangelog
    PrepChangelog --> TagRelease
    
    TagRelease --> BuildArtifacts
    BuildArtifacts --> PublishImages
    BuildArtifacts --> PublishPachctl
    BuildArtifacts --> PublishHelm
```

Sources: [Makefile:62-92](). [.circleci/config.yml:85-189](). [.circleci/main.yml:301-400]().

### Release Commands

The Makefile provides targets for creating different types of releases:

| Target | Description |
|--------|-------------|
| `point-release` | Creates a point release (e.g., 2.5.1) |
| `release-candidate` | Creates a release candidate (e.g., 2.6.0-rc1) |
| `custom-release` | Creates a custom release with a specified version |

Sources: [Makefile:62-75](). [.circleci/config.yml:85-130]().

### Release Process Steps

1. **Prepare the changelog**:
   For point releases, update the changelog with the changes since the last release.

2. **Create the release**:
   ```bash
   make point-release  # or release-candidate, custom-release
   ```
   This creates a git tag, builds the artifacts, and publishes them.

3. **Build and release artifacts**:
   The release process builds Docker images, pachctl binaries, and Helm charts.

4. **Publish artifacts**:
   The artifacts are published to their respective repositories:
   - Docker images to Docker Hub
   - pachctl binaries to GitHub Releases
   - Helm charts to the Helm repository

Sources: [Makefile:76-91](). [.circleci/main.yml:301-400]().

## Conclusion

This guide covers the essential aspects of the Pachyderm development process, including environment setup, building, testing, deployment, and contribution workflow. By following these guidelines, developers can efficiently contribute to the Pachyderm codebase and extend its functionality.

For more detailed information on specific components, refer to the specific wiki pages:
- [Build System](#9.1)
- [Testing](#9.2)
- [Development Environment](#9.3)

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/main.yml](.circleci/main.yml)
- [Dockerfile.go-rabbitmq-spout](Dockerfile.go-rabbitmq-spout)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [Makefile](Makefile)
- [etc/kubernetes-prometheus/manifests-all.yaml](etc/kubernetes-prometheus/manifests-all.yaml)
- [etc/testing/circle/build.sh](etc/testing/circle/build.sh)
- [etc/testing/circle/deploy_test.sh](etc/testing/circle/deploy_test.sh)
- [etc/testing/circle/helm-values.yaml](etc/testing/circle/helm-values.yaml)
- [etc/testing/circle/install.sh](etc/testing/circle/install.sh)
- [etc/testing/circle/kube_debug.sh](etc/testing/circle/kube_debug.sh)
- [etc/testing/circle/rootless_test.sh](etc/testing/circle/rootless_test.sh)
- [etc/testing/circle/start-minikube.sh](etc/testing/circle/start-minikube.sh)
- [etc/testing/circle/upload_stats.sh](etc/testing/circle/upload_stats.sh)
- [etc/testing/examples.sh](etc/testing/examples.sh)
- [etc/testing/gatekeeper.yaml](etc/testing/gatekeeper.yaml)
- [etc/testing/lint.sh](etc/testing/lint.sh)
- [examples/spouts/go-rabbitmq-spout/Dockerfile](examples/spouts/go-rabbitmq-spout/Dockerfile)
- [examples/spouts/go-rabbitmq-spout/Makefile](examples/spouts/go-rabbitmq-spout/Makefile)
- [examples/spouts/go-rabbitmq-spout/README.md](examples/spouts/go-rabbitmq-spout/README.md)
- [examples/spouts/go-rabbitmq-spout/source/go.mod](examples/spouts/go-rabbitmq-spout/source/go.mod)
- [examples/spouts/go-rabbitmq-spout/source/go.sum](examples/spouts/go-rabbitmq-spout/source/go.sum)
- [examples/spouts/go-rabbitmq-spout/source/main.go](examples/spouts/go-rabbitmq-spout/source/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [private/apt/apt.lock.json](private/apt/apt.lock.json)
- [src/auth/BUILD.bazel](src/auth/BUILD.bazel)
- [src/server/auth/server/BUILD.bazel](src/server/auth/server/BUILD.bazel)
- [src/testing/cmds/go-test-results/Dockerfile](src/testing/cmds/go-test-results/Dockerfile)

</details>



This document provides an overview of Pachyderm's build system, tools, and development workflow. It covers the build infrastructure, dependency management, and procedures for building, testing, and releasing Pachyderm components.

## Overview

Pachyderm's build system consists of several components working together to provide a standardized build process across different environments. The build system is designed to support development, testing, and release workflows with a focus on reproducibility and efficiency.

The build process relies on several key tools:

- **Make**: Primary build tool for development commands
- **Go Modules**: Dependency management for Go code
- **Bazel**: Advanced build system for hermetic builds and caching
- **Docker**: Container creation and management
- **GoReleaser**: Automated release management
- **CircleCI**: Continuous integration platform

Sources: [Makefile:1-469](), [go.mod:1-386](), [MODULE.bazel:1-30]()

## Build Architecture

```mermaid
graph TD
    A["Developer"] -->|"uses"| B["Makefile"]
    B -->|"calls"| C["build commands"]
    C -->|"compiles"| D["Go Code"]
    C -->|"generates"| E["Protocol Buffers"]
    C -->|"builds"| F["Docker Images"]
    
    B -->|"imports"| G["etc/govars.mk"]
    B -->|"defines"| H["Environment Variables"]
    
    I["CI Pipeline"] -->|"uses"| B
    I -->|"runs"| J["Tests"]
    I -->|"creates"| K["Releases"]
    
    L["Bazel"] -->|"builds"| D
    L -->|"tests"| M["Helm Charts"]
    
    N["go.mod"] -->|"defines"| O["Dependencies"]
    
    P["goreleaser"] -->|"creates"| Q["Release Artifacts"]
```

Sources: [Makefile:1-50](), [.circleci/config.yml:1-250](), [MODULE.bazel:1-20]()

## Make-based Build System

The primary interface for developers to build, test, and deploy Pachyderm is through the Makefile in the project root. The Makefile defines targets for various operations and handles the setup of the build environment.

### Key Make Targets

| Target Category | Examples | Description |
|-----------------|----------|-------------|
| Installation | `install`, `install-clean` | Build and install Pachyderm binaries |
| Documentation | `doc`, `doc-custom` | Generate documentation |
| Docker Images | `docker-build`, `docker-build-amd` | Build Docker images for different platforms |
| Development | `launch-dev`, `launch-dev-vm` | Start development environments |
| Testing | `test`, `test-pps`, `test-auth` | Run various test suites |
| Release | `release`, `custom-release` | Create official or custom releases |
| Protocol Buffers | `proto` | Generate code from protobuf definitions |
| Cloud Deployment | `google-cluster`, `amazon-cluster` | Create clusters on cloud providers |

Example of using the make system to build and install Pachyderm:

```bash
# Install pachctl binary
make install

# Build Docker images
make docker-build

# Run tests
make test
```

Sources: [Makefile:40-445]()

## Dependency Management

### Go Modules

Pachyderm uses Go modules for dependency management. The primary module files are:

- `go.mod`: Defines the module path and its dependencies
- `go.sum`: Contains the expected cryptographic hashes of the content of specific module versions

The Go version used for development is specified in the `go.mod` file (currently 1.23.1). The project manages a large number of dependencies, including infrastructure libraries for Kubernetes, etcd, AWS services, and more.

### Bazel Dependency Management

For more complex build scenarios, Pachyderm uses Bazel to manage dependencies and build targets. The Bazel configuration consists of:

- `MODULE.bazel`: Defines the Bazel module and its dependencies
- `MODULE.bazel.lock`: Lock file that captures exact versions of dependencies
- Various `BUILD.bazel` files defining build targets throughout the repository

```mermaid
graph TD
    A["MODULE.bazel"] -->|"defines"| B["Bazel Dependencies"]
    A -->|"configures"| C["Go SDK"]
    A -->|"sets up"| D["Gazelle for Go"]
    
    E["MODULE.bazel.lock"] -->|"locks"| F["Dependency Versions"]
    
    G["BUILD.bazel files"] -->|"define"| H["Build Targets"]
    
    I["Gazelle"] -->|"generates"| G
    C -->|"compiles"| J["Go Code"]
    
    K["go_deps extension"] -->|"imports from"| L["go.mod"]
```

Sources: [MODULE.bazel:1-380](), [MODULE.bazel.lock:1-98](), [src/server/auth/server/BUILD.bazel:1-15]()

## Docker Image Building

Pachyderm components are packaged as Docker images for distribution and deployment. The build system provides several targets for building and pushing these images:

### Docker Build Targets

- `docker-build`: Build main Pachyderm Docker images
- `docker-build-amd`: Build AMD64 architecture images
- `docker-build-arm`: Build ARM64 architecture images
- `docker-build-netcat`: Build utility images for testing
- `docker-build-coverage`: Build images with coverage instrumentation
- `docker-push`: Push images to the Docker registry

The Docker image building process uses GoReleaser to create reproducible builds across different platforms and architectures.

Sources: [Makefile:93-133]()

## Continuous Integration

CircleCI is used for continuous integration and includes workflows for:

1. Running tests
2. Building and packaging releases
3. Creating nightly builds
4. Publishing Helm charts
5. Performance testing

### CI Architecture

```mermaid
graph TD
    A["GitHub Push/PR"] -->|"triggers"| B["CircleCI Workflow"]
    
    B -->|"path filtering"| C["Determine Jobs"]
    
    C -->|"if core changes"| D["Core Jobs"]
    C -->|"if console changes"| E["Console Jobs"]
    C -->|"if Python SDK changes"| F["Python SDK Jobs"]
    
    D -->|"runs"| G["static-go-checks"]
    D -->|"runs"| H["integration-tests"]
    D -->|"runs"| I["helm-tests"]
    
    J["Tag Push"] -->|"triggers"| K["Release Workflow"]
    K -->|"builds"| L["Docker Images"]
    K -->|"creates"| M["Release Artifacts"]
    K -->|"publishes"| N["Helm Charts"]
    
    O["Scheduled Job"] -->|"triggers"| P["Nightly Build"]
    P -->|"creates"| Q["Nightly Tag"]
    P -->|"runs"| R["Performance Tests"]
```

The CI system uses resource classes ranging from `medium` to `2xlarge` depending on the job requirements. Tests are parallelized across multiple machines to reduce overall build time.

Sources: [.circleci/config.yml:1-252](), [.circleci/main.yml:1-400]()

## Testing Framework

Pachyderm's build system includes extensive support for running different types of tests:

### Test Categories

| Test Type | Target | Description |
|-----------|--------|-------------|
| Unit Tests | `test-libs`, `test-client` | Tests of individual libraries and client code |
| Integration Tests | `integration-tests` | Tests requiring a running Pachyderm instance |
| Component Tests | `test-auth`, `test-pps`, `test-worker` | Tests for specific Pachyderm components |
| Deployment Tests | `test-tls`, `rootless_test.sh` | Tests for deployment scenarios |
| Helm Tests | `helm-tests` | Tests for Helm chart functionality |

Tests are run inside a Minikube cluster to simulate a real deployment environment. The test framework includes utilities for:

1. Setting up test environments
2. Collecting test results and metrics
3. Generating code coverage reports
4. Debugging test failures

Sources: [Makefile:224-315](), [etc/testing/circle/install.sh:1-62](), [etc/testing/circle/kube_debug.sh:1-40]()

## Release Process

The build system handles the creation and publishing of Pachyderm releases through several make targets:

- `point-release`: Create a point release with generated changelog
- `release-candidate`: Create a release candidate
- `custom-release`: Create a custom release
- `release`: Create and publish an official release

The release process uses GoReleaser to handle packaging, versioning, and publishing tasks. The process includes:

1. Tagging the release in Git
2. Building cross-platform binaries
3. Creating Docker images for different architectures
4. Publishing artifacts to GitHub releases
5. Publishing Helm charts

Example release workflow:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant Git as Git Repository
    participant GR as GoReleaser
    participant Docker as Docker Registry
    participant GH as GitHub Releases
    participant Helm as Helm Repository
    
    Dev->>Make: make release
    Make->>Git: Tag Release Version
    Make->>GR: Run GoReleaser
    GR->>GR: Build Binaries
    GR->>GR: Create Docker Images
    GR->>Docker: Push Docker Images
    GR->>GH: Upload Release Artifacts
    Make->>Helm: Publish Helm Charts
```

Sources: [Makefile:62-92](), [.circleci/main.yml:300-400]()

## Development Workflow

The build system supports the following development workflow:

1. **Setup Environment**: Install dependencies and configure development tools
2. **Local Development**: Make changes to the codebase
3. **Building**: Use make targets to build components
4. **Testing**: Run tests to verify changes
5. **Deployment**: Deploy to a local Kubernetes cluster for testing
6. **Release**: Package changes for release

### Local Development Setup

Developers can use the following commands to set up a local development environment:

```bash
# Install dependencies
etc/testing/circle/install.sh

# Start a Minikube cluster
make launch-dev-vm

# Build and install pachctl
make install

# Deploy Pachyderm in development mode
make launch-dev

# Run tests
make test-pps
```

Sources: [Makefile:145-186](), [etc/testing/circle/install.sh:1-62](), [etc/testing/circle/build.sh:1-34]()

## Conclusion

Pachyderm's build system is a sophisticated combination of Make, Bazel, Go tools, and CI/CD pipelines designed to support development, testing, and release of the platform. The system prioritizes reproducible builds, cross-platform compatibility, and efficient testing to ensure code quality and reliability.

To get started with development, developers should familiarize themselves with the main Makefile targets and the structure of the CI pipelines. For more information on testing, refer to the [Testing](#9.2) documentation.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [etc/kubernetes-prometheus/manifests-all.yaml](etc/kubernetes-prometheus/manifests-all.yaml)
- [etc/testing/circle/build.sh](etc/testing/circle/build.sh)
- [etc/testing/circle/deploy_test.sh](etc/testing/circle/deploy_test.sh)
- [etc/testing/circle/helm-values.yaml](etc/testing/circle/helm-values.yaml)
- [etc/testing/circle/install.sh](etc/testing/circle/install.sh)
- [etc/testing/circle/kube_debug.sh](etc/testing/circle/kube_debug.sh)
- [etc/testing/circle/rootless_test.sh](etc/testing/circle/rootless_test.sh)
- [etc/testing/circle/start-minikube.sh](etc/testing/circle/start-minikube.sh)
- [etc/testing/circle/upload_stats.sh](etc/testing/circle/upload_stats.sh)
- [etc/testing/examples.sh](etc/testing/examples.sh)
- [etc/testing/gatekeeper.yaml](etc/testing/gatekeeper.yaml)
- [etc/testing/lint.sh](etc/testing/lint.sh)
- [jupyter-extension/.dockerignore](jupyter-extension/.dockerignore)
- [jupyter-extension/Dockerfile](jupyter-extension/Dockerfile)
- [jupyter-extension/jupyterlab_pachyderm/env.py](jupyter-extension/jupyterlab_pachyderm/env.py)
- [src/client/pfs.go](src/client/pfs.go)
- [src/client/pps.go](src/client/pps.go)
- [src/server/pachyderm_test.go](src/server/pachyderm_test.go)
- [src/server/pfs/cmds/cmds.go](src/server/pfs/cmds/cmds.go)
- [src/server/pfs/cmds/cmds_test.go](src/server/pfs/cmds/cmds_test.go)
- [src/server/pfs/cmds/mount_unix.go](src/server/pfs/cmds/mount_unix.go)
- [src/server/pfs/fuse/fuse.go](src/server/pfs/fuse/fuse.go)
- [src/server/pfs/fuse/fuse_test.go](src/server/pfs/fuse/fuse_test.go)
- [src/server/pfs/fuse/loopback.go](src/server/pfs/fuse/loopback.go)
- [src/server/pfs/fuse/options.go](src/server/pfs/fuse/options.go)
- [src/server/pfs/pretty/pretty.go](src/server/pfs/pretty/pretty.go)
- [src/server/pfs/server/api_server.go](src/server/pfs/server/api_server.go)
- [src/server/pfs/server/testing/server_test.go](src/server/pfs/server/testing/server_test.go)
- [src/server/pfs/server/val_server.go](src/server/pfs/server/val_server.go)
- [src/server/pps/cmds/cmds.go](src/server/pps/cmds/cmds.go)
- [src/server/pps/cmds/cmds_test.go](src/server/pps/cmds/cmds_test.go)
- [src/server/pps/pretty/pretty.go](src/server/pps/pretty/pretty.go)
- [src/server/pps/server/api_server.go](src/server/pps/server/api_server.go)

</details>



This document provides an overview of the testing infrastructure, methodologies, and practices used in the Pachyderm codebase. It covers how tests are organized, how to run different types of tests, and information for developers who need to write new tests or debug existing ones.

For information about setting up a development environment, see [Development Environment](#9.3).

## Table of Testing Categories and Infrastructure

| Category | Description | Key Files/Directories | Run Command |
|----------|-------------|----------------------|-------------|
| Integration Tests | End-to-end tests that validate system behavior | `src/server/pachyderm_test.go` | `make test-pps` |
| CLI Tests | Tests for command-line interfaces | `src/server/pfs/cmds/cmds_test.go` | `make test-cmds` |
| Auth Tests | Tests for authentication system | `src/server/auth/server/testing/` | `make test-auth` |
| Worker Tests | Tests for worker functionality | `src/server/worker/` | `make test-worker` |
| FUSE Tests | Tests for FUSE filesystem integration | `src/server/pfs/fuse/fuse_test.go` | `make test-fuse` |
| Client Tests | Tests for client library | `src/client/` | `make test-client` |

## Test Architecture and Infrastructure

The Pachyderm testing infrastructure is built around Go's standard testing package with additional utilities for setting up test environments, especially for integration tests that require a running Kubernetes cluster.

### Testing Architecture Overview

```mermaid
graph TD
    subgraph "Test Types"
        Unit["Unit Tests"]
        Integration["Integration Tests"]
        CLI["CLI Tests"]
        API["API Tests"]
        FUSE["FUSE Tests"]
    end

    subgraph "Test Infrastructure"
        Cluster["Kubernetes Cluster\nminikubetestenv.AcquireCluster()"]
        TestUtils["Test Utilities\nsrc/internal/testutil"]
        Require["Enhanced Assertions\nsrc/internal/require"]
        Random["Random Data Generation\nsrc/internal/testutil/random"]
    end

    subgraph "Test Execution"
        Makefile["Makefile Targets"]
        GoTest["Go Test Runner"]
        CI["CircleCI Integration"]
    end

    Unit --> TestUtils
    Integration --> Cluster
    Integration --> TestUtils
    CLI --> Cluster
    API --> Cluster
    FUSE --> Cluster

    Cluster --> GoTest
    TestUtils --> GoTest
    Require --> GoTest
    Random --> GoTest

    GoTest --> Makefile
    Makefile --> CI
```

Sources: [src/server/pachyderm_test.go:1-145](). [Makefile:224-252]().

### Test Environment Setup

Most integration tests in Pachyderm require a running Kubernetes cluster. The codebase provides utilities to set up and manage these test environments.

```mermaid
sequenceDiagram
    participant T as Test Function
    participant MTE as minikubetestenv
    participant K8s as Kubernetes
    participant Pachd as Pachyderm Components

    T->>MTE: AcquireCluster(t)
    MTE->>K8s: Create/Connect to Cluster
    MTE->>Pachd: Deploy Pachyderm Components
    MTE-->>T: Return Client
    
    Note over T,Pachd: Test runs with client
    
    T->>T: Test Cleanup
    T->>MTE: Release Cluster (automatic)
    MTE->>K8s: Clean up resources
```

The key component for setting up test environments is `minikubetestenv.AcquireCluster(t)`, which returns a Pachyderm client connected to a test cluster. This function handles creating or connecting to a Kubernetes cluster and deploying Pachyderm components.

Sources: [src/server/pachyderm_test.go:146-210](). [src/server/pfs/server/testing/server_test.go:161-170]().

## Running Tests

Pachyderm provides multiple Makefile targets for running different types of tests.

### Common Test Commands

```bash
# Run all tests (warning: this can take a long time)
make test

# Run PPS (Pipeline Processing System) tests only
make test-pps

# Run CLI command tests
make test-cmds

# Run authentication tests
make test-auth

# Run FUSE filesystem tests
make test-fuse

# Run worker-related tests
make test-worker
```

Some tests can be filtered further using the `RUN` variable, which is passed to Go's `-run` flag:

```bash
# Run only tests that match a certain pattern
make test-pps RUN=TestCreatePipeline
```

You can also specify a timeout for tests using the `TIMEOUT` variable (default is 3600s):

```bash
make test-pps TIMEOUT=600s
```

Sources: [Makefile:224-315](). [src/server/pachyderm_test.go:142-147]().

## Writing Tests

This section covers patterns and best practices for writing tests in Pachyderm.

### Integration Test Example

The most common type of test in Pachyderm is the integration test. Here's a simplified example of the pattern:

```go
func TestSomeFeature(t *testing.T) {
    // Skip in short mode
    if testing.Short() {
        t.Skip("Skipping integration tests in short mode")
    }
    
    // Make test parallel (optional)
    t.Parallel()
    
    // Acquire a test cluster and client
    c, _ := minikubetestenv.AcquireCluster(t)
    
    // Create unique resource names
    repoName := uuid.UniqueString("TestSomeFeature_data")
    
    // Create test resources
    require.NoError(t, c.CreateRepo(pfs.DefaultProjectName, repoName))
    
    // Perform test operations
    commit, err := c.StartCommit(pfs.DefaultProjectName, repoName, "master")
    require.NoError(t, err)
    
    // Add data
    require.NoError(t, c.PutFile(commit, "file", strings.NewReader("data")))
    
    // Finish operations
    require.NoError(t, c.FinishCommit(pfs.DefaultProjectName, repoName, "", commit.Id))
    
    // Verify results
    buffer := &bytes.Buffer{}
    require.NoError(t, c.GetFile(commit, "file", buffer))
    require.Equal(t, "data", buffer.String())
}
```

Sources: [src/server/pachyderm_test.go:142-234](). [src/server/pfs/server/testing/server_test.go:161-176]().

### CLI Test Example

Tests for CLI commands often use the `testutilpachctl` package to run `pachctl` commands:

```go
func TestCLICommand(t *testing.T) {
    if testing.Short() {
        t.Skip("Skipping integration tests in short mode")
    }
    
    c, _ := minikubetestenv.AcquireCluster(t)
    
    // Run pachctl commands and check results
    require.NoError(t, testutilpachctl.PachctlBashCmd(t, c, `
        pachctl create repo data
        pachctl put file data@master:/file <<<"This is a test"
        pachctl get file data@master:/file | match "This is a test"
    `).Run())
}
```

Sources: [src/server/pps/cmds/cmds_test.go:41-76](). [src/server/pfs/cmds/cmds_test.go:62-94]().

### Test Utilities

Pachyderm provides several utility packages to make writing tests easier:

1. **require**: Enhanced assertions for tests (`require.NoError`, `require.Equal`, etc.)
2. **testutil**: General test utilities
3. **minikubetestenv**: Utilities for managing test Kubernetes clusters
4. **uuid**: Utilities for generating unique IDs

Example usage:

```go
// Enhanced assertions
require.NoError(t, err)
require.Equal(t, expected, actual)
require.True(t, condition)

// Generate unique resource names
repoName := uuid.UniqueString("test_repo")

// Wait for an operation with timeout
require.NoErrorWithinTRetry(t, 60*time.Second, func() error {
    // Operation to retry
    return nil
})
```

Sources: [src/server/pachyderm_test.go:69-141](). [src/server/pfs/server/testing/server_test.go:77-111]().

## Debugging Tests

### Viewing Logs

To view logs from a test run:

```bash
make logs  # View logs from all pods
make follow-logs  # Follow logs in real-time
```

Some tests also have monitoring and metrics enabled:

```bash
make launch-stats  # Launch Prometheus for metrics
make launch-loki   # Launch Loki for log aggregation
```

### Common Issues and Solutions

1. **Test timeouts**: Increase the timeout using the `TIMEOUT` variable
   ```bash
   make test-pps TIMEOUT=7200s
   ```

2. **Resource constraints**: Ensure your test environment has sufficient resources

3. **Flaky tests**: Use parallelism control to reduce resource contention
   ```bash
   make test-pps PARALLELISM=1
   ```

4. **Test isolation**: Run specific tests to isolate issues
   ```bash
   make test-pps RUN=TestSpecificFeature
   ```

Sources: [Makefile:334-339](). [src/server/pachyderm_test.go:616-674]().

## CI/CD Integration

Pachyderm uses CircleCI for continuous integration testing. The configuration is in `.circleci/config.yml` and `.circleci/main.yml`.

Tests are run automatically on pull requests and commits to the main branch. The CI system runs various test categories in parallel to speed up test execution.

The `make validate-circle` command can be used to validate the CircleCI configuration:

```bash
make validate-circle
```

Sources: [Makefile:389-391](). [etc/testing/circle/install.sh:1-16]().

## Testing Best Practices

1. **Use Unique Names**: Always use `uuid.UniqueString()` to generate unique names for test resources
2. **Clean Up Resources**: Ensure tests clean up resources, especially in case of failures
3. **Make Tests Parallel When Possible**: Use `t.Parallel()` to run tests in parallel when they're independent
4. **Skip Integration Tests in Short Mode**: Use `if testing.Short() { t.Skip() }` to skip long-running tests in short mode
5. **Use Helper Functions**: Extract common test setup and teardown into helper functions
6. **Test Edge Cases**: Ensure tests cover error conditions and edge cases

Sources: [src/server/pachyderm_test.go:142-164](). [src/server/pfs/server/testing/server_test.go:161-176]().

## FUSE Testing

Pachyderm includes tests for its FUSE (Filesystem in Userspace) integration, which allows mounting a Pachyderm repo as a local filesystem.

```mermaid
graph TD
    subgraph "FUSE Testing Architecture"
        Test["Test Function"]
        Mount["FUSE Mount Function"]
        Callback["Test Callback"]
        Unmount["FUSE Unmount"]
    end

    Test -->|"Call withMount()"| Mount
    Mount -->|"Mount Repo"| FUSE["FUSE Filesystem"]
    Mount -->|"Execute in mounted context"| Callback
    Callback -->|"Read/Write Files"| FUSE
    Callback -->|"Test Completes"| Unmount
    Unmount -->|"Cleanup"| Test
```

FUSE tests follow a pattern using the `withMount` helper function, which handles mounting and unmounting repositories:

```go
func TestFUSEFeature(t *testing.T) {
    pachClient := pachd.NewTestPachd(t)
    
    // Create test data
    require.NoError(t, pachClient.CreateRepo(pfs.DefaultProjectName, "repo"))
    commit := client.NewCommit(pfs.DefaultProjectName, "repo", "master", "")
    require.NoError(t, pachClient.PutFile(commit, "file", strings.NewReader("data")))
    
    // Test with mounted filesystem
    withMount(t, pachClient, nil, func(mountPoint string) {
        // Read file from mounted filesystem
        data, err := os.ReadFile(filepath.Join(mountPoint, "repo", "file"))
        require.NoError(t, err)
        require.Equal(t, "data", string(data))
    })
}
```

Sources: [src/server/pfs/fuse/fuse_test.go:30-56](). [src/server/pfs/fuse/fuse.go:24-77]().

## Performance Testing

Pachyderm includes tests for measuring performance, particularly for large files and high-throughput workloads.

```mermaid
graph TD
    subgraph "Performance Test Workflow"
        Setup["Setup Test Environment"]
        Generate["Generate Large Test Data"]
        RunOperations["Run Operations Under Test"]
        Measure["Measure Performance Metrics"]
        Validate["Validate Results"]
    end
    
    Setup --> Generate
    Generate --> RunOperations
    RunOperations --> Measure
    Measure --> Validate
```

Example performance tests include:

1. **Large File Tests**: Testing with files of various sizes, up to multiple GB
2. **High Concurrency Tests**: Testing with many concurrent operations
3. **Pipeline Parallelism Tests**: Testing pipeline performance with different parallelism settings

Sources: [src/server/pachyderm_test.go:513-574](). [src/server/pfs/server/testing/server_test.go:161-176]().

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [etc/kube/push-to-minikube.sh](etc/kube/push-to-minikube.sh)
- [etc/kube/start-minikube-vm.sh](etc/kube/start-minikube-vm.sh)
- [etc/kubernetes-prometheus/manifests-all.yaml](etc/kubernetes-prometheus/manifests-all.yaml)
- [etc/reset.py](etc/reset.py)
- [etc/testing/circle/build.sh](etc/testing/circle/build.sh)
- [etc/testing/circle/deploy_test.sh](etc/testing/circle/deploy_test.sh)
- [etc/testing/circle/helm-values.yaml](etc/testing/circle/helm-values.yaml)
- [etc/testing/circle/install.sh](etc/testing/circle/install.sh)
- [etc/testing/circle/kube_debug.sh](etc/testing/circle/kube_debug.sh)
- [etc/testing/circle/rootless_test.sh](etc/testing/circle/rootless_test.sh)
- [etc/testing/circle/start-minikube.sh](etc/testing/circle/start-minikube.sh)
- [etc/testing/circle/upload_stats.sh](etc/testing/circle/upload_stats.sh)
- [etc/testing/examples.sh](etc/testing/examples.sh)
- [etc/testing/gatekeeper.yaml](etc/testing/gatekeeper.yaml)
- [etc/testing/lint.sh](etc/testing/lint.sh)

</details>



This document provides a comprehensive guide to setting up and using the Pachyderm development environment. It covers environment setup, development workflows, testing approaches, and troubleshooting techniques to help developers work effectively with the Pachyderm codebase.

## Prerequisites

Before setting up a Pachyderm development environment, ensure you have the following tools installed:

| Tool | Purpose |
|------|---------|
| Go | Required for building Pachyderm components (version specified in `go.mod`) |
| Docker | For building and running container images |
| Kubernetes | For local deployment (Minikube recommended) |
| kubectl | For interacting with Kubernetes clusters |
| Helm | For deploying Pachyderm using Helm charts |
| Make | Used for build automation and scripting |
| Python 3 | Required for various automation scripts |
| jq | Used for JSON processing in scripts |
| Git | Source code management |
| Bazel | Used for protobuf generation |

## Development Environment Components

The Pachyderm development environment consists of several key components that work together to provide a functional system for development and testing.

```mermaid
graph TD
    Dev["Developer"] -->|"Uses"| Tools["Development Tools"]
    Tools -->|"Build CLI"| MakeInstall["make install"]
    Tools -->|"Build Images"| DockerBuild["make docker-build"]
    Tools -->|"Deploy"| K8s["Kubernetes Cluster"]
    Tools -->|"Test"| TestCommands["make test-*"]
    
    MakeInstall -->|"Produces"| Pachctl["pachctl CLI"]
    DockerBuild -->|"Produces"| Images["Docker Images\npachd:local\nworker:local"]
    
    K8s -->|"Hosts"| Components["Pachyderm Components"]
    Components --> PachdPod["pachd Pod"]
    Components --> EtcdPod["etcd Pod"]
    Components --> PostgresPod["PostgreSQL Pod"]
    Components --> MinioObj["MinIO Pod\n(Object Storage)"]
```

Sources: [Makefile:39-45](), [etc/reset.py:51-61](), [etc/kube/start-minikube-vm.sh:14-23]()

## Setting Up Your Development Environment

Pachyderm supports multiple development environment configurations to suit different needs.

```mermaid
graph TD
    DevEnv["Development Environment Options"] -->|"Local"| Local["Local Kubernetes"]
    DevEnv -->|"Cloud"| Cloud["Cloud Kubernetes"]
    
    Local -->|"Option 1"| Minikube["Minikube\nmake launch-dev-vm"]
    Local -->|"Option 2"| Docker["Docker Desktop\npython etc/reset.py --target base"]
    
    Cloud -->|"Option 1"| GCP["Google Cloud Platform\npython etc/reset.py --target gcp:cluster-name"]
    Cloud -->|"Option 2"| AWS["Amazon Web Services\nmake amazon-cluster"]
    Cloud -->|"Option 3"| Azure["Microsoft Azure\nmake microsoft-cluster"]
```

Sources: [etc/reset.py:96-139](), [Makefile:149-175](), [Makefile:340-362](), [Makefile:355-382]()

### Local Development with Minikube

Minikube provides a lightweight Kubernetes environment on your local machine and is the recommended approach for most development tasks.

1. **Start a Minikube VM**:

   ```bash
   ./etc/kube/start-minikube-vm.sh --cpus=4 --memory=8192
   ```

   This script:
   - Starts Minikube with the specified resources
   - Builds or pulls required Pachyderm images
   - Pushes images to Minikube's Docker daemon
   - Sets up a kubectl context for the cluster

2. **Alternative: Manual Setup**:

   ```bash
   # Start Minikube
   minikube start --cpus=4 --memory=8192
   
   # Build Pachyderm components
   make install
   make docker-build
   
   # Push images to Minikube
   ./etc/kube/push-to-minikube.sh pachyderm/pachd:local
   ./etc/kube/push-to-minikube.sh pachyderm/worker:local
   
   # Deploy Pachyderm
   make launch-dev
   ```

Sources: [etc/kube/start-minikube-vm.sh:27-100](), [Makefile:149-175]()

### Using the Reset Script

The `etc/reset.py` script provides an automated way to reset a Pachyderm cluster and deploy a fresh instance with a single command:

```bash
python etc/reset.py [--target TARGET]
```

Where `TARGET` can be:
- Omitted (auto-detect based on current kubectl context)
- `minikube` (explicitly use Minikube)
- `base` (use Docker Desktop or other local Kubernetes)
- `gcp:CLUSTER_NAME` (use Google Cloud Platform with the specified cluster)

The script handles:
1. Building Pachyderm components
2. Cleaning up any existing deployment
3. Deploying a fresh Pachyderm instance

Sources: [etc/reset.py:141-264](), [etc/reset.py:207-253]()

## Development Workflow

The typical development workflow when working with Pachyderm involves several iterative steps:

```mermaid
graph TD
    Code["1. Modify Code"] --> Build["2. Build Components\nmake install\nmake docker-build"]
    Build --> Push["3. Push to Kubernetes\netc/kube/push-to-minikube.sh"]
    Push --> Deploy["4. Deploy\nmake launch-dev or etc/reset.py"]
    Deploy --> Test["5. Test\nmake test-*"]
    Test --> Code
    
    Deploy -->|"Troubleshooting"| Logs["View Logs\nmake logs\nmake follow-logs"]
    Deploy -->|"Monitoring"| Stats["Enable Metrics\nmake launch-stats"]
```

Sources: [Makefile:40-43](), [Makefile:93-94](), [etc/kube/push-to-minikube.sh:1-27](), [Makefile:166-176](), [Makefile:334-338]()

### Building Components

After making code changes, you'll need to rebuild the affected components:

1. **For changes to pachctl (CLI)**:
   ```bash
   make install
   ```

2. **For changes to pachd or worker**:
   ```bash
   make docker-build
   ```

3. **For protocol buffer definitions**:
   ```bash
   make proto
   ```

Sources: [Makefile:40-48](), [Makefile:93-100](), [Makefile:220-222]()

### Pushing Images to Kubernetes

After building Docker images, push them to your Kubernetes environment:

```bash
./etc/kube/push-to-minikube.sh pachyderm/pachd:local
./etc/kube/push-to-minikube.sh pachyderm/worker:local
```

This step is only needed for Minikube. When using Docker Desktop, the images are automatically available to the Kubernetes cluster.

Sources: [etc/kube/push-to-minikube.sh:1-27]()

### Deploying Pachyderm

Deploy Pachyderm to your Kubernetes cluster:

```bash
# Clean up existing deployment
make clean-launch

# Deploy with development configuration (MinIO for storage)
make launch-dev
```

Or use the reset script for a clean deployment:

```bash
python etc/reset.py
```

Sources: [Makefile:166-176](), [Makefile:206-219](), [etc/reset.py:141-264]()

### Working with Logs

View logs to debug issues:

```bash
# View logs once
make logs

# Stream logs continuously
make follow-logs
```

Sources: [Makefile:334-338]()

## Testing

Pachyderm has extensive test suites that run against a real Kubernetes cluster.

### Running Tests

```bash
# Run all tests
make test

# Run specific test suites
make test-pps          # Pipeline system tests
make test-cmds         # CLI command tests
make test-auth         # Authentication tests
make test-worker       # Worker tests
make test-enterprise   # Enterprise feature tests
make test-transaction  # Transaction tests

# Run a specific test
make test-pps TESTFLAGS="-run=TestPipeline"
```

Sources: [Makefile:224-252](), [Makefile:258-262](), [Makefile:287-302]()

### CI/CD Infrastructure

Pachyderm uses CircleCI for continuous integration. The CI scripts in `etc/testing/circle/` automate:

1. Environment setup (`install.sh`)
2. Building components (`build.sh`)
3. Starting Minikube (`start-minikube.sh`)
4. Running tests (`deploy_test.sh`)
5. Collecting and reporting test results (`upload_stats.sh`)

When tests fail, the `kube_debug.sh` script dumps comprehensive debug information to help diagnose issues.

Sources: [etc/testing/circle/install.sh:1-61](), [etc/testing/circle/build.sh:1-34](), [etc/testing/circle/start-minikube.sh:1-38](), [etc/testing/circle/deploy_test.sh:1-40](), [etc/testing/circle/kube_debug.sh:1-62]()

## Advanced Configurations

### Enterprise Features

Deploy Pachyderm with enterprise features enabled:

```bash
make launch-enterprise
```

Deploy with Determined.AI integration:

```bash
make launch-dev-determined ENT_ACT_CODE=your-license-key
```

Sources: [Makefile:183-196]()

### Monitoring and Observability

Enable Prometheus for metrics collection:

```bash
make launch-stats
```

Deploy Loki for advanced log aggregation:

```bash
make launch-loki
```

Sources: [Makefile:321-332]()

### Cloud Provider Deployments

#### Google Cloud Platform

```bash
# Create a GKE cluster
CLUSTER_NAME=my-cluster CLUSTER_MACHINE_TYPE=n1-standard-4 CLUSTER_SIZE=3 make google-cluster

# Deploy Pachyderm
python etc/reset.py --target gcp:my-cluster

# Clean up
make clean-google-cluster
```

#### Amazon Web Services

```bash
# Create AWS resources
AWS_REGION=us-west-2 AWS_AVAILABILITY_ZONE=us-west-2a STORAGE_SIZE=100 BUCKET_NAME=my-bucket make amazon-cluster

# Clean up
make amazon-clean
```

#### Microsoft Azure

```bash
# Create Azure resources
AZURE_RESOURCE_GROUP=my-group AZURE_LOCATION=westus AZURE_STORAGE_NAME=mystorage make microsoft-cluster

# Clean up
make clean-microsoft-cluster
```

Sources: [Makefile:340-382]()

## Troubleshooting

When encountering issues with your development environment:

1. **Check Pod Status**:
   ```bash
   kubectl get pods
   ```

2. **View Detailed Pod Information**:
   ```bash
   kubectl describe pod <pod-name>
   ```

3. **Inspect Logs**:
   ```bash
   make follow-logs
   ```

4. **Dump Comprehensive Debug Info**:
   ```bash
   ./etc/testing/circle/kube_debug.sh
   ```

5. **Reset Your Environment**:
   ```bash
   python etc/reset.py
   ```

Sources: [etc/testing/circle/kube_debug.sh:1-62](), [etc/reset.py:141-264]()

## Code Quality Tools

Maintain code quality using the provided tools:

```bash
# Run linters
make lint

# Check documentation spelling
make spellcheck

# Validate CircleCI configuration
make validate-circle
```

Sources: [Makefile:383-387](), [Makefile:386-387](), [Makefile:389-391]()