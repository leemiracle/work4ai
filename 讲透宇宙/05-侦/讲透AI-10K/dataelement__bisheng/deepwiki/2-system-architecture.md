<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose-office.yml](docker/docker-compose-office.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [src/backend/bisheng/__init__.py](src/backend/bisheng/__init__.py)
- [src/backend/pyproject.toml](src/backend/pyproject.toml)
- [src/backend/test/security/test_pymupdf_version.py](src/backend/test/security/test_pymupdf_version.py)
- [src/backend/uv.lock](src/backend/uv.lock)
- [src/frontend/client/package.json](src/frontend/client/package.json)
- [src/frontend/client/src/routes/RouteErrorBoundary.tsx](src/frontend/client/src/routes/RouteErrorBoundary.tsx)
- [src/frontend/packages/ui/package.json](src/frontend/packages/ui/package.json)
- [src/frontend/packages/ui/src/components/ErrorPage/ErrorPage.tsx](src/frontend/packages/ui/src/components/ErrorPage/ErrorPage.tsx)
- [src/frontend/packages/ui/src/components/ErrorPage/diagnostics.ts](src/frontend/packages/ui/src/components/ErrorPage/diagnostics.ts)
- [src/frontend/packages/ui/src/components/ErrorPage/index.ts](src/frontend/packages/ui/src/components/ErrorPage/index.ts)
- [src/frontend/platform/package.json](src/frontend/platform/package.json)
- [src/frontend/pnpm-lock.yaml](src/frontend/pnpm-lock.yaml)
- [src/frontend/pnpm-workspace.yaml](src/frontend/pnpm-workspace.yaml)
- [update.sh](update.sh)

</details>



## Purpose and Scope

This document provides a high-level overview of the Bisheng platform's system architecture, describing the three-tier structure, major components, and how they interact. Bisheng is a comprehensive AI application development platform supporting knowledge management, assistants, workflows, and chat capabilities.

For detailed information about specific subsystems:
- Frontend application structure: see [Frontend Architecture](#2.1)
- Backend service patterns: see [Backend Services](#2.2)  
- Storage layer details: see [Data Storage Layer](#2.3)
- Individual service implementations: see [Core Services](#3)

---

## Three-Tier Architecture Overview

Bisheng follows a classic three-tier architecture separating presentation, business logic, and data persistence layers. The system is containerized using Docker Compose and designed for scalability and modularity.

### High-Level System Diagram

```mermaid
graph TB
    subgraph "Presentation Tier"
        WEB["Web UI (React/TypeScript)<br/>Port 3001<br/>bisheng-frontend container"]
    end
    
    subgraph "Application Tier"
        FASTAPI["FastAPI Backend<br/>Port 7860<br/>bisheng-backend container"]
        WORKER["Celery Workers<br/>bisheng-backend-worker container"]
        LINSIGHT_WORKER["Linsight Workers<br/>Multi-process Execution"]
    end
    
    subgraph "Business Logic Layer"
        KNOWLEDGE["KnowledgeService<br/>bisheng/api/services/knowledge.py"]
        ASSISTANT["AssistantService<br/>bisheng/api/services/assistant.py"]
        WORKFLOW["WorkFlowService<br/>bisheng/api/services/workflow.py"]
        CHAT["ChatManager<br/>bisheng/chat/manager.py"]
        FLOW["FlowService<br/>bisheng/api/services/flow.py"]
        OPENFGA_SVC["OpenFGA Service<br/>bisheng-openfga container"]
    end
    
    subgraph "Data Tier"
        MYSQL["MySQL<br/>Port 3306<br/>bisheng-mysql container"]
        REDIS["Redis<br/>Port 6379<br/>bisheng-redis container"]
        MILVUS["Milvus<br/>Port 19530<br/>bisheng-milvus-standalone"]
        ES["Elasticsearch<br/>Port 9200<br/>bisheng-es container"]
        MINIO["MinIO<br/>Port 9000<br/>bisheng-milvus-minio"]
        ETCD["ETCD<br/>bisheng-milvus-etcd"]
    end
    
    WEB --> FASTAPI
    FASTAPI --> KNOWLEDGE
    FASTAPI --> ASSISTANT
    FASTAPI --> WORKFLOW
    FASTAPI --> CHAT
    FASTAPI --> FLOW
    FASTAPI --> OPENFGA_SVC
    
    KNOWLEDGE --> WORKER
    KNOWLEDGE --> MYSQL
    KNOWLEDGE --> MILVUS
    KNOWLEDGE --> ES
    KNOWLEDGE --> MINIO
    
    ASSISTANT --> MYSQL
    WORKFLOW --> MYSQL
    FLOW --> MYSQL
    CHAT --> MYSQL
    
    WORKER --> REDIS
    LINSIGHT_WORKER --> REDIS
    
    MILVUS --> ETCD
    MILVUS --> MINIO
    OPENFGA_SVC --> MYSQL
```

**Sources:** [docker/docker-compose.yml:1-250]()

---

## Component Responsibilities

### Frontend Layer

The frontend is a single-page application built with React and TypeScript, served via Nginx on port 3001. It communicates with the backend exclusively through REST APIs and WebSocket connections. Bisheng features two distinct frontend applications: `bishengchat` (client) and `bisheng` (platform), which share common UI components from the `@bisheng/ui` package.

| Component | Technology | Responsibility |
|-----------|-----------|----------------|
| `bishengchat` (Client) | React 18, TypeScript | User-facing application for chat, knowledge spaces, and Linsight workbench. |
| `bisheng` (Platform) | React 18, TypeScript | Administrative interface for platform management, configuration, and analytics. |
| `@bisheng/ui` | React, TypeScript | Shared UI component library, design tokens, and utility functions. |
| State Management | React Context/Hooks, Zustand, Recoil | Application state and data flow. |
| API Client | Axios, WebSocket | Backend communication layer. |
| Routing | React Router | Client-side navigation. |

**Sources:** [docker/docker-compose.yml:160-173](), [src/frontend/client/package.json:1-186](), [src/frontend/platform/package.json:1-145](), [src/frontend/pnpm-workspace.yaml:1-35](), [src/frontend/packages/ui/package.json:1-45]()

---

### Backend Services Layer

The backend is built on FastAPI and provides both REST and WebSocket endpoints. The main application runs on port 7860 inside the `bisheng-backend` container. It integrates with various external services and databases.

### API Router Structure

```mermaid
graph LR
    FASTAPI["FastAPI App<br/>bisheng/main.py"]
    
    FASTAPI --> FLOWS["flows router<br/>/api/v1/flows"]
    FASTAPI --> ASSISTANT["assistant router<br/>/api/v1/assistant"]
    FASTAPI --> WORKFLOW["workflow router<br/>/api/v1/workflow"]
    FASTAPI --> KNOWLEDGE["knowledge router<br/>/api/v1/knowledge"]
    FASTAPI --> CHAT["chat endpoint<br/>WebSocket /chat"]
    FASTAPI --> PERMISSION["permission router<br/>/api/v1/permission"]
    
    FLOWS --> FlowService["FlowService<br/>bisheng/api/services/flow.py"]
    ASSISTANT --> AssistantService["AssistantService<br/>bisheng/api/services/assistant.py"]
    WORKFLOW --> WorkFlowService["WorkFlowService<br/>bisheng/api/services/workflow.py"]
    KNOWLEDGE --> KnowledgeService["KnowledgeService<br/>bisheng/api/services/knowledge.py"]
    CHAT --> ChatManager["ChatManager<br/>bisheng/chat/manager.py"]
    PERMISSION --> OpenFGAManager["OpenFGAManager<br/>bisheng/permission/openfga_manager.py"]
```

**Sources:** [src/backend/pyproject.toml:26](), [docker/docker-compose.yml:88]()

### Core Service Classes

| Service Class | File Path | Primary Responsibility |
|--------------|-----------|----------------------|
| `KnowledgeService` | `bisheng/api/services/knowledge.py` | Knowledge base CRUD, file processing orchestration |
| `AssistantService` | `bisheng/api/services/assistant.py` | AI assistant lifecycle management |
| `WorkFlowService` | `bisheng/api/services/workflow.py` | Workflow execution and node management |
| `FlowService` | `bisheng/api/services/flow.py` | Flow/skill version control and comparison |
| `ChatManager` | `bisheng/chat/manager.py` | WebSocket connection pool management |
| `OpenFGAManager` | `bisheng/permission/openfga_manager.py` | Manages interactions with the OpenFGA authorization service. |

**Sources:** [src/backend/pyproject.toml:26]()

---

## Data Storage Layer

Bisheng employs a polyglot persistence strategy with several different storage systems, each optimized for specific data types and access patterns. This includes relational databases, key-value stores, vector databases, full-text search engines, and object storage.

### Storage Systems Architecture

```mermaid
graph TB
    subgraph "Relational Data"
        MYSQL["MySQL 8.0<br/>Container: bisheng-mysql<br/>Port: 3306"]
        DAMENG["Dameng (via dmPython/dmAsync)<br/>SQLAlchemy dialect"]
    end
    
    subgraph "Key-Value Cache & Queue"
        REDIS["Redis 7.0.4<br/>Container: bisheng-redis<br/>Port: 6379"]
    end
    
    subgraph "Vector Search"
        MILVUS["Milvus 2.5.10<br/>Container: bisheng-milvus-standalone<br/>Port: 19530"]
    end
    
    subgraph "Full-Text Search"
        ES["Elasticsearch 8.12.0<br/>Container: bisheng-es<br/>Port: 9200"]
    end
    
    subgraph "Object Storage"
        MINIO["MinIO RELEASE.2023-03-20T20-16-18Z<br/>Container: bisheng-milvus-minio<br/>Port: 9000"]
    end
    
    subgraph "Coordination & Authorization"
        ETCD["ETCD v3.5.5<br/>Container: bisheng-milvus-etcd"]
        OPENFGA["OpenFGA v1.15.2-dm<br/>Container: bisheng-openfga<br/>Ports: 8080, 8081, 2112"]
    end
    
    MYSQL --> |"User, Flow, Assistant,<br/>KnowledgeFile, Message,<br/>OpenFGA Store"| APP["Application Services"]
    DAMENG --> |"Alternative Relational DB"| APP
    REDIS --> |"Session cache,<br/>Celery queue,<br/>Preview cache"| APP
    MILVUS --> |"Vector embeddings,<br/>Semantic search"| APP
    ES --> |"Keyword search,<br/>Hybrid retrieval"| APP
    MINIO --> |"Documents, images,<br/>Model files"| APP
    OPENFGA --> |"Relationship-Based Access Control"| APP
    
    MILVUS --> ETCD
    MILVUS --> MINIO
    OPENFGA --> MYSQL
```

**Sources:** [docker/docker-compose.yml:1-250](), [src/backend/pyproject.toml:65-78]()

### Data Model Layer

The system uses SQLModel for ORM, providing both synchronous and asynchronous database access patterns. OpenFGA is used for fine-grained authorization.

```mermaid
graph LR
    subgraph "Domain Models"
        Flow["Flow<br/>bisheng/database/models/flow.py"]
        Assistant["Assistant<br/>bisheng/database/models/assistant.py"]
        Knowledge["Knowledge<br/>bisheng/knowledge/domain/models/knowledge.py"]
        KnowledgeFile["KnowledgeFile<br/>bisheng/knowledge/domain/models/knowledge_file.py"]
        Message["Message<br/>bisheng/database/models/message.py"]
    end
    
    subgraph "DAO Layer"
        FlowDao["FlowDao<br/>flow.py:109-425"]
        AssistantDao["AssistantDao<br/>assistant.py:65-270"]
        KnowledgeDao["KnowledgeDao"]
        KnowledgeFileDao["KnowledgeFileDao"]
    end
    
    subgraph "Database Session"
        SyncSession["get_sync_db_session()"]
        AsyncSession["get_async_db_session()"]
    end

    subgraph "Authorization"
        OpenFGAClient["OpenFGAClient<br/>bisheng/permission/openfga_manager.py"]
    end
    
    Flow --> FlowDao
    Assistant --> AssistantDao
    Knowledge --> KnowledgeDao
    KnowledgeFile --> KnowledgeFileDao
    
    FlowDao --> SyncSession
    FlowDao --> AsyncSession
    AssistantDao --> SyncSession
    AssistantDao --> AsyncSession
    
    APP --> OpenFGAClient
    OpenFGAClient --> OPENFGA
```

**Sources:** [src/backend/pyproject.toml:87](), [docker/docker-compose.yml:23-65]()

### Storage Responsibilities

| Storage System | Data Types | Access Pattern | Primary Use Cases |
|---------------|------------|----------------|------------------|
| MySQL / Dameng | Structured relational data | ACID transactions | Users, flows, assistants, knowledge metadata, chat messages, OpenFGA store |
| Redis | Key-value ephemeral data | Fast in-memory access | Session caching, Celery task queue, file preview cache |
| Milvus | Vector embeddings | Approximate nearest neighbor | Semantic search on knowledge chunks |
| Elasticsearch | Text documents with metadata | Full-text search + filters | Keyword search, hybrid retrieval with Milvus |
| MinIO | Binary objects | S3-compatible API | Original files, generated PDFs, images, model artifacts |
| ETCD | Distributed configuration | Consensus-based KV store | Milvus cluster coordination |
| OpenFGA | Relationship tuples | ReBAC authorization checks | Fine-grained access control for resources |

**Sources:** [docker/docker-compose.yml:1-250](), [src/backend/pyproject.toml:65-78]()

---

## Worker Process Architecture

Bisheng uses asynchronous task processing for long-running operations to avoid blocking the API server. Celery workers handle tasks such as document parsing, embedding generation, and knowledge base rebuilding.

### Worker System Diagram

```mermaid
graph TB
    subgraph "Task Sources"
        API["FastAPI API<br/>bisheng-backend container"]
    end
    
    subgraph "Task Queue"
        REDIS_QUEUE["Redis Broker<br/>Port 6379<br/>Celery backend"]
    end
    
    subgraph "Worker Processes"
        CELERY["Celery Workers<br/>bisheng-backend-worker<br/>bisheng/worker/"]
        FILE_WORKER["file_worker.py<br/>parse_knowledge_file_celery"]
        REBUILD["rebuild_knowledge_worker.py<br/>rebuild_knowledge_celery"]
        QA["qa.py<br/>insert_qa_celery"]
    end
    
    subgraph "Task Execution"
        PROCESS["process_file_task()<br/>knowledge_imp.py"]
        ADD_EMBEDDING["addEmbedding()<br/>knowledge_imp.py"]
        READ_CHUNK["read_chunk_text()<br/>knowledge_imp.py"]
    end
    
    API -->|"delay()"| REDIS_QUEUE
    REDIS_QUEUE --> CELERY
    CELERY --> FILE_WORKER
    CELERY --> REBUILD
    CELERY --> QA
    
    FILE_WORKER --> PROCESS
    PROCESS --> ADD_EMBEDDING
    ADD_EMBEDDING --> READ_CHUNK
```

**Sources:** [docker/docker-compose.yml:127-159](), [src/backend/pyproject.toml:18]()

### Worker Task Types

| Worker Module | Task Function | Trigger | Purpose |
|--------------|---------------|---------|---------|
| `file_worker.py` | `parse_knowledge_file_celery` | File upload | Parse document, extract text, generate embeddings, store in Milvus/ES |
| `file_worker.py` | `retry_knowledge_file_celery` | Manual retry | Retry failed file processing |
| `file_worker.py` | `file_copy_celery` | Knowledge base copy | Copy files and vectors between knowledge bases |
| `rebuild_knowledge_worker.py` | `rebuild_knowledge_celery` | Embedding model change | Re-embed all chunks with new model |
| `qa.py` | `insert_qa_celery` | QA pair creation | Insert Q&A pair into vector stores |

**Sources:** [src/backend/pyproject.toml:18]()

---

## Configuration Management

The system uses a layered configuration approach with environment variables, YAML files, and database-stored settings.

### Configuration Sources

```mermaid
graph TB
    ENV["Environment Variables<br/>docker-compose.yml"]
    CONFIG_YAML["config.yaml<br/>Deployment configuration"]
    INITDB["initdb_config.yaml<br/>Database-stored settings"]
    
    ENV --> |"Override"| APP["Application Runtime<br/>bisheng/common/services/config_service.py"]
    CONFIG_YAML --> APP
    INITDB --> |"Loaded at startup"| DB["MySQL config_system table"]
    DB --> APP
    
    APP --> COMPONENTS["Service Components"]
```

**Sources:** [docker/docker-compose.yml:91-104]()

### Key Configuration Categories

| Configuration Type | Storage Location | Scope | Examples |
|-------------------|------------------|-------|----------|
| Infrastructure | `docker-compose.yml` env vars | Container orchestration | Database URLs, ports, service endpoints |
| Deployment | `config.yaml` | Application runtime | Vector store connections, logging, storage paths |
| Feature flags | `initdb_config.yaml` → MySQL | Dynamic application settings | LLM models, knowledge base settings, UI configurations |

**Sources:** [docker/docker-compose.yml:1-250]()

---

## Version Information

The system maintains version consistency across multiple components. The current version is `3.0.0-beta6`.

| Component | Version | Location |
|-----------|---------|----------|
| Backend | `3.0.0-beta6` | [src/backend/bisheng/__init__.py:7]() |
| Python Package | `3.0.0-beta6` | [src/backend/pyproject.toml:3]() |
| Docker Images | `v3.0.0-beta6` | [docker/docker-compose.yml:87](), [docker/docker-compose.yml:129](), [docker/docker-compose.yml:162]() |
| Frontend Client | `3.0.0-beta6` | [src/frontend/client/package.json:2]() |
| Frontend Platform | `3.0.0-beta6` | [src/frontend/platform/package.json:2]() |

Version updates are automated via the `update.sh` script which modifies all version references consistently.

**Sources:** [src/backend/bisheng/__init__.py:7](), [src/backend/pyproject.toml:3](), [docker/docker-compose.yml:87](), [docker/docker-compose.yml:129](), [docker/docker-compose.yml:162](), [src/frontend/client/package.json:2](), [src/frontend/platform/package.json:2](), [update.sh:1-14]()

---

## Deployment Architecture

### Container Orchestration

The system uses Docker Compose to manage core services and optional services.

**Core Services:**
1. `bisheng-mysql` - Relational database
2. `bisheng-redis` - Cache and queue
3. `bisheng-openfga-migrate` - OpenFGA database migration
4. `bisheng-openfga` - OpenFGA authorization service
5. `bisheng-backend` - FastAPI application server
6. `bisheng-backend-worker` - Celery async workers
7. `bisheng-frontend` - Nginx + React SPA
8. `bisheng-es` - Elasticsearch search engine
9. `bisheng-milvus-etcd` - Milvus coordination service
10. `bisheng-milvus-minio` - Milvus object storage
11. `bisheng-milvus-standalone` - Milvus vector database

**Optional Services (separate compose files):**
- `bisheng-unstructured` - Advanced document processing ([docker/docker-compose-office.yml:2-14]())
- `bisheng-ft-server` - Fine-tuning service
- `bisheng-office` - OnlyOffice document editing

### Health Checks and Dependencies

All services implement health checks to ensure proper startup order:

```mermaid
graph TD
    MYSQL["MySQL<br/>Health: mysql client test"]
    REDIS["Redis<br/>Health: redis-cli ping"]
    OPENFGA_MIGRATE["OpenFGA Migrate<br/>Depends on: MySQL"]
    OPENFGA["OpenFGA<br/>Depends on: OpenFGA Migrate"]
    ETCD["ETCD<br/>Health: etcdctl endpoint health"]
    MINIO["MinIO<br/>Health: curl /minio/health/live"]
    
    MILVUS["Milvus<br/>Health: curl /healthz<br/>Depends on: ETCD, MinIO"]
    BACKEND["Backend<br/>Health: curl /health<br/>Depends on: MySQL, Redis, OpenFGA"]
    WORKER["Worker<br/>Depends on: MySQL, Redis, OpenFGA"]
    FRONTEND["Frontend<br/>Depends on: Backend"]
    
    MYSQL --> OPENFGA_MIGRATE
    OPENFGA_MIGRATE --> OPENFGA
    ETCD --> MILVUS
    MINIO --> MILVUS
    MYSQL --> BACKEND
    REDIS --> BACKEND
    OPENFGA --> BACKEND
    MYSQL --> WORKER
    REDIS --> WORKER
    OPENFGA --> WORKER
    BACKEND --> FRONTEND
```

**Sources:** [docker/docker-compose.yml:15-20](), [docker/docker-compose.yml:31-33](), [docker/docker-compose.yml:60-62](), [docker/docker-compose.yml:78-82](), [docker/docker-compose.yml:112-117](), [docker/docker-compose.yml:150-154](), [docker/docker-compose.yml:170-174](), [docker/docker-compose.yml:189-194]()

---

## Inter-Service Communication Patterns

### Synchronous Communication

REST API calls between frontend and backend use standard HTTP/HTTPS on port 7860. All API routes are versioned under `/api/v1/` or `/api/v2/`.

### Asynchronous Communication  

1. **WebSocket** - Real-time bidirectional communication for chat and workflow execution
2. **Celery Tasks** - Async job execution via Redis broker
3. **Event Streaming** - Server-sent events (SSE) for streaming responses

### Internal Service URLs

Within the Docker network, services reference each other by container names:
- Backend to MySQL: `mysql:3306`
- Backend to Redis: `redis:6379`  
- Backend to Milvus: `milvus:19530`
- Backend to Elasticsearch: `elasticsearch:9200`
- Backend to MinIO: `minio:9000`
- Backend to OpenFGA: `openfga:8080`

**Sources:** [docker/docker-compose.yml:29](), [docker/docker-compose.yml:41](), [docker/docker-compose.yml:93-104]()

---

