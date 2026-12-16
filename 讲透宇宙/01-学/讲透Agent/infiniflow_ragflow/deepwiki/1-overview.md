<!-- source: DeepWiki mcp.deepwiki.com · repo infiniflow/ragflow · page 1 Overview · fetched 2026-11-13 -->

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

