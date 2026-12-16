# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pt_br.md](README_pt_br.md)
- [README_ru.md](README_ru.md)
- [README_tr.md](README_tr.md)
- [README_tzh.md](README_tzh.md)
- [README_zh.md](README_zh.md)
- [docker/.env](docker/.env)
- [docker/README.md](docker/README.md)
- [docker/docker-compose-base.yml](docker/docker-compose-base.yml)
- [docker/infinity_conf.toml](docker/infinity_conf.toml)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/common/environments.go](internal/common/environments.go)
- [internal/server/config/environments.go](internal/server/config/environments.go)
- [pyproject.toml](pyproject.toml)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/uv.lock](sdk/python/uv.lock)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

RAGFlow is a Go-native, open-source Retrieval-Augmented Generation (RAG) engine that integrates deep document understanding with advanced agentic capabilities [README.md:70-73](). Its primary purpose is to transform complex, unstructured documents into high-fidelity, production-ready AI knowledge bases by combining specialized parsing pipelines, multi-template chunking, hybrid vector-keyword retrieval, and configurable large language model (LLM) agent workflows [README.md:103-128]().

The backend is consolidated into a single Go binary, `ragflow_server`, which operates across various operational modes (`--api`, `--admin`, `--ingestor`, `--syncer`, `--deepdoc`, `--migrate`) managed via container entrypoints like `docker/entrypoint.sh` [cmd/ragflow_server.go:125-127](). This architecture delivers high concurrency and low latency while leveraging native bindings for ONNX Runtime and C++ tokenizers.

This overview page establishes the high-level system architecture and key features of RAGFlow. For detailed technical breakdowns, refer to the child pages:
- **[Repository Map and Technology Stack](#1.1)**
- **[Core Concepts and End-to-End Data Flow](#1.2)**

Sources: [README.md:70-73](), [README.md:103-128](), [cmd/ragflow_server.go:125-127]()

## Key Features

- **Deep Document Understanding via DeepDoc**: Integrates vision-based layout analysis, OCR, and table recognition to extract structured text from complex formats (PDF, DOCX, Excel, PPT) [README.md:107-108]().
- **Template-Based Chunking**: Offers explainable, configurable chunking strategies (Naive, Book, Law, Presentation) to generate semantically rich segments [README.md:112-115]().
- **Knowledge Compilation**: Compiles document and dataset contents into structured artifacts such as Wikis, Graphs, Trees, Mind Maps, Timelines, and Skill objects [README.md:117-120]().
- **Agentic Retrieval**: Implements multi-step query decomposition, iterative context gathering, and verification across Low, Medium, High, and Ultra thinking modes [README.md:123-126]().
- **Visual Workflow Canvas**: Provides a React-based node graph editor for orchestrating multi-turn agents, persistent memory, and integrated tool calling [README.md:72-73]().
- **Polyglot Persistence & Multi-Engine Support**: Supports document engines (Elasticsearch, Infinity, OceanBase, SereneDB, OpenSearch), relational metadata stores (MySQL, Postgres), object storage (MinIO, S3), caching (Kvrocks), and analytics (ClickHouse) [docker/.env:27-40]().

Sources: [README.md:103-145](), [docker/.env:27-40]()

---

## High-Level Architecture

### Core Subsystems

RAGFlow's architecture is divided into three primary tiers:
1. **Frontend & API Layer**: A React single-page application (`web/`) communicating with the `ragflow_server --api` and `--admin` endpoints [cmd/ragflow_server.go:40-46]().
2. **Asynchronous Execution & Ingestion**: Background workers (`ragflow_server --ingestor` and `--syncer`) consume tasks distributed via NATS JetStream, executing document parsing, embedding generation, and third-party data synchronization [cmd/ragflow_server.go:45-46]().
3. **Polyglot Storage & Inference**: Relational stores handle metadata (`internal/dao`), document engines index chunks for hybrid search, object stores retain raw binaries, and native CGO/ONNX wrappers execute DeepDoc models [cmd/ragflow_server.go:36-48]().

Sources: [cmd/ragflow_server.go:36-48](), [docker/docker-compose-base.yml:1-221]()

### Deployment and Runtime Modes Diagram

```mermaid
graph TB
    subgraph "User_Interaction"
        WebUI["ReactWebUI<br/>web/"]
        API["ragflow_server --api<br/>internal/server/api/"]
        Admin["ragflow_server --admin<br/>internal/server/admin/"]
    end

    subgraph "Background_Workers"
        Ingestor["ragflow_server --ingestor<br/>internal/server/ingestor/"]
        Syncer["ragflow_server --syncer<br/>internal/server/syncer/"]
        DeepDoc["ragflow_server --deepdoc<br/>internal/server/deepdoc/"]
    end

    subgraph "Storage_and_Engines"
        RDBMS["MySQL/Postgres Metadata<br/>internal/dao/"]
        DocEngine["DocEngine<br/>internal/engine/"]
        ObjectStore["MinIO/S3/OSS/GCS<br/>internal/storage/"]
        Cache["Kvrocks Cache<br/>internal/engine/kvrocks/"]
    end

    WebUI -->|"REST/WS"| API
    API --> RDBMS
    API --> DocEngine
    API --> ObjectStore
    API --> Cache

    Ingestor -->|"Consume Tasks"| DocEngine
    Ingestor -->|"Fetch Blobs"| ObjectStore
    Syncer -->|"Sync Data"| Ingestor
    DeepDoc -.->|"OCR/Layout"| Ingestor
```

Sources: [cmd/ragflow_server.go:35-48](), [docker/docker-compose-base.yml:1-221]()

### Mapping Natural Language Concepts to Code Entities

This diagram associates high-level system components with their corresponding code entities and entrypoints.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConceptDataset["DatasetManagement"]
        ConceptParsing["DocumentParsingAndChunking"]
        ConceptRetrieval["HybridSearchAndReranking"]
        ConceptWorkflow["AgentCanvasAndWorkflows"]
        ConceptNative["NativeInferenceAndTokenizers"]
    end

    subgraph "CodeEntitySpace"
        CodeDataset["internal/service/document<br/>DocumentService"]
        CodeTask["internal/server/ingestor<br/>IngestorServer"]
        CodeSearch["internal/service/nlp<br/>SearchService"]
        CodeCanvas["internal/agent<br/>CanvasEngine"]
        CodeDeepDoc["internal/server/deepdoc<br/>DeepDocServer"]
        CodeTokenizer["internal/binding<br/>RAGAnalyzer"]
        CodeServer["cmd/ragflow_server.go<br/>main"]
    end

    ConceptDataset --> CodeDataset
    ConceptParsing --> CodeTask
    ConceptRetrieval --> CodeSearch
    ConceptWorkflow --> CodeCanvas
    ConceptNative --> CodeDeepDoc
    ConceptNative --> CodeTokenizer

    CodeServer -->|"Bootstrap"| CodeDataset
    CodeServer -->|"Spawn"| CodeTask
    CodeServer -->|"Initialize"| CodeSearch
```

Sources: [cmd/ragflow_server.go:1-192](), [internal/server/ingestor/ingestor.go:1-30](), [internal/server/api/api.go:1-30]()

### Mapping Retrieval and Agentic Workflows to Code Entities

This second mapping diagram links advanced functional domains (Retrieval, Agentic reasoning, and Model Routing) directly to their implementation modules.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConceptQueryDecomposition["QueryDecompositionAndThinkingModes"]
        ConceptModelDriver["UnifiedModelAbstraction"]
        ConceptKnowledgeGraph["KnowledgeCompilationAndArtifacts"]
        ConceptSandbox["CodeExecutionSandbox"]
    end

    subgraph "CodeEntitySpace"
        CodeAgentic["internal/agentic_rag<br/>AgenticRetrievalService"]
        CodeSolver["internal/service/nlp<br/>ModelSolver"]
        CodeModel["internal/entity/models<br/>ModelDriver"]
        CodeCompiler["internal/service/knowledge_compiler<br/>KnowledgeCompiler"]
        CodeSandbox["internal/agent/sandbox<br/>SandboxProvider"]
    end

    ConceptQueryDecomposition --> CodeAgentic
    ConceptModelDriver --> CodeSolver
    ConceptModelDriver --> CodeModel
    ConceptKnowledgeGraph --> CodeCompiler
    ConceptSandbox --> CodeSandbox
```

Sources: [go.mod:1-98](), [pyproject.toml:1-136]()

---

## Links to Child Pages

- **[Repository Map and Technology Stack](#1.1)** — Detailed review of top-level directory layouts (`cmd/`, `internal/`, `web/`, `conf/`, `docker/`), the Go/React/C++ technology stack, and module organization.
- **[Core Concepts and End-to-End Data Flow](#1.2)** — Comprehensive trace of the data lifecycle from dataset creation and document upload through the ingestion pipeline, vector indexing, retrieval, and citation-backed answer generation.

Sources: [README.md:70-145]()

---

# Page: Repository Map and Technology Stack

# Repository Map and Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pt_br.md](README_pt_br.md)
- [README_ru.md](README_ru.md)
- [README_tr.md](README_tr.md)
- [README_tzh.md](README_tzh.md)
- [README_zh.md](README_zh.md)
- [cmd/ragflow_server.go](cmd/ragflow_server.go)
- [cmd/ragflow_server_deepdoc_test.go](cmd/ragflow_server_deepdoc_test.go)
- [conf/service_conf.yaml](conf/service_conf.yaml)
- [docker/service_conf.yaml.template](docker/service_conf.yaml.template)
- [docs/develop/launch_ragflow_from_source.md](docs/develop/launch_ragflow_from_source.md)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [internal/deepdoc/parser/pdf/parser_concurrency.go](internal/deepdoc/parser/pdf/parser_concurrency.go)
- [internal/deepdoc/parser/pdf/parser_concurrency_test.go](internal/deepdoc/parser/pdf/parser_concurrency_test.go)
- [internal/deepdoc/parser/pdf/parser_parallel_test.go](internal/deepdoc/parser/pdf/parser_parallel_test.go)
- [internal/handler/system.go](internal/handler/system.go)
- [internal/ingestion/service/execute_memory_task_panic_test.go](internal/ingestion/service/execute_memory_task_panic_test.go)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/config/api_server_config.go](internal/server/config/api_server_config.go)
- [internal/server/config/deepdoc_config_test.go](internal/server/config/deepdoc_config_test.go)
- [internal/server/config/ingestor_config.go](internal/server/config/ingestor_config.go)
- [internal/server/config/ingestor_config_test.go](internal/server/config/ingestor_config_test.go)
- [internal/server/config_getallconfigs_test.go](internal/server/config_getallconfigs_test.go)
- [internal/service/system.go](internal/service/system.go)
- [web/.oxfmtrc.json](web/.oxfmtrc.json)
- [web/AGENTS.md](web/AGENTS.md)
- [web/README.md](web/README.md)
- [web/index.html](web/index.html)
- [web/src/components/ui/async-tree-select.tsx](web/src/components/ui/async-tree-select.tsx)
- [web/src/hooks/__tests__/use-document-request-cancel-chain.test.tsx](web/src/hooks/__tests__/use-document-request-cancel-chain.test.tsx)
- [web/src/hooks/__tests__/use-document-request-query-keys.test.ts](web/src/hooks/__tests__/use-document-request-query-keys.test.ts)
- [web/src/hooks/document-query-keys.ts](web/src/hooks/document-query-keys.ts)
- [web/src/pages/agent/form/extractor-form/use-tag-file-tree.ts](web/src/pages/agent/form/extractor-form/use-tag-file-tree.ts)
- [web/src/pages/agent/form/parser-form/dynamic-page-range.tsx](web/src/pages/agent/form/parser-form/dynamic-page-range.tsx)
- [web/src/pages/dataset/dataset/cancel-parsing-dropdown.test.tsx](web/src/pages/dataset/dataset/cancel-parsing-dropdown.test.tsx)
- [web/src/pages/dataset/dataset/cancel-parsing-dropdown.tsx](web/src/pages/dataset/dataset/cancel-parsing-dropdown.tsx)
- [web/src/pages/dataset/dataset/use-upload-document.test.ts](web/src/pages/dataset/dataset/use-upload-document.test.ts)
- [web/src/pages/dataset/dataset/use-upload-document.ts](web/src/pages/dataset/dataset/use-upload-document.ts)
- [web/src/pages/files/move-dialog.tsx](web/src/pages/files/move-dialog.tsx)

</details>



This page provides a comprehensive technical overview of the top-level directory structure of the RAGFlow codebase and the core technologies it employs. RAGFlow is engineered as a Go-native Retrieval-Augmented Generation (RAG) engine, utilizing a unified multi-mode server binary (`ragflow_server`), a React single-page frontend, and C++ native libraries for document layout parsing and ONNX Runtime inference.

Sources: `cmd/ragflow_server.go:52-61`, `internal/server/config.go:40-55`, `docs/quickstart.mdx:1-25`

---

## Purpose and Scope

This document details the repository layout, architectural subsystems, and technology stack of the RAGFlow codebase. It examines top-level directories, language runtimes, configuration binding mechanisms via Viper, and integration points between natural language components and Go code entities.

Sources: `cmd/ragflow_server.go:97-150`, `internal/server/config.go:40-75`

---

## Repository Top-Level Directories

RAGFlow organizes code, resources, and deployment configurations into a modular set of top-level directories.

| Directory          | Description                                                                                               |
|--------------------|-----------------------------------------------------------------------------------------------------------|
| `cmd/`             | Entrypoint Go binaries. Houses `ragflow_server.go`, which supports multiple operational modes (`--api`, `--admin`, `--ingestor`, `--syncer`, `--deepdoc`, `--migrate`) [cmd/ragflow_server.go:103-148]() |
| `internal/`        | Core backend implementation packages, covering API routing, metadata DAOs, the harness framework, ingestion pipelines, and document engines [internal/server/config.go:40-175]() |
| `web/`             | React TypeScript single-page application providing the frontend interface for datasets, chat, agent canvas, and settings [README.md:1-50]() |
| `conf/`            | Configuration templates and runtime YAML configurations (`service_conf.yaml`) for services, databases, and LLM factories [conf/service_conf.yaml:1-50]() |
| `docker/`          | Docker deployment manifests, environment templates (`docker/.env`), multi-stage build files, and container templates (`docker/service_conf.yaml.template`) [docker/service_conf.yaml.template:1-60]() |
| `docs/`            | Technical documentation in Markdown and MDX formats, covering guides, deployment instructions, and quickstart workflows [docs/quickstart.mdx:1-30]() |
| `sdk/`             | Software Development Kits, including the Python client SDK under `sdk/python/` for programmatic interaction with RAGFlow APIs |
| `test/`            | Integration and unit test suites, test case definitions, pytest files, and end-to-end testing scripts |
| `tools/`           | Auxiliary utility scripts, database migration tools (e.g., ES-to-OceanBase), and ecosystem adapters |
| `example/`         | Reference code and script examples demonstrating SDK usage, custom API integrations, and plugin setups |
| `scripts/`         | Shell scripts and automation utilities for deployment, setup, environment validation, and release packaging |

Sources: `cmd/ragflow_server.go:103-148`, `internal/server/config.go:40-175`, `conf/service_conf.yaml:1-50`, `docker/service_conf.yaml.template:1-60`, `docs/quickstart.mdx:1-30`

---

### Detailed Directory Breakdown

#### `cmd/`
- Contains executable Go entrypoints, specifically `cmd/ragflow_server.go`.
- Parses CLI flags via `parseArgsFrom` (`[cmd/ragflow_server.go:103-154]()`) and starts the server in specific operational profiles:
  - `--api`: Starts the core REST API server.
  - `--admin`: Serves administrative and monitoring endpoints.
  - `--ingestor`: Initiates document ingestion workers consuming tasks from NATS JetStream.
  - `--syncer`: Runs incremental synchronization across connected data sources.
  - `--deepdoc`: Provisions standalone DeepDoc ONNX inference servers.
  - `--migrate`: Executes database schema migrations prior to service startup.

Sources: `cmd/ragflow_server.go:52-148`

#### `internal/`
- Implements backend logic across specialized packages:
  - `internal/server/`: Configuration management (`[internal/server/config.go:40-175]`), bootstrapping, and server mode initialization.
  - `internal/harness/`: Graph-based agent execution engine with Pregel BSP execution.
  - `internal/binding/`: C++ tokenizer bindings and native integration wrappers.
  - `internal/dao/`: Polyglot database access layer for MySQL, PostgreSQL, and SQLite.
  - `internal/router/`: Gin-based REST route registrations and middleware handlers.

Sources: `internal/server/config.go:40-175`, `cmd/ragflow_server.go:34-50`

#### `web/`
- React frontend built with TypeScript, leveraging Ant Design, Radix UI primitives, and Tailwind CSS.
- Implements client-side state management via Zustand and server state caching via React Query.
- Utilizes React Flow for visual agent canvas composition.

Sources: `README.md:1-50`

#### `conf/` and `docker/`
- `conf/service_conf.yaml` defines default parameters for MySQL, MinIO, Elasticsearch, OpenSearch, Infinity, Serenedb, OceanBase, Kvrocks, NATS, and ClickHouse [conf/service_conf.yaml:1-125]().
- `docker/service_conf.yaml.template` parameterizes these endpoints using environment variables for container deployments [docker/service_conf.yaml.template:1-130]().

Sources: `conf/service_conf.yaml:1-125`, `docker/service_conf.yaml.template:1-130`

---

## Technology Stack

### Go (Golang) Backend
- The backend is written in Go, adhering to structured concurrency and high-throughput execution.
- Relies on frameworks such as Gin for HTTP routing, Viper (`[internal/server/config.go:42-60]()`) for hierarchical configuration parsing (CLI flags > environment variables > YAML files), and Zap for structured logging.
- Utilizes NATS JetStream for asynchronous distributed task queues and Redis-compatible Kvrocks for caching.

Sources: `cmd/ragflow_server.go:34-50`, `internal/server/config.go:40-75`, `conf/service_conf.yaml:1-125`

### React Frontend
- Single-page application providing user interfaces for dataset curation, chat orchestration, and workflow building.
- Bundled and served via Vite with TypeScript support.

Sources: `README.md:1-50`

### C++ / Native Components
- High-performance document processing and tokenization utilize C++ static bindings and CGO.
- DeepDoc leverages ONNX Runtime wrappers for CPU/GPU-based layout analysis, OCR detection, and table structure recognition.

Sources: `cmd/ragflow_server.go:52-61`

---

## Data and Control Flow Architecture

The following diagrams map conceptual system domains to concrete Go code entities across the RAGFlow backend.

### Diagram: Natural Language Space to Code Entity Space (Ingestion and Search)

```mermaid
flowchart TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    NL1["User Dataset Upload / Query"]
    NL2["Knowledge Retrieval Request"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    API["Gin API Router\n(internal/router)"]
    CFG["Configuration Parser\n(internal/server/config.go)"]
    TASK["NATS JetStream Queue\n(internal/server/ingestor)"]
    DEEP["DeepDoc ONNX Worker\n(internal/server/deepdoc)"]
    DOCENG["DocEngine Abstraction\n(internal/engine)"]
    DAO["Metadata DAO Layer\n(internal/dao)"]
  end

  NL1 -->|"HTTP POST"| API
  API -->|"Load Settings"| CFG
  API -->|"Persist Metadata"| DAO
  API -->|"Enqueue Ingestion Task"| TASK
  TASK -->|"Consume Task"| DEEP
  DEEP -->|"Index Chunks"| DOCENG
  NL2 -->|"Search Query"| DOCENG
  DOCENG -->|"Return Matches"| API

  subgraph Polyglot_Storage ["Polyglot Storage Backend"]
    MySQL["MySQL / Postgres DB"]
    ES["Elasticsearch / Infinity / OpenSearch"]
    MinIO["MinIO Object Storage"]
  end

  DAO --> MySQL
  DEEP --> MinIO
  DOCENG --> ES
```

Sources: `cmd/ragflow_server.go:34-50`, `internal/server/config.go:40-75`, `conf/service_conf.yaml:1-125`

### Diagram: Server Bootstrap and Polyglot Storage Architecture

```mermaid
flowchart TD
  subgraph Server_Bootstrap ["Binary Bootstrapping"]
    MAIN["main()\n(cmd/ragflow_server.go)"]
    ARGS["parseArgsFrom()\n(cmd/ragflow_server.go)"]
    INIT["server.Init()\n(internal/server/config.go)"]
  end

  subgraph Operational_Modes ["Server Modes"]
    M_API["API Mode\n(--api)"]
    M_ING["Ingestor Mode\n(--ingestor)"]
    M_SYN["Syncer Mode\n(--syncer)"]
    M_ADM["Admin Mode\n(--admin)"]
  end

  subgraph Polyglot_Persistence ["Polyglot Persistence Layer"]
    DAO_MYSQL["MySQL / Postgres\n(internal/dao)"]
    KVROCKS["Kvrocks Cache\n(internal/engine/kvrocks)"]
    DOC_ENGINE["DocEngine\n(internal/engine)"]
    MINIO_S3["MinIO Object Store"]
  end

  MAIN --> ARGS
  ARGS --> INIT
  INIT --> M_API
  INIT --> M_ING
  INIT --> M_SYN
  INIT --> M_ADM

  M_API --> DAO_MYSQL
  M_API --> KVROCKS
  M_ING --> MINIO_S3
  M_ING --> DOC_ENGINE
  M_SYN --> DAO_MYSQL
```

Sources: `cmd/ragflow_server.go:103-148`, `internal/server/config.go:40-75`, `conf/service_conf.yaml:1-125`

---

## Summary

RAGFlow’s repository structure and technology stack combine a high-performance Go-native backend (`ragflow_server`), hierarchical configuration parsing via Viper, polyglot persistence across relational and document engines, C++ ONNX-backed document understanding, and a React SPA frontend. This modular design ensures scalable multi-mode deployment and robust enterprise RAG processing.

Sources: `cmd/ragflow_server.go:34-148`, `internal/server/config.go:40-175`, `conf/service_conf.yaml:1-125`

---

# Page: Core Concepts and End-to-End Data Flow

# Core Concepts and End-to-End Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pt_br.md](README_pt_br.md)
- [README_ru.md](README_ru.md)
- [README_tr.md](README_tr.md)
- [README_tzh.md](README_tzh.md)
- [README_zh.md](README_zh.md)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [internal/dao/pipeline_operation_log.go](internal/dao/pipeline_operation_log.go)
- [internal/engine/elasticsearch/chunk.go](internal/engine/elasticsearch/chunk.go)
- [internal/engine/elasticsearch/chunk_helpers_test.go](internal/engine/elasticsearch/chunk_helpers_test.go)
- [internal/engine/elasticsearch/chunk_test.go](internal/engine/elasticsearch/chunk_test.go)
- [internal/engine/elasticsearch/metadata.go](internal/engine/elasticsearch/metadata.go)
- [internal/engine/elasticsearch/metadata_bulk_test.go](internal/engine/elasticsearch/metadata_bulk_test.go)
- [internal/engine/infinity/chunk.go](internal/engine/infinity/chunk.go)
- [internal/engine/infinity/chunk_transform_test.go](internal/engine/infinity/chunk_transform_test.go)
- [internal/engine/infinity/client.go](internal/engine/infinity/client.go)
- [internal/engine/infinity/client_test.go](internal/engine/infinity/client_test.go)
- [internal/engine/infinity/common.go](internal/engine/infinity/common.go)
- [internal/engine/infinity/document.go](internal/engine/infinity/document.go)
- [internal/engine/infinity/integration_test.go](internal/engine/infinity/integration_test.go)
- [internal/engine/infinity/metadata.go](internal/engine/infinity/metadata.go)
- [internal/engine/infinity/sql_test.go](internal/engine/infinity/sql_test.go)
- [internal/entity/pipeline.go](internal/entity/pipeline.go)
- [internal/entity/pipeline_process_end_at_removed_test.go](internal/entity/pipeline_process_end_at_removed_test.go)
- [internal/handler/ingestion_messages_test.go](internal/handler/ingestion_messages_test.go)
- [internal/ingestion/knowledge_compile/wiki_map_store.go](internal/ingestion/knowledge_compile/wiki_map_store.go)
- [internal/ingestion/knowledge_compile/wiki_map_store_test.go](internal/ingestion/knowledge_compile/wiki_map_store_test.go)
- [internal/ingestion/service/ingestion_service.go](internal/ingestion/service/ingestion_service.go)
- [internal/ingestion/task/pipeline_executor.go](internal/ingestion/task/pipeline_executor.go)
- [internal/ingestion/task/pipeline_executor_test.go](internal/ingestion/task/pipeline_executor_test.go)
- [internal/observability/ingestion_log.go](internal/observability/ingestion_log.go)
- [internal/observability/ingestion_log_endtime_test.go](internal/observability/ingestion_log_endtime_test.go)
- [internal/observability/ingestion_log_fix_test.go](internal/observability/ingestion_log_fix_test.go)
- [internal/observability/ingestion_log_names_test.go](internal/observability/ingestion_log_names_test.go)
- [internal/observability/ingestion_log_tdd_test.go](internal/observability/ingestion_log_tdd_test.go)
- [internal/observability/ingestion_log_test.go](internal/observability/ingestion_log_test.go)
- [internal/permission/database_source_test.go](internal/permission/database_source_test.go)
- [internal/service/dataset/ingestion.go](internal/service/dataset/ingestion.go)
- [internal/service/dataset/ingestion_messages_test.go](internal/service/dataset/ingestion_messages_test.go)
- [internal/service/ingestion_task_emit_names_test.go](internal/service/ingestion_task_emit_names_test.go)
- [internal/service/ingestion_task_service.go](internal/service/ingestion_task_service.go)
- [internal/service/ingestion_task_service_test.go](internal/service/ingestion_task_service_test.go)
- [internal/service/nlp/reranker.go](internal/service/nlp/reranker.go)
- [internal/service/nlp/retrieval.go](internal/service/nlp/retrieval.go)
- [internal/service/nlp/retrieval_test.go](internal/service/nlp/retrieval_test.go)
- [internal/utility/path.go](internal/utility/path.go)

</details>



## Purpose and Scope

This page explains the core lifecycle of data within RAGFlow, detailing the process from dataset creation, document upload and ingestion, chunking and embedding, document engine indexing, retrieval, and finally chat or agent interaction that returns answers with citations. This technical deep dive covers key components, data flows, and implementation details with references to exact code locations.

Sources: `internal/ingestion/task/pipeline_executor.go:44-70()`, `internal/ingestion/service/ingestion_service.go:54-149()`

---

## 1. Dataset Creation and Document Upload

RAGFlow manages knowledge repositories as **datasets**. A dataset is a logical container grouping related documents as a knowledge base. Users create these datasets through the web UI or API, specifying configurations such as the chunking template and embedding model which are enforced consistently across the dataset.

When a dataset is ready, users upload files to it, which can include:

- Various document formats: PDF, DOC/DOCX, TXT, Markdown.
- Spreadsheets (CSV, XLSX).
- Images (JPEG, PNG, TIFF).
- Presentations (PPT, PPTX).
  
Uploaded files are mapped into **document** entities in the backend that maintain metadata (filename, tenant, dataset linkage, status, etc.). Upon upload, the system triggers an asynchronous ingestion task to process them via NATS JetStream and the ingestion worker pool (`[internal/ingestion/service/ingestion_service.go:54-149]()`).

Key details:

- The chunking template and embedding model are fixed once ingestion starts, ensuring chunks are embedded in the same vector space.
- Document entities are recorded with the knowledgebase and tenant associations for multi-tenant isolation (`[internal/ingestion/task/pipeline_executor.go:84-103]()`).

**Key classes and files:**

- Dataset and document persistence is handled by DAO layers under `[internal/dao/database.go]()`.
- Task creation on upload is triggered through the ingestion infrastructure (`[internal/service/ingestion_task_service.go:204-206]()`).

Sources: `internal/ingestion/task/pipeline_executor.go:84-103()`, `internal/ingestion/service/ingestion_service.go:54-149()`, `internal/service/ingestion_task_service.go:204-206()`

---

## 2. Ingestion Pipeline: Parsing, Chunking, Embedding, and Knowledge Compilation

Once a document upload is complete, an **ingestion pipeline** asynchronously processes it to search data and compiled artifacts.

Pipeline workflow:

1. **Parsing:** The pipeline chooses an appropriate parser component based on document format. It extracts raw text and document structural metadata.

2. **Chunking:** Extracted text is segmented into semantically coherent units called chunks. Multiple chunking strategies/templates are available to suit different document types and use cases.

3. **Content Enhancement:** Optional enhancements via LLM extractors may add keywords, questions, tags, or metadata fields to chunks.

4. **Embedding:** Each chunk's textual content is converted into a vector embedding with the configured embedding model, producing dense vector representations.

5. **Batch Writing:** Chunks are batched and inserted into the document engine's index store asynchronously using `insertChunksForIngestion` to minimize refresh latency (`[internal/ingestion/task/pipeline_executor.go:129-136]()`). The final batch triggers a blocking refresh to guarantee search availability (`[internal/ingestion/task/pipeline_executor.go:141-145]()`).

6. **Knowledge Compilation:** Document- and dataset-level post-processing compiles contents into structured knowledge artifacts such as Wikis, Graphs, Trees, and Mind Maps (`[internal/ingestion/service/ingestion_service.go:104-116]()`).

**Core implementation elements:**

- The core orchestration and execution are carried out by `PipelineExecutor` in `[internal/ingestion/task/pipeline_executor.go:75-89]()`.
- Chunk writing uses `chunkIndexWriter`, which interfaces via the `engine.DocEngine` abstraction to write chunk data.
- Ingestion workers run concurrently within `Ingestor` (`[internal/ingestion/service/ingestion_service.go:54-116]()`), maintaining heartbeats (`[internal/ingestion/service/ingestion_service.go:52-52]()`) to renew lease deadlines.

Sources: `internal/ingestion/task/pipeline_executor.go:75-145()`, `internal/ingestion/service/ingestion_service.go:54-116()`

---

## 3. Document Engine: Vector Store and Indexing

The **Document Engine** is the vector store backend that supports:

- Storing chunk documents containing extracted text, chunk metadata, and vector embeddings.
- Supporting hybrid search combining fulltext (BM25) and vector similarity.
- Querying and filtering by metadata fields, dataset, and tenant constraints.
- Bulk insertion (`InsertChunks` / `InsertChunksNoRefresh`) and deletion for document reingestion.

RAGFlow supports multiple interchangeable document engines like Elasticsearch, Infinity, OceanBase, and SereneDB, unified under the `engine.DocEngine` interface.

Key interface traits:

- `CreateChunkStore` for initializing index mappings per dataset or memory store.
- `InsertChunks` and `InsertChunksNoRefresh` methods for adding chunk documents (`[internal/ingestion/task/pipeline_executor.go:115-117]()`).
- Hybrid retrieval combining vector kNN and BM25 full-text matching.

Sources: `internal/ingestion/task/pipeline_executor.go:115-117()`

---

## 4. Retrieval and Query Processing

When a user or agent poses a query via chat or API:

- The query text is preprocessed, tokenized, and refined using NLP heuristics or LLM query rewriting via `RetrievalService`.
- A hybrid search (`Retrieval`) retrieves matching chunks using dense vector similarity and BM25 keyword matching.
- Configuration parameters such as `KNNTopK`, `SimilarityThreshold`, and `VectorSimilarityWeight` control candidate selection.
- Metadata and dataset filters are applied based on the user's scope.
- Results from multiple recall modes are merged and optionally re-ranked using rerank models before pagination and chunk construction.

Sources: `internal/service/chat_pipeline.go:59-72()`

---

## 5. Chat and Agent Answer Generation with Citations

The chat/agent pipeline executes the final step, combining retrieval with LLM answer generation:

- Retrieved chunks (with provenance info) compose a system prompt context supplied to the configured chat model (`[internal/service/chat_pipeline.go:59-72]()`).
- The chat model generates an answer enhanced by retrieval context (`[internal/service/chat_pipeline.go:91-118]()`).
- Citations anchored to document chunks and their source documents are embedded in the answer, supporting traceability and reducing hallucination.
- Agentic retrieval modes decompose complex questions into multi-step queries and verification phases, producing structured reasoning events (`[internal/service/chat_pipeline.go:138-156]()`).
- The pipeline supports both streaming and batch completion modes and advanced modalities including audio/TTS outputs (`[internal/service/chat_pipeline.go:91-96]()`).

Sources: `internal/service/chat_pipeline.go:59-156()`

---

## Mermaid Diagrams

### Diagram 1: High-Level Data Flow from Dataset to Answer

```mermaid
flowchart TD
    A["UserCreatesDataset"] --> B["UserUploadsDocument"]
    B --> C["DocumentStoredAndRegistered"]
    C --> D["IngestionPipelineTriggered"]
    D --> E["ParsingAndChunking"]
    E --> F["ChunksGeneratedWithEmbeddings"]
    F --> G["ChunksIndexedToDocEngine"]
    G --> H["QueryIssuedToChatAgent"]
    H --> I["RetrievalServiceSearchesDocEngine"]
    I --> J["TopRelevantChunksRetrieved"]
    J --> K["ChatPipelineConstructsPrompt"]
    K --> L["LLMGeneratesAnswerWithCitations"]
    L --> M["AnswerReturnedToUser"]

    D -->|"PipelineExecutor"| E
    G -->|"InsertChunksNoRefresh"| H
    I -->|"RetrievalService"| J
    K -->|"ChatPipelineService"| L

    classDef code fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `internal/ingestion/task/pipeline_executor.go:75-175()`, `internal/service/chat_pipeline.go:59-72()`

---

### Diagram 2: Mapping Natural Language Components to Code Entities

```mermaid
flowchart TD
  subgraph Natural_Language_Space
    Dataset["Dataset Management"]
    Upload["Document Upload"]
    Ingest["Ingestion Pipeline"]
    Embedding["Embedding Generation"]
    Index["Document Engine"]
    Retrieval["Retrieval & Reranking"]
    Chat["Chat Pipeline / Agent"]
  end

  subgraph Code_Entity_Space
    DAO["dao.KnowledgebaseDAO"]
    IngestionExecutor["task.PipelineExecutor"]
    IngestorSvc["service.Ingestor"]
    DocEngine["engine.DocEngine"]
    RetrievalSvc["service.ChatPipelineService"]
    SessionHandler["handler.ChatSessionHandler"]
  end

  Dataset -->|store metadata| DAO
  Upload -->|creates task| IngestorSvc
  IngestorSvc -->|runs| IngestionExecutor
  Ingest -->|parse, chunk| IngestionExecutor
  Embedding -->|generates vectors| IngestionExecutor
  IngestionExecutor -->|writes chunks| DocEngine
  Retrieval -->|searches| RetrievalSvc
  RetrievalSvc -->|queries| DocEngine
  Chat -->|generates answer| SessionHandler

  classDef code fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `internal/service/chat_pipeline.go:59-72()`, `internal/ingestion/task/pipeline_executor.go:75-89()`, `internal/ingestion/service/ingestion_service.go:54-116()`, `internal/handler/chat_session.go:37-48()`

---

## Summary Table of Key Entities and Files

| Concept               | Code Artifact / Class                                  | File / Location                                        |
|-----------------------|-------------------------------------------------------|-------------------------------------------------------|
| Dataset and Documents  | DAO layer for datasets and documents                   | `[internal/dao/database.go]()`                        |
| Document Entity        | Document and ingestion task entities                   | `[internal/entity/ingestion_task.go]()`                |
| Ingestion Pipeline     | PipelineExecutor, chunkIndexWriter                     | `[internal/ingestion/task/pipeline_executor.go]()`     |
| Ingestion Worker Pool  | Ingestor, worker management, heartbeats                | `[internal/ingestion/service/ingestion_service.go]()`  |
| Document Engine        | DocEngine interface and chunk methods                  | `[internal/ingestion/task/pipeline_executor.go]()`     |
| Retrieval Pipeline     | ChatPipelineService and search logic                   | `[internal/service/chat_pipeline.go]()`                |
| Chat and Agent Answer  | Chat session and completion handlers                   | `[internal/handler/chat_session.go]()`                 |

Sources: `internal/dao/database.go:1-50()`, `internal/ingestion/task/pipeline_executor.go:75-175()`, `internal/ingestion/service/ingestion_service.go:54-116()`, `internal/service/chat_pipeline.go:59-72()`, `internal/handler/chat_session.go:37-48()`

---

# Page: Getting Started and Deployment

# Getting Started and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pt_br.md](README_pt_br.md)
- [README_ru.md](README_ru.md)
- [README_tr.md](README_tr.md)
- [README_tzh.md](README_tzh.md)
- [README_zh.md](README_zh.md)
- [docker/.env](docker/.env)
- [docker/README.md](docker/README.md)
- [docker/docker-compose-base.yml](docker/docker-compose-base.yml)
- [docker/infinity_conf.toml](docker/infinity_conf.toml)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/common/environments.go](internal/common/environments.go)
- [internal/server/config/environments.go](internal/server/config/environments.go)
- [pyproject.toml](pyproject.toml)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/uv.lock](sdk/python/uv.lock)
- [uv.lock](uv.lock)

</details>



This page provides a high-level overview of RAGFlow's deployment options, architecture, prerequisites, and initial setup procedures. RAGFlow is structured as a Go-native RAG engine backed by polyglot storage, modular container services, and flexible document engines. For in-depth technical details and implementation specifics, refer to the dedicated child pages:

- [Docker Compose Deployment](#2.1) — Detailed guide for deploying RAGFlow using Docker Compose (`docker/docker-compose.yml`, `docker/docker-compose-base.yml`), including service architecture, container configuration, entrypoint behavior, and port mappings.
- [Configuration Management](#2.2) — Explanation of the configuration system including `service_conf.yaml`, `docker/.env`, template rendering, and Viper parsing in `internal/server/config`.
- [Document Engine Selection](#2.3) — Guide for choosing and configuring document engines (`DOC_ENGINE` types like Elasticsearch, Infinity, OpenSearch, OceanBase, SereneDB) with their tradeoffs and index setups.
- [Build System and CI/CD](#2.4) — Explanation of the multi-stage `Dockerfile`, `build.sh`, Go module layout, CGO/ONNX Runtime linkage, the dependency download image, install scripts, and GitHub Actions workflows.

---

## Deployment Architecture Overview

RAGFlow adopts a modular containerized microservices architecture, where each core subsystem runs in its own isolated container. This decouples API serving, metadata management, asynchronous task execution, caching, object storage, and document indexing.

Title: Containerized Service Architecture
```mermaid
graph TB
    subgraph "ApplicationContainers"
        RagflowGo["bin/ragflow_server<br/>Modes: api, admin, ingestor, syncer"]
        Nginx["nginx<br/>HTTP reverse proxy"]
    end

    subgraph "DataInfrastructureContainers"
        MySQL["mysql<br/>Metadata DB rag_flow schema<br/>Port: 3306"]
        ES01["es01<br/>Elasticsearch Document Engine<br/>Port: 1200"]
        Infinity["infinity<br/>Alternative Vector DB<br/>Ports: 23817/23820"]
        MinIO["minio<br/>Object Storage S3 compatible<br/>Ports: 9000/9001"]
        Kvrocks["kvrocks<br/>Key-value cache and queues<br/>Port: 6379"]
        NATS["nats<br/>Message broker for async tasks<br/>Port: 4222"]
    end

    subgraph "OptionalServices"
        OpenSearch["opensearch01<br/>OpenSearch Document Engine<br/>Port: 1201"]
        OceanBase["oceanbase<br/>Alternative DocEngine DB<br/>Port: 2881"]
    end

    RagflowGo -->|Metadata & config| MySQL
    RagflowGo -->|DocEngine storage| ES01
    RagflowGo -->|Alternative DocEngine| Infinity
    RagflowGo -->|Alternative DocEngine| OpenSearch
    RagflowGo -->|Alternative DocEngine| OceanBase
    RagflowGo -->|Object storage| MinIO
    RagflowGo -->|Cache & queues| Kvrocks
    RagflowGo -->|Task messaging| NATS
    Nginx --> RagflowGo
```

The core backend binary `bin/ragflow_server` executes multiple runtime modes including API handling, administrative tools, background ingestion, and data synchronization [docker/README.md:1-5](). Depending on the selected `DOC_ENGINE`, RAGFlow interacts with Elasticsearch, Infinity, OpenSearch, OceanBase, or SereneDB [docker/.env:27-36](). Metadata is persisted via MySQL or PostgreSQL [docker/.env:38-40](), while MinIO handles S3 object storage [docker/README.md:104-114](), Kvrocks provides Redis-compatible caching [docker/README.md:115-125](), and NATS manages asynchronous task distributions [docker/README.md:126-136]().

Sources: [docker/docker-compose-base.yml:1-221](), [docker/.env:10-63]()

---

## Configuration Management Overview

RAGFlow leverages environment variables and YAML templates to construct runtime configuration files. For deeper coverage on Viper parsing and configuration precedence, see [Configuration Management](#2.2).

Title: Configuration Sources and Runtime Flow
```mermaid
graph LR
    EnvFile["docker/.env<br/>Environment variables<br/>DOC_ENGINE, DB_TYPE, Passwords, Ports"]
    Template["conf/service_conf.yaml.template<br/>Contains ENV_VAR placeholders"]
    RuntimeConf["conf/service_conf.yaml<br/>Rendered from template & env"]
    DockerCompose["docker-compose.yml<br/>Defines services and profiles"]

    EnvFile -->|Populate| Template
    Template -->|Create| RuntimeConf
    EnvFile -->|Consumed by| DockerCompose
    DockerCompose -->|Launch| Containers
```

The configuration lifecycle begins in `docker/.env`, which defines deployment credentials, ports, and engine flags [docker/.env:27-54](). At container startup, initialization scripts substitute these variables into `conf/service_conf.yaml.template` to yield the final `conf/service_conf.yaml` consumed by `bin/ragflow_server` [docker/.env:1-55]().

Sources: [docker/.env:1-165]()

---

## System Prerequisites

Deploying RAGFlow requires meeting specific hardware, software, and kernel requirements:

### Hardware Requirements

| Component | Minimum Specification         |
|-----------|-------------------------------|
| CPU       | x86 architecture, ≥ 4 cores   |
| RAM       | ≥ 16 GB                      |
| Disk      | ≥ 50 GB free space           |

> Note: Official prebuilt Docker images target x86_64 Linux. Apple Silicon ARM64 builds or native source executions require appropriate cross-compilation and local C++/ONNX library linkage as outlined in [Build System and CI/CD](#2.4).

Sources: [docs/quickstart.mdx:17-22]()

### Software Requirements

| Software         | Minimum Version             |
|------------------|-----------------------------|
| Docker           | 24.0.0 or newer             |
| Docker Compose   | v2.26.1 or newer            |
| Python           | 3.13+ (for SDK/tools)       |

Sources: [pyproject.toml:8-90](), [docs/quickstart.mdx:17-23]()

### Linux Kernel Parameter

To support document engines such as Elasticsearch and Infinity, configure the Linux kernel parameter `vm.max_map_count` to at least `262144` on the host machine [docs/quickstart.mdx:31-38]():

```bash
# Check current setting
sysctl vm.max_map_count

# Temporarily set (resets at reboot)
sudo sysctl -w vm.max_map_count=262144

# Make persistent in /etc/sysctl.conf:
echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
```

Sources: [docs/quickstart.mdx:31-39]()

---

## Deployment Methods

RAGFlow supports two primary deployment pathways:

1. **Docker Compose Deployment (Recommended):** Utilizes pre-built multi-container setups managed by Docker Compose profiles. For full details, see [Docker Compose Deployment](#2.1).
2. **Source-Based Build and Execution:** Suitable for developers wishing to compile Go binaries or manage Python virtual environments locally. For details, see [Build System and CI/CD](#2.4).

Sources: [docs/quickstart.mdx:25-58]()

---

## Bridging User Concepts to Code Entities

Title: Natural Language to Code Entity Mapping
```mermaid
graph LR
    NLWeb["NaturalLanguageWebAPIServer"]
    CodeApi["bin/ragflow_server<br/>Go --api mode"]
    NLExec["NaturalLanguageTaskWorkers"]
    CodeWorker["bin/ragflow_server<br/>--ingestor --syncer mode"]
    NLDoc["NaturalLanguageDocEngine"]
    CodeDoc["Dockercontainers:<br/>es01, infinity, opensearch01, oceanbase, serenedb"]
    NLMeta["NaturalLanguageMetadataDB"]
    CodeMeta["mysql container<br/>internal/dao layer"]
    NLObj["NaturalLanguageObjectStorage"]
    CodeObj["minio container<br/>S3 API"]
    NLCache["NaturalLanguageCacheQueue"]
    CodeCache["kvrocks container<br/>Redis compatible"]
    NLMsg["NaturalLanguageMessageBroker"]
    CodeMsg["nats container<br/>JetStream"]
    NLConf["NaturalLanguageConfig"]
    CodeConf["conf/service_conf.yaml.template<br/>docker/.env"]

    NLWeb --> CodeApi
    NLExec --> CodeWorker
    CodeApi --> NLMeta
    CodeApi --> NLDoc
    CodeApi --> NLObj
    CodeApi --> NLCache
    CodeApi --> NLMsg
    CodeWorker --> NLCache
    CodeWorker --> NLMsg
    NLDoc --> CodeDoc
    NLMeta --> CodeMeta
    NLObj --> CodeObj
    NLCache --> CodeCache
    NLMsg --> CodeMsg
    NLConf --> CodeConf
```

This diagram maps conceptual architecture terms to exact binary targets, container names, and configuration files in the repository.

Sources: [docker/docker-compose-base.yml:1-221](), [go.mod:1-98]()

---

# Page: Docker Compose Deployment

# Docker Compose Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/sep-tests.yml](.github/workflows/sep-tests.yml)
- [Dockerfile](Dockerfile)
- [build.sh](build.sh)
- [deps/Dockerfile](deps/Dockerfile)
- [deps/download_deps.py](deps/download_deps.py)
- [docker/.env](docker/.env)
- [docker/README.md](docker/README.md)
- [docker/docker-compose-base.yml](docker/docker-compose-base.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docker/infinity_conf.toml](docker/infinity_conf.toml)
- [docker/launch_backend_service.sh](docker/launch_backend_service.sh)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/common/environments.go](internal/common/environments.go)
- [internal/development.md](internal/development.md)
- [internal/server/config/environments.go](internal/server/config/environments.go)
- [pyproject.toml](pyproject.toml)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/uv.lock](sdk/python/uv.lock)
- [tools/scripts/convert_deepdoc_model.py](tools/scripts/convert_deepdoc_model.py)
- [tools/scripts/download_dev_deps.py](tools/scripts/download_dev_deps.py)
- [tools/scripts/test_download_dev_deps.py](tools/scripts/test_download_dev_deps.py)
- [uv.lock](uv.lock)

</details>



This page provides a detailed technical guide to deploying RAGFlow using Docker Compose. It covers service architecture, container configurations, environment variable resolution, port mappings, entrypoint script execution, and compose profiles. This documentation is targeted at technical operators and developers deploying RAGFlow services in a containerized production or development environment [docker/README.md:1-5]().

---

## Overview

RAGFlow’s Docker Compose deployment orchestrates multiple containerized components forming a polyglot application stack. The deployment architecture relies on:
- A main compose file `docker/docker-compose.yml` that manages the RAGFlow application containers [docker/README.md:19-20]().
- A base compose file `docker/docker-compose-base.yml` that defines core infrastructure and document engine services [docker/docker-compose-base.yml:1-221]().
- Docker Compose profiles configured via `docker/.env` to selectively spin up services based on hardware constraints and storage drivers [docker/.env:8-55]().

Sources:
[docker/docker-compose-base.yml:1-221](), [docker/.env:8-55](), [docker/README.md:1-23]()

---

## Service Architecture

The RAGFlow Docker Compose deployment separates client interaction, application workers, and persistence layers using distinct containers communicating over defined Docker networks and exposed ports [docker/docker-compose-base.yml:1-221]().

### Diagram: System Component Interaction Architecture

```mermaid
graph TB
    subgraph "Natural_Language_Space_Client"
        User["User / API Client"]
    end

    subgraph "Code_Entity_Space_RAGFlow_Stack"
        Nginx["nginx (web proxy)\n(/etc/nginx/nginx.conf)"]
        GoServer["Go Server\n(bin/ragflow_server --api)"]
        AdminSvr["Admin Server\n(bin/ragflow_server --admin)"]
        Ingestor["Ingestor Worker\n(bin/ragflow_server --ingestor)"]
        Syncer["Data Syncer\n(bin/ragflow_server --syncer)"]
    end
    
    subgraph "Storage_Layer_Persistence"
        MySQL["mysql (MySQL 8.0)\nDatabase: rag_flow"]
        MinIO["minio (Object Storage)\nS3 Compatible"]
        Kvrocks["kvrocks (Redis-compatible)\nCache & State"]
        NATS["nats (NATS Server)\nMessage Queue (JetStream)"]
    end

    subgraph "Document_Engines_Mutually_Exclusive_Profiles"
        ES["es01 (Elasticsearch 8.11.3)"]
        Infinity["infinity (Infinity v0.7.5)"]
        OS["opensearch01 (OpenSearch 2.19.1)"]
        OB["oceanbase (OceanBase 4.4.1)"]
        SeekDB["seekdb (SeekDB latest)"]
        SereneDB["serenedb (Serenedb 26.07.5)"]
    end
    
    User -->|"Port: SVR_WEB_HTTP_PORT"| Nginx
    Nginx -->|"Proxy to Go API server"| GoServer
    GoServer -->|"Metadata queries"| MySQL
    GoServer -->|"Object storage queries"| MinIO
    GoServer -->|"Cache & state"| Kvrocks
    GoServer -->|"Message queue"| NATS
    Ingestor -->|"Consume tasks"| NATS
    Ingestor -->|"Index and Search"| ES
    Ingestor -->|"Index and Search"| Infinity
    GoServer -->|"Query Document Engine"| ES
    GoServer -->|"Query Document Engine"| Infinity
```

Sources:  
[docker/docker-compose-base.yml:1-126](), [docker/entrypoint.sh:164-190](), [docker/.env:27-37]()

---

## Core Service Components

### Document Storage Engines (Profile-Based)

RAGFlow supports multiple document storage backends through Docker Compose profiles and environment-driven selection [docker/.env:27-37]().

| Service Name    | Docker Image                              | Profile         | Default Exposed Port              | Description                                   |
|-----------------|-----------------------------------------|-----------------|---------------------------------|-----------------------------------------------|
| `es01`          | `elasticsearch:${STACK_VERSION}`        | `elasticsearch` | `${ES_PORT}:9200` (default 1200) | Elasticsearch full-text and vector search    |
| `infinity`      | `infiniflow/infinity:v0.7.5-x64-v3`     | `infinity`      | `${INFINITY_THRIFT_PORT}:23817`  | High-performance vector database             |
| `opensearch01`  | `opensearchproject/opensearch:2.19.1`   | `opensearch`    | `${OS_PORT}:9201`                | OpenSearch alternative with Elasticsearch API |
| `oceanbase`     | `oceanbase/oceanbase-ce:4.4.1.0-...`    | `oceanbase`     | `${OCEANBASE_PORT}:2881`         | Distributed database with vector capabilities|
| `seekdb`        | `oceanbase/seekdb:latest`                | `seekdb`        | `${SEEKDB_PORT}:2881`            | Lightweight OceanBase variant for RAGFlow    |
| `serenedb`      | `serenedb/serenedb:26.07.5`             | `serenedb`      | `${SERENEDB_PORT}:7890`          | PostgreSQL-compatible vector engine           |

Sources:  
[docker/docker-compose-base.yml:2-126](), [docker/.env:27-53]()

### Persistent Data Services

| Service | Description | Image / Version | Default Ports | Notes |
|---------|-------------|-----------------|---------------|-------|
| **MySQL** | Metadata database storing users, tenants, datasets, sync states | `mysql:8.0` | Internal: 3306, External: configurable | Controlled via `.env` [docker/.env:38-40]() |
| **MinIO** | Object storage for raw documents, blobs | `minio/minio` | API and Console ports (`MINIO_PORT`, `MINIO_CONSOLE_PORT`) | S3-compatible API, credentials from `.env` [docker/README.md:113-120]() |
| **Kvrocks** | Redis-compatible cache and task queue server | `kvrocks:latest` | default 6379 | Used by Go backend for caching and state management [docker/README.md:124-131]() |
| **NATS** | Message broker (JetStream) for ingestion and async task delivery | `nats:latest` | default 4222 | Used for high throughput internal messaging via NATS JetStream [docker/README.md:135-140]() |

Sources:  
[docker/docker-compose-base.yml:1-221](), [docker/README.md:104-143]()

---

## Entrypoint Script Behavior (`entrypoint.sh`)

The container entrypoint script `docker/entrypoint.sh` orchestrates initialization tasks before starting the compiled Go binaries (`bin/ragflow_server`) [docker/entrypoint.sh:1-190]().

### Configuration Rendering and Validation
The script processes `/ragflow/conf/service_conf.yaml.template`, resolving environment variable placeholders with default fallbacks and writing the final configuration to `/ragflow/conf/service_conf.yaml` [docker/entrypoint.sh:75-97]().

### Database Migration (`run_go_migrations`)
Before launching any server process, `run_go_migrations()` executes `bin/ragflow_server --migrate` unless `DB_TYPE` targets an incompatible database such as GaussDB [docker/entrypoint.sh:107-118](). 

```bash
function run_go_migrations() {
    local db_type="${DB_TYPE:-mysql}"
    db_type="${db_type,,}"
    if [[ "$db_type" == "gaussdb" || "$db_type" == "gauss" ]]; then
        echo "Skipping MySQL-specific model provider table migrations for DB_TYPE=${DB_TYPE:-mysql}."
        return 0
    fi
    echo "Running model provider table migrations..."
    bin/ragflow_server --migrate
}
```

Sources:
[docker/entrypoint.sh:107-118]()

### Process Supervision (`run_with_restart`)
Server modes (`--api`, `--admin`, `--syncer`, `--ingestor`) are supervised using `run_with_restart`, ensuring resilient container operation by restarting failed processes with a 1-second delay [docker/entrypoint.sh:135-188]().

Sources:  
[docker/entrypoint.sh:1-190]()

---

## Ports and Network Mappings

RAGFlow Docker Compose exposes several ports configurable via `docker/.env`:

| Environment Variable       | Default | Description                                      | Container Service           |
|----------------------------|---------|------------------------------------------------|-----------------------------|
| `SVR_WEB_HTTP_PORT`         | 80      | Public HTTP web interface and API               | nginx (web proxy)            |
| `SVR_WEB_HTTPS_PORT`        | 443     | Public HTTPS web interface and API              | nginx                       |
| `SVR_HTTP_PORT`             | 9380    | Go API server port                              | ragflow-cpu (Go backend)    |
| `ADMIN_SVR_HTTP_PORT`       | 9381    | Admin server API port                           | ragflow-cpu (Go Admin)      |
| `MINIO_PORT`                | 9000    | MinIO S3 API port                               | minio                       |
| `MINIO_CONSOLE_PORT`        | 9001    | MinIO web console                               | minio                       |
| `ES_PORT`                   | 1200    | Elasticsearch HTTP API port                      | Elasticsearch               |
| `KVROCKS_PORT`              | 6379    | Kvrocks Redis-compatible port                   | kvrocks                     |

Sources:  
[docker/.env:1-164](), [docker/docker-compose-base.yml:1-221]()

---

## Docker Compose Profiles and Environment Control

RAGFlow uses Docker Compose **profiles** to modularize component startup based on `docker/.env` settings [docker/.env:27-55]():
- Document engines (`elasticsearch`, `infinity`, `opensearch`, `oceanbase`, `seekdb`, `serenedb`, `vastbase`)
- Hardware profiles (`cpu`, `gpu`)
- Metadata database profiles (`metadata-mysql`, `metadata-vastbase`, etc.)

The `COMPOSE_PROFILES` variable dynamically binds these selections [docker/.env:55]():
```bash
COMPOSE_PROFILES=${DOC_ENGINE},${DEVICE},metadata-${METADATA_DB_PROFILE}
```

Sources:  
[docker/.env:27-55](), [docker/docker-compose-base.yml:1-221]()

---

## Diagram: Natural Language to Code Entity Mapping

```mermaid
graph LR
  subgraph "Natural_Language_System"
    UserAPI["User / API Client"]
    DocEngine["Document Storage Engine"]
    TaskQueue["Task Queue / Cache"]
    SyncSvc["Data Sync Service"]
  end

  subgraph "Code_Entities_and_Docker_Services"
    NginxCfg["nginx configuration\n(/etc/nginx/nginx.conf)"]
    RagflowSrvGo["Go backend binary\n(bin/ragflow_server)"]
    AdminSvrGo["Go Admin server mode\n(--admin)"]
    IngestorWorker["Ingestor worker mode\n(--ingestor)"]
    SyncerService["Data syncer mode\n(--syncer)"]
    EntrypointSh["entrypoint.sh script\n(docker/entrypoint.sh)"]
    ElasticSearchSvc["Elasticsearch service\nes01 container"]
    InfinitySvc["Infinity service\ninfinity container"]
    KvrocksSvc["Kvrocks service\nkvrocks container"]
    MinIOSvc["MinIO service\nminio container"]
    MySQLSvc["MySQL service\nmysql container"]
    NATSJetStream["NATS JetStream server\nnats container"]
  end

  UserAPI -->|HTTP 80/443| NginxCfg
  NginxCfg -->|Proxy API requests| RagflowSrvGo
  RagflowSrvGo -->|Metadata persistence| MySQLSvc
  RagflowSrvGo -->|Object Storage API| MinIOSvc
  RagflowSrvGo -->|Cache & State| KvrocksSvc
  RagflowSrvGo -->|Message brokering| NATSJetStream
  RagflowSrvGo -->|Admin API handling| AdminSvrGo
  IngestorWorker -->|Consume ingestion tasks| NATSJetStream
  IngestorWorker -->|Index documents| ElasticSearchSvc
  IngestorWorker -->|Index documents| InfinitySvc
  TaskQueue -->|Cache operations| KvrocksSvc
  SyncSvc -->|Sync data sources| SyncerService
  EntrypointSh -->|Config generation + Service start| RagflowSrvGo
```

Sources:  
[docker/entrypoint.sh:1-190](), [docker/docker-compose-base.yml:1-221](), [Dockerfile:32-53]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ragflow_server.go](cmd/ragflow_server.go)
- [cmd/ragflow_server_deepdoc_test.go](cmd/ragflow_server_deepdoc_test.go)
- [conf/service_conf.yaml](conf/service_conf.yaml)
- [docker/.env](docker/.env)
- [docker/README.md](docker/README.md)
- [docker/docker-compose-base.yml](docker/docker-compose-base.yml)
- [docker/infinity_conf.toml](docker/infinity_conf.toml)
- [docker/service_conf.yaml.template](docker/service_conf.yaml.template)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/common/audit_test.go](internal/common/audit_test.go)
- [internal/common/environments.go](internal/common/environments.go)
- [internal/common/ingest_log.go](internal/common/ingest_log.go)
- [internal/common/ingest_log_test.go](internal/common/ingest_log_test.go)
- [internal/common/model.go](internal/common/model.go)
- [internal/common/stub.go](internal/common/stub.go)
- [internal/deepdoc/parser/pdf/parser_concurrency.go](internal/deepdoc/parser/pdf/parser_concurrency.go)
- [internal/deepdoc/parser/pdf/parser_concurrency_test.go](internal/deepdoc/parser/pdf/parser_concurrency_test.go)
- [internal/deepdoc/parser/pdf/parser_parallel_test.go](internal/deepdoc/parser/pdf/parser_parallel_test.go)
- [internal/handler/system.go](internal/handler/system.go)
- [internal/ingestion/service/execute_memory_task_panic_test.go](internal/ingestion/service/execute_memory_task_panic_test.go)
- [internal/ingestion/service/execute_task_ack_test.go](internal/ingestion/service/execute_task_ack_test.go)
- [internal/ingestion/service/nil_database_guard_test.go](internal/ingestion/service/nil_database_guard_test.go)
- [internal/server/api/server.go](internal/server/api/server.go)
- [internal/server/bootstrap/runtime.go](internal/server/bootstrap/runtime.go)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/config/api_server_config.go](internal/server/config/api_server_config.go)
- [internal/server/config/base.go](internal/server/config/base.go)
- [internal/server/config/deepdoc_config_test.go](internal/server/config/deepdoc_config_test.go)
- [internal/server/config/environments.go](internal/server/config/environments.go)
- [internal/server/config/ingest_log_config_test.go](internal/server/config/ingest_log_config_test.go)
- [internal/server/config/ingestor_config.go](internal/server/config/ingestor_config.go)
- [internal/server/config/ingestor_config_test.go](internal/server/config/ingestor_config_test.go)
- [internal/server/config/stub.go](internal/server/config/stub.go)
- [internal/server/config_getallconfigs_test.go](internal/server/config_getallconfigs_test.go)
- [internal/server/ingestor/server.go](internal/server/ingestor/server.go)
- [internal/service/system.go](internal/service/system.go)
- [pyproject.toml](pyproject.toml)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/uv.lock](sdk/python/uv.lock)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page details RAGFlow's configuration system, describing how environment variables, templated YAML service configurations (`service_conf.yaml.template`), and runtime command-line flags interact. It covers Viper-based parsing in `internal/server/config`, environment variable resolution, and strict precedence rules governing CLI flags, environment variables, and configuration files.

Sources: [docker/service_conf.yaml.template:1-179](), [internal/server/config.go:39-170](), [cmd/ragflow_server.go:103-188]()

---

## Configuration Architecture and Processing Flow

RAGFlow employs a tiered configuration model designed to separate build-time templates, deployment secrets, and runtime overrides. 

```mermaid
graph TB
    subgraph "Tier 1: Environment Variables"
        envfile["docker/.env file"] -- "Defines environment variables for container" --> EnvVars["System Environment Variables"]
        EnvVars -- "Injected at container runtime by Docker Compose" --> Entrypoint["Entrypoint script / container init"]
    end

    subgraph "Tier 2: Service Configuration File"
        template["docker/service_conf.yaml.template"] -- "YAML template with \${VAR} placeholders" --> Entrypoint
        Entrypoint -- "Envvar substitution to produce" --> configyaml["service_conf.yaml (rendered)"]
    end

    subgraph "Tier 3: Runtime Config Load"
        configyaml -- "Parsed by" --> GoConfig["Go: internal/server/config (Viper)"]
    end

    subgraph "Application Components"
        GoConfig --> GoServices["Go native server (cmd/ragflow_server.go)"]
    end
```
Sources: [docker/service_conf.yaml.template:30-38](), [internal/server/config.go:39-68](), [cmd/ragflow_server.go:103-188]()

- **Tier 1:** Environment variables are defined in container environments or configuration files like `docker/.env`.
- **Tier 2:** The template `docker/service_conf.yaml.template` contains environment variable placeholders (e.g., `${MYSQL_DBNAME:-rag_flow}`) which are substituted to generate `service_conf.yaml` [docker/service_conf.yaml.template:30-38]().
- **Tier 3:** The Go server initializes configuration using the `viper` library via initialization routines in `internal/server/config.go`, reading the YAML file and overlaying environment overrides prefixed with `RAGFLOW` [internal/server/config.go:39-68]().

Sources: [docker/service_conf.yaml.template:30-38](), [internal/server/config.go:39-68](), [cmd/ragflow_server.go:103-188]()

---

## Service Configuration File Schema

The concrete runtime configuration file (`conf/service_conf.yaml`) structures parameters into functional subsections parsed by specific loader functions in `internal/server/config` [conf/service_conf.yaml:1-118](), [internal/server/config.go:73-164]().

### Main Configuration Subsections

| Section Key     | Corresponding Go Parser Function        | Description                                       |
|-----------------|-----------------------------------------|---------------------------------------------------|
| `general`       | `ParseGeneralConfig`                    | Global settings like `heartbeat_interval`         |
| `api`           | `ParseAPIServerConfig`                  | API server network bindings and trusted proxies   |
| `admin`         | `ParseAdminConfig`                      | Admin server HTTP host and port bindings          |
| `mysql`         | `ParseDatabaseConfig`                   | Relational metadata database connection settings  |
| `minio`         | `ParseStorageEngineConfig`              | Object storage configuration and credentials      |
| `es` / `os`     | `ParseDocEngineConfig`                  | Document search engine endpoints and authentication|
| `kvrocks`       | `ParseCacheEngineConfig`                | Redis/Kvrocks caching cluster parameters          |
| `nats`          | `ParseQueueEngineConfig`                | NATS message queue broker coordinates             |
| `clickhouse`    | `ParseAnalyticEngineConfig`             | ClickHouse analytics storage configuration        |
| `ingestor`      | `ParseIngestorConfig`                   | Worker count, page parallelism, ONNX concurrency  |

Sources: [conf/service_conf.yaml:1-118](), [internal/server/config.go:73-164]()

---

## Viper Parsing and Runtime Resolution

The configuration parsing engine is implemented in `internal/server/config.go` and its sub-packages. When configuration initialization executes:

1. A new `viper.Viper` instance is instantiated [internal/server/config.go:39-50]().
2. The config file path is resolved explicitly via `configPath` or falls back to searching default search paths for `service_conf.yaml` [internal/server/config.go:45-54]().
3. Environment variables are automatically enabled with the `RAGFLOW` prefix and dot-to-underscore key replacement [internal/server/config.go:56-59]().
4. Subsections are parsed into strongly-typed structures using dedicated handlers.

### Concurrency and Port Resolution

Specialized getters handle hierarchical validation and bounds checking, merging config-file values with explicit command-line pointers (`*int` or `*string`) [cmd/ragflow_server.go:110-188]().

```mermaid
graph TD
    CLI["CLI Flag Pointer"] --> CheckCLI{Is CLI flag set?}
    CheckCLI -->|Yes| UseCLI["Use CLI Flag Value"]
    CheckCLI -->|No| CheckEnv["Consult Viper / Environment"]
    CheckEnv --> CheckFile["Read YAML File Key"]
    CheckFile --> Fallback["Fall Back to Hardcoded Default"]
    UseCLI --> Validate["Validate against Allowed Bounds"]
    CheckFile --> Validate
    Fallback --> Validate
```
Sources: [internal/server/config.go:39-164](), [cmd/ragflow_server.go:110-188]()

Sources: [internal/server/config.go:39-164](), [cmd/ragflow_server.go:110-188]()

---

## Configuration Precedence

RAGFlow enforces a strict precedence hierarchy across configuration inputs, ensuring that operator overrides at runtime take immediate effect without modifying files:

| Precedence Order | Source Tier | Description & Code Handler |
|------------------|-------------|----------------------------|
| **1 (Highest)**  | **CLI Flags** | Parsed in `cmd/ragflow_server.go` via `parseArgsFrom` (e.g., `--port`, `--log-level`, `--deepdoc-inference-concurrency`) [cmd/ragflow_server.go:110-188]() |
| **2**            | **Environment Variables** | Automatically parsed via Viper `AutomaticEnv` with `RAGFLOW_` prefix or checked via `os.Getenv` |
| **3**            | **Configuration File** | Rendered YAML values from `service_conf.yaml` parsed via sub-config functions [internal/server/config.go:73-164]() |
| **4 (Lowest)**   | **Hardcoded Defaults** | Built-in defaults defined in config initializers |

Sources: [cmd/ragflow_server.go:110-188](), [internal/server/config.go:73-164]()

---

## Natural Language Space to Code Entity Mapping

The following diagrams bridge natural language configuration concepts to their concrete representations in the codebase.

### Diagram 1: Infrastructure and Storage Bindings

```mermaid
graph LR
    NL_MySQL["\"MySQL Metadata Password\""] --> ENV_MySQL["RAGFLOW_MYSQL_PASSWORD"]
    NL_MinIO["\"MinIO Object Storage Host\""] --> ENV_MinIO["RAGFLOW_MINIO_HOST"]
    NL_NATS["\"NATS Queue Port\""] --> ENV_NATS["RAGFLOW_NATS_PORT"]

    ENV_MySQL --> Template["docker/service_conf.yaml.template"]
    ENV_MinIO --> Template
    ENV_NATS --> Template

    Template --> Yaml["conf/service_conf.yaml"]

    Yaml --> Parser["server.Init()"]

    Parser --> DaoStruct["internal/dao packages"]
    Parser --> StorageStruct["storage packages"]
    Parser --> EngineStruct["internal/engine packages"]
```
Sources: [docker/service_conf.yaml.template:30-113](), [internal/server/config.go:39-108]()

Sources: [docker/service_conf.yaml.template:30-113](), [internal/server/config.go:39-108]()

### Diagram 2: Runtime Execution and Concurrency Parameters

```mermaid
graph LR
    NL_Workers["\"Ingestor Worker Count\""] --> CLI_Workers["--ingestor-concurrent-workers"]
    NL_DeepDoc["\"DeepDoc Inference Concurrency\""] --> CLI_DeepDoc["--deepdoc-inference-concurrency"]
    NL_Port["\"API Server Port\""] --> CLI_Port["--port / -p"]

    CLI_Workers --> ServerArgs["bootstrap.ServerArgs struct"]
    CLI_DeepDoc --> ServerArgs
    CLI_Port --> ServerArgs

    ServerArgs --> Resolver["parseArgsFrom() / config package"]
    Resolver --> IngestorCfg["config.IngestorConfig"]
    Resolver --> ApiServerCfg["config.APIServerConfig"]

    IngestorCfg --> WorkerRuntime["internal/server/ingestor worker pool"]
    ApiServerCfg --> GinRouter["gin.Engine bind address"]
```
Sources: [cmd/ragflow_server.go:110-188](), [internal/server/config/environments.go:1-10]()

Sources: [cmd/ragflow_server.go:110-188](), [internal/server/config/environments.go:1-10]()

---

# Page: Document Engine Selection

# Document Engine Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/infinity_mapping.json](conf/infinity_mapping.json)
- [internal/engine/elasticsearch/chunk.go](internal/engine/elasticsearch/chunk.go)
- [internal/engine/elasticsearch/chunk_helpers_test.go](internal/engine/elasticsearch/chunk_helpers_test.go)
- [internal/engine/elasticsearch/chunk_test.go](internal/engine/elasticsearch/chunk_test.go)
- [internal/engine/elasticsearch/metadata.go](internal/engine/elasticsearch/metadata.go)
- [internal/engine/elasticsearch/metadata_bulk_test.go](internal/engine/elasticsearch/metadata_bulk_test.go)
- [internal/engine/infinity/chunk.go](internal/engine/infinity/chunk.go)
- [internal/engine/infinity/chunk_transform_test.go](internal/engine/infinity/chunk_transform_test.go)
- [internal/engine/infinity/client.go](internal/engine/infinity/client.go)
- [internal/engine/infinity/client_test.go](internal/engine/infinity/client_test.go)
- [internal/engine/infinity/common.go](internal/engine/infinity/common.go)
- [internal/engine/infinity/document.go](internal/engine/infinity/document.go)
- [internal/engine/infinity/integration_test.go](internal/engine/infinity/integration_test.go)
- [internal/engine/infinity/metadata.go](internal/engine/infinity/metadata.go)
- [internal/engine/infinity/sql_test.go](internal/engine/infinity/sql_test.go)
- [internal/ingestion/knowledge_compile/wiki_map_store.go](internal/ingestion/knowledge_compile/wiki_map_store.go)
- [internal/ingestion/knowledge_compile/wiki_map_store_test.go](internal/ingestion/knowledge_compile/wiki_map_store_test.go)
- [internal/service/nlp/reranker.go](internal/service/nlp/reranker.go)
- [internal/service/nlp/retrieval.go](internal/service/nlp/retrieval.go)
- [internal/service/nlp/retrieval_test.go](internal/service/nlp/retrieval_test.go)
- [internal/utility/path.go](internal/utility/path.go)

</details>



## Purpose and Scope
This page details the technical selection, architecture, and configuration of document engines supported by RAGFlow's Go backend. Document engines provide the foundational polyglot storage layer for unstructured chunk indexing, hybrid search (combining lexical full-text matching with dense vector kNN similarity), and structured metadata filtering.

---

## 1. Engine Abstraction and Interface

RAGFlow decouples the retrieval pipeline from physical database implementations by routing all operations through the `DocEngine` interface in `internal/engine/types/`. Concrete drivers implement indexing, searching, and metadata persistence for backends such as Elasticsearch, Infinity, OpenSearch, and OceanBase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_ABBR["Document Engine Abstraction Interface"]
        NL_ES["Elasticsearch Document Backend"]
        NL_INF["Infinity Vector Database Backend"]
    end

    subgraph "Code Entity Space"
        CE_IFACE["internal/engine/types.DocEngine"]
        CE_ES["internal/engine/elasticsearch.Engine\n[internal/engine/elasticsearch/chunk.go:54-152]()"]
        CE_INF["internal/engine/infinity.Engine\n[internal/engine/infinity/chunk.go:61-69]()"]
    end

    NL_ABBR --> CE_IFACE
    NL_ES --> CE_ES
    NL_INF --> CE_INF

    CE_IFACE -.-> CE_ES
    CE_IFACE -.-> CE_INF
```
Sources: [internal/engine/elasticsearch/chunk.go:54-152](), [internal/engine/infinity/chunk.go:61-69]()

---

## 2. Supported Document Engines and Tradeoffs

| Engine | Key Use Cases | Main Implementation Package |
| :--- | :--- | :--- |
| **Elasticsearch** | Mature full-text lexical search, robust clustering and scaling | `internal/engine/elasticsearch` |
| **Infinity** | High-performance columnar vector similarity and table analytics | `internal/engine/infinity` |
| **OpenSearch** | AWS-compatible fork with native hybrid search extensions | `internal/engine/opensearch` |
| **OceanBase** | Distributed SQL relational store with native vector indexing | `internal/engine/oceanbase` |
| **SereneDB** | High-performance analytical storage variant | `internal/engine/serenedb` |

Sources: [internal/engine/elasticsearch/chunk.go:54-195](), [internal/engine/infinity/chunk.go:53-196]()

### Elasticsearch Implementation Details
`internal/engine/elasticsearch.Engine` manages indices via `CreateChunkStore` [internal/engine/elasticsearch/chunk.go:54-152]() and `CreateMetadataStore` [internal/engine/elasticsearch/metadata.go:39-87](). It distinguishes between interactive reads and bulk ingestion writes through explicit refresh semantics:
- **`InsertChunks`**: Forces `"wait_for"` refresh synchronization so subsequent administrative or debug API reads see committed chunks immediately [internal/engine/elasticsearch/chunk.go:154-163]().
- **`InsertChunksNoRefresh`**: Omits the refresh parameter to let chunks become visible on the index's standard refresh cycle (defaulting to `1000ms`), maximizing bulk ingestion throughput [internal/engine/elasticsearch/chunk.go:165-176]().

Sources: [internal/engine/elasticsearch/chunk.go:54-195](), [internal/engine/elasticsearch/metadata.go:39-87]()

### Infinity Implementation Details
`internal/engine/infinity.Engine` interacts with Infinity database instances using connection pools [internal/engine/infinity/client.go]() and dynamic table schemas.
- **Dynamic Schema Migration:** When embedding models change or new parser configurations are applied, `CreateChunkStore` checks column existence and adds missing vector dimensions (`q_<dim>_vec`) or table-parser columns (`chunk_data`) on the fly [internal/engine/infinity/chunk.go:135-174]().
- **Field Transformations:** `transformChunkFields` maps ingestion-emitted fields (such as `content_with_weight` or `question_kwd`) to Infinity's base column schema [conf/infinity_mapping.json:1-97]().

Sources: [conf/infinity_mapping.json:1-97](), [internal/engine/infinity/chunk.go:53-196]()

---

## 3. Index Mappings and Schema Definitions

Document engines utilize JSON mapping configurations to govern tokenizers, analyzers, and vector dimensions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_MAPPING["JSON Schema Mapping Definitions"]
        NL_META["Tenant Metadata Store Creation"]
    end

    subgraph "Code Entity Space"
        CE_PATH["internal/utility.FindConfFileInProject\n[internal/utility/path.go]()"]
        CE_ES_META["internal/engine/elasticsearch.Engine.CreateMetadataStore\n[internal/engine/elasticsearch/metadata.go:39-87]()"]
        CE_INF_CHUNK["internal/engine/infinity.Engine.CreateChunkStore\n[internal/engine/infinity/chunk.go:61-69]()"]
    end

    NL_MAPPING --> CE_PATH
    NL_META --> CE_ES_META
    NL_META --> CE_INF_CHUNK

    CE_PATH -.-> CE_ES_META
    CE_PATH -.-> CE_INF_CHUNK
```
Sources: [internal/engine/elasticsearch/metadata.go:39-87](), [internal/engine/infinity/chunk.go:61-69]()

Key schema components mapped in `conf/infinity_mapping.json` include:
- **Identifiers:** `id`, `doc_id`, and `kb_id` for scoping chunks to documents and knowledge bases [conf/infinity_mapping.json:2-4]().
- **Lexical Content:** `content` fields configured with analyzers like `rag-coarse`, `rag-fine`, and `sparsegram-3-12-fold` [conf/infinity_mapping.json:17]().
- **Dense Vectors:** Dynamically sized float vectors (`q_<dim>_vec`) storing embedding outputs.
- **Scoring Boosts:** `tag_feas` configured as `rank_features` to support tag-based numeric boosting [conf/infinity_mapping.json:32]().

Sources: [conf/infinity_mapping.json:1-97]()

---

## 4. Search and Ingestion Execution Data Flow

The following sequence diagram illustrates the interaction between retrieval/ingestion services, connection pooling, and the underlying document engine physical storage:

```mermaid
sequenceDiagram
    participant Pipeline as "Ingestion Pipeline / Retrieval Service"
    participant Engine as "engine.DocEngine\n[internal/engine/infinity/chunk.go]"
    participant Client as "infinityClient Pool\n[internal/engine/infinity/client.go]"
    participant Backend as "Physical Document Store"

    Pipeline->>Engine: CreateChunkStore / InsertChunks / Search
    Engine->>Client: checkoutDatabase(ctx)
    Client-->>Engine: *infinity.Database / Connection
    Engine->>Backend: Execute Table Schema / Insert / KNN Search
    Backend-->>Engine: Return Rows / Search DataFrame / Hits
    Engine-->>Pipeline: Return Processed Results
```
Sources: [internal/engine/infinity/chunk.go:61-69]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sep-tests.yml](.github/workflows/sep-tests.yml)
- [Dockerfile](Dockerfile)
- [build.sh](build.sh)
- [cmd/ragflow-cli.go](cmd/ragflow-cli.go)
- [deps/Dockerfile](deps/Dockerfile)
- [deps/download_deps.py](deps/download_deps.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docker/launch_backend_service.sh](docker/launch_backend_service.sh)
- [internal/agent/component/runtime_wire.go](internal/agent/component/runtime_wire.go)
- [internal/cli/README.md](internal/cli/README.md)
- [internal/development.md](internal/development.md)
- [tools/scripts/INSTALL_SCRIPTS_README.md](tools/scripts/INSTALL_SCRIPTS_README.md)
- [tools/scripts/convert_deepdoc_model.py](tools/scripts/convert_deepdoc_model.py)
- [tools/scripts/download_dev_deps.py](tools/scripts/download_dev_deps.py)
- [tools/scripts/install.ps1](tools/scripts/install.ps1)
- [tools/scripts/install.sh](tools/scripts/install.sh)
- [tools/scripts/test_download_dev_deps.py](tools/scripts/test_download_dev_deps.py)

</details>



## Purpose and Scope

This page documents the build system, package management, native library compilation, containerization, and CI/CD pipelines for RAGFlow. It details how Go binaries (`bin/ragflow_server` and `bin/ragflow-cli`), C++ native components (`internal/binding/cpp`), Python runtime environments, and prebuilt dependency images (`ragflow_deps`) are constructed, tested, and released `[build.sh:1-151]()`, `[.github/workflows/release.yml:1-193]`, `[.github/workflows/sep-tests.yml:1-140]()`.

Sources: `[build.sh:1-151]()`, `[.github/workflows/release.yml:1-193]()`, `[.github/workflows/sep-tests.yml:1-140]()`

---

## Multi-Stage Docker Build and `ragflow_deps` Image

RAGFlow’s `Dockerfile` uses multi-stage builds to separate build toolchains from runtime execution environments, minimizing final image footprint and leveraging pre-seeded asset caches from the `infiniflow/ragflow_deps` image `[Dockerfile:1-136]()`.

### Build Stages and Data Flow

```mermaid
graph TD
  BaseStage["ubuntu:24.04"] --> BuildEnv["Dockerfile:base"]
  PreDownloaded["infiniflow/ragflow_deps"] -.->|"Mount /huggingface.co"| BuildEnv
  BuildEnv --> TargetArtifacts["Dockerfile:RUN deepdoc & tokenizers"]

  subgraph "CodeEntitySpace"
    DeepDocSetup["Dockerfile:RUN tar --extract deepdoc"]
    TokenizerCopy["Dockerfile:RUN cp cl100k_base.tiktoken"]
    FontSetup["Dockerfile:RUN cp NotoSansCJKsc-VF.ttf"]
  end

  BuildEnv --> DeepDocSetup
  BuildEnv --> TokenizerCopy
  BuildEnv --> FontSetup
```
*Diagram 1: Multi-stage Docker build data flow bridging system stages to `Dockerfile` instructions.*

- **Dependency Pre-caching**: The `infiniflow/ragflow_deps` image supplies DeepDoc ONNX `.ort` weights, embedding tokenizer assets, the `cl100k_base.tiktoken` BPE table, and the Noto Sans CJK font via Docker build mounts `[Dockerfile:33-94]()`.
- **Resource Placement**: Files are placed into `/ragflow/internal/rag/res/deepdoc/` and `/ragflow/deps/` so that runtime loaders find them without network downloads at startup `[Dockerfile:32-84]()`.

Sources: `[Dockerfile:1-136]()`, `[deps/download_deps.py:1-46]()`

---

## Native Component Compilation (`build.sh`) and Local-Dev Downloaders

The `build.sh` script orchestrates native library checks, C++ tokenizer compilation, and Go binary linking `[build.sh:1-151]()`, `[internal/development.md:1-126]()`.

### Build Script Architecture and Execution Flow

```mermaid
graph TD
  Start["build.sh"] --> DetectPlatform["detect_target_platform()"]
  DetectPlatform --> CheckCache["SYSTEM_DEPS=/opt/ragflow-native-libs"]
  CheckCache -->|Missing| PromptDownload["tools/scripts/download_dev_deps.py"]
  CheckCache -->|Found| AssetMap["office_oxide_asset() & pdfium_asset()"]
  AssetMap --> CompileCPP["CMake Build internal/binding/cpp"]
  CompileCPP --> LinkGo["go build bin/ragflow_server bin/ragflow-cli"]

  subgraph "CodeEntitySpace"
    DetectPlatform["build.sh:detect_target_platform()"]
    CheckCache["build.sh:SYSTEM_DEPS"]
    PromptDownload["download_dev_deps.py"]
    AssetMap["build.sh:office_oxide_asset()"]
    CompileCPP["build.sh:BUILD_DIR"]
    LinkGo["build.sh:RAGFLOW_SERVER_BINARY"]
  end
```
*Diagram 2: Code entity flow within `build.sh` and `download_dev_deps.py` mapping native dependency checks to Go binary compilation.*

- **Native Dependencies Cache Checking**: Looks for static libraries in `/opt/ragflow-native-libs` and `~/ragflow-native-libs` via system seed checks `[build.sh:45-79]()`.
- **Target Platform Resolution**: `detect_target_platform()` identifies target OS and architecture, mapping them via helper functions like `office_oxide_asset()` and `pdfium_asset()` `[build.sh:80-118]()`.
- **C++ Tokenizer Compilation**: Compiles `internal/binding/cpp` using CMake and Clang with static PCRE2 linkage `[build.sh:20-21]()`.
- **Go Binary Build**: Builds `bin/ragflow_server` and `bin/ragflow-cli` with version injection and static ONNX Runtime linkage `[build.sh:22-34]()`.

Sources: `[build.sh:1-151]()`, `[internal/development.md:1-126]()`, `[tools/scripts/download_dev_deps.py:1-110]()`

---

## Go Module Layout, CGO, and ONNX Runtime Linkage

- The root `go.mod` manages Go dependencies, including `github.com/infiniflow/onnxruntime_go` `[.github/workflows/sep-tests.yml:33-39]()`.
- CGO is enabled for server builds, linking static ONNX Runtime archives (`libonnxruntime.a`) via custom link flags and resolving `OrtGetApiBase` dynamically via `dlopen(NULL)` `[build.sh:72-79]()`, `[internal/development.md:123-139]()`.
- Native archives like `liboffice_oxide.a`, `libpdfium.a`, and `libpdf_oxide.a` are statically linked using versioned paths derived from `go.mod` `[build.sh:50-71]()`.

Sources: `[build.sh:50-79]()`, `[.github/workflows/sep-tests.yml:33-39]()`, `[internal/development.md:123-139]()`

---

## Container Launch and Entrypoint Behavior (`docker/entrypoint.sh`)

The container runtime initialization is managed by `docker/entrypoint.sh`, which parses arguments, substitutes environment variables into configuration templates, executes database migrations, and supervises server processes `[docker/entrypoint.sh:1-190]()`.

- **Argument Parsing**: Supports flags such as `--disable-api-server`, `--disable-ingestor`, `--disable-syncer`, `--init-superuser`, and `--init-model-provider-tables` `[docker/entrypoint.sh:38-73]()`.
- **Template Substitution**: Reads `service_conf.yaml.template`, replaces environment variables supporting default fallbacks (`${VAR:-default}`), and writes `service_conf.yaml` `[docker/entrypoint.sh:78-97]()`.
- **Migration and Process Supervision**: Executes standalone migrations via `bin/ragflow_server --migrate` and runs backend services (`--api`, `--admin`, `--syncer`, `--ingestor`) under a retry wrapper loop `[docker/entrypoint.sh:105-188]()`.

Sources: `[docker/entrypoint.sh:1-190]()`

---

## CI/CD Pipelines (GitHub Actions)

RAGFlow utilizes GitHub Actions for automated preflight checks, testing, and multi-platform release publishing.

- `.github/workflows/sep-tests.yml`: Handles concurrency control, change detection, and parallel test execution across backends, setting `GOPRIVATE: github.com/infiniflow/onnxruntime_go` for private dependency resolution `[.github/workflows/sep-tests.yml:1-140]()`.
- `.github/workflows/release.yml`: Cross-compiles `ragflow-cli` for Linux, macOS, and Windows across `amd64` and `arm64` architectures, injecting version and commit linker flags `[.github/workflows/release.yml:82-193]()`.

Sources: `[.github/workflows/sep-tests.yml:1-140]()`, `[.github/workflows/release.yml:82-193]()`

---

## Installation and Utility Scripts (`tools/scripts`)

- `tools/scripts/install.sh`: Bash installer for Linux and macOS that configures `uv`, verifies checksums, and installs `ragflow-cli`.
- `tools/scripts/install.ps1`: PowerShell counterpart for Windows environments.
- `tools/scripts/download_dev_deps.py`: Python script providing local-dev dependency provisioning for native static libraries and DeepDoc `.ort` weights `[tools/scripts/download_dev_deps.py:1-67]()`.

Sources: `[tools/scripts/download_dev_deps.py:1-67]()`

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ragflow_server.go](cmd/ragflow_server.go)
- [cmd/ragflow_server_deepdoc_test.go](cmd/ragflow_server_deepdoc_test.go)
- [conf/service_conf.yaml](conf/service_conf.yaml)
- [docker/service_conf.yaml.template](docker/service_conf.yaml.template)
- [internal/common/audit_test.go](internal/common/audit_test.go)
- [internal/common/ingest_log.go](internal/common/ingest_log.go)
- [internal/common/ingest_log_test.go](internal/common/ingest_log_test.go)
- [internal/common/model.go](internal/common/model.go)
- [internal/common/stub.go](internal/common/stub.go)
- [internal/deepdoc/parser/pdf/parser_concurrency.go](internal/deepdoc/parser/pdf/parser_concurrency.go)
- [internal/deepdoc/parser/pdf/parser_concurrency_test.go](internal/deepdoc/parser/pdf/parser_concurrency_test.go)
- [internal/deepdoc/parser/pdf/parser_parallel_test.go](internal/deepdoc/parser/pdf/parser_parallel_test.go)
- [internal/handler/system.go](internal/handler/system.go)
- [internal/ingestion/service/execute_memory_task_panic_test.go](internal/ingestion/service/execute_memory_task_panic_test.go)
- [internal/ingestion/service/execute_task_ack_test.go](internal/ingestion/service/execute_task_ack_test.go)
- [internal/ingestion/service/nil_database_guard_test.go](internal/ingestion/service/nil_database_guard_test.go)
- [internal/server/api/server.go](internal/server/api/server.go)
- [internal/server/bootstrap/runtime.go](internal/server/bootstrap/runtime.go)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/config/api_server_config.go](internal/server/config/api_server_config.go)
- [internal/server/config/base.go](internal/server/config/base.go)
- [internal/server/config/deepdoc_config_test.go](internal/server/config/deepdoc_config_test.go)
- [internal/server/config/ingest_log_config_test.go](internal/server/config/ingest_log_config_test.go)
- [internal/server/config/ingestor_config.go](internal/server/config/ingestor_config.go)
- [internal/server/config/ingestor_config_test.go](internal/server/config/ingestor_config_test.go)
- [internal/server/config/stub.go](internal/server/config/stub.go)
- [internal/server/config_getallconfigs_test.go](internal/server/config_getallconfigs_test.go)
- [internal/server/ingestor/server.go](internal/server/ingestor/server.go)
- [internal/service/system.go](internal/service/system.go)

</details>



## Purpose and Scope

This document provides a high-level overview of RAGFlow’s backend architecture and internal design patterns. It focuses on the backend’s core structural components, highlighting the interactions among the API servers, service layers, task execution infrastructure, storage subsystems, the harness agent framework, and native integrations. Each subsection introduces a major subsystem and links to dedicated child pages that cover detailed implementation specifics and configuration.

For detailed information, refer to the following child pages:  
- [Go Server Modes and Bootstrap](#3.1) — Command-line modes and startup logic in `cmd/ragflow_server.go`  
- [Data Storage Architecture](#3.2) — Multi-storage backend including metadata, document engines, object stores, caches, and analytics  
- [Task Queue and Asynchronous Execution](#3.3) — Task lifecycle management using NATS JetStream, worker concurrency, and progress tracking  
- [Harness Agent Framework](#3.4) — Graph-based agent execution engine, middleware, and event replay system  
- [Native Components and CGO Bindings](#3.5) — Native tokenizer library, ONNX Runtime integration, PDF native parsing, and CGO fallback handling  

---

## High-Level Backend Architecture Overview

RAGFlow’s backend is primarily implemented in Go, structured around a single multi-mode binary `ragflow_server` that can run in various roles: API server, admin server, ingestion worker, syncer, deep document processing engine, and migration tool [cmd/ragflow_server.go:56-102]().

### Core Backend Components

```mermaid
graph TB
subgraph "ServerBinary"
API["API Mode --api"]
Admin["Admin Mode --admin"]
Ingestor["Ingestor Mode --ingestor"]
Syncer["Syncer Mode --syncer"]
DeepDoc["DeepDoc Mode --deepdoc"]
Migrate["Migrate Mode --migrate"]
end

API --> GinRouter["Gin HTTP Router"]
Admin --> AdminRouter["Admin Router internal/server/admin/server.go"]

GinRouter --> Handlers["API Handlers"]
AdminRouter --> AdminHandlers["Admin Handlers internal/admin"]

Ingestor --> TaskProcessing["Task Queue Consumption"]
Syncer --> DataSync["Data Source Connectors"]

DeepDoc --> Inference["ONNX Runtime Inference"]

API --> ServiceLayer["Business Logic Layer internal/service"]
Admin --> ServiceLayer
Ingestor --> ServiceLayer
Syncer --> ServiceLayer
DeepDoc --> ServiceLayer

ServiceLayer --> StorageLayer["Data Persistence"]
StorageLayer --> RDBMS["MySQL Metadata internal/dao"]
StorageLayer --> DocEngines["Document Engines Elasticsearch/Infinity"]
StorageLayer --> ObjectStores["Object Storage MinIO/S3"]
StorageLayer --> CacheLayer["Kvrocks Cache internal/engine/kvrocks"]
StorageLayer --> Analytics["ClickHouse Analytics"]

ServiceLayer --> TaskQueue["Task Queue NATS JetStream"]
TaskQueue --> WorkerNodes["Asynchronous Workers"]

ServiceLayer --> HarnessAgent["Harness Framework internal/harness"]
HarnessAgent --> AgentCore["AgentCore ADK"]
```

Sources:  
[cmd/ragflow_server.go:56-102]()  
[conf/service_conf.yaml:1-126]()

---

## Subsystem Summaries and Relations

### 3.1 Go Server Modes and Bootstrap

RAGFlow backend runs as a multi-mode Go server from a single executable (`bin/ragflow_server`) configured by command-line flags processed in `parseArgsFrom` and Viper configuration management [cmd/ragflow_server.go:56-103](), [internal/server/config.go:40-165](). The supported modes include:

- `--api`: Starts the HTTP API server exposing backend REST endpoints for clients [cmd/ragflow_server.go:99-101]().  
- `--admin`: Runs the admin server for management and monitoring functions.  
- `--ingestor`: Launches ingestion workers processing document ingestion tasks asynchronously.  
- `--syncer`: Runs source synchronization jobs to keep datasets updated from external connectors.  
- `--deepdoc`: Activates specialized in-process deep document parsing using ONNX Runtime.  
- `--migrate`: Performs database migrations and exits.

Each mode shares common libraries for logging, configuration (`internal/server/config.go`), and graceful shutdown.

For details, see [Go Server Modes and Bootstrap](#3.1).

Sources:  
[cmd/ragflow_server.go:56-103]()  
[internal/server/config.go:40-165]()

---

### 3.2 Data Storage Architecture

RAGFlow employs polyglot persistence to fulfill varied data needs:

- **Metadata Databases:** MySQL, PostgreSQL, OceanBase store structured metadata such as users, tenants, datasets, and ingestion task states via DAOs in `internal/dao` [conf/service_conf.yaml:30-78]().  
- **Document Engines:** Pluggable search backends support vector and text indexing including Elasticsearch, Infinity, OpenSearch, OceanBase, and SereneDB [conf/service_conf.yaml:45-70]().  
- **Object Storage:** Object stores like MinIO, Amazon S3, Alibaba OSS, Google Cloud Storage, and Azure Blob Storage handle file blobs [conf/service_conf.yaml:39-44]().  
- **Kvrocks Cache:** A Redis-compatible in-memory store for caching, locking, and fast state reads [conf/service_conf.yaml:82-86]().  
- **ClickHouse Analytics:** Columnar OLAP database used for efficient logging and analytics [conf/service_conf.yaml:90-95]().

For details, see [Data Storage Architecture](#3.2).

Sources:  
[conf/service_conf.yaml:30-95]()  
[internal/server/config.go:191-225]()

---

### 3.3 Task Queue and Asynchronous Execution

To separate synchronous API request latency from heavy ingestion workloads, RAGFlow uses **NATS JetStream** as the task distribution middleware:

- Document ingestion and indexing tasks are published to NATS JetStream streams [conf/service_conf.yaml:87-89]().  
- Ingestor workers, launched using `--ingestor`, consume tasks with concurrency controls (`concurrent_workers`, `page_concurrency`) configured in `IngestorConfig` [conf/service_conf.yaml:103-123]().  
- Task state, heartbeats, and progress reporting ensure reliable tracking and task lifecycle management [conf/service_conf.yaml:1-2]().

For details, see [Task Queue and Asynchronous Execution](#3.3).

Sources:  
[conf/service_conf.yaml:1-3,87-123]()

---

### 3.4 Harness Agent Framework

The dynamic agent framework lives under `internal/harness` and powers conversation agents, retrieval-augmented generation, and multi-step workflows:

- Implements a Bulk Synchronous Parallel (BSP) Pregel-style graph engine to run component graphs representing agent workflows.  
- The `AgentCore` ADK defines primitives for agent nodes and state transitions.  
- Includes the `ReActAgent` supporting reasoning loops integrating tools, retrieval, and generation in iterative cycles.  
- Provides event logging, replay, and push-driven agent loop middleware.

For details, see [Harness Agent Framework](#3.4).

Sources:  
[cmd/ragflow_server.go:36-50]()

---

### 3.5 Native Components and CGO Bindings

To boost performance for critical parsing and inference workloads, RAGFlow integrates native code with CGO bindings:

- **RAGAnalyzer:** A C++ tokenizer library exposed in Go under `internal/binding` for efficient tokenization adapted for RAG tasks [internal/server/api/server.go:67-74]().  
- **ONNX Runtime Wrappers:** RAGFlow loads and runs ONNX models for OCR, layout analysis, and table recognition [conf/service_conf.yaml:116-131]().  
- **Native PDF Libraries:** Supplement document parsing with fast localized native libraries.  
- CGO build tags support no-CGO fallbacks allowing builds without native dependencies.

For details, see [Native Components and CGO Bindings](#3.5).

Sources:  
[internal/server/api/server.go:67-74]()  
[conf/service_conf.yaml:116-131]()

---

# Appendix: Code Entity Mapping

## Mapping Configuration and Bootstrap to Code Entities

```mermaid
graph LR
subgraph "NaturalLanguageSpace"
CommandLineArguments["CommandLineArguments"]
ConfigParser["ConfigurationParser"]
ServerBootstrap["ServerBootstrapAndConfigInit"]
end

subgraph "CodeEntitySpace"
ParseArgs["parseArgsFrom"]
ServerInit["server.Init"]
ApiRun["api.Run"]
end

CommandLineArguments --> ParseArgs
ConfigParser --> ServerInit
ServerBootstrap --> ApiRun
```

Sources:  
[cmd/ragflow_server.go:103-188]()  
[internal/server/config.go:40-170]()  
[internal/server/api/server.go:66-96]()

## Mapping Subsystems to Code Entities

```mermaid
graph LR
subgraph "NaturalLanguageSpace"
SysConfig["SystemConfigurationStruct"]
IngestorConcurrency["IngestorConcurrencyRules"]
SystemServiceHealth["SystemServiceHealthz"]
LogConfiguration["LogConfigurationAndLevelResolution"]
end

subgraph "CodeEntitySpace"
ConfigStruct["Config"]
ResolveIngestor["ParseIngestorConfig"]
HealthzHandler["Healthz"]
LogCfg["GetLogLevel"]
end

SysConfig --> ConfigStruct
IngestorConcurrency --> ResolveIngestor
SystemServiceHealth --> HealthzHandler
LogConfiguration --> LogCfg
```

Sources:  
[internal/server/config.go:119-122]()  
[internal/handler/system.go:60-67,119-127]()

---

# Page: Go Server Modes and Bootstrap

# Go Server Modes and Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ragflow_server.go](cmd/ragflow_server.go)
- [cmd/ragflow_server_deepdoc_test.go](cmd/ragflow_server_deepdoc_test.go)
- [conf/service_conf.yaml](conf/service_conf.yaml)
- [docker/service_conf.yaml.template](docker/service_conf.yaml.template)
- [internal/common/audit_test.go](internal/common/audit_test.go)
- [internal/common/ingest_log.go](internal/common/ingest_log.go)
- [internal/common/ingest_log_test.go](internal/common/ingest_log_test.go)
- [internal/common/model.go](internal/common/model.go)
- [internal/common/stub.go](internal/common/stub.go)
- [internal/deepdoc/parser/pdf/parser_concurrency.go](internal/deepdoc/parser/pdf/parser_concurrency.go)
- [internal/deepdoc/parser/pdf/parser_concurrency_test.go](internal/deepdoc/parser/pdf/parser_concurrency_test.go)
- [internal/deepdoc/parser/pdf/parser_parallel_test.go](internal/deepdoc/parser/pdf/parser_parallel_test.go)
- [internal/handler/system.go](internal/handler/system.go)
- [internal/ingestion/service/execute_memory_task_panic_test.go](internal/ingestion/service/execute_memory_task_panic_test.go)
- [internal/ingestion/service/execute_task_ack_test.go](internal/ingestion/service/execute_task_ack_test.go)
- [internal/ingestion/service/nil_database_guard_test.go](internal/ingestion/service/nil_database_guard_test.go)
- [internal/server/api/server.go](internal/server/api/server.go)
- [internal/server/bootstrap/runtime.go](internal/server/bootstrap/runtime.go)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/config/api_server_config.go](internal/server/config/api_server_config.go)
- [internal/server/config/base.go](internal/server/config/base.go)
- [internal/server/config/deepdoc_config_test.go](internal/server/config/deepdoc_config_test.go)
- [internal/server/config/ingest_log_config_test.go](internal/server/config/ingest_log_config_test.go)
- [internal/server/config/ingestor_config.go](internal/server/config/ingestor_config.go)
- [internal/server/config/ingestor_config_test.go](internal/server/config/ingestor_config_test.go)
- [internal/server/config/stub.go](internal/server/config/stub.go)
- [internal/server/config_getallconfigs_test.go](internal/server/config_getallconfigs_test.go)
- [internal/server/ingestor/server.go](internal/server/ingestor/server.go)
- [internal/service/system.go](internal/service/system.go)

</details>



This leaf page details the startup, bootstrap process, and operational modes of the Go server binary in RAGFlow, implemented in `cmd/ragflow_server.go`. It explains command-line argument parsing via `parseArgsFrom` [cmd/ragflow_server.go:103-154](), Viper configuration initialization via `server.Init` [internal/server/config.go:40-170](), runtime modes (`--api`, `--admin`, `--ingestor`, `--syncer`, `--deepdoc`, `--migrate`), profiling support via `startPProf` [cmd/ragflow_server.go:73-85](), concurrency flags, and signal-based graceful shutdown.

---

## Overview and Runtime Modes

The entrypoint binary `ragflow_server` supports multiple mutually exclusive server modes configured via command-line flags (`cmd/ragflow_server.go:146-148`):

- `--api`: Starts the core user-facing REST API server (`internal/server/api/server.go`).
- `--admin`: Starts the administrative control plane server (`internal/server/admin/server.go`).
- `--ingestor`: Starts the background NATS worker pool for ingestion tasks (`internal/server/ingestor/server.go`).
- `--syncer`: Starts the external file synchronization service (`internal/server/syncer/server.go`).
- `--deepdoc`: Starts the standalone or embedded DeepDoc document layout, OCR, and table recognition inference backend (`internal/server/deepdoc/server.go`).
- `--migrate`: Executes database migrations and terminates.

Standalone DeepDoc inference servers (CPU, GPU, or Ascend variants) are detected using `isStandaloneDeepDocServer` [cmd/ragflow_server.go:57-61](), which checks against `common.ServerTypeDeepDocCPU`, `common.ServerTypeDeepDocGPU`, and `common.ServerTypeDeepDocAscend`. These modes boot only the ONNX runtime and bypass metadata database, Redis, and storage initializations [cmd/ragflow_server.go:52-56]().

Additionally, the binary supports profiling via the `--profile` flag, which spawns a background HTTP profiling listener using `startPProf` [cmd/ragflow_server.go:73-85]() bound to `pprofAddr()` [cmd/ragflow_server.go:90-95]().

Sources:
[cmd/ragflow_server.go:52-95](), [cmd/ragflow_server.go:146-148](), [internal/server/api/server.go:64-94](), [internal/server/ingestor/server.go:65-120]()

---

## Command-Line Flag Parsing and Validation

The flag-parsing logic is encapsulated in `parseArgsFrom` [cmd/ragflow_server.go:103-154](), which uses the standard library `flag` package with an unexported `NewFlagSet` configured to discard standard error outputs [cmd/ragflow_server.go:104-108](). 

Flags are mapped into `bootstrap.ServerArgs` structs [cmd/ragflow_server.go:110-148](). Viper uses `fs.Visit` to distinguish between unspecified flags (`nil` pointers) and explicit zero-value assignments [cmd/ragflow_server.go:164-188]().

| Flag Name | Target Field in `bootstrap.ServerArgs` | Description |
|---|---|---|
| `--log-level` | `LogLevel` | Sets runtime log verbosity (`cmd/ragflow_server.go:168-169`). |
| `--config`, `-f` | `ConfigPath` | Path to custom YAML configuration file (`cmd/ragflow_server.go:170-171`). |
| `--admin-host` | `AdminHost` | Host and port configuration for administrative endpoints. |
| `--name` | `Name` | Instance identifier name for service registration (`cmd/ragflow_server.go:172-173`). |
| `--port`, `-p` | `Port` | Listening port override (`cmd/ragflow_server.go:174-175`). |
| `--deepdoc-inference-concurrency` | `DeepdocInferenceConcurrency` | Max concurrent ONNX inference runs (`cmd/ragflow_server.go:176-177`). |
| `--ingestor-concurrent-workers` | `IngestorConcurrentWorkers` | NATS queue consumer worker count (`cmd/ragflow_server.go:178-179`). |
| `--ingestor-page-concurrency` | `IngestorPageConcurrency` | Process-wide PDF page parsing concurrency limit (`cmd/ragflow_server.go:180-181`). |
| `--deepdoc-inference-cpu-cores` | `DeepdocInferenceCPUCores` | CPU core budget for DeepDoc inference (`cmd/ragflow_server.go:182-183`). |
| `--init-superuser` | `InitSuperUser` | Triggers default superuser initialization (`cmd/ragflow_server.go:184-185`). |
| `--profile` | `EnablePProf` | Enables `net/http/pprof` profiling server (`cmd/ragflow_server.go:186-187`). |

Sources:
[cmd/ragflow_server.go:103-188]()

---

## Configuration Management and Viper Bootstrap

Configuration initialization is driven by `server.Init` in `internal/server/config.go` [internal/server/config.go:40-170](). It configures `viper` to search for `service_conf.yaml` under `./conf`, `.`, or `/etc/ragflow/` [internal/server/config.go:45-54](). 

Environment variables prefixed with `RAGFLOW` with dot notation replaced by underscores (e.g., `RAGFLOW_MYSQL_HOST`) are automatically bound via `v.AutomaticEnv()` [internal/server/config.go:56-59](). The configuration parser sequentially parses general settings, databases, document engines, cache engines (`kvrocks`), analytics, queues (`nats`), and ingestor parameters [internal/server/config.go:73-167]().

Diagram: Viper Configuration Initialization Workflow
```mermaid
graph TD
    Start["Init(configPath)"] --> ViperSetup["viper.New() & AddConfigPath()"]
    ViperSetup --> EnvBind["v.SetEnvPrefix('RAGFLOW') & AutomaticEnv()"]
    EnvBind --> ReadCfg["v.ReadInConfig()"]
    ReadCfg --> ParseGeneral["globalConfig.ParseGeneralConfig(v)"]
    ParseGeneral --> ParseDB["globalConfig.ParseDatabaseConfig(v)"]
    ParseDB --> ParseEngine["globalConfig.ParseDocEngineConfig(v)"]
    ParseEngine --> ParseIngest["globalConfig.ParseIngestorConfig(v)"]
```

Sources:
[internal/server/config.go:40-170](), [conf/service_conf.yaml:1-188](), [docker/service_conf.yaml.template:1-179]()

---

## High-Initialization Flow Diagram (Code Entity Space)

This diagram bridges natural language startup concepts to concrete package functions and entrypoints in the codebase.

Diagram: Server Startup and Mode Resolution Flow
```mermaid
graph TD
    Main["main() cmd/ragflow_server.go"] --> ParseArgs["parseArgsFrom()"]
    ParseArgs --> CheckMode{"isStandaloneDeepDocServer()"}

    CheckMode -->|True| DeepDocRun["deepdocpkg.Run() internal/server/deepdoc/server.go"]
    CheckMode -->|False| InitConfig["server.Init() internal/server/config.go"]

    InitConfig --> ModeRouter{"Server Mode"}
    ModeRouter -->|"--api"| ApiRun["apipkg.Run() internal/server/api/server.go"]
    ModeRouter -->|"--admin"| AdminRun["admin.Run() internal/server/admin/server.go"]
    ModeRouter -->|"--ingestor"| IngestorRun["ingestorpkg.Run() internal/server/ingestor/server.go"]
    ModeRouter -->|"--syncer"| SyncerRun["syncerpkg.Run() internal/server/syncer/server.go"]
    ModeRouter -->|"--migrate"| MigrateRun["dao.MigrateTables()"]

    ApiRun --> InitDAO["dao.Init() & kvrocks.Init()"]
    AdminRun --> InitAdmin["admin.NewService()"]
    IngestorRun --> InitWorker["ingestion.NewIngestor()"]
```

Sources:
[cmd/ragflow_server.go:57-61](), [cmd/ragflow_server.go:103-154](), [internal/server/config.go:40-170](), [internal/server/api/server.go:64-94](), [internal/server/ingestor/server.go:65-120]()

---

## Mode-Specific Runtime Behavior

### API Server (`--api`)
Configures the Gin HTTP engine in release/debug mode, initializes token resolution via `UserService`, sets up authentication middleware, and registers public/private REST route groups (`internal/server/api/server.go`) [internal/server/api/server.go:64-108]().

### Ingestor (`--ingestor`)
Spawns background workers bounded by `ingestor.concurrent_workers` [conf/service_conf.yaml:98-109]() to consume asynchronous document processing tasks from NATS JetStream [internal/server/ingestor/server.go:65-120](). It respects process-wide PDF page concurrency ceilings (`ingestor.page_concurrency`) [conf/service_conf.yaml:105-114]().

### Migrate (`--migrate`)
Executes GORM schema migrations against the configured metadata database and exits immediately without spinning up network listeners.

Sources:
[conf/service_conf.yaml:98-114](), [internal/server/api/server.go:64-108](), [internal/server/ingestor/server.go:65-120]()

---

## System Components and Mode Mapping Diagram

Diagram: Runtime Binary Modes to Server Package Mapping
```mermaid
graph TD
    ServerBinary["ragflow_server cmd/ragflow_server.go"] --> ApiMode["--api"]
    ServerBinary --> AdminMode["--admin"]
    ServerBinary --> IngestorMode["--ingestor"]
    ServerBinary --> SyncerMode["--syncer"]
    ServerBinary --> DeepDocMode["--deepdoc"]
    ServerBinary --> MigrateMode["--migrate"]

    ApiMode --> ApiServerPkg["internal/server/api/server.go"]
    AdminMode --> AdminServerPkg["internal/server/admin/server.go"]
    IngestorMode --> IngestorServerPkg["internal/server/ingestor/server.go"]
    SyncerMode --> SyncerServerPkg["internal/server/syncer/server.go"]
    DeepDocMode --> DeepDocServerPkg["internal/server/deepdoc/server.go"]
```

Sources:
[cmd/ragflow_server.go:1-61](), [internal/server/api/server.go:64-94](), [internal/server/ingestor/server.go:65-120]()

---

## Concurrency Settings and Graceful Shutdown

Concurrency parameters like `inference_concurrency`, `inference_cpu_cores`, and `concurrent_workers` are governed by strict configuration precedence: CLI Flag > Environment Variable (`RAGFLOW_*`) > YAML Configuration File > Built-in Defaults [conf/service_conf.yaml:103-131](). 

Process lifecycles are bound to operating system signals. The main runner captures `os.Signal` channels for `syscall.SIGINT` and `syscall.SIGTERM`, instantiating a cancellation context that safely drains active HTTP connections and background worker pools before exiting [cmd/ragflow_server.go:28-32]().

Sources:
[cmd/ragflow_server.go:28-32](), [conf/service_conf.yaml:103-131](), [internal/server/config.go:40-170]()

---

# Page: Data Storage Architecture

# Data Storage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/table.go](internal/cli/table.go)
- [internal/dao/database.go](internal/dao/database.go)
- [internal/dao/database_test.go](internal/dao/database_test.go)
- [internal/dao/knowledge_compile_queue_migration.go](internal/dao/knowledge_compile_queue_migration.go)
- [internal/dao/knowledge_compile_queue_migration_test.go](internal/dao/knowledge_compile_queue_migration_test.go)
- [internal/dao/migration.go](internal/dao/migration.go)
- [internal/dao/migration_integration_test.go](internal/dao/migration_integration_test.go)
- [internal/dao/migration_test.go](internal/dao/migration_test.go)
- [internal/dao/stub.go](internal/dao/stub.go)
- [internal/dao/system_settings_seed.go](internal/dao/system_settings_seed.go)
- [internal/dao/system_settings_seed_test.go](internal/dao/system_settings_seed_test.go)
- [internal/engine/elasticsearch/client.go](internal/engine/elasticsearch/client.go)
- [internal/engine/global.go](internal/engine/global.go)
- [internal/entity/ingestion_task.go](internal/entity/ingestion_task.go)
- [internal/entity/knowledge_compile_doc.go](internal/entity/knowledge_compile_doc.go)
- [internal/handler/compilation_status_test.go](internal/handler/compilation_status_test.go)
- [internal/ingestion/service/ingestor_lifecycle_test.go](internal/ingestion/service/ingestor_lifecycle_test.go)
- [internal/permission/testsupport/stub.go](internal/permission/testsupport/stub.go)
- [internal/service/dataset/compilation_status.go](internal/service/dataset/compilation_status.go)
- [internal/service/dataset/compilation_status_test.go](internal/service/dataset/compilation_status_test.go)
- [internal/storage/copy_source_test.go](internal/storage/copy_source_test.go)
- [internal/storage/doc.go](internal/storage/doc.go)
- [internal/storage/gcs.go](internal/storage/gcs.go)
- [internal/storage/gcs_test.go](internal/storage/gcs_test.go)
- [internal/storage/memory.go](internal/storage/memory.go)
- [internal/storage/minio.go](internal/storage/minio.go)
- [internal/storage/minio_health_test.go](internal/storage/minio_health_test.go)
- [internal/storage/minio_transport_test.go](internal/storage/minio_transport_test.go)
- [internal/storage/oss.go](internal/storage/oss.go)
- [internal/storage/oss_test.go](internal/storage/oss_test.go)
- [internal/storage/presign_errwrap_test.go](internal/storage/presign_errwrap_test.go)
- [internal/storage/s3.go](internal/storage/s3.go)
- [internal/storage/s3_test.go](internal/storage/s3_test.go)
- [internal/storage/s3base.go](internal/storage/s3base.go)
- [internal/storage/s3base_test.go](internal/storage/s3base_test.go)
- [internal/storage/storage_factory.go](internal/storage/storage_factory.go)
- [internal/storage/types.go](internal/storage/types.go)

</details>



## Purpose and Scope

This document details the polyglot persistence strategy employed by RAGFlow's Go-native backend architecture. The system integrates multiple storage technologies: MySQL/PostgreSQL as relational databases managed via `internal/dao` [`[internal/dao/database.go:33-142]()`], document store engines (Elasticsearch, Infinity, OceanBase, OpenSearch, SereneDB) managed via `internal/engine` [`[internal/engine/global.go:44-80]()`], object storage (MinIO/S3/OSS/GCS) managed via `internal/storage` [`[internal/storage/s3.go:39-67]()`, `[internal/storage/minio.go:34-55]()`], Kvrocks/Redis cache and message queues via `internal/engine` [`[internal/engine/global.go:111-130]()`], and ClickHouse analytics. This page provides a full technical overview of the implementation, data flow, key functions, and classes that underpin RAG operations.

Sources: `[internal/dao/database.go:33-142]`, `[internal/storage/s3.go:39-67]`, `[internal/storage/minio.go:34-55]`, `[internal/engine/global.go:44-130]`

---

## Storage Layer Overview

RAGFlow's data storage architecture is designed as a multi-tiered, modular system leveraging specialized storage backends optimized for distinct workloads:

- **Relational Databases (MySQL/Postgres):** Stores canonical structured metadata such as users, tenants, datasets, documents, tasks, and system configuration requiring ACID compliance via GORM [`[internal/dao/database.go:33-142]()`].
- **Document Engines (DocStore):** Powers semantic and full-text search across chunked document content using vector embeddings and BM25 token fields and index templates via `DocEngine` implementations [`[internal/engine/global.go:44-80]()`].
- **Object Storage (MinIO/S3/OSS/GCS):** Manages large binary objects, including user uploads, parsed document artifacts, and deepdoc assets [`[internal/storage/s3.go:39-67]()`, `[internal/storage/minio.go:34-55]()`].
- **Kvrocks Cache & Message Queue:** Operates as a persistent Redis-compatible key-value store and message broker providing distributed locking, ephemeral state, task coordination, and NATS/Redis queue routing [`[internal/engine/global.go:111-130]()`].
- **ClickHouse Analytics:** Handles high-volume analytics storage and operational metrics queries.

### System Component Hierarchy and Key Code Entities

Title: "System Component Hierarchy and Key Code Entities"
```mermaid
graph TB
    subgraph "ApplicationLayer"
        TaskExecutor["TaskExecutor\n(internal/service/task.go)"]
        DocService["DocumentService\n(internal/service/document.go)"]
        MetadataSvc["MetadataService\n(internal/service/metadata.go)"]
        BotCompletion["BotCompletion\n(internal/service/bot_completion.go)"]
    end

    subgraph "StorageAbstractions"
        DocEngine["DocEngineInterface\n(internal/engine/global.go)"]
        StorageImpl["StorageInterface\n(internal/storage/types.go)"]
        GormDB["GormDB\n(internal/dao/database.go)"]
        KVStore["KvrocksClient\n(internal/engine/global.go)"]
    end

    subgraph "PhysicalStorageBackends"
        RDBMS["MySQLPostgresMetadata\n(Metadata)"]
        DocStores["DocumentEngines\n(Elasticsearch/Infinity/OceanBase)"]
        ObjectStorage["ObjectStorage\n(MinIO/S3/OSS/GCS)"]
        Cache["KvrocksCacheAndQueue\n(Task Queue & Cache)"]
        Analytics["ClickHouseAnalytics\n(ClickHouse)"]
    end

    TaskExecutor --> GormDB
    TaskExecutor --> KVStore
    TaskExecutor --> DocEngine
    DocService --> GormDB
    DocService --> StorageImpl
    MetadataSvc --> DocEngine
    BotCompletion --> GormDB
    BotCompletion --> StorageImpl

    DocEngine --> DocStores
    StorageImpl --> ObjectStorage
    GormDB --> RDBMS
    KVStore --> Cache
    Analytics --> ClickHouse
```

Sources: `[internal/dao/database.go:33-205]()`, `[internal/storage/minio.go:34-82]()`, `[internal/storage/s3.go:39-96]()`, `[internal/engine/global.go:44-130]()`

---

## Relational Database (RDBMS) Layer

Relational persistence uses GORM to manage structured metadata schemas with automatic connection pooling and custom migration logic.

### Key Implementations and Migrations

- **Database Initialization (`internal/dao/database.go`):** The database bootstrap routine establishes database connectivity using custom wrappers like `newMigrationAwareDialector` and `namedIndexMigrator` to prevent index duplication panics during startup [`[internal/dao/database.go:41-142]()`]. Connection pool parameters are bound via standard pool configurations.
- **Schema Migrations (`internal/dao/migration.go`):** `RunMigrations` executes versioned schema adjustments and table cleanups (such as dropping unused model group tables via `dropModelGroupTables` and migrating primary keys via `migrateTenantLLMPrimaryKey`) prior to running GORM's `AutoMigrate` across entities [`[internal/dao/migration.go:35-116]()`, `[internal/dao/database.go:158-205]()`].

Sources: `[internal/dao/database.go:33-205]`, `[internal/dao/migration.go:35-116]`

---

## Document Store Layer

The document engine subsystem provides unified abstraction interfaces (`DocEngine`) over search and vector databases, initialized via `InitDocEngine` [`[internal/engine/global.go:44-80]()`]. Concrete drivers include **Elasticsearch**, **Infinity**, **OceanBase**, **SereneDB**, and **Vastbase**. Index mappings support hybrid search by combining dense vector representations with sparse BM25 token fields and index templates [`[internal/engine/global.go:44-80]()`].

Sources: `[internal/engine/global.go:44-80]`

---

## Object Storage Layer (`internal/storage`)

Object storage handles large binary payloads such as raw user files, extracted documents, and parsed chunk blobs.

### Supported Backends and Implementations

| Implementation | Go Package / Location | Backend Types Supported | Key Features |
|---|---|---|---|
| **MinIO Storage** | `[internal/storage/minio.go:34-40]()` | MinIO, S3-compatible | Path resolution, TLS verification settings, and `Health` check integration [`[internal/storage/minio.go:57-119]()`]. |
| **S3 Storage** | `[internal/storage/s3.go:39-45]()` | AWS S3 and S3-compatible | AWS SDK v2 client configuration, custom endpoints, path addressing styles, and payload signing [`[internal/storage/s3.go:69-104]()`]. |
| **OSS Storage** | `[internal/storage/oss.go:37-44]()` | Aliyun OSS (S3-compatible) | Static credentials provider, custom region endpoints. |
| **GCS Storage** | `[internal/storage/gcs.go:33-37]()` | Google Cloud Storage | Google Cloud Go SDK client wrapper. |

### Object Operations and Resiliency
Storage implementations expose shared methods (`Put`, `Get`, `Remove`, `ObjExist`) that utilize `resolveBucketAndPath` for bucket namespacing and prefix folding. Network operations include retry wrappers to tolerate transient timeouts during multi-part transfers [`[internal/storage/minio.go:131-192]()`, `[internal/storage/s3.go:69-105]()`].

Sources: `[internal/storage/minio.go:34-228]`, `[internal/storage/s3.go:39-144]`, `[internal/storage/oss.go:37-117]`

---

## Kvrocks Cache and Analytics

- **Kvrocks Cache & Queue (`internal/engine/global.go`):** The `InitMessageQueue` function establishes message queue and KV store coordination engines like NATS or Redis-backed Kvrocks [`[internal/engine/global.go:111-130]()`].
- **ClickHouse Analytics:** Manages high-throughput metrics ingestion and reporting.

Sources: `[internal/engine/global.go:111-130]`, `[internal/dao/database.go:33-205]`

---

## End-to-End Data Flows

### Query and Search Flow: Natural Language Space to Code Entity Space

Title: "Query and Search Flow from Natural Language Space to Code Entity Space"
```mermaid
graph LR
subgraph "NaturalLanguageSpace"
UserQuery["UserQuery\n('How to use RAGFlow?')"]
end

subgraph "CodeEntitySpace"
NLPService["NLPService\n(internal/service/nlp)"]
DocEngine["DocEngineInterface\n(internal/engine/global.go)"]
DaoLayer["GormDB\n(internal/dao/database.go)"]
MessageQueue["MessageQueue\n(internal/engine/global.go)"]
StorageLayer["StorageInterface\n(internal/storage/s3.go)"]
end

subgraph "PhysicalStorageBackends"
DocStores["ElasticsearchInfinityOceanBase\n(Doc Engines)"]
ObjectStore["MinIOS3OSSGcsObjectStorage\n(Object Storage)"]
CacheStore["KvrocksCacheAndQueue\n(Cache & Queue)"]
end

UserQuery -->|Tokenize & Embed| NLPService
NLPService -->|Query Execution| DocEngine
DocEngine --> DocStores
DocEngine --> DaoLayer
DaoLayer --> MessageQueue
MessageQueue --> CacheStore
DocEngine --> StorageLayer
StorageLayer --> ObjectStore
```

Sources: `[internal/dao/database.go:113-142]()`, `[internal/engine/global.go:44-130]()`, `[internal/storage/s3.go:46-104]()`, `[internal/storage/minio.go:43-82]()`

### Task Ingestion and Chunk Storage Flow: Natural Language Space to Code Entity Space

Title: "Task Ingestion and Chunk Storage Flow from Natural Language Space to Code Entity Space"
```mermaid
sequenceDiagram
participant NaturalLang as NaturalLanguageSpace\n(User Upload / Raw Text)
participant Ingestor as IngestionService\n(internal/ingestion/service/ingestion_service.go)
participant DB as GormDB\n(internal/dao/database.go)
participant Storage as MinioStorage\n(internal/storage/minio.go)
participant DocEngine as DocEngineInterface\n(internal/engine/global.go)

NaturalLang->>Ingestor: Submit source document
Ingestor->>DB: Fetch task & document metadata via InitDB()
Ingestor->>Storage: Download document blob via Get()
Note right of Ingestor: Parse document\nExtract chunks via Chunker\nCompute embeddings
Ingestor->>DocEngine: Insert chunk vectors & metadata via InsertChunks()
Ingestor->>DB: Update task progress and status
```

Sources: `[internal/dao/database.go:158-205]()`, `[internal/storage/minio.go:131-192]()`, `[internal/engine/global.go:44-80]()`, `[internal/ingestion/service/ingestion_service.go:54-150]()`

---

# Page: Task Queue and Asynchronous Execution

# Task Queue and Asynchronous Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/common/audit_test.go](internal/common/audit_test.go)
- [internal/common/ingest_log.go](internal/common/ingest_log.go)
- [internal/common/ingest_log_test.go](internal/common/ingest_log_test.go)
- [internal/common/model.go](internal/common/model.go)
- [internal/common/stub.go](internal/common/stub.go)
- [internal/dao/pipeline_operation_log.go](internal/dao/pipeline_operation_log.go)
- [internal/entity/pipeline.go](internal/entity/pipeline.go)
- [internal/entity/pipeline_process_end_at_removed_test.go](internal/entity/pipeline_process_end_at_removed_test.go)
- [internal/handler/ingestion_messages_test.go](internal/handler/ingestion_messages_test.go)
- [internal/ingestion/service/execute_task_ack_test.go](internal/ingestion/service/execute_task_ack_test.go)
- [internal/ingestion/service/ingestion_service.go](internal/ingestion/service/ingestion_service.go)
- [internal/ingestion/service/nil_database_guard_test.go](internal/ingestion/service/nil_database_guard_test.go)
- [internal/ingestion/task/pipeline_executor.go](internal/ingestion/task/pipeline_executor.go)
- [internal/ingestion/task/pipeline_executor_test.go](internal/ingestion/task/pipeline_executor_test.go)
- [internal/observability/ingestion_log.go](internal/observability/ingestion_log.go)
- [internal/observability/ingestion_log_endtime_test.go](internal/observability/ingestion_log_endtime_test.go)
- [internal/observability/ingestion_log_fix_test.go](internal/observability/ingestion_log_fix_test.go)
- [internal/observability/ingestion_log_names_test.go](internal/observability/ingestion_log_names_test.go)
- [internal/observability/ingestion_log_tdd_test.go](internal/observability/ingestion_log_tdd_test.go)
- [internal/observability/ingestion_log_test.go](internal/observability/ingestion_log_test.go)
- [internal/permission/database_source_test.go](internal/permission/database_source_test.go)
- [internal/server/api/server.go](internal/server/api/server.go)
- [internal/server/bootstrap/runtime.go](internal/server/bootstrap/runtime.go)
- [internal/server/config/base.go](internal/server/config/base.go)
- [internal/server/config/ingest_log_config_test.go](internal/server/config/ingest_log_config_test.go)
- [internal/server/config/stub.go](internal/server/config/stub.go)
- [internal/server/ingestor/server.go](internal/server/ingestor/server.go)
- [internal/service/dataset/ingestion.go](internal/service/dataset/ingestion.go)
- [internal/service/dataset/ingestion_messages_test.go](internal/service/dataset/ingestion_messages_test.go)
- [internal/service/ingestion_task_emit_names_test.go](internal/service/ingestion_task_emit_names_test.go)
- [internal/service/ingestion_task_service.go](internal/service/ingestion_task_service.go)
- [internal/service/ingestion_task_service_test.go](internal/service/ingestion_task_service_test.go)

</details>



## Purpose and Scope

This page details RAGFlow's asynchronous task distribution and execution system. It explains the use of NATS JetStream for reliable task queueing and distribution, ingestion worker concurrency management, heartbeat mechanisms to maintain leased task ownership, and progress sinks that track lifecycle events and pipeline progress. Additionally, it covers the end-to-end task lifecycle from API request creation to task completion acknowledgment.

Sources: [internal/ingestion/service/ingestion_service.go:54-116](), [internal/ingestion/task/pipeline_executor.go:75-89]()

---

## System Overview

RAGFlow's asynchronous task execution revolves around NATS JetStream as a distributed message broker providing durable streams to reliably distribute tasks in a pull-based, work-queue pattern. This architecture supports:

- Reliable messaging with automatic redelivery for unacknowledged tasks via `NatsEngine`.
- Configurable concurrency for ingestion and memory extraction workers managed by `Ingestor` [internal/ingestion/service/ingestion_service.go:54-116]().
- Heartbeats maintaining the ownership lease of in-flight tasks via `activeLease` instances [internal/ingestion/service/ingestion_service.go:156-158]().
- Event reporting through `ProgressSink` implementations for monitoring pipeline component execution.
- A task lifecycle model managed via `IngestionTaskService` [internal/service/ingestion_task_service.go:123-135]() and executed by `PipelineExecutor` [internal/ingestion/task/pipeline_executor.go:75-89]().

Sources: [internal/ingestion/service/ingestion_service.go:54-116](), [internal/service/ingestion_task_service.go:123-135](), [internal/ingestion/task/pipeline_executor.go:75-89]()

---

## NATS JetStream Task Distribution

### Task Message Publication

Ingestion or memory extraction tasks begin their lifecycle via API calls through `IngestionTaskService.CreateForDocuments` [internal/service/ingestion_task_service.go:204-206](), which creates task metadata records with status `common.CREATED` in the MySQL ingestion task table. Corresponding task messages are then published on the NATS JetStream subject `"tasks.RAGFLOW"` [internal/service/ingestion_task_service_test.go:91-93]() via `TaskPublisher` [internal/service/ingestion_task_service.go:129]() and `NatsEngine.PublishTask`. These messages contain the task ID and type, enabling subscribing worker consumers to process the tasks asynchronously.

### Task Subscription and Concurrency Control

The ingestion service, represented by the `Ingestor` struct [internal/ingestion/service/ingestion_service.go:54-116](), subscribes to the `"tasks.RAGFLOW"` subject using a durable shared JetStream consumer. It maintains a bounded worker pool whose size is configured by `maxConcurrency` [internal/ingestion/service/ingestion_service.go:64](). Worker goroutines pull tasks from the JetStream stream via worker inboxes (`worker` struct) [internal/ingestion/service/ingestion_service.go:151-154](), claim task ownership, and process them.

Task cancellation is checked asynchronously inside workers via the configurable `cancelCheck` predicate [internal/ingestion/service/ingestion_service.go:135-141](), which queries Redis (`kvrocks` client) or falls back to the database. If a cancellation is detected, pipeline execution is halted gracefully.

Sources: [internal/service/ingestion_task_service.go:129](), [internal/service/ingestion_task_service_test.go:91-93](), [internal/ingestion/service/ingestion_service.go:54-141]()

---

## Task Lifecycle from API Request to Completion

The complete asynchronous task lifecycle spans these steps:

Title: "End-to-End Task Lifecycle and Code Entities"
```mermaid
sequenceDiagram
    participant API as "IngestionTaskService"
    participant MySQL as "IngestionTaskDAO"
    participant NATS as "NatsEngine"
    participant Ingestor as "Ingestor"
    participant Pipeline as "PipelineExecutor"

    API->>MySQL: "Create IngestionTask record (status=CREATED)"
    API->>NATS: "PublishTask (taskID, taskType)"
    Ingestor->>NATS: "Pull messages from RAGFLOW_TASKS"
    Ingestor->>MySQL: "GetTask by ID"
    Ingestor->>Ingestor: "Claim task, start heartbeat renewals"
    Ingestor->>Pipeline: "NewPipelineExecutor and Run"
    Pipeline-->>Ingestor: "OnComponentProgress to ProgressSink"
    Ingestor->>MySQL: "Update task status & progress"
    Ingestor->>NATS: "Acknowledge message (Ack)"
```
Sources: [internal/service/ingestion_task_service.go:123-148](), [internal/ingestion/service/ingestion_service.go:54-116](), [internal/ingestion/task/pipeline_executor.go:150-175]()

Key points:
- The API layer creates task records and publishes messages using `IngestionTaskService` [internal/service/ingestion_task_service.go:123-148]().
- NATS JetStream queues ensure reliable delivery to worker subscribers through `NatsEngine`.
- `Ingestor` manages concurrency, claims ownership, maintains leases via heartbeats, and dispatches task execution.
- `PipelineExecutor` runs the ingestion pipeline graph and reports progress and results [internal/ingestion/task/pipeline_executor.go:75-89]().
- Upon terminal success or failure, the task status is updated and the JetStream message acknowledged to remove it from the stream.

Sources: [internal/service/ingestion_task_service.go:123-148](), [internal/ingestion/service/ingestion_service.go:54-116](), [internal/ingestion/task/pipeline_executor.go:75-89]()

---

## Ingestor Worker Concurrency and Management

### Ingestor Struct and Worker Pool

The `Ingestor` struct [internal/ingestion/service/ingestion_service.go:54-116]() is the central orchestrator of ingestion task execution. Its core fields related to concurrency are:
- `maxConcurrency` (`int32`): maximum number of parallel worker goroutines executing tasks [internal/ingestion/service/ingestion_service.go:64]().
- `workerQueue` (`chan *worker`): buffered channel of idle workers waiting for task assignments [internal/ingestion/service/ingestion_service.go:85]().
- `activeWorkers` (`atomic.Int32`): counter tracking goroutines currently active [internal/ingestion/service/ingestion_service.go:76]().
- `currentTasks` (`map[string]struct{}`): set of task IDs claimed by workers to prevent duplicates [internal/ingestion/service/ingestion_service.go:72]().
- `heartbeatInterval` (`time.Duration`): interval to renew JetStream message leases [internal/ingestion/service/ingestion_service.go:67]().

Workers are represented as instances of the internal `worker` struct [internal/ingestion/service/ingestion_service.go:151-154](), each owning its own `inbox` channel for receiving task handles (`common.TaskHandle`) [internal/ingestion/service/ingestion_service.go:153]().

### Leasing, Heartbeat, and Cancellation

For each claimed task, the ingestor records an `activeLease` [internal/ingestion/service/ingestion_service.go:156-158]() with an associated heartbeat mechanism responsible for renewing the JetStream ack deadline every `defaultHeartbeatInterval` (`2 * time.Second`) [internal/ingestion/service/ingestion_service.go:52]().

The heartbeat renewals prevent the broker from redelivering the message prematurely. If a worker fails, lack of heartbeats causes the message to be redelivered safely after the acknowledgement deadline expires.

Sources: [internal/ingestion/service/ingestion_service.go:52-158]()

---

## Progress Sinks and Lifecycle Event Reporting

Status reporting during ingestion pipeline execution is handled via `ProgressSink` interfaces defined in the pipeline package. The sink interface declares:
- `OnComponentTotal(ctx context.Context, taskID string, total int)`: reports the total number of components in the pipeline for rendering progress fractions.
- `OnComponentProgress(ctx context.Context, ev ProgressEvent)`: reports component-level lifecycle events, including textual messages and numeric phases.

The `PipelineExecutor` accepts a configured progress sink and emits progress notifications during execution. This abstraction decouples pipeline components from persistence and allows plugging in DB-backed sinks, remote telemetry, or no-ops for tests [internal/ingestion/task/pipeline_executor.go:75-89]().

Sources: [internal/ingestion/task/pipeline_executor.go:75-89]()

---

## PipelineExecutor: Running Ingestion Pipelines

The `PipelineExecutor` struct, defined in `internal/ingestion/task/pipeline_executor.go`, is the core runtime for ingestion pipelines. It encapsulates the following responsibilities:
- Holds a `TaskContext` tracking task metadata, document info, tenant, and knowledge base [internal/ingestion/task/pipeline_executor.go:76]().
- Loads and compiles the ingestion pipeline canvas DSL from the database via load methods.
- Runs the ingestion graph with pipeline parameters, optionally with a progress sink for lifecycle events [internal/ingestion/task/pipeline_executor.go:88]().
- Writes indexing chunks via a bulk chunk index writer (`chunkIndexWriter`) with deferred index refresh for performance [internal/ingestion/task/pipeline_executor.go:83]().
- Supports debug mode (`PipelineResult.Chunks`) to capture emitted chunks without persisting them [internal/ingestion/task/pipeline_executor.go:54]().
- Performs chunk deletions and cleanup on failures to maintain index consistency via `DeleteChunksFunc` [internal/ingestion/task/pipeline_executor.go:84]().

Sources: [internal/ingestion/task/pipeline_executor.go:50-89]()

---

## Memory Extraction & Syncer Task Integration

Memory extraction tasks share ingestion concurrency resources and the NATS JetStream queue with regular ingestion tasks. They are dispatched via `runMemoryTask` [internal/ingestion/service/ingestion_service.go:128]() and handled by `MemoryMessageService.HandleSaveToMemoryTask`.

Similarly, synchronization tasks operate through task DAOs and log tables, scheduling jobs through bounded database polls and task broker integrations.

Sources: [internal/ingestion/service/ingestion_service.go:128]()

---

## Summary Diagram: System Architecture to Code Entities

Title: "Task Queue Subsystem Code Mapping"
```mermaid
graph TD
    subgraph APILayer ["API Layer"]
        API_ingestion["IngestionTaskService"]
        API_memory["MemoryMessageService"]
    end

    subgraph MessageBroker ["Message Broker"]
        JetStream["NatsEngine"]
    end

    subgraph WorkerOrchestration ["Worker Orchestration"]
        Ingestor["Ingestor"]
        Worker["worker"]
        Heartbeat["activeLease"]
    end

    subgraph ExecutionEngine ["Execution Engine"]
        PipelineExec["PipelineExecutor"]
        Sink["ProgressSink"]
    end

    API_ingestion -->|"PublishTaskMessage"| JetStream
    API_memory -->|"Publish Task"| JetStream
    JetStream -->|"Pull / Ack"| Ingestor
    Ingestor -->|"Dispatches"| Worker
    Worker -->|"Manages Lease"| Heartbeat
    Worker -->|"Executes"| PipelineExec
    PipelineExec -->|"Emits Events"| Sink
```
Sources: [internal/service/ingestion_task_service.go:123-148](), [internal/ingestion/service/ingestion_service.go:54-158](), [internal/ingestion/task/pipeline_executor.go:75-89]()

---

# Page: Harness Agent Framework

# Harness Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/agent/agent_workflow/tool_components.md](docs/guides/agent/agent_workflow/tool_components.md)
- [internal/agent/component/agent_artifact_test.go](internal/agent/component/agent_artifact_test.go)
- [internal/agent/component/artifact_markdown_test.go](internal/agent/component/artifact_markdown_test.go)
- [internal/agent/component/code_exec_artifact_test.go](internal/agent/component/code_exec_artifact_test.go)
- [internal/agent/component/fixture_stubs.go](internal/agent/component/fixture_stubs.go)
- [internal/agent/component/production_chain_fixes_test.go](internal/agent/component/production_chain_fixes_test.go)
- [internal/agent/component/retrieval_swap_test.go](internal/agent/component/retrieval_swap_test.go)
- [internal/agent/component/tool_component.go](internal/agent/component/tool_component.go)
- [internal/agent/component/universe_a_wrappers.go](internal/agent/component/universe_a_wrappers.go)
- [internal/agent/component/verify_p1_test.go](internal/agent/component/verify_p1_test.go)
- [internal/agent/retrievalbridge/runtime_adapter.go](internal/agent/retrievalbridge/runtime_adapter.go)
- [internal/agent/retrievalbridge/runtime_adapter_test.go](internal/agent/retrievalbridge/runtime_adapter_test.go)
- [internal/agent/runtime/state.go](internal/agent/runtime/state.go)
- [internal/agent/runtime/state_test.go](internal/agent/runtime/state_test.go)
- [internal/agent/tool/agentic_search.go](internal/agent/tool/agentic_search.go)
- [internal/agent/tool/code_exec.go](internal/agent/tool/code_exec.go)
- [internal/agent/tool/code_exec_test.go](internal/agent/tool/code_exec_test.go)
- [internal/agent/tool/github.go](internal/agent/tool/github.go)
- [internal/agent/tool/github_test.go](internal/agent/tool/github_test.go)
- [internal/agent/tool/registry.go](internal/agent/tool/registry.go)
- [internal/agent/tool/retrieval.go](internal/agent/tool/retrieval.go)
- [internal/agent/tool/retrieval_nlp.go](internal/agent/tool/retrieval_nlp.go)
- [internal/agent/tool/retrieval_nlp_test.go](internal/agent/tool/retrieval_nlp_test.go)
- [internal/agent/tool/retrieval_service.go](internal/agent/tool/retrieval_service.go)
- [internal/agent/tool/retrieval_test.go](internal/agent/tool/retrieval_test.go)
- [internal/agent/tool/retrieval_wiring_test.go](internal/agent/tool/retrieval_wiring_test.go)
- [internal/entity/models/common.go](internal/entity/models/common.go)
- [internal/entity/models/common_test.go](internal/entity/models/common_test.go)
- [internal/entity/models/google.go](internal/entity/models/google.go)
- [internal/entity/models/google_test.go](internal/entity/models/google_test.go)
- [internal/entity/models/parser_config.go](internal/entity/models/parser_config.go)
- [internal/entity/models/reasoning_family_provider_test.go](internal/entity/models/reasoning_family_provider_test.go)
- [internal/entity/models/response_handler.go](internal/entity/models/response_handler.go)
- [internal/entity/models/response_handler_test.go](internal/entity/models/response_handler_test.go)
- [internal/entity/models/volcengine_test.go](internal/entity/models/volcengine_test.go)
- [internal/entity/models/xai_test.go](internal/entity/models/xai_test.go)
- [internal/harness/core/workflow.go](internal/harness/core/workflow.go)

</details>



The **Harness Agent Framework** (`internal/harness` and `internal/agent`) serves as the Go-native runtime engine for building stateful, multi-agent workflows, tool-augmented reasoning loops, and graph-based execution pipelines in RAGFlow. This document details its architecture, including graph compilation, Pregel-style bulk synchronous parallel (BSP) execution, the Agent Development Kit (ADK), ReAct reasoning loops, state management, and tool registry bindings.

---

## 1. Pregel BSP Graph Engine and Workflow Compilation

At the heart of the agent runtime is the graph compilation and execution layer, which maps visual Canvas DSL definitions onto CloudWeGo Eino workflows [internal/agent/canvas/scheduler.go:1-19](). 

- **Workflow Construction:** `BuildWorkflow` translates a declarative `Canvas` structure into an executable `*compose.Workflow[map[string]any, map[string]any]` [internal/agent/canvas/scheduler.go:1-19]().
- **State Propagation:** The graph runtime injects `statePre` and `statePost` handlers into every node. The `statePre` function synchronizes the Eino per-run state with the overarching `CanvasState` context so that downstream nodes can inspect upstream outputs [internal/agent/canvas/scheduler.go:147-168]().
- **Loop Macro Expansion:** Loops and iterations in the DSL are dynamically expanded into sub-graphs (`*compose.Workflow`) via `buildLoopExpansion`, wrapping loop bodies with initial variable setup and conditional termination checks (`workflowx.LoopCondition`) [internal/agent/canvas/loop_subgraph.go:17-50]().

Title: Workflow Compilation and State Synchronization
```mermaid
graph TD
    CanvasDSL["CanvasDSL"] --> BuildWorkflow["BuildWorkflow"]
    BuildWorkflow --> NodeBody["buildNodeBodyWithOptions"]
    NodeBody --> StatePre["statePre"]
    BuildWorkflow --> LoopExpansion["buildLoopExpansion"]
```

Sources:  
- [internal/agent/canvas/scheduler.go:1-34]()  
- [internal/agent/canvas/node_body.go:123-137]()  
- [internal/agent/canvas/loop_subgraph.go:17-50]()

---

## 2. ReAct Agent and Middleware Integration

The multi-turn ReAct agent implementation relies on CloudWeGo Eino's `flow/agent/react` package, adapted via the RAGFlow model layer (`models.EinoChatModel`) [internal/agent/component/agent.go:1-12]().

- **Model Adaptation:** `NewEinoChatModel` bridges RAGFlow provider chat models into Eino's `model.ToolCallingChatModel` interface, handling automatic failover chains and tool choice configurations [internal/entity/models/llm.go:51-83]().
- **Tool Invocations & Streaming:** The runner configures stream checking to detect tool intents across streaming token chunks before completing model execution [internal/agent/component/agent.go:175-187]().
- **Reference Recording:** Tool execution paths wrap target tools with invocation recorders to capture intermediate states and artifacts [internal/agent/component/agent.go:175-178]().

Title: ReAct Agent Invocation Flow
```mermaid
graph TD
    AgentComp["AgentComponent.Invoke"] --> RunAgent["runEinoReActAgent"]
    RunAgent --> BuildModel["buildAgentChatModel"]
    RunAgent --> BuildTools["buildAgentTools"]
    BuildTools --> WrapTools["wrapToolInvocationRecording"]
    RunAgent --> ExecuteReact["react.NewAgent"]
```

Sources:  
- [internal/agent/component/agent.go:1-181]()  
- [internal/entity/models/llm.go:51-133]()

---

## 3. Tool Registry, Resolution, and Adapters

Tools provide external capabilities and dataset retrieval interfaces to the LLM agent. The tool layer standardizes tool registration, parameter validation, and execution through Eino's `BaseTool` interface [internal/agent/tool/registry.go:31-35]().

- **Centralized Registry:** The `registry` map binds string identifiers to concrete factory functions (`tool.Factory`) [internal/agent/tool/registry.go:33-78]().
- **Name Normalization:** `normalizeToolName` translates Canvas component capitalizations and legacy aliases into canonical Go registry keys [internal/agent/tool/registry.go:84-124]().
- **Retrieval Integration:** The retrieval tool bridges model queries to production RAG retrieval services, translating tool requests into structured parameters and formatting output chunks for downstream LLM prompts [internal/agent/tool/retrieval_nlp.go:17-55]().

Title: Tool Resolution and Execution Pipeline
```mermaid
graph TD
    ToolCall["ToolCallIntent"] --> BuildByName["tool.BuildByName"]
    BuildByName --> RegistryMap["registry"]
    RegistryMap --> RetrievalTool["RetrievalTool.InvokableRun"]
    RetrievalTool --> NLPRetrieval["NLPRetrievalAdapter.Search"]
```

Sources:  
- [internal/agent/tool/registry.go:33-124]()  
- [internal/agent/tool/retrieval.go:89-133]()  
- [internal/agent/tool/retrieval_nlp.go:17-55]()

---

## 4. Natural Language Space to Code Entity Space Bridges

The following diagrams map natural language user prompts and agent execution intents to the corresponding Go functions and structs within the framework.

### Diagram 1: Canvas Workflow Execution Path

Title: Natural Language Space to Code Entity Space - Canvas Workflow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserIntent["UserAgentPrompt"]
    end

    subgraph CodeEntitySpace
        SchBuild["canvas.BuildWorkflow"]
        NodeBuild["canvas.buildNodeBody"]
        RetComp["AgentComponent.Invoke"]
        ToolAdapter["NLPRetrievalAdapter.Search"]
    end

    UserIntent --> SchBuild
    SchBuild --> NodeBuild
    NodeBuild --> RetComp
    RetComp --> ToolAdapter
```

Sources:  
- [internal/agent/canvas/scheduler.go:1-34]()  
- [internal/agent/canvas/node_body.go:123-137]()  
- [internal/agent/component/agent.go:67-71]()  
- [internal/agent/tool/retrieval_nlp.go:17-55]()

### Diagram 2: Tool Resolution and Execution

Title: Natural Language Space to Code Entity Space - Tool Resolution
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        ToolExecution["ExecuteToolRequest"]
    end

    subgraph CodeEntitySpace
        BuildAll["tool.BuildAll"]
        BuildByName["tool.BuildByName"]
        RetTool["RetrievalTool.InvokableRun"]
        CodeTool["CodeExecTool.InvokableRun"]
    end

    ToolExecution --> BuildAll
    BuildAll --> BuildByName
    BuildByName --> RetTool
    BuildByName --> CodeTool
```

Sources:  
- [internal/agent/tool/registry.go:108-154]()  
- [internal/agent/tool/retrieval.go:129-133]()

---

## 5. Component Adapters and Conditional Routers

The harness framework implements specialized component adapters and routers that handle node invocation logic, branching, and legacy compatibility [internal/agent/component/universe_a_wrappers.go:17-20]() [internal/agent/component/switch.go:17-33]().

| Component Name | Description | Implementation File |
|----------------|-------------|---------------------|
| `retrievalComponent` | Canvas wrapper around `RetrievalTool` that binds node-level defaults (`dataset_ids`, `top_n`, thresholds). | `internal/agent/component/universe_a_wrappers.go` [internal/agent/component/universe_a_wrappers.go:155-170]() |
| `SwitchComponent` | Pure Go multi-condition router that evaluates AND/OR clause groups against `CanvasState` and selects downstream targets (`_next`). | `internal/agent/component/switch.go` [internal/agent/component/switch.go:49-83]() |
| `GenerateStub` | Legacy fixture wrapper mapping the older `Generate` DSL name directly onto the Go `LLMComponent` implementation. | `internal/agent/component/fixture_stubs.go` [internal/agent/component/fixture_stubs.go:43-76]() |
| `IterationStub` | Legacy iteration alias routing to the parallel execution workflow engine. | `internal/agent/component/fixture_stubs.go` [internal/agent/component/fixture_stubs.go:155-168]() |

Sources:  
- [internal/agent/component/universe_a_wrappers.go:155-170]()  
- [internal/agent/component/switch.go:49-83]()  
- [internal/agent/component/fixture_stubs.go:43-76]()

---

# References

- [internal/agent/canvas/scheduler.go:1-34]()  
- [internal/agent/canvas/node_body.go:123-137]()  
- [internal/agent/canvas/loop_subgraph.go:17-50]()  
- [internal/agent/tool/registry.go:31-124]()  
- [internal/agent/tool/retrieval.go:89-133]()  
- [internal/agent/tool/retrieval_nlp.go:17-55]()  
- [internal/agent/component/agent.go:1-181]()
- [internal/entity/models/llm.go:51-133]()
- [internal/agent/component/universe_a_wrappers.go:155-210]()  
- [internal/agent/component/switch.go:49-83]()  
- [internal/agent/component/fixture_stubs.go:43-76]()

---

# Page: Native Components and CGO Bindings

# Native Components and CGO Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/sep-tests.yml](.github/workflows/sep-tests.yml)
- [Dockerfile](Dockerfile)
- [build.sh](build.sh)
- [deps/Dockerfile](deps/Dockerfile)
- [deps/download_deps.py](deps/download_deps.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docker/launch_backend_service.sh](docker/launch_backend_service.sh)
- [internal/deepdoc/parser/pdf/layout/combined_column_majority_test.go](internal/deepdoc/parser/pdf/layout/combined_column_majority_test.go)
- [internal/deepdoc/parser/pdf/layout/dedup_test.go](internal/deepdoc/parser/pdf/layout/dedup_test.go)
- [internal/deepdoc/parser/pdf/layout/layout.go](internal/deepdoc/parser/pdf/layout/layout.go)
- [internal/deepdoc/parser/pdf/layout/layout_test.go](internal/deepdoc/parser/pdf/layout/layout_test.go)
- [internal/deepdoc/parser/pdf/layout/toc_header_footer.go](internal/deepdoc/parser/pdf/layout/toc_header_footer.go)
- [internal/deepdoc/parser/pdf/layout/toc_header_footer_test.go](internal/deepdoc/parser/pdf/layout/toc_header_footer_test.go)
- [internal/deepdoc/parser/pdf/match_chars_test.go](internal/deepdoc/parser/pdf/match_chars_test.go)
- [internal/deepdoc/parser/pdf/parity_lock.go](internal/deepdoc/parser/pdf/parity_lock.go)
- [internal/deepdoc/parser/pdf/parity_lock_test.go](internal/deepdoc/parser/pdf/parity_lock_test.go)
- [internal/deepdoc/parser/pdf/parser.go](internal/deepdoc/parser/pdf/parser.go)
- [internal/deepdoc/parser/pdf/parser_ocr.go](internal/deepdoc/parser/pdf/parser_ocr.go)
- [internal/deepdoc/parser/pdf/parser_ocr_test.go](internal/deepdoc/parser/pdf/parser_ocr_test.go)
- [internal/deepdoc/parser/pdf/parser_ocr_warp_test.go](internal/deepdoc/parser/pdf/parser_ocr_warp_test.go)
- [internal/deepdoc/parser/pdf/parser_test.go](internal/deepdoc/parser/pdf/parser_test.go)
- [internal/deepdoc/parser/pdf/pipeline_parity_test.go](internal/deepdoc/parser/pdf/pipeline_parity_test.go)
- [internal/deepdoc/parser/pdf/toc_box_removal_test.go](internal/deepdoc/parser/pdf/toc_box_removal_test.go)
- [internal/deepdoc/parser/pdf/tool/py_intermediates.go](internal/deepdoc/parser/pdf/tool/py_intermediates.go)
- [internal/development.md](internal/development.md)
- [tools/scripts/convert_deepdoc_model.py](tools/scripts/convert_deepdoc_model.py)
- [tools/scripts/download_dev_deps.py](tools/scripts/download_dev_deps.py)
- [tools/scripts/test_download_dev_deps.py](tools/scripts/test_download_dev_deps.py)

</details>



## Purpose and Scope

This section details the native components embedded in the RAGFlow Go backend, their integration via CGO, and the configuration/build mechanisms that enable fallbacks. It covers the native tokenizer integrations, the ONNX Runtime wrappers used in DeepDoc for PDF processing, layout/OCR pipelines, native PDF libraries (`pdfium`), concurrency budgets (`DeepDocConcurrency` and `PageConcurrency`), and build tag-based `nocgo` fallback modes.

Sources: `internal/deepdoc/parser/pdf/parser.go:21-27]()`

---

## RAGAnalyzer: Native Tokenizer and Ingestion Chunking Dependencies

### Overview

RAGFlow integrates tokenizers and text processing utilities to handle token counting, chunking limits, and structure parsing. While tokenizers handle BPE tables, native bindings and token processing helpers ensure consistency with document analysis pipelines.

### Implementation Details

- The tokenizer subsystem and chunking components dispatch ingestion DSL payloads to typed constructors.
- The core PDF parser struct `Parser` manages state-free execution (`internal/deepdoc/parser/pdf/parser.go:21-26]`), processing raw bytes via underlying PDF engines.
- On-demand PDF section cropping is implemented via conditional build constraints, re-acquiring source binaries to crop images and tables dynamically.

Sources: `internal/deepdoc/parser/pdf/parser.go:21-26]()`

---

## DeepDoc Native ONNX Runtime Wrappers and Inference Architecture

### Overview

The DeepDoc subsystem performs advanced PDF parsing, layout detection (DLA), OCR, and table recognition (TSR) using ONNX machine learning models via native runtime wrappers.

### Key Native Package and Model Artifacts

- The package `github.com/infiniflow/onnxruntime_go` provides the CGO bindings wrapping the ONNX Runtime C APIs, pinned via private Go module configuration (`.github/workflows/sep-tests.yml:33-40]`).
- The Go DeepDoc inference engine loads canonical model files (`det.ort`, `layout.ort`, `tsr.ort`, `rec.ort`) provisioned via container build environments (`Dockerfile:28-53]`) to execute spatial inference per page via `processPage` (`internal/deepdoc/parser/pdf/parser.go:169-193]`).
- OCR text detection and recognition are handled by `OCRImage` (`internal/deepdoc/parser/pdf/parser_ocr.go:30-32]`) and `ocrDetectAndRecognize` (`internal/deepdoc/parser/pdf/parser_ocr.go:34-181]`).

### Concurrency Budgets and Batch Execution

- **OCR Batching**: OCR recognition batches crops using `recBatchNum = 16` to mirror Python's `TextRecognizer.rec_batch_num` (`internal/deepdoc/parser/pdf/parser_ocr.go:19-25]`). The OCR loop sorts crops by aspect ratio and chunks them into sub-batches, padding each sub-batch only to its local maximum width (`internal/deepdoc/parser/pdf/parser_ocr.go:119-137]`).

Sources: `.github/workflows/sep-tests.yml:33-40](), Dockerfile:28-53](), internal/deepdoc/parser/pdf/parser.go:169-193](), internal/deepdoc/parser/pdf/parser_ocr.go:19-137]()`

---

## Native PDF Libraries, Cropping, and Layout Processing

### Overview

Document parsing across formats relies on statically linked native libraries such as `pdfium` and `pdf_oxide` (`build.sh:62-71]`). 

### Layout Dedup and Annotation

- Layout post-processing includes identical text deduplication (`layout.DedupIdenticalText` in `internal/deepdoc/parser/pdf/layout/layout.go:43-124]`) and substring overlap elimination (`layout.DedupSubstringOverlaps` in `internal/deepdoc/parser/pdf/layout/layout.go:164-175]`) to prevent OCR duplicate detections.
- Header, footer, and table-of-contents filtering (`RemoveHeaderFooterBoxes` and TOC removal utilities in `internal/deepdoc/parser/pdf/layout/toc_header_footer.go:19-120]`) clean up structural noise from document parses.

Sources: `build.sh:62-71](), internal/deepdoc/parser/pdf/layout/layout.go:43-175](), internal/deepdoc/parser/pdf/layout/toc_header_footer.go:19-120]()`

---

## Build System, Static Linkage, and CGO Environment

### Build Tags and Fallbacks

- Go build tags permit conditional compilation, allowing `nocgo` fallback builds where native bindings are disabled or stubbed out for restricted environments.
- When `cgo` is enabled, PDFium, ONNX Runtime, and other native dependencies are linked directly into the server binary via static archives managed through `build.sh` (`build.sh:28-43]`) and verified in continuous integration workflows (`.github/workflows/sep-tests.yml:33-40]`).

Sources: `build.sh:28-43](), .github/workflows/sep-tests.yml:33-40]()`

---

## Data Flow: From Natural Language Space to Native Code Components

This diagram bridges natural language concepts and user uploads to exact functions and structures in the Go codebase.

Diagram: Natural_Language_to_Code_Bridge_Parser

```mermaid
graph LR
  subgraph "Natural_Language_Space"
    UserDoc["User Upload PDF Document"]
    IngestPipeline["Ingestion & Parsing Pipeline"]
    OCRTextRec["OCR Text Recognition"]
  end

  subgraph "Code_Entity_Space"
    ParserObj["internal/deepdoc/parser/pdf/parser.go::Parser"]
    ProcessPageFunc["internal/deepdoc/parser/pdf/parser.go::Parser.processPage"]
    OCRMethod["internal/deepdoc/parser/pdf/parser_ocr.go::OCRImage"]
  end

  subgraph "Native_Code_Space"
    ORTBinding["github.com/infiniflow/onnxruntime_go"]
    PDFEngine["pdf.PDFEngine"]
  end

  UserDoc --> IngestPipeline
  IngestPipeline --> ParserObj
  ParserObj --> ProcessPageFunc
  ProcessPageFunc --> OCRMethod
  OCRMethod --> ORTBinding
  ProcessPageFunc --> PDFEngine
```

Sources: `internal/deepdoc/parser/pdf/parser.go:21-27](), internal/deepdoc/parser/pdf/parser_ocr.go:30-32]()`

---

## Data Flow: Layout Processing and Table Reconstruction Pipeline

Diagram: Layout_and_Table_Pipeline_Bridge

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    PDFPages["Raw PDF Page Content"]
    TableExtract["Table & Layout Extraction"]
  end

  subgraph "Code_Entity_Space"
    ProcessPageMethod["internal/deepdoc/parser/pdf/parser.go::Parser.processPage"]
    DedupIdentical["internal/deepdoc/parser/pdf/layout/layout.go::DedupIdenticalText"]
    DedupSub["internal/deepdoc/parser/pdf/layout/layout.go::DedupSubstringOverlaps"]
    TOCFilter["internal/deepdoc/parser/pdf/layout/toc_header_footer.go::RemoveHeaderFooterBoxes"]
  end

  subgraph "Native_Code_Space"
    ORTInference["ONNX Runtime Session Execute"]
  end

  PDFPages --> ProcessPageMethod
  ProcessPageMethod --> DedupIdentical
  ProcessPageMethod --> DedupSub
  ProcessPageMethod --> TOCFilter
  ProcessPageMethod --> ORTInference
```

Sources: `internal/deepdoc/parser/pdf/parser.go:169-193](), internal/deepdoc/parser/pdf/layout/layout.go:43-175](), internal/deepdoc/parser/pdf/layout/toc_header_footer.go:19-120]()`

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/app.tsx](web/src/app.tsx)
- [web/src/components/ui/badge.tsx](web/src/components/ui/badge.tsx)
- [web/src/components/ui/button.tsx](web/src/components/ui/button.tsx)
- [web/src/components/ui/checkbox.tsx](web/src/components/ui/checkbox.tsx)
- [web/src/constants/common.ts](web/src/constants/common.ts)
- [web/src/locales/config.ts](web/src/locales/config.ts)
- [web/src/pages/datasets/dataset-card.tsx](web/src/pages/datasets/dataset-card.tsx)
- [web/src/pages/home/applications.tsx](web/src/pages/home/applications.tsx)
- [web/src/pages/home/banner.tsx](web/src/pages/home/banner.tsx)
- [web/src/pages/home/datasets.tsx](web/src/pages/home/datasets.tsx)
- [web/src/pages/home/index.tsx](web/src/pages/home/index.tsx)
- [web/tailwind.config.js](web/tailwind.config.js)
- [web/tailwind.css](web/tailwind.css)

</details>



The RAGFlow frontend is a modern React-based web application built with Vite that provides the user interface for all system features including dataset management, chat assistants, agent workflows, and search interfaces. The application emphasizes internationalization (supporting 15+ languages), theming (light/dark mode), and a component-driven architecture using a hybrid UI library approach.

For detailed information about specific frontend subsystems, see [Internationalization System](#4.1), [UI Component Architecture](#4.2), [Theming and Build Setup](#4.3), and [Page Structure and State Management](#4.4). For backend API integration, see [Backend API System](#7) and [API Architecture and Python SDK](#7.1).

---

## Technology Stack

The frontend leverages a rich set of technologies chosen for scalability, usability, and modern UX:

| Category         | Technology               | Version  | Purpose                                      |
|------------------|--------------------------|----------|----------------------------------------------|
| Build Tool       | Vite                     | 7.3.7    | Fast dev server and production bundler       |
| Framework        | React                    | 18.2.0   | UI component library                          |
| Routing          | React Router             | 7.10.1   | Declarative client-side routing               |
| UI Libraries     | Ant Design               | 5.2.6    | Icons, common UI components                   |
|                  | Radix UI                 | 1.1.4    | Accessible headless primitives                |
|                  | Tailwind CSS             | 3.x      | Utility-first styling with CSS variables     |
| State Management | React Query              | 5.40.0   | Server state caching and synchronization      |
|                  | Zustand                  | 4.5.2    | Client-side global store management            |
| i18n             | i18next                  | 23.7.16  | Internationalization framework                 |
| Visualization    | React Flow (`@xyflow/react`) | 12.3.6  | Node-based graph editor for agent canvas      |
| Type System      | TypeScript               | 5.9.3    | Static type checking                           |

Sources: [web/package.json:1-195]()

---

## Application Entry Point and Provider Hierarchy

The root of the frontend is the `AppContainer` component located in `web/src/app.tsx`. This component sets up the global provider hierarchy essential for theming, routing, state management, tooltips, and notifications.

### Diagram: Root Provider Hierarchy
```mermaid
graph TB
    AppContainer["AppContainer"]
    RootProvider["RootProvider"]
    TooltipProvider["TooltipProvider"]
    QueryClientProvider["QueryClientProvider"]
    ThemeProvider["ThemeProvider"]
    Root["Root"]
    RouterProviderWrapper["RouterProviderWrapper"]
    
    AppContainer --> RootProvider
    RootProvider --> TooltipProvider
    TooltipProvider --> QueryClientProvider
    QueryClientProvider --> ThemeProvider
    ThemeProvider --> Root
    Root --> RouterProviderWrapper
    
    subgraph "Global_Services"
        queryClient["queryClient Instance"]
        theme["ThemeEnum.Dark Default Theme"]
        i18n["i18n Instance"]
    end
    
    QueryClientProvider -.-> queryClient
    ThemeProvider -.-> theme
    Root -.-> i18n
    
    subgraph "Toast_Notifications"
        Sonner["Sonner Toaster"]
        Toaster["Toaster"]
    end
    
    Root --> Sonner
    Root --> Toaster
```
Sources: [web/src/app.tsx:1-121]()

### Key Provider Roles

- **`QueryClientProvider`**: Supplies React Query's client which handles server state fetching, caching, and background update of data with options disabling refetch on window focus and setting a retry policy [web/src/app.tsx:72-79]().
- **`ThemeProvider`**: Manages theming modes (`dark`, `light`, `system`), defaulting to dark theme via `ThemeEnum.Dark` and persists the user's theme preference using localStorage (`"ragflow-ui-theme"` key) [web/src/app.tsx:97-100]().
- **`RootProvider`**: Wraps the app with tooltip context and React Query's provider, additionally triggering language initialization for i18n [web/src/locales/config.ts:125-129]().
- **`TooltipProvider`**: Provides accessible tooltip support using Radix UI primitives [web/src/app.tsx:95]().
- **Toasters**: Two kinds of toast notifications, `Sonner` (a rich, positioned toaster) and a custom `Toaster`, provide transient UI feedback [web/src/app.tsx:17-18]().

Sources: [web/src/app.tsx:1-121](), [web/src/locales/config.ts:125-129]()

---

## State Management Architecture

RAGFlow's frontend adopts a hybrid state management approach balancing server and client state needs:

- **Server State**: React Query handles fetching, caching, and synchronization of data from backend APIs. This includes datasets, chat conversations, agents, searches, memory objects, etc [web/src/app.tsx:72-79](), [web/package.json:69]().
- **Client State**: Zustand is used for frontend local UI states such as modal visibility, canvas editor state, or ephemeral UI controls not persisted on backend [web/package.json:135]().
- **Persistence**: User preferences such as theme choice and language preference are saved to `localStorage` and integrated with `next-themes` and `i18next` for consistency across sessions [web/src/app.tsx:97-100](), [web/src/locales/config.ts:116-118]().

Sources: [web/src/app.tsx:72-120](), [web/package.json:69,135](), [web/src/locales/config.ts:116-118]()

---

## UI Component Architecture

The UI design follows a layered component strategy combining primitives, third-party libraries, and custom-built UI elements:

- **Radix UI Primitives**: Employed for accessible building blocks such as accordions, dialogs, popovers, checkboxes, switches, tabs, toast notifications, etc [web/package.json:42-57]().
- **Ant Design**: Primarily provides icons and complex visualization components, complementing Radix UI and custom components [web/package.json:10-11]().
- **Custom Components**: Extensive custom components built with Tailwind and `class-variance-authority`, including a versatile `Button` component with variants, sizes, and states, badges, modals, and notification toasters [web/src/components/ui/button.tsx:1-202]().
- **Visualization and Graph Editing**: For agent workflows and canvas editing, a custom fork of React Flow (`@xyflow/react`) offers powerful node and edge management capabilities [web/package.json:66]().
- **Document Preview**: Specialized React components enable inline previews of Word documents (`@extend-ai/react-docx`), Excel (`@js-preview/excel`), PowerPoint (`pptx-preview`), Markdown, and PDFs [web/package.json:25,28,98]().

### Diagram: Dataset Component Data Flow
```mermaid
graph LR
    Datasets["Datasets"]
    useFetchNextKnowledgeListByPage["useFetchNextKnowledgeListByPage"]
    DatasetCard["DatasetCard"]
    HomeCard["HomeCard"]
    Navigate["navigateToDataset"]

    Datasets --> useFetchNextKnowledgeListByPage
    Datasets --> DatasetCard
    DatasetCard --> HomeCard
    DatasetCard --> Navigate
```
Sources: [web/src/pages/home/datasets.tsx:18-120](), [web/src/pages/datasets/dataset-card.tsx:23-52]()

Sources: [web/package.json:10-125](), [web/src/pages/home/datasets.tsx:8-52](), [web/src/pages/datasets/dataset-card.tsx:16-40](), [web/src/components/ui/button.tsx:1-202]()

---

## Internationalization System

The frontend uses `i18next` to provide internationalization encompassing:

- **Extensive Language Support**: Over 15 languages including English, Simplified and Traditional Chinese, Russian, Indonesian, Spanish, Vietnamese, Japanese, Portuguese (Brazil), German, French, Italian, Bulgarian, Arabic, Turkish, Korean, and others supported with language code and locale mappings [web/src/constants/common.ts:18-102](), [web/src/locales/config.ts:14-33]().
- **Lazy Loading of Locale Data**: Language translation resources are split by language and feature namespaces; they load asynchronously on demand to optimize initial load time and provide a fallback [web/src/locales/config.ts:80-100]().
- **Language Detection and Persistence**: The language detector primarily uses localStorage. DOM language attributes and directionality are set accordingly [web/src/locales/config.ts:57-61]().

For details, see [Internationalization System](#4.1).

Sources: [web/src/locales/config.ts:1-129](), [web/package.json:83](), [web/src/constants/common.ts:18-102]()

---

## Theming and Build Setup

The theming and build subsystem combines CSS variables, Tailwind CSS, and Vite:

- **CSS Variable Theming**: Theme semantic colors and design tokens are defined as CSS custom properties in `web/tailwind.css`, with distinct sets for light (`:root`) and dark (`.dark`) modes [web/tailwind.css:6-217]().
- **Tailwind CSS Integration**: The Tailwind config (`web/tailwind.config.js`) maps CSS variables into Tailwind utility classes. It extends breakpoints, border radii, colors, and custom keyframes [web/tailwind.config.js:1-192]().
- **Theme Switching Logic**: `ThemeProvider` in the app harness toggles these CSS classes based on user preference or system settings, storing choice in localStorage [web/src/app.tsx:97-100]().
- **Build Tooling**: The frontend uses Vite for fast development and optimized production builds. Environment files and plugin configurations support React, TypeScript, and static asset handling [web/package.json:8-18]().

For details, see [Theming and Build Setup](#4.3).

Sources: [web/tailwind.css:1-217](), [web/tailwind.config.js:1-192](), [web/src/app.tsx:97-100](), [web/package.json:8-18]()

---

## Page Structure and State Management

The frontend organizes content with React Router and modular page components:

- **Routing**: Routes defined via React Router's router support lazy-loaded components and nested layouts. Primary routes include `home`, `datasets`, `chat`, `agent`, `search`, `memory`, `files`, and `user-setting` [web/src/pages/home/index.tsx:1-21]().
- **Server State Management**: Each route fetches data using React Query, caching backend responses for efficiency and smooth UX [web/src/app.tsx:72-79]().
- **Client UI State**: Local state such as modals, selections, and transient UI flags are managed with Zustand stores [web/package.json:135]().

For details, see [Page Structure and State Management](#4.4).

Sources: [web/src/app.tsx:72-113](), [web/package.json:69,135](), [web/src/pages/home/index.tsx:1-21]()

---

This high-level overview introduces the major subsystems of the RAGFlow frontend application. For deeper technical details, refer to the linked child pages:

- [Internationalization System](#4.1) — i18n supporting 15+ languages, translation key hierarchy by feature, lazy locale loading, and language switching.
- [UI Component Architecture](#4.2) — Ant Design + Radix UI + custom primitives, shared form field components, dynamic forms, tables, dialogs, and React Flow usage in the agent canvas.
- [Theming and Build Setup](#4.3) — Tailwind config, CSS-variable theming, dark/light mode, and the Vite build/dev-server configuration with env files.
- [Page Structure and State Management](#4.4) — Routing, React Query server state, Zustand client state, and provider hierarchy across home/dataset/chat/agent/search/memory/files/user-setting pages.

Sources: All files cited above.

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/app.tsx](web/src/app.tsx)
- [web/src/components/ui/badge.tsx](web/src/components/ui/badge.tsx)
- [web/src/components/ui/button.tsx](web/src/components/ui/button.tsx)
- [web/src/components/ui/checkbox.tsx](web/src/components/ui/checkbox.tsx)
- [web/src/constants/common.ts](web/src/constants/common.ts)
- [web/src/locales/ar.ts](web/src/locales/ar.ts)
- [web/src/locales/bg.ts](web/src/locales/bg.ts)
- [web/src/locales/config.ts](web/src/locales/config.ts)
- [web/src/locales/de.ts](web/src/locales/de.ts)
- [web/src/locales/en.ts](web/src/locales/en.ts)
- [web/src/locales/es.ts](web/src/locales/es.ts)
- [web/src/locales/fr.ts](web/src/locales/fr.ts)
- [web/src/locales/id.ts](web/src/locales/id.ts)
- [web/src/locales/it.ts](web/src/locales/it.ts)
- [web/src/locales/ja.ts](web/src/locales/ja.ts)
- [web/src/locales/ko.ts](web/src/locales/ko.ts)
- [web/src/locales/pt-br.ts](web/src/locales/pt-br.ts)
- [web/src/locales/ru.ts](web/src/locales/ru.ts)
- [web/src/locales/tr.ts](web/src/locales/tr.ts)
- [web/src/locales/vi.ts](web/src/locales/vi.ts)
- [web/src/locales/zh-traditional.ts](web/src/locales/zh-traditional.ts)
- [web/src/locales/zh.ts](web/src/locales/zh.ts)
- [web/src/pages/datasets/dataset-card.tsx](web/src/pages/datasets/dataset-card.tsx)
- [web/src/pages/home/applications.tsx](web/src/pages/home/applications.tsx)
- [web/src/pages/home/banner.tsx](web/src/pages/home/banner.tsx)
- [web/src/pages/home/datasets.tsx](web/src/pages/home/datasets.tsx)
- [web/src/pages/home/index.tsx](web/src/pages/home/index.tsx)
- [web/tailwind.config.js](web/tailwind.config.js)
- [web/tailwind.css](web/tailwind.css)

</details>



This document details the internationalization (i18n) system implemented in the RAGFlow web frontend. The system enables rich multilingual user interfaces through a structured translation key hierarchy, supporting dynamic language loading and seamless localization for over 15 languages.

## Overview

RAGFlow's internationalization infrastructure is based on the widely used [`i18next`](https://www.i18next.com/) library, with the React integration provided by [`react-i18next`](https://react.i18next.com/). The system supports 15+ languages including English, Simplified & Traditional Chinese, Japanese, Russian, German, French, Spanish, Italian, Dutch, Portuguese (Brazil), Vietnamese, Indonesian, Bulgarian, Arabic, and Turkish.

To optimize frontend performance and reduce initial bundle size, the English locale (`en`) forms a static base bundle included in the main JavaScript payload. Other languages are lazy-loaded asynchronously on demand when the user switches language or on first rendering in their locale. This dynamic import mechanism reduces the initial load, accelerating page rendering especially for users who keep English as default.

The i18n module organizes translation keys by feature namespaces, facilitating maintainable, modular translation management. It provides a consistent method to switch languages on the fly and to interpolate dynamic content within strings.

Sources: [web/src/locales/en.ts:1-187](), [web/src/locales/zh.ts:1-220](), [web/src/locales/zh-traditional.ts:1-188](), [web/src/locales/ja.ts:1-224](), [web/src/locales/vi.ts:1-153](), [web/src/locales/de.ts:1-174](), [web/src/locales/ru.ts:1-186](), [web/src/locales/id.ts:1-149](), [web/src/locales/pt-br.ts:1-145]()

## Supported Languages

RAGFlow supports the following languages, each identified by their locale code and backed by TypeScript translation files under `web/src/locales/`:

| Language             | Locale Code      | File                  |
|----------------------|------------------|-----------------------|
| English              | `en`             | `en.ts`               |
| Simplified Chinese   | `zh`             | `zh.ts`               |
| Traditional Chinese  | `zh-traditional` | `zh-traditional.ts`   |
| Russian              | `ru`             | `ru.ts`               |
| Indonesian           | `id`             | `id.ts`               |
| Japanese             | `ja`             | `ja.ts`               |
| Vietnamese           | `vi`             | `vi.ts`               |
| Portuguese (Brazil)  | `pt-br`          | `pt-br.ts`            |
| German               | `de`             | `de.ts`               |
| Italian              | `it`             | `it.ts`               |
| Spanish              | `es`             | `es.ts`               |
| French               | `fr`             | `fr.ts`               |
| Bulgarian            | `bg`             | `bg.ts`               |
| Arabic               | `ar`             | `ar.ts`               |
| Turkish              | `tr`             | `tr.ts`               |

Each file exports a nested JSON-like object under the top-level `translation` key, extending from general to feature-focused keys.

Sources: [web/src/locales/en.ts:3-60](), [web/src/locales/zh.ts:3-60](), [web/src/locales/zh-traditional.ts:3-60](), [web/src/locales/ja.ts:3-60](), [web/src/locales/vi.ts:3-48](), [web/src/locales/de.ts:3-56](), [web/src/locales/ru.ts:3-60](), [web/src/locales/id.ts:3-44](), [web/src/locales/pt-br.ts:3-50]()

## System Architecture and Data Flow

The i18n system integrates static and runtime translation sources with React components, enabling lazy loading and language switching. The key components are:

- **Translation Files:** Statically authored `.ts` files exporting the language-specific translation JSON.
- **i18next Core:** Provides language detection, resource management, and translation querying.
- **Language Detection:** Detects browser language or falls back to default on load.
- **Lazy Loading:** Dynamically imports language packs other than English.
- **React Integration:** The `useTranslation` hook supplies access to the current translation function `t()`.

### Data Flow Diagram: Translation Files to React UI Components

Diagram: "i18nDataFlow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Translation_Files]"
        EN["web/src/locales/en.ts"]
        ZH["web/src/locales/zh.ts"]
        ZHTR["web/src/locales/zh-traditional.ts"]
        JA["web/src/locales/ja.ts"]
        RU["web/src/locales/ru.ts"]
        IT["web/src/locales/it.ts"]
        ID["web/src/locales/id.ts"]
        ES["web/src/locales/es.ts"]
        FR["web/src/locales/fr.ts"]
        DE["web/src/locales/de.ts"]
        PTBR["web/src/locales/pt-br.ts"]
        VI["web/src/locales/vi.ts"]
        TR["web/src/locales/tr.ts"]
        BG["web/src/locales/bg.ts"]
        AR["web/src/locales/ar.ts"]
    end

    subgraph "CodeEntitySpace [i18n_Core_Engine]"
        I18N_INIT["i18next.init()"]
        LANG_DETECTOR["LanguageDetectorPlugin"]
        LOAD_LANG["loadLanguageAsync(lang)"]
        CHANGE_LANG["changeLanguageAsync(lang)"]
    end

    subgraph "UILayer [React_Components]"
        USE_TRANS["useTranslation()"]
        T_FUNCTION["t(key, options)"]
        LANG_SELECTOR["LanguageSelectionUI"]
        COMMON_UI["CommonUIComponents"]
        LOGIN_UI["AuthenticationUIComponents"]
        HEADER_UI["HeaderNavigationUI"]
        SKILLS_UI["SkillsManagementUI"]
        MEMORIES_UI["MemoryManagementUI"]
        KNOWLEDGE_UI["KnowledgeBaseUI"]
    end

    EN --> I18N_INIT
    LOAD_LANG --> EN
    CHANGE_LANG --> LOAD_LANG
    LANG_DETECTOR --> I18N_INIT
    I18N_INIT --> USE_TRANS
    USE_TRANS --> T_FUNCTION
    
    T_FUNCTION --> COMMON_UI
    T_FUNCTION --> LOGIN_UI
    T_FUNCTION --> HEADER_UI
    T_FUNCTION --> SKILLS_UI
    T_FUNCTION --> MEMORIES_UI
    T_FUNCTION --> KNOWLEDGE_UI
    T_FUNCTION --> LANG_SELECTOR
```
Sources: [web/src/locales/en.ts:1-2](), [web/src/locales/ja.ts:1-2](), [web/src/locales/zh.ts:1-2](), [web/src/locales/tr.ts:1-2]()

## Translation Key Hierarchy

Translations use a well-defined hierarchical namespace rooted in the `translation` namespace. This structure ensures clear separation of concerns, easier translation management, and mitigates key name clashes.

### Key Namespace Domains by UI Feature

Diagram: "i18nNamespaceHierarchy"
```mermaid
graph TD
    ROOT["translation"]
    COMMON["common"]
    LOGIN["login"]
    HEADER["header"]
    SKILLS["skills"]
    MEMORIES["memories / memory"]
    KNOWLEDGE["knowledgeList / knowledgeDetails"]

    ROOT --> COMMON
    ROOT --> LOGIN
    ROOT --> HEADER
    ROOT --> SKILLS
    ROOT --> MEMORIES
    ROOT --> KNOWLEDGE

    COMMON --> COMMON_KEYS["confirm, back, delete, language, mcp"]
    LOGIN --> LOGIN_KEYS["loginTitle, signUpTitle, emailLabel, passwordPlaceholder"]
    SKILLS --> SKILLS_KEYS["createSpace, uploadSkill, skillName, validation, metadata"]
    MEMORIES --> MEMORIES_KEYS["createMemory, memoryType, messages, config, llmTooltip"]
    KNOWLEDGE --> KNOWLEDGE_KEYS["createKnowledgeBase, metadata, chunkMethod, parsingStatus"]
```
Sources: [web/src/locales/en.ts:3-187](), [web/src/locales/zh.ts:80-220](), [web/src/locales/de.ts:73-174](), [web/src/locales/ru.ts:80-186](), [web/src/locales/zh-traditional.ts:82-188](), [web/src/locales/tr.ts:97-186]()

## Technical Implementation Details

### Interpolation and Parameterized Translations

Translation strings support variable interpolation with the `{{variable}}` syntax. This flexibility allows inserting dynamic data such as counts, usernames, or other runtime parameters into translations.

Example snippets from English translations:

```ts
"skills.filesCount": "{{count}} files",
"common.top": "Top {{top}}",
"common.descriptionMaxLength": "Description must be at most {{max}} characters.",
```

Interpolation is handled transparently by the `t()` function provided by `useTranslation()` and supports pluralization and formatting when necessary.

Sources: [web/src/locales/en.ts:18-25](), [web/src/locales/en.ts:27-28](), [web/src/locales/en.ts:174]()

### Deeply Nested Keys and Rich Metadata

Several translation namespaces contain complex nested keys for advanced application scenarios:

- **Memory subsystem**: Includes explanation tooltips for different memory types (raw, semantic, episodic, procedural), size calculations, deletion warnings, and UI labels for memory sessions and messages.
- **Skills UI**: Has detailed validation messages (e.g., missing `SKILL.md` file, incorrect version formats), semantic version help text, file upload status messages, and metadata field descriptions.
- **Knowledge base UI**: Contains elaborate chunking method explanations, parsing progress messages, retrieval similarity threshold tooltips, and dataset configuration terms.

This structure ensures the frontend can express detailed contextual information, improving end-user clarity in various locales.

Sources: [web/src/locales/en.ts:144-187](), [web/src/locales/zh.ts:124-220](), [web/src/locales/de.ts:113-174](), [web/src/locales/ru.ts:120-186](), [web/src/locales/zh-traditional.ts:92-188](), [web/src/locales/tr.ts:143-186]()

---

## Summary Diagram: Mapping Natural Language System to Code Entities

Diagram: "i18nCodeEntityMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Translation_Files]"
        NL1["web/src/locales/en.ts"]
        NL2["web/src/locales/ja.ts"]
        NL3["web/src/locales/zh.ts"]
    end

    subgraph "CodeEntitySpace [i18n_Core_Engine]"
        CE1["i18next.init()"]
        CE2["loadLanguageAsync(lang)"]
        CE3["changeLanguageAsync(lang)"]
        CE4["useTranslation()"]
    end

    subgraph "UILayer [React_Components]"
        UIComponents["UIComponents"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE2

    CE1 --> CE4
    CE2 --> CE3
    CE3 --> CE4

    CE4 --> UIComponents
```
Sources: [web/src/locales/en.ts:1-2](), [web/src/locales/ja.ts:1-2](), [web/src/locales/zh.ts:1-2](), [web/src/locales/tr.ts:1-2]()

---

# References

- `web/src/locales/en.ts`, lines 1-187  
- `web/src/locales/zh.ts`, lines 1-220  
- `web/src/locales/zh-traditional.ts`, lines 1-188  
- `web/src/locales/ja.ts`, lines 1-224  
- `web/src/locales/vi.ts`, lines 1-153  
- `web/src/locales/de.ts`, lines 1-174  
- `web/src/locales/ru.ts`, lines 1-186  
- `web/src/locales/id.ts`, lines 1-149  
- `web/src/locales/pt-br.ts`, lines 1-145  
- `web/src/locales/es.ts`, lines 1-141  
- `web/src/locales/fr.ts`, lines 1-172  
- `web/src/locales/tr.ts`, lines 1-186

---

# Page: UI Component Architecture

# UI Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/.storybook/main.ts](web/.storybook/main.ts)
- [web/.storybook/preview.ts](web/.storybook/preview.ts)
- [web/src/components/api-service/chat-overview-modal/anchor.tsx](web/src/components/api-service/chat-overview-modal/anchor.tsx)
- [web/src/components/api-service/chat-overview-modal/api-content.tsx](web/src/components/api-service/chat-overview-modal/api-content.tsx)
- [web/src/components/api-service/chat-overview-modal/backend-service-api.tsx](web/src/components/api-service/chat-overview-modal/backend-service-api.tsx)
- [web/src/components/api-service/chat-overview-modal/markdown-toc.tsx](web/src/components/api-service/chat-overview-modal/markdown-toc.tsx)
- [web/src/components/auto-keywords-form-field.tsx](web/src/components/auto-keywords-form-field.tsx)
- [web/src/components/children-delimiter-form.test.tsx](web/src/components/children-delimiter-form.test.tsx)
- [web/src/components/children-delimiter-form.tsx](web/src/components/children-delimiter-form.tsx)
- [web/src/components/delimiter-form-field.tsx](web/src/components/delimiter-form-field.tsx)
- [web/src/components/dynamic-form.tsx](web/src/components/dynamic-form.tsx)
- [web/src/components/entity-types-form-field.tsx](web/src/components/entity-types-form-field.tsx)
- [web/src/components/excel-to-html-form-field.tsx](web/src/components/excel-to-html-form-field.tsx)
- [web/src/components/llm-setting-items/slider.tsx](web/src/components/llm-setting-items/slider.tsx)
- [web/src/components/max-token-number-from-field.tsx](web/src/components/max-token-number-from-field.tsx)
- [web/src/components/message-history-window-size-item.tsx](web/src/components/message-history-window-size-item.tsx)
- [web/src/components/originui/calendar/index.less](web/src/components/originui/calendar/index.less)
- [web/src/components/originui/calendar/index.tsx](web/src/components/originui/calendar/index.tsx)
- [web/src/components/originui/number-input.tsx](web/src/components/originui/number-input.tsx)
- [web/src/components/page-rank-form-field.tsx](web/src/components/page-rank-form-field.tsx)
- [web/src/components/rerank.tsx](web/src/components/rerank.tsx)
- [web/src/components/similarity-slider/index.tsx](web/src/components/similarity-slider/index.tsx)
- [web/src/components/slider-input-form-field.tsx](web/src/components/slider-input-form-field.tsx)
- [web/src/components/top-n-item.tsx](web/src/components/top-n-item.tsx)
- [web/src/components/ui/input.tsx](web/src/components/ui/input.tsx)
- [web/src/components/ui/message.ts](web/src/components/ui/message.ts)
- [web/src/components/ui/ragflow-pagination.tsx](web/src/components/ui/ragflow-pagination.tsx)
- [web/src/components/ui/select.tsx](web/src/components/ui/select.tsx)
- [web/src/components/ui/spin.tsx](web/src/components/ui/spin.tsx)
- [web/src/components/ui/switch.tsx](web/src/components/ui/switch.tsx)
- [web/src/constants/form.ts](web/src/constants/form.ts)
- [web/src/pages/agent/form/categorize-form/dynamic-categorize.tsx](web/src/pages/agent/form/categorize-form/dynamic-categorize.tsx)
- [web/src/pages/agent/form/categorize-form/dynamic-example.tsx](web/src/pages/agent/form/categorize-form/dynamic-example.tsx)
- [web/src/pages/agent/form/categorize-form/index.tsx](web/src/pages/agent/form/categorize-form/index.tsx)
- [web/src/pages/agent/form/categorize-form/use-form-schema.ts](web/src/pages/agent/form/categorize-form/use-form-schema.ts)
- [web/src/pages/agent/form/token-chunker-form/index.tsx](web/src/pages/agent/form/token-chunker-form/index.tsx)
- [web/src/pages/agent/form/variable-aggregator-form/name-input.tsx](web/src/pages/agent/form/variable-aggregator-form/name-input.tsx)
- [web/src/pages/dataset/dataset-overview/overview-table.tsx](web/src/pages/dataset/dataset-overview/overview-table.tsx)
- [web/src/pages/next-chats/chat/app-settings/dynamic-variable.tsx](web/src/pages/next-chats/chat/app-settings/dynamic-variable.tsx)
- [web/src/pages/user-setting/data-source/add-datasource-modal.tsx](web/src/pages/user-setting/data-source/add-datasource-modal.tsx)
- [web/src/pages/user-setting/data-source/component/added-source-card.tsx](web/src/pages/user-setting/data-source/component/added-source-card.tsx)
- [web/src/pages/user-setting/data-source/component/box-token-field.tsx](web/src/pages/user-setting/data-source/component/box-token-field.tsx)
- [web/src/pages/user-setting/data-source/component/gmail-token-field.tsx](web/src/pages/user-setting/data-source/component/gmail-token-field.tsx)
- [web/src/pages/user-setting/data-source/component/google-drive-token-field.tsx](web/src/pages/user-setting/data-source/component/google-drive-token-field.tsx)
- [web/src/pages/user-setting/data-source/constant/bitbucket-constant.tsx](web/src/pages/user-setting/data-source/constant/bitbucket-constant.tsx)
- [web/src/pages/user-setting/data-source/constant/confluence-constant.tsx](web/src/pages/user-setting/data-source/constant/confluence-constant.tsx)
- [web/src/pages/user-setting/data-source/constant/jira-constant.tsx](web/src/pages/user-setting/data-source/constant/jira-constant.tsx)
- [web/src/pages/user-setting/data-source/constant/s3-constant.tsx](web/src/pages/user-setting/data-source/constant/s3-constant.tsx)
- [web/src/pages/user-setting/data-source/constant/seafile-constant.tsx](web/src/pages/user-setting/data-source/constant/seafile-constant.tsx)
- [web/src/pages/user-setting/data-source/data-source-detail-page/index.tsx](web/src/pages/user-setting/data-source/data-source-detail-page/index.tsx)
- [web/src/pages/user-setting/data-source/hooks.ts](web/src/pages/user-setting/data-source/hooks.ts)
- [web/src/pages/user-setting/data-source/index.tsx](web/src/pages/user-setting/data-source/index.tsx)
- [web/src/pages/user-setting/setting-api/index.tsx](web/src/pages/user-setting/setting-api/index.tsx)
- [web/src/pages/user-setting/setting-model/langfuse/index.tsx](web/src/pages/user-setting/setting-model/langfuse/index.tsx)
- [web/src/services/data-source-service.ts](web/src/services/data-source-service.ts)
- [web/src/stories/avatar-upload.stories.ts](web/src/stories/avatar-upload.stories.ts)
- [web/src/stories/calendar.stories.tsx](web/src/stories/calendar.stories.tsx)
- [web/src/stories/collapse.stories.tsx](web/src/stories/collapse.stories.tsx)
- [web/src/stories/modal.stories.tsx](web/src/stories/modal.stories.tsx)
- [web/src/stories/number-input.stories.ts](web/src/stories/number-input.stories.ts)

</details>



## Purpose and Scope

This page documents the UI component architecture of the RAGFlow web frontend (`web/src/`). The system relies on a hybrid UI stack combining **Ant Design (AntD)**, **Radix UI**, and custom UI primitives built with **Tailwind CSS**. It covers shared form field components, dynamic forms (`DynamicForm`), tabular data grids (`@tanstack/react-table`), dialogs, and graph workflow editing using React Flow (`@xyflow/react`) in the agent canvas.

Sources: [web/src/components/dynamic-form.tsx:1-49](), [web/src/components/ui/input.tsx:1-20](), [web/src/components/ui/select.tsx:1-15]()

---

## Architecture Overview and UI Layering

The RAGFlow frontend adopts a layered approach where raw browser primitives and headless UI building blocks are wrapped into high-level design system components and domain-specific configuration forms.

```mermaid
graph TD
    AppContainer["AppContainer web/src/app.tsx"] --> RootProvider["RootProvider web/src/app.tsx"]
    RootProvider --> ThemeProvider["ThemeProvider web/src/components/theme-provider.tsx"]
    RootProvider --> QueryClientProvider["QueryClientProvider"]
    RootProvider --> TooltipProvider["TooltipProvider"]

    useGraphStore["useGraphStore web/src/pages/agent/store.ts"] --> XYFlowState["@xyflow/react State"]
    reactQuery["React Query (Server State)"]
    ZustandStore["Zustand Client Store"]

    useForm["useForm react-hook-form"] --> zodResolver["zodResolver @hookform/resolvers/zod"]
    zodResolver --> FormSchema["FormSchema ZodSchema web/src/components/dynamic-form.tsx"]
    DynamicForm["DynamicForm web/src/components/dynamic-form.tsx"] --> useForm

    RadixPrimitives["Radix UI Primitives (Select, Dialog, Popover)"] --> TailwindCSS["Tailwind CSS web/tailwind.css"]
    TailwindCSS --> SharedFormFields["Shared Form Fields (Input, NumberInput, SliderInputFormField)"]
    AntD["Ant Design Components"] --> SharedFormFields

    XYFlowReact["@xyflow/react web/src/pages/agent/canvas/"] --> AgentNodes["Agent Node Components web/src/pages/agent/canvas/node/agent-node.tsx"]
    AgentNodes --> Handles["Handles (LeftEndHandle, CommonHandle)"]
```
Sources: [web/src/components/dynamic-form.tsx:17-49]()

---

## Ant Design, Radix UI, and Custom Component Primitives

RAGFlow combines three distinct UI libraries to balance enterprise functionality, accessibility, and visual customization:

- **Ant Design (AntD):** Selected for specific complex modal dialogs, icon sets, and structured enterprise UI affordances.
- **Radix UI:** Provides unstyled, accessible primitives (`Select`, `Dialog`, `Popover`, `Tabs`) that power keyboard navigation and ARIA compliance without locking down visual styling.
- **Custom Components:** Styled via **Tailwind CSS**, these components build on native or Radix elements to offer specialized RAG behaviors (e.g., `Input`, `NumberInput`, `MultiSelect`, `SliderInputFormField`).

### Key UI Primitives

- **Input & Variations:** `Input` supports prefixes, suffixes, password toggles, and clear states [web/src/components/ui/input.tsx:18-154](). Specialized variants include `SearchInput` and `BlurInput` (`InnerBlurInput`) [web/src/components/ui/input.tsx:160-213]().
- **NumberInput:** Extends native input controls with step increments/decrements, decimal precision clamping (`limitDecimals`), and integer restrictions (`BlockedIntegerKeys`) [web/src/components/originui/number-input.tsx:32-114]().
- **Select:** Built on `@radix-ui/react-select`, providing keyboard-accessible drop-downs, viewport scrolling, and indicator checks [web/src/components/ui/select.tsx:1-174]().

Sources: [web/src/components/ui/input.tsx:1-234](), [web/src/components/originui/number-input.tsx:1-259](), [web/src/components/ui/select.tsx:1-174]()

---

## Shared Form Fields and Dynamic Form System

Forms across dataset configuration, data source connections (`SourceDetailPage`), and agent node properties utilize a unified architecture combining **React Hook Form**, **Zod**, and declarative field configs.

### DynamicForm Implementation

The `DynamicForm` component parses an array of `FormFieldConfig` objects to render forms dynamically [web/src/components/dynamic-form.tsx:124-170]().

- **Field Type Enumeration (`FormFieldType`):** Supports text, email, password, number, textarea, select, multi-select, checkbox, switch, tag, segmented controls, and custom render functions [web/src/components/dynamic-form.tsx:63-76]().
- **Schema Generation (`generateSchema`):** Automatically maps `FormFieldConfig[]` entries into a unified `ZodSchema` using `z.coerce.number()`, `z.string().email()`, and custom validations [web/src/components/dynamic-form.tsx:173-206]().
- **Conditional Rendering:** Fields evaluate `shouldRender(formValues)` to dynamically display or hide themselves based on sibling form values [web/src/components/dynamic-form.tsx:108]().

```typescript
export interface FormFieldConfig {
  name: string;
  label: string;
  type: FormFieldType;
  required?: boolean;
  placeholder?: string;
  options?: { label: string; value: string }[];
  defaultValue?: any;
  shouldRender?: (formValues: any) => boolean;
  render?: (fieldProps: ControllerRenderProps) => React.ReactNode;
}
```
Sources: [web/src/components/dynamic-form.tsx:63-121](), [web/pages/user-setting/data-source/data-source-detail-page/index.tsx:68-129]()

### Specialized Form Components

- **SliderInputFormField:** Combines `SingleFormSlider` and `NumberInput` inside a react-hook-form `FormField`, supporting percentage conversions and step normalization [web/src/components/slider-input-form-field.tsx:51-160]().
- **SimilaritySliderFormField:** Renders similarity thresholds and keyword-to-vector balance sliders for retrieval evaluation [web/src/components/similarity-slider/index.tsx:53-149]().
- **RerankFormField:** Integrates `ModelTreeSelect` to choose reranking models (`rerank_id`) backed by Zod validation schemas [web/src/components/rerank.tsx:38-73]().

Sources: [web/src/components/slider-input-form-field.tsx:51-160](), [web/src/components/similarity-slider/index.tsx:53-149](), [web/src/components/rerank.tsx:38-73]()

---

## React Flow Integration for Agent Canvas and Workflow Editing

The agent canvas uses `@xyflow/react` to render an interactive node graph for agent workflows and prompt pipelines.

### Graph State and Component Architecture

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        useGraphStore["useGraphStore web/src/pages/agent/store.ts"]
        AgentNode["AgentNode web/src/pages/agent/canvas/node/agent-node.tsx"]
        NodeFormSheet["NodeFormSheet web/src/pages/agent/form-sheet/next.tsx"]
        LeftEndHandle["LeftEndHandle web/src/pages/agent/canvas/handle/left-end-handle.tsx"]
        CommonHandle["CommonHandle web/src/pages/agent/canvas/handle/common-handle.tsx"]
    end

    subgraph "NaturalLanguageSpace"
        StoreConcept["Graph State & Immer Store"] --> useGraphStore
        NodeConcept["Canvas Node Container"] --> AgentNode
        SheetConcept["Node Property Drawer"] --> NodeFormSheet
        HandleConcept["Node Connection Handles"] --> LeftEndHandle
        HandleConcept --> CommonHandle
    end

    StoreConcept -.-> useGraphStore
    NodeConcept -.-> AgentNode
    SheetConcept -.-> NodeFormSheet
    HandleConcept -.-> LeftEndHandle
```
Sources: [web/src/pages/agent/form/categorize-form/index.tsx:23-57](), [web/src/pages/agent/form/token-chunker-form/index.tsx:63-115]()

- **Zustand Graph Store (`useGraphStore`):** Manages nodes, edges, selections, and execution flows with `immer` state immutability.
- **Node Forms:** Operators like `TokenChunkerForm` and `CategorizeForm` bind local `react-hook-form` instances to node data payloads, syncing changes back to the graph store via `useWatchFormChange` [web/src/pages/agent/form/token-chunker-form/index.tsx:82-114](), [web/src/pages/agent/form/categorize-form/index.tsx:27-32]().

Sources: [web/src/pages/agent/form/token-chunker-form/index.tsx:63-115](), [web/src/pages/agent/form/categorize-form/index.tsx:23-57]()

---

## Table Components and Dialogs

### TanStack Table Integration

Data-heavy screens (such as dataset file logs and document tables) use `@tanstack/react-table` for headless table orchestration combined with custom UI components [web/src/pages/dataset/dataset-overview/overview-table.tsx:29-39]():

- **Column Definitions (`ColumnDef`):** Built with custom cell formatters, tooltip wrappers (`TooltipContent`), sorting toggles (`ArrowUpDown`), and status badges (`FileStatusBadge`) [web/src/pages/dataset/dataset-overview/overview-table.tsx:56-199]().
- **Pagination & Sorting:** Managed natively through table hooks (`getCoreRowModel`, `getPaginationRowModel`, `getSortedRowModel`) and paired with `RAGFlowPagination` [web/src/pages/dataset/dataset-overview/overview-table.tsx:7,29-39]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        getFileLogsTableColumns["getFileLogsTableColumns web/src/pages/dataset/dataset-overview/overview-table.tsx"]
        useReactTable["useReactTable @tanstack/react-table"]
        TableComponent["Table web/src/components/ui/table.tsx"]
        RAGFlowPagination["RAGFlowPagination web/src/components/ui/ragflow-pagination.tsx"]
    end

    subgraph "NaturalLanguageSpace"
        ColDefConcept["Column Definitions & Formatters"] --> getFileLogsTableColumns
        TableStateConcept["Headless Table State Hook"] --> useReactTable
        DOMTableConcept["Rendered HTML Table Components"] --> TableComponent
        PaginationConcept["Dataset Pagination Controls"] --> RAGFlowPagination
    end

    ColDefConcept -.-> getFileLogsTableColumns
    TableStateConcept -.-> useReactTable
    DOMTableConcept -.-> TableComponent
    PaginationConcept -.-> RAGFlowPagination
```
Sources: [web/src/pages/dataset/dataset-overview/overview-table.tsx:29-199]()

### Dialog and Modal Subsystem

Modals and dialogs are implemented using Radix UI Dialog primitives and custom overlays, supporting controlled open/close states, loading indicators, and form integration across settings and agent workflows.

Sources: [web/src/components/api-service/chat-overview-modal/api-content.tsx:49-129]()

---

## Summary

RAGFlow's UI component architecture integrates **Ant Design**, **Radix UI**, and custom **Tailwind CSS** primitives to build a responsive, type-safe, and accessible interface. Through declarative dynamic forms, React Hook Form validation, TanStack tables, and React Flow graph execution, the frontend maintains consistency across settings, pipelines, and visual agent editing.

Sources: [web/src/components/dynamic-form.tsx:1-206](), [web/src/pages/dataset/dataset-overview/overview-table.tsx:29-54]()

---

# Page: Theming and Build Setup

# Theming and Build Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/.env.development](web/.env.development)
- [web/.env.production](web/.env.production)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/app.tsx](web/src/app.tsx)
- [web/src/components/ui/badge.tsx](web/src/components/ui/badge.tsx)
- [web/src/components/ui/button.tsx](web/src/components/ui/button.tsx)
- [web/src/components/ui/checkbox.tsx](web/src/components/ui/checkbox.tsx)
- [web/src/components/webhook-response-status.tsx](web/src/components/webhook-response-status.tsx)
- [web/src/constants/common.ts](web/src/constants/common.ts)
- [web/src/locales/config.ts](web/src/locales/config.ts)
- [web/src/pages/agent/form/begin-form/schema.ts](web/src/pages/agent/form/begin-form/schema.ts)
- [web/src/pages/agent/form/begin-form/use-handle-mode-change.ts](web/src/pages/agent/form/begin-form/use-handle-mode-change.ts)
- [web/src/pages/agent/form/begin-form/utils.test.ts](web/src/pages/agent/form/begin-form/utils.test.ts)
- [web/src/pages/agent/form/begin-form/utils.ts](web/src/pages/agent/form/begin-form/utils.ts)
- [web/src/pages/agent/form/begin-form/webhook/auth.tsx](web/src/pages/agent/form/begin-form/webhook/auth.tsx)
- [web/src/pages/agent/form/begin-form/webhook/dynamic-request.tsx](web/src/pages/agent/form/begin-form/webhook/dynamic-request.tsx)
- [web/src/pages/agent/form/begin-form/webhook/dynamic-response.tsx](web/src/pages/agent/form/begin-form/webhook/dynamic-response.tsx)
- [web/src/pages/agent/form/begin-form/webhook/index.tsx](web/src/pages/agent/form/begin-form/webhook/index.tsx)
- [web/src/pages/agent/form/begin-form/webhook/request-schema.tsx](web/src/pages/agent/form/begin-form/webhook/request-schema.tsx)
- [web/src/pages/agent/form/begin-form/webhook/response.tsx](web/src/pages/agent/form/begin-form/webhook/response.tsx)
- [web/src/pages/agent/form/components/dynamic-string-form.tsx](web/src/pages/agent/form/components/dynamic-string-form.tsx)
- [web/src/pages/agent/form/message-form/index.tsx](web/src/pages/agent/form/message-form/index.tsx)
- [web/src/pages/agent/form/message-form/use-show-response-status.ts](web/src/pages/agent/form/message-form/use-show-response-status.ts)
- [web/src/pages/agent/hooks/use-build-webhook-url.ts](web/src/pages/agent/hooks/use-build-webhook-url.ts)
- [web/src/pages/datasets/dataset-card.tsx](web/src/pages/datasets/dataset-card.tsx)
- [web/src/pages/home/applications.tsx](web/src/pages/home/applications.tsx)
- [web/src/pages/home/banner.tsx](web/src/pages/home/banner.tsx)
- [web/src/pages/home/datasets.tsx](web/src/pages/home/datasets.tsx)
- [web/src/pages/home/index.tsx](web/src/pages/home/index.tsx)
- [web/tailwind.config.js](web/tailwind.config.js)
- [web/tailwind.css](web/tailwind.css)
- [web/vite.config.ts](web/vite.config.ts)

</details>



## Purpose and Scope

This page provides a technical overview of the theming and build configuration for the RAGFlow React frontend application (`web/`). It covers Tailwind CSS customization via CSS variables for light/dark mode theming, runtime React theme management (`ThemeProvider`), and Vite's build and dev-server configuration (`web/vite.config.ts`) including environment variable handling and API proxying.

Sources: `[web/tailwind.css:5-225]`, `[web/tailwind.config.js:5-154]`, `[web/vite.config.ts:41-234]`

---

## 1. Theming System Overview

RAGFlow's frontend theming is built on four core layers:
- **Global CSS Variables**: Semantic color tokens and design variables defined in `web/tailwind.css`.
- **Tailwind CSS Extension**: Mappings of utility classes to CSS variables in `web/tailwind.config.js`.
- **Runtime React Theme Management**: Context provider (`ThemeProvider` in `web/src/app.tsx`) that toggles the `.dark` class on the root HTML node and persists preferences.
- **Vite Build Integration**: Asset compilation, Less/PostCSS preprocessing, manual code chunking, and dev proxying in `web/vite.config.ts`.

Sources: `[web/tailwind.css:5-225]`, `[web/tailwind.config.js:5-154]`, `[web/src/app.tsx:95-108]`, `[web/vite.config.ts:103-120]`

---

## 2. CSS Variable Theming with Light and Dark Modes

### CSS Custom Properties Definition (`web/tailwind.css`)

The theming engine relies on CSS custom properties defined in `web/tailwind.css`:
- The `:root` selector defines light mode tokens `[web/tailwind.css:5-130]`.
- The `.dark` selector overrides these tokens for dark mode `[web/tailwind.css:132-225]`.

Tokens include background/foreground colors (`--background`, `--foreground`), UI element colors (`--primary`, `--secondary`, `--muted`, `--destructive`), borders (`--border`), and custom design tokens (`--bg-base`, `--text-primary`).

Sources: `[web/tailwind.css:5-225]`

---

## 3. Tailwind CSS Configuration (`web/tailwind.config.js`)

### Selector Strategy and Content Paths

Tailwind is configured with a selector-based dark mode strategy and scans specific source paths including enterprise extensions `[web/tailwind.config.js:6-12]`:
```js
darkMode: ['selector'],
content: [
  './src/pages/**/*.tsx',
  './src/components/**/*.tsx',
  './src/layouts/**/*.tsx',
  './src/ee/**/*.{ts,tsx}',
],
```

### Extended Colors and Breakpoints

`theme.extend.colors` maps semantic names to CSS variables or RGB tuples allowing alpha compositing (`rgb(var(--text-primary) / <alpha-value>)`) `[web/tailwind.config.js:33-155]`. Custom screen sizes (`3xl`, `4xl`) are added to support wide dashboard layouts `[web/tailwind.config.js:21-29]`.

Sources: `[web/tailwind.config.js:5-155]`

---

## 4. Runtime Theme Management in React

### `ThemeProvider` Component (`web/src/app.tsx`)

The application root wraps components in `ThemeProvider` which manages the theme state (`dark`, `light`, `system`) and persists the selection in `localStorage` under `"ragflow-ui-theme"` `[web/src/app.tsx:99-102]`. The default theme uses `ThemeEnum.Dark` `[web/src/constants/common.ts:237-241]`.

Sources: `[web/src/app.tsx:95-108]`, `[web/src/constants/common.ts:237-241]`

---

## 5. Themed Component Usage

UI components like `Button` leverage Tailwind utility classes bound to CSS variables (`[web/src/components/ui/button.tsx:9-32]`):
```ts
default:
  'bg-text-primary text-bg-base shadow-xs hover:bg-text-primary/90 focus-visible:bg-text-primary/90',
```
This ensures consistent styling across theme toggles without re-rendering component trees.

Sources: `[web/src/components/ui/button.tsx:9-32]`

---

## 6. Vite Build and Development Server Configuration (`web/vite.config.ts`)

### Environment Loading and Proxying

`loadEnv` parses layered `.env` files based on the active mode `[web/vite.config.ts:43]`. The dev server proxies API requests to the Go backend (`[web/vite.config.ts:46-62]`):
- `/api/v1/admin` -> `http://127.0.0.1:9381/`
- `/api` -> `http://127.0.0.1:9380/`
- `/v1` -> `http://127.0.0.1:9380/`

Sources: `[web/vite.config.ts:41-62]`

### Build Optimization and Chunking

`rollupOptions.manualChunks` splits vendor libraries (e.g., `d3`, `ajv`, `antv`, `lodash`) and locale files into distinct cacheable chunks `[web/vite.config.ts:159-194]`. Minification uses `terser` by default with console log removal `[web/vite.config.ts:32,202-218]`.

Sources: `[web/vite.config.ts:145-222]`

---

## 7. Package Dependencies

Key packages driving the styling and build pipeline include `tailwindcss`, `next-themes`, `class-variance-authority`, `tailwind-merge`, and `vite` `[web/package.json:19-195]`.

Sources: `[web/package.json:19-195]`, `[web/package-lock.json:1-179]`

---

## 8. Architecture Diagrams

### Diagram 1: Theming & Runtime Execution (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Theme Preferences & DOM State"]
        UserToggle["User Theme Toggle Interaction"]
    end

    subgraph CodeEntitySpace["Code Entity Implementation"]
        ThemeProvider["ThemeProvider in web/src/app.tsx"] --> RootHTML["document.documentElement (.dark class)"]
        RootHTML --> CSSVars["CSS Variables in web/tailwind.css"]
        CSSVars --> TailwindConfig["Tailwind Theme Extension in web/tailwind.config.js"]
        TailwindConfig --> UIComponent["UI Components like Button in web/src/components/ui/button.tsx"]
    end

    UserToggle --> ThemeProvider
```

Sources: `[web/tailwind.css:5-225]`, `[web/tailwind.config.js:5-155]`, `[web/src/app.tsx:95-108]`, `[web/src/components/ui/button.tsx:9-32]`

### Diagram 2: Vite Build and Dev Server Configuration Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Build & Dev Server Operations"]
        BuildRequest["Vite Build or Development Request"]
    end

    subgraph CodeEntitySpace["Vite Config Code Entities"]
        LoadEnv["loadEnv in web/vite.config.ts"] --> DevProxy["Proxy Routing for /api and /v1"]
        LoadEnv --> Plugins["Plugins: viteStaticCopy and inspectorBabelPlugin"]
        Plugins --> RollupOpts["rollupOptions and manualChunks"]
        RollupOpts --> Minify["resolveMinify using terser"]
    end

    BuildRequest --> LoadEnv
```

Sources: `[web/vite.config.ts:41-234]`

---

## 9. Summary

The RAGFlow frontend theming and build system integrates CSS variables, Tailwind utility mappings, React context state management, and Vite bundling optimizations to provide an efficient development workflow and seamless user interface.

Sources: `[web/tailwind.css:5-225]`, `[web/tailwind.config.js:5-155]`, `[web/src/app.tsx:95-108]`, `[web/vite.config.ts:41-234]`

---

# Page: Page Structure and State Management

# Page Structure and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/.env](web/.env)
- [web/src/components/avatar-upload.tsx](web/src/components/avatar-upload.tsx)
- [web/src/components/embed-container.tsx](web/src/components/embed-container.tsx)
- [web/src/components/embed-dialog/use-show-embed-dialog.ts](web/src/components/embed-dialog/use-show-embed-dialog.ts)
- [web/src/components/empty/empty.tsx](web/src/components/empty/empty.tsx)
- [web/src/components/message-input/next.tsx](web/src/components/message-input/next.tsx)
- [web/src/components/message-item/group-button.tsx](web/src/components/message-item/group-button.tsx)
- [web/src/components/message-item/hooks.ts](web/src/components/message-item/hooks.ts)
- [web/src/components/message-item/index.tsx](web/src/components/message-item/index.tsx)
- [web/src/components/next-message-item/index.tsx](web/src/components/next-message-item/index.tsx)
- [web/src/components/search-highlight.tsx](web/src/components/search-highlight.tsx)
- [web/src/components/ui/avatar.tsx](web/src/components/ui/avatar.tsx)
- [web/src/components/ui/transfer-list.tsx](web/src/components/ui/transfer-list.tsx)
- [web/src/constants/authorization.ts](web/src/constants/authorization.ts)
- [web/src/constants/setting.ts](web/src/constants/setting.ts)
- [web/src/ee/layouts/components/header-enterprise.tsx](web/src/ee/layouts/components/header-enterprise.tsx)
- [web/src/ee/pages/admin/layouts/navigation-private.tsx](web/src/ee/pages/admin/layouts/navigation-private.tsx)
- [web/src/hooks/__tests__/logic-hooks-add-newest-answer.test.tsx](web/src/hooks/__tests__/logic-hooks-add-newest-answer.test.tsx)
- [web/src/hooks/auth-hooks.ts](web/src/hooks/auth-hooks.ts)
- [web/src/hooks/logic-hooks.ts](web/src/hooks/logic-hooks.ts)
- [web/src/hooks/use-login-request.ts](web/src/hooks/use-login-request.ts)
- [web/src/hooks/use-send-message.ts](web/src/hooks/use-send-message.ts)
- [web/src/interfaces/database/user-setting.ts](web/src/interfaces/database/user-setting.ts)
- [web/src/layouts/components/header.tsx](web/src/layouts/components/header.tsx)
- [web/src/pages/admin/layouts/authorized-layout.tsx](web/src/pages/admin/layouts/authorized-layout.tsx)
- [web/src/pages/admin/layouts/navigation-layout.tsx](web/src/pages/admin/layouts/navigation-layout.tsx)
- [web/src/pages/admin/layouts/root-layout.tsx](web/src/pages/admin/layouts/root-layout.tsx)
- [web/src/pages/admin/login.tsx](web/src/pages/admin/login.tsx)
- [web/src/pages/agent/chat/box.tsx](web/src/pages/agent/chat/box.tsx)
- [web/src/pages/agent/chat/chat-sheet.tsx](web/src/pages/agent/chat/chat-sheet.tsx)
- [web/src/pages/agent/chat/use-send-agent-message.ts](web/src/pages/agent/chat/use-send-agent-message.ts)
- [web/src/pages/agent/share/index.tsx](web/src/pages/agent/share/index.tsx)
- [web/src/pages/next-chats/chat/chat-box/next-multiple-chat-box.tsx](web/src/pages/next-chats/chat/chat-box/next-multiple-chat-box.tsx)
- [web/src/pages/next-chats/chat/chat-box/single-chat-box.tsx](web/src/pages/next-chats/chat/chat-box/single-chat-box.tsx)
- [web/src/pages/next-chats/hooks/use-send-chat-message.ts](web/src/pages/next-chats/hooks/use-send-chat-message.ts)
- [web/src/pages/next-chats/hooks/use-send-shared-message.ts](web/src/pages/next-chats/hooks/use-send-shared-message.ts)
- [web/src/pages/next-chats/hooks/use-send-single-message.ts](web/src/pages/next-chats/hooks/use-send-single-message.ts)
- [web/src/pages/next-chats/share/index.tsx](web/src/pages/next-chats/share/index.tsx)
- [web/src/pages/user-setting/constants.tsx](web/src/pages/user-setting/constants.tsx)
- [web/src/pages/user-setting/index.tsx](web/src/pages/user-setting/index.tsx)
- [web/src/pages/user-setting/profile/hooks/use-profile.ts](web/src/pages/user-setting/profile/hooks/use-profile.ts)
- [web/src/pages/user-setting/profile/index.tsx](web/src/pages/user-setting/profile/index.tsx)
- [web/src/pages/user-setting/setting-team/hooks.ts](web/src/pages/user-setting/setting-team/hooks.ts)
- [web/src/pages/user-setting/setting-team/tenant-table.tsx](web/src/pages/user-setting/setting-team/tenant-table.tsx)
- [web/src/pages/user-setting/setting-team/user-table.tsx](web/src/pages/user-setting/setting-team/user-table.tsx)
- [web/src/pages/user-setting/sidebar/index.tsx](web/src/pages/user-setting/sidebar/index.tsx)
- [web/src/routes.tsx](web/src/routes.tsx)
- [web/src/utils/authorization-util.ts](web/src/utils/authorization-util.ts)
- [web/src/utils/date.ts](web/src/utils/date.ts)
- [web/src/wrappers/auth.tsx](web/src/wrappers/auth.tsx)

</details>



This document explains the frontend application's page structure, routing configuration, and state management architecture. It covers the provider hierarchy, routing system using React Router v7, server state management via React Query across home, dataset, chat, agent, search, memory, files, and user-setting pages, and client-side state management using Zustand (for example, the visual agent canvas editor store and chat stream store). The section also discusses integration of these mechanisms for coherent data flow and UI consistency.

---

## 1. Application Entry Point and Provider Hierarchy

The root of the frontend app is structured around nested providers that orchestrate global states and utilities such as localization, tooltip management, state caching, theming, and routing context. This layered pattern is vital for consistent, cross-cutting concerns.

**Diagram: Frontend Provider Hierarchy and Code Mapping**

```mermaid
graph TD
    RootProvider["RootProvider"]
    TooltipProvider["TooltipProvider"]
    QueryClientProvider["QueryClientProvider"]
    ThemeProvider["ThemeProvider"]
    RouterProvider["RouterProvider"]
    LazyRoute["withLazyRoute()"]
    RoutesEnum["Routes Enum"]

    RootProvider --> TooltipProvider
    TooltipProvider --> QueryClientProvider
    QueryClientProvider --> ThemeProvider
    ThemeProvider --> RouterProvider
    RouterProvider --> LazyRoute
    LazyRoute --> RoutesEnum
```
Sources: [web/src/routes.tsx:1-120]()

- The hierarchy begins with `RootProvider`, which initializes language settings and global UI configurations.
- `TooltipProvider` from Radix UI provides tooltips across all components.
- `QueryClientProvider` from React Query manages the server state client with a configured query client (`refetchOnWindowFocus: false`, `retry: 2`).
- `ThemeProvider` toggles dark/light modes using CSS variables.
- The `RouterProvider` uses a centralized router instance from `web/src/routes.tsx` that governs page routing and subroutes [web/src/routes.tsx:1-217]().
- Route components are lazy-loaded via `withLazyRoute` to improve initial load performance [web/src/routes.tsx:104-120]().

Sources: [web/src/routes.tsx:1-217](), [web/src/locales/config.ts:14-31]()

---

## 2. Routing System and Page Layouts

Routing utilizes React Router v7 with routes configured explicitly in `web/src/routes.tsx` using enums like `Routes` [web/src/routes.tsx:22-91](). The routing tree logically segments the app into major domains including datasets, chat, agents, search, memory, and user settings.

**Diagram: Major Application Routes and Hierarchy**

```mermaid
graph TD
    Root["RoutesRoot"]
    Home["HomePage"]
    Datasets["Datasets"]
    DatasetBase["DatasetBase"]
    DatasetFiles["DatasetFiles"]
    DatasetTesting["DatasetTesting"]
    DatasetKnowledgeGraph["DatasetKnowledgeGraph"]
    
    Chats["Chats"]
    ChatDetails["ChatDetails"]
    
    Agents["Agents"]
    AgentTemplates["AgentTemplates"]
    AgentExplore["AgentExplore"]
    
    Searches["Searches"]
    SearchDetails["SearchDetails"]
    
    Memories["Memories"]
    MemoryMessages["MemoryMessages"]

    UserSetting["UserSetting"]
    Files["Files"]

    Root --> Home
    Root --> Datasets
    DatasetBase --> DatasetFiles
    DatasetBase --> DatasetTesting
    DatasetBase --> DatasetKnowledgeGraph

    Root --> Chats
    Chats --> ChatDetails

    Root --> Agents
    Root --> AgentTemplates
    AgentTemplates --> Agents
    Agents --> AgentExplore

    Root --> Searches
    Searches --> SearchDetails

    Root --> Memories
    Memories --> MemoryMessages

    Root --> UserSetting
    Root --> Files
```
Sources: [web/src/routes.tsx:1-217]()

Routing integrates React Router hooks to synchronize UI state with URL query parameters for search, pagination, and filters, ensuring shareable URLs and consistent user experience [web/src/hooks/logic-hooks.ts:83-133]().

### Key Routing Utilities

- **`useGetPaginationWithRouter` hook**  
  Synchronizes page number and page size state with URL search parameters, driving Ant Design and table/list pagination components seamlessly [web/src/hooks/logic-hooks.ts:83-133]().
- **`useGoToPreviousPageOnEmpty` hook**  
  Automatically handles pagination adjustment when list items are deleted or filtered lists become empty [web/src/hooks/logic-hooks.ts:137-185]().

Sources: [web/src/routes.tsx:1-217](), [web/src/hooks/logic-hooks.ts:83-185]()

---

## 3. Server State Management with React Query

RAGFlow frontend uses `@tanstack/react-query` (`QueryClient`) to manage server-synced data — caching, fetching, updating, and invalidation — across its various pages such as datasets, chats, agents, searches, and memory.

**Diagram: React Query Data Flow**

```mermaid
graph TD
    UserActions["UserFrontendActions"]
    FetchDatasetList["useFetchNextKnowledgeListByPage"]
    FetchChatList["useFetchChatList"]
    FetchAgentList["useFetchAgentListByPage"]
    FetchSearchList["useFetchSearchList"]
    FetchMemoryList["useFetchMemoryList"]

    ReactQueryClient["ReactQueryClientInstance"]

    UserActions --> FetchDatasetList
    UserActions --> FetchChatList
    UserActions --> FetchAgentList
    UserActions --> FetchSearchList
    UserActions --> FetchMemoryList

    FetchDatasetList --> ReactQueryClient
    FetchChatList --> ReactQueryClient
    FetchAgentList --> ReactQueryClient
    FetchSearchList --> ReactQueryClient
    FetchMemoryList --> ReactQueryClient
```
Sources: [web/src/hooks/logic-hooks.ts:83-133](), [web/src/routes.tsx:174-176]()

### Dataset and Search List Fetching
- Fetches paged dataset knowledge lists and search indices [web/src/hooks/logic-hooks.ts:83-133]().
- Handles parameters: debounced search string, page, page size, filter values, and sorting [web/src/hooks/logic-hooks.ts:187-210]().
- React Query keys include these parameters, ensuring precise cache consistency.

### Chat and Session Management
- Fetches paginated user chat dialogs and individual chat metadata [web/src/routes.tsx:174-176]().
- Supports search, filters, tenant scoping, and mutations to create or patch chat properties, triggering query invalidation or refetch.

Sources: [web/src/hooks/logic-hooks.ts:83-210](), [web/src/routes.tsx:1-217]()

---

## 4. Client State Management with Zustand

For complex client-only state, particularly in the interactive agent canvas visual editor, chat stream states (`useChatStreamStore`), and runtime messaging states, Zustand is used with middleware for immutable updates and state separation.

**Diagram: Agent Canvas and Chat Store Flow**

```mermaid
graph TD
    UserActions["UserEditsAgentCanvasOrChats"]
    ReactFlowEvents["ReactFlowHandlers"]
    ChatStreamStore["useChatStreamStore"]
    GraphStore["useGraphStore"]

    UserActions --> ReactFlowEvents
    UserActions --> ChatStreamStore
    ReactFlowEvents --> GraphStore
    GraphStore --> ReactFlowEvents
```
Sources: [web/src/pages/next-chats/hooks/use-send-chat-message.ts:32-67](), [web/src/routes.tsx:31-36]()

### Agent Canvas Store (`useGraphStore`) and Chat Stream Store
- `useGraphStore` maintains nodes, edges, selections, UI collapsed states, and temporary runtime states for the visual workflow editor [web/src/routes.tsx:31-36]().
- `useChatStreamStore` manages active streaming message queues, session seeding (`ensureSession`, `seedPrologue`), and pending inputs across conversation switches [web/src/pages/next-chats/hooks/use-send-chat-message.ts:32-67]().

Sources: [web/src/pages/next-chats/hooks/use-send-chat-message.ts:32-67](), [web/src/routes.tsx:31-36]()

---

## 5. Page Integration and Data Flow

Each major page combines routing, React Query server state, Zustand client stores, and UI hooks/components for cohesive user experience.

### Chat Page Integration
- Routing uses React Router params `/chat/:id` and `/chats` [web/src/routes.tsx:45-46]().
- Server data is fetched by request hooks (`useFetchChat`) in `SingleChatBox` and `NextMultipleChatBox` [web/src/pages/next-chats/chat/chat-box/single-chat-box.tsx:42-43](), [web/src/pages/next-chats/chat/chat-box/next-multiple-chat-box.tsx:138-140]().
- Client state for streaming messages is managed by `useSendMessage` and `useCurrentChatSession` [web/src/pages/next-chats/hooks/use-send-chat-message.ts:32-140]().
- Components like `NextMessageInput`, `MessageItem`, and `VirtualMessageList` render input controls, markdown assistant replies, citations, and thinking blocks (`<think>`) [web/src/components/message-input/next.tsx:82-97](), [web/src/components/next-message-item/index.tsx:78-100](), [web/src/pages/next-chats/share/index.tsx:75-120]().

### Agent Page Integration
- Route `/agent/:id/explore` loads the agent editor with the React Flow canvas [web/src/routes.tsx:31-36]().
- `AgentChatBox` and `useSendAgentMessage` consume SSE events via `useSendMessageBySSE` to process node execution steps and workflow output frames [web/src/pages/agent/chat/box.tsx:23-38](), [web/src/pages/agent/chat/use-send-agent-message.ts:44-114](), [web/src/hooks/use-send-message.ts:134-158]().

### Natural Language Space to Code Entity Space: Chat Execution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserChatQuery["User enters prompt or uploads file"]
    end

    subgraph CodeEntitySpace
        InputComp["NextMessageInput (web/src/components/message-input/next.tsx)"]
        ChatHook["useSendMessage (web/src/pages/next-chats/hooks/use-send-chat-message.ts)"]
        StreamRunner["runChatCompletionStream (web/src/pages/next-chats/chat-stream/run-stream.ts)"]
        ChatBoxComp["SingleChatBox (web/src/pages/next-chats/chat/chat-box/single-chat-box.tsx)"]
        MsgItemComp["MessageItem (web/src/components/next-message-item/index.tsx)"]
    end

    UserChatQuery --> InputComp
    InputComp --> ChatHook
    ChatHook --> StreamRunner
    StreamRunner --> ChatBoxComp
    ChatBoxComp --> MsgItemComp
```
Sources: [web/src/components/message-input/next.tsx:58-97](), [web/src/pages/next-chats/hooks/use-send-chat-message.ts:69-140](), [web/src/pages/next-chats/chat/chat-box/single-chat-box.tsx:25-45]()

### Natural Language Space to Code Entity Space: Agent Workflow Execution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        AgentWorkflowRun["User runs agent workflow graph or asks prompt"]
    end

    subgraph CodeEntitySpace
        AgentInputComp["NextMessageInput (web/src/components/message-input/next.tsx)"]
        AgentHook["useSendAgentMessage (web/src/pages/agent/chat/use-send-agent-message.ts)"]
        SSEDriver["useSendMessageBySSE (web/src/hooks/use-send-message.ts)"]
        AgentBoxComp["AgentChatBox (web/src/pages/agent/chat/box.tsx)"]
        MessageTimeline["WorkFlowTimeline (web/src/pages/agent/log-sheet/workflow-timeline.tsx)"]
    end

    AgentWorkflowRun --> AgentInputComp
    AgentInputComp --> AgentHook
    AgentHook --> SSEDriver
    SSEDriver --> AgentBoxComp
    AgentBoxComp --> MessageTimeline
```
Sources: [web/src/components/message-input/next.tsx:58-97](), [web/src/pages/agent/chat/use-send-agent-message.ts:1-43](), [web/src/hooks/use-send-message.ts:134-158](), [web/src/pages/agent/chat/box.tsx:23-38]()

---

# Summary

This page described how the frontend application is structured and manages state in RAGFlow:
- **Provider hierarchy** initialized in the root encapsulates localization, tooltips, server-state caching (React Query), theming, and routing (React Router v7).
- **Routing system** organizes the app into main pages with hooks to tie URL query parameters to pagination, search, and filter state [web/src/routes.tsx:1-217](), [web/src/hooks/logic-hooks.ts:83-185]().
- **Server state management** leverages React Query hooks per domain to asynchronously fetch, cache, and mutate data.
- **Client state management** uses Zustand for complex UI states requiring local-only state persistence, notably the visual agent canvas editor (`useGraphStore`) and chat streaming (`useChatStreamStore`) [web/src/pages/next-chats/hooks/use-send-chat-message.ts:32-67](), [web/src/routes.tsx:31-36]().

Sources: [web/src/routes.tsx:1-217](), [web/src/hooks/logic-hooks.ts:83-185](), [web/src/pages/next-chats/hooks/use-send-chat-message.ts:32-67]()

---

# Page: LLM Integration System

# LLM Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/llm_factories.json](conf/llm_factories.json)
- [conf/model.md](conf/model.md)
- [conf/models/synap.json](conf/models/synap.json)
- [internal/entity/models/factory.go](internal/entity/models/factory.go)
- [internal/entity/models/synap.go](internal/entity/models/synap.go)
- [internal/entity/models/synap_test.go](internal/entity/models/synap_test.go)
- [web/src/assets/svg/llm/synap.svg](web/src/assets/svg/llm/synap.svg)
- [web/src/components/svg-icon.tsx](web/src/components/svg-icon.tsx)
- [web/src/constants/llm.ts](web/src/constants/llm.ts)
- [web/src/pages/user-setting/setting-model/provider-schema/constants.ts](web/src/pages/user-setting/setting-model/provider-schema/constants.ts)

</details>



The LLM Integration System in RAGFlow provides a unified abstraction layer that facilitates seamless interaction with a wide variety of AI providers. Built natively in Go, it supports multiple model types such as chat, text embedding, text re-ranking, speech-to-text (ASR), text-to-speech (TTS), OCR, and document parsing, all with tenant-aware configuration, error handling, and robust execution pipelines [internal/entity/models/factory.go:23-33](), [conf/model.md:20-38]().

This page serves as a high-level overview of the model subsystem and links to dedicated child pages that delve into technical details:

- [Model Driver Interface and Factory](#5.1) — Defines the `ModelDriver` interface, shared model behaviors, model factory with provider dispatch, model types, and usage reporting.  
- [Provider Implementations and Model Catalog](#5.2) — Implements concrete provider drivers located in `internal/entity/models` and static catalog configurations (`conf/models/*.json`, `conf/llm_factories.json`, `conf/model.md`).  
- [Model Resolution and Call Service](#5.3) — Resolves model references using `ModelSolver`, dispatches calls by model type via `ModelCallService`, and manages usage accounting and retry logic.  
- [Tenant Configuration and Model Management](#5.4) — Manages tenant-specific provider-instance-model tables, API endpoints, connection checks, and offers the provider-instance configuration UI (`web/src/pages/user-setting/setting-model`).  
- [Tool Calling and MCP Integration](#5.5) — Supports LLM tool/function schema binding, MCP client/server protocol implementations (`internal/mcp`), and agent external tool invocation.  

Sources: [internal/entity/models/factory.go:23-33](), [conf/llm_factories.json:1-15](), [conf/model.md:20-38]()

---

## Model Driver Interface and Factory

The subsystem relies on a unified driver interface implemented across numerous AI providers. The `ModelFactory` dynamically dispatches provider names to concrete driver implementations at runtime [internal/entity/models/factory.go:23-33](). Shared behaviors, common parameters, and response handlers are encapsulated in base abstractions.

For details on the shared behaviors, base models, factory dispatch logic, and request/response handling, see [Model Driver Interface and Factory](#5.1).

Sources: [internal/entity/models/factory.go:23-192]()

---

## Provider Implementations and Model Catalog

Concrete provider integrations (such as OpenAI, Anthropic, DeepSeek, Ollama, vLLM, Bedrock, and specialized routers like Synap and Hostinger Router) are implemented within `internal/entity/models` [internal/entity/models/factory.go:34-190](), [internal/entity/models/synap.go:19-32](). These drivers interact with the static model catalog defined in configuration files and JSON descriptors [conf/llm_factories.json:1-106](), [conf/models/synap.json:1-69](), [conf/model.md:20-38]().

For details on concrete provider drivers and the catalog structure, see [Provider Implementations and Model Catalog](#5.2).

Sources: [conf/llm_factories.json:1-106](), [internal/entity/models/factory.go:34-190](), [internal/entity/models/synap.go:19-32](), [conf/models/synap.json:1-69](), [conf/model.md:20-38]()

---

## Model Resolution and Call Service

References to models in RAGFlow are structured as compound identifiers (`model@instance@provider`). The `ModelSolver` resolves these references, while the call service dispatches requests across chat, streaming, embedding, rerank, and multimodal tasks [internal/entity/models/factory.go:23-30]().

For details on reference resolution, request dispatch, usage accounting, and error retry policies, see [Model Resolution and Call Service](#5.3).

Sources: [internal/entity/models/factory.go:23-30]()

---

## Tenant Configuration and Model Management

Multi-tenancy is supported through isolated provider, instance, and model database tables. Tenants manage their API keys, endpoints, and custom model deployments through the web administration interface [web/src/constants/llm.ts:17-127](), [web/src/pages/user-setting/setting-model/provider-schema/constants.ts:32-61]().

For details on tenant database schema, endpoint health checks, and the configuration UI, see [Tenant Configuration and Model Management](#5.4).

Sources: [web/src/constants/llm.ts:17-127](), [web/src/pages/user-setting/setting-model/provider-schema/constants.ts:32-61]()

---

## Tool Calling and MCP Integration

To support advanced agentic workflows, the LLM integration system binds tool and function schemas directly to model generation parameters. Furthermore, Model Context Protocol (MCP) clients and servers enable agents to securely interface with external tools.

For details on function binding, the MCP protocol implementation, and tool execution loops, see [Tool Calling and MCP Integration](#5.5).

Sources: [conf/llm_factories.json:25-31]()

---

## Code-to-System Mapping Diagrams

The following diagrams bridge natural language concepts to their corresponding code entities within the codebase.

### Diagram 1: Natural Language Concept to Code Entities

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["Model Factory Dispatch"]
        NL2["Provider Catalog Definition"]
        NL3["Frontend LLM Constants"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        CE1["ModelFactory_internal/entity/models/factory.go:23"]
        CE2["LLMFactory_web/src/constants/llm.ts:22"]
        CE3["ModelDriver_internal/entity/models/factory.go:33"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE2
    CE1 --> CE3
```
Sources: [internal/entity/models/factory.go:23-33](), [web/src/constants/llm.ts:22-127]()

### Diagram 2: Configuration and Factory Instantiation Flow

```mermaid
flowchart LR
    subgraph ConfigurationSpace["Configuration Space"]
        CF1["LLMFactoryConfig_conf/llm_factories.json:1"]
        CF2["TenantModelTable_tenant_llm"]
    end
    
    subgraph RuntimeSpace["Runtime Service Space"]
        EX1["NewModelFactory_internal/entity/models/factory.go:28"]
        EX2["CreateModelDriver_internal/entity/models/factory.go:33"]
    end

    CF1 --> EX1
    CF2 --> EX1
    EX1 --> EX2
```
Sources: [conf/llm_factories.json:1-10](), [internal/entity/models/factory.go:28-33]()

---

# Summary

The LLM Integration System in RAGFlow unifies access to a vast ecosystem of AI providers under a Go-native architecture. By decoupling provider drivers via `ModelFactory`, standardizing schemas through catalog configurations, and supporting multi-tenancy and tool calling, RAGFlow ensures reliable and extensible AI operations.

For in-depth technical details, consult the child pages linked at the top of this document.

---

# Page: Model Driver Interface and Factory

# Model Driver Interface and Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/llm_factories.json](conf/llm_factories.json)
- [conf/model.md](conf/model.md)
- [conf/models/aliyun.json](conf/models/aliyun.json)
- [conf/models/huggingface.json](conf/models/huggingface.json)
- [conf/models/novita.json](conf/models/novita.json)
- [conf/models/ollama.json](conf/models/ollama.json)
- [conf/models/synap.json](conf/models/synap.json)
- [conf/models/togetherai.json](conf/models/togetherai.json)
- [conf/models/xinference.json](conf/models/xinference.json)
- [internal/agent/component/model_driver_test.go](internal/agent/component/model_driver_test.go)
- [internal/entity/models/302ai.go](internal/entity/models/302ai.go)
- [internal/entity/models/aliyun.go](internal/entity/models/aliyun.go)
- [internal/entity/models/aliyun_test.go](internal/entity/models/aliyun_test.go)
- [internal/entity/models/astraflow.go](internal/entity/models/astraflow.go)
- [internal/entity/models/avian.go](internal/entity/models/avian.go)
- [internal/entity/models/baichuan.go](internal/entity/models/baichuan.go)
- [internal/entity/models/base_model.go](internal/entity/models/base_model.go)
- [internal/entity/models/cohere.go](internal/entity/models/cohere.go)
- [internal/entity/models/cometapi.go](internal/entity/models/cometapi.go)
- [internal/entity/models/deepinfra.go](internal/entity/models/deepinfra.go)
- [internal/entity/models/deepseek.go](internal/entity/models/deepseek.go)
- [internal/entity/models/dummy.go](internal/entity/models/dummy.go)
- [internal/entity/models/factory.go](internal/entity/models/factory.go)
- [internal/entity/models/fishaudio.go](internal/entity/models/fishaudio.go)
- [internal/entity/models/futurmix.go](internal/entity/models/futurmix.go)
- [internal/entity/models/gitee.go](internal/entity/models/gitee.go)
- [internal/entity/models/groq.go](internal/entity/models/groq.go)
- [internal/entity/models/huggingface.go](internal/entity/models/huggingface.go)
- [internal/entity/models/lmstudio.go](internal/entity/models/lmstudio.go)
- [internal/entity/models/minimax.go](internal/entity/models/minimax.go)
- [internal/entity/models/moonshot.go](internal/entity/models/moonshot.go)
- [internal/entity/models/novita.go](internal/entity/models/novita.go)
- [internal/entity/models/novita_test.go](internal/entity/models/novita_test.go)
- [internal/entity/models/ollama.go](internal/entity/models/ollama.go)
- [internal/entity/models/siliconflow.go](internal/entity/models/siliconflow.go)
- [internal/entity/models/stepfun.go](internal/entity/models/stepfun.go)
- [internal/entity/models/synap.go](internal/entity/models/synap.go)
- [internal/entity/models/synap_test.go](internal/entity/models/synap_test.go)
- [internal/entity/models/togetherai.go](internal/entity/models/togetherai.go)
- [internal/entity/models/types.go](internal/entity/models/types.go)
- [internal/entity/models/vllm.go](internal/entity/models/vllm.go)
- [internal/entity/models/volcengine.go](internal/entity/models/volcengine.go)
- [internal/entity/models/xai.go](internal/entity/models/xai.go)
- [internal/entity/models/xinference.go](internal/entity/models/xinference.go)
- [internal/entity/models/xinference_test.go](internal/entity/models/xinference_test.go)
- [internal/entity/models/xunfei.go](internal/entity/models/xunfei.go)
- [internal/entity/models/xunfei_test.go](internal/entity/models/xunfei_test.go)
- [internal/entity/models/zhipu-ai.go](internal/entity/models/zhipu-ai.go)
- [internal/handler/chat_audio_wav.go](internal/handler/chat_audio_wav.go)
- [internal/handler/chat_audio_wav_test.go](internal/handler/chat_audio_wav_test.go)
- [web/src/assets/svg/llm/synap.svg](web/src/assets/svg/llm/synap.svg)
- [web/src/components/svg-icon.tsx](web/src/components/svg-icon.tsx)
- [web/src/constants/llm.ts](web/src/constants/llm.ts)
- [web/src/pages/user-setting/setting-model/provider-schema/constants.ts](web/src/pages/user-setting/setting-model/provider-schema/constants.ts)

</details>



## Purpose and Scope

This page details the foundational Go implementation of RAGFlow's AI model abstraction layer, located in `internal/entity/models`. It covers the core `ModelDriver` interface defining unified operations across multi-modal AI capabilities, the `BaseModel` shared behavior in [internal/entity/models/base_model.go:51-62](), the `ModelFactory` dispatch router in [internal/entity/models/factory.go:23-33](), model types spanning chat, embedding, rerank, TTS, ASR, and OCR, as well as centralized token usage tracking and response normalization.

Sources: [internal/entity/models/factory.go:23-30](), [internal/entity/models/base_model.go:51-62]()

---

## The `ModelDriver` Interface and Model Types

RAGFlow integrates diverse AI providers through a unified Go interface defined in [internal/entity/models/types.go:43-78](). The `ModelDriver` interface specifies contracts across all supported model capabilities:

- **Chat & Generation**: Synchronous (`ChatWithMessages`) and streaming (`ChatStreamlyWithSender`) completions supporting text, multimodal content, tools, and reasoning tokens [internal/entity/models/types.go:48-51]().
- **Vector Embeddings**: Text vectorization via `Embed` returning `EmbeddingData` arrays with token counts [internal/entity/models/types.go:53]().
- **Reranking**: Cross-encoder relevance scoring via `Rerank` [internal/entity/models/types.go:55]().
- **Audio Processing**: Speech-to-text transcription (`TranscribeAudio`, `TranscribeAudioWithSender`) and text-to-speech synthesis (`AudioSpeech`, `AudioSpeechWithSender`) [internal/entity/models/types.go:56-61]().
- **Optical Character Recognition & Parsing**: Document and image OCR (`OCRFile`) and file parsing (`ParseFile`) [internal/entity/models/types.go:63-65]().
- **Management & Health**: Model discovery (`ListModels`), balance checks (`Balance`), connection verification (`CheckConnection`), and asynchronous task monitoring (`ListTasks`, `ShowTask`) [internal/entity/models/types.go:66-75]().

Sources: [internal/entity/models/types.go:43-78]()

---

## The `BaseModel` Shared Behavior

[internal/entity/models/base_model.go:51-62]() provides shared functionality inherited by concrete provider drivers:

- **HTTP Transport & SSRF Protection**: Manages standard HTTP clients configured with SSRF prevention [internal/entity/models/siliconflow.go:45](), [internal/entity/models/aliyun.go:49](), and [internal/entity/models/zhipu-ai.go:44]().
- **Authentication**: Supports standard Bearer token headers via request configuration as well as custom provider authentication hooks for non-standard vendors (e.g., MiniMax bundle unpacking [internal/entity/models/minimax.go:74-77](), Xiaomi API-key headers).
- **Error Handling**: Defines `APIStatusError` [internal/entity/models/base_model.go:38-42]() to preserve HTTP status codes and response bodies across provider calls, enabling intelligent retry and failover strategies.
- **Token Usage & Telemetry**: Implements `recordResponseUsage` and `collectModelUsage` [internal/entity/models/base_model.go:109-136]() to persist token counts, request IDs, and response latency directly to ClickHouse via `clickhouse.GetDriver()` [internal/entity/models/base_model.go:144-148]().
- **Streaming Usage**: Exposes `applyStreamUsage` [internal/entity/models/base_model.go:160-176]() to capture usage chunks sent during server-sent events (SSE) streaming without interrupting the client stream.

Sources: [internal/entity/models/base_model.go:38-62](), [internal/entity/models/base_model.go:109-176](), [internal/entity/models/siliconflow.go:45](), [internal/entity/models/minimax.go:74-77]()

---

## The `ModelFactory` and Provider Dispatch

[internal/entity/models/factory.go:23-30]() defines `ModelFactory`, which maps provider name strings to concrete driver constructors.

### Dispatch Mechanism

When requested via `CreateModelDriver(providerName string, baseURL map[string]string, urlSuffix URLSuffix)` [internal/entity/models/factory.go:33](), the factory normalizes the provider name to lowercase and matches it against over 60 supported vendors such as `openai`, `anthropic`, `deepseek`, `minimax`, `ollama`, `siliconflow`, and `zhipu-ai` [internal/entity/models/factory.go:34-190]().

```mermaid
flowchart TD
    Req["CreateModelDriver(providerName)"] --> Check["strings.ToLower(providerName)"]
    Check -->|openai| OpenAI["NewOpenAIModel()"]
    Check -->|anthropic| Anthropic["NewAnthropicModel()"]
    Check -->|deepseek| DeepSeek["NewDeepSeekModel()"]
    Check -->|minimax| Minimax["NewMinimaxModel()"]
    Check -->|ollama| Ollama["NewOllamaModel()"]
    Check -->|siliconflow| Siliconflow["NewSiliconflowModel()"]
    Check -->|zhipu-ai| Zhipu["NewZhipuAIModel()"]
```
Sources: [internal/entity/models/factory.go:23-190]()

---

## Response and Usage Handling Flow

RAGFlow normalizes varied provider responses into a uniform structure (`ChatResponse`, `EmbeddingData`, etc.) and routes token metrics to analytics sinks.

```mermaid
sequenceDiagram
    participant Caller as "ServiceLayer"
    participant Driver as "ModelDriver"
    participant Base as "BaseModel"
    participant Provider as "ExternalAPI"
    participant CH as "ClickHouseDriver"

    Caller->>Driver: ChatWithMessages(...)
    Driver->>Base: doRequest / doStreamRequest(...)
    Base->>Provider: HTTP POST /v1/chat/completions
    Provider-->>Base: Raw JSON Response / SSE Stream
    Base->>Base: parseChatCompletionResponse() / normalizeContent()
    Base->>CH: collectModelUsage(modelUsage, usage)
    Base-->>Driver: Return *ChatResponse
    Driver-->>Caller: Deliver normalized response & usage
```
Sources: [internal/entity/models/base_model.go:79-95](), [internal/entity/models/base_model.go:128-149]()

---

## Bridging Natural Language Spaces to Go Code Entities

### Bridge 1: Model Factory & Vendor Routing Space
This diagram bridges user-facing provider selection names in natural language/UI configuration to the corresponding Go factory dispatch cases and driver construction methods in [internal/entity/models/factory.go:33-190]().

```mermaid
classDiagram
    direction TB
    class UserFacingModelSpace {
        <<Natural Language Space>>
        +Provider: "Siliconflow"
        +Provider: "Tongyi-Qianwen"
        +Provider: "Ollama"
        +Provider: "ZHIPU-AI"
        +Provider: "minimax"
    }

    class ModelFactoryDispatch {
        <<Code Entity Space>>
        +CreateModelDriver(providerName string, baseURL map[string]string, urlSuffix URLSuffix)
    }

    class ConcreteDriverConstructors {
        <<Code Entity Space>>
        +NewSiliconflowModel()
        +NewAliyunModel()
        +NewOllamaModel()
        +NewZhipuAIModel()
        +NewMinimaxModel()
    }

    UserFacingModelSpace --> ModelFactoryDispatch : "Dispatched via string match"
    ModelFactoryDispatch --> ConcreteDriverConstructors : "Instantiates driver"
```
Sources: [internal/entity/models/factory.go:33-190](), [web/src/constants/llm.ts:22-129]()

### Bridge 2: Chat & Telemetry Capabilities Space
This diagram maps high-level capabilities like streaming chat, tool calling, and token telemetry to their concrete Go interface contracts and helper implementations in [internal/entity/models/types.go:43-78]() and [internal/entity/models/base_model.go:51-176]().

```mermaid
classDiagram
    direction TB
    class CapabilitySpace {
        <<Natural Language Space>>
        +Multi-turn Chat & Tools
        +Streaming SSE Responses
        +Token Usage Accounting
        +SSRF-Protected HTTP Transport
    }

    class ModelDriverInterface {
        <<Code Entity Space>>
        +ChatWithMessages(...)
        +ChatStreamlyWithSender(...)
        +Embed(...)
    }

    class BaseModelUtilities {
        <<Code Entity Space>>
        +parseChatCompletionResponse(...)
        +recordResponseUsage(...)
        +applyStreamUsage(...)
        +APIConfigCheck(...)
    }

    CapabilitySpace --> ModelDriverInterface : "Fulfilled by interface"
    ModelDriverInterface --> BaseModelUtilities : "Delegates shared processing"
```
Sources: [internal/entity/models/types.go:43-78](), [internal/entity/models/base_model.go:51-176]()

---

# Page: Provider Implementations and Model Catalog

# Provider Implementations and Model Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/all_models.json](conf/all_models.json)
- [conf/models/302ai.json](conf/models/302ai.json)
- [conf/models/anthropic.json](conf/models/anthropic.json)
- [conf/models/astraflow.json](conf/models/astraflow.json)
- [conf/models/avian.json](conf/models/avian.json)
- [conf/models/baichuan.json](conf/models/baichuan.json)
- [conf/models/baidu.json](conf/models/baidu.json)
- [conf/models/bedrock.json](conf/models/bedrock.json)
- [conf/models/cheaperinference.json](conf/models/cheaperinference.json)
- [conf/models/cohere.json](conf/models/cohere.json)
- [conf/models/cometapi.json](conf/models/cometapi.json)
- [conf/models/deepinfra.json](conf/models/deepinfra.json)
- [conf/models/deepseek.json](conf/models/deepseek.json)
- [conf/models/gitee.json](conf/models/gitee.json)
- [conf/models/google.json](conf/models/google.json)
- [conf/models/gpustack.json](conf/models/gpustack.json)
- [conf/models/groq.json](conf/models/groq.json)
- [conf/models/hunyuan.json](conf/models/hunyuan.json)
- [conf/models/jiekouai.json](conf/models/jiekouai.json)
- [conf/models/jina.json](conf/models/jina.json)
- [conf/models/longcat.json](conf/models/longcat.json)
- [conf/models/minimax.json](conf/models/minimax.json)
- [conf/models/moonshot.json](conf/models/moonshot.json)
- [conf/models/nvidia.json](conf/models/nvidia.json)
- [conf/models/openai.json](conf/models/openai.json)
- [conf/models/openrouter.json](conf/models/openrouter.json)
- [conf/models/perplexity.json](conf/models/perplexity.json)
- [conf/models/ppio.json](conf/models/ppio.json)
- [conf/models/replicate.json](conf/models/replicate.json)
- [conf/models/siliconflow.json](conf/models/siliconflow.json)
- [conf/models/upstage.json](conf/models/upstage.json)
- [conf/models/volcengine.json](conf/models/volcengine.json)
- [conf/models/voyage.json](conf/models/voyage.json)
- [conf/models/xai.json](conf/models/xai.json)
- [conf/models/xunfei.json](conf/models/xunfei.json)
- [conf/models/zhipu-ai.json](conf/models/zhipu-ai.json)
- [internal/channels/whatsapp-gateway/README.md](internal/channels/whatsapp-gateway/README.md)
- [internal/channels/whatsapp-gateway/auth.js](internal/channels/whatsapp-gateway/auth.js)
- [internal/channels/whatsapp-gateway/auth.test.js](internal/channels/whatsapp-gateway/auth.test.js)
- [internal/channels/whatsapp-gateway/index.js](internal/channels/whatsapp-gateway/index.js)
- [internal/entity/models/anthropic.go](internal/entity/models/anthropic.go)
- [internal/entity/models/anthropic_test.go](internal/entity/models/anthropic_test.go)
- [internal/entity/models/astraflow_test.go](internal/entity/models/astraflow_test.go)
- [internal/entity/models/avian_test.go](internal/entity/models/avian_test.go)
- [internal/entity/models/azure_openai.go](internal/entity/models/azure_openai.go)
- [internal/entity/models/baidu.go](internal/entity/models/baidu.go)
- [internal/entity/models/bedrock.go](internal/entity/models/bedrock.go)
- [internal/entity/models/bedrock_test.go](internal/entity/models/bedrock_test.go)
- [internal/entity/models/cheaperinference.go](internal/entity/models/cheaperinference.go)
- [internal/entity/models/cheaperinference_test.go](internal/entity/models/cheaperinference_test.go)
- [internal/entity/models/claude_sampling.go](internal/entity/models/claude_sampling.go)
- [internal/entity/models/claude_sampling_test.go](internal/entity/models/claude_sampling_test.go)
- [internal/entity/models/cometapi_test.go](internal/entity/models/cometapi_test.go)
- [internal/entity/models/deepinfra_test.go](internal/entity/models/deepinfra_test.go)
- [internal/entity/models/gitee_test.go](internal/entity/models/gitee_test.go)
- [internal/entity/models/gpustack.go](internal/entity/models/gpustack.go)
- [internal/entity/models/gpustack_rerank_audio_test.go](internal/entity/models/gpustack_rerank_audio_test.go)
- [internal/entity/models/gpustack_test.go](internal/entity/models/gpustack_test.go)
- [internal/entity/models/groq_test.go](internal/entity/models/groq_test.go)
- [internal/entity/models/huaweicloud.go](internal/entity/models/huaweicloud.go)
- [internal/entity/models/hunyuan.go](internal/entity/models/hunyuan.go)
- [internal/entity/models/hunyuan_test.go](internal/entity/models/hunyuan_test.go)
- [internal/entity/models/jiekouai.go](internal/entity/models/jiekouai.go)
- [internal/entity/models/jina.go](internal/entity/models/jina.go)
- [internal/entity/models/jina_test.go](internal/entity/models/jina_test.go)
- [internal/entity/models/localai.go](internal/entity/models/localai.go)
- [internal/entity/models/longcat.go](internal/entity/models/longcat.go)
- [internal/entity/models/longcat_test.go](internal/entity/models/longcat_test.go)
- [internal/entity/models/nvidia.go](internal/entity/models/nvidia.go)
- [internal/entity/models/nvidia_rerank_test.go](internal/entity/models/nvidia_rerank_test.go)
- [internal/entity/models/openai.go](internal/entity/models/openai.go)
- [internal/entity/models/openrouter.go](internal/entity/models/openrouter.go)
- [internal/entity/models/openrouter_test.go](internal/entity/models/openrouter_test.go)
- [internal/entity/models/orcarouter.go](internal/entity/models/orcarouter.go)
- [internal/entity/models/perplexity.go](internal/entity/models/perplexity.go)
- [internal/entity/models/perplexity_test.go](internal/entity/models/perplexity_test.go)
- [internal/entity/models/ppio.go](internal/entity/models/ppio.go)
- [internal/entity/models/ppio_test.go](internal/entity/models/ppio_test.go)
- [internal/entity/models/provider_response_usage_test.go](internal/entity/models/provider_response_usage_test.go)
- [internal/entity/models/qiniu.go](internal/entity/models/qiniu.go)
- [internal/entity/models/replicate.go](internal/entity/models/replicate.go)
- [internal/entity/models/replicate_test.go](internal/entity/models/replicate_test.go)
- [internal/entity/models/togetherai_test.go](internal/entity/models/togetherai_test.go)
- [internal/entity/models/tokenhub.go](internal/entity/models/tokenhub.go)
- [internal/entity/models/tokenhub_test.go](internal/entity/models/tokenhub_test.go)
- [internal/entity/models/tokenpony.go](internal/entity/models/tokenpony.go)
- [internal/entity/models/upstage.go](internal/entity/models/upstage.go)
- [internal/entity/models/upstage_test.go](internal/entity/models/upstage_test.go)
- [internal/entity/models/voyage.go](internal/entity/models/voyage.go)
- [internal/entity/models/voyage_test.go](internal/entity/models/voyage_test.go)
- [internal/service/connector_google_oauth_test.go](internal/service/connector_google_oauth_test.go)
- [web/src/assets/svg/llm/cheaperinference.svg](web/src/assets/svg/llm/cheaperinference.svg)
- [web/src/pages/user-setting/setting-model/instance-card/gpustack-instance-card.test.tsx](web/src/pages/user-setting/setting-model/instance-card/gpustack-instance-card.test.tsx)
- [web/src/pages/user-setting/setting-model/instance-card/gpustack-instance-card.tsx](web/src/pages/user-setting/setting-model/instance-card/gpustack-instance-card.tsx)

</details>



This page documents the concrete provider drivers implemented in `[internal/entity/models]()` and the model metadata catalog files stored under `conf/models/*.json` and `conf/all_models.json`. These components provide a unified abstraction layer across diverse AI vendors (OpenAI, Anthropic, Google, DeepSeek, Ollama, vLLM, Bedrock, Nvidia, etc.).

---

## Provider Implementations in Go (`internal/entity/models`)

### Driver Interface and BaseModel Abstraction

All provider drivers conform to the `ModelDriver` interface defined in `[internal/entity/models/types.go:43-78]`. This interface standardizes operations across modalities:
- `ChatWithMessages` (`[internal/entity/models/types.go:48-49]()`) — Synchronous multi-turn chat completions.
- `ChatStreamlyWithSender` (`[internal/entity/models/types.go:50-51]()`) — Asynchronous streaming chat completions using a callback sender.
- `Embed` (`[internal/entity/models/types.go:53-53]()`) — Text embedding vector generation.
- Specialized methods for `Rerank` (`[internal/entity/models/types.go:54-55]()`), `TranscribeAudio` (`[internal/entity/models/types.go:56-58]()`), `AudioSpeech` (`[internal/entity/models/types.go:59-61]()`), `OCRFile` (`[internal/entity/models/types.go:62-63]()`), and `ParseFile` (`[internal/entity/models/types.go:65-65]()`).

Common HTTP operations, timeouts, header injection, and SSRF-secured client retrieval (`common.GetSSRFHTTPClient()`) are encapsulated in the shared `BaseModel` struct (`[internal/entity/models/model.go:35-50]()`).

Sources:
- `[internal/entity/models/types.go:43-78]()`
- `[internal/entity/models/model.go:35-50]()`

### Selected Provider Implementations

Each concrete driver tailors request construction and response parsing to target APIs:
- **OpenAI**: Standard endpoint mapping for `/chat/completions` and `/embeddings`, supporting reasoning flags (`enable_thinking`), tool calling, and token usage accounting (`[internal/entity/models/openai.go:37-139]()`, `[internal/entity/models/openai.go:160-212]()`).
- **Anthropic**: Supports Claude message formats, system instructions, authentication headers (`x-api-key`), and SSE delta streaming (`[internal/entity/models/anthropic.go:37-129]()`).
- **DeepSeek**: Implements reasoning effort parameters (`reasoning_effort`) and token usage detail parsing for cache hit/miss stats (`[internal/entity/models/deepseek.go:30-140]()`).
- **Google Gemini**: Utilizes the official `genai` client, handling multimodal payloads and model capability filtering (`[internal/entity/models/google.go:17-217]()`).
- **Nvidia**: Resolves preset endpoint overrides from `conf/models/nvidia.json` and configures `input_type` (`passage` vs `query`) for NIM embedding models (`[internal/entity/models/nvidia.go:39-121]()`, `[internal/entity/models/nvidia.go:164-198]()`).
- **Ollama**: Interfaces with local/hosted Ollama instances, handling multimodal image extraction and async chat endpoints for Qwen/GLM architectures (`[internal/entity/models/ollama.go:31-179]()`).
- **VolcEngine**: Handles Ark API key wrapping and reasoning effort mappings (`[internal/entity/models/volcengine.go:30-156]()`).

Sources:
- `[internal/entity/models/openai.go:37-212]()`
- `[internal/entity/models/anthropic.go:37-129]()`
- `[internal/entity/models/deepseek.go:30-140]()`
- `[internal/entity/models/google.go:17-217]()`
- `[internal/entity/models/nvidia.go:39-198]()`
- `[internal/entity/models/ollama.go:31-179]()`
- `[internal/entity/models/volcengine.go:30-156]()`

### Factory Dispatch

Title: Factory Driver Instantiation
```mermaid
graph LR
    ProviderName["ProviderName"] --> Factory["CreateModelDriver"]
    Factory --> Switch["switch strings.ToLower"]
    Switch -->|"openai"| OpenAI["NewOpenAIModel"]
    Switch -->|"anthropic"| Anthropic["NewAnthropicModel"]
    Switch -->|"google"| Google["NewGoogleModel"]
    Switch -->|"nvidia"| Nvidia["NewNvidiaModel"]
    Switch -->|"ollama"| Ollama["NewOllamaModel"]
    Switch -->|"deepseek"| DeepSeek["NewDeepSeekModel"]
    Switch -->|others| OtherModels["OtherConstructors"]
```
Sources:
- `[internal/entity/models/factory.go:33-170]()`

---

## Model Metadata Catalogs (`conf/models/*.json`, `conf/all_models.json`)

Model catalogs define provider capabilities, context lengths, supported model types (`chat`, `embedding`, `rerank`, `tts`, `asr`, `ocr`, `vision`), and default feature toggles (`[conf/models/nvidia.json:1-280]()`).

### Tenant Model Resolution and Composite Naming

Tenant-configured models are referenced using a composite identifier format:
```
modelName@instanceName@providerName
```
The dispatch service parses this reference to retrieve the appropriate database record, API configuration, and instantiated `ModelDriver` (`[internal/ingestion/component/dispatch_model.go:68-158]()`).

Sources:
- `[conf/models/nvidia.json:1-280]()`
- `[internal/ingestion/component/dispatch_model.go:68-158]()`

---

## Data Flow: Lookup and Instantiation

Title: Model Provider Lookup and Execution Flow
```mermaid
flowchart TD
    User["UserRequest"] --> ModelService["ModelProviderService"]
    ModelService --> Parse["parseModelName"]
    Parse --> Factory["CreateModelDriver"]
    Factory --> Driver["ModelDriver"]
    Driver --> BaseModel["BaseModelHTTPClient"]
    BaseModel --> ExternalAPI["ExternalAIProviderAPI"]
```
Sources:
- `[internal/ingestion/component/dispatch_model.go:68-158]()`
- `[internal/entity/models/factory.go:33-170]()`

### Mapping System Names to Code Entities

Title: Natural Language to Code Entity Mapping
```mermaid
graph LR
  NL_OpenAI["OpenAIProvider"] --> Code_OpenAI["OpenAIModel"]
  NL_Anthropic["AnthropicProvider"] --> Code_Anthropic["AnthropicModel"]
  NL_Google["GoogleProvider"] --> Code_Google["GoogleModel"]
  NL_Nvidia["NvidiaProvider"] --> Code_Nvidia["NvidiaModel"]
  NL_Ollama["OllamaProvider"] --> Code_Ollama["OllamaModel"]
  NL_DeepSeek["DeepSeekProvider"] --> Code_DeepSeek["DeepSeekModel"]
  NL_VolcEngine["VolcEngineProvider"] --> Code_VolcEngine["VolcEngine"]
```
Sources:
- `[internal/entity/models/openai.go:37-137]()`
- `[internal/entity/models/anthropic.go:32-110]()`
- `[internal/entity/models/google.go:17-217]()`
- `[internal/entity/models/nvidia.go:39-121]()`
- `[internal/entity/models/ollama.go:31-179]()`
- `[internal/entity/models/deepseek.go:30-140]()`
- `[internal/entity/models/volcengine.go:30-156]()`

---

## Summary Table: Key Providers and Drivers

| Provider Name | Go Model Struct | JSON Config File | Key Features |
|---|---|---|---|
| OpenAI | `OpenAIModel` | `conf/models/openai.json` | Chat, streaming, embedding, tools |
| Anthropic | `AnthropicModel` | `conf/models/anthropic.json` | Claude API, streaming |
| DeepSeek | `DeepSeekModel` | `conf/models/deepseek.json` | Chat, reasoning effort flags |
| Google Gemini | `GoogleModel` | `conf/models/google.json` | Google genai client, multimodal |
| Nvidia | `NvidiaModel` | `conf/models/nvidia.json` | Endpoint override, passage/query embedding |
| Ollama | `OllamaModel` | N/A | Local multimodal, async chat |
| VolcEngine | `VolcEngine` | `conf/models/volcengine.json` | Reasoning effort levels, Ark API keys |

Sources:
- `[internal/entity/models/openai.go:37-137]()`
- `[internal/entity/models/anthropic.go:32-110]()`
- `[internal/entity/models/deepseek.go:30-140]()`
- `[internal/entity/models/google.go:17-217]()`
- `[internal/entity/models/nvidia.go:39-121]()`
- `[internal/entity/models/ollama.go:31-179]()`
- `[internal/entity/models/volcengine.go:30-156]()`
- `conf/models/openai.json`
- `conf/models/anthropic.json`
- `conf/models/google.json`
- `conf/models/deepseek.json`
- `conf/models/nvidia.json`
- `conf/models/volcengine.json`

---

# Page: Model Resolution and Call Service

# Model Resolution and Call Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/tenant_model.go](internal/dao/tenant_model.go)
- [internal/dao/tenant_model_instance.go](internal/dao/tenant_model_instance.go)
- [internal/dao/tenant_model_instance_test.go](internal/dao/tenant_model_instance_test.go)
- [internal/dao/tenant_model_provider.go](internal/dao/tenant_model_provider.go)
- [internal/dao/tenant_model_test.go](internal/dao/tenant_model_test.go)
- [internal/entity/models/common.go](internal/entity/models/common.go)
- [internal/entity/models/common_test.go](internal/entity/models/common_test.go)
- [internal/entity/models/google.go](internal/entity/models/google.go)
- [internal/entity/models/google_test.go](internal/entity/models/google_test.go)
- [internal/entity/models/parser_config.go](internal/entity/models/parser_config.go)
- [internal/entity/models/reasoning_family_provider_test.go](internal/entity/models/reasoning_family_provider_test.go)
- [internal/entity/models/response_handler.go](internal/entity/models/response_handler.go)
- [internal/entity/models/response_handler_test.go](internal/entity/models/response_handler_test.go)
- [internal/entity/models/volcengine_test.go](internal/entity/models/volcengine_test.go)
- [internal/entity/models/xai_test.go](internal/entity/models/xai_test.go)
- [internal/handler/providers.go](internal/handler/providers.go)
- [internal/handler/providers_test.go](internal/handler/providers_test.go)
- [internal/harness/core/workflow.go](internal/harness/core/workflow.go)
- [internal/service/model_service.go](internal/service/model_service.go)
- [internal/service/model_service_test.go](internal/service/model_service_test.go)

</details>



This page documents the Go-native model resolution and call dispatch system in RAGFlow. It covers the `ModelProviderService` logic which resolves composite model references into fully configured model targets, and the dispatch framework routing chat, stream, embed, rerank, TTS, ASR, and OCR operations to the appropriate backing drivers with robust usage accounting and error handling.

Sources: `[internal/service/model_service.go:1-81]`, `[internal/handler/providers.go:58-73]()`

---

## 1. Purpose and Scope

RAGFlow operates in a multi-tenant environment where users configure custom AI providers and model instances. To maintain a unified interface across diverse providers (OpenAI, Anthropic, DeepSeek, Ollama, vLLM, etc.), models are referenced using composite strings formatted as:

```
modelName[@instanceName][@providerName]
```

For example:
- `gpt-4o@default@OpenAI`
- `text-embedding-3-small@prod-instance@OpenAI`

The model resolution system parses these strings, queries the tenant-scoped databases using Data Access Objects (DAOs), and binds them to concrete driver implementations (`ModelDriver`) equipped with proper authentication credentials and endpoint configurations.

Sources: `[internal/service/model_service.go:39-81]`, `[internal/dao/tenant_model_instance.go:28-84]()`

---

## 2. Model Resolution (ModelSolver and DAOs)

### 2.1 Resolution Architecture

The model resolution workflow is orchestrated via `ModelProviderService` and associated DAOs defined in the service and data access layers. When a request specifies a composite model reference, the system queries the tenant-scoped databases to locate matching records.

The resolution relies on three primary DAO components:
1. `TenantModelProviderDAO`: Manages tenant-enabled provider accounts (`[internal/service/model_service.go:73-83]()`).
2. `TenantModelInstanceDAO`: Manages connection instances, API keys, region flags, and base URLs (`[internal/dao/tenant_model_instance.go:28-42]()`).
3. `TenantModelDAO`: Manages granular model definitions, capabilities, and type masks (`[internal/dao/tenant_model.go:27-33]()`).

Sources: `[internal/service/model_service.go:73-83]`, `[internal/dao/tenant_model_instance.go:28-42]`, `[internal/dao/tenant_model.go:27-33]()`

### 2.2 Custom Base URL Handling

When a model instance defines a custom endpoint (`baseURL`) or region configuration, `newModelDriverForBaseURL` wraps the base driver instance to override default REST endpoints:

```go
func newModelDriverForBaseURL(driver modelModule.ModelDriver, providerName, region, baseURL string) (modelModule.ModelDriver, error)
```

Sources: `[internal/service/model_service.go:49-71]()`

### 2.3 Model Reference Resolution Flow

```mermaid
flowchart TB
    subgraph "Natural Language & API Space"
        ModelString[""Composite Model String (model@instance@provider)""]
    end

    subgraph "Code Entity Space"
        ModelProviderService["ModelProviderService.ListProvidersOfTenant (internal/service/model_service.go)"]
        TenantModelProviderDAO["TenantModelProviderDAO.GetByTenantIDAndUserIDAndProviderName (internal/dao/tenant_model_provider.go)"]
        TenantModelInstanceDAO["TenantModelInstanceDAO.GetAllInstancesByProviderID (internal/dao/tenant_model_instance.go)"]
        TenantModelDAO["TenantModelDAO.GetModelByProviderIDAndInstanceIDAndModelName (internal/dao/tenant_model.go)"]
        ModelDriver["ModelDriver Interface & NewInstance (internal/entity/models)"]
    end

    ModelString --> ModelProviderService
    ModelProviderService --> TenantModelProviderDAO
    ModelProviderService --> TenantModelInstanceDAO
    ModelProviderService --> TenantModelDAO
    TenantModelDAO --> ModelDriver
```
Sources: `[internal/service/model_service.go:73-194]`, `[internal/dao/tenant_model_instance.go:66-76]`, `[internal/dao/tenant_model.go:91-98]()`

---

## 3. ModelCallService Dispatch: Chat, Stream, Embed, Rerank, TTS, ASR, OCR

`ModelProviderService`, `ProviderHandler`, and backend model drivers coordinate the invocation of model capabilities through unified driver interfaces. 

- **Chat & Completion**: Manages synchronous generation and SSE streaming for dialogue turns using protocol-specific handlers (`[internal/entity/models/response_handler.go:31-75]()`).
- **Embedding**: Coordinates vector generation for knowledge base ingestion, validating input dimensions and batch sizes against model profile limits.
- **Multi-modal Operations**: Supports specialized verification and processing such as OCR verification via `verifyOCRModel` (`[internal/service/model_service.go:75-83]()`).

Sources: `[internal/service/model_service.go:73-115]`, `[internal/entity/models/response_handler.go:31-173]`, `[internal/handler/providers.go:58-73]()`

### 3.1 Model Call Dispatch Sequence

```mermaid
flowchart TD
    subgraph "Natural Language & HTTP Request Space"
        APIHandler["ProviderHandler.ListModels (internal/handler/providers.go)"]
    end

    subgraph "Code Entity Space"
        ModelProviderService["ModelProviderService (internal/service/model_service.go)"]
        TenantModelInstanceDAO["TenantModelInstanceDAO.GetInstanceByApiKey (internal/dao/tenant_model_instance.go)"]
        ModelDriver["ModelDriver.ListModels / CheckConnection (internal/entity/models)"]
    end

    APIHandler --> ModelProviderService
    ModelProviderService --> TenantModelInstanceDAO
    TenantModelInstanceDAO --> ModelDriver
    ModelDriver -->|"External API Call"| AIProvider["External LLM Provider API"]
```
Sources: `[internal/service/model_service.go:49-71]`, `[internal/handler/providers.go:58-73]`, `[internal/dao/tenant_model_instance.go:104-120]()`

---

## 4. Usage Accounting and Error/Retry Behavior

### 4.1 Usage Accounting

Model invocations record token consumption metrics (prompt tokens, completion tokens, and embedding counts) via `common.ModelUsage` structures and `common.ChargeTokens` executed inside response handlers like `HandleNonStreamingResponse` (`[internal/entity/models/response_handler.go:31-75]()`).

### 4.2 Error Handling and Retry Semantics

- **Configuration Failures**: Unrecoverable model setup issues or missing configurations return `errModelConfigUnavailable` (`[internal/service/model_service.go:45-48]()`), failing fast without redundant retries.
- **Transient Upstream Errors**: Temporary network timeouts or rate limits from upstream providers trigger provider-level retry or validation paths.
- **Permission & Client Errors**: Authorization failures or malformed parameters return standardized error codes via `common.ErrorCode` propagation.

Sources: `[internal/service/model_service.go:45-48]`, `[internal/entity/models/response_handler.go:31-75]()`

---

## 5. Key Functions and Classes

- `ModelProviderService`: Core service managing provider accounts, instances, and model configurations (`[internal/service/model_service.go:85-93]()`).
- `newModelDriverForBaseURL`: Helper function wrapping drivers with custom endpoint URLs and regions (`[internal/service/model_service.go:49-71]()`).
- `TenantModelProviderDAO`: Data access object for tenant model providers (`[internal/service/model_service.go:86]()`).
- `TenantModelInstanceDAO`: Data access object for model instances and API keys (`[internal/dao/tenant_model_instance.go:28-29]()`).
- `TenantModelDAO`: Data access object for model definitions and capability filters (`[internal/dao/tenant_model.go:27-28]()`).
- `HandleNonStreamingResponse` / `HandleStreamingResponse`: Response parsers handling token usage extraction and charging (`[internal/entity/models/response_handler.go:31-85]()`).

Sources: `[internal/service/model_service.go:49-93]`, `[internal/dao/tenant_model_instance.go:28-29]`, `[internal/dao/tenant_model.go:27-28]`, `[internal/entity/models/response_handler.go:31-85]()`

---

## 6. Internal Data Flow Summary

```mermaid
sequenceDiagram
    participant Caller as Application / Handler
    participant Service as ModelProviderService
    participant DAO as Tenant Model DAOs
    participant Driver as ModelDriver

    Caller->>Service: Resolve composite model reference
    Service->>DAO: Query provider, instance, and model records
    DAO-->>Service: Return tenant-scoped configuration & credentials
    Service->>Driver: Initialize driver with APIConfig & baseURL
    Driver-->>Service: Return configured ModelDriver instance
    Service-->>Caller: Return ModelTarget for execution
```
Sources: `[internal/service/model_service.go:73-194]`, `[internal/dao/tenant_model_instance.go:66-89]`, `[internal/dao/tenant_model.go:60-89]()`

---

# Page: Tenant Configuration and Model Management

# Tenant Configuration and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/model_provider.go](internal/dao/model_provider.go)
- [internal/dao/model_provider_test.go](internal/dao/model_provider_test.go)
- [internal/dao/tenant_model.go](internal/dao/tenant_model.go)
- [internal/dao/tenant_model_instance.go](internal/dao/tenant_model_instance.go)
- [internal/dao/tenant_model_instance_test.go](internal/dao/tenant_model_instance_test.go)
- [internal/dao/tenant_model_provider.go](internal/dao/tenant_model_provider.go)
- [internal/dao/tenant_model_test.go](internal/dao/tenant_model_test.go)
- [internal/dao/user_tenant.go](internal/dao/user_tenant.go)
- [internal/entity/models/azure_openai_test.go](internal/entity/models/azure_openai_test.go)
- [internal/entity/models/get_driver.go](internal/entity/models/get_driver.go)
- [internal/entity/models/get_driver_test.go](internal/entity/models/get_driver_test.go)
- [internal/entity/models/hostinger_router_test.go](internal/entity/models/hostinger_router_test.go)
- [internal/entity/models/model.go](internal/entity/models/model.go)
- [internal/entity/models/model_test.go](internal/entity/models/model_test.go)
- [internal/entity/models/nvidia_test.go](internal/entity/models/nvidia_test.go)
- [internal/entity/types.go](internal/entity/types.go)
- [internal/handler/providers.go](internal/handler/providers.go)
- [internal/handler/providers_test.go](internal/handler/providers_test.go)
- [internal/handler/tenant.go](internal/handler/tenant.go)
- [internal/service/model_service.go](internal/service/model_service.go)
- [internal/service/model_service_test.go](internal/service/model_service_test.go)
- [internal/service/tenant.go](internal/service/tenant.go)
- [internal/service/tenant_test.go](internal/service/tenant_test.go)
- [web/src/hooks/use-llm-request.tsx](web/src/hooks/use-llm-request.tsx)
- [web/src/interfaces/request/llm.ts](web/src/interfaces/request/llm.ts)
- [web/src/pages/user-setting/setting-model/hooks.tsx](web/src/pages/user-setting/setting-model/hooks.tsx)
- [web/src/pages/user-setting/setting-model/index.tsx](web/src/pages/user-setting/setting-model/index.tsx)
- [web/src/pages/user-setting/setting-model/instance-card/bedrock-instance-card.tsx](web/src/pages/user-setting/setting-model/instance-card/bedrock-instance-card.tsx)
- [web/src/pages/user-setting/setting-model/instance-card/components/draft-mode-card.tsx](web/src/pages/user-setting/setting-model/instance-card/components/draft-mode-card.tsx)
- [web/src/pages/user-setting/setting-model/instance-card/components/instance-name-section.tsx](web/src/pages/user-setting/setting-model/instance-card/components/instance-name-section.tsx)
- [web/src/pages/user-setting/setting-model/instance-card/components/saved-mode-card.tsx](web/src/pages/user-setting/setting-model/instance-card/components/saved-mode-card.tsx)
- [web/src/pages/user-setting/setting-model/instance-card/hooks.tsx](web/src/pages/user-setting/setting-model/instance-card/hooks.tsx)
- [web/src/pages/user-setting/setting-model/instance-card/interface.ts](web/src/pages/user-setting/setting-model/instance-card/interface.ts)
- [web/src/pages/user-setting/setting-model/instance-card/models-section/components/model-row.tsx](web/src/pages/user-setting/setting-model/instance-card/models-section/components/model-row.tsx)
- [web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.test.tsx](web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.test.tsx)
- [web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.ts](web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.ts)
- [web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx](web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx)
- [web/src/pages/user-setting/setting-model/instance-card/models-section/interface.ts](web/src/pages/user-setting/setting-model/instance-card/models-section/interface.ts)
- [web/src/pages/user-setting/setting-model/instance-card/provider-instance-card.tsx](web/src/pages/user-setting/setting-model/instance-card/provider-instance-card.tsx)
- [web/src/pages/user-setting/setting-model/provider-schema/field-config/generic-api-key-config.test.ts](web/src/pages/user-setting/setting-model/provider-schema/field-config/generic-api-key-config.test.ts)
- [web/src/pages/user-setting/setting-model/provider-schema/field-config/generic-api-key-config.ts](web/src/pages/user-setting/setting-model/provider-schema/field-config/generic-api-key-config.ts)
- [web/src/pages/user-setting/setting-model/provider-schema/field-config/index.ts](web/src/pages/user-setting/setting-model/provider-schema/field-config/index.ts)
- [web/src/pages/user-setting/setting-model/provider-schema/field-config/local-llm-configs.ts](web/src/pages/user-setting/setting-model/provider-schema/field-config/local-llm-configs.ts)
- [web/src/pages/user-setting/setting-model/provider-schema/field-config/provider-config-map.test.ts](web/src/pages/user-setting/setting-model/provider-schema/field-config/provider-config-map.test.ts)
- [web/src/pages/user-setting/setting-model/provider-schema/field-config/provider-config-map.ts](web/src/pages/user-setting/setting-model/provider-schema/field-config/provider-config-map.ts)
- [web/src/pages/user-setting/setting-model/provider-schema/field-config/utils.ts](web/src/pages/user-setting/setting-model/provider-schema/field-config/utils.ts)
- [web/src/pages/user-setting/setting-model/provider-schema/hooks/use-provider-fields.tsx](web/src/pages/user-setting/setting-model/provider-schema/hooks/use-provider-fields.tsx)
- [web/src/pages/user-setting/setting-model/provider-schema/types.ts](web/src/pages/user-setting/setting-model/provider-schema/types.ts)

</details>



## Purpose and Scope

This document details RAGFlow's multi-tenant model management and tenant configuration subsystem. It enables each tenant to independently provision, configure, and manage LLM providers, instances, and specific models. Key topics covered include:

- Tenant-scoped model configuration stored in relational backend tables (`tenant_model_provider`, `tenant_model_instance`, and `tenant_model`) managed via `TenantService`, `ModelProviderService`, and related DAO layers [internal/service/tenant.go:37-46](), [internal/service/model_service.go:73-93]().
- Backend API endpoints and handlers (`TenantHandler`, `ProviderHandler`) responsible for managing default model selections, provider lists, connection validation, and tenant metadata stores [internal/handler/tenant.go:40-69](), [internal/handler/providers.go:58-73]().
- The React-based user settings interface (`SettingModelV2`, `GenericProviderInstanceCard`, `ModelsSection`) providing dynamic form handling, draft lifecycle management, and upstream catalog synchronization [web/src/pages/user-setting/setting-model/index.tsx:55-61](), [web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx:65-83]().
- Credential resolution (`useResolveCreds`) and connection verification workflows [web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.ts:159-183]().

Sources: [internal/service/tenant.go:37-46](), [internal/service/model_service.go:73-93](), [internal/handler/tenant.go:40-69](), [internal/handler/providers.go:58-73](), [web/src/pages/user-setting/setting-model/index.tsx:55-61](), [web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx:65-83](), [web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.ts:159-183]()

---

## Architecture Overview

### Tenant Model Configuration Hierarchy

RAGFlow structures tenant-scoped LLM configurations using a three-tier hierarchy to ensure strict multi-tenant isolation and flexibility:

1. **Model Provider**  
   - Represents an upstream AI provider or model factory (e.g., `OpenAI`, `ZHIPU-AI`, `VolcEngine`, `AzureOpenAI`), mapped via `LLMFactory` constants [web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.ts:17]().  
   - Stored in the `tenant_model_provider` database table managed by `TenantModelProviderDAO` [internal/service/model_service.go:75]().

2. **Provider Instance**  
   - Represents a specific tenant deployment or credentials grouping for a provider (`IProviderInstance`) [web/src/interfaces/database/llm.ts:23-26]().  
   - Encapsulates authentication configuration, including API keys, base URLs, and regions (`api_key` can be a plaintext string or structured JSON object) [web/src/pages/user-setting/setting-model/instance-card/hooks.tsx:70-103]().  
   - Stored in the `tenant_model_instance` table managed by `TenantModelInstanceDAO` [internal/service/model_service.go:76]().

3. **Model (Instance Model)**  
   - Represents a concrete model enabled under a provider instance (`IInstanceModel`) [web/src/interfaces/database/llm.ts:23]().  
   - Contains configuration parameters such as `model_name`, `model_type`, `max_tokens`, and capability flags like `is_tools` for function calling (`IModelInfo`) [web/src/interfaces/request/llm.ts:37-42]().  
   - Stored in the `tenant_model` table managed by `TenantModelDAO` [internal/service/model_service.go:77]().

Sources: [internal/service/tenant.go:37-46](), [internal/service/model_service.go:73-83](), [web/src/interfaces/database/llm.ts:23-26](), [web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.ts:17]()

### Composite Model Identification

Models across the system are uniquely referenced using composite keys or URI-like strings:
```
model_name@instance_name@provider_name
```
Frontend utilities (`parseModelValue`, `buildModelValue`) parse and assemble these identifiers [web/src/hooks/use-llm-request.tsx:48-52](). On the backend, services resolve credentials by splitting these composite paths to query the appropriate provider instance [internal/service/tenant.go:189-194]().

Sources: [internal/service/tenant.go:189-194](), [web/src/hooks/use-llm-request.tsx:48-52]()

### Tenant Model Relationship Architecture

```mermaid
graph TD
    TenantService["TenantService \"internal/service/tenant.go\""] --> TenantModelProviderDAO["TenantModelProviderDAO \"tenant_model_provider\""]
    ModelProviderService["ModelProviderService \"internal/service/model_service.go\""] --> TenantModelProviderDAO
    ModelProviderService --> TenantModelInstanceDAO["TenantModelInstanceDAO \"tenant_model_instance\""]
    TenantModelInstanceDAO --> TenantModelDAO["TenantModelDAO \"tenant_model\""]

    subgraph "Frontend UI Components"
        SettingModelV2["SettingModelV2 \"web/src/pages/user-setting/setting-model/index.tsx\""] --> GenericProviderInstanceCard["GenericProviderInstanceCard \"provider-instance-card.tsx\""]
        GenericProviderInstanceCard --> ModelsSection["ModelsSection \"models-section/index.tsx\""]
    end

    ModelProviderService -.-> SettingModelV2
```
Sources: [internal/service/tenant.go:37-46](), [internal/service/model_service.go:73-93](), [web/src/pages/user-setting/setting-model/index.tsx:55-61](), [web/src/pages/user-setting/setting-model/instance-card/provider-instance-card.tsx:71-83]()

---

## Backend APIs and Services

### Tenant and Provider Handlers (`TenantHandler`, `ProviderHandler`)
The backend exposes REST endpoints for managing tenants, model providers, and default model configurations:
- **`TenantHandler`** (`internal/handler/tenant.go`) [internal/handler/tenant.go:42-47]():
  - `GetDefaultModels`: Fetches the current tenant's default model selections, wrapping them in `data.models` [internal/handler/tenant.go:106-128]().
  - `SetModels` / `SetDefaultModels`: Binds or updates default model selections for specific tasks (`SetModelRequest`) [internal/handler/tenant.go:58-73]().
  - `TenantInfo`: Retrieves current user tenant profile information (`GetCurrentTenantInfo`) [internal/handler/tenant.go:137-151]().
- **`ProviderHandler`** (`internal/handler/providers.go`) [internal/handler/providers.go:58-63]():
  - `ListProviders`: Retrieves available or configured tenant providers, filtering out unsupported provider integrations (e.g., `MinerU.Net`) [internal/handler/providers.go:39-55](), [internal/handler/providers.go:75-113]().
  - `AddProvider` / `DeleteProvider`: Manages tenant enrollment of provider factories [internal/handler/providers.go:119-154]().
  - `ListModels`: Discovers available models from upstream providers using stored credentials or runtime test inputs [internal/handler/providers.go:171-215]().

Sources: [internal/handler/tenant.go:40-157](), [internal/handler/providers.go:39-154]()

---

## Frontend Tenant Model Configuration UI

### Sidebar and View State: `SettingModelV2`
The primary management interface is implemented in `SettingModelV2` (`web/src/pages/user-setting/setting-model/index.tsx`) [web/src/pages/user-setting/setting-model/index.tsx:55-61]():
- **Sidebar**: Renders provider selection entries, default model settings, and search filters (`Sidebar`, `SidebarSelection`) [web/src/pages/user-setting/setting-model/index.tsx:30]().
- **Content Panel**: Displays either system-wide defaults (`SystemSetting`) or a vertical stack of provider instance cards beneath a sticky header (`ProviderHeaderBar`) [web/src/pages/user-setting/setting-model/index.tsx:28-31]().
- **Draft Management**: Manages draft card state (`draftIds`, `addDraft`) allowing multiple unsaved configurations before persistence [web/src/pages/user-setting/setting-model/index.tsx:57-92]().

Sources: [web/src/pages/user-setting/setting-model/index.tsx:55-161]()

### Provider Instance Cards: Draft vs. Saved Modes
Instance forms are managed via `GenericProviderInstanceCard` (`web/src/pages/user-setting/setting-model/instance-card/provider-instance-card.tsx`), operating in two modes:
1. **Draft Mode (`DraftModeCard`)**: Used for newly spawned unsaved instances. Features an inline instance name input and fully unlocked form fields [web/src/pages/user-setting/setting-model/instance-card/provider-instance-card.tsx:71-88]().
2. **Saved Mode (`SavedModeCard`)**: Displays a collapsible container showing instance credentials, inline renaming capabilities, and deletion dialogs [web/src/pages/user-setting/setting-model/instance-card/components/saved-mode-card.tsx:53-130]().

Sources: [web/src/pages/user-setting/setting-model/instance-card/provider-instance-card.tsx:71-88](), [web/src/pages/user-setting/setting-model/instance-card/components/saved-mode-card.tsx:53-130]()

### Models Section and Catalog Synchronization
Embedded within each instance card, `ModelsSection` (`web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx`) handles model configuration:
- Fetches persisted instance models via `useFetchInstanceModels` [web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx:102-106]().
- Resolves credentials via `useResolveCreds` and queries upstream provider catalogs (`useModelsCatalog`) [web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx:89-176]().
- Supports local draft model management (`addDraftModel`, `removeDraftModel`, `updateDraftModel`) prior to persistence [web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx:178-201]().

Sources: [web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx:65-201](), [web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.ts:159-183]()

---

## Credential Resolution and Connection Verification

### Credential Resolution Flow
The `useResolveCreds` hook inspects active form values or fallback instance objects to extract necessary authentication details (`apiKey`, `baseUrl`, `region`, `apiKeyConfig`) [web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.ts:159-183]().

### Connection Verification
Before saving or updating provider instances, connection validation is performed:
- `useVerifyConnection` (`web/src/pages/user-setting/setting-model/hooks.tsx`) calls the verification service with resolved parameters [web/src/pages/user-setting/setting-model/hooks.tsx:111-144]().
- Provider-specific configuration maps (`ProviderConfigMap` in `web/src/pages/user-setting/setting-model/provider-schema/field-config/provider-config-map.ts`) apply transformation logic (`verifyTransform`, `submitTransform`) to handle unique provider requirements (e.g., Azure OpenAI versioning or Google Cloud service account keys) [web/src/pages/user-setting/setting-model/provider-schema/field-config/provider-config-map.ts:22-38]().

Sources: [web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.ts:159-183](), [web/src/pages/user-setting/setting-model/hooks.tsx:111-144](), [web/src/pages/user-setting/setting-model/provider-schema/field-config/provider-config-map.ts:22-38]()

---

## Data Flow: Persistence and Model Updates

```mermaid
sequenceDiagram
    participant UI as "SettingModelV2 \"web/src/pages/user-setting/setting-model/index.tsx\""
    participant Card as "GenericProviderInstanceCard \"provider-instance-card.tsx\""
    participant Hook as "useSubmitProviderInstance \"hooks.tsx\""
    participant Handler as "TenantHandler \"internal/handler/tenant.go\""

    UI->>Card: "User clicks Save on instance card"
    Card->>Hook: "getSavePayload() collects form & model_info"
    Hook->>Handler: "PUT /v1/providers/{name}/instances/{name}"
    Handler-->>Hook: "HTTP 200 Success Response"
    Hook-->>UI: "Invalidates React Query cache & refreshes instances"
```
Sources: [web/src/pages/user-setting/setting-model/index.tsx:55-161](), [web/src/pages/user-setting/setting-model/hooks.tsx:41-83](), [internal/handler/tenant.go:40-69]()

---

## Summary

RAGFlow's tenant configuration and model management layer implements a multi-tenant isolation scheme:
- Relational storage (`tenant_model_provider`, `tenant_model_instance`, `tenant_model`) paired with backend services (`TenantService`, `ModelProviderService`, `TenantHandler`) [internal/service/tenant.go:37-46](), [internal/service/model_service.go:73-93](), [internal/handler/tenant.go:40-69]().
- React components (`SettingModelV2`, `GenericProviderInstanceCard`, `ModelsSection`) providing intuitive draft-based instance provisioning and upstream model catalog discovery [web/src/pages/user-setting/setting-model/index.tsx:55-61](), [web/src/pages/user-setting/setting-model/instance-card/provider-instance-card.tsx:71-83](), [web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx:65-83]().
- Robust credential formatting and connection testing workflows via custom hooks and schema transformation maps [web/src/pages/user-setting/setting-model/hooks.tsx:111-144](), [web/src/pages/user-setting/setting-model/provider-schema/field-config/provider-config-map.ts:22-38]().

Sources: [internal/service/tenant.go:37-46](), [internal/service/model_service.go:73-93](), [internal/handler/tenant.go:40-69](), [web/src/pages/user-setting/setting-model/index.tsx:55-61](), [web/src/pages/user-setting/setting-model/provider-schema/field-config/provider-config-map.ts:22-38]()

---

## References

- [internal/service/tenant.go:37-46]()
- [internal/service/model_service.go:73-93]()
- [internal/handler/tenant.go:40-128]()
- [internal/handler/providers.go:39-154]()
- [web/src/pages/user-setting/setting-model/index.tsx:55-161]()
- [web/src/pages/user-setting/setting-model/instance-card/provider-instance-card.tsx:71-88]()
- [web/src/pages/user-setting/setting-model/instance-card/models-section/index.tsx:65-201]()
- [web/src/pages/user-setting/setting-model/instance-card/models-section/hooks.ts:159-183]()
- [web/src/pages/user-setting/setting-model/hooks.tsx:41-144]()
- [web/src/pages/user-setting/setting-model/provider-schema/field-config/provider-config-map.ts:22-38]()

---

# Page: Tool Calling and MCP Integration

# Tool Calling and MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/agent/agent_workflow/tool_components.md](docs/guides/agent/agent_workflow/tool_components.md)
- [internal/agent/component/agent_artifact_test.go](internal/agent/component/agent_artifact_test.go)
- [internal/agent/component/artifact_markdown_test.go](internal/agent/component/artifact_markdown_test.go)
- [internal/agent/component/code_exec_artifact_test.go](internal/agent/component/code_exec_artifact_test.go)
- [internal/agent/component/fixture_stubs.go](internal/agent/component/fixture_stubs.go)
- [internal/agent/component/production_chain_fixes_test.go](internal/agent/component/production_chain_fixes_test.go)
- [internal/agent/component/retrieval_swap_test.go](internal/agent/component/retrieval_swap_test.go)
- [internal/agent/component/tool_component.go](internal/agent/component/tool_component.go)
- [internal/agent/component/universe_a_wrappers.go](internal/agent/component/universe_a_wrappers.go)
- [internal/agent/component/verify_p1_test.go](internal/agent/component/verify_p1_test.go)
- [internal/agent/retrievalbridge/runtime_adapter.go](internal/agent/retrievalbridge/runtime_adapter.go)
- [internal/agent/retrievalbridge/runtime_adapter_test.go](internal/agent/retrievalbridge/runtime_adapter_test.go)
- [internal/agent/runtime/state.go](internal/agent/runtime/state.go)
- [internal/agent/runtime/state_test.go](internal/agent/runtime/state_test.go)
- [internal/agent/tool/agentic_search.go](internal/agent/tool/agentic_search.go)
- [internal/agent/tool/code_exec.go](internal/agent/tool/code_exec.go)
- [internal/agent/tool/code_exec_test.go](internal/agent/tool/code_exec_test.go)
- [internal/agent/tool/github.go](internal/agent/tool/github.go)
- [internal/agent/tool/github_test.go](internal/agent/tool/github_test.go)
- [internal/agent/tool/registry.go](internal/agent/tool/registry.go)
- [internal/agent/tool/retrieval.go](internal/agent/tool/retrieval.go)
- [internal/agent/tool/retrieval_nlp.go](internal/agent/tool/retrieval_nlp.go)
- [internal/agent/tool/retrieval_nlp_test.go](internal/agent/tool/retrieval_nlp_test.go)
- [internal/agent/tool/retrieval_service.go](internal/agent/tool/retrieval_service.go)
- [internal/agent/tool/retrieval_test.go](internal/agent/tool/retrieval_test.go)
- [internal/agent/tool/retrieval_wiring_test.go](internal/agent/tool/retrieval_wiring_test.go)
- [internal/dao/mcp.go](internal/dao/mcp.go)
- [internal/dao/mcp_test.go](internal/dao/mcp_test.go)
- [internal/handler/mcp.go](internal/handler/mcp.go)
- [internal/handler/mcp_test.go](internal/handler/mcp_test.go)
- [internal/service/mcp.go](internal/service/mcp.go)
- [internal/service/mcp_test.go](internal/service/mcp_test.go)
- [web/src/hooks/use-mcp-request.ts](web/src/hooks/use-mcp-request.ts)
- [web/src/interfaces/database/mcp.ts](web/src/interfaces/database/mcp.ts)
- [web/src/interfaces/request/mcp.ts](web/src/interfaces/request/mcp.ts)
- [web/src/pages/user-setting/mcp/edit-mcp-dialog.tsx](web/src/pages/user-setting/mcp/edit-mcp-dialog.tsx)
- [web/src/pages/user-setting/mcp/index.tsx](web/src/pages/user-setting/mcp/index.tsx)
- [web/src/pages/user-setting/mcp/use-bulk-operate-mcp.tsx](web/src/pages/user-setting/mcp/use-bulk-operate-mcp.tsx)
- [web/src/pages/user-setting/mcp/use-import-mcp.ts](web/src/pages/user-setting/mcp/use-import-mcp.ts)
- [web/src/services/mcp-server-service.ts](web/src/services/mcp-server-service.ts)

</details>



## Purpose and Scope

RAGFlow's tool calling and Model Context Protocol (MCP) subsystem enables Large Language Models (LLMs) to discover, bind, and execute external tools, APIs, and retrieval pipelines at runtime. The scope encompasses:
- **Function Schema Binding & Registry**: Dynamic resolution of tool names to CloudWeGo Eino `BaseTool` instances via `internal/agent/tool/registry.go` [internal/agent/tool/registry.go:31-79](), supporting built-in tools like retrieval [internal/agent/tool/retrieval.go:95-127](), code execution [internal/agent/tool/code_exec.go:93-99](), and search providers.
- **MCP Client and Management**: Persistence, validation, and tool discovery for remote MCP servers (`sse`, `streamable-http`) managed through `internal/service/mcp.go` [internal/service/mcp.go:50-60]() and exposed via `internal/handler/mcp.go` [internal/handler/mcp.go:39-43]().
- **Frontend UI & State Management**: React administration interfaces (`web/src/pages/user-setting/mcp/`) and React Query hooks (`web/src/hooks/use-mcp-request.ts`) for managing MCP server instances and interactive tool inspection [web/src/pages/user-setting/mcp/edit-mcp-dialog.tsx:63-211](), [web/src/hooks/use-mcp-request.ts:55-221]().

Sources:
- `internal/agent/tool/registry.go:31-79`
- `internal/agent/tool/retrieval.go:95-127`
- `internal/agent/tool/code_exec.go:93-99`
- `internal/service/mcp.go:50-60`
- `internal/handler/mcp.go:39-43`
- `web/src/pages/user-setting/mcp/edit-mcp-dialog.tsx:63-211`
- `web/src/hooks/use-mcp-request.ts:55-221`

---

## Architecture and Data Flow

The following diagrams illustrate the transition from user-level interactions (Natural Language Space) to concrete backend and frontend entities (Code Entity Space).

### Natural Language to Code Entity: Management and Client Flow

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserAddServer["User Registers Remote MCP Server"]
        UserChatPrompt["User Asks Question Requiring Tools"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Handler["handler.MCPHandler\ninternal/handler/mcp.go"]
        Service["service.MCPService\ninternal/service/mcp.go"]
        DAO["dao.MCPServerDAO\ninternal/dao/mcp.go"]
        ClientUtility["fetchMCPTools()\ninternal/service/mcp.go"]
        ToolRegistry["tool.BuildByName()\ninternal/agent/tool/registry.go"]
    end

    UserAddServer --> Handler
    Handler -->|CreateMCPServer| Service
    Service -->|fetchMCPTools| ClientUtility
    Service -->|CreateMCPServer| DAO
    UserChatPrompt --> ToolRegistry
```
Sources:
- `internal/handler/mcp.go:67-83`
- `internal/service/mcp.go:50-189`
- `internal/dao/mcp.go:31-47`
- `internal/agent/tool/registry.go:119-162`

### Natural Language to Code Entity: Tool Invocation & Execution

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ModelCall["LLM Emits Function Call"]
        CodeExecution["Model Requests Python/JS Script Execution"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RetrievalTool["tool.RetrievalTool\ninternal/agent/tool/retrieval.go"]
        CodeExecTool["tool.CodeExecTool\ninternal/agent/tool/code_exec.go"]
        NLPRetrieval["nlp.RetrievalService\ninternal/service/nlp"]
        SandboxClient["SandboxClient.ExecuteCode()\ninternal/agent/tool/code_exec.go"]
    end

    ModelCall --> RetrievalTool
    RetrievalTool -->|Search| NLPRetrieval
    CodeExecution --> CodeExecTool
    CodeExecTool -->|ExecuteCode| SandboxClient
```
Sources:
- `internal/agent/tool/retrieval.go:145-170`
- `internal/agent/tool/code_exec.go:125-176`
- `internal/agent/tool/retrieval_nlp.go:92-172`

---

## Tool Function Schema Binding and Registration

The agent tool subsystem relies on CloudWeGo Eino component models to register and invoke tools. The registry acts as the single entry point mapping snake_case or Canvas-normalized names to `Factory` functions [internal/agent/tool/registry.go:31-35]().

### Built-in Tool Registry

| Registry Key | Factory / Implementation | Description |
| :--- | :--- | :--- |
| `retrieval` / `search_my_dataset` | `buildRetrievalTool` [internal/agent/tool/registry.go:63-65]() | Performs hybrid vector/BM25 retrieval over knowledge base datasets [internal/agent/tool/retrieval.go:95-143](). |
| `code_exec` | `NewCodeExecTool()` [internal/agent/tool/code_exec.go:95-99]() | Executes sandboxed Python or JavaScript scripts with artifact collection [internal/agent/tool/code_exec.go:43-53](). |
| `github`, `google`, `tavily`, `arxiv` | Provider tool builders [internal/agent/tool/registry.go:37-79]() | Connects to external search and developer APIs. |

Sources:
- `internal/agent/tool/registry.go:31-79`
- `internal/agent/tool/retrieval.go:95-143`
- `internal/agent/tool/code_exec.go:43-99`

---

## MCP Server Management and REST API

The `MCPService` struct in `internal/service/mcp.go` manages the lifecycle of MCP servers within tenant boundaries [internal/service/mcp.go:50-60](). It handles server registration, validation, tool discovery via `fetchMCPTools`, and database persistence [internal/service/mcp.go:110-189]().

### Key Server Operations and Validations

- **Server Types**: Validated against supported types (`sse` and `streamable-http`) via `isValidMCPServerType()` [internal/service/mcp.go:40-42]().
- **Timeouts**: Bounded between `0` and `60` seconds (`maxMCPFetchTimeoutSec`) [internal/service/mcp.go:107-118]().
- **Tool Discovery**: During server creation or update, `fetchMCPTools` connects to the target endpoint, queries available tools, and caches them inside the `variables["tools"]` JSON map [internal/service/mcp.go:152-157]().

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Handler as "handler.MCPHandler"
    participant Svc as "service.MCPService"
    participant DB as "dao.MCPServerDAO"

    Client->>Handler: POST /api/v1/mcp
    Handler->>Svc: CreateMCPServer(ctx, req)
    Svc->>Svc: fetchMCPTools(...)
    Svc->>DB: CreateMCPServer(ctx, tx, server)
    DB-->>Svc: Commit Success
    Svc-->>Handler: CreateMCPServerResponse
    Handler-->>Client: HTTP 200 OK
```
Sources:
- `internal/service/mcp.go:110-189`
- `internal/handler/mcp.go:67-83`

---

## Frontend Management (`web/src`)

The web UI provides administration dialogs and React hooks under `web/src/pages/user-setting/mcp/` and `web/src/hooks/use-mcp-request.ts` to configure, test, and inspect connected MCP servers.

- **React Query Hooks**: `useListMcpServer`, `useGetMcpServer`, `useCreateMcpServer`, and `useTestMcpServer` manage server state and mutations [web/src/hooks/use-mcp-request.ts:55-156]().
- **Dialogs & Forms**: `EditMcpDialog` provides interactive form validation using Zod schemas and displays live tool inspection cards via `McpToolCard` [web/src/pages/user-setting/mcp/edit-mcp-dialog.tsx:63-211]().

Sources:
- `web/src/hooks/use-mcp-request.ts:55-221`
- `web/src/pages/user-setting/mcp/edit-mcp-dialog.tsx:63-211`

---

# Page: Document Processing Pipeline

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/pipeline_operation_log.go](internal/dao/pipeline_operation_log.go)
- [internal/entity/pipeline.go](internal/entity/pipeline.go)
- [internal/entity/pipeline_process_end_at_removed_test.go](internal/entity/pipeline_process_end_at_removed_test.go)
- [internal/handler/ingestion_messages_test.go](internal/handler/ingestion_messages_test.go)
- [internal/ingestion/service/ingestion_service.go](internal/ingestion/service/ingestion_service.go)
- [internal/ingestion/task/pipeline_executor.go](internal/ingestion/task/pipeline_executor.go)
- [internal/ingestion/task/pipeline_executor_test.go](internal/ingestion/task/pipeline_executor_test.go)
- [internal/observability/ingestion_log.go](internal/observability/ingestion_log.go)
- [internal/observability/ingestion_log_endtime_test.go](internal/observability/ingestion_log_endtime_test.go)
- [internal/observability/ingestion_log_fix_test.go](internal/observability/ingestion_log_fix_test.go)
- [internal/observability/ingestion_log_names_test.go](internal/observability/ingestion_log_names_test.go)
- [internal/observability/ingestion_log_tdd_test.go](internal/observability/ingestion_log_tdd_test.go)
- [internal/observability/ingestion_log_test.go](internal/observability/ingestion_log_test.go)
- [internal/permission/database_source_test.go](internal/permission/database_source_test.go)
- [internal/service/dataset/ingestion.go](internal/service/dataset/ingestion.go)
- [internal/service/dataset/ingestion_messages_test.go](internal/service/dataset/ingestion_messages_test.go)
- [internal/service/ingestion_task_emit_names_test.go](internal/service/ingestion_task_emit_names_test.go)
- [internal/service/ingestion_task_service.go](internal/service/ingestion_task_service.go)
- [internal/service/ingestion_task_service_test.go](internal/service/ingestion_task_service_test.go)

</details>



## Purpose and Scope

The Document Processing Pipeline in RAGFlow orchestrates the end-to-end transformation of user-uploaded documents into indexed, semantically rich, and retrievable content. It covers the lifecycle from document upload, parsing of various file formats via `internal/ingestion/component/parser.go` [internal/ingestion/component/parser.go:1-121](), chunking of textual and table data, semantic content enhancement using LLMs (`internal/ingestion/component/vision_enhancement.go`) [internal/ingestion/component/vision_enhancement.go:17-48](), advanced vision-based OCR and layout recognition (`internal/ingestion/component/pdf_vision_dispatch.go`) [internal/ingestion/component/pdf_vision_dispatch.go:1-110](), all the way to indexing and knowledge compilation.

This page serves as a high-level overview of these processing stages and how they integrate with RAGFlow's system architecture. Detailed discussions and implementation specifics are provided in the child pages:

- [Document Parsing Strategies](#6.1) — Parser selection, dispatch, and supported formats (`internal/parser`, `internal/ingestion/component/parser.go`).
- [Chunking Methods](#6.2) — Chunker implementations, delimiters, overlap, and PDF position cropping.
- [Content Enhancement and Embedding](#6.3) — LLM-based extractors, tokenizers, and embedding generation.
- [DeepDoc: OCR, Layout and Table Recognition](#6.4) — ONNX .ort models, PDF layout analysis, OCR detect/recognize, and table recognition (`internal/deepdoc`).
- [Advanced RAG: Agentic Retrieval and Knowledge Graphs](#6.5) — Multi-step question decomposition, graph retrieval, mindmaps, and RAPTOR-style summarization (`internal/agentic_rag`).
- [Data Source Connectors](#6.6) — Connector registry with 30+ sources and the syncer service (`internal/syncer`).
- [Knowledge Compilation and Dataset Artifacts](#6.7) — Structure extraction, wiki/mindmap generation, and compilation templates (`internal/ingestion/knowledge_compile`).
- [Ingestion Pipeline Execution](#6.8) — Ingestion service, task consumption from NATS, pipeline params, component graphs, and indexing (`internal/ingestion/task`, `internal/ingestion/service`).

Sources:
- internal/ingestion/component/parser.go:1-121 [()...]()
- internal/ingestion/component/vision_enhancement.go:17-48 [()...]()
- internal/ingestion/component/pdf_vision_dispatch.go:1-110 [()...]()

---

## Pipeline Architecture Overview

The document processing pipeline is implemented as an asynchronous, multi-stage series of components that collectively convert raw documents into enriched knowledge units. When a document is uploaded, an ingestion task is enqueued via `IngestionTaskService.CreateForDocuments` [internal/service/ingestion_task_service.go:204-210](). Background workers consume tasks, apply format-specific parsers (`internal/ingestion/component/parser.go`) [internal/ingestion/component/parser.go:116-121](), chunk extracted content, optionally perform semantic enhancement via large language models [internal/ingestion/component/vision_enhancement.go:177-191](), and index the resulting data through `PipelineExecutor` [internal/ingestion/task/pipeline_executor.go:150-175]().

This flow is augmented by vision components for scanned or image-based documents that perform OCR and layout recognition via `maybeDispatchPDFVision` [internal/ingestion/component/pdf_vision_dispatch.go:69-110]() and `maybeDispatchImage` [internal/ingestion/component/media_dispatch.go:98-116]().

### Diagram: Document Processing Pipeline Architecture & Code Entity Mapping

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        userUpload["User uploads document"]
        taskQueue["Task Queue NATS JetStream"]
        worker["Ingestion Worker"]
        parser["Parser Selection and Dispatch"]
        chunker["Chunking Components"]
        enhancer["LLM-based Content Enhancement"]
        vision["Vision Processing OCR Layout Table"]
        advancedRAG["Advanced RAG Agentic Retrieval Graphs"]
        connectors["Data Source Connectors"]
        compiler["Knowledge Compilation Dataset Wiki Mindmaps"]
        indexer["Indexing and Storage"]
    end

    subgraph "CodeEntitySpace"
        apiRouter["cmd/ragflow_server.go --ingestor mode"]
        ingestionSvc["internal/ingestion/service/ingestion_service.go"]
        pipelineExecutor["internal/ingestion/task/pipeline_executor.go"]
        parserComp["internal/ingestion/component/parser.go"]
        chunkingComp["internal/ingestion/component/chunker.go"]
        enhancementComp["internal/ingestion/component/embedding.go"]
        visionComp["internal/ingestion/component/pdf_vision_dispatch.go"]
        visionEnhancementComp["internal/ingestion/component/vision_enhancement.go"]
        ragAgentic["internal/agentic_rag"]
        connectorRegistry["internal/syncer/connector.go"]
        knowledgeCompile["internal/ingestion/knowledge_compile"]
        pipelinePkg["internal/ingestion/pipeline/pipeline.go"]
    end

    userUpload --> taskQueue
    taskQueue --> worker
    worker --> ingestionSvc
    ingestionSvc --> pipelineExecutor
    pipelineExecutor --> parserComp
    parserComp --> chunker
    chunker --> enhancementComp
    parserComp --> visionComp
    enhancementComp --> visionEnhancementComp
    visionEnhancementComp --> advancedRAG
    advancedRAG --> compiler
    compiler --> indexer
    connectors --> ingestionSvc

    apiRouter -.-> userUpload
    pipelineExecutor -.-> pipelinePkg
```

Sources:  
- internal/ingestion/component/parser.go:116-121 [()...]()
- internal/ingestion/component/vision_enhancement.go:177-191 [()...]()
- internal/ingestion/component/pdf_vision_dispatch.go:69-110 [()...]()
- internal/ingestion/component/media_dispatch.go:98-116 [()...]()
- internal/service/ingestion_task_service.go:204-210 [()...]()
- internal/ingestion/task/pipeline_executor.go:150-175 [()...]()

---

## Task Lifecycle and Ingestion Execution

Ingestion tasks are generated upon document upload and managed through a lifecycle governed by `IngestionTaskService` (`internal/service/ingestion_task_service.go`) [internal/service/ingestion_task_service.go:123-135](). Tasks transit through statuses such as `CREATED`, `SCHEDULED`, `RUNNING`, and terminal states like `COMPLETED`, `FAILED`, or `STOPPED`.

The ingestion worker (`Ingestor` in `internal/ingestion/service/ingestion_service.go`) [internal/ingestion/service/ingestion_service.go:54-150]() orchestrates task dispatch, concurrency control via `maxConcurrency` [internal/ingestion/service/ingestion_service.go:64](), heartbeat renewal, and cancellation handling. Workers execute ingestion tasks by invoking `PipelineExecutor` (`internal/ingestion/task/pipeline_executor.go`) [internal/ingestion/task/pipeline_executor.go:75-90](), which coordinates parsing, chunking, and index writing.

For details on the task execution graph, progress sinks, and chunk caching, see [Ingestion Pipeline Execution](#6.8).

### Diagram: Ingestion Execution and Task Lifecycle Mapping

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        taskCreate["Create Task for Documents"]
        msgQueue["Message Queue Task Distribution"]
        taskWorker["Worker Task Claim and Heartbeat"]
        execPipeline["Execute Ingestion Canvas Pipeline"]
        sinkProgress["Progress Sink and Document State Update"]
    end

    subgraph "CodeEntitySpace"
        taskSvc["internal/service/ingestion_task_service.go"]
        ingestorSvc["internal/ingestion/service/ingestion_service.go"]
        pipelineExec["internal/ingestion/task/pipeline_executor.go"]
        pipelineLogDao["dao.PipelineOperationLogDAO"]
        docDao["dao.DocumentDAO"]
    end

    taskCreate --> msgQueue
    msgQueue --> taskWorker
    taskWorker --> execPipeline
    execPipeline --> sinkProgress

    taskCreate -.-> taskSvc
    taskWorker -.-> ingestorSvc
    execPipeline -.-> pipelineExec
    sinkProgress -.-> pipelineLogDao
    sinkProgress -.-> docDao
```

Sources:
- internal/service/ingestion_task_service.go:123-135 [()...]()
- internal/ingestion/service/ingestion_service.go:54-150 [()...]()
- internal/ingestion/task/pipeline_executor.go:75-90 [()...]()
- internal/dao/pipeline_operation_log.go:70-75 [()...]()

---

## Document Parsing Strategies (6.1)

RAGFlow selects parsers based on document file suffixes and configured parsing setups via `maybeDispatchPDFVision` [internal/ingestion/component/pdf_vision_dispatch.go:69-110]() and `maybeDispatchImage` [internal/ingestion/component/media_dispatch.go:98-116](). Supported formats include PDF, DOCX, Excel, Markdown, EPUB, HTML, email (EML/MBOX), and images. Parsers emit JSON-formatted items encapsulating document structure and content (`parser.ParseResult`) [internal/ingestion/component/parser.go:93-96]().

For parser selection rules, parameter schemas, and UI integration, see [Document Parsing Strategies](#6.1).

Sources:
- internal/ingestion/component/pdf_vision_dispatch.go:69-110 [()...]()
- internal/ingestion/component/media_dispatch.go:98-116 [()...]()
- internal/ingestion/component/parser.go:93-96 [()...]()

---

## Chunking Methods (6.2)

After parsing, document content is split into chunks suitable for indexing and retrieval. Chunker variants include token-length chunkers, title-based, general text chunking, table chunkers, and domain-specific chunkers tuned for Q&A, spreadsheets, presentations, and academic papers.

For a comprehensive explanation of chunking strategies, schema, and configuration, see [Chunking Methods](#6.2).

Sources:
- internal/ingestion/component/parser.go:116-150 [()...]()

---

## Content Enhancement and Embedding (6.3)

Following chunking, chunks are enhanced semantically by LLM-powered extractors providing keyword extraction, question generation, metadata tags, and other annotations (`internal/ingestion/component/vision_enhancement.go`) [internal/ingestion/component/vision_enhancement.go:17-48](). The tokenizer component enforces token limits suitable for embedding models.

For detailed coverage of extraction models, tokenizer usage, and embedding generation, see [Content Enhancement and Embedding](#6.3).

Sources:
- internal/ingestion/component/vision_enhancement.go:17-48 [()...]()

---

## DeepDoc: OCR, Layout and Table Recognition (6.4)

To support scanned PDFs and images, the DeepDoc backend provides OCR, layout analysis, and table structure recognition through ONNX runtime models via `parser.GetDocAnalyzer()` [internal/ingestion/component/media_dispatch.go:139-143](). It operates either as an embedded local process or via an HTTP remote server (`PDFParser`, `deepdocpdf.MockDocAnalyzer`) [internal/parser/parser/pdf_parser_common.go:57-113]().

For technical details, ONNX model usage, concurrency management, and integration points, see [DeepDoc: OCR, Layout and Table Recognition](#6.4).

Sources:
- internal/ingestion/component/media_dispatch.go:139-143 [()...]()
- internal/parser/parser/pdf_parser_common.go:57-113 [()...]()

---

## Advanced RAG: Agentic Retrieval and Knowledge Graphs (6.5)

RAGFlow extends basic document retrieval with multi-step question decomposition, agentic reasoning modes, retrieval graphs, hierarchical summarization via RAPTOR-style algorithms, and mindmaps (`internal/agentic_rag`).

For agentic retrieval algorithms, knowledge graph support, and summarization techniques, see [Advanced RAG: Agentic Retrieval and Knowledge Graphs](#6.5).

Sources:
- internal/ingestion/component/parser.go:1-50 [()...]()

---

## Data Source Connectors (6.6)

RAGFlow supports direct ingestion from over 30 external data sources such as Confluence, Jira, Google Drive, S3, WebDAV, Outlook, Teams, and Airtable through a modular connector registry. The syncer service manages incremental sync operations and credential refreshes.

For information on supported connectors, API design, and UI, see [Data Source Connectors](#6.6).

Sources:
- internal/ingestion/service/ingestion_service.go:1-30 [()...]()

---

## Knowledge Compilation and Dataset Artifacts (6.7)

Beyond per-document ingestion, RAGFlow supports dataset-level knowledge compilation, aggregating extracted structures into navigable artifacts such as wikis, mindmaps, and clustered document navigation trees using MAP-REDUCE-PLAN-REFINE style merges.

See [Knowledge Compilation and Dataset Artifacts](#6.7) for details on architecture, merge strategies, and artifact types.

Sources:
- internal/ingestion/service/ingestion_service.go:30-45 [()...]()

---

## Ingestion Pipeline Execution (6.8)

The ingestion pipeline executor (`PipelineExecutor` in `internal/ingestion/task/pipeline_executor.go`) [internal/ingestion/task/pipeline_executor.go:75-90]() acts as the runtime engine for executing ingestion tasks. It consumes tasks from NATS JetStream via ingestion workers, loads the configured canvas DSL, and runs the component graph to completion.

For an in-depth technical exploration of the executor lifecycle, state management, and indexing, see [Ingestion Pipeline Execution](#6.8).

Sources:
- internal/ingestion/task/pipeline_executor.go:75-90 [()...]()

---

## Summary

This parent-level overview captures the broad spectrum of document processing functionalities in RAGFlow, from user upload through parsing, chunking, enhancement, vision analysis, advanced retrieval techniques, external data syncing, knowledge compilation, and ingestion pipeline execution. Consult the linked child pages for implementation details.

---

# Page: Document Parsing Strategies

# Document Parsing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/ingestion/component/chunker/image_upload_test.go](internal/ingestion/component/chunker/image_upload_test.go)
- [internal/ingestion/component/chunker/pdfcrop_progress_cgo_test.go](internal/ingestion/component/chunker/pdfcrop_progress_cgo_test.go)
- [internal/ingestion/component/dispatch_model.go](internal/ingestion/component/dispatch_model.go)
- [internal/ingestion/component/dispatch_model_test.go](internal/ingestion/component/dispatch_model_test.go)
- [internal/ingestion/component/media_dispatch.go](internal/ingestion/component/media_dispatch.go)
- [internal/ingestion/component/media_dispatch_test.go](internal/ingestion/component/media_dispatch_test.go)
- [internal/ingestion/component/parser.go](internal/ingestion/component/parser.go)
- [internal/ingestion/component/parser_check_test.go](internal/ingestion/component/parser_check_test.go)
- [internal/ingestion/component/parser_dispatch.go](internal/ingestion/component/parser_dispatch.go)
- [internal/ingestion/component/parser_dispatch_progress_test.go](internal/ingestion/component/parser_dispatch_progress_test.go)
- [internal/ingestion/component/parser_dispatch_test.go](internal/ingestion/component/parser_dispatch_test.go)
- [internal/ingestion/component/parser_test.go](internal/ingestion/component/parser_test.go)
- [internal/ingestion/component/pdf_vision_dispatch.go](internal/ingestion/component/pdf_vision_dispatch.go)
- [internal/ingestion/component/pdf_vision_dispatch_test.go](internal/ingestion/component/pdf_vision_dispatch_test.go)
- [internal/ingestion/component/vision_enhancement.go](internal/ingestion/component/vision_enhancement.go)
- [internal/ingestion/component/vision_enhancement_progress_test.go](internal/ingestion/component/vision_enhancement_progress_test.go)
- [internal/ingestion/component/vision_enhancement_test.go](internal/ingestion/component/vision_enhancement_test.go)
- [internal/ingestion/component/vision_source_admission_test.go](internal/ingestion/component/vision_source_admission_test.go)
- [internal/parser/media/budget.go](internal/parser/media/budget.go)
- [internal/parser/media/budget_test.go](internal/parser/media/budget_test.go)
- [internal/parser/parser/audio_parser.go](internal/parser/parser/audio_parser.go)
- [internal/parser/parser/audio_parser_test.go](internal/parser/parser/audio_parser_test.go)
- [internal/parser/parser/csv_parser.go](internal/parser/parser/csv_parser.go)
- [internal/parser/parser/csv_parser_test.go](internal/parser/parser/csv_parser_test.go)
- [internal/parser/parser/docx_caption_cgo_test.go](internal/parser/parser/docx_caption_cgo_test.go)
- [internal/parser/parser/docx_caption_test.go](internal/parser/parser/docx_caption_test.go)
- [internal/parser/parser/docx_ir.go](internal/parser/parser/docx_ir.go)
- [internal/parser/parser/docx_ir_caption_style_test.go](internal/parser/parser/docx_ir_caption_style_test.go)
- [internal/parser/parser/docx_ir_test.go](internal/parser/parser/docx_ir_test.go)
- [internal/parser/parser/docx_parser.go](internal/parser/parser/docx_parser.go)
- [internal/parser/parser/docx_parser_test.go](internal/parser/parser/docx_parser_test.go)
- [internal/parser/parser/email_parser.go](internal/parser/parser/email_parser.go)
- [internal/parser/parser/email_parser_test.go](internal/parser/parser/email_parser_test.go)
- [internal/parser/parser/fetch_image.go](internal/parser/parser/fetch_image.go)
- [internal/parser/parser/html_charset_test.go](internal/parser/parser/html_charset_test.go)
- [internal/parser/parser/html_media_test.go](internal/parser/parser/html_media_test.go)
- [internal/parser/parser/html_parser.go](internal/parser/parser/html_parser.go)
- [internal/parser/parser/html_parser_test.go](internal/parser/parser/html_parser_test.go)
- [internal/parser/parser/html_remote_media_test.go](internal/parser/parser/html_remote_media_test.go)
- [internal/parser/parser/json_parser.go](internal/parser/parser/json_parser.go)
- [internal/parser/parser/json_parser_test.go](internal/parser/parser/json_parser_test.go)
- [internal/parser/parser/markdown_media_test.go](internal/parser/parser/markdown_media_test.go)
- [internal/parser/parser/markdown_parser.go](internal/parser/parser/markdown_parser.go)
- [internal/parser/parser/markdown_parser_test.go](internal/parser/parser/markdown_parser_test.go)
- [internal/parser/parser/office_table_render.go](internal/parser/parser/office_table_render.go)
- [internal/parser/parser/office_table_render_test.go](internal/parser/parser/office_table_render_test.go)
- [internal/parser/parser/parse_result.go](internal/parser/parser/parse_result.go)
- [internal/parser/parser/parse_result_test.go](internal/parser/parser/parse_result_test.go)
- [internal/parser/parser/parse_with_result_test.go](internal/parser/parser/parse_with_result_test.go)
- [internal/parser/parser/parser_type.go](internal/parser/parser/parser_type.go)
- [internal/parser/parser/pdf_parser_common.go](internal/parser/parser/pdf_parser_common.go)
- [internal/parser/parser/pdf_parser_common_test.go](internal/parser/parser/pdf_parser_common_test.go)
- [internal/parser/parser/pdf_postprocess.go](internal/parser/parser/pdf_postprocess.go)
- [internal/parser/parser/pdf_postprocess_test.go](internal/parser/parser/pdf_postprocess_test.go)
- [internal/parser/parser/pdf_result.go](internal/parser/parser/pdf_result.go)
- [internal/parser/parser/pdf_result_normalize_markdown_test.go](internal/parser/parser/pdf_result_normalize_markdown_test.go)
- [internal/parser/parser/pdf_result_test.go](internal/parser/parser/pdf_result_test.go)
- [internal/parser/parser/picture_parser.go](internal/parser/parser/picture_parser.go)
- [internal/parser/parser/picture_parser_test.go](internal/parser/parser/picture_parser_test.go)
- [internal/parser/parser/table_regression_test.go](internal/parser/parser/table_regression_test.go)
- [internal/parser/parser/table_structure_test.go](internal/parser/parser/table_structure_test.go)
- [internal/parser/parser/text_parser.go](internal/parser/parser/text_parser.go)
- [internal/parser/parser/xls_parser.go](internal/parser/parser/xls_parser.go)
- [internal/parser/parser/xls_parser_test.go](internal/parser/parser/xls_parser_test.go)
- [internal/parser/parser/xlsx_parse_method_test.go](internal/parser/parser/xlsx_parse_method_test.go)
- [internal/parser/parser/xlsx_parser.go](internal/parser/parser/xlsx_parser.go)
- [internal/service/model_factory.go](internal/service/model_factory.go)
- [internal/service/model_stored_provider_name_test.go](internal/service/model_stored_provider_name_test.go)
- [web/src/components/layout-recognize-form-field.test.tsx](web/src/components/layout-recognize-form-field.test.tsx)
- [web/src/components/layout-recognize-form-field.tsx](web/src/components/layout-recognize-form-field.tsx)
- [web/src/components/model-tree-select.tsx](web/src/components/model-tree-select.tsx)
- [web/src/components/tree-select.tsx](web/src/components/tree-select.tsx)
- [web/src/pages/agent/form/parser-form/image-form-fields.test.tsx](web/src/pages/agent/form/parser-form/image-form-fields.test.tsx)
- [web/src/pages/agent/form/parser-form/image-form-fields.tsx](web/src/pages/agent/form/parser-form/image-form-fields.tsx)

</details>



## Purpose and Scope

This wiki page provides a detailed technical overview of the document parsing strategies implemented in the RAGFlow Go backend and React frontend. It covers parser selection and dispatch mechanics within `internal/ingestion/component/parser.go` [internal/ingestion/component/parser.go:1-76]() and `internal/ingestion/component/parser_dispatch.go` [internal/ingestion/component/parser_dispatch.go:1-115](), supported file format families (PDF, DOCX, Excel/Spreadsheet, Markdown, EPUB, HTML, Email, and Images) via `internal/parser/` modules [internal/parser/parser/html_parser.go:29-50](), and explains parser parameter forms in the React UI.

---

## 1. Parser Selection and Dispatch in Go Ingestion Component

### ParserComponent Lifecycle and Dispatch

The primary ingestion parser component is `ParserComponent`, implemented in `internal/ingestion/component/parser.go` [internal/ingestion/component/parser.go:112-116](). It implements the ingestion pipeline's component lifecycle contract:

- **Construction (`NewParserComponent`)**: Instantiated with a DSL parameter map, it loads default parser setups and flattens legacy structures (`schema.FlattenLegacyParserSetups`) [internal/ingestion/component/parser.go:147-155](). It normalizes outputs to a single structured JSON payload schema across all file types.
- **Invocation (`Invoke`)**: Extracts the file type and binary payload from execution inputs, calls `dispatchParse()`, and structures the emitted parser items [internal/ingestion/component/parser_dispatch.go:77-112]().
- **Fallback Behavior**: For unported or unknown file families, it falls back to a raw text-page reader that segments bytes on ASCII form-feed characters (`\f`) [internal/ingestion/component/parser.go:53-60]().

Diagram 1 bridges the natural language concept of parser dispatch to concrete code entities in `parser.go` and `parser_dispatch.go`.

```mermaid
graph TD
    ParserInvoke["ParserComponent.Invoke()"] --> FileTypeFunc["fileTypeFromInputs()"]
    FileTypeFunc --> FileTypeMatch{"utility.FileType Match"}
    FileTypeMatch -->|FileTypePDF| PDFVision["maybeDispatchPDFVision()"]
    FileTypeMatch -->|FileTypeXLSX/CSV| SpreadsheetParser["XLSXParser / XLSParser / CSVParser"]
    FileTypeMatch -->|FileTypeEmail| EmailParser["EmailParser.ParseWithResult()"]
    FileTypeMatch -->|FileTypeMarkdown| MarkdownParser["MarkdownParser.ParseWithResult()"]
    FileTypeMatch -->|OTHER / Unported| RawFallback["Raw Text Page Fallback"]
    PDFVision --> ParseResultNorm["parser.ParseResult"]
    SpreadsheetParser --> ParseResultNorm
    EmailParser --> ParseResultNorm
    MarkdownParser --> ParseResultNorm
    RawFallback --> ParseResultNorm
```

Sources: 
- [internal/ingestion/component/parser.go:97-173]()
- [internal/ingestion/component/parser_dispatch.go:64-115]()

---

## 2. Supported Document Formats and Corresponding Parsers

RAGFlow maps input file types to specialized parser instances via `parser.GetParser()` [internal/ingestion/component/parser_dispatch.go:92-95]() and format-specific handlers:

| File Family | Extension | Code Entity / Parser Struct | Core Logic & Features |
| :--- | :--- | :--- | :--- |
| **PDF** | `.pdf` | `parser.PDFParser` [internal/parser/parser/pdf_parser_common.go:57-113]() | DeepDOC, MinerU, PaddleOCR, MonkeyOCRv2, TCADP multi-engine dispatch. |
| **Spreadsheet** | `.xlsx`, `.xls`, `.csv` | `parser.XLSXParser`, `parser.XLSParser`, `parser.CSVParser` | Segmented HTML table rendering, row positioning tuples [internal/parser/parser/office_table_render.go:76-121](). |
| **Email** | `.eml`, `.msg` | `parser.EmailParser` [internal/parser/parser/email_parser.go:44-46]() | Parses RFC 5322 (`.eml`) and OLE2/CFB (`.msg`) via `gomsg.Decode`, extracting fields and re-parsing attachments [internal/parser/parser/email_parser.go:83-134](). |
| **Markdown** | `.md`, `.markdown` | `parser.MarkdownParser` [internal/parser/parser/markdown_parser.go:44-60]() | Converts Markdown headings and blocks to structured `DocItem` arrays without resolving remote URIs [internal/parser/parser/markdown_parser_test.go:16-40](). |
| **Office** | `.docx`, `.doc` | `parser.DOCXParser`, `deepdocoffice.OpenAndExtract` [internal/parser/parser/docx_parser.go:28-39]() | Structured paragraphs, tables, and media extraction using pure-Go IR and native libraries. |
| **HTML/EPUB** | `.html`, `.epub` | `parser.HTMLParser`, `parser.EPUBParser` [internal/parser/parser/html_parser.go:38-42]() | Charset conversion and DOM-to-item normalization [internal/parser/parser/html_parser.go:59-101](). |

Sources:
- [internal/ingestion/component/parser_dispatch.go:44-115]()
- [internal/parser/parser/email_parser.go:42-83]()
- [internal/parser/parser/pdf_parser_common.go:57-113]()
- [internal/parser/parser/html_parser.go:29-101]()
- [internal/parser/parser/markdown_parser.go:44-60]()
- [internal/parser/parser/docx_parser.go:28-39]()

---

## 3. PDF Multi-Engine Vision Dispatch

PDF processing routes through `maybeDispatchPDFVision()` in `internal/ingestion/component/pdf_vision_dispatch.go` [internal/ingestion/component/pdf_vision_dispatch.go:67-108](). It inspects the parser setup's `parse_method` and `layout_recognizer` fields to dispatch specialized OCR and layout models:

- **MonkeyOCRv2**: Dispatched via `dispatchMonkeyOCRv2PDF()` when requested by method or layout UUID lookup (`isMonkeyOCRv2LayoutModelID`) [internal/ingestion/component/pdf_vision_dispatch.go:119-135]().
- **MinerU**: Dispatched via `dispatchMinerUPDF()` for advanced table and figure understanding [internal/ingestion/component/pdf_vision_dispatch.go:141-173]().
- **PaddleOCR**: Dispatched via `dispatchPaddleOCRPdf()` for lightweight layout and text extraction.
- **DeepDOC (Default)**: Uses the native in-process layout analyzer (`pdf.DocAnalyzer`) with `pdf_oxide` [internal/parser/parser/pdf_parser_common.go:57-65](). In-flight progress is reported via page callbacks [internal/ingestion/component/parser_dispatch.go:140-151]().

Diagram 2 maps the PDF vision dispatch router to its underlying backend functions in `pdf_vision_dispatch.go`.

```mermaid
graph LR
    subgraph PDFDispatch["pdf_vision_dispatch.go"]
        MDV["maybeDispatchPDFVision()"] -->|Method: monkeyocrv2| MON["dispatchMonkeyOCRv2PDF()"]
        MDV -->|Method: mineru| MIN["dispatchMinerUPDF()"]
        MDV -->|Method: paddleocr| PAD["dispatchPaddleOCRPdf()"]
        MDV -->|Default / DeepDOC| DEP["PDFParser.ParseWithResult()"]
    end
```

Sources:
- [internal/ingestion/component/pdf_vision_dispatch.go:63-194]()
- [internal/parser/parser/pdf_parser_common.go:57-65]()
- [internal/ingestion/component/parser_dispatch.go:140-151]()

---

## 4. Spreadsheet and Office Table Rendering

Spreadsheet parsers (`XLSXParser`, `XLSParser`, `CSVParser`) convert tabular records into structured HTML representations and row-aligned position metadata without pre-splitting row chunks [internal/parser/parser/office_table_render.go:76-100]().

- Sheet parsing extracts sheet headers and data rows, computing exact coordinate tuples `[sheetIndex, rowStart, rowEnd, colStart, colEnd]` for traceability [internal/parser/parser/office_table_render.go:106-128]().
- Unsupported control characters are scrubbed via helper patterns [internal/parser/parser/office_table_render.go:37-37]().
- BIFF8 binary `.xls` files are opened via `excel.OpenXLS` and translated into standard row records.

Sources:
- [internal/parser/parser/office_table_render.go:30-140]()

---

## 5. Email and Attachment Parsing

`EmailParser` handles RFC 5322 `.eml` and OLE2/CFB `.msg` payloads [internal/parser/parser/email_parser.go:41-45]().

- **Extraction**: `parseEMLWithError()` and `parseMSG()` extract headers (`from`, `to`, `cc`, `bcc`, `date`, `subject`) and body parts (`text_plain`, `text_html`) [internal/parser/parser/email_parser.go:83-116]().
- **Attachment Re-chunking**: `rechunkEmailAttachments()` recursively passes email attachments to the general parser registry, turning binary attachments into searchable text items while discarding raw payloads from the parent JSON record [internal/parser/parser/email_parser.go:123-134]().

Sources:
- [internal/parser/parser/email_parser.go:41-210]()

---

## 6. HTML, EPUB and Markdown Parsing

`HTMLParser`, `EPUBParser` and `MarkdownParser` handle web markup, ebook containers, and plain documentation formats:

- **HTML Parsing**: `HTMLParser.ParseWithResult()` decodes character sets via `decodeHTMLToUTF8()`, strips header/footer elements if `RemoveHeaderFooter` is enabled, and walks DOM blocks via `walkHTMLBlocksWithState()` [internal/parser/parser/html_parser.go:74-114]().
- **Markdown Parsing**: `MarkdownParser` processes structural headers, paragraphs, and list boundaries while preserving item numbers and markdown table cells [internal/parser/parser/markdown_parser.go:98-114]() [internal/parser/parser/markdown_parser_test.go:16-184]().

Sources:
- [internal/parser/parser/html_parser.go:38-142]()
- [internal/parser/parser/markdown_parser.go:89-114]()
- [internal/parser/parser/markdown_parser_test.go:16-184]()

---

## 7. Frontend Parser Configuration Forms

The React frontend under parser form directories provides modular form components for each file format.

- **Form Fields & Widgets**: Specific form widgets (such as PDF options, Excel settings, and VLM toggles) let users configure parameters like `parse_method`, `remove_header_footer`, and vision model selection (`LayoutRecognizeFormField`).
- **Normalization**: Frontend helper functions normalize legacy output formats (e.g. Markdown or HTML) into standard JSON before submission, aligning with backend ingestion requirements.

Sources:
- [internal/ingestion/component/parser.go:1-76]()
- [internal/ingestion/component/parser_dispatch.go:1-115]()

---

# Page: Chunking Methods

# Chunking Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/entity/table.go](internal/entity/table.go)
- [internal/ingestion/component/chunker/a1a2_regression_test.go](internal/ingestion/component/chunker/a1a2_regression_test.go)
- [internal/ingestion/component/chunker/block_kind.go](internal/ingestion/component/chunker/block_kind.go)
- [internal/ingestion/component/chunker/common.go](internal/ingestion/component/chunker/common.go)
- [internal/ingestion/component/chunker/coverage_blind_spots_test.go](internal/ingestion/component/chunker/coverage_blind_spots_test.go)
- [internal/ingestion/component/chunker/crop_title_test.go](internal/ingestion/component/chunker/crop_title_test.go)
- [internal/ingestion/component/chunker/delim_compile_guard_test.go](internal/ingestion/component/chunker/delim_compile_guard_test.go)
- [internal/ingestion/component/chunker/general.go](internal/ingestion/component/chunker/general.go)
- [internal/ingestion/component/chunker/general_block_delimiter_test.go](internal/ingestion/component/chunker/general_block_delimiter_test.go)
- [internal/ingestion/component/chunker/general_context_regression_test.go](internal/ingestion/component/chunker/general_context_regression_test.go)
- [internal/ingestion/component/chunker/general_delimiter_test.go](internal/ingestion/component/chunker/general_delimiter_test.go)
- [internal/ingestion/component/chunker/general_merge_test.go](internal/ingestion/component/chunker/general_merge_test.go)
- [internal/ingestion/component/chunker/general_pdf_continuation.go](internal/ingestion/component/chunker/general_pdf_continuation.go)
- [internal/ingestion/component/chunker/general_pdf_continuation_test.go](internal/ingestion/component/chunker/general_pdf_continuation_test.go)
- [internal/ingestion/component/chunker/general_pdf_source_positions.go](internal/ingestion/component/chunker/general_pdf_source_positions.go)
- [internal/ingestion/component/chunker/general_pdf_source_positions_test.go](internal/ingestion/component/chunker/general_pdf_source_positions_test.go)
- [internal/ingestion/component/chunker/general_positions_slice_test.go](internal/ingestion/component/chunker/general_positions_slice_test.go)
- [internal/ingestion/component/chunker/general_test.go](internal/ingestion/component/chunker/general_test.go)
- [internal/ingestion/component/chunker/group.go](internal/ingestion/component/chunker/group.go)
- [internal/ingestion/component/chunker/hierarchy.go](internal/ingestion/component/chunker/hierarchy.go)
- [internal/ingestion/component/chunker/manual.go](internal/ingestion/component/chunker/manual.go)
- [internal/ingestion/component/chunker/one.go](internal/ingestion/component/chunker/one.go)
- [internal/ingestion/component/chunker/page.go](internal/ingestion/component/chunker/page.go)
- [internal/ingestion/component/chunker/pdfcrop_cgo.go](internal/ingestion/component/chunker/pdfcrop_cgo.go)
- [internal/ingestion/component/chunker/pdfcrop_cgo_test.go](internal/ingestion/component/chunker/pdfcrop_cgo_test.go)
- [internal/ingestion/component/chunker/pdfcrop_concurrency_test.go](internal/ingestion/component/chunker/pdfcrop_concurrency_test.go)
- [internal/ingestion/component/chunker/pdfcrop_pagecache.go](internal/ingestion/component/chunker/pdfcrop_pagecache.go)
- [internal/ingestion/component/chunker/pdfcrop_pagecache_test.go](internal/ingestion/component/chunker/pdfcrop_pagecache_test.go)
- [internal/ingestion/component/chunker/positions_slice.go](internal/ingestion/component/chunker/positions_slice.go)
- [internal/ingestion/component/chunker/positions_slice_test.go](internal/ingestion/component/chunker/positions_slice_test.go)
- [internal/ingestion/component/chunker/register.go](internal/ingestion/component/chunker/register.go)
- [internal/ingestion/component/chunker/table.go](internal/ingestion/component/chunker/table.go)
- [internal/ingestion/component/chunker/table_html_coverage_test.go](internal/ingestion/component/chunker/table_html_coverage_test.go)
- [internal/ingestion/component/chunker/table_html_text_test.go](internal/ingestion/component/chunker/table_html_text_test.go)
- [internal/ingestion/component/chunker/table_split.go](internal/ingestion/component/chunker/table_split.go)
- [internal/ingestion/component/chunker/table_split_test.go](internal/ingestion/component/chunker/table_split_test.go)
- [internal/ingestion/component/chunker/table_struct_test.go](internal/ingestion/component/chunker/table_struct_test.go)
- [internal/ingestion/component/chunker/table_test.go](internal/ingestion/component/chunker/table_test.go)
- [internal/ingestion/component/chunker/title.go](internal/ingestion/component/chunker/title.go)
- [internal/ingestion/component/chunker/title_media_context.go](internal/ingestion/component/chunker/title_media_context.go)
- [internal/ingestion/component/chunker/title_media_context_test.go](internal/ingestion/component/chunker/title_media_context_test.go)
- [internal/ingestion/component/chunker/token.go](internal/ingestion/component/chunker/token.go)
- [internal/ingestion/component/chunker/token_batch1_test.go](internal/ingestion/component/chunker/token_batch1_test.go)
- [internal/ingestion/component/chunker/token_overlap_test.go](internal/ingestion/component/chunker/token_overlap_test.go)
- [internal/ingestion/component/chunker/token_pdfpos_test.go](internal/ingestion/component/chunker/token_pdfpos_test.go)
- [internal/ingestion/component/chunker/token_strict_cap_test.go](internal/ingestion/component/chunker/token_strict_cap_test.go)
- [internal/ingestion/component/chunker/token_test.go](internal/ingestion/component/chunker/token_test.go)
- [internal/ingestion/component/document_storage_test.go](internal/ingestion/component/document_storage_test.go)
- [internal/ingestion/component/mineru_image_budget_test.go](internal/ingestion/component/mineru_image_budget_test.go)
- [internal/ingestion/component/schema/chunker.go](internal/ingestion/component/schema/chunker.go)
- [internal/ingestion/component/schema/parser.go](internal/ingestion/component/schema/parser.go)
- [internal/ingestion/component/schema/schema_test.go](internal/ingestion/component/schema/schema_test.go)
- [internal/parser/tableutil/table_html.go](internal/parser/tableutil/table_html.go)
- [internal/parser/tableutil/table_html_test.go](internal/parser/tableutil/table_html_test.go)

</details>



## Purpose and Scope

This page documents the technical implementation and architecture of chunking strategies in RAGFlow. Chunking segments parsed document content into semantically meaningful units for indexing or retrieval. RAGFlow supports multiple chunking methods specialized for diverse document layouts such as textual articles, academic papers, legal documents, spreadsheets, question-answer pairs, and presentations. Chunking logic exists as native Go ingestion components under `internal/ingestion/component/chunker/`.

For context on document parsing preceding chunking, see [6.1 Document Parsing Strategies](). For embedding generation and content enhancement after chunking, see [6.3 Content Enhancement and Embedding]().

Sources: [internal/ingestion/component/chunker/token.go:1-69](), [internal/ingestion/component/chunker/common.go:1-72]().

---

## Chunking Methods Overview

RAGFlow organizes its chunking modes along distinct implementations, each targeting specific document types or chunking semantics:

| Chunking Mode           | Location / Component                                   | Primary Use Case                 | Key Characteristics                                                                                             |
|------------------------|--------------------------------------------------------|---------------------------------|---------------------------------------------------------------------------------------------------------------|
| **Naive / TokenChunker**| `internal/ingestion/component/chunker/token.go`        | General documents               | Token-aware splitting, delimiter based, handles mixed formats including PDF, DOCX, TXT, Markdown, HTML          |
| **GeneralChunker**      | `internal/ingestion/component/chunker/general.go`      | Format-aware general documents  | Selects format-specific strategy from parser file type (PDF, DOCX, Markdown, Spreadsheet, text)               |
| **Manual**              | `internal/ingestion/component/chunker/manual.go`       | Hierarchical structured docs     | Preserves section hierarchy using bullet and heading detection                                                |
| **Q&A**                 | `internal/ingestion/component/chunker/qa.go`           | Question-Answer pairs             | Regex-based question detection, bounding-box verification, pairs Q&A text                                     |
| **Table**               | `internal/ingestion/component/chunker/table.go`        | Tabular and spreadsheet data      | Row-based chunking, supports multi-level headers, image extraction inside sheets                               |
| **Hierarchy / Group**   | `internal/ingestion/component/chunker/group.go`        | Long-form content / Headings     | Hierarchical grouping and section tree traversal (`GroupTitleChunker`)                                       |
| **Presentation**        | `internal/ingestion/component/chunker/page.go`         | Slide deck / presentation chunking | One chunk per page with visual context preview                                                                |
| **One**                 | `internal/ingestion/component/chunker/one.go`          | Single chunk encompassing entire document | No splitting; aggregates full content                                                                        |

Sources: [internal/ingestion/component/chunker/common.go:34-71](), [internal/ingestion/component/chunker/token.go:1-69](), [internal/ingestion/component/chunker/qa.go:17-48](), [internal/ingestion/component/chunker/general.go:117-122]().

---

## Chunking Architecture and Code Mapping

Chunking uses a component factory dispatch (`newChunkerByName`) implemented in Go in `internal/ingestion/component/chunker/common.go` which maps string names to typed Go `runtime.Component` constructors. These components implement chunking logic under standardized inputs and outputs, enabling pipeline integration.

The ingestion pipeline traverses the document parsing stage, then dispatches to chunking components, which produce a chunk list enriched with metadata, token counts, positions, and optionally cropped preview images.

### Diagram 1: Natural Language Concept to Code Entities (Dispatch & Token Chunker)

```mermaid
graph TB
    subgraph "Natural Language Space"
        ChunkingConcept["Chunking Strategy Dispatch"]
        TokenChunkingConcept["Token-based Chunking"]
        DelimiterConcept["Delimiter compilation"]
    end

    subgraph "Code Entity Space"
        CommonGo["newChunkerByName() internal/ingestion/component/chunker/common.go"]
        TokenChunkerGo["TokenChunkerComponent internal/ingestion/component/chunker/token.go"]
        GeneralChunkerGo["GeneralChunkerComponent internal/ingestion/component/chunker/general.go"]
        DelimFnGo["CompileDelimiterPatternList internal/parser/chunk/delim.go"]
    end

    ChunkingConcept --> CommonGo
    CommonGo --> TokenChunkerGo
    CommonGo --> GeneralChunkerGo
    TokenChunkingConcept --> TokenChunkerGo
    DelimiterConcept --> DelimFnGo
```

Sources: [internal/ingestion/component/chunker/common.go:34-71](), [internal/ingestion/component/chunker/token.go:135-155](), [internal/parser/chunk/delim.go:1-50]().

---

## Naive Chunking and Go TokenChunker Implementation

### Overview

Naive chunking is the default, versatile chunking mode for documents across various formats like PDF, DOCX, TXT, Markdown, and HTML. It is implemented as the `TokenChunkerComponent` in Go, providing concurrency and strict token-budget adherence.

Sources: [internal/ingestion/component/chunker/token.go:71-170]().

### Key Parameters and Configuration

Behavior depends on a parameter set in `tokenChunkerParam`:

- `chunk_token_size`: Target token count per chunk.
- `delimiter_mode`: `"token_size"` for split-then-merge based on token budgets, or `"delimiter"` mode where split segments become independent chunks.
- `delimiters`: Array of regex or backtick-escaped delimiters to split on.
- `overlapped_percent`: Fraction or percentage of tokens to overlap between consecutive chunks for semantic continuity.
- `children_delimiters`: Secondary split delimiters to produce hierarchical or nested chunks.
- `table_context_size`, `image_context_size`: Number of tokens of textual context appended around tables or images within chunks.

These are set and validated in `tokenChunkerParam.Update()` and `TokenChunkerParam.Validate()` [internal/ingestion/component/chunker/token.go:99-158]().

Sources: [internal/ingestion/component/chunker/token.go:99-158]().

### Token-Aware Splitting and Merging

The chunker first splits raw text according to compiled delimiter regexes with the function `splitByDelim()`, which preserves delimiters attached to preceding segments to maintain text integrity [internal/ingestion/component/chunker/common.go:101-158]().

After splitting, segments are merged into chunks respecting token budgets via `mergeByTokenSizeFromJSON()`:

- It employs a hard cap invariant: No chunk exceeds `chunk_token_size` tokens [internal/ingestion/component/chunker/token.go:57-68]().
- Overlapping tokens from the preceding chunk are prepended cleanly to next chunks by `computeOverlapPrefix()`, ensuring no parser tag leakage [internal/ingestion/component/chunker/token_batch1_test.go:52-119]().
- Segments too large individually are further token-split into smaller units to maintain the cap.
- Merging preserves and extends positional metadata such as PDF bounding boxes for later rendering and highlighting [internal/ingestion/component/chunker/token_pdfpos_test.go:35-74]().

Sources: [internal/ingestion/component/chunker/common.go:101-158](), [internal/ingestion/component/chunker/token.go:57-68](), [internal/ingestion/component/chunker/token_batch1_test.go:52-119](), [internal/ingestion/component/chunker/token_pdfpos_test.go:35-74]().

### Invocation and Concurrency

The `TokenChunkerComponent` exposes `Invoke()`:

- Capable of handling raw text or structured JSON input payloads.
- Fans out splitting and merging operations over multiple goroutines for efficient parallel chunking.
- Ensures output chunk order matches input order deterministically.
- Returns outputs including chunk list, error strings, and chunk metadata.

Sources: [internal/ingestion/component/chunker/token.go:71-170](), [internal/ingestion/component/chunker/common.go:101-158]().

---

## General Chunker Strategy Dispatch

The `GeneralChunkerComponent` owns the general ingestion chunking policy and selects its format-specific execution strategy based on the parser's canonical file type (`file_type`) [internal/ingestion/component/chunker/general.go:117-122]().

### Diagram 2: General Chunker File-Type Strategy Dispatch

```mermaid
flowchart TD
    Upstream["Upstream Parser Output"]
    FileType["generalStrategyForFileType(fileType) internal/ingestion/component/chunker/general.go"]
    PDFStrategy["chunkPDF()"]
    DocxStrategy["chunkDOCX()"]
    MdStrategy["chunkMarkdown()"]
    SheetStrategy["chunkSpreadsheet()"]
    GeneralStrategy["chunkGeneral()"]

    Upstream --> FileType
    FileType -->|pdf| PDFStrategy
    FileType -->|docx| DocxStrategy
    FileType -->|md| MdStrategy
    FileType -->|xls, xlsx, csv| SheetStrategy
    FileType -->|default / txt| GeneralStrategy
```

Sources: [internal/ingestion/component/chunker/general.go:143-200]().

---

## Title, Hierarchy, and Group Chunkers

These chunkers segment documents by identifying titles or headings and grouping content hierarchically:

- `GroupTitleChunker`: Aggregates adjacent text records into chunks that span multiple body records while staying inside one heading section. Implements section ID building (`buildSectionIDs`) and group token boundaries (`minGroupTokens`, `maxGroupTokens`) [internal/ingestion/component/chunker/group.go:17-62]().
- `HierarchyTitleChunker`: Builds tree structures over headings for recursive retrieval workflows.

Sources: [internal/ingestion/component/chunker/common.go:34-71](), [internal/ingestion/component/chunker/group.go:17-62]().

---

## Q&A Chunking

Specialized chunking for documents containing question-answer pairs:

- Implemented via `QAChunkerComponent` (`internal/ingestion/component/chunker/qa.go`) [internal/ingestion/component/chunker/qa.go:67-82]().
- Uses regex patterns and prefixes (`Question:` / `Answer:` or Chinese equivalents) to extract and format pairs.
- Generates chunks pairing questions with their respective answers for accurate retrieval.

Sources: [internal/ingestion/component/chunker/qa.go:17-110]().

---

## Table and Spreadsheet Chunking

Focuses on tabular data such as Excel spreadsheets and HTML tables:

- Identifies multi-level headers and merged cells.
- Converts row data and headers to HTML/text table representations for chunk contents via `tableutil` helpers.
- Preserves sheet boundaries, cell structures, and row numbers (`row_start`, `row_end`) as seen in spreadsheet segment tests [internal/ingestion/component/chunker/general_test.go:43-86]().

Sources: [internal/ingestion/component/chunker/common.go:34-71](), [internal/ingestion/component/chunker/general_test.go:43-86]().

---

## Chunk Schema Types and Pre-Index Processing

Chunks conform to schemas defined in Go at `internal/ingestion/component/schema/chunker.go` and are processed for pipeline indexing via `indexdoc` package functions:

- `ChunkDoc` struct models a chunk with fields: `Text string`, `DocType string`, `CKType` (chunk type string), `TKNums` (token count), and position metadata (`PDFPositions`, `Positions`).
- `ProcessChunksForPipeline()` in `internal/ingestion/task/indexdoc/process.go` stamps document identifiers (`doc_id`, `docnm_kwd`), hashes chunk IDs (`common.ChunkID`), cleans up consumed metadata, strips internal pipeline-only fields, and renames `text` to `content_with_weight` [internal/ingestion/task/indexdoc/process.go:56-106]().

Sources: [internal/ingestion/component/schema/chunker.go:1-263](), [internal/ingestion/task/indexdoc/process.go:28-106]().

---

## Delimiters, Overlap, and PDF Position Cropping

- Delimiters are compiled regex patterns (`compileDelimPattern`) defining chunk boundaries [internal/ingestion/component/chunker/common.go:101-103]().
- `"delimiter"` mode: each split segment forms a standalone chunk.
- `"token_size"` mode: split segments are greedily merged respecting token count limits and overlap percentage.
- Overlap prefix is stripped of parser tags/tokens for clean repeated context via `computeOverlapPrefix()` [internal/ingestion/component/chunker/token_batch1_test.go:52-119]().
- **PDF Position Cropping**: Text chunks carrying PDF positions can trigger on-demand preview generation (`cropImageChunks`), cropping the text region into a preview image uploaded to `img_id` [internal/ingestion/component/chunker/token.go:52-56]().

### Diagram 3: Natural Language Concept to Code Entities (Pipeline Processing & Cropping)

```mermaid
graph TB
    subgraph "Natural Language Space"
        PipelineProcessing["Pre-Index Pipeline Processing"]
        TextToContent["Rename Text to Content with Weight"]
        PDFPositionCrop["PDF Position Region Cropping"]
    end

    subgraph "Code Entity Space"
        ProcessChunksGo["ProcessChunksForPipeline() internal/ingestion/task/indexdoc/process.go"]
        RenameTextGo["RenameTextToContentWithWeight() internal/ingestion/task/indexdoc/process.go"]
        CropImageGo["cropImageChunks() internal/ingestion/component/chunker/token.go"]
    end

    PipelineProcessing --> ProcessChunksGo
    TextToContent --> RenameTextGo
    PDFPositionCrop --> CropImageGo
```

Sources: [internal/ingestion/component/chunker/token.go:52-56](), [internal/ingestion/task/indexdoc/process.go:28-37](), [internal/ingestion/task/indexdoc/process.go:56-106]().

---

## Summary Pipeline Diagram

### Diagram 4: End-to-End Chunking and Pipeline Execution

```mermaid
graph TD
    DocParsed["Parsed Document Content Input"]
    ChunkConfig["Chunking Configuration params: delimiters, token size, overlap"]
    ChunkerFactory["newChunkerByName() internal/ingestion/component/chunker/common.go"]
    TokenChunkerInvoke["TokenChunkerComponent.Invoke() internal/ingestion/component/chunker/token.go"]
    SplitMerge["splitByDelim() + mergeByTokenSizeFromJSON()"]
    PipelineProcess["ProcessChunksForPipeline() internal/ingestion/task/indexdoc/process.go"]
    OutputChunks["Output: Enriched Chunk List Ready for Storage"]

    DocParsed --> TokenChunkerInvoke
    ChunkConfig --> TokenChunkerInvoke
    TokenChunkerInvoke --> SplitMerge
    SplitMerge --> PipelineProcess
    PipelineProcess --> OutputChunks
```

Sources: [internal/ingestion/component/chunker/common.go:34-71](), [internal/ingestion/component/chunker/token.go:1-69](), [internal/ingestion/task/indexdoc/process.go:56-106]().

---

## References (Key Files)

- `internal/ingestion/component/chunker/token.go:1-170`
- `internal/ingestion/component/chunker/common.go:34-71`
- `internal/ingestion/component/chunker/general.go:117-200`
- `internal/ingestion/component/chunker/qa.go:17-110`
- `internal/ingestion/component/chunker/group.go:17-62`
- `internal/ingestion/task/indexdoc/process.go:28-106`
- `internal/ingestion/component/schema/chunker.go:1-263`

Sources: All above.

---

# Page: Content Enhancement and Embedding

# Content Enhancement and Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/ingestion/chunkcache/client_test.go](internal/ingestion/chunkcache/client_test.go)
- [internal/ingestion/component/extractor.go](internal/ingestion/component/extractor.go)
- [internal/ingestion/component/extractor_tag.go](internal/ingestion/component/extractor_tag.go)
- [internal/ingestion/component/extractor_tag_test.go](internal/ingestion/component/extractor_tag_test.go)
- [internal/ingestion/component/extractor_test.go](internal/ingestion/component/extractor_test.go)
- [internal/ingestion/component/globals/globals.go](internal/ingestion/component/globals/globals.go)
- [internal/ingestion/component/globals/globals_test.go](internal/ingestion/component/globals/globals_test.go)
- [internal/ingestion/component/schema/extractor.go](internal/ingestion/component/schema/extractor.go)
- [internal/ingestion/component/tokenizer.go](internal/ingestion/component/tokenizer.go)
- [internal/ingestion/component/tokenizer_test.go](internal/ingestion/component/tokenizer_test.go)
- [internal/ingestion/component/tokenizer_unit_test.go](internal/ingestion/component/tokenizer_unit_test.go)
- [internal/rag/prompts/templates.go](internal/rag/prompts/templates.go)
- [internal/rag/prompts/templates_test.go](internal/rag/prompts/templates_test.go)
- [internal/service/document/wiki_refresh.go](internal/service/document/wiki_refresh.go)
- [internal/utility/split.go](internal/utility/split.go)
- [internal/utility/split_test.go](internal/utility/split_test.go)

</details>



## Purpose and Scope

This document details the content enhancement and embedding phase of the RAGFlow document processing pipeline. After documents are parsed and chunked (see `[internal/ingestion/component/extractor.go:17-35]`, `[internal/ingestion/component/tokenizer.go:17-78]`, [6.1]() Document Parsing Strategies, and [6.2]() Chunking Methods), each text chunk undergoes optional LLM-based content enhancement to extract keywords, questions, structured metadata, and descriptive tags. Following enhancement, chunks are tokenized and converted into dense vectors using configured embedding models, which are crucial for efficient retrieval.

The scope covers the core Go-native ingestion pipeline components responsible for these steps: the `ExtractorComponent` for LLM-driven content extraction, and the `TokenizerComponent` for token counting and embedding vector generation. LLM-based extraction uses concurrent, rate-limited invocations and provides rich chunk-level annotations. The embedding system calculates token counts and batches vector encoding calls, respecting provider token limits.

For more advanced enhancement around agentic retrieval and knowledge graphs, see [6.5](), while the retrieval subsystem utilizing these vectors and tokens is described in section [9]().

Sources:
- `[internal/ingestion/component/extractor.go:17-35]()`
- `[internal/ingestion/component/tokenizer.go:17-78]()`

---

## Architecture Overview

The content enhancement and embedding pipeline is organized as a set of modular components working sequentially on chunked document data. It transforms natural language text into enhanced, vector-indexed entries suitable for storage and retrieval.

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Chunks["Parsed Chunks"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        Extractor["ExtractorComponent"]
        Tagger["matchAndTagChunk"]
        Tokenizer["TokenizerComponent"]
        Embedder["Embedder.Encode"]
        WorkerPool["extractorPool"]
    end
    
    subgraph StorageSpace["Doc Store & Entity Space"]
        ImportantKwd["important_kwd"]
        QuestionKwd["question_kwd"]
        MetadataObj["metadata_obj"]
        TagFld["tag_feas"]
        VectorFld["q_N_vec"]
    end
    
    Chunks --> Extractor
    Extractor --> WorkerPool
    WorkerPool --> Keywords["Keyword Extraction"]
    WorkerPool --> Questions["Question Generation"]
    WorkerPool --> Metadata["Metadata Extraction"]
    Extractor --> Tagger
    
    Keywords --> ImportantKwd
    Questions --> QuestionKwd
    Metadata --> MetadataObj
    Tagger --> TagFld
    
    Chunks --> Tokenizer
    Tokenizer --> Embedder
    Embedder --> VectorFld
    
    ImportantKwd --> DocStore["DocStoreConnection"]
    QuestionKwd --> DocStore
    MetadataObj --> DocStore
    TagFld --> DocStore
    VectorFld --> DocStore
```

In summary, the pipeline:
- Performs LLM-based extraction of keywords, questions, and metadata concurrently per chunk under a shared concurrency rate limit.
- Runs a local lexical tag matcher with optional LLM fallback for chunk tags.
- Invokes tokenizers and batch embedding calls for vector representations.
- Outputs annotated chunks with enhanced fields to the document store.

Sources:  
- `[internal/ingestion/component/extractor.go:17-138]()`  
- `[internal/ingestion/component/extractor_tag.go:1-251]()`  
- `[internal/ingestion/component/tokenizer.go:17-166]()`

---

## LLM-Based Enhancement Features

The `ExtractorComponent` implements LLM-based chunk-level content enhancement (`[internal/ingestion/component/extractor.go:17-35]()`). It is provider-agnostic and dispatches calls through the unified LLM model interface in `internal/entity/models`. Concurrency is globally rate-limited by the process-wide `extractorPool` worker pool, defaulting to 10 parallel calls configurable via the environment variable `MAX_CONCURRENT_CHATS` (`[internal/ingestion/component/extractor.go:62-117]()`).  

Each extraction request is timeout-bounded to 180 seconds (`extractorChatTimeout`) to avoid pipeline stalls (`[internal/ingestion/component/extractor.go:75-87]()`).

### 1. Keyword Extraction
- **Purpose:** Identify the most important keywords or phrases in a chunk.
- **Implementation:** Constructs an LLM prompt (`autoKeywordPrompt`) with the dynamic placeholder `{{ topn }}` replaced by the configured number of requested keywords (`[internal/ingestion/component/extractor.go:140-157]()`).
- **Output:** Extracted keywords are stored in fields like `important_kwd` (keywords list) and `important_tks` (tokenized terms) for BM25-style full-text search.

### 2. Question Generation
- **Purpose:** Generate distinct, relevant questions based on chunk content, useful for query enrichment.
- **Implementation:** Uses an analogous LLM prompt (`autoQuestionPrompt`) dynamically configured for the number of questions (`[internal/ingestion/component/extractor.go:173-180]()`).
- **Processing:** Generated question strings are split by newline and tokenized similarly to keywords for consistent storage via utility splitters.
- **Output:** Populates fields `question_kwd` and `question_tks`.

### 3. Metadata Extraction
- **Goal:** Extracts structured metadata fields strictly adhering to a provided schema with exact literal evidence from chunk text.
- **Config:** Configured via `MetadataExtractConfig`, storing definitions in `metadata` and `built_in_metadata` fields (`[internal/ingestion/component/schema/extractor.go:110-118]()`).
- **Filtering:** Downstream retrieval can filter on extracted metadata fields using structured definitions.

### 4. Tagging
The system supports both local and LLM-based content tagging for assigning descriptive labels to chunks (`[internal/ingestion/component/extractor_tag.go:1-251]()`).

- **Local Matching:** The function `matchAndTagChunk` performs fast lookups using an in-memory inverted index built from tag source files. It calculates asymmetric coverage scores and term frequency weighting to identify relevant tags (`[internal/ingestion/component/extractor_tag.go:143-231]()`).
- **LLM Fallback:** When local signal is insufficient for tag assignment, the component may concurrently call an LLM to produce tag relevance scores via a prompt template (`taggerPromptTmpl`), supplying example tags and text context (`[internal/ingestion/component/extractor_tag.go:65-90]()`).
- **Concurrency:** Tagger calls use a separate concurrency bound (`taggerLLMConcurrency`, default 8) with a 60-second timeout (`[internal/ingestion/component/extractor_tag.go:61-63]()`).
- **Filtering:** Tags below configured relevance or coverage thresholds are pruned from final output.

Sources:  
- `[internal/ingestion/component/extractor.go:62-157]()`  
- `[internal/ingestion/component/extractor_tag.go:61-90]()`  
- `[internal/ingestion/component/extractor_tag.go:143-251]()`  
- `[internal/ingestion/component/schema/extractor.go:110-118]()`

---

## Embedding Process and Tokenization

The `TokenizerComponent` handles token counting and vector embedding generation for document chunks and titles (`[internal/ingestion/component/tokenizer.go:17-78]()`).

### Token Counting
- Uses the `internal/tokenizer` package that calls into the native C++ RAGAnalyzer component via `internal/binding` when initialized (`[internal/ingestion/component/tokenizer.go:23-37]()`).
- Produces tokenized fields including:
  - `content_ltks` — main chunk text tokenization for full-text indexing.
  - `content_sm_ltks` — fine-grained variant of content tokens.
  - `title_tks` and `title_sm_tks` — tokenization for document titles.
- Sanitizes keyword tokens to comply with Elasticsearch length limits (max 32766 bytes), truncating tokens at UTF-8 boundaries via `sanitizeKeywordTerm` (`[internal/ingestion/component/tokenizer.go:115-140]()`).

### Embedding Vector Generation
- The embedding model is resolved via an injected `Embedder` interface (`[internal/ingestion/component/tokenizer.go:147-152]()`):
  ```go
  type Embedder interface {
    MaxTokens() int          // maximum tokens accepted by the model
    BatchSize() int          // max batch size per encode call
    Encode(ctx context.Context, texts []string) ([]EmbeddingResult, error)  // batched encoding
  }
  ```
- The component collects all chunk texts and sends batched `Encode` calls to optimize provider API usage (`[internal/ingestion/component/tokenizer.go:56-63]()`).
- Embedding results include vectors and their reported token counts for precise usage tracking (`EmbeddingResult`, `[internal/ingestion/component/tokenizer.go:142-145]()`).

```mermaid
flowchart TB
    subgraph InputSpace["Input Space"]
        DocTitle["Document Title"]
        ChunkText["Chunk Content Text"]
    end
    
    subgraph TokenizerCode["TokenizerComponent Space"]
        Sanitize["sanitizeKeywordTerm"]
        EmbedderInterface["Embedder.Encode"]
    end
    
    subgraph VectorOutput["Vector Storage Space"]
        TitleVec["Title Vector"]
        ContentVec["Content Vectors"]
        FusedVec["q_N_vec"]
    end
    
    DocTitle --> Sanitize
    ChunkText --> Sanitize
    Sanitize --> EmbedderInterface
    EmbedderInterface --> TitleVec
    EmbedderInterface --> ContentVec
    TitleVec --> FusedVec
    ContentVec --> FusedVec
```

Sources:  
- `[internal/ingestion/component/tokenizer.go:17-78]()`  
- `[internal/ingestion/component/tokenizer.go:115-152]()`  

---

## Token Limits and Calibration

Token counting and input size control are critical for robust interactions with embedding and chat providers.

- RAGFlow implements embedding model trimmers via the optional `EmbedderTrimmer` interface (`[internal/ingestion/component/tokenizer.go:157-164]()`):
  ```go
  type EmbedderTrimmer interface {
    Trim(text string) (trimmed string, tokens int)
  }
  ```
- When present, the component uses the embedder's native tokenizer (or calibrated upper bound) for truncation instead of generic counters. This prevents minor tokenizer discrepancies (e.g., between `cl100k_base` and model-specific tokenizers) from triggering provider 400 errors and document drops (`[internal/ingestion/component/tokenizer.go:157-161]()`).

Sources:  
- `[internal/ingestion/component/tokenizer.go:157-164]()`

---

## Vector Field Naming and Storage

Generated embedding vectors are stored dynamically in vector fields named by the embedding dimension:
- Field naming follows the pattern `q_<dim>_vec`, e.g., `q_1536_vec` for 1536-dimensional vectors (`[internal/ingestion/component/tokenizer_test.go:96-104]()`).
- This convention allows the retrieval and search subsystems to dynamically select the correct vector column for indexing and similarity search across supported DocEngines like Elasticsearch, Infinity, OceanBase, and SereneDB.

Sources:  
- `[internal/ingestion/component/tokenizer_test.go:96-104]()`

---

# Page: DeepDoc: OCR, Layout and Table Recognition

# DeepDoc: OCR, Layout and Table Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/models/minicpm_ocr.json](conf/models/minicpm_ocr.json)
- [internal/agent/canvas/terminal_resume_test.go](internal/agent/canvas/terminal_resume_test.go)
- [internal/deepdoc/parser/pdf/builder_iface_test.go](internal/deepdoc/parser/pdf/builder_iface_test.go)
- [internal/deepdoc/parser/pdf/figure_bounds_integration_test.go](internal/deepdoc/parser/pdf/figure_bounds_integration_test.go)
- [internal/deepdoc/parser/pdf/figure_bounds_test.go](internal/deepdoc/parser/pdf/figure_bounds_test.go)
- [internal/deepdoc/parser/pdf/layout/boxes_sections.go](internal/deepdoc/parser/pdf/layout/boxes_sections.go)
- [internal/deepdoc/parser/pdf/layout/combined_column_majority_test.go](internal/deepdoc/parser/pdf/layout/combined_column_majority_test.go)
- [internal/deepdoc/parser/pdf/layout/dedup_test.go](internal/deepdoc/parser/pdf/layout/dedup_test.go)
- [internal/deepdoc/parser/pdf/layout/layout.go](internal/deepdoc/parser/pdf/layout/layout.go)
- [internal/deepdoc/parser/pdf/layout/layout_test.go](internal/deepdoc/parser/pdf/layout/layout_test.go)
- [internal/deepdoc/parser/pdf/layout/toc_header_footer.go](internal/deepdoc/parser/pdf/layout/toc_header_footer.go)
- [internal/deepdoc/parser/pdf/layout/toc_header_footer_test.go](internal/deepdoc/parser/pdf/layout/toc_header_footer_test.go)
- [internal/deepdoc/parser/pdf/match_chars_test.go](internal/deepdoc/parser/pdf/match_chars_test.go)
- [internal/deepdoc/parser/pdf/parity_lock.go](internal/deepdoc/parser/pdf/parity_lock.go)
- [internal/deepdoc/parser/pdf/parity_lock_test.go](internal/deepdoc/parser/pdf/parity_lock_test.go)
- [internal/deepdoc/parser/pdf/parser.go](internal/deepdoc/parser/pdf/parser.go)
- [internal/deepdoc/parser/pdf/parser_ocr.go](internal/deepdoc/parser/pdf/parser_ocr.go)
- [internal/deepdoc/parser/pdf/parser_ocr_test.go](internal/deepdoc/parser/pdf/parser_ocr_test.go)
- [internal/deepdoc/parser/pdf/parser_ocr_warp_test.go](internal/deepdoc/parser/pdf/parser_ocr_warp_test.go)
- [internal/deepdoc/parser/pdf/parser_test.go](internal/deepdoc/parser/pdf/parser_test.go)
- [internal/deepdoc/parser/pdf/pipeline_parity_bond_18688_test.go](internal/deepdoc/parser/pdf/pipeline_parity_bond_18688_test.go)
- [internal/deepdoc/parser/pdf/pipeline_parity_test.go](internal/deepdoc/parser/pdf/pipeline_parity_test.go)
- [internal/deepdoc/parser/pdf/process_one_table_callsite_test.go](internal/deepdoc/parser/pdf/process_one_table_callsite_test.go)
- [internal/deepdoc/parser/pdf/production_smoke_test.go](internal/deepdoc/parser/pdf/production_smoke_test.go)
- [internal/deepdoc/parser/pdf/replay_analyzer_test.go](internal/deepdoc/parser/pdf/replay_analyzer_test.go)
- [internal/deepdoc/parser/pdf/table/builder_finalize_grid_test.go](internal/deepdoc/parser/pdf/table/builder_finalize_grid_test.go)
- [internal/deepdoc/parser/pdf/table/caption_kind_test.go](internal/deepdoc/parser/pdf/table/caption_kind_test.go)
- [internal/deepdoc/parser/pdf/table/deepdoc_table_builder.go](internal/deepdoc/parser/pdf/table/deepdoc_table_builder.go)
- [internal/deepdoc/parser/pdf/table/deepdoc_table_builder_test.go](internal/deepdoc/parser/pdf/table/deepdoc_table_builder_test.go)
- [internal/deepdoc/parser/pdf/table/group_boxes.go](internal/deepdoc/parser/pdf/table/group_boxes.go)
- [internal/deepdoc/parser/pdf/table/group_boxes_test.go](internal/deepdoc/parser/pdf/table/group_boxes_test.go)
- [internal/deepdoc/parser/pdf/table/merge_captions.go](internal/deepdoc/parser/pdf/table/merge_captions.go)
- [internal/deepdoc/parser/pdf/table/merge_captions_caption_test.go](internal/deepdoc/parser/pdf/table/merge_captions_caption_test.go)
- [internal/deepdoc/parser/pdf/table/merge_captions_figure_distance_test.go](internal/deepdoc/parser/pdf/table/merge_captions_figure_distance_test.go)
- [internal/deepdoc/parser/pdf/table/merge_captions_labeled_prose_test.go](internal/deepdoc/parser/pdf/table/merge_captions_labeled_prose_test.go)
- [internal/deepdoc/parser/pdf/table/merge_captions_test.go](internal/deepdoc/parser/pdf/table/merge_captions_test.go)
- [internal/deepdoc/parser/pdf/table/span_row0_cellcount_test.go](internal/deepdoc/parser/pdf/table/span_row0_cellcount_test.go)
- [internal/deepdoc/parser/pdf/table/table_annotate.go](internal/deepdoc/parser/pdf/table/table_annotate.go)
- [internal/deepdoc/parser/pdf/table/table_annotate_parity_test.go](internal/deepdoc/parser/pdf/table/table_annotate_parity_test.go)
- [internal/deepdoc/parser/pdf/table/table_annotate_test.go](internal/deepdoc/parser/pdf/table/table_annotate_test.go)
- [internal/deepdoc/parser/pdf/table/table_cells.go](internal/deepdoc/parser/pdf/table/table_cells.go)
- [internal/deepdoc/parser/pdf/table/table_construct.go](internal/deepdoc/parser/pdf/table/table_construct.go)
- [internal/deepdoc/parser/pdf/table/table_construct_test.go](internal/deepdoc/parser/pdf/table/table_construct_test.go)
- [internal/deepdoc/parser/pdf/table/table_construct_vh_dispatch_test.go](internal/deepdoc/parser/pdf/table/table_construct_vh_dispatch_test.go)
- [internal/deepdoc/parser/pdf/table/table_construct_vh_stub.go](internal/deepdoc/parser/pdf/table/table_construct_vh_stub.go)
- [internal/deepdoc/parser/pdf/table/table_header_divergence_test.go](internal/deepdoc/parser/pdf/table/table_header_divergence_test.go)
- [internal/deepdoc/parser/pdf/table/table_header_parity_test.go](internal/deepdoc/parser/pdf/table/table_header_parity_test.go)
- [internal/deepdoc/parser/pdf/table/table_html.go](internal/deepdoc/parser/pdf/table/table_html.go)
- [internal/deepdoc/parser/pdf/table/table_html_bypage_test.go](internal/deepdoc/parser/pdf/table/table_html_bypage_test.go)
- [internal/deepdoc/parser/pdf/table/table_html_test.go](internal/deepdoc/parser/pdf/table/table_html_test.go)
- [internal/deepdoc/parser/pdf/table/table_layout.go](internal/deepdoc/parser/pdf/table/table_layout.go)
- [internal/deepdoc/parser/pdf/table/table_layout_test.go](internal/deepdoc/parser/pdf/table/table_layout_test.go)
- [internal/deepdoc/parser/pdf/table/table_merge.go](internal/deepdoc/parser/pdf/table/table_merge.go)
- [internal/deepdoc/parser/pdf/table/table_merge_test.go](internal/deepdoc/parser/pdf/table/table_merge_test.go)
- [internal/deepdoc/parser/pdf/table/table_merge_top_table_test.go](internal/deepdoc/parser/pdf/table/table_merge_top_table_test.go)
- [internal/deepdoc/parser/pdf/table/table_orient.go](internal/deepdoc/parser/pdf/table/table_orient.go)
- [internal/deepdoc/parser/pdf/table/table_orient_ocr_mode_test.go](internal/deepdoc/parser/pdf/table/table_orient_ocr_mode_test.go)
- [internal/deepdoc/parser/pdf/table/table_orient_parity_test.go](internal/deepdoc/parser/pdf/table/table_orient_parity_test.go)
- [internal/deepdoc/parser/pdf/table/table_orient_test.go](internal/deepdoc/parser/pdf/table/table_orient_test.go)
- [internal/deepdoc/parser/pdf/table/table_post.go](internal/deepdoc/parser/pdf/table/table_post.go)
- [internal/deepdoc/parser/pdf/table/table_post_test.go](internal/deepdoc/parser/pdf/table/table_post_test.go)
- [internal/deepdoc/parser/pdf/table/table_spans.go](internal/deepdoc/parser/pdf/table/table_spans.go)
- [internal/deepdoc/parser/pdf/table/table_spans_test.go](internal/deepdoc/parser/pdf/table/table_spans_test.go)
- [internal/deepdoc/parser/pdf/table/table_todata.go](internal/deepdoc/parser/pdf/table/table_todata.go)
- [internal/deepdoc/parser/pdf/table/table_todata_test.go](internal/deepdoc/parser/pdf/table/table_todata_test.go)
- [internal/deepdoc/parser/pdf/table/testdata/parity/known_diffs.json](internal/deepdoc/parser/pdf/table/testdata/parity/known_diffs.json)
- [internal/deepdoc/parser/pdf/table_crop_ab_manual_test.go](internal/deepdoc/parser/pdf/table_crop_ab_manual_test.go)
- [internal/deepdoc/parser/pdf/table_extract.go](internal/deepdoc/parser/pdf/table_extract.go)
- [internal/deepdoc/parser/pdf/table_extract_test.go](internal/deepdoc/parser/pdf/table_extract_test.go)
- [internal/deepdoc/parser/pdf/toc_box_removal_test.go](internal/deepdoc/parser/pdf/toc_box_removal_test.go)
- [internal/deepdoc/parser/pdf/tool/py_intermediates.go](internal/deepdoc/parser/pdf/tool/py_intermediates.go)
- [internal/deepdoc/parser/type/types.go](internal/deepdoc/parser/type/types.go)
- [internal/entity/models/mineru.go](internal/entity/models/mineru.go)
- [internal/entity/models/minicpm_ocr.go](internal/entity/models/minicpm_ocr.go)
- [internal/entity/models/minicpm_ocr_test.go](internal/entity/models/minicpm_ocr_test.go)
- [internal/entity/models/paddleocr.go](internal/entity/models/paddleocr.go)
- [internal/entity/models/paddleocr_local.go](internal/entity/models/paddleocr_local.go)
- [internal/entity/models/paddleocr_test.go](internal/entity/models/paddleocr_test.go)
- [internal/ingestion/component/chunker/paddleocr_test.go](internal/ingestion/component/chunker/paddleocr_test.go)
- [internal/ingestion/component/minicpm_ocr_dispatch_test.go](internal/ingestion/component/minicpm_ocr_dispatch_test.go)
- [internal/parser/parser/pdf_parser_paddleocr.go](internal/parser/parser/pdf_parser_paddleocr.go)
- [internal/parser/parser/pdf_parser_paddleocr_cgo_test.go](internal/parser/parser/pdf_parser_paddleocr_cgo_test.go)
- [internal/parser/parser/pdf_parser_paddleocr_nocgo_test.go](internal/parser/parser/pdf_parser_paddleocr_nocgo_test.go)
- [internal/parser/parser/pdf_parser_paddleocr_test.go](internal/parser/parser/pdf_parser_paddleocr_test.go)

</details>



## Purpose and Scope

This page details the in-process DeepDoc backend within RAGFlow, covering the Go-native implementation supporting Optical Character Recognition (OCR), PDF layout analysis, table structure recognition (TSR), cross-page table merging, and the management of concurrency budgets for inference and page processing. The goal is to provide a high-throughput and memory-efficient pipeline for extracting structured content from PDFs, including text, semantic layout blocks, and tables.

RAGFlow's DeepDoc backend replaces legacy Python components by porting core functionality, integrating ONNX Runtime (`.ort`) models for OCR detection and recognition, and implementing layout and table parsing logic in Go. This page explains internal structure, data flow, key functions, and concurrency controls essential for scalable ingestion.

Sources: [internal/deepdoc/parser/pdf/parser.go:21-64](), [internal/deepdoc/parser/pdf/parser_ocr.go:1-181]()

---

## Architecture Overview

### Key Components and Data Flow

- `internal/deepdoc/parser/pdf/parser.go` — Core PDF parser (`pdf.Parser`) orchestrating character extraction (`ExtractChars`), OCR invocation (`processPage`), layout analysis, and eventual assembly of text, tables, and layout regions [internal/deepdoc/parser/pdf/parser.go:21-179]().
- `internal/deepdoc/parser/pdf/parser_ocr.go` — OCR engine support: detection via `inferOCRDetect()` and batched recognition using ONNX Runtime inference sessions; implements image cropping, rotation handling, and text box generation [internal/deepdoc/parser/pdf/parser_ocr.go:30-181]().
- `internal/deepdoc/parser/pdf/layout/layout.go` — Performs layout analysis on extracted text boxes, assigns columns, removes duplicates (`DedupIdenticalText`, `DedupSubstringOverlaps`), and merges text snippets based on spatial heuristics [internal/deepdoc/parser/pdf/layout/layout.go:24-175]().
- `internal/deepdoc/parser/pdf/layout/toc_header_footer.go` — Identifies and removes headers, footers, and table-of-contents (TOC) pages using pattern matching and box-length criteria [internal/deepdoc/parser/pdf/layout/toc_header_footer.go:19-119]().
- `internal/deepdoc/parser/pdf/table/table_construct.go` & `table_post.go` — Table Structure Recognition (TSR) utilities (`ConstructTable`, `constructTableCore`, `StripCaptionFromCells`) for grouping cells, assigning text to grid cells, and constructing HTML tables [internal/deepdoc/parser/pdf/table/table_construct.go:43-109]().

### Diagram: DeepDoc Pipeline Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
  PDFEngine["pdf.PDFEngine"] --> Parser["*pdf.Parser internal/deepdoc/parser/pdf/parser.go"]
  Parser --> OCR["ocrDetectAndRecognize internal/deepdoc/parser/pdf/parser_ocr.go"]
  Parser --> Layout["DedupIdenticalText internal/deepdoc/parser/pdf/layout/layout.go"]
  Parser --> TOC["RemoveHeaderFooterBoxes internal/deepdoc/parser/pdf/layout/toc_header_footer.go"]
  Parser --> TSR["NewDeepDocTableBuilder internal/deepdoc/parser/pdf/table/deepdoc_table_builder.go"]
  OCR --> ONNX["ONNXRuntimeDotOrtModels"]
  Layout --> ParseResult["pdf.ParseResult internal/deepdoc/parser/pdf/type/types.go"]
  TSR --> ParseResult
```

Sources: [internal/deepdoc/parser/pdf/parser.go:21-89](), [internal/deepdoc/parser/pdf/parser_ocr.go:30-181](), [internal/deepdoc/parser/pdf/layout/layout.go:24-124](), [internal/deepdoc/parser/pdf/type/types.go:31-55]()

---

## OCR: Detection and Recognition Pipeline

### OCR Model Invocation and Processing

The OCR system detects text regions and performs recognition on cropped regions using ONNX `.ort` models. The detection model outputs quadrilateral bounding boxes of text regions (`OCRBox`), which are de-skewed via `util.WarpCrop()` and cropped from page images [internal/deepdoc/parser/pdf/parser_ocr.go:78-83](). For tall regions ($height \ge 1.5 \times width$), rotated variants ($0^\circ$, $+90^\circ$, $-90^\circ$) are generated to handle vertical text correctly [internal/deepdoc/parser/pdf/parser_ocr.go:105-115]().

Recognition is performed in batches grouped by aspect ratio to align with the expected input shapes of the ONNX model [internal/deepdoc/parser/pdf/parser_ocr.go:126-137]().

- **Batch limit (`recBatchNum`):** Maximum of 16 crops are recognized in one ONNX run (`recBatchNum = 16`), matching the Python reference implementation for sub-batch shape distribution [internal/deepdoc/parser/pdf/parser_ocr.go:25-25]().
- **Rotation candidates:** The highest confidence score among rotated candidate crops determines the selected text line (`ocrBestScore()`) [internal/deepdoc/parser/pdf/parser_ocr.go:157-165]().
- **Coordinate scaling:** Detection bounding boxes are converted from image pixel coordinates to PDF point coordinates by dividing by the per-page zoom scale (`ocrCoordinateScale()`) [internal/deepdoc/parser/pdf/parser_ocr.go:48-50]().
- **Recovery policy:** OCR detection or recognition failures are recoverable; failed pages fall back to using character-extracted boxes (`charsToBoxes`) without failing the document parse [internal/deepdoc/parser/pdf/parser.go:33-41]().

### Diagram: OCR Processing Sequence

```mermaid
sequenceDiagram
  participant Parser as "*pdf.Parser"
  participant OCRDetector as "ocrDetectAndRecognize internal/deepdoc/parser/pdf/parser_ocr.go"
  participant Warper as "util.WarpCrop internal/deepdoc/parser/pdf/util"
  participant Recognizer as "ocrRecognizeBatchAligned internal/deepdoc/parser/pdf/parser_ocr.go"
  participant ONNX as "ONNXRuntimeDotOrtModels"

  Parser->>OCRDetector: "Invoke page image OCR analysis"
  OCRDetector->>ONNX: "Run detect.onnx model inference"
  ONNX-->>OCRDetector: "Return quadrilateral OCRBox slice"
  OCRDetector->>Warper: "Warp crop and build rotation variants"
  Warper-->>OCRDetector: "Cropped image slices"
  OCRDetector->>Recognizer: "Batch-recognize crops max 16 per batch"
  Recognizer->>ONNX: "Run rec.onnx model inference"
  ONNX-->>Recognizer: "OCRText responses with confidences"
  Recognizer-->>Parser: "Emit parsed pdf.TextBox collection"
```

Sources: [internal/deepdoc/parser/pdf/parser_ocr.go:30-181]()

---

## Layout Analysis and Text Processing

### Layout Recognition and Text Deduplication

Once OCR text boxes are produced, layout analysis structures the document content:

- **Column assignment:** Combines gap heuristics and KMeans clustering to assign text boxes into columns [internal/deepdoc/parser/pdf/layout/layout.go:19-21]().
- **Identical text deduplication (`DedupIdenticalText`):** Collapses OCR boxes that share byte-identical text at disjoint vertical positions on the same page, provided they form a rolling-stride chain of at least `pseudoDupChainMin` (5) boxes [internal/deepdoc/parser/pdf/layout/layout.go:25-43](). Short texts (< 20 runes) or non-OCR boxes are preserved to prevent data loss [internal/deepdoc/parser/pdf/layout/layout.go:53-78]().
- **Substring overlap removal (`DedupSubstringOverlaps`):** Uses an optimized bucket index (`dedupBucket`) grouped by `[page, column]` to drop boxes whose text is a contiguous whitespace-normalized substring of another containing box and whose geometry is fully enclosed within it [internal/deepdoc/parser/pdf/layout/layout.go:134-175]().
- **Header, footer, and TOC filtering (`toc_header_footer.go`):** Scans pages for repeated running headers/footers and isolates Table of Contents (TOC) pages based on leader-dot patterns (`tocEntryRunPattern`), chapter markers (`chapterEntryPattern`), and minimum entry counts (`tocMinEntries`) [internal/deepdoc/parser/pdf/layout/toc_header_footer.go:73-109]().

Sources: [internal/deepdoc/parser/pdf/layout/layout.go:24-175](), [internal/deepdoc/parser/pdf/layout/toc_header_footer.go:19-119]()

---

## Table Structure Recognition (TSR) and Cross-Page Merging

### Cell Grouping and Text Assignment

Table parsing extracts grid structures and maps text into cells:

- **Row grouping & sorting:** TSR cells are grouped into rows by vertical proximity and sorted left-to-right via `GroupTSRCellsToRows` and `constructTableCore` [internal/deepdoc/parser/pdf/table/table_construct.go:63-109]().
- **Cell text assignment:** OCR text boxes are mapped to rows via vertical-overlap ratios, then assigned to the tightest horizontal column fit [internal/deepdoc/parser/pdf/table/table_construct.go:125-161]().
- **Cross-page table merging:** Tables split across consecutive pages are merged via `MergeTablesAcrossPages` when their horizontal bounding boxes overlap and their vertical gap distance is within limits.

Sources: [internal/deepdoc/parser/pdf/table/table_construct.go:63-161](), [internal/deepdoc/parser/pdf/table/table_merge.go:19-122]()

---

## Concurrency and Resource Management

### Inference Budget and Page-Level Parallelism

To prevent CPU and memory exhaustion during ONNX inference and heavy PDF rasterization, DeepDoc uses explicit concurrency limits:

- **Inference Concurrency:** Configured via CLI flags, environment variables, or configuration files. Each ONNX Runtime session enforces thread budgets synchronized globally [internal/deepdoc/parser/pdf/parser.go:21-64]().
- **Page Parallelism:** Managed via worker pools (`processAllPagesParallel`) to process multiple PDF pages concurrently, decoupling page rendering overhead from model inference limits [internal/deepdoc/parser/pdf/parser.go:28-59]().

Sources: [internal/deepdoc/parser/pdf/parser.go:21-64]()

---

## Appendix: Key Code Entities Mapping

### Diagram: Code Entity Reference Map

```mermaid
graph LR
  PDFParser["pdf.Parser internal/deepdoc/parser/pdf/parser.go"] --> ParseRaw["ParseRaw internal/deepdoc/parser/pdf/parser.go"]
  ParseRaw --> OCRDetect["ocrDetectAndRecognize internal/deepdoc/parser/pdf/parser_ocr.go"]
  ParseRaw --> LayoutDedup["DedupIdenticalText internal/deepdoc/parser/pdf/layout/layout.go"]
  ParseRaw --> TOCFilter["RemoveHeaderFooterBoxes internal/deepdoc/parser/pdf/layout/toc_header_footer.go"]
  ParseRaw --> TableMerge["MergeTablesAcrossPages internal/deepdoc/parser/pdf/table/table_merge.go"]
```

Sources: [internal/deepdoc/parser/pdf/parser.go:21-89](), [internal/deepdoc/parser/pdf/parser_ocr.go:30-181](), [internal/deepdoc/parser/pdf/layout/layout.go:24-43](), [internal/deepdoc/parser/pdf/layout/toc_header_footer.go:19-25](), [internal/deepdoc/parser/pdf/table/table_merge.go:19-50]()

---

## References

- `internal/deepdoc/parser/pdf/parser.go`
- `internal/deepdoc/parser/pdf/parser_ocr.go`
- `internal/deepdoc/parser/pdf/layout/layout.go`
- `internal/deepdoc/parser/pdf/layout/toc_header_footer.go`
- `internal/deepdoc/parser/pdf/table/table_construct.go`
- `internal/deepdoc/parser/pdf/table/table_merge.go`

Sources: [internal/deepdoc/parser/pdf/parser.go:1-193](), [internal/deepdoc/parser/pdf/parser_ocr.go:1-181](), [internal/deepdoc/parser/pdf/layout/layout.go:1-124](), [internal/deepdoc/parser/pdf/layout/toc_header_footer.go:1-123](), [internal/deepdoc/parser/pdf/table/table_construct.go:1-109](), [internal/deepdoc/parser/pdf/table/table_merge.go:1-150]()

---

# Page: Advanced RAG: Agentic Retrieval and Knowledge Graphs

# Advanced RAG: Agentic Retrieval and Knowledge Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/agentic_rag.yaml](conf/agentic_rag.yaml)
- [internal/agentic_rag/agent.go](internal/agentic_rag/agent.go)
- [internal/agentic_rag/agent_env_timeout_test.go](internal/agentic_rag/agent_env_timeout_test.go)
- [internal/agentic_rag/agentic_rag_test.go](internal/agentic_rag/agentic_rag_test.go)
- [internal/agentic_rag/citation_paradigm_compare_test.go](internal/agentic_rag/citation_paradigm_compare_test.go)
- [internal/agentic_rag/citations.go](internal/agentic_rag/citations.go)
- [internal/agentic_rag/citations_test.go](internal/agentic_rag/citations_test.go)
- [internal/agentic_rag/compiled_knowledge.go](internal/agentic_rag/compiled_knowledge.go)
- [internal/agentic_rag/config.go](internal/agentic_rag/config.go)
- [internal/agentic_rag/config_test.go](internal/agentic_rag/config_test.go)
- [internal/agentic_rag/evidence_registry.go](internal/agentic_rag/evidence_registry.go)
- [internal/agentic_rag/evidence_registry_test.go](internal/agentic_rag/evidence_registry_test.go)
- [internal/agentic_rag/helper.go](internal/agentic_rag/helper.go)
- [internal/agentic_rag/kg_service.go](internal/agentic_rag/kg_service.go)
- [internal/agentic_rag/tool_doc_outline.go](internal/agentic_rag/tool_doc_outline.go)
- [internal/agentic_rag/tool_doc_outline_test.go](internal/agentic_rag/tool_doc_outline_test.go)
- [internal/agentic_rag/tool_graph_explore.go](internal/agentic_rag/tool_graph_explore.go)
- [internal/agentic_rag/tool_graph_explore_test.go](internal/agentic_rag/tool_graph_explore_test.go)
- [internal/agentic_rag/tool_grep_chunks.go](internal/agentic_rag/tool_grep_chunks.go)
- [internal/agentic_rag/tool_list_chunks.go](internal/agentic_rag/tool_list_chunks.go)
- [internal/agentic_rag/tool_navigate_structure.go](internal/agentic_rag/tool_navigate_structure.go)
- [internal/agentic_rag/tool_navigate_structure_test.go](internal/agentic_rag/tool_navigate_structure_test.go)
- [internal/agentic_rag/tool_navigate_tree.go](internal/agentic_rag/tool_navigate_tree.go)
- [internal/agentic_rag/tool_navigate_tree_test.go](internal/agentic_rag/tool_navigate_tree_test.go)
- [internal/agentic_rag/tool_search_bm25_chunks.go](internal/agentic_rag/tool_search_bm25_chunks.go)
- [internal/agentic_rag/tool_search_metadata.go](internal/agentic_rag/tool_search_metadata.go)
- [internal/dao/file_commit.go](internal/dao/file_commit.go)
- [internal/engine/infinity/meta_filter.go](internal/engine/infinity/meta_filter.go)
- [internal/entity/file_commit.go](internal/entity/file_commit.go)
- [internal/handler/dataset_artifact.go](internal/handler/dataset_artifact.go)
- [internal/handler/file_commit.go](internal/handler/file_commit.go)
- [internal/handler/file_commit_test.go](internal/handler/file_commit_test.go)
- [internal/service/agentic_pipeline.go](internal/service/agentic_pipeline.go)
- [internal/service/dataset_artifact_keyword_integration_test.go](internal/service/dataset_artifact_keyword_integration_test.go)
- [internal/service/dataset_artifact_service.go](internal/service/dataset_artifact_service.go)
- [internal/service/dataset_artifact_topic_test.go](internal/service/dataset_artifact_topic_test.go)
- [internal/service/dataset_structure_graph.go](internal/service/dataset_structure_graph.go)
- [internal/service/dataset_structure_graph_test.go](internal/service/dataset_structure_graph_test.go)
- [internal/service/file/file_commit.go](internal/service/file/file_commit.go)
- [internal/service/file/file_commit_authorization_test.go](internal/service/file/file_commit_authorization_test.go)
- [internal/service/file/file_commit_delete_test.go](internal/service/file/file_commit_delete_test.go)
- [internal/service/file/file_commit_page_test.go](internal/service/file/file_commit_page_test.go)
- [web/src/components/structure-graph/adapters.test.ts](web/src/components/structure-graph/adapters.test.ts)
- [web/src/components/structure-graph/adapters.tsx](web/src/components/structure-graph/adapters.tsx)
- [web/src/components/structure-graph/mindmap-g6-graph/index.tsx](web/src/components/structure-graph/mindmap-g6-graph/index.tsx)
- [web/src/components/structure-graph/timeline-x6-graph/hooks/use-x6-graph.ts](web/src/components/structure-graph/timeline-x6-graph/hooks/use-x6-graph.ts)
- [web/src/pages/chunk/representation/hooks/use-graph-entity-search.test.ts](web/src/pages/chunk/representation/hooks/use-graph-entity-search.test.ts)
- [web/src/pages/chunk/representation/hooks/use-graph-entity-search.ts](web/src/pages/chunk/representation/hooks/use-graph-entity-search.ts)
- [web/src/pages/chunk/representation/hooks/use-selected-template.ts](web/src/pages/chunk/representation/hooks/use-selected-template.ts)
- [web/src/pages/dataset/compilation/utils/skill-tree.ts](web/src/pages/dataset/compilation/utils/skill-tree.ts)

</details>



This page provides a technical overview of the advanced Retrieval-Augmented Generation (RAG) capabilities implemented in RAGFlow, focusing on agentic retrieval, multi-step question decomposition, knowledge graphs, graph retrieval, mindmaps, and RAPTOR-style hierarchical summarization. These features are primarily implemented in the Go backend under `internal/agentic_rag`, `internal/service`, and `internal/handler` packages.

---

## 1. Multi-Step Question Decomposition and Agentic Modes

### Overview
Agentic RAG in RAGFlow decomposes complex user queries into sequential reasoning steps using configurable agent templates defined in configuration files and executed via the agent harness. 

- Templates specify identity, temperature, tool lists, and system prompts `[conf/agentic_rag.yaml:1-19]()`.
- The default reasoning agent template (`smart-reasoning`) equips the LLM with pattern matching (`grep_chunks`), lexical recall (`search_bm25_chunks`), semantic bridge recall (`search_semantic_chunks`), and deep reading tools (`list_chunks`) `[internal/service/agentic_pipeline.go:46-74]()`.

### Configuration and Execution
- Agent configurations are loaded and cached with automatic reload on `mtime` changes via `GetConfigFile()` `[internal/agentic_rag/config.go:148-157]()`.
- The per-run parameters such as max iterations (`agenticMaxIterations`) bound the ReAct exploration loop `[internal/agentic_rag/agent.go:127-141]()`.
- The wall-clock budget for a single agentic turn is bounded by `agenticRunTimeout` (15 minutes) `[internal/service/agentic_pipeline.go:37-41]()`.

Sources:  
`[internal/service/agentic_pipeline.go:37-74]`,  
`[internal/agentic_rag/config.go:148-157]`,  
`[internal/agentic_rag/agent.go:127-141]`,  
`[conf/agentic_rag.yaml:1-19]()`

---

## 2. Agentic RAG Harness and Orchestration

### Core Loop and Input Structure
The `Input` struct in `internal/agentic_rag/agent.go` establishes the parameters for a one-shot ReAct conversation turn, accepting a tool-calling chat model (`models.EinoChatModel`), conversation history, tenant and dataset IDs, and toolsets `[internal/agentic_rag/agent.go:43-120]()`.

- The chat pipeline service dispatches execution turns through `agenticRag()` in `internal/service/agentic_pipeline.go`, setting up runtime state, token budgets, and evidence registries `[internal/service/agentic_pipeline.go:75-148]()`.
- Tool registration is managed dynamically through `toolRegistry()`, which maps tool names to factories (e.g., `grep_chunks`, `search_bm25_chunks`, `graph_explore`, `navigate_tree`, `navigate_structure`) `[internal/agentic_rag/config.go:76-107]()`.

Title: "Agentic Execution Architecture"
```mermaid
graph TD
  UserQuery["User Query"] --> ChatPipeline
  ChatPipeline["internal/service/agentic_pipeline.go"] --> AgentRun
  AgentRun["internal/agentic_rag/agent.go"] --> ToolReg
  ToolReg["internal/agentic_rag/config.go"] --> DocStore
  AgentRun --> LLM["models.EinoChatModel"]
  ToolReg -- "Retrieval & Graph Tools" --> DocStore["engine.Get()"]

  subgraph "Natural Language Layer"
    UserQuery
  end

  subgraph "Code Entity Space"
    ChatPipeline
    AgentRun
    ToolReg
    LLM
    DocStore
  end
```

Sources:  
`[internal/agentic_rag/agent.go:43-120]`,  
`[internal/service/agentic_pipeline.go:75-148]`,  
`[internal/agentic_rag/config.go:76-107]()`

---

## 3. Graph Retrieval and Knowledge Graphs

### Entity and Relation Projections
Documents compiled into structural representations are queried using structure graph services (`internal/service/dataset_structure_graph.go`). 

- `projectEntity()` parses row payloads (`content_with_weight`), extracting entity names, types, aliases, descriptions, and source chunk IDs `[internal/service/dataset_structure_graph.go:128-188]()`.
- `projectRelation()` extracts graph relations (`from`, `to`, `type`) with fallback to authoritative keyword columns (`from_entity_kwd`, `to_entity_kwd`) `[internal/service/dataset_structure_graph.go:32-37]()`.

### Graph Exploration and Navigation Tools
- The agent harness registers graph traversal capabilities (`graph_explore`, `navigate_structure`) via `toolRegistry()` to inspect entity neighborhoods and document outlines without scanning raw chunks `[internal/agentic_rag/tool_navigate_structure.go:50-56]()`.
- `navigate_structure` drills into compiled structures (entities, relations, trees) returning an XML `<structure_navigation>` outline containing chunk pointers `[internal/agentic_rag/tool_navigate_structure.go:52-55]()`.

Title: "Graph Retrieval Dataflow"
```mermaid
graph LR
  Query["Agent Tool Call (navigate_structure)"] --> GraphTool
  GraphTool["internal/agentic_rag/tool_navigate_structure.go"] --> DocEngine
  DocEngine["engine.Get()"] --> EntityProj
  EntityProj["internal/service/dataset_structure_graph.go"] --> ResultChunks
  ResultChunks["Structured Graph Nodes & Relations"]

  subgraph "Natural Language Layer"
    Query
  end

  subgraph "Code Entity Space"
    GraphTool
    DocEngine
    EntityProj
    ResultChunks
  end
```

Sources:  
`[internal/service/dataset_structure_graph.go:26-188]`,  
`[internal/agentic_rag/tool_navigate_structure.go:50-56]()`

---

## 4. Mindmap Generation and Structure Artifacts

### Artifact Services
Knowledge compilation artifacts (wiki pages, structural entities, mindmaps, and navigation trees) are managed via `DatasetArtifactService` `[internal/service/dataset_artifact_service.go:50-57]()`.

- `ListWikiPages()` queries compiled wiki page records matching `CompileKwdWikiPage` with sorting and keyword filtering `[internal/service/dataset_artifact_service.go:180-187]()`.
- `DatasetArtifactHandler` exposes REST endpoints (`/api/v1/datasets/:dataset_id/artifacts`) backed by `DatasetArtifactService` and guarded by dataset access controls `[internal/handler/dataset_artifact.go:37-122]()`.

Title: "Artifact Service Pipeline"
```mermaid
graph TB
  API["DatasetArtifactHandler"] --> Svc
  Svc["internal/service/dataset_artifact_service.go"] --> DocStore
  DocStore["engine.Get()"] --> Svc
  Svc --> API
  API --> Frontend["Web Frontend UI"]

  subgraph "Code Entity Space"
    API
    Svc
    DocStore
  end

  subgraph "Presentation Space"
    Frontend
  end
```

Sources:  
`[internal/service/dataset_artifact_service.go:50-187]`,  
`[internal/handler/dataset_artifact.go:37-122]()`

---

## 5. RAPTOR-Style Hierarchical Summarization and Injected Knowledge

### Compiled Knowledge Injection
- Verification functions check whether bound datasets contain compiled knowledge artifacts (`compile_kwd`) before injecting specialized navigation and structure tools `[internal/agentic_rag/compiled_knowledge.go:61-92]()`.
- When compiled products are present, tools such as `navigate_tree`, `navigate_structure`, and `graph_explore` are appended to the agent's toolset dynamically `[internal/agentic_rag/compiled_knowledge.go:94-113]()`.
- Hierarchical summarization nodes and claim rows (`entity_type_kwd="claim"`) enable the agent to bypass raw snippet scanning in favor of structured, pre-compiled abstractive summaries `[internal/agentic_rag/compiled_knowledge.go:115-148]()`.

Sources:  
`[internal/agentic_rag/compiled_knowledge.go:61-148]()`

---

## 6. Summary Diagrams: Natural Language to Code Entity Space

### Diagram A: Agentic Execution Space
Title: "Natural Language to Agentic Execution Space"
```mermaid
graph TB
  NL_Query["Complex User Query"] --> CP
  NL_Thinking["Thinking Modes & Budgets"] --> CP
  CP["internal/service/agentic_pipeline.go"] --> AR
  AR["internal/agentic_rag/agent.go"] --> EM
  AR --> TR
  TR["internal/agentic_rag/config.go"]
  EM["models.EinoChatModel"]

  subgraph "Natural Language Layer"
    NL_Query
    NL_Thinking
  end

  subgraph "Code Entity Space"
    CP
    AR
    TR
    EM
  end
```

Sources:  
`[internal/service/agentic_pipeline.go:75-148]`,  
`[internal/agentic_rag/agent.go:43-120]`,  
`[internal/agentic_rag/config.go:76-107]()`

### Diagram B: Knowledge Graph & Artifact Space
Title: "Natural Language to Graph and Artifact Space"
```mermaid
graph TB
  NL_Graph["Entity & Relation Exploration"] --> ENG
  ENG["ragflow/internal/engine"] --> DS
  NL_Mindmap["Mindmap & Wiki Navigation"] --> DAH
  DAH["internal/handler/dataset_artifact.go"] --> DAS
  DAS["internal/service/dataset_artifact_service.go"] --> ENG
  DS["internal/service/dataset_structure_graph.go"]

  subgraph "Natural Language Layer"
    NL_Graph
    NL_Mindmap
  end

  subgraph "Code Entity Space"
    DS
    DAS
    DAH
    ENG
  end
```

Sources:  
`[internal/service/dataset_structure_graph.go:26-188]`,  
`[internal/service/dataset_artifact_service.go:50-187]`,  
`[internal/handler/dataset_artifact.go:37-122]()`

---

## 7. Code Components and Packages

| Component / Package | Description | Notable Files / Types |
| :--- | :--- | :--- |
| **Agentic Harness & Loop** | Manages multi-turn ReAct loops, token budgets, and evidence registries. | `[internal/agentic_rag/agent.go]()`: `Input` |
| **Agentic Pipeline Service** | Orchestrates turn execution, context setup, and stream handling in chat. | `[internal/service/agentic_pipeline.go]`: `agenticRag()` |
| **Tool Registry** | Maps tool identifiers to factories for hybrid search, grep, and graph traversal. | `[internal/agentic_rag/config.go]()`: `toolRegistry()` |
| **Structure Graph Service** | Projects and parses graph entities, aliases, and relations from doc engine rows. | `[internal/service/dataset_structure_graph.go]`: `projectEntity()` |
| **Dataset Artifacts** | Exposes REST APIs and search services for compiled wiki pages and mindmaps. | `[internal/service/dataset_artifact_service.go]()`, `[internal/handler/dataset_artifact.go]()` |

Sources:  
`[internal/agentic_rag/agent.go:1-120]`,  
`[internal/service/agentic_pipeline.go:75-154]`,  
`[internal/agentic_rag/config.go:76-107]`,  
`[internal/service/dataset_structure_graph.go:26-188]`,  
`[internal/service/dataset_artifact_service.go:50-187]`,  
`[internal/handler/dataset_artifact.go:37-122]()`

---

# Page: Data Source Connectors

# Data Source Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/connector.go](internal/dao/connector.go)
- [internal/dao/sync_task.go](internal/dao/sync_task.go)
- [internal/dao/sync_task_test.go](internal/dao/sync_task_test.go)
- [internal/entity/connector.go](internal/entity/connector.go)
- [internal/handler/connector.go](internal/handler/connector.go)
- [internal/handler/connector_test.go](internal/handler/connector_test.go)
- [internal/service/connector.go](internal/service/connector.go)
- [internal/service/connector_freq_test.go](internal/service/connector_freq_test.go)
- [internal/service/connector_logs_test.go](internal/service/connector_logs_test.go)
- [internal/service/connector_syncer_test.go](internal/service/connector_syncer_test.go)
- [internal/service/connector_test_connection_test.go](internal/service/connector_test_connection_test.go)
- [internal/service/dataset/ingestion_summary_test.go](internal/service/dataset/ingestion_summary_test.go)
- [internal/service/sync_task_service.go](internal/service/sync_task_service.go)
- [internal/syncer/connector/airtable.go](internal/syncer/connector/airtable.go)
- [internal/syncer/connector/airtable_test.go](internal/syncer/connector/airtable_test.go)
- [internal/syncer/connector/builtin.go](internal/syncer/connector/builtin.go)
- [internal/syncer/connector/feishu_wiki_test.go](internal/syncer/connector/feishu_wiki_test.go)
- [internal/syncer/connector/outlook.go](internal/syncer/connector/outlook.go)
- [internal/syncer/connector/outlook_test.go](internal/syncer/connector/outlook_test.go)
- [internal/syncer/connector/registry.go](internal/syncer/connector/registry.go)
- [internal/syncer/connector/registry_test.go](internal/syncer/connector/registry_test.go)
- [internal/syncer/connector/teams.go](internal/syncer/connector/teams.go)
- [internal/syncer/connector/teams_test.go](internal/syncer/connector/teams_test.go)
- [internal/syncer/prune_runner.go](internal/syncer/prune_runner.go)
- [internal/syncer/scheduler.go](internal/syncer/scheduler.go)
- [internal/syncer/scheduler_timer_test.go](internal/syncer/scheduler_timer_test.go)
- [internal/syncer/sync_runner.go](internal/syncer/sync_runner.go)
- [internal/syncer/syncer.go](internal/syncer/syncer.go)
- [internal/syncer/syncer_test.go](internal/syncer/syncer_test.go)
- [internal/syncer/task_coordinator.go](internal/syncer/task_coordinator.go)
- [internal/syncer/task_worker.go](internal/syncer/task_worker.go)
- [web/src/components/dynamic-form.tsx](web/src/components/dynamic-form.tsx)
- [web/src/pages/dataset/dataset-overview/overview-table.tsx](web/src/pages/dataset/dataset-overview/overview-table.tsx)
- [web/src/pages/user-setting/data-source/add-datasource-modal.tsx](web/src/pages/user-setting/data-source/add-datasource-modal.tsx)
- [web/src/pages/user-setting/data-source/component/added-source-card.tsx](web/src/pages/user-setting/data-source/component/added-source-card.tsx)
- [web/src/pages/user-setting/data-source/component/box-token-field.tsx](web/src/pages/user-setting/data-source/component/box-token-field.tsx)
- [web/src/pages/user-setting/data-source/component/gmail-token-field.tsx](web/src/pages/user-setting/data-source/component/gmail-token-field.tsx)
- [web/src/pages/user-setting/data-source/component/google-drive-token-field.tsx](web/src/pages/user-setting/data-source/component/google-drive-token-field.tsx)
- [web/src/pages/user-setting/data-source/constant/bitbucket-constant.tsx](web/src/pages/user-setting/data-source/constant/bitbucket-constant.tsx)
- [web/src/pages/user-setting/data-source/constant/confluence-constant.tsx](web/src/pages/user-setting/data-source/constant/confluence-constant.tsx)
- [web/src/pages/user-setting/data-source/constant/index.test.tsx](web/src/pages/user-setting/data-source/constant/index.test.tsx)
- [web/src/pages/user-setting/data-source/constant/index.tsx](web/src/pages/user-setting/data-source/constant/index.tsx)
- [web/src/pages/user-setting/data-source/constant/jira-constant.tsx](web/src/pages/user-setting/data-source/constant/jira-constant.tsx)
- [web/src/pages/user-setting/data-source/constant/s3-constant.tsx](web/src/pages/user-setting/data-source/constant/s3-constant.tsx)
- [web/src/pages/user-setting/data-source/constant/seafile-constant.tsx](web/src/pages/user-setting/data-source/constant/seafile-constant.tsx)
- [web/src/pages/user-setting/data-source/data-source-detail-page/index.tsx](web/src/pages/user-setting/data-source/data-source-detail-page/index.tsx)
- [web/src/pages/user-setting/data-source/hooks.ts](web/src/pages/user-setting/data-source/hooks.ts)
- [web/src/pages/user-setting/data-source/index.tsx](web/src/pages/user-setting/data-source/index.tsx)
- [web/src/services/data-source-service.ts](web/src/services/data-source-service.ts)

</details>



RAGFlow features a Go-native external data source connector subsystem designed to automatically ingest and synchronize documents from over 30 external platforms into internal knowledge bases. This architecture spans a Go-native connector registry, a background `Syncer` orchestration service, RESTful connector APIs, and a dynamic React-based configuration UI.

---

## 1. Supported Sources and Enumeration

RAGFlow supports 30+ external data sources across storage, collaboration, communication, development, database, and web categories. These sources are identified across the frontend and backend by the `DataSourceKey` enumeration [web/src/pages/user-setting/data-source/constant/index.tsx:40-81]().

| Category          | Supported Sources (`DataSourceKey`) |
|-------------------|-----------------------------------|
| Storage           | S3, Google Cloud Storage, Oracle Storage (`OCI_STORAGE`), R2, Dropbox, Box, Seafile, WebDAV, OneDrive, Azure Blob |
| Collaboration     | Notion, Confluence, Jira, Airtable, Asana, Zendesk, Moodle, SharePoint, Salesforce |
| Communication     | Slack, Discord, Gmail, IMAP, Outlook, Teams |
| Development       | GitHub, GitLab, Bitbucket, Azure DevOps, Xquik |
| Databases         | MySQL, PostgreSQL, BigQuery, DingTalk AI Table |
| Web               | RSS, REST API, Sitemap            |

Each source defines specific field constraints and default configuration values used by the frontend dynamic form generator [web/src/pages/user-setting/data-source/constant/index.tsx:216-237](). Furthermore, capability flags like `syncDeletedFiles` are selectively enabled per source via `DataSourceFeatureVisibilityMap` [web/src/pages/user-setting/data-source/constant/index.tsx:89-203]().

Sources:
[web/src/pages/user-setting/data-source/constant/index.tsx:40-237]()

---

## 2. Go-Native Connector Registry and Built-ins

The backend connector registry (`internal/syncer/connector/registry.go`) manages factory functions for instantiating source adapters. All built-in connectors are registered during server bootstrap via `RegisterBuiltIns` [internal/syncer/connector/builtin.go:29-72]().

Diagram: Natural Language Space to Code Entity Space mapping for connector initialization.
```mermaid
graph TD
    subgraph "Natural Language Space"
        ConfluenceSource["Confluence Source"]
        S3Source["S3 / S3-Compatible Source"]
        GitHubSource["GitHub Source"]
        MySQLSource["MySQL Database Source"]
    end

    subgraph "Code Entity Space"
        RegisterBuiltIns["connector.RegisterBuiltIns (builtin.go:29)"]
        NewConfluence["connector.NewConfluenceConnector (builtin.go:30)"]
        NewS3["connector.newS3SourceConnector (builtin.go:77)"]
        NewGitHub["connector.NewGitHubConnector (builtin.go:40)"]
        NewMySQL["connector.NewMySQLConnector (builtin.go:62)"]
    end

    ConfluenceSource --> RegisterBuiltIns
    S3Source --> RegisterBuiltIns
    GitHubSource --> RegisterBuiltIns
    MySQLSource --> RegisterBuiltIns

    RegisterBuiltIns --> NewConfluence
    RegisterBuiltIns --> NewS3
    RegisterBuiltIns --> NewGitHub
    RegisterBuiltIns --> NewMySQL
```
Sources:
[internal/syncer/connector/builtin.go:29-73]()

The registry supports dual factory registration:
1. **Runtime Task Factory**: Instantiates connectors with full `dao.SyncTaskContext` payloads during active synchronization jobs [internal/syncer/connector/builtin.go:88-97](). Credentials are automatically decrypted prior to factory invocation [internal/syncer/connector/builtin.go:92-96]().
2. **Config Factory**: Instantiates connectors from raw configuration maps for validation and test-connection endpoints [internal/syncer/connector/builtin.go:85-87]().

Sources:
[internal/syncer/connector/builtin.go:75-98]()

---

## 3. Connector APIs and Service Layer

The connector subsystem exposes RESTful endpoints via `ConnectorHandler` (`internal/handler/connector.go`), backed by `ConnectorService` (`internal/service/connector.go`) and data access objects (`internal/dao/connector.go`).

Diagram: Natural Language Space to Code Entity Space mapping for connector API requests and dataset linking.
```mermaid
graph TD
    subgraph "Natural Language Space"
        APIList["List / Get / Update Connector API Calls"]
        DatasetLink["Dataset Knowledge Base Connector Link"]
    end

    subgraph "Code Entity Space"
        Handler["handler.ConnectorHandler (connector.go:56)"]
        ListRoute["ListConnectors (connector.go:79)"]
        GetRoute["GetConnector (connector.go:133)"]
        Service["service.ConnectorService (connector.go:95)"]
        DAO["dao.ConnectorDAO (connector.go:31)"]
        LinkTx["LinkDatasetConnectorsTx (connector.go:123)"]
    end

    APIList --> Handler
    Handler --> ListRoute
    Handler --> GetRoute
    ListRoute --> Service
    GetRoute --> Service
    Service --> DAO
    DatasetLink --> LinkTx
```
Sources:
[internal/handler/connector.go:56-116](), [internal/service/connector.go:95-140](), [internal/dao/connector.go:31-124]()

- **`ConnectorService`**: Coordinates CRUD operations (`CreateConnectorRequest`, `UpdateConnectorRequest`), tenant-scoped ownership verification, knowledge base linking (`connector2kb`), and OAuth authorization flows (e.g., Google and Box web OAuth flows) [internal/service/connector.go:95-190]().
- **`ConnectorDAO`**: Manages GORM interactions with the `connector`, `connector2kb`, and `sync_logs` tables, handling transaction safety and automated task scheduling when connectors link to knowledge bases [internal/dao/connector.go:31-197]().
- **`ConnectorHandler`**: Translates HTTP requests and maps sentinel service errors (e.g., `ErrConnectorNotFound`, `ErrConnectorIDRequired`, `ErrConnectorTestUnsupported`) to standard HTTP and application response codes [internal/handler/connector.go:56-116]().

Sources:
[internal/handler/connector.go:56-116](), [internal/service/connector.go:95-190](), [internal/dao/connector.go:31-197]()

---

## 4. Syncer Service, Scheduler, and Background Execution

Asynchronous synchronization is managed by the Go-native `Syncer` service, which coordinates task distribution, scheduling, and execution workers interacting with sync log models (`entity.SyncLogs`) [internal/entity/connector.go:107-138]().

- **Sync Logs and Tracking**: Sync operations record detailed states, error classes, retry counts, and document counts in `sync_logs`. Logs can be queried per connector or per dataset via dedicated DAO methods [internal/dao/connector.go:78-98]().
- **Task Scheduling**: Linking a connector to a knowledge base via `LinkDatasetConnectorsTx` automatically schedules initial sync tasks and, if `sync_deleted_files` is enabled in configuration, file pruning tasks [internal/dao/connector.go:169-181]().

Sources:
[internal/dao/connector.go:78-181](), [internal/entity/connector.go:107-138]()

---

## 5. Frontend Configuration UI and Dynamic Forms

The React frontend provides a comprehensive management interface for configuring data sources, viewing sync logs, and executing test connections [web/src/pages/user-setting/data-source/index.tsx:77-164]().

- **`DataSourceKey`**: Centralized TypeScript enum defining identifiers for all 30+ sources [web/src/pages/user-setting/data-source/constant/index.tsx:40-81]().
- **Dynamic Forms**: The UI utilizes `DynamicForm` and custom field components (`DynamicFormRef`, `FormFieldConfig`) to render source-specific forms driven by Zod validation schemas [web/src/components/dynamic-form.tsx:17-121]().
- **Detail Management & Logs**: `SourceDetailPage` manages individual connector polling configuration (`refresh_freq`, `prune_freq`, `timeout_secs`), status switches, and displays execution logs in `DataSourceLogsTable` [web/src/pages/user-setting/data-source/data-source-detail-page/index.tsx:50-129]().
- **React Hooks**: Hooks such as `useListDataSource`, `useAddDataSource`, `useLogListDataSource`, and `useDeleteDataSource` coordinate TanStack Query server state caching and optimistic mutations [web/src/pages/user-setting/data-source/hooks.ts:56-208]().

Sources:
[web/src/components/dynamic-form.tsx:17-121](), [web/src/pages/user-setting/data-source/index.tsx:77-164](), [web/src/pages/user-setting/data-source/data-source-detail-page/index.tsx:50-129](), [web/src/pages/user-setting/data-source/hooks.ts:56-208]()

---

## 6. Security and Credentials Management

To protect stored credentials (such as API keys, OAuth tokens, and database passwords), the syncer engine enforces transparent encryption/decryption boundaries [internal/syncer/connector/builtin.go:90-96](). Stored configurations use encrypted representations where appropriate, while plaintext submission of sensitive fields in stored configuration parameters is guarded by sentinel checks like `ErrConnectorEncryptedCredentials` in the service layer [internal/service/connector.go:89-90]().

Sources:
[internal/syncer/connector/builtin.go:90-96](), [internal/service/connector.go:89-90]()

---

# Page: Knowledge Compilation and Dataset Artifacts

# Knowledge Compilation and Dataset Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/common/dedup_test.go](internal/common/dedup_test.go)
- [internal/common/idenfication.go](internal/common/idenfication.go)
- [internal/dao/file_commit.go](internal/dao/file_commit.go)
- [internal/engine/infinity/meta_filter.go](internal/engine/infinity/meta_filter.go)
- [internal/entity/file_commit.go](internal/entity/file_commit.go)
- [internal/handler/dataset_artifact.go](internal/handler/dataset_artifact.go)
- [internal/handler/file_commit.go](internal/handler/file_commit.go)
- [internal/handler/file_commit_test.go](internal/handler/file_commit_test.go)
- [internal/ingestion/component/knowledge_compiler/common/common_test.go](internal/ingestion/component/knowledge_compiler/common/common_test.go)
- [internal/ingestion/component/knowledge_compiler/common/deps.go](internal/ingestion/component/knowledge_compiler/common/deps.go)
- [internal/ingestion/component/knowledge_compiler/common/jsonchat.go](internal/ingestion/component/knowledge_compiler/common/jsonchat.go)
- [internal/ingestion/component/knowledge_compiler/common/types.go](internal/ingestion/component/knowledge_compiler/common/types.go)
- [internal/ingestion/component/knowledge_compiler/component.go](internal/ingestion/component/knowledge_compiler/component.go)
- [internal/ingestion/component/knowledge_compiler/component_test.go](internal/ingestion/component/knowledge_compiler/component_test.go)
- [internal/ingestion/component/knowledge_compiler/mindmap/mindmap.go](internal/ingestion/component/knowledge_compiler/mindmap/mindmap.go)
- [internal/ingestion/component/knowledge_compiler/mindmap/mindmap_test.go](internal/ingestion/component/knowledge_compiler/mindmap/mindmap_test.go)
- [internal/ingestion/component/knowledge_compiler/structure/chain_test.go](internal/ingestion/component/knowledge_compiler/structure/chain_test.go)
- [internal/ingestion/component/knowledge_compiler/wiki/page.go](internal/ingestion/component/knowledge_compiler/wiki/page.go)
- [internal/ingestion/component/knowledge_compiler/wiki/wiki.go](internal/ingestion/component/knowledge_compiler/wiki/wiki.go)
- [internal/ingestion/component/knowledge_compiler/wiki/wiki_budget.go](internal/ingestion/component/knowledge_compiler/wiki/wiki_budget.go)
- [internal/ingestion/component/knowledge_compiler/wiki/wiki_budget_test.go](internal/ingestion/component/knowledge_compiler/wiki/wiki_budget_test.go)
- [internal/ingestion/component/knowledge_compiler/wiki/wiki_test.go](internal/ingestion/component/knowledge_compiler/wiki/wiki_test.go)
- [internal/ingestion/component/knowledge_compiler/wiki/wiki_topic_plan.go](internal/ingestion/component/knowledge_compiler/wiki/wiki_topic_plan.go)
- [internal/ingestion/knowledge_compile/consumer.go](internal/ingestion/knowledge_compile/consumer.go)
- [internal/ingestion/knowledge_compile/reader.go](internal/ingestion/knowledge_compile/reader.go)
- [internal/ingestion/knowledge_compile/structure_merge_test.go](internal/ingestion/knowledge_compile/structure_merge_test.go)
- [internal/ingestion/knowledge_compile/wiki_contribution.go](internal/ingestion/knowledge_compile/wiki_contribution.go)
- [internal/ingestion/knowledge_compile/wiki_dirty.go](internal/ingestion/knowledge_compile/wiki_dirty.go)
- [internal/ingestion/knowledge_compile/wiki_graph_test.go](internal/ingestion/knowledge_compile/wiki_graph_test.go)
- [internal/ingestion/knowledge_compile/writer.go](internal/ingestion/knowledge_compile/writer.go)
- [internal/ingestion/knowledge_compile/writer_test.go](internal/ingestion/knowledge_compile/writer_test.go)
- [internal/ingestion/task/knowledge_compiler_wiring.go](internal/ingestion/task/knowledge_compiler_wiring.go)
- [internal/service/dataset_artifact_keyword_integration_test.go](internal/service/dataset_artifact_keyword_integration_test.go)
- [internal/service/dataset_artifact_service.go](internal/service/dataset_artifact_service.go)
- [internal/service/dataset_artifact_topic_test.go](internal/service/dataset_artifact_topic_test.go)
- [internal/service/dataset_structure_graph.go](internal/service/dataset_structure_graph.go)
- [internal/service/dataset_structure_graph_test.go](internal/service/dataset_structure_graph_test.go)
- [internal/service/file/file_commit.go](internal/service/file/file_commit.go)
- [internal/service/file/file_commit_authorization_test.go](internal/service/file/file_commit_authorization_test.go)
- [internal/service/file/file_commit_delete_test.go](internal/service/file/file_commit_delete_test.go)
- [internal/service/file/file_commit_page_test.go](internal/service/file/file_commit_page_test.go)
- [web/src/components/structure-graph/adapters.test.ts](web/src/components/structure-graph/adapters.test.ts)
- [web/src/components/structure-graph/adapters.tsx](web/src/components/structure-graph/adapters.tsx)
- [web/src/components/structure-graph/mindmap-g6-graph/index.tsx](web/src/components/structure-graph/mindmap-g6-graph/index.tsx)
- [web/src/components/structure-graph/timeline-x6-graph/hooks/use-x6-graph.ts](web/src/components/structure-graph/timeline-x6-graph/hooks/use-x6-graph.ts)
- [web/src/pages/chunk/representation/hooks/use-graph-entity-search.test.ts](web/src/pages/chunk/representation/hooks/use-graph-entity-search.test.ts)
- [web/src/pages/chunk/representation/hooks/use-graph-entity-search.ts](web/src/pages/chunk/representation/hooks/use-graph-entity-search.ts)
- [web/src/pages/chunk/representation/hooks/use-selected-template.ts](web/src/pages/chunk/representation/hooks/use-selected-template.ts)
- [web/src/pages/dataset/compilation/utils/skill-tree.ts](web/src/pages/dataset/compilation/utils/skill-tree.ts)

</details>



## Purpose and Scope

This page details the Knowledge Compilation subsystem within RAGFlow, focusing on the post-ingestion processing that extracts structured knowledge from ingested documents and consolidates it into integrated dataset artifacts. It covers structure extraction, wiki/mindmap artifact generation, dataset navigation clustering, compilation templates, compilation APIs, and the compilation UI. The primary Go components reside in `internal/ingestion/knowledge_compile/`, `internal/ingestion/component/knowledge_compiler/`, `internal/handler/dataset_artifact.go`, and service layers in `internal/service/`.

---

## 1. Overview of the Knowledge Compilation Subsystem

The Knowledge Compilation subsystem acts as a post-ingestion dataset-level processor that merges knowledge from document chunks into structured artifacts such as wiki pages, knowledge graphs, structure buckets, and dataset navigation clusters.

### Key Components

| Component | Description | Code Pointer |
|-----------|-------------|--------------|
| **`Consumer`** | Long-running worker that claims ingestion batches, performs incremental merges, and handles rebuilds | [internal/ingestion/knowledge_compile/consumer.go:51-72]() |
| **`Reader` / `Writer`** | Abstractions to read per-document compiled products and write merged dataset-level artifacts | [internal/ingestion/knowledge_compile/writer.go:43-91](), [internal/ingestion/knowledge_compile/reader.go:45-58]() |
| **`KnowledgeCompilerComponent`** | Runtime component dispatches to compilation variants (structure/wiki/tree/mindmap) | [internal/ingestion/component/knowledge_compiler/component.go:56-69]() |
| **`DatasetArtifactService`** | Reads knowledge-compilation artifacts (wiki pages, graphs, structures, navigation, skills) from the document engine | [internal/service/dataset_artifact_service.go:51-57]() |
| **`DatasetArtifactHandler`** | Exposes the knowledge-compilation artifact REST APIs backed by `DatasetArtifactService` | [internal/handler/dataset_artifact.go:37-46]() |

Sources:  
[internal/ingestion/knowledge_compile/consumer.go:51-72]()  
[internal/ingestion/knowledge_compile/writer.go:43-91]()  
[internal/ingestion/knowledge_compile/reader.go:45-58]()  
[internal/ingestion/component/knowledge_compiler/component.go:56-69]()  
[internal/service/dataset_artifact_service.go:51-57]()  
[internal/handler/dataset_artifact.go:37-46]()

---

## 2. Knowledge Compilation Consumer: Architecture and Data Flow

The cornerstone of dataset-level knowledge compilation is the `Consumer` [internal/ingestion/knowledge_compile/consumer.go:51-72](). It is a concurrency-safe worker that claims closed ingestion batches from a MySQL-backed scheduler and merges compiled document products into dataset-level artifacts.

### Consumer Responsibilities

- **Batch Leases**: Claim closed ingestion batches for datasets using MySQL row-based leasing via the scheduler interface [internal/ingestion/knowledge_compile/consumer.go:51-72]().
- **Product Loading**: Load per-document compiled products via the `Reader` interface [internal/ingestion/knowledge_compile/consumer.go:56]().
- **Deduplication**: Deduplicate and merge products using similarity thresholds (`mergeThreshold: 0.85`) [internal/ingestion/knowledge_compile/consumer.go:58-72]().
- **Persistence**: Write merged dataset-level products via the `Writer` interface [internal/ingestion/knowledge_compile/consumer.go:57]().
- **Lease Management**: Manage heartbeats (`heartbeat: 20 * time.Second`) to maintain claim leases and handle crash recovery [internal/ingestion/knowledge_compile/consumer.go:69]().
- **Fail-Fast Wiring Check**: The consumer enforces `errEngineNotConfigured` if assembled without an injected document engine and database via `WithStorage` [internal/ingestion/knowledge_compile/consumer.go:40-66]().

Diagram: Consumer Claim and Processing Flow

```mermaid
flowchart TD
  A["NatsNotificationOrPoll"] --> B["ClaimDatasetBatchViaClaimer"]
  B -->|ClaimSuccess| C["ProcessClaimContext"]
  C --> D["SpawnHeartbeatGoroutine"]
  C --> E["DeduplicateDocumentProducts"]
  E --> F["WriteMergedDatasetLevelProducts"]
  F --> G["AcknowledgeBatchReleaseClaim"]
```

Sources:  
[internal/ingestion/knowledge_compile/consumer.go:40-166]()

---

## 3. Reading and Writing Compiled Products

### Reader and Writer Interfaces

- **`Reader`**: Encapsulates loading document-level compiled products (`LoadDocProducts`) and performing approximate KNN searches for duplicates (`SearchSimilar`) [internal/ingestion/knowledge_compile/reader.go:45-58]().
- **`Writer`**: Manages persistence and cleanup of dataset-level merged products via `engineWriter` [internal/ingestion/knowledge_compile/writer.go:43-91](). Key methods include:
  - `WriteMerged`: Upserts dataset-level merged products (`available_int=1`) [internal/ingestion/knowledge_compile/writer.go:44-45]().
  - `DeleteDocLevelForDocs`: Drops every per-document product of deleted documents [internal/ingestion/knowledge_compile/writer.go:46-50]().
  - `StripMergedSources`: Removes deleted document IDs from `source_doc_ids` array across dataset-level products [internal/ingestion/knowledge_compile/writer.go:51-56]().
  - `ProjectWikiGraph`: Re-materializes the wiki page graph from merged wiki page products [internal/ingestion/knowledge_compile/writer.go:57-63]().

### StructureBucket Data Model

`StructureBucket` aggregates merged structured items [internal/ingestion/knowledge_compile/writer.go:97-120]():

| Field | Description | Code Pointer |
|-------|-------------|--------------|
| `CompileKwd` | Canonical knowledge compilation kind | [internal/ingestion/knowledge_compile/writer.go:108]() |
| `Name` | Entity name | [internal/ingestion/knowledge_compile/writer.go:98]() |
| `Type` | Entity or relation type | [internal/ingestion/knowledge_compile/writer.go:99]() |
| `Description` | Folded textual description | [internal/ingestion/knowledge_compile/writer.go:100]() |
| `SourceDocIDs` | Union of source document IDs | [internal/ingestion/knowledge_compile/writer.go:101]() |
| `SourceChunkIDs` | Union of source chunk IDs | [internal/ingestion/knowledge_compile/writer.go:102]() |
| `Vector` | Aggregate mean embedding vector | [internal/ingestion/knowledge_compile/writer.go:103]() |
| `FromEntity` / `ToEntity` | Relation endpoints | [internal/ingestion/knowledge_compile/writer.go:105-106]() |
| `TemplateID` | Producing compilation template ID | [internal/ingestion/knowledge_compile/writer.go:112]() |

Sources:  
[internal/ingestion/knowledge_compile/reader.go:45-58]()  
[internal/ingestion/knowledge_compile/writer.go:43-120]()

---

## 4. Artifact Generation Variants and KnowledgeCompilerComponent

`KnowledgeCompilerComponent` evaluates parameters and dispatches execution to specific compilation variants (`structure`, `wiki`, `tree`, `mindmap`) based on template configurations [internal/ingestion/component/knowledge_compiler/component.go:56-150]().

- **`NewKnowledgeCompilerComponent`**: Parses DSL parameter maps into a `common.Param` struct [internal/ingestion/component/knowledge_compiler/component.go:63-69]().
- **`Invoke`**: Resolves process globals, template specs, and invokes the underlying variant extraction and reduction logic [internal/ingestion/component/knowledge_compiler/component.go:93-150]().
- **Structure Variant**: Extracts entities and relationships, mapping them to hypergraph representations.
- **Wiki Variant**: Generates hierarchical wiki pages, sections, and cross-references (`wikiPipeline` MAP -> REDUCE -> PLAN -> REFINE stages).
- **Tree/RAPTOR Variant**: Performs recursive summarization and hierarchical tree clustering.
- **Mindmap Variant**: Builds tree outlines and structured mind map nodes.

Sources:  
[internal/ingestion/component/knowledge_compiler/component.go:56-150]()

---

## 5. Dataset Navigation Clustering and Structure Graphs

Implemented in `internal/service/dataset_structure_graph.go` and `DatasetArtifactService`, structure graphs and navigation services project entities and relations into client-consumable structures (`DocumentStructureGraphResponse`) [internal/service/dataset_structure_graph.go:55-59]().

- **Entity & Relation Projections**: `projectEntity` parses `content_with_weight` payloads to extract normalized names, types, aliases, descriptions, and source chunk IDs [internal/service/dataset_structure_graph.go:128-188]().
- **Artifact Service**: `DatasetArtifactService` handles search and retrieval for compiled pages and skills using filters such as `CompileKwdWikiPage` (`wiki_page`) and `CompileKwdSkillAll` (`skill_all`) [internal/service/dataset_artifact_service.go:38-158]().

Sources:  
[internal/service/dataset_structure_graph.go:55-188]()  
[internal/service/dataset_artifact_service.go:38-158]()

---

## 6. Compilation Templates and Composition-Root Wiring

Knowledge compilation is driven by compilation templates that specify the schema for entities and relations [internal/ingestion/task/knowledge_compiler_wiring.go:42-75]().

- **`InitKnowledgeCompilerDeps`**: Binds process-wide database and document engine instances [internal/ingestion/task/knowledge_compiler_wiring.go:66-75]().
- **`compileDirtyWikiDocument`**: Coordinates incremental compilation when underlying source documents change, loading active source chunks and invoking the compiler component iteratively across resolved template IDs [internal/ingestion/task/knowledge_compiler_wiring.go:86-152]().

Sources:  
[internal/ingestion/task/knowledge_compiler_wiring.go:42-152]()

---

## 7. API and Frontend Compilation Views

The backend exposes compiled artifact operations via REST handlers in `internal/handler/dataset_artifact.go` and `internal/handler/file_commit.go`.

- **`DatasetArtifactHandler`**: Provides endpoints for listing artifacts (`ListArtifacts`), editing wiki pages (`UpdateArtifact`), and checking artifact existence (`AnyArtifact`) [internal/handler/dataset_artifact.go:37-191]().
- **`FileCommitHandler` & `FileCommitService`**: Manages wiki page edit audit trails, commit trees, diffs, and version history [internal/handler/file_commit.go:48-53](), [internal/service/file/file_commit.go:46-62]().

Sources:  
[internal/handler/dataset_artifact.go:37-191]()  
[internal/handler/file_commit.go:48-53]()  
[internal/service/file/file_commit.go:46-62]()

---

## 8. Natural Language Space to Code Entity Mapping

### Natural Language Concepts to Code Symbols (Architecture)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_KC["Knowledge Compilation Worker"]
        NL_SE["Structure Extraction Pipeline"]
        NL_NAV["Dataset Navigation Clustering"]
        NL_ART["Artifact Retrieval API"]
    end

    subgraph "CodeEntitySpace"
        GO_CONSUMER["Consumer"]
        GO_WRITER["engineWriter"]
        GO_READER["engineReader"]
        GO_COMP["KnowledgeCompilerComponent"]
        GO_ARTSVC["DatasetArtifactService"]
        GO_ARTHAND["DatasetArtifactHandler"]
    end

    NL_KC --> GO_CONSUMER
    NL_KC --> GO_WRITER
    NL_KC --> GO_READER
    NL_SE --> GO_COMP
    NL_NAV --> GO_ARTSVC
    NL_ART --> GO_ARTHAND
```

Sources:  
[internal/ingestion/knowledge_compile/consumer.go:51-72]()  
[internal/ingestion/knowledge_compile/writer.go:127-135]()  
[internal/ingestion/knowledge_compile/reader.go:45-58]()  
[internal/ingestion/component/knowledge_compiler/component.go:56-69]()  
[internal/service/dataset_artifact_service.go:51-57]()  
[internal/handler/dataset_artifact.go:37-46]()

### Compilation Workflow and Wiring Space

```mermaid
graph TD
    subgraph "TaskOrchestrationSpace"
        TSK_WIRING["InitKnowledgeCompilerDeps"]
        TSK_DIRTY["compileDirtyWikiDocument"]
    end

    subgraph "ExecutionAndStorageSpace"
        ENG_WRITER["WriteMerged"]
        ENG_READER["LoadDocProducts"]
        ART_SVC["DatasetArtifactService"]
        ART_HND["DatasetArtifactHandler"]
    end

    TSK_WIRING --> TSK_DIRTY
    TSK_DIRTY --> ENG_WRITER
    TSK_DIRTY --> ENG_READER
    ENG_WRITER --> ART_SVC
    ART_SVC --> ART_HND
```

Sources:  
[internal/ingestion/task/knowledge_compiler_wiring.go:66-82]()  
[internal/ingestion/knowledge_compile/writer.go:43-65]()  
[internal/ingestion/knowledge_compile/reader.go:45-58]()  
[internal/service/dataset_artifact_service.go:51-57]()  
[internal/handler/dataset_artifact.go:37-46]()

---

# Page: Ingestion Pipeline Execution

# Ingestion Pipeline Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/pipeline_operation_log.go](internal/dao/pipeline_operation_log.go)
- [internal/entity/pipeline.go](internal/entity/pipeline.go)
- [internal/entity/pipeline_process_end_at_removed_test.go](internal/entity/pipeline_process_end_at_removed_test.go)
- [internal/handler/ingestion_messages_test.go](internal/handler/ingestion_messages_test.go)
- [internal/ingestion/pipeline/pipeline_params.go](internal/ingestion/pipeline/pipeline_params.go)
- [internal/ingestion/pipeline/pipeline_params_test.go](internal/ingestion/pipeline/pipeline_params_test.go)
- [internal/ingestion/pipeline/template/ingestion_pipeline_audio.json](internal/ingestion/pipeline/template/ingestion_pipeline_audio.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_book.json](internal/ingestion/pipeline/template/ingestion_pipeline_book.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_email.json](internal/ingestion/pipeline/template/ingestion_pipeline_email.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_general.json](internal/ingestion/pipeline/template/ingestion_pipeline_general.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_laws.json](internal/ingestion/pipeline/template/ingestion_pipeline_laws.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_manual.json](internal/ingestion/pipeline/template/ingestion_pipeline_manual.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_one.json](internal/ingestion/pipeline/template/ingestion_pipeline_one.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_paper.json](internal/ingestion/pipeline/template/ingestion_pipeline_paper.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_picture.json](internal/ingestion/pipeline/template/ingestion_pipeline_picture.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_presentation.json](internal/ingestion/pipeline/template/ingestion_pipeline_presentation.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_qa.json](internal/ingestion/pipeline/template/ingestion_pipeline_qa.json)
- [internal/ingestion/pipeline/template/ingestion_pipeline_table.json](internal/ingestion/pipeline/template/ingestion_pipeline_table.json)
- [internal/ingestion/service/ingestion_service.go](internal/ingestion/service/ingestion_service.go)
- [internal/ingestion/task/pipeline_executor.go](internal/ingestion/task/pipeline_executor.go)
- [internal/ingestion/task/pipeline_executor_defaults_test.go](internal/ingestion/task/pipeline_executor_defaults_test.go)
- [internal/ingestion/task/pipeline_executor_test.go](internal/ingestion/task/pipeline_executor_test.go)
- [internal/observability/ingestion_log.go](internal/observability/ingestion_log.go)
- [internal/observability/ingestion_log_endtime_test.go](internal/observability/ingestion_log_endtime_test.go)
- [internal/observability/ingestion_log_fix_test.go](internal/observability/ingestion_log_fix_test.go)
- [internal/observability/ingestion_log_names_test.go](internal/observability/ingestion_log_names_test.go)
- [internal/observability/ingestion_log_tdd_test.go](internal/observability/ingestion_log_tdd_test.go)
- [internal/observability/ingestion_log_test.go](internal/observability/ingestion_log_test.go)
- [internal/permission/database_source_test.go](internal/permission/database_source_test.go)
- [internal/service/dataset/ingestion.go](internal/service/dataset/ingestion.go)
- [internal/service/dataset/ingestion_messages_test.go](internal/service/dataset/ingestion_messages_test.go)
- [internal/service/ingestion_task_emit_names_test.go](internal/service/ingestion_task_emit_names_test.go)
- [internal/service/ingestion_task_service.go](internal/service/ingestion_task_service.go)
- [internal/service/ingestion_task_service_test.go](internal/service/ingestion_task_service_test.go)
- [web/src/pages/agent/constant/pipeline.tsx](web/src/pages/agent/constant/pipeline.tsx)
- [web/src/pages/agent/form/extractor-form/index.tsx](web/src/pages/agent/form/extractor-form/index.tsx)
- [web/src/pages/agent/form/parser-form/common-form-fields.tsx](web/src/pages/agent/form/parser-form/common-form-fields.tsx)
- [web/src/pages/agent/form/parser-form/index.tsx](web/src/pages/agent/form/parser-form/index.tsx)
- [web/src/pages/agent/form/parser-form/pdf-form-fields.tsx](web/src/pages/agent/form/parser-form/pdf-form-fields.tsx)
- [web/src/pages/agent/form/parser-form/schema.test.ts](web/src/pages/agent/form/parser-form/schema.test.ts)
- [web/src/pages/agent/form/parser-form/schema.ts](web/src/pages/agent/form/parser-form/schema.ts)
- [web/src/pages/agent/form/parser-form/spreadsheet-form-fields.tsx](web/src/pages/agent/form/parser-form/spreadsheet-form-fields.tsx)
- [web/src/pages/agent/form/parser-form/utils.test.ts](web/src/pages/agent/form/parser-form/utils.test.ts)
- [web/src/pages/agent/form/parser-form/utils.ts](web/src/pages/agent/form/parser-form/utils.ts)
- [web/src/pages/agent/form/parser-form/word-form-fields.tsx](web/src/pages/agent/form/parser-form/word-form-fields.tsx)
- [web/src/pages/agent/form/title-chunker-form/hook.ts](web/src/pages/agent/form/title-chunker-form/hook.ts)
- [web/src/pages/agent/form/title-chunker-form/index.tsx](web/src/pages/agent/form/title-chunker-form/index.tsx)
- [web/src/pages/agent/utils.ts](web/src/pages/agent/utils.ts)
- [web/src/utils/__tests__/pipeline-operator.test.ts](web/src/utils/__tests__/pipeline-operator.test.ts)
- [web/src/utils/pipeline-operator.ts](web/src/utils/pipeline-operator.ts)

</details>



## Purpose and Scope

This page documents the technical details of the ingestion pipeline execution subsystem in RAGFlow, implemented in Go under the `internal/ingestion/` and `internal/service/` directories. It explains how ingestion tasks are consumed from the NATS message broker by `Ingestor` [internal/ingestion/service/ingestion_service.go:54-142](), how pipeline parameters and the component canvas graph DSL are loaded, cleaned, and validated via `Pipeline` and helper utilities in `internal/ingestion/pipeline/pipeline_params.go` [internal/ingestion/pipeline/pipeline_params.go:1-183](), how pipeline execution proceeds using `PipelineExecutor` [internal/ingestion/task/pipeline_executor.go:75-87](), and how component lifecycle progress is reported through durable `ProgressSink` implementations [internal/ingestion/pipeline/pipeline.go:100-103]().

Sources:
`internal/ingestion/service/ingestion_service.go:54-142` (),
`internal/ingestion/task/pipeline_executor.go:75-87` (),
`internal/ingestion/pipeline/pipeline_params.go:1-183` (),
`internal/ingestion/pipeline/pipeline.go:39-103` ()

---

## 1. Task Consumption and Worker Pool Architecture

### Overview

Document ingestion is initiated by scheduling ingestion tasks through `IngestionTaskService.CreateForDocuments` [internal/service/ingestion_task_service.go:204-206](), which creates task records and publishes ingestion messages onto NATS JetStream. The `Ingestor` daemon running in the ingestion service subscribes to these tasks and dispatches them across a managed worker pool.

### Key Components

- **`IngestionTaskService` (`internal/service/ingestion_task_service.go`)**: Manages task creation, record persistence, and message publishing via `TaskPublisher` [internal/service/ingestion_task_service.go:123-148]().
- **`Ingestor` (`internal/ingestion/service/ingestion_service.go`)**: Manages worker goroutines (`worker` struct) [internal/ingestion/service/ingestion_service.go:151-155](), handles Pull-based task consumption, and executes heartbeat routines to keep leased messages active (`defaultHeartbeatInterval = 2 * time.Second`) [internal/ingestion/service/ingestion_service.go:44-52]().
- **`worker`**: Wraps a channel inbox `inbox chan common.TaskHandle` [internal/ingestion/service/ingestion_service.go:151-155]() that receives tasks and delegates them to the document ingestion handler.

### Data Flow Diagram

Title: Task Scheduling and Code Entity Execution Flow

```mermaid
graph TD
    NATSJetStreamBroker["NATSJetStreamBroker"] -->|"PullTask()"| Ingestor["Ingestor\ninternal/ingestion/service/ingestion_service.go"]
    Ingestor -->|"QueueTaskHandle"| worker["worker\ninternal/ingestion/service/ingestion_service.go"]
    worker -->|"runDocumentTask()"| PipelineExecutor["PipelineExecutor\ninternal/ingestion/task/pipeline_executor.go"]
    Ingestor -->|"RenewLease"| Heartbeat["Heartbeat\ninternal/ingestion/service/ingestion_service.go"]
    PipelineExecutor -->|"UpdateStatus"| IngestionTaskService["IngestionTaskService\ninternal/service/ingestion_task_service.go"]
```

Sources:
`internal/ingestion/service/ingestion_service.go:44-155` (),
`internal/service/ingestion_task_service.go:123-148` ()

---

## 2. Pipeline Parameters and Canvas DSL Decoding

The ingestion pipeline configuration is defined as a directed acyclic graph DSL ("canvas") containing components like parsers, chunkers, extractors, and tokenizers.

### Parameter Normalization and Cleaning

- **`NormalizeParserConfigSetups`** [internal/ingestion/pipeline/pipeline_params.go:129-144](): Lifts legacy nested Parser `setups` entries in a `parser_config`-shaped map into the flat per-family shape so that override-wins semantics apply correctly during runtime merges.
- **`cleanComponentParams`** [internal/ingestion/pipeline/pipeline_params.go:161-183](): Retains only component-scoped keys recognized by common component schemas, filtering out invalid or obsolete parameters while preserving required structures like `parent_child` and parser VLM properties.

Sources:
`internal/ingestion/pipeline/pipeline_params.go:1-183` ()

---

## 3. Component Graph and Execution Engine (`PipelineExecutor`)

The `PipelineExecutor` orchestrates the execution of the ingestion graph for an individual task.

### Core Structures and Functions

- **`PipelineExecutor`** [internal/ingestion/task/pipeline_executor.go:75-89](): Manages task context validation, loading canvas DSL via `UserCanvas` lookup, running the pipeline graph, and dispatching chunks to the index writer.
- **`NewPipelineExecutor`** [internal/ingestion/task/pipeline_executor.go:150-175](): Validates the `TaskContext`, configures chunk writers using bulk insertion strategies, and sets up compensating deletion functions (`DeleteChunksFunc`) [internal/ingestion/task/pipeline_executor.go:75-89]().
- **Chunk Ingestion Strategies**:
  - `insertChunksForIngestion` [internal/ingestion/task/pipeline_executor.go:129-136](): Leverages `noRefreshChunkInserter` [internal/ingestion/task/pipeline_executor.go:115-117]() when available to write intermediate chunks without triggering expensive index refreshes.
  - `insertFinalChunksForIngestion` [internal/ingestion/task/pipeline_executor.go:141-145](): Forces index refreshing on the terminal batch to ensure full visibility before task completion.
- **`PipelineResult`** [internal/ingestion/task/pipeline_executor.go:50-73](): Holds metadata output such as `ChunkCount`, `TokenConsumption`, `Duration`, and compiled variant products.

### Execution Flow Diagram

Title: Pipeline Execution and Indexing Architecture

```mermaid
graph TD
    PipelineExecutor["PipelineExecutor\ninternal/ingestion/task/pipeline_executor.go"] -->|"loadDSLFunc()"| UserCanvasDAO["UserCanvasDAO\ninternal/dao/user_canvas.go"]
    UserCanvasDAO -->|"RunPipeline"| PipelineRun["Pipeline.Run()\ninternal/ingestion/pipeline/pipeline.go"]
    PipelineRun -->|"EmitChunks"| chunkIndexWriter["chunkIndexWriter\ninternal/ingestion/task/pipeline_executor.go"]
    chunkIndexWriter -->|"BulkBatchNoRefresh"| InsertChunksNoRefresh["InsertChunksNoRefresh()\ninternal/engine/doc_engine.go"]
    chunkIndexWriter -->|"FinalBatchWithRefresh"| InsertChunks["InsertChunks()\ninternal/engine/doc_engine.go"]
    PipelineRun -->|"ReturnResult"| PipelineResult["PipelineResult\ninternal/ingestion/task/pipeline_executor.go"]
```

Sources:
`internal/ingestion/task/pipeline_executor.go:50-175` (),
`internal/ingestion/pipeline/pipeline.go:39-196` ()

---

## 4. Progress Sinks and Lifecycle Tracking

The ingestion pipeline reports component execution milestones through the `ProgressSink` interface:

```go
type ProgressEvent struct {
	TaskID     string
	DocumentID string
	Component  string
	Message    string
	Phase      int
}

type ProgressSink interface {
	OnComponentTotal(ctx context.Context, taskID string, total int)
	OnComponentProgress(ctx context.Context, ev ProgressEvent)
}
```[internal/ingestion/pipeline/pipeline.go:86-103]()

- **`OnComponentTotal`**: Informs the sink of the total number of components/phases in the pipeline graph [internal/ingestion/pipeline/pipeline.go:101]().
- **`OnComponentProgress`**: Emits lifecycle status updates for individual components [internal/ingestion/pipeline/pipeline.go:102]().
- **Database Persistence**: Concrete implementations live in `internal/ingestion/service/` to persist states for UI status monitoring. A `nil` sink drops events during unit tests or headless runs [internal/ingestion/pipeline/pipeline.go:94-103]().

Sources:
`internal/ingestion/pipeline/pipeline.go:86-103` ()

---

## 5. Chunk Cache and Indexing Step

To optimize performance and eliminate duplicate computation during retries:

- **Chunk Caching (`internal/ingestion/chunkcache/`)**: Caches intermediate parse outputs, structural chunk trees, and embeddings keyed by document and run identifiers [internal/ingestion/task/pipeline_executor.go:34]().
- **TTL Alignment**: Cache and run-tracker expiration horizons match, ensuring consistency across restarts and task replays.
- **Batching & Indexing**: Chunks are grouped by `docBulkSize` within the `PipelineExecutor` before being persisted to the underlying `DocEngine` storage backend (Elasticsearch, Infinity, OceanBase, or SereneDB) [internal/ingestion/task/pipeline_executor.go:75-89]().

Sources:
`internal/ingestion/chunkcache/` (),
`internal/ingestion/task/pipeline_executor.go:34-89` ()

---

## References

| Concept | Code Entity / File Path |
| :--- | :--- |
| Ingestion Task Scheduling | `internal/service/ingestion_task_service.go` () |
| Worker Pool Ingestion Daemon | `internal/ingestion/service/ingestion_service.go` () |
| Pipeline Executor & Indexing | `internal/ingestion/task/pipeline_executor.go` () |
| Pipeline DSL & Parameter Cleaning | `internal/ingestion/pipeline/pipeline_params.go` () |
| Chunk Caching | `internal/ingestion/chunkcache/` () |

Sources:
All files cited in sections above.

---

# Page: Backend API System

# Backend API System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/admin/handler.go](internal/admin/handler.go)
- [internal/admin/router.go](internal/admin/router.go)
- [internal/admin/service.go](internal/admin/service.go)
- [internal/cli/admin_command.go](internal/cli/admin_command.go)
- [internal/cli/admin_parser.go](internal/cli/admin_parser.go)
- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/cli_http.go](internal/cli/cli_http.go)
- [internal/cli/common_command.go](internal/cli/common_command.go)
- [internal/cli/http_client.go](internal/cli/http_client.go)
- [internal/cli/lexer.go](internal/cli/lexer.go)
- [internal/cli/parser.go](internal/cli/parser.go)
- [internal/cli/response.go](internal/cli/response.go)
- [internal/cli/types.go](internal/cli/types.go)
- [internal/cli/user_command.go](internal/cli/user_command.go)
- [internal/cli/user_parser.go](internal/cli/user_parser.go)
- [internal/router/router.go](internal/router/router.go)

</details>



The Backend API System in RAGFlow serves as the primary HTTP REST interface exposing the platform's core capabilities, including dataset management, document ingestion, chat interactions, agent workflows, memory systems, monitoring, and chat channel integrations. Designed around a Go-native backend, the API layer provides a performant routing engine [internal/router/router.go:26-141](), modular handlers [internal/router/router.go:27-57](), and OpenAI-compatible endpoints.

As a PARENT page, this document provides an architectural overview of the REST API system. For in-depth technical specifications, refer to the child pages linked below.

Sources: [internal/router/router.go:26-141]()

---

## API Layer Architecture

The API routing is structured around two primary router engines:
1. **User API Router**: Defined in `internal/router/router.go`, handling tenant, user, dataset, document, chunk, chat, agent, and tool endpoints [internal/router/router.go:26-141]().
2. **Admin API Router**: Defined in `internal/admin/router.go`, guarding operational endpoints with superuser checks under `/api/v1/admin` [internal/admin/router.go:35-131]().

Handlers follow a consistent layered design pattern:
- **Routers**: Map HTTP methods and paths to specific handler methods using `gin-gonic/gin` [internal/router/router.go:141-176]().
- **Handlers**: Parse requests, validate inputs, and invoke underlying services (e.g., `handler.UserHandler`, `handler.DatasetsHandler`, `admin.Handler`) [internal/router/router.go:27-57](), [internal/admin/handler.go:39-50]().
- **Services**: Contain business logic and interact with Data Access Objects (`dao`) for database operations and document storage engines.

Clients interact with the system via the React web frontend, the official Python SDK (`ragflow-sdk`), OpenAI-compatible clients, and the Go CLI (`internal/cli/`) [internal/cli/cli_http.go:25-36]().

### Backend API Request Flow Architecture

```mermaid
graph TB
    subgraph "Clients"
        WebUI[""React Web UI""]
        PySDK[""Python SDK ragflow-sdk""]
        OpenAIAPI[""OpenAI-Compatible Clients""]
        GoCLI[""Go CLI internal/cli/""]
    end

    subgraph "Routing Layer"
        GinRouter[""Router internal/router/router.go""]
        AdminRouter[""Admin Router internal/admin/router.go""]
    end

    subgraph "Handler Layer"
        UserHandler[""UserHandler internal/handler/user.go""]
        AdminHandler[""AdminHandler internal/admin/handler.go""]
    end

    subgraph "Service Layer"
        UserService[""UserService internal/service/user.go""]
        AdminService[""AdminService internal/admin/service.go""]
    end

    subgraph "Persistence"
        MySQL[""MySQL / OceanBase DAO internal/dao/""]
        Cache[""Kvrocks Cache internal/engine/kvrocks/""]
        Storage[""Object Storage storage.Storage""]
    end

    WebUI --> GinRouter
    PySDK --> GinRouter
    OpenAIAPI --> GinRouter
    GoCLI --> GinRouter
    GoCLI --> AdminRouter

    GinRouter --> UserHandler
    AdminRouter --> AdminHandler

    UserHandler --> UserService
    AdminHandler --> AdminService

    UserService --> MySQL
    AdminService --> MySQL
    UserService --> Storage
    UserService --> Cache
```

Sources: [internal/router/router.go:26-141](), [internal/admin/router.go:35-131](), [internal/cli/cli_http.go:25-36]()

---

## Standard Response Codes and Error Handling

RAGFlow combines standard HTTP status codes with application-level business codes in JSON responses for precise client-side error handling.

### HTTP Status Codes
- `200 OK`: Request succeeded; examine the business code in the JSON body.
- `400 Bad Request`: Validation failure or malformed payload.
- `401 Unauthorized`: Missing or invalid authentication token.
- `403 Forbidden`: Insufficient permissions for the requested operation.
- `404 Not Found`: Resource or route does not exist.
- `500 Internal Server Error`: Unhandled server exception.

### Business Response Codes
- `0`: Success
- `10`: Not effective
- `100`: General exception/error
- `101`: Invalid request argument
- `102`: Missing or invalid data
- `105`: Connection error
- `106`: Operation still running
- `108`: Permission denied
- `109`: Authentication error

Sources: [internal/cli/user_command.go:145-152](), [internal/admin/handler.go:53-67]()

---

## Child Pages Overview

For detailed documentation on specific API domains, refer to the following child pages:

- <a id="7.1"></a>[API Architecture and Python SDK](#7.1) — Route groups in `internal/router`, handler/service/dao layering, request/response and error-code conventions, OpenAI-compatible endpoints, the Python SDK, and example scripts.
- <a id="7.2"></a>[Authentication and Authorization](#7.2) — AuthMiddleware and BetaAuthMiddleware, JWT/API-key/beta tokens, itsdangerous-compatible signing, Werkzeug-compatible password hashing, and OAuth callbacks.
- <a id="7.3"></a>[User and Tenant Management](#7.3) — Registration, login, profile/settings, password reset with OTP, team membership and invites, and tenant-scoped defaults.
- <a id="7.4"></a>[Dataset and Knowledge Base APIs](#7.4) — Dataset CRUD, parser/pipeline configuration, metadata settings, tags, dataset search and artifacts endpoints, plus the dataset frontend flows.
- <a id="7.5"></a>[Document, Chunk and File Management APIs](#7.5) — Document upload/ingest/cancel, file2document mapping, file manager and folders, chunk CRUD and browsing UI, document preview and metadata dialogs.
- <a id="7.6"></a>[Chat and Conversation APIs](#7.6) — Chat assistants, sessions, completion/streaming endpoints, the chat pipeline, citations, TTS/ASR audio endpoints, and the next-chats frontend.
- <a id="7.7"></a>[Agent, Bot and Memory APIs](#7.7) — Agent/canvas endpoints, bot completion routes (chatbots/agentbots/searchbots), and the memory system REST API.
- <a id="7.8"></a>[System Status and Health Monitoring](#7.8) — Health/healthz/config/version endpoints, component status aggregation, log-level control, runtime variables, and MCP server exposure.
- <a id="7.9"></a>[Chat Channel Integrations](#7.9) — `internal/channels` runtime integrating RAGFlow with Feishu, Discord, Telegram, WeChat, DingTalk, WhatsApp, Line, QQBot and WeWork; channel registry and reconciliation.
- <a id="7.10"></a>[Skill Spaces and Skill Search](#7.10) — Skill spaces and packages (`SKILL.md` frontmatter, versioning, validation), skill hub sources and security scanning in `internal/cli/filesystem`, the skill indexer/search, and the skills UI.

Sources: [internal/router/router.go:26-141](), [internal/admin/router.go:35-131]()

---

## Natural Language to Code Entity Bridges

### Backend API System Components and Code Entities

```mermaid
graph TD
    NL[""Natural Language Request""] --> API[""Backend API System""]

    API --> Router[""Router internal/router/router.go""]
    API --> AdminRouter[""AdminRouter internal/admin/router.go""]
    API --> Handlers[""Handlers internal/handler/*.go""]
    API --> AdminHandler[""AdminHandler internal/admin/handler.go""]
    API --> Services[""Service Layer internal/service/*.go""]
    API --> DAO[""Data Access Objects internal/dao/*.go""]

    Router -->|Dispatches| Handlers
    AdminRouter -->|Dispatches| AdminHandler
    Handlers -->|Calls| Services
    AdminHandler -->|Calls| AdminService[""AdminService internal/admin/service.go""]
    Services -->|Persists via| DAO
```

Sources: [internal/router/router.go:26-141](), [internal/admin/router.go:35-131](), [internal/admin/handler.go:39-50]()

### OpenAI-Compatible Chat Completion Endpoint and Code

```mermaid
graph LR
    Client[""OpenAI Client""] --> Endpoint[""POST /api/v1/openai/{chat_id}/chat/completions""]

    Endpoint --> OpenAIChatHandler[""OpenAIChatHandler internal/handler/openai_chat.go""]
    OpenAIChatHandler --> ChatService[""ChatService internal/service/chat.go""]
    ChatService --> ModelCallService[""ModelCallService internal/service/modelcall.go""]
    ModelCallService --> ProviderDrivers[""ModelDriver internal/entity/models/""]
    ChatService --> ChatDAO[""ChatDAO internal/dao/chat.go""]
```

Sources: [internal/router/router.go:38-38]()

---

# Page: API Architecture and Python SDK

# API Architecture and Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq.mdx](docs/faq.mdx)
- [docs/references/http_api_reference.md](docs/references/http_api_reference.md)
- [docs/references/python_api_reference.md](docs/references/python_api_reference.md)
- [docs/release_notes.md](docs/release_notes.md)
- [internal/admin/handler.go](internal/admin/handler.go)
- [internal/admin/router.go](internal/admin/router.go)
- [internal/admin/service.go](internal/admin/service.go)
- [internal/cli/admin_command.go](internal/cli/admin_command.go)
- [internal/cli/admin_parser.go](internal/cli/admin_parser.go)
- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/cli_http.go](internal/cli/cli_http.go)
- [internal/cli/common_command.go](internal/cli/common_command.go)
- [internal/cli/http_client.go](internal/cli/http_client.go)
- [internal/cli/lexer.go](internal/cli/lexer.go)
- [internal/cli/parser.go](internal/cli/parser.go)
- [internal/cli/response.go](internal/cli/response.go)
- [internal/cli/types.go](internal/cli/types.go)
- [internal/cli/user_command.go](internal/cli/user_command.go)
- [internal/cli/user_parser.go](internal/cli/user_parser.go)
- [internal/router/router.go](internal/router/router.go)
- [sdk/python/ragflow_sdk/modules/agent.py](sdk/python/ragflow_sdk/modules/agent.py)
- [sdk/python/ragflow_sdk/modules/base.py](sdk/python/ragflow_sdk/modules/base.py)
- [sdk/python/ragflow_sdk/modules/chat.py](sdk/python/ragflow_sdk/modules/chat.py)
- [sdk/python/ragflow_sdk/modules/chunk.py](sdk/python/ragflow_sdk/modules/chunk.py)
- [sdk/python/ragflow_sdk/modules/dataset.py](sdk/python/ragflow_sdk/modules/dataset.py)
- [sdk/python/ragflow_sdk/modules/document.py](sdk/python/ragflow_sdk/modules/document.py)
- [sdk/python/ragflow_sdk/modules/session.py](sdk/python/ragflow_sdk/modules/session.py)
- [sdk/python/ragflow_sdk/ragflow.py](sdk/python/ragflow_sdk/ragflow.py)
- [sdk/python/tests/test_session.py](sdk/python/tests/test_session.py)
- [test/testcases/test_sdk_api/test_dataset_mangement/test_create_dataset.py](test/testcases/test_sdk_api/test_dataset_mangement/test_create_dataset.py)
- [test/testcases/test_sdk_api/test_dataset_mangement/test_delete_datasets.py](test/testcases/test_sdk_api/test_dataset_mangement/test_delete_datasets.py)
- [test/testcases/test_sdk_api/test_dataset_mangement/test_list_datasets.py](test/testcases/test_sdk_api/test_dataset_mangement/test_list_datasets.py)
- [test/testcases/test_sdk_api/test_dataset_mangement/test_update_dataset.py](test/testcases/test_sdk_api/test_dataset_mangement/test_update_dataset.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/conftest.py](test/testcases/test_sdk_api/test_file_management_within_dataset/conftest.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/pytest.ini](test/testcases/test_sdk_api/test_file_management_within_dataset/pytest.ini)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_delete_documents.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_delete_documents.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_download_document.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_download_document.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_infrastructure.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_infrastructure.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_list_documents.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_list_documents.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_parse_documents.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_parse_documents.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_stop_parse_documents.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_stop_parse_documents.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_update_document.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_update_document.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_upload_documents.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_upload_documents.py)
- [test/testcases/test_sdk_api/test_session_management/conftest.py](test/testcases/test_sdk_api/test_session_management/conftest.py)
- [test/testcases/test_sdk_api/test_session_management/pytest.ini](test/testcases/test_sdk_api/test_session_management/pytest.ini)
- [test/testcases/test_sdk_api/test_session_management/test_create_session_with_chat_assistant.py](test/testcases/test_sdk_api/test_session_management/test_create_session_with_chat_assistant.py)
- [test/testcases/test_sdk_api/test_session_management/test_delete_sessions_with_chat_assistant.py](test/testcases/test_sdk_api/test_session_management/test_delete_sessions_with_chat_assistant.py)
- [test/testcases/test_sdk_api/test_session_management/test_list_sessions_with_chat_assistant.py](test/testcases/test_sdk_api/test_session_management/test_list_sessions_with_chat_assistant.py)
- [test/testcases/test_sdk_api/test_session_management/test_update_session_with_chat_assistant.py](test/testcases/test_sdk_api/test_session_management/test_update_session_with_chat_assistant.py)

</details>



## Purpose and Scope

This page provides a detailed technical overview of RAGFlow's backend REST API architecture and the Python SDK implementation. It covers internal Go server routing groups in `internal/router`, the layered handler-service-DAO design pattern, request/response and error-code conventions, OpenAI-compatible API endpoints, the structure and usage of the Python SDK (`ragflow-sdk`), as well as example and test scripts for SDK integration. The goal is to explain key code entities, data flow, and design patterns enabling API services and client interaction.

Sources:  
[internal/router/router.go:1-176](), [docs/references/http_api_reference.md:8-120](), [docs/references/python_api_reference.md:1-222]()

---

## 1. API Server Architecture and Route Groups

RAGFlow's API backend is implemented as a single Go binary exposing REST endpoints. API routes are organized into groups corresponding to distinct resource domains, ensuring modularity, scalability, and separation of concerns.

### Router Structure

- The core router implementation is in [internal/router/router.go](), where the `Router` struct aggregates instances of handlers for various API domains [internal/router/router.go:26-61]():
  - `authHandler` for authentication  
  - `userHandler` for user operations  
  - `datasetsHandler` for dataset management  
  - `documentHandler` for document-related functionality  
  - `chatHandler` and `openaiChatHandler` for chat and OpenAI-compatible chat completions  
  - Specialized handlers for files, agents, skills, providers, memory, and more.

- The `NewRouter()` function constructs and injects all handler dependencies into the `Router` struct [internal/router/router.go:64-135]().

- The `Setup(engine *gin.Engine)` method registers HTTP routes and middlewares on the Gin web framework engine [internal/router/router.go:137-176](). It configures:
  - Logging middleware for all incoming requests [internal/router/router.go:149-150]()  
  - A custom response header: `X-API-Source: go` to indicate responses served by the Go backend [internal/router/router.go:143-147]()  
  - Health check endpoints outside authentication middleware for monitoring [internal/router/router.go:152-162]()  
  - Grouped routes under `/api/v1` for versioned API access [internal/router/router.go:154-176]().

### Route Grouping and Organization

- API endpoints are grouped under `/api/v1`, with subgroups by resource types:
  - `/api/v1/users`, `/auth` for user and authentication management  
  - `/api/v1/datasets` for knowledge bases and data ingestion  
  - `/api/v1/documents` and `/files` for document and file CRUD  
  - `/api/v1/chats` and `/api/v1/openai` for chat endpoints including OpenAI-compatible interfaces  
  - `/api/v1/agents`, `/api/v1/memory`, `/api/v1/skills` for advanced agent and memory system integration  
  - `/api/v1/system` for health, config, and version introspection

### Diagram: API Server Router Architecture

```mermaid
graph TB
  subgraph API_Server_Router_Space ["Router Architecture in internal/router/router.go"]
    RouterStruct["RouterStruct"]
    NewRouterFunc["NewRouterFunc"]
    SetupFunc["SetupFunc"]
  end

  subgraph Handler_Layer ["Handler Layer in internal/handler/*.go"]
    AuthHandler["AuthHandler"]
    UserHandler["UserHandler"]
    DatasetHandler["DatasetsHandler"]
    ChatHandler["ChatHandler"]
    FileHandler["FileHandler"]
    OpenAIChatHandler["OpenAIChatHandler"]
    AgentHandler["AgentHandler"]
  end

  RouterStruct --> NewRouterFunc --> SetupFunc
  SetupFunc --> AuthHandler
  SetupFunc --> UserHandler
  SetupFunc --> DatasetHandler
  SetupFunc --> ChatHandler
  SetupFunc --> FileHandler
  SetupFunc --> OpenAIChatHandler
  SetupFunc --> AgentHandler
```
*Figure 1: Overview of the API router structure with handlers.*

Sources: [internal/router/router.go:26-176]()

---

## 2. Layered Handler, Service, DAO Pattern

RAGFlow's backend architecture follows a layered design pattern to improve modularity and testability:

- **Handler Layer** (`internal/handler` or specific service handlers like [internal/admin/handler.go]()): Handles HTTP request parsing, validation, response formatting, and calls to the business logic layer.
- **Service Layer** (`internal/service` or domain-specific packages like [internal/admin/service.go]()): Encapsulates business rules, workflows, and coordination among DAOs and external engines.
- **DAO Layer** (`internal/dao`): Direct interaction with persistent storage databases, encapsulating all CRUD and query logic.

### Example Data Flow for User Registration

1. **Handler:** Receives `POST /api/v1/users` request with user registration JSON and validates payload format (`UserHandler.Register` via [internal/router/router.go:171-171]()).
2. **Service:** Encrypts and hashes passwords securely (`Service.CreateUser` in [internal/admin/service.go:177-206]()), checks email uniqueness, sets initial user and tenant defaults.
3. **DAO:** Executes database SQL statements via GORM to persist user and tenant entities.

Sources:  
[internal/router/router.go:26-176](), [internal/admin/service.go:51-111](), [internal/admin/handler.go:39-130](), [internal/router/router.go:171-171]()

---

## 3. Request and Response Conventions, Error Codes

### Request Handling

- Input payloads are accepted as JSON bodies, form-data (files), or URL query parameters depending on the endpoint.
- Validation occurs immediately upon request entry to enforce required fields, types, and constraints.

### Response Structure

- Responses universally return JSON objects containing `code`, `message`, and `data`.
- HTTP status codes follow standard REST conventions (200, 400, 401, 403, 404, 409, 500).
- Business error codes handle domain-specific statuses (e.g., `0` for success, `101` for invalid request argument, `109` for authentication error).
- All Go backend responses include the HTTP header `X-API-Source: go` [internal/router/router.go:143-147]().

Sources: [docs/references/http_api_reference.md:16-51](), [internal/router/router.go:143-147]()

---

## 4. OpenAI-Compatible API Endpoints

RAGFlow supports OpenAI-API-compatible endpoints, allowing clients and SDKs designed for OpenAI's API to interoperate seamlessly.

### Main Endpoint

- **Chat Completion:** `POST /api/v1/openai/{chat_id}/chat/completions` [docs/references/http_api_reference.md:100-100]()
- Supports parameters such as `model`, `messages`, `stream`, and `extra_body` [docs/references/http_api_reference.md:111-120]().
- Responses mimic the OpenAI schema, supporting streaming via Server-Sent Events (SSE) and token/usage tracking.

Sources: [docs/references/http_api_reference.md:96-120](), [internal/router/router.go:38-55]()

---

## 5. Python SDK Architecture

### Overview

The Python SDK (`ragflow-sdk`) provides a high-level client library wrapping RAGFlow's REST API, installable via `pip install ragflow-sdk` [docs/references/python_api_reference.md:15-17]().

### Core SDK Modules and Classes

| Module           | Main Class      | Description                              |
|------------------|-----------------|------------------------------------------|
| `ragflow.py`     | `RAGFlow`       | Main client entrypoint, manages auth and base URLs [sdk/python/ragflow_sdk/ragflow.py:25-146]() |
| `dataset.py`     | `DataSet`       | Dataset creation, update, metadata, upload management [sdk/python/ragflow_sdk/modules/dataset.py]() |
| `chat.py`        | `Chat`          | Chat assistant creation and management [sdk/python/ragflow_sdk/modules/chat.py]() |
| `session.py`     | `Session`       | Chat conversation sessions, streaming responses [sdk/python/ragflow_sdk/modules/session.py]() |
| `document.py`    | `Document`      | Document CRUD, chunk operations [sdk/python/ragflow_sdk/modules/document.py]() |

Sources:  
[sdk/python/ragflow_sdk/ragflow.py:25-146](), [docs/references/python_api_reference.md:15-17](), [sdk/python/ragflow_sdk/modules/dataset.py](), [sdk/python/ragflow_sdk/modules/chat.py](), [sdk/python/ragflow_sdk/modules/session.py](), [sdk/python/ragflow_sdk/modules/document.py]()

---

## 6. Example and Test Scripts for SDK Integration

The `sdk/python` directory contains the Python SDK source, while `test/testcases/test_sdk_api` contains regression tests and examples:
- **Test Structure:** Organized by feature (e.g., `test_file_management_within_dataset`, `test_session_management`).
- **Authentication:** Fixtures in `conftest.py` handle authentication setup, providing authenticated `RAGFlow` client instances [test/testcases/test_sdk_api/test_session_management/conftest.py]().
- **CLI Commands:** The `internal/cli` package contains Go implementations of CLI commands like `APIShowVersionCommand` [internal/cli/user_command.go:43-63]() and `RegisterUser` [internal/cli/user_command.go:88-156]() using `httpClient`.

Sources: [docs/references/python_api_reference.md:1-222](), [test/testcases/test_sdk_api/test_session_management/conftest.py](), [internal/cli/user_command.go:43-63](), [internal/cli/user_command.go:88-156](), [internal/cli/user_parser.go](), [internal/cli/admin_parser.go]()

---

## 7. Natural Language Space to Code Entity Space Mapping

### Diagram: Natural Language to Code Entity Space Mapping

```mermaid
graph LR
  subgraph Natural_Language_Space ["Natural Language Space"]
    NLP_User["User"]
    NLP_Chat["ChatAssistant"]
    NLP_Dataset["KnowledgeBaseDataset"]
    NLP_Document["Document"]
    NLP_API["APIRequest"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    Go_Router["Router<br/>[internal/router/router.go:26-176]"]
    Handler_Auth["AuthHandler"]
    Handler_Chat["ChatHandler"]
    Handler_Dataset["DatasetsHandler"]
    Handler_Document["DocumentHandler"]

    Service_Admin["AdminService<br/>[internal/admin/service.go:51-111]"]
    DAO_User["UserDAO<br/>[internal/admin/service.go:53-53]"]

    SDK_Main["RAGFlowClient<br/>[sdk/python/ragflow_sdk/ragflow.py]"]
    SDK_Dataset["DataSetModule<br/>[sdk/python/ragflow_sdk/modules/dataset.py]"]
    SDK_Session["SessionModule<br/>[sdk/python/ragflow_sdk/modules/session.py]"]
    SDK_Document["DocumentModule<br/>[sdk/python/ragflow_sdk/modules/document.py]"]
  end

  NLP_User -->|LoginRegister| Handler_Auth
  NLP_Chat -->|SendMessage| Handler_Chat
  NLP_Dataset -->|CreateUploadDocs| Handler_Dataset
  NLP_Document -->|UpdateChunkOps| Handler_Document
  NLP_API -->|RoutesTo| Go_Router

  Go_Router --> Handler_Auth
  Go_Router --> Handler_Chat
  Go_Router --> Handler_Dataset
  Go_Router --> Handler_Document

  Handler_Auth --> Service_Admin --> DAO_User

  SDK_Main --> SDK_Dataset
  SDK_Main --> SDK_Session
  SDK_Main --> SDK_Document

  SDK_Dataset -->|Calls| Handler_Dataset
  SDK_Session -->|Calls| Handler_Chat
  SDK_Document -->|Calls| Handler_Document
```
*Figure 2: Mapping from user-facing concepts to backend Go handlers, services, DAOs, and Python SDK modules.*

Sources:  
[internal/router/router.go:26-176](), [internal/admin/service.go:51-111](), [sdk/python/ragflow_sdk/ragflow.py](), [sdk/python/ragflow_sdk/modules/dataset.py](), [sdk/python/ragflow_sdk/modules/session.py](), [sdk/python/ragflow_sdk/modules/document.py]()

---

## 8. Summary Table: Key API Endpoints and Python SDK Method Mapping

| Feature                      | HTTP Endpoint (Go Backend)                          | Python SDK Method                         |
|------------------------------|---------------------------------------------------|------------------------------------------|
| User Registration            | `POST /api/v1/users`                              | `RAGFlow.register_user()`                |
| User Login                   | `POST /api/v1/auth/login`                         | Managed via client authorization flow    |
| Create Dataset               | `POST /api/v1/datasets`                           | `RAGFlow.create_dataset()`                |
| List Datasets                | `GET /api/v1/datasets`                            | `RAGFlow.list_datasets()`                 |
| Upload Documents             | `POST /api/v1/datasets/{id}/documents`            | `DataSet.upload_documents()`              |
| Parse Documents              | `POST /api/v1/datasets/{id}/chunks`               | `DataSet.parse_documents()`               |
| Create Chat Assistant        | `POST /api/v1/chats`                              | `RAGFlow.create_chat()`                    |
| Chat Completions             | `POST /api/v1/chat/completions`                    | `Session.ask()`                           |
| OpenAI-Compatible Completion | `POST /api/v1/openai/{chat_id}/chat/completions` | `Session.ask()` with OpenAI compatible endpoint |
| Update Document              | `PATCH /api/v1/datasets/{ds_id}/documents/{id}`  | `Document.update()`                       |
| Health Check                 | `GET /api/v1/system/healthz`                      | Use direct HTTP or SDK health method     |

Sources: [docs/references/python_api_reference.md:143-222](), [docs/references/http_api_reference.md:8-120]()

---

## Conclusion

RAGFlow's API system is architected with clear routing groups backed by modular handler-service-DAO layers implemented in Go. It standardizes request/response conventions and error handling while exposing OpenAI-compatible endpoints for client interoperability. The Python SDK provides a rich client interface mirroring these backend APIs, ensuring robust integration for Python-based applications.

Sources:  
[internal/router/router.go:1-176](), [docs/references/http_api_reference.md:8-120](), [docs/references/python_api_reference.md:1-222]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/admin/handler.go](internal/admin/handler.go)
- [internal/admin/handler_variables_test.go](internal/admin/handler_variables_test.go)
- [internal/admin/router.go](internal/admin/router.go)
- [internal/admin/service.go](internal/admin/service.go)
- [internal/cli/admin_command.go](internal/cli/admin_command.go)
- [internal/cli/admin_parser.go](internal/cli/admin_parser.go)
- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/cli_http.go](internal/cli/cli_http.go)
- [internal/cli/common_command.go](internal/cli/common_command.go)
- [internal/cli/http_client.go](internal/cli/http_client.go)
- [internal/cli/lexer.go](internal/cli/lexer.go)
- [internal/cli/parser.go](internal/cli/parser.go)
- [internal/cli/response.go](internal/cli/response.go)
- [internal/cli/types.go](internal/cli/types.go)
- [internal/cli/user_command.go](internal/cli/user_command.go)
- [internal/cli/user_parser.go](internal/cli/user_parser.go)
- [internal/dao/api_token.go](internal/dao/api_token.go)
- [internal/dao/api_token_beta_test.go](internal/dao/api_token_beta_test.go)
- [internal/dao/search_detail_test.go](internal/dao/search_detail_test.go)
- [internal/dao/user.go](internal/dao/user.go)
- [internal/handler/auth.go](internal/handler/auth.go)
- [internal/handler/error.go](internal/handler/error.go)
- [internal/handler/error_stub_test.go](internal/handler/error_stub_test.go)
- [internal/handler/searchbot_detail_test.go](internal/handler/searchbot_detail_test.go)
- [internal/handler/stub.go](internal/handler/stub.go)
- [internal/handler/user.go](internal/handler/user.go)
- [internal/router/router.go](internal/router/router.go)
- [internal/server/local/admin_status.go](internal/server/local/admin_status.go)
- [internal/server/syncer/server.go](internal/server/syncer/server.go)
- [internal/service/search_share_detail_test.go](internal/service/search_share_detail_test.go)
- [internal/service/user.go](internal/service/user.go)
- [internal/service/user_beta_test.go](internal/service/user_beta_test.go)

</details>



This page provides a comprehensive technical reference for RAGFlow's authentication and authorization subsystems. It details the implementation of Go-based middleware (`AuthMiddleware` and `BetaAuthMiddleware`), token resolution strategies supporting user access tokens, API keys, and beta tokens, cryptographic signing compatible with Python's `itsdangerous`, password hashing compatible with Werkzeug, and OAuth callback cookie management bridging the backend and the React SPA.

Sources: 
[internal/handler/auth.go:32-184]()

---

## 1. Overview and Architecture

RAGFlow’s authentication architecture combines Gin-based HTTP middleware layers in the Go backend (`internal/handler`) with relational data persistence and caching/secret management layers. The API routing system dispatches incoming requests through specific authentication gates depending on whether the route belongs to the standard tenant API surface, public beta endpoints, or administrative routes.

The diagram below maps natural language architectural concepts to concrete Go code entities handling client requests, bridging natural language space to code entity space:

```mermaid
graph TD
    Client["HTTP Client Request"]
    
    subgraph GoBackend["Go Backend Layer"]
        Router["router.Router.Setup"]
        AuthMiddleware["handler.AuthHandler.AuthMiddleware"]
        BetaMiddleware["handler.AuthHandler.BetaAuthMiddleware"]
        UserService["service.UserService"]
        UserDAO["dao.UserDAO"]
        APITokenDAO["dao.APITokenDAO"]
    end
    
    Client -->|"/api/v1/*"| Router
    Router -->|Standard Tenant Route| AuthMiddleware
    Router -->|Beta or Public Bot Route| BetaMiddleware
    AuthMiddleware --> UserService
    BetaMiddleware --> UserService
    UserService --> UserDAO
    UserService --> APITokenDAO
```
Sources: [internal/router/router.go:138-176](), [internal/handler/auth.go:32-184](), [internal/service/user.go:47-64](), [internal/dao/user.go:29-35]()

---

## 2. Go-Side Authentication Handlers and Middlewares

The backend implements distinct middleware strategies for standard tenant operations and public/beta endpoints.

### 2.1 `AuthMiddleware()`

`AuthMiddleware` enforces strict token validation for standard tenant APIs. Its processing sequence includes:
- Extracting the token from the HTTP `Authorization` header [internal/handler/auth.go:163]().
- Attempting resolution via `userService.ResolveAccessToken` or falling back to `userService.ResolveAPIToken` [internal/handler/auth.go:172-181]().
- Enforcing paid-plan checks via `billingAllowsAPIToken` for API key holders [internal/handler/auth.go:36-43]().

### 2.2 `BetaAuthMiddleware()`

`BetaAuthMiddleware` provides a permissive authentication path for public chat bots, search bots, and beta interfaces:
- Checks the `Authorization` header, falling back to the `ragflow_auth` cookie if the header is absent [internal/handler/auth.go:106-111]().
- Evaluates token types in strict precedence order:
  1. User access token (`ResolveAccessToken`) [internal/handler/auth.go:120]().
  2. Regular API token (`ResolveAPIToken`) [internal/handler/auth.go:126]().
  3. Beta API token (`ResolveBetaAPIToken`) [internal/handler/auth.go:138]().
- Sets context flags (`auth_via_api_token`, `auth_via_beta_token`, `agent_id`) and proceeds via `c.Next()`, or aborts with code `102` ("Authorization is not valid!") [internal/handler/auth.go:133-154]().

### 2.3 MCP User Resolution (`ResolveMCPUser`)

For standalone Model Context Protocol (MCP) transport layers, `ResolveMCPUser` evaluates tokens using the same priority logic (access token, API token, beta API token) without requiring Gin middleware wiring [internal/handler/auth.go:52-72]().

### Authentication Middleware Decision Flow

The following diagram bridges conceptual token validation flows to specific code functions and methods:

```mermaid
graph TD
    Req["HTTPRequest"]
    CheckAuth["AuthorizationHeaderPresent"]
    CookieFallback["FallbackToRagflowAuthCookie"]
    ResolveAccess["service.UserService.ResolveAccessToken"]
    ResolveAPI["service.UserService.ResolveAPIToken"]
    ResolveBeta["service.UserService.ResolveBetaAPIToken"]
    Success["SetSubjectInContextAndNext"]
    Reject["AbortRequestOrReturnError"]

    Req --> CheckAuth
    CheckAuth -- Yes --> ResolveAccess
    CheckAuth -- No --> CookieFallback
    CookieFallback -- Found --> ResolveAccess
    CookieFallback -- Missing --> Reject
    
    ResolveAccess -- Success --> Success
    ResolveAccess -- Fail --> ResolveAPI
    ResolveAPI -- Success --> Success
    ResolveAPI -- Fail --> ResolveBeta
    ResolveBeta -- Success --> Success
    ResolveBeta -- Fail --> Reject
```
Sources: [internal/handler/auth.go:32-184](), [internal/service/user.go:47-64]()

---

## 3. Token Types and Resolution Lifecycle

RAGFlow manages several token categories to support interactive web clients, programmatic SDKs, and embedded public agents.

### Summary of Token Resolvers

| Token Type | Resolution Method | Target Entity / Role | File & Line Range |
|------------|-------------------|----------------------|-------------------|
| **User Access Token** | `userService.ResolveAccessToken` | Standard logged-in user session | [internal/handler/auth.go:78-79]() |
| **API Token** | `userService.ResolveAPIToken` | Developer or tenant API key | [internal/handler/auth.go:80]() |
| **Beta API Token** | `userService.ResolveBetaAPIToken` | Public chatbot / widget integration | [internal/handler/auth.go:81]() |

Sources: [internal/handler/auth.go:74-82](), [internal/dao/api_token.go:46-65]()

---

## 4. Cryptographic Operations and Password Security

### 4.1 Werkzeug-Compatible Password Hashing

During user registration and password updates, RAGFlow processes plaintext passwords securely using hashing functions that maintain structural and algorithmic compatibility with Python Werkzeug password verification hashes [internal/service/user.go:135-144]().

### 4.2 Itsdangerous-Compatible Signing

Access tokens and session payloads are cryptographically signed using secret keys retrieved from the cache/configuration layer, maintaining compatibility with Python `itsdangerous` sign/unsign serialization [internal/handler/user.go:107-120]().

```mermaid
graph TD
    Plain["PlaintextPasswordOrTokenPayload"]
    Decrypt["common.DecryptPassword"]
    Hash["common.GenerateWerkzeugPasswordHash"]
    Sign["handler.issueUserAccessToken"]
    Store["MySQLOrKvrocksPersistence"]

    Plain --> Decrypt --> Hash --> Store
    Plain --> Sign --> Store
```
Sources: [internal/service/user.go:135-144](), [internal/handler/user.go:107-120]()

---

## 5. OAuth Callbacks and Frontend Credential Management

To support single-sign-on (SSO) and OAuth authentication flows, the backend sets an auth cookie upon successful login or registration [internal/handler/user.go:49-70]().

### 5.1 OAuth Cookie Handling

- The constant `oauthAuthCookie` (`ragflow_auth`) stores the signed access token [internal/handler/user.go:54]().
- Cookie issuance ensures appropriate attributes are set (`Path: "/"`, `SameSite: Lax`), allowing the Single Page Application (SPA) JavaScript layer to read it and populate authorization headers [internal/handler/user.go:60-70]().

### 5.2 Frontend Token Consumption

- The React frontend inspects URL search parameters for inbound tokens via `getAuthorization()`, persists them via authorization utilities (`createCredentialStorage`), and manages session state across local storage keys [web/src/utils/authorization-util.ts:52-103]().

Sources: [internal/handler/user.go:49-70](), [web/src/utils/authorization-util.ts:52-103]()

---

## Summary Table of Authentication Entities

| Name | Package / File | Purpose / Description |
| :--- | :--- | :--- |
| `AuthHandler.AuthMiddleware` | `internal/handler/auth.go` | Middleware enforcing strict JWT/API key authentication |
| `AuthHandler.BetaAuthMiddleware` | `internal/handler/auth.go` | Permissive middleware supporting beta and public tokens |
| `AuthHandler.ResolveMCPUser` | `internal/handler/auth.go` | Direct user token resolution for MCP server transport |
| `billingAllowsAPIToken` | `internal/handler/auth.go` | Paid-plan gate for API key holders across auth paths |
| `UserService` | `internal/service/user.go` | Core business logic for user management and auth resolution |
| `UserDAO` / `APITokenDAO` | `internal/dao/user.go` | Persistence operations for users and tokens |

Sources: [internal/handler/auth.go:32-184](), [internal/service/user.go:47-64](), [internal/dao/user.go:29-35](), [internal/dao/api_token.go:26-32]()

---

# Page: User and Tenant Management

# User and Tenant Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/admin/handler_variables_test.go](internal/admin/handler_variables_test.go)
- [internal/dao/api_token.go](internal/dao/api_token.go)
- [internal/dao/api_token_beta_test.go](internal/dao/api_token_beta_test.go)
- [internal/dao/model_provider.go](internal/dao/model_provider.go)
- [internal/dao/model_provider_test.go](internal/dao/model_provider_test.go)
- [internal/dao/search_detail_test.go](internal/dao/search_detail_test.go)
- [internal/dao/user.go](internal/dao/user.go)
- [internal/dao/user_tenant.go](internal/dao/user_tenant.go)
- [internal/entity/models/get_driver.go](internal/entity/models/get_driver.go)
- [internal/entity/models/get_driver_test.go](internal/entity/models/get_driver_test.go)
- [internal/entity/models/hostinger_router_test.go](internal/entity/models/hostinger_router_test.go)
- [internal/entity/models/model.go](internal/entity/models/model.go)
- [internal/entity/models/model_test.go](internal/entity/models/model_test.go)
- [internal/entity/models/nvidia_test.go](internal/entity/models/nvidia_test.go)
- [internal/entity/types.go](internal/entity/types.go)
- [internal/handler/auth.go](internal/handler/auth.go)
- [internal/handler/error.go](internal/handler/error.go)
- [internal/handler/error_stub_test.go](internal/handler/error_stub_test.go)
- [internal/handler/searchbot_detail_test.go](internal/handler/searchbot_detail_test.go)
- [internal/handler/stub.go](internal/handler/stub.go)
- [internal/handler/tenant.go](internal/handler/tenant.go)
- [internal/handler/user.go](internal/handler/user.go)
- [internal/server/local/admin_status.go](internal/server/local/admin_status.go)
- [internal/server/syncer/server.go](internal/server/syncer/server.go)
- [internal/service/search_share_detail_test.go](internal/service/search_share_detail_test.go)
- [internal/service/tenant.go](internal/service/tenant.go)
- [internal/service/tenant_test.go](internal/service/tenant_test.go)
- [internal/service/user.go](internal/service/user.go)
- [internal/service/user_beta_test.go](internal/service/user_beta_test.go)
- [web/src/components/avatar-upload.tsx](web/src/components/avatar-upload.tsx)
- [web/src/components/search-highlight.tsx](web/src/components/search-highlight.tsx)
- [web/src/components/ui/avatar.tsx](web/src/components/ui/avatar.tsx)
- [web/src/components/ui/transfer-list.tsx](web/src/components/ui/transfer-list.tsx)
- [web/src/constants/setting.ts](web/src/constants/setting.ts)
- [web/src/interfaces/database/user-setting.ts](web/src/interfaces/database/user-setting.ts)
- [web/src/pages/user-setting/constants.tsx](web/src/pages/user-setting/constants.tsx)
- [web/src/pages/user-setting/setting-team/hooks.ts](web/src/pages/user-setting/setting-team/hooks.ts)
- [web/src/pages/user-setting/setting-team/tenant-table.tsx](web/src/pages/user-setting/setting-team/tenant-table.tsx)
- [web/src/pages/user-setting/setting-team/user-table.tsx](web/src/pages/user-setting/setting-team/user-table.tsx)
- [web/src/utils/date.ts](web/src/utils/date.ts)

</details>



## Purpose and Scope
This page documents the technical implementation of RAGFlow's user and tenant management subsystem. It covers user registration, login authentication, access token issuance, profile and settings management, password hashing (Werkzeug PBKDF2/scrypt compatibility), team membership and role administration (`owner`, `admin`, `normal`, `invite`), tenant-scoped configuration defaults (such as default LLM, embedding, and parser selections), and the supporting frontend state structures and routing components.

Sources: [internal/service/user.go:47-64](), [internal/handler/user.go:35-46]()

---

## 1. Multi-Tenant Architecture and Entity Relationships

RAGFlow enforces strict multi-tenant workspace isolation. Each user can belong to multiple tenants via association records, and all downstream resources (such as knowledge bases, documents, files, and chat sessions) are scoped exclusively to a tenant identifier (`tenant_id`).

Title: Entity Relationship Diagram for Users and Tenants
```mermaid
erDiagram
    "entity.User" ||--o{ "entity.UserTenant" : "has_membership"
    "entity.Tenant" ||--o{ "entity.UserTenant" : "contains"
    "entity.Tenant" ||--o{ "entity.Knowledgebase" : "owns"

    "entity.User" {
        string ID PK
        string Email UK
        string Password "Werkzeug Hash"
        string Nickname
        string AccessToken UK
        bool IsSuperuser
    }

    "entity.Tenant" {
        string ID PK
        string Name
        string ParserIDs "Enabled Parsers List"
        string Status
    }

    "entity.UserTenant" {
        string ID PK
        string TenantID FK
        string UserID FK
        string Role "owner|admin|normal|invite"
        string LLMID
        string EmbdID
    }
```
Sources: [internal/entity/types.go](), [internal/dao/user.go:37-62](), [internal/dao/user_tenant.go]()

- **`entity.User`**: Managed by `dao.UserDAO`, storing individual user authentication credentials, access tokens, and profile attributes [internal/dao/user.go:37-53]().
- **`entity.Tenant`**: Represents an isolated workspace containing tenant-scoped defaults for parser configurations and system states [internal/service/user.go:205-210]().
- **`entity.UserTenant`**: Join table tracking user membership within a tenant, defining roles such as `owner`, `admin`, `normal`, and `invite` [internal/service/user.go:212-226](), [web/src/pages/user-setting/constants.tsx:62-71]().

Sources: [internal/dao/user.go:37-62](), [internal/entity/types.go](), [web/src/pages/user-setting/constants.tsx:62-71]()

---

## 2. User Registration, Authentication, and Session Lifecycle

User registration and authentication are coordinated via REST API endpoints implemented in `handler.UserHandler` [internal/handler/user.go:36-47]() and business logic in `service.UserService` [internal/service/user.go:47-51]().

### Registration and Login Flow

1. Incoming requests to `POST /api/v1/users` are processed by `UserHandler.Register` [internal/handler/user.go:79-131]().
2. `UserService.Register` validates email syntax using regular expressions, checks for duplicate email records via `dao.UserDAO.GetByEmail`, and decrypts the password [internal/service/user.go:112-135]().
3. The password is hashed using Werkzeug-compatible hashing (`common.GenerateWerkzeugPasswordHash`) [internal/service/user.go:141-144]().
4. A transaction creates the `entity.User`, an owner tenant named `"<nickname>'s Kingdom"`, a `UserTenant` association with default LLM/embedding settings, and a root directory in the file store [internal/service/user.go:156-234]().
5. An access token is issued and returned via response headers and cookies [internal/handler/user.go:114-123]().

Title: Authentication and Login Sequence
```mermaid
sequenceDiagram
    participant Client as "Client SPA"
    participant UserHandler as "handler.UserHandler"
    participant UserService as "service.UserService"
    participant UserDAO as "dao.UserDAO"
    participant Kvrocks as "engine.kvrocks"

    Client->>UserHandler: "Login(c *gin.Context)"
    UserHandler->>UserService: "Login(ctx, &req)"
    UserService->>UserDAO: "GetByEmail(ctx, db, email)"
    UserDAO-->>UserService: "*entity.User"
    UserService->>UserService: "Verify password hash"
    alt Authentication Success
        UserService-->>UserHandler: "*entity.User, CodeSuccess, nil"
        UserHandler->>Kvrocks: "server.GetSecretKey(ctx, kvrocks.Get())"
        Kvrocks-->>UserHandler: "secretKey"
        UserHandler->>UserHandler: "issueUserAccessToken(user, secretKey)"
        UserHandler->>Client: "RespondSuccess(c, profile, ...)"
    else Authentication Failure
        UserService-->>UserHandler: "Invalid credentials error"
        UserHandler-->>Client: "RespondError(c, code, err)"
    end
```
Sources: [internal/service/user.go:112-234](), [internal/handler/user.go:133-202](), [internal/handler/auth.go:32-156]()

### Authentication Middleware

API requests are authenticated via `AuthHandler.AuthMiddleware` or `AuthHandler.BetaAuthMiddleware` [internal/handler/auth.go:103-185](). These middleware functions resolve tokens using `UserService.ResolveAccessToken`, `ResolveAPIToken`, or `ResolveBetaAPIToken`, setting the authenticated subject context for downstream permission checks [internal/handler/auth.go:120-151]().

Sources: [internal/service/user.go:47-234](), [internal/handler/user.go:79-202](), [internal/handler/auth.go:32-185]()

---

## 3. User Profile and Settings Management

Authenticated users can manage their profile settings (nickname, avatar, language, color schema, timezone, and password updates) through dedicated endpoints mapped to `UserService` operations [internal/service/user.go:85-101]().

- **Profile Updates**: Handled in the frontend via profile forms using Zod validation schemas for input sanitization.
- **Avatar Uploads**: Managed via the `AvatarUpload` component supporting local file selection, 4MB file size checks (`MaxAvatarFileSize`), base64 conversion, and client-side canvas cropping [web/src/components/avatar-upload.tsx:34-128]().

Title: Profile Update Architecture
```mermaid
graph TD
    ProfileForm["AvatarUpload / Profile Component"] -->|Base64 / Multipart| UserHandler["handler.UserHandler"]
    UserHandler --> UserService["service.UserService"]
    UserService --> UserDAO["dao.UserDAO"]
    UserDAO --> DB[(MySQL / Postgres)]
```
Sources: [internal/service/user.go:85-101](), [web/src/components/avatar-upload.tsx:34-128](), [internal/dao/user.go:121-124]()

Sources: [internal/service/user.go:85-101](), [web/src/components/avatar-upload.tsx:34-128](), [internal/dao/user.go:121-124]()

---

## 4. Team Membership and Invitations

Team management enables users to collaborate within a tenant workspace. Membership roles (`owner`, `invite`, `normal`) are regulated via `TenantService` and stored in `entity.UserTenant` [internal/service/tenant.go:37-76](), [web/src/pages/user-setting/constants.tsx:62-71]().

- **Listing Team Users**: The `UserTable` component renders tenant members by consuming `useListTenantUser` queries [web/src/pages/user-setting/setting-team/user-table.tsx:54-85]().
- **Role Administration**: Members can be added or removed through admin flows, with permission checks enforced via `tenantMemberPermission` [internal/service/tenant.go:53-75]().

Title: Team Management Data Flow
```mermaid
graph TD
    UserTable["UserTable Component"] -->|useListTenantUser| TenantHandler["handler.TenantHandler"]
    TenantHandler --> TenantService["service.TenantService"]
    TenantService --> UserTenantDAO["dao.UserTenantDAO"]
    UserTenantDAO --> DB[(MySQL / Postgres)]
```
Sources: [internal/service/tenant.go:37-76](), [web/src/pages/user-setting/setting-team/user-table.tsx:54-105](), [web/src/pages/user-setting/constants.tsx:62-71]()

---

## 5. Tenant-Scoped Defaults and Model Configurations

Tenants maintain isolated configuration defaults, such as default model instances for chat, embeddings, reranking, ASR, OCR, and document parser pipelines [internal/service/user.go:205-226]().

- **Default Models**: Managed via `TenantHandler.GetDefaultModels` and `SetDefaultModels` [internal/handler/tenant.go:58-127]().
- **Parser Settings**: Stored in `Tenant.ParserIDs` as a comma-separated list of enabled ingestion parsers (e.g., `naive:General,qa:Q&A,manual:Manual`) [internal/service/user.go:208]().

Title: Tenant Model Configuration Flow
```mermaid
graph TD
    TenantHandler["handler.TenantHandler"] -->|SetDefaultModels| UserTenantService["service.UserTenantService"]
    UserTenantService --> UserTenantDAO["dao.UserTenantDAO"]
    UserTenantDAO --> DB[(MySQL / Postgres)]
    TenantHandler -->|GetDefaultModels| UserTenantService
    UserTenantService --> ModelCatalog["internal/entity/models"]
```
Sources: [internal/service/tenant.go:128-161](), [internal/handler/tenant.go:58-127](), [internal/entity/models/model.go:161-185]()

---

## 6. Frontend Routing and User Setting Navigation

The React SPA defines user and tenant management routes within the central router configuration. The user settings module uses constants and icon maps (`UserSettingIconMap`) to switch between profile settings, team management, model configurations, API keys, and MCP integrations [web/src/pages/user-setting/constants.tsx:17-41]().

- **Interfaces**: Strongly typed user and tenant entities are defined in `web/src/interfaces/database/user-setting.ts` [web/src/interfaces/database/user-setting.ts:1-22]().

Title: Frontend User Setting Navigation Architecture
```mermaid
graph TD
    UserSettingIconMap["UserSettingIconMap (constants.tsx)"] --> Profile["UserSettingRouteKey.Profile"]
    UserSettingIconMap --> Team["UserSettingRouteKey.Team"]
    UserSettingIconMap --> Model["UserSettingRouteKey.Model"]
    UserSettingIconMap --> Api["UserSettingRouteKey.Api"]
    UserSettingIconMap --> Mcp["UserSettingRouteKey.MCP"]
```
Sources: [web/src/pages/user-setting/constants.tsx:17-41](), [web/src/interfaces/database/user-setting.ts:1-22]()

---

## References
- User service implementation and registration logic: [internal/service/user.go:47-234]()
- User REST handlers and token issuing: [internal/handler/user.go:36-131]()
- Authentication middleware and token resolution: [internal/handler/auth.go:32-185]()
- Tenant service and default model management: [internal/service/tenant.go:37-76](), [internal/handler/tenant.go:58-127]()
- DAO layer for users: [internal/dao/user.go:37-124]()
- Frontend user setting constants and models: [web/src/pages/user-setting/constants.tsx:17-71](), [web/src/interfaces/database/user-setting.ts:1-22]()

---

# Page: Dataset and Knowledge Base APIs

# Dataset and Knowledge Base APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/kb.go](internal/dao/kb.go)
- [internal/dao/transaction/embedding_base_name.go](internal/dao/transaction/embedding_base_name.go)
- [internal/entity/dataset.go](internal/entity/dataset.go)
- [internal/handler/dataset.go](internal/handler/dataset.go)
- [internal/ingestion/pipeline/component_params.go](internal/ingestion/pipeline/component_params.go)
- [internal/ingestion/pipeline/component_params_test.go](internal/ingestion/pipeline/component_params_test.go)
- [internal/ingestion/service/progress_sink.go](internal/ingestion/service/progress_sink.go)
- [internal/ingestion/service/progress_sink_test.go](internal/ingestion/service/progress_sink_test.go)
- [internal/service/component_scoped_parser_config.go](internal/service/component_scoped_parser_config.go)
- [internal/service/component_scoped_parser_config_test.go](internal/service/component_scoped_parser_config_test.go)
- [internal/service/dataset/create_test.go](internal/service/dataset/create_test.go)
- [internal/service/dataset/crud.go](internal/service/dataset/crud.go)
- [internal/service/dataset/helpers.go](internal/service/dataset/helpers.go)
- [internal/service/dataset/helpers_test.go](internal/service/dataset/helpers_test.go)
- [internal/service/dataset/metadata.go](internal/service/dataset/metadata.go)
- [internal/service/dataset/metadata_config_test.go](internal/service/dataset/metadata_config_test.go)
- [internal/service/dataset/rename_folder_test.go](internal/service/dataset/rename_folder_test.go)
- [internal/service/dataset/setup_test.go](internal/service/dataset/setup_test.go)
- [internal/service/dataset/update.go](internal/service/dataset/update.go)
- [internal/service/dataset/update_test.go](internal/service/dataset/update_test.go)
- [internal/service/dataset/utils.go](internal/service/dataset/utils.go)
- [internal/service/document/document.go](internal/service/document/document.go)
- [internal/service/document/document_applykb_chain_test.go](internal/service/document/document_applykb_chain_test.go)
- [internal/service/document/document_artifact.go](internal/service/document/document_artifact.go)
- [internal/service/document/document_crud.go](internal/service/document/document_crud.go)
- [internal/service/document/document_dataset_update.go](internal/service/document/document_dataset_update.go)
- [internal/service/document/document_ingest.go](internal/service/document/document_ingest.go)
- [internal/service/document/document_list.go](internal/service/document/document_list.go)
- [internal/service/document/document_parse.go](internal/service/document/document_parse.go)
- [internal/service/document/document_test.go](internal/service/document/document_test.go)
- [internal/service/document/document_upload.go](internal/service/document/document_upload.go)
- [internal/service/document/document_upload_folder_test.go](internal/service/document/document_upload_folder_test.go)
- [internal/service/document/file2document.go](internal/service/document/file2document.go)
- [internal/service/pipeline_params_test.go](internal/service/pipeline_params_test.go)
- [web/src/components/document-pipeline-dialog/index.tsx](web/src/components/document-pipeline-dialog/index.tsx)
- [web/src/components/document-pipeline-dialog/use-document-pipeline-form.test.tsx](web/src/components/document-pipeline-dialog/use-document-pipeline-form.test.tsx)
- [web/src/components/document-pipeline-dialog/use-document-pipeline-form.ts](web/src/components/document-pipeline-dialog/use-document-pipeline-form.ts)
- [web/src/components/knowledge-base-item.tsx](web/src/components/knowledge-base-item.tsx)
- [web/src/components/list-filter-bar/filter-field.tsx](web/src/components/list-filter-bar/filter-field.tsx)
- [web/src/components/list-filter-bar/filter-popover.tsx](web/src/components/list-filter-bar/filter-popover.tsx)
- [web/src/components/list-filter-bar/index.tsx](web/src/components/list-filter-bar/index.tsx)
- [web/src/components/list-filter-bar/interface.ts](web/src/components/list-filter-bar/interface.ts)
- [web/src/components/pipeline-operator-tabs/index.tsx](web/src/components/pipeline-operator-tabs/index.tsx)
- [web/src/components/pipeline-operator-tabs/parser-config-validation.test.ts](web/src/components/pipeline-operator-tabs/parser-config-validation.test.ts)
- [web/src/components/pipeline-operator-tabs/parser-config-validation.ts](web/src/components/pipeline-operator-tabs/parser-config-validation.ts)
- [web/src/components/pipeline-operator-tabs/pipeline-operator-form.tsx](web/src/components/pipeline-operator-tabs/pipeline-operator-form.tsx)
- [web/src/components/top-select.tsx](web/src/components/top-select.tsx)
- [web/src/components/ui/__tests__/multi-select.test.tsx](web/src/components/ui/__tests__/multi-select.test.tsx)
- [web/src/components/ui/multi-select.tsx](web/src/components/ui/multi-select.tsx)
- [web/src/components/ui/popover.tsx](web/src/components/ui/popover.tsx)
- [web/src/components/ui/time-picker.tsx](web/src/components/ui/time-picker.tsx)
- [web/src/hooks/use-knowledge-request.ts](web/src/hooks/use-knowledge-request.ts)
- [web/src/hooks/use-parser-options.test.ts](web/src/hooks/use-parser-options.test.ts)
- [web/src/hooks/use-parser-options.ts](web/src/hooks/use-parser-options.ts)
- [web/src/hooks/use-parser-select-handler.ts](web/src/hooks/use-parser-select-handler.ts)
- [web/src/interfaces/request/knowledge.ts](web/src/interfaces/request/knowledge.ts)
- [web/src/pages/agent/form/extractor-form/schema.test.ts](web/src/pages/agent/form/extractor-form/schema.test.ts)
- [web/src/pages/agent/form/extractor-form/schema.ts](web/src/pages/agent/form/extractor-form/schema.ts)
- [web/src/pages/dataset/components/metedata/hooks/use-manage-modal.ts](web/src/pages/dataset/components/metedata/hooks/use-manage-modal.ts)
- [web/src/pages/dataset/components/metedata/hooks/use-manage-values-modal.ts](web/src/pages/dataset/components/metedata/hooks/use-manage-values-modal.ts)
- [web/src/pages/dataset/components/metedata/interface.ts](web/src/pages/dataset/components/metedata/interface.ts)
- [web/src/pages/dataset/components/metedata/manage-modal-column.tsx](web/src/pages/dataset/components/metedata/manage-modal-column.tsx)
- [web/src/pages/dataset/components/metedata/manage-modal.tsx](web/src/pages/dataset/components/metedata/manage-modal.tsx)
- [web/src/pages/dataset/components/metedata/manage-values-modal.tsx](web/src/pages/dataset/components/metedata/manage-values-modal.tsx)
- [web/src/pages/dataset/dataset/use-select-filters.ts](web/src/pages/dataset/dataset/use-select-filters.ts)
- [web/src/pages/dataset/index.tsx](web/src/pages/dataset/index.tsx)
- [web/src/pages/dataset/setting/category-panel.tsx](web/src/pages/dataset/setting/category-panel.tsx)
- [web/src/pages/dataset/setting/chunk-method-learn-more.tsx](web/src/pages/dataset/setting/chunk-method-learn-more.tsx)
- [web/src/pages/dataset/setting/components/added-source-card.tsx](web/src/pages/dataset/setting/components/added-source-card.tsx)
- [web/src/pages/dataset/setting/components/link-data-source-modal.tsx](web/src/pages/dataset/setting/components/link-data-source-modal.tsx)
- [web/src/pages/dataset/setting/components/link-data-source.tsx](web/src/pages/dataset/setting/components/link-data-source.tsx)
- [web/src/pages/dataset/setting/embedding-model-form-field.tsx](web/src/pages/dataset/setting/embedding-model-form-field.tsx)
- [web/src/pages/dataset/setting/form-schema.ts](web/src/pages/dataset/setting/form-schema.ts)
- [web/src/pages/dataset/setting/general-form.tsx](web/src/pages/dataset/setting/general-form.tsx)
- [web/src/pages/dataset/setting/hooks.test.tsx](web/src/pages/dataset/setting/hooks.test.tsx)
- [web/src/pages/dataset/setting/hooks.ts](web/src/pages/dataset/setting/hooks.ts)
- [web/src/pages/dataset/setting/index.tsx](web/src/pages/dataset/setting/index.tsx)
- [web/src/pages/dataset/setting/permission-form-field.tsx](web/src/pages/dataset/setting/permission-form-field.tsx)
- [web/src/pages/dataset/sidebar/index.tsx](web/src/pages/dataset/sidebar/index.tsx)
- [web/src/pages/dataset/testing/index.tsx](web/src/pages/dataset/testing/index.tsx)
- [web/src/pages/dataset/testing/testing-form.tsx](web/src/pages/dataset/testing/testing-form.tsx)
- [web/src/pages/dataset/testing/testing-result.tsx](web/src/pages/dataset/testing/testing-result.tsx)
- [web/src/pages/datasets/dataset-creating-dialog.tsx](web/src/pages/datasets/dataset-creating-dialog.tsx)
- [web/src/pages/datasets/hooks.ts](web/src/pages/datasets/hooks.ts)
- [web/src/pages/files/link-to-dataset-dialog.tsx](web/src/pages/files/link-to-dataset-dialog.tsx)

</details>



## Purpose and Scope

This page provides an in-depth technical overview of the Dataset and Knowledge Base APIs in RAGFlow. These APIs manage dataset lifecycle (CRUD), parser and pipeline configurations, metadata extraction settings, tag management, search endpoints, and knowledge artifacts. Additionally, frontend integration flows with React components and hooks are explained. Datasets encapsulate document ingestion logic and knowledge base abstraction, supporting embedding model consistency, parsing pipeline selection, and advanced knowledge compilation workflows.

Sources: [internal/service/dataset/crud.go:23-211](), [web/src/hooks/use-knowledge-request.ts:92-118]()

---

## Dataset Resource Model

Datasets are modeled around the `Knowledgebase` entity, supplemented by documents and chunk stores distributed across various storage backends.

Key dataset properties:
- **Identity and ownership:** `ID`, `Name`, `TenantID`, `CreatedBy`, `Avatar`.
- **Parsing mode:** Either built-in parsers (`ParserID`) or custom ingestion pipelines (`PipelineID`), with structured JSON `ParserConfig`.
- **Embedding models:** `EmbdID` and optional `TenantEmbdID` resolve to tenant-specific embeddings for retrieval consistency.
- **Access control:** Permissions scoped as "me" (personal) or "team" (shared).
- **Status and task tracking:** Track ingestion tasks and advanced feature runs like GraphRAG and RAPTOR with associated task IDs and status timestamps.

The dataset abstracts SQL metadata with connection to distributed document engines (Elasticsearch, Infinity, OceanBase, SereneDB) and object storage (MinIO/S3).

```mermaid
graph TB
    subgraph DatasetLayer["Dataset Layer"]
        KB["Knowledgebase entity<br/>internal/entity/dataset.go"]
    end
    
    subgraph DocumentLayer["Document Layer"]
        Doc["Document entity<br/>internal/entity/document.go"]
    end

    subgraph StorageLayer["Storage Layer"]
        ChunkStore["DocStore index<br/>Elasticsearch/Infinity/OceanBase/SereneDB"]
        MinIO["MinIO/S3 Bucket<br/>Object Storage"]
        SQLDB["MySQL/PostgreSQL<br/>Relational DB"]
    end

    KB -->|"1:N"| Doc
    Doc --> ChunkStore
    Doc --> MinIO
    KB --> SQLDB
```

Sources: [internal/dao/kb.go:1-186]()

---

## Core Dataset CRUD Operations (Go Implementation)

The `DatasetService` implements essential dataset management operations through carefully validated business logic.

### Create Dataset

- **Validation:** Checks tenant and user identity, dataset name (non-empty, length capped), and embedding model format [internal/service/dataset/crud.go:53-70]().
- **Parsing mode:** Enforces explicit parse type (`BuiltIn` or `Pipeline`) with mutually exclusive `ParserID` and `PipelineID` [internal/service/dataset/crud.go:84-101]().
- **Embedding model resolution:** Verifies availability, normalizes to tenant embedding ID if applicable [internal/service/dataset/crud.go:133-138]().
- **Parser config:** Loads and merges pipeline DSL defaults with user-provided parser configs, scoped distinctly to components [internal/service/dataset/crud.go:155-169]().
- **Parent-child chunking:** Applies chunker parent-child delimiter settings consistently.
- **Access checks:** Ensures canvas access is authorized for ingestion pipelines [internal/service/dataset/crud.go:147-153]().
- **Persistence:** Writes the `Knowledgebase` entity to database with status `valid` [internal/service/dataset/crud.go:181-209]().

```mermaid
graph TD
    UserInput["User POST /datasets API Payload"] --> Validations["Validate name, parse_type, parser_id, pipeline_id"]
    Validations --> LoadDSL["Load pipeline DSL, build and normalize parser_config"]
    LoadDSL --> EmbedResolve["Resolve embedding model identifiers to tenant embedding"]
    EmbedResolve --> Persist["Persist Knowledgebase entity KnowledgebaseDAO.Create<br/>internal/dao/kb.go"]
```

Sources: [internal/service/dataset/crud.go:23-211](), [internal/dao/kb.go:125-131]()

### Update Dataset

- Supports updates to mutable fields like `Name`, `Description`, `EmbeddingModel`, `ParserConfig`, and permission scope [internal/service/dataset/update.go:67-105]().
- Similar embedding reference validations and parser ID normalization performed [internal/service/dataset/update.go:138-141]().
- Prevents name duplicates under the same tenant [internal/service/dataset/update.go:67-75]().

Sources: [internal/service/dataset/update.go:34-173]()

### Delete Dataset (Soft Delete)

- Marks dataset status as invalid [internal/dao/kb.go:150]().
- Cascades removals to associated documents, chunks, and ingestion events asynchronously.

Sources: [internal/dao/kb.go:1-186]()

### List and Get Dataset(s)

- Lists support pagination, filtering by owner and name, and expose aggregated ingestion and parsing metrics.
- Retrieve by ID exposes full metadata including parser and embedding config [internal/dao/kb.go:147-155]().

Sources: [internal/dao/kb.go:1-186]()

---

## Parser and Pipeline Configuration

Datasets specify document parsing via two modes:

- **Built-in parsers:** Chunking strategies preset by known parser IDs such as `general`, `tag`, etc.
- **Ingestion pipelines:** Custom complex pipelines identified by pipeline IDs referencing a graph of components built in the visual canvas.

The unified JSON `parser_config` holds details such as chunk token size, delimiters, metadata extraction config, and flags enabling features like metadata extraction.

### Parser Config Validation and Normalization

- Keys must be component-scoped (must contain colon, e.g. `Chunker:abc123`) [internal/service/dataset/crud.go:156-157]().
- Flat (unscoped) keys are dropped with a warning [internal/service/dataset/crud.go:158-162]().
- JSON serialization size capped to prevent excessively large configs.
- Parent-child chunking config merged into all chunker components.
- DSL defaults loaded dynamically for selected parser/pipeline and overridden by user configs.

```mermaid
graph TB
    ParserConfigJSON["ParserConfig JSON User Input"] --> NormalizeKeys["Normalize and drop unscoped keys"]
    NormalizeKeys --> LoadDSLDefaults["Load pipeline DSL defaults"]
    LoadDSLDefaults --> MergeUserOverrides["Merge user overrides"]
    MergeUserOverrides --> AddParentChild["Apply parent_child config to chunker components"]
    AddParentChild --> PersistConfig["Persist config in Knowledgebase"]
    
    NormalizeKeys -.-> pipelinepkg["pipelinepkg internal/ingestion/pipeline"]
    LoadDSLDefaults -.-> serviceLoadDSL["service.LoadPipelineDSL"]
```

Sources: [internal/service/dataset/crud.go:107-182]()

---

## Metadata Settings and Filtering

Datasets can enable structured metadata extraction and maintain schemas in `parser_config.metadata`. Metadata is persisted alongside chunk records in document engines.

- Metadata filtering supports complex logical queries (AND, OR, NOT) and multi-type fields [web/src/pages/dataset/components/metedata/manage-modal.tsx:52-107]().
- Filtering is implemented via a meta-filter predicate evaluator in the retrieval subsystem, applied before document chunk ranking [web/src/pages/dataset/components/metedata/manage-modal.tsx:218-230]().
- Metadata keys and extraction configuration are exposed via dedicated dataset API endpoints.

```mermaid
graph TD
    UserSearch["User Search with Metadata Filters"] --> MetaFilterEval["meta_filter predicate evaluator"]
    MetaFilterEval --> DocMetadataService["ManageMetadataModal tableData state<br/>web/src/pages/dataset/components/metedata/manage-modal.tsx"]
    DocMetadataService --> DocumentStore["Document Store ES/Infinity/OceanBase/SereneDB"]
    DocumentStore --> FilteredDocIDs["Filtered Document IDs"]
    FilteredDocIDs --> RetrievalPipeline["Retrieval Subsystem"]
```

Sources: [web/src/pages/dataset/components/metedata/manage-modal.tsx:52-231]()

---

## Dataset Search and Tag APIs

- Datasets can be searched and filtered by name, tenant, and owner via `DatasetsHandler.ListDatasets` [internal/handler/dataset.go:72-210]().
- Tag management APIs allow listing, renaming, and removing tags associated with datasets or chunks [web/src/hooks/use-knowledge-request.ts:62-65]().
- Tags serve as important metadata and filters for document retrieval contexts.
- The frontend supports interactive tag-based filtering with dynamic updates using `useFetchNextKnowledgeListByPage` [web/src/hooks/use-knowledge-request.ts:208-215]().

Sources: [internal/handler/dataset.go:72-210](), [web/src/hooks/use-knowledge-request.ts:20-140]()

---

## Dataset Artifacts and Knowledge Graph APIs

RAGFlow compiles datasets into advanced knowledge artifacts:

- **Artifacts:** Pages, topics, and structured knowledge graph data generated from document processing [web/src/hooks/use-knowledge-request.ts:26-29]().
- **Wiki commits:** Revision history of wiki-like knowledge base pages with diffs and detailed metadata [web/src/hooks/use-knowledge-request.ts:36-38]().
- **Graph and RAPTOR tasks:** Support for hierarchical summarization and graph-based retrieval pipelines [web/src/hooks/use-knowledge-request.ts:32-33]().

The APIs expose retrieval and update endpoints for these artifacts used in advanced knowledge-based applications [web/src/hooks/use-knowledge-request.ts:51-58]().

Sources: [web/src/hooks/use-knowledge-request.ts:20-140]()

---

## Frontend Dataset Flows and Components

### Dataset Creating Dialog (`DatasetCreatingDialog`)

- React form with Zod validation for dataset creation [web/src/pages/datasets/dataset-creating-dialog.tsx:39-75]().
- Dynamically switches form fields based on parse type (`BuiltIn` or `Pipeline`) [web/src/pages/datasets/dataset-creating-dialog.tsx:152-153]().
- Requires either a canonical parser ID or pipeline ID exclusively [web/src/pages/datasets/dataset-creating-dialog.tsx:60-73]().
- Embedding model defaults asynchronously fetched and backfilled [web/src/pages/datasets/dataset-creating-dialog.tsx:117-121]().

Sources: [web/src/pages/datasets/dataset-creating-dialog.tsx:35-117]()

### Dataset Selection Field (`KnowledgeBaseFormField`)

- Multi-select field for dataset picking with embedding model compatibility validation [web/src/components/knowledge-base-item.tsx:120-126]().
- Internally resolves embedding base model names to enforce consistent multi-dataset queries [web/src/components/knowledge-base-item.tsx:88-93]().
- Automatically fetches dataset names for IDs not in the current paginated load [web/src/components/knowledge-base-item.tsx:69-72]().

Sources: [web/src/components/knowledge-base-item.tsx:46-142]()

### Retrieval Testing UI

- Provides interactive testing of retrieval queries per dataset via `useTestRetrieval` [web/src/hooks/use-knowledge-request.ts:141-206]().
- Configures similarity thresholds, keyword weights, rerank candidate counts, and metadata filters [web/src/hooks/use-knowledge-request.ts:146-155]().

Sources: [web/src/hooks/use-knowledge-request.ts:141-206]()

---

## REST API Endpoint Summary

| Endpoint                              | Method | Description                               | Key Implementation                       |
|-------------------------------------|--------|-------------------------------------------|------------------------------------------|
| `/api/v1/datasets`                  | POST   | Create a new dataset                      | `DatasetService.CreateDataset` [internal/service/dataset/crud.go:53]() |
| `/api/v1/datasets/{id}`             | GET    | Retrieve dataset metadata and config      | `KnowledgebaseDAO.GetByID` [internal/dao/kb.go:147]() |
| `/api/v1/datasets/{id}`             | PUT    | Update dataset attributes                 | `DatasetService.UpdateDataset` [internal/service/dataset/update.go:34]() |
| `/api/v1/datasets`                  | DELETE | Soft delete datasets                       | `KnowledgebaseDAO.UpdateByID` [internal/dao/kb.go:143]() |
| `/api/v1/datasets`                  | GET    | List datasets with filtering and pagination | `DatasetsHandler.ListDatasets` [internal/handler/dataset.go:72]() |

Sources: [internal/service/dataset/crud.go:23-211](), [internal/dao/kb.go:1-186](), [internal/handler/dataset.go:72-210]()

---

## Implementation Reference Summary

| Component / Symbol                | Role                                                   | Location                                 |
|---------------------------------|--------------------------------------------------------|------------------------------------------|
| `DatasetService`                | Backend service for dataset CRUD, parser and metadata management | [internal/service/dataset/crud.go:23]() |
| `KnowledgebaseDAO`              | DAO object for database access of dataset metadata     | [internal/dao/kb.go:85]() |
| `useKnowledgeBaseId` / `useTestRetrieval` | React hooks for dataset context and retrieval testing    | [web/src/hooks/use-knowledge-request.ts:119-206]() |
| `DatasetCreatingDialog`         | React dataset creation dialog UI                        | [web/src/pages/datasets/dataset-creating-dialog.tsx:174-206]() |
| `KnowledgeBaseFormField`        | React multi-select dataset form component                | [web/src/components/knowledge-base-item.tsx:144-212]() |

Sources: [internal/service/dataset/crud.go:23](), [internal/dao/kb.go:85](), [web/src/hooks/use-knowledge-request.ts:119-206]()

---

## Diagrams Bridging Natural Language to Code Entities

### Dataset Creation Workflow: User Interaction to Code Entities

```mermaid
graph LR
    UI["DatasetCreatingDialog<br/>web/src/pages/datasets/dataset-creating-dialog.tsx"]
    API["HTTP POST /api/v1/datasets"]
    Service["DatasetService.CreateDataset<br/>internal/service/dataset/crud.go"]
    Validate["Input Validation<br/>ParseType & Zod schema"]
    LoadDSL["Load Pipeline DSL<br/>service.LoadPipelineDSL"]
    ParserConfig["Normalize ParserConfig<br/>pipelinepkg.NormalizeParserConfigPages<br/>internal/ingestion/pipeline"]
    EmbeddingResolve["Resolve Embedding Model<br/>validateDatasetEmbeddingModel"]
    Persist["Persist Knowledgebase Entity<br/>KnowledgebaseDAO.Create<br/>internal/dao/kb.go"]

    UI --> API
    API --> Service
    Service --> Validate
    Validate --> LoadDSL
    LoadDSL --> ParserConfig
    ParserConfig --> EmbeddingResolve
    EmbeddingResolve --> Persist
```

Sources: [internal/service/dataset/crud.go:23-211](), [web/src/pages/datasets/dataset-creating-dialog.tsx:35-108]()

### Parser and Pipeline Configuration Normalization Flow

```mermaid
graph TB
    UserConfig["User-provided parser_config JSON"]
    NormalizeKeys["Drop Unscoped Keys<br/>ValidateParserConfig<br/>internal/service/dataset/crud.go"]
    LoadDSLDefaults["Load Pipeline DSL Defaults<br/>service.LoadPipelineDSL"]
    MergeOverrides["Merge User Overrides<br/>pipelinepkg.NormalizeParserConfigPages<br/>internal/ingestion/pipeline"]
    PersistConfig["Persist in Knowledgebase ParserConfig<br/>KnowledgebaseDAO.Update<br/>internal/dao/kb.go"]

    UserConfig --> NormalizeKeys
    NormalizeKeys --> LoadDSLDefaults
    LoadDSLDefaults --> MergeOverrides
    MergeOverrides --> PersistConfig
```

Sources: [internal/service/dataset/crud.go:107-182](), [internal/dao/kb.go:133-136]()

---

# Page: Document, Chunk and File Management APIs

# Document, Chunk and File Management APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/document.go](internal/dao/document.go)
- [internal/dao/document_tenant_count_test.go](internal/dao/document_tenant_count_test.go)
- [internal/dao/document_test.go](internal/dao/document_test.go)
- [internal/handler/agent_download_test.go](internal/handler/agent_download_test.go)
- [internal/handler/agent_upload.go](internal/handler/agent_upload.go)
- [internal/handler/bot.go](internal/handler/bot.go)
- [internal/handler/bot_test.go](internal/handler/bot_test.go)
- [internal/handler/chunk.go](internal/handler/chunk.go)
- [internal/handler/chunk_test.go](internal/handler/chunk_test.go)
- [internal/handler/compilation_template_group.go](internal/handler/compilation_template_group.go)
- [internal/handler/compilation_template_group_test.go](internal/handler/compilation_template_group_test.go)
- [internal/handler/dataset_search_test.go](internal/handler/dataset_search_test.go)
- [internal/handler/document.go](internal/handler/document.go)
- [internal/handler/document_test.go](internal/handler/document_test.go)
- [internal/handler/file.go](internal/handler/file.go)
- [internal/ingestion/component/tag_biff8_test.go](internal/ingestion/component/tag_biff8_test.go)
- [internal/ingestion/component/tag_source.go](internal/ingestion/component/tag_source.go)
- [internal/ingestion/component/tag_source_test.go](internal/ingestion/component/tag_source_test.go)
- [internal/service/agent_input.go](internal/service/agent_input.go)
- [internal/service/agent_input_test.go](internal/service/agent_input_test.go)
- [internal/service/bot.go](internal/service/bot.go)
- [internal/service/chunk/chunk.go](internal/service/chunk/chunk.go)
- [internal/service/chunk/chunk_test.go](internal/service/chunk/chunk_test.go)
- [internal/service/chunk_types.go](internal/service/chunk_types.go)
- [internal/service/chunk_types_test.go](internal/service/chunk_types_test.go)
- [internal/service/compilation_template_group_service.go](internal/service/compilation_template_group_service.go)
- [internal/service/compilation_template_group_service_test.go](internal/service/compilation_template_group_service_test.go)
- [internal/service/dataset/search.go](internal/service/dataset/search.go)
- [internal/service/dataset/search_test.go](internal/service/dataset/search_test.go)
- [internal/service/dataset/service.go](internal/service/dataset/service.go)
- [internal/service/dataset/tags.go](internal/service/dataset/tags.go)
- [internal/service/dataset/tags_aggregate_test.go](internal/service/dataset/tags_aggregate_test.go)
- [internal/service/dataset_types.go](internal/service/dataset_types.go)
- [internal/service/file/file_browse_permission_test.go](internal/service/file/file_browse_permission_test.go)
- [internal/service/file/file_content.go](internal/service/file/file_content.go)
- [internal/service/file/file_delete.go](internal/service/file/file_delete.go)
- [internal/service/file/file_folder.go](internal/service/file/file_folder.go)
- [internal/service/file/file_folder_test.go](internal/service/file/file_folder_test.go)
- [internal/service/file/file_test.go](internal/service/file/file_test.go)
- [internal/service/file/file_upload.go](internal/service/file/file_upload.go)
- [internal/service/file/file_upload_quota_test.go](internal/service/file/file_upload_quota_test.go)
- [internal/service/file/file_url.go](internal/service/file/file_url.go)
- [internal/utility/file.go](internal/utility/file.go)
- [internal/utility/filename_type_test.go](internal/utility/filename_type_test.go)
- [web/public/iconfont.js](web/public/iconfont.js)
- [web/src/components/bulk-operate-bar.tsx](web/src/components/bulk-operate-bar.tsx)
- [web/src/components/document-preview/csv-preview.tsx](web/src/components/document-preview/csv-preview.tsx)
- [web/src/components/document-preview/doc-preview.test.tsx](web/src/components/document-preview/doc-preview.test.tsx)
- [web/src/components/document-preview/doc-preview.tsx](web/src/components/document-preview/doc-preview.tsx)
- [web/src/components/document-preview/excel-source-locate.test.ts](web/src/components/document-preview/excel-source-locate.test.ts)
- [web/src/components/document-preview/hooks.test.ts](web/src/components/document-preview/hooks.test.ts)
- [web/src/components/document-preview/hooks.ts](web/src/components/document-preview/hooks.ts)
- [web/src/components/document-preview/image-preview.tsx](web/src/components/document-preview/image-preview.tsx)
- [web/src/components/document-preview/index.tsx](web/src/components/document-preview/index.tsx)
- [web/src/components/document-preview/pdf-preview.tsx](web/src/components/document-preview/pdf-preview.tsx)
- [web/src/components/document-preview/txt-preview.tsx](web/src/components/document-preview/txt-preview.tsx)
- [web/src/components/edit-tag/__tests__/index.test.tsx](web/src/components/edit-tag/__tests__/index.test.tsx)
- [web/src/components/edit-tag/index.tsx](web/src/components/edit-tag/index.tsx)
- [web/src/components/file-icon/index.tsx](web/src/components/file-icon/index.tsx)
- [web/src/components/file-status-badge.tsx](web/src/components/file-status-badge.tsx)
- [web/src/components/file-upload-dialog/index.tsx](web/src/components/file-upload-dialog/index.tsx)
- [web/src/components/file-uploader.tsx](web/src/components/file-uploader.tsx)
- [web/src/components/icon-font.tsx](web/src/components/icon-font.tsx)
- [web/src/components/image/index.tsx](web/src/components/image/index.tsx)
- [web/src/components/next-message-item/reference-document-list.tsx](web/src/components/next-message-item/reference-document-list.tsx)
- [web/src/components/next-message-item/reference-image-list.tsx](web/src/components/next-message-item/reference-image-list.tsx)
- [web/src/components/ui/table.tsx](web/src/components/ui/table.tsx)
- [web/src/constants/compilation.ts](web/src/constants/compilation.ts)
- [web/src/constants/file.ts](web/src/constants/file.ts)
- [web/src/constants/knowledge.ts](web/src/constants/knowledge.ts)
- [web/src/hooks/__tests__/use-delete-file.test.tsx](web/src/hooks/__tests__/use-delete-file.test.tsx)
- [web/src/hooks/logic-hooks/use-row-selection.ts](web/src/hooks/logic-hooks/use-row-selection.ts)
- [web/src/hooks/use-chunk-request.ts](web/src/hooks/use-chunk-request.ts)
- [web/src/hooks/use-document-request.ts](web/src/hooks/use-document-request.ts)
- [web/src/hooks/use-file-request.ts](web/src/hooks/use-file-request.ts)
- [web/src/interfaces/database/dataset.ts](web/src/interfaces/database/dataset.ts)
- [web/src/lib/editor/plugins/floating-selection-toolbar.tsx](web/src/lib/editor/plugins/floating-selection-toolbar.tsx)
- [web/src/pages/agent/canvas/node/chunker-node.tsx](web/src/pages/agent/canvas/node/chunker-node.tsx)
- [web/src/pages/chunk/parsed-result/add-knowledge/components/knowledge-chunk/components/chunk-card/index.tsx](web/src/pages/chunk/parsed-result/add-knowledge/components/knowledge-chunk/components/chunk-card/index.tsx)
- [web/src/pages/chunk/parsed-result/add-knowledge/components/knowledge-chunk/components/chunk-creating-modal/index.tsx](web/src/pages/chunk/parsed-result/add-knowledge/components/knowledge-chunk/components/chunk-creating-modal/index.tsx)
- [web/src/pages/chunk/parsed-result/add-knowledge/components/knowledge-chunk/components/chunk-result-bar/checkbox-sets.tsx](web/src/pages/chunk/parsed-result/add-knowledge/components/knowledge-chunk/components/chunk-result-bar/checkbox-sets.tsx)
- [web/src/pages/chunk/parsed-result/add-knowledge/components/knowledge-chunk/components/chunk-result-bar/index.tsx](web/src/pages/chunk/parsed-result/add-knowledge/components/knowledge-chunk/components/chunk-result-bar/index.tsx)
- [web/src/pages/chunk/parsed-result/add-knowledge/components/knowledge-chunk/index.tsx](web/src/pages/chunk/parsed-result/add-knowledge/components/knowledge-chunk/index.tsx)
- [web/src/pages/chunk/representation/components/representation-select.tsx](web/src/pages/chunk/representation/components/representation-select.tsx)
- [web/src/pages/dataflow-result/__tests__/query-key.test.ts](web/src/pages/dataflow-result/__tests__/query-key.test.ts)
- [web/src/pages/dataflow-result/chunker.tsx](web/src/pages/dataflow-result/chunker.tsx)
- [web/src/pages/dataflow-result/components/chunk-card/index.tsx](web/src/pages/dataflow-result/components/chunk-card/index.tsx)
- [web/src/pages/dataflow-result/components/parse-editer/index.tsx](web/src/pages/dataflow-result/components/parse-editer/index.tsx)
- [web/src/pages/dataflow-result/components/parse-editer/interface.ts](web/src/pages/dataflow-result/components/parse-editer/interface.ts)
- [web/src/pages/dataflow-result/components/parse-editer/json-parser.tsx](web/src/pages/dataflow-result/components/parse-editer/json-parser.tsx)
- [web/src/pages/dataflow-result/components/time-line/index.tsx](web/src/pages/dataflow-result/components/time-line/index.tsx)
- [web/src/pages/dataflow-result/constant.ts](web/src/pages/dataflow-result/constant.ts)
- [web/src/pages/dataflow-result/hooks.ts](web/src/pages/dataflow-result/hooks.ts)
- [web/src/pages/dataflow-result/index.tsx](web/src/pages/dataflow-result/index.tsx)
- [web/src/pages/dataflow-result/interface.ts](web/src/pages/dataflow-result/interface.ts)
- [web/src/pages/dataflow-result/parser.tsx](web/src/pages/dataflow-result/parser.tsx)
- [web/src/pages/dataflow-result/query-key.ts](web/src/pages/dataflow-result/query-key.ts)
- [web/src/pages/dataset/dataset-overview/__tests__/utils.test.ts](web/src/pages/dataset/dataset-overview/__tests__/utils.test.ts)
- [web/src/pages/dataset/dataset/dataset-action-cell.tsx](web/src/pages/dataset/dataset/dataset-action-cell.tsx)
- [web/src/pages/dataset/dataset/dataset-table.tsx](web/src/pages/dataset/dataset/dataset-table.tsx)
- [web/src/pages/dataset/dataset/hooks.ts](web/src/pages/dataset/dataset/hooks.ts)
- [web/src/pages/dataset/dataset/index.tsx](web/src/pages/dataset/dataset/index.tsx)
- [web/src/pages/dataset/dataset/parser-gap-content.tsx](web/src/pages/dataset/dataset/parser-gap-content.tsx)
- [web/src/pages/dataset/dataset/parsing-status-cell.test.tsx](web/src/pages/dataset/dataset/parsing-status-cell.test.tsx)
- [web/src/pages/dataset/dataset/parsing-status-cell.tsx](web/src/pages/dataset/dataset/parsing-status-cell.tsx)
- [web/src/pages/dataset/dataset/reparse-dialog.tsx](web/src/pages/dataset/dataset/reparse-dialog.tsx)
- [web/src/pages/dataset/dataset/use-bulk-operate-dataset.tsx](web/src/pages/dataset/dataset/use-bulk-operate-dataset.tsx)
- [web/src/pages/dataset/dataset/use-dataset-table-columns.tsx](web/src/pages/dataset/dataset/use-dataset-table-columns.tsx)
- [web/src/pages/dataset/dataset/use-parser-gap-validation.ts](web/src/pages/dataset/dataset/use-parser-gap-validation.ts)
- [web/src/pages/dataset/dataset/use-run-document.ts](web/src/pages/dataset/dataset/use-run-document.ts)
- [web/src/pages/dataset/dataset/utils.test.ts](web/src/pages/dataset/dataset/utils.test.ts)
- [web/src/pages/dataset/dataset/utils.ts](web/src/pages/dataset/dataset/utils.ts)
- [web/src/pages/dataset/ingestion-message-hooks.ts](web/src/pages/dataset/ingestion-message-hooks.ts)
- [web/src/pages/document-viewer/index.tsx](web/src/pages/document-viewer/index.tsx)
- [web/src/pages/files/action-cell.tsx](web/src/pages/files/action-cell.tsx)
- [web/src/pages/files/files-table.tsx](web/src/pages/files/files-table.tsx)
- [web/src/pages/files/hooks.ts](web/src/pages/files/hooks.ts)
- [web/src/pages/files/index.tsx](web/src/pages/files/index.tsx)
- [web/src/pages/files/knowledge-cell.tsx](web/src/pages/files/knowledge-cell.tsx)
- [web/src/pages/files/use-bulk-operate-file.tsx](web/src/pages/files/use-bulk-operate-file.tsx)
- [web/src/pages/files/use-upload-file.ts](web/src/pages/files/use-upload-file.ts)
- [web/src/pages/files/util.ts](web/src/pages/files/util.ts)
- [web/src/pages/next-search/document-preview-modal/index.tsx](web/src/pages/next-search/document-preview-modal/index.tsx)
- [web/src/services/file-manager-service.ts](web/src/services/file-manager-service.ts)
- [web/src/services/knowledge-service.ts](web/src/services/knowledge-service.ts)
- [web/src/utils/api.ts](web/src/utils/api.ts)
- [web/src/utils/dom-util.ts](web/src/utils/dom-util.ts)
- [web/src/utils/file-util.ts](web/src/utils/file-util.ts)

</details>



## Purpose and Scope

This section covers the technical details of RAGFlow's document, chunk, and file management APIs. It documents the implementation and data flow of file upload, ingestion, cancellation, file-to-document mapping, file manager and folder structures, chunk Create/Read/Update/Delete (CRUD) operations, chunk browsing UI components, document preview, and metadata dialogs.

RAGFlow separates raw file storage from logical document processing through a clear backend and frontend architecture managed via `DocumentHandler` [internal/handler/document.go:100-114](), `FileHandler` [internal/handler/file.go:38-64](), `DocumentDAO` [internal/dao/document.go:31-37](), `chunkService` [web/src/services/knowledge-service.ts:169-211](), and associated React hooks [web/src/hooks/use-document-request.ts:1-89]().

Sources: [internal/handler/document.go:1-114](), [internal/handler/file.go:38-64](), [web/src/hooks/use-document-request.ts:1-211](), [web/src/services/knowledge-service.ts:1-215](), [internal/dao/document.go:31-187]()

---

## 1. File and Document Management Layers

RAGFlow organizes content along two principal layers:

- **File Layer**: Manages physical files stored in object storage, including folder paths, file metadata, and raw bytes. Managed via `file.FileService` and `FileHandler` [internal/handler/file.go:38-64]() exposing endpoints like `/api/v1/files` [internal/handler/file.go:66-79]().
- **Document Layer**: Abstracts business-level documents bound to specific knowledge base datasets. Managed via `DocumentHandler` [internal/handler/document.go:100-114]() and `DocumentDAO` [internal/dao/document.go:31-37](), tracking metadata, parsing states, and chunk counts.

The **File2Document** mapping service (`file2DocumentService` [internal/handler/file.go:42-42]()) connects these layers, maintaining the relationship between raw file entries and dataset-scoped logical documents used in ingestion pipelines.

Sources: [internal/handler/document.go:50-88](), [internal/handler/file.go:38-79](), [internal/dao/document.go:31-187]()

---

## 2. Document Upload and Ingestion Flows

### Upload Process

Files are uploaded via the frontend using `useUploadDocument` [web/src/hooks/use-document-request.ts:132-189](), which posts multipart form data containing files and optional parser configurations to `/api/v1/datasets/{id}/documents/upload`.

On the backend, `DocumentHandler` [internal/handler/document.go:100-114]() receives multipart files via `UploadLocalDocuments` [internal/handler/document.go:74-74](), stores them in object storage, records their metadata, and maps them to documents via `DocumentDAO` [internal/dao/document.go:40-42]().

### Ingestion and Parsing Triggering

Ingestion can be initiated immediately upon upload or triggered asynchronously. Backend methods such as `IngestDocuments` and `ParseDocuments` [internal/handler/document.go:55-56]() enqueue ingestion tasks targeting specific document IDs. The worker processes files into vector chunks using the configured document engine and model drivers. `ChunkService.Parse` [internal/service/chunk/chunk.go:184-186]() handles the core parsing workflow logic.

### Cancellation and Stopping

Active parsing and ingestion tasks can be stopped or canceled via `StopParseDocuments` or `StopIngestionTasks` [internal/handler/document.go:57-83](). The backend records task cancellation states, allowing graceful teardown of parser workers.

Sources: [web/src/hooks/use-document-request.ts:132-191](), [internal/handler/document.go:50-88](), [internal/service/chunk/chunk.go:165-222]()

---

## 3. File and Folder Management

The file manager provides a hierarchical folder structure over object storage. Folders and files are tracked through database tables managed by file services and HTTP handlers (`FileHandler` [internal/handler/file.go:38-64]()).

- **Folders**: Identified by unique IDs, supporting recursive tree operations, breadcrumb navigation, and parent folder lookups (`GetParentFolder`, `GetFileAncestors` [internal/handler/file.go:118-155]()).
- **Files**: Contain metadata such as file name, path, size, and status, listing tenant files via `ListFiles` [internal/handler/file.go:80-116]().

Sources: [internal/handler/file.go:38-184]()

---

## 4. Document and Chunk CRUD APIs

### Document CRUD

`DocumentDAO` [internal/dao/document.go:31-37]() and `DocumentHandler` [internal/handler/document.go:100-114]() implement document lifecycle operations:
- Retrieval by ID (`GetDocumentByID` [internal/handler/document.go:52-123]())
- Metadata updates (`UpdateDocument` [internal/handler/document.go:53-53]())
- Single and batch deletion (`DeleteDocument`, `DeleteDocuments` [internal/handler/document.go:54-55]())
- Filtered listing supporting keywords, run statuses, and suffixes (`ListDocumentsByDatasetIDWithOptions` [internal/handler/document.go:61-61]())

### Chunk CRUD and State

`chunkService` [web/src/services/knowledge-service.ts:169-211]() and backend chunk handlers manage chunk records stored in the document engine (Elasticsearch, Infinity, OceanBase, or SereneDB). Chunks maintain attributes such as weighted text contents, positions, question keywords, important keywords, and base64-encoded chunk images [web/src/services/knowledge-service.ts:91-160](). `ChunkService` [internal/service/chunk/chunk.go:80-110]() provides methods for managing chunks, including `RetrievalTest` [internal/service/chunk/chunk.go:140-184]() for testing retrieval.

Sources: [internal/dao/document.go:31-187](), [internal/handler/document.go:50-88](), [web/src/services/knowledge-service.ts:91-211](), [internal/service/chunk/chunk.go:80-184]()

---

## 5. Metadata Management and Document Preview

### Metadata Dialogs and Batch Updates

The UI utilizes metadata management modals to handle document metadata fields and values [web/src/pages/dataset/dataset/index.tsx:79-86](). The backend supports batch metadata updates through `BatchUpdateDocumentMetadatas` [internal/handler/document.go:80-80]() and `MetadataBatchUpdate` [internal/handler/document_test.go:97-99]() endpoints, accepting `MetadataSelector` criteria to mass-assign or remove attributes across selected documents.

### Document Preview

Document preview dialogs aggregate properties including document metadata summaries, ingestion task logs, chunk counts, parsing pipeline settings, and associated image thumbnails retrieved via backend document thumbnail and preview functions (`GetDocumentPreview`, `GetThumbnails` [internal/handler/document.go:66-73]()).

Sources: [web/src/pages/dataset/dataset/index.tsx:71-143](), [internal/handler/document.go:66-73](), [internal/handler/document_test.go:90-123]()

---

## 6. Frontend Integration and React Hooks

- **`useFetchDocumentList`**: Queries document lists with pagination, search filtering, and conditional polling for active ingestion statuses [web/src/hooks/use-document-request.ts:191-211]().
- **`useUploadDocument`**: Manages file upload mutations and query invalidation (`DocumentKeys.all()`) [web/src/hooks/use-document-request.ts:132-189]().
- **`useDatasetTableColumns`**: Configures table columns including selection checkboxes, document names, status toggles, chunk counts, and metadata action buttons [web/src/pages/dataset/dataset/use-dataset-table-columns.tsx:36-51]().

Sources: [web/src/hooks/use-document-request.ts:131-211](), [web/src/pages/dataset/dataset/use-dataset-table-columns.tsx:36-51]()

---

## 7. Mermaid Diagrams: Bridging UI Actions to Backend Services

### Diagram 1: Document Upload and Ingest Flow (Code Entity Space)

```mermaid
sequenceDiagram
    participant FE as "FileUploadDialog"
    participant Hook as "useUploadDocument"
    participant API as "DocumentHandler"
    participant DocSvc as "documentServiceIface"
    participant DocDAO as "DocumentDAO"
    participant Ingestor as "IngestionTask"

    FE->>Hook: "uploadDocument(fileList, parserConfig)"
    Hook->>API: "POST /api/v1/datasets/{id}/documents/upload"
    API->>DocSvc: "UploadLocalDocuments(kb, tenantID, files, parentPath, parserConfigOverride)"
    DocSvc->>DocDAO: "Create(document)"
    DocDAO-->>DocSvc: "Document record persisted"
    DocSvc-->>API: "Return document metadata array"
    API-->>Hook: "Response with uploaded document info"
    Hook->>API: "POST /api/v1/datasets/{id}/documents/ingest"
    API->>DocSvc: "IngestDocuments(datasetID, docIDs)"
    DocSvc->>Ingestor: "Create Ingestion Tasks via NATS JetStream"
    Ingestor-->>DocSvc: "Tasks enqueued for processing"
    DocSvc-->>API: "Response with task status"
    API-->>Hook: "Ingestion initiated"
    Hook->>FE: "Trigger UI refresh via useFetchDocumentList"
```

Sources: [web/src/hooks/use-document-request.ts:132-189](), [internal/handler/document.go:74-84](), [internal/dao/document.go:40-42]()

---

### Diagram 2: Document and Chunk Service Architecture Mapping

```mermaid
graph TB
    subgraph FrontendSpace
        DatasetTable["DatasetTable"]
        ChunkUI["Chunk Browsing UI"]
        MetaModal["ManageMetadataModal"]
        DocPreview["DocumentPreview"]
    end

    subgraph BackendRESTAPI
        DocH["DocumentHandler"]
        ChunkH["ChunkHandler"]
        FileH["FileHandler"]
    end

    subgraph BackendServices
        DocSvc["documentServiceIface"]
        ChunkSvc["ChunkService"]
        FileSvc["FileService"]
    end

    subgraph DataAccessAndEngines
        DocDAO["DocumentDAO"]
        KbDAO["KnowledgebaseDAO"]
        DocEng["DocEngine"]
    end

    DatasetTable -- "GET /api/v1/datasets/{id}/documents" --> DocH
    DatasetTable -- "PATCH /api/v1/datasets/{id}/documents/metadatas" --> DocH
    ChunkUI -- "GET /api/v1/datasets/{id}/chunks" --> ChunkH
    MetaModal -- "POST /api/v1/datasets/{id}/metadata/update" --> DocH
    DocPreview -- "GET /api/v1/documents/{id}/preview" --> DocH

    DocH --> DocSvc
    ChunkH --> ChunkSvc
    FileH --> FileSvc

    DocSvc --> DocDAO
    ChunkSvc --> DocEng
    ChunkSvc --> KbDAO
    ChunkSvc --> DocDAO

    DocDAO --> DocSvc
    KbDAO --> ChunkSvc
    DocEng --> ChunkSvc
```

Sources: [internal/handler/document.go:50-88](), [internal/handler/file.go:38-64](), [web/src/services/knowledge-service.ts:169-211](), [internal/dao/document.go:31-105](), [internal/service/chunk/chunk.go:80-110]()

# End of Section 7.5

---

# Page: Chat and Conversation APIs

# Chat and Conversation APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/rules/named.md](.agents/rules/named.md)
- [.agents/skills/go-naming/SKILL.md](.agents/skills/go-naming/SKILL.md)
- [.gitignore](.gitignore)
- [bin/.gitkeep](bin/.gitkeep)
- [internal/agent/runtime/template_jinja.go](internal/agent/runtime/template_jinja.go)
- [internal/agent/runtime/template_jinja_test.go](internal/agent/runtime/template_jinja_test.go)
- [internal/dao/chat.go](internal/dao/chat.go)
- [internal/dao/chat_session.go](internal/dao/chat_session.go)
- [internal/dao/chat_session_test.go](internal/dao/chat_session_test.go)
- [internal/dao/chat_test.go](internal/dao/chat_test.go)
- [internal/dao/ingestion_parser_config_migration_test.go](internal/dao/ingestion_parser_config_migration_test.go)
- [internal/dao/task.go](internal/dao/task.go)
- [internal/dao/tenant.go](internal/dao/tenant.go)
- [internal/dao/tenant_model_max_tokens_migration.go](internal/dao/tenant_model_max_tokens_migration.go)
- [internal/dao/tenant_model_max_tokens_migration_test.go](internal/dao/tenant_model_max_tokens_migration_test.go)
- [internal/handler/chat.go](internal/handler/chat.go)
- [internal/handler/chat_session.go](internal/handler/chat_session.go)
- [internal/handler/chat_session_sdk_test.go](internal/handler/chat_session_sdk_test.go)
- [internal/handler/mcp_server.go](internal/handler/mcp_server.go)
- [internal/rag/prompts/citation_prompt.md](internal/rag/prompts/citation_prompt.md)
- [internal/rag/prompts/generator.go](internal/rag/prompts/generator.go)
- [internal/service/chat.go](internal/service/chat.go)
- [internal/service/chat_list_test.go](internal/service/chat_list_test.go)
- [internal/service/chat_pipeline.go](internal/service/chat_pipeline.go)
- [internal/service/chat_pipeline_test.go](internal/service/chat_pipeline_test.go)
- [internal/service/chat_rest_update_test.go](internal/service/chat_rest_update_test.go)
- [internal/service/chat_session.go](internal/service/chat_session.go)
- [internal/service/chat_session_contract_test.go](internal/service/chat_session_contract_test.go)
- [internal/service/chat_session_test.go](internal/service/chat_session_test.go)
- [internal/service/citation.go](internal/service/citation.go)
- [internal/service/citation_test.go](internal/service/citation_test.go)
- [internal/service/openai_chat.go](internal/service/openai_chat.go)
- [internal/service/web_search_provider.go](internal/service/web_search_provider.go)
- [internal/service/web_search_provider_test.go](internal/service/web_search_provider_test.go)
- [web/src/components/__tests__/floating-chat-widget-markdown.test.tsx](web/src/components/__tests__/floating-chat-widget-markdown.test.tsx)
- [web/src/components/document-preview/audio-preview.test.tsx](web/src/components/document-preview/audio-preview.test.tsx)
- [web/src/components/document-preview/audio-preview.tsx](web/src/components/document-preview/audio-preview.tsx)
- [web/src/components/embed-container.tsx](web/src/components/embed-container.tsx)
- [web/src/components/embed-dialog/use-show-embed-dialog.ts](web/src/components/embed-dialog/use-show-embed-dialog.ts)
- [web/src/components/floating-chat-widget-markdown.module.less](web/src/components/floating-chat-widget-markdown.module.less)
- [web/src/components/floating-chat-widget-markdown.tsx](web/src/components/floating-chat-widget-markdown.tsx)
- [web/src/components/highlight-markdown/index.tsx](web/src/components/highlight-markdown/index.tsx)
- [web/src/components/large-model-form-field.tsx](web/src/components/large-model-form-field.tsx)
- [web/src/components/llm-select/next.tsx](web/src/components/llm-select/next.tsx)
- [web/src/components/llm-setting-items/llm-form-field.tsx](web/src/components/llm-setting-items/llm-form-field.tsx)
- [web/src/components/llm-setting-items/next.tsx](web/src/components/llm-setting-items/next.tsx)
- [web/src/components/markdown-content/__tests__/index.test.tsx](web/src/components/markdown-content/__tests__/index.test.tsx)
- [web/src/components/markdown-content/index.tsx](web/src/components/markdown-content/index.tsx)
- [web/src/components/message-input/next.tsx](web/src/components/message-input/next.tsx)
- [web/src/components/message-item/group-button.tsx](web/src/components/message-item/group-button.tsx)
- [web/src/components/message-item/hooks.ts](web/src/components/message-item/hooks.ts)
- [web/src/components/message-item/index.tsx](web/src/components/message-item/index.tsx)
- [web/src/components/next-markdown-content/index.tsx](web/src/components/next-markdown-content/index.tsx)
- [web/src/components/next-message-item/__tests__/utils.test.ts](web/src/components/next-message-item/__tests__/utils.test.ts)
- [web/src/components/next-message-item/group-button.tsx](web/src/components/next-message-item/group-button.tsx)
- [web/src/components/next-message-item/index.tsx](web/src/components/next-message-item/index.tsx)
- [web/src/components/next-message-item/uploaded-message-files.test.tsx](web/src/components/next-message-item/uploaded-message-files.test.tsx)
- [web/src/components/next-message-item/uploaded-message-files.tsx](web/src/components/next-message-item/uploaded-message-files.tsx)
- [web/src/components/next-message-item/utils.ts](web/src/components/next-message-item/utils.ts)
- [web/src/components/originui/select-with-search.tsx](web/src/components/originui/select-with-search.tsx)
- [web/src/components/pdf-drawer/hooks.ts](web/src/components/pdf-drawer/hooks.ts)
- [web/src/components/pdf-drawer/index.tsx](web/src/components/pdf-drawer/index.tsx)
- [web/src/components/ui/audio-button.tsx](web/src/components/ui/audio-button.tsx)
- [web/src/components/web-search-form-field.tsx](web/src/components/web-search-form-field.tsx)
- [web/src/constants/chat.ts](web/src/constants/chat.ts)
- [web/src/hooks/__tests__/logic-hooks-add-newest-answer.test.tsx](web/src/hooks/__tests__/logic-hooks-add-newest-answer.test.tsx)
- [web/src/hooks/logic-hooks.ts](web/src/hooks/logic-hooks.ts)
- [web/src/hooks/logic-hooks/use-change-search.ts](web/src/hooks/logic-hooks/use-change-search.ts)
- [web/src/hooks/use-chat-request.ts](web/src/hooks/use-chat-request.ts)
- [web/src/hooks/use-send-message.ts](web/src/hooks/use-send-message.ts)
- [web/src/interfaces/database/chat.ts](web/src/interfaces/database/chat.ts)
- [web/src/pages/agent/chat/box.tsx](web/src/pages/agent/chat/box.tsx)
- [web/src/pages/agent/chat/chat-sheet.tsx](web/src/pages/agent/chat/chat-sheet.tsx)
- [web/src/pages/agent/chat/use-send-agent-message.ts](web/src/pages/agent/chat/use-send-agent-message.ts)
- [web/src/pages/agent/share/index.tsx](web/src/pages/agent/share/index.tsx)
- [web/src/pages/agents/agent-log-page.tsx](web/src/pages/agents/agent-log-page.tsx)
- [web/src/pages/agents/hooks/use-export-agent-log.ts](web/src/pages/agents/hooks/use-export-agent-log.ts)
- [web/src/pages/next-chats/chat/app-settings/chat-basic-settings.tsx](web/src/pages/next-chats/chat/app-settings/chat-basic-settings.tsx)
- [web/src/pages/next-chats/chat/app-settings/chat-prompt-engine.tsx](web/src/pages/next-chats/chat/app-settings/chat-prompt-engine.tsx)
- [web/src/pages/next-chats/chat/app-settings/chat-settings.tsx](web/src/pages/next-chats/chat/app-settings/chat-settings.tsx)
- [web/src/pages/next-chats/chat/app-settings/use-chat-setting-schema.tsx](web/src/pages/next-chats/chat/app-settings/use-chat-setting-schema.tsx)
- [web/src/pages/next-chats/chat/chat-box/next-multiple-chat-box.tsx](web/src/pages/next-chats/chat/chat-box/next-multiple-chat-box.tsx)
- [web/src/pages/next-chats/chat/chat-box/single-chat-box.tsx](web/src/pages/next-chats/chat/chat-box/single-chat-box.tsx)
- [web/src/pages/next-chats/chat/conversation-dropdown.tsx](web/src/pages/next-chats/chat/conversation-dropdown.tsx)
- [web/src/pages/next-chats/chat/index.tsx](web/src/pages/next-chats/chat/index.tsx)
- [web/src/pages/next-chats/chat/sessions.tsx](web/src/pages/next-chats/chat/sessions.tsx)
- [web/src/pages/next-chats/chat/web-search-api-key.test.ts](web/src/pages/next-chats/chat/web-search-api-key.test.ts)
- [web/src/pages/next-chats/chat/web-search-api-key.ts](web/src/pages/next-chats/chat/web-search-api-key.ts)
- [web/src/pages/next-chats/hooks/use-select-conversation-list.ts](web/src/pages/next-chats/hooks/use-select-conversation-list.ts)
- [web/src/pages/next-chats/hooks/use-send-chat-message.ts](web/src/pages/next-chats/hooks/use-send-chat-message.ts)
- [web/src/pages/next-chats/hooks/use-send-shared-message.ts](web/src/pages/next-chats/hooks/use-send-shared-message.ts)
- [web/src/pages/next-chats/hooks/use-send-single-message.ts](web/src/pages/next-chats/hooks/use-send-single-message.ts)
- [web/src/pages/next-chats/hooks/use-upload-file.ts](web/src/pages/next-chats/hooks/use-upload-file.ts)
- [web/src/pages/next-chats/share/index.tsx](web/src/pages/next-chats/share/index.tsx)
- [web/src/pages/next-chats/utils.ts](web/src/pages/next-chats/utils.ts)
- [web/src/pages/next-search/markdown-content/index.tsx](web/src/pages/next-search/markdown-content/index.tsx)
- [web/src/pages/user-setting/compilation-templates/edit-next/utils.test.ts](web/src/pages/user-setting/compilation-templates/edit-next/utils.test.ts)
- [web/src/services/next-chat-service.ts](web/src/services/next-chat-service.ts)
- [web/src/utils/__tests__/chat.test.ts](web/src/utils/__tests__/chat.test.ts)
- [web/src/utils/chat.ts](web/src/utils/chat.ts)
- [web/src/utils/llm-util.ts](web/src/utils/llm-util.ts)

</details>



This document covers the chat completion and conversation management APIs in RAGFlow, detailing Retrieval-Augmented Generation (RAG) chat assistants, conversation sessions, completion and streaming endpoints, chat pipeline internals, citation management, TTS/ASR audio endpoints, and the React-based `next-chats` frontend architecture.

---

## 1. Architecture Overview and Code Entity Mapping

RAGFlow’s chat subsystem is implemented in Go with a React frontend (`next-chats`), integrating multi-tenant model provider configurations, streaming chat completions, retrieval-enhanced prompt construction, citations, and audio TTS/ASR features.

### System Components Linking Natural Language Interaction to Code

The diagram below maps user and system concepts (chat assistants, sessions, chat completions) to their corresponding Go service classes, handlers, and database models.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserQuery["UserMessage"]
        ChatApp["ChatAssistantConfig"]
        SessionStore["ConversationSession"]
    end

    subgraph "CodeEntitySpace"
        ChatHandler["internal/handler/chat.go"]
        ChatSessionSvc["internal/service/chat_session.go:ChatSessionService"]
        PipelineSvc["internal/service/chat_pipeline.go:ChatPipelineService"]
        SessionDAO["internal/dao/chat_session.go:ChatSessionDAO"]
        DialogEntity["internal/entity.Chat"]
    end

    UserQuery --> ChatHandler
    ChatApp --> DialogEntity
    SessionStore --> SessionDAO
    
    ChatHandler --> ChatSessionSvc
    ChatSessionSvc --> PipelineSvc
    ChatSessionSvc --> SessionDAO
    PipelineSvc --> DialogEntity
```

- **`ChatSessionService`** manages session CRUD and access control (`internal/service/chat_session.go`) [internal/service/chat_session.go:89-98]().
- **`ChatPipelineService`** coordinates hybrid retrieval, prompt formulation, and LLM invocation (`internal/service/chat_pipeline.go`) [internal/service/chat_pipeline.go:57-70]().
- **`ChatService`** handles assistant configuration persistence (`internal/service/chat.go`) [internal/service/chat.go:60-65]().

Sources: [internal/service/chat_session.go:89-98](), [internal/service/chat_pipeline.go:57-70](), [internal/service/chat.go:60-65]()

---

## 2. Chat Assistants and Conversation Sessions

### Chat Assistants (Dialogs)
Chat assistants correspond to the `IDialog` interface and `dialog` database entity, encapsulating knowledge base mappings, prompt configurations, and parameter definitions [web/src/interfaces/database/chat.ts:86-118]().
- **PromptConfig**: Controls system prompt templates, prologue messages, quote inclusion, keyword extraction, cross-language settings, and web search provider integrations [web/src/interfaces/database/chat.ts:35-61]().
- **LlmSetting / Variable**: Stores hyperparameters such as `temperature`, `top_p`, `frequency_penalty`, `presence_penalty`, and `max_tokens` [web/src/interfaces/database/chat.ts:68-84]().

### Conversation Sessions (Chat Sessions)
Managed by `ChatSessionService` (`internal/service/chat_session.go`), sessions organize multi-turn dialogues [internal/service/chat_session.go:89-98]().
- **ListChatSessions**: Validates resource access per tenant and retrieves ordered lists of chat sessions via `ChatSessionDAO` [internal/service/chat_session.go:136-163]().

Sources: [web/src/interfaces/database/chat.ts:35-118](), [internal/service/chat_session.go:89-98](), [internal/service/chat_session.go:136-163]()

---

## 3. Chat Completion Pipeline and Streaming

The core retrieval-augmented chat pipeline is driven by `ChatPipelineService` (`internal/service/chat_pipeline.go`) [internal/service/chat_pipeline.go:57-70](). It handles message validation, query refinement, hybrid retrieval, prompt construction, and streaming outputs.

### Key Data Structures
- **`AsyncChatResult`**: Represents a single yield from the chat execution stream, containing answer deltas, reasoning strings, references, audio binaries, and thinking flags [internal/service/chat_pipeline.go:91-118]().
- **`ThinkEvent`**: Encapsulates structured reasoning steps (tool calls, stage names, arguments, status, documents, sources, and duration) [internal/service/chat_pipeline.go:138-156]().

### Bridging Natural Language Space to Streaming Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ChatCompletion["StreamingChatCompletion"]
        ThoughtSteps["AgenticReasoningSteps"]
    end

    subgraph "CodeEntitySpace"
        PipelineService["internal/service/chat_pipeline.go:ChatPipelineService"]
        AsyncResult["internal/service/chat_pipeline.go:AsyncChatResult"]
        ThinkEventStruct["internal/service/chat_pipeline.go:ThinkEvent"]
        OpenAIHandler["internal/service/openai_chat.go"]
    end

    ChatCompletion --> PipelineService
    PipelineService --> AsyncResult
    ThoughtSteps --> ThinkEventStruct
    AsyncResult --> OpenAIHandler
```

Sources: [internal/service/chat_pipeline.go:57-70](), [internal/service/chat_pipeline.go:91-118](), [internal/service/chat_pipeline.go:138-156]()

---

## 4. Citations, Markdown Processing, and Audio Integration

### Citation Management and Rendering
- Retrieved knowledge chunks carry document IDs, chunk IDs, similarity scores, and positional markers [web/src/interfaces/database/chat.ts:161-180]().
- The frontend parses citation patterns to inject interactive hover cards and source modal triggers.

### TTS and ASR Audio Endpoints
- The chat pipeline supports returning audio binary payloads (`audio_binary`) alongside text answers when TTS is enabled in `PromptConfig` [internal/service/chat_pipeline.go:91-118](), [web/src/interfaces/database/chat.ts:35-40]().
- Speech input from the user interface is translated via audio buttons before hitting completion routes.

Sources: [web/src/interfaces/database/chat.ts:35-40](), [web/src/interfaces/database/chat.ts:161-180](), [internal/service/chat_pipeline.go:91-118]()

---

## 5. React Frontend Architecture (`next-chats`)

The React frontend orchestrates chat interactions, streaming SSE responses, and markdown rendering.

### Frontend-to-Backend Chat Stream Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant ChatSet as "ChatSettings<br/>web/src/pages/next-chats/chat/app-settings/chat-settings.tsx"
    participant SchemaBld as "buildChatSettingFormSchema<br/>web/src/pages/next-chats/chat/app-settings/use-chat-setting-schema.tsx"
    participant SessionComp as "Sessions<br/>web/src/pages/next-chats/chat/sessions.tsx"
    participant API as "Go API Handler<br/>internal/handler/chat.go"
    participant GoPipeline as "ChatPipelineService<br/>internal/service/chat_pipeline.go"

    User->>ChatSet: "Updates assistant configuration"
    ChatSet->>SchemaBld: "Validates form schema via Zod"
    User->>SessionComp: "Selects or deletes conversation session"
    SessionComp->>API: "REST requests (/api/v1/chats/...)"
    API->>GoPipeline: "Call AsyncChat() / session methods"
    GoPipeline-->>API: "Yield response stream"
```

- **`ChatSettings`**: Form interface for modifying dialog parameters, similarity thresholds, rerankers, and LLM settings [web/src/pages/next-chats/chat/app-settings/chat-settings.tsx:42-107](). The form schema is built by `buildChatSettingFormSchema` [web/src/pages/next-chats/chat/app-settings/use-chat-setting-schema.tsx:23-135]().
- **`Sessions`**: Manages session sidebar rendering, search filtering, batch deletions, and streaming state cleanup [web/src/pages/next-chats/chat/sessions.tsx:45-56]().

Sources: [web/src/pages/next-chats/chat/app-settings/chat-settings.tsx:42-107](), [web/src/pages/next-chats/chat/app-settings/use-chat-setting-schema.tsx:23-135](), [web/src/pages/next-chats/chat/sessions.tsx:45-56]()

---

# Page: Agent, Bot and Memory APIs

# Agent, Bot and Memory APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/canvas/runner.go](internal/agent/canvas/runner.go)
- [internal/dao/api_for_conversation.go](internal/dao/api_for_conversation.go)
- [internal/dao/api_token_test.go](internal/dao/api_token_test.go)
- [internal/dao/canvas_template_seed.go](internal/dao/canvas_template_seed.go)
- [internal/dao/canvas_template_seed_test.go](internal/dao/canvas_template_seed_test.go)
- [internal/dao/conversation_history_benchmark_test.go](internal/dao/conversation_history_benchmark_test.go)
- [internal/dao/memory.go](internal/dao/memory.go)
- [internal/dao/search.go](internal/dao/search.go)
- [internal/dao/search_test.go](internal/dao/search_test.go)
- [internal/dao/user_canvas.go](internal/dao/user_canvas.go)
- [internal/dao/user_canvas_test.go](internal/dao/user_canvas_test.go)
- [internal/entity/api_for_conversation.go](internal/entity/api_for_conversation.go)
- [internal/entity/api_token.go](internal/entity/api_token.go)
- [internal/entity/canvas.go](internal/entity/canvas.go)
- [internal/entity/tenant.go](internal/entity/tenant.go)
- [internal/entity/user_tenant.go](internal/entity/user_tenant.go)
- [internal/handler/agent.go](internal/handler/agent.go)
- [internal/handler/agent_openai.go](internal/handler/agent_openai.go)
- [internal/handler/agent_test.go](internal/handler/agent_test.go)
- [internal/handler/memory.go](internal/handler/memory.go)
- [internal/handler/memory_message_test.go](internal/handler/memory_message_test.go)
- [internal/handler/search.go](internal/handler/search.go)
- [internal/handler/session_history_test.go](internal/handler/session_history_test.go)
- [internal/permission/database_source.go](internal/permission/database_source.go)
- [internal/permission/types.go](internal/permission/types.go)
- [internal/service/agent.go](internal/service/agent.go)
- [internal/service/agent_deferred_failure_test.go](internal/service/agent_deferred_failure_test.go)
- [internal/service/agent_run_e2e_test.go](internal/service/agent_run_e2e_test.go)
- [internal/service/agent_sessions.go](internal/service/agent_sessions.go)
- [internal/service/agent_test.go](internal/service/agent_test.go)
- [internal/service/bot_completion.go](internal/service/bot_completion.go)
- [internal/service/bot_completion_history_test.go](internal/service/bot_completion_history_test.go)
- [internal/service/memory.go](internal/service/memory.go)
- [internal/service/memory_extractor.go](internal/service/memory_extractor.go)
- [internal/service/memory_extractor_test.go](internal/service/memory_extractor_test.go)
- [internal/service/memory_message_owner_tenant_test.go](internal/service/memory_message_owner_tenant_test.go)
- [internal/service/memory_message_service.go](internal/service/memory_message_service.go)
- [internal/service/memory_message_service_test.go](internal/service/memory_message_service_test.go)
- [internal/service/memory_message_test.go](internal/service/memory_message_test.go)
- [internal/service/search.go](internal/service/search.go)
- [internal/service/search_active_tenant_test.go](internal/service/search_active_tenant_test.go)
- [internal/service/search_test.go](internal/service/search_test.go)

</details>



## Purpose and Scope

This page documents the technical details of RAGFlow's Agent, Bot, and Memory APIs. It covers:

- The Agent and Canvas REST endpoints for lifecycle management, workspace orchestration, and secure multi-tenant access control via `service.AgentService` and `dao.UserCanvasDAO`.
- Bot completion routes supporting chatbots, agent bots, and search bots via `service.BotService` with Server-Sent Events (SSE) streaming responses using `service.ChatbotSSEFrame`.
- The persistent Memory subsystem REST API handling memory configuration, persistent storage, semantic extraction, and asynchronous task orchestration.

Sources:  
[internal/service/agent.go:71-95](), [internal/dao/user_canvas.go:70-109](), [internal/handler/agent.go:73-120](), [internal/service/bot_completion.go:58-179](), [internal/service/agent_sessions.go:43-62]()

---

## Agent and Canvas APIs

### Overview

The agent subsystem revolves around the `entity.UserCanvas` entity, which represents visual workflow canvases, often called agents. These canvases are versioned to support iterative development, experimentation, and publishing. An agent is a composable graph of components orchestrated by the internal canvas runtime.

### Key Components and Data Flow

- **AgentService**: The primary service managing agent lifecycle, permissions, and execution orchestration [internal/service/agent.go:71-141]().
  - `LoadCanvasByID(ctx, canvasID)` securely loads an agent canvas with tenant-aware access control [internal/service/agent.go:76-78]().
  - `RunAgent(ctx, canvasID, sessionID, version, userInput, files)` executes an agent workflow, returning a channel streaming `canvas.RunEvent` messages [internal/service/agent.go:90-97]().
  - Context helpers like `WithAgentSessionID` and `WithOpenAICompatMessages` inject execution metadata without breaking public method signatures [internal/service/agent.go:107-155]().

- **UserCanvasDAO**: Handles database-level access and CRUD operations on the `user_canvas` and `user_canvas_version` tables, enforcing tenant isolation [internal/dao/user_canvas.go:70-128]().

- **AgentHandler**: Implements REST HTTP endpoints for agent management and runtime execution. It delegates business logic to `AgentService` and formats SSE streams [internal/handler/agent.go:76-128]().

### Diagram: Agent API Natural Language Space to Code Entity Space

```mermaid
graph TD
  ClientRequest["HTTPAPIRequest"] --> AgentHandler["handler.AgentHandler (internal/handler/agent.go)"]
  AgentHandler --> AgentService["service.AgentService (internal/service/agent.go)"]
  AgentService --> UserCanvasDAO["dao.UserCanvasDAO (internal/dao/user_canvas.go)"]
  AgentService --> CanvasRunner["canvas.Runner (internal/agent/canvas/runner.go)"]
  UserCanvasDAO --> UserCanvasDB["entity.UserCanvas"]
  CanvasRunner --> ComponentRegistry["ComponentRegistry (internal/agent/component)"]
  AgentService --> DeltaEmitter["service.agentMessageDeltaEmitter (internal/service/agent.go)"]
```

Sources:  
[internal/service/agent.go:71-203](), [internal/dao/user_canvas.go:70-128](), [internal/handler/agent.go:73-128]()

---

## Bot Completion APIs

### Overview

RAGFlow supports multiple chat-based bot variants — traditional chatbots, agentbots, and searchbots — using a unified completion streaming mechanism coordinated by `service.BotService`.

### Core Structures and Functions

- **ChatbotSSEFrame**: Defines the JSON payload structure for SSE frames sent to clients during chat/bot completions [internal/service/bot_completion.go:55-82](). Key fields include `answer`, `reference`, `session_id`, `start_to_think`, and `end_to_think`.
- `WriteChatbotFrame(w, frame)`: Serializes a single SSE JSON frame, flushes the response writer, and sanitizes internal error details [internal/service/bot_completion.go:93-157]().
- `WriteDoneFrame(w)`: Emits the completion marker followed by the OpenAI-style `data: [DONE]` terminator [internal/service/bot_completion.go:163-174]().
- **BotService**: Coordinates chatbot and agentbot metadata queries and completion routing [internal/service/bot.go:46-64]().
- **BotHandler**: Handles HTTP routing and binding for `/api/v1/chatbots/*` and `/api/v1/agentbots/*` endpoints [internal/handler/bot.go:30-57]().

### Diagram: Bot Completion Natural Language Space to Code Entity Space

```mermaid
graph TD
  BotClient["BotClientJSOrSDK"] --> BotHandler["handler.BotHandler (internal/handler/bot.go)"]
  BotHandler --> BotService["service.BotService (internal/service/bot.go)"]
  BotService --> ChatSessionDAO["dao.ChatSessionDAO (internal/dao/chat.go)"]
  BotService --> AgentService["service.AgentService (internal/service/agent.go)"]
  BotService --> ChatPipelineService["service.ChatPipelineService (internal/service/chat.go)"]
  ChatPipelineService --> SSEWriter["service.WriteChatbotFrame (internal/service/bot_completion.go)"]
```

Sources:  
[internal/service/bot_completion.go:58-191](), [internal/service/bot.go:46-64](), [internal/handler/bot.go:30-121]()

---

## Memory System APIs

### Overview

RAGFlow’s memory subsystem maintains persistent agent and chat memories across four types: **raw**, **semantic**, **episodic**, and **procedural**.

### Memory Configuration and Extraction

- **MemoryHandler**: Exposes REST endpoints for memory CRUD operations and filtered listings [internal/handler/memory.go:39-202]().
- **MemoryService**: Implements business logic, tenant permission checks, and DAO coordination [internal/service/memory.go:108-183]().
- **MemoryMessageService**: Coordinates message persistence, unique ID generation via Redis, transactional state writes, embedding generation, and NATS task publishing [internal/service/memory_message_service.go:104-149]().
- **MemoryExtractor**: Handles asynchronous worker logic to process memory extraction tasks via LLMs [internal/service/memory_extractor.go:17-163]().

### Diagram: Memory System Architecture

```mermaid
sequenceDiagram
  participant Client as APIClient
  participant Handler as handler.MemoryHandler
  participant Service as service.MemoryService
  participant MsgService as service.MemoryMessageService
  participant DAO as dao.MemoryTaskDAO
  participant NATS as engine.MessageQueue
  
  Client->>Handler: POST /api/v1/memories/messages
  Handler->>Service: SaveMemoryMessage(...)
  Service->>MsgService: ProcessMessage(...)
  MsgService->>DAO: InsertMemoryTaskAndUITask
  MsgService->>NATS: PublishAsyncExtractionTask
  MsgService-->>Client: ReturnTaskStatus
```

Sources:  
[internal/handler/memory.go:38-172](), [internal/service/memory.go:108-183](), [internal/service/memory_message_service.go:104-149](), [internal/service/memory_extractor.go:130-163]()

---

## Summary

| API Area             | Key Service / Handler           | Main Database Entity           | Protocol Notes                   |
|----------------------|--------------------------------|-------------------------------|----------------------------------|
| Agent Canvas         | `AgentService`, `AgentHandler` | `UserCanvas`, `UserCanvasVersion` | SSE streaming RunEvent messaging |
| Bot Completion       | `BotService`, `ChatbotSSEFrame`| `API4Conversation`, `ChatSession` | Python-compatible SSE frames      |
| Memory System        | `MemoryService`, `MemoryHandler`| `Memory`, `MemoryTask`          | JSON REST + NATS async task queue |

Sources:  
[internal/service/agent.go:71-95](), [internal/handler/agent.go:73-120](), [internal/service/bot_completion.go:58-179](), [internal/service/bot.go:46-64](), [internal/service/memory.go:108-183](), [internal/handler/memory.go:38-172]()

---

# Page: System Status and Health Monitoring

# System Status and Health Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ragflow_server.go](cmd/ragflow_server.go)
- [cmd/ragflow_server_deepdoc_test.go](cmd/ragflow_server_deepdoc_test.go)
- [conf/service_conf.yaml](conf/service_conf.yaml)
- [docker/service_conf.yaml.template](docker/service_conf.yaml.template)
- [internal/common/audit_test.go](internal/common/audit_test.go)
- [internal/common/ingest_log.go](internal/common/ingest_log.go)
- [internal/common/ingest_log_test.go](internal/common/ingest_log_test.go)
- [internal/common/model.go](internal/common/model.go)
- [internal/common/stub.go](internal/common/stub.go)
- [internal/deepdoc/parser/pdf/parser_concurrency.go](internal/deepdoc/parser/pdf/parser_concurrency.go)
- [internal/deepdoc/parser/pdf/parser_concurrency_test.go](internal/deepdoc/parser/pdf/parser_concurrency_test.go)
- [internal/deepdoc/parser/pdf/parser_parallel_test.go](internal/deepdoc/parser/pdf/parser_parallel_test.go)
- [internal/handler/system.go](internal/handler/system.go)
- [internal/ingestion/service/execute_memory_task_panic_test.go](internal/ingestion/service/execute_memory_task_panic_test.go)
- [internal/ingestion/service/execute_task_ack_test.go](internal/ingestion/service/execute_task_ack_test.go)
- [internal/ingestion/service/nil_database_guard_test.go](internal/ingestion/service/nil_database_guard_test.go)
- [internal/server/api/server.go](internal/server/api/server.go)
- [internal/server/bootstrap/runtime.go](internal/server/bootstrap/runtime.go)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/config/api_server_config.go](internal/server/config/api_server_config.go)
- [internal/server/config/base.go](internal/server/config/base.go)
- [internal/server/config/deepdoc_config_test.go](internal/server/config/deepdoc_config_test.go)
- [internal/server/config/ingest_log_config_test.go](internal/server/config/ingest_log_config_test.go)
- [internal/server/config/ingestor_config.go](internal/server/config/ingestor_config.go)
- [internal/server/config/ingestor_config_test.go](internal/server/config/ingestor_config_test.go)
- [internal/server/config/stub.go](internal/server/config/stub.go)
- [internal/server/config_getallconfigs_test.go](internal/server/config_getallconfigs_test.go)
- [internal/server/ingestor/server.go](internal/server/ingestor/server.go)
- [internal/service/system.go](internal/service/system.go)

</details>



## Purpose and Scope

This page documents RAGFlow’s system probes and operational introspection: lightweight health checks, dependency health aggregation, system configuration and version responses, runtime log-level control, environment-variable access, hardware metrics, and optional MCP server configuration. It focuses on the Go handler and service boundaries, configuration parsing, and the status aggregation mechanisms visible in the codebase. [internal/handler/system.go:29-39](), [internal/service/system.go:33-39](), [conf/service_conf.yaml:13-25]()

Sources: [internal/handler/system.go:29-39](), [internal/service/system.go:33-39](), [conf/service_conf.yaml:13-25]()

---

## Health Check Endpoints

`SystemHandler` implements `Ping`, `Health`, and `Healthz`. `Ping` returns the plain-text response `pong` with HTTP 200; `Health` returns JSON with `"status": "ok"`; and `Healthz` calls `SystemService.Healthz` with the request context, returning its result with HTTP 200 when all checks pass and HTTP 500 otherwise. [internal/handler/system.go:29-67]()

The handler comments identify the documented routes for ping, system configuration, and version. [internal/handler/system.go:41-47](), [internal/handler/system.go:69-76](), [internal/handler/system.go:105-113]()

| Handler method | Behavior | Route documented in source |
|---|---|---|
| `Ping` | Plain-text `pong`, HTTP 200 | `GET /v1/system/ping` [internal/handler/system.go:41-50]() |
| `Health` | JSON `{"status":"ok"}`, HTTP 200 | Liveness probe handler [internal/handler/system.go:52-57]() |
| `Healthz` | Dependency-health JSON; HTTP 500 if any check fails | `Healthz` service integration [internal/handler/system.go:59-67]() |
| `GetConfig` | System configuration response | `GET /api/v1/system/config` [internal/handler/system.go:69-85]() |
| `GetVersion` | Returns the version value from the service response | `GET /v1/system/version` [internal/handler/system.go:105-117]() |

### Request and Response Flow

**Diagram: From system probe to handler and service entities**

```mermaid
flowchart LR
  Client["HTTP client"]
  Ping["SystemHandler_Ping"]
  Health["SystemHandler_Health"]
  Healthz["SystemHandler_Healthz"]
  Service["SystemService_Healthz"]
  Response["HTTP response"]

  Client -->|"GET /v1/system/ping"| Ping
  Client -->|"health probe"| Health
  Client -->|"dependency health probe"| Healthz
  Healthz -->|"request context"| Service
  Ping -->|"200 pong"| Response
  Health -->|"200 status ok"| Response
  Service -->|"result and allOK"| Healthz
  Healthz -->|"200 or 500 JSON"| Response
```

Sources: [internal/handler/system.go:41-67](), [internal/service/system.go:63-76]()

---

## Component Status Aggregation

`SystemService.GetStatus` assembles a `StatusResponse` containing status objects for the document engine, storage, database, and Redis, plus `task_executor_heartbeats`. Each component status is represented as a `ComponentStatus` map. The document-engine, storage, and database checks include a configured type, a `green` or `red` status, elapsed execution time in milliseconds, and an error field when the check fails. [internal/service/system.go:88-109](), [internal/service/system.go:111-225]()

| Component | Check behavior visible in the supplied source |
|---|---|
| Document engine | Reads the configured engine type, checks that `engine.Get()` is initialized, then calls `Ping` with a five-second timeout. [internal/service/system.go:111-145]() |
| Storage | Reads the configured storage type, checks that a storage instance exists, then calls its `Health` method with a five-second timeout. [internal/service/system.go:147-182]() |
| Database | Reads the configured database type, checks `dao.DB`, obtains the underlying SQL connection, and calls `PingContext`. [internal/service/system.go:184-225]() |
| Redis/Kvrocks | Obtains `kvrocks.Get()` and reports an uninitialized client as red. [internal/service/system.go:227-235]() |

The `HealthzResponse` and `StatusResponse` are distinct response structures. `HealthzResponse` provides top-level dependency status codes, an overall status string, and optional `_meta` details; `StatusResponse` uses per-component maps and includes task-executor heartbeats. [internal/service/system.go:63-76](), [internal/service/system.go:91-98]()

### Dependency Check Data Flow

**Diagram: GetStatus aggregation and concrete check entities**

```mermaid
flowchart TB
  Caller["SystemHandler_GetStatus"]
  GetStatus["SystemService_GetStatus"]
  Doc["getDocEngineStatus"]
  Store["getStorageStatus"]
  Database["getDatabaseStatus"]
  Redis["getRedisStatus"]
  Heartbeats["getTaskExecutorHeartbeats"]
  Engine["engine_Get and DocEngine_Ping"]
  Storage["storage_GetStorageFactory and Health"]
  DAO["dao_DB and sqlDB_PingContext"]
  Kvrocks["kvrocks_Get"]
  Result["StatusResponse"]

  Caller -->|"calls with request context"| GetStatus
  GetStatus --> Doc
  GetStatus --> Store
  GetStatus --> Database
  GetStatus --> Redis
  GetStatus --> Heartbeats
  Doc --> Engine
  Store --> Storage
  Database --> DAO
  Redis --> Kvrocks
  Doc --> Result
  Store --> Result
  Database --> Result
  Redis --> Result
  Heartbeats --> Result
```

Sources: [internal/handler/system.go:87-103](), [internal/service/system.go:88-109](), [internal/service/system.go:111-225](), [internal/service/system.go:227-235]()

---

## Configuration and Version Endpoints

`SystemHandler.GetConfig` delegates to `SystemService.GetConfig`. The service returns `registerEnabled` and `disablePasswordLogin`, derived from the global server configuration; handler errors produce an HTTP 500 response, while successful results use the standard success response. [internal/handler/system.go:69-85](), [internal/service/system.go:42-55]()

`SystemHandler.GetVersion` calls `SystemService.GetVersion`, then returns the `Version` field from the response. The service obtains the version and type using `common.GetRAGFlowVersion` and `common.GetRAGFlowType`. [internal/handler/system.go:105-117](), [internal/service/system.go:57-86]()

| Endpoint behavior | Service operation | Response data |
|---|---|---|
| System configuration | `SystemService.GetConfig` reads `server.GetConfig()` | `registerEnabled`, `disablePasswordLogin` [internal/service/system.go:42-55]() |
| Version | `SystemService.GetVersion` reads common version/type values | Service response contains `version` and `type`; handler returns `version` [internal/service/system.go:57-86](), [internal/handler/system.go:109-117]() |

Sources: [internal/handler/system.go:69-85](), [internal/handler/system.go:105-117](), [internal/service/system.go:42-86]()

---

## Runtime Variables and Environment Access

`ListEnvironments` delegates to `SystemService.ListEnvironments` and returns the resulting environment collection in a success response. If the service call fails, the handler returns a server error. [internal/handler/system.go:166-175]()

`GetHardwareInfo` invokes `utility.GetHardwareInfo` to retrieve system hardware statistics. [internal/handler/system.go:183-190]()

At the configuration layer, `GetAllConfigs` collects database and doc engine configuration instances for administrative inspection [internal/server/config.go:196-227](). The configuration loader uses Viper’s `RAGFLOW` prefix, maps dots to underscores, enables automatic environment lookup, reads the selected YAML file, and then parses configuration sections into the global config via `server.Init`. [internal/server/config.go:39-170]()

Sources: [internal/handler/system.go:166-190](), [internal/server/config.go:39-170](), [internal/server/config.go:196-227]()

---

## Log-Level Control

`GetLogLevel` returns the current global level in a `{"level": ...}` payload. `SetLogLevel` binds a JSON request with a required `level`; `pkg_name` is accepted for compatibility but ignored. Invalid levels return a data error. On a valid request, the handler calls `common.SetLogLevel` and, when a server config exists, updates it with `config.SetLogLevel`. [internal/handler/system.go:119-164]()

| Handler | Input or output | Operational effect |
|---|---|---|
| `GetLogLevel` | Returns `{"level": common.GetLogLevel()}` within the success response. [internal/handler/system.go:119-127]() | Reads the current global log level. |
| `SetLogLevel` | Requires `level`; accepts but ignores `pkg_name`. [internal/handler/system.go:129-146]() | Changes the common logger level and updates the server config when initialized. [internal/handler/system.go:147-164]() |

Sources: [internal/handler/system.go:119-164]()

---

## MCP Server Exposure

MCP exposure is configured as an optional standalone listener for the Go API server. The configuration examples document `enabled`, `host`, `port`, `launch_mode`, `host_api_key`, SSE and Streamable HTTP transport toggles, and `json_response`. Comments state that `RAGFLOW_MCP_*` environment variables override these settings. [conf/service_conf.yaml:13-25](), [docker/service_conf.yaml.template:13-25]()

`MCPAllowPrivateHosts` provides nil-safe checking against global configuration settings to determine if self-hosted MCP servers on private networks are permitted. [internal/server/config.go:182-191]()

| Configuration field | Meaning stated in the configuration comments |
|---|---|
| `mcp.enabled` | Enables the optional listener when set to true. [conf/service_conf.yaml:13-17]() |
| `mcp.host`, `mcp.port` | Listener address; Docker templates note port publishing requirements. [docker/service_conf.yaml.template:15-18]() |
| `mcp.launch_mode` | `host` means each client supplies its own RAGFlow API key; `self-host` gives clients the same identity. [conf/service_conf.yaml:19-22]() |
| `mcp.host_api_key` | Host identity key setting for self-host mode. [conf/service_conf.yaml:19-22]() |
| `mcp.transport_sse_enabled` | Controls `/sse` and `/messages/` transport endpoints. [conf/service_conf.yaml:23]() |
| `mcp.transport_streamable_enabled` | Controls the `/mcp` endpoint. [conf/service_conf.yaml:24]() |
| `mcp.json_response` | Selects JSON responses; setting it false streams Streamable HTTP responses. [conf/service_conf.yaml:25]() |

### MCP Configuration Path

**Diagram: Configuration names mapped to MCP settings**

```mermaid
flowchart LR
  YAML["service_conf_yaml_mcp"]
  Template["docker_service_conf_yaml_template_mcp"]
  Env["RAGFLOW_MCP_EnvVars"]
  Listener["Optional_Go_API_MCP_Listener"]
  SSE["sse_and_messages_endpoints"]
  Streamable["mcp_streamable_endpoint"]

  YAML -->|"defines listener options"| Listener
  Template -->|"defines deployment options"| Listener
  Env -->|"overrides settings"| Listener
  Listener -->|"SSE transport toggle"| SSE
  Listener -->|"Streamable HTTP toggle"| Streamable
```

Sources: [conf/service_conf.yaml:13-25](), [docker/service_conf.yaml.template:13-25]()

---

## Operational Flow: Natural-Language Concepts to Code Entities

The following bridge diagram associates operational tasks with the concrete implementation symbols in the codebase, connecting natural language monitoring concepts directly to handler and service functions.

**Diagram: Operational monitoring concepts mapped to Go symbols**

```mermaid
flowchart LR
  Probe["Liveness_Probe"]
  Ping["SystemHandler_Ping"]
  Aggregate["Dependency_Health_Aggregation"]
  HealthzHandler["SystemHandler_Healthz"]
  HealthzService["SystemService_Healthz"]
  Status["SystemService_GetStatus"]
  EngineCheck["getDocEngineStatus"]
  StoreCheck["getStorageStatus"]
  DBCheck["getDatabaseStatus"]
  RedisCheck["getRedisStatus"]
  LogControl["Runtime_LogLevel_Control"]
  SetLog["SystemHandler_SetLogLevel"]
  EnvList["Runtime_Environment_Listing"]
  ListEnv["SystemHandler_ListEnvironments"]

  Probe -->|"GET /v1/system/ping"| Ping
  Aggregate --> HealthzHandler
  HealthzHandler --> HealthzService
  Aggregate --> Status
  Status --> EngineCheck
  Status --> StoreCheck
  Status --> DBCheck
  Status --> RedisCheck
  LogControl --> SetLog
  EnvList --> ListEnv
```

Sources: [internal/handler/system.go:41-67](), [internal/handler/system.go:119-175](), [internal/service/system.go:88-235]()

---

## Component Dependency Architecture

This second bridge diagram maps backend subsystem dependencies to their respective Go package initialization and dao verification functions.

**Diagram: Subsystem health checks to Go code entities**

```mermaid
flowchart TB
  SysSvc["SystemService"]
  DocCheck["SystemService_getDocEngineStatus"]
  StoreCheck["SystemService_getStorageStatus"]
  DBCheck["SystemService_getDatabaseStatus"]
  RedisCheck["SystemService_getRedisStatus"]
  EnginePkg["engine_Get"]
  StoragePkg["storage_GetStorageFactory"]
  DaoPkg["dao_DB"]
  RedisPkg["kvrocks_Get"]

  SysSvc --> DocCheck
  SysSvc --> StoreCheck
  SysSvc --> DBCheck
  SysSvc --> RedisCheck
  DocCheck -->|"calls Ping"| EnginePkg
  StoreCheck -->|"calls Health"| StoragePkg
  DBCheck -->|"calls PingContext"| DaoPkg
  RedisCheck -->|"obtains client"| RedisPkg
```

Sources: [internal/service/system.go:111-235]()

---

## Summary

RAGFlow’s system monitoring surface includes lightweight `Ping` and `Health` handlers, a dependency-oriented `Healthz` handler, and a comprehensive `GetStatus` service response. Configuration and version responses are managed via `SystemService`; log-level changes are applied at runtime; environment and hardware introspection are supported through `ListEnvironments` and `GetHardwareInfo`; and MCP listener options are fully configurable via YAML and environment variables. [internal/handler/system.go:41-190](), [internal/service/system.go:42-109](), [conf/service_conf.yaml:13-25]()

Sources: [internal/handler/system.go:41-190](), [internal/service/system.go:42-109](), [conf/service_conf.yaml:13-25]()

---

# Page: Chat Channel Integrations

# Chat Channel Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/all_models.json](conf/all_models.json)
- [conf/models/cheaperinference.json](conf/models/cheaperinference.json)
- [internal/channels/bootstrap.go](internal/channels/bootstrap.go)
- [internal/channels/bootstrap_test.go](internal/channels/bootstrap_test.go)
- [internal/channels/core/channel.go](internal/channels/core/channel.go)
- [internal/channels/dingtalk.go](internal/channels/dingtalk.go)
- [internal/channels/dingtalk_test.go](internal/channels/dingtalk_test.go)
- [internal/channels/discord.go](internal/channels/discord.go)
- [internal/channels/feishu.go](internal/channels/feishu.go)
- [internal/channels/feishu_test.go](internal/channels/feishu_test.go)
- [internal/channels/line.go](internal/channels/line.go)
- [internal/channels/line_test.go](internal/channels/line_test.go)
- [internal/channels/qqbot.go](internal/channels/qqbot.go)
- [internal/channels/qqbot_test.go](internal/channels/qqbot_test.go)
- [internal/channels/retry.go](internal/channels/retry.go)
- [internal/channels/telegram.go](internal/channels/telegram.go)
- [internal/channels/telegram_test.go](internal/channels/telegram_test.go)
- [internal/channels/wecom.go](internal/channels/wecom.go)
- [internal/channels/wecom_test.go](internal/channels/wecom_test.go)
- [internal/channels/wecom_webhook.go](internal/channels/wecom_webhook.go)
- [internal/channels/whatsapp-gateway/README.md](internal/channels/whatsapp-gateway/README.md)
- [internal/channels/whatsapp-gateway/auth.js](internal/channels/whatsapp-gateway/auth.js)
- [internal/channels/whatsapp-gateway/auth.test.js](internal/channels/whatsapp-gateway/auth.test.js)
- [internal/channels/whatsapp-gateway/index.js](internal/channels/whatsapp-gateway/index.js)
- [internal/dao/chat_channel.go](internal/dao/chat_channel.go)
- [internal/dao/chat_channel_test.go](internal/dao/chat_channel_test.go)
- [internal/entity/chat_channel.go](internal/entity/chat_channel.go)
- [internal/entity/models/cheaperinference.go](internal/entity/models/cheaperinference.go)
- [internal/entity/models/cheaperinference_test.go](internal/entity/models/cheaperinference_test.go)
- [internal/entity/models/cometapi_test.go](internal/entity/models/cometapi_test.go)
- [internal/entity/models/gitee_test.go](internal/entity/models/gitee_test.go)
- [internal/handler/chat_channel.go](internal/handler/chat_channel.go)
- [internal/handler/chat_channel_test.go](internal/handler/chat_channel_test.go)
- [internal/service/chat_channel.go](internal/service/chat_channel.go)
- [internal/service/chat_channel_agent.go](internal/service/chat_channel_agent.go)
- [internal/service/chat_channel_agent_test.go](internal/service/chat_channel_agent_test.go)
- [internal/service/chat_channel_test.go](internal/service/chat_channel_test.go)
- [internal/service/connector_google_oauth_test.go](internal/service/connector_google_oauth_test.go)
- [web/src/assets/svg/llm/cheaperinference.svg](web/src/assets/svg/llm/cheaperinference.svg)

</details>



This page documents the chat channel integration runtime in RAGFlow, which connects RAG agents, workflows, and dialogs to external communication platforms including Feishu, Discord, Telegram, WeChat, DingTalk, WhatsApp, Line, QQBot, and WeWork. It covers the core integration architecture, the reconciliation and bootstrap process, database persistence, binding validation, inbound message routing through the RAG/agent execution pipeline, and relevant classes and functions across the Go backend.

## Overview and Architecture

The chat channel integration system enables interactive communication between users and RAGFlow assistants over popular messaging platforms. It acts as a runtime bridging layer that maintains persistent channel configurations, dynamically manages listeners connecting to external chat services, and orchestrates message routing through RAGFlow's retrieval-augmented generation and agent execution pipelines.

### High-Level Data Flow

1.  **Configuration**: Tenants define chat channel configurations storing platform credentials, tokens, webhook settings, and associated dialog or agent bindings, persisted via `internal/dao/chat_channel.go` [internal/dao/chat_channel.go:10-81]().
2.  **Bootstrap & Reconciliation**: On server startup, `channels.Start` initializes a background runtime reconciler that periodically inspects active chat channels and manages their lifecycle [internal/channels/bootstrap.go:71-101]().
3.  **Binding Validation**: When creating or updating channels, `validateChannelBinding` ensures that `chat_id` and `agent_id` are mutually exclusive and checks appropriate permission scopes [internal/service/chat_channel_agent.go:35-57]().
4.  **Inbound Message Execution**: Incoming messages are mapped to sessions and processed either through traditional chat dialogs or via `ChatChannelService.handleChannelAgentMessage`, executing agent runs and streaming back responses [internal/service/chat_channel_agent.go:59-136]().

### System Architecture and Code Mapping Diagram

```mermaid
graph TD
    subgraph "BootstrapSpace"
        A["cmd/ragflow_server.go"] -->|Calls| B["channels.Start"]
        B --> C["channels.Runtime.Run"]
    end

    subgraph "ReconciliationSpace"
        C --> D["dao.ChatChannelDAO.ListActive"]
        D --> E["channels.desiredChannels"]
        E --> F["channels.Runtime.Reconcile"]
    end

    subgraph "ServiceAndExecutionSpace"
        F --> G["service.ChatChannelService"]
        G --> H["service.ChatChannelService.handleChannelAgentMessage"]
        H --> I["canvas.RunEventStream"]
    end
```

Sources: [internal/channels/bootstrap.go:71-166](), [internal/dao/chat_channel.go:76-81](), [internal/service/chat_channel.go:37-58](), [internal/service/chat_channel_agent.go:59-136]()

---

## The Reconciliation Loop and Bootstrap Process

To allow dynamic enabling, disabling, and updating of chat channel integrations without requiring server restarts, RAGFlow uses a robust reconciliation loop pattern implemented in `internal/channels/bootstrap.go`.

### Implementation Details

-   **Background Loop**: `channels.Start` spawns a background goroutine running `Runtime.Run`, which executes `Reconcile` at every `reconcileInterval` (10 seconds) [internal/channels/bootstrap.go:37-101]().
-   **Desired State Reduction**: `desiredChannels` queries active rows via `dao.ChatChannelDAO.ListActive`, extracting platform credentials and generating cryptographic fingerprints (`fingerprint()`) to detect configuration changes [internal/channels/bootstrap.go:213-228]().
-   **Exponential Backoff for Failures**: If starting a channel fails, `recordStartFailure` records the failure and computes an exponential backoff delay via `startRetryDelay` (bounded between 10 seconds and 5 minutes) to prevent tight failure loops [internal/channels/bootstrap.go:169-204]().
-   **Platform-specific Gateway Sync**: For platforms like WhatsApp, `syncWhatsAppGateway` reconciles external daemon processes alongside Go native polling loops [internal/channels/bootstrap.go:133-143]().

Sources: [internal/channels/bootstrap.go:37-228](), [internal/dao/chat_channel.go:76-81]()

---

## Data Model and Persistence

Chat channels are modeled as persistent database entities within the tenant isolation boundary via GORM mappings.

### Database Schema (`entity.ChatChannel`)

-   `ID`: Primary key UUID [internal/dao/chat_channel.go:16]().
-   `UserID` & `TenantID`: Scopes the channel to its owning user and tenant [internal/dao/chat_channel.go:38]().
-   `Name`: Display name validated against rune limits [internal/service/chat_channel.go:123-126]().
-   `Channel`: Platform identifier string (`feishu`, `discord`, `telegram`, `wechat`, `dingtalk`, `whatsapp`, `line`, `qqbot`, `wecom`) [internal/channels/bootstrap.go:135]().
-   `Config`: JSON map storing platform-specific credentials and settings [internal/service/chat_channel.go:133]().
-   `ChatID` & `AgentID`: Optional mutually exclusive targets routing inbound traffic to either a traditional dialog (`Chat`) or an advanced workflow canvas (`UserCanvas`) [internal/service/chat_channel_agent.go:42-45]().
-   `Status`: Integer status flag (`1` for active) [internal/dao/chat_channel.go:76-81]().

### DAO Operations (`dao.ChatChannelDAO`)

-   `Create`: Inserts a new channel row with a database transaction and permission ownership grants [internal/dao/chat_channel.go:16-18]().
-   `GetByID`: Retrieves a channel by ID [internal/dao/chat_channel.go:22-28]().
-   `UpdateByID` & `DeleteByID`: Enforces tenant matching to prevent cross-tenant write or delete operations [internal/dao/chat_channel.go:30-56]().
-   `ListByIDs`: Joins with `dialog` and `user_canvas` tables to fetch display metadata alongside permission-scoped IDs [internal/dao/chat_channel.go:58-74]().
-   `ListActive`: Returns all records where `status = 1` for the runtime reconciler [internal/dao/chat_channel.go:76-81]().

Sources: [internal/dao/chat_channel.go:10-81](), [internal/service/chat_channel.go:107-153]()

---

## Channel Binding and Agent Execution Pipeline

Inbound messages from chat channels can be bound either to a legacy dialog or a visual agent workflow.

### Binding Rules and Mutually Exclusive Targets

-   `validateChannelBinding` ensures that `chat_id` and `agent_id` cannot both be set on the same channel [internal/service/chat_channel_agent.go:42-45]().
-   Permission checks verify that the requesting tenant has `OperationUse` access on dialogs or `OperationRun` access on canvases (`UserCanvas`) [internal/service/chat_channel_agent.go:46-56]().

### Agent Message Execution

When an inbound message targets an agent workflow, `handleChannelAgentMessage` performs the following steps:
1.  Derives a stable session ID using `channelSessionID` [internal/service/chat_channel_agent.go:60]().
2.  Invokes `s.agentRunner.RunAgent(...)` to process the turn [internal/service/chat_channel_agent.go:66]().
3.  Consumes `canvas.RunEvent` items from the returned channel, filtering out thought blocks (`StartToThink`, `EndToThink`) and aggregating message content [internal/service/chat_channel_agent.go:80-107]().
4.  Handles `waiting_for_user` events (such as user fill-ups or prompt tips) and detects execution errors or cancellations [internal/service/chat_channel_agent.go:108-133]().

Sources: [internal/service/chat_channel_agent.go:17-136]()

---

## Platform Adapters and Runtime Integration

Chat channel adapters reside in `internal/channels/` and implement the `core.Channel` interface (`internal/channels/core/channel.go`), handling platform-specific protocols such as WebSocket gateways, long polling, or encrypted webhook ingestion.

-   **Telegram**: Uses long polling via `telegramChannel.run` and `callAPI` with offset tracking [internal/channels/telegram.go:115-241]().
-   **Discord**: Connects to the Discord Gateway via WebSocket, handling heartbeats, sequence IDs, and sharded chat workers [internal/channels/discord.go:135-239]().
-   **WeChat/WeCom**: Supports both webhook ingestion with AES decryption (`wecomChannel`) and WebSocket-based persistent connections [internal/channels/wecom.go:82-145]().

Sources: [internal/channels/telegram.go:51-120](), [internal/channels/discord.go:66-80](), [internal/channels/wecom.go:82-145]()

---

## Natural Language Space to Code Entity Bridge

The following diagram associates natural language concepts with their concrete Go code entities and package locations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Reconciler["Background Reconciler Loop"]
        NL_DAO["Chat Channel Database Store"]
        NL_Service["Chat Channel Business Logic"]
        NL_Handler["REST API Endpoints"]
        NL_Runner["Agent Workflow Runner"]
    end

    subgraph "CodeEntitySpace"
        CE_Reconcile["Runtime.Run (internal/channels/bootstrap.go)"]
        CE_DAO["ChatChannelDAO (internal/dao/chat_channel.go)"]
        CE_Service["ChatChannelService (internal/service/chat_channel.go)"]
        CE_Handler["ChatChannelHandler (internal/handler/chat_channel.go)"]
        CE_Runner["chatChannelAgentRunner (internal/service/chat_channel_agent.go)"]
    end

    NL_Reconciler --> CE_Reconcile
    NL_DAO --> CE_DAO
    NL_Service --> CE_Service
    NL_Handler --> CE_Handler
    NL_Runner --> CE_Runner
```

Sources: [internal/channels/bootstrap.go:70-101](), [internal/dao/chat_channel.go:10-81](), [internal/service/chat_channel.go:37-58](), [internal/service/chat_channel_agent.go:29-31]()

---

# Page: Skill Spaces and Skill Search

# Skill Spaces and Skill Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/file_commit.go](internal/dao/file_commit.go)
- [internal/engine/infinity/meta_filter.go](internal/engine/infinity/meta_filter.go)
- [internal/entity/file_commit.go](internal/entity/file_commit.go)
- [internal/handler/dataset_artifact.go](internal/handler/dataset_artifact.go)
- [internal/handler/file_commit.go](internal/handler/file_commit.go)
- [internal/handler/file_commit_test.go](internal/handler/file_commit_test.go)
- [internal/service/dataset_artifact_keyword_integration_test.go](internal/service/dataset_artifact_keyword_integration_test.go)
- [internal/service/dataset_artifact_service.go](internal/service/dataset_artifact_service.go)
- [internal/service/dataset_artifact_topic_test.go](internal/service/dataset_artifact_topic_test.go)
- [internal/service/dataset_structure_graph.go](internal/service/dataset_structure_graph.go)
- [internal/service/dataset_structure_graph_test.go](internal/service/dataset_structure_graph_test.go)
- [internal/service/file/file_commit.go](internal/service/file/file_commit.go)
- [internal/service/file/file_commit_authorization_test.go](internal/service/file/file_commit_authorization_test.go)
- [internal/service/file/file_commit_delete_test.go](internal/service/file/file_commit_delete_test.go)
- [internal/service/file/file_commit_page_test.go](internal/service/file/file_commit_page_test.go)
- [web/src/components/structure-graph/adapters.test.ts](web/src/components/structure-graph/adapters.test.ts)
- [web/src/components/structure-graph/adapters.tsx](web/src/components/structure-graph/adapters.tsx)
- [web/src/components/structure-graph/mindmap-g6-graph/index.tsx](web/src/components/structure-graph/mindmap-g6-graph/index.tsx)
- [web/src/components/structure-graph/timeline-x6-graph/hooks/use-x6-graph.ts](web/src/components/structure-graph/timeline-x6-graph/hooks/use-x6-graph.ts)
- [web/src/locales/ar.ts](web/src/locales/ar.ts)
- [web/src/locales/bg.ts](web/src/locales/bg.ts)
- [web/src/locales/de.ts](web/src/locales/de.ts)
- [web/src/locales/en.ts](web/src/locales/en.ts)
- [web/src/locales/es.ts](web/src/locales/es.ts)
- [web/src/locales/fr.ts](web/src/locales/fr.ts)
- [web/src/locales/id.ts](web/src/locales/id.ts)
- [web/src/locales/it.ts](web/src/locales/it.ts)
- [web/src/locales/ja.ts](web/src/locales/ja.ts)
- [web/src/locales/ko.ts](web/src/locales/ko.ts)
- [web/src/locales/pt-br.ts](web/src/locales/pt-br.ts)
- [web/src/locales/ru.ts](web/src/locales/ru.ts)
- [web/src/locales/tr.ts](web/src/locales/tr.ts)
- [web/src/locales/vi.ts](web/src/locales/vi.ts)
- [web/src/locales/zh-traditional.ts](web/src/locales/zh-traditional.ts)
- [web/src/locales/zh.ts](web/src/locales/zh.ts)
- [web/src/pages/chunk/representation/hooks/use-graph-entity-search.test.ts](web/src/pages/chunk/representation/hooks/use-graph-entity-search.test.ts)
- [web/src/pages/chunk/representation/hooks/use-graph-entity-search.ts](web/src/pages/chunk/representation/hooks/use-graph-entity-search.ts)
- [web/src/pages/chunk/representation/hooks/use-selected-template.ts](web/src/pages/chunk/representation/hooks/use-selected-template.ts)
- [web/src/pages/dataset/compilation/utils/skill-tree.ts](web/src/pages/dataset/compilation/utils/skill-tree.ts)

</details>



## Purpose and Scope  
This page provides a detailed technical overview of the skills subsystem within RAGFlow. It covers skill spaces, package formats (`SKILL.md` frontmatter, versioning, and validation), external skill hub sources, security scanning in the CLI module, the hybrid skill indexer and search services, harness middleware integration, and the React frontend components managing skills and files.

---

## 1. Skill Spaces and Data Access Layer  
Skill spaces represent isolated namespaces that organize collections of skills. They ensure namespace uniqueness and tenant-scoped access control.

- **Implementation Location:** Business logic resides in `internal/service/skill_space.go`, while persistence queries are executed via `internal/dao/skill_space.go`.
- **File Integration:** Under the tenant file manager (`internal/service/file/file_folder.go`), root initialization automatically provisions a dedicated `skills` folder (`initSkillsFolder`) [internal/service/file/file_folder.go:172-186]().
- **Routing:** API endpoints for search and skill execution are wired through `internal/router/router.go` and handled by `internal/handler/skill_search.go` [internal/router/router.go:46-46](), [internal/router/router.go:83-83](), [internal/router/router.go:119-119]().

### Data Flow Diagram: Skill Spaces & File Initialization

```mermaid
graph TD
    UI["web/src/pages/files/index.tsx"] -->|"ListFiles Request"| Router["internal/router/router.go"]
    Router -->|"Route Binding"| FileHandler["internal/handler/FileHandler"]
    FileHandler -->|"ListFilesForTenant"| FileSvc["internal/service/file/FileService"]
    FileSvc -->|"initSkillsFolder"| FileDao["internal/dao/FileDAO"]
    FileDao -->|"SQL Insert/Query"| DB["Database / MySQL"]
```

Sources: [internal/service/file/file_folder.go:172-186](), [internal/router/router.go:46-119]()

---

## 2. Skill Package Format, SKILL.md Frontmatter, and Versioning/Validation  
Skills are packaged as directories containing a mandatory `SKILL.md` file with YAML frontmatter metadata:

- `name`: Canonical skill name (lowercase, URL-safe).
- `version`: Semantic version string (e.g., `1.0.0`).
- `metadata`: Optional environment requirements, dependencies, and URLs.

### Validation Rules  
Skill packages undergo strict validation during import:
- Presence of `SKILL.md` (`missing_skill_md`) [web/src/locales/zh.ts:198-199]().
- Valid YAML frontmatter delimited by `---` lines (`invalid_frontmatter`) [web/src/locales/zh.ts:200-201]().
- Canonical name formatting (`invalid_name_format`) [web/src/locales/zh.ts:204-205]().
- Size limitations and elimination of junk files (e.g., `.DS_Store`) [web/src/locales/zh.ts:211-215]().

### Example SKILL.md Snippet:
```yaml
---
name: sample-analysis-skill
version: 1.0.0
metadata:
  requires:
    - python3
---
# Sample Skill Documentation
Provides domain-specific text analysis.
```

Sources: [web/src/locales/zh.ts:198-217]()

---

## 3. Skill Hub Sources and Security Scanner  
Skill packages can be fetched from external hubs or local filesystem paths via `internal/cli/` [internal/cli/user_command.go:1-50]().

### Security Scanner  
Before indexing, payloads pass through a security scanning pipeline that inspects files for:
- Unauthorized binary executables.
- Malicious shell scripts or suspicious code structures.

Packages failing security checks are rejected before entering the indexer.

### Skill Hub and Security Flow Diagram

```mermaid
graph TD
    Hub["internal/cli/filesystem/skill_hub/"] --> Scanner["Security & Payload Scanner"]
    Scanner -->|"Pass"| Store["internal/dao/SkillSearchDAO"]
    Scanner -->|"Fail"| Reject["Reject Package"]
```

Sources: [internal/cli/user_command.go:1-50]()

---

## 4. Skill Indexing and Search Engine  
Validated packages are indexed into the document store using configurations defined in `conf/skill_es_mapping.json`.

- **Indexer:** `internal/service/skill_indexer.go` parses metadata and documentation for vector embedding and tokenization.
- **Search Service:** `internal/service/skill_search.go` executes hybrid searches combining BM25 keyword matching with vector similarity.
- **Handlers:** `internal/handler/skill_search.go` exposes REST endpoints consumed by the frontend [internal/router/router.go:83-83]() [internal/router/router.go:119-119]().

### Skill Indexing Architecture

```mermaid
graph TD
    Pkg["Validated Skill Package"] --> Indexer["internal/service/skill_indexer.go"]
    Indexer --> Map["conf/skill_es_mapping.json"]
    Map --> ES["Elasticsearch / DocStore"]
```

Sources: [internal/router/router.go:83-119]()

---

## 5. Harness Skill Middleware Integration  
In the harness runtime (`internal/harness`), skill integration occurs through middleware:
- **Skill Middleware:** Intercepts agent loops to dynamically inject relevant skill tools and prompt contexts based on user queries.
- **Execution:** Triggers function calls and handles tool execution callbacks within the ReAct reasoning loop.

Sources: [internal/router/router.go:46-119]()

---

## 6. Frontend Skills UI and Localization  
The frontend file manager recognizes the `skills` folder and routes users to specialized views.

- **FilesTable & ActionCell:** Manage file and skill folder navigation, renaming, downloads, and deletion.
- **Localization:** Multi-language keys in `web/src/locales/en.ts` and `web/src/locales/zh.ts` support UI labels and validation messages.

Sources: [web/src/locales/zh.ts:198-217]()

---

## Supplementary Diagram 1: Natural Language Space to Code Entity Space (Search)

```mermaid
graph LR
    NL["User Natural Language Query"] --> Route["internal/router/Router.Setup"]
    Route --> Handler["internal/handler.SkillSearchHandler"]
    Handler --> Svc["internal/service.SkillSearchService"]
    Svc --> Dao["internal/dao.SkillSpaceDAO"]
    Dao --> DB["Database / MySQL"]
```

Sources: [internal/router/router.go:46-119]()

---

## Supplementary Diagram 2: Skill Folder Navigation to File Service Integration

```mermaid
graph LR
    UI["web/src/pages/files/FilesTable"] --> Nav["useNavigate('/files/skills')"]
    Nav --> Handler["internal/handler.FileHandler"]
    Handler --> Svc["internal/service.FileService"]
    Svc --> Init["initSkillsFolder"]
    Init --> Dao["internal/dao.FileDAO"]
```

Sources: [internal/service/file/file_folder.go:172-186](), [internal/router/router.go:46-119]()

---

## Summary Table: Key Components and Their Roles

| Component | Location | Responsibility |
| :--- | :--- | :--- |
| **Skill Space Service** | `internal/service/skill_space.go` | Namespace creation, validation, and permissions |
| **Skill DAO** | `internal/dao/skill_space.go` | Database persistence for skill spaces |
| **File Folder Service** | `internal/service/file/file_folder.go` [internal/service/file/file_folder.go:172-186]() | Root folder and `skills` folder initialization |
| **Skill Search Handler** | `internal/handler/skill_search.go` | REST API endpoints for skill search |
| **Skill Search Service** | `internal/service/skill_search.go` | Hybrid BM25 and vector search logic |
| **Router Binding** | `internal/router/router.go` [internal/router/router.go:83-119]() | Wire skill search handlers and endpoints |

Sources: [internal/service/file/file_folder.go:172-186](), [internal/router/router.go:83-119]()

---

# Page: Agent and Workflow System

# Agent and Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/canvas/runner.go](internal/agent/canvas/runner.go)
- [internal/dao/api_for_conversation.go](internal/dao/api_for_conversation.go)
- [internal/dao/api_token_test.go](internal/dao/api_token_test.go)
- [internal/dao/canvas_template_seed.go](internal/dao/canvas_template_seed.go)
- [internal/dao/canvas_template_seed_test.go](internal/dao/canvas_template_seed_test.go)
- [internal/dao/conversation_history_benchmark_test.go](internal/dao/conversation_history_benchmark_test.go)
- [internal/dao/user_canvas.go](internal/dao/user_canvas.go)
- [internal/dao/user_canvas_test.go](internal/dao/user_canvas_test.go)
- [internal/entity/api_for_conversation.go](internal/entity/api_for_conversation.go)
- [internal/entity/api_token.go](internal/entity/api_token.go)
- [internal/entity/canvas.go](internal/entity/canvas.go)
- [internal/entity/tenant.go](internal/entity/tenant.go)
- [internal/entity/user_tenant.go](internal/entity/user_tenant.go)
- [internal/handler/agent.go](internal/handler/agent.go)
- [internal/handler/agent_openai.go](internal/handler/agent_openai.go)
- [internal/handler/agent_test.go](internal/handler/agent_test.go)
- [internal/handler/session_history_test.go](internal/handler/session_history_test.go)
- [internal/permission/database_source.go](internal/permission/database_source.go)
- [internal/permission/types.go](internal/permission/types.go)
- [internal/service/agent.go](internal/service/agent.go)
- [internal/service/agent_deferred_failure_test.go](internal/service/agent_deferred_failure_test.go)
- [internal/service/agent_run_e2e_test.go](internal/service/agent_run_e2e_test.go)
- [internal/service/agent_sessions.go](internal/service/agent_sessions.go)
- [internal/service/agent_test.go](internal/service/agent_test.go)
- [internal/service/bot_completion.go](internal/service/bot_completion.go)
- [internal/service/bot_completion_history_test.go](internal/service/bot_completion_history_test.go)
- [web/src/constants/agent.tsx](web/src/constants/agent.tsx)
- [web/src/pages/agent/canvas/index.tsx](web/src/pages/agent/canvas/index.tsx)
- [web/src/pages/agent/canvas/node/dropdown/accordion-operators.tsx](web/src/pages/agent/canvas/node/dropdown/accordion-operators.tsx)
- [web/src/pages/agent/canvas/node/dropdown/next-step-dropdown.tsx](web/src/pages/agent/canvas/node/dropdown/next-step-dropdown.tsx)
- [web/src/pages/agent/constant/index.tsx](web/src/pages/agent/constant/index.tsx)
- [web/src/pages/agent/context.ts](web/src/pages/agent/context.ts)
- [web/src/pages/agent/form-sheet/form-config-map.tsx](web/src/pages/agent/form-sheet/form-config-map.tsx)
- [web/src/pages/agent/form/agent-form/tool-popover/tool-command.tsx](web/src/pages/agent/form/agent-form/tool-popover/tool-command.tsx)
- [web/src/pages/agent/form/tool-form/constant.tsx](web/src/pages/agent/form/tool-form/constant.tsx)
- [web/src/pages/agent/hooks/use-add-node.ts](web/src/pages/agent/hooks/use-add-node.ts)
- [web/src/pages/agent/hooks/use-agent-tool-initial-values.ts](web/src/pages/agent/hooks/use-agent-tool-initial-values.ts)
- [web/src/pages/agent/hooks/use-cache-chat-log.ts](web/src/pages/agent/hooks/use-cache-chat-log.ts)
- [web/src/pages/agent/hooks/use-show-drawer.tsx](web/src/pages/agent/hooks/use-show-drawer.tsx)
- [web/src/pages/agent/log-sheet/index.tsx](web/src/pages/agent/log-sheet/index.tsx)
- [web/src/pages/agent/log-sheet/tool-timeline-item.tsx](web/src/pages/agent/log-sheet/tool-timeline-item.tsx)
- [web/src/pages/agent/log-sheet/workflow-timeline.tsx](web/src/pages/agent/log-sheet/workflow-timeline.tsx)

</details>



The Agent and Workflow System is the core framework enabling visual creation and execution of AI-powered workflows and autonomous agents in RAGFlow. It integrates a visual canvas-based workflow design with a powerful Go-native runtime execution engine, supporting complex graph topologies, branching, loops, and multi-step reasoning. This system bridges the visual DSL-driven agent model with high-performance execution using the `eino` workflow framework [internal/service/agent.go:33-40]().

This system manages component orchestration, conversation state, variable resolution, and real-time streaming to achieve flexible and extensible agent behaviors. It also tightly interfaces with other subsystems including LLM integration ([LLM Integration System](#5)), REST API services ([Backend API System](#7)), and retrieval ([Retrieval and Search System](#9)).

The functional areas of the Agent and Workflow System are organized into several detailed child pages:

- [Canvas Engine and DSL](#8.1) — manages canvas DSL versions, JSON schema, canvas compile/decode, graph execution model, and workflow storage.
- [Component System Architecture](#8.2) — defines component base abstractions, parameter schemas and validation, registry and wiring, and backend/frontend form parity.
- [Built-in Components and Node Forms](#8.3) — describes standard components including LLM/Agent, Retrieval, Tool, Categorize, Message, Switch, Iteration, Invoke, Code, and Variable operations along with their canvas nodes and configuration forms.
- [Workflow Execution and Streaming](#8.4) — covers the eino-based scheduler, workflowx loop and parallel extensions, multibranch handling, SSE event generation, and frontend agent chat/debug streaming.
- [State and Variable Management](#8.5) — explains the `CanvasState` runtime, variable resolution with namespaces (`sys.*`, `env.*`, `component@output`), prompt editor integration, structured outputs, and global variables.
- [Agent Tools and ReAct Loop](#8.6) — details the internal agent tool registry with 20+ built-in tools, retrieval tool bridges, code execution sandbox tool, MCP tools, and the ReAct multi-step reasoning loop.
- [Canvas API, Templates and Management](#8.7) — provides canvas CRUD and versioning, agent sessions and logs, webhook integrations, sharing and embedding, and agent templates support on the frontend.

---

## Canvas DSL and Graph Model

At the heart of the system is a JSON-based Domain-Specific Language (DSL) persisted via `UserCanvasDAO` [internal/dao/user_canvas.go:70-76]() that describes AI workflows as directed acyclic graphs (DAGs). Each workflow, called a "canvas," contains nodes representing components, connected by edges forming execution paths that include conditionals, loops, and branches [web/src/pages/agent/canvas/index.tsx:86-114]().

The Go structure underlying this DSL is processed across packages such as `internal/agent/canvas` and `internal/service`. Nodes correspond to components defined in the component system; edges define upstream and downstream relations guiding execution order [internal/service/agent.go:76-97]().

### Natural Language to Code Entity Mapping: Canvas Model

```mermaid
graph TD
  subgraph "Natural Language Space"
    CanvasWorkflow["Visual Workflow Canvas (React)"]
    CanvasDSL["Serialized Canvas DSL (JSON)"]
    ExecutionPath["Execution Path (Graph Edges)"]
    CanvasWorkflow --> CanvasDSL
    CanvasDSL --> ExecutionPath
  end

  subgraph "Code Entity Space"
    UserCanvasDao["internal/dao/user_canvas.go::UserCanvasDAO"]
    AgentService["internal/service/agent.go::AgentService"]
    WorkflowRuntime["eino.compose.Workflow (runtime DAG)"]
    
    CanvasDSL --> UserCanvasDao
    UserCanvasDao --> AgentService
    AgentService --> WorkflowRuntime
  end
```

Sources: [internal/dao/user_canvas.go:70-113](), [internal/service/agent.go:76-97]()

For detailed DSL schemas, compilation steps, execution models, and workflow storage, see [Canvas Engine and DSL](#8.1).

---

## Component System Architecture

The component system provides modular units representing functional blocks or operations in workflows, such as LLM invocations, data retrieval, logic switches, and agent nodes [web/src/pages/agent/constant/index.tsx:62-71]().

Components are dynamically instantiated using a registry pattern. Each component defines parameter schemas that support validation, updating, and execution control [web/src/constants/agent.tsx:85-148]().

### Core Component Base

- `Operator` enum — defines standard operator types such as `Begin`, `Retrieval`, `Categorize`, `Message`, and `Switch` [web/src/constants/agent.tsx:85-148]().
- Component forms and node bindings — manage discrete execution units, input-output transformations, and state persistence across frontend components [web/src/pages/agent/canvas/index.tsx:86-114]().

### Natural Language to Code Entity Mapping: Component System

```mermaid
graph TD
  subgraph "Natural Language Space"
    ComponentDef["Visual Component Definition"]
    ParamValidation["Parameter Schema and Validation"]
    ExecutionLifecycle["Component Execution Lifecycle"]
    ComponentDef --> ParamValidation
    ParamValidation --> ExecutionLifecycle
  end

  subgraph "Code Entity Space"
    OperatorEnum["web/src/constants/agent.tsx::Operator"]
    InitialValues["web/src/pages/agent/constant/index.tsx::initialRetrievalValues"]
    NodeRegistry["web/src/pages/agent/canvas/index.tsx::nodeTypes"]

    ParamValidation --> OperatorEnum
    ExecutionLifecycle --> InitialValues
    InitialValues --> NodeRegistry
  end
```

Sources: [web/src/pages/agent/constant/index.tsx:58-112](), [web/src/constants/agent.tsx:85-148](), [web/src/pages/agent/canvas/index.tsx:86-114]()

For full component design, parameter schemas, dynamic registries, and backend/frontend form parity, see [Component System Architecture](#8.2).

---

## Built-in Components and Node Forms

RAGFlow provides a rich set of built-in components covering essential AI workflow patterns:

- **LLM / Agent** — text generation, multi-turn dialogues, reasoning [web/src/pages/agent/constant/index.tsx:62-71]().
- **Retrieval** — vector and keyword search over indexed datasets or memory [web/src/pages/agent/constant/index.tsx:83-112]().
- **Tool** — invocation of external or internal tools (30+ tool types) [web/src/pages/agent/constant/index.tsx:62-71]().
- **Categorize, Message** — data grouping and chat output formatting [web/src/pages/agent/constant/index.tsx:118-133]().
- **Switch, Iteration, Loop** — control flow structures [web/src/pages/agent/canvas/index.tsx:86-114]().
- **Invoke, Code, Variable Ops** — custom code execution and variable management [web/src/pages/agent/canvas/index.tsx:86-114]().

Each component corresponds to a node type on the visual canvas and is backed by configuration mappings enabling rich parameter editing [web/src/pages/agent/canvas/index.tsx:86-114]().

Sources: [web/src/pages/agent/constant/index.tsx:62-133](), [web/src/pages/agent/canvas/index.tsx:86-114]()

For a comprehensive list, parameter configurations, and UI node forms, see [Built-in Components and Node Forms](#8.3).

---

## Workflow Execution and Streaming

The execution engine evaluates visual canvas workflows as directed graphs, respecting concurrency, loops, and branches [internal/service/agent.go:90-97]().

- The core execution is implemented using the **eino** framework, a Go-native composable workflow engine supporting DAGs with lifecycle hooks [internal/service/agent.go:33-40]().
- Execution nodes invoke their corresponding component's logic, yielding streaming responses like partial LLM outputs or token deltas [internal/service/agent.go:165-203]().
- Streaming is delivered via Server-Sent Events (SSE) using specialized emitters like `agentMessageDeltaEmitter` and chatbot frame writers [internal/service/agent.go:172-185](), [internal/service/bot_completion.go:93-157](), enabling real-time chat and debugging experiences.

### Workflow Execution Flow

```mermaid
sequenceDiagram
  participant Frontend as Agent Canvas UI
  participant RESTAPI as Canvas REST API (internal/handler/agent.go)
  participant AgentService as AgentService (internal/service/agent.go)
  participant Workflow as eino.compose.Workflow
  participant Component as Component Instances

  Frontend->>RESTAPI: Run agent request
  RESTAPI->>AgentService: RunAgent(ctx, canvasID, ...)
  AgentService->>Workflow: Build workflow execution DAG
  Workflow->>Component: Execute node body / Invoke()
  Component-->>Workflow: Output events/results
  Workflow-->>AgentService: Streaming RunEvents
  AgentService-->>Frontend: SSE RunEvents stream
```

Sources: [internal/service/agent.go:90-97](), [internal/service/agent.go:172-185](), [internal/service/bot_completion.go:93-157]()

For details on the scheduler, parallel extensions, multibranch handling, and SSE generation, see [Workflow Execution and Streaming](#8.4).

---

## State and Variable Management

The runtime maintains a comprehensive state management layer across workflows:

- **Namespaces**:
  - `sys.*`: System variables like current query (`sys.query`), user ID (`sys.user_id`), conversation turns (`sys.conversation_turns`), files (`sys.files`), history (`sys.history`), and dates (`sys.date`) [web/src/constants/agent.tsx:46-53]().
  - `env.*`: User environment variables.
  - `component@outputKey`: Per-component outputs accessible by downstream nodes.
- Structured outputs and typed variables enable rich inter-component communication.

Sources: [web/src/constants/agent.tsx:46-53]()

For complete details on the `CanvasState` runtime and variable resolution, see [State and Variable Management](#8.5).

---

## Agent Tools and ReAct Loop

The agent leverages a tools ecosystem implementing the ReAct (Reasoning + Acting) pattern:

- Tools encapsulate external or internal functions triggered by the agent — retrieval access, code execution sandboxes, MCP protocol plugins, etc [web/src/pages/agent/constant/index.tsx:62-71]().
- An internal registry manages over 20 built-in tools, allowing dynamic lookup by name and instantiation during agent execution.
- The agent component composes LLM bundles and tool modules to form multi-step reasoning loops with observation and action cycles [internal/service/agent.go:40-45]().

Sources: [internal/service/agent.go:40-45](), [web/src/pages/agent/constant/index.tsx:62-71]()

For details on the tool registry, retrieval tool bridges, code sandbox, and the ReAct reasoning loop, see [Agent Tools and ReAct Loop](#8.6).

---

## Canvas API, Templates and Management

The Canvas API layer provides comprehensive REST handlers and backend services for managing agent canvases:

- CRUD operations and versioning for canvas documents with JSON DSL payloads via `UserCanvasDAO` [internal/dao/user_canvas.go:70-113]().
- Agent session logs and conversation histories via `ListAgentSessionsRequest` and related services [internal/service/agent_sessions.go:41-57]().
- REST endpoints exposed via `AgentHandler` for managing canvases, webhooks, and execution debugging [internal/handler/agent.go:75-108]().

Sources: [internal/dao/user_canvas.go:70-113](), [internal/handler/agent.go:75-108](), [internal/service/agent_sessions.go:41-57]()

For details on canvas CRUD, session management, webhooks, and agent templates, see [Canvas API, Templates and Management](#8.7).

---

## Summary

The Agent and Workflow System in RAGFlow offers an integrated environment for designing and running complex, AI-powered workflows using visual canvas editing backed by a robust Go-native runtime. It supports a variety of components, execution topologies including loops and branches, rich state and variable management, extensible tools, and real-time streaming interfaces.

For full technical details, please refer to the dedicated child pages:

- [Canvas Engine and DSL](#8.1)
- [Component System Architecture](#8.2)
- [Built-in Components and Node Forms](#8.3)
- [Workflow Execution and Streaming](#8.4)
- [State and Variable Management](#8.5)
- [Agent Tools and ReAct Loop](#8.6)
- [Canvas API, Templates and Management](#8.7)

---

# Page: Canvas Engine and DSL

# Canvas Engine and DSL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/canvas/runner.go](internal/agent/canvas/runner.go)
- [internal/agent/component/dynamic_params.go](internal/agent/component/dynamic_params.go)
- [internal/agent/component/dynamic_params_test.go](internal/agent/component/dynamic_params_test.go)
- [internal/agent/component/exesql_params.go](internal/agent/component/exesql_params.go)
- [internal/agent/component/exesql_params_test.go](internal/agent/component/exesql_params_test.go)
- [internal/agent/tool/http_helper.go](internal/agent/tool/http_helper.go)
- [internal/agent/tool/http_helper_test.go](internal/agent/tool/http_helper_test.go)
- [internal/agent/tool/querit_test.go](internal/agent/tool/querit_test.go)
- [internal/agent/tool/tool2component.go](internal/agent/tool/tool2component.go)
- [internal/dao/api_for_conversation.go](internal/dao/api_for_conversation.go)
- [internal/dao/api_token_test.go](internal/dao/api_token_test.go)
- [internal/dao/canvas_template_seed.go](internal/dao/canvas_template_seed.go)
- [internal/dao/canvas_template_seed_test.go](internal/dao/canvas_template_seed_test.go)
- [internal/dao/conversation_history_benchmark_test.go](internal/dao/conversation_history_benchmark_test.go)
- [internal/dao/user_canvas.go](internal/dao/user_canvas.go)
- [internal/dao/user_canvas_test.go](internal/dao/user_canvas_test.go)
- [internal/entity/api_for_conversation.go](internal/entity/api_for_conversation.go)
- [internal/entity/api_token.go](internal/entity/api_token.go)
- [internal/entity/canvas.go](internal/entity/canvas.go)
- [internal/entity/tenant.go](internal/entity/tenant.go)
- [internal/entity/user_tenant.go](internal/entity/user_tenant.go)
- [internal/handler/agent.go](internal/handler/agent.go)
- [internal/handler/agent_openai.go](internal/handler/agent_openai.go)
- [internal/handler/agent_test.go](internal/handler/agent_test.go)
- [internal/handler/session_history_test.go](internal/handler/session_history_test.go)
- [internal/ingestion/knowledge_compile/nav_lifecycle_test.go](internal/ingestion/knowledge_compile/nav_lifecycle_test.go)
- [internal/permission/database_source.go](internal/permission/database_source.go)
- [internal/permission/types.go](internal/permission/types.go)
- [internal/service/agent.go](internal/service/agent.go)
- [internal/service/agent_deferred_failure_test.go](internal/service/agent_deferred_failure_test.go)
- [internal/service/agent_run_e2e_test.go](internal/service/agent_run_e2e_test.go)
- [internal/service/agent_sessions.go](internal/service/agent_sessions.go)
- [internal/service/agent_test.go](internal/service/agent_test.go)
- [internal/service/bot_completion.go](internal/service/bot_completion.go)
- [internal/service/bot_completion_history_test.go](internal/service/bot_completion_history_test.go)
- [web/src/pages/agent/components/canvas-checklist.test.tsx](web/src/pages/agent/components/canvas-checklist.test.tsx)
- [web/src/pages/agent/components/canvas-checklist.tsx](web/src/pages/agent/components/canvas-checklist.tsx)
- [web/src/pages/agent/empty-dsl.ts](web/src/pages/agent/empty-dsl.ts)
- [web/src/pages/agent/hooks/use-run-preflight.test.ts](web/src/pages/agent/hooks/use-run-preflight.test.ts)
- [web/src/pages/agent/utils.test.ts](web/src/pages/agent/utils.test.ts)
- [web/src/pages/agent/utils/__tests__/canvas-checklist.test.ts](web/src/pages/agent/utils/__tests__/canvas-checklist.test.ts)
- [web/src/pages/agent/utils/canvas-checklist.ts](web/src/pages/agent/utils/canvas-checklist.ts)

</details>



Purpose and scope: This leaf page documents the RAGFlow Canvas Engine and DSL, covering v1/v2 schema structures, Go-based converters (`internal/agent/component/dynamic_params.go`), canvas compilation and decoding into Eino workflow topologies, graph execution models (`internal/agent/canvas`), dynamic checklist validation (`web/src/pages/agent/utils/canvas-checklist.ts`), and workflow storage and session persistence via DAO and service layers (`internal/dao/user_canvas.go`, `internal/service/agent.go`).

---

## Overview

The RAGFlow Canvas engine orchestrates visual AI workflows by mapping frontend-designed directed graphs into executable `compose.Workflow` topologies powered by CloudWeGo's Eino framework [internal/service/agent.go:37](). Workflows coordinate LLMs, retrieval tools, agents, and conditional branching, backed by relational storage through `UserCanvasDAO` (`internal/dao/user_canvas.go`) [internal/dao/user_canvas.go:70-76]() and execution runtimes managed by `AgentService` (`internal/service/agent.go`) [internal/service/agent.go:17-54](). Draft validations are enforced via `ValidateDraftDynamicEntries` and `ValidateDynamicEntries` (`internal/agent/component/dynamic_params.go`) [internal/agent/component/dynamic_params.go:17-29]().

Sources:
- [internal/service/agent.go:17-54]()
- [internal/dao/user_canvas.go:70-76]()
- [internal/agent/component/dynamic_params.go:17-29]()

---

## 1. Canvas DSL Structure and Conversion

### DSL Schema & Persistence
Canvases are stored as serialized JSON graphs within the database, managed by `UserCanvasDAO` (`internal/dao/user_canvas.go`) [internal/dao/user_canvas.go:70-76](). The DSL captures nodes (representing components like LLM, Message, Categorize, Agent) and edges connecting their inputs and outputs.
- **`UserCanvasDAO.Create` / `Update`**: Persist graph definitions, tags, and category metadata [internal/dao/user_canvas.go:78-103]().
- **Version Snapshots**: Managed via `UserCanvasVersion` entities, enabling workflow versioning and rollback capabilities.
- **Dynamic Parameter & Checklist Validation**: Parameter structures are validated for completeness and dynamic entry rules via `ValidateDynamicEntries` and `ValidateDraftDynamicEntries` in `internal/agent/component/dynamic_params.go` [internal/agent/component/dynamic_params.go:17-29](). On the frontend, graph checklists and issue collection are handled synchronously by `canvas-checklist.ts` [web/src/pages/agent/utils/canvas-checklist.ts:33-40]().

| Symbol | Location | Description |
| :--- | :--- | :--- |
| `UserCanvasDAO` | `internal/dao/user_canvas.go:70-76` | Data access object for agent canvases and DSL blobs |
| `Create` | `internal/dao/user_canvas.go:78-85` | Inserts new canvas definitions with tenant fallback |
| `GetByID` | `internal/dao/user_canvas.go:87-98` | Retrieves canvas records by unique identifier |
| `Update` | `internal/dao/user_canvas.go:100-103` | Saves updated graph DSL structures |
| `ValidateDynamicEntries` | `internal/agent/component/dynamic_params.go:17-20` | Rejects blank or invalid entries in repeatable parameters |
| `ValidateDraftDynamicEntries` | `internal/agent/component/dynamic_params.go:27-29` | Allows unfinished draft entries while enforcing basic structural rules |

Sources:
- [internal/dao/user_canvas.go:70-114]()
- [internal/agent/component/dynamic_params.go:17-54]()
- [web/src/pages/agent/utils/canvas-checklist.ts:33-40]()

---

## 2. Canvas Compilation to Eino Workflow

### Graph Execution Model & Node Bodies
The canvas compilation pipeline transforms the parsed DSL graph into an executable Eino workflow (`compose.Workflow`) located in `internal/agent/canvas/scheduler.go` [internal/agent/canvas/scheduler.go:1-35](). End-to-end integration tests validate this pipeline against real runner chains (`internal/service/agent_run_e2e_test.go`) [internal/service/agent_run_e2e_test.go:17-38]().

- **`BuildWorkflow`**: Parses nodes and edges, identifies legacy no-op components via `isLegacyNoOp`, and checks valid primitives through `isKnownPrimitive` [internal/agent/canvas/scheduler.go:101-134]().
- **State Handlers (`statePre` / `statePost`)**: Attached as node-level options (`GraphAddNodeOpt`), these hooks manage variable injection into the execution context and capture component outputs [internal/agent/canvas/scheduler.go:148-169]().
- **Loop and Branching Macro Expansion**: Complex control flows like iterations and conditional switches are expanded into sub-graphs or multibranch routers.

### Core Compilation Functions

| Symbol | Location | Description |
| :--- | :--- | :--- |
| `BuildWorkflow` | `internal/agent/canvas/scheduler.go` | Compiles DSL Canvas into an eino `compose.Workflow` |
| `isLegacyNoOp` | `internal/agent/canvas/scheduler.go:101-103` | Identifies legacy DSL v1 sentinel components routing to no-op echo bodies |
| `isKnownPrimitive` | `internal/agent/canvas/scheduler.go:114-134` | Validates supported component types during test compilation |
| `statePre` | `internal/agent/canvas/scheduler.go:148-169` | Injects upstream outputs and state namespaces into node inputs |

Sources:
- [internal/agent/canvas/scheduler.go:1-169]()
- [internal/service/agent_run_e2e_test.go:17-38]()

---

## 3. Workflow Storage, Versioning, and Execution Management

### Service & DAO Integration
Execution is driven by `AgentService` (`internal/service/agent.go`), which loads canvases, sets up execution metadata, and streams runtime events via channels [internal/service/agent.go:76-97]().
- **`RunAgent`**: Coordinates session initialization, message history loading, and graph execution.
- **Session Records**: Agent conversations are stored in `API4Conversation` and managed via helper methods in `internal/service/agent_sessions.go` [internal/service/agent_sessions.go:41-75]().
- **Webhook Integration**: `RunAgentWithWebhook` injects webhook payloads into the root context under `webhookPayloadKey`, allowing the `Begin` component to surface parameters as `state.Sys["webhook_payload"]` [internal/service/agent.go:56-97]().

Sources:
- [internal/service/agent.go:56-97]()
- [internal/service/agent_sessions.go:41-75]()

---

## 4. Natural Language Space to Code Entity Mapping Diagrams

### Diagram 1: DSL Storage and Workflow Compilation Pipeline

```mermaid
graph TD
  subgraph Natural_Language_Space["Natural Language Space"]
    NLCanvas["Agent Canvas Design"]
    NLParams["Component Parameter Config"]
  end

  subgraph Code_Entity_Space["Code Entity Space"]
    DAO["internal/dao/user_canvas.go:UserCanvasDAO"]
    UpdateMethod["internal/dao/user_canvas.go:Update"]
    DynParams["internal/agent/component/dynamic_params.go:ValidateDynamicEntries"]
    FrontendCheck["web/src/pages/agent/utils/canvas-checklist.ts"]
    Scheduler["internal/agent/canvas/scheduler.go:BuildWorkflow"]
    NodeBody["internal/agent/canvas/scheduler.go:statePre"]
  end

  NLCanvas --> DAO
  DAO --> UpdateMethod
  NLParams --> FrontendCheck
  FrontendCheck --> DynParams
  DynParams --> Scheduler
  Scheduler --> NodeBody
```

Sources:
- [internal/dao/user_canvas.go:70-103]()
- [internal/agent/component/dynamic_params.go:17-54]()
- [internal/agent/canvas/scheduler.go:101-169]()
- [web/src/pages/agent/utils/canvas-checklist.ts:33-40]()

---

### Diagram 2: Execution Engine and Parameter Validation Subsystem

```mermaid
graph TB
  subgraph Execution_Architecture["Execution Architecture"]
    AgentSvc["internal/service/agent.go:AgentService"]
    RunAgent["internal/service/agent.go:RunAgent"]
    WebhookRun["internal/service/agent.go:RunAgentWithWebhook"]
    SessionList["internal/service/agent_sessions.go:ListAgentSessions"]
    SchedulerRun["internal/agent/canvas/scheduler.go:BuildWorkflow"]
    E2ETest["internal/service/agent_run_e2e_test.go:TestRunAgent_RealCanvas_BeginMessage"]
  end

  AgentSvc --> RunAgent
  AgentSvc --> WebhookRun
  RunAgent --> SessionList
  RunAgent --> SchedulerRun
  SchedulerRun --> E2ETest
```

Sources:
- [internal/service/agent.go:56-97]()
- [internal/service/agent_sessions.go:41-75]()
- [internal/agent/canvas/scheduler.go:101-134]()
- [internal/service/agent_run_e2e_test.go:17-38]()

---

# Page: Component System Architecture

# Component System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/canvas/loop_subgraph.go](internal/agent/canvas/loop_subgraph.go)
- [internal/agent/canvas/multibranch.go](internal/agent/canvas/multibranch.go)
- [internal/agent/canvas/node_body.go](internal/agent/canvas/node_body.go)
- [internal/agent/canvas/scheduler.go](internal/agent/canvas/scheduler.go)
- [internal/agent/component/agent.go](internal/agent/component/agent.go)
- [internal/agent/component/agent_test.go](internal/agent/component/agent_test.go)
- [internal/agent/component/citation_sources.go](internal/agent/component/citation_sources.go)
- [internal/agent/component/citation_sources_test.go](internal/agent/component/citation_sources_test.go)
- [internal/agent/component/grounding_test.go](internal/agent/component/grounding_test.go)
- [internal/agent/component/llm.go](internal/agent/component/llm.go)
- [internal/agent/component/llm_test.go](internal/agent/component/llm_test.go)
- [internal/agent/component/message.go](internal/agent/component/message.go)
- [internal/agent/component/message_test.go](internal/agent/component/message_test.go)
- [internal/agent/runtime/context.go](internal/agent/runtime/context.go)
- [internal/entity/models/llm.go](internal/entity/models/llm.go)
- [internal/entity/models/llm_test.go](internal/entity/models/llm_test.go)
- [web/src/components/collapse.tsx](web/src/components/collapse.tsx)
- [web/src/components/ui/sheet.tsx](web/src/components/ui/sheet.tsx)
- [web/src/global.less](web/src/global.less)
- [web/src/pages/agent/form-sheet/next.tsx](web/src/pages/agent/form-sheet/next.tsx)
- [web/src/pages/agent/form/code-form/index.tsx](web/src/pages/agent/form/code-form/index.tsx)
- [web/src/pages/agent/form/code-form/next-variable.tsx](web/src/pages/agent/form/code-form/next-variable.tsx)
- [web/src/pages/agent/form/code-form/schema.ts](web/src/pages/agent/form/code-form/schema.ts)
- [web/src/pages/agent/form/code-form/use-values.ts](web/src/pages/agent/form/code-form/use-values.ts)
- [web/src/pages/agent/form/code-form/use-watch-change.ts](web/src/pages/agent/form/code-form/use-watch-change.ts)
- [web/src/pages/agent/hooks.tsx](web/src/pages/agent/hooks.tsx)
- [web/src/pages/agent/hooks/use-watch-form-change.ts](web/src/pages/agent/hooks/use-watch-form-change.ts)
- [web/src/pages/agent/utils/build-output-list.ts](web/src/pages/agent/utils/build-output-list.ts)

</details>



## Purpose and Scope

This document details the internal architecture of the component system in RAGFlow, which forms the foundation for building Agent, Workflow, and Pipeline functionality. Components are modular, self-contained Go structs performing discrete functions such as invoking LLM models, running multi-turn ReAct agents, rendering terminal messages, performing retrieval, categorization, data operations, or calling external APIs within a Canvas workflow.

RAGFlow features a Go-native backend coupled with a React frontend. This page covers the base component abstractions, parameter schemas and validation, component factory/registry mechanisms, runtime state management, tool wiring, and the critical parity between backend Go components and frontend React dynamic forms and API debug endpoints.

For orchestration and workflow runtime details, see [Canvas Engine and DSL](). For specific built-in components and their front-end forms, see [Built-in Components]().

Sources:
[internal/agent/component/agent.go:68-120](), [internal/agent/component/message.go:55-64](), [internal/agent/component/llm.go:40-113]()

---

## Component Struct Hierarchy and Abstractions

The Go component architecture relies on concrete structs and shared parameter models implementing standard interfaces for execution (`Invoke`, `Stream`) and metadata introspection.

### Core Component Structs

- `AgentComponent`: Multi-turn ReAct agent powered by CloudWeGo's `eino` flow agent package, backed by RAGFlow model adapters (`models.EinoChatModel`) [internal/agent/component/agent.go:3-11](), [internal/agent/component/agent.go:68-70]().
- `MessageComponent`: Canvas terminal output node that resolves Jinja2-style templates against `CanvasState` and supports output formatting, TTS audio generation, and memory persistence [internal/agent/component/message.go:19-31](), [internal/agent/component/message.go:55-64]().
- `LLMComponent`: Handles one-shot LLM chat requests, parsing system and user prompts, enforcing samplers, and supporting structured JSON extraction [internal/agent/component/llm.go:3-10](), [internal/agent/component/llm.go:39-42]().
- `retrievalComponent`: Adapts DSL retrieval parameters at build time and delegates per-invocation execution to retrieval tools and search services [internal/agent/component/universe_a_wrappers.go:155-169]().

Diagram: Component Struct Hierarchy
```mermaid
graph TB
    subgraph "Go Parameter Structs"
        AgentParam["internal/agent/component/agent.go:AgentParam"]
        LLMParam["internal/agent/component/llm.go:LLMParam"]
    end

    subgraph "Go Component Entities"
        AgentComp["internal/agent/component/agent.go:AgentComponent"] -.-> AgentParam
        LLMComp["internal/agent/component/llm.go:LLMComponent"] -.-> LLMParam
    end

    subgraph "Model Integration Bridge"
        AgentComp --> EinoModel["internal/entity/models/llm.go:EinoChatModel"]
        LLMComp --> ChatInvoker["internal/agent/chat/Invoker"]
    end
```
Sources:
[internal/agent/component/agent.go:68-120](), [internal/agent/component/llm.go:39-113](), [internal/agent/component/message.go:55-64](), [internal/entity/models/llm.go:63-83]()

---

## Parameter Schemas, Initialization, and Validation

Component configurations flow from frontend JSON definitions into Go parameter objects or runtime map structures. Default values and initial parameters are strictly synchronized between React state management and the Go execution engine.

- **Parameter Structs**: Component parameter structures (`AgentParam`, `LLMParam`) capture parameters such as model identifiers, temperatures, top-$P$, token limits, system/user prompts, and structured output schemas [internal/agent/component/agent.go:73-120](), [internal/agent/component/llm.go:45-113]().
- **Validation & Dynamic Entries**: Dynamic parameters and variable arrays are managed via React hook-form integrations [web/src/pages/agent/form/code-form/next-variable.tsx:39-112]() and backend validation procedures in `internal/agent/component/dynamic_params.go`.

Sources:
[internal/agent/component/agent.go:73-120](), [internal/agent/component/llm.go:45-113](), [web/src/pages/agent/form/code-form/next-variable.tsx:39-112]()

---

## Registry, Wiring, and Tool Integration

Components and tools are registered and discovered dynamically via operator enums, factory registries, and name normalization layers.

### Node Body Construction and Factory Resolution

The workflow compiler uses `buildNodeBodyWithOptions` to resolve component factories (`runtime.DefaultFactory()`) and instantiate component instances [internal/agent/canvas/node_body.go:127-160](). Tool bindings are configured via `internal/agent/tool/registry.go`, mapping Canvas operators to Eino tool instances.

Diagram: Registry and Node Body Wiring
```mermaid
graph LR
    subgraph "Canvas Workflow Compiler"
        Scheduler["internal/agent/canvas/scheduler.go:BuildWorkflow"] --> NodeBody["internal/agent/canvas/node_body.go:buildNodeBodyWithOptions"]
    end

    subgraph "Component Factory Resolution"
        NodeBody --> FactoryLookup["runtime.DefaultFactory()"]
        FactoryLookup --> ComponentInst["internal/agent/component/*:Factory"]
    end

    subgraph "Tool Binding Layer"
        ComponentInst --> ToolRegistry["internal/agent/tool/registry.go:BuildByName"]
        ToolRegistry --> EinoTool["github.com/cloudwego/eino/components/tool"]
    end
```
Sources:
[internal/agent/canvas/scheduler.go:21-35](), [internal/agent/canvas/node_body.go:127-160](), [internal/agent/tool/registry.go:119-161]()

---

## Natural Language Space to Code Entity Space Mapping

The following diagrams map user-facing Canvas nodes and operator definitions directly to their corresponding Go component implementations, parameter structs, and frontend form renderers.

Diagram: Component Canvas to Backend Entity Mapping
```mermaid
graph LR
    subgraph "Natural_Language_and_Canvas_Space"
        CanvasAgent["Canvas Node: Agent"]
        CanvasLLM["Canvas Node: LLM"]
        CanvasMessage["Canvas Node: Message"]
    end

    subgraph "Frontend_Code_Entity_Space"
        CanvasAgent --> FEAgentForm["web/src/pages/agent/form-sheet/next.tsx"]
        CanvasLLM --> FELLMForm["web/src/pages/agent/form-sheet/next.tsx"]
        CanvasMessage --> FEMessageForm["web/src/pages/agent/form-sheet/next.tsx"]
    end

    subgraph "Backend_Go_Code_Entity_Space"
        FEAgentForm --> GoAgent["internal/agent/component/agent.go:AgentComponent"]
        FELLMForm --> GoLLM["internal/agent/component/llm.go:LLMComponent"]
        FEMessageForm --> GoMessage["internal/agent/component/message.go:MessageComponent"]
    end
```

Diagram: Component Execution and State Flow
```mermaid
graph TB
    subgraph "Execution Invocation"
        CanvasRunner["internal/agent/canvas/scheduler.go:runEinoReActAgent"] --> CompInvoke["Component.Invoke(ctx, db, inputs)"]
        CompInvoke --> StateAccess["internal/agent/runtime.GetStateFromContext"]
    end

    subgraph "Model / Output Processing"
        StateAccess --> EinoModelGen["internal/entity/models/llm.go:EinoChatModel.Generate"]
        EinoModelGen --> OutputResult["map[string]any outputs"]
    end
```
Sources:
[internal/agent/component/agent.go:68-180](), [internal/agent/component/message.go:174-186](), [internal/agent/component/llm.go:39-144](), [internal/agent/canvas/scheduler.go:148-170]()

---

## Frontend-Backend Parity: Node Types, Form Introspection, and Debugging APIs

To maintain parity between the React canvas and the Go execution engine, node types, configuration forms, and runtime debugging endpoints are symmetrically defined:

- **Frontend Sheet Forms**: The `FormSheet` container dynamically loads operator forms (e.g., `FormConfigMap`) and handles form value subscriptions via React Hook Form (`useHandleFormValuesChange`) [web/src/pages/agent/form-sheet/next.tsx:44-152](), [web/src/pages/agent/hooks.tsx:54-128]().
- **Dynamic Variable Forms**: Variable mappings (`DynamicVariableForm`) allow mapping input and output parameters to typed selections (`TypeOptions`) [web/src/pages/agent/form/code-form/next-variable.tsx:39-112]().
- **Backend Handlers**: REST endpoints inspect component input schemas and execute single-step component debugging (`AgentHandler.GetComponentInputForm`, `AgentHandler.DebugComponent`) [internal/handler/agent_component.go:47-193]().

Diagram: Parity and Form Binding Flow
```mermaid
graph TB
    subgraph "React Frontend Forms"
        FormSheet["web/src/pages/agent/form-sheet/next.tsx:FormSheet"] --> WatchForm["web/src/pages/agent/hooks.tsx:useHandleFormValuesChange"]
        WatchForm --> ZustandStore["web/src/pages/agent/store.ts:updateNodeForm"]
    end

    subgraph "Backend API Parity"
        ZustandStore -.-> APIParam["POST /api/v1/agents/:id/components/:cid/debug"]
        APIParam --> ComponentDebug["internal/handler/agent_component.go:DebugComponent"]
        ComponentDebug --> ComponentInvoke["Component.Invoke"]
    end
```
Sources:
[web/src/pages/agent/form-sheet/next.tsx:44-152](), [web/src/pages/agent/hooks.tsx:54-128](), [web/src/pages/agent/form/code-form/next-variable.tsx:39-112](), [internal/handler/agent_component.go:113-193]()

---

## Runtime State Management (`CanvasState`)

During workflow execution, components communicate and share outputs through `runtime.CanvasState` (`internal/agent/runtime/state.go`). 

- **State Bag Structure**: `CanvasState` maintains concurrent-safe maps for node outputs (`Outputs`), system variables (`Sys`), environment constants (`Env`), execution path (`Path`), conversation history (`History`), and temporary tool memories (`Memory`) [internal/agent/runtime/state.go:61-75]().
- **State Synchronization**: State pre-handlers (`statePre`) synchronize eino per-run state with the context-attached `CanvasState`, ensuring upstream component outputs are accessible to downstream nodes [internal/agent/canvas/scheduler.go:148-170]().

Diagram: CanvasState Architecture
```mermaid
graph LR
    subgraph "Execution Context"
        Ctx["context.Context"] --> State["internal/agent/runtime/CanvasState"]
    end

    subgraph "State Namespaces"
        State --> Outputs["Outputs: cpn_id -> param_name -> value"]
        State --> Sys["Sys: sys.query, sys.user_id, sys.tenant_id"]
        State --> History["History: conversation turns"]
    end

    subgraph "Consumer Components"
        Outputs --> MessageInvoke["MessageComponent.Invoke"]
        Outputs --> AgentInvoke["AgentComponent.Invoke"]
    end
```
Sources:
[internal/agent/runtime/state.go:61-152](), [internal/agent/canvas/scheduler.go:148-170]()

---

# Summary

RAGFlow's component system architecture bridges the React frontend canvas with a robust Go-native execution engine:
- Concrete Go structs (`AgentComponent`, `MessageComponent`, `LLMComponent`) encapsulate discrete workflow and transformation logic.
- Strongly typed parameter structs govern component configuration and validation.
- Tool registries, normalization layers, and factory resolution unify backend execution with frontend canvas node creation.
- Frontend sheet forms (`FormSheet`), dynamic variable builders, and shared runtime state (`CanvasState`) ensure full interactivity and parity between frontend forms and backend execution entities.

Sources:
[internal/agent/component/agent.go:68-120](), [internal/agent/component/message.go:55-102](), [internal/agent/component/llm.go:39-113](), [web/src/pages/agent/form-sheet/next.tsx:44-152]()

---

# Page: Built-in Components and Node Forms

# Built-In Components and Node Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/component/invoke.go](internal/agent/component/invoke.go)
- [internal/agent/component/invoke_test.go](internal/agent/component/invoke_test.go)
- [internal/common/http.go](internal/common/http.go)
- [internal/common/http_test.go](internal/common/http_test.go)
- [internal/utility/upload.go](internal/utility/upload.go)
- [internal/utility/upload_test.go](internal/utility/upload_test.go)
- [web/src/components/canvas/background.tsx](web/src/components/canvas/background.tsx)
- [web/src/components/llm-setting-items/use-watch-change.ts](web/src/components/llm-setting-items/use-watch-change.ts)
- [web/src/components/ui/tabs.tsx](web/src/components/ui/tabs.tsx)
- [web/src/constants/agent.tsx](web/src/constants/agent.tsx)
- [web/src/pages/agent/canvas/edge/index.tsx](web/src/pages/agent/canvas/edge/index.tsx)
- [web/src/pages/agent/canvas/index.tsx](web/src/pages/agent/canvas/index.tsx)
- [web/src/pages/agent/canvas/node/agent-node.tsx](web/src/pages/agent/canvas/node/agent-node.tsx)
- [web/src/pages/agent/canvas/node/begin-node.tsx](web/src/pages/agent/canvas/node/begin-node.tsx)
- [web/src/pages/agent/canvas/node/categorize-node.tsx](web/src/pages/agent/canvas/node/categorize-node.tsx)
- [web/src/pages/agent/canvas/node/dropdown/accordion-operators.tsx](web/src/pages/agent/canvas/node/dropdown/accordion-operators.tsx)
- [web/src/pages/agent/canvas/node/dropdown/next-step-dropdown.tsx](web/src/pages/agent/canvas/node/dropdown/next-step-dropdown.tsx)
- [web/src/pages/agent/canvas/node/handle.tsx](web/src/pages/agent/canvas/node/handle.tsx)
- [web/src/pages/agent/canvas/node/index.tsx](web/src/pages/agent/canvas/node/index.tsx)
- [web/src/pages/agent/canvas/node/iteration-node.tsx](web/src/pages/agent/canvas/node/iteration-node.tsx)
- [web/src/pages/agent/canvas/node/message-node.tsx](web/src/pages/agent/canvas/node/message-node.tsx)
- [web/src/pages/agent/canvas/node/node-wrapper.tsx](web/src/pages/agent/canvas/node/node-wrapper.tsx)
- [web/src/pages/agent/canvas/node/note-node/index.tsx](web/src/pages/agent/canvas/node/note-node/index.tsx)
- [web/src/pages/agent/canvas/node/resize-icon.tsx](web/src/pages/agent/canvas/node/resize-icon.tsx)
- [web/src/pages/agent/canvas/node/retrieval-node.tsx](web/src/pages/agent/canvas/node/retrieval-node.tsx)
- [web/src/pages/agent/canvas/node/switch-node.tsx](web/src/pages/agent/canvas/node/switch-node.tsx)
- [web/src/pages/agent/canvas/node/tool-node.tsx](web/src/pages/agent/canvas/node/tool-node.tsx)
- [web/src/pages/agent/constant/index.tsx](web/src/pages/agent/constant/index.tsx)
- [web/src/pages/agent/context.ts](web/src/pages/agent/context.ts)
- [web/src/pages/agent/form-sheet/form-config-map.tsx](web/src/pages/agent/form-sheet/form-config-map.tsx)
- [web/src/pages/agent/form/agent-form/agent-tools.tsx](web/src/pages/agent/form/agent-form/agent-tools.tsx)
- [web/src/pages/agent/form/agent-form/index.tsx](web/src/pages/agent/form/agent-form/index.tsx)
- [web/src/pages/agent/form/agent-form/tool-popover/index.tsx](web/src/pages/agent/form/agent-form/tool-popover/index.tsx)
- [web/src/pages/agent/form/agent-form/tool-popover/tool-command.tsx](web/src/pages/agent/form/agent-form/tool-popover/tool-command.tsx)
- [web/src/pages/agent/form/agent-form/tool-popover/use-update-tools.test.tsx](web/src/pages/agent/form/agent-form/tool-popover/use-update-tools.test.tsx)
- [web/src/pages/agent/form/agent-form/tool-popover/use-update-tools.ts](web/src/pages/agent/form/agent-form/tool-popover/use-update-tools.ts)
- [web/src/pages/agent/form/agent-form/use-get-tools.ts](web/src/pages/agent/form/agent-form/use-get-tools.ts)
- [web/src/pages/agent/form/agent-form/use-show-structured-output-dialog.ts](web/src/pages/agent/form/agent-form/use-show-structured-output-dialog.ts)
- [web/src/pages/agent/form/agent-form/use-values.ts](web/src/pages/agent/form/agent-form/use-values.ts)
- [web/src/pages/agent/form/agent-form/use-watch-change.ts](web/src/pages/agent/form/agent-form/use-watch-change.ts)
- [web/src/pages/agent/form/begin-form/index.tsx](web/src/pages/agent/form/begin-form/index.tsx)
- [web/src/pages/agent/form/begin-form/parameter-dialog.tsx](web/src/pages/agent/form/begin-form/parameter-dialog.tsx)
- [web/src/pages/agent/form/begin-form/query-table.tsx](web/src/pages/agent/form/begin-form/query-table.tsx)
- [web/src/pages/agent/form/begin-form/use-edit-query.ts](web/src/pages/agent/form/begin-form/use-edit-query.ts)
- [web/src/pages/agent/form/begin-form/use-values.ts](web/src/pages/agent/form/begin-form/use-values.ts)
- [web/src/pages/agent/form/begin-form/use-watch-change.ts](web/src/pages/agent/form/begin-form/use-watch-change.ts)
- [web/src/pages/agent/form/components/output.tsx](web/src/pages/agent/form/components/output.tsx)
- [web/src/pages/agent/form/invoke-form/schema.ts](web/src/pages/agent/form/invoke-form/schema.ts)
- [web/src/pages/agent/form/invoke-form/variable-dialog.tsx](web/src/pages/agent/form/invoke-form/variable-dialog.tsx)
- [web/src/pages/agent/form/invoke-form/variable-table.tsx](web/src/pages/agent/form/invoke-form/variable-table.tsx)
- [web/src/pages/agent/form/iteration-form/dynamic-output.tsx](web/src/pages/agent/form/iteration-form/dynamic-output.tsx)
- [web/src/pages/agent/form/iteration-form/index.tsx](web/src/pages/agent/form/iteration-form/index.tsx)
- [web/src/pages/agent/form/iteration-form/interface.ts](web/src/pages/agent/form/iteration-form/interface.ts)
- [web/src/pages/agent/form/iteration-form/use-values.ts](web/src/pages/agent/form/iteration-form/use-values.ts)
- [web/src/pages/agent/form/iteration-form/use-watch-form-change.ts](web/src/pages/agent/form/iteration-form/use-watch-form-change.ts)
- [web/src/pages/agent/form/message-form/use-values.ts](web/src/pages/agent/form/message-form/use-values.ts)
- [web/src/pages/agent/form/switch-form/index.tsx](web/src/pages/agent/form/switch-form/index.tsx)
- [web/src/pages/agent/form/switch-form/use-watch-change.ts](web/src/pages/agent/form/switch-form/use-watch-change.ts)
- [web/src/pages/agent/form/tool-form/constant.tsx](web/src/pages/agent/form/tool-form/constant.tsx)
- [web/src/pages/agent/form/user-fill-up-form/index.tsx](web/src/pages/agent/form/user-fill-up-form/index.tsx)
- [web/src/pages/agent/form/user-fill-up-form/use-watch-change.ts](web/src/pages/agent/form/user-fill-up-form/use-watch-change.ts)
- [web/src/pages/agent/hooks/use-add-node.ts](web/src/pages/agent/hooks/use-add-node.ts)
- [web/src/pages/agent/hooks/use-agent-tool-initial-values.ts](web/src/pages/agent/hooks/use-agent-tool-initial-values.ts)
- [web/src/pages/agent/hooks/use-cache-chat-log.ts](web/src/pages/agent/hooks/use-cache-chat-log.ts)
- [web/src/pages/agent/hooks/use-show-drawer.tsx](web/src/pages/agent/hooks/use-show-drawer.tsx)
- [web/src/pages/agent/log-sheet/index.tsx](web/src/pages/agent/log-sheet/index.tsx)
- [web/src/pages/agent/log-sheet/tool-timeline-item.tsx](web/src/pages/agent/log-sheet/tool-timeline-item.tsx)
- [web/src/pages/agent/log-sheet/workflow-timeline.tsx](web/src/pages/agent/log-sheet/workflow-timeline.tsx)
- [web/src/pages/agent/store.ts](web/src/pages/agent/store.ts)

</details>



This page details RAGFlow's built-in components and their corresponding node forms used within the visual canvas system. These components serve as the foundational building blocks for constructing retrieval-augmented generation (RAG) pipelines, multi-turn conversational agents, and programmable logic workflows. Each component encompasses a React Flow canvas node representation (`RAGFlowNodeType`), a configuration form implemented with React Hook Form and Zod validation, and backend runtime semantics executed within Go.

---

## Component Overview and Classifications

RAGFlow categorizes its built-in components based on their function in workflow construction:

| Category | Components | Purpose |
| --- | --- | --- |
| **LLM & Agent** | `Agent`, `LLM` | Model invocations, multi-turn reasoning, prompt rewriting, data extraction |
| **Retrieval & Search** | `Retrieval`, `DuckDuckGo`, `Wikipedia`, `PubMed`, `ArXiv`, `Google`, `Bing`, `SearXNG`, `TavilySearch`, `TavilyExtract`, `QueritContents`, `QueritSearch`, `KeenableSearch`, `YouComSearch`, `SofyaSearch`, `Search1APISearch`, `Search1APICrawl` | Dataset chunk retrieval and external web search tool integration |
| **Control Flow** | `Categorize`, `Switch`, `Iteration`, `Loop`, `ExitLoop` | Conditional branching, intent classification, looping, and list iteration |
| **Data & Logic** | `CodeExec`, `DataOperations`, `ListOperations`, `VariableAssigner`, `VariableAggregator`, `StringTransform`, `ExcelProcessor` | Sandboxed script execution, data transformations, variable assignment |
| **Integration & Tools** | `Tool`, `Invoke`, `Message`, `Email`, `Crawler`, `UserFillUp`, `DocGenerator`, `ExeSQL`, `WenCai`, `YahooFinance`, `GitHub`, `GoogleScholar`, `BGPT` | External HTTP APIs, custom tool bindings, message dispatch, web scraping |
| **Entry Point** | `Begin` | Workflow entry point supporting conversational, task, and webhook modes |
| **Pipeline** | `File`, `Parser`, `Tokenizer`, `GeneralChunker`, `TokenChunker`, `TitleChunker`, `ManualChunker`, `TableChunker`, `QAChunker`, `OneChunker`, `PageChunker`, `Extractor`, `Compiler` | Document processing pipeline components |

Sources:
[web/src/pages/agent/form/agent-form/index.tsx:1-198](),
[web/src/pages/agent/form/begin-form/index.tsx:1-190](),
[web/src/constants/agent.tsx:84-148]()

---

## LLM / Agent Components

### LLM Component

The `LLM` component handles single-turn Large Language Model calls. It exposes parameters for system and user prompts, sampling controls (`temperature`, `top_p`, `max_tokens`), and JSON schema validation for structured outputs. In the backend, it wraps model drivers conforming to chat model interfaces.

### Agent Component

The `Agent` component implements a multi-turn ReAct agent supporting tool orchestration, sub-agent delegation, and custom exception handling. It utilizes eino's `react.AgentConfig` and delegates execution to `runEinoReActAgent`.

#### Implementation & Form Details

The `AgentForm` schema (`FormSchema`) manages parameters such as `sys_prompt`, `user_prompt`, `message_history_window_size`, `max_retries`, and `exception_method` (`AgentExceptionMethod.Goto` or `Comment`) [web/src/pages/agent/form/agent-form/index.tsx:57-83](). The form sheet coordinates runtime validation, model selection via `LargeModelFormField`, and single-step debugging drawers.

The canvas node `AgentNode` renders handles for main flow, exception routing (`NodeHandleId.AgentException`), and attached tools (`NodeHandleId.Tool`) [web/src/pages/agent/canvas/index.tsx:99]().

#### Natural Language to Code Entity Mapping: LLM / Agent Component

```mermaid
graph TB
    subgraph NLSpace["Natural Language Space"]
        NL_Prompt["System and User Instructions"]
        NL_Tools["Selected Tools and MCP Integrations"]
        NL_Exceptions["Exception Handling Strategy"]
        NL_Params["Generation Sampling Parameters"]
    end

    subgraph CodeSpace["Code Entity Space"]
        AgentForm["AgentForm React Component"]
        FormSchema["Zod FormSchema Validation"]
        GraphStore["useGraphStore Zustand Store"]
        AgentComponent["AgentComponent Go Runtime"]
        RunReAct["runEinoReActAgent Function"]
    end

    NL_Prompt --> AgentForm
    NL_Tools --> AgentForm
    NL_Exceptions --> AgentForm
    NL_Params --> AgentForm

    AgentForm -->|"validates against"| FormSchema
    AgentForm -->|"writes state"| GraphStore
    AgentForm -->|"compiles to"| AgentComponent
    AgentComponent -->|"invokes"| RunReAct
```

Sources:
[web/src/pages/agent/form/agent-form/index.tsx:57-83](),
[web/src/pages/agent/store.ts:146-214]()

---

## Retrieval Component

The `Retrieval` component queries vector and hybrid indexes across datasets or memory stores. It manages query templates, top-$N$ limits, score thresholds, and metadata filters. The initial configuration parameters are defined by `initialRetrievalValues` which establishes default bindings for `query`, `top_n`, `rerank_candidates_count`, and `dataset_ids` [web/src/pages/agent/constant/index.tsx:88-112]().

The form handles the UI for configuring these parameters, allowing selection between `RetrievalFrom.Dataset` and `RetrievalFrom.Memory` [web/src/pages/agent/constant/index.tsx:83-86](). The form also includes fields for cross-language retrieval and metadata filtering.

Sources:
[web/src/pages/agent/constant/index.tsx:83-112]()

---

## Categorize Component

The `Categorize` component routes input queries through an LLM classifier to match user-defined categories. The form manages category names and description dictionaries, which translate classification outputs into distinct conditional canvas edges. Default parameters are instantiated via `initialCategorizeValues` [web/src/pages/agent/constant/index.tsx:118-129](). The `CategorizeNode` is the React Flow representation [web/src/pages/agent/canvas/index.tsx:88]().

Sources:
[web/src/pages/agent/constant/index.tsx:118-129](),
[web/src/pages/agent/canvas/index.tsx:88]()

---

## Message Component

The `Message` component constructs text or markdown responses to be sent back to the user or downstream nodes.

### Implementation

`MessageComponent` parses parameters like `text`, `content`, `output_format`, and TTS configuration. At runtime, its `Invoke` method resolves the template against the `*CanvasState` and produces output under `outputs["content"]`. The `MessageNode` is the React Flow representation [web/src/pages/agent/canvas/index.tsx:75]().

Sources:
[web/src/pages/agent/constant/index.tsx:131-133](),
[web/src/pages/agent/canvas/index.tsx:75]()

---

## Control Flow Components

### Switch Component

The `Switch` component implements multi-branch conditional logic (`If`, `ElseIf`, `Else`) utilizing comparison operators (`CanvasSwitchOperators`) and logical operators (`SwitchLogicOperator`) [web/src/constants/agent.tsx:167-180](). The `SwitchForm` handles the configuration, allowing users to define conditions based on variables and their nested paths via `VariableWithPath` [web/src/pages/agent/form/switch-form/index.tsx:35-123](). The `SwitchNode` is the React Flow representation [web/src/pages/agent/canvas/index.tsx:80]().

#### Natural Language to Code Entity Mapping: Switch Component

```mermaid
graph TD
    subgraph NLSpace["Natural Language Space"]
        NL_Condition["Conditional Expressions"]
        NL_Variable["Upstream Variable Selection with Nested Path"]
        NL_Branch["Branching Logic (If / ElseIf / Else)"]
    end

    subgraph CodeSpace["Code Entity Space"]
        SwitchForm["SwitchForm React Component"]
        CanvasSwitchOperators["CanvasSwitchOperators Constant"]
        VariableWithPath["VariableWithPath Component"]
        FieldArray["React Hook Form useFieldArray"]
        GraphStore["useGraphStore Store"]
    end

    NL_Condition --> SwitchForm
    NL_Variable --> SwitchForm
    NL_Branch --> SwitchForm

    SwitchForm -->|"uses operators"| CanvasSwitchOperators
    SwitchForm -->|"configures paths"| VariableWithPath
    SwitchForm -->|"manages conditions"| FieldArray
    SwitchForm -->|"updates nodes"| GraphStore
```

Sources:
[web/src/constants/agent.tsx:167-180](),
[web/src/pages/agent/form/switch-form/index.tsx:35-123](),
[web/src/pages/agent/canvas/index.tsx:80](),
[web/src/pages/agent/store.ts:1-214]()

### Iteration and Loop Components

- `Iteration`: Iterates over incoming list variables, executing internal subgraphs per item using `IterationStart` nodes [web/src/pages/agent/hooks/use-add-node.ts:91-116](). The `IterationNode` and `IterationStartNode` are the React Flow representations [web/src/pages/agent/canvas/index.tsx:71-72]().
- `Loop`: Managed by `LoopStart` and `ExitLoop` nodes to execute repeated cycles with state accumulation. The `LoopNode`, `LoopStartNode`, and `ExitLoopNode` are the React Flow representations [web/src/pages/agent/canvas/index.tsx:111-113]().

Sources:
[web/src/pages/agent/hooks/use-add-node.ts:91-116](),
[web/src/constants/agent.tsx:144-146](),
[web/src/pages/agent/canvas/index.tsx:71-72](),
[web/src/pages/agent/canvas/index.tsx:111-113]()

---

## Code and Variable Operations

### Code Component

The `Code` component executes Python or JavaScript snippets inside sandboxed execution providers. It accepts input variables and returns dictionary outputs. Default code templates are structured via `CodeTemplateStrMap` mapping programming languages to initial execution boilerplate [web/src/constants/agent.tsx:31-44](). The `initialCodeValues` define the default state for the code component [web/src/pages/agent/hooks/use-add-node.ts:183]().

### Variable Operations

- `VariableAssigner`: Sets explicit variable mappings. The `VariableAssignerNode` is its React Flow representation [web/src/pages/agent/canvas/index.tsx:109]().
- `VariableAggregator`: Combines multiple incoming stream values into unified lists or summaries. The `VariableAggregatorNode` is its React Flow representation [web/src/pages/agent/canvas/index.tsx:110]().
- `DataOperations`: Performs operations on data. The `DataOperationsNode` is its React Flow representation [web/src/pages/agent/canvas/index.tsx:107]().
- `ListOperations`: Performs operations on lists. The `ListOperationsNode` is its React Flow representation [web/src/pages/agent/canvas/index.tsx:108]().
- `StringTransform`: Transforms string variables.
- `ExcelProcessor`: Processes Excel files.

Sources:
[web/src/constants/agent.tsx:31-44](),
[web/src/constants/agent.tsx:129-130](),
[web/src/pages/agent/hooks/use-add-node.ts:183](),
[web/src/pages/agent/canvas/index.tsx:107-110]()

---

## Integration Components

### Tool Component

The `Tool` component aggregates built-in tools, custom functions, and Model Context Protocol (MCP) servers into an executable command palette. `FormSheet` inspects component descriptors and tool metadata dynamically. The `ToolNode` is the React Flow representation [web/src/pages/agent/canvas/index.tsx:100]().

### Invoke Component

The `Invoke` component executes external HTTP requests with dynamic URL templating, custom headers, and request body payloads bound to canvas variables. The `initialInvokeValues` define its default state [web/src/pages/agent/hooks/use-add-node.ts:181]().

### Search Tools

RAGFlow includes a variety of search tools, each with its own initial values defined in constants:
- `DuckDuckGo`: `initialDuckValues` [web/src/pages/agent/constant/index.tsx:160-174]()
- `Wikipedia`: `initialWikipediaValues` [web/src/pages/agent/hooks/use-add-node.ts:166]()
- `PubMed`: `initialPubMedValues` [web/src/pages/agent/hooks/use-add-node.ts:167]()
- `ArXiv`: `initialArXivValues` [web/src/pages/agent/hooks/use-add-node.ts:168]()
- `Google`: `initialGoogleValues` [web/src/pages/agent/hooks/use-add-node.ts:169]()
- `Bing`: `initialBingValues` [web/src/pages/agent/hooks/use-add-node.ts:170]()
- `GoogleScholar`: `initialGoogleScholarValues` [web/src/pages/agent/hooks/use-add-node.ts:171]()
- `SearXNG`: `initialSearXNGValues` [web/src/pages/agent/constant/index.tsx:176-190]()
- `TavilySearch`: `initialTavilyValues` [web/src/pages/agent/hooks/use-add-node.ts:189]()
- `TavilyExtract`: `initialTavilyExtractValues` [web/src/pages/agent/hooks/use-add-node.ts:199]()
- `QueritContents`: `initialQueritContentsValues` [web/src/pages/agent/hooks/use-add-node.ts:190]()
- `QueritSearch`: `initialQueritValues` [web/src/pages/agent/hooks/use-add-node.ts:191]()
- `KeenableSearch`: `initialKeenableValues` [web/src/pages/agent/constant/index.tsx:192-195]()
- `YouComSearch`: `initialYouComValues` [web/src/pages/agent/constant/index.tsx:205-220]()
- `SofyaSearch`: `initialSofyaValues` [web/src/pages/agent/constant/index.tsx:228-242]()
- `Search1APISearch`: `initialSearch1APISearchValues` [web/src/pages/agent/constant/index.tsx:282-297]()
- `Search1APICrawl`: `initialSearch1APICrawlValues` [web/src/pages/agent/constant/index.tsx:300-309]()

Sources:
[web/src/pages/agent/canvas/index.tsx:100](),
[web/src/pages/agent/hooks/use-add-node.ts:181](),
[web/src/pages/agent/constant/index.tsx:160-174](),
[web/src/pages/agent/hooks/use-add-node.ts:166-171](),
[web/src/pages/agent/constant/index.tsx:176-190](),
[web/src/pages/agent/hooks/use-add-node.ts:189-191](),
[web/src/pages/agent/constant/index.tsx:192-195](),
[web/src/pages/agent/constant/index.tsx:205-220](),
[web/src/pages/agent/constant/index.tsx:228-242](),
[web/src/pages/agent/constant/index.tsx:282-297](),
[web/src/pages/agent/constant/index.tsx:300-309]()

---

## Begin Component

The `Begin` node represents the entry point of every RAGFlow workflow.

### Modes and Form Configuration

`BeginForm` supports three distinct execution modes via `AgentDialogueMode`:
- `Conversational`: Multi-turn chat ingestion with optional opening copy (`prologue`) [web/src/pages/agent/form/begin-form/index.tsx:31-38]().
- `Task`: Single-execution pipeline mode.
- `Webhook`: External HTTP event-driven invocation.

It also manages input parameters via `QueryTable` and file layout recognition settings when file inputs are detected [web/src/pages/agent/form/begin-form/index.tsx:59-185](). The `BeginNode` is the React Flow representation [web/src/pages/agent/canvas/index.tsx:89]().

Sources:
[web/src/pages/agent/form/begin-form/index.tsx:27-191](),
[web/src/pages/agent/canvas/index.tsx:89]()

---

# Page: Workflow Execution and Streaming

# Workflow Execution and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/canvas/loop_subgraph.go](internal/agent/canvas/loop_subgraph.go)
- [internal/agent/canvas/multibranch.go](internal/agent/canvas/multibranch.go)
- [internal/agent/canvas/node_body.go](internal/agent/canvas/node_body.go)
- [internal/agent/canvas/scheduler.go](internal/agent/canvas/scheduler.go)
- [internal/agent/component/agent.go](internal/agent/component/agent.go)
- [internal/agent/component/agent_test.go](internal/agent/component/agent_test.go)
- [internal/agent/component/citation_sources.go](internal/agent/component/citation_sources.go)
- [internal/agent/component/citation_sources_test.go](internal/agent/component/citation_sources_test.go)
- [internal/agent/component/grounding_test.go](internal/agent/component/grounding_test.go)
- [internal/agent/component/llm.go](internal/agent/component/llm.go)
- [internal/agent/component/llm_test.go](internal/agent/component/llm_test.go)
- [internal/agent/component/message.go](internal/agent/component/message.go)
- [internal/agent/component/message_test.go](internal/agent/component/message_test.go)
- [internal/agent/runtime/context.go](internal/agent/runtime/context.go)
- [internal/entity/models/llm.go](internal/entity/models/llm.go)
- [internal/entity/models/llm_test.go](internal/entity/models/llm_test.go)
- [web/src/components/embed-container.tsx](web/src/components/embed-container.tsx)
- [web/src/components/embed-dialog/__tests__/index.test.tsx](web/src/components/embed-dialog/__tests__/index.test.tsx)
- [web/src/components/embed-dialog/index.tsx](web/src/components/embed-dialog/index.tsx)
- [web/src/components/embed-dialog/use-show-embed-dialog.ts](web/src/components/embed-dialog/use-show-embed-dialog.ts)
- [web/src/components/floating-chat-widget.tsx](web/src/components/floating-chat-widget.tsx)
- [web/src/components/message-input/next.tsx](web/src/components/message-input/next.tsx)
- [web/src/components/message-item/group-button.tsx](web/src/components/message-item/group-button.tsx)
- [web/src/components/message-item/hooks.ts](web/src/components/message-item/hooks.ts)
- [web/src/components/message-item/index.tsx](web/src/components/message-item/index.tsx)
- [web/src/components/next-message-item/index.tsx](web/src/components/next-message-item/index.tsx)
- [web/src/hooks/__tests__/logic-hooks-add-newest-answer.test.tsx](web/src/hooks/__tests__/logic-hooks-add-newest-answer.test.tsx)
- [web/src/hooks/logic-hooks.ts](web/src/hooks/logic-hooks.ts)
- [web/src/hooks/use-send-message.ts](web/src/hooks/use-send-message.ts)
- [web/src/pages/agent/canvas/node/data-operations-node.tsx](web/src/pages/agent/canvas/node/data-operations-node.tsx)
- [web/src/pages/agent/canvas/node/variable-aggregator-node.tsx](web/src/pages/agent/canvas/node/variable-aggregator-node.tsx)
- [web/src/pages/agent/chat/box.tsx](web/src/pages/agent/chat/box.tsx)
- [web/src/pages/agent/chat/chat-sheet.tsx](web/src/pages/agent/chat/chat-sheet.tsx)
- [web/src/pages/agent/chat/use-send-agent-message.ts](web/src/pages/agent/chat/use-send-agent-message.ts)
- [web/src/pages/agent/debug-content/index.tsx](web/src/pages/agent/debug-content/index.tsx)
- [web/src/pages/agent/form-sheet/single-debug-sheet/index.tsx](web/src/pages/agent/form-sheet/single-debug-sheet/index.tsx)
- [web/src/pages/agent/form-sheet/single-debug-sheet/utils.ts](web/src/pages/agent/form-sheet/single-debug-sheet/utils.ts)
- [web/src/pages/agent/form/code-form/utils.ts](web/src/pages/agent/form/code-form/utils.ts)
- [web/src/pages/agent/form/components/dynamic-fom-header.tsx](web/src/pages/agent/form/components/dynamic-fom-header.tsx)
- [web/src/pages/agent/form/components/query-variable-list.tsx](web/src/pages/agent/form/components/query-variable-list.tsx)
- [web/src/pages/agent/form/data-operations-form/filter-values.tsx](web/src/pages/agent/form/data-operations-form/filter-values.tsx)
- [web/src/pages/agent/form/data-operations-form/index.tsx](web/src/pages/agent/form/data-operations-form/index.tsx)
- [web/src/pages/agent/form/data-operations-form/select-keys.tsx](web/src/pages/agent/form/data-operations-form/select-keys.tsx)
- [web/src/pages/agent/form/data-operations-form/updates.tsx](web/src/pages/agent/form/data-operations-form/updates.tsx)
- [web/src/pages/agent/form/variable-aggregator-form/dynamic-group-variable.tsx](web/src/pages/agent/form/variable-aggregator-form/dynamic-group-variable.tsx)
- [web/src/pages/agent/form/variable-aggregator-form/index.tsx](web/src/pages/agent/form/variable-aggregator-form/index.tsx)
- [web/src/pages/agent/form/variable-aggregator-form/schema.ts](web/src/pages/agent/form/variable-aggregator-form/schema.ts)
- [web/src/pages/agent/form/variable-aggregator-form/use-handle-name-change.ts](web/src/pages/agent/form/variable-aggregator-form/use-handle-name-change.ts)
- [web/src/pages/agent/form/variable-aggregator-form/use-watch-change.ts](web/src/pages/agent/form/variable-aggregator-form/use-watch-change.ts)
- [web/src/pages/agent/hooks/use-send-shared-message.ts](web/src/pages/agent/hooks/use-send-shared-message.ts)
- [web/src/pages/agent/run-sheet/index.tsx](web/src/pages/agent/run-sheet/index.tsx)
- [web/src/pages/agent/setting-dialog/index.tsx](web/src/pages/agent/setting-dialog/index.tsx)
- [web/src/pages/agent/setting-dialog/setting-form.tsx](web/src/pages/agent/setting-dialog/setting-form.tsx)
- [web/src/pages/agent/share/index.tsx](web/src/pages/agent/share/index.tsx)
- [web/src/pages/next-chats/chat/chat-box/next-multiple-chat-box.tsx](web/src/pages/next-chats/chat/chat-box/next-multiple-chat-box.tsx)
- [web/src/pages/next-chats/chat/chat-box/single-chat-box.tsx](web/src/pages/next-chats/chat/chat-box/single-chat-box.tsx)
- [web/src/pages/next-chats/hooks/use-send-chat-message.ts](web/src/pages/next-chats/hooks/use-send-chat-message.ts)
- [web/src/pages/next-chats/hooks/use-send-shared-message.ts](web/src/pages/next-chats/hooks/use-send-shared-message.ts)
- [web/src/pages/next-chats/hooks/use-send-single-message.ts](web/src/pages/next-chats/hooks/use-send-single-message.ts)
- [web/src/pages/next-chats/share/index.tsx](web/src/pages/next-chats/share/index.tsx)
- [web/src/utils/canvas-util.tsx](web/src/utils/canvas-util.tsx)

</details>



This page details the implementation of the **workflow execution and streaming engine** in RAGFlow. It covers the Go-native eino-based scheduler for asynchronous component execution, the extended workflowx control-flow primitives (loop and parallel), multibranch handling, server-sent events (SSE) generation, and the React frontend agent chat/debug streaming integration.

---

## 1. Eino-Based Scheduler and Workflow Compilation

The core workflow engine compiles a visual Canvas DSL into an **eino**-based Directed Acyclic Graph (DAG) using `internal/agent/canvas/scheduler.go`. Eino strictly requires graphs to be acyclic at compile time (`Compile()`), rejecting cycles immediately. Frontend validations (`hasCanvasCycle` in `web/src/pages/agent/hooks.tsx`) prevent cycle creation at the React Flow layer, guaranteeing production graphs arriving at `BuildWorkflow` are acyclic [internal/agent/canvas/scheduler.go:12-18]().

The scheduler wires state preprocessors (`statePre`) and postprocessors (`statePost`) onto nodes to synchronize outputs into the runtime `CanvasState` store [internal/agent/canvas/scheduler.go:9-11, 133-167](). It also propagates `RunMeta` via context, carrying the SSE event channel and message/session IDs needed for streaming emission during node execution [internal/agent/canvas/scheduler.go:35-62]().

Title: Eino Workflow Compilation and Node Binding Pipeline
```mermaid
graph TD
    CanvasDSL["CanvasDSL"] --> BuildWf["BuildWorkflow() internal/agent/canvas/scheduler.go:34"]
    BuildWf --> Compile["Compile() internal/agent/canvas/scheduler.go:43"]
    Compile --> StatePre["statePre() internal/agent/canvas/scheduler.go:133"]
    StatePre --> NodeBody["buildNodeBody() internal/agent/canvas/node_body.go:123"]
    NodeBody --> StatePost["statePost() internal/agent/canvas/scheduler.go"]
    StatePost --> TerminalMerge["__canvas_terminal_merge__ internal/agent/canvas/scheduler.go:41"]
```
Sources: [internal/agent/canvas/scheduler.go:1-169](), [internal/agent/canvas/node_body.go:123-159]()

---

## 2. Workflowx Loop and Parallel Extensions

Complex control flows like loops and parallel execution branches are handled via extensions in `internal/agent/workflowx/` and compiled through `internal/agent/canvas/loop_subgraph.go`:

- **Loop Subgraphs:** Collapses a Loop parent node and its downstream body components into a single eino sub-workflow node. A synthetic `LoopInit` node seeds loop variables, and a termination condition closure (`workflowx.LoopCondition`) evaluates loop continuation on each iteration [internal/agent/canvas/loop_subgraph.go:17-35]().
- **Parallel Nodes:** Executes sub-workflows concurrently across item collections up to configured concurrency limits, supporting per-item checkpointing and interrupt/resume mechanics [internal/agent/workflowx/parallel.go]() [internal/agent/canvas/loop_subgraph.go:1-121]().

Title: Workflowx Control-Flow Sub-Graph Expansion
```mermaid
graph TD
    LoopParent["LoopComponentDSL"] --> BuildExp["buildLoopExpansion() internal/agent/canvas/loop_subgraph.go:77"]
    BuildExp --> SubWf["buildSubWorkflow() internal/agent/canvas/loop_subgraph.go:175"]
    SubWf --> LoopInit["LoopInitNode"]
    LoopInit --> BodyNodes["SubGraphBodyNodes"]
    BodyNodes --> Condition["LoopCondition internal/agent/canvas/loop_subgraph.go:55"]
    Condition -->|Continue| LoopInit
    Condition -->|Quit| EndNode["ExitLoop"]
```
Sources: [internal/agent/canvas/loop_subgraph.go:1-121](), [internal/agent/workflowx/parallel.go]()

---

## 3. Multibranch Handling and State Persistence

When workflows branch into parallel execution paths or loops, multiple concurrent nodes produce events simultaneously. 

- **Terminal Merge Node:** The scheduler inserts a specialized merge node (`__canvas_terminal_merge__`) to collect multi-branch outputs cleanly, ensuring that termination events (e.g., `WorkflowFinished`) are emitted only after all concurrent branches finish [internal/agent/canvas/scheduler.go:41-61]().
- **State Isolation:** Node outputs are tagged by component ID (`cpn_id`) and safely persisted within the shared `CanvasState` store [internal/agent/canvas/node_body.go:73-77](). Pre/post handlers ensure thread-safe variable resolution across branches [internal/agent/canvas/scheduler.go:133-167]().

Sources: [internal/agent/canvas/scheduler.go:35-167](), [internal/agent/canvas/node_body.go:73-77]()

---

## 4. Runner and SSE Event Generation

The execution runner (`internal/agent/canvas/runner.go`) drives Canvas execution and translates outcomes into structured `RunEvent` items pushed onto an output channel [internal/agent/canvas/runner.go:17-51]().

### Run Outcomes & Event Dispatch
1. **Normal Completion:** Emits progress events (`workflow_started`, `node_started`, `node_finished`, `message`, `message_end`, `workflow_finished`) followed by a completion marker [internal/agent/canvas/runner.go:30-34]().
2. **Eino Interrupt (`*InterruptSignal`):** Emits `waiting_for_user` with interrupt IDs, persisting state to allow subsequent resume actions via `compose.ResumeWithData` [internal/agent/canvas/runner.go:35-38]().
3. **Cancellation (`context.Canceled`):** Emits a `cancelled` event frame [internal/agent/canvas/runner.go:39-43]().
4. **Errors:** Emits an `error` event with error metadata [internal/agent/canvas/runner.go:44-45]().

Title: Runner Outcome Event Dispatch Pipeline
```mermaid
graph TB
    RunStart["RunnerRun internal/agent/canvas/runner.go"] --> Exec["ExecuteEinoWorkflow"]
    Exec --> Outcome{Outcome}
    Outcome -->|Success| NormalComplete["EmitWorkflowFinished internal/agent/canvas/runner.go:30"]
    Outcome -->|Interrupt| Interrupt["EmitWaitingForUser internal/agent/canvas/runner.go:35"]
    Outcome -->|Canceled| Cancel["EmitCancelled internal/agent/canvas/runner.go:39"]
    Outcome -->|Error| Err["EmitErrorEvent internal/agent/canvas/runner.go:44"]
```
Sources: [internal/agent/canvas/runner.go:17-87]()

---

## 5. Frontend Agent Chat and Debug Streaming

The React frontend consumes event streams through specialized hooks and components.

- **SSE Hook (`useSendMessageBySSE`):** Opens a POST request supporting SSE `text/event-stream` responses, parsing stream chunks via `EventSourceParserStream` into an accumulated event list state [web/src/hooks/use-send-message.ts:134-221]().
- **Agent Message Hook (`useSendAgentMessage`):** Coordinates user chat input, SSE transmission, streaming delta accumulation, reasoning/thinking tags (`<think>`), citations, and error handling [web/src/pages/agent/chat/use-send-agent-message.ts:20-141](). The `findMessageFromList` function processes incoming `MessageEventType.Message` events, handling `<think>` tags for UI rendering and extracting `audio_binary` or `memory_error` [web/src/pages/agent/chat/use-send-agent-message.ts:44-113]().
- **Debug Content (`DebugContent`):** Manages dynamic parameter input forms, validation schemas using `zod`, and JSON/text rendering for single-component test runs and workflow debugging [web/src/pages/agent/debug-content/index.tsx:45-106](). The `AgentChatBox` component integrates `NextMessageInput` for user input, `MessageItem` for displaying messages, and `DebugContent` for interactive debugging [web/src/pages/agent/chat/box.tsx:100-170]().

Title: Frontend Event Streaming and Hook Integration
```mermaid
graph LR
    UserAction["UserInput"] --> SendHook["useSendAgentMessage web/src/pages/agent/chat/use-send-agent-message.ts"]
    SendHook --> SSEHook["useSendMessageBySSE web/src/hooks/use-send-message.ts"]
    SSEHook --> HTTPStream["HTTPSSEStream"]
    HTTPStream --> UIComponents["DebugContent web/src/pages/agent/debug-content/index.tsx"]
    HTTPStream --> AgentChatBox["AgentChatBox web/src/pages/agent/chat/box.tsx"]
```
Sources: [web/src/hooks/use-send-message.ts:134-221](), [web/src/pages/agent/chat/use-send-agent-message.ts:20-141](), [web/src/pages/agent/chat/use-send-agent-message.ts:44-113](), [web/src/pages/agent/debug-content/index.tsx:45-106](), [web/src/pages/agent/chat/box.tsx:100-170]()

---

## 6. Summary Diagrams Bridging Natural Language Space to Code Entity Space

### Diagram A: Workflow Control Flow to Code Entities

Title: Natural Language Workflow Concepts to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLGraph["AcyclicWorkflowGraph"]
        NLLoop["LoopSubGraphExecution"]
        NLParallel["ParallelNodeForkJoin"]
        NLMerge["MultiBranchAggregation"]
    end

    subgraph "CodeEntitySpace"
        Scheduler["Scheduler internal/agent/canvas/scheduler.go"]
        CompileFn["Compile internal/agent/canvas/scheduler.go:43"]
        LoopExp["buildLoopExpansion internal/agent/canvas/loop_subgraph.go:77"]
        ParallelExt["AddParallelNode internal/agent/workflowx/parallel.go"]
        TerminalMerge["__canvas_terminal_merge__ internal/agent/canvas/scheduler.go:41"]
    end

    NLGraph --> Scheduler
    Scheduler --> CompileFn
    NLLoop --> LoopExp
    NLParallel --> ParallelExt
    NLMerge --> TerminalMerge
```
Sources: [internal/agent/canvas/scheduler.go:34-43](), [internal/agent/canvas/loop_subgraph.go:77](), [internal/agent/workflowx/parallel.go]()

### Diagram B: Streaming and Frontend Event Handling

Title: Streaming Concepts to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLSSE["ServerSentEventsStream"]
        NLEvent["NodeMessageEventFrames"]
        NLDebug["AgentDebugForms"]
        NLThink["ThinkingSectionUI"]
    end

    subgraph "CodeEntitySpace"
        Runner["Runner internal/agent/canvas/runner.go"]
        RunEventStruct["RunEvent internal/agent/canvas/runner.go:81"]
        SSEHook["useSendMessageBySSE web/src/hooks/use-send-message.ts:134"]
        DebugContent["DebugContent web/src/pages/agent/debug-content/index.tsx:45"]
        FindMessageFn["findMessageFromList web/src/pages/agent/chat/use-send-agent-message.ts:44"]
    end

    NLSSE --> Runner
    NLEvent --> RunEventStruct
    RunEventStruct --> SSEHook
    SSEHook --> FindMessageFn
    NLDebug --> DebugContent
    NLThink --> FindMessageFn
```
Sources: [internal/agent/canvas/runner.go:17-87](), [web/src/hooks/use-send-message.ts:134-221](), [web/src/pages/agent/debug-content/index.tsx:45-106](), [web/src/pages/agent/chat/use-send-agent-message.ts:44-113]()

---

## 7. Core Functions and Classes Summary

| Concept | Code Symbol | Description |
| :--- | :--- | :--- |
| Workflow Scheduler | `Scheduler` / `BuildWorkflow` | Compiles DSL into eino graph topologies |
| Node Execution Lambda | `buildNodeBody` | Wraps component logic in eino node invocation |
| Loop Sub-graph | `buildLoopExpansion` | Collapses loops into sub-workflows with termination logic |
| Parallel Extension | `workflowx.AddParallelNode` | Executes sub-workflows concurrently with checkpointing |
| Runner & Emitter | `Runner` / `RunEvent` | Drives workflow execution and emits stream events |
| Pre/Post State Sync | `statePre` / `statePost` | Synchronizes node input/output buckets in `CanvasState` |
| Frontend SSE Parser | `useSendMessageBySSE` | Consumes and parses SSE streams in the React UI |
| Agent Chat Hook | `useSendAgentMessage` | Manages message lifecycle and agent communication |
| Message Parsing | `findMessageFromList` | Extracts content, thinking tags, audio, and errors from SSE events |
| Debug Panel | `DebugContent` | Renders dynamic parameter input forms and node debugging |

Sources: [internal/agent/canvas/scheduler.go](), [internal/agent/canvas/node_body.go](), [internal/agent/canvas/loop_subgraph.go](), [internal/agent/canvas/runner.go](), [web/src/hooks/use-send-message.ts](), [web/src/pages/agent/chat/use-send-agent-message.ts](), [web/src/pages/agent/debug-content/index.tsx]()

---

# Page: State and Variable Management

# State and Variable Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/agent/agent_workflow/tool_components.md](docs/guides/agent/agent_workflow/tool_components.md)
- [internal/agent/component/agent_artifact_test.go](internal/agent/component/agent_artifact_test.go)
- [internal/agent/component/artifact_markdown_test.go](internal/agent/component/artifact_markdown_test.go)
- [internal/agent/component/code_exec_artifact_test.go](internal/agent/component/code_exec_artifact_test.go)
- [internal/agent/component/fixture_stubs.go](internal/agent/component/fixture_stubs.go)
- [internal/agent/component/production_chain_fixes_test.go](internal/agent/component/production_chain_fixes_test.go)
- [internal/agent/component/retrieval_swap_test.go](internal/agent/component/retrieval_swap_test.go)
- [internal/agent/component/tool_component.go](internal/agent/component/tool_component.go)
- [internal/agent/component/universe_a_wrappers.go](internal/agent/component/universe_a_wrappers.go)
- [internal/agent/component/verify_p1_test.go](internal/agent/component/verify_p1_test.go)
- [internal/agent/retrievalbridge/runtime_adapter.go](internal/agent/retrievalbridge/runtime_adapter.go)
- [internal/agent/retrievalbridge/runtime_adapter_test.go](internal/agent/retrievalbridge/runtime_adapter_test.go)
- [internal/agent/runtime/state.go](internal/agent/runtime/state.go)
- [internal/agent/runtime/state_test.go](internal/agent/runtime/state_test.go)
- [internal/agent/tool/agentic_search.go](internal/agent/tool/agentic_search.go)
- [internal/agent/tool/code_exec.go](internal/agent/tool/code_exec.go)
- [internal/agent/tool/code_exec_test.go](internal/agent/tool/code_exec_test.go)
- [internal/agent/tool/github.go](internal/agent/tool/github.go)
- [internal/agent/tool/github_test.go](internal/agent/tool/github_test.go)
- [internal/agent/tool/registry.go](internal/agent/tool/registry.go)
- [internal/agent/tool/retrieval.go](internal/agent/tool/retrieval.go)
- [internal/agent/tool/retrieval_nlp.go](internal/agent/tool/retrieval_nlp.go)
- [internal/agent/tool/retrieval_nlp_test.go](internal/agent/tool/retrieval_nlp_test.go)
- [internal/agent/tool/retrieval_service.go](internal/agent/tool/retrieval_service.go)
- [internal/agent/tool/retrieval_test.go](internal/agent/tool/retrieval_test.go)
- [internal/agent/tool/retrieval_wiring_test.go](internal/agent/tool/retrieval_wiring_test.go)
- [web/src/components/ui/command.tsx](web/src/components/ui/command.tsx)
- [web/src/components/xyflow/base-node.tsx](web/src/components/xyflow/base-node.tsx)
- [web/src/pages/agent/canvas/node/node-header.tsx](web/src/pages/agent/canvas/node/node-header.tsx)
- [web/src/pages/agent/canvas/node/variable-assigner-node.tsx](web/src/pages/agent/canvas/node/variable-assigner-node.tsx)
- [web/src/pages/agent/form/components/prompt-editor/__tests__/insert-variable-trigger.test.ts](web/src/pages/agent/form/components/prompt-editor/__tests__/insert-variable-trigger.test.ts)
- [web/src/pages/agent/form/components/prompt-editor/enter-key-plugin.tsx](web/src/pages/agent/form/components/prompt-editor/enter-key-plugin.tsx)
- [web/src/pages/agent/form/components/prompt-editor/index.css](web/src/pages/agent/form/components/prompt-editor/index.css)
- [web/src/pages/agent/form/components/prompt-editor/index.tsx](web/src/pages/agent/form/components/prompt-editor/index.tsx)
- [web/src/pages/agent/form/components/prompt-editor/insert-variable-trigger.ts](web/src/pages/agent/form/components/prompt-editor/insert-variable-trigger.ts)
- [web/src/pages/agent/form/components/prompt-editor/paste-handler-plugin.tsx](web/src/pages/agent/form/components/prompt-editor/paste-handler-plugin.tsx)
- [web/src/pages/agent/form/components/prompt-editor/utils.ts](web/src/pages/agent/form/components/prompt-editor/utils.ts)
- [web/src/pages/agent/form/components/prompt-editor/variable-node.tsx](web/src/pages/agent/form/components/prompt-editor/variable-node.tsx)
- [web/src/pages/agent/form/components/prompt-editor/variable-on-change-plugin.tsx](web/src/pages/agent/form/components/prompt-editor/variable-on-change-plugin.tsx)
- [web/src/pages/agent/form/components/prompt-editor/variable-path-transform.ts](web/src/pages/agent/form/components/prompt-editor/variable-path-transform.ts)
- [web/src/pages/agent/form/components/prompt-editor/variable-picker-plugin.tsx](web/src/pages/agent/form/components/prompt-editor/variable-picker-plugin.tsx)
- [web/src/pages/agent/form/components/query-variable.tsx](web/src/pages/agent/form/components/query-variable.tsx)
- [web/src/pages/agent/form/components/select-with-secondary-menu.tsx](web/src/pages/agent/form/components/select-with-secondary-menu.tsx)
- [web/src/pages/agent/form/components/structured-output-secondary-menu.tsx](web/src/pages/agent/form/components/structured-output-secondary-menu.tsx)
- [web/src/pages/agent/form/loop-form/loop-termination-condition.tsx](web/src/pages/agent/form/loop-form/loop-termination-condition.tsx)
- [web/src/pages/agent/form/variable-assigner-form/dynamic-variables.tsx](web/src/pages/agent/form/variable-assigner-form/dynamic-variables.tsx)
- [web/src/pages/agent/form/variable-assigner-form/index.tsx](web/src/pages/agent/form/variable-assigner-form/index.tsx)
- [web/src/pages/agent/form/variable-assigner-form/schema.ts](web/src/pages/agent/form/variable-assigner-form/schema.ts)
- [web/src/pages/agent/hooks/use-build-structured-output.ts](web/src/pages/agent/hooks/use-build-structured-output.ts)
- [web/src/pages/agent/hooks/use-get-begin-query.tsx](web/src/pages/agent/hooks/use-get-begin-query.tsx)
- [web/src/pages/agent/use-agent-history-manager.ts](web/src/pages/agent/use-agent-history-manager.ts)
- [web/src/pages/agent/utils/filter-agent-structured-output.ts](web/src/pages/agent/utils/filter-agent-structured-output.ts)

</details>



## Purpose and Scope

This page details the implementation of state and variable management within the RAGFlow Agent and Workflow system. It covers the runtime `CanvasState` in Go responsible for managing workflow execution state, variable resolution mechanisms (`sys.*`, `env.*`, `component@output`, and `begin@key`), the Lexical-based prompt editor's variable pickers in the React frontend (`[web/src/pages/agent/form/components/prompt-editor/index.tsx:1-40]`), structured output resolution (`[web/src/pages/agent/form/components/structured-output-secondary-menu.tsx:1-30]`), and global variable assignment.

Sources: [web/src/pages/agent/form/components/prompt-editor/index.tsx:1-40](), [web/src/pages/agent/form/components/structured-output-secondary-menu.tsx:1-30]()

---

## Variable Naming Conventions and Scopes

Variable names in RAGFlow follow precise conventions to denote their scope and resolution path across workflows and prompts.

| Scope | Syntax | Example | Description |
| :--- | :--- | :--- | :--- |
| **System** | `sys.<name>` | `sys.query`, `sys.user_id` | Built-in runtime and execution context variables. |
| **Environment** | `env.<name>` | `env.api_key` | Persisted global environment variables accessible across runs. |
| **Begin Inputs** | `begin@<key>` | `begin@query` | Inputs defined by the Begin node of the workflow canvas. |
| **Component Outputs** | `<component_id>@<output_name>` | `Retrieval:r1@formalized_content` | Outputs generated by specific nodes in the graph execution. |

Variables embedded within prompt templates use double curly braces (e.g., `{{sys.query}}` or `{{Retrieval:r1@formalized_content}}`). In the React frontend, these are parsed into lexical `VariableNode` instances for structured manipulation (`[web/src/pages/agent/form/components/prompt-editor/index.tsx:49-55]`).

Sources: [web/src/pages/agent/hooks/use-get-begin-query.tsx:144-214](), [web/src/pages/agent/form/components/prompt-editor/index.tsx:49-55]()

---

## Frontend Prompt Editor and Variable Selection

### Prompt Editor and Lexical Integration

Implemented in `[web/src/pages/agent/form/components/prompt-editor/index.tsx]()`, the prompt editor utilizes the Lexical editor framework:
- Supports rich-text editing with embedded `VariableNode` elements (`[web/src/pages/agent/form/components/prompt-editor/index.tsx:49-55]()`).
- Provides toolbar actions for inserting variables (`[web/src/pages/agent/form/components/prompt-editor/index.tsx:90-93]()`) and toggling path query auto-merging (`[web/src/pages/agent/form/components/prompt-editor/index.tsx:119-138]()`).

### Variable Picker Plugins and Selectors

- **`VariablePickerMenuPlugin`**: Located in `[web/src/pages/agent/form/components/prompt-editor/variable-picker-plugin.tsx]()`, this plugin handles typeahead popup menus when typing `{{` or clicking the variable icon, rendering hierarchical variable groups, icons, and data types (`[web/src/pages/agent/form/components/prompt-editor/variable-picker-plugin.tsx:67-151]()`).
- **`QueryVariable`**: Bound via `[web/src/pages/agent/form/components/query-variable.tsx]()`, this component integrates variable pickers with React Hook Form, leveraging type filtering through `useFilterQueryVariableOptionsByTypes` (`[web/src/pages/agent/form/components/query-variable.tsx:34-100]()`).
- **`GroupedSelectWithSecondaryMenu`**: Located in `[web/src/pages/agent/form/components/select-with-secondary-menu.tsx]()`, this component renders searchable dropdowns with secondary hover menus for nested objects.

### Structured Outputs

For complex JSON or object-valued outputs (such as structured agent responses or tool outputs), RAGFlow uses `StructuredOutputSecondaryMenu` (`[web/src/pages/agent/form/components/structured-output-secondary-menu.tsx:32-165]()`):
- Recursively traverses JSON schema properties and items (`[web/src/pages/agent/form/components/structured-output-secondary-menu.tsx:64-119]()`).
- Allows selecting nested keys via dot notation (e.g., `Agent:a1@structured.summary`) backed by helper hooks in `[web/src/pages/agent/hooks/use-build-structured-output.ts:35-159]()`.

Sources: [web/src/pages/agent/form/components/prompt-editor/index.tsx:49-138](), [web/src/pages/agent/form/components/prompt-editor/variable-picker-plugin.tsx:67-151](), [web/src/pages/agent/form/components/query-variable.tsx:34-100](), [web/src/pages/agent/form/components/structured-output-secondary-menu.tsx:32-165](), [web/src/pages/agent/hooks/use-build-structured-output.ts:35-159]()

---

## Go Runtime State Management

The backend Go runtime maintains workflow execution state and orchestrates resolution via component data bindings and graph evaluation contexts.

### Core Data Structures and Concurrency Control

- Execution state and variable storage rely on synchronized maps for globals (`env.*`), system properties (`sys.*`), and per-component output matrices (`Outputs[componentID][outputKey]`).
- Thread safety is enforced using synchronization primitives permitting concurrent read access during variable resolution and exclusive locking when component outputs are merged.

Sources: [web/src/pages/agent/hooks/use-get-begin-query.tsx:215-228]()

---

## Variable Resolution and State Data Flow

### Title: Code Entity Bridge: Go Runtime State & Variable Resolution Flow
```mermaid
flowchart TD
    PromptText[""PromptText with Variables""] --> Scheduler[""internal/agent/canvas/scheduler.go""]
    Scheduler --> GetState[""internal/agent/runtime/state.go""]
    GetState --> CanvasStateObj[""CanvasState struct""]
    CanvasStateObj --> RWMutex[""sync.RWMutex concurrency lock""]
    RWMutex --> OutputStore[""Outputs map: Outputs[componentID][key]""]
    OutputStore --> CompInvoke[""internal/agent/component/universe_a_wrappers.go""]
```
Sources: [web/src/pages/agent/hooks/use-get-begin-query.tsx:215-228](), [internal/agent/component/universe_a_wrappers.go:199-213]()

### Title: Code Entity Bridge: Frontend Variable Picker and Structured Output Resolution Flow
```mermaid
flowchart LR
    UserTrigger[""User types '{{' or clicks variable icon""] --> LexicalPlugin[""VariablePickerMenuPlugin (variable-picker-plugin.tsx)""]
    LexicalPlugin --> QueryVar[""QueryVariable (query-variable.tsx)""]
    QueryVar --> SelectMenu[""GroupedSelectWithSecondaryMenu (select-with-secondary-menu.tsx)""]
    SelectMenu --> StructMenu[""StructuredOutputSecondaryMenu (structured-output-secondary-menu.tsx)""]
    StructMenu --> GraphStore[""useGraphStore & useBuildStructuredOutput (use-build-structured-output.ts)""]
```
Sources: [web/src/pages/agent/form/components/prompt-editor/variable-picker-plugin.tsx:1-151](), [web/src/pages/agent/form/components/query-variable.tsx:32-100](), [web/src/pages/agent/form/components/select-with-secondary-menu.tsx:61-105](), [web/src/pages/agent/form/components/structured-output-secondary-menu.tsx:32-165](), [web/src/pages/agent/hooks/use-build-structured-output.ts:1-180]()

---

## System Variables (`sys.*`) and Environment Variables (`env.*`)

- **System Variables (`sys.*`)**: Injected automatically by the runtime to provide execution context, such as `sys.query`, `sys.user_id`, `sys.tenant_id`, and `sys.date`.
- **Environment Variables (`env.*`)**: Persisted within the canvas DSL JSON under the `globals` key, allowing global state sharing across nodes and conversation turns (`[web/src/pages/agent/hooks/use-get-begin-query.tsx:208-226]()`). Users can manage these values via the global variable sheet UI.

Sources: [web/src/pages/agent/hooks/use-get-begin-query.tsx:208-226]()

---

# Page: Agent Tools and ReAct Loop

# Agent Tools and ReAct Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/agent/agent_workflow/tool_components.md](docs/guides/agent/agent_workflow/tool_components.md)
- [internal/agent/component/agent_artifact_test.go](internal/agent/component/agent_artifact_test.go)
- [internal/agent/component/artifact_markdown_test.go](internal/agent/component/artifact_markdown_test.go)
- [internal/agent/component/code_exec_artifact_test.go](internal/agent/component/code_exec_artifact_test.go)
- [internal/agent/component/fixture_stubs.go](internal/agent/component/fixture_stubs.go)
- [internal/agent/component/production_chain_fixes_test.go](internal/agent/component/production_chain_fixes_test.go)
- [internal/agent/component/retrieval_swap_test.go](internal/agent/component/retrieval_swap_test.go)
- [internal/agent/component/tool_component.go](internal/agent/component/tool_component.go)
- [internal/agent/component/universe_a_wrappers.go](internal/agent/component/universe_a_wrappers.go)
- [internal/agent/component/verify_p1_test.go](internal/agent/component/verify_p1_test.go)
- [internal/agent/retrievalbridge/runtime_adapter.go](internal/agent/retrievalbridge/runtime_adapter.go)
- [internal/agent/retrievalbridge/runtime_adapter_test.go](internal/agent/retrievalbridge/runtime_adapter_test.go)
- [internal/agent/runtime/state.go](internal/agent/runtime/state.go)
- [internal/agent/runtime/state_test.go](internal/agent/runtime/state_test.go)
- [internal/agent/tool/agentic_search.go](internal/agent/tool/agentic_search.go)
- [internal/agent/tool/code_exec.go](internal/agent/tool/code_exec.go)
- [internal/agent/tool/code_exec_test.go](internal/agent/tool/code_exec_test.go)
- [internal/agent/tool/github.go](internal/agent/tool/github.go)
- [internal/agent/tool/github_test.go](internal/agent/tool/github_test.go)
- [internal/agent/tool/registry.go](internal/agent/tool/registry.go)
- [internal/agent/tool/retrieval.go](internal/agent/tool/retrieval.go)
- [internal/agent/tool/retrieval_nlp.go](internal/agent/tool/retrieval_nlp.go)
- [internal/agent/tool/retrieval_nlp_test.go](internal/agent/tool/retrieval_nlp_test.go)
- [internal/agent/tool/retrieval_service.go](internal/agent/tool/retrieval_service.go)
- [internal/agent/tool/retrieval_test.go](internal/agent/tool/retrieval_test.go)
- [internal/agent/tool/retrieval_wiring_test.go](internal/agent/tool/retrieval_wiring_test.go)
- [internal/dao/mcp.go](internal/dao/mcp.go)
- [internal/dao/mcp_test.go](internal/dao/mcp_test.go)
- [internal/handler/mcp.go](internal/handler/mcp.go)
- [internal/handler/mcp_test.go](internal/handler/mcp_test.go)
- [internal/service/mcp.go](internal/service/mcp.go)
- [internal/service/mcp_test.go](internal/service/mcp_test.go)
- [web/src/hooks/use-mcp-request.ts](web/src/hooks/use-mcp-request.ts)
- [web/src/interfaces/database/mcp.ts](web/src/interfaces/database/mcp.ts)
- [web/src/interfaces/request/mcp.ts](web/src/interfaces/request/mcp.ts)
- [web/src/pages/user-setting/mcp/edit-mcp-dialog.tsx](web/src/pages/user-setting/mcp/edit-mcp-dialog.tsx)
- [web/src/pages/user-setting/mcp/index.tsx](web/src/pages/user-setting/mcp/index.tsx)
- [web/src/pages/user-setting/mcp/use-bulk-operate-mcp.tsx](web/src/pages/user-setting/mcp/use-bulk-operate-mcp.tsx)
- [web/src/pages/user-setting/mcp/use-import-mcp.ts](web/src/pages/user-setting/mcp/use-import-mcp.ts)
- [web/src/services/mcp-server-service.ts](web/src/services/mcp-server-service.ts)

</details>



This document describes the Agent component's tool integration system, its implementation of the ReAct (Reasoning + Acting) pattern for multi-step problem-solving, and Model Context Protocol (MCP) tool hosting. The Agent component orchestrates iterative workflows where language models reason about tasks, invoke external tools or remote MCP sessions, observe results, and synthesize final answers.

Sources: `[internal/agent/component/agent.go:1-180]()`, `[internal/agent/tool/registry.go:1-162]()`, `[internal/agent/tool/retrieval.go:1-170]()`, `[internal/agent/tool/code_exec.go:1-177]()`

---

## 1. Agent Component Overview

The Agent component is a specialized LLM component that implements ReAct-style tool use. Unlike a standard LLM component that generates single-shot text responses, the Agent can analyze tasks, plan actions by selecting tools, and reflect on observations to determine next steps.

### Agent vs. LLM Component

| Feature             | LLM Component                    | Agent Component                                                           |
|---------------------|---------------------------------|--------------------------------------------------------------------------|
| **Tool access**      | None                            | Built-in, MCP, and Sub-Agents `[internal/agent/component/agent.go:88-90]()` |
| **Iterations**       | Single-shot                     | Multi-turn (`MaxRounds`) `[internal/agent/component/agent.go:93]()`         |
| **Logic Implementation** | `LLM` class (Python)          | `AgentComponent` struct (Go) `[internal/agent/component/agent.go:74]()`     |

The Go `AgentComponent` struct `[internal/agent/component/agent.go:74]()` is a multi-turn ReAct agent powered by the `eino` framework's `flow/agent/react` package. It uses RAGFlow's model layer (`models.EinoChatModel`) as a `ToolCallingChatModel`. The `AgentComponent` wires `AgentParam.Tools` into `eino`'s native `react.AgentConfig.ToolsConfig` `[internal/agent/component/agent.go:3-11]()`.

Sources: `[internal/agent/component/agent.go:3-93]()`

---

## 2. Tool Integration Architecture and Go Tool Registry

The Agent architecture bridges the gap between high-level LLM reasoning and low-level code execution by mapping model tool-calls to specific Go objects or remote MCP sessions via a centralized tool registry.

### Tool Registry and Mapping

Diagram: Tool Registry Mapping Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentComponentGo["AgentComponent"]
        AgentFormFrontend["IAgentForm"]
    end

    subgraph "CodeEntitySpace"
        CodeExecTool["tool.CodeExecTool"]
        RetrievalTool["tool.RetrievalTool"]
        ToolRegistry["tool.registry"]
    end

    subgraph "MappingLogic"
        UniverseWrappersGo["component.retrievalComponent"]
    end

    AgentFormFrontend -->|defines tools array| AgentComponentGo
    AgentComponentGo -->|builds tools via| ToolRegistry
    ToolRegistry -->|Factory pattern| CodeExecTool
    ToolRegistry -->|Factory pattern| RetrievalTool

    UniverseWrappersGo -->|newRetrievalComponent| RetrievalTool
    UniverseWrappersGo -->|Invoke| RetrievalTool
```
Sources: `[internal/agent/tool/registry.go:33-79]()`, `[internal/agent/component/universe_a_wrappers.go:159-172]()`, `[internal/agent/component/agent.go:88-93]()`, `[web/src/interfaces/database/agent.ts:196-223]()`

**Explanation:**  
The Agent frontend defines agent tools, which the `AgentComponent` maps to the internal Go tool registry using a normalization and factory pattern to instantiate concrete tool implementations. Some tools are implemented as Go wrappers adapting Python-origin tools or directly implemented in Go. The `internal/agent/component/universe_a_wrappers.go` file contains specialized wrappers bridging Canvas components to tool implementations like `retrievalComponent` `[internal/agent/component/universe_a_wrappers.go:151-169]()`.

Sources: `[internal/agent/tool/registry.go:33-79]()`, `[internal/agent/component/universe_a_wrappers.go:159-172]()`, `[internal/agent/component/agent.go:88-93]()`, `[web/src/interfaces/database/agent.ts:196-223]()`

### Go Tool Registry (`internal/agent/tool/`)

The Go port implements a centralized tool registry in `internal/agent/tool/registry.go` containing over 20 built-in tools `[internal/agent/tool/registry.go:36-79]()`. This registry uses a `Factory` type `[internal/agent/tool/registry.go:34]()` to build Eino-compatible `einotool.BaseTool` instances.

- **Tool Registration:** Tools are registered in a `registry` map keyed by canonical snake_case names (`"code_exec"`, `"retrieval"`, `"execute_sql"`, etc.) `[internal/agent/tool/registry.go:36-79]()`.
- **Canvas Name Normalization:** Canvas DSL uses different casing and naming (e.g., `"CodeExec"`) which is mapped to canonical registry keys via `canvasToolNames` `[internal/agent/tool/registry.go:81-98]()`.
- **Tool Instantiation APIs:**  
  - `BuildByName(name string, params map[string]any)` resolves a single tool name into a constructed tool instance `[internal/agent/tool/registry.go:119-157]()`.
- **Example Registered Tools:**  
  - Data/Search: `akshare`, `arxiv`, `duckduckgo`, `google`, `google_scholar`, `pubmed`, `wikipedia`, `yahoo_finance`, `tavily` `[internal/agent/tool/registry.go:36-79]()`.
  - Execution & Developer: `code_exec`, `execute_sql` `[internal/agent/tool/registry.go:40-50]()`.
  - Retrieval & RAG: `retrieval`, `dataset_navigation_by_tree`, `wiki_query` `[internal/agent/tool/registry.go:42-63]()`.
  - Utilities: `bgpt`, `crawler`, `deepl`, `email`, `github`, `keenable`, `qweather`, `querit`, `tushare`, `wencai` `[internal/agent/tool/registry.go:39-74]()`.

Sources: `[internal/agent/tool/registry.go:36-157]()`

---

## 3. Model Context Protocol (MCP) Integration

RAGFlow integrates the Model Context Protocol (MCP) to allow agents to interact dynamically with external or internal MCP servers exposing structured tools that the agent can discover and invoke during execution.

### MCP Server Modes
- **Self-Host Mode (Default):** MCP server authenticates using a static API key bound to one tenant, limiting access scope accordingly.  
- **Host Mode:** Each MCP client request includes dynamic `api_key` or `Authorization` headers controlling the tenant access for that request.  

### MCP Server Management and Tool Discovery
The backend manages MCP servers through `MCPService` and `MCPServerDAO` `[internal/service/mcp.go:51-53]()`. When an MCP server is created or updated, RAGFlow fetches available tools via `fetchMCPTools` `[internal/service/mcp.go:147-156]()`:

```go
tools, err := fetchMCPTools(ctx, req.URL, req.ServerType, headers, variables, req.Timeout)
```

`fetchMCPTools` uses client wrappers to communicate over HTTP stream or SSE endpoints (`/mcp` and `/sse`), applies JSON-RPC semantics, and parses tool schema JSON blobs. These tools then become part of the agent's tool registry at runtime.

Sources: `[internal/service/mcp.go:45-206]()`, `[internal/handler/mcp.go:40-133]()`

---

## 4. ReAct Loop and Execution Flow

The Agent uses the ReAct pattern (Reasoning + Acting) to perform multi-step reasoning and tool invocation iteratively until a final output or a maximum step limit.

### Execution Logic and State Management

Diagram: ReAct Agent Execution Architecture
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CanvasState["runtime.CanvasState"]
        AgentComponent["component.AgentComponent"]
        EinoChatModel["models.EinoChatModel"]
    end

    subgraph "CodeEntitySpace"
        EinoReactAgent["react.Agent"]
        EinoBaseTool["einotool.BaseTool"]
        GoToolRegistry["tool.registry"]
    end

    CanvasState -->|Invoke| AgentComponent
    AgentComponent -->|builds| EinoChatModel
    AgentComponent -->|builds tools via| GoToolRegistry
    GoToolRegistry -->|returns| EinoBaseTool
    AgentComponent -->|runs| EinoReactAgent
    EinoReactAgent -->|iterates with| EinoChatModel
    EinoReactAgent -->|calls| EinoBaseTool
    EinoBaseTool -->|returns observations| EinoReactAgent
    EinoReactAgent -->|outputs final message| AgentComponent
    AgentComponent -->|updates| CanvasState
```
Sources: `[internal/agent/component/agent.go:74-176]()`, `[internal/agent/tool/registry.go:114-143]`, `[internal/entity/models/llm.go:10-12]()`, `[internal/agent/runtime/state.go:60-74]()`

### ReAct Iteration Details
1. **Initialization**:  
   The `AgentComponent` is created with parameters (`AgentParam`) including `ModelID`, a list of tool names, optional per-tool parameters, and `MaxRounds` limiting the iteration count `[internal/agent/component/agent.go:79-112]()`.

2. **Tool Construction**:  
   The `buildAgentTools` function builds all tools declared for the agent by calling `tool.BuildAll`. This resolves tool names to concrete `BaseTool` instances using the tool registry and parameter maps `[internal/agent/component/agent.go:169]`, `[internal/agent/tool/registry.go:128-157]()`.

3. **Model Instantiation**:  
   `buildAgentChatModel` creates an `EinoChatModel` from the specified `ModelID`, which is wrapped as a `ToolCallingChatModel` capable of invoking tools `[internal/entity/models/llm.go:10-12]`, `[internal/agent/component/agent.go:161]()`.

4. **ReAct Execution**:  
   The core multi-step reasoning logic is within `runEinoReActAgent`, which instantiates an `eino` `react.Agent` configured with the `ToolCallingChatModel`, injected tools, and maximum step count (`MaxStep`) controlling iterations `[internal/agent/component/agent.go:162-172]()`.

5. **Reasoning Loop**:  
   The `eino` agent repeatedly generates thoughts, selects tools, executes them to get observations, and feeds them back until completion or `MaxRounds` is exceeded `[internal/agent/component/agent.go:173-176]()`.

6. **Output**:  
   After completion, the `AgentComponent` returns a map containing `content`, tool call logs, and artifacts `[internal/agent/component/agent.go:145-154]()`.

Sources: `[internal/agent/component/agent.go:74-176]()`, `[internal/agent/tool/registry.go:114-143]`, `[internal/entity/models/llm.go:10-12]`, `[internal/agent/runtime/state.go:60-74]()`

---

## 5. Specialized Tool Implementations

### Retrieval Tool

The `Retrieval` tool allows agents to issue vector+keyword queries against underlying knowledge bases, datasets, or user memories.

- The `retrievalComponent` defined in `internal/agent/component/universe_a_wrappers.go` wraps `agenttool.RetrievalTool` to inject DSL-level defaults and resolve runtime overrides `[internal/agent/component/universe_a_wrappers.go:151-169]()`.
- It manages querying the registered `RetrievalService` (backed by `nlp.RetrievalService`) which orchestrates hybrid vector/BM25 retrieval plus optional reranking `[internal/agent/tool/retrieval_service.go:28-35]()`.
- The output is structured retrieval chunks with essential properties used to supply agent observations downstream `[internal/agent/tool/retrieval.go:73-87]()`.

Sources: `[internal/agent/component/universe_a_wrappers.go:151-169]()`, `[internal/agent/tool/retrieval_service.go:28-35]`, `[internal/agent/tool/retrieval.go:73-87]()`, `[internal/agent/tool/retrieval_nlp.go:92-179]()`

### CodeExec Tool

The `CodeExec` tool provides a sandboxed Python/JavaScript code executor integrated with the Agent framework.

- The `CodeExecTool` struct `[internal/agent/tool/code_exec.go:93]()` implements the `InvokableTool` interface.
- It enforces strict business-level contracts on code outputs, ensuring consistent JSON-serializable results `[internal/agent/tool/code_exec.go:79-90]()`.
- It collects and exposes artifact files automatically generated in an `artifacts/` directory, such as PDFs, CSVs, or plots `[internal/agent/tool/code_exec.go:49-53]()`.
- The tool dispatches execution to a registered `SandboxClient` `[internal/agent/tool/code_exec.go:153-154]()`.

Sources: `[internal/agent/tool/code_exec.go:49-177]()`

---

# Page: Canvas API, Templates and Management

# Canvas API, Templates and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/canvas/message_predecessor_test.go](internal/agent/canvas/message_predecessor_test.go)
- [internal/agent/canvas/scheduler_test.go](internal/agent/canvas/scheduler_test.go)
- [internal/agent/component/begin.go](internal/agent/component/begin.go)
- [internal/agent/component/begin_test.go](internal/agent/component/begin_test.go)
- [internal/handler/agent_webhook.go](internal/handler/agent_webhook.go)
- [internal/handler/agent_webhook_schema.go](internal/handler/agent_webhook_schema.go)
- [internal/handler/agent_webhook_schema_test.go](internal/handler/agent_webhook_schema_test.go)
- [internal/handler/agent_webhook_test.go](internal/handler/agent_webhook_test.go)
- [internal/handler/agent_webhook_trace.go](internal/handler/agent_webhook_trace.go)
- [internal/handler/agent_webhook_trace_poll_test.go](internal/handler/agent_webhook_trace_poll_test.go)
- [internal/handler/agent_webhook_trace_test.go](internal/handler/agent_webhook_trace_test.go)
- [internal/handler/agent_webhook_workflow_test.go](internal/handler/agent_webhook_workflow_test.go)
- [web/src/components/card-container.tsx](web/src/components/card-container.tsx)
- [web/src/components/home-card.tsx](web/src/components/home-card.tsx)
- [web/src/components/parser-tree-select/index.test.tsx](web/src/components/parser-tree-select/index.test.tsx)
- [web/src/components/parser-tree-select/index.tsx](web/src/components/parser-tree-select/index.tsx)
- [web/src/components/parser-tree-select/use-parser-tree-data.tsx](web/src/components/parser-tree-select/use-parser-tree-data.tsx)
- [web/src/components/parser-unavailable-label.tsx](web/src/components/parser-unavailable-label.tsx)
- [web/src/components/pipeline-version-label.tsx](web/src/components/pipeline-version-label.tsx)
- [web/src/hooks/__tests__/use-canvas-version-list.test.tsx](web/src/hooks/__tests__/use-canvas-version-list.test.tsx)
- [web/src/hooks/use-agent-request.ts](web/src/hooks/use-agent-request.ts)
- [web/src/interfaces/database/agent.ts](web/src/interfaces/database/agent.ts)
- [web/src/pages/agent/components/publish-confirm-dialog.tsx](web/src/pages/agent/components/publish-confirm-dialog.tsx)
- [web/src/pages/agent/form/begin-form/__tests__/use-watch-change.test.tsx](web/src/pages/agent/form/begin-form/__tests__/use-watch-change.test.tsx)
- [web/src/pages/agent/form/begin-form/webhook/__tests__/request-schema.test.tsx](web/src/pages/agent/form/begin-form/webhook/__tests__/request-schema.test.tsx)
- [web/src/pages/agent/form/retrieval-form/next.tsx](web/src/pages/agent/form/retrieval-form/next.tsx)
- [web/src/pages/agent/form/tool-form/retrieval-form/index.tsx](web/src/pages/agent/form/tool-form/retrieval-form/index.tsx)
- [web/src/pages/agent/hooks/use-save-graph.ts](web/src/pages/agent/hooks/use-save-graph.ts)
- [web/src/pages/agent/index.tsx](web/src/pages/agent/index.tsx)
- [web/src/pages/agent/version-dialog/index.test.tsx](web/src/pages/agent/version-dialog/index.test.tsx)
- [web/src/pages/agent/version-dialog/index.tsx](web/src/pages/agent/version-dialog/index.tsx)
- [web/src/pages/agents/agent-card.tsx](web/src/pages/agents/agent-card.tsx)
- [web/src/pages/agents/agent-dropdown.tsx](web/src/pages/agents/agent-dropdown.tsx)
- [web/src/pages/agents/agent-templates.tsx](web/src/pages/agents/agent-templates.tsx)
- [web/src/pages/agents/create-agent-dialog.tsx](web/src/pages/agents/create-agent-dialog.tsx)
- [web/src/pages/agents/create-agent-form.tsx](web/src/pages/agents/create-agent-form.tsx)
- [web/src/pages/agents/template-card.tsx](web/src/pages/agents/template-card.tsx)
- [web/src/pages/agents/template-retrieval-binding.test.ts](web/src/pages/agents/template-retrieval-binding.test.ts)
- [web/src/pages/agents/template-retrieval-binding.ts](web/src/pages/agents/template-retrieval-binding.ts)
- [web/src/pages/agents/template-sidebar.tsx](web/src/pages/agents/template-sidebar.tsx)
- [web/src/pages/agents/use-rename-agent.ts](web/src/pages/agents/use-rename-agent.ts)
- [web/src/pages/dataset/dataset/use-document-pipeline-version.test.ts](web/src/pages/dataset/dataset/use-document-pipeline-version.test.ts)
- [web/src/pages/dataset/dataset/use-document-pipeline-version.ts](web/src/pages/dataset/dataset/use-document-pipeline-version.ts)
- [web/src/services/agent-service.ts](web/src/services/agent-service.ts)
- [web/src/utils/__tests__/form.test.ts](web/src/utils/__tests__/form.test.ts)
- [web/src/utils/form.ts](web/src/utils/form.ts)

</details>



This document describes the HTTP API endpoints, webhook triggers, tracing mechanisms, versioning, sharing, embedding, and management operations for Canvas workflows in RAGFlow. Canvas workflows (also called Agents or DataFlows) are visual workflow definitions that can be created, executed, versioned, shared, and triggered via webhooks. For details about Canvas execution internals, see [Canvas Engine and DSL](8.1). For component architecture, see [Component System Architecture](8.2).

**Purpose and Scope**: This page covers the REST API layer, database services for Canvas persistence, agent sessions and webhook tracing logs, security validation, webhooks and embedding, and the agent template gallery in the React frontend. The description focuses on the Go-native backend implementation (`internal/service/agent.go`, `internal/handler/agent.go`, `internal/handler/agent_webhook.go`, `internal/dao/user_canvas.go`) and the React frontend (`web/src/pages/agents/agent-templates.tsx`, `web/src/pages/agent/version-dialog/index.tsx`, `web/src/hooks/use-agent-request.ts`).

---

## API Architecture and Webhook Routing

The Canvas API organizes agent canvas management into CRUD, versioning, execution sessions, webhook triggers with test tracing, and template instantiation. These layers are implemented as follows:

- **Gin Handlers**: `AgentHandler` defined in `internal/handler/agent.go` provides HTTP handlers for CRUD and execution endpoints, while webhook handlers (`internal/handler/agent_webhook.go`) implement production and test webhook triggers [internal/handler/agent.go:76-127](), [internal/handler/agent_webhook.go:117-144]().
- **Service Layer**: `AgentService` in `internal/service/agent.go` orchestrates business logic such as loading canvases (`LoadCanvasByID`), running agents with webhook payloads (`RunAgentWithWebhook`), and managing session identities [internal/service/agent.go:74-97]().
- **DAO Layer**: `UserCanvasDAO` in `internal/dao/user_canvas.go` handles database persistence of canvases and versions through GORM [internal/dao/user_canvas.go:78-113]().
- **Frontend UI**: Agent templates, manager dialogs, and dynamic request schema forms live in React components under `web/src/pages/agents/` and `web/src/pages/agent/form/` [web/src/hooks/use-agent-request.ts:124-151](), [web/src/pages/agents/agent-templates.tsx:35-48]().

```mermaid
graph TB
    subgraph "Code Entity Space"
      AH["AgentHandler (internal/handler/agent.go)"]
      WH["AgentHandler.Webhook (internal/handler/agent_webhook.go)"]
      AS["AgentService (internal/service/agent.go)"]
      LoadCanvasByID["LoadCanvasByID()"]
      RunAgentWithWebhook["RunAgentWithWebhook()"]
      UCDAO["UserCanvasDAO (internal/dao/user_canvas.go)"]
      DB[(MySQL/Postgres DB)]
    end

    AH -->|"calls"| AS
    WH -->|"calls"| AS
    AS -->|"LoadCanvasByID()"| LoadCanvasByID
    LoadCanvasByID -->|"GetByID()"| UCDAO
    UCDAO -->|"Query"| DB
    WH -->|"RunAgentWithWebhook()"| RunAgentWithWebhook
```
Sources: [internal/handler/agent.go:76-127](), [internal/handler/agent_webhook.go:117-144](), [internal/service/agent.go:74-97](), [internal/dao/user_canvas.go:78-113]()

---

## Canvas Lifecycle Management

### Access Control and Permissioning

The system enforces multi-tenant isolation and ownership permissions with strict IDOR guards:

- `UserCanvasDAO.GetByID` retrieves user canvas records by primary key, returning `ErrUserCanvasNotFound` when records are missing or unauthorized [internal/dao/user_canvas.go:87-98]().
- `AgentService.CheckCanvasAccess` validates whether a user holds read permissions directly or via team structures [internal/service/agent.go:290-301]().
- `UserCanvasDAO.TitleExists` checks case-insensitive title uniqueness within a category, excluding specific IDs during renames [internal/dao/user_canvas.go:129-145]().

### Persistence and State

Canvas objects persist workflow DSLs, metadata (title, description, tags), and avatars:

- The `UserCanvasDAO` struct provides methods like `Create`, `Update`, `Delete`, and their transactional equivalents (`UpdateTx`, `DeleteTx`) to ensure atomicity across multi-step operations [internal/dao/user_canvas.go:78-128]().
- `UserCanvasDAO.GetList` handles paginated queries with sorting rules routed through safe column allowlists [internal/dao/user_canvas.go:147-185]().
- The `useSaveGraph` hook in the frontend handles debounced auto-saves (passing `autosave: true`) to update the live draft without minting new version rows, while publishing (`release: true`) writes version snapshots [web/src/pages/agent/hooks/use-save-graph.ts:35-72]().

### Versioning

- Agent canvases support versioning via `UserCanvasVersion` entities that maintain historical DSL snapshots [internal/handler/agent_test.go:87-116]().
- The `AgentHandler.ListVersions` REST endpoint fetches version lists with tenant-permission filtering [internal/handler/agent.go:1530-1550]().
- Integration tests cover version listing and access control failure paths [internal/handler/agent_test.go:149-212]().
- The frontend `VersionDialog` component allows users to view, restore, and delete versions, as well as manage aliases for published versions with instant filtering [web/src/pages/agent/version-dialog/index.tsx:75-104]().

Sources: [internal/dao/user_canvas.go:78-185](), [internal/service/agent.go:290-301](), [internal/handler/agent_test.go:87-212](), [internal/handler/agent.go:1530-1550](), [web/src/pages/agent/version-dialog/index.tsx:75-104](), [web/src/pages/agent/hooks/use-save-graph.ts:35-72]()

---

## Agent Sessions, Logs, and Webhook Tracing

Agent sessions track multi-turn interactions and conversations associated with a canvas execution.

### Session Lifecycle and Management

- Sessions are managed via conversation entities (`API4Conversation`), storing structured messages, references, tokens, and duration metrics [internal/service/agent_sessions.go:119-165]().
- `ListAgentSessionsRequest` defines filters for querying sessions by user, keywords, and date ranges [internal/service/agent_sessions.go:43-56]().
- `normalizeAgentSession` structures raw session payloads for frontend consumption by stripping internal prompts and formatting chunk references [internal/service/agent_sessions.go:119-165]().

### Webhook Tracing and Redis Event Logs

When webhooks are triggered with test options, execution events are logged to Redis/Kvrocks.

- `AgentHandler` utilizes a Redis-backed log store (`task.DebugLogStore` and `kvrocks.Get()`) to record debug runs and webhook traces [internal/handler/agent.go:110-125](), [internal/handler/agent_webhook.go:55-58]().
- Polling endpoints retrieve these execution steps incrementally using timestamp cursors (`since_ts`) [web/src/hooks/use-agent-request.ts:43-54]().

```mermaid
flowchart LR
    subgraph "Code Entity Space"
      WebhookTest["WebhookTest (internal/handler/agent_webhook.go)"]
      AgentHandler["AgentHandler (internal/handler/agent.go)"]
      RunWebhook["RunAgentWithWebhook() (internal/service/agent.go)"]
      RedisStore["kvrocks.Get() (internal/engine/kvrocks)"]
      PollAPI["GetAgentWebhookLogs"]
      FrontendUI["React Frontend UI"]
    end

    WebhookTest --> AgentHandler
    AgentHandler --> RunWebhook
    RunWebhook --> RedisStore
    PollAPI --> ReadRedis["Read Redis Log Store"]
    RedisStore --> ReadRedis
    ReadRedis --> FrontendUI
```
Sources: [internal/handler/agent.go:110-125](), [internal/handler/agent_webhook.go:55-58](), [internal/service/agent.go:88-95](), [web/src/hooks/use-agent-request.ts:43-54]()

---

## Webhooks, Security, and Schema Validation

External integrations trigger canvas workflows via webhook endpoints managed in handler layers (`internal/handler/agent_webhook.go`).

### Webhook Pipeline and Security Guards
1. **Canvas Loading**: Loads the canvas via `AgentService.LoadCanvasByID`, returning a `102` error envelope for missing or unauthorized IDs [internal/service/agent.go:74-78](), [internal/handler/agent_webhook.go:152-160]().
2. **DataFlow Rejection**: Rejects DataFlow canvas categories since ingestion pipelines are not interactive agents [internal/handler/agent_webhook.go:162-164]().
3. **Webhook Security**: Validates methods, max body size, IP whitelists, rate limits, and tokens (`webhookCredentialManager`) [internal/handler/agent_webhook.go:127-144]().
4. **Payload Attachment**: Attaches webhook payloads via unexported context keys so the Begin component can surface them as state (`state.Sys["webhook_payload"]`) [internal/service/agent.go:52-97]().
5. **Execution Dispatch**: Dispatches runs asynchronously or synchronously through `RunAgentWithWebhook` [internal/service/agent.go:88-97]().

Sources: [internal/service/agent.go:52-97](), [internal/handler/agent_webhook.go:117-164]()

---

## Agent Templates and Frontend Instantiation

The React frontend hosts a gallery of agent canvas templates allowing quick creation of agents from prebuilt DSL blueprints [web/src/pages/agents/agent-templates.tsx:36-55]().

### Template Listing and Filtering

- `AgentTemplates` fetches templates via the `useFetchAgentTemplates` hook, which calls `agentService.listAgentTemplate()` [web/src/hooks/use-agent-request.ts:153-165](), [web/src/pages/agents/agent-templates.tsx:36-36]().
- Templates are filtered by category using sidebar selection components (`MenuItemKey`) [web/src/pages/agents/agent-templates.tsx:41-52]().
- Template cards display preview data and trigger creation dialogs (`CreateAgentDialog`) [web/src/pages/agents/agent-templates.tsx:65-71]().

### Instantiation Logic

- Upon confirmation in `CreateAgentDialog`, the template DSL undergoes dynamic binding via `bindUnboundRetrieval` and `bindUnboundModel` to link retrieval blocks and LLM models to specific dataset or memory IDs [web/src/pages/agents/template-retrieval-binding.ts:17-20](), [web/src/pages/agents/agent-templates.tsx:75-99]().
- The bound DSL is persisted as a new `IFlow` entity using `useCreateAgent` [web/src/pages/agents/agent-templates.tsx:100-105]().
- Upon success, the UI navigates the user to the newly created agent canvas editor [web/src/pages/agents/agent-templates.tsx:108-113]().

Sources: [web/src/hooks/use-agent-request.ts:153-165](), [web/src/pages/agents/agent-templates.tsx:36-113](), [web/src/interfaces/database/agent.ts:139-160](), [web/src/pages/agents/template-retrieval-binding.ts:17-20]()

---

# Page: Retrieval and Search System

# Retrieval and Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/elasticsearch/chunk.go](internal/engine/elasticsearch/chunk.go)
- [internal/engine/elasticsearch/chunk_helpers_test.go](internal/engine/elasticsearch/chunk_helpers_test.go)
- [internal/engine/elasticsearch/chunk_test.go](internal/engine/elasticsearch/chunk_test.go)
- [internal/engine/elasticsearch/metadata.go](internal/engine/elasticsearch/metadata.go)
- [internal/engine/elasticsearch/metadata_bulk_test.go](internal/engine/elasticsearch/metadata_bulk_test.go)
- [internal/engine/infinity/chunk.go](internal/engine/infinity/chunk.go)
- [internal/engine/infinity/chunk_transform_test.go](internal/engine/infinity/chunk_transform_test.go)
- [internal/engine/infinity/client.go](internal/engine/infinity/client.go)
- [internal/engine/infinity/client_test.go](internal/engine/infinity/client_test.go)
- [internal/engine/infinity/common.go](internal/engine/infinity/common.go)
- [internal/engine/infinity/document.go](internal/engine/infinity/document.go)
- [internal/engine/infinity/integration_test.go](internal/engine/infinity/integration_test.go)
- [internal/engine/infinity/metadata.go](internal/engine/infinity/metadata.go)
- [internal/engine/infinity/sql_test.go](internal/engine/infinity/sql_test.go)
- [internal/ingestion/knowledge_compile/wiki_map_store.go](internal/ingestion/knowledge_compile/wiki_map_store.go)
- [internal/ingestion/knowledge_compile/wiki_map_store_test.go](internal/ingestion/knowledge_compile/wiki_map_store_test.go)
- [internal/service/nlp/reranker.go](internal/service/nlp/reranker.go)
- [internal/service/nlp/retrieval.go](internal/service/nlp/retrieval.go)
- [internal/service/nlp/retrieval_test.go](internal/service/nlp/retrieval_test.go)
- [internal/utility/path.go](internal/utility/path.go)

</details>



## Purpose and Scope

This document provides a high-level overview of RAGFlow's retrieval and search system, which orchestrates hybrid lexical and vector search, query refinement, metadata filtering, reranking, and answer generation with citations. It bridges conversational endpoints, dataset search APIs, and background ingestion with multiple document storage backends using a unified interface.

As a parent page, this overview outlines core concepts and high-level architecture. For deep technical details of each subsystem, refer to the dedicated child pages:
- Document store abstraction: [Document Store Abstraction](#9.1)
- Query processing and hybrid search algorithms: [Query Processing and Hybrid Search](#9.2)
- Model-based reranking and filtering: [Reranking and Filtering](#9.3)
- Context formatting, citation insertion, and frontend search experience: [Answer Generation, Citations and the Search App](#9.4)

---

## System Architecture

The retrieval pipeline centers on `RetrievalService` [internal/service/nlp/retrieval.go:39-48](), which acts as the core coordinator connecting chat and search API handlers to underlying multi-engine document stores through the `DocEngine` interface [internal/engine/types/engine.go](). Metadata filters and query parameters are unified across providers via helper structures and document engines like Elasticsearch [internal/engine/elasticsearch/chunk.go:54-152]() and Infinity [internal/engine/infinity/chunk.go:55-69]().

### Diagram: Retrieval Orchestration Architecture
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserQuery["UserConversationalPrompt"]
        DatasetSearchReq["DatasetSearchHTTPRequest"]
        DifyRetrievalReq["DifyRetrievalAPIRequest"]
    end

    subgraph "Code_Entity_Space"
        DatasetService["DatasetService<br/>internal/service/dataset/search.go:20"]
        DifyRetrievalHandler["DifyRetrievalHandler<br/>internal/handler/dify_retrieval_handler.go:134"]
        RetrievalService["RetrievalService<br/>internal/service/nlp/retrieval.go:39"]
        DocEngine["DocEngine<br/>internal/engine/types/engine.go"]
        MetaUtils["MetaFilterInput<br/>internal/common/metadata_utils.go:26"]
    end

    UserQuery --> DatasetService
    DatasetSearchReq --> DatasetService
    DifyRetrievalReq --> DifyRetrievalHandler
    DifyRetrievalHandler --> RetrievalService
    DatasetService --> RetrievalService
    RetrievalService --> DocEngine
    RetrievalService --> MetaUtils
```
*Sources: [internal/service/dataset/search.go:20-25](), [internal/service/nlp/retrieval.go:39-48](), [internal/engine/types/engine.go](), [internal/common/metadata_utils.go:26-45](), [internal/handler/dify_retrieval_handler.go:134]()*

---

## Core Retrieval Components

The retrieval subsystem is composed of several key modules:
- **`RetrievalService`** [internal/service/nlp/retrieval.go:39-48](): Manages the execution of hybrid search queries via `RetrievalRequest` [internal/service/nlp/retrieval.go:51-79](), candidate collection, pagination bounds, and reranking dispatch in `Retrieval` [internal/service/nlp/retrieval.go:101-143]().
- **Reranker Subsystem** [internal/service/nlp/reranker.go:41-53](): Executes model-based cross-encoder reranking and normalizes scores using `NormalizeRerankScores` [internal/service/nlp/reranker.go:148-166]() to ensure calibrated fusion with keyword lexical scores.
- **Engine-Specific Storage Drivers**: Implement schema initialization and bulk chunk insertions without refresh overhead during ingestion (`InsertChunksNoRefresh` [internal/engine/elasticsearch/chunk.go:174-176]()).

### Diagram: Hybrid Search and RetrievalService Execution Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        RawInput["QueryTextAndSearchParams"]
    end

    subgraph "Code_Entity_Space"
        RetrievalMethod["RetrievalService.Retrieval<br/>internal/service/nlp/retrieval.go:101"]
        RetrievalRequest["RetrievalRequest<br/>internal/service/nlp/retrieval.go:51"]
        SearchRequest["SearchRequest<br/>internal/engine/types/engine.go"]
        DocEngineSearch["DocEngine.Search<br/>internal/engine/types/engine.go"]
        CreateChunkStore["Engine.CreateChunkStore<br/>internal/engine/elasticsearch/chunk.go:54"]
        InsertChunks["Engine.InsertChunks<br/>internal/engine/elasticsearch/chunk.go:161"]
    end

    RawInput --> RetrievalMethod
    RetrievalMethod --> RetrievalRequest
    RetrievalRequest --> SearchRequest
    SearchRequest --> DocEngineSearch
    DocEngineSearch --> RetrievalMethod
    RetrievalMethod --> CreateChunkStore
    RetrievalMethod --> InsertChunks
```
*Sources: [internal/service/nlp/retrieval.go:51-143](), [internal/engine/types/engine.go](), [internal/engine/elasticsearch/chunk.go:54-74](), [internal/engine/elasticsearch/chunk.go:161-163]()*

---

## Document Store Abstraction

To support multiple storage backends interchangeably, RAGFlow defines the `DocEngine` interface [internal/engine/types/engine.go](). Concrete implementations manage index bootstrap, vector embedding mappings, and chunk ingestion. For example, Elasticsearch handles index creation (`CreateChunkStore` [internal/engine/elasticsearch/chunk.go:54-152]()) and chunk insertion (`InsertChunks` [internal/engine/elasticsearch/chunk.go:161-163]()), while Infinity manages chunk tables and custom column reconciliation (`CreateChunkStore` [internal/engine/infinity/chunk.go:55-69]()).

For index mappings, chunk schemas, metadata filter mappings, and engine selection details, see [Document Store Abstraction](#9.1).

*Sources: [internal/engine/types/engine.go](), [internal/engine/elasticsearch/chunk.go:54-152](), [internal/engine/elasticsearch/chunk.go:161-163](), [internal/engine/infinity/chunk.go:55-69]()*

---

## Query Processing and Hybrid Search

Hybrid search combines lexical full-text matching (BM25) with dense vector similarity scores. The `RetrievalService` [internal/service/nlp/retrieval.go:51-79]() applies query refinement strategies, including weighted blending via `VectorSimilarityWeight`, tokenization adjustments, metadata filtering, and vector-only execution modes (`VectorOnly`). It enforces strict candidate limits such as `maxRerankCandidates` and `maxKNNTopK` to protect shared retrieval resources [internal/service/nlp/retrieval.go:95-99]().

For in-depth details on token handling, keyword weighting, and hybrid index querying, see [Query Processing and Hybrid Search](#9.2).

*Sources: [internal/service/nlp/retrieval.go:51-99](), [internal/service/nlp/retrieval.go:116-136]()*

---

## Reranking and Filtering

After initial candidate retrieval, RAGFlow narrows down and reorders results to ensure highest relevance:
- Model-based rerankers re-score candidates using learned similarity models or feature weights (`RerankByModel` [internal/service/nlp/reranker.go:41-53]()).
- Similarity thresholds (`SimilarityThreshold`) eliminate low-quality matches below defined cutoffs, while score normalization (`NormalizeRerankScores` [internal/service/nlp/reranker.go:148-166]()) prevents unbounded logits from dominating the hybrid blend.

For extended details on reranking models, threshold tuning, and retrieval testing workflows, see [Reranking and Filtering](#9.3).

*Sources: [internal/service/nlp/reranker.go:41-53](), [internal/service/nlp/reranker.go:148-166](), [internal/service/nlp/retrieval.go:123-125]()*

---

## Answer Generation, Citations and the Search App

Retrieved chunks flow into conversational generation loops that:
- Assemble structured prompt contexts from top-scoring chunks.
- Insert, verify, and repair inline source citations.
- Generate related follow-up questions and knowledge mindmap artifacts.

For complete mechanics on prompt assembly, citation workflows, and the frontend search experience, refer to [Answer Generation, Citations and the Search App](#9.4).

---

# Summary

This page summarizes RAGFlow's retrieval and search architecture, which links natural language queries to modular storage engines via hybrid search pipelines, advanced filtering, and reranking. Each tier is cleanly decoupled into Go service modules. For full implementation details, consult the linked child pages.

---

# Page: Document Store Abstraction

# Document Store Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/infinity_mapping.json](conf/infinity_mapping.json)
- [internal/engine/elasticsearch/chunk.go](internal/engine/elasticsearch/chunk.go)
- [internal/engine/elasticsearch/chunk_helpers_test.go](internal/engine/elasticsearch/chunk_helpers_test.go)
- [internal/engine/elasticsearch/chunk_test.go](internal/engine/elasticsearch/chunk_test.go)
- [internal/engine/elasticsearch/metadata.go](internal/engine/elasticsearch/metadata.go)
- [internal/engine/elasticsearch/metadata_bulk_test.go](internal/engine/elasticsearch/metadata_bulk_test.go)
- [internal/engine/infinity/chunk.go](internal/engine/infinity/chunk.go)
- [internal/engine/infinity/chunk_transform_test.go](internal/engine/infinity/chunk_transform_test.go)
- [internal/engine/infinity/client.go](internal/engine/infinity/client.go)
- [internal/engine/infinity/client_test.go](internal/engine/infinity/client_test.go)
- [internal/engine/infinity/common.go](internal/engine/infinity/common.go)
- [internal/engine/infinity/document.go](internal/engine/infinity/document.go)
- [internal/engine/infinity/integration_test.go](internal/engine/infinity/integration_test.go)
- [internal/engine/infinity/metadata.go](internal/engine/infinity/metadata.go)
- [internal/engine/infinity/sql_test.go](internal/engine/infinity/sql_test.go)
- [internal/ingestion/knowledge_compile/wiki_map_store.go](internal/ingestion/knowledge_compile/wiki_map_store.go)
- [internal/ingestion/knowledge_compile/wiki_map_store_test.go](internal/ingestion/knowledge_compile/wiki_map_store_test.go)
- [internal/service/nlp/reranker.go](internal/service/nlp/reranker.go)
- [internal/service/nlp/retrieval.go](internal/service/nlp/retrieval.go)
- [internal/service/nlp/retrieval_test.go](internal/service/nlp/retrieval_test.go)
- [internal/utility/path.go](internal/utility/path.go)

</details>



## Purpose and Scope

This page details RAGFlow's Document Store Abstraction, which provides a unified interface over multiple backend technologies for storing and retrieving document chunks and their metadata. This abstraction supports a pluggable backend architecture to transparently operate over Elasticsearch, Infinity, OceanBase, SereneDB, and OpenSearch engines.

The key responsibilities include index/table creation and management, chunk insertion and update, search and retrieval with hybrid vector/full-text queries, handling chunk metadata, filters, ranking, and supporting SQL execution for advanced queries. By abstracting these, RAGFlow’s ingestion, retrieval, and dataset navigation layers remain agnostic to the underlying document store technology.

Sources: `[internal/engine/types/engine.go]()`, `[internal/engine/elasticsearch/chunk.go]()`, `[internal/engine/infinity/chunk.go]()`

---

## Architecture Overview

The abstraction is organized around a Go-native interface `DocEngine` defined in `internal/engine/types/engine.go`. Multiple concrete implementations exist for supported storage engines:

- **Elasticsearch** — `internal/engine/elasticsearch/Engine` `[internal/engine/elasticsearch/chunk.go]()`
- **Infinity** (an AI-native vector database) — `internal/engine/infinity/Engine` `[internal/engine/infinity/chunk.go]()`
- **OceanBase, SereneDB, OpenSearch** — Similar abstractions sharing the same interface contract.

RAGFlow initializes one supporting engine dynamically per configuration, with server components accessing it via the `DocEngine` interface.

### Document Store Abstraction Layers

```mermaid
graph TB
    subgraph "ApplicationLayer"
        RetrievalService["RetrievalService<br/>internal/service/nlp/retrieval.go"]
        NavService["NavService<br/>internal/service/nlp/datasetnav.go"]
    end
    
    subgraph "AbstractionInterface"
        GoDocEngine["DocEngine<br/>internal/engine/types/engine.go"]
    end
    
    subgraph "ConcreteImplementations"
        GoESConn["ElasticsearchEngine<br/>internal/engine/elasticsearch/Engine"]
        GoInfConn["InfinityEngine<br/>internal/engine/infinity/Engine"]
    end
    
    subgraph "StorageBackends"
        ESBackend["Elasticsearch8.x"]
        InfinityBackend["Infinity0.7+"]
    end
    
    RetrievalService --> GoDocEngine
    NavService --> GoDocEngine
    
    GoDocEngine --> GoESConn
    GoDocEngine --> GoInfConn
    
    GoESConn --> ESBackend
    GoInfConn --> InfinityBackend
```

These layers form the foundation for retrieval, ingestion, and administrative operations in RAGFlow.

Sources: `[internal/engine/types/engine.go]()`, `[internal/engine/elasticsearch/chunk.go]()`, `[internal/engine/infinity/chunk.go]()`, `[internal/service/nlp/retrieval.go]()`, `[internal/service/nlp/datasetnav.go]()`

---

## Engine Selection and Initialization

The storage engine is selected using configuration directives that dynamically instantiate the concrete implementation corresponding to the desired backend.

### Engine Selection Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ConfigES["UseElasticsearchForDocumentStorage"]
        ConfigInf["UseInfinityAIDatabaseForDocumentStorage"]
    end

    subgraph "CodeEntitySpace"
        ESEngine["internal/engine/elasticsearch.NewEngine"]
        InfinityEngine["internal/engine/infinity.NewInfinityClient"]
    end

    ConfigES --> ESEngine
    ConfigInf --> InfinityEngine
```
Sources: `[internal/engine/elasticsearch/chunk.go:54-74]()`, `[internal/engine/infinity/chunk.go:53-101]()`

### Table Mapping Resolution Space

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DatasetType["DatasetTypeOrMemoryIndex"]
    end

    subgraph "CodeEntitySpace"
        MappingFn["chunkMappingFileName<br/>internal/engine/infinity/chunk.go"]
        MappingJSON["conf/infinity_mapping.json"]
        MsgMapping["message_infinity_mapping.json"]
    end

    DatasetType --> MappingFn
    MappingFn --> MappingJSON
    MappingFn --> MsgMapping
```

Thus, switching storage engines requires only configuration changes, while the business logic remains consistent through the `DocEngine` interface.

Sources: `[internal/engine/elasticsearch/chunk.go:54-74]()`, `[internal/engine/infinity/chunk.go:83-92]()`, `[conf/infinity_mapping.json:1-97]()`

---

## The DocEngine Interface

The `DocEngine` Go interface (in `internal/engine/types/engine.go`) defines the contract every backend engine implementation must meet. It encapsulates index management, chunk CRUD, metadata operations, search, and SQL execution in a backend-agnostic way.

### Key DocEngine Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `CreateChunkStore` | `CreateChunkStore(ctx context.Context, baseName, datasetID string, vectorSize int, parserID string, language string) error` | Creates the chunk index/table with appropriate mapping/schema and vector dimension. |
| `InsertChunks` | `InsertChunks(ctx context.Context, chunks []map[string]interface{}, baseName, datasetID string, language string) ([]string, error)` | Inserts multiple chunk documents, waits for index refresh before returning. |
| `InsertChunksNoRefresh` | Similar to `InsertChunks` but does not wait for refresh, optimized for ingestion pipelines `[internal/engine/elasticsearch/chunk.go:165-176]()`. |
| `UpdateChunks` | Updates chunk documents matching conditions with new values. |
| `DeleteChunks` | Deletes chunks matching the provided condition filter. |
| `Search` | Performs structured and vector search queries. |
| `DropChunkStore` | Drops the chunk index/table. |
| `ChunkStoreExists` | Checks if the chunk store/index exists. |
| `GetChunk` | Retrieves a single chunk by ID. |
| `CreateMetadataStore` / `InsertMetadata` / `UpdateMetadata` / `DeleteMetadata` | CRUD operations on chunk/document metadata. |
| `SearchMetadata` | Search metadata documents with filtering. |
| `GetFields` | Extract desired fields from chunk data returned by search. |
| `GetAggregation` | Perform aggregation (e.g., counts) on chunk fields. |
| `GetHighlight` | Supports retrieval of highlighted snippets for text matches. |
| `RunSQL` | Execute SQL queries when supported (mainly Infinity). |
| `GetChunkIDs`, `KNNScores`, `GetScores` | Utility methods for chunk ID extraction and scoring. |
| `FilterDocIdsByMetaPushdown` | Filters document IDs based on metadata within the SQL layer when supported (e.g., Infinity). |
| `Close` / `Ping` / `GetType` / `SupportsPageRank` | Lifecycle and capability methods for the engine. |

This interface enables a consistent way to interact and switch between backend engines without coupling any Go component to a specific store.

Sources: `[internal/engine/types/engine.go]()`, `[internal/engine/elasticsearch/chunk.go:154-176]()`

---

## Elasticsearch Backend Implementation

The `Elasticsearch` engine implementation in `internal/engine/elasticsearch/` manages chunk indices and search operations over Elasticsearch 8.x clusters.

### Index (Chunk Store) Creation

- `CreateChunkStore` supports three contexts: normal dataset chunk indices, memory indices (prefixed `memory_`), and skill indices (dataset `"skill"`) `[internal/engine/elasticsearch/chunk.go:54-87]()`.
- For normal datasets, it creates indices with shard and replica settings and a critical property `tag_feas` mapped as `rank_features` to enable tag ranking support `[internal/engine/elasticsearch/chunk.go:89-106]()`.
- For skill datasets and memory indices, dedicated mappings are loaded from JSON files or constructed explicitly.
- Detects existing indices and avoids recreation; ensures memory vector mappings upgrade on embedding dimension changes `[internal/engine/elasticsearch/chunk.go:60-74]()`.

### Chunk Insertion and Update

- `InsertChunks` implements upsert behavior by sending bulk `index` actions. It waits for Elasticsearch refresh on return to ensure immediate consistency for API reads `[internal/engine/elasticsearch/chunk.go:154-163]()`.
- `InsertChunksNoRefresh` is optimized for ingestion to not perform forced refresh and thus improves throughput `[internal/engine/elasticsearch/chunk.go:165-176]()`.
- Indexed documents follow schemas aligning to the mapping files.

### Search and Query Helpers

- Constructs queries using various match expressions including dense vector (`dense_vector`) and full-text `query_string`.
- Supports hybrid vector + BM25 lexical queries using weights.
- Pagination uses the `search_after` technique with sorting and cursors to avoid deep paging penalties.

### Chunk Schema Highlights

- Fields like `content`, `questions`, `important_keywords`, `docnm` (document name), `tag_feas` (rank features), timestamp fields, and chunk IDs are indexed per mapping.
- Vector embeddings are stored in `q_<dim>_vec` fields as `dense_vector` with cosine similarity.

Sources: `[internal/engine/elasticsearch/chunk.go:54-176]`, `[internal/engine/elasticsearch/chunk_helpers_test.go:17-134]()`

---

## Infinity Backend Implementation

The Infinity engine implementation in `internal/engine/infinity/` provides a native Go client interface to the Infinity AI vector database.

### Table (Chunk Store) Creation

- Table names are constructed by combining base name and dataset ID via `buildChunkTableName` `[internal/engine/infinity/chunk.go:99-101]()`.
- Table schemas are loaded from the JSON file `conf/infinity_mapping.json` or specialized skill/message mappings via `chunkMappingFileName` `[internal/engine/infinity/chunk.go:83-92]()`.
- Vector columns like `q_<dim>_vec` are dynamically added on embedding dimension changes `[internal/engine/infinity/chunk.go:149-162]()`.
- Adds `chunk_data` JSON column when using the table parser for rich data `[internal/engine/infinity/chunk.go:166-174]()`.

### Chunk Schema and Mapping

- Defines several `varchar`, `integer`, `float`, and `json` fields `[conf/infinity_mapping.json:1-97]()`.
- Analyzers such as `"rag-coarse"` and `"rag-fine"` are mapped on string columns for tokenization strategies supporting semantic search `[conf/infinity_mapping.json:10-17]()`.
- Secondary indexes on low-cardinality fields ensure efficient filtering and sorting `[conf/infinity_mapping.json:4,28,51-53]()`.

### SQL Preprocessing and Aliasing

- Supports execution of SQL queries for advanced filtering and retrieval.
- Preprocessing cleans whitespace, backticks, and special characters in SQL statements `[internal/engine/infinity/sql_test.go:33-66]()`.
- Rewrites field aliases (e.g., `docnm_kwd` to `docnm`) for compatibility with internal schema `[internal/engine/infinity/sql_test.go:81-120]()`.
- Transforms chunk fields from ingestion format (e.g., `docnm_kwd`) to Infinity's base names (e.g., `docnm`) and handles type conversions for slices (e.g., `[]int` to hex-encoded `varchar`) `[internal/engine/infinity/chunk_transform_test.go:44-154]()`.

Sources: `[internal/engine/infinity/chunk.go:53-192]`, `[conf/infinity_mapping.json:1-97]`, `[internal/engine/infinity/sql_test.go:33-152]`, `[internal/engine/infinity/chunk_transform_test.go:44-154]()`

---

## Chunk Schema and Metadata Filters

### Common Fields in Chunk Schema

The chunk schema across backends contains metadata and content fields essential for retrieval:

| Field Name              | Elasticsearch Type    | Infinity Type          | Description                                      |
|-------------------------|----------------------|-----------------------|--------------------------------------------------|
| `id`                    | `keyword`            | `varchar`             | Unique chunk identifier                           |
| `doc_id`                | `keyword`            | `varchar`             | Parent document ID                               |
| `kb_id`                 | `keyword`            | `varchar`             | Tenant or knowledge base ID                      |
| `content`               | `text`               | `varchar`             | Chunk textual content                            |
| `q_*_vec`               | `dense_vector`       | `vector`              | Vector embedding (dimension-specific fields)   |
| `tag_feas`              | `rank_features`      | `varchar`             | Features for tag-based ranking                   |
| `available_int`         | `integer`            | `integer`             | Availability flag (e.g., 1 for available)        |
| `compile_kwd`           | `keyword`            | `varchar`             | Used to mark dataset navigation or compilation chunks |
| `parent_kwd`            | `keyword`            | `varchar`             | Parent ID for hierarchy structures               |
| `docnm`                 | `text`               | `varchar`             | Document name                                    |
| `important_keywords`    | `text`               | `varchar`             | Extracted important keywords                     |
| `questions`             | `text`               | `varchar`             | Extracted questions                              |
| `create_time`           | `date`               | `varchar`             | Creation timestamp                               |
| `chunk_data`            | `object`             | `json`                | Parser-specific JSON data (e.g., for tables)    |

This schema supports hybrid full-text/vector retrieval with rich metadata filtering.

### Metadata Filters and Search Conditions

- Search queries may include complex filters specified as maps.
- Common metadata filters for dataset navigation include conditions like `"compile_kwd":"dataset_nav"` and restricting to a particular `kb_id`.
- The filter maps are translated into backend-specific query DSLs or SQL WHERE clauses at execution.
- The `RetrievalService` (`internal/service/nlp/retrieval.go`) accepts a `Filter` map in `RetrievalRequest` `[internal/service/nlp/retrieval.go:69]()`. This filter is passed to the `DocEngine.Search` method `[internal/service/nlp/retrieval.go:172]()`.

Sources: `[conf/infinity_mapping.json:1-97]`, `[internal/service/nlp/retrieval.go:69,172]()`

---

## Match Expression System

RAGFlow uses an expression system (`internal/engine/types/engine.go`) to abstract search query construction, providing a consistent and extensible query model over heterogeneous backends.

- **MatchTextExpr**: Used for keyword or phrase search over specified fields.
- **MatchDenseExpr**: Embeds vector similarity queries targeting indexed vector columns in document chunks.
- **FusionExpr**: Combines multiple match expressions with weighting, enabling hybrid lexical and dense vector search.

This expression abstraction enables composing complex retrieval criteria independently of the underlying engine.

Sources: `[internal/engine/types/engine.go]()`

---

## Retrieval Service Data Flow and Filtering

The `RetrievalService` (`internal/service/nlp/retrieval.go`) orchestrates the retrieval logic by accepting high-level requests, applying defaults, executing hybrid search via the DocEngine, reranking if needed, applying thresholds, and paginating results.

### Retrieval Service Flow

```mermaid
graph TD
    Request["RetrievalRequest<br/>internal/service/nlp/retrieval.go"]
    ApplyDefaults["ApplyDefaultParameters"]
    Search["Search on DocEngine<br/>(RetrievalSearchRequest)"]
    Rerank["Rerank if rerank model specified"]
    ScoreFilterSort["ApplyScoreFiltersAndSort"]
    Result["RetrievalResult"]

    Request --> ApplyDefaults
    ApplyDefaults --> Search
    Search --> Rerank
    Rerank --> ScoreFilterSort
    ScoreFilterSort --> Result
```
Sources: `[internal/service/nlp/retrieval.go:110-172]()`

### Key Functional Details

- Sets default parameters such as KNN top-k, similarity thresholds, candidate counts `[internal/service/nlp/retrieval.go:117-140]()`.
- Supports vector-only or hybrid vector + lexical search weighting `[internal/service/nlp/retrieval.go:74-75,131-136]()`.
- Guarantees candidate set size matches or exceeds pagination bounds `[internal/service/nlp/retrieval.go:144-158]()`.
- Supports highlighting of matches `[internal/service/nlp/retrieval.go:67]()`.
- Throws errors if pagination conflicts with reranking or candidate limits `[internal/service/nlp/retrieval.go:159-170]()`.

Sources: `[internal/service/nlp/retrieval.go:67-172]`, `[internal/service/nlp/retrieval_test.go:23-124]()`

---

## Dataset Navigation Service and Filters

The `NavService` (`internal/service/nlp/datasetnav.go`) implements hierarchical dataset navigation based on chunk data retrieved through the `DocEngine`.

- Uses a specific list of fields essential for navigation nodes.
- Applies a dedicated filter restricting to navigation-related chunks (`compile_kwd` = `dataset_nav`) within a knowledge base (`kb_id`).
- Supports embedding-based cluster management with merge/split thresholds, maximum fanout, and recursion limits.
- Integrates with LLMs for naming and describing clusters during merges.

This service uses the document store abstraction extensively for retrieving and manipulating the chunk data needed for navigation trees.

Sources: `[internal/service/nlp/datasetnav.go]()`

---

# Summary

RAGFlow's Document Store Abstraction offers a powerful, extensible interface for interaction with multiple backend storage engines. It provides a stable and consistent data model and operations for chunk storage, full-text/vector search, metadata handling, and index management. Through this abstraction, RAGFlow achieves flexibility and scalability in document retrieval services essential for retrieval-augmented generation pipelines.

# References

- `[internal/engine/types/engine.go]()`
- `[internal/engine/elasticsearch/chunk.go]()`
- `[internal/engine/infinity/chunk.go]()`
- `[conf/infinity_mapping.json]()`
- `[internal/service/nlp/retrieval.go]()`
- `[internal/service/nlp/retrieval_test.go]()`
- `[internal/service/nlp/datasetnav.go]()`
- `[internal/engine/elasticsearch/chunk_helpers_test.go]()`
- `[internal/engine/infinity/sql_test.go]()`
- `[internal/engine/infinity/chunk_transform_test.go]()`
- `[internal/service/nlp/reranker.go]()`

---

# Page: Query Processing and Hybrid Search

# Query Processing and Hybrid Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/elasticsearch/chunk.go](internal/engine/elasticsearch/chunk.go)
- [internal/engine/elasticsearch/chunk_helpers_test.go](internal/engine/elasticsearch/chunk_helpers_test.go)
- [internal/engine/elasticsearch/chunk_test.go](internal/engine/elasticsearch/chunk_test.go)
- [internal/engine/elasticsearch/metadata.go](internal/engine/elasticsearch/metadata.go)
- [internal/engine/elasticsearch/metadata_bulk_test.go](internal/engine/elasticsearch/metadata_bulk_test.go)
- [internal/engine/infinity/chunk.go](internal/engine/infinity/chunk.go)
- [internal/engine/infinity/chunk_transform_test.go](internal/engine/infinity/chunk_transform_test.go)
- [internal/engine/infinity/client.go](internal/engine/infinity/client.go)
- [internal/engine/infinity/client_test.go](internal/engine/infinity/client_test.go)
- [internal/engine/infinity/common.go](internal/engine/infinity/common.go)
- [internal/engine/infinity/document.go](internal/engine/infinity/document.go)
- [internal/engine/infinity/integration_test.go](internal/engine/infinity/integration_test.go)
- [internal/engine/infinity/metadata.go](internal/engine/infinity/metadata.go)
- [internal/engine/infinity/sql_test.go](internal/engine/infinity/sql_test.go)
- [internal/handler/chunk.go](internal/handler/chunk.go)
- [internal/handler/chunk_test.go](internal/handler/chunk_test.go)
- [internal/handler/dataset_search_test.go](internal/handler/dataset_search_test.go)
- [internal/ingestion/knowledge_compile/wiki_map_store.go](internal/ingestion/knowledge_compile/wiki_map_store.go)
- [internal/ingestion/knowledge_compile/wiki_map_store_test.go](internal/ingestion/knowledge_compile/wiki_map_store_test.go)
- [internal/service/chunk/chunk.go](internal/service/chunk/chunk.go)
- [internal/service/chunk/chunk_test.go](internal/service/chunk/chunk_test.go)
- [internal/service/chunk_types.go](internal/service/chunk_types.go)
- [internal/service/chunk_types_test.go](internal/service/chunk_types_test.go)
- [internal/service/dataset/search.go](internal/service/dataset/search.go)
- [internal/service/dataset/search_test.go](internal/service/dataset/search_test.go)
- [internal/service/dataset_types.go](internal/service/dataset_types.go)
- [internal/service/nlp/reranker.go](internal/service/nlp/reranker.go)
- [internal/service/nlp/retrieval.go](internal/service/nlp/retrieval.go)
- [internal/service/nlp/retrieval_test.go](internal/service/nlp/retrieval_test.go)
- [internal/utility/path.go](internal/utility/path.go)

</details>



## Purpose and Scope

This page details the implementation of query processing, hybrid search, metadata filtering, and dataset navigation search within RAGFlow's retrieval subsystem (primarily located in `internal/service/nlp/` and `internal/engine/`). It covers the end-to-end data flow from natural language queries and multi-turn refinement to cross-language tokenization, hybrid dense-sparse scoring (`MatchTextExpr`, `MatchDenseExpr`, `FusionExpr`), metadata filter compilation, and hierarchical dataset navigation search.

Sources: [internal/service/nlp/retrieval.go:1-50](), [internal/engine/elasticsearch/chunk.go:1-50]()

---

## 1. Query Preprocessing and Refinement

When a search or chat request is initiated, `RetrievalService.Retrieval()` evaluates the input question [internal/service/nlp/retrieval.go:88-114](). If multi-turn conversation context is enabled, the query can be augmented or refined via language model prompts before entering tokenization and vectorization pipelines.

- **Parameter Normalization**: Default parameters such as `KNNTopK` (default `1024`), `KNNNumCandidates` (default `2048`), `SimilarityThreshold` (default `0.2`), and `VectorSimilarityWeight` (default `0.3` or `1.0` for vector-only) are applied if unassigned [internal/service/nlp/retrieval.go:116-136]().
- **Vector-Only Mode**: When `VectorOnly` is set to `true`, lexical text matching expressions are bypassed, and scoring relies purely on dense vector similarity [internal/service/nlp/retrieval.go:70-75, 126-135]().
- **Rerank Candidates Count**: The `RerankCandidatesCount` parameter determines the number of top candidates retrieved from the document engine before reranking. This value is validated against the requested page and page size to ensure sufficient candidates are available for pagination after reranking [internal/service/nlp/retrieval.go:150-161](). If a rerank model is specified, only the first page of results is supported [internal/service/nlp/retrieval.go:168-170]().

Sources: [internal/service/nlp/retrieval.go:70-170]()

---

## 2. Tokenization and Keyword Weighting

Queries are tokenized to extract weighted keywords for full-text search matching against document indices.

- **Tokenizer Integration**: RAGFlow utilizes text analyzers and tokenizers (such as whitespace analyzers and custom dictionaries) to process string queries into token streams [internal/engine/elasticsearch/chunk.go:37-45]().
- **Keyword Fields**: Extracted terms populate lexical expression fields like `content_ltks`, `content_with_weight`, and `title_tks` [internal/engine/elasticsearch/chunk_helpers_test.go:18-30]().
- **Diacritic and Case Normalization**: Query terms are normalized (e.g., lowercasing [internal/engine/elasticsearch/chunk_helpers_test.go:45-58](), diacritic folding for languages like Czech/Slovak) to ensure alignment with indexed tokens.

Sources: [internal/engine/elasticsearch/chunk.go:37-45](), [internal/engine/elasticsearch/chunk_helpers_test.go:18-74]()

---

## 3. Hybrid Vector and BM25 Search Architecture

RAGFlow combines neural vector search (dense retrieval) with lexical BM25 search (sparse retrieval) using a fusion strategy.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Q["User Question Text"]
        QTok["Tokenization and Normalization"]
        QKwd["Weighted Keywords and Tokens"]
    end
    
    subgraph "CodeEntitySpaceSearchExpressions"
        MT["types.MatchTextExpr: Lexical BM25 Search"]
        MD["types.MatchDenseExpr: Vector Cosine Similarity"]
        FE["types.FusionExpr: Weighted Score Fusion"]
    end
    
    subgraph "CodeEntitySpaceExecution"
        RS["nlp.RetrievalService.Retrieval()"]
        DE["engine.DocEngine.Search()"]
    end
    
    Q --> QTok
    QTok --> QKwd
    
    QKwd --> MT
    MD --> FE
    MT --> FE
    
    FE --> RS
    RS --> DE
```

Sources: [internal/service/nlp/retrieval.go:88-178](), [internal/engine/elasticsearch/chunk_helpers_test.go:17-30]()

---

## 4. Metadata Filtering Backend and UI

Metadata filtering allows narrowing retrieval results by structural attributes (e.g., tags, authors, creation dates, custom categorical fields).

### Backend Filtering Model

- **MetaFilterCondition**: Represents individual filter clauses specifying a `Key`, comparison operator (`Op` like `=`, `!=`, `in`, `not in`, `contains`, `>`, `<`), and `Value`.
- **Manual and Auto Modes**: Filters can be constructed manually via the UI condition builder or automatically generated via LLM prompt evaluation (`GenMetaFilter`) using prompt templates.
- **Engine Translation**: Filter maps are converted into Elasticsearch/Infinity compound query clauses (`bool` filter, `must`, `must_not`, `terms`) [internal/service/nlp/retrieval_test.go:113-118](). The `Search` test method in Elasticsearch demonstrates how `KNNNumCandidates` and filter conditions are passed to the engine [internal/engine/elasticsearch/chunk_helpers_test.go:76-135]().

Sources: [internal/service/nlp/retrieval_test.go:113-118](), [internal/engine/elasticsearch/chunk_helpers_test.go:76-135]()

---

## 5. Dataset Navigation Search

Dataset navigation organizes knowledge into hierarchical tree clusters (`nav_doc`, `nav_cluster`) within the tenant document index, allowing semantic tree traversal and dataset navigation search.

### Natural Language to Code Entity Mapping: Navigation Search

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NQ["Dataset Navigation Query"]
        QEmb["Query Vector Embedding"]
    end
    
    subgraph "CodeEntitySpaceNavigation"
        NS["nlp.RetrievalService"]
        DS["engine.DocEngine"]
    end
    
    subgraph "CodeEntitySpaceStorage"
        DE["engine.DocEngine (ragflow_<tenantID> index)"]
        TN["Nav Tree Traversal"]
    end
    
    NQ --> QEmb
    QEmb --> NS
    DS --> NS
    NS --> DE
    DE --> TN
```

Sources: [internal/service/nlp/retrieval.go:1-50]()

---

## 6. Search Execution Flow

The end-to-end execution sequence in `RetrievalService.Retrieval()` coordinates parameter validation, expression assembly, engine querying, and result post-processing [internal/service/nlp/retrieval.go:88-178]().

```mermaid
sequenceDiagram
    participant API as API Handler / Service
    participant RS as nlp.RetrievalService
    participant DE as engine.DocEngine
    participant Reranker as nlp.RerankByModel
    
    API->>RS: Retrieval(ctx, req)
    RS->>RS: Validate parameters & apply defaults
    alt VectorOnly == true
        RS->>RS: Build MatchDenseExpr (dense only)
    else Hybrid Search
        RS->>RS: Build MatchTextExpr (lexical BM25)
        RS->>RS: Build MatchDenseExpr (vector similarity)
        RS->>RS: Combine via FusionExpr
    end
    RS->>DE: Search(ctx, searchRequest)
    DE-->>RS: SearchResult (raw chunks & totals)
    alt RerankModel specified
        RS->>Reranker: RerankByModel(ctx, rerankModel, chunks, ...)
        Reranker-->>RS: Reranked scores
    else No RerankModel
        RS->>Reranker: Standard scoring fallback
        Reranker-->>RS: Calculated scores
    end
    RS->>RS: Filter by SimilarityThreshold, paginate
    RS-->>API: RetrievalResult (Chunks, DocAggs, Total)
```

Sources: [internal/service/nlp/retrieval.go:88-178](), [internal/service/nlp/reranker.go:41-146]()

---

## Key Classes and Functions

| Component | File and Location | Role |
| :--- | :--- | :--- |
| `RetrievalService` | `internal/service/nlp/retrieval.go:40-48` | Orchestrates hybrid retrieval, query expansion, and reranking |
| `Retrieval()` | `internal/service/nlp/retrieval.go:88-178` | Main entry point for hybrid search execution |
| `RerankByModel()` | `internal/service/nlp/reranker.go:41-146` | Performs reranking using a specified reranker model |

Sources: [internal/service/nlp/retrieval.go:40-178](), [internal/service/nlp/reranker.go:41-146]()

---

# Page: Reranking and Filtering

# Reranking and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/auto-keywords-form-field.tsx](web/src/components/auto-keywords-form-field.tsx)
- [web/src/components/children-delimiter-form.test.tsx](web/src/components/children-delimiter-form.test.tsx)
- [web/src/components/children-delimiter-form.tsx](web/src/components/children-delimiter-form.tsx)
- [web/src/components/delimiter-form-field.tsx](web/src/components/delimiter-form-field.tsx)
- [web/src/components/entity-types-form-field.tsx](web/src/components/entity-types-form-field.tsx)
- [web/src/components/excel-to-html-form-field.tsx](web/src/components/excel-to-html-form-field.tsx)
- [web/src/components/knowledge-base-item.tsx](web/src/components/knowledge-base-item.tsx)
- [web/src/components/list-filter-bar/filter-field.tsx](web/src/components/list-filter-bar/filter-field.tsx)
- [web/src/components/list-filter-bar/filter-popover.tsx](web/src/components/list-filter-bar/filter-popover.tsx)
- [web/src/components/list-filter-bar/index.tsx](web/src/components/list-filter-bar/index.tsx)
- [web/src/components/list-filter-bar/interface.ts](web/src/components/list-filter-bar/interface.ts)
- [web/src/components/llm-setting-items/slider.tsx](web/src/components/llm-setting-items/slider.tsx)
- [web/src/components/max-token-number-from-field.tsx](web/src/components/max-token-number-from-field.tsx)
- [web/src/components/message-history-window-size-item.tsx](web/src/components/message-history-window-size-item.tsx)
- [web/src/components/originui/number-input.tsx](web/src/components/originui/number-input.tsx)
- [web/src/components/page-rank-form-field.tsx](web/src/components/page-rank-form-field.tsx)
- [web/src/components/rerank.tsx](web/src/components/rerank.tsx)
- [web/src/components/similarity-slider/index.tsx](web/src/components/similarity-slider/index.tsx)
- [web/src/components/slider-input-form-field.tsx](web/src/components/slider-input-form-field.tsx)
- [web/src/components/top-n-item.tsx](web/src/components/top-n-item.tsx)
- [web/src/components/top-select.tsx](web/src/components/top-select.tsx)
- [web/src/components/ui/__tests__/multi-select.test.tsx](web/src/components/ui/__tests__/multi-select.test.tsx)
- [web/src/components/ui/input.tsx](web/src/components/ui/input.tsx)
- [web/src/components/ui/multi-select.tsx](web/src/components/ui/multi-select.tsx)
- [web/src/components/ui/select.tsx](web/src/components/ui/select.tsx)
- [web/src/components/ui/switch.tsx](web/src/components/ui/switch.tsx)
- [web/src/constants/form.ts](web/src/constants/form.ts)
- [web/src/hooks/use-knowledge-request.ts](web/src/hooks/use-knowledge-request.ts)
- [web/src/interfaces/request/knowledge.ts](web/src/interfaces/request/knowledge.ts)
- [web/src/pages/agent/form/categorize-form/dynamic-categorize.tsx](web/src/pages/agent/form/categorize-form/dynamic-categorize.tsx)
- [web/src/pages/agent/form/categorize-form/dynamic-example.tsx](web/src/pages/agent/form/categorize-form/dynamic-example.tsx)
- [web/src/pages/agent/form/categorize-form/index.tsx](web/src/pages/agent/form/categorize-form/index.tsx)
- [web/src/pages/agent/form/categorize-form/use-form-schema.ts](web/src/pages/agent/form/categorize-form/use-form-schema.ts)
- [web/src/pages/agent/form/token-chunker-form/index.tsx](web/src/pages/agent/form/token-chunker-form/index.tsx)
- [web/src/pages/agent/form/variable-aggregator-form/name-input.tsx](web/src/pages/agent/form/variable-aggregator-form/name-input.tsx)
- [web/src/pages/dataset/dataset/use-select-filters.ts](web/src/pages/dataset/dataset/use-select-filters.ts)
- [web/src/pages/dataset/index.tsx](web/src/pages/dataset/index.tsx)
- [web/src/pages/dataset/sidebar/index.tsx](web/src/pages/dataset/sidebar/index.tsx)
- [web/src/pages/dataset/testing/index.tsx](web/src/pages/dataset/testing/index.tsx)
- [web/src/pages/dataset/testing/testing-form.tsx](web/src/pages/dataset/testing/testing-form.tsx)
- [web/src/pages/dataset/testing/testing-result.tsx](web/src/pages/dataset/testing/testing-result.tsx)
- [web/src/pages/files/link-to-dataset-dialog.tsx](web/src/pages/files/link-to-dataset-dialog.tsx)
- [web/src/pages/next-chats/chat/app-settings/dynamic-variable.tsx](web/src/pages/next-chats/chat/app-settings/dynamic-variable.tsx)
- [web/src/stories/number-input.stories.ts](web/src/stories/number-input.stories.ts)

</details>



This page documents RAGFlow's reranking system and filtering mechanisms that refine search results before presenting them to the LLM for answer generation. The system combines hybrid keyword/vector scoring, optional model-based reranking, rank feature scoring (such as tags), similarity thresholds, and candidate limits to optimize chunk selection.

For information about initial search and retrieval, see **9.2 Query Processing and Hybrid Search**. For the subsequent formatting of retrieved chunks into context, see **9.4 Answer Generation, Citations and the Search App**.

## System Overview

The reranking and filtering system operates as a post-processing layer following initial hybrid retrieval from the document store. It receives initial search candidates, applies token or model-based scoring, incorporates ranking features, applies similarity thresholds, and truncates results based on top-N limits.

**Retrieval Testing & Reranking Form Architecture (Code Entity Mapping)**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Query["User Query / Test Question"]
        Config["Retrieval Configuration<br/>similarity_threshold<br/>keywords_similarity_weight<br/>rerank_id / rerank_candidates_count"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TestingForm["TestingForm<br/>web/src/pages/dataset/testing/testing-form.tsx"]
        TestRetrievalHook["useTestRetrieval<br/>web/src/hooks/use-knowledge-request.ts"]
        RetrievalTestFunc["kbService.retrievalTest()<br/>web/src/services/knowledge-service.ts"]
        ReqStruct["ITestRetrievalRequestBody<br/>web/src/interfaces/request/knowledge.ts"]
    end

    Query --> TestingForm
    Config --> TestingForm
    TestingForm --> TestRetrievalHook
    TestRetrievalHook --> ReqStruct
    ReqStruct --> RetrievalTestFunc
    TestingForm --> Slider["SimilaritySliderFormField<br/>web/src/components/similarity-slider/index.tsx"]
    TestingForm --> RerankField["RerankFormFields<br/>web/src/components/rerank.tsx"]
    TestingForm --> TopN["TopSelectFormItem<br/>web/src/components/top-select.tsx"]
```
Sources: [web/src/pages/dataset/testing/testing-form.tsx:50-159](), [web/src/hooks/use-knowledge-request.ts:141-206]()

---

## Similarity-Based Reranking and Weights

Similarity-based weighting balances full-text (BM25 / keyword) scores with vector similarity scores. The user interface exposes this via sliders where weights are adjusted dynamically.

### Implementation

The `SimilaritySliderFormField` component in `web/src/components/slider-input-form-field.tsx` binds two core parameters:
1. `similarity_threshold`: Controls the minimum required score for a chunk to be retained.
2. `keywords_similarity_weight`: Controls the balance between full-text keyword matching and vector cosine similarity.

**Similarity Slider Component Data Flow (Code Entity Space)**

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PromptValue["Slider Percentage / Weight Value"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        FormCtx["useFormContext()"]
        SliderInput["SliderInputFormField<br/>web/src/components/slider-input-form-field.tsx"]
        NumInput["NumberInput<br/>web/src/components/originui/number-input.tsx"]
        SingleSlider["SingleFormSlider<br/>web/src/components/ui/dual-range-slider.tsx"]
    end

    subgraph BackendScoring["Backend Retrieval Scoring"]
        FullTextWeight["Full-Text weight: weight"]
        VectorWeight["Vector weight: 1 - weight"]
        CombinedSim["Combined Similarity Score"]
    end

    PromptValue --> SliderInput
    FormCtx --> SliderInput
    SliderInput --> SingleSlider
    SliderInput --> NumInput
    NumInput --> FullTextWeight
    NumInput --> VectorWeight
    FullTextWeight --> CombinedSim
    VectorWeight --> CombinedSim
```
Sources: [web/src/components/slider-input-form-field.tsx:35-156](), [web/src/components/originui/number-input.tsx:16-28]()

---

## Model-Based Reranking

When a reranking model is selected via the model tree selector, candidates retrieved from the initial search pass through an additional cross-encoder reranking stage.

### Reranker Form Configuration

The `RerankFormFields` component renders the model selector restricted to `rerank` model types [web/src/components/rerank.tsx:38-95](). 

**Model-Based Reranking Configuration Flow (Code Entity Mapping)**

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        SelectedModelName["Selected Rerank Model Name"]
        CandidateLimit["Candidate Count Policy"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RerankField["RerankFormFields<br/>web/src/components/rerank.tsx"]
        ModelTree["ModelTreeSelect<br/>modelTypes=['rerank']"]
        CandidatesCount["RerankCandidatesCountFormField<br/>rerank_candidates_count"]
        TestingForm["TestingForm Zod Schema<br/>web/src/pages/dataset/testing/testing-form.tsx"]
    end

    subgraph Execution["Backend Scoring"]
        CrossEncoder["Cross-Encoder Rerank Model Execution"]
        ScoreNormalization["Score Normalization to [0, 1]"]
    end

    SelectedModelName --> RerankField
    CandidateLimit --> CandidatesCount
    RerankField --> ModelTree
    ModelTree --> CrossEncoder
    CandidatesCount --> TestingForm
    TestingForm --> CrossEncoder
    CrossEncoder --> ScoreNormalization
```
Sources: [web/src/components/rerank.tsx:38-95](), [web/src/pages/dataset/testing/testing-form.tsx:60-75]()

---

## Thresholds, Top-N, and Candidate Limits

Filtering parameters safeguard output quality and manage context window sizes for downstream LLMs.

### Parameter Constraints and Validation

*   **Similarity Threshold (`similarity_threshold`)**: Discards chunks scoring below the set percentage [web/src/pages/dataset/testing/testing-form.tsx:60-65]().
*   **Top-N / Page Size (`page_size` / `top_n`)**: Limits the final number of chunks returned to the workflow or chat prompt [web/src/pages/dataset/testing/testing-form.tsx:69](). This is configured via `TopSelectFormItem` [web/src/components/top-select.tsx]().
*   **Rerank Candidates Count (`rerank_candidates_count`)**: Determines how many initial search results are fetched and presented to the reranking model (default 64) [web/src/pages/dataset/testing/testing-form.tsx:84](). Zod schemas enforce that `rerank_candidates_count >= page_size` [web/src/pages/dataset/testing/testing-form.tsx:70-75]().

Sources: [web/src/pages/dataset/testing/testing-form.tsx:60-75](), [web/src/components/top-select.tsx]()

---

## Retrieval Testing UI and Settings Forms

RAGFlow features an interactive retrieval testing harness alongside reusable configuration forms embedded in datasets, search apps, chat apps, and agent canvas nodes.

### Retrieval Testing Page Structure

The testing page (`RetrievalTesting`) splits its view into a settings input form and an output evaluation panel [web/src/pages/dataset/testing/index.tsx:14-61]().

**Retrieval Testing UI Data Flow**

```mermaid
flowchart TB
    subgraph TestingPage["RetrievalTesting View"]
        IndexView["RetrievalTesting<br/>web/src/pages/dataset/testing/index.tsx"]
        TestingFormView["TestingForm<br/>web/src/pages/dataset/testing/testing-form.tsx"]
        TestingResultView["TestingResult<br/>web/src/pages/dataset/testing/testing-result.tsx"]
    end

    subgraph StateManagement["Hook Layer"]
        UseTestRetrieval["useTestRetrieval()<br/>web/src/hooks/use-knowledge-request.ts"]
        ApiRequest["kbService.retrievalTest(params)<br/>web/src/services/knowledge-service.ts"]
    end

    IndexView --> TestingFormView
    IndexView --> TestingResultView
    TestingFormView --> UseTestRetrieval
    UseTestRetrieval --> ApiRequest
    ApiRequest --> TestingResultView
```
Sources: [web/src/pages/dataset/testing/testing-form.tsx:50-159](), [web/src/hooks/use-knowledge-request.ts:141-206]()

### Unified Retrieval Form Implementations

Retrieval options are instantiated across multiple form schemas with strict validation rules:
*   **Agent Retrieval Node Form**: Supported via dynamic dataset bindings, memory bindings, similarity sliders, and metadata filters.
*   **Tool Retrieval Form**: Omitting unsupported fields while retaining rerank and slider controls.

Sources: [web/src/pages/dataset/testing/testing-form.tsx:50-159](), [web/src/hooks/use-knowledge-request.ts:141-206]()

---

# Page: Answer Generation, Citations and the Search App

# Answer Generation, Citations and the Search App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/rules/named.md](.agents/rules/named.md)
- [.agents/skills/go-naming/SKILL.md](.agents/skills/go-naming/SKILL.md)
- [internal/dao/chat_session.go](internal/dao/chat_session.go)
- [internal/dao/chat_session_test.go](internal/dao/chat_session_test.go)
- [internal/entity/models/ollama_test.go](internal/entity/models/ollama_test.go)
- [internal/handler/chat_session.go](internal/handler/chat_session.go)
- [internal/handler/chat_session_sdk_test.go](internal/handler/chat_session_sdk_test.go)
- [internal/handler/chat_test.go](internal/handler/chat_test.go)
- [internal/handler/mindmap.go](internal/handler/mindmap.go)
- [internal/handler/mindmap_test.go](internal/handler/mindmap_test.go)
- [internal/handler/searchbot.go](internal/handler/searchbot.go)
- [internal/handler/searchbot_test.go](internal/handler/searchbot_test.go)
- [internal/rag/prompts/citation_prompt.md](internal/rag/prompts/citation_prompt.md)
- [internal/rag/prompts/generator.go](internal/rag/prompts/generator.go)
- [internal/service/ask_service.go](internal/service/ask_service.go)
- [internal/service/ask_service_test.go](internal/service/ask_service_test.go)
- [internal/service/chat_pipeline.go](internal/service/chat_pipeline.go)
- [internal/service/chat_pipeline_test.go](internal/service/chat_pipeline_test.go)
- [internal/service/chat_session.go](internal/service/chat_session.go)
- [internal/service/chat_session_contract_test.go](internal/service/chat_session_contract_test.go)
- [internal/service/chat_session_test.go](internal/service/chat_session_test.go)
- [internal/service/citation.go](internal/service/citation.go)
- [internal/service/citation_test.go](internal/service/citation_test.go)
- [internal/service/model_chat.go](internal/service/model_chat.go)
- [internal/service/model_chat_test.go](internal/service/model_chat_test.go)
- [internal/service/openai_chat.go](internal/service/openai_chat.go)
- [web/src/hooks/logic-hooks/navigate-hooks.ts](web/src/hooks/logic-hooks/navigate-hooks.ts)
- [web/src/hooks/use-auto-resize-textarea.ts](web/src/hooks/use-auto-resize-textarea.ts)
- [web/src/pages/agents/agent-log-page.tsx](web/src/pages/agents/agent-log-page.tsx)
- [web/src/pages/agents/hooks/use-export-agent-log.ts](web/src/pages/agents/hooks/use-export-agent-log.ts)
- [web/src/pages/agents/index.tsx](web/src/pages/agents/index.tsx)
- [web/src/pages/datasets/index.tsx](web/src/pages/datasets/index.tsx)
- [web/src/pages/next-chats/chat-card.tsx](web/src/pages/next-chats/chat-card.tsx)
- [web/src/pages/next-chats/index.tsx](web/src/pages/next-chats/index.tsx)
- [web/src/pages/next-search/embed-app-modal.tsx](web/src/pages/next-search/embed-app-modal.tsx)
- [web/src/pages/next-search/hooks.ts](web/src/pages/next-search/hooks.ts)
- [web/src/pages/next-search/index.tsx](web/src/pages/next-search/index.tsx)
- [web/src/pages/next-search/mindmap-sheet.tsx](web/src/pages/next-search/mindmap-sheet.tsx)
- [web/src/pages/next-search/search-home.tsx](web/src/pages/next-search/search-home.tsx)
- [web/src/pages/next-search/search-setting-hooks.ts](web/src/pages/next-search/search-setting-hooks.ts)
- [web/src/pages/next-search/search-setting.tsx](web/src/pages/next-search/search-setting.tsx)
- [web/src/pages/next-search/search-view.tsx](web/src/pages/next-search/search-view.tsx)
- [web/src/pages/next-search/searching.tsx](web/src/pages/next-search/searching.tsx)
- [web/src/pages/next-search/share/index.tsx](web/src/pages/next-search/share/index.tsx)
- [web/src/pages/next-searches/hooks.ts](web/src/pages/next-searches/hooks.ts)
- [web/src/pages/next-searches/index.tsx](web/src/pages/next-searches/index.tsx)
- [web/src/pages/next-searches/search-card.tsx](web/src/pages/next-searches/search-card.tsx)
- [web/src/services/search-service.ts](web/src/services/search-service.ts)

</details>



This page details how RAGFlow generates answers from retrieved chunks, inserts and repairs citations, and provides related questions and mindmaps. It also covers the user experience in the "next-search" frontend application.

## Purpose and Scope

This document explains RAGFlow's response generation and citation system. It details how retrieved chunks are transformed into a structured context, how token limits are enforced to fit model constraints, the mechanism for inserting inline citations that link LLM outputs to source documents, and the handling of empty or stale data. It also covers the frontend components that display search results, related questions, and mindmaps.

Sources:
- `ChatPipelineService` definition: [internal/service/chat_pipeline.go:57-70]()
- `SearchBotHandler` definition: [internal/handler/searchbot.go:105-113]()

## System Overview

The response generation pipeline coordinates multiple subsystems to produce cited answers. It bridges the gap between raw document store hits and a coherent, attributed response suitable for user consumption using a Go-based backend (`ChatPipelineService`) and a React frontend (`SearchingView`).

### Response Generation Data Flow

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Query[""User Query""]
        RetrievedChunks[""Retrieved Chunks""]
        StreamedAnswer[""Streamed Answer""]
        ReferenceList[""Reference List""]
        RelatedQuestions[""Related Questions""]
        MindMap[""Mind Map""]
    end

    subgraph "Code_Entity_Space"
        ChatPipelineService[""service.ChatPipelineService""]
        BuildChatConfig[""service.BuildChatConfig""]
        SearchBotHandler[""handler.SearchBotHandler""]
        SearchService[""service.SearchService""]
        ModelFactory[""service.ModelFactory""]
        AsyncChat[""service.AsyncChat""]
        AsyncChatSolo[""service.AsyncChatSolo""]
        SearchingView[""web/src/pages/next-search/search-view.tsx""]
    end
    
    Query --> AsyncChat
    RetrievedChunks --> AsyncChat
    AsyncChat --> BuildChatConfig
    BuildChatConfig --> AsyncChatSolo
    AsyncChatSolo --> StreamedAnswer
    AsyncChatSolo --> ReferenceList

    Query --> SearchService
    SearchService --> SearchBotHandler
    SearchBotHandler --> RelatedQuestions

    StreamedAnswer --> SearchingView
    ReferenceList --> SearchingView
    RelatedQuestions --> SearchingView
    MindMap --> SearchingView
```

Sources:
- `ChatPipelineService` definition: [internal/service/chat_pipeline.go:57-70]()
- `BuildChatConfig` function: [internal/service/chat_pipeline_test.go:175-192]()
- `SearchBotHandler` definition: [internal/handler/searchbot.go:105-113]()
- `ModelFactory` definition: [internal/service/chat_pipeline.go:68]()
- `AsyncChat` function: [internal/service/chat_pipeline.go:64]()
- `SearchingView` component: [web/src/pages/next-search/search-view.tsx:48-82]()

## Context Formatting and Token Management

RAGFlow uses specialized utilities to ensure that retrieved information is presented to the LLM in a structured manner while respecting the model's context window.

### Chunk Standardizing
The chunk formatting routine standardizes raw hits from storage engines (`engine.DocEngine`) into a common schema. It maps internal fields like `docnm_kwd` to document names and content weights. The Go logic is integrated within `ChatPipelineService` when preparing chunks for the model input [internal/service/chat_pipeline.go:57-70]().

### Context Prompt Assembly
The prompt assembly transforms a list of chunks into a single string for the LLM's system prompt:
- It assigns a numeric ID to each chunk or a hash-based identifier.
- It includes metadata such as Title, URL, and custom document fields using structured formatting.
- It enforces a token limit, stopping context addition once the threshold of `max_tokens` is reached [internal/service/chat_pipeline.go:109-126]().

### Token Truncation
To prevent context window overflow errors, token counting routines calculate exact distributions. If history or retrieved context exceeds configured limits, it prioritizes the System Prompt and the Latest User Query, performing character-level trimming to fit within the specified limit handled by `ChatPipelineService` [internal/service/chat_pipeline.go:57-70]().

Sources:
- `ChatPipelineService` prompt assembly and token management: [internal/service/chat_pipeline.go:57-70]()
- `ChatTurnUsage` structure: [internal/service/chat_pipeline.go:123-127]()

## Citation Mechanism

Citations are implemented as numeric markers (e.g., `[1]`, `[2]`) that the LLM inserts into its response, which the frontend later resolves to document metadata.

### Backend Citation Prep
The `ChatPipelineService` in Go handles citation preparation:
1. **Reference Data**: The `AsyncChatResult` struct includes a `Reference` field to hold metadata about the cited documents [internal/service/chat_pipeline.go:91-118](). This map contains information about the chunks used to generate the answer.
2. **Prompt Directives**: The system prompt provided to the LLM includes instructions to generate citations in the format `[ID]` based on the provided reference chunks.

### Frontend Citation Rendering
The frontend uses markdown components to parse the LLM's response and replace citation markers with interactive UI elements:
- **Reference Mapping**: The `RetrievalDocuments` component in `SearchingView` maps reference indices to the corresponding chunk, displaying the document title and content [web/src/pages/next-search/search-view.tsx:44]() [web/src/pages/next-search/search-view.tsx:48-82]().
- **Streaming Handlers**: Streaming responses handle incremental text chunks, ensuring citation handles align with the shipped references.

Sources:
- `AsyncChatResult` structure: [internal/service/chat_pipeline.go:91-118]()
- `RetrievalDocuments` component: [web/src/pages/next-search/search-view.tsx:44]()
- `SearchingView` component: [web/src/pages/next-search/search-view.tsx:48-82]()

## Related Questions and Mindmaps

RAGFlow enhances the search experience by generating related questions and mindmaps, providing users with additional avenues for exploration.

### Related Questions Generation
The related questions generation utility produces follow-up prompts based on the user's initial query:
- It takes parameters like `question` and `search_id` via `SearchBotRequest` [internal/handler/searchbot.go:96-100]().
- It leverages an LLM via model drivers (`ModelFactory`) to formulate relevant questions.
- Handlers expose this functionality via `/api/v1/searchbots/related-questions` [internal/handler/searchbot.go:101-113]().

### Mindmap Generation
The mindmap handler generates structured summaries of retrieved information:
- It takes a question and knowledge base IDs as input, optionally using a search ID to retrieve specific configurations [internal/handler/searchbot.go:46-52]().
- Frontend components trigger asynchronous mindmap fetches and display them using sheet components (`MindMapSheet`) [web/src/pages/next-search/search-view.tsx:42]() [web/src/pages/next-search/mindmap-sheet.tsx]().

Sources:
- `SearchBotRequest` structure: [internal/handler/searchbot.go:96-100]()
- `SearchBotHandler` definition: [internal/handler/searchbot.go:101-113]()
- `MindMapSheet` component: [web/src/pages/next-search/mindmap-sheet.tsx]()

## The Search App Frontend Experience

The "next-search" frontend application provides a dynamic and interactive interface for users to perform searches, view results, and explore related content.

### Search Input and Control
The `SearchingView` component manages the user's search input:
- **Search Input Field**: A resizable textarea allows users to type queries with auto-resizing support [web/src/pages/next-search/search-view.tsx:85-93]().
- **Search Initiation**: Users can submit queries using Enter or by clicking the search button, which triggers `handleSearch` [web/src/pages/next-search/search-view.tsx:132-141]().
- **Stop Output**: Users can halt streaming responses by invoking `stopOutputMessage` [web/src/pages/next-search/search-view.tsx:61]().

### Displaying Results and Settings
The `SearchingView` and `SearchSetting` components organize search results and configurations:
- **Answer Display**: Renders the LLM-generated response with markdown support [web/src/pages/next-search/search-view.tsx:41]() [web/src/pages/next-search/search-view.tsx:185-188]().
- **Retrieval Documents**: Displays source chunks retrieved from the knowledge base [web/src/pages/next-search/search-view.tsx:44]().
- **Search Settings Form**: Controlled via `SearchSetting` where parameters like similarity threshold, keyword weight, and model options are configured [web/src/pages/next-search/search-setting.tsx:67-131]().

Sources:
- `SearchingView` component: [web/src/pages/next-search/search-view.tsx:48-82]()
- `SearchSetting` component: [web/src/pages/next-search/search-setting.tsx:67-131]()

## Response Quality and Safety Handling

The system handles cases where no relevant information is found or documents are not ready to ensure response reliability.

### Search Pruning and Validation
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        RetrievedList[""Raw Chunk List""]
        CleanList[""Verified Chunk List""]
    end

    subgraph "Code_Entity_Space"
        ChatPipelineService[""service.ChatPipelineService""]
        DocValidation[""ChatPipelineService.validateDocuments""]
        ChatSessionDAO[""dao.ChatSessionDAO""]
    end
    
    RetrievedList --> ChatPipelineService
    ChatPipelineService --> DocValidation
    DocValidation --> ChatSessionDAO
    ChatSessionDAO --> CleanList
```

Sources:
- `ChatPipelineService` validation: [internal/service/chat_pipeline.go:57-70]()
- `ChatSessionDAO` definition: [internal/dao/chat_session.go]()

### Task Progress Reporting
During long-running generation tasks, the system provides granular feedback using `AsyncChatResult` fields such as `StartToThink`, `EndToThink`, and structured `ThinkEvent` entries [internal/service/chat_pipeline.go:91-156]().

Sources:
- `AsyncChatResult` and `ThinkEvent` structures: [internal/service/chat_pipeline.go:91-156]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/memory.go](internal/dao/memory.go)
- [internal/dao/search.go](internal/dao/search.go)
- [internal/dao/search_test.go](internal/dao/search_test.go)
- [internal/handler/memory.go](internal/handler/memory.go)
- [internal/handler/memory_message_test.go](internal/handler/memory_message_test.go)
- [internal/handler/search.go](internal/handler/search.go)
- [internal/service/memory.go](internal/service/memory.go)
- [internal/service/memory_extractor.go](internal/service/memory_extractor.go)
- [internal/service/memory_extractor_test.go](internal/service/memory_extractor_test.go)
- [internal/service/memory_message_owner_tenant_test.go](internal/service/memory_message_owner_tenant_test.go)
- [internal/service/memory_message_service.go](internal/service/memory_message_service.go)
- [internal/service/memory_message_service_test.go](internal/service/memory_message_service_test.go)
- [internal/service/memory_message_test.go](internal/service/memory_message_test.go)
- [internal/service/search.go](internal/service/search.go)
- [internal/service/search_active_tenant_test.go](internal/service/search_active_tenant_test.go)
- [internal/service/search_test.go](internal/service/search_test.go)

</details>



The **Memory System** in RAGFlow provides a persistent, searchable storage layer for agentic workflows and chats. Unlike standard conversation history, which is ephemeral or bounded by context window limits, the Memory System treats dialogue turns and extracted insights as structured data. It enables agents to maintain long-term state, recall prior interactions across sessions, and classify information into cognitive categories (raw, semantic, episodic, and procedural).

### System Overview

The memory subsystem bridges the LLM's "Natural Language Space" to the "Code Entity Space" by mapping conversation turns into vector-searchable documents stored in specialized indices. The entire subsystem is implemented in Go within the backend engine (`internal/service/memory.go` [internal/service/memory.go:17-43](), `internal/service/memory_message_service.go` [internal/service/memory_message_service.go:104-124]()).

Title: Memory System Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInteraction[("UserInteraction")] --> LLMExtraction[("LLMExtraction")]
        LLMExtraction -- "extract_by_llm" --> MemoryTypes[("MemoryTypes")]
        MemoryTypes --> RawSemanticEpisodicProcedural[("Raw,Semantic,Episodic,Procedural")]
    end

    subgraph "Code Entity Space"
        RawSemanticEpisodicProcedural --> GoMemoryMessageService["MemoryMessageService (internal/service/memory_message_service.go)"]
        GoMemoryMessageService --> GoDocEngine["engine.DocEngine"]
        GoDocEngine --> PerUserIndices["PerUserIndices: memory_{uid}"]
    end

    subgraph "Storage Layer"
        PerUserIndices --> ElasticsearchDB[("Elasticsearch/Infinity/OceanBase")]
    end
```
Sources: [internal/service/memory.go:17-43](), [internal/handler/memory.go:38-44](), [internal/service/memory_message_service.go:104-124]()

---

### Memory Types, Extraction and Storage

RAGFlow categorizes memory into four distinct types: raw, semantic, episodic, and procedural. These are represented as bit flags defined in `internal/dao/memory.go` [internal/dao/memory.go:31-37](). When a message is processed via `queueSaveToMemoryTask` in `internal/service/memory_message_service.go` [internal/service/memory_message_service.go:161-190](), the system persists raw dialogue and queues asynchronous extraction tasks.

The asynchronous extraction worker (`internal/service/memory_extractor.go` [internal/service/memory_extractor.go:17-35]()) claims durable memory tasks via `HandleSaveToMemoryTask` [internal/service/memory_extractor.go:133-163](), invokes the LLM using prompt templates assembled by `PromptAssembler` [internal/service/memory.go:108-187](), and stores the parsed structures back into the document store. The storage for memory messages is handled by the `DocEngine` interface, which can be backed by various document databases like Elasticsearch, Infinity, or OceanBase.

For deep technical details on the four memory types, queue-driven processing, message indices, and storage backends, see [Memory Types, Extraction and Storage](#10.1).

Sources: [internal/service/memory.go:108-187](), [internal/service/memory_message_service.go:161-190](), [internal/dao/memory.go:31-37](), [internal/service/memory_extractor.go:133-163](), [internal/service/memory_extractor.go:17-35]()

---

### Memory Management UI and API

The system exposes REST API endpoints via `MemoryHandler` (`internal/handler/memory.go` [internal/handler/memory.go:38-56]()) alongside a React-based frontend interface for managing agent states. Users can configure parameters such as memory size limits (`MemorySizeLimit = 5242880` bytes) [internal/service/memory.go:48-50](), forgetting policies (`ForgettingPolicyFIFO`) [internal/service/memory.go:83-88](), and tenant access permissions (`me`, `team`, `all`) [internal/service/memory.go:56-67](). The `MemoryHandler` provides endpoints for creating, updating, retrieving, and deleting memories, as well as searching and forgetting specific messages [internal/handler/memory.go:59-202]().

Title: Memory Configuration and Storage Flow
```mermaid
sequenceDiagram
    participant UI as "FrontendUI (web/src/pages/memory/)"
    participant GoHandler as "MemoryHandler (internal/handler/memory.go)"
    participant GoService as "MemoryService (internal/service/memory.go)"
    participant GoMemoryMessageService as "MemoryMessageService (internal/service/memory_message_service.go)"
    participant NATS as "NATSJetStream (internal/engine/nats)"
    participant Ingestor as "Ingestor (internal/ingestion/service)"
    participant DocStore as "DocEngine (internal/engine)"

    UI->>GoHandler: "POST /api/v1/memories (CreateMemory)"
    GoHandler->>GoService: "CreateMemory(userID, req)"
    GoService->>DocStore: "CreateChunkStore(memory_tenantID_memoryID)"
    GoService-->>GoHandler: "MemoryEntity"
    GoHandler-->>UI: "SuccessResponse"

    UI->>GoHandler: "GET /api/v1/messages/search (SearchMessage)"
    GoHandler->>GoService: "SearchMessage(...)"
    GoService->>DocStore: "Search(...)"
    DocStore-->>GoService: "SearchResult"
    GoService-->>GoHandler: "FormattedMessages"
    GoHandler-->>UI: "SuccessResponse"

    UI->>GoHandler: "DELETE /api/v1/messages/:memory_message (ForgetMessage)"
    GoHandler->>GoService: "ForgetMessage(...)"
    GoService->>DocStore: "UpdateChunks(...)"
    DocStore-->>GoService: "Success"
    GoService-->>GoHandler: "Success"
    GoHandler-->>UI: "SuccessResponse"

    AgentComponent->>GoMemoryMessageService: "queueSaveToMemoryTask(memoryIDs, message)"
    GoMemoryMessageService->>DocStore: "InsertChunks(raw_message)"
    GoMemoryMessageService->>NATS: "PublishTask(task_type=memory)"
    NATS->>Ingestor: "DeliverTaskMessage"
    Ingestor->>GoMemoryMessageService: "HandleSaveToMemoryTask(taskID, leaseOwner)"
    GoMemoryMessageService->>GoService: "LLMExtraction"
    GoService->>DocStore: "InsertChunks(extracted_memories)"
```
Sources: [internal/handler/memory.go:38-56](), [internal/service/memory.go:45-88](), [internal/dao/memory.go:103-112](), [internal/service/memory_message_service.go:104-124](), [internal/service/memory_extractor.go:133-163](), [internal/handler/memory.go:59-202]()

For complete documentation on REST API routes, frontend settings, message tables, and how chats and agents attach memories, see [Memory Management UI and API](#10.2).

Sources: [internal/handler/memory.go:38-56](), [internal/service/memory.go:45-88](), [internal/dao/memory.go:103-112](), [internal/service/memory_message_service.go:104-124]()

---

# Page: Memory Types, Extraction and Storage

# Memory Types, Extraction and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/memory.go](internal/dao/memory.go)
- [internal/dao/search.go](internal/dao/search.go)
- [internal/dao/search_test.go](internal/dao/search_test.go)
- [internal/handler/memory.go](internal/handler/memory.go)
- [internal/handler/memory_message_test.go](internal/handler/memory_message_test.go)
- [internal/handler/search.go](internal/handler/search.go)
- [internal/service/memory.go](internal/service/memory.go)
- [internal/service/memory_extractor.go](internal/service/memory_extractor.go)
- [internal/service/memory_extractor_test.go](internal/service/memory_extractor_test.go)
- [internal/service/memory_message_owner_tenant_test.go](internal/service/memory_message_owner_tenant_test.go)
- [internal/service/memory_message_service.go](internal/service/memory_message_service.go)
- [internal/service/memory_message_service_test.go](internal/service/memory_message_service_test.go)
- [internal/service/memory_message_test.go](internal/service/memory_message_test.go)
- [internal/service/search.go](internal/service/search.go)
- [internal/service/search_active_tenant_test.go](internal/service/search_active_tenant_test.go)
- [internal/service/search_test.go](internal/service/search_test.go)

</details>



## Purpose and Scope

This page documents the persistent memory subsystem in RAGFlow. The memory system provides agents with long-term context by categorizing interaction data into specific types, extracting structured information using LLMs, and storing them in specialized document store indices with per-user isolation. It details the implementation of memory types, storage indices, and the `MemoryMessageService` interface.

Sources: `[internal/service/memory.go:1-42]`, `[internal/service/memory_message_service.go:17-54]`

---

## 1. Memory Types and Extraction Mechanics

RAGFlow implements four distinct memory types to handle different aspects of agent-user interactions. While "Raw" memory serves as the mandatory baseline transcript, the other three types utilize Large Language Models (LLMs) to analyze and structure dialogue for enhanced semantic retrieval.

| Memory Type | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Raw** | The literal transcript of the conversation between the user and the agent. | Stored as baseline dialogue content. `[internal/dao/memory.go:33-36]` |
| **Semantic** | Universal facts, definitions, concepts, and relationships. | Time-invariant information extracted via LLM. `[internal/service/memory.go:137-147]` |
| **Episodic** | Specific experiences, events, and personal stories. | Time-bound, person-specific contextual records. `[internal/service/memory.go:149-158]` |
| **Procedural** | Processes, methods, and step-by-step instructions. | Goal-oriented, actionable knowledge. `[internal/service/memory.go:159-171]` |

The Go-based `PromptAssembler` handles the assembly of system prompts for these extractions, using the `SYSTEM_BASE_TEMPLATE` `[internal/service/memory.go:116-129]` and type-specific instructions from `TYPE_INSTRUCTIONS` `[internal/service/memory.go:136-171]`. In the data access layer, the `MemoryType` bit flags and utility functions manage these types: `dao.CalculateMemoryType` converts an array of memory type names into a bit-flag integer, and `dao.GetMemoryTypeHuman` converts bit flags back into human-readable strings `[internal/dao/memory.go:31-96]`.

Sources: `[internal/service/memory.go:110-178]`, `[internal/dao/memory.go:31-96]`

---

## 2. Storage Architecture and Per-User Indexing

RAGFlow employs a polyglot persistence strategy for memories:
1. **Metadata Storage**: Configurations, settings, and memory definitions are managed via MySQL/PostgreSQL using `MemoryService`.
2. **Document Store**: High-volume message content, tokens, and dense vectors are handled by document store connectors (Elasticsearch, Infinity, OpenSearch, OceanBase, SereneDB) via `MemoryMessageService`.

### Per-User Indexing and Isolation
Messages are stored in indices partitioned by user/tenant ID to enforce data isolation. The naming convention for these indices is generated via `MemoryIndexName(tenantID)`, resolving to `memory_{prefix}_{tenantID}` `[internal/service/memory_message_test.go:36-45]`.

### Message Storage Sequence
The storage flow operates in two stages: saving the raw interaction synchronously, followed by queuing an asynchronous task for LLM-based memory extraction.

Title: "Message Extraction and Persistence Sequence"
```mermaid
sequenceDiagram
    participant AgentComponent as "agent.component.message"
    participant MMS as "internal.service.MemoryMessageService"
    participant Kvrocks as "internal.engine.kvrocks"
    participant TaskDAO as "internal.dao.TaskDAO"
    participant MemoryTaskDAO as "internal.dao.MemoryTaskDAO"
    participant DocEngine as "internal.engine.DocEngine"
    participant NATS as "internal.engine.nats"

    AgentComponent->>MMS: "queueSaveToMemoryTask(memoryIDs, msg)"
    MMS->>MMS: "getMemoryConfig(ctx, memoryID)"
    MMS->>Kvrocks: "generateRawMessageID()"
    Kvrocks-->>MMS: "rawMessageID"
    
    Note over MMS: "Build raw_message envelope"
    MMS->>TaskDAO: "Create(ctx, db, task)"
    MMS->>MemoryTaskDAO: "Create(ctx, db, memoryTask)"
    
    MMS->>DocEngine: "embedAndSave(ctx, mem, rawMessage)"
    MMS->>NATS: "publishMemoryTaskWakeup(task.ID)"
    NATS-->>MMS: "ack"

    Note over MMS: "Async Extractor picks up Task"
```
Sources: `[internal/service/memory_message_service.go:136-196]`, `[internal/service/memory_message_test.go:36-45]`

The `queueSaveToMemoryTask` function in `MemoryMessageService` is the entry point for saving messages to memory `[internal/service/memory_message_service.go:162]`. It performs the following steps:
1. Looks up the memory configuration `[internal/service/memory_message_service.go:176]`.
2. Generates a `raw_message_id` using Kvrocks auto-increment `[internal/service/memory_message_service.go:187]`.
3. Builds the `raw_message` envelope `[internal/service/memory_message_service.go:188-190]`.
4. Inserts the UI `Task` and durable `MemoryTask` rows atomically `[internal/service/memory_message_service.go:200-201]`.
5. Calls `embedAndSave` on the memory and `raw_message` to store it in the document engine `[internal/service/memory_message_service.go:203]`.
6. Publishes a task-id wake-up message to NATS for the asynchronous extractor `[internal/service/memory_message_service.go:204]`.

Sources: `[internal/service/memory_message_service.go:136-210]`, `[internal/service/memory_message_test.go:36-45]`

---

## 3. Code Entity Mapping & Natural Language Space Bridge

The following diagrams bridge the natural language and conceptual memory space with internal code symbols, classes, and storage connectors across the backend codebase.

Title: "Memory Entity Mapping Bridge"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserConv["User Conversation"]
        AgentMem["Agent Long-term Memory"]
        RawMem["Raw Memory"]
        SemanticMem["Semantic Memory"]
        EpisodicMem["Episodic Memory"]
        ProceduralMem["Procedural Memory"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Handler["internal.handler.MemoryHandler"]
        MemoryService["internal.service.MemoryService"]
        MemoryMessageService["internal.service.MemoryMessageService"]
        MemoryDAO["internal.dao.MemoryDAO"]
        MemoryTaskDAO["internal.dao.MemoryTaskDAO"]
        TaskDAO["internal.dao.TaskDAO"]
        DocEngine["internal.engine.DocEngine"]
        NatsEngine["internal.engine.nats.NatsEngine"]
        KvrocksEngine["internal.engine.kvrocks.Kvrocks"]
        PromptAssembler["internal.service.PromptAssembler"]
        MemoryExtractor["internal.service.HandleSaveToMemoryTask"]
    end

    UserConv --> MemoryMessageService
    AgentMem --> MemoryService
    Handler -->|"API calls"| MemoryService
    MemoryService -->|"manages metadata"| MemoryDAO
    MemoryMessageService -->|"saves raw messages"| KvrocksEngine
    MemoryMessageService -->|"creates tasks"| TaskDAO
    MemoryMessageService -->|"creates memory tasks"| MemoryTaskDAO
    MemoryMessageService -->|"stores messages"| DocEngine
    MemoryMessageService -->|"publishes wake-up"| NatsEngine
    NatsEngine -->|"dispatches task"| MemoryExtractor
    MemoryExtractor -->|"extracts memories"| PromptAssembler
    MemoryExtractor -->|"stores extracted"| DocEngine

    RawMem --> MemoryDAO
    SemanticMem --> MemoryDAO
    EpisodicMem --> MemoryDAO
    ProceduralMem --> MemoryDAO

    PromptAssembler -->|"generates prompts for"| SemanticMem
    PromptAssembler -->|"generates prompts for"| EpisodicMem
    PromptAssembler -->|"generates prompts for"| ProceduralMem
```
Sources: `[internal/handler/memory.go:41-56]`, `[internal/service/memory.go:17-45]`, `[internal/service/memory_message_service.go:105-125]`, `[internal/dao/memory.go:103-113]`, `[internal/service/memory.go:110-115]`, `[internal/service/memory_extractor.go:134-164]`

---

## 4. Queue-Driven Processing, Task Lifecycle and Panic Recovery

Memory extraction operates asynchronously via NATS task dispatch, coordinating between the API request path and worker node execution.

Title: "Queue-Driven Processing and Recovery Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ChatTurn["Chat Conversation Turn"]
        AsyncExtraction["Async Extraction Worker"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        QueueSave["internal.service.MemoryMessageService.queueSaveToMemoryTask"]
        PublishTask["internal.service.TaskPublisher.Publish"]
        NatsSub["internal.engine.nats.SubjectTasks"]
        HandleTask["internal.service.MemoryMessageService.HandleSaveToMemoryTask"]
        RecoverGuard["internal.ingestion.service.executeMemoryTask"]
    end

    ChatTurn --> QueueSave
    QueueSave --> PublishTask
    PublishTask --> NatsSub
    NatsSub --> HandleTask
    AsyncExtraction --> HandleTask
    HandleTask --> RecoverGuard
```
Sources: `[internal/service/memory_message_service.go:136-196]`, `[internal/service/memory_extractor.go:134-164]`, `[internal/ingestion/service/execute_memory_task_panic_test.go:28-59]`

### Key Execution Mechanics
1. **Raw Message Storage**: `MemoryMessageService.queueSaveToMemoryTask` stores the raw message and creates a `Task` and `MemoryTask` record `[internal/service/memory_message_service.go:162-202]`.
2. **Task Publishing**: A wake-up message is published to NATS JetStream via `TaskPublisher.Publish` `[internal/service/memory_message_service.go:204]`.
3. **Asynchronous Extraction**: The Ingestor worker pool dispatches tasks to `MemoryMessageService.HandleSaveToMemoryTask` `[internal/service/memory_extractor.go:134]`, claiming the durable task and running LLM extraction for non-raw memory types `[internal/service/memory_extractor.go:28-35]`.
4. **Error Handling & Panic Recovery**: Panics during memory extraction are recovered by `executeMemoryTask` to prevent worker crashes, leaving the MQ message unsettled for durable recovery `[internal/ingestion/service/execute_memory_task_panic_test.go:28-59]`.
5. **Timestamp Handling**: `valid_at` and `invalid_at` fields are stored as server-local wall-clock strings (`YYYY-MM-DD HH:MM:SS`) `[internal/service/memory_extractor.go:57-59]`. The `formatMemoryTime` function ensures parsed timestamps retain their local wall-clock values `[internal/service/memory_extractor_test.go:65-85]`.

Sources: `[internal/service/memory_message_service.go:136-210]`, `[internal/service/memory_extractor.go:28-164]`, `[internal/ingestion/service/execute_memory_task_panic_test.go:28-59]`, `[internal/service/memory_extractor_test.go:65-85]`

---

## 5. Storage Schema, Mapping, and Access Control

Memory entries are indexed according to strict type mappings defined in configuration files and connection utilities.

### Message Mapping Logic
The `memoryColumns` variable in `internal/engine/oceanbase/schema.go` defines the schema for memory tables in OceanBase, which is representative of the fields used across document engines.

| Field Name | OceanBase Type | Purpose |
| :--- | :--- | :--- |
| `id` | `VARCHAR(256) NOT NULL PRIMARY KEY` | Unique document ID for the memory message. |
| `message_id` | `VARCHAR(256) NOT NULL` | Unique ID for the raw message entry. |
| `message_type_kwd` | `VARCHAR(64) NULL` | Categorization (`raw`, `semantic`, etc.). |
| `source_id` | `VARCHAR(256) NULL` | ID of the raw message from which this memory was extracted. |
| `memory_id` | `VARCHAR(256) NOT NULL` | ID of the parent memory configuration. |
| `user_id` | `VARCHAR(256) NULL` | User associated with the message. |
| `agent_id` | `VARCHAR(256) NULL` | Agent associated with the message. |
| `session_id` | `VARCHAR(256) NULL` | Conversation session ID. |
| `valid_at` | `VARCHAR(64) NULL` | Timestamp when the memory became valid. |
| `invalid_at` | `VARCHAR(64) NULL` | Timestamp when the memory became invalid. |
| `status_int` | `INTEGER NOT NULL DEFAULT 1` | Active/Inactive status flag. |
| `content_ltks` | `LONGTEXT NULL` | Original message content. |
| `tokenized_content_ltks`| `LONGTEXT NULL` | Tokenized content for full-text search. |

Sources: `[internal/engine/oceanbase/schema.go:109-125]`

### Permission and Access Control
Access to memory resources is governed by `TenantPermission` levels `[internal/service/memory.go:58-69]`:
* **me**: Restricted strictly to the owner `[internal/service/memory.go:63-64]`.
* **team**: Accessible within the same team or tenant group `[internal/service/memory.go:65-66]`.
* **all**: Accessible globally across all tenants `[internal/service/memory.go:67-68]`.

Sources: `[internal/service/memory.go:58-69]`

---

# Page: Memory Management UI and API

# Memory Management UI and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/hooks/__tests__/use-knowledge-metadata-keys.test.tsx](web/src/hooks/__tests__/use-knowledge-metadata-keys.test.tsx)
- [web/src/pages/agent/canvas/index.module.less](web/src/pages/agent/canvas/index.module.less)
- [web/src/pages/agent/form-sheet/single-debug-sheet/utils.test.ts](web/src/pages/agent/form-sheet/single-debug-sheet/utils.test.ts)
- [web/src/pages/agent/hooks/use-before-delete.test.tsx](web/src/pages/agent/hooks/use-before-delete.test.tsx)
- [web/src/pages/agent/hooks/use-before-delete.tsx](web/src/pages/agent/hooks/use-before-delete.tsx)
- [web/src/pages/agent/store.test.ts](web/src/pages/agent/store.test.ts)
- [web/src/pages/agent/utils/delete-node.ts](web/src/pages/agent/utils/delete-node.ts)
- [web/src/pages/home/memory-list.tsx](web/src/pages/home/memory-list.tsx)
- [web/src/pages/memories/add-or-edit-modal.tsx](web/src/pages/memories/add-or-edit-modal.tsx)
- [web/src/pages/memories/constants/index.tsx](web/src/pages/memories/constants/index.tsx)
- [web/src/pages/memories/hooks.test.tsx](web/src/pages/memories/hooks.test.tsx)
- [web/src/pages/memories/hooks.ts](web/src/pages/memories/hooks.ts)
- [web/src/pages/memories/index.tsx](web/src/pages/memories/index.tsx)
- [web/src/pages/memories/interface.ts](web/src/pages/memories/interface.ts)
- [web/src/pages/memory/memory-message/hook.ts](web/src/pages/memory/memory-message/hook.ts)
- [web/src/pages/memory/memory-message/index.tsx](web/src/pages/memory/memory-message/index.tsx)
- [web/src/pages/memory/memory-message/interface.ts](web/src/pages/memory/memory-message/interface.ts)
- [web/src/pages/memory/memory-message/message-table.tsx](web/src/pages/memory/memory-message/message-table.tsx)
- [web/src/pages/memory/memory-setting/advanced-settings-form.tsx](web/src/pages/memory/memory-setting/advanced-settings-form.tsx)
- [web/src/pages/memory/memory-setting/index.tsx](web/src/pages/memory/memory-setting/index.tsx)
- [web/src/pages/memory/memory-setting/memory-model-form.tsx](web/src/pages/memory/memory-setting/memory-model-form.tsx)
- [web/src/services/memory-service.ts](web/src/services/memory-service.ts)

</details>



The Memory System in RAGFlow provides persistent, long-term storage for agent interactions, moving beyond single-session history. This page documents the memory REST API endpoints, the frontend memory configuration UI (`MemoryModelForm`, `AdvancedSettingsForm`, `createMemoryFields`), the message table browser (`MemoryTable`), and how chat sessions or agents attach and extract memories across the Go backend implementation.

---

## 1. Memory Management API

The backend exposes a comprehensive REST API for managing memory buckets and their contained messages via the Go Gin framework in `internal/handler/memory.go` [internal/handler/memory.go:36-41](), delegated to business logic in `internal/service/memory.go` [internal/service/memory.go:17-42](). Frontend clients communicate with these endpoints using wrapper functions defined in `web/src/services/memory-service.ts` [web/src/services/memory-service.ts:32-61]() and React hooks in `web/src/pages/memories/hooks.ts` [web/src/pages/memories/hooks.ts:36-219]().

### 1.1 Memory Entity Endpoints
Management of memory metadata and configuration buckets.

| Method | Endpoint | Description |
|:---|:---|:---|
| `POST` | `/api/v1/memories` | Create a new memory entity specifying LLM and embedding models [internal/handler/memory.go:56-170]() |
| `GET` | `/api/v1/memories` | List tenant memories with pagination and keyword filters [internal/handler/memory.go:300-349]() |
| `PUT` | `/api/v1/memories/:memory_id` | Update configuration (prompts, forgetting policy, temperature) [internal/handler/memory.go:172-298]() |
| `DELETE` | `/api/v1/memories/:memory_id` | Delete a memory bucket and its associated messages [internal/handler/memory.go:351-380]() |

Sources: [internal/handler/memory.go:56-380](), [web/src/services/memory-service.ts:32-61]()

### 1.2 Message Operations
Granular operations over stored message records within a memory bucket.

| Method | Endpoint | Description |
|:---|:---|:---|
| `GET` | `/api/v1/memories/:memory_id/messages` | Retrieve messages filtered by `agent_id` and keywords via `getMemoryDetailById` [internal/handler/memory.go:382-490](), [web/src/services/memory-service.ts:58-60]() |
| `PUT` | `/api/v1/memories/:memory_id/messages/:message_id` | Update state (enabled/disabled) of a specific message [internal/handler/memory.go:492-540](), [web/src/services/memory-service.ts:52-52]() |
| `DELETE` | `/api/v1/memories/:memory_id/messages/:message_id` | "Forget" a specific message by ID [internal/handler/memory.go:542-571](), [web/src/services/memory-service.ts:50-50]() |

Sources: [internal/handler/memory.go:382-571](), [web/src/services/memory-service.ts:50-60]()

### Data Flow: API to Service (Natural Language to Code Entity Space)
The sequence diagram below maps high-level HTTP client requests to Go code entities.

**Memory API Sequence**
```mermaid
sequenceDiagram
    participant C as "Client"
    participant H as "MemoryHandler [internal/handler/memory.go]"
    participant S as "MemoryService [internal/service/memory.go]"
    participant DAO as "MemoryDAO [internal/dao/memory.go]"
    participant DS as "DocStore (ES/Infinity)"

    C->>H: "POST /api/v1/memories"
    H->>S: "CreateMemory(ctx, userID, &req)"
    S->>DAO: "GetByNameAndTenant(ctx, db, name, tenantID)"
    DAO-->>S: "Existing Memories"
    S->>DAO: "Create(ctx, db, memory)"
    DAO-->>S: "Memory DB Object"
    S-->>H: "Success"
    H-->>C: "200 OK (JSON Result)"

    C->>H: "GET /api/v1/memories/:id/messages"
    H->>S: "ListMemoryMessages(ctx, memoryID, ...)"
    S->>S: "getMemoryConfig(ctx, memoryID)"
    S->>DS: "Search(ctx, &searchReq)"
    DS-->>S: "Raw + Extracted Messages"
    S-->>H: "Grouped Messages"
    H-->>C: "200 OK"
```
Sources: [internal/handler/memory.go:56-170](), [internal/service/memory.go:17-42](), [internal/dao/memory.go:59-123](), [web/src/services/memory-service.ts:32-61]()

---

## 2. Frontend Memory UI, Settings, and Attachment

The React frontend organizes memory management through list views (`MemoryList`), settings configuration (`MemorySetting`), message browsers (`MemoryTable`), and agent node attachments (`MemoryModelForm`).

### 2.1 Memory Configuration UI
Users configure memory behaviors, embedding models, and extraction prompts via `AdvancedSettingsForm` [web/src/pages/memory/memory-setting/advanced-settings-form.tsx:28-177]() and `MemoryModelForm` [web/src/pages/memory/memory-setting/memory-model-form.tsx:31-109](). State and forms are bound using React Hook Form and Zod validators [web/src/pages/memory/memory-setting/index.tsx:31-39]().
*   **Model Selection**: Specifies `embd_id` and `llm_id` for background extraction and search retrieval via `EmbeddingSelect` and `ModelTreeSelect` [web/src/pages/memories/constants/index.tsx:41-58](), [web/src/pages/memory/memory-setting/memory-model-form.tsx:48-74]().
*   **Memory Types**: Concurrent bitmask types (`raw`, `semantic`, `episodic`, `procedural`) defined in `web/src/pages/memories/constants/index.tsx` [web/src/pages/memories/constants/index.tsx:5-16]() and computed via `dao.CalculateMemoryType` [internal/dao/memory.go:59-68]().
*   **Advanced Settings**:
    *   **Permissions**: Restricts access via `permissions` (`me` or `team`) [web/src/pages/memory/memory-setting/advanced-settings-form.tsx:55-74]().
    *   **Storage Type**: Selects backend structures like `table` [web/src/pages/memory/memory-setting/advanced-settings-form.tsx:85-85]().
    *   **Forgetting Policy**: Configures deletion logic such as `FIFO` [web/src/pages/memory/memory-setting/advanced-settings-form.tsx:100-100]().
    *   **Temperature & Prompts**: Customizes `temperature`, `system_prompt`, and `user_prompt` [web/src/pages/memory/memory-setting/advanced-settings-form.tsx:105-172]().

Sources: [web/src/pages/memory/memory-setting/advanced-settings-form.tsx:28-177](), [web/src/pages/memories/constants/index.tsx:5-58](), [web/src/pages/memory/memory-setting/memory-model-form.tsx:31-109](), [internal/dao/memory.go:59-68]()

### 2.2 Memory List and Creation
The `MemoryList` component [web/src/pages/memories/index.tsx:27-197]() displays a paginated list of memories, allowing users to search, filter, and create new memory instances.
*   **Filtering**: `useFetchMemoryFilters` [web/src/pages/memories/hooks.ts:151-175]() fetches available filters (e.g., `memory_type`, `storage_type`, `owner`) which are then applied via `ListFilterBar` [web/src/pages/memories/index.tsx:105-113]().
*   **Creation/Editing**: The `AddOrEditModal` handles the creation of new memories or editing existing ones, using `createMemoryFields` [web/src/pages/memories/constants/index.tsx:17-59]() for form definition. The `useCreateMemory` hook [web/src/pages/memories/hooks.ts:36-69]() handles the API call for creation.

Sources: [web/src/pages/memories/index.tsx:27-197](), [web/src/pages/memories/hooks.ts:36-175](), [web/src/pages/memories/constants/index.tsx:17-59]()

### 2.3 Message Table (Memory Browser)
The `MemoryTable` component audits stored memories with session grouping and task logs [web/src/pages/memory/memory-message/message-table.tsx:122-524]().
*   **Session ID**: Collapsible groups using `session_id` [web/src/pages/memory/memory-message/message-table.tsx:171-215]().
*   **Agent**: Identifies originating agent via `agent_name` [web/src/pages/memory/memory-message/message-table.tsx:217-224]().
*   **Type**: Displays category (`message_type`) [web/src/pages/memory/memory-message/message-table.tsx:226-238]().
*   **Status Switch**: Optimistically updates enabled state via `StatusSwitch` and `useMessageAction` [web/src/pages/memory/memory-message/message-table.tsx:85-120](), [web/src/pages/memory/memory-message/hook.ts:92-113]().

Sources: [web/src/pages/memory/memory-message/message-table.tsx:85-238](), [web/src/pages/memory/memory-message/hook.ts:92-113]()

### 2.4 Attaching Memories to Chats and Agents
Chats and agent workflow nodes attach memory buckets through form bindings and `memory_ids` configuration.
*   **Embedding Compatibility Enforcement**: Selected memory items are validated against embedding model consistency (`embd_id`) to prevent vector space mismatch during retrieval and ingestion.

Sources: [web/src/pages/memory/memory-setting/memory-model-form.tsx:31-109]()

---

## 3. Storage Architecture and Asynchronous Extraction

### 3.1 UI-to-Code Entity Mapping
The following diagram connects React components and hooks to backend service layers and persistence engines.

**UI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend (React)"
        MS_UI["AdvancedSettingsForm [web/src/pages/memory/memory-setting/advanced-settings-form.tsx]"]
        MT_UI["MemoryTable [web/src/pages/memory/memory-message/message-table.tsx]"]
        M_HOOK["useCreateMemory [web/src/pages/memories/hooks.ts]"]
        MM_HOOK["useFetchMemoryList [web/src/pages/memories/hooks.ts]"]
    end

    subgraph "Backend API (Go)"
        M_HANDLER["MemoryHandler [internal/handler/memory.go]"]
        M_SRV["MemoryService [internal/service/memory.go]"]
        MM_SRV["MemoryMessageService [internal/service/memory_message_service.go]"]
    end

    subgraph "Core Logic & Storage"
        DAO["MemoryDAO [internal/dao/memory.go]"]
        DS[("Document Store (ES/Infinity)")]
        NATS[("NATS JetStream")]
        DB[("MySQL (entity.Memory)")]
    end

    MS_UI --> M_HOOK
    MT_UI --> MM_HOOK
    M_HOOK --> M_HANDLER: "Calls /memories API"
    MM_HOOK --> M_HANDLER: "Calls /memories API"
    M_HANDLER --> M_SRV: "Delegates business logic"
    M_SRV --> DAO: "Interacts with DB"
    M_SRV --> MM_SRV: "Handles message-related operations"
    MM_SRV --> NATS: "Publishes tasks (extraction)"
    MM_SRV --> DS: "Stores raw messages"
    DAO --> DB: "Persists memory metadata"
    DS -- "Stores messages and embeddings" --> DB: "References memory metadata"
```
Sources: [web/src/pages/memories/hooks.ts:36-149](), [web/src/pages/memory/memory-setting/advanced-settings-form.tsx:28-177](), [internal/handler/memory.go:36-41](), [internal/service/memory.go:17-42](), [internal/dao/memory.go:103-123]()

### 3.2 Polyglot Persistence and Limits
*   **Metadata**: Managed via GORM in MySQL through `entity.Memory` [internal/dao/memory.go:121-123]().
*   **Bitmask Constants**: Memory types are bitflags managed by `dao.CalculateMemoryType` [internal/dao/memory.go:59-68]().
*   **Size Constraint**: Enforced by `MemorySizeLimit` [internal/service/memory.go:43-48]().
*   **Index Isolation**: Computed per tenant using `MemoryIndexName`.

Sources: [internal/dao/memory.go:59-123](), [internal/service/memory.go:43-48]()

### 3.3 Task Execution and LLM Extraction
When an agent session concludes with memory saving enabled, `MemoryMessageService.QueueSaveToMemoryTask` records raw messages and triggers asynchronous extraction.
*   **Queueing**: Publishes wake-up signals over NATS JetStream consumed by worker pools.
*   **Lease Claiming**: `MemoryMessageService.HandleSaveToMemoryTask` safely leases and executes durable memory tasks.
*   **Timezone Preservation**: Wall-clock timestamps are retained using `memoryTimeLayout` via `formatMemoryTime` without unintended UTC shifts.

Sources: [internal/service/memory.go:17-42](), [web/src/services/memory-service.ts:32-61]()

---

# Page: Administration and Operations

# Administration and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/admin/handler.go](internal/admin/handler.go)
- [internal/admin/router.go](internal/admin/router.go)
- [internal/admin/service.go](internal/admin/service.go)
- [internal/cli/admin_command.go](internal/cli/admin_command.go)
- [internal/cli/admin_parser.go](internal/cli/admin_parser.go)
- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/cli_http.go](internal/cli/cli_http.go)
- [internal/cli/common_command.go](internal/cli/common_command.go)
- [internal/cli/http_client.go](internal/cli/http_client.go)
- [internal/cli/lexer.go](internal/cli/lexer.go)
- [internal/cli/parser.go](internal/cli/parser.go)
- [internal/cli/response.go](internal/cli/response.go)
- [internal/cli/types.go](internal/cli/types.go)
- [internal/cli/user_command.go](internal/cli/user_command.go)
- [internal/cli/user_parser.go](internal/cli/user_parser.go)
- [internal/router/router.go](internal/router/router.go)

</details>



This page provides a high-level technical overview of RAGFlow's administrative and operational infrastructure. RAGFlow features a robust Go-native administration layer (`internal/admin/`) [internal/admin/router.go:24-33](), a recursive-descent CLI utility (`internal/cli/`) [internal/cli/parser.go:27-32](), secure sandboxed code execution for agent components, comprehensive system testing frameworks, and migration utilities.

For detailed documentation, refer to the respective child pages:
- [Admin Service, CLI and Admin UI](#11.1) — internal/admin service/handler/router, enterprise (_ee) variants, the ragflow-cli lexer/parser/command model, and the web admin pages for users, services and monitoring.
- [Sandbox Code Executor](#11.2) — internal/agent/sandbox providers (local, self-managed gVisor containers, Aliyun, E2B), the Code component integration, limits and security.
- [Testing Infrastructure](#11.3) — Go unit/integration tests, test/testcases REST API pytest suites, sdk/python tests, Playwright e2e, benchmarks, and how to run them against different backends.
- [Migration and Utility Tools](#11.4) — tools/: ES-to-OceanBase migration, firecrawl, canvas migration, component parity generator, chatgpt-on-wechat plugins, git hooks, install scripts, ragflow_deps and scripts/.

---

## Admin Service, CLI and Admin UI

The administrative infrastructure manages system-wide operations, multi-tenant boundaries, service health probes, and role-based access control.

*   **Go Admin Backend**: Implemented in `internal/admin/`, the admin service defines routing `Router` structures [internal/admin/router.go:24-33]() and request handlers `Handler` [internal/admin/handler.go:41-52]() that handle superuser authentication [internal/admin/handler.go:89-132]() and resource coordination. The `Service` struct [internal/admin/service.go:53-81]() encapsulates various DAO instances for interacting with the database.
*   **Enterprise Variants**: Enterprise-specific administration extensions are integrated via `SetupEERouter` and `RegisterEERouter` [internal/admin/router.go:37,125]() to provide additional functionality.
*   **RAGFlow CLI (`ragflow-cli`)**: Located in `internal/cli/`, the CLI uses a recursive-descent `Parser` [internal/cli/parser.go:27-32]() to translate SQL-like administration statements into authenticated HTTP requests across `AdminMode` and `APIMode` [internal/cli/cli_http.go:25-36](). The `Command` struct [internal/cli/types.go:20-23]() represents a parsed CLI command.
*   **Web Admin Pages**: The frontend interacts with backend endpoints to present control panels for user lifecycle management, service inspection, configuration overrides, and task queues.

For details, see [Admin Service, CLI and Admin UI](#11.1).

Sources:
- `internal/admin/router.go` [24-33](), [37](), [125]()
- `internal/admin/handler.go` [41-52](), [89-132]()
- `internal/admin/service.go` [53-81]()
- `internal/cli/cli_http.go` [25-36]()
- `internal/cli/parser.go` [27-32]()
- `internal/cli/types.go` [20-23]()

---

## Sandbox Code Executor

RAGFlow integrates isolated script execution environments to support the **Code** component within visual workflows and agent tool loops.

*   **Sandbox Providers**: The system supports multiple backend providers (local execution, containerized gVisor, Aliyun, and E2B) managed through `internal/agent/sandbox` [internal/admin/service.go:31]() and exposed via admin configuration endpoints [internal/admin/router.go:116-121]().
*   **Security and Limits**: Unsafe code supplied by agent nodes is constrained within ephemeral sandboxes to prevent unauthorized filesystem access, network queries, or resource exhaustion on the host server.

For details, see [Sandbox Code Executor](#11.2).

Sources:
- `internal/admin/router.go` [116-121]()
- `internal/admin/service.go` [31]()

---

## Testing Infrastructure

To maintain stability across polyglot storage backends and AI model providers, RAGFlow employs a multi-tiered testing suite.

*   **Backend Validation**: Go unit and integration tests verify DAO operations, service business logic, and server bootstrap phases.
*   **API and SDK Suites**: End-to-end Python pytest suites (`test/testcases`) and `sdk/python` tests validate REST contracts and client bindings against live servers.
*   **CLI Benchmarking**: The CLI infrastructure supports command iteration benchmarking [internal/cli/cli_http.go:58-59]() to measure throughput and latency under load.

For details, see [Testing Infrastructure](#11.3).

Sources:
- `internal/cli/cli_http.go` [58-59]()

---

## Migration and Utility Tools

Operational maintenance, schema migrations, and external data connectors are supported by dedicated utility packages under `tools/` and system scripts.

*   **Database and Engine Migrations**: Scripts manage data transitions between versions, such as Elasticsearch-to-OceanBase storage migrations and canvas schema upgrades.
*   **Install and Dependency Assets**: Install scripts, `ragflow_deps` packaging models, and CI workflows ensure reproducible builds and environment setups.

For details, see [Migration and Utility Tools](#11.4).

Sources:
- `internal/admin/router.go` [125-127]()

---

## System Interaction Diagrams

### Administrative Control Flow
This diagram illustrates how SQL-like admin CLI commands are tokenized, parsed, and dispatched to the Go backend services.

```mermaid
graph TD
    subgraph "CLI Layer"
        CLIExec["CLI.ExecuteCommand internal/cli/cli_http.go:25-36"]
        Parser["Parser.Parse internal/cli/parser.go:50-61"]
        Lexer["Lexer.NextToken internal/cli/lexer.go"]
        CmdAdmin["ExecuteAdminCommand internal/cli/cli_http.go:38-165"]
        AdminParser["Parser.parseAdminCommand internal/cli/parser.go:80-146"]
        AdminLoginCmd["parseAdminLoginUser internal/cli/admin_parser.go:26-60"]
        AdminLoginExec["LoginUserByCommand internal/cli/common_command.go:36-57"]
    end

    subgraph "Admin Backend"
        AdminRouter["admin.Router.Setup internal/admin/router.go:36-131"]
        AdminHandler["admin.Handler internal/admin/handler.go:41-52"]
        AdminService["admin.Service internal/admin/service.go:53-81"]
    end

    subgraph "Persistence"
        UserDAO["dao.UserDAO internal/admin/service.go:54"]
        DB[("MySQL/PostgreSQL")]
    end

    CLIExec --> Parser
    Parser --> Lexer
    Parser --> AdminParser
    AdminParser -- "e.g., LOGIN ADMIN 'email' PASSWORD 'pass'" --> AdminLoginCmd
    CLIExec --> CmdAdmin
    CmdAdmin -- "admin_login_user" --> AdminLoginExec
    AdminLoginExec -- "POST /admin/login" --> AdminRouter
    AdminRouter -- "Dispatches to /admin/login" --> AdminHandler
    AdminHandler -- "Calls Login" --> AdminService
    AdminService -- "Interacts with" --> UserDAO
    UserDAO -- "Persists/Retrieves" --> DB
```
Sources:
- `internal/cli/cli_http.go` [25-36](), [38-165]()
- `internal/cli/parser.go` [50-61](), [80-146]()
- `internal/cli/lexer.go`
- `internal/cli/admin_parser.go` [26-60]()
- `internal/cli/common_command.go` [36-57]()
- `internal/admin/router.go` [36-131]()
- `internal/admin/handler.go` [41-52]()
- `internal/admin/service.go` [53-81](), [54]()

### System Health and Monitoring Probes
This diagram maps administrative health and diagnostic probes to underlying infrastructure components.

```mermaid
graph LR
    subgraph "Admin Probes"
        Healthz["GET /healthz internal/admin/router.go:40"]
        AdminPing["GET /api/v1/admin/ping internal/admin/router.go:48"]
        PingStore["GET /admin/store internal/admin/router.go:108"]
        PingEngine["GET /admin/engine internal/admin/router.go:110"]
        PingQueue["GET /admin/queue/ internal/admin/router.go:102"]
        PingCache["GET /admin/cache internal/admin/router.go:109"]
    end

    subgraph "Infrastructure Entities"
        AdminHandler["admin.Handler internal/admin/handler.go:41-52"]
        HealthzSvc["service.GetComponentsHealthz internal/admin/handler.go:62"]
        Kvrocks["kvrocks.Get internal/admin/handler.go:28"]
        DocEngine["engine.DocEngine internal/admin/handler.go:27"]
        Storage["storage.Storage internal/admin/handler.go:31"]
    end

    Healthz --> AdminHandler
    AdminPing --> AdminHandler
    PingStore --> AdminHandler
    PingEngine --> AdminHandler
    PingQueue --> AdminHandler
    PingCache --> AdminHandler

    AdminHandler -- "Calls" --> HealthzSvc
    HealthzSvc --> Kvrocks
    HealthzSvc --> DocEngine
    HealthzSvc --> Storage
```
Sources:
- `internal/admin/router.go` [40](), [48](), [102](), [108](), [109](), [110]()
- `internal/admin/handler.go` [27](), [28](), [31](), [41-52](), [62]()

---

# Page: Admin Service, CLI and Admin UI

# Admin Service, CLI and Admin UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [cmd/ragflow-cli.go](cmd/ragflow-cli.go)
- [internal/admin/handler.go](internal/admin/handler.go)
- [internal/admin/router.go](internal/admin/router.go)
- [internal/admin/service.go](internal/admin/service.go)
- [internal/agent/component/runtime_wire.go](internal/agent/component/runtime_wire.go)
- [internal/cli/README.md](internal/cli/README.md)
- [internal/cli/admin_command.go](internal/cli/admin_command.go)
- [internal/cli/admin_parser.go](internal/cli/admin_parser.go)
- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/cli_http.go](internal/cli/cli_http.go)
- [internal/cli/common_command.go](internal/cli/common_command.go)
- [internal/cli/http_client.go](internal/cli/http_client.go)
- [internal/cli/lexer.go](internal/cli/lexer.go)
- [internal/cli/parser.go](internal/cli/parser.go)
- [internal/cli/response.go](internal/cli/response.go)
- [internal/cli/types.go](internal/cli/types.go)
- [internal/cli/user_command.go](internal/cli/user_command.go)
- [internal/cli/user_parser.go](internal/cli/user_parser.go)
- [internal/router/router.go](internal/router/router.go)
- [tools/scripts/INSTALL_SCRIPTS_README.md](tools/scripts/INSTALL_SCRIPTS_README.md)
- [tools/scripts/install.ps1](tools/scripts/install.ps1)
- [tools/scripts/install.sh](tools/scripts/install.sh)
- [web/.env](web/.env)
- [web/src/components/empty/empty.tsx](web/src/components/empty/empty.tsx)
- [web/src/constants/authorization.ts](web/src/constants/authorization.ts)
- [web/src/ee/layouts/components/header-enterprise.tsx](web/src/ee/layouts/components/header-enterprise.tsx)
- [web/src/ee/pages/admin/layouts/navigation-private.tsx](web/src/ee/pages/admin/layouts/navigation-private.tsx)
- [web/src/hooks/auth-hooks.ts](web/src/hooks/auth-hooks.ts)
- [web/src/hooks/use-login-request.ts](web/src/hooks/use-login-request.ts)
- [web/src/layouts/components/header.tsx](web/src/layouts/components/header.tsx)
- [web/src/pages/admin/layouts/authorized-layout.tsx](web/src/pages/admin/layouts/authorized-layout.tsx)
- [web/src/pages/admin/layouts/navigation-layout.tsx](web/src/pages/admin/layouts/navigation-layout.tsx)
- [web/src/pages/admin/layouts/root-layout.tsx](web/src/pages/admin/layouts/root-layout.tsx)
- [web/src/pages/admin/login.tsx](web/src/pages/admin/login.tsx)
- [web/src/pages/user-setting/index.tsx](web/src/pages/user-setting/index.tsx)
- [web/src/pages/user-setting/profile/hooks/use-profile.ts](web/src/pages/user-setting/profile/hooks/use-profile.ts)
- [web/src/pages/user-setting/profile/index.tsx](web/src/pages/user-setting/profile/index.tsx)
- [web/src/pages/user-setting/sidebar/index.tsx](web/src/pages/user-setting/sidebar/index.tsx)
- [web/src/routes.tsx](web/src/routes.tsx)
- [web/src/utils/authorization-util.ts](web/src/utils/authorization-util.ts)
- [web/src/wrappers/auth.tsx](web/src/wrappers/auth.tsx)

</details>



The RAGFlow Admin Service, CLI, and Admin UI provide a comprehensive, Go-native management plane for system administrators and operators. This layer handles administrative authentication, user lifecycle management, service monitoring, component health checks, message queue inspection, and sandbox environment configuration.

---

## Admin Service Architecture

The Admin Service operates as a privileged management backend initialized within the Go server framework. It defines specialized administration logic isolated from standard tenant and user workflows.

### Server and Handler Implementation
Administrative operations are driven by the Gin framework, housing request dispatchers in dedicated structs and packages:

- **Admin Handler**: Encapsulates administrative HTTP handlers in the `Handler` struct [internal/admin/handler.go:41-45]().
- **Admin Service Layer**: Core business logic is implemented by the `Service` struct [internal/admin/service.go:53-81](), which coordinates interactions with various DAOs (`UserDAO`, `LicenseDAO`, `SystemSettingsDAO`, `TaskDAO`, `KnowledgebaseDAO`, etc.) [internal/admin/service.go:54-76]().
- **Routing**: Routes are registered under the `/api/v1/admin` prefix in `Router.Setup` [internal/admin/router.go:36-131](), featuring protected endpoints secured by middleware (`r.handler.AuthMiddleware()`) [internal/admin/router.go:58-60]().
- **Enterprise Variants**: Enterprise extensions (`_ee`) are integrated through `SetupEERouter` [internal/admin/router.go:37-37]() and `RegisterEERouter` [internal/admin/router.go:125-125](), enabling conditional logic via `common.GetRAGFlowType()` [internal/admin/handler.go:219-221]().

**Data Flow: Admin Authentication**
```mermaid
sequenceDiagram
    participant CLI as "ragflow-cli"
    participant AH as "internal/admin.Handler"
    participant US as "service.UserService"
    participant UD as "dao.UserDAO"
    participant DB as "MySQL/PostgreSQL"

    CLI->>AH: "POST /api/v1/admin/login {email, password}"
    AH->>US: "LoginByEmail(ctx, req)"
    US->>UD: "GetByEmail(ctx, db, email)"
    UD->>DB: "SELECT * FROM user WHERE email=..."
    DB-->>UD: "User Record"
    US->>US: "Compare Hash"
    US-->>AH: "User Object"
    AH->>AH: "Check *user.IsSuperuser == true"
    AH->>AH: "utility.DumpAccessToken(token, secret)"
    AH-->>CLI: "200 OK + Authorization Header + User Data"
```
Sources: [internal/admin/handler.go:41-132](), [internal/admin/service.go:53-81](), [internal/admin/router.go:36-131]()

---

## ragflow-cli Lexer, Parser and Command Model

The `ragflow-cli` utility provides a command-line interface supporting SQL-like statements and meta-commands for both regular users and system administrators.

### Lexical Analysis and Parsing
- **Lexer**: Tokenizes input statement streams, identifying language constructs such as `LOGIN`, `LIST`, `SERVICES`, `ADMIN`, `STORE`, and `ENGINE` [internal/cli/types.go:28-221](). The `Lexer` processes the input string character by character to produce `Token` objects [internal/cli/types.go:242-246]().
- **Parser**: Converts token streams into structured `Command` objects [internal/cli/types.go:20-24]() using recursive descent parsing. The `Parser` [internal/cli/parser.go:27-33]() dispatches to specific parsing methods based on the current token and CLI mode. Examples include `parseAPILoginUser` [internal/cli/user_parser.go:19-54](), `parseAPIRegister` [internal/cli/user_parser.go:75-120](), and `parseAdminLoginUser` [internal/cli/admin_parser.go:26-60]().
- **Mode Control**: The `CLI` struct routes command execution depending on `CLIMode` (`APIMode` vs `AdminMode`) [internal/cli/cli_http.go:26-36](). The `Parser.Parse` method [internal/cli/parser.go:50-61]() determines whether to use `parseAdminCommand` [internal/cli/parser.go:80-146]() or `parseUserCommand` [internal/cli/parser.go:148-233]().

### Supported Command Catalog

| Category | Example Statements | Parser Method | Executor Method |
| :--- | :--- | :--- | :--- |
| **System (Admin)** | `ADMIN PING STORE`, `ADMIN HEALTH` | `parseAdminPingServer` [internal/cli/admin_parser.go:72-98]() | `AdminPingStoreCommand` [internal/cli/admin_command.go:41-49]() |
| **User Mgmt (Admin)**| `ADMIN CREATE USER '...' AS '...'` | `parseAdminCreateCommand` [internal/cli/admin_parser.go]() -> `parseAdminCreateUser` [internal/cli/admin_parser.go]() | `AdminCreateUserCommand` [internal/cli/admin_command.go:171-187]() |
| **Service Mgmt** | `ADMIN LIST SERVICES`, `ADMIN START SERVICE` | `parseAdminListServices` [internal/cli/admin_parser.go:154-162]() | `AdminListServicesCommand` [internal/cli/cli_http.go:60-61]() |
| **Task Mgmt** | `ADMIN LIST INGESTION TASKS` | `parseAdminListIngestionTasks` [internal/cli/admin_parser.go:251-256]() | `ListAdminIngestionTasks` [internal/cli/cli_http.go:162-163]() |
| **Login/Logout** | `LOGIN ADMIN 'email' PASSWORD 'pass'` | `parseAdminLoginUser` [internal/cli/admin_parser.go:26-60]() | `LoginUserByCommand` [internal/cli/common_command.go:36-57]() |
| **Configuration** | `ADMIN SET LOG LEVEL 'debug'` | `parseAdminSetCommand` [internal/cli/admin_parser.go]() -> `parseAdminSetLogLevel` [internal/cli/admin_parser.go]() | `AdminSetLogLevelCommand` [internal/cli/user_command.go:74-95]() |

Sources: [internal/cli/user_parser.go:19-120](), [internal/cli/admin_parser.go:26-256](), [internal/cli/cli_http.go:26-165](), [internal/cli/parser.go:27-233](), [internal/cli/types.go:28-221](), [internal/cli/admin_command.go:41-187](), [internal/cli/common_command.go:36-57](), [internal/cli/user_command.go:74-95]()

---

## CLI and Admin Command Processing Architecture

This section bridges the Natural Language Space (SQL-like administrative commands entered by users) to the Code Entity Space (lexers, parsers, CLI executors, handlers, and DAOs).

**Command Processing Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserCmd["User types SQL-like command"]
        AdminAction["Operator requests system management"]
    end

    subgraph "CodeEntitySpace"
        Lexer["internal/cli.Lexer"]
        Parser["internal/cli.Parser"]
        CmdObj["internal/cli.Command"]
        CLIExec["internal/cli.CLI.ExecuteCommand"]
        AdminExec["internal/cli.CLI.ExecuteAdminCommand"]
        UserExec["internal/cli.CLI.ExecuteUserCommand"]
        AdminHandler["internal/admin.Handler"]
        AdminSvc["internal/admin.Service"]
        UserDAO["internal/dao.UserDAO"]
        APIHandler["internal/handler.AuthHandler"]
        APISvc["internal/service.UserService"]
        
        UserCmd --> Lexer
        AdminAction --> Lexer
        Lexer --> Parser
        Parser --> CmdObj
        CmdObj --> CLIExec
        CLIExec -->|"AdminMode"| AdminExec
        CLIExec -->|"APIMode"| UserExec
        AdminExec --> AdminHandler
        AdminHandler --> AdminSvc
        AdminSvc --> UserDAO
        UserExec --> APIHandler
        APIHandler --> APISvc
        APISvc --> UserDAO
    end
```
Sources: [internal/cli/cli_http.go:26-36](), [internal/cli/types.go:20-24](), [internal/admin/handler.go:41-52](), [internal/admin/service.go:53-81]()

---

## Admin Service Operations, Monitoring and Queue Management

The admin service exposes administrative endpoints for inspecting runtime variables, managing message queues, and configuring sandboxed code execution.

### Key Administrative Capabilities
- **Health Aggregation**: System health is computed across Kvrocks, MySQL, and Document Engines via `service.GetComponentsHealthz` [internal/admin/handler.go:61-68]().
- **Message Queue Inspection**: Administrators can inspect, publish, and pull messages from the queue group (`/api/v1/admin/queue`) [internal/admin/router.go:100-106]().
- **Sandbox Configuration**: Endpoints under `/api/v1/admin/sandbox/*` manage secure script/code execution providers (`internal/agent/sandbox`) [internal/admin/router.go:115-121]().
- **Log Level Dynamic Adjustment**: Log verbosity can be altered at runtime via `Handler.SetLogLevel` [internal/admin/router.go:90-91]().

**Code Entity Mapping: Admin Service Subsystems**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HealthMonitor["Monitor component health"]
        QueueInspect["Inspect message queue backlog"]
        SandboxTest["Test sandbox execution container"]
        LogControl["Change system log verbosity"]
    end

    subgraph "CodeEntitySpace"
        AdminRouter["internal/admin.Router"]
        AdminHandler["internal/admin.Handler"]
        HealthFunc["Handler.Healthz"]
        QueueGroup["Handler.ShowMessageQueue"]
        SandboxTestFunc["Handler.TestSandboxConnection"]
        LogFunc["Handler.SetLogLevel"]
        HealthzSvc["service.GetComponentsHealthz"]
        
        AdminRouter -->|"GET /healthz"| HealthFunc
        AdminRouter -->|"GET /api/v1/admin/queue/"| QueueGroup
        AdminRouter -->|"POST /api/v1/admin/sandbox/test"| SandboxTestFunc
        AdminRouter -->|"PUT /api/v1/admin/config/log"| LogFunc
        HealthFunc --> HealthzSvc
    end

    HealthMonitor -.-> HealthFunc
    QueueInspect -.-> QueueGroup
    SandboxTest -.-> SandboxTestFunc
    LogControl -.-> LogFunc
```
Sources: [internal/admin/router.go:36-131](), [internal/admin/handler.go:61-132]()

---

## Admin UI Architecture

The Admin UI provides a React-based web interface communicating with the Go admin backend.

### Frontend Structure and Integration
- **Admin Pages**: Implemented in React (`web/src/pages/admin/`), covering service status (`service-status.tsx`), user records (`users.tsx`), sandbox environment options (`sandbox-settings.tsx`), and ingestion execution metrics (`task-executor-detail.tsx`).
- **Service Adapters**: Frontend API requests are routed through dedicated service wrappers (`web/src/services/admin-service.ts`) which map frontend payloads to backend `/api/v1/admin/*` REST routes.
- **Routing**: The main routing for the admin panel is defined in `web/src/routes.tsx`, with specific routes like `/admin/login` and `/admin/users` handled by corresponding components.
- **Authorization**: Frontend authorization logic is managed by `web/src/utils/authorization-util.ts` and `web/src/hooks/auth-hooks.ts`, ensuring only authenticated administrators can access certain pages. The `AuthWrapper` protects routes [web/src/wrappers/auth.tsx]().
- **Layouts**: Admin UI uses specific layouts like navigation layouts and authorized layouts to provide consistent navigation and structure [web/src/pages/admin/layouts/navigation-layout.tsx]().

Sources: [web/src/pages/admin/login.tsx](), [web/src/services/admin-service.ts](), [web/src/routes.tsx](), [web/src/utils/authorization-util.ts](), [web/src/hooks/auth-hooks.ts](), [web/src/wrappers/auth.tsx](), [web/src/pages/admin/layouts/navigation-layout.tsx]()

---

# Page: Sandbox Code Executor

# Sandbox Code Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/agent/agent_workflow/tool_components.md](docs/guides/agent/agent_workflow/tool_components.md)
- [internal/agent/component/agent_artifact_test.go](internal/agent/component/agent_artifact_test.go)
- [internal/agent/component/artifact_markdown_test.go](internal/agent/component/artifact_markdown_test.go)
- [internal/agent/component/code_exec_artifact_test.go](internal/agent/component/code_exec_artifact_test.go)
- [internal/agent/component/fixture_stubs.go](internal/agent/component/fixture_stubs.go)
- [internal/agent/component/production_chain_fixes_test.go](internal/agent/component/production_chain_fixes_test.go)
- [internal/agent/component/retrieval_swap_test.go](internal/agent/component/retrieval_swap_test.go)
- [internal/agent/component/tool_component.go](internal/agent/component/tool_component.go)
- [internal/agent/component/universe_a_wrappers.go](internal/agent/component/universe_a_wrappers.go)
- [internal/agent/component/verify_p1_test.go](internal/agent/component/verify_p1_test.go)
- [internal/agent/retrievalbridge/runtime_adapter.go](internal/agent/retrievalbridge/runtime_adapter.go)
- [internal/agent/retrievalbridge/runtime_adapter_test.go](internal/agent/retrievalbridge/runtime_adapter_test.go)
- [internal/agent/runtime/state.go](internal/agent/runtime/state.go)
- [internal/agent/runtime/state_test.go](internal/agent/runtime/state_test.go)
- [internal/agent/tool/agentic_search.go](internal/agent/tool/agentic_search.go)
- [internal/agent/tool/code_exec.go](internal/agent/tool/code_exec.go)
- [internal/agent/tool/code_exec_test.go](internal/agent/tool/code_exec_test.go)
- [internal/agent/tool/github.go](internal/agent/tool/github.go)
- [internal/agent/tool/github_test.go](internal/agent/tool/github_test.go)
- [internal/agent/tool/registry.go](internal/agent/tool/registry.go)
- [internal/agent/tool/retrieval.go](internal/agent/tool/retrieval.go)
- [internal/agent/tool/retrieval_nlp.go](internal/agent/tool/retrieval_nlp.go)
- [internal/agent/tool/retrieval_nlp_test.go](internal/agent/tool/retrieval_nlp_test.go)
- [internal/agent/tool/retrieval_service.go](internal/agent/tool/retrieval_service.go)
- [internal/agent/tool/retrieval_test.go](internal/agent/tool/retrieval_test.go)
- [internal/agent/tool/retrieval_wiring_test.go](internal/agent/tool/retrieval_wiring_test.go)
- [web/src/components/collapse.tsx](web/src/components/collapse.tsx)
- [web/src/components/ui/sheet.tsx](web/src/components/ui/sheet.tsx)
- [web/src/global.less](web/src/global.less)
- [web/src/pages/agent/form-sheet/next.tsx](web/src/pages/agent/form-sheet/next.tsx)
- [web/src/pages/agent/form/code-form/index.tsx](web/src/pages/agent/form/code-form/index.tsx)
- [web/src/pages/agent/form/code-form/next-variable.tsx](web/src/pages/agent/form/code-form/next-variable.tsx)
- [web/src/pages/agent/form/code-form/schema.ts](web/src/pages/agent/form/code-form/schema.ts)
- [web/src/pages/agent/form/code-form/use-values.ts](web/src/pages/agent/form/code-form/use-values.ts)
- [web/src/pages/agent/form/code-form/use-watch-change.ts](web/src/pages/agent/form/code-form/use-watch-change.ts)
- [web/src/pages/agent/hooks.tsx](web/src/pages/agent/hooks.tsx)
- [web/src/pages/agent/hooks/use-watch-form-change.ts](web/src/pages/agent/hooks/use-watch-form-change.ts)
- [web/src/pages/agent/utils/build-output-list.ts](web/src/pages/agent/utils/build-output-list.ts)

</details>



The Sandbox Code Executor is a secure, multi-provider execution environment designed to run arbitrary Python or JavaScript code within RAGFlow agent workflows and tool bindings [internal/agent/tool/code_exec.go:38-58](). It provides a pluggable architecture supporting local execution, self-managed gVisor-based containers, SSH remote hosts, and cloud-based sandbox services (`Aliyun`, `E2B`, `Tenki`, `UCloud`) [internal/agent/sandbox/provider.go:33-64](). This system ensures user-provided scripts remain strictly isolated from the host environment while maintaining high-performance data exchange with the workflow engine and tool layer [internal/agent/tool/code_exec.go:159-171]().

Sources: [internal/agent/tool/code_exec.go:38-58](), [internal/agent/sandbox/provider.go:33-64](), [internal/agent/tool/code_exec.go:159-171]()

## System Architecture

The sandbox system is managed by `ProviderManager` in package `sandbox` [internal/agent/sandbox/manager.go:50-58](), exposing a unified `SandboxProvider` interface [internal/agent/sandbox/provider.go:116-149](). Configuration is resolved dynamically either from the admin-panel settings stored in the `system_settings` MySQL table or from environment variables [internal/agent/sandbox/manager.go:17-28](). On the frontend, the `CodeForm` component (`web/src/pages/agent/form/code-form/index.tsx`) provides an integrated Monaco editor interface for authoring scripts, dynamic variables, and return value schemas [web/src/pages/agent/form/code-form/index.tsx:55-80]().

### Natural Language to Code Entity Mapping

The following diagrams illustrate how user-defined logic in the RAGFlow Canvas translates into backend execution entities and how data flows through the system, bridging the Natural Language Space to the Code Entity Space.

Workflow to Execution Mapping:
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CanvasCodeComponent["CodeForm"] -- "User Script" --> CanvasDSLJSON["CanvasDSLJSON"]
        CanvasCodeComponent -- "Input Variables" --> InputArgumentsMap["InputArgumentsMap"]
    end

    subgraph "CodeEntitySpace"
        CanvasDSLJSON -- "Parsed By" --> CodeExecTool["tool.CodeExecTool"]
        CodeExecTool -- "calls" --> GetSandboxClient["tool.GetSandboxClient()"]
        GetSandboxClient -- "delegates" --> SandboxProvider_ExecuteCode["sandbox.SandboxProvider.ExecuteCode()"]
    end

    subgraph "ExecutionProviders"
        SandboxProvider_ExecuteCode -- "Option 1" --> AliyunProvider["sandbox.AliyunCodeInterpreterProvider"]
        SandboxProvider_ExecuteCode -- "Option 2" --> SelfManagedProvider["sandbox.SelfManagedProvider"]
        SandboxProvider_ExecuteCode -- "Option 3" --> LocalProvider["sandbox.LocalProvider"]
        SandboxProvider_ExecuteCode -- "Option 4" --> SSHProvider["sandbox.SSHProvider"]
    end
```
Sources: [internal/agent/sandbox/provider.go:116-149](), [internal/agent/sandbox/manager.go:66-74](), [internal/agent/tool/code_exec.go:153](), [web/src/pages/agent/form/code-form/index.tsx:55-80]()

Data and Component Integration Flow:
```mermaid
graph LR
    subgraph "Sandbox Environment"
        UserMainFunction["UserMainFunction"] -- "Processes" --> InputArguments["InputArguments"]
        UserMainFunction -- "Returns" --> RawExecutionResult["RawExecutionResult"]
        UserMainFunction -- "Generates" --> ArtifactFiles["ArtifactFiles"]
    end

    subgraph "RAGFlow Backend"
        SandboxProvider_ExecuteCode["sandbox.SandboxProvider.ExecuteCode()"] -- "Returns" --> SandboxResponse["sandbox.SandboxResponse"]
        SandboxResponse -- "Processed By" --> codeExecResultJSON["tool.codeExecResultJSON()"]
        codeExecResultJSON -- "Output To" --> CodeExecResult["tool.codeExecResult"]
        CodeExecResult -- "Consumed By" --> CanvasState["runtime.CanvasState"]
        SandboxResponse -- "Contains" --> ArtifactsMetadata["ArtifactsMetadata"]
        ArtifactsMetadata -- "Stored In" --> storage_Storage["storage.Storage"]
        storage_Storage -- "Accessed By" --> file_DownloadAgentFile["file.DownloadAgentFile()"]
    end
```
Sources: [internal/agent/sandbox/provider.go:83-95](), [internal/agent/sandbox/provider.go:130-135](), [internal/agent/tool/code_exec.go:172-175](), [internal/agent/tool/code_exec.go:300-310](), [internal/service/file/file_url.go:29-39]()

Sources: [internal/agent/sandbox/provider.go:33-149](), [internal/agent/sandbox/manager.go:50-74]()

## Provider Implementations

RAGFlow supports multiple sandbox backends configured via system settings (`conf/system_settings.json`) and registered through the catalog (`internal/agent/sandbox/catalog.go`) [internal/agent/sandbox/catalog.go:15-27]().

| Provider ID | Description | File Reference |
| :--- | :--- | :--- |
| `self_managed` | Default provider utilizing external executor-manager HTTP API (Daytona/Docker/gVisor). | [internal/agent/sandbox/self_managed.go:83-103]() |
| `ssh` | Executes code on a remote machine over SSH using `golang.org/x/crypto/ssh`. | [internal/agent/sandbox/ssh.go:79-99]() |
| `aliyun_codeinterpreter` | Aliyun Function Compute Code Interpreter microVMs. | [internal/agent/sandbox/aliyun.go]() |
| `e2b` | E2B Cloud code execution sandboxes. | [internal/agent/sandbox/e2b.go]() |
| `tenki` | Disposable Tenki microVM code sandboxes. | [internal/agent/sandbox/tenki.go]() |
| `ucloud_agent_sandbox` | UCloud disposable cloud sandboxes for agents. | [internal/agent/sandbox/ucloud_agent_sandbox.go]() |
| `local` | Executes code directly on the host machine process via `os/exec`. **Development/trusted use only.** | [internal/agent/sandbox/local.go:111-124]() |

Sources: [internal/agent/sandbox/catalog.go:15-27](), [internal/agent/sandbox/provider.go:33-65]()

## Execution Lifecycle

The lifecycle of a code execution task is managed by `ProviderManager` and concrete `SandboxProvider` instances:

1. **Initialization**: `ProviderManager.LoadFromSettings()` or `InitFromEnv()` resolves the active provider type and invokes `Initialize(ctx)` [internal/agent/sandbox/manager.go:123-146]().
2. **Instance Creation**: `CreateInstance(ctx, template)` provisions a logical instance handle or container session [internal/agent/sandbox/provider.go:125-128]().
3. **Code Execution**: `ExecuteCode(ctx, inst, code, language, timeoutSec, args)` runs the user script with specified resource bounds and arguments [internal/agent/sandbox/provider.go:130-134](). The `CodeExecTool` in `internal/agent/tool` handles the `InvokableRun` method, parsing arguments and dispatching to the configured `SandboxClient` [internal/agent/tool/code_exec.go:123-165]().
4. **Result Extraction**: The system returns an `ExecutionResult` containing `Stdout`, `Stderr`, `ExitCode`, `ExecutionTime`, and provider metadata [internal/agent/sandbox/provider.go:83-95](). The `codeExecResultJSON` function processes the `SandboxResponse` to format the output, including handling artifacts [internal/agent/tool/code_exec.go:172-175]().
5. **Cleanup**: `DestroyInstance(ctx, inst)` releases remote or container resources [internal/agent/sandbox/provider.go:136-139]().

Sources: [internal/agent/sandbox/manager.go:123-206](), [internal/agent/sandbox/provider.go:116-149](), [internal/agent/tool/code_exec.go:123-175]()

## Security and Constraints

### Isolation and Resource Limits
- **Self-Managed**: Relies on container-level isolation (gVisor / `runsc`) managed by the `sandbox-executor-manager` service [internal/agent/sandbox/self_managed.go:17-47]().
- **Local Provider**: Applies process-level constraints such as memory bounds (`localDefaultMaxMemoryMB`), output capture limits (`localDefaultMaxOutputBytes`), open file limits (`localDefaultNoFile`), and execution timeouts [internal/agent/sandbox/local.go:68-84]().
- **SSH Provider**: Enforces strict output caps, artifact size restrictions, and known-hosts key verification [internal/agent/sandbox/ssh.go:146-161]().
- **Artifact Handling**: Code execution results can include artifacts (e.g., images, CSVs). These are collected from a designated `artifacts/` directory within the sandbox, uploaded to object storage, and their metadata is returned to the agent [internal/agent/tool/code_exec.go:50-53](), [internal/agent/tool/code_exec.go:207-212](). The `file.DownloadAgentFile` service handles secure access to these artifacts [internal/service/file/file_url.go:29-39]().

### Configuration Validation
Configuration payloads are strictly validated against JSON schemas in `internal/agent/sandbox/catalog.go` before being applied to ensure required fields, numeric ranges, and URI formats are correct [internal/agent/sandbox/catalog.go:54-162]().

Sources: [internal/agent/sandbox/self_managed.go:17-80](), [internal/agent/sandbox/local.go:65-90](), [internal/agent/sandbox/catalog.go:54-162](), [internal/agent/tool/code_exec.go:50-53](), [internal/agent/tool/code_exec.go:207-212](), [internal/service/file/file_url.go:29-39]()

## Troubleshooting

| Error | Root Cause | Resolution |
| :--- | :--- | :--- |
| `unknown provider` | An unrecognized provider ID was passed in `sandbox.provider_type`. | Update system settings to one of the supported provider identifiers [internal/agent/sandbox/catalog.go:15-17](). |
| `sandbox: initialize provider ...` | Upstream service is unreachable or credentials are missing/invalid. | Verify connection parameters, API tokens, or SSH keys in the admin sandbox settings page [web/src/pages/admin/sandbox-settings.tsx:78-163](). |
| `local: output exceeds ... bytes` | The script produced stdout/stderr exceeding `max_output_bytes`. | Optimize script logging or increase output size constraints in provider configuration [internal/agent/sandbox/local.go:72](). |
| `CodeExec sandbox client not registered` | The `SetSandboxClient` function was not called at application startup to register a concrete sandbox provider. | Ensure a sandbox provider is configured and initialized during RAGFlow's bootstrap process [internal/agent/tool/code_exec.go:39](). |

Sources: [internal/agent/sandbox/catalog.go:33-42](), [internal/agent/sandbox/manager.go:123-146](), [web/src/pages/admin/sandbox-settings.tsx:78-163](), [internal/agent/tool/code_exec.go:39]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/develop/launch_ragflow_from_source.md](docs/develop/launch_ragflow_from_source.md)
- [docs/faq.mdx](docs/faq.mdx)
- [docs/references/http_api_reference.md](docs/references/http_api_reference.md)
- [docs/references/python_api_reference.md](docs/references/python_api_reference.md)
- [docs/release_notes.md](docs/release_notes.md)
- [sdk/python/ragflow_sdk/modules/base.py](sdk/python/ragflow_sdk/modules/base.py)
- [sdk/python/ragflow_sdk/modules/chat.py](sdk/python/ragflow_sdk/modules/chat.py)
- [sdk/python/ragflow_sdk/modules/chunk.py](sdk/python/ragflow_sdk/modules/chunk.py)
- [sdk/python/ragflow_sdk/modules/dataset.py](sdk/python/ragflow_sdk/modules/dataset.py)
- [sdk/python/ragflow_sdk/modules/document.py](sdk/python/ragflow_sdk/modules/document.py)
- [sdk/python/ragflow_sdk/ragflow.py](sdk/python/ragflow_sdk/ragflow.py)
- [sdk/python/test/conftest.py](sdk/python/test/conftest.py)
- [sdk/python/test/test_frontend_api/common.py](sdk/python/test/test_frontend_api/common.py)
- [sdk/python/test/test_frontend_api/test_chunk.py](sdk/python/test/test_frontend_api/test_chunk.py)
- [sdk/python/test/test_frontend_api/test_dataset.py](sdk/python/test/test_frontend_api/test_dataset.py)
- [test/benchmark/README.md](test/benchmark/README.md)
- [test/benchmark/__init__.py](test/benchmark/__init__.py)
- [test/benchmark/__main__.py](test/benchmark/__main__.py)
- [test/benchmark/auth.py](test/benchmark/auth.py)
- [test/benchmark/chat.py](test/benchmark/chat.py)
- [test/benchmark/cli.py](test/benchmark/cli.py)
- [test/benchmark/dataset.py](test/benchmark/dataset.py)
- [test/benchmark/http_client.py](test/benchmark/http_client.py)
- [test/benchmark/metrics.py](test/benchmark/metrics.py)
- [test/benchmark/report.py](test/benchmark/report.py)
- [test/benchmark/retrieval.py](test/benchmark/retrieval.py)
- [test/benchmark/tests/test_cli_failures.py](test/benchmark/tests/test_cli_failures.py)
- [test/benchmark/tests/test_reports.py](test/benchmark/tests/test_reports.py)
- [test/benchmark/tests/test_samples.py](test/benchmark/tests/test_samples.py)
- [test/testcases/configs.py](test/testcases/configs.py)
- [test/testcases/conftest.py](test/testcases/conftest.py)
- [test/testcases/test_sdk_api/test_dataset_mangement/test_create_dataset.py](test/testcases/test_sdk_api/test_dataset_mangement/test_create_dataset.py)
- [test/testcases/test_sdk_api/test_dataset_mangement/test_delete_datasets.py](test/testcases/test_sdk_api/test_dataset_mangement/test_delete_datasets.py)
- [test/testcases/test_sdk_api/test_dataset_mangement/test_list_datasets.py](test/testcases/test_sdk_api/test_dataset_mangement/test_list_datasets.py)
- [test/testcases/test_sdk_api/test_dataset_mangement/test_update_dataset.py](test/testcases/test_sdk_api/test_dataset_mangement/test_update_dataset.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/conftest.py](test/testcases/test_sdk_api/test_file_management_within_dataset/conftest.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/pytest.ini](test/testcases/test_sdk_api/test_file_management_within_dataset/pytest.ini)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_delete_documents.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_delete_documents.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_download_document.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_download_document.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_infrastructure.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_infrastructure.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_list_documents.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_list_documents.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_parse_documents.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_parse_documents.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_stop_parse_documents.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_stop_parse_documents.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_update_document.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_update_document.py)
- [test/testcases/test_sdk_api/test_file_management_within_dataset/test_upload_documents.py](test/testcases/test_sdk_api/test_file_management_within_dataset/test_upload_documents.py)
- [web/.oxfmtrc.json](web/.oxfmtrc.json)
- [web/AGENTS.md](web/AGENTS.md)
- [web/README.md](web/README.md)
- [web/index.html](web/index.html)
- [web/src/components/ui/async-tree-select.tsx](web/src/components/ui/async-tree-select.tsx)
- [web/src/hooks/__tests__/use-document-request-cancel-chain.test.tsx](web/src/hooks/__tests__/use-document-request-cancel-chain.test.tsx)
- [web/src/hooks/__tests__/use-document-request-query-keys.test.ts](web/src/hooks/__tests__/use-document-request-query-keys.test.ts)
- [web/src/hooks/document-query-keys.ts](web/src/hooks/document-query-keys.ts)
- [web/src/pages/agent/form/extractor-form/use-tag-file-tree.ts](web/src/pages/agent/form/extractor-form/use-tag-file-tree.ts)
- [web/src/pages/agent/form/parser-form/dynamic-page-range.tsx](web/src/pages/agent/form/parser-form/dynamic-page-range.tsx)
- [web/src/pages/dataset/dataset/cancel-parsing-dropdown.test.tsx](web/src/pages/dataset/dataset/cancel-parsing-dropdown.test.tsx)
- [web/src/pages/dataset/dataset/cancel-parsing-dropdown.tsx](web/src/pages/dataset/dataset/cancel-parsing-dropdown.tsx)
- [web/src/pages/dataset/dataset/use-upload-document.test.ts](web/src/pages/dataset/dataset/use-upload-document.test.ts)
- [web/src/pages/dataset/dataset/use-upload-document.ts](web/src/pages/dataset/dataset/use-upload-document.ts)
- [web/src/pages/files/move-dialog.tsx](web/src/pages/files/move-dialog.tsx)

</details>



The purpose of this page is to document the comprehensive validation and testing infrastructure of RAGFlow. This includes Go unit and integration tests, `test/testcases/` REST API pytest suites, Python SDK tests (`sdk/python/test/`), Playwright E2E suites, native dependency extraction test suites (`tools/scripts/test_download_dev_deps.py`), benchmark suites (`test/benchmark/`), and execution mechanics against varying storage and model backends as defined in CI workflows and build configurations.

## Test Suite Organization

The RAGFlow test suite is partitioned into distinct layers targeting specific runtime components, SDK clients, API endpoints, and dependency management scripts.

| Category | Location | Purpose | Key Tools |
| :--- | :--- | :--- | :--- |
| **SDK Tests** | `sdk/python/test/` | Validates Python SDK client logic and server interoperability [sdk/python/test/conftest.py:63-76]() | `ragflow-sdk`, `pytest` |
| **REST API Pytest Suites** | `test/testcases/` | Tests high-level RESTful API contracts directly via HTTP requests [test/testcases/configs.py:21-64]() | `requests`, `pytest` |
| **Go Unit/Integration Tests** | `internal/` | Tests Go internal services, ingestion workers, and data access layers [go.mod:12-19]() | `go test`, `sqlmock`, `miniredis` |
| **Native Dep Tests** | `tools/scripts/` | Validates static dependency downloads, ORT asset extraction, and version bumps [tools/scripts/test_download_dev_deps.py:36-64]() | `pytest`, python unittest |
| **Benchmarks** | `test/benchmark/` | Performance, chat throughput, and retrieval scalability tests [test/benchmark/cli.py]() | `pytest`, custom scripts |

Sources: [sdk/python/test/conftest.py:63-76](), [test/testcases/configs.py:21-64](), [go.mod:12-19](), [tools/scripts/test_download_dev_deps.py:36-64](), [test/benchmark/cli.py]()

### System Data Flow in Testing
The following diagram illustrates how different test harnesses interact with the RAGFlow runtime architecture, bridging natural language test specifications to code entities.

**Testing Interface Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SDK_T["SDKTests_sdk_python_test"]
        REST_T["RESTAPIPytest_test_testcases"]
        GO_T["GoUnitTests_internal"]
        NATIVE_T["NativeDepTests_tools_scripts"]
        BENCHMARK_T["Benchmarks_test_benchmark"]
    end

    subgraph "CodeEntitySpace"
        SDK_CLIENT["get_api_key_fixture_sdk_python_test_conftest"]
        REST_CLIENT["auth_fixture_test_testcases_conftest"]
        GO_SERVICE["Sqlmock_Miniredis_go_mod"]
        NATIVE_EXTRACT["extract_onnxruntime_tools_scripts_download_dev_deps"]
        BENCHMARK_CLI["CLI_Runner_test_benchmark_cli"]
    end

    SDK_T --> SDK_CLIENT
    REST_T --> REST_CLIENT
    GO_T --> GO_SERVICE
    NATIVE_T --> NATIVE_EXTRACT
    BENCHMARK_T --> BENCHMARK_CLI

    REST_CLIENT --> GO_SERVICE
    SDK_CLIENT --> GO_SERVICE
```
Sources: [sdk/python/test/conftest.py:63-76](), [test/testcases/conftest.py:107-195](), [go.mod:12-19](), [tools/scripts/test_download_dev_deps.py:36-64](), [test/benchmark/cli.py]()

## CI/CD Integration and Preflight Validation

RAGFlow integrates heavily with GitHub Actions and relies on environment configurations, dependency pre-seeding, and test harness hooks.

*   **Preflight and Environment Checks**: CI workflows execute preflight jobs (`ragflow_preflight`) that verify workspace ownership, check workflow duplication, and run static checks via `lefthook` [.github/workflows/sep-tests.yml:42-120]().
*   **Private Module Resolution**: The environment sets `GOPRIVATE: github.com/infiniflow/onnxruntime_go` to ensure Go skips the public checksum database and proxy for the in-process DeepDoc ONNX bindings [.github/workflows/sep-tests.yml:38-39]().
*   **Concurrency and Workflow Deduplication**: Workflows enforce concurrency controls and inspect recent PR commit trees to prevent duplicate or redundant builds [.github/workflows/sep-tests.yml:29-32]().

Sources: [.github/workflows/sep-tests.yml:29-120]()

## Test Configuration and Fixture Lifecycle

Test frameworks across both Python and Go maintain robust fixtures for bootstrapping tenants, authenticating requests, and managing models.

### Authentication and Tenant Fixtures
1.  **Python SDK Authentication**: The `get_api_key_fixture` handles user registration, login, and system token acquisition [sdk/python/test/conftest.py:63-76]().
2.  **REST API Authentication**: The `auth` fixture handles retry-based registration and login against the admin bootstrap service [test/testcases/conftest.py:156-183]().
3.  **Tenant Model Setup**: The `set_tenant_info` fixture automatically registers model providers (such as `ZHIPU-AI`) and assigns default chat, embedding, and vision models for test tenants [sdk/python/test/conftest.py:126-152]().

Sources: [sdk/python/test/conftest.py:63-152](), [test/testcases/conftest.py:156-183]()

### CLI and Pytest Options
The test runner configures command-line options via `pytest_addoption`, allowing operators to select test levels (`p1` for smoke, `p2` for core, `p3` for full) and client execution types (`python_sdk`, `http`, `web`) [test/testcases/conftest.py:107-124]().

Sources: [test/testcases/conftest.py:107-124]()

## Go Unit/Integration Tests and Native Dependency Validation

Go tests under `internal/` leverage standard testing primitives alongside mock libraries such as `github.com/DATA-DOG/go-sqlmock` for database interactions and `github.com/alicebob/miniredis/v2` for caching [go.mod:12-19](). 

Furthermore, the native asset extraction and dependency compilation scripts are thoroughly tested by python test suites:
*   **ORT Asset Extraction**: `test_extracts_on_first_run` and `test_extracts_after_version_bump_when_static_lib_exists` verify that ONNX Runtime static archives are correctly unpacked and stale directories are pruned [tools/scripts/test_download_dev_deps.py:52-87]().
*   **Platform Target Alignment**: Tests assert that per-platform asset names and normalized directories match upstream release layouts for `linux/amd64`, `linux/arm64`, `darwin/amd64`, and `darwin/arm64` [tools/scripts/test_download_dev_deps.py:122-136]().

**Native Dependency Test Workflow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Test_Runner["Native_Dependency_Test_Runner"]
        Asset_Check["Verify_Platform_Archive_Layout"]
    end

    subgraph "CodeEntitySpace"
        Make_Ort["make_ort_zip_test_download_dev_deps"]
        Extract_Onnx["extract_onnxruntime_tools_scripts_download_dev_deps"]
        Prune_Stale["prune_stale_directories"]
        Check_Link["has_static_archives_check"]
    end

    Test_Runner --> Make_Ort
    Make_Ort --> Extract_Onnx
    Extract_Onnx --> Prune_Stale
    Prune_Stale --> Check_Link
    Check_Link --> Asset_Check
```
Sources: [tools/scripts/test_download_dev_deps.py:36-87](), [tools/scripts/download_dev_deps.py:76-134]()

## REST API Pytest Suites and Configurations

The `test/testcases/` package provides comprehensive API endpoint test suites governed by explicit configurations:
*   **Configuration Parameters**: `test/testcases/configs.py` defines API host addresses, default parser configurations (`DEFAULT_PARSER_CONFIG`), and test constraints for datasets and document name lengths [test/testcases/configs.py:21-64]().
*   **API Stubs and Mocking**: `test/testcases/conftest.py` installs dynamic stubs for internal modules like `rag.llm` to isolate REST API integration tests from local execution dependencies [test/testcases/conftest.py:42-77]().

The `test/testcases/test_sdk_api` directory contains a suite of integration tests for the RAGFlow SDK. These tests cover various aspects of the API, including:
*   **Dataset Management**: Tests for creating, updating, listing, and deleting datasets [sdk/python/ragflow_sdk/ragflow.py:56-155](), [sdk/python/ragflow_sdk/ragflow.py:119-124](). This includes validation of name uniqueness, length limits, and concurrent operations [test/testcases/test_sdk_api/test_dataset_mangement/test_update_dataset.py:34-42]().
*   **Chunk Management**: Tests for adding, updating, listing, and deleting chunks within a dataset. These tests verify content updates, list field handling, availability toggles, and concurrent updates.
*   **Chat Assistant Management**: Tests for creating, updating, and listing chat assistants. This includes validation of names, LLM settings, dataset associations, and pagination.

These tests often use `pytest.mark.parametrize` to cover a wide range of valid and invalid inputs, ensuring robust API behavior [test/testcases/test_sdk_api/test_dataset_mangement/test_create_dataset.py:33-40](). 

Sources: [test/testcases/configs.py:21-64](), [test/testcases/conftest.py:42-77](), [test/testcases/test_sdk_api/test_dataset_mangement/test_update_dataset.py:34-42](), [test/testcases/test_sdk_api/test_dataset_mangement/test_create_dataset.py:33-40]()

## Benchmarks and Performance Testing

Performance testing suites located under `test/benchmark/` validate throughput, latency, and operational scalability:
*   **CLI Orchestration**: `test/benchmark/cli.py` coordinates load execution against chat and retrieval services.
*   **Metrics Reporting**: Specialized modules compile test results, request latency histograms, and failure rates to assess system stability under high concurrency.

Sources: [test/benchmark/cli.py]()

---

# Page: Migration and Utility Tools

# Migration and Utility Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/sep-tests.yml](.github/workflows/sep-tests.yml)
- [Dockerfile](Dockerfile)
- [build.sh](build.sh)
- [deps/Dockerfile](deps/Dockerfile)
- [deps/download_deps.py](deps/download_deps.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docker/launch_backend_service.sh](docker/launch_backend_service.sh)
- [docs/administrator/management/admin_ui/check_system_status.md](docs/administrator/management/admin_ui/check_system_status.md)
- [docs/administrator/management/admin_ui/manage_user_accounts.md](docs/administrator/management/admin_ui/manage_user_accounts.md)
- [docs/develop/acquire_ragflow_api_key.md](docs/develop/acquire_ragflow_api_key.md)
- [docs/guides/agent/ingestion_pipeline/configure_chunker_component.md](docs/guides/agent/ingestion_pipeline/configure_chunker_component.md)
- [docs/guides/agent/ingestion_pipeline/configure_indexer_component.md](docs/guides/agent/ingestion_pipeline/configure_indexer_component.md)
- [docs/guides/agent/ingestion_pipeline/configure_parser_component.md](docs/guides/agent/ingestion_pipeline/configure_parser_component.md)
- [docs/guides/agent/ingestion_pipeline/configure_transformer_component.md](docs/guides/agent/ingestion_pipeline/configure_transformer_component.md)
- [docs/guides/agent/ingestion_pipeline/connect_the_pipeline_to_a_knowledge_base.md](docs/guides/agent/ingestion_pipeline/connect_the_pipeline_to_a_knowledge_base.md)
- [docs/guides/agent/ingestion_pipeline/create_ingestion_pipeline.md](docs/guides/agent/ingestion_pipeline/create_ingestion_pipeline.md)
- [docs/guides/agent/ingestion_pipeline/understand_core_ingestion_pipeline_components.md](docs/guides/agent/ingestion_pipeline/understand_core_ingestion_pipeline_components.md)
- [docs/guides/chat/Mutimodel_comparison_and_FAQ.md](docs/guides/chat/Mutimodel_comparison_and_FAQ.md)
- [docs/guides/chat/chat_configuration.md](docs/guides/chat/chat_configuration.md)
- [docs/guides/chat/feature_overview_and_creation.md](docs/guides/chat/feature_overview_and_creation.md)
- [docs/guides/data_source/overview_and_page_management.md](docs/guides/data_source/overview_and_page_management.md)
- [docs/guides/file/file.md](docs/guides/file/file.md)
- [docs/guides/knowledge_compilation/apply_knowledge_compilation_template.md](docs/guides/knowledge_compilation/apply_knowledge_compilation_template.md)
- [docs/guides/knowledge_compilation/faq.md](docs/guides/knowledge_compilation/faq.md)
- [docs/guides/memory/connect_to_an_agent.md](docs/guides/memory/connect_to_an_agent.md)
- [docs/guides/models/deploy_local_llm.mdx](docs/guides/models/deploy_local_llm.mdx)
- [docs/guides/models/llm_api_key_setup.md](docs/guides/models/llm_api_key_setup.md)
- [docs/guides/team/team_management/join_and_leave_teams.md](docs/guides/team/team_management/join_and_leave_teams.md)
- [internal/cli/table.go](internal/cli/table.go)
- [internal/dao/database.go](internal/dao/database.go)
- [internal/dao/database_test.go](internal/dao/database_test.go)
- [internal/dao/knowledge_compile_queue_migration.go](internal/dao/knowledge_compile_queue_migration.go)
- [internal/dao/knowledge_compile_queue_migration_test.go](internal/dao/knowledge_compile_queue_migration_test.go)
- [internal/dao/migration.go](internal/dao/migration.go)
- [internal/dao/migration_integration_test.go](internal/dao/migration_integration_test.go)
- [internal/dao/migration_test.go](internal/dao/migration_test.go)
- [internal/dao/stub.go](internal/dao/stub.go)
- [internal/dao/system_settings_seed.go](internal/dao/system_settings_seed.go)
- [internal/dao/system_settings_seed_test.go](internal/dao/system_settings_seed_test.go)
- [internal/development.md](internal/development.md)
- [internal/engine/elasticsearch/client.go](internal/engine/elasticsearch/client.go)
- [internal/engine/global.go](internal/engine/global.go)
- [internal/entity/ingestion_task.go](internal/entity/ingestion_task.go)
- [internal/entity/knowledge_compile_doc.go](internal/entity/knowledge_compile_doc.go)
- [internal/handler/compilation_status_test.go](internal/handler/compilation_status_test.go)
- [internal/ingestion/service/ingestor_lifecycle_test.go](internal/ingestion/service/ingestor_lifecycle_test.go)
- [internal/permission/testsupport/stub.go](internal/permission/testsupport/stub.go)
- [internal/service/dataset/compilation_status.go](internal/service/dataset/compilation_status.go)
- [internal/service/dataset/compilation_status_test.go](internal/service/dataset/compilation_status_test.go)
- [tools/scripts/convert_deepdoc_model.py](tools/scripts/convert_deepdoc_model.py)
- [tools/scripts/download_dev_deps.py](tools/scripts/download_dev_deps.py)
- [tools/scripts/test_download_dev_deps.py](tools/scripts/test_download_dev_deps.py)

</details>



## Purpose and Scope

This section documents the operational utilities, database migration frameworks, administrative scripts, dependency management infrastructure, container entrypoints, and developer tooling provided in the RAGFlow codebase. These tools facilitate system maintenance, data transformation between storage engines, schema evolution in relational metadata databases, versioned data backfills, native dependency management via `tools/scripts/download_dev_deps.py`, build scripts (`build.sh`), database migration runners (`internal/dao/migration.go`), container orchestration (`docker/entrypoint.sh`), and CLI utilities.

---

## Dependency Management and Native Library Downloaders

RAGFlow manages native static libraries (such as `pdfium`, `pdf_oxide`, `office_oxide`, and `onnxruntime`) and runtime resources (like the `cl100k_base` BPE table and DeepDoc `.ort` weights) through dedicated download scripts and build orchestration [tools/scripts/download_dev_deps.py:12-26](), [build.sh:45-79]().

### Implementation Details

*   `tools/scripts/download_dev_deps.py`: Acts as the local-dev one-stop downloader. It inspects the target platform via `host_platform()`, fetches platform-specific static archives from release tags, and unpacks them into `~/ragflow-native-libs` [tools/scripts/download_dev_deps.py:12-14]().
*   `build.sh`: Orchestrates the compilation of the Go server binary and C++ binding components, resolving static prefixes and setting up CGO link flags for ONNX Runtime and native parsers [build.sh:45-79]().

```mermaid
graph TD
    A["Detect Target Platform"] --> B["Download Native Static Libraries"]
    B --> C["Extract and Normalize Directories"]
    C --> D["Compile Go Server with Static Link Flags"]

    E["tools/scripts/download_dev_deps.py"] --> F["tools/scripts/download_dev_deps.py"]
    F --> G["tools/scripts/download_dev_deps.py"]
    G --> H["build.sh"]

    A ==> E
    B ==> F
    C ==> G
    D ==> H
```
Sources: [tools/scripts/download_dev_deps.py:12-133](), [tools/scripts/test_download_dev_deps.py:36-64](), [build.sh:45-98]()

---

## Installation and CLI Scripts

The codebase provides installation scripts and a command-line interface entry point for deployment and administration [tools/scripts/install.sh](), [tools/scripts/install.ps1](), [cmd/ragflow-cli.go:31-86]().

*   `tools/scripts/install.sh` & `install.ps1`: Shell and PowerShell scripts that automate fetching, verifying cryptographic checksums, and installing binaries.
*   `cmd/ragflow-cli.go`: Entry point for the Go-based command line utility. It initializes arguments via `cli.ParseArgs()`, sets up logging, creates a CLI client instance, and registers signal handlers for graceful termination [cmd/ragflow-cli.go:31-72]().

```mermaid
graph TD
    A["Parse CLI Arguments"] --> B["Initialize Logger and Client"]
    B --> C["Handle Signal Interruption"]
    C --> D["Execute Single Command or Interactive Loop"]

    E["cmd/ragflow-cli.go:main"] --> F["internal/cli:ParseArgs"]
    F --> G["common.InitLogger"]
    G --> H["cli.NewCLIWithConfig"]
    H --> I["cli.RunSingleCommand"]

    A ==> E
    B ==> F
    C ==> G
    D ==> I
```
Sources: [cmd/ragflow-cli.go:31-86]()

---

## Database Migration Framework

RAGFlow includes a robust metadata migration framework managed via `gorm` in `internal/dao/database.go` and `internal/dao/migration.go`. 

### Key Functions and Schema Evolution

*   `dao.RunMigrations`: Executes manual database schema updates that cannot be handled by simple `AutoMigrate` alone [internal/dao/migration.go:37-101](). This includes migrating composite primary keys for `tenant_llm` to surrogate auto-increment IDs, correcting column typos (e.g., `process_duation` to `process_duration`), adding unique constraints on `user.email` and `ingestion_task.document_id`, widening name column widths, and dropping legacy unused model group tables [internal/dao/migration.go:38-97]().
*   `dao.newMigrationAwareDialector` and `dao.vastbaseDialector`: Custom GORM dialector wrappers that inject custom migrators (`namedIndexMigrator` and `vastbaseMigrator`) to safely handle unique index drops and prevent phantom schema alterations [internal/dao/database.go:61-170]().

```mermaid
graph TD
    A["Initialize Database Connection"] --> B["Run GORM AutoMigrate"]
    B --> C["Execute dao.RunMigrations"]
    C --> D["Migrate Tenant LLM Primary Keys"]
    C --> E["Rename Typos & Add Unique Indexes"]
    C --> F["Drop Unused Model Group Tables"]

    G["internal/dao/database.go:Open"] --> H["internal/dao/database.go:AutoMigrate"]
    H --> I["internal/dao/migration.go:RunMigrations"]
    I --> J["internal/dao/migration.go:migrateTenantLLMPrimaryKey"]
    I --> K["internal/dao/migration.go:dropModelGroupTables"]

    A ==> G
    B ==> H
    C ==> I
    D ==> J
    F ==> K
```
Sources: [internal/dao/database.go:48-170](), [internal/dao/migration.go:35-126]()

---

## Container Entrypoints and Launch Orchestration

Container deployments are governed by `docker/entrypoint.sh` and `docker/launch_backend_service.sh`, handling environment setup, template processing, and process supervision.

### Implementation Details

*   `docker/entrypoint.sh`: Parses startup flags like `--disable-api-server`, `--disable-ingestor`, `--init-superuser`, and `--init-model-provider-tables` [docker/entrypoint.sh:11-73](). It processes `service_conf.yaml.template` using environment substitution [docker/entrypoint.sh:78-97]() and invokes standalone Go migrations via `bin/ragflow_server --migrate` before booting servers under process supervisors [docker/entrypoint.sh:105-188]().
*   `docker/launch_backend_service.sh`: Manages multi-service process loops with automatic retries and signal trapping for graceful termination (`SIGINT`, `SIGTERM`) [docker/launch_backend_service.sh:74-206]().

```mermaid
graph TD
    A["Parse Entrypoint Arguments"] --> B["Substitute Environment Variables in Template"]
    B --> C["Check for One-Shot Migration Flags"]
    C --> D["Execute run_go_migrations"]
    D --> E["Spawn Backend Services with Restart Supervision"]

    F["docker/entrypoint.sh"] --> G["docker/entrypoint.sh"]
    G --> H["docker/entrypoint.sh"]
    H --> I["docker/entrypoint.sh"]
    I --> J["docker/entrypoint.sh"]

    A ==> F
    B ==> G
    C ==> H
    D ==> I
    E ==> J
```
Sources: [docker/entrypoint.sh:1-190](), [docker/launch_backend_service.sh:1-213]()

---

## Development Tools, Hooks, and Workflows

RAGFlow integrates testing, linting, and release pipelines using GitHub Actions workflows and local automation hooks [.github/workflows/sep-tests.yml:1-55]().

*   **Pre-Flight & Test Workflows**: `.github/workflows/sep-tests.yml` coordinates validation jobs, workspace ownership checks, and Lefthook integrations [.github/workflows/sep-tests.yml:42-120]().
*   **Release Automation**: Prepares release metadata, manages mutable tags like `nightly`, and builds cross-platform CLI binaries in parallel matrix jobs.

Sources: [.github/workflows/sep-tests.yml:1-120]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pt_br.md](README_pt_br.md)
- [README_ru.md](README_ru.md)
- [README_tr.md](README_tr.md)
- [README_tzh.md](README_tzh.md)
- [README_zh.md](README_zh.md)
- [conf/llm_factories.json](conf/llm_factories.json)
- [conf/model.md](conf/model.md)
- [conf/models/synap.json](conf/models/synap.json)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [internal/entity/models/factory.go](internal/entity/models/factory.go)
- [internal/entity/models/synap.go](internal/entity/models/synap.go)
- [internal/entity/models/synap_test.go](internal/entity/models/synap_test.go)
- [web/src/assets/svg/llm/synap.svg](web/src/assets/svg/llm/synap.svg)
- [web/src/components/svg-icon.tsx](web/src/components/svg-icon.tsx)
- [web/src/constants/llm.ts](web/src/constants/llm.ts)
- [web/src/locales/ar.ts](web/src/locales/ar.ts)
- [web/src/locales/bg.ts](web/src/locales/bg.ts)
- [web/src/locales/de.ts](web/src/locales/de.ts)
- [web/src/locales/en.ts](web/src/locales/en.ts)
- [web/src/locales/es.ts](web/src/locales/es.ts)
- [web/src/locales/fr.ts](web/src/locales/fr.ts)
- [web/src/locales/id.ts](web/src/locales/id.ts)
- [web/src/locales/it.ts](web/src/locales/it.ts)
- [web/src/locales/ja.ts](web/src/locales/ja.ts)
- [web/src/locales/ko.ts](web/src/locales/ko.ts)
- [web/src/locales/pt-br.ts](web/src/locales/pt-br.ts)
- [web/src/locales/ru.ts](web/src/locales/ru.ts)
- [web/src/locales/tr.ts](web/src/locales/tr.ts)
- [web/src/locales/vi.ts](web/src/locales/vi.ts)
- [web/src/locales/zh-traditional.ts](web/src/locales/zh-traditional.ts)
- [web/src/locales/zh.ts](web/src/locales/zh.ts)
- [web/src/pages/user-setting/setting-model/provider-schema/constants.ts](web/src/pages/user-setting/setting-model/provider-schema/constants.ts)

</details>



This page provides definitions and technical pointers for codebase-specific terms, jargon, abbreviations, and domain concepts used within RAGFlow. It aims to clarify the meaning of these terms and link them to their relevant Go server implementations, React frontend components, and storage layers.

## Purpose and Scope

The RAGFlow glossary serves as a comprehensive reference for onboarding engineers to understand the specific nomenclature used across the Go backend and React frontend. It bridges high-level Retrieval-Augmented Generation (RAG) concepts with their specific implementations in the `internal/` and `web/` directories.

Sources: [README.md:70-73]()

## Core Domain Terms

### RAG (Retrieval-Augmented Generation)
The core architectural pattern of the system. It involves retrieving relevant document chunks from a document engine or vector store to provide contextual grounding for a Large Language Model (LLM) to generate verified responses with citations.
Sources: [README.md:70-73]()

### Chunk
A smaller, searchable unit of a document, generated during the parsing and chunking process. Chunks are embedded and indexed in a `DocEngine` instance for similarity and hybrid retrieval.
Sources: [README.md:81-82]()

### DocEngine
An abstraction layer over various document stores and vector databases (e.g., Elasticsearch, Infinity, OpenSearch, OceanBase, SereneDB). It provides a unified Go interface for index management, chunk storage, and hybrid vector-keyword retrieval.
*   **Description:** The DocEngine interface over Elasticsearch/Infinity/OceanBase/SereneDB, index mappings, chunk schema, metadata filters, and engine selection.
*   **Configuration:** `DOC_ENGINE` environment variable configured in `docker/.env`.
Sources: [docker/.env:27-37]()

### DeepDoc
The in-process document parsing and computer vision backend responsible for advanced document understanding, including PDF layout analysis, OCR detection/recognition, and table structure recognition. It executes inference using ONNX Runtime.
*   **Description:** The in-process DeepDoc backend: ONNX .ort models, PDF layout analysis, OCR detect/recognize, table structure recognition, and inference/page concurrency budgets.
*   **Implementation:** Located under `internal/deepdoc/native` with ONNX Runtime wrappers.
Sources: [README_zh.md:107-111]()

### ORT (ONNX Runtime)
A cross-platform machine learning inference accelerator utilized by DeepDoc to execute layout analysis, OCR, and table structure recognition models efficiently inside the Go server environment.
*   **Implementation:** `internal/deepdoc/native` contains CGO bindings and runtime execution wrappers.
Sources: [README_zh.md:107-111]()

### RAPTOR
(Recursive Abstractive Processing for Tree-Organized Retrieval) A hierarchical document clustering and summarization strategy for long documents that constructs a tree of summaries to improve multi-hop retrieval and context depth.
*   **Configuration:** Managed via the `raptor` parameter in dataset configuration structures.
Sources: [sdk/python/pyproject.toml:34]()

### GraphRAG
A mechanism for extracting named entities, semantic relationships, and hierarchical structures from documents to construct a knowledge graph, enabling graph-augmented retrieval and reasoning paths.
*   **Description:** Knowledge graph extraction and node/edge enumeration for advanced dataset reasoning.
Sources: [README.md:89-91]()

### Canvas / DSL
The visual workflow system for designing AI agents and pipelines. The "Canvas" represents the React Flow graphical editor interface in the web frontend, while the "DSL" (Domain Specific Language) defines the JSON schema representing the agent's graph execution model.
*   **Implementation:** `internal/agent/dsl` handles schema validation, compilation, and execution graph decoding.
Sources: [web/src/locales/en.ts:132-132]()

### ModelDriver / ModelSolver
`ModelDriver` is an interface that abstracts distinct LLM, embedding, rerank, ASR, TTS, and OCR providers, enabling uniform client calls. `ModelSolver` resolves runtime model references (e.g., `model@instance@provider`) to concrete driver instances.
*   **`ModelDriver` Interface:** Defined in `internal/entity/models/base_model.go`.
*   **`ModelSolver` Implementation:** Located in `internal/service/models/model_call_service.go`.
Sources: [web/src/locales/en.ts:1-20]()

### MCP (Model Context Protocol)
A standardized protocol for tool calling, resource sharing, and function execution, allowing LLMs and agentic loops to interact securely with external tools, APIs, and servers.
*   **Implementation:** Client and server architectures implemented in `internal/mcp` and utility helpers.
*   **Frontend Localization:** Defined under the `mcp` translation keys.
Sources: [web/src/locales/en.ts:85-93]()

### Harness
The execution framework that orchestrates agentic workflows, multi-step reasoning loops, memory injection, tool calls, and event logging.
*   **Implementation:** `internal/harness` provides the Pregel BSP graph engine, AgentCore abstractions, ReAct execution middleware, and replay capabilities.
Sources: [README.md:70-73]()

### Ingestor
A dedicated operational mode of the Go server responsible for consuming document ingestion tasks, executing parser and chunker pipelines, generating embeddings, and writing indices to the document store.
*   **Execution Mode:** Started via the `cmd/ragflow_server.go` entrypoint with the `--ingestor` flag.
Sources: [README.md:135-143]()

### Syncer
A specialized operational mode of the Go server that handles scheduled and incremental data synchronization from external data sources (e.g., Confluence, Jira, Google Drive, S3, WebDAV) into RAGFlow datasets.
*   **Execution Mode:** Started via `cmd/ragflow_server.go` using the `--syncer` flag.
*   **Registry:** Connector registry housed in `internal/syncer/connector`.
Sources: [README.md:135-143]()

### Skill Space
A modular subsystem for organizing, validating, and searching reusable skills and skill packages (containing `SKILL.md` frontmatter) used by user workflows and agents.
*   **Frontend Localization:** `skills` object in translation stores.
*   **Validation Rules:** Validated in file system cli utilities and frontend schema checks.
Sources: [web/src/locales/en.ts:142-187]()

### Compilation Template
Predefined configuration templates utilized by the knowledge compilation subsystem to transform unstructured document content into structured knowledge artifacts such as wikis, mind maps, trees, and timelines.
*   **Description:** Used to compile dataset artifacts for enhanced knowledge organization and reuse.
Sources: [README.md:117-122]()

### Tenant
The top-level organizational entity for multi-tenancy isolation. All users, datasets, documents, chat histories, agent definitions, and model instances are scoped to a specific `tenant_id`.
*   **Data Models:** Backed by tenant configuration and mapping tables in `internal/dao`.
Sources: [web/src/locales/en.ts:1-20]()

### Kvrocks
A fast, distributed key-value database compatible with the Redis protocol, utilized by RAGFlow to store runtime caches, task checkpoints, and ephemeral state.
*   **Description:** Serves as the high-performance backing store for cache management and execution checkpoints.
Sources: [docs/quickstart.mdx:20-25]()

### JetStream
The persistent messaging and streaming engine built into NATS, used by RAGFlow for robust task distribution, asynchronous queueing, and reliable ingestor worker coordination.
*   **Description:** Replaced legacy Redis streams as the core message distribution queue in RAGFlow 1.0.
Sources: [docs/quickstart.mdx:20-25]()

### Beta Token
A scoped authentication credential used alongside JWT and API keys to grant restricted access to beta features and endpoints.
*   **Middleware:** Validated via `AuthMiddleware` and `BetaAuthMiddleware`.
Sources: [docs/quickstart.mdx:20-25]()

### parser_id
An identifier string used in the RAGFlow Go backend configuration to specify the active document parsing strategy for a dataset (e.g., `general`, `naive`, `qa`, `table`), replacing legacy Python configuration keys.
*   **API Reference:** Dataset creation and update endpoints accept `parser_id`.
*   **Python SDK:** Parameter exposed in `RAGFlow.create_dataset`.
Sources: [sdk/python/pyproject.toml:34]()

### Pipeline
The sequential execution graph governing document processing from initial file storage upload through parsing, chunking, content enhancement, embedding generation, and final indexing.
*   **Implementation:** Managed by `internal/ingestion/pipeline/pipeline_executor.go` and the ingestion service layer.
Sources: [docs/quickstart.mdx:10-15]()

Sources: [README.md:70-122](), [docker/.env:27-37](), [sdk/python/pyproject.toml:34](), [web/src/locales/en.ts:85-187]()

## System Space Mapping

### Natural Language to Code Entity Mapping
This diagram bridges user-facing concepts from the UI and documentation with their corresponding backend service implementations and database access DAO layers.

**Concept Mapping Diagram**
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UI_Dataset["Dataset"]
        UI_Chat["Chat"]
        UI_Agent["Agent/Flow"]
        UI_File["File"]
        UI_LLM["LLM/Model"]
        UI_Tenant["Tenant"]
        UI_Skills["Skills"]
    end

    subgraph CodeEntitySpace
        Dataset_Svc["internal/service/dataset.go"]
        Chat_Svc["internal/service/chat.go"]
        Agent_Svc["internal/service/agent.go"]
        File_Svc["internal/service/file.go"]
        Model_Svc["internal/service/models/model_call_service.go"]
        Tenant_Svc["internal/service/tenant.go"]
        SkillSpace_Svc["internal/service/skill_space.go"]

        DB_Dataset["internal/dao/dataset.go"]
        DB_Chat["internal/dao/chat.go"]
        DB_Agent["internal/dao/agent.go"]
        DB_File["internal/dao/file.go"]
        DB_LLM["internal/dao/llm.go"]
        DB_Tenant["internal/dao/tenant.go"]
        DB_SkillSpace["internal/dao/skill_space.go"]
    end

    UI_Dataset --> Dataset_Svc
    Dataset_Svc --> DB_Dataset

    UI_Chat --> Chat_Svc
    Chat_Svc --> DB_Chat

    UI_Agent --> Agent_Svc
    Agent_Svc --> DB_Agent

    UI_File --> File_Svc
    File_Svc --> DB_File

    UI_LLM --> Model_Svc
    Model_Svc --> DB_LLM

    UI_Tenant --> Tenant_Svc
    Tenant_Svc --> DB_Tenant

    UI_Skills --> SkillSpace_Svc
    SkillSpace_Svc --> DB_SkillSpace
```
Sources: [web/src/locales/en.ts:123-140](), [README.md:70-73]()

### Ingestion Pipeline Data Flow
This diagram illustrates the architectural execution flow during document ingestion, mapping user uploads through NATS JetStream task dispatch to worker chunking and document engine indexing.

**Ingestion Pipeline Data Flow**
```mermaid
graph TD
    A["UserUploadDocument"] --> B["APIServerUploadEndpoint"];
    B --> C["FileServiceStoreObjectStorage"];
    C --> D["IngestionServiceCreateTask"];
    D --> E["NATSJetStreamTaskQueue"];
    E --> F["IngestorWorkerConsumeTask"];
    F --> G["ParserComponentParse"];
    G --> H["ChunkerComponentCreateChunks"];
    H --> I["EmbeddingComponentGenerateEmbeddings"];
    I --> J["DocEngineIndexChunks"];
    J --> K["IngestionServiceUpdateStatus"];
    K --> L["UIStateNotification"];

    subgraph GoBackend
        B; C; D; F; G; H; I; J; K;
    end
```
Sources: [docs/quickstart.mdx:10-15](), [README.md:135-143]()

## Technical Abbreviations

| Abbreviation | Full Name | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **DSL** | Domain Specific Language | JSON representation of agent workflow graphs. | `internal/agent/dsl` |
| **MCP** | Model Context Protocol | Protocol for connecting LLMs to external tools and data. | `internal/mcp` |
| **ORT** | ONNX Runtime | Cross-platform ML model accelerator used by DeepDoc. | `internal/deepdoc/native` |
| **RAPTOR** | Recursive Abstractive Processing for Tree-Organized Retrieval | Tree-organized hierarchical summarization for long texts. | `sdk/python/pyproject.toml:121-130` |
| **OCR** | Optical Character Recognition | Text extraction from scanned document images and PDFs. | `internal/deepdoc/native` |
| **ReAct** | Reasoning and Acting | Multi-step agent reasoning loop combining thought and action. | `internal/harness` |
| **TTS** | Text To Speech | Audio generation model integration service. | `internal/service/models/model_call_service.go` |
| **ASR** | Automatic Speech Recognition | Speech-to-text transcription model integration service. | `internal/service/models/model_call_service.go` |
| **DLA** | Document Layout Analysis | Structural layout detection for headers, tables, and blocks. | `internal/deepdoc/native` |

Sources: [sdk/python/pyproject.toml:34](), [web/src/locales/en.ts:85-93]()