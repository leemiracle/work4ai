<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 7 Platform and API · fetched 2026-11-19 -->

# Platform and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/python/tests/test_platform_backend_paths.py](cli/python/tests/test_platform_backend_paths.py)
- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)
- [docs/platform/quickstart.mdx](docs/platform/quickstart.mdx)
- [mem0-ts/src/client/mem0.ts](mem0-ts/src/client/mem0.ts)
- [mem0-ts/src/client/mem0.types.ts](mem0-ts/src/client/mem0.types.ts)
- [mem0-ts/src/client/telemetry.ts](mem0-ts/src/client/telemetry.ts)
- [mem0-ts/src/client/tests/memoryClient.users.test.ts](mem0-ts/src/client/tests/memoryClient.users.test.ts)
- [mem0/client/main.py](mem0/client/main.py)

</details>



The purpose of this page is to provide a high-level overview of the hosted Mem0 Platform, its REST API architecture, and platform-specific features. As a parent page, it summarizes core concepts and links to detailed child pages for implementation specifics.

Sources: `docs/openapi.json:1-18](), [docs/platform/quickstart.mdx:1-18]()

## Platform Architecture & Core Request Flow

The Mem0 Platform utilizes a multi-layered client-server model where client SDKs in Python and TypeScript communicate with hosted API endpoints authenticated via API keys [mem0/client/main.py:116-146](), [mem0-ts/src/client/mem0.ts:121-146](). The backend manages vector stores, graph entities, and LLM-powered extraction pipelines.

### Request Flow and Component Mapping

```mermaid
graph TB
    subgraph "Code Entity Space"
        App["ApplicationCode"]
        MC["MemoryClient<br/>(mem0/client/main.py)"]
        MCTS["MemoryClientTs<br/>(mem0-ts/src/client/mem0.ts)"]
        Proj["Project<br/>(mem0/client/project.py)"]
    end

    subgraph "Natural Language Space (Platform)"
        subgraph "API Gateway"
            Auth["AuthorizationToken"]
            Ping["PingEndpoint<br/>(/v1/ping/)"]
        end
        
        subgraph "Versioned Endpoints"
            V1["V1Endpoints<br/>(LegacyCRUD)"]
            V2["V2Endpoints<br/>(EntityManagement)"]
            V3["V3Endpoints<br/>(AdditivePipeline)"]
        end

        subgraph "Managed Infrastructure"
            VS["VectorStore<br/>(ManagedStorage)"]
            GS["GraphMemory<br/>(EntityNodeStore)"]
            LLM["ManagedLLM<br/>(ExtractionAndInference)"]
        end
    end

    App --> MC
    App --> MCTS
    App --> Proj
    MC --> Auth
    MCTS --> Auth
    Proj --> Auth
    Auth --> Ping
    Ping --> V1
    Ping --> V2
    Ping --> V3
    V1 --> VS
    V2 --> VS
    V3 --> VS
    V3 --> GS
    V3 --> LLM
```

Sources: `mem0/client/main.py:82-146](), [mem0-ts/src/client/mem0.ts:98-146](), [mem0/client/project.py:28-59]()

---

## Hosted Platform Overview

The hosted Mem0 Platform removes infrastructure overhead by automatically managing vector embeddings, LLM inference, and scaling. Key capabilities include custom instructions for targeted fact extraction, custom categories, analytics, webhooks, enterprise-grade security, and multi-tenancy.

For details, see [Hosted Platform Overview](#7.1).

Sources: `docs/platform/quickstart.mdx:8-18](), [docs/platform/features/custom-instructions.mdx:8-11]()

---

## REST API Reference

The Platform provides a comprehensive REST API supporting operations across memories, entities, events, organizations, projects, and webhooks [docs/openapi.json:24-182](). 

### Core Endpoints Table

| Operation | Method | Route | Description |
|-----------|--------|-------|-------------|
| Add Memories | `POST` | `/v3/memories/add/` | Extract and store memories using the V3 additive pipeline [docs/openapi.json:24-56]() |
| Search Memories | `POST` | `/v3/memories/search/` | Hybrid retrieval combining semantic search, BM25, and graph boosting [docs/openapi.json:24-56]() |
| List Entities | `GET` | `/v1/entities/` | Retrieve users, agents, apps, and runs with pagination [docs/openapi.json:89-185]() |

For details, see [REST API Reference](#7.2).

Sources: `docs/openapi.json:24-185]()

