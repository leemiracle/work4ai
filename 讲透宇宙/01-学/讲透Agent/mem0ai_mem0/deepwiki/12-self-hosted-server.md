<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 12 Self-Hosted Server · fetched 2026-11-13 -->

# Self-Hosted Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/open-source/features/rest-api.mdx](docs/open-source/features/rest-api.mdx)
- [server/.env.example](server/.env.example)
- [server/Dockerfile](server/Dockerfile)
- [server/Makefile](server/Makefile)
- [server/README.md](server/README.md)
- [server/dashboard/src/app/(root)/dashboard/memories/page.tsx](server/dashboard/src/app/(root)/dashboard/memories/page.tsx)
- [server/main.py](server/main.py)
- [server/requirements.txt](server/requirements.txt)
- [tests/test_server_auth.py](tests/test_server_auth.py)
- [tests/test_server_params.py](tests/test_server_params.py)

</details>



The purpose of this page is to document the Mem0 self-hosted FastAPI server, which exposes the full suite of Mem0 memory operations over HTTP, complete with a Next.js dashboard, robust authentication, and containerized deployment [server/README.md:1-3](). As a parent page, this document provides a high-level overview of the server architecture and links out to detailed child pages for setup, security, and dashboard usage.

---

## Overview and System Architecture

The Mem0 self-hosted server combines the core Mem0 Python library with a production-grade FastAPI web service and a Next.js management dashboard [server/README.md:1-3](). It is designed for multi-tenant environments, utilizing PostgreSQL with `pgvector` for vector storage and SQLite for audit and history tracking [server/main.py:108-118]().

### Diagram: Server Entity Architecture
```mermaid
graph TD
    Client["Client App"] -->|"HTTP Request /memories"| FastAPIApp["FastAPIApp (server/main.py)"]
    AdminUser["Admin User"] -->|"JWT Session"| NextDashboard["NextDashboard (server/dashboard)"]
    
    subgraph ServerMain ["server/main.py"]
        FastAPIApp --> AuthR["auth_router (server/routers/auth.py)"]
        FastAPIApp --> ApiKeyR["api_keys_router (server/routers/api_keys.py)"]
        FastAPIApp --> StateMgr["server_state.py"]
    end

    subgraph MemoryCore ["Core Logic"]
        StateMgr --> MemClass["Memory (mem0.Memory)"]
    end

    subgraph StorageBackends ["Storage Layer"]
        MemClass --> PGVector["PostgreSQL (pgvector)"]
        MemClass --> SQLiteHist["HistoryDB (HISTORY_DB_PATH)"]
        AuthR --> SQLAlchemyDB["SessionLocal (server/db.py)"]
    end
```
Sources: [server/main.py:8-36](), [server/main.py:169-173]()

---

## Server Components and Routing

The FastAPI server maps standard CRUD operations directly to the underlying `mem0` library's `Memory` class methods [server/main.py:180-188](), [server/server_state.py:30-36](). Incoming requests are validated using Pydantic models before being dispatched to the core memory instance.

### Diagram: API Route to Memory Class Mapping
```mermaid
graph LR
    subgraph FastAPIEndpoints ["FastAPI Endpoints (server/main.py)"]
        R1["POST /memories"]
        R2["POST /search"]
        R3["GET /memories/{id}"]
        R4["GET /memories"]
        R5["POST /reset"]
    end

    subgraph PydanticModels ["Request Models (server/main.py)"]
        S1["MemoryCreate"]
        S2["SearchRequest"]
        S3["MemoryUpdate"]
    end

    subgraph CoreMethods ["Memory Class Methods (mem0.Memory)"]
        M1["add()"]
        M2["search()"]
        M3["get()"]
        M4["get_all()"]
        M5["reset()"]
    end

    R1 --> S1 --> M1
    R2 --> S2 --> M2
    R3 --> M3
    R4 --> M4
    R5 --> M5
```
Sources: [server/main.py:180-188](), [tests/test_server_params.py:63-154](), [server/server_state.py:30-36]()

---

## Child Pages

### [Server Setup and Deployment](#12.1)
Covers server bootstrap procedures using `make bootstrap`, Docker Compose orchestration, Makefile targets, Alembic database migrations, and environment configuration [server/README.md:23-30](), [server/Makefile:1-10](). It details how to configure the PostgreSQL and `pgvector` backend alongside initial admin registration [docs/open-source/features/rest-api.mdx:41-66]().
*For details, see [Server Setup and Deployment](#12.1).*

### [Server API, Auth and Security](#12.2)
Explains the FastAPI routers (memories, entities, requests, auth), JWT dashboard authentication, per-user API key management, the `AUTH_DISABLED` flag for local development, rate limiting, and structured error handling [server/main.py:148-153](), [server/auth.py:8-8](), [docs/open-source/features/rest-api.mdx:127-138]().
*For details, see [Server API, Auth and Security](#12.2).*

### [Server Dashboard](#12.3)
Documents the Next.js dashboard located in `server/dashboard`. It covers live request logs for auditing via `RequestLog` models, the memory browser, entity management, and runtime configuration overrides for LLM and embedder providers [server/README.md:109-119](), [server/dashboard/src/app/(root)/dashboard/memories/page.tsx:33-54]().
*For details, see [Server Dashboard](#12.3).*

Sources: [server/README.md:1-119](), [docs/open-source/features/rest-api.mdx:41-138]()

---

## Key Environment Variables

Server behavior is controlled by environment variables loaded during bootstrap [server/.env.example:1-34]().

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `ADMIN_API_KEY` | Legacy master key for programmatic access | None |
| `JWT_SECRET` | Secret used to sign dashboard session tokens | Required |
| `AUTH_DISABLED` | Bypasses all security (Local development only) | `false` |
| `POSTGRES_HOST` | Host for the `pgvector` database | `postgres` |
| `MEM0_TELEMETRY` | Opt-in/out of anonymous usage telemetry | `true` |
| `MEM0_DEFAULT_LLM_MODEL` | Default LLM model version | `gpt-5-mini` |

Sources: [server/main.py:90-119](), [server/.env.example:15-31]()

---

