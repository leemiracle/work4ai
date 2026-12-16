<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.dev.md](README.dev.md)
- [api/AGENTS.md](api/AGENTS.md)
- [docs/7-DEVELOPMENT/api-reference.md](docs/7-DEVELOPMENT/api-reference.md)
- [docs/7-DEVELOPMENT/architecture.md](docs/7-DEVELOPMENT/architecture.md)
- [docs/7-DEVELOPMENT/change-playbooks.md](docs/7-DEVELOPMENT/change-playbooks.md)
- [docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md](docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md)
- [open_notebook/database/migrate.py](open_notebook/database/migrate.py)
- [open_notebook/database/repository.py](open_notebook/database/repository.py)
- [open_notebook/domain/base.py](open_notebook/domain/base.py)
- [open_notebook/domain/notebook.py](open_notebook/domain/notebook.py)
- [tests/test_domain.py](tests/test_domain.py)
- [tests/test_repository_insert.py](tests/test_repository_insert.py)
- [tests/test_search_api.py](tests/test_search_api.py)

</details>



This document provides a comprehensive overview of Open Notebook's internal architecture, focusing on the structural organization of code components, data flow patterns, and the interaction between major subsystems. It establishes the foundational concepts needed to understand the codebase organization.

**Scope**: This page covers the high-level architectural patterns and component organization. For specific implementation details, see:
- Three-tier communication patterns: [Three-Tier Architecture Overview](#3.1)
- Domain model implementation: [Domain Model Layer](#3.2) and [Core Domain Entities](#3.3)
- Database operations: [Database Layer](#3.4)
- Async job processing: [Background Worker System](#3.5)
- Exception Handling patterns: [Exception Handling](#3.6)
- Security and credential encryption: [Security & Credential Encryption](#3.7)

Sources: [docs/7-DEVELOPMENT/architecture.md:1-35](), [api/main.py:1-22]()

---

## 3.1. Three-Tier Architecture Overview

Open Notebook implements a **three-tier architecture** separating presentation, business logic, and data persistence into distinct layers. This separation enables independent scaling, technology choices per layer, and clear separation of concerns across the Next.js frontend [frontend/], FastAPI backend [api/], and SurrealDB data tier.

```mermaid
graph TB
    subgraph "Presentation Tier"
        NextJS["Next.js Application<br/>frontend/"]
        ReactComponents["React Components<br/>frontend/src/components/"]
        StateManagement["Zustand Stores<br/>frontend/src/store/"]
        APIClient["API Client<br/>frontend/src/lib/api/"]
    end
    
    subgraph "Application Tier"
        FastAPI["FastAPI Application<br/>api/main.py"]
        APIRouters["API Routers<br/>api/routers/"]
        ServiceLayer["Service Layer<br/>api/*_service.py"]
        DomainModels["Domain Models<br/>open_notebook/domain/"]
        LangGraphWorkflows["LangGraph Workflows<br/>open_notebook/graphs/"]
        BackgroundWorker["Background Worker<br/>open_notebook/commands/"]
    end
    
    subgraph "Data Tier"
        SurrealDB["SurrealDB Instance<br/>Port 8000"]
        Repository["Repository Layer<br/>open_notebook/database/repository.py"]
        Migrations["Migration Manager<br/>open_notebook/database/async_migrate.py"]
    end
    
    NextJS -->|"HTTP REST (port 5055)"| FastAPI
    StateManagement --> APIClient
    APIClient -->|"Axios requests"| FastAPI
    
    FastAPI --> APIRouters
    APIRouters --> ServiceLayer
    ServiceLayer --> DomainModels
    ServiceLayer --> LangGraphWorkflows
    
    DomainModels --> Repository
    BackgroundWorker --> Repository
    Repository -->|"WebSocket RPC"| SurrealDB
    Migrations -->|"Schema updates"| SurrealDB
```

Sources: [api/main.py:1-22](), [docker-compose.yml:1-43](), [docs/7-DEVELOPMENT/architecture.md:14-26]()

For detailed documentation on how these layers communicate, proxy requests, and handle network boundaries, see [Three-Tier Architecture Overview](#3.1).

---

## 3.2. Domain Model Layer

The domain model layer provides an object-oriented abstraction over database records, implementing the `ObjectModel` base class [open_notebook/domain/base.py:32-37]() and `RecordModel` singleton patterns [tests/test_domain.py:37-61](). Pydantic is used extensively for schema validation, type safety, and runtime data integrity checks during model creation and serialization.

```mermaid
graph TB
    subgraph "Code Entity Space"
        BaseModel["ObjectModel<br/>open_notebook/domain/base.py"]
        RecordModel["RecordModel<br/>open_notebook/domain/base.py"]
        Notebook["Notebook<br/>open_notebook/domain/notebook.py"]
        Source["Source<br/>open_notebook/domain/notebook.py"]
        Note["Note<br/>open_notebook/domain/notebook.py"]
    end
    
    subgraph "Repository Integration"
    RepoCreate["repo_create()<br/>open_notebook/database/repository.py"]
    RepoQuery["repo_query()<br/>open_notebook/database/repository.py"]
    end
    
    Notebook -- "inherits" --> BaseModel
    Source -- "inherits" --> BaseModel
    Note -- "inherits" --> BaseModel
    BaseModel -->|"calls"| RepoCreate
    BaseModel -->|"calls"| RepoQuery
```

Sources: [open_notebook/domain/base.py:32-37](), [open_notebook/domain/notebook.py:20-26](), [open_notebook/database/repository.py:103-142]()

For a deep dive into the base classes, record lifecycle management, and validation rules, see [Domain Model Layer](#3.2).

---

## 3.3. Core Domain Entities

Core domain entities model the primary concepts in Open Notebook: `Notebook`, `Source`, `Note`, `ChatSession`, and `SourceInsight`. These entities manage relationships via graph edges rather than traditional foreign keys, supporting flexible many-to-many associations such as sources belonging to multiple notebooks.

```mermaid
graph LR
    subgraph "Core Domain Entities"
        NotebookEntity["Notebook<br/>open_notebook/domain/notebook.py"]
        SourceEntity["Source<br/>open_notebook/domain/notebook.py"]
        NoteEntity["Note<br/>open_notebook/domain/notebook.py"]
        ChatSessionEntity["ChatSession<br/>open_notebook/domain/notebook.py"]
        InsightEntity["SourceInsight<br/>open_notebook/domain/notebook.py"]
    end
    
    subgraph "Graph Edges"
        Reference["reference (Source -> Notebook)"]
        Artifact["artifact (Note -> Notebook)"]
        RefersTo["refers_to (ChatSession -> Notebook/Source)"]
    end
    
    SourceEntity --> Reference
    Reference --> NotebookEntity
    NoteEntity --> Artifact
    Artifact --> NotebookEntity
    ChatSessionEntity --> RefersTo
```

Sources: [open_notebook/domain/notebook.py:20-73](), [docs/7-DEVELOPMENT/architecture.md:53-76]()

For comprehensive details on each entity's attributes, methods, and relationship structures, see [Core Domain Entities](#3.3).

---

## 3.4. Database Layer

The database layer utilizes SurrealDB for document storage, graph relationships, and vector embeddings [docs/7-DEVELOPMENT/architecture.md:31](). Interaction is mediated by the repository module [open_notebook/database/repository.py:103-190](), which manages WebSocket RPC connections, connection lifecycle contexts, and query parameter binding.

```mermaid
sequenceDiagram
    participant App as "Application / Domain"
    participant Repo as "Repository Layer<br/>open_notebook/database/repository.py"
    participant Conn as "db_connection()<br/>AsyncSurreal"
    participant DB as "SurrealDB Instance"
    
    App->>Repo: repo_query(query_str, vars)
    Repo->>Conn: async with db_connection() as connection
    Conn->>DB: signin() & use(ns, db)
    Conn->>DB: connection.query(query_str, vars)
    DB-->>Conn: Raw Result
    Conn-->>Repo: Parsed RecordIDs
    Repo-->>App: List[Dict[str, Any]]
```

Sources: [open_notebook/database/repository.py:87-121](), [open_notebook/database/migrate.py:1-26]()

For details on connection pooling policies, transaction handling, and automated migrations, see [Database Layer](#3.4).

---

## 3.5. Background Worker System

Long-running operations such as source ingestion, text chunking, embedding generation, and podcast creation are offloaded to an asynchronous background worker using the `surreal-commands` library [docs/7-DEVELOPMENT/architecture.md:30](). Tasks are submitted via database queues and processed concurrently by worker processes defined in `commands/`.

```mermaid
graph TB
    subgraph "Job Dispatch"
        API["FastAPI App / Service"]
        Submit["submit_command()<br/>surreal_commands"]
    end
    
    subgraph "Queue Storage"
        DB["SurrealDB Job Queue"]
    end
    
    subgraph "Worker Execution"
        Worker["surreal-commands-worker<br/>commands/"]
        ProcessSource["process_source()"]
        EmbedSource["embed_source()"]
        GeneratePodcast["generate_podcast()"]
    end
    
    API --> Submit
    Submit -->|"enqueue"| DB
    DB -->|"poll & execute"| Worker
    Worker --> ProcessSource
    Worker --> EmbedSource
    Worker --> GeneratePodcast
```

Sources: [docs/7-DEVELOPMENT/architecture.md:30](), [open_notebook/domain/notebook.py:8-9]()

For full documentation on command registration, retry semantics, and task orchestration, see [Background Worker System](#3.5).

---

## 3.6. Exception Handling

Open Notebook implements a centralized error handling hierarchy rooted in `OpenNotebookError`. Custom exceptions are mapped to appropriate HTTP status codes by global exception handlers in FastAPI, ensuring predictable error contracts across the API [docs/7-DEVELOPMENT/api-reference.md:83-97]().

| Exception Class | Description | Mapped HTTP Status |
|-----------------|-------------|--------------------|
| `NotFoundError` | Requested entity does not exist in the database [open_notebook/domain/base.py:127-127]() | 404 Not Found [docs/7-DEVELOPMENT/api-reference.md:90]() |
| `InvalidInputError` | Validation failure or malformed input [open_notebook/domain/notebook.py:31-31]() | 400 Bad Request [docs/7-DEVELOPMENT/api-reference.md:89]() |
| `DatabaseOperationError` | Failures during repository execution or transaction conflicts [open_notebook/domain/base.py:136-136]() | 500 Internal Server Error [docs/7-DEVELOPMENT/api-reference.md:97]() |

Sources: [open_notebook/exceptions.py:1-26](), [open_notebook/domain/base.py:124-136](), [docs/7-DEVELOPMENT/api-reference.md:83-97]()

For detailed coverage of the error hierarchy, classification logic, and recovery patterns, see [Exception Handling](#3.6).

---

## 3.7. Security & Credential Encryption

Security mechanisms encompass PBKDF2 credential encryption for stored AI provider API keys, Bearer token authentication middleware, URL validation checks, and sanitization protocols for error payloads [docs/7-DEVELOPMENT/api-reference.md:22-39]().

```mermaid
graph LR
    subgraph "Security Components"
        AuthMiddleware["Auth Middleware<br/>api/auth.py"]
        Encryption["PBKDF2 Encryption<br/>open_notebook/utils/encryption.py"]
        URLValidation["URL Validator<br/>open_notebook/utils/url.py"]
        CredentialService["Credentials Service<br/>api/credentials_service.py"]
    end
    
    AuthMiddleware -->|"Validates Token"| FastAPIApp["FastAPI Endpoints"]
    CredentialService -->|"Encrypts/Decrypts Keys"| Encryption
    URLValidation -->|"Sanitizes Inputs"| SourceCreation["Source Ingestion"]
```

Sources: [docs/7-DEVELOPMENT/api-reference.md:22-39](), [docs/7-DEVELOPMENT/architecture.md:41-49]()

For complete details on encryption parameters, authentication configuration, and endpoint security, see [Security & Credential Encryption](#3.7).

---

