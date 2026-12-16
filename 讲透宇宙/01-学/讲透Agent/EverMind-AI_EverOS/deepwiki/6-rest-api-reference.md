<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 6 REST API Reference · fetched 2026-11-13 -->

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [docs/cascade_runbook.md](docs/cascade_runbook.md)
- [docs/openapi.json](docs/openapi.json)
- [pyproject.toml](pyproject.toml)
- [src/everos/core/errors.py](src/everos/core/errors.py)
- [src/everos/entrypoints/api/app.py](src/everos/entrypoints/api/app.py)
- [src/everos/memory/search/dto.py](src/everos/memory/search/dto.py)
- [tests/unit/test_entrypoints/test_api/test_api_versioning.py](tests/unit/test_entrypoints/test_api/test_api_versioning.py)
- [tests/unit/test_entrypoints/test_cli/test_cascade_root_position.py](tests/unit/test_entrypoints/test_cli/test_cascade_root_position.py)
- [use-cases/claude-code-plugin/skills/memory-tools.md](use-cases/claude-code-plugin/skills/memory-tools.md)
- [uv.lock](uv.lock)

</details>



The EverOS REST API provides a unified interface for managing the lifecycle of conversational and agentic memories. It exposes endpoints for high-speed message ingestion, multi-modal memory retrieval (keyword, vector, hybrid, agentic, and `llm_multiround`), knowledge base management, and paginated browsing of extracted memory entities.

The API is built using FastAPI [src/everos/entrypoints/api/app.py:98-106]() and follows a structured layered architecture. The API uses a dual-prefix routing strategy: `/api/v2` is the canonical prefix aligned with EverOS Cloud, while `/api/v1` is retained as a legacy compatibility alias [docs/api.md:54-61](). Both prefixes resolve to the exact same handlers with identical request/response contracts [src/everos/entrypoints/api/app.py:130-153](), [tests/unit/test_entrypoints/test_api/test_api_versioning.py:31-48](). 

Sources: [docs/api.md:39-62](), [src/everos/entrypoints/api/app.py:98-155](), [tests/unit/test_entrypoints/test_api/test_api_versioning.py:1-48]()

---

## Overview and Core Conventions

### Base URL, Versioning, and Content Type
The server binds by default to `127.0.0.1:8000` [docs/api.md:41-44](). All `POST` endpoints require `Content-Type: application/json` [docs/api.md:65-66]().

| Setting | Default | Configuration Override |
|---|---|---|
| Host | `127.0.0.1` | `EVEROS_API__HOST` or `--host` [docs/api.md:41-43]() |
| Port | `8000` | `EVEROS_API__PORT` or `--port` [docs/api.md:41-44]() |
| Canonical Prefix | `/api/v2` | Cloud-aligned [docs/api.md:54-55]() |
| Legacy Alias | `/api/v1` | Backward compatibility [docs/api.md:55-58]() |

Business endpoints are grouped under `/api/v2/memory/`, `/api/v2/ome/`, and `/api/v2/knowledge/` [docs/api.md:47-49](). Operational probes like `GET /health` and `GET /metrics` are unversioned and outside the application contract [docs/api.md:50-52](), [src/everos/entrypoints/api/app.py:127-130](), [docs/openapi.json:9-50]().

### Response Envelope and Authentication
Successful responses wrap payloads in a standard envelope containing a server-generated `request_id` (32 lowercase hex characters) [docs/api.md:75-84]() for distributed tracing and log correlation [src/everos/entrypoints/api/app.py:120-125](). EverOS ships with **no built-in authentication**; deployments rely on network isolation or external gateways [docs/api.md:68-73]().

### Eventual Consistency and Scope Validation
Writes to Markdown are synchronous, while vector and FTS index updates are processed asynchronously by the in-process cascade daemon [docs/api.md:92-97](). Memory is partitioned using `app_id` and `project_id` [docs/api.md:149-152](), with strict path-traversal hardening preventing directory traversal [src/everos/core/errors.py:109-117]().

Sources: [docs/api.md:41-105](), [src/everos/entrypoints/api/app.py:120-155](), [docs/openapi.json:9-50](), [src/everos/core/errors.py:109-117]()

---

### System Entity Mapping

Title: "API to Service Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        POST_ADD["POST_ADD"] -- "/api/v2/memory/add" --> APP["FastAPIApp"]
        POST_SEARCH["POST_SEARCH"] -- "/api/v2/memory/search" --> APP
        POST_GET["POST_GET"] -- "/api/v2/memory/get" --> APP
        POST_KNOWLEDGE["POST_KNOWLEDGE"] -- "/api/v2/knowledge/documents" --> APP
    end

    subgraph "CodeEntitySpace"
        APP -- "create_app" --> MEM_SVC["memorize"]
        APP --> SEARCH_SVC["search"]
        APP --> GET_SVC["get"]
        APP --> KNOW_SVC["knowledge"]
        MEM_SVC -- "memorize.py" --> MD_WRITER["MarkdownWriter"]
        KNOW_SVC -- "knowledge.py" --> MD_WRITER
        SEARCH_SVC -- "SearchManager" --> LDB_MGR["LanceDBManager"]
    end

    subgraph "Persistence"
        MD_WRITER -- "MarkdownWriter" --> MD_FILES["MarkdownFiles"]
        LDB_MGR -- "LanceDBManager" --> LANCEDB["LanceDBTable"]
    end