---

## API Versioning and Migration

Mem0 maintains distinct API versions (`v1`, `v2`, and `v3`) to support legacy integrations alongside modern additive pipelines. Migration guides help transition from OSS v2 to v3 and platform v2 to v3, detailing schema changes, output format versioning, and entity parameter scoping.

For details, see [API Versioning and Migration](#7.3).

Sources: `mem0/client/main.py:40-41](), [docs/platform/features/graph-memory.mdx:88-98]()

---

## Organizations and Projects

Multi-tenancy on the platform is structured around an organization and project hierarchy. Organizations group users and billing, while projects isolate settings such as `custom_instructions`, `custom_categories`, and feature flags [mem0/client/project.py:16-26](). Project configuration and member management are exposed via `Project` and `AsyncProject` classes [mem0/client/project.py:28-40]().

For details, see [Organizations and Projects](#7.4).

Sources: `mem0/client/project.py:16-173](), [docs/api-reference/organizations-projects.mdx:7-21]()

---

## Webhooks and Events

To support asynchronous tracking and event-driven architectures, the platform provides event polling endpoints and configurable webhooks. Webhooks trigger automated HTTP `POST` requests on lifecycle events such as `memory_add`, `memory_update`, `memory_delete`, and `memory_categorize` [mem0-ts/src/client/mem0.types.ts:191-207]().

For details, see [Webhooks and Events](#7.5).

Sources: `mem0-ts/src/client/mem0.types.ts:191-207]()

---

## Memory Export and Dream Consolidation

Data portability and background memory consolidation are handled via specialized APIs. Memory export schemas allow structured extraction of stored memories [mem0-ts/src/client/mem0.types.ts:229-238](), while the Dream API manages consolidation runs, statistics, previews, and memory sources.

### Export Workflow

```mermaid
graph LR
    subgraph "Code Entity Space"
        Client["MemoryClient<br/>(mem0/client/main.py)"]
        Payload["CreateMemoryExportPayload<br/>(mem0-ts/src/client/mem0.types.ts)"]
    end

    subgraph "Natural Language Space (Platform)"
        ExportJob["POST /v1/exports/"]
        Process["LLMExtractionAndFiltering"]
        Retrieve["GET /v1/exports/get/"]
    end

    Client -- "schema + filters" --> ExportJob
    ExportJob --> Process
    Process -- "Generates Export ID" --> Retrieve
    Retrieve -- "Structured JSON" --> Client
```

For details, see [Memory Export and Dream Consolidation](#7.6).

Sources: `mem0/client/main.py:116-146](), [mem0-ts/src/client/mem0.types.ts:229-238]()

---

## User Profiles

The platform provides a user profiles subsystem for generating and querying consolidated user profiles from stored memories. Profile management relies on settings endpoints and asynchronous profile jobs configured via `PROFILE_JOBS_PATH` (`/v2/profiles/jobs/`) and `PROFILE_SETTINGS_PATH` (`/v2/profiles/settings/`) [mem0/client/main.py:44-78](). Settings handle JSON schemas and custom instructions scoped per entity type, while job responses track generation status across user entities [mem0-ts/src/client/mem0.types.ts:245-255]().

### Profile Subsystem Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
        ClientCore["MemoryClient<br/>(mem0/client/main.py)"]
        SettingsPayload["_profile_settings_payload<br/>(mem0/client/main.py)"]
    end

    subgraph "Natural Language Space (Platform)"
        ProfileJobs["PROFILE_JOBS_PATH<br/>(/v2/profiles/jobs/)"]
        ProfileSettings["PROFILE_SETTINGS_PATH<br/>(/v2/profiles/settings/)"]
        ProfileEngine["AsyncProfileJobEngine"]
    end

    ClientCore --> SettingsPayload
    SettingsPayload --> ProfileSettings
    ClientCore --> ProfileJobs
    ProfileJobs --> ProfileEngine
    ProfileSettings --> ProfileEngine
```

For details, see [User Profiles](#7.7).

Sources: `mem0/client/main.py:44-78](), [mem0-ts/src/client/mem0.types.ts:245-255]()

---

