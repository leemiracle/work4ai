<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 8 Backend Core Systems · fetched 2026-11-19 -->

# Backend Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/feature-map/components/auth-and-identity.md](.agents/feature-map/components/auth-and-identity.md)
- [backend/ee/onyx/server/middleware/tenant_tracking.py](backend/ee/onyx/server/middleware/tenant_tracking.py)
- [backend/onyx/main.py](backend/onyx/main.py)
- [backend/onyx/sandbox_proxy/sandbox_identity/signed.py](backend/onyx/sandbox_proxy/sandbox_identity/signed.py)
- [backend/onyx/sandbox_proxy/sandbox_identity/signed_lookups.py](backend/onyx/sandbox_proxy/sandbox_identity/signed_lookups.py)
- [backend/onyx/server/auth_check.py](backend/onyx/server/auth_check.py)
- [backend/onyx/server/saml.py](backend/onyx/server/saml.py)
- [backend/onyx/server/saml_multi.py](backend/onyx/server/saml_multi.py)
- [backend/tests/unit/onyx/server/test_saml_multi.py](backend/tests/unit/onyx/server/test_saml_multi.py)
- [documentation/deployment/authentication/saml.mdx](documentation/deployment/authentication/saml.mdx)
- [web/src/app/auth/__tests__/ssoCallbackRoutes.test.ts](web/src/app/auth/__tests__/ssoCallbackRoutes.test.ts)
- [web/src/app/auth/login/ProviderSignInButton.tsx](web/src/app/auth/login/ProviderSignInButton.tsx)
- [web/src/app/auth/oauth/callback/route.ts](web/src/app/auth/oauth/callback/route.ts)
- [web/src/app/auth/oidc/callback/route.ts](web/src/app/auth/oidc/callback/route.ts)
- [web/src/app/auth/saml/callback/route.ts](web/src/app/auth/saml/callback/route.ts)
- [web/src/app/auth/saml/complete/route.ts](web/src/app/auth/saml/complete/route.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of the foundational backend infrastructure of Onyx. The backend core handles configuration management, relational data persistence via SQLAlchemy, the FastAPI application server architecture, dual-model server execution, document search and indexing backends, knowledge graph processing, and file storage.

For detailed technical specifications, implementation details, and code examples, refer to the following child pages:
- [Database Models and Schema](#8.1) — SQLAlchemy models reference (`User`, `Connector`, `Credential`, `CCPair`, `Document`, `ChatSession`, `Persona`, `DocumentSet`, `UserGroup`) and their relationships.
- [API Server Architecture](#8.2) — FastAPI application structure (`onyx.main:app`), middleware registration, auth checks, route organization, ingestion APIs, and error handling.
- [Model Server](#8.3) — Dual model server architecture (inference vs indexing), `INDEXING_ONLY` flag, `Dockerfile.model_server`, model caching, and embedding endpoints.
- [Configuration System](#8.4) — `app_configs.py` environment variable management, settings store, feature flags, and runtime settings APIs.
- [Document Search and Indexing Backends](#8.5) — Vespa and OpenSearch document index implementations, chunk retrieval, hybrid search, filters, and migration paths.
- [Knowledge Graph and Hierarchy Systems](#8.6) — Entity extraction, entity types, relationship modeling, clustering, and knowledge graph configuration settings.
- [File Processing and Storage](#8.7) — `extract_file_text` pipeline (PDF/XLSX/images), password validation, file store backends (MinIO/S3), and project file utilities.

---

## System Architecture Overview

The backend core consists of several decoupled services and libraries coordinated via PostgreSQL, Redis, and specialized search indices. The standard deployment relies on FastAPI processes wrapped by Uvicorn, background workers managed through Celery, and model serving runtimes.

### Natural Language to Code Entity Space: System Overview

This diagram connects the major backend subsystems with the specific code entities and modules responsible for their implementation:

```mermaid
graph TB
    subgraph "Entry Points"
        APIServer["FastAPI Application<br/>(`onyx.main:app`)"]
        EEAPIServer["Enterprise FastAPI Application<br/>(`ee.onyx.main:get_application`)"]
        ModelServer["Dual Model Server<br/>(Dockerfile.model_server, INDEXING_ONLY)"]
    end

    subgraph "Configuration Layer"
        AppConfigs["`onyx.configs.app_configs`<br/>Environment Variables & Feature Flags"]
        SharedConfigs["`shared_configs.configs`<br/>Shared Settings & Logging"]
        SettingsStore["Runtime Settings Store<br/>(feature flags, flags store)"]
    end

    subgraph "Process Coordination"
        CeleryWorker["Celery Worker<br/>(`onyx.background.celery.tasks`)"]
        RedisPool["Redis Pool<br/>(`onyx.redis.redis_pool:get_redis_client`)"]
    end

    subgraph "Relational Data Layer"
        SqlEngine["SQLAlchemy Engine<br/>(`onyx.db.engine.sql_engine:get_session_with_current_tenant`)"]
        PostgreSQL["PostgreSQL<br/>(`onyx.db.models:DeclarativeBase`)"]
    end

    subgraph "Search and Indexing Backends"
        Vespa["Vespa Index Backend<br/>(`onyx.document_index.vespa` etc.)"]
        OpenSearch["OpenSearch Backend<br/>(migration path supported)"]
        HybridSearch["Hybrid Search Layer<br/>(semantic & keyword)"]
    end

    subgraph "Knowledge Graph & Hierarchy"
        KGSubsystem["Entity Extraction & Clustering<br/>(`onyx.server.kg.api`)"]
        HierarchyModel["Drive/Folder/Space Hierarchy Model<br/>(with access filters)"]
    end

    subgraph "File Storage System"
        FileStore["File Store Interface<br/>(`onyx.file_store.file_store:get_default_file_store`)"]
        MinIO_S3["MinIO / AWS S3 Backends<br/>(pluggable object storage)"]
        FileProcessing["File Text Extraction Pipeline<br/>(PDF, XLSX, Images)"]
    end

    APIServer --> AppConfigs
    APIServer --> SqlEngine
    APIServer --> FileStore
    APIServer --> CeleryWorker

    EEAPIServer --> AppConfigs
    EEAPIServer --> SqlEngine
    EEAPIServer --> FileStore
    EEAPIServer --> CeleryWorker

    CeleryWorker --> SqlEngine
    CeleryWorker --> RedisPool
    CeleryWorker --> Vespa
    CeleryWorker --> OpenSearch

    SqlEngine --> PostgreSQL
    RedisPool --> RedisPool
    FileStore --> MinIO_S3

    Vespa --> HybridSearch
    OpenSearch --> HybridSearch

    KGSubsystem --> Vespa
    HierarchyModel --> SqlEngine

    ModelServer --> AppConfigs
```

Sources: [backend/onyx/main.py:11-61](), [backend/onyx/db/engine/sql_engine.py:61-64](), [backend/onyx/configs/app_configs.py:34-56](), [backend/onyx/file_store/file_store.py:68-68](), [backend/onyx/server/kg/api.py:1-128](), [backend/shared_configs/configs.py:1-40]()

---

## Core Backend Subsystems

### Configuration System

Onyx centralizes runtime configuration through the `onyx.configs.app_configs` module, which reads numerous environment variables to configure API servers, caches, databases, file storage, and AI model providers [backend/onyx/configs/app_configs.py:34-56](). The system supports feature flags and runtime setting APIs allowing dynamic behavior toggling without redeployment.

For example, parameters like `API_SERVER_THREADPOOL_SIZE`, `AUTH_BACKEND`, and `DISABLE_VECTOR_DB` are defined and consumed throughout startup routines to configure behavior [backend/onyx/configs/app_configs.py:35-41]().

- For details, see [Configuration System](#8.4).

Sources: [backend/onyx/configs/app_configs.py:34-56](), [backend/onyx/main.py:34-56]()

---

### Database Models and Schema

The persistent data layer is implemented with SQLAlchemy declarative models stored in PostgreSQL. Core domain models include `User`, `Connector`, `Credential`, `CCPair` (connector-instance), `Document`, `ChatSession`, `Persona`, `DocumentSet`, and `UserGroup`. Multi-tenant isolation and session scoping are managed by `get_session_with_current_tenant` [backend/onyx/db/engine/sql_engine.py:64-64]().

These models represent user accounts, external data connectors, credentials for authentication, document metadata, chat histories, and organizational entities like personas and groups.

- For details, see [Database Models and Schema](#8.1).

Sources: [backend/onyx/db/engine/sql_engine.py:61-64](), [backend/onyx/db/models.py:1-50]()

---

### API Server Architecture

The main service process is a FastAPI application (`onyx.main:app`), extended in enterprise editions via `ee.onyx.main:get_application`. The API server configures middleware for CORS, authentication, captcha, tenant tracking, and license enforcement [backend/onyx/main.py:11-142](). It mounts routers for document ingestion, chat, persona management, connectors, credentials, search, and administrative functions [backend/onyx/main.py:72-142]().

Key middleware includes tenant tracking for multi-tenant isolation [ee/onyx/server/middleware/tenant_tracking.py:51-136]() and router authorization checks via `check_router_auth` [backend/onyx/server/auth_check.py:147-154]().

- For details, see [API Server Architecture](#8.2).

Sources: [backend/onyx/main.py:11-142](), [backend/onyx/server/auth_check.py:147-154](), [ee/onyx/server/middleware/tenant_tracking.py:51-136]()

---

### Model Server

Onyx runs dedicated model servers to serve AI inference and indexing workloads independently. This design isolates user query response workloads from computationally heavy document indexing tasks.

Model servers support activation via the `INDEXING_ONLY` configuration flag to restrict functionality to indexing operations, and leverage HuggingFace cache directories for model loading efficiency. They expose embedding generation and LLM inference endpoints following internal API contracts.

- For details, see [Model Server](#8.3).

Sources: [backend/shared_configs/configs.py:1-40]()

---

### Document Search and Indexing Backends

Search backend implementations use Vespa or OpenSearch to store and retrieve document chunks with semantic embeddings and keyword filters, implementing a hybrid search approach. The system supports filters for access control, document sets, and metadata. There is an ongoing migration path from Vespa to OpenSearch for easier maintenance and cloud compatibility.

- For details, see [Document Search and Indexing Backends](#8.5).

Sources: [backend/onyx/main.py:132-135]()

---

### Knowledge Graph System

Onyx includes a knowledge graph subsystem that extracts entities and their types from documents, performs clustering of similar entities, and models relationships [backend/onyx/server/kg/api.py:1-128](). The knowledge graph is integrated into search indexes to enable graph-enhanced retrieval. The source hierarchy model structures folders, drives, and spaces with access filtering [backend/onyx/server/features/hierarchy/api.py:1-101]().

- For details, see [Knowledge Graph and Hierarchy Systems](#8.6).

Sources: [backend/onyx/server/kg/api.py:1-128](), [backend/onyx/server/features/hierarchy/api.py:1-101]()

---

### File Processing and Storage

The backend processes various file types (PDF, Excel spreadsheets, images) through text extraction pipelines, performing password validation and parsing. Files are stored via a pluggable file store interface (`get_default_file_store`) supporting MinIO and AWS S3 backends [backend/onyx/file_store/file_store.py:68-68](). Utilities assist in project file management and versioning.

- For details, see [File Processing and Storage](#8.7).

Sources: [backend/onyx/file_store/file_store.py:68-68]()

---

## Code Entity Space: Storage and API Routing

This diagram shows how client requests are routed from the FastAPI application into the storage layers and backend services:

```mermaid
graph LR
    subgraph "API Ingestion"
        FastAPIApp["FastAPI Application<br/>(`onyx.main:app`)"]
        EEFastAPIApp["Enterprise FastAPI Application<br/>(`ee.onyx.main:get_application`)"]
    end

    subgraph "Storage Managers"
        SqlEngine["SQL Engine<br/>(`onyx.db.engine.sql_engine:get_session_with_current_tenant`)"]
        FileStore["File Store<br/>(`onyx.file_store.file_store:get_default_file_store`)"]
    end

    subgraph "Backends"
        PG[(PostgreSQL Database)]
        MinIOS3[(MinIO / AWS S3 Object Storage)]
    end

    FastAPIApp --> SqlEngine
    FastAPIApp --> FileStore
    EEFastAPIApp --> SqlEngine
    EEFastAPIApp --> FileStore

    SqlEngine --> PG
    FileStore --> MinIOS3
```

Sources: [backend/onyx/main.py:11-64](), [backend/onyx/db/engine/sql_engine.py:61-64](), [backend/onyx/file_store/file_store.py:68-68]()

---

# Summary

The backend core systems of Onyx are composed of well-defined, modular subsystems facilitating user data storage, AI model serving, configuration management, and efficient document retrieval. Each subsystem is implemented with robustness and extensibility in mind, enabling Onyx to provide a scalable, secure, and performant AI knowledge management platform.

For architectural depth and development reference, see the linked child pages covering each component in detail.

---

**Sources:**
- [backend/onyx/main.py:11-142]()
- [backend/onyx/db/engine/sql_engine.py:61-64]()
- [backend/onyx/configs/app_configs.py:34-56]()
- [backend/shared_configs/configs.py:1-40]()
- [backend/onyx/file_store/file_store.py:68-68]()
- [backend/onyx/db/models.py:1-50]()
- [backend/onyx/server/kg/api.py:1-128]()
- [backend/onyx/server/features/hierarchy/api.py:1-101]()
- [ee/onyx/server/middleware/tenant_tracking.py:51-136]()

---

