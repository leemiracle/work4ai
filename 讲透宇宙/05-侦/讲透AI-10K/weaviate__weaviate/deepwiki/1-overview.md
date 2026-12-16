<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/create_issue.yml](.github/ISSUE_TEMPLATE/create_issue.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [deprecations/data.go](deprecations/data.go)
- [deprecations/deprecations.yml](deprecations/deprecations.yml)
- [deprecations/gen.go](deprecations/gen.go)
- [docker-compose/Readme.md](docker-compose/Readme.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [test/acceptance_with_go_client/go.mod](test/acceptance_with_go_client/go.mod)
- [test/acceptance_with_go_client/go.sum](test/acceptance_with_go_client/go.sum)
- [test/benchmark_bm25/go.mod](test/benchmark_bm25/go.mod)
- [test/benchmark_bm25/go.sum](test/benchmark_bm25/go.sum)
- [tools/gen-code-from-swagger.sh](tools/gen-code-from-swagger.sh)
- [tools/prepare_release.sh](tools/prepare_release.sh)
- [tools/release_template/main.go](tools/release_template/main.go)

</details>



## Purpose and Scope

This document provides a high-level overview of Weaviate, an open-source AI-native vector database designed for scalable semantic search, retrieval-augmented generation (RAG), and hybrid data processing. It introduces core capabilities, system components, and its position in the AI application stack.

This is a parent overview page. For detailed technical information, refer to the following child pages:
- **Getting Started and Local Development**: For instructions on building and running Weaviate locally, docker-compose profiles, and development server scripts, see [Getting Started and Local Development](#1.1).
- **Repository Map**: For a comprehensive structural guide to top-level directories (`adapters`, `usecases`, `entities`, `cluster`, `modules`, etc.), see [Repository Map](#1.2).

Sources: [README.md:9-12]()

---

## What is Weaviate

Weaviate is an open-source, cloud-native vector database that stores both objects and vectors, enabling semantic search at scale [README.md:9](). It combines vector similarity search with keyword filtering, retrieval-augmented generation (RAG), and reranking in a single query interface [README.md:9](). 

Common use cases include:
- Retrieval-Augmented Generation (RAG) systems
- Semantic and multimodal search
- Recommendation engines
- Chatbots and conversational AI
- Content classification

Weaviate supports automatic vectorization at import using integrated model providers or direct import of pre-computed vector embeddings [README.md:11]().

Sources: [README.md:9-12]()

---

## Core Capabilities

### Search and Retrieval
Weaviate supports multiple search modalities:
- **Vector Similarity Search**: Approximate Nearest Neighbor (ANN) search via `hnsw`, `flat`, or `dynamic` vector indexes.
- **Keyword Search (BM25)**: Inverted index with BM25 scoring and BlockMaxWAND optimization.
- **Hybrid Search**: Weighted fusion of vector and keyword results in a single API call [README.md:119-120]().

### Vectorization
- **Automatic Vectorization**: Modules vectorize data at import time using providers such as OpenAI, Cohere, HuggingFace, and Model2Vec [README.md:11]().
- **Custom Vectors**: Direct import of pre-generated vector embeddings [README.md:11]().

### Production Features
- **Multi-Tenancy**: Isolated data per tenant with dynamic lifecycle states (`HOT`, `COLD`, `FROZEN`, `OFFLOADED`) and lazy loading.
- **Replication and Consistency**: Synchronous and asynchronous replication backed by Raft-based cluster state distribution.

Sources: [README.md:9-12](), [README.md:115-121]()

---

## System Component Map

The following diagram bridges natural language subsystem descriptions to their concrete code entities and packages within the codebase.

```mermaid
graph TD
    subgraph "Entry & Configuration"
        MAIN["cmd/weaviate-server/main.go"]
        CONFIG["usecases/config/config.go"]
    end

    subgraph "API Layer"
        REST["adapters/handlers/rest"]
        GRPC["grpc/server.go"]
        MCP["mcp/server.go"]
    end

    subgraph "Core Logic & Schema"
        SCHEMA["usecases/schema/manager.go"]
        RAFT["cluster/store.go"]
    end

    subgraph "Storage Repository"
        DB["adapters/repos/db/repo.go"]
        INDEX["adapters/repos/db/index.go"]
        SHARD["adapters/repos/db/shard.go"]
        LSM["adapters/repos/db/lsmkv"]
    end

    MAIN --> CONFIG
    MAIN --> REST
    MAIN --> GRPC
    MAIN --> MCP
    REST --> SCHEMA
    GRPC --> SCHEMA
    MCP --> SCHEMA
    SCHEMA --> RAFT
    REST --> DB
    GRPC --> DB
    DB --> INDEX
    INDEX --> SHARD
    SHARD --> LSM
```
**High-Level Code Entity Map**

| Code Entity | Primary Responsibility | File Path |
|-------------|------------------------|-----------|
| `Config` | Parsing environment variables and configurations | [go.mod:1-114]() |
| `DB` | Repository managing multiple class indexes | [adapters/repos/db/repo.go]() |
| `Index` | Managing shards for a specific class collection | [adapters/repos/db/index.go]() |
| `Shard` | Concrete unit for data storage and indexing | [adapters/repos/db/shard.go]() |
| `Store` | Low-level Log-Structured Merge-tree key-value store | [adapters/repos/db/lsmkv/]() |

Sources: [go.mod:1-114]()

---

## Data Flow: Object Insertion

The sequence below illustrates how a write operation propagates from the external REST interface down to the storage engines.

```mermaid
sequenceDiagram
    participant Client as "External Client"
    participant REST as "adapters/handlers/rest"
    participant DB as "adapters/repos/db/repo.go"
    participant Index as "adapters/repos/db/index.go"
    participant Shard as "adapters/repos/db/shard.go"
    participant LSM as "adapters/repos/db/lsmkv"

    Client->>REST: "POST /v1/objects"
    REST->>DB: "ReplicateObject()"
    DB->>Index: "ReplicateObject()"
    Index->>Shard: "PutObject(ctx, object)"

    par Parallel Storage Write
        Shard->>LSM: "Bucket.Put()"
        Shard->>Shard: "Update Vector Index"
        Shard->>Shard: "Update Inverted Index"
    end

    Shard-->>Index: "Success"
    Index-->>DB: "Success"
    DB-->>REST: "Success"
    REST-->>Client: "201 Created"
```
**Object Insertion Data Flow**

Sources: [test/acceptance_with_go_client/autoschema_test.go:47-51]()

---

