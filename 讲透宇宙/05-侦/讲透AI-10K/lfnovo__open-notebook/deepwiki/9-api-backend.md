<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 9 API Backend · fetched 2026-11-19 -->

# API Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.dev.md](README.dev.md)
- [api/AGENTS.md](api/AGENTS.md)
- [api/CLAUDE.md](api/CLAUDE.md)
- [api/main.py](api/main.py)
- [api/routers/credentials.py](api/routers/credentials.py)
- [docs/7-DEVELOPMENT/api-reference.md](docs/7-DEVELOPMENT/api-reference.md)
- [docs/7-DEVELOPMENT/architecture.md](docs/7-DEVELOPMENT/architecture.md)
- [docs/7-DEVELOPMENT/change-playbooks.md](docs/7-DEVELOPMENT/change-playbooks.md)
- [docs/7-DEVELOPMENT/content-processing.md](docs/7-DEVELOPMENT/content-processing.md)
- [docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md](docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md)
- [docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md](docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md)
- [docs/7-DEVELOPMENT/security.md](docs/7-DEVELOPMENT/security.md)
- [open_notebook/domain/credential.py](open_notebook/domain/credential.py)
- [open_notebook/utils/encryption.py](open_notebook/utils/encryption.py)
- [tests/test_encryption.py](tests/test_encryption.py)
- [tests/test_order_by_validation.py](tests/test_order_by_validation.py)

</details>



The API Backend is the core HTTP interface layer of Open Notebook, implemented using FastAPI (Python 3.12). It serves as the bridge between the Next.js frontend and the data/business logic layers, providing RESTful endpoints for notebook management, source processing, AI chat, search, podcast generation, model provisioning, and credentials.

**Role in System Architecture:**
- Receives HTTP requests from the Next.js frontend [api/main.py:10-12]().
- Processes requests through middleware (CORS, authentication) [api/main.py:18-24]().
- Delegates business logic to domain models and LangGraph workflows [api/routers/notebooks.py:1-40]().
- Interacts with SurrealDB through the repository layer [api/routers/notebooks.py:25-35]().
- Submits background jobs to the `surreal-commands` worker [api/routers/commands.py:1-40]().
- Returns JSON responses with Pydantic-validated schemas [api/models.py:1-30]().

This page provides a high-level overview of the API backend and its sub-systems. For detailed technical specifications, see the child pages:
- [API Architecture & Middleware](#9.1) — FastAPI app structure, middleware, exception handlers, config/capabilities endpoints, and lifespan events
- [Notebooks & Notes API](#9.2) — Notebook and note CRUD endpoints, deletion cascade logic, transformations router, and relationship management
- [Sources API](#9.3) — Source creation, status tracking, retry endpoint, insights generation, upload safety, and download endpoints
- [Chat & Search API](#9.4) — Chat streaming endpoints, search endpoints (text/vector), settings/commands routers, and the Ask workflow endpoint
- [Models & Credentials API](#9.5) — Models router, credentials service, provider availability, discovery/sync endpoints, and env migration

---

## 9.1 API Architecture & Middleware

The FastAPI application is initialized in `api/main.py`, where app-level settings, CORS policies, password authentication middleware, and exception handlers are configured [api/main.py:17-48](). The application lifespan manager handles database connection probes and runs asynchronous database migrations on startup [api/main.py:129-181](). 

For comprehensive details on app structure, middleware execution, exception mapping, config/capabilities endpoints, and lifespan events, see [API Architecture & Middleware](#9.1).

Sources: [api/main.py:17-48](), [api/main.py:129-181]()

---

## 9.2 Notebooks & Notes API

The notebooks and notes routers manage the core organizational entities of Open Notebook. They handle full CRUD operations, notebook-source relationship linking, deletion cascade logic, and prompt-based transformations [api/routers/notebooks.py:1-50](), [api/routers/notes.py:1-40]().

For detailed documentation on notebook/note endpoints, relationship management, deletion cascades, and the transformations router, see [Notebooks & Notes API](#9.2).

Sources: [api/routers/notebooks.py:1-50](), [api/routers/notes.py:1-40]()

---

## 9.3 Sources API

The sources API router handles multi-modal source ingestion (file uploads, URLs, and raw text), asynchronous processing status tracking, retry triggers, insight generation, upload security validation, and asset downloads [api/routers/sources.py:1-60]().

For detailed information on source creation, upload safety, status polling, retry endpoints, and download handlers, see [Sources API](#9.3).

Sources: [api/routers/sources.py:1-60]()

---

## 9.4 Chat & Search API

The chat and search routers power interactive AI conversations and retrieval workflows [api/routers/chat.py:1-30](), [api/routers/search.py:1-30](). This includes Server-Sent Events (SSE) streaming endpoints for multi-step Ask workflows, vector and full-text search, session management, and settings/commands routers [api/routers/search.py:1-40]().

For deep dives into chat streaming, search routing, settings, commands, and the multi-step Ask workflow endpoint, see [Chat & Search API](#9.4).

Sources: [api/routers/chat.py:1-30](), [api/routers/search.py:1-40]()

---

## 9.5 Models & Credentials API

The models and credentials routers manage AI provider provisioning, discovery, model synchronization, and encrypted credential storage [api/routers/credentials.py:1-60](), [api/routers/models.py:1-40](). They interact with `api/credentials_service.py` to handle provider availability checks, secret encryption, environment variable migration, and connection testing [api/credentials_service.py:1-50]().

For comprehensive documentation on provider configuration, discovery endpoints, model defaults, and encryption migration, see [Models & Credentials API](#9.5).

Sources: [api/routers/credentials.py:1-60](), [api/routers/models.py:1-40](), [api/credentials_service.py:1-50]()

---