```
Sources: [docs/api.md:28-34](), [docs/openapi.json:51-246](), [src/everos/entrypoints/api/app.py:40-48](), [src/everos/entrypoints/api/app.py:130-147]()

Title: "Data Flow and Consistency"
```mermaid
graph LR
    subgraph "IngestionFlow"
        REQ["HTTPRequest"] -- "POST /add" --> WRITER["MarkdownWriter"]
        WRITER -- "Sync Write" --> MD_TRUTH["MarkdownTruth"]
        MD_TRUTH -. "FileSystemEvents" .-> CASCADE["CascadeDaemon"]
    end

    subgraph "RetrievalFlow"
        SEARCH["SearchRequest"] -- "POST /search" --> RECALLER["SearchManager"]
        RECALLER -- "Query" --> LDB_INDEX["LanceDBIndex"]
        CASCADE -- "Async Sync" --> LDB_INDEX
    end

    subgraph "CodeEntities"
        WRITER -- "MarkdownWriter" --> MD_TRUTH
        CASCADE -- "CascadeOrchestrator" --> LDB_INDEX
        RECALLER -- "SearchManager" --> LDB_INDEX
    end
```
Sources: [docs/api.md:92-103](), [src/everos/entrypoints/api/app.py:32-38](), [src/everos/entrypoints/api/app.py:130-147]()

---

## Error Handling and Error Codes

Exceptions raised across domain and service layers are mapped to standardized HTTP status codes and machine-readable `ErrorCode` string constants [src/everos/core/errors.py:21-41]().

| HTTP Status | `ErrorCode` | Description |
|---|---|---|
| `404` | `NOT_FOUND` | Requested resource does not exist [src/everos/core/errors.py:29-29]() |
| `409` | `CONFLICT` | Operation conflicts with existing state [src/everos/core/errors.py:30-30]() |
| `422` | `INVALID_INPUT` | Input fails domain rules or validation [src/everos/core/errors.py:31-31]() |
| `422` | `EXTRACTION_EMPTY` | Pipeline produced no output [src/everos/core/errors.py:32-32]() |
| `400` | `BAD_REQUEST` | Malformed request or path traversal attempt [src/everos/core/errors.py:33-33]() |
| `415` | `UNSUPPORTED_FORMAT` | File format not supported [src/everos/core/errors.py:34-34]() |
| `503` | `EXTERNAL_SERVICE_UNAVAILABLE` | External provider (LLM/Embed) is down [src/everos/core/errors.py:35-35]() |
| `422` | `CAPABILITY_UNAVAILABLE` | Required tier/provider not configured [src/everos/core/errors.py:36-36]() |
| `500` | `CONFIGURATION_ERROR` | Required setting missing or invalid [src/everos/core/errors.py:37-37]() |
| `500` | `INTERNAL_ERROR` | Unhandled server exception [src/everos/core/errors.py:38-38]() |

Sources: [src/everos/core/errors.py:21-41]()

---

## Endpoint Groups and Child Pages

The API surface is organized into logical sub-domains. Detailed specifications are maintained in the following child pages:

- **[Memory Add, Flush, and Get Endpoints](#6.1)** — Reference for `POST /api/v2/memory/add`, `POST /api/v2/memory/flush`, and `POST /api/v2/memory/get`, including schemas for `MessageItem`, `ContentItem`, `ToolCall`, and the `FilterNode` DSL. For details, see [Memory Add, Flush, and Get Endpoints](#6.1).
- **[Memory Search Endpoint and Search Methods](#6.2)** — Reference for `POST /api/v2/memory/search`, covering the `SearchMethod` enum (`keyword`, `vector`, `hybrid`, `agentic`, `llm_multiround`), owner-type routing, filters, and tiered availability. For details, see [Memory Search Endpoint and Search Methods](#6.2).
- **[Knowledge Base API](#6.3)** — Complete reference for `/api/v2/knowledge/*` endpoints: document uploads, categories taxonomy, search, and topic retrieval. For details, see [Knowledge Base API](#6.3).
- **[OME Trigger, Cascade Quiesce, and Error Reference](#6.4)** — Reference for manual task triggering via `POST /api/v2/ome/trigger`, queue draining via `POST /api/v2/cascade/quiesce`, and error mapping. For details, see [OME Trigger, Cascade Quiesce, and Error Reference](#6.4).
- **[Migration Guide: Upgrading EverOS](#6.5)** — Developer upgrade guide covering version transitions, Milvus backend integration, LanceDB schema v2, and API versioning rules. For details, see [Migration Guide: Upgrading EverOS](#6.5).

Sources: [docs/api.md:28-34](), [src/everos/entrypoints/api/app.py:130-153]()

---

