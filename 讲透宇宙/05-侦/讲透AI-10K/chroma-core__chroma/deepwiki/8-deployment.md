<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 8 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Tiltfile](Tiltfile)
- [bin/docker_entrypoint.sh](bin/docker_entrypoint.sh)
- [chromadb/__init__.py](chromadb/__init__.py)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [clients/python/integration-test.sh](clients/python/integration-test.sh)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)
- [docker-compose.server.example.yml](docker-compose.server.example.yml)
- [docker-compose.test-auth.yml](docker-compose.test-auth.yml)
- [docker-compose.test.yml](docker-compose.test.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/advanced/hadrware-optimized-image.md](examples/advanced/hadrware-optimized-image.md)
- [go/Dockerfile](go/Dockerfile)
- [go/Dockerfile.migration](go/Dockerfile.migration)
- [k8s/distributed-chroma/Chart.yaml](k8s/distributed-chroma/Chart.yaml)
- [k8s/distributed-chroma/templates/compaction-service.yaml](k8s/distributed-chroma/templates/compaction-service.yaml)
- [k8s/distributed-chroma/templates/foundation-service.yaml](k8s/distributed-chroma/templates/foundation-service.yaml)
- [k8s/distributed-chroma/templates/garbage-collector.yaml](k8s/distributed-chroma/templates/garbage-collector.yaml)
- [k8s/distributed-chroma/templates/query-service.yaml](k8s/distributed-chroma/templates/query-service.yaml)
- [k8s/distributed-chroma/templates/rust-log-service.yaml](k8s/distributed-chroma/templates/rust-log-service.yaml)
- [k8s/distributed-chroma/templates/rust-sysdb-migration.yaml](k8s/distributed-chroma/templates/rust-sysdb-migration.yaml)
- [k8s/distributed-chroma/templates/sysdb-migration.yaml](k8s/distributed-chroma/templates/sysdb-migration.yaml)
- [k8s/distributed-chroma/templates/sysdb-service.yaml](k8s/distributed-chroma/templates/sysdb-service.yaml)
- [k8s/distributed-chroma/values.dev.yaml](k8s/distributed-chroma/values.dev.yaml)
- [k8s/distributed-chroma/values.yaml](k8s/distributed-chroma/values.yaml)
- [k8s/distributed-chroma/values2.dev.yaml](k8s/distributed-chroma/values2.dev.yaml)
- [k8s/distributed-chroma/values2.yaml](k8s/distributed-chroma/values2.yaml)
- [rust/wal3/tests/s3_82_copy_comprehensive.rs](rust/wal3/tests/s3_82_copy_comprehensive.rs)

</details>



