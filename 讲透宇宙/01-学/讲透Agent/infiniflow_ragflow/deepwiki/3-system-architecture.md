<!-- source: DeepWiki mcp.deepwiki.com · repo infiniflow/ragflow · page 3 System Architecture · fetched 2026-11-13 -->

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

