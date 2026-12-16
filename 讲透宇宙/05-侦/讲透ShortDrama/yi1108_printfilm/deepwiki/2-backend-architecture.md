<!-- source: DeepWiki mcp.deepwiki.com · repo yi1108/printfilm · page 2 Backend Architecture · fetched 2026-11-12 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/api/client.ts
- admin/src/components/settings/SiteSettingsPanel.tsx
- backend/app/api/admin/__init__.py
- backend/app/api/admin/settings.py
- backend/app/main.py
- backend/app/models.py
- backend/app/schemas.py
- backend/app/schemas_settings.py
- backend/app/services/llm_client.py
- frontend/src/pages/studio/StyleConfigPage.tsx

</details>



## Purpose and Scope

This page documents the backend architecture of **PRINTFILM**, built on **FastAPI** (`backend/app/main.py`) [backend/app/main.py:27] with an asynchronous **SQLAlchemy** ORM and **PostgreSQL** database layer. It governs application startup and shutdown lifecycle management, additive schema migrations, RESTful router organization, Pydantic data validation schemas, and service-oriented layering.

As a **PARENT** page, this overview provides a high-level architectural map of the backend subsystems and links out to specialized child pages for exhaustive technical details.

Sources: `backend/app/main.py`

---

## Architectural Overview

The backend follows a clean, modular service architecture. FastAPI aggregates discrete API routers under `/api` and `/api/v1` prefixes [backend/app/main.py:85-94], relying on dependency injection (`Depends`) for authentication, database session management, and role-based access control.

```mermaid
graph TD
    Client["Client App / Admin UI"] --> FastAPI["FastAPI Application (app/main.py)"]
    
    subgraph FastAPI_Routers ["API Routers (/api)"]
        Auth["Auth & Users"]
        Projects["Projects & Tasks"]
        Drama["Drama Subsystem"]
        Admin["Admin Management"]
        V1["Open API v1"]
    end

    FastAPI --> Auth
    FastAPI --> Projects
    FastAPI --> Drama
    FastAPI --> Admin
    FastAPI --> V1

    subgraph Service_Layer ["Service Layer & Runtime"]
        TaskRuntime["Task Runtime Platform (app/services/tasks/)"]
        ModelRouter["AI Model Gateway & Routing"]
        Storage["Storage & Media (OSS/TOS/Local)"]
    end

    Projects --> TaskRuntime
    Drama --> TaskRuntime
    TaskRuntime --> ModelRouter
    Projects --> Storage
    Drama --> Storage

    subgraph Data_Persistence ["Persistence Layer"]
        DB[(PostgreSQL / AsyncSession)]
    end

    FastAPI --> DB
    TaskRuntime --> DB
```

Sources: `backend/app/main.py`

---

## Child Pages & Subsystem Summary

The backend codebase is organized into four major child domains, each handling a distinct tier of the platform:

1. **[Application Entrypoint & Data Model](#2.1)** — Covers `main.py` application boot/shutdown lifecycle, lightweight additive schema patches (`_apply_schema_patches`), SQLAlchemy ORM models (`users`, `projects`, `shots`, `templates`), Pydantic validation schemas, and the system health check endpoint [backend/app/main.py:97-170, backend/app/models.py:35-151].
2. **[Task Runtime Platform](#2.2)** — Details the in-process task scheduler, execution engine, asynchronous pollers, task handlers, task service, runtime watchdogs, and task monitoring APIs.
3. **[Storage & Media Assets](#2.3)** — Explains local static storage mounting [backend/app/main.py:83], Aliyun OSS and Volcengine TOS upload clients, the `oss_queue` backfill mechanism, and SMTP email services.
4. **[Auth, Users & Public API](#2.4)** — Outlines JWT authentication, password reset flows, user API keys management, `/api/v1` public OpenAPI endpoints, utility endpoints, and template seeding logic [backend/app/main.py:105].

Sources: `backend/app/main.py`, `backend/app/models.py`

---

