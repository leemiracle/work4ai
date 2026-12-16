<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.github/actions/bump-builder-version/action.yaml](.github/actions/bump-builder-version/action.yaml)
- [.github/workflows/code-checker.yaml](.github/workflows/code-checker.yaml)
- [.github/workflows/main.yaml](.github/workflows/main.yaml)
- [.github/workflows/publish-builder.yaml](.github/workflows/publish-builder.yaml)
- [.github/workflows/publish-gpu-builder.yaml](.github/workflows/publish-gpu-builder.yaml)
- [.github/workflows/publish-test-images.yaml](.github/workflows/publish-test-images.yaml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [build/README.md](build/README.md)
- [build/docker/heaptrack/Dockerfile](build/docker/heaptrack/Dockerfile)
- [client/go.mod](client/go.mod)
- [client/go.sum](client/go.sum)
- [client/milvusclient/mock_milvus_server_test.go](client/milvusclient/mock_milvus_server_test.go)
- [cmd/asan/asan_leak_check.go](cmd/asan/asan_leak_check.go)
- [cmd/asan/asan_leak_nocheck.go](cmd/asan/asan_leak_nocheck.go)
- [cmd/main.go](cmd/main.go)
- [cmd/milvus/milvus.go](cmd/milvus/milvus.go)
- [cmd/milvus/run.go](cmd/milvus/run.go)
- [cmd/milvus/util.go](cmd/milvus/util.go)
- [cmd/roles/roles.go](cmd/roles/roles.go)
- [cmd/roles/roles_test.go](cmd/roles/roles_test.go)
- [configs/pgo/default.pgo](configs/pgo/default.pgo)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/core/CMakeLists.txt](internal/core/CMakeLists.txt)
- [internal/core/cmake/BuildUtils.cmake](internal/core/cmake/BuildUtils.cmake)
- [internal/core/conanfile.py](internal/core/conanfile.py)
- [internal/core/src/CMakeLists.txt](internal/core/src/CMakeLists.txt)
- [internal/core/src/common/CMakeLists.txt](internal/core/src/common/CMakeLists.txt)
- [internal/core/src/segcore/CMakeLists.txt](internal/core/src/segcore/CMakeLists.txt)
- [internal/core/src/segcore/vector_index_c.cpp](internal/core/src/segcore/vector_index_c.cpp)
- [internal/core/src/storage/CMakeLists.txt](internal/core/src/storage/CMakeLists.txt)
- [internal/core/thirdparty/CMakeLists.txt](internal/core/thirdparty/CMakeLists.txt)
- [internal/distributed/proxy/service.go](internal/distributed/proxy/service.go)
- [internal/mocks/mock_proxy.go](internal/mocks/mock_proxy.go)
- [internal/util/streamingutil/env.go](internal/util/streamingutil/env.go)
- [internal/util/streamingutil/test_env.go](internal/util/streamingutil/test_env.go)
- [pkg/common/version.go](pkg/common/version.go)
- [pkg/go.mod](pkg/go.mod)
- [pkg/go.sum](pkg/go.sum)
- [scripts/3rdparty_build.sh](scripts/3rdparty_build.sh)
- [scripts/README.md](scripts/README.md)
- [scripts/core_build.sh](scripts/core_build.sh)
- [scripts/install_deps.sh](scripts/install_deps.sh)
- [scripts/install_deps_msys.sh](scripts/install_deps_msys.sh)
- [scripts/run_cpp_codecov.sh](scripts/run_cpp_codecov.sh)
- [scripts/start_cluster.sh](scripts/start_cluster.sh)
- [scripts/start_standalone.sh](scripts/start_standalone.sh)
- [scripts/stop.sh](scripts/stop.sh)
- [tests/go_client/go.mod](tests/go_client/go.mod)
- [tests/go_client/go.sum](tests/go_client/go.sum)

</details>