ChromaDB supports multiple deployment modes ranging from single-process embedded execution to distributed Kubernetes clusters. This page provides an overview of deployment options and their technical characteristics. For configuration details, see [Configuration System](#8.1). For specific deployment modes, see [Embedded Mode Deployment](#8.2), [Single-Node Server Deployment](#8.3), [Kubernetes Distributed Deployment](#8.4), [Cloud Provider Deployments](#8.5), and [Local Development with Tilt](#8.6).

The deployment architecture is determined by the `Settings` object configuration, which selects component implementations and connection parameters. Client factory functions in [chromadb/__init__.py:172-411]() provide convenient constructors for common deployment patterns.

## Deployment Modes Overview

ChromaDB provides four primary deployment modes, each implemented through specific client factory functions and `Settings` configurations:

### Deployment Mode Mapping

```mermaid
graph TB
    subgraph "Client Constructors"
        EphemeralClient["EphemeralClient()<br/>chromadb/__init__.py:172-198"]
        PersistentClient["PersistentClient()<br/>chromadb/__init__.py:201-230"]
        RustClient["RustClient()<br/>chromadb/__init__.py:233-261"]
        HttpClient["HttpClient()<br/>chromadb/__init__.py:264-312"]
        AsyncHttpClient["AsyncHttpClient()<br/>chromadb/__init__.py:315-365"]
        CloudClient["CloudClient()<br/>chromadb/__init__.py:368-411"]
    end
    
    subgraph "API Implementations"
        RustAPI["chromadb.api.rust.RustBindingsAPI"]
        FastAPI["chromadb.api.fastapi.FastAPI"]
        AsyncFastAPI["chromadb.api.async_fastapi.AsyncFastAPI"]
    end
    
    subgraph "Storage Backends"
        InMemory["In-Memory<br/>is_persistent=False"]
        LocalFiles["Local Files<br/>persist_directory"]
        RemoteHTTP["Remote HTTP<br/>chroma_server_host"]
    end
    
    EphemeralClient -->|"chroma_api_impl"| RustAPI
    PersistentClient -->|"chroma_api_impl"| RustAPI
    RustClient -->|"chroma_api_impl"| RustAPI
    HttpClient -->|"chroma_api_impl"| FastAPI
    AsyncHttpClient -->|"chroma_api_impl"| AsyncFastAPI
    CloudClient -->|"chroma_api_impl"| FastAPI
    
    RustAPI --> InMemory
    RustAPI --> LocalFiles
    FastAPI --> RemoteHTTP
    AsyncFastAPI --> RemoteHTTP
```

**Sources:** [chromadb/__init__.py:172-411]()

## Client Factory Functions

Client factory functions in [chromadb/__init__.py]() set specific `Settings` parameters to configure deployment modes. All functions accept `tenant` and `database` parameters for multi-tenancy support.

| Factory Function | `chroma_api_impl` Setting | Key Settings | See Page |
|------------------|---------------------------|--------------|----------|
| `EphemeralClient()` | `chromadb.api.rust.RustBindingsAPI` | `is_persistent=False` | [Embedded Mode Deployment](#8.2) |
| `PersistentClient(path)` | `chromadb.api.rust.RustBindingsAPI` | `is_persistent=True`<br/>`persist_directory=path` | [Embedded Mode Deployment](#8.2) |
| `RustClient(path)` | `chromadb.api.rust.RustBindingsAPI` | `is_persistent=(path != None)`<br/>`persist_directory=path` | [Embedded Mode Deployment](#8.2) |
| `HttpClient(host, port)` | `chromadb.api.fastapi.FastAPI` | `chroma_server_host=host`<br/>`chroma_server_http_port=port` | [Single-Node Server Deployment](#8.3) or [Kubernetes Distributed Deployment](#8.4) |
| `AsyncHttpClient(host, port)` | `chromadb.api.async_fastapi.AsyncFastAPI` | `chroma_server_host=host`<br/>`chroma_server_http_port=port` | [Single-Node Server Deployment](#8.3) or [Kubernetes Distributed Deployment](#8.4) |
| `CloudClient(api_key)` | `chromadb.api.fastapi.FastAPI` | `chroma_server_host="api.trychroma.com"`<br/>`chroma_client_auth_provider=...` | [Cloud Provider Deployments](#8.5) |

**Sources:** [chromadb/__init__.py:172-411]()

## Deployment Architecture Components

### Core Service Images

Distributed deployment modes use Docker images built from multi-stage Dockerfiles. The `Tiltfile` orchestrates local Kubernetes development by mapping service names to build targets:

| Service Image | Source | Build Target | Port |
|---------------|--------|--------------|------|
| `rust-frontend-service` | [rust/Dockerfile]() | `cli` | 8000 |
| `rust-log-service` | [rust/Dockerfile]() | `log_service` | 50051 |
| `query-service` | [rust/Dockerfile]() | `query_service` | 50051 |
| `compaction-service` | [rust/Dockerfile]() | `compaction_service` | 50051 |
| `garbage-collector` | [rust/Dockerfile]() | `garbage_collector` | 50055 |
| `sysdb` | [go/Dockerfile]() | `sysdb` | 50051 |
| `sysdb-migration` | [go/Dockerfile.migration]() | `sysdb-migration` | - |
| `work-queue-service` | [rust/Dockerfile]() | `work_queue_service` | 50051 |
| `fn-consumer` | [rust/Dockerfile]() | `fn_consumer` | 50051 |
| `rust-sysdb-service` | [rust/Dockerfile]() | `sysdb_service` | 50051 |

**Sources:** [Tiltfile:27-197](), [k8s/distributed-chroma/values.yaml:4-143]()

## Kubernetes Distributed Deployment

The [distributed-chroma Helm chart](k8s/distributed-chroma/) orchestrates a full distributed ChromaDB cluster. For details, see [Kubernetes Distributed Deployment](#8.4).

### Helm Chart Structure

The chart deploys several core services with coordinated configuration defined in [k8s/distributed-chroma/values.yaml]():

| Service | Kubernetes Type | Template File | Purpose |
|---------|----------------|---------------|---------|
| `rustFrontendService` | Deployment | [k8s/distributed-chroma/templates/rust-frontend-service.yaml]() | HTTP API gateway (port 8000) |
| `sysdb` | Deployment | [k8s/distributed-chroma/templates/sysdb-service.yaml]() | Metadata management (PostgreSQL) |
| `rustLogService` | StatefulSet | [k8s/distributed-chroma/templates/rust-log-service.yaml]() | Write-ahead log (WAL3) |
| `queryService` | StatefulSet | [k8s/distributed-chroma/templates/query-service.yaml]() | Vector search execution |
| `compactionService` | StatefulSet | [k8s/distributed-chroma/templates/compaction-service.yaml]() | Background compaction |
| `garbageCollector` | StatefulSet | [k8s/distributed-chroma/templates/garbage-collector.yaml]() | Cleanup deleted data |
| `sysdbMigration` | Job | [k8s/distributed-chroma/templates/sysdb-migration.yaml]() | Database schema migration |
| `workQueueService` | Deployment | [k8s/distributed-chroma/templates/work-queue-service.yaml]() | Manages asynchronous tasks |
| `fnConsumer` | Deployment | [k8s/distributed-chroma/templates/fn-consumer.yaml]() | Consumes and executes attached functions |
| `rustSysdbService` | Deployment | [k8s/distributed-chroma/templates/sysdb-service.yaml]() | Rust-native SysDB implementation |

**Sources:** [k8s/distributed-chroma/Chart.yaml:15-17](), [k8s/distributed-chroma/values.yaml:1-143]()

### Service Interaction and Discovery

```mermaid
graph TB
    subgraph "Frontend Layer"
        RFE["rust-frontend-service<br/>(target: cli)"]
    end
    
    subgraph "Control Plane"
        SYSDB["sysdb<br/>(go/Dockerfile)"]
        SYSDB_MIG["sysdb-migration<br/>(go/Dockerfile.migration)"]
        RUST_SYSDB["rust-sysdb-service<br/>(target: sysdb_service)"]
    end
    
    subgraph "Data Plane (StatefulSets)"
        LOG["rust-log-service<br/>(target: log_service)"]
        QUERY["query-service<br/>(target: query_service)"]
        COMPACT["compaction-service<br/>(target: compaction_service)"]
        GC["garbage-collector<br/>(target: garbage_collector)"]
        WQ["work-queue-service<br/>(target: work_queue_service)"]
        FNC["fn-consumer<br/>(target: fn_consumer)"]
    end
    
    RFE --> SYSDB
    RFE --> LOG
    RFE --> QUERY
    LOG --> SYSDB
    QUERY --> SYSDB
    COMPACT --> LOG
    COMPACT --> SYSDB
    GC --> SYSDB
    WQ --> SYSDB
    FNC --> WQ
    FNC --> SYSDB
    RFE --> RUST_SYSDB
    LOG --> RUST_SYSDB
    QUERY --> RUST_SYSDB
    COMPACT --> RUST_SYSDB
    GC --> RUST_SYSDB
    WQ --> RUST_SYSDB
    FNC --> RUST_SYSDB
```

**Sources:** [Tiltfile:27-197](), [k8s/distributed-chroma/values.yaml:4-143]()

## Cloud Provider Deployments

ChromaDB provides Infrastructure as Code (IaC) templates for single-node VM deployments on AWS, GCP, and Azure. For details, see [Cloud Provider Deployments](#8.5).

### IaC Templates

| Provider | IaC Tool | Template File | Instance Type |
|----------|----------|---------------|---------------|
| AWS | CloudFormation | [deployments/aws/chroma.cf.json]() | t3.small |
| GCP | Terraform | [deployments/gcp/main.tf]() | e2-small |
| Azure | Terraform | [deployments/azure/main.tf]() | Standard_B1s |

**Sources:** [deployments/aws/chroma.cf.json:11-15](), [deployments/gcp/main.tf:19-22](), [deployments/azure/main.tf:14-16]()

### VM Initialization Process

All cloud templates execute similar startup scripts to pull the [docker-compose.yml]() and start the service:

```mermaid
graph TB
    subgraph "VM Startup Sequence"
        InstallDocker["Install Docker & Compose"]
        DownloadConfig["Download docker-compose.yml<br/>from S3 public bucket"]
        SetEnv["Generate .env<br/>(OTEL, Version)"]
        DockerUp["docker-compose up -d"]
    end
    
    InstallDocker --> DownloadConfig
    DownloadConfig --> SetEnv
    SetEnv --> DockerUp
```

**Sources:** [deployments/aws/chroma.cf.json:72-99](), [deployments/gcp/main.tf:102-127](), [deployments/azure/main.tf:178-204]()

## Local Development with Tilt

For developers working on the distributed architecture, a [Tiltfile]() is provided to automate the build and deployment to a local Kubernetes cluster (e.g., Kind or Minikube). For details, see [Local Development with Tilt](#8.6).

**Sources:** [Tiltfile:1-223]()

---