This document provides a high-level introduction to the Milvus vector database system, covering its architecture, core concepts, technology stack, and repository layout. It serves as the primary entry point for understanding the codebase and navigating its subcomponents.

For detailed information, see the following child pages:
- System architecture details: [System Architecture](#1.1)
- Fundamental concepts and definitions: [Key Concepts](#1.2)
- External systems and libraries: [Dependencies and Integration](#1.3)
- Repository directory structure and bootstrap flows: [Repository Layout and Entry Points](#1.4)

## What is Milvus

Milvus is a high-performance vector database built for scale, powering AI applications by efficiently organizing and searching vast amounts of unstructured data [README.md:18-20](). Written in Go for distributed service orchestration and C++ for compute engines, it implements hardware acceleration for CPU and GPU to achieve optimal vector search throughput [README.md:22-22]().

Milvus supports a fully distributed, Kubernetes-native architecture where compute and storage are completely disaggregated [README.md:22-85](). It also supports standalone deployment modes and **Milvus Lite** for embedded Python usage via `pymilvus` [README.md:22-22]().

Sources: [README.md:18-36](), [README_CN.md:15-18]()

## 1.1 System Architecture

Milvus separates compute nodes from storage infrastructure, enabling independent horizontal scaling for read-heavy query workloads and write-heavy data ingestion workloads [README.md:85-85](). Coordinators manage metadata and global cluster state, while worker nodes handle data ingestion, persistence, and query execution. Under consolidation patterns, coordinator roles such as `RootCoord`, `DataCoord`, `QueryCoord`, and `StreamingCoord` can be unified under `MixCoord` [cmd/roles/roles.go:174-180]().

Title: System Architecture and Component Data Flow
```mermaid
graph TB
    subgraph "API_Layer"
        Proxy["grpcproxy.Server<br/>internal/distributed/proxy/service.go"]
        Handlers["httpserver.NewHandlers<br/>internal/distributed/proxy/httpserver"]
    end
    
    subgraph "Coordinator_Layer"
        MixCoord["mixcoord.MixCoord<br/>internal/distributed/mixcoord"]
        StreamingCoord["streaming.StreamingCoord<br/>internal/distributed/streaming"]
    end
    
    subgraph "Worker_Layer"
        QueryNode["querynodev2.QueryNode<br/>internal/querynodev2"]
        DataNode["datanode.DataNode<br/>internal/datanode"]
        StreamingNode["streamingnode.StreamingNode<br/>internal/distributed/streamingnode"]
    end
    
    subgraph "Storage_Infrastructure"
        Etcd["etcd.Client<br/>go.etcd.io/etcd/client/v3"]
        ObjectStore["minio.Client<br/>github.com/minio/minio-go/v7"]
        MQ["MessageQueue<br/>pkg/v3/mq"]
    end
    
    subgraph "Core_Engine"
        Segcore["Segcore<br/>internal/core/src/segcore"]
        Knowhere["Knowhere<br/>Vector Index Library"]
    end
    
    Proxy -->|"grpcproxy.Server.Start"| MixCoord
    Proxy -->|"streaming.Client"| StreamingNode
    Proxy -->|"Search"| QueryNode
    
    MixCoord --> Etcd
    StreamingCoord --> MQ
    
    QueryNode -->|"storage.LoadSegment"| ObjectStore
    QueryNode -->|"segcore::Segcore"| Segcore
    Segcore --> Knowhere
    
    DataNode -->|"storage.SyncManager"| ObjectStore
    DataNode -->|"Subscribe"| MQ
```

For detailed component interactions, see [System Architecture](#1.1).

Sources: [internal/distributed/proxy/service.go:92-113](), [cmd/roles/roles.go:172-190]()

## 1.2 Key Concepts

Milvus models unstructured data around several foundational entities:
- **Collections**: Equivalent to database tables, grouping entities with a defined schema [README.md:55-61]().
- **Partitions**: Subsets of collections used for data isolation or scoped search.
- **Segments**: Immutable data chunks created by DataNodes from DML streams, categorized into growing, sealed, and L0 delete segments.
- **Indexes**: Specialized data structures (such as HNSW, IVF, DiskANN) built via **Knowhere** to accelerate vector similarity searches [README.md:88-89]().
- **Snapshots & External Tables**: Point-in-time collection backups and integrations with external storage formats like Parquet, Iceberg, and Delta Lake.

For detailed definitions and code pointers, see [Key Concepts](#1.2).

Sources: [README.md:55-82](), [README_CN.md:44-48]()

## 1.3 Dependencies and Integration

Milvus relies on a robust set of open-source infrastructure components and Go modules, managed across root `go.mod` [go.mod:1-51]() and `pkg/go.mod` [pkg/go.mod:1-67]().

| Dependency Category | Technology / Library | Code Pointer |
|---------------------|----------------------|--------------|
| **Metadata & KV** | etcd | [go.mod:36-37]() |
| **Object Storage** | MinIO, AWS S3, Azure Blob, GCS | [go.mod:6-22](), [pkg/go.mod:6-9]() |
| **Message Streaming** | Pulsar, Kafka, RocksMQ, Woodpecker | [go.mod:58](), [pkg/go.mod:12](), [pkg/go.mod:39]() |
| **Indexing & Text** | Knowhere, Tantivy (Rust), C++ Segcore | [internal/core/conanfile.py:11-43]() |

For dependency setup and module structures, see [Dependencies and Integration](#1.3).

Sources: [go.mod:1-85](), [pkg/go.mod:1-67](), [internal/core/conanfile.py:1-43]()

## 1.4 Repository Layout and Entry Points

The Milvus repository is organized into distinct functional directories:
- `cmd/`: Component binary entry points (`cmd/milvus`, `cmd/roles`) and migration tooling [cmd/roles/roles.go:172-190]().
- `internal/`: Core microservice implementations (proxy, querynode, datanode, mixcoord).
- `pkg/`: Shared utilities, configuration schemas (`paramtable`), metrics, and messaging wrappers (`pkg/v3/util/paramtable`) [pkg/go.mod:1-67]().
- `client/`: Native Go SDK implementation under `client/` [go.mod:102-102]().
- `tests/`: Integration, E2E, and chaos testing suites [.github/workflows/main.yaml:14]().
- `docs/`: Design documents, RFCs, and agent guides.
- `scripts/`: Build scripts, dependency installers (`install_deps.sh`), and startup helpers [Makefile:136-137]().
- `deployments/`: Docker compose and Kubernetes deployment templates [.github/workflows/main.yaml:17]().

Title: Component Bootstrap and Role Initialization Flow
```mermaid
graph TB
    subgraph "Entry_Point_Layer"
        Main["cmd/main.go<br/>Main Binary"]
        Roles["roles.MilvusRoles<br/>cmd/roles/roles.go"]
    end
    
    subgraph "Initialization_Layer"
        ParamInit["paramtable.Init<br/>pkg/v3/util/paramtable"]
        DependencyFactory["dependency.NewFactory<br/>internal/util/dependency"]
    end
    
    subgraph "Service_Instantiation"
        ProxyServer["grpcproxy.NewServer<br/>internal/distributed/proxy/service.go"]
        QueryNodeServer["querynodev2.NewQueryNode<br/>internal/querynodev2"]
        DataNodeServer["datanode.NewDataNode<br/>internal/datanode"]
    end
    
    Main --> Roles
    Roles --> ParamInit
    Roles --> DependencyFactory
    DependencyFactory --> ProxyServer
    DependencyFactory --> QueryNodeServer
    DependencyFactory --> DataNodeServer
```

For detailed directory mapping and component startup sequences, see [Repository Layout and Entry Points](#1.4).

Sources: [cmd/roles/roles.go:172-190](), [Makefile:120-135](), [.github/workflows/main.yaml:8-38]()

---

