# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- docs/PLACEHOLDER_BACKLOG.md
- docs/PRINTFILM_UI_DESIGN_PROMPTS.md
- docs/PRINTFILM_UI_ROADMAP.md
- docs/README.md
- docs/images/image-20260910-admin.png
- docs/images/image-20260910-history.png
- docs/images/image-20260910-home.png
- docs/images/image-20260910-preview.png
- docs/images/image-20260910-studio.png
- frontend/src/i18n/locales/en/shell.ts
- frontend/src/i18n/locales/zh/shell.ts
- frontend/src/styles/printfilm.css

</details>



PRINTFILM is a template-driven AI comic-drama and short-video generation SaaS platform designed to transform narrative scripts, outlines, or marketing topics into fully produced, broadcast-ready video productions `[README.md:6-8]()`. The platform integrates two primary product lines—serialized AI comic dramas (`AI 漫剧`) and automated AI short videos (`AI 短视频`)—under a unified backend generation engine `[README.md:74-76]()`.

---

## Core Architecture & Product Lines

The system architecture bridges high-level natural language creative inputs to concrete code entities, execution pipelines, and media asset storage modules `[README.md:64-70]()`.

### Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    NL1[""Natural Language Brief / Topic""] -->|Ingested by| BE1[""backend/services/ (Project & Script Services)""]
    NL2[""Storyboard & Shot Prompts""] -->|Processed via| BE2[""backend/gateway/logical_model_router.py""]
    NL3[""Asset & Video Generation Tasks""] -->|Managed by| BE3[""backend/runtime/task_service.py""]
    NL4[""Per-Shot Media & Final Muxing""] -->|Composed by| BE4[""backend/services/ffmpeg_service.py""]
```
Sources: `[README.md:64-70]`, `[README.md:74-76]()`

---

## Monorepo Layout & System Structure

The PRINTFILM codebase is structured as a monorepo separating the FastAPI backend, React user-facing frontend, operator admin console, deployment artifacts, and technical specifications `[README.md:221-230]`, `[docs/README.md:1-16]()`.

### Diagram: High-Level Monorepo Topology & Data Flow

```mermaid
graph LR
    FE[""frontend/ (React 19 Studio Workspace)""] -->|REST / SSE| API[""backend/main.py (FastAPI Application)""]
    AD[""admin/ (Operator Admin Console)""] -->|Admin APIs| API
    API -->|In-Process Dispatch| RT[""backend/runtime/executor.py (Task Runtime)""]
    RT -->|Upstream Requests| GW[""backend/gateway/ark_gateway.py (AI Gateway)""]
    API -->|Persistence Layer| DB[""PostgreSQL & SQLAlchemy Models""]
```
Sources: `[README.md:84-90]`, `[README.md:221-230]()`

---

## Subsystem Navigation & Child Pages

This overview page serves as the parent entrypoint for the PRINTFILM documentation. For comprehensive technical details, refer to the child pages listed below:

- **Getting Started & Configuration** (`#1.1`) — Local dev setup, environment variables, `Settings` model, overlays, and runtime reload `[README.md:91-160]()`.
- **Deployment & Docker** (`#1.2`) — Docker Compose stacks, deployment environment examples, Nginx configurations, Dockerfiles, and deployment scripts `[README.md:115-160]`, `[docs/README.md:15-16]()`.
- **Repository Layout & Standards** (`#1.3`) — Directory maps, coding standards documentation, `docs/` folder contents, and roadmaps `[README.md:221-230]`, `[docs/README.md:1-16]()`.

Sources: `[README.md:91-230]`, `[docs/README.md:1-16]()`

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backend/.env.example
- backend/app/config.py
- deploy/README.md
- docs/STANDARDS.md
- frontend/.env.production

</details>



## Purpose & Scope
This page details the local development bootstrapping procedures, infrastructure requirements, and configuration management architecture for the `PRINTFILM` repository. It covers the Pydantic-based `Settings` model, environment variable resolution from `.env` files, and runtime configuration paths utilized across the FastAPI backend and React frontend.

---

## 1. Local Development Setup & Infrastructure
The development architecture employs a hybrid approach: middleware components (PostgreSQL and Redis) run inside isolated Docker containers, while the FastAPI backend and frontend Vite development server execute natively on the host machine [deploy/README.md:1-15]().

### Bootstrapping Infrastructure
1. Copy the production/development environment template and configure local passwords for PostgreSQL (`15432`) and Redis (`16379`) [deploy/README.md:16-24]():
   ```bash
   cp deploy/.env.prod.example deploy/.env.prod
   docker compose -f deploy/docker-compose.yml --env-file deploy/.env.prod up -d
   ```
2. Initialize the backend Python virtual environment, install dependencies, and run migrations or boot Uvicorn [deploy/README.md:55-63]():
   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
3. Initialize the frontend workspace [deploy/README.md:67-72]():
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

```mermaid
graph TD
    subgraph "Docker Middleware"
        A["ai-movie-pg\n(PostgreSQL 15432)"]
        B["ai-movie-redis\n(Redis 16379)"]
    end
    subgraph "Host Runtime"
        C["uvicorn app.main:app\n(FastAPI Backend :8000)"]
        D["npm run dev\n(Vite Frontend :5173)"]
    end
    C -->|"asyncpg / psycopg2"| A
    C -->|"redis:// protocol"| B
    D -->|"HTTP API proxy"| C

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: [deploy/README.md:1-72]*

---

## 2. Configuration & The `Settings` Model
Configuration management is centralized in `backend/app/config.py`, which implements a strongly-typed Pydantic `BaseSettings` class named `Settings` [backend/app/config.py:10-15]().

### Implementation Details
* **Source Resolution:** The model automatically detects and loads environment variables from `backend/.env` via `SettingsConfigDict` [backend/app/config.py:10-15](). Extra environment variables are ignored (`extra="ignore"`).
* **Database & Pool Config:** Defines asynchronous and synchronous database connection strings (`database_url`, `database_url_sync`), alongside connection pool sizing parameters (`db_pool_size`, `db_max_overflow`) [backend/app/config.py:24-30]().
* **AI Gateways & Models:** Configures upstream routing endpoints such as `ark_base_url`, `openai_base_url`, and specific model identifiers like `model_llm`, `model_image`, and `model_video` [backend/app/config.py:33-55]().
* **Task Runtime Constraints:** Limits concurrency across pipeline operations and task scheduler workers (`task_runtime_max_concurrency`, `pipeline_image_concurrency`) [backend/app/config.py:67-90]().

```mermaid
classDiagram
    class BaseSettings {
        <<Pydantic>>
    }
    class Settings {
        +str app_name
        +bool debug
        +str database_url
        +str database_url_sync
        +str redis_url
        +str ark_api_key
        +str model_llm
        +str model_image
        +str model_video
        +bool billing_enabled
        +bool oss_enabled
    }
    BaseSettings <|-- Settings : inherits
    class SettingsConfigDict {
        +str env_file
        +str env_file_encoding
        +str extra
    }
    Settings --> SettingsConfigDict : uses model_config
```
*Sources: [backend/app/config.py:1-18]*

---

## 3. Environment Variables Reference
The following table outlines key environment variables mapped to fields in the `Settings` model and `.env.example`:

| Environment Variable | Default Value / Example | Description |
|----------------------|-------------------------|-------------|
| `SECRET_KEY` | `dev-secret-change-me` | Cryptographic key for session/token verification [backend/app/config.py:21](). |
| `DATABASE_URL` | `postgresql+asyncpg://...` | Asynchronous PostgreSQL connection string for FastAPI [backend/app/config.py:24](). |
| `REDIS_URL` | `redis://127.0.0.1:6379/0` | Redis instance URL for caching and task brokering [backend/app/config.py:31](). |
| `ARK_API_KEY` | `""` | Primary API Key for TokenFree / Ark upstream AI provider [backend/app/config.py:33](). |
| `MODEL_LLM` | `kimi-k2.6` | Default logical text generation model [backend/app/config.py:39](). |
| `MODEL_IMAGE` | `doubao-seedream-5-0-260128` | Image generation model identifier (Seedream) [backend/app/config.py:40](). |
| `MODEL_VIDEO` | `doubao-seedance-2-5-260628` | Video generation model identifier (Seedance) [backend/app/config.py:43](). |
| `BILLING_ENABLED` | `false` | Toggle for micro-ledger token billing and quota deductions [backend/app/config.py:108](). |
| `OSS_ENABLED` | `false` | Enables Aliyun OSS cloud storage client for generated media [backend/app/config.py:170](). |

*Sources: [backend/app/config.py:17-178], [backend/.env.example:1-98]*

---

## 4. Overlays & Runtime Configuration Reload
Configuration values instantiated through `Settings` are initialized upon application startup. Modifying configurations requires updating the corresponding `.env` file [backend/app/config.py:6-8]() or overriding runtime environment variables. 

* **Database Overrides:** Runtime administrative settings (such as model provider endpoints or system limits) can also be persisted in the database via the admin console and managed dynamically by backend routing tables, while core connection strings and master keys remain bound to environment variables.
* **Frontend Overlays:** For Vite frontend builds, API endpoints are resolved using build-time variables such as `VITE_API_BASE` defined in configuration sheets like `frontend/.env.production` [frontend/.env.production:1-2]().

```mermaid
sequenceDiagram
    participant Env as ".env File"
    participant Config as "backend/app/config.py (Settings)"
    participant FastAPI as "FastAPI App Boot"
    
    Env->>Config: Read variables via BaseSettings
    Config->>FastAPI: Instantiate typed configuration attributes
    Note over FastAPI: Application runs with active settings profile
```
*Sources: [backend/app/config.py:1-15], [backend/.env.example:1-7]*

---

# Page: Deployment & Docker

# Deployment & Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/.dockerignore
- admin/Dockerfile
- admin/nginx.conf
- backend/.dockerignore
- backend/Dockerfile
- backend/tests/test_ark_upstream_timeout.py
- deploy/.env.docker.example
- deploy/.env.prod.example
- deploy/.env.secrets.local.example
- deploy/nginx.local.conf
- docker-compose.full.yml
- docker-compose.yml

</details>



The purpose and scope of this section cover the deployment architecture, configuration examples, Dockerfiles, composition stacks (`docker-compose`), and Nginx configurations used to run the PRINTFILM SaaS platform in production, staging, and local environments.

---

## Docker Composition Stacks

PRINTFILM provides two main Docker Compose specifications:
- `docker-compose.yml`: Pulls pre-built production images from the public Alibaba Cloud Container Registry (ACR) (`gcc-registry.cn-hangzhou.cr.aliyuncs.com/gcc/`) without requiring a local source build [docker-compose.yml:1-40]().
- `docker-compose.full.yml`: Builds all application components (`api`, `web`, `admin-web`) locally from source contexts (`./backend`, `./frontend`, `./admin`) [docker-compose.full.yml:1-96]().

Both setups orchestrate five core services:
1. `postgres`: PostgreSQL 16 Alpine with health checks (`pg_isready`) [docker-compose.yml:8-24]().
2. `redis`: Redis 7 Alpine configured with append-only persistence and LRU eviction policy (`--maxmemory-policy allkeys-lru`) [docker-compose.yml:25-37]().
3. `api`: FastAPI application container running Uvicorn [backend/Dockerfile:28]().
4. `web`: User-facing React application hosted on Nginx [docker-compose.yml:70-77]().
5. `admin-web`: Operator console hosted on Nginx [docker-compose.yml:79-86]().

```mermaid
title "PRINTFILM Docker Compose Stack Architecture"
graph TD
    subgraph "Docker Network (printfilm)"
        postgres["postgres:16-alpine\n(port 15432:5432)"]
        redis["redis:7-alpine\n(port 16379:6379)"]
        api["api\n(printfilm-api:latest\nport 8000)"]
        web["web\n(printfilm-web:latest\nport 8080:80)"]
        admin["admin-web\n(printfilm-admin-web:latest\nport 8081:80)"]
    end

    web -->|"/api/ & /static/"| api
    admin -->|"/api/ & /static/"| api
    api -->|asyncpg / psycopg2| postgres
    api -->|redis://| redis

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class postgres,redis,api,web,admin default;
```

Sources: `docker-compose.yml`, `docker-compose.full.yml`, `backend/Dockerfile`

---

## Environment Configuration

Runtime parameters are supplied via environment files. Two primary templates define production and containerized defaults:
- `deploy/.env.prod.example`: Full production deployment variables including dedicated database credentials, connection pools, TokenFree gateway routing (`OPENAI_BASE_URL`), billing parameters, and ePay webhook settings [deploy/.env.prod.example:1-46]().
- `deploy/.env.docker.example`: Container development and lightweight stack variables with defaults mapped to local ports and lightweight feature flags [deploy/.env.docker.example:1-36]().

Key configuration tokens include:
- `DATABASE_URL` & `DATABASE_URL_SYNC`: SQLAlchemy database drivers (`postgresql+asyncpg://` and `postgresql+psycopg2://`) [deploy/.env.prod.example:9-10]().
- `ARK_API_KEY` & `OPENAI_API_KEY`: Upstream AI provider gateway authentication keys [deploy/.env.prod.example:25-27]().
- `EPAY_NOTIFY_URL`: Dedicated webhook receiver routing that bypasses WAF blocks on `/api/` paths [deploy/.env.prod.example:40-41]().

```mermaid
title "Environment and Gateway Configuration Flow"
graph LR
    env["deploy/.env.prod.example\nor deploy/.env.docker.example"] -->|env_file| apiService["api Container"]
    apiService -->|DATABASE_URL| pg["PostgreSQL Database"]
    apiService -->|REDIS_URL| rds["Redis Broker"]
    apiService -->|ARK_API_KEY / OPENAI_BASE_URL| tokenfree["TokenFree Gateway\n(ai_upstream)"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class env,apiService,pg,rds,tokenfree default;
```

Sources: `deploy/.env.prod.example`, `deploy/.env.docker.example`

---

## Dockerfiles and Build Pipeline

### Backend Service Container
The backend image uses `python:3.12-slim-bookworm` [backend/Dockerfile:2](). It installs system dependencies required for media processing and text rendering:
- `ffmpeg`: Essential for video composition, shot muxing, Ken Burns effect application, and BGM mixing [backend/Dockerfile:11-12]().
- `fonts-wqy-zenhei`: WenQuanYi ZenHei fonts required for burning Chinese subtitles onto generated video frames [backend/Dockerfile:11-12]().

The container exposes port `8000` and executes a health check hitting `/api/health` before starting Uvicorn with a single worker (`--workers 1`) to ensure predictable task scheduling [backend/Dockerfile:23-28]().

### Frontend & Admin Console Containers
Both frontend and admin web apps utilize a multi-stage Docker build:
1. **Build Stage**: Uses Node.js (`node:22-alpine`) to install workspace dependencies (`npm ci`) and compile the React bundle (`npm run build`) [admin/Dockerfile:2-7]().
2. **Serving Stage**: Uses an Nginx alpine image (`nginx:1.27-alpine`) to host static HTML/JS assets and proxy backend requests [admin/Dockerfile:9-11]().

Sources: `backend/Dockerfile`, `admin/Dockerfile`

---

## Nginx Configurations and Reverse Proxy

Production and local development Nginx configurations handle static asset serving, SPA client-side routing fallback (`try_files $uri $uri/ /index.html`), and API proxying with extended timeouts (`proxy_read_timeout 600s`) required for long-running AI generation tasks [deploy/nginx.local.conf:1-70](), [admin/nginx.conf:1-34]().

Special routing rules are applied to payment gateway webhooks to prevent Web Application Firewall (WAF) blocks on `/api/` prefixes:
- `/epay/notify` is reverse-proxied directly to the backend billing notification endpoint (`/api/billing/epay/notify`) [deploy/nginx.local.conf:32-39]().

```mermaid
title "Nginx Reverse Proxy & Route Dispatch"
graph TD
    client["Client Browser"] -->|HTTP / HTTPS| nginx["Nginx Server\n(Port 80 / 8080 / 8081)"]
    
    nginx -->|"/epay/notify"| notifyRoute["/api/billing/epay/notify"]
    nginx -->|"/api/"| apiRoute["FastAPI Backend\n(ai_movie_api:8000)"]
    nginx -->|"/static/"| staticRoute["FastAPI Media Storage\n(/app/static/generated)"]
    nginx -->|"/"| spaRoute["Static SPA Bundle\n(frontend/dist or /usr/share/nginx/html)"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class client,nginx,notifyRoute,apiRoute,staticRoute,spaRoute default;
```

Sources: `deploy/nginx.local.conf`, `admin/nginx.conf`

---

# Page: Repository Layout & Standards

# Repository Layout & Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- deploy/README.md
- docs/PLACEHOLDER_BACKLOG.md
- docs/PRINTFILM_UI_DESIGN_PROMPTS.md
- docs/PRINTFILM_UI_ROADMAP.md
- docs/README.md
- docs/STANDARDS.md
- frontend/.env.production

</details>



## Purpose and Scope
This page defines the repository layout, engineering standards, architectural layering rules, and documentation indexes for the PRINTFILM (`ai_movie`) monorepo. It establishes the single source of truth for code organization across the FastAPI backend, React user frontend, admin operations console, deployment manifests, and product documentation.

Sources: `docs/STANDARDS.md:1-6`, `docs/README.md:1-4`

---

## 1. Monorepo Directory Map & Component Mapping

The repository follows a clean monorepo architecture separating the backend service, user-facing client, administrative console, container orchestration manifests, and documentation.

```mermaid
graph TD
    Root["Root Repository ai_movie"] --> Backend["backend/ (FastAPI)"]
    Root --> Frontend["frontend/ (React User App)"]
    Root --> Admin["admin/ (Admin Operations UI)"]
    Root --> Deploy["deploy/ (Docker & Nginx)"]
    Root --> Docs["docs/ (Engineering & Product Docs)"]

    Backend --> BackendApi["app/api/ (HTTP Routers)"]
    Backend --> BackendSvc["app/services/ (Business Logic)"]
    Backend --> BackendModel["app/models*.py (ORM)"]

    Frontend --> FrontendPages["src/pages/ (Studio / Drama / History)"]
    Frontend --> FrontendComp["src/components/ (UI Primitives)"]
    Frontend --> FrontendApi["src/api/ (HTTP Client)"]

    Admin --> AdminPages["src/pages/ (Operator Dashboards)"]
    Admin --> AdminUi["src/components/ui/ (shadcn/ui)"]

    Sources: ["docs/STANDARDS.md:66-88", "deploy/README.md:7-15"]
```

### Directory Breakdown
- `backend/`: Python FastAPI application handling REST endpoints, task execution runtimes, AI gateway integrations, FFmpeg media composition, and database interactions (`docs/STANDARDS.md:69-74`).
- `frontend/`: React 19 single-page application for user studio workspaces, storyboard editing, historical project management, and standalone media tools (`docs/STANDARDS.md:75-80`, `docs/PRINTFILM_UI_ROADMAP.md:9-19`).
- `admin/`: Operator console built with React, Tailwind CSS, and shadcn/ui components for platform statistics, routing configurations, and user management (`docs/STANDARDS.md:81-84`).
- `deploy/`: Docker Compose manifests for middleware (PostgreSQL and Redis), environment variable templates, and upload utilities (`deploy/README.md:1-111`).
- `docs/`: Comprehensive technical documentation, global coding standards, billing formulas, and UI roadmaps (`docs/README.md:1-17`).

Sources: `docs/STANDARDS.md:66-88`, `deploy/README.md:7-15`, `docs/PRINTFILM_UI_ROADMAP.md:9-19`

---

## 2. Coding Standards & Engineering Rules (`docs/STANDARDS.md`)

All contributions must adhere to the global engineering standards defined in `docs/STANDARDS.md`. Key pillars include:

### Commenting & Documentation
- **Functions, Components, and Hooks**: Every exported function, React component, and custom hook must include a descriptive header comment or docstring detailing its purpose, parameters, and return values (`docs/STANDARDS.md:21-47`).
- **Variables**: Continuous variable declarations must be accompanied by block comments explaining their domain context (`docs/STANDARDS.md:49-62`).

### Architectural Layering Constraints
The backend and frontend strictly separate concerns across dedicated layers:

| Layer | Permitted Responsibilities | Prohibited Practices |
| :--- | :--- | :--- |
| `api/` | Authentication, parameter validation, invoking services, formatting HTTP responses | Implementing heavy business logic or constructing raw upstream AI provider requests directly (`docs/STANDARDS.md:91-95`) |
| `services/` | Core business logic, external API client orchestration, database transaction coordination | Relying directly on HTTP Request objects for business branching unless strictly required (`docs/STANDARDS.md:91-95`) |
| `pages/` | Page layout composition, local UI state management | Duplicating raw fetch/axios calls instead of utilizing centralized `api/` modules (`docs/STANDARDS.md:91-95`) |

Sources: `docs/STANDARDS.md:9-144`

---

## 3. Documentation Ecosystem & Roadmaps (`docs/`)

The `docs/` directory serves as the engineering knowledge base. The table of contents index is maintained in `docs/README.md`.

```mermaid
graph TD
    DocsIndex["docs/README.md"] --> Standards["STANDARDS.md (Global Conventions)"]
    DocsIndex --> Billing["BILLING.md (Pricing & ePay)"]
    DocsIndex --> EpisodeRules["EPISODE_RULES.md (Drama Division Rules)"]
    DocsIndex --> Seedance["SEEDANCE_2_5.md (Seedance Parameters)"]
    DocsIndex --> Backlog["PLACEHOLDER_BACKLOG.md (Backlog & ComingSoon)"]
    DocsIndex --> UIRoadmap["PRINTFILM_UI_ROADMAP.md (UI Route Mapping)"]
    DocsIndex --> UIDesign["PRINTFILM_UI_DESIGN_PROMPTS.md (UI Prompts)"]

    Sources: ["docs/README.md:1-17"]
```

### Key Documents
- `STANDARDS.md`: Global engineering norms covering comments, layering, Git workflows, security, and pre-release checklists (`docs/STANDARDS.md:1-203`).
- `BILLING.md`: Zero-markup billing model, token exchange rates, wallet ledger operations, and ePay integration rules (`docs/README.md:8`).
- `EPISODE_RULES.md`: Serialized drama generation specifications covering opening hooks, shot splitting, script formatting, and Seedance gating (`docs/README.md:9`).
- `PLACEHOLDER_BACKLOG.md`: Tracking table for all `ComingSoon` indicators, disabled UI entry points, and sprint prioritization (`docs/PLACEHOLDER_BACKLOG.md:1-199`).
- `PRINTFILM_UI_ROADMAP.md`: Frontend route mapping against design mockups, implemented feature lists, and design system color tokens (`docs/PRINTFILM_UI_ROADMAP.md:1-69`).

Sources: `docs/README.md:1-17`, `docs/PLACEHOLDER_BACKLOG.md:1-199`, `docs/PRINTFILM_UI_ROADMAP.md:1-69`

---

## 4. Deployment & Environment Isolation Standards

PRINTFILM utilizes a hybrid deployment model: infrastructure middleware runs inside isolated Docker containers, while application processes execute directly on the host operating system for optimal FFmpeg multimedia performance (`deploy/README.md:1-15`).

```mermaid
graph TD
    SubHost["Host Environment"] --> FastAPI["uvicorn app.main:app (Port 8000)"]
    SubHost --> Celery["Celery Worker (pipeline / oss queues)"]
    SubHost --> Nginx["Nginx (Static Frontend / Reverse Proxy)"]

    SubDocker["Docker Containers (deploy/docker-compose.yml)"] --> PG["ai-movie-pg (PostgreSQL 15432)"]
    SubDocker --> Redis["ai-movie-redis (Redis 16379)"]

    FastAPI --> PG
    FastAPI --> Redis
    Celery --> PG
    Celery --> Redis

    Sources: ["deploy/README.md:1-39"]
```

### Environment Security & Configuration
- **Secrets Management**: Actual credentials, private keys, deployment scripts (`deploy_kepu.py`), and production `.env` files are strictly excluded from version control via `.gitignore` (`.gitignore:31-62`, `docs/STANDARDS.md:14-14`).
- **CORS & Domain Routing**: CORS policies are restricted to verified production domains (`www.printfilm.com`, `admin.printfilm.com`), and notification webhooks utilize dedicated non-API routing prefixes (`docs/STANDARDS.md:148-179`).

Sources: `deploy/README.md:1-111`, `.gitignore:31-62`, `docs/STANDARDS.md:148-179`

---

# Page: Backend Architecture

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

# Page: Application Entrypoint & Data Model

# Application Entrypoint & Data Model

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



This page documents the backend application entrypoint, server lifecycle management, lightweight additive schema migration patterns, SQLAlchemy ORM data models, and Pydantic validation schemas in the PRINTFILM backend.

---

## 1. Application Boot & Lifecycle (`main.py`)

The backend is structured around an ASGI FastAPI application initialized in `backend/app/main.py`. The initialization procedure configures middleware, mounts static file directories, registers all API routers, and orchestrates background task runtime hooks during startup and shutdown events.

### ASGI Application Configuration
`FastAPI` is instantiated with settings loaded from `get_settings()` [backend/app/main.py:22-27](). 

- **CORS Middleware**: Supports configured origins alongside a regex `_LAN_ORIGIN_RE` that automatically permits private network requests (`localhost`, `127.0.0.1`, `192.168.x.x`, `10.x.x.x`, `172.16-31.x.x`) to assist local Vite frontend development across devices [backend/app/main.py:29-46]().
- **Request Logging Middleware**: The `log_requests` middleware intercepts HTTP calls, measures execution time (`time.perf_counter`), skips static files, and suppresses high-frequency polling logs (such as `/generate_status` or fragment status checks) under 800ms to prevent log noise [backend/app/main.py:49-75]().
- **Static Mounting**: Mounts the local `static/` directory to `/static`, pre-creating required subdirectories (`templates`, `mock`, `generated`, `site`) [backend/app/main.py:77-83]().
- **Router Registration**: Mounts routers under `/api` including `auth`, `templates`, `projects`, `tasks`, `billing`, `tools`, `user_api_keys`, `v1_router`, `drama_router`, and `admin_router` [backend/app/main.py:85-94]().

```mermaid
graph TD
    subgraph "ASGI Bootstrap"
        A["get_settings()"] --> B["FastAPI(title=app_name)"]
        B --> C["CORSMiddleware (_LAN_ORIGIN_RE)"]
        B --> D["log_requests Middleware"]
        B --> E["StaticFiles (/static)"]
        B --> F["include_router(...)"]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [backend/app/main.py:22-95]()

### Startup and Shutdown Event Handlers
The application lifecycle uses `@app.on_event("startup")` and `@app.on_event("shutdown")` hooks to manage database connectivity, model configuration caching, initial seed data, and asynchronous task workers [backend/app/main.py:97-124]().

```mermaid
graph TD
    subgraph "Startup Lifecycle"
        S1["init_db()"] --> S2["_apply_schema_patches()"]
        S2 --> S3["load_model_settings_cache(db)"]
        S3 --> S4["seed_templates()"]
        S4 --> S5["bootstrap_admins()"]
        S5 --> S6["seed_agent_skills()"]
        S6 --> S7["ensure_browser_cors()"]
        S7 --> S8["start_task_runtime()"]
    end
    
    subgraph "Shutdown Lifecycle"
        D1["stop_task_runtime()"] --> D2["dispose_engine()"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [backend/app/main.py:97-124]()

---

## 2. Lightweight Additive Schema Patches

To support rapid feature iterations without heavy external migration frameworks for minor additions, `_apply_schema_patches()` performs lightweight additive schema checks against PostgreSQL's `information_schema.columns` during startup [backend/app/main.py:126-170]().

The helper `_pg_columns` queries column definitions for a given table [backend/app/main.py:126-135](). If specific columns are missing in tables such as `shots` or `projects`, `ALTER TABLE` statements are executed dynamically [backend/app/main.py:138-170]() (e.g., adding `segment_script`, `last_frame_url`, `pipeline_mode`, `output_ratio`, `voice_id`, `character_bible`, etc.).

Sources: [backend/app/main.py:126-170]()

---

## 3. SQLAlchemy ORM Models

Data persistence is managed via SQLAlchemy 2.0 mapped columns and declarative bases in `backend/app/models.py`. Key core entities include `User`, `Project`, `Template`, `Shot`, and `BillingAlertNotification`.

```mermaid
classDiagram
    class User {
        +int id
        +string email
        +string nickname
        +string hashed_password
        +int quota_left
        +int balance_fen
        +int frozen_fen
        +string plan
        +string role
        +string avatar_url
        +string phone
    }

    class Project {
        +int id
        +int user_id
        +string template_id
        +string title
        +string source_type
        +string source_text
        +string status
        +int progress
        +string pipeline_mode
        +string output_ratio
        +string voice_id
        +string character_bible
    }

    class Shot {
        +int id
        +int project_id
        +int shot_no
        +float duration
        +string narration
        +string img_prompt
        +string video_prompt
        +string segment_script
        +string status
    }

    class Template {
        +string id
        +string name
        +string description
        +list category
        +string style_prefix
        +dict seedream_config
        +dict seedance_config
    }

    User --> Project : "projects"
    Project --> Template : "template"
    Project --> Shot : "shots"

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [backend/app/models.py:35-151]()

### Enumerations
- **`ProjectStatus`**: Tracks the progression of a media project across pipeline stages (e.g., `DRAFT`, `SCRIPTING`, `SCRIPT_READY`, `IMAGING`, `IMAGE_READY`, `VIDEOING`, `VIDEO_READY`, `AUDIOING`, `COMPOSING`, `AUDITING`, `DONE`, `FAILED`) [backend/app/models.py:10-24]().
- **`ShotStatus`**: Tracks individual storyboard shot asset readiness (`PENDING`, `IMAGE_READY`, `VIDEO_READY`, `AUDIO_READY`, `FAILED`) [backend/app/models.py:27-33]().

Sources: [backend/app/models.py:10-33]()

---

## 4. Pydantic Validation Schemas

API request bodies and responses are validated and serialized using Pydantic v2 schemas defined across `backend/app/schemas.py` and `backend/app/schemas_settings.py`.

### Authentication & User Schemas
- **`RegisterRequest`**: Validates registration payloads with email, password constraints (6–64 chars), and nickname [backend/app/schemas.py:11-15]().
- **`UserOut`**: Serializes user profile details, exposing financial state in fractional currency (`balance_fen`, `frozen_fen`) and quotas [backend/app/schemas.py:27-45]().

Sources: [backend/app/schemas.py:10-45]()

### Project & Shot Schemas
- **`ProjectCreate`**: Defines mandatory and optional creation fields such as `template_id`, `source_type` (`theme` | `script`), `resolution_mode`, `pipeline_mode`, `output_ratio`, and prompt modifiers [backend/app/schemas.py:133-152]().
- **`ProjectOut`**: Comprehensive project response model including nested `shots` and `active_tasks` [backend/app/schemas.py:178-207]().
- **`ShotOut`**: Represents individual shot parameters, prompt specifications, generated asset URLs, and versioning [backend/app/schemas.py:94-112]().

Sources: [backend/app/schemas.py:94-208]()

### Admin Model Settings Schemas
Settings managed via the admin console use structured models such as `AdminModelSettingsOut` and `AdminModelSettingsPatch` in `backend/app/schemas_settings.py`:
- **API Keys & Endpoints**: OpenAI, Ark (Volcengine), Volcengine TTS, Aliyun OSS, Volcengine TOS, and EPay integrations [backend/app/schemas_settings.py:21-140]().
- **Billing Rates & Multipliers**: Token rates, markup ratios, and generation cost allocation rules [backend/app/schemas_settings.py:100-115]().

Sources: [backend/app/schemas_settings.py:21-211]()

---

# Page: Task Runtime Platform

# Task Runtime Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/admin/tasks.py
- backend/app/schemas_tasks.py
- backend/app/services/billing/__init__.py
- backend/app/services/password_reset.py
- backend/app/services/tasks/executor.py
- backend/app/services/tasks/handlers.py
- backend/app/services/tasks/poller.py
- backend/app/services/tasks/runtime.py
- backend/app/services/tasks/scheduler.py
- backend/app/services/tasks/service.py
- backend/tests/test_fragment_plan_force.py
- backend/tests/test_password_reset.py
- backend/tests/test_stale_pending_fragment_video.py
- backend/tests/test_task_executor_freeze_steps.py
- backend/tests/test_task_runtime_watchdog.py
- frontend/src/lib/dramaImageGenQueue.ts

</details>



## Purpose and Scope

The Task Runtime Platform is an in-process, de-workerized asynchronous task execution engine inside the Printfilm backend (`backend/app/services/tasks/`). It replaces traditional external message brokers (such as Celery/Redis) with native `asyncio` loops, database-backed leasing (`TaskRun`), an NIO-style polling selector (`poller.py`), a periodic scheduling tick (`scheduler.py`), and transactional pre-authorization billing integration (`freeze_for_task` / `settle_task`). 

This document details the task lifecycle, component architecture, handler dispatching, runtime watchdog, and administrative APIs.

Sources: `backend/app/services/tasks/executor.py:1-15`, `backend/app/services/tasks/scheduler.py:1-25`, `backend/app/services/tasks/poller.py:1-22`

---

## 1. Runtime Component Architecture & Code Layout

The task runtime platform consists of several closely coordinated modules that boot inside the FastAPI process lifecycle via `runtime.py` (`start_task_runtime` and `stop_task_runtime`). 

```mermaid
graph TD
    subgraph "Natural Language Space: Task Runtime"
      A["Application Startup"] --> B["Runtime Coordinator (runtime.py)"]
      B --> C["Task Scheduler (scheduler.py)"]
      B --> D["Task Selector Poller (poller.py)"]
      B --> E["Runtime Watchdog (runtime.py)"]
    end
    subgraph "Code Entity Space"
      C --> F["start_scheduler()"]
      C --> G["_scheduler_loop()"]
      D --> H["start_poller()"]
      D --> I["_poller_loop()"]
      F --> J["recover_orphaned_tasks()"]
      I --> K["_select_and_poll_due()"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `backend/app/services/tasks/scheduler.py:36-86`, `backend/app/services/tasks/poller.py:33-76`, `backend/app/services/tasks/scheduler.py:123-138`

---

## 2. Task Lifecycle and State Machine

Tasks flow through strict operational states defined by `TaskRun` database rows (`backend/app/models_tasks.py`). 

```mermaid
stateDiagram-v2
    [*] --> pending: "create_task()"
    pending --> leased: "_tick() claims task"
    leased --> running: "execute_task_run()"
    running --> awaiting_poll: "Async upstream job submitted"
    awaiting_poll --> running: "poll finishes / resume"
    running --> succeeded: "_complete_task()"
    running --> failed: "_fail_task()"
    awaiting_poll --> succeeded: "_complete_task()"
    awaiting_poll --> failed: "_fail_task()"
    pending --> cancelled: "cancel_task_admin()"
    running --> cancelled: "_mark_cancelled()"
    awaiting_poll --> cancelled: "_mark_cancelled()"
```

### Active vs. Terminal Statuses
- **Active Statuses** (`ACTIVE_TASK_STATUSES`): `pending`, `leased`, `running`, `awaiting_poll`, `awaiting_review`, `cancel_requested` [backend/app/services/tasks/service.py:22-29].
- **Terminal Statuses** (`TERMINAL_TASK_STATUSES`): `succeeded`, `failed`, `cancelled` [backend/app/services/tasks/service.py:21].

Sources: `backend/app/services/tasks/service.py:21-30`, `backend/app/services/tasks/executor.py:19-130`, `backend/app/services/tasks/scheduler.py:141-210`

---

## 3. Task Service and Handlers Registry

### Task Creation & Step Planning
Tasks are instantiated via `create_task()` in `service.py`, which validates user scope, estimates billing costs via `ensure_balance_for_task()`, plans steps using the registered `TaskHandler.plan_steps()`, and writes initial audit logs (`TaskEvent`) [backend/app/services/tasks/service.py:95-182].

### Handler Dispatch
The registry (`backend/app/services/tasks/handlers.py`) maps domains and task types (e.g., `drama/fragment_script`, `kepu/project_pipeline`, `api/v1_image`) to an execution callable (`TaskExecutor`) [backend/app/services/tasks/handlers.py:1-28].

```mermaid
graph TD
    subgraph "Code Entity Space: Dispatcher"
      L["TaskRun(domain, task_type)"] --> M["get_task_handler(domain, task_type)"]
      M --> N["TaskHandler.executor(task)"]
      N --> O["_run_drama_script_summary"]
      N --> P["_run_kepu_project_pipeline"]
      N --> Q["_run_drama_fragment_video"]
    end

    style L fill:#fff,stroke:#000,stroke-width:1px
    style M fill:#fff,stroke:#000,stroke-width:1px
    style N fill:#fff,stroke:#000,stroke-width:1px
    style O fill:#fff,stroke:#000,stroke-width:1px
    style P fill:#fff,stroke:#000,stroke-width:1px
    style Q fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `backend/app/services/tasks/service.py:95-182`, `backend/app/services/tasks/handlers.py:1-28`, `backend/app/services/tasks/handlers.py:30-194`

---

## 4. Execution & Billing Synchronization

Task execution is handled by `execute_task_run(task_id)` in `executor.py`. It enforces critical synchronization guards between database state transitions and financial pre-allocations:

1. **Pre-read Steps**: Because `freeze_for_task` issues a locking query (`_lock_task(populate_existing=True)`) that expires preloaded SQLAlchemy relationships, step objects (`task.steps`) **must** be inspected before calling `freeze_for_task` to prevent `MissingGreenlet` exceptions [backend/app/services/tasks/executor.py:46-48, backend/tests/test_task_executor_freeze_steps.py:20-27].
2. **Billing Scope**: Tasks execute inside an async `billing_scope(task_id)` context manager, ensuring downstream usage events are correctly linked to the running task run [backend/app/services/tasks/executor.py:89].
3. **Settlement**: Upon successful completion or failure, `settle_task(db, task.id)` reconciles frozen balances against actual token/resource usage [backend/app/services/tasks/executor.py:152].

Sources: `backend/app/services/tasks/executor.py:19-156`, `backend/tests/test_task_executor_freeze_steps.py:1-111`

---

## 5. Polling & NIO-style Selector

For asynchronous external tasks (such as Volcengine/Seedance video generation), tasks enter the `awaiting_poll` status. The background poller (`backend/app/services/tasks/poller.py`) runs a non-blocking event loop akin to an NIO selector:

- **Concurrency Control**: Bounded by an `asyncio.Semaphore` (`_selector_sem`) configured via `task_poll_max_concurrency` [backend/app/services/tasks/poller.py:38-39].
- **Due Task Selection**: Queries tasks where `status == 'awaiting_poll'` and `next_action_at <= now` [backend/app/services/tasks/poller.py:126-143].
- **Heartbeat & Stale Detection**: Exposes `poller_tick_age_sec()` and `poller_tick_stale()` to allow the watchdog to restart stalled polling loops [backend/app/services/tasks/poller.py:87-104].

Sources: `backend/app/services/tasks/poller.py:33-163`, `backend/app/services/tasks/poller.py:87-104`

---

## 6. Admin APIs & Runtime Monitoring

Administrators inspect and manage runtime health via endpoints in `backend/app/api/admin/tasks.py`:

- `GET /api/admin/tasks/stats`: Aggregates queue metrics and calls `runtime_summary()` to report thread/coroutine health, scheduler status, poller status, watchdog status, and active concurrency limits [backend/app/api/admin/tasks.py:59-77].
- `GET /api/admin/tasks`: Paginated list of all task runs across domains with optional filtering by status, domain, or user [backend/app/api/admin/tasks.py:80-109].
- `POST /api/admin/tasks/{task_id}/cancel`: Forcibly cancels a running or pending task run [backend/app/api/admin/tasks.py:130-148].

Sources: `backend/app/api/admin/tasks.py:1-148`, `backend/app/services/tasks/runtime.py:1-50`

---

# Page: Storage & Media Assets

# Storage & Media Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/email.py
- backend/app/services/oss.py
- backend/app/services/oss_queue.py
- backend/app/services/storage.py
- backend/tests/test_oss_queue_backfill.py

</details>



## Purpose & Scope
The storage and media assets subsystem manages local static storage, cloud object storage (Aliyun OSS), background asynchronous upload queues with database URL backfilling, and transactional email dispatching. While FFmpeg and upstream AI pipelines rely exclusively on local filesystem assets under `backend/static/`, the platform optionally offloads public-facing media to Aliyun OSS via background Redis queues to reduce bandwidth pressure and support multi-instance scaling.

Sources: [backend/app/services/storage.py:1-8](), [backend/app/services/oss.py:1-5](), [backend/app/services/oss_queue.py:1-3]()

---

## 1. Local Static Storage
Local static storage is anchored at `backend/static/` with generated files residing in `backend/static/generated/`. The module provides path resolution, path-to-URL conversion, secure streaming downloads, and media localization helpers.

### Key Functions and Classes
- **Directory Resolvers**: `project_dir(project_id: int)` and `user_dir(user_id: int)` create and return isolated filesystem paths under `GENERATED_ROOT` [backend/app/services/storage.py:36-45]().
- **URL Translation**: `to_public_url(rel_or_abs: str)` maps relative static paths to absolute public URLs using application settings [backend/app/services/storage.py:48-55](). `local_path_from_url(url: str)` resolves absolute or relative media URLs back to local `Path` instances [backend/app/services/storage.py:58-86]().
- **Streaming Downloader**: `download_to(url, dest, timeout, headers)` streams remote media via `httpx.AsyncClient` with custom timeout handling (`_download_timeout`) and partial file cleanup protection [backend/app/services/storage.py:89-132]().
- **Intermediate Skip Context**: `skip_oss_intermediates()` is a context manager that sets a `ContextVar` (`_skip_oss_intermediates`) to bypass async OSS queueing for intermediate processing frames while preserving final deliverables like `final.mp4` [backend/app/services/storage.py:27-29, 190-194]().

```mermaid
graph TD
    A["ClientRequest"] --> B["to_public_url"]
    C["RemoteMediaURL"] --> D["download_to"]
    D --> E["STATIC_ROOT / generated"]
    E --> F["local_path_from_url"]
    
    subgraph "Storage Module"
    B
    D
    F
    end
```
Sources: [backend/app/services/storage.py:1-194]()

---

## 2. Aliyun OSS Upload Client
When cloud object storage is enabled, `backend/app/services/oss.py` acts as the interface to Aliyun OSS using the `oss2` SDK.

### Key Functions and Configuration
- **Cached Bucket Client**: `_bucket()` uses `functools.lru_cache` to initialize and cache the `oss2.Bucket` instance using endpoint, bucket name, and credentials from application settings [backend/app/services/oss.py:20-33](). `reset_oss_client()` clears this cache when operator settings change [backend/app/services/oss.py:36-38]().
- **CORS Configuration**: `ensure_browser_cors()` provisions public-read CORS rules on the OSS bucket allowing single-page app (SPA) origins to fetch media directly for client-side processing [backend/app/services/oss.py:71-121]().
- **Upload Methods**: 
  - `upload_file(local_path, object_key)`: Uploads a local file with inferred MIME type and public-read ACL, returning its public URL [backend/app/services/oss.py:129-147]().
  - `upload_bytes()` and `upload_fileobj()`: Handle in-memory buffers and file-like stream objects without loading full payloads into memory [backend/app/services/oss.py:150-162]().
  - `upload_dir()`: Recursively uploads directory trees [backend/app/services/oss.py:165-179]().

```mermaid
graph TD
    A["Settings / Credentials"] --> B["_bucket"]
    B --> C["upload_file"]
    B --> D["upload_fileobj"]
    C --> E["public_url"]
    D --> E
    
    subgraph "OSS Service"
    B
    C
    D
    E
    end
```
Sources: [backend/app/services/oss.py:1-179]()

---

## 3. Asynchronous OSS Queue & Database Backfill
To prevent blocking synchronous request-response cycles during media generation, `backend/app/services/oss_queue.py` offloads uploads to a Redis-backed asynchronous queue and automatically backfills database records.

### Execution Flow & Parameter Rewriting
1. **Queue Enqueue**: `enqueue_oss_upload(local_url)` checks if OSS is enabled and if the URL points to local static storage. It uses a Redis atomic `SET NX` operation with a unique SHA1 digest to prevent duplicate concurrent upload tasks [backend/app/services/oss_queue.py:39-59]().
2. **Background Upload**: `_upload_local_url_background(local_url)` executes the upload in a worker thread and invokes database backfilling upon success [backend/app/services/oss_queue.py:62-74]().
3. **Database Backfill**: `backfill_media_url(old_url, new_url)` scans core models (`Shot`, `Project`, `Template`, `Work`, `DramaAsset`, `DramaEpisodeFragment`) and performs SQL updates replacing local URLs with remote OSS URLs [backend/app/services/oss_queue.py:120-170]().
4. **JSON Parameter Rewriting**: `_rewrite_local_urls_in_params(params, old, new)` recursively traverses JSON blobs (such as `DramaAsset.params`) to replace nested local asset pointers (like `voiceAudio`) [backend/app/services/oss_queue.py:99-118]() and is tested by `test_rewrite_local_urls_in_params_nested` [backend/tests/test_oss_queue_backfill.py:11-23]().

```mermaid
graph TD
    A["enqueue_oss_upload"] --> B["Redis SET NX deduplication"]
    B --> C["_upload_local_url_background"]
    C --> D["oss_svc.upload_file"]
    D --> E["backfill_media_url"]
    E --> F["SQL Update Models & JSON Params"]
    
    subgraph "OSS Queue Service"
    A
    B
    C
    D
    E
    F
    end
```
Sources: [backend/app/services/oss_queue.py:1-184](), [backend/tests/test_oss_queue_backfill.py:1-71]()

---

## 4. Email Notification Service
The email notification subsystem (`backend/app/services/email.py`) handles SMTP communications for administrative alerts and system notifications.

### Implementation Details
- **Configuration Check**: `_smtp_configured()` validates that SMTP is enabled, with a defined host and sender address [backend/app/services/email.py:15-21]().
- **SSL / TLS Handling**: `_use_implicit_ssl(port)` determines whether to use direct implicit SSL (such as port 465 for QQ/Enterprise mail servers via `smtplib.SMTP_SSL`) or explicit STARTTLS (`smtplib.SMTP`) [backend/app/services/email.py:24-78]().
- **Async Interface**: `send_email(to_addrs, subject, body, settings)` offloads synchronous socket operations to `asyncio.to_thread` and catches exceptions to ensure failures do not disrupt caller workflows [backend/app/services/email.py:80-102]().

```mermaid
graph TD
    A["send_email"] --> B["_smtp_configured"]
    B --> C["_use_implicit_ssl"]
    C -->|Port 465 / Implicit| D["smtplib.SMTP_SSL"]
    C -->|Port 587 / STARTTLS| E["smtplib.SMTP + starttls"]
    D --> F["SMTP Server"]
    E --> F
    
    subgraph "Email Service"
    A
    B
    C
    D
    E
    end
```
Sources: [backend/app/services/email.py:1-102]()

---

# Page: Auth, Users & Public API

# Auth, Users & Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/tasks.py
- backend/app/models_tasks.py
- backend/app/services/password_reset.py
- backend/app/services/studio_tools.py
- backend/app/services/tasks/executor.py
- backend/app/services/templates_seed.py
- backend/app/services/tokenfree_video.py
- backend/tests/test_ark_task_usage.py
- backend/tests/test_password_reset.py
- backend/tests/test_task_executor_freeze_steps.py
- backend/tests/test_tokenfree_video.py
- frontend/src/lib/dramaImageGenQueue.ts

</details>



## Purpose & Scope
This section documents the authentication mechanisms, user session lifecycles, password recovery flows, API key management, `/api/v1` public programmatic endpoints, standalone studio tools logic, and style template seeding within the PRINTFILM backend architecture.

---

## 1. Authentication & Session Management
The authentication layer relies on secure password hashing and JSON Web Tokens (JWT) for session persistence across client requests.

* **Password Hashing**: Passwords are securely hashed using cryptographic utilities defined in `[backend/app/services/auth.py:1-45]()` (referencing standard cryptographic libraries).
* **User Resolution**: Helper functions such as `get_user_by_email` and `get_user_by_id` query the database `users` table to fetch user roles, active status, and balances (`[backend/app/services/password_reset.py:13-14]()`).

```mermaid
graph TD
    A["ClientRequest"] --> B["APIEndpoint /api/auth/login"]
    B --> C["get_user_by_email"]
    C --> D{"Password Match?"}
    D -- Yes --> E["Issue JWT Token"]
    D -- No --> F["Raise HTTP 401 Unauthorized"]
    
    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
    
    click C "https://github.com/yi1108/printfilm" "get_user_by_email"
```
Sources: `[backend/app/services/password_reset.py:13-14]()`, `[backend/app/services/password_reset.py:128-129]()`

---

## 2. Password Reset Subsystem
The password reset feature uses Redis to manage one-time secure tokens and enforces a per-email cooldown window to prevent abuse.

* **Token Generation & Storage**: `create_reset_token` generates a 32-byte URL-safe secret token (`[backend/app/services/password_reset.py:72-84]()`). The backend stores only the SHA-256 hash of the token (`_token_hash`, `[backend/app/services/password_reset.py:37-39]()`) inside Redis with a TTL of 30 minutes (`TOKEN_TTL_SECONDS = 30 * 60`, `[backend/app/services/password_reset.py:19-43]()`).
* **Cooldown Enforcement**: A 60-second cooldown (`COOLDOWN_SECONDS = 60`, `[backend/app/services/password_reset.py:20-126]()`) prevents flooding the SMTP relay with duplicate reset requests for the same email address.
* **Atomic Consumption**: `consume_reset_token` utilizes atomic `GETDEL` operations in Redis to ensure a reset token can only be successfully consumed once (`[backend/app/services/password_reset.py:87-104]()`).
* **Execution Flow**: `request_password_reset` handles token issuing and email dispatch (`[backend/app/services/password_reset.py:113-150]()`), while `apply_password_reset` validates the token and updates the user's `hashed_password` (`[backend/app/services/password_reset.py:153-166]()`).

```mermaid
graph TD
    Start["User Requests Password Reset"] --> CooldownCheck{"Redis Cooldown Active?"}
    CooldownCheck -- Yes --> ReturnGeneric["Return Generic Success Message"]
    CooldownCheck -- No --> SetCooldown["Set Cooldown Key (60s)"]
    SetCooldown --> FindUser["get_user_by_email"]
    FindUser --> UserExists{"User Found?"}
    UserExists -- No --> ReturnGeneric
    UserExists -- Yes --> GenToken["create_reset_token (Redis)"]
    GenToken --> SendMail["send_email with Reset Link"]
    SendMail --> End["Return Generic Success Message"]

    subgraph CodeSpace ["Code Entities"]
        FindUser
        GenToken
        SendMail
    end
```
Sources: `[backend/app/services/password_reset.py:1-166]()`, `[backend/tests/test_password_reset.py:1-159]()`

---

## 3. API Keys & Public Open API (`/api/v1`)
Programmatic external access is exposed via `/api/v1` routes. Authentication for these endpoints is validated through provisioned API keys tied to specific user accounts, granting programmatic control over task creation and asset generation pipelines.

Sources: `[backend/app/services/tasks/executor.py:1-44]()`

---

## 4. Studio Tools Endpoints
Independent creative utilities allow users to run quick generations (Text-to-Image, Image-to-Image, Product Photos, E-commerce Collages) without binding to a full long-form project context.

* **User Tools Directory**: Files uploaded for studio operations are stored in a dedicated path computed by `tools_dir` (`[backend/app/services/studio_tools.py:44-47]()`).
* **File Validation**: `save_upload` verifies extensions (`.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, `.mp4`, `.mov`, `.webm`) and assigns unique UUID-based filenames (`[backend/app/services/studio_tools.py:109-115]()`).
* **Image Tool Dispatcher**: `run_image_tool` handles routing for `t2i` (text-to-image), `i2i` (image-to-image), `i2p` (image-to-product), and `ecom` (e-commerce posters/collages), invoking Ark upstream gateways and recording usage via `record_seedream_image_usage` (`[backend/app/services/studio_tools.py:141-211]()`).
* **Collage Composition**: `collage_images` delegates to `ffmpeg` to stitch multiple images horizontally or vertically (`[backend/app/services/studio_tools.py:119-138]()`).

```mermaid
graph TD
    Client["Client Upload"] --> SaveUpload["save_upload"]
    SaveUpload --> ValidateExt["Validate File Extension"]
    ValidateExt --> ToolBranch{"Tool ID?"}
    ToolBranch -- "t2i / i2i" --> ArkGen["ark.gen_image"]
    ToolBranch -- "ecom collage" --> Collage["collage_images (FFmpeg)"]
    ArkGen --> RecordUsage["record_seedream_image_usage"]
    Collage --> ReturnResult["Return Public URL"]
    RecordUsage --> ReturnResult

    subgraph CodeSpace ["Code Entities"]
        SaveUpload
        ToolBranch
        ArkGen
        Collage
        RecordUsage
    end
```
Sources: `[backend/app/services/studio_tools.py:1-573]()`

---

## 5. Templates Seeding & Preset Catalogs
The system seeds a built-in catalog of style templates used to initialize project generation configurations.

* **Template Definitions**: `TEMPLATES` contains structured dictionaries defining template identifiers, categories, default ratios, shot duration bounds, LLM prompt add-ons, and style parameters (`[backend/app/services/templates_seed.py:20-84]()`).
* **Consistency Modes**: Templates define a `consistency_mode` inside `seedream_config` (such as `character`, `style`, or `diverse`) to govern cross-shot asset continuity and reference image chaining (`[backend/app/services/templates_seed.py:8-13]()`).
* **Huoke Templates**: Specialized marketing and acquisition short-video templates are imported from `HUOKE_TEMPLATES` and merged into the main template list (`[backend/app/services/templates_seed.py:18-20]()`).

Sources: `[backend/app/services/templates_seed.py:1-824]()`, `[backend/app/services/templates_seed_huoke.py:1-100]()`

---

# Page: AI Model Gateway & Routing

# AI Model Gateway & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/components/settings/RoutingSettingsPanel.tsx
- backend/app/services/ark.py
- backend/app/services/logical_model_router.py
- backend/app/services/model_settings.py
- backend/app/services/seedream_text_soften.py
- backend/tests/test_seedream_text_soften.py
- frontend/src/api.ts
- frontend/src/pages/drama/EpisodeEditHeaderControls.tsx
- frontend/src/pages/drama/EpisodeEditPage.tsx

</details>



## Purpose and Scope

The AI Model Gateway & Routing subsystem acts as the unified bridge between PRINTFILM's internal task runner and external upstream AI providers (such as Volcengine Ark, TokenFree New API, and Kie). It handles logical model resolution, provider-agnostic request dispatching, authentication/encryption of sensitive API keys, input prompt safety softening, and fallback mechanisms. 

Because this is a **PARENT page**, this document provides a high-level architectural overview of how model routing and provider clients interact. For deep implementation details, error-handling logic, and configuration specifics, refer to the child pages:
- [ArkGateway & Upstream Clients](#3.1)
- [Logical Model Routing & Catalogs](#3.2)
- [Prompting, Style Lock & Content Safety](#3.3)
- [Text-to-Speech & Voices](#3.4)

Sources: [backend/app/services/ark.py:1-104](), [backend/app/services/logical_model_router.py:1-42]()

---

## 3.1 ArkGateway & Upstream Clients

The platform communicates with Volcengine Ark and compatible OpenAI-format gateways via HTTP clients wrapped inside `backend/app/services/ark.py` and dedicated sub-clients. These clients manage task creation, asynchronous polling, and streaming responses for image generation (Seedream), video generation (Seedance), chat completions, and audio.

To prevent dangling connections or stalled workers, upstream requests utilize tailored read timeouts defined via `_upstream_timeout()` and error translation via `reraise_upstream_timeout()` [backend/app/services/ark.py:85-104](). For details on specific gateway methods, TokenFree image/video/audio clients, task polling loops, and error payloads, see [ArkGateway & Upstream Clients](#3.1).

Sources: [backend/app/services/ark.py:76-104]()

---

## 3.2 Logical Model Routing & Catalogs

Model selection in PRINTFILM is decoupled from concrete upstream provider endpoints via logical models. Users and templates specify a capability and logical model ID (e.g., `video`, `image`), which the `logical_model_router` resolves into concrete upstream routes (`ResolvedModelRoute`) based on active channels and failover priority [backend/app/services/logical_model_router.py:45-115]().

```
+-------------------------------------------------------------+
|               Natural Language / UI Request                 |
|       (e.g. requested_model_id = "seedream-5-0-pro")        |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|         resolve_logical_model_id() [backend/app/.../router.py]|
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|        resolve_logical_model_candidates()                   |
|  - Queries get_routing_snapshot() [backend/app/.../model_settings.py]
|  - Evaluates capability & binding priority                  |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                ResolvedModelRoute Output                    |
|       (channel_id, upstream_model, api_key, protocol)       |
+-------------------------------------------------------------+
```

Admin-configured settings, including provider API keys, are securely encrypted at rest using Fernet encryption (`_fernet()`, `_encrypt_secret()`, `_decrypt_secret()`) within `backend/app/services/model_settings.py` [backend/app/services/model_settings.py:60-85](). For full details on model catalogs, presets, resolutions, and aspect ratio handling, see [Logical Model Routing & Catalogs](#3.2).

Sources: [backend/app/services/logical_model_router.py:45-159](), [backend/app/services/model_settings.py:60-85]()

---

## 3.3 Prompting, Style Lock & Content Safety

Upstream image and video generation providers enforce strict content safety filters (e.g., `InputTextSensitive`). To mitigate false positives without stripping the creative intent or structural format (such as multi-view character setting boards), the platform processes prompts through `backend/app/services/seedream_text_soften.py`.

```
+-------------------------------------------------------------+
|                     Raw User Prompt                         |
|    ("盛唐顶流，白衣佩剑，腰悬酒葫芦，身份：诗仙")           |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|         soften_seedream_input_text()                        |
|       [backend/app/services/seedream_text_soften.py]        |
|  - split_seedream_structure_prompt() preserves prefix       |
|  - _replace_sensitive_terms() substitutes restricted words  |
+------------------------------+------------------------------+
                               |
        +----------------------+----------------------+
        | (Success)                                   | (HTTP 403 / Sensitive Error)
        v                                             v
+-------------------------------+             +-------------------------------+
|     Dispatch to ArkGateway    |             | compact_seedream_prompt_for_retry() |
+-------------------------------+             +-------------------------------+
```

The softening pipeline preserves structural prefixes via `split_seedream_structure_prompt()` and replaces sensitive terms via `_replace_sensitive_terms()` [backend/app/services/seedream_text_soften.py:81-108](). If a generation request fails due to content filters (`_raise_seedream_http_error()`), the task runner falls back to `compact_seedream_prompt_for_retry()` or `style_only_seedream_prompt_for_retry()` [backend/app/services/ark.py:106-141](), [backend/app/services/seedream_text_soften.py:117-149](). For details on style locking, visual prompt assembly, and safety fallbacks, see [Prompting, Style Lock & Content Safety](#3.3).

Sources: [backend/app/services/ark.py:106-141](), [backend/app/services/seedream_text_soften.py:80-149]()

---

## 3.4 Text-to-Speech & Voices

Voice synthesis tasks are handled via Volcengine openspeech TTS integration alongside `edge-tts` fallback routines defined in `backend/app/services/voices.py`. Voice presets map logical voice aliases (such as `narrator_calm` or `warm_storyteller`) to concrete speaker IDs (`edge_tts_voice_for_speaker`) [backend/app/services/voices.py](). For information regarding the voice catalog, reference audio synthesis, and voice prompt bindings, see [Text-to-Speech & Voices](#3.4).

Sources: [backend/app/services/voices.py]()

---

# Page: ArkGateway & Upstream Clients

# ArkGateway & Upstream Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/tasks.py
- backend/app/models_tasks.py
- backend/app/services/ark.py
- backend/app/services/seedream_text_soften.py
- backend/app/services/studio_tools.py
- backend/app/services/tokenfree_audio.py
- backend/app/services/tokenfree_gateway.py
- backend/app/services/tokenfree_image.py
- backend/app/services/tokenfree_video.py
- backend/tests/test_ark_task_usage.py
- backend/tests/test_seedream_text_soften.py
- backend/tests/test_tokenfree_audio.py
- backend/tests/test_tokenfree_image.py
- backend/tests/test_tokenfree_usage.py
- backend/tests/test_tokenfree_video.py
- backend/tests/test_tts_tokenfree_fallback.py

</details>



## Purpose and Scope

This page documents the AI model gateway subsystem (`ArkGateway`) and the specialized TokenFree integration clients (`tokenfree_image`, `tokenfree_video`, `tokenfree_audio`, and `tokenfree_gateway`) within the PRINTFILM backend. It details how logical AI capabilities map to upstream endpoints, handles asynchronous task polling, implements robust error translation, and manages prompt softening to mitigate content safety false positives.

Sources: `backend/app/services/ark.py:1-105`(), `backend/app/services/tokenfree_gateway.py:1-92`()

---

## 1. ArkGateway Architecture & Client Management

The `ArkGateway` class in `backend/app/services/ark.py` serves as the centralized HTTP dispatcher for communicating with Volcengine Ark and TokenFree New API providers. It abstracts chat completions, image generation (Seedream), video generation (Seedance), and text-to-speech services.

### HTTP Timeouts and Resilience

To accommodate varying upstream processing durations (e.g., complex image synthesis vs. quick metadata checks), timeout configurations are dynamically scaled:
- `IMAGE_GEN_READ_SEC`: Set to `1200.0` seconds for synchronous image polling via `/v1/responses` [backend/app/services/ark.py:77]().
- `VIDEO_CREATE_READ_SEC`: Set to `180.0` seconds for video creation task initialization [backend/app/services/ark.py:79]().
- `VIDEO_POLL_READ_SEC`: Set to `60.0` seconds for lightweight status polling [backend/app/services/ark.py:81]().

Helper functions `_upstream_timeout` and `reraise_upstream_timeout` translate low-level `httpx` timeouts into descriptive `RuntimeError` exceptions [backend/app/services/ark.py:85-103]().

```mermaid
graph TD
    A["RequestDispatcher"] --> B["_upstream_timeout"]
    B --> C["httpx.AsyncClient"]
    C -->|ReadTimeout| D["reraise_upstream_timeout"]
    C -->|WriteTimeout| D
    C -->|HttpError| E["_raise_seedream_http_error"]
    D --> F["UserReadableRuntimeError"]
    E --> F
```
*Figure 1: Upstream Exception and Timeout Translation Flow*

Sources: `backend/app/services/ark.py:76-141`()

---

## 2. TokenFree Gateway Configuration & Authentication

The open-source deployment architecture mandates integration with TokenFree New API (`https://www.tokenfree.com/v1`), configured via `backend/app/services/tokenfree_gateway.py`.

### Key Functions and Models
- `TOKENFREE_CHANNEL_ID`: Fixed identifier string `"tokenfree"` [backend/app/services/tokenfree_gateway.py:9]().
- `TOKENFREE_BASE_URL`: OpenAI-compatible endpoint root `"https://www.tokenfree.com/v1"` [backend/app/services/tokenfree_gateway.py:12]().
- `resolve_tokenfree_api_key()`: Resolves authentication credentials by scanning registered system model channels for the TokenFree channel ID, falling back to environment settings (`openai_api_key` or `ark_api_key`) [backend/app/services/tokenfree_gateway.py:26-41]().
- `locked_tokenfree_channel()`: Constructs an immutable `SystemModelChannel` object preventing base URL overrides [backend/app/services/tokenfree_gateway.py:43-63]().
- `apply_tokenfree_flat_overlay()`: Runtime interceptor that synchronizes TokenFree API keys and base URLs across shared LLM and Ark client configurations [backend/app/services/tokenfree_gateway.py:79-91]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL1["System Settings Input"]
        NL2["Environment Variables"]
    end
    subgraph CodeEntitySpace
        CE1["resolve_tokenfree_api_key"] --> CE2["locked_tokenfree_channel"]
        CE2 --> CE3["apply_tokenfree_flat_overlay"]
        NL1 --> CE1
        NL2 --> CE1
    end
```
*Figure 2: Natural Language to Code Entity Space: TokenFree Credential Resolution*

Sources: `backend/app/services/tokenfree_gateway.py:1-92`()

---

## 3. Upstream Clients: Image, Video, & Audio

### Image Client (`tokenfree_image.py`)
TokenFree image generation routes through `POST /v1/responses` rather than native Ark `/images/generations`.
- `build_tokenfree_image_body()`: Formats the request payload, combining prompt text with separate style reference URLs (`style_ref_urls`) and subject reference URLs (`ref_urls`) [backend/app/services/tokenfree_image.py:42-62]().
- `extract_tokenfree_image_url()`: Parses HTML `<img>` tags, raw URLs, or JSON response structures to retrieve the generated artifact link [backend/app/services/tokenfree_image.py:65-95]().
- **Prompt Softening (`seedream_text_soften.py`)**: Sanitizes user input text (e.g., replacing sensitive historical terms or alcohol references) to prevent `InputTextSensitive` rejections while preserving structural prefixes like turnaround templates [backend/app/services/seedream_text_soften.py:10-149]().

### Video Client (`tokenfree_video.py`)
Translates native Ark video task requests into OpenAI Videos compatible endpoints (`POST /v1/videos`, `GET /v1/videos/:id`) [backend/app/services/tokenfree_video.py:1-5]().
- `remap_video_path()`: Rewrites Ark paths like `/contents/generations/tasks` to `/videos` when operating under TokenFree [backend/app/services/tokenfree_video.py:36-43]().
- `wrap_seedance_payload_for_newapi()`: Reorganizes Seedance generation payloads, mapping content arrays into `metadata.input`, capping reference images at `MAX_REFERENCE_IMAGES`, and segregating first-frame, last-frame, and multi-reference image roles [backend/app/services/tokenfree_video.py:70-176]().

### Audio Client (`tokenfree_audio.py`)
Handles text-to-speech routing, mapping legacy model identifiers to Qwen/Omni or Gemini TTS models, and extracting binary audio payload streams from chat completions or SSE chunks [backend/app/services/tokenfree_audio.py:28-41]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_IMG["Image Request (Seedream)"]
        NL_VID["Video Request (Seedance)"]
        NL_AUD["Audio Request (TTS)"]
    end
    subgraph CodeEntitySpace
        CE_IMG["tokenfree_image.build_tokenfree_image_body"] --> CE_API1["POST /v1/responses"]
        CE_VID["tokenfree_video.wrap_seedance_payload_for_newapi"] --> CE_API2["POST /v1/videos"]
        CE_AUD["tokenfree_audio.extract_chat_audio_bytes"] --> CE_API3["Chat/Omni Stream"]
        NL_IMG --> CE_IMG
        NL_VID --> CE_VID
        NL_AUD --> CE_AUD
    end
```
*Figure 3: Natural Language to Code Entity Space: Upstream Capability Routing*

Sources: `backend/app/services/tokenfree_image.py:42-95]`, `backend/app/services/tokenfree_video.py:36-176]`, `backend/app/services/tokenfree_audio.py:28-41]`, `backend/app/services/seedream_text_soften.py:10-150`()

---

## 4. Task Polling & Error Handling

Asynchronous generation workflows rely on polling task identifiers until terminal states are reached.
- **Success Statuses**: Evaluated against `VIDEO_SUCCESS_STATUSES` (`succeeded`, `success`, `completed`, `complete`) [backend/app/services/tokenfree_video.py:19-21]().
- **Failure Statuses**: Evaluated against `VIDEO_FAILED_STATUSES` (`failed`, `cancelled`, `canceled`, `expired`, `failure`) [backend/app/services/tokenfree_video.py:21]().
- `is_tokenfree_image_task_failed()`: Inspects HTTP 200 responses for internal `status: failed` payloads lacking output blocks [backend/app/services/tokenfree_image.py:110-125]().
- `_raise_seedream_http_error()`: Translates upstream API errors (such as `AccountOverdueError` or sensitivity violations) into localized user-facing `RuntimeError` messages [backend/app/services/ark.py:106-141]().

Sources: `backend/app/services/ark.py:106-141]`, `backend/app/services/tokenfree_image.py:110-154]`, `backend/app/services/tokenfree_video.py:18-22`()

---

# Page: Logical Model Routing & Catalogs

# Logical Model Routing & Catalogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/components/settings/RoutingSettingsPanel.tsx
- backend/app/services/drama/asset_video.py
- backend/app/services/drama/seedream_options.py
- backend/app/services/logical_model_router.py
- backend/app/services/media_catalog.py
- backend/app/services/media_model_presets.py
- backend/app/services/model_routing_config.py
- backend/app/services/model_settings.py
- backend/app/services/seedance_image_aspect.py
- backend/app/services/seedance_resolutions.py
- backend/app/services/upstream_model_catalog.py
- backend/tests/test_media_catalog_validation.py
- backend/tests/test_seedance_image_aspect.py
- frontend/src/api.ts
- frontend/src/pages/drama/EpisodeEditHeaderControls.tsx
- frontend/src/pages/drama/EpisodeEditPage.tsx

</details>



## Purpose and Scope
This document details the AI model gateway and routing architecture within PRINTFILM. It covers secret encryption and runtime persistence in `model_settings.py`, logical-to-physical model resolution in `logical_model_router.py`, frontend/backend media catalog generation in `media_catalog.py`, and aspect ratio clamping mechanisms in `seedance_image_aspect.py`.

---

## 1. Model Settings Encryption & Persistence
PRINTFILM manages upstream model channels and system settings with encrypted persistence in the relational database. Sensitive fields (such as `api_key`) are encrypted symmetrically using Python's `cryptography.fernet.Fernet` derived from the application's `secret_key` [backend/app/services/model_settings.py:11-64]().

### Encryption and Runtime Overlay Flow
The encryption layer intercepts configuration writes, storing tokens prefixed with `enc:` [backend/app/services/model_settings.py:45-70](). During runtime, cached snapshots (`RoutingSnapshot`) and flat configuration overlays (`_overlay`) maintain low-latency lookups without querying the database per inference request [backend/app/services/model_settings.py:50-109]().

```mermaid
graph TD
    subcode ["Natural Language Space to Code Entity Space"]
    AdminPanel["Admin Routing Settings Panel"] -->|PATCH /api/admin/settings/routing| ModelSettingsSvc["backend/app/services/model_settings.py"]
    ModelSettingsSvc -->|Encrypt Secret| FernetCrypto["_encrypt_secret() / _fernet()"]
    FernetCrypto -->|Store Prefixed Token| DBRow["AppSettings DB Row"]
    DBRow -->|Load on Boot/Refresh| DecryptSvc["_decrypt_secret()"]
    DecryptSvc -->|Populate Snapshot| RoutingSnapshot["RoutingSnapshot dataclass"]
    RoutingSnapshot -->|Expose Overlay| OverlayDict["get_overlay_dict()"]
end
```
*Sources: [backend/app/services/model_settings.py:5-109](), [admin/src/components/settings/RoutingSettingsPanel.tsx:105-141]()*

---

## 2. Logical Model Routing Engine
Upstream capabilities are decoupled from physical provider endpoints via `logical_model_router.py`. When a task requests a logical model (e.g., `seedance-2.5` or `seedream-5-0-pro`), the router resolves it to an available channel based on priority, weight, and health status [backend/app/services/logical_model_router.py:45-158]().

### Candidate Resolution & Failover
If a requested model is unavailable, `resolve_logical_model_candidates` attempts direct channel matching [backend/app/services/logical_model_router.py:80-88]() or falls back to the first available model matching the same capability [backend/app/services/logical_model_router.py:89-102]().

```mermaid
graph TD
    subcode ["Logical Routing Decision Flow"]
    Req["resolve_logical_model_candidates(capability, requested_model_id)"] --> CheckLogical["Match enabled logical model"]
    CheckLogical -->|Found| EvalRoutes["_routes_for_logical_model() sorted by priority/weight"]
    CheckLogical -->|Not Found| CheckDirect["_direct_channel_routes() exact upstream match"]
    EvalRoutes -->|Valid Routes| ReturnCandidates["Return List[ResolvedModelRoute]"]
    CheckDirect -->|Valid Routes| ReturnCandidates
    EvalRoutes -->|Empty / Failed| FallbackCap["Fallback to first active model of same capability"]
    FallbackCap --> ReturnCandidates
end
```
*Sources: [backend/app/services/logical_model_router.py:45-115]()*, [backend/app/services/model_routing_config.py:122-187]()*

---

## 3. Media Catalogs & Preset Resolutions
The media catalog aggregates valid image and video models for the frontend studio interfaces (`MediaModelsCatalog`) [frontend/src/api.ts:200-207](). The backend service `build_media_catalog` merges active logical models, channel configurations, and built-in preset definitions [backend/app/services/media_catalog.py:71-150]().

### Model Capability & Parameter Metadata
Each entry in the media catalog includes supported resolutions, allowed aspect ratios, duration bounds, and display metadata resolved via `model_generation_options` [backend/app/services/media_catalog.py:48-68]() and `preset_display_meta` [backend/app/services/media_catalog.py:21-24]().

| Capability | Catalog Field | Source Function / Module | Description |
| :--- | :--- | :--- | :--- |
| **Image** | `allowed_aspect_ratios` | `model_generation_options()` [backend/app/services/media_catalog.py:51-55]() | Permitted dimension ratios for Seedream (e.g. `16:9`, `9:16`, `1:1`) |
| **Video** | `duration_min` / `duration_max` | `video_duration_bounds()` [backend/app/services/media_catalog.py:65-66]() | Clamped shot duration bounds (seconds) |
| **Video** | `allowed_resolutions` | `allowed_video_resolutions()` [backend/app/services/media_catalog.py:62]() | Resolution options (e.g. `720p`, `1080p`) |

*Sources: [backend/app/services/media_catalog.py:12-68]()*, [frontend/src/api.ts:180-207]()*

---

## 4. Aspect Ratio Handling & Clamping
Upstream video generators like Seedance strictly enforce reference image aspect ratios within an allowable range (`[0.40, 2.50]`, with a safe margin of `[0.41, 2.49]`) [backend/app/services/seedance_image_aspect.py:17-21](). Images exceeding these bounds cause API rejections [backend/app/services/seedance_image_aspect.py:1]().

### Automatic Padding Workflow
When an input image or reference asset falls outside the safe aspect ratio boundary, `target_canvas_for_seedance_ar` computes a letterboxed canvas size without cropping [backend/app/services/seedance_image_aspect.py:25-39](). `pad_image_to_seedance_ar` executes an FFmpeg padding operation to center the image on a black background [backend/app/services/seedance_image_aspect.py:123-161]().

```mermaid
graph TD
    subcode ["Reference Image Aspect Ratio Clamping"]
    InputImg["ensure_seedance_compatible_image_url(image_url)"] --> ReadSize["read_image_size(local_path)"]
    ReadSize --> CalcAR["target_canvas_for_seedance_ar(width, height)"]
    CalcAR -->|AR within 0.41 - 2.49| PassThrough["Return Original URL / Path"]
    CalcAR -->|AR out of bounds| FfmpegPad["_run_ffmpeg_pad() with black padding"]
    FfmpegPad --> VerifyAR["Validate new dimensions"]
    VerifyAR --> Republish["republish_url(padded_local_path)"]
    Republish --> ReturnPadded["Return Public Padded Image URL"]
end
```
*Sources: [backend/app/services/seedance_image_aspect.py:25-207]()*, [backend/tests/test_seedance_image_aspect.py:1-47]()*

---

# Page: Prompting, Style Lock & Content Safety

# Prompting, Style Lock & Content Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/ark.py
- backend/app/services/drama/generation_prompt.py
- backend/app/services/drama/visual_prompt.py
- backend/app/services/seedream_text_soften.py
- backend/app/services/style_lock.py
- backend/tests/test_seedance_cg_retry.py
- backend/tests/test_seedream_text_soften.py

</details>



## Purpose and Scope
This page details the prompting pipeline, style locking mechanisms, and content safety fallbacks used within the PRINTFILM AI generation gateway. It covers how natural language descriptions are transformed into structured generation prompts, how sensitive terms are softened to prevent upstream content blocks (`InputTextSensitive`), how style and character consistency are enforced across shots via `style_lock.py`, and how errors from upstream providers like Volcengine Ark and TokenFree are intercepted and handled.

Sources: `backend/app/services/seedream_text_soften.py:1-150` [backend/app/services/seedream_text_soften.py](), `backend/app/services/style_lock.py:1-203` [backend/app/services/style_lock.py](), `backend/app/services/ark.py:1-142` [backend/app/services/ark.py]()

---

## 1. Seedream Text Softening & Automatic Retries

When user inputs or asset descriptions trigger upstream content filters (e.g., historical figures, sensitive professions, or alcohol references), the platform applies multi-stage text softening and fallback strategies without losing structural layout integrity (such as multi-view character boards).

- **Term Substitution**: `_replace_sensitive_terms()` scans the user body for politically or socially sensitive keywords (such as specific historical figures, child designations, or alcohol) and maps them to neutral equivalents (`backend/app/services/seedream_text_soften.py:81-86`) [backend/app/services/seedream_text_soften.py]().
- **Structure Preservation**: `split_seedream_structure_prompt()` separates structural prefixes (e.g., turnaround design sheets) from the user-supplied body so that softening only alters the core content description (`backend/app/services/seedream_text_soften.py:90-96`) [backend/app/services/seedream_text_soften.py]().
- **Progressive Retries**: If primary generation fails due to content policies, `compact_seedream_prompt_for_retry()` applies a simplified turnaround prefix (`backend/app/services/seedream_text_soften.py:118-122`) [backend/app/services/seedream_text_soften.py](). If that also fails, `style_only_seedream_prompt_for_retry()` strips specific traits down to pure style and generic robes (`backend/app/services/seedream_text_soften.py:125-150`) [backend/app/services/seedream_text_soften.py]().

```mermaid
graph TD
    UserPrompt["User Prompt Input"] --> Split["split_seedream_structure_prompt()"]
    Split --> Body["Extract User Body"]
    Body --> Soften["_replace_sensitive_terms()"]
    Softened --> Rebuild["soften_seedream_input_text()"]
    Rebuild --> UpstreamCall["ArkGateway HTTP Request"]
    UpstreamCall -->|InputTextSensitive Error| Retry1["compact_seedream_prompt_for_retry()"]
    Retry1 --> UpstreamCall2["ArkGateway Retry"]
    UpstreamCall2 -->|Still Failed| Retry2["style_only_seedream_prompt_for_retry()"]
```
*Diagram 1: Natural Language Space to Code Entity Space — Seedream Softening & Retry Pipeline*

Sources: `backend/app/services/seedream_text_soften.py:1-150` [backend/app/services/seedream_text_soften.py](), `backend/app/services/ark.py:106-142` [backend/app/services/ark.py]()

---

## 2. Visual Prompt Generation & Asset Structuring

Asset generation prompts for characters, scenes, props, and materials are assembled using strict layout prefixes defined in `generation_prompt.py` and validated/expanded via rules or LLM helpers in `visual_prompt.py`.

- **Prefix Enforcement**: `build_generation_prompt()` inspects the asset type (`character`, `scene`, `prop`, `material`) and prepends strict structural guidelines such as `CHARACTER_PROMPT_PREFIX` or `SCENE_PROMPT_PREFIX` (`backend/app/services/drama/generation_prompt.py:88-111`) [backend/app/services/drama/generation_prompt.py]().
- **Weak Prompt Detection**: `is_weak_visual_prompt()` detects if a prompt is too short, relies on generic placeholders, or matches template markers, triggering fallback generation (`backend/app/services/drama/visual_prompt.py:95-112`) [backend/app/services/drama/visual_prompt.py]().
- **Style Injection**: `append_style_prompt()` appends project-specific visual styles while enforcing that structural constraints override style drift (`backend/app/services/drama/generation_prompt.py:68-85`) [backend/app/services/drama/generation_prompt.py]().

```mermaid
graph TD
    RawInput["Raw Asset Prompt"] --> BuildPrompt["build_generation_prompt()"]
    BuildPrompt --> CheckType{Asset Type?}
    CheckType -->|character| CharPrefix["CHARACTER_PROMPT_PREFIX"]
    CheckType -->|scene| ScenePrefix["SCENE_PROMPT_PREFIX"]
    CheckType -->|prop| PropPrefix["PROP_PROMPT_PREFIX"]
    CheckType -->|material| MatPrefix["MATERIAL_PROMPT_PREFIX"]
    CharPrefix --> AppendStyle["append_style_prompt()"]
    ScenePrefix --> AppendStyle
    PropPrefix --> AppendStyle
    MatPrefix --> AppendStyle
    AppendStyle --> FinalPrompt["Structured Seedream Prompt"]
```
*Diagram 2: Natural Language Space to Code Entity Space — Generation Prompt Structuring*

Sources: `backend/app/services/drama/generation_prompt.py:1-112` [backend/app/services/drama/generation_prompt.py](), `backend/app/services/drama/visual_prompt.py:84-112` [backend/app/services/drama/visual_prompt.py]()

---

## 3. Style Lock & Consistency Management

To prevent visual drift across shots and maintain character integrity, `style_lock.py` provides deterministic prompt rewriting and consistency mode evaluation.

- **Drift Removal**: `strip_style_drift()` removes conflicting style markers depending on whether the template is photoreal or illustration-based (`backend/app/services/style_lock.py:38-42`) [backend/app/services/style_lock.py]().
- **Lock Blocks**: `strip_lock_blocks()` strips internal locking syntax for clean UI presentation or storage (`backend/app/services/style_lock.py:45-75`) [backend/app/services/style_lock.py]().
- **Locked Prompt Assembly**: `build_locked_image_prompt()` combines style prefixes, character bibles, and scene text into a cohesive Seedream prompt with mandatory constraints (`backend/app/services/style_lock.py:78-116`) [backend/app/services/style_lock.py]().
- **Consistency Modes**: `template_consistency_mode()` evaluates template configurations to determine if the project runs under `character`, `style`, or `diverse` modes (`backend/app/services/style_lock.py:134-152`) [backend/app/services/style_lock.py]().

Sources: `backend/app/services/style_lock.py:1-203` [backend/app/services/style_lock.py]()

---

## 4. Content Safety, Fallbacks & Error Handling

Upstream errors are caught and parsed into user-friendly diagnostic messages within `ark.py`.

- **HTTP Error Translation**: `_raise_seedream_http_error()` inspects status codes and response bodies (`backend/app/services/ark.py:106-141`) [backend/app/services/ark.py]().
- **Account Overdue Handling**: Detects `AccountOverdueError` from upstream Ark and raises a clear administrative billing notice (`backend/app/services/ark.py:115-119`) [backend/app/services/ark.py]().
- **Sensitive Content Catching**: Identifies `InputTextSensitive` or `InputTextSensitiveContentDetected` and prompts the user to revise sensitive wording (`backend/app/services/ark.py:128-140`) [backend/app/services/ark.py]().
- **Timeout Management**: `_upstream_timeout()` and `reraise_upstream_timeout()` wrap `httpx` timeouts to distinguish between connection failures and long generation waits (`backend/app/services/ark.py:85-103`) [backend/app/services/ark.py]().

Sources: `backend/app/services/ark.py:1-142` [backend/app/services/ark.py]()

---

# Page: Text-to-Speech & Voices

# Text-to-Speech & Voices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/drama/voice_prompt.py
- backend/app/services/drama/voice_reference_audio.py
- backend/app/services/drama/voice_synthesis.py
- backend/app/services/voices.py
- backend/tests/test_tts_speaker_gender.py
- backend/tests/test_voice_reference_audio.py
- backend/tests/test_voice_synthesis.py
- docs/SHOT_SPLITTING.md
- frontend/src/lib/dramaEpisodeScriptValidate.ts

</details>



## Purpose and Scope
This page documents the text-to-speech (TTS) and voice asset management subsystem within Printfilm. The subsystem handles selectable TTS voice catalogs (Volcengine openspeech and template aliases), rule-based and LLM-driven voice prompt generation, voice design synthesis via Volcengine APIs, edge-tts fallback routines, and reference audio normalization (duration trimming and padding) required for Seedance video generation (`reference_audio`).

Sources: `backend/app/services/voices.py`, `backend/app/services/drama/voice_synthesis.py`, `backend/app/services/drama/voice_prompt.py`, `backend/app/services/drama/voice_reference_audio.py`

---

## 1. Voice Catalog & Preset Architecture
The platform defines selectable voice presets, speaker gender inference rules, template aliases, and role-based matching rules in `backend/app/services/voices.py`. 

### Key Structures and Functions
* `VOICE_PRESETS`: List of dictionaries containing voice metadata (`id`, `label`, `gender`, `speaker`) mapping UI voice identifiers to Volcengine openspeech speaker IDs [backend/app/services/voices.py:9-70]().
* `DRAMA_SPEAKER_RULES`: Rule sets containing keyword groups used to map character profile descriptions to distinct speakers, preventing all characters from sharing the same voice line [backend/app/services/voices.py:73-136]().
* `EDGE_TTS_BY_SPEAKER`: Mapping dictionary binding Volcengine openspeech speakers to specific Microsoft Azure / `edge-tts` neural voice identifiers (e.g., `zh-CN-YunxiNeural`, `zh-CN-XiaoxiaoNeural`) [backend/app/services/voices.py:145-156]().
* `infer_speaker_gender(speaker)`: Safely checks speaker prefix patterns (`zh_female_`, `saturn_female`, `zh_male_`, `saturn_male`) to resolve gender without substring collisions [backend/app/services/voices.py:173-182]().
* `edge_tts_voice_for_speaker(speaker)`: Resolves an appropriate `edge-tts` fallback voice based on the target speaker mapping or gender hints [backend/app/services/voices.py:185-199]().

### Diagram: Voice Routing and Preset Resolution Map
```mermaid
graph TD
  UI["UI / Template Request"] -->|resolve_speaker| Router["backend/app/services/voices.py:resolve_speaker"]
  Router --> Presets["VOICE_PRESETS / VOICE_ALIASES"]
  Presets --> Speaker["Openspeech Speaker ID"]
  Speaker --> GenderCheck["infer_speaker_gender()"]
  GenderCheck --> EdgeFallback["edge_tts_voice_for_speaker()"]
  EdgeFallback --> Azure["edge-tts Neural Voice"]
```
Sources: `backend/app/services/voices.py`

---

## 2. Voice Prompt Generation & LLM Integration
Character assets can automatically generate voice configuration descriptions using large language models (`backend/app/services/drama/voice_prompt.py`).

### Key Functions and Prompt Structure
* `VOICE_PROMPT_SYSTEM`: System instruction prompt enforcing a 50–120 character Chinese description focusing on age, gender, timbre, speed, and emotional baseline [backend/app/services/drama/voice_prompt.py:16-23]().
* `build_character_voice_context(asset, summary_char)`: Assembles metadata fields from `DramaAsset.params` and episode script summaries into a structured text block [backend/app/services/drama/voice_prompt.py:39-72]().
* `normalize_voice_prompt_text(raw)`: Strips quotes, excess whitespaces, and truncates raw LLM outputs to 200 characters [backend/app/services/drama/voice_prompt.py:76-80]().
* `fallback_voice_prompt(asset, summary_char)`: Rule-based fallback mechanism generating a default voice description if the LLM output is missing or too short [backend/app/services/drama/voice_prompt.py:84-114]().
* `suggest_voice_prompt_for_character(asset, project)`: Orchestrates context gathering, LLM chat invocation (`drama_chat_text`), prompt normalization, speaker inference (`infer_drama_speaker_from_prompt`), and sample line creation [backend/app/services/drama/voice_prompt.py:116-146]().

Sources: `backend/app/services/drama/voice_prompt.py`

---

## 3. Voice Synthesis & Volcengine / Edge-TTS Pipeline
The synthesis module (`backend/app/services/drama/voice_synthesis.py`) handles character sample line generation, voice design API calls, and asset persistence.

### Key Implementation Details
* `normalize_character_name(name)`: Strips suffixes like "音色", "的声音", or "语音" to recover clean character names [backend/app/services/drama/voice_synthesis.py:25-27]().
* `build_voice_sample_text(voice_prompt, character_name, short)`: Generates differentiated audition lines based on character keyword matching (e.g., leaders, elders, scholars, youths, crowds) ensuring adequate duration for reference audio requirements [backend/app/services/drama/voice_synthesis.py:37-65]().
* `_synthesize_via_voice_design(...)`: Resolves speaker slots from `volc_tts_voice_design_speaker_ids`, calls `design_voice`, and persists demo audio via storage services [backend/app/services/drama/voice_synthesis.py:81-126]().
* `synthesize_voice_asset(...)`: Primary workflow function that checks `voice_design_enabled`, attempts voice design synthesis, falls back to preset TTS / speaker cloning if errors occur, and updates asset parameters [backend/app/services/drama/voice_synthesis.py:127-188]().

### Diagram: Voice Synthesis & Fallback Data Flow
```mermaid
graph TD
  Input["synthesize_voice_asset()"] --> CheckDesign{"voice_design_enabled & not ark_mock"}
  CheckDesign -->|Yes| TryDesign["_synthesize_via_voice_design()"]
  TryDesign -->|Success| PersistAudio["persist_demo_audio()"]
  TryDesign -->|Exception| Fallback["Log Warning & Fallback to Preset TTS"]
  CheckDesign -->|No| Fallback
  PersistAudio --> Finalize["finalize_voice_reference_url()"]
  Fallback --> Finalize
```
Sources: `backend/app/services/drama/voice_synthesis.py`, `backend/app/services/voices.py`

---

## 4. Reference Audio Duration Management & Trimming
Seedance video generation models enforce strict duration boundaries on `reference_audio` inputs. These rules and utilities reside in `backend/app/services/drama/voice_reference_audio.py`.

### Duration Constraints & Constants
* `SEEDANCE_REFERENCE_AUDIO_MIN_SEC = 1.8`: Absolute API lower limit [backend/app/services/drama/voice_reference_audio.py:23]().
* `VOICE_REFERENCE_MIN_SEC = 2.0`: Local synthesis lower target incorporating safety margins [backend/app/services/drama/voice_reference_audio.py:25]().
* `SEEDANCE_REFERENCE_AUDIO_MAX_SEC = 30.0`: Absolute API upper limit [backend/app/services/drama/voice_reference_audio.py:27]().
* `VOICE_REFERENCE_TARGET_SEC = 15.0`: Post-synthesis truncation target [backend/app/services/drama/voice_reference_audio.py:29]().

### Key Functions
* `trim_audio_to_max(path, max_sec, dest)`: Invokes `ffmpeg` to truncate audio files exceeding maximum duration limits using `libmp3lame` [backend/app/services/drama/voice_reference_audio.py:33-67]().
* `pad_audio_to_min(path, min_sec, dest)`: Invokes `ffmpeg` with audio filters (`apad`) to pad short audio samples with silence, preventing API rejection [backend/app/services/drama/voice_reference_audio.py:71-108]().
* `finalize_voice_reference_url(url, project_id, asset_id, max_sec, min_sec)`: Probes local/remote audio duration, triggers padding if below `min_sec`, triggers truncation if above `max_sec`, and republishes the processed file to static storage [backend/app/services/drama/voice_reference_audio.py:150-186]().
* `patch_params_voice_url(params, url)`: Updates nested parameter dictionaries for asset `voiceAudio` and `canvas.voiceAudio` bindings [backend/app/services/drama/voice_reference_audio.py:190-200]().

Sources: `backend/app/services/drama/voice_reference_audio.py`, `backend/tests/test_voice_reference_audio.py`

---

# Page: Kepu (Short Video) Pipeline

# Kepu (Short Video) Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/projects.py
- backend/app/services/pipeline.py
- backend/tests/test_project_runtime_view.py
- frontend/src/lib/segmentDuration.ts
- frontend/src/pages/studio/StoryboardPage.tsx

</details>



The Kepu (Science/Short-Video) subsystem provides an end-to-end automated pipeline for generating template-driven science and short-video content from natural language topics. It handles topic expansion, script writing, segmented visual/video generation via Seedance, voice synthesis or native audio handling, and FFmpeg composition into a final deliverable.

For specific implementation details, refer to the following child pages:
- [Pipeline Stages & Project API](#4.1) — `run_pipeline` execution stages, REST API endpoints, Server-Sent Events (SSE) progress streams, regeneration hooks, and runtime view projections.
- [Segment Scripts & Seedance Prompt Building](#4.2) — Segment script formatting, `@duration` clamps (3–12s per segment, ≤30s per shot), production cues, and `build_seedance_prompt`.
- [FFmpeg Composition](#4.3) — `compose_project`, per-shot muxing, Ken Burns effect, dynamic subtitle generation, BGM mixing, and SIGTERM retry handling.

---

## Architecture & Pipeline Overview

The Kepu pipeline is orchestrated in-process and driven by the task execution platform (`backend/app/services/pipeline.py`). Projects move sequentially through distinct billing and generation phases: script generation, asset (image) creation, video generation, and final composition.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Topic["User Topic / Brief"]
        Expand["AI Expand Content\nbackend/app/api/projects.py"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Pipeline["run_pipeline\nbackend/app/services/pipeline.py"]
        Stages["Kepu Stages\nbackend/app/services/kepu_stages.py"]
        Segments["Segment Planning\nbackend/app/services/seedance_segments.py"]
        Composer["FFmpeg Composition\nbackend/app/services/ffmpeg_compose.py"]
    end

    Topic --> Expand
    Expand --> Pipeline
    Pipeline --> Stages
    Stages --> Segments
    Segments --> Composer
```

Sources:
- `backend/app/services/pipeline.py:1-50`
- `backend/app/api/projects.py:108-148`

---

## Pipeline Stages & Project API

Projects progress through a sequence of stages managed via REST endpoints in `backend/app/api/projects.py` and orchestrated by `run_pipeline`. Real-time progress is broadcast over SSE, and runtime view projection handles fallback states when active tasks modify project statuses.

For complete documentation on stage progression, project REST routes, SSE events, and regeneration endpoints, see [Pipeline Stages & Project API](#4.1).

```mermaid
graph TD
    Draft["ProjectStatus.DRAFT"] --> ScriptReady["ProjectStatus.SCRIPT_READY"]
    ScriptReady --> Imaging["ProjectStatus.IMAGING"]
    Imaging --> ImageReady["ProjectStatus.IMAGE_READY"]
    ImageReady --> Videoing["ProjectStatus.VIDEOING"]
    Videoing --> VideoReady["ProjectStatus.VIDEO_READY"]
    VideoReady --> Composing["ProjectStatus.COMPOSING"]
    Composing --> Done["ProjectStatus.DONE"]
```

Sources:
- `backend/app/api/projects.py:58-80`
- `backend/tests/test_project_runtime_view.py:1-52`

---

## Segment Scripts & Seedance Prompt Building

Kepu shots use structured segment scripts (`segment_script`) containing duration tags (`@duration:4`), production cues (`【字幕】`, `【BGM】`), and narration strings. The frontend and backend validate these durations to ensure single segments fall between 3 and 12 seconds, with total shot durations bounded at 30 seconds.

For details on parsing rules, clamp constraints, production cues, and `build_seedance_prompt`, see [Segment Scripts & Seedance Prompt Building](#4.2).

```mermaid
graph TD
    RawScript["Segment Script Text\nfrontend/src/lib/segmentDuration.ts"] --> Parse["parseSegmentScript\nbackend/app/services/seedance_segments.py"]
    Parse --> DurCheck["validateSegmentScriptDuration\n3s <= duration <= 12s\nsum <= 30s"]
    DurCheck --> PromptBuild["build_seedance_prompt"]
```

Sources:
- `frontend/src/lib/segmentDuration.ts:1-118`
- `backend/app/services/seedance_segments.py`

---

## FFmpeg Composition

Once all shot assets and audio tracks are generated, `compose_project` handles the final muxing stage. It applies Ken Burns effects to static images, overlays synchronized subtitles, mixes background music (BGM) with speech tracks, and automatically retries upon SIGTERM interruptions.

For comprehensive details on composition options, per-shot muxing, and error recovery, see [FFmpeg Composition](#4.3).

```mermaid
graph TD
    Shots["Shot Media Assets\nShotMedia"] --> Compose["compose_project\nbackend/app/services/ffmpeg_compose.py"]
    Compose --> KenBurns["Ken Burns / Pan-Zoom"]
    Compose --> Subtitles["Subtitle Overlay"]
    Compose --> BGM["BGM Mixing & Ducking"]
    Compose --> Final["Final Video Deliverable"]
```

Sources:
- `backend/app/services/pipeline.py:18-27`
- `backend/app/services/ffmpeg_compose.py`

---

# Page: Pipeline Stages & Project API

# Pipeline Stages & Project API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/projects.py
- backend/app/services/billing/estimates.py
- backend/app/services/kepu_continuity.py
- backend/app/services/kepu_stages.py
- backend/app/services/pipeline.py
- backend/tests/test_fragment_video_estimate.py
- backend/tests/test_kepu_continuity.py
- backend/tests/test_kepu_native_audio.py
- backend/tests/test_kepu_phase_billing.py
- backend/tests/test_project_runtime_view.py
- frontend/src/lib/segmentDuration.ts
- frontend/src/pages/studio/StoryboardPage.tsx

</details>



## Purpose and Scope

This page covers the execution mechanics, lifecycle stages, and REST APIs for project management within the Science/Short-Video (`Kepu`) subsystem. It details how the in-process execution pipeline (`backend/app/services/pipeline.py`) orchestrates generation stages, how the Projects REST API (`backend/app/api/projects.py`) manages resource state and runtime view projection, how billing phases are resolved (`backend/app/services/kepu_stages.py`), how inter-shot continuity is maintained (`backend/app/services/kepu_continuity.py`), and how segment scripts are parsed and validated on both frontend and backend (`frontend/src/lib/segmentDuration.ts`).

---

## 1. Projects REST API & Runtime View Projection

The Projects REST API serves as the primary gateway for users to create, modify, inspect, and execute video generation workflows. Projects encapsulate metadata, settings, and an ordered collection of shots (`Shot`).

### Runtime View Projection

To prevent status desynchronization between persistent database records and active asynchronous workers, projects utilize runtime view projection. When an owned project is retrieved via `_get_owned_project`, active tasks are queried from the task service and projected onto the project's status and progress fields [backend/app/api/projects.py:150-164]().

```mermaid
graph TD
    subgraph "API Layer"
        A["_get_owned_project"] --> B["list_active_tasks_for_owner"]
        A --> C["_project_runtime_view"]
        C --> D["ProjectStatus Override"]
    end
    subgraph "Database Layer"
        B --> E["TaskRun Table"]
        C --> F["Project Table"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F default;
```

**Sources:** `[backend/app/api/projects.py:150-164]()`

### Side-Task Protections and Edit Demotion

When modifications are performed on a project (such as updating shot narration, changing styles, or reordering shots), `_demote_after_edit` invalidates the final video URL and rolls back the project status to match its highest completed generation asset boundary (`script`, `assets`, `videos`, or `compose`) [backend/app/api/projects.py:58-79](). Additionally, `_ensure_side_task_allowed` blocks conflicting side-tasks while project-wide operations are active [backend/app/api/projects.py:181-196]().

```mermaid
graph TD
    NaturalSpace["User Modifies Shot or Narration"] --> CodeEntity["_demote_after_edit"]
    CodeEntity --> CheckPhase["resolve_kepu_billing_phase"]
    CheckPhase -->|script| RollbackScript["ProjectStatus.SCRIPT_READY / DRAFT"]
    CheckPhase -->|assets| RollbackAssets["ProjectStatus.SCRIPT_READY"]
    CheckPhase -->|videos| RollbackVideos["ProjectStatus.IMAGE_READY"]
    CheckPhase -->|compose| RollbackCompose["ProjectStatus.VIDEO_READY"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class NaturalSpace,CodeEntity,CheckPhase,RollbackScript,RollbackAssets,RollbackVideos,RollbackCompose default;
```

**Sources:** `[backend/app/api/projects.py:58-79](), [backend/app/api/projects.py:181-196]()`

---

## 2. Pipeline Orchestration & Billing Phases

The pipeline execution logic drives the progression from topic expansion to script generation, asset generation (images, TTS audio), video generation (Seedance), and final FFmpeg composition.

### Kepu Stage Resolution

Progress through a Kepu project is governed by stage evaluation rules defined in `backend/app/services/kepu_stages.py`. The function `resolve_kepu_billing_phase` inspects the state of shots, image URLs, audio files, and native audio configurations to determine the current execution and billing phase [backend/app/services/kepu_stages.py:70-82]().

| Phase Name | Condition / Prerequisite | Target Artifacts |
| :--- | :--- | :--- |
| `script` | `shots` collection is empty. | Project Title & Script Generation via LLM (`ArkGateway`). |
| `assets` | Images missing on any shot, or audio not ready. | Single-shot images (Seedream) & TTS / full narration audio. |
| `videos` | Images/Audio ready, but video URLs missing and not skipped. | Video generation via Seedance (or static fallback on privacy skip). |
| `compose` | All shots have valid images, audio, and video assets. | Muxed final video composition (`compose_project`). |

**Sources:** `[backend/app/services/kepu_stages.py:70-82]()`

---

## 3. Shot Continuity & Inter-Shot References

To maintain visual and narrative consistency across adjacent shots in a video project, the continuity engine (`backend/app/services/kepu_continuity.py`) builds reference graphs for image generation and video animation.

### Continuity Resolution Functions

- `previous_shot`: Locates the immediate predecessor shot sorted by `shot_no` [backend/app/services/kepu_continuity.py:11-19]().
- `previous_usable_shot`: Walks backwards to locate the nearest shot possessing a valid static or last-frame reference [backend/app/services/kepu_continuity.py:22-31]().
- `image_refs_for_shot`: Prepends the previous shot's public static image URL to the generation reference list for downstream Seedream calls [backend/app/services/kepu_continuity.py:101-107]().
- `video_extra_refs_for_shot`: Extracts the previous shot's last-frame reference (falling back to still images) for Seedance video conditioning [backend/app/services/kepu_continuity.py:110-113]().

```mermaid
graph TD
    subgraph "Continuity Engine"
        A["previous_usable_shot"] --> B["shot_image_ref"]
        A --> C["shot_last_frame_ref"]
        B --> D["image_refs_for_shot"]
        C --> E["video_extra_refs_for_shot"]
    end
    subgraph "Upstream Gateway"
        D --> F["Seedream Image Generation"]
        E --> G["Seedance Video Generation"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G default;
```

**Sources:** `[backend/app/services/kepu_continuity.py:11-31](), [backend/app/services/kepu_continuity.py:101-113]()`

---

## 4. Segment Scripts & Frontend Validation

Segment scripts structure each shot into time-bounded beats using `@duration` tags, subtitle cues (`SUBTITLE_CUE`), and background music instructions (`backend/app/services/segment_script` or `frontend/src/lib/segmentDuration.ts`).

### Duration Constraints and Validation

The frontend and backend validate segment scripts against strict bounds:
- **Minimum segment duration (`SEGMENT_DURATION_MIN`)**: `3` seconds [frontend/src/lib/segmentDuration.ts:7]()
- **Maximum segment duration (`SEGMENT_DURATION_MAX`)**: `12` seconds [frontend/src/lib/segmentDuration.ts:10]()
- **Maximum shot duration (`SHOT_DURATION_MAX`)**: `30` seconds aggregate per shot [frontend/src/lib/segmentDuration.ts:13]()

```mermaid
graph TD
    ScriptInput["Segment Script Text"] --> Extract["extractDurations"]
    Extract --> Sum["sumDuration"]
    Sum --> CheckBounds{"Duration within 3s-12s and Total <= 30s?"}
    CheckBounds -->|Yes| Valid["Validation Successful"]
    CheckBounds -->|No| Invalid["Validation Error / Message"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class ScriptInput,Extract,Sum,CheckBounds,Valid,Invalid default;
```

**Sources:** `[frontend/src/lib/segmentDuration.ts:7-13](), [frontend/src/lib/segmentDuration.ts:86-118]()`

---

# Page: Segment Scripts & Seedance Prompt Building

# Segment Scripts & Seedance Prompt Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/drama/build_fragments.py
- backend/app/services/ffmpeg_compose.py
- backend/app/services/seedance_segments.py
- backend/tests/test_seedance_prompt_sanitize.py
- backend/tests/test_seedance_segments.py
- docs/EPISODE_RULES.md
- docs/SEEDANCE_2_5.md
- frontend/src/components/drama/SeedanceRulesModal.tsx
- frontend/src/pages/drama/canvas/CanvasAssetNode.tsx
- frontend/src/pages/drama/canvas/CanvasStore.tsx
- frontend/src/pages/drama/canvas/canvas.css

</details>



## Purpose & Scope

This page covers the technical implementation of **segment scripts**, **duration clamping rules**, **production cue normalization**, and **Seedance prompt building** within the PRINTFILM platform. These modules bridge high-level screenplays and user-defined production intent into structured, multi-modal payloads required by upstream AI video generation models (specifically Seedance 2.5).

Sources: `backend/app/services/seedance_segments.py:1-5` [backend/app/services/seedance_segments.py:1-5](), `docs/EPISODE_RULES.md:1-25` [docs/EPISODE_RULES.md:1-25]()

---

## 1. Segment Script Format & Beat Structure

A segment script (`segment_script`) breaks a single video shot down into granular temporal **beats** (`SegmentBeat`), interleaving visual descriptions, dialogue, and narration lines with explicit duration tokens (`@duration:N`) and production metadata directives.

### Key Format Components
* **Duration Tokens**: `\d{2}:\d{2}-\d{2}:\d{2}` or `@duration:N` denoting the duration of each structural block in seconds [backend/app/services/seedance_segments.py:20-65]().
* **Voice & Visual Prefixes**: Prefixes such as `【画面·无配音仅环境音】`, `【对白·慢速清晰·同步字幕】`, and `【旁白·自然语速·同步字幕】` dictate how the upstream model handles text-to-speech, audio mixing, and subtitle burning [backend/app/services/seedance_segments.py:22-28]().
* **Production Metadata Cues**: Headers like `【强制约束：音频、字幕与配乐】` and background music mood specifications (`【BGM：...】`) [backend/app/services/seedance_segments.py:37-39]().

```mermaid
graph TD
    sub5["Natural Language Script Input"] --> parse["parse_beats_from_llm_shot() in seedance_segments.py"]
    parse --> beats["List of SegmentBeat Objects"]
    beats --> build["build_segment_script()"]
    build --> rawScript["Raw segment_script String"]
    rawScript --> timeRanges["replace_duration_with_time_ranges()"]
    timeRanges --> finalPayload["Time-Stamped Script (00:00-00:04)"]

    style parse fill:#fff,stroke:#333,stroke-width:1px
    style build fill:#fff,stroke:#333,stroke-width:1px
    style timeRanges fill:#fff,stroke:#333,stroke-width:1px
```
**Diagram 1: Segment Script Parsing and Transformation Pipeline**
Sources: `backend/app/services/seedance_segments.py:20-65` [backend/app/services/seedance_segments.py:20-65](), `backend/tests/test_seedance_segments.py:24-43` [backend/tests/test_seedance_segments.py:24-43]()

---

## 2. Duration Clamps & Timing Rules

To prevent model hallucination, awkward pacing, or rendering failures during upstream video generation, strict duration clamps are enforced across segments, shots, and overall episodes.

### Duration Constraints Table

| Entity / Level | Min Duration (s) | Max Duration (s) | Code Reference & Constants |
| :--- | :--- | :--- | :--- |
| **Segment Beat (`@duration`)** | `3` | `12` | `SEGMENT_DURATION_MIN`, `SEGMENT_DURATION_MAX` [backend/app/services/seedance_segments.py:13-14]() |
| **Shot / Fragment (`DramaFragment`)** | `4` | `30` | `SHOT_DURATION_MIN`, `SHOT_DURATION_MAX` [backend/app/services/seedance_segments.py:15-16]() |
| **Kepu Full-Shot Limit** | — | `12` | `KEPU_FULL_SHOT_DURATION_MAX` (avoids 16–20s single-shot drag) [backend/app/services/seedance_segments.py:17-18]() |
| **Drama Fragment Soft Limit** | — | `15` | `FRAGMENT_SOFT_MAX` in `build_fragments.py` [backend/app/services/seedance_segments.py:38]() |

* **Narration Padding**: Narration blocks undergo character-count estimation via `estimate_narration_duration()`. If an LLM returns an unrealistically short duration for a long narration text, the duration is padded upward while respecting the segment maximums [backend/tests/test_seedance_segments.py:80-114]().

Sources: `backend/app/services/seedance_segments.py:13-19` [backend/app/services/seedance_segments.py:13-19](), `docs/EPISODE_RULES.md:33-41` [docs/EPISODE_RULES.md:33-41]()

---

## 3. Production Cues & Normalization

Scripts authored by users or generated by LLMs frequently contain legacy terminology, misclassified voice lines, or formatting inconsistencies. The platform executes rigorous pre-submission normalization via functions in `seedance_segments.py` and `build_fragments.py`.

### Sanitization & Rewriting Functions
* `normalize_kepu_subtitle_cue()`: Replaces legacy subtitle cues with `【字幕：后期叠旁白字幕，简体中文逐句同步】` [backend/app/services/seedance_segments.py:101-107]().
* `normalize_drama_subtitle_cue()`: Standardizes drama subtitles to `【字幕：底部居中·简体中文·逐句轮换·与口播同步】` [backend/app/services/seedance_segments.py:110-116]().
* `rewrite_misclassified_visual_voice_lines()`: Inspects lines prefixed with dialogue/narration tags that actually describe visual background (e.g. `空镜：...`) and rewrites them into pure visual prefixes (`【画面·无配音仅环境音】`) to prevent the model from awkwardly synthesizing speech or burning inappropriate subtitles [backend/app/services/seedance_segments.py:177-209](), [backend/tests/test_seedance_segments.py:151-176]().
* `rewrite_character_vo_voice_lines()`: Corrects actor Voice-Over (`vo`) lines mislabelled as third-person narration into proper dialogue or inner monologue lines [backend/app/services/seedance_segments.py:177-209]().

Sources: `backend/app/services/seedance_segments.py:101-209` [backend/app/services/seedance_segments.py:101-209](), `backend/tests/test_seedance_segments.py:151-202` [backend/tests/test_seedance_segments.py:151-202]()

---

## 4. Building Seedance Prompts (`build_seedance_prompt`)

Once scripts are normalized and timed, `build_seedance_prompt()` and `build_seedance_content_items()` assemble the definitive payload for upstream AI gateways (such as Volcengine Ark) [backend/tests/test_seedance_segments.py:45-64](), [backend/tests/test_seedance_prompt_sanitize.py:3-10]().

### Prompt Assembly Order
1. **Video Style Constraint**: `【强制约束：视频画面风格】` injected with project-level artistic style descriptions [backend/tests/test_seedance_segments.py:53-57]().
2. **Audio, Subtitle & BGM Constraint**: `【强制约束：音频、字幕与配乐】` constructed dynamically depending on whether the shot contains voiceover or is purely visual [backend/tests/test_seedance_segments.py:58-64]().
3. **Asset References**: Resolves `@asset:ID` tokens in the text body to descriptive references (e.g. `阿词（参考图2）`), ensuring names adjacent to asset tokens are not redundantly duplicated [backend/tests/test_seedance_prompt_sanitize.py:69-87]().
4. **Time-Range Replacement**: Converts `@duration:N` tokens into absolute time intervals (e.g., `00:00-00:05`) [backend/app/services/seedance_segments.py:38-40]() [backend/tests/test_seedance_segments.py:24-43]().

```mermaid
graph TD
    script["Raw Script & Assets"] --> sanitize["rewrite_misclassified_visual_voice_lines()"]
    sanitize --> prodSec["build_seedance_production_section()"]
    prodSec --> promptText["build_seedance_prompt_text()"]
    promptText --> contentItems["build_seedance_content_items()"]
    contentItems --> arkGateway["ArkGateway / Upstream Seedance API"]

    style sanitize fill:#fff,stroke:#333,stroke-width:1px
    style prodSec fill:#fff,stroke:#333,stroke-width:1px
    style promptText fill:#fff,stroke:#333,stroke-width:1px
    style contentItems fill:#fff,stroke:#333,stroke-width:1px
    style arkGateway fill:#fff,stroke:#333,stroke-width:1px
```
**Diagram 2: Prompt Sanitization and Upstream Multimodal Payload Dispatch**
Sources: `backend/app/services/seedance_segments.py:177-209` [backend/app/services/seedance_segments.py:177-209](), `backend/tests/test_seedance_prompt_sanitize.py:3-11` [backend/tests/test_seedance_prompt_sanitize.py:3-11]()

---

# Page: FFmpeg Composition

# FFmpeg Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/ffmpeg_compose.py
- backend/app/services/seedance_segments.py
- backend/tests/test_kepu_oss_final_only.py
- backend/tests/test_match_fragments_generate.py
- backend/tests/test_seedance_segments.py
- frontend/src/pages/drama/canvas/CanvasAssetNode.tsx
- frontend/src/pages/drama/canvas/CanvasStore.tsx
- frontend/src/pages/drama/canvas/canvas.css

</details>



## Purpose and Scope
This page details the FFmpeg-based media composition subsystem (`backend/app/services/ffmpeg_compose.py` [backend/app/services/ffmpeg_compose.py:1]()) responsible for assembling individual shots, per-shot audio-video muxing, Ken Burns transformations on static images, subtitle burn-in, continuous background music (BGM) mixing, and process execution retries.

---

## 1. Composition Data Structures & Configuration

The composition pipeline is parameterized via dataclasses defined in `backend/app/services/ffmpeg_compose.py` [backend/app/services/ffmpeg_compose.py:37](). `ShotMedia` models individual shot attributes such as duration, narration text, and media paths [backend/app/services/ffmpeg_compose.py:38-47](), while `ComposeOptions` governs global compilation flags including aspect ratio, rendering mode, resolution presets, subtitle scale/layout, and BGM configuration [backend/app/services/ffmpeg_compose.py:49-69]().

```mermaid
graph TD
    subgraph "Data Entities"
    A["ShotMedia"] -->|"describes"| B["Shot Parameters (duration, narration, video_path, audio_path, image_path)"]
    C["ComposeOptions"] -->|"controls"| D["Global Settings (ratio, mode, resolution_mode, subtitle_layout, bgm_path)"]
    end
    
    Sources: backend/app/services/ffmpeg_compose.py:37-69
```
**Sources:** `backend/app/services/ffmpeg_compose.py:37-69`

---

## 2. Media Probing and Duration Allocation

Before muxing, the system evaluates asset properties using `ffprobe` wrappers to verify stream integrity and dimensions. Durations across shots are dynamically distributed based on text weights using `allocate_durations_by_narration()` [backend/app/services/ffmpeg_compose.py:71-97]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    PS["allocate_durations_by_narration"] -->|"weights by char count"| W["Character Weight Calculation"]
    W -->|"enforces min_shot"| C["Capped Durations"]
    CF["_probe_has_audio"] -->|"checks stream"| F1["ffprobe process"]
    PD["probe_duration"] -->|"reads format"| F2["ffprobe duration"]
    PVD["probe_video_dimensions"] -->|"parses stream"| F3["ffprobe width x height"]
    end

    Sources: backend/app/services/ffmpeg_compose.py:71-191
```
**Sources:** `backend/app/services/ffmpeg_compose.py:71-191`

---

## 3. Subtitles, Audio Muxing & BGM Mixing

The composition engine supports complex audio routing:
- **Per-Shot Muxing**: Combines generated Text-to-Speech (TTS) audio with video tracks or preserves native video audio when `prefer_video_audio` is set [backend/app/services/ffmpeg_compose.py:66-67]().
- **Silence Detection**: `is_near_silent_audio()` utilizes the `volumedetect` audio filter to determine if an audio track is effectively silent based on peak decibels [backend/app/services/ffmpeg_compose.py:193-215]().
- **Subtitles and Overlays**: Automatically strips punctuation from on-screen captions via `_CAPTION_PUNCT_RE` while retaining original TTS narration [backend/app/services/ffmpeg_compose.py:22-25](), applying layout configurations (`subtitle_layout`, `title_scale`, `sub_scale`) [backend/app/services/ffmpeg_compose.py:56-60]().

```mermaid
graph TD
    subgraph "Audio & Subtitle Processing"
    A1["Full Audio Track / TTS"] -->|"Mixes with"| BGM["BGM Path & Volume"]
    BGM -->|"Volume Filter"| AF["FFmpeg Audio Filter Graph"]
    S1["Shot Narration"] -->|"Punctuation Strip"| SUB["Subtitle Filter / Burn-in"]
    end

    Sources: backend/app/services/ffmpeg_compose.py:22-69, backend/app/services/ffmpeg_compose.py:193-215
```
**Sources:** `backend/app/services/ffmpeg_compose.py:22-69`, `backend/app/services/ffmpeg_compose.py:193-215`

---

## 4. Execution Resilience & Retries

FFmpeg subprocesses can encounter interruptions, such as system signals (`SIGTERM`). The module defines readable error messages like `FFMPEG_INTERRUPTED_MSG` to handle deployment restarts or killed processes gracefully by automatically triggering composition retries [backend/app/services/ffmpeg_compose.py:18-19]().

```mermaid
graph TD
    subgraph "Execution Flow"
    EX["Subprocess Execution"] -->|"Signal 15 / Interrupted"| INT["Catch FFMPEG_INTERRUPTED_MSG"]
    INT -->|"Trigger"| RET["Automatic Composition Retry"]
    EX -->|"Success"| FIN["Final Output Video Rendered"]
    end

    Sources: backend/app/services/ffmpeg_compose.py:18-19
```
**Sources:** `backend/app/services/ffmpeg_compose.py:18-19`

---

# Page: Drama (AI 漫剧) Subsystem

# Drama (AI 漫剧) Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/drama/episodes.py
- backend/app/services/drama/access.py
- backend/app/services/drama/jobs.py
- frontend/src/components/drama/DramaGenTaskDetail.tsx
- frontend/src/lib/dramaGenError.ts

</details>



The Drama subsystem handles serialized AI comic-drama and multi-episode narrative video generation within the `printfilm` platform. It bridges high-level creative scripts with low-level visual asset generation, fragment planning, task scheduling, and interactive editor interfaces. 

This page serves as a high-level architectural parent overview. For deep technical details, consult the child pages linked below:
- [Episodes, Fragments & Jobs](#5.1) — Episode API, fragment planning, job dispatch/polling, access layer, compose episode.
- [Drama Generation & Assets](#5.2) — `generation.py`, seedance body building, asset seeding/images/videos, agents & skills, LLM JSON helpers.
- [Drama Editor UI](#5.3) — `EpisodeEditPage` and panels, prompt editor, asset picker, gen queues, model pickers, output settings.
- [Free Canvas Node Editor](#5.4) — React Flow canvas store, asset nodes, node selectors, add menu, gen option bars, canvas types/styles.

---

## Architectural Overview: Natural Language to Code Entities

The drama workflow transforms raw natural language outlines and creative briefs into structured database entities, background execution jobs, and upstream AI API calls.

```mermaid
graph TD
    UserPrompt[""Creative Brief / Script Outline""] --> Agents[""Agent Scripts & Prompt Builders (app/services/drama/agents.py)""]
    Agents --> EpisodeAPI[""Episode & Fragment Endpoints (backend/app/api/drama/episodes.py)""]
    EpisodeAPI --> AccessLayer[""Ownership & Fragment Ref Access (backend/app/services/drama/access.py)""]
    AccessLayer --> JobPlatform[""In-Process Job Dispatcher (backend/app/services/drama/jobs.py)""]
```

**Sources:**
- `backend/app/services/drama/jobs.py:1-208`
- `backend/app/api/drama/episodes.py:1-189`
- `backend/app/services/drama/access.py:1-208`

---

## 5.1. Episodes, Fragments & Jobs

Serialized drama projects are partitioned into episodes (`DramaEpisode`) and chronological story fragments (`DramaEpisodeFragment`). The backend exposes REST APIs for planning, saving, and composing episodes, while leveraging the task platform for asynchronous generation jobs.

For detailed information on the episode API, fragment planning rules, database access controls, and job dispatching mechanisms, see [Episodes, Fragments & Jobs](#5.1).

**Sources:**
- `backend/app/api/drama/episodes.py:1-116`
- `backend/app/services/drama/access.py:21-75`

---

## 5.2. Drama Generation & Assets

Visual and auditory assets (characters, scenes, props, and voices) are seeded automatically from episode scripts or managed via dedicated asset generation pipelines. The generation subsystem coordinates image synthesis (`generate_asset_image`), video generation (`generate_asset_video`), and multi-modal prompt building.

For deep technical documentation on `generation.py`, asset seeding routines, agentic skills, and LLM JSON parsing helpers, see [Drama Generation & Assets](#5.2).

**Sources:**
- `backend/app/services/drama/jobs.py:44-53`

---

## 5.3. Drama Editor UI

The user-facing drama editing suite revolves around the `EpisodeEditPage` and modular panels. It provides operators with granular control over prompt editing, asset binding, generation queues, model selection, and output configurations.

For interface components, state management, and panel layouts, see [Drama Editor UI](#5.3).

---

## 5.4. Free Canvas Node Editor

To support non-linear visual design and character relationship mapping, the subsystem includes a React Flow-based free canvas node editor. It manages canvas state stores, specialized asset nodes, context-aware add menus, and generation option bars.

For architecture specifics regarding canvas styles, node selectors, and store implementations, see [Free Canvas Node Editor](#5.4).

---

## Error Handling and Task Visibility Architecture

When generation jobs fail or encounter upstream constraints (such as image sensitivity checks, account balances, or input limits), the frontend error-parsing pipeline maps raw error strings to readable views.

```mermaid
graph TD
    TaskError[""Upstream API Error / Exception""] --> ErrorParser[""Error Normalizer & Root Cause Finder (frontend/src/lib/dramaGenError.ts)""]
    ErrorParser --> TaskDetailUI[""Task Detail & Diagnostics Drawer (frontend/src/components/drama/DramaGenTaskDetail.tsx)""]
    TaskDetailUI --> TaskRunModel[""Task Platform Logs (app/models_tasks.py)""]
```

**Sources:**
- `frontend/src/lib/dramaGenError.ts:1-223`
- `frontend/src/components/drama/DramaGenTaskDetail.tsx:1-208`

---

# Page: Episodes, Fragments & Jobs

# Episodes, Fragments & Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/drama/episodes.py
- backend/app/services/drama/access.py
- backend/app/services/drama/episode_compose.py
- backend/app/services/drama/fragment_plan.py
- backend/app/services/drama/fragment_plan_prompt.py
- backend/app/services/drama/jobs.py
- backend/app/services/drama/seedance_i2v_role.py
- backend/tests/test_drama_subtitle_toggle.py
- backend/tests/test_episode_compose_settings.py
- backend/tests/test_fragment_plan.py
- backend/tests/test_fragment_video_versions.py
- backend/tests/test_seedance_i2v_role.py
- backend/tests/test_split_overlong_fragment.py
- frontend/src/components/drama/DramaGenTaskDetail.tsx
- frontend/src/lib/dramaGenError.ts

</details>



## Purpose and Scope
This section covers the core backend and frontend infrastructure for managing serialized drama (`漫剧`) episodes, scene fragments, and asynchronous long-running tasks. It details the episode REST API, permission enforcement, LLM-based fragment planning and normalization, in-process task dispatch/cancellation workflows, and frontend error translation.

---

## 1. Episode & Fragment Access Layer

The access layer ensures strict tenant isolation by verifying that episodes and fragments belong to projects owned by the currently authenticated user (`app.services.drama.access.py`). It handles atomic updates to fragment asset references (`DramaFragmentAssetRef`) and manages cleanup to prevent foreign key violations during fragment re-cutting or deletion.

Key functions include:
- `get_owned_drama_project()`: Retrieves a drama project after verifying user ownership, with optional eager loading for scripts, assets, and episodes `[backend/app/services/drama/access.py:21-45]()`.
- `get_owned_episode()`: Loads a `DramaEpisode` along with its fragments and asset references after verifying project ownership `[backend/app/services/drama/access.py:48-75]()`.
- `detach_task_fragment_refs()`: Clears task references (`TaskRun.fragment_id`) before fragment deletion or re-cutting to avoid cascading database constraint errors `[backend/app/services/drama/access.py:77-88]()`.
- `replace_fragment_asset_refs()`: Synchronizes `DramaFragmentAssetRef` records by removing unselected assets and appending new ones without dropping existing identifiers `[backend/app/services/drama/access.py:90-129]()`.
- `load_episode_fragments()`: Explicitly queries fragments ordered by `sort_order` with `populate_existing=True` to bypass stale session caches `[backend/app/services/drama/access.py:150-162]()`.

```mermaid
graph TD
    sub51_req["API Request"] --> sub51_own["get_owned_episode (app/services/drama/access.py)"]
    sub51_own --> sub51_join["Join DramaProject & Check user.id"]
    sub51_join -->|Valid| sub51_load["Selectinload Fragments & Asset References"]
    sub51_join -->|Invalid| sub51_err["Raise 404 Episode Not Found"]
    sub51_load --> sub51_frag["load_episode_fragments"]
    sub51_frag --> sub51_sync["replace_fragment_asset_refs"]
    sub51_sync --> sub51_detach["detach_task_fragment_refs (Pre-Delete)"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 5.1-1: Access Layer Validation and Reference Synchronization.*

Sources: `[backend/app/services/drama/access.py:21-162]()`

---

## 2. Episode REST API & Output Projections

The episode router (`app/api/drama/episodes.py`) exposes endpoints for reading, updating, planning fragments, composing episodes, and canceling active video generation jobs. 

Response payloads are projected through helper functions:
- `_fragment_out()`: Converts a `DramaEpisodeFragment` ORM model into a `DramaFragmentOut` schema, extracting associated asset IDs and normalizing line layouts `[backend/app/api/drama/episodes.py:86-103]()`.
- `_episode_out()`: Sorts fragments by `sort_order` and formats the episode payload `[backend/app/api/drama/episodes.py:106-116]()`.
- `_episode_out_with_tasks()`: Attaches scoped active task items filtered by `drama_project_id` and `episode_id` to prevent cross-episode task contamination `[backend/app/api/drama/episodes.py:178-189]()`.

```mermaid
graph TD
    sub51_api["HTTP GET /api/v1/drama/episodes/{id}"] --> sub51_user["get_current_user (app/deps.py)"]
    sub51_user --> sub51_ep["get_owned_episode (app/services/drama/access.py)"]
    sub51_ep --> sub51_tasks["list_active_tasks_for_owner"]
    sub51_tasks --> sub51_expand["_expand_episode_task_items"]
    sub51_expand --> sub51_out["_episode_out_with_tasks -> DramaEpisodeOut"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 5.1-2: Episode Detail and Task Projection Flow.*

Sources: `[backend/app/api/drama/episodes.py:86-189]()`

---

## 3. LLM Fragment Planning & Normalization

Fragment planning translates script content into structured shot definitions for AI video models (Seedance 2.5). The system uses a specialized prompt (`FRAGMENT_PLAN_SYSTEM_PROMPT`) to enforce visual density formulas (Subject + Action + Scene + Framing + End State) and strict token and duration limits `[backend/app/services/drama/fragment_plan_prompt.py:8-87]`.

- `build_asset_catalog()`: Compresses character, scene, and prop assets into a compact JSON catalog for the LLM `[backend/app/services/drama/fragment_plan.py:47-66]()`.
- `build_fragment_plan_user_prompt()`: Pipelining episode metadata, locked summaries (for incremental re-cutting), story synopsis, and asset catalogs `[backend/app/services/drama/fragment_plan_prompt.py:90-197]()`.
- **Opening Shot Rule (`is_opening`)**: The first fragment (`fragments[0]`) is forced as an opening shot containing title card texts and background exposition, while subsequent fragments omit opening flags `[backend/app/services/drama/fragment_plan_prompt.py:29-37]()`.

Sources: `[backend/app/services/drama/fragment_plan.py:47-66](), [backend/app/services/drama/fragment_plan_prompt.py:8-197]()`

---

## 4. Job Dispatch & In-Process Polling

Long-running operations such as video generation and task orchestration are enqueued via the unified task platform service (`app.services.drama.jobs.py`).

- `_enqueue_drama_task()`: Wraps `create_task()` to register domain-specific jobs (`domain="drama"`) bound to specific projects, episodes, or fragments `[backend/app/services/drama/jobs.py:174-207]()`.
- **Cancellation Flow**: 
  - `cancel_episode_video_jobs()` sets an in-memory flag via `_mark_episode_video_cancelled()` and resets active fragment statuses (`queued`, `running`, `generating`) to `cancelled` within an asynchronous session `[backend/app/services/drama/jobs.py:63-129]()`.
  - `cancel_all_episode_video_jobs()` safely scopes cancellations to a specific user ID `[backend/app/services/drama/jobs.py:132-171]()`.

Sources: `[backend/app/services/drama/jobs.py:63-207]()`

---

## 5. Frontend Error Translation & Task Tracking

The frontend renders task progression and diagnoses failures using `DramaGenTaskDetail` and `dramaGenError.ts`.

- `formatDramaGenError()`: Translates raw upstream exceptions (e.g., `ReadTimeout`, `AccountOverdueError`, `InputImageSensitive`) into localized Chinese error messages with specific troubleshooting suggestions and billing top-up hooks `[frontend/src/lib/dramaGenError.ts:63-223]()`.
- `pickRootDramaGenError()`: Scans error candidates to surface deep root causes (such as human portrait detection in reference images) rather than exposing generic wrapper exceptions like "Retry limit exceeded" `[frontend/src/lib/dramaGenError.ts:50-57]()`.
- `DramaGenTaskDetail`: Displays real-time status (`queued`, `running`, `done`, `failed`) and fetches historical task logs if an error needs deeper inspection `[frontend/src/components/drama/DramaGenTaskDetail.tsx:64-207]()`.

Sources: `[frontend/src/lib/dramaGenError.ts:50-223](), [frontend/src/components/drama/DramaGenTaskDetail.tsx:64-207]()`

---

# Page: Drama Generation & Assets

# Drama Generation & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/admin/usage.py
- backend/app/api/drama/agents.py
- backend/app/api/drama/assets.py
- backend/app/api/drama/generation.py
- backend/app/api/drama/skills.py
- backend/app/schemas_agent.py
- backend/app/services/drama/agents.py
- backend/app/services/drama/build_seedance_generate_body.py
- backend/app/services/drama/generation.py
- backend/app/services/drama/llm.py
- backend/app/services/drama/seed.py
- backend/tests/test_build_fragments.py
- backend/tests/test_drama_llm_json.py
- frontend/src/pages/drama/EpisodesStep.tsx
- frontend/src/pages/drama/OutlineEpisodePanel.tsx
- frontend/src/pages/drama/drama.css

</details>



## Purpose and Scope

This page covers the technical implementation of the serialized drama generation subsystem within `PRINTFILM`. Specifically, it details the image and video generation logic [backend/app/services/drama/generation.py](), Seedance multimodal request body construction [backend/app/services/drama/build_seedance_generate_body](), asset seeding and lifecycle management [backend/app/services/drama/seed.py]() and [backend/app/api/drama/assets.py](), LLM-driven agents and system prompts [backend/app/services/drama/agents.py](), and robust LLM JSON parsing helpers [backend/app/services/drama/llm.py]().

---

## 1. Generation & Continuity (`generation.py`)

The generation module orchestrates individual fragment rendering, tracks status, and manages cross-shot continuity. When generating a sequence of video fragments, visual consistency depends on passing reference images and last-frame URLs (`lastFrameUrl`) from preceding shots to downstream video models.

Key functions in `generation.py`:
- `read_fragment_last_frame_url`: Scans fragment parameters and version history to locate the stored termination frame URL [backend/app/services/drama/generation.py:77-99]().
- `write_fragment_last_frame_url`: Persists the generated termination frame back into `fragment.params` [backend/app/services/drama/generation.py:103-120]().
- `ensure_fragment_last_frame_url`: Fallback utility that checks if a last-frame URL is missing while a completed video file exists; it downloads or locates the local video file and extracts the last frame using FFmpeg utilities [backend/app/services/drama/generation.py:124-176]().

```mermaid
graph TD
    A["User Request / Shot Dispatch"] --> B["read_fragment_last_frame_url"]
    B --> C{"Last Frame Exists?"}
    C -- Yes --> D["Pass URL to Seedance Payload"]
    C -- No --> E["ensure_fragment_last_frame_url"]
    E --> F["extract_video_last_frame (FFmpeg)"]
    F --> G["write_fragment_last_frame_url"]
    G --> D
    D --> H["Upstream Video Model Execution"]

    classDef default stroke:#333,stroke-width:2px;
```
*Diagram 1: Natural Language Space to Code Entity Space — Video Continuity & Frame Extraction Pipeline.*

Sources: [backend/app/services/drama/generation.py:1-186]()

---

## 2. Seedance Body Building (`build_seedance_generate_body.py`)

To invoke upstream video generation models like Seedance, the system builds structured multimodal request bodies containing script text, style board references, character appearances, and voice parameters [backend/app/services/drama/build_seedance_generate_body.py:1-31]().

Important configuration resolvers:
- `resolve_episode_burn_subtitles`: Decodes episode parameters to determine whether subtitles are burned into the video by the model or handled via post-processing [backend/app/services/drama/build_seedance_generate_body.py:110-118]().
- `resolve_episode_character_intro`: Determines whether character introduction overlays should be injected next to appearing characters [backend/app/services/drama/build_seedance_generate_body.py:120-130]().
- `drama_asset_to_payload`: Transforms ORM `DramaAsset` models into structured payload dicts for reference mapping [backend/app/services/drama/build_seedance_generate_body.py:147-157]().

Sources: [backend/app/services/drama/build_seedance_generate_body.py:1-160]()

---

## 3. Asset Seeding & Lifecycle Management (`seed.py`, `assets.py`)

Assets (characters, scenes, props, and materials) are parsed from scripts and maintained within project-specific and global asset libraries.

### Asset Seeding and Deduplication
`seed_assets_from_script` parses scripts to extract entities, while `merge_duplicate_library_assets` resolves duplicate entries by scoring assets based on media availability and voice binding, re-linking fragment asset references (`DramaFragmentAssetRef`) to the surviving primary record [backend/app/services/drama/seed.py:99-196]().

### Asset REST Endpoints (`assets.py`)
The asset API router manages CRUD operations and media uploads:
- `list_assets`: Retrieves assets filtered by project or global user scope, automatically invoking deduplication and purging invalid voice-like character placeholders [backend/app/api/drama/assets.py:40-74]().
- `create_asset`: Prevents duplicate entries by checking normalized names within the same project context [backend/app/api/drama/assets.py:76-112]().
- `update_asset`: Merges incoming updates using `_merge_asset_params` to protect active generation states and image version histories [backend/app/api/drama/assets.py:115-178]().

```mermaid
graph TD
    A["API Request /api/v1/assets"] --> B["list_assets / create_asset"]
    B --> C["_normalize_asset_name"]
    C --> D["merge_duplicate_library_assets"]
    D --> E["Database Persistence (DramaAsset)"]
    E --> F["DramaAssetOut Schema Response"]

    classDef default stroke:#333,stroke-width:2px;
```
*Diagram 2: Natural Language Space to Code Entity Space — Asset Lifecycle & Deduplication Workflow.*

Sources: [backend/app/services/drama/seed.py:99-196](), [backend/app/api/drama/assets.py:40-178]()

---

## 4. Agents, Prompts & Skills (`agents.py`)

The LLM agent subsystem uses specialized system prompts to generate script summaries, episode outlines, and camera-ready shooting scripts [backend/app/services/drama/agents.py:1-122]().

Key system prompt constants defined in `agents.py`:
- `EPISODE_OUTLINE_SYSTEM`: Directs the LLM to map out episode structures (counts, titles, and narrative arcs) [backend/app/services/drama/agents.py:24-36]().
- `EPISODE_BATCH_CONTENT_SYSTEM`: Guides batch generation of shooting scripts, enforcing scene headings (`### 场X-Y`), action lines (`△`), and dialogue formatting [backend/app/services/drama/agents.py:38-58]().
- `EPISODE_OPTIMIZE_SYSTEM`: Refines user drafts into professional, camera-ready shooting scripts without altering core plot points [backend/app/services/drama/agents.py:60-81]().

Sources: [backend/app/services/drama/agents.py:1-122]()

---

## 5. LLM JSON Helpers & Robust Parsing (`llm.py`)

Because upstream LLMs occasionally return markdown fences, trailing commas, or smart quotes, the platform provides robust JSON extraction and parsing helpers [backend/app/services/drama/llm.py:1-137]().

Key utilities:
- `drama_chat_json`: Wraps text LLM calls with `response_format={"type": "json_object"}`, automatically handles gateways lacking JSON response format support, and retries with a corrective prompt if decoding fails [backend/app/services/drama/llm.py:83-137]().
- `_extract_json`: Strips markdown fences (`_strip_json_fences`) and repairs common syntax errors (`_repair_json_text`) before calling `json.loads` [backend/app/services/drama/llm.py:49-71]().
- `_ensure_json_word_in_prompt`: Injects required JSON keywords into prompts for models like DeepSeek that require explicit text cues when structured outputs are requested [backend/app/services/drama/llm.py:74-81]().

Sources: [backend/app/services/drama/llm.py:1-137]()

---

# Page: Drama Editor UI

# Drama Editor UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/components/settings/RoutingSettingsPanel.tsx
- backend/app/schemas_drama.py
- backend/app/services/logical_model_router.py
- backend/app/services/model_settings.py
- frontend/src/api.ts
- frontend/src/api/drama.ts
- frontend/src/components/drama/DramaGenQueuePanel.tsx
- frontend/src/components/drama/DramaMediaModelPicker.tsx
- frontend/src/lib/composeEpisodeVideoClient.ts
- frontend/src/lib/dramaEpisodePromptEditor.ts
- frontend/src/lib/dramaGenQueue.ts
- frontend/src/lib/dramaGenerationOptions.ts
- frontend/src/lib/dramaVideoGenerationOptions.ts
- frontend/src/pages/drama/DramaAssetDetailModal.tsx
- frontend/src/pages/drama/DramaProjectSettingsModal.tsx
- frontend/src/pages/drama/EpisodeEditAssetPanel.tsx
- frontend/src/pages/drama/EpisodeEditHeaderControls.tsx
- frontend/src/pages/drama/EpisodeEditPage.tsx
- frontend/src/pages/drama/EpisodeEditPromptEditor.tsx
- frontend/src/pages/drama/EpisodeEditSidePane.tsx
- frontend/src/pages/drama/canvas/nodes/CanvasPromptEditor.tsx

</details>



## Purpose and Scope

This page covers the technical architecture and implementation details of Section 5.3 (Drama Editor UI) within the `printfilm` codebase. The Drama Editor UI is built as a React 19 single-page application module [frontend/src/pages/drama/EpisodeEditPage.tsx:93-99]() that coordinates multi-pane workspace layouts, prompt editors, asset pickers, background generation queues, model selectors, and project output specifications.

---

## 1. EpisodeEditPage Shell & State Management

The core orchestration for episode editing resides in `EpisodeEditPage` and its inner component `EpisodeEditInner` [frontend/src/pages/drama/EpisodeEditPage.tsx:93-129](). It manages state bindings for episodes (`DramaEpisode`), story fragments (`DramaFragment`), project assets (`DramaAsset`), and spatial navigation indices [frontend/src/pages/drama/EpisodeEditPage.tsx:135-175]().

```mermaid
graph TD
    A["EpisodeEditPage"] --> B["RequireAuth"]
    B --> C["EpisodeEditInner"]
    C --> D["EpisodeEditAssetPanel"]
    C --> E["EpisodeEditPromptEditor"]
    C --> F["DramaFragmentClipSpec"]
    C --> G["EpisodeEditHeaderControls"]
    C --> H["EpisodeEditReferenceStrip"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 1: EpisodeEditPage Component Hierarchy and Natural Language to Code Mapping*

**Sources:** `[frontend/src/pages/drama/EpisodeEditPage.tsx:93-175]()`

---

## 2. Header Controls & Output Settings Panel

The header controls component (`EpisodeEditHeaderControls`) coordinates project/episode settings such as video style IDs, output aspect ratios (`RATIO_OPTIONS`), resolution tiers (`1K`, `2K`, `3K`, `4K`), subtitle rendering mode (`DramaSubtitleMode`), and character intro modes (`DramaCharacterIntroMode`) [frontend/src/pages/drama/EpisodeEditHeaderControls.tsx:35-78]().

Model constraints and resolution clamping are computed via `dramaGenerationOptions.ts` and `dramaVideoGenerationOptions.ts`, which clamp user-selected resolutions and aspect ratios against backend-supplied catalog capabilities (`MediaModelsCatalog`) [frontend/src/lib/dramaGenerationOptions.ts:137-160](), [frontend/src/lib/dramaVideoGenerationOptions.ts:55-95]().

```mermaid
graph TD
    A["EpisodeEditHeaderControls"] --> B["DramaProjectOutputSettings"]
    A --> C["DramaMediaModelPicker"]
    B --> D["clampImageResolutionForModel"]
    B --> E["clampVideoDuration"]
    C --> F["useMediaModelsCatalog"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 2: Output Settings and Model Picker Integration*

**Sources:** `[frontend/src/pages/drama/EpisodeEditHeaderControls.tsx:35-160]()`, `[frontend/src/lib/dramaGenerationOptions.ts:137-160]`, `[frontend/src/lib/dramaVideoGenerationOptions.ts:55-95]()`

---

## 3. Global Generation Queue & State Synchronization

Background media generation jobs (images and videos) are tracked via an external store implementation in `dramaGenQueue.ts` and exposed to the UI through `DramaGenQueuePanel` [frontend/src/lib/dramaGenQueue.ts:1-126](), [frontend/src/components/drama/DramaGenQueuePanel.tsx:56-105]().

Jobs are typed as `DramaGenJob` containing identifiers, execution kinds (`image` or `video`), targeting references (`targetId`), and status cycles (`queued`, `running`, `done`, `failed`) [frontend/src/lib/dramaGenQueue.ts:9-26](). The queue engine handles automatic pruning of finished items (`DONE_RETENTION_MS = 10 * 60 * 1000`) and dispatches external sync events [frontend/src/lib/dramaGenQueue.ts:30-102]().

```mermaid
graph TD
    A["dramaApi"] -->|Dispatch Job| B["upsertDramaGenJob"]
    B --> C["dramaGenQueue Store"]
    C -->|useSyncExternalStore| D["useDramaGenQueue"]
    D --> E["DramaGenQueuePanel"]
    E --> F["DramaGenTaskDetail"]

    style C fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 3: Generation Queue Data Flow and State Synchronization*

**Sources:** `[frontend/src/lib/dramaGenQueue.ts:1-126]()`, `[frontend/src/components/drama/DramaGenQueuePanel.tsx:56-105]()`

---

## 4. Model Catalogs and Logical Routing

Model options presented within the editor pickers are backed by the backend model gateway and routing layers (`logical_model_router.py`, `model_settings.py`) [backend/app/services/logical_model_router.py:45-115](), [backend/app/services/model_settings.py:50-90](). 

When a user selects a logical model alias inside `EpisodeEditHeaderControls`, the backend resolves the corresponding concrete upstream model route candidates factoring in channel readiness and capabilities [backend/app/services/logical_model_router.py:45-76]().

**Sources:** `[backend/app/services/logical_model_router.py:45-115]()`, `[backend/app/services/model_settings.py:50-90]()`

---

# Page: Free Canvas Node Editor

# Free Canvas Node Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/ffmpeg_compose.py
- backend/app/services/seedance_segments.py
- backend/tests/test_seedance_segments.py
- frontend/src/pages/drama/canvas/CanvasAssetNode.tsx
- frontend/src/pages/drama/canvas/CanvasNodeSelector.tsx
- frontend/src/pages/drama/canvas/CanvasStore.tsx
- frontend/src/pages/drama/canvas/FreeCanvasFlow.tsx
- frontend/src/pages/drama/canvas/canvas.css
- frontend/src/pages/drama/canvas/canvasTypes.ts
- frontend/src/pages/drama/canvas/nodes/DramaImageGenOptionsBar.tsx

</details>



## Purpose and Scope

The Free Canvas Node Editor is an interactive, infinite workspace built on top of React Flow (`@xyflow/react`) for serialized AI drama production (`printfilm`). It allows users to visually organize, generate, and manage project assets—including characters, scenes, videos, images, text blocks, and audio cues. This page details the implementation of the React Flow canvas store, custom asset nodes, node selection mechanisms, generation option bars, and underlying canvas types and CSS styling.

Sources:
- `frontend/src/pages/drama/canvas/canvas.css` [1-45]()
- `frontend/src/pages/drama/canvas/CanvasStore.tsx` [1-50]()

---

## 1. Canvas Store & State Management

State management for the infinite canvas is centralized in `CanvasStoreProvider` (`frontend/src/pages/drama/canvas/CanvasStore.tsx`) and exposed via the `useCanvasStore` hook. It coordinates React Flow node/edge changes with backend synchronization (`dramaApi`), undo/redo history stacks, and automated asset generation queue handlers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Canvas Workspace UI"] --> B["Canvas Store Context"]
    end
    subgraph "Code Entity Space"
        B --> C["CanvasStoreProvider"]
        C --> D["dramaApi"]
        C --> E["createEmptyCanvasHistory"]
        C --> F["mergeAssetsWithCanvasLayout"]
        C --> G["useCanvasAutoSave"]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Canvas State Management Data Flow*

Sources:
- `frontend/src/pages/drama/canvas/CanvasStore.tsx` [1-116]()

---

## 2. React Flow Core & Free Canvas Flow

The core rendering component `FreeCanvasFlow` (`frontend/src/pages/drama/canvas/FreeCanvasFlow.tsx`) wraps the React Flow instance, registering the custom asset node type (`CanvasAssetNode`) and managing viewport zooming, grid snapping, and double-click pane interactions to spawn new nodes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Infinite Canvas View"] --> I["Pane Double Click"]
    end
    subgraph "Code Entity Space"
        I --> J["FreeCanvasFlow"]
        J --> K["screenToFlowPosition"]
        J --> L["CanvasPaneAddMenu"]
        J --> M["addNodeOfKind"]
    end
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
    style L fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Canvas Interaction Flow*

Sources:
- `frontend/src/pages/drama/canvas/FreeCanvasFlow.tsx` [27-187]()

---

## 3. Asset Nodes & Media Components

`CanvasAssetNodeComponent` (`frontend/src/pages/drama/canvas/CanvasAssetNode.tsx`) renders distinct node cards based on `CanvasAssetNodeData` (`frontend/src/pages/drama/canvas/canvasTypes.ts`). It handles inline renaming, aspect ratio calculations for media items, thumbnail previews for videos and images via `CanvasAssetVideoPreview`, and contextual toolbars for generation and uploads.

Sources:
- `frontend/src/pages/drama/canvas/CanvasAssetNode.tsx` [37-145]()
- `frontend/src/pages/drama/canvas/canvasTypes.ts` [20-30]()

---

## 4. Node Selectors & Add Menus

When a canvas is empty or when users invoke creation options, `CanvasNodeSelector` (`frontend/src/pages/drama/canvas/CanvasNodeSelector.tsx`) displays quick chips for `character`, `scene`, `video`, `image`, `text`, and `audio`. The `CanvasPaneAddMenu` places nodes precisely at coordinates computed from double-click event positions.

Sources:
- `frontend/src/pages/drama/canvas/CanvasNodeSelector.tsx` [10-39]()
- `frontend/src/pages/drama/canvas/canvasTypes.ts` [56-74]()

---

## 5. Generation Option Bars & Settings

The `DramaImageGenOptionsBar` (`frontend/src/pages/drama/canvas/nodes/DramaImageGenOptionsBar.tsx`) provides integrated controls for selecting image styles from `IMAGE_STYLE_OPTIONS`, upstream AI models via `useMediaModelsCatalog`, and clamped aspect ratios/resolutions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        N["Generation Options Bar"] --> O["Model Selection"]
        N --> P["Style Selection"]
    end
    subgraph "Code Entity Space"
        O --> Q["useMediaModelsCatalog"]
        O --> R["clampImageAspectRatioForModel"]
        P --> S["getImageStyleLabel"]
    end
    style N fill:none,stroke:#000,stroke-width:2px
    style O fill:none,stroke:#000,stroke-width:2px
    style P fill:none,stroke:#000,stroke-width:2px
    style Q fill:none,stroke:#000,stroke-width:2px
    style R fill:none,stroke:#000,stroke-width:2px
    style S fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Generation Options Resolution and Clamping*

Sources:
- `frontend/src/pages/drama/canvas/nodes/DramaImageGenOptionsBar.tsx` [40-100]()

---

## 6. Types, Layouts & Stylesheet Tokens

Type definitions in `canvasTypes.ts` establish default dimensions (`CANVAS_NODE_SIZE`), aspect ratio sizing functions (`canvasMediaFrameSize`), and auto-save timers (`CANVAS_AUTO_SAVE_MS`). Visual presentation is driven by `canvas.css`, which defines CSS custom properties (`--fc-bg`, `--fc-ink`, `--fc-panel`, `--fc-shadow`) and layout behaviors for embedded vs. full-screen workspace modes.

Sources:
- `frontend/src/pages/drama/canvas/canvasTypes.ts` [111-167]()
- `frontend/src/pages/drama/canvas/canvas.css` [3-44]()

---

# Page: User-Facing Frontend

# User-Facing Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- frontend/src/App.tsx
- frontend/src/components/ui/HelpCenter.tsx
- frontend/src/i18n/locales/en/shell.ts
- frontend/src/i18n/locales/zh/shell.ts
- frontend/src/pages/HelpPage.tsx
- frontend/src/pages/ToolsPage.tsx
- frontend/src/styles/printfilm.css

</details>



## Purpose and Scope

The user-facing frontend of PRINTFILM is built as a modern React 19 single-page application powered by Vite, TypeScript, and React Router [README.md:87-87, frontend/src/App.tsx:1-30](). It provides the complete creator experience, spanning public marketing pages, workspace orchestration for both AI Short Videos (Kepu) and AI Dramas, user authentication, billing alerts, shared UI primitives, and multi-language support.

This page serves as a high-level parent overview of the frontend subsystem. For implementation specifics, consult the designated child pages:
- [App Shell, Routing & Marketing Pages](#6.1)
- [Studio Workspace (Kepu UI)](#6.2)
- [Auth, Settings & Shared UI](#6.3)
- [Internationalization & Theming](#6.4)

```mermaid
title "Frontend Architecture & Child Navigation"
graph TD
  Root["Frontend Root App\nfrontend/src/App.tsx"] --> Shell["App Shell & Routing\nfrontend/src/components/layout/AppShell.tsx"]
  Root --> Studio["Studio & Drama Workspaces\nfrontend/src/pages/StudioPage.tsx"]
  Root --> AuthSettings["Auth & Settings\nfrontend/src/pages/AuthPage.tsx"]
  Root --> I18nTheme["I18n & Theming\nfrontend/src/i18n/"]

  Root --> Child1["6.1 App Shell, Routing & Marketing Pages"]
  Root --> Child2["6.2 Studio Workspace (Kepu UI)"]
  Root --> Child3["6.3 Auth, Settings & Shared UI"]
  Root --> Child4["6.4 Internationalization & Theming"]
```
Sources: `frontend/src/App.tsx:1-76`, `README.md:87-90`

---

## 6.1 App Shell, Routing & Marketing Pages

The application routing layer is centralized in `frontend/src/App.tsx`, mapping paths to respective pages wrapped inside a global `BrowserRouter` and hosting global UI overlays such as `DialogHost`, `BillingAlertHost`, and `DramaGenQueuePanel` [frontend/src/App.tsx:33-75](). 

The navigation shell (`AppShell`) provides consistent branding, sticky navigation headers (`pf-nav`), language switchers, and responsive footer links. Marketing, legal, and utility pages—including the home page (`HomePage`), tool discovery (`ToolsPage`), help center (`HelpPage`), pricing, terms, and privacy policies—rely on this unified layout container to maintain design continuity across public and authenticated routes.

For comprehensive details on route declarations, site navigation components, and marketing views, see [App Shell, Routing & Marketing Pages](#6.1).

```mermaid
title "Routing & Navigation Entity Flow"
graph LR
  Router["BrowserRouter\nfrontend/src/App.tsx"] --> Routes["Route Definitions"]
  Routes --> Home["HomePage\nfrontend/src/pages/HomePage.tsx"]
  Routes --> Tools["ToolsPage\nfrontend/src/pages/ToolsPage.tsx"]
  Routes --> Help["HelpPage\nfrontend/src/pages/HelpPage.tsx"]
  Routes --> Shell["AppShell\nfrontend/src/components/layout/AppShell.tsx"]
  Shell --> Nav["pf-nav\nfrontend/src/styles/printfilm.css"]
```
Sources: `frontend/src/App.tsx:33-76`, `frontend/src/styles/printfilm.css:32-186`, `frontend/src/pages/ToolsPage.tsx:1-76`

---

## 6.2 Studio Workspace (Kepu UI)

The Kepu (Short Video) Studio offers a guided pipeline for creating theme-driven or script-driven short videos. Users begin at project creation (`CreateProjectPage`), proceed through style configuration (`StyleConfigPage`), fine-tune individual shots in the storyboard workspace (`StoryboardPage`), and track execution history (`HistoryPage`).

The workspace enforces runtime validations, such as segment duration limits and shot status tracking (e.g., draft, scripting, imaging, videoing, composing, done), updating users via real-time status helpers and progress indicators.

For step-by-step documentation on storyboard states, segment duration clamping, and project lifecycles, see [Studio Workspace (Kepu UI)](#6.2).

```mermaid
title "Kepu Studio Pipeline Flow"
graph TD
  New["CreateProjectPage\nfrontend/src/pages/studio/CreateProjectPage.tsx"] --> Style["StyleConfigPage\nfrontend/src/pages/studio/StyleConfigPage.tsx"]
  Style --> Board["StoryboardPage\nfrontend/src/pages/studio/StoryboardPage.tsx"]
  Board --> Editor["EditorPage\nfrontend/src/pages/studio/EditorPage.tsx"]
  Editor --> History["HistoryPage\nfrontend/src/pages/HistoryPage.tsx"]
```
Sources: `frontend/src/App.tsx:51-55`

---

## 6.3 Auth, Settings & Shared UI

Authentication and user settings are handled through dedicated interfaces like `AuthPage` and `SettingsPage`. `AuthPage` provides validation for credentials, registration, and password recovery workflows. `SettingsPage` organizes user profiles, project histories, and team configurations into categorized tabs.

Shared UI primitives—such as reusable modals (`Modal`), global notification hosts (`DialogHost`), and vector icon integrations—ensure consistent interactive patterns across the application. Billing alerts and consumption warnings are surfaced dynamically via `BillingAlertHost`.

For implementation details on form validators, settings panels, asset libraries, and UI component APIs, see [Auth, Settings & Shared UI](#6.3).

```mermaid
title "Shared UI & Settings Component Structure"
graph TD
  Settings["SettingsPage\nfrontend/src/pages/SettingsPage.tsx"] --> Tabs["Account & Project Tabs"]
  Auth["AuthPage\nfrontend/src/pages/AuthPage.tsx"] --> Val["Validation Logic"]
  Shared["Shared Primitives"] --> Modals["Modal / DialogHost\nfrontend/src/components/ui/DialogHost.tsx"]
  Shared --> Alerts["BillingAlertHost\nfrontend/src/components/billing/BillingAlertHost.tsx"]
```
Sources: `frontend/src/App.tsx:2-6`, `frontend/src/App.tsx:15-15`

---

## 6.4 Internationalization & Theming

PRINTFILM features a lightweight, robust internationalization system supporting English (`en`) and Chinese (`zh`) locale dictionaries [frontend/src/i18n/locales/en/shell.ts:3-224, frontend/src/i18n/locales/zh/shell.ts:3-222](). The translation bundles cover meta descriptions, generic actions, navigation labels, authentication prompts, and status descriptions.

Visual styling and layout design tokens are declared in `frontend/src/styles/printfilm.css`, establishing standard shell dimensions, CSS custom properties (`--pf-bg`, `--pf-ink`, `--pf-lime`), sticky navigation behavior, and responsive grid layouts for workspaces and marketing cards [frontend/src/styles/printfilm.css:1-323]().

For deep dives into locale dictionary structures, translation helpers, and design token specifications, see [Internationalization & Theming](#6.4).

```mermaid
title "I18n & Theming System Entities"
graph LR
  I18n["I18n Context\nfrontend/src/i18n/"] --> En["English Bundle\nen/shell.ts"]
  I18n --> Zh["Chinese Bundle\nzh/shell.ts"]
  Css["Design Tokens\nprintfilm.css"] --> ShellStyles[".pf-shell & .pf-nav"]
```
Sources: `frontend/src/styles/printfilm.css:1-45`, `frontend/src/i18n/locales/en/shell.ts:3-20`, `frontend/src/i18n/locales/zh/shell.ts:3-20`

---

# Page: App Shell, Routing & Marketing Pages

# App Shell, Routing & Marketing Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/index.html
- frontend/src/App.tsx
- frontend/src/components/layout/AppShell.tsx
- frontend/src/components/layout/SiteNav.tsx
- frontend/src/components/layout/WeChatGroupFab.tsx
- frontend/src/components/ui/HelpCenter.tsx
- frontend/src/lib/helpContent.ts
- frontend/src/lib/legalContent.ts
- frontend/src/lib/siteLinks.ts
- frontend/src/pages/ContactPage.tsx
- frontend/src/pages/HelpPage.tsx
- frontend/src/pages/HomePage.tsx
- frontend/src/pages/LegalDocPage.tsx
- frontend/src/pages/PricingPage.tsx
- frontend/src/pages/ToolsPage.tsx

</details>



This page covers the core frontend entry points of PRINTFILM, detailing the `react-router-dom` routing architecture, the global layout wrappers (`AppShell` and `SiteNav`), and the implementation of marketing, pricing, contact, legal, and help pages (`HomePage`, `PricingPage`, `ContactPage`, `LegalDocPage`, `HelpPage`, and supporting utilities).

---

## 1. Application Routing & `App.tsx`

The client-side routing is initialized in `frontend/src/App.tsx` using `BrowserRouter` and `Routes` from `react-router-dom` [frontend/src/App.tsx:1-36](). The route table maps root URLs, authentication flows, catalog views, creation studios, drama workspaces, and admin/settings pages [frontend/src/App.tsx:37-69](). Any unmatched paths are caught by a wildcard route and redirected to the home page [frontend/src/App.tsx:68]().

Global overlay hosts and persistent utility widgets are mounted outside the primary `Routes` tree, ensuring they remain accessible across all views:
* `WeChatGroupFab`: A floating action button providing community group details and one-click ID copying [frontend/src/App.tsx:70]().
* `DramaGenQueuePanel`: A persistent background queue runner for ongoing generation jobs [frontend/src/App.tsx:71]().
* `BillingAlertHost`: Monitors low wallet balances or billing errors [frontend/src/App.tsx:72]().
* `DialogHost`: Global modal host for dialog primitives [frontend/src/App.tsx:73]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Browser["BrowserRouter\n[frontend/src/App.tsx:35]()"] --> AppRoutes["Routes\n[frontend/src/App.tsx:36]()"]
    
    AppRoutes --> Home["HomePage\n[frontend/src/App.tsx:37]()"]
    AppRoutes --> Studio["Studio / Kepu Workflows\n[frontend/src/App.tsx:51-55]()"]
    AppRoutes --> Drama["Drama Projects\n[frontend/src/App.tsx:57-67]()"]
    AppRoutes --> Pricing["PricingPage\n[frontend/src/App.tsx:49]()"]
    AppRoutes --> Contact["ContactPage\n[frontend/src/App.tsx:47]()"]
    AppRoutes --> Legal["LegalDocPage / Terms / Privacy\n[frontend/src/App.tsx:45-46]()"]
    AppRoutes --> Tools["ToolsPage & ToolDetailPage\n[frontend/src/App.tsx:41-42]()"]

    Globals["Global Host Components\n[frontend/src/App.tsx:70-73]()"] --> WeChat["WeChatGroupFab\n[frontend/src/App.tsx:70]()"]
    Globals --> Queue["DramaGenQueuePanel\n[frontend/src/App.tsx:71]()"]
    Globals --> Billing["BillingAlertHost\n[frontend/src/App.tsx:72]()"]
    Globals --> Dialog["DialogHost\n[frontend/src/App.tsx:73]()"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `frontend/src/App.tsx:1-76`*

---

## 2. App Shell & Navigation (`AppShell.tsx`, `SiteNav.tsx`)

### Layout Wrapper (`AppShell`)
`AppShell` acts as the universal layout scaffold [frontend/src/components/layout/AppShell.tsx:16-41](). It incorporates `SiteNav`, wraps the primary content container (`pf-shell-main`), and conditionally renders the global footer based on configuration flags like `wide`, `flush`, and `hideFooter` [frontend/src/components/layout/AppShell.tsx:7-14]().

### Navigation Component (`SiteNav`)
`SiteNav` manages navigation, responsive drawer toggles, and user authentication status [frontend/src/components/layout/SiteNav.tsx:40-174](). 
* **Active Tab Normalization**: `normalizeActive` maps legacy or nested pathnames (e.g., `/studio/...`, `/templates`, `/history`) back to canonical navigation items such as `kepu`, `drama`, `tools`, `assets`, or `pricing` [frontend/src/components/layout/SiteNav.tsx:22-38]().
* **User State Synchronization**: On mount, if a local storage token exists, `SiteNav` queries `api.me()` to populate user profile details and avatar [frontend/src/components/layout/SiteNav.tsx:55-58](). It also listens to custom `USER_UPDATED_EVENT` dispatches to update profile states in real-time [frontend/src/components/layout/SiteNav.tsx:60-67]().
* **Creation Trigger**: Clicking the "Start Create" button evaluates user authentication status; unauthenticated users are routed to `/auth`, while authenticated users open the `CreateChoiceModal` [frontend/src/components/layout/SiteNav.tsx:74-80]().

*Sources: `frontend/src/components/layout/AppShell.tsx:1-41`, `frontend/src/components/layout/SiteNav.tsx:1-174`*

---

## 3. Marketing & Monetization Pages

### Home Page (`HomePage.tsx`)
The landing page introduces PRINTFILM's core value proposition: AI-driven comic dramas and short videos [frontend/src/pages/HomePage.tsx:1-175]().
* **Hero & Call to Action**: Features product value statements, links to GitHub repository (`GITHUB_REPO_URL`), and triggers for project creation workflows [frontend/src/pages/HomePage.tsx:40-69]().
* **Product Switching**: Directs users to either serialized Drama generation (`/drama`) or Kepu short-video generation (`/studio/new`) [frontend/src/pages/HomePage.tsx:83-122]().
* **Pipeline & Tools Section**: Renders step-by-step pipeline guidelines and a grid of specialized tools localized through `localizeToolDefs` [frontend/src/pages/HomePage.tsx:124-175]().

### Pricing & Wallet Page (`PricingPage.tsx`)
`PricingPage` handles balance top-ups, billing SKUs, and payment gateway integration [frontend/src/pages/PricingPage.tsx:36-348]().
* **State Management**: Fetches available billing SKUs (`api.billingSkus()`), wallet balances (`api.wallet()`), and usage summaries (`api.usageSummary()`) [frontend/src/pages/PricingPage.tsx:60-85]().
* **Order Creation**: When a user selects a SKU and payment method (Alipay or WeChat pay), `api.createBillingOrder(sku.id, payType)` is dispatched [frontend/src/pages/PricingPage.tsx:87-115](). The resulting payload populates `PaymentModal` for QR code rendering or direct redirect handling [frontend/src/pages/PricingPage.tsx:97-109]().

```mermaid
graph TD
    subcode["Data & Control Flow"]
    User["User clicks Sku button\n[frontend/src/pages/PricingPage.tsx:87]()"] --> CheckAuth{{"User logged in?\n[frontend/src/pages/PricingPage.tsx:88]()"}}
    CheckAuth -->|No| RedirectAuth["Navigate to /auth\n[frontend/src/pages/PricingPage.tsx:89]()"]
    CheckAuth -->|Yes| CallAPI["api.createBillingOrder(sku.id, payType)\n[frontend/src/pages/PricingPage.tsx:95]()"]
    
    CallAPI --> OrderResp["Receive Order Response\n[frontend/src/pages/PricingPage.tsx:97-109]()"]
    OrderResp --> OpenModal["Set Checkout State & Open PaymentModal\n[frontend/src/pages/PricingPage.tsx:97]()"]
    
    OpenModal --> PollStatus["Poll / Refresh Wallet Balance\n[frontend/src/pages/PricingPage.tsx:82]()"]
    PollStatus --> Success["onPaid() -> Refresh Wallet & Usage Summary\n[frontend/src/pages/PricingPage.tsx:126-130]()"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `frontend/src/pages/PricingPage.tsx:1-135`, `frontend/src/pages/HomePage.tsx:1-175`*

### Contact Page (`ContactPage.tsx`)
`ContactPage` provides channel cards and an interactive local feedback form [frontend/src/pages/ContactPage.tsx:11-147](). Users select a topic, input their email and message, and submit [frontend/src/pages/ContactPage.tsx:19-22](). The form programmatically constructs a `mailto:` link pointing to `support@printfilm.com` with pre-filled subject and body parameters, triggering the mail client and displaying a confirmation state [frontend/src/pages/ContactPage.tsx:24-37]().

*Sources: `frontend/src/pages/ContactPage.tsx:1-147`*

---

## 4. Legal, Support & Utility Pages

### Legal Document Pages (`LegalDocPage.tsx`)
Terms of Service (`TermsPage`) and Privacy Policy (`PrivacyPage`) are rendered via the shared `LegalBody` component [frontend/src/pages/LegalDocPage.tsx:7-78](). Documents are retrieved dynamically via `getLegalDoc(slug, locale)`, parsing structured sections, paragraphs, and bullet points defined in `legalContent.ts` [frontend/src/lib/legalContent.ts:1-156]().

### Help Center & FAQ (`HelpPage.tsx`, `HelpCenter.tsx`)
The help system provides a tabbed interface (Guides, FAQ, and Tools) with real-time text filtering via `filterHelpFaq` [frontend/src/components/ui/HelpCenter.tsx:1-125](). It links directly to the full `/help` page and relevant tool settings [frontend/src/components/ui/HelpCenter.tsx:37-118]().

### WeChat Community Widget (`WeChatGroupFab.tsx`)
A persistent floating action button located at the bottom-right corner of all pages [frontend/src/components/layout/WeChatGroupFab.tsx:1-106](). Clicking the button expands a dialog panel showing the community WeChat ID (`gitpp88`), complete with a clipboard copy utility with success feedback states [frontend/src/components/layout/WeChatGroupFab.tsx:49-89]().

*Sources: `frontend/src/pages/LegalDocPage.tsx:1-79`, `frontend/src/components/ui/HelpCenter.tsx:1-125`, `frontend/src/components/layout/WeChatGroupFab.tsx:1-106`*

---

# Page: Studio Workspace (Kepu UI)

# Studio Workspace (Kepu UI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/projects.py
- backend/app/models.py
- backend/app/services/pipeline.py
- backend/tests/test_project_runtime_view.py
- frontend/src/components/ui/DialogHost.tsx
- frontend/src/components/ui/Modal.tsx
- frontend/src/lib/segmentDuration.ts
- frontend/src/lib/status.ts
- frontend/src/pages/HistoryPage.tsx
- frontend/src/pages/studio/CreateProjectPage.tsx
- frontend/src/pages/studio/StoryboardPage.tsx
- frontend/src/pages/studio/StyleConfigPage.tsx

</details>



## Purpose and Scope
This page details the technical architecture and implementation of the User-Facing Studio Workspace (Kepu UI) within the React frontend of the `printfilm` platform. The studio workspace provides an end-to-end wizard and editing environment for short-video and science-popularization (Kepu) projects. It covers project initialization (`CreateProjectPage`), pipeline and style configuration (`StyleConfigPage`), storyboard inspection, single-shot generation, and segment script editing (`StoryboardPage`), project history management (`HistoryPage`), along with shared frontend utilities for status projection (`frontend/src/lib/status.ts`) and segment duration validation (`frontend/src/lib/segmentDuration.ts`).

Sources: `frontend/src/pages/studio/CreateProjectPage.tsx:1-213](), [frontend/src/pages/studio/StyleConfigPage.tsx:1-199](), [frontend/src/pages/studio/StoryboardPage.tsx:1-209](), [frontend/src/pages/HistoryPage.tsx:1-226](), [frontend/src/lib/status.ts:1-232](), [frontend/src/lib/segmentDuration.ts:1-236]()`

---

## 1. Project Initialization (`CreateProjectPage`)

The project creation workflow allows users to select a template, choose or customize a topic, and ingest inspiration scripts. 

### Implementation & Data Flow
* **Template Loading**: On mount, `CreateProjectPage` fetches available templates via `api.templates()` and initializes the selected `templateId` from URL search parameters or falls back to the first available template `[frontend/src/pages/studio/CreateProjectPage.tsx:183-210]()`.
* **Inspiration Pool**: Users can cycle through predefined inspiration prompts (`INSPIRATION_POOL`) covering domains like local shop marketing, science explainers (e.g., black holes, photosynthesis), and daily life topics `[frontend/src/pages/studio/CreateProjectPage.tsx:13-163]()`.
* **Title Derivation**: Helper function `deriveTitle()` parses the first line of the source text to automatically generate a project title if left blank or set to default `[frontend/src/pages/studio/CreateProjectPage.tsx:167-181]()`.

### Natural Language Space to Code Entity Space: Wizard Pipeline Flow

```mermaid
graph TD
  UserTopic[""User Topic / Inspiration Pool""] -->|"CreateProjectPage.tsx"| APIProject[""api.createProject()""]
  APIProject --> FastAPI[""backend/app/api/projects.py""]
  FastAPI --> DBProject[""Project ORM Model (backend/app/models.py)""]
  DBProject --> Pipeline[""Pipeline Execution (backend/app/services/pipeline.py)""]
  
  subCode1[""CreateProjectPage: frontend/src/pages/studio/CreateProjectPage.tsx""]
  subCode2[""Projects API: backend/app/api/projects.py""]
  subCode3[""Project Model: backend/app/models.py""]
```
Sources: `frontend/src/pages/studio/CreateProjectPage.tsx:1-213](), [backend/app/api/projects.py:1-55](), [backend/app/models.py:97-147]()`

---

## 2. Style & Pipeline Configuration (`StyleConfigPage`)

The `StyleConfigPage` manages global generation parameters before storyboard confirmation.

### Key Configuration Parameters
* **Pipeline Mode**: Users select between `full` (AI video generation via Seedance, default) and `image_text` (static image with Ken Burns effect and subtitles, skipping AI video rendering) `[frontend/src/pages/studio/StyleConfigPage.tsx:13-21]()`.
* **Output Ratios**: Supported aspect ratios include `16:9`, `9:16`, `1:1`, `4:3`, and `21:9` `[frontend/src/pages/studio/StyleConfigPage.tsx:23-29]()`. Helper function `isPortraitRatio()` detects vertical layouts (`height > width`) for layout previews `[frontend/src/pages/studio/StyleConfigPage.tsx:37-42]()`.
* **Voice & TTS Audition**: Voices are fetched via `api.voices()`. Users can trigger a cached speech sample preview using `api.previewVoice(vid)`, which plays an ephemeral audio stream via `HTMLAudioElement` `[frontend/src/pages/studio/StyleConfigPage.tsx:145-182](), [backend/app/api/projects.py:81-105]()`.
* **Model Selection**: Dynamically loads image and video model options from the TokenFree media catalog via `api.mediaModels()` `[frontend/src/pages/studio/StyleConfigPage.tsx:75-82](), [backend/app/api/projects.py:86-92]()`.

Sources: `frontend/src/pages/studio/StyleConfigPage.tsx:1-199](), [backend/app/api/projects.py:81-105]()`

---

## 3. Storyboard Inspection & Editing (`StoryboardPage`)

`StoryboardPage` is the primary editing cockpit where users review shots, monitor generation tasks, edit segment scripts, and export storyboards.

### Core Functions
* **Polling Strategy**: While `isProjectBusy(project)` evaluates to true (checked against active unified tasks or running statuses), the component polls `api.getProject(project.id)` every 1,500ms `[frontend/src/pages/studio/StoryboardPage.tsx:172-184]()`.
* **Shot Duration & Script Display**: Durations and scripts are parsed dynamically. `shotDisplayDurationSec()` computes the sum of `@duration` tags within the segment script, falling back to stored shot durations `[frontend/src/pages/studio/StoryboardPage.tsx:197-200](), [frontend/src/lib/segmentDuration.ts:58-68]()`.
* **CSV Export**: `downloadStoryboardCsv()` compiles shot numbers, narrations, scene prompts, durations, and status labels into a UTF-8 BOM CSV file `[frontend/src/pages/studio/StoryboardPage.tsx:57-83]()`.

Sources: `frontend/src/pages/studio/StoryboardPage.tsx:1-209](), [frontend/src/lib/segmentDuration.ts:55-68]()`

---

## 4. Project History & Lifecycle Management (`HistoryPage`)

`HistoryPage` provides a paginated, filterable view of all user projects.

### Implementation Details
* **Tabs & Filtering**: Supports filtering across states (`all`, `draft`, `running`, `done`, `published`) and pipeline types (`full`, `image_text`), backed by debounced keyword search (`debouncedQ`) `[frontend/src/pages/HistoryPage.tsx:41-105]()`.
* **Bulk & Single Operations**: Supports single-project deletion with confirmation dialogs (`dialog.confirm`), single-video downloads (`canDownload`), and client-side ZIP packaging for batch exports (`zipVideosClient`) `[frontend/src/pages/HistoryPage.tsx:55-226]()`.
* **Polling for Running Jobs**: If any item in the current page is running or has active tasks (`hasRunning`), a 2-second background poll refreshes the list state automatically `[frontend/src/pages/HistoryPage.tsx:112-175]()`.

Sources: `frontend/src/pages/HistoryPage.tsx:1-226]()`

---

## 5. Status Helpers & Runtime Projections (`frontend/src/lib/status.ts`)

The status module standardizes stage progression, localization mapping, and task concurrency guards across the frontend UI.

### Key Utilities
* `isRunning(status)`: Checks whether a status string belongs to active generation states (`SCRIPTING`, `IMAGING`, `VIDEOING`, `AUDIOING`, `COMPOSING`, `AUDITING`, `PARALLEL_ASSETS`) `[frontend/src/lib/status.ts:4-27]()`.
* `effectiveStatus(project)`: Infers the precise runtime stage based on asset completion counts (images, audios, videos) when backend status lags or remains in `SCRIPTING` `[frontend/src/lib/status.ts:44-68]()`.
* `isProjectWideBusy(project)`: Evaluates whether project-wide tasks (such as full pipeline execution or audio regeneration) are active, locking out conflicting side-tasks `[frontend/src/lib/status.ts:177-189]()`.
* `kepuSteps(pipelineMode)`: Returns the wizard step sequence, omitting the `videos` stage if `pipeline_mode === 'image_text'` `[frontend/src/lib/status.ts:211-229]()`.

### Natural Language Space to Code Entity Space: Status Projection State Machine

```mermaid
graph TD
  RawStatus[""Project DB Status (ProjectStatus enum)""] -->|"effectiveStatus()"| RuntimeEval[""Asset Completion Check (shots array)""]
  RuntimeEval -->|"All Images & Videos Ready"| Compressing[""COMPOSING / VIDEO_READY""]
  RuntimeEval -->|"Images Ready, Videos Missing"| Videoing[""VIDEOING""]
  RuntimeEval -->|"No Assets / Incomplete"| Scripting[""SCRIPTING / IMAGING""]
  
  subCode1[""Status Helpers: frontend/src/lib/status.ts""]
  subCode2[""Project Status Enum: backend/app/models.py""]
```
Sources: `frontend/src/lib/status.ts:1-232](), [backend/app/models.py:10-25]()`

---

## 6. Segment Duration Validation & Script Parsing (`frontend/src/lib/segmentDuration.ts`)

`segmentDuration.ts` handles parsing and validation for script-driven generation tokens (e.g., `@duration:4`, `【旁白...】`, `【字幕...】`).

### Validation Rules & Constants
* **Single Segment Bounds**: `SEGMENT_DURATION_MIN` (3s) and `SEGMENT_DURATION_MAX` (12s) constrain individual video/image beats `[frontend/src/lib/segmentDuration.ts:6-10]()`.
* **Shot Duration Cap**: `SHOT_DURATION_MAX` (30s) limits the total aggregated duration of all segments within a single shot `[frontend/src/lib/segmentDuration.ts:12-14]()`.
* **Parsing Functions**:
  * `extractDurations(content)`: Matches all `@duration:(\d+)` tokens via regex `[frontend/src/lib/segmentDuration.ts:35-44]()`.
  * `validateSegmentScriptDuration(content)`: Validates individual segment bounds and total shot duration limits, returning validation status and messages `[frontend/src/lib/segmentDuration.ts:86-118]()`.
  * `parseSegmentScript(script)`: Splits script text into structured cue arrays and beat objects (`SegmentBeatView`) for UI rendering `[frontend/src/lib/segmentDuration.ts:124-162]()`.

Sources: `frontend/src/lib/segmentDuration.ts:1-236]()`

---

# Page: Auth, Settings & Shared UI

# Auth, Settings & Shared UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/App.css
- frontend/src/components/billing/BillingAlertHost.tsx
- frontend/src/components/billing/PricingWalletCard.tsx
- frontend/src/components/ui/Icons.tsx
- frontend/src/lib/validateAuthForm.ts
- frontend/src/pages/AuthPage.tsx
- frontend/src/pages/SettingsPage.tsx
- frontend/src/pages/drama/AssetLibraryPage.tsx
- frontend/src/pages/drama/AssetsStep.tsx
- frontend/src/pages/drama/DramaListPage.tsx
- frontend/src/pages/drama/GlobalAssetPickerModal.tsx

</details>



## Purpose and Scope
This section covers the user-facing authentication mechanisms, account settings workspace, project/global asset libraries, and shared UI primitives (`Modal`, `DialogHost`, `Icons`, and `BillingAlertHost`) implemented within the `printfilm` React frontend.

---

## 1. Authentication & Form Validation

The authentication subsystem is centralized in `frontend/src/pages/AuthPage.tsx` and governed by validation rules defined in `frontend/src/lib/validateAuthForm.ts` [frontend/src/pages/AuthPage.tsx:1-206](), [frontend/src/lib/validateAuthForm.ts:1-10]().

### Authentication Modes & URL State
`AuthPage` supports four modes managed via URL search parameters (`?mode=` and `?token=`):
- `login`: Standard user sign-in.
- `register`: Account creation requiring a nickname `[frontend/src/pages/AuthPage.tsx:174-179]()`.
- `forgot`: Password recovery trigger via email `[frontend/src/pages/AuthPage.tsx:72-88]`.
- `reset`: Final password update using an email token `[frontend/src/pages/AuthPage.tsx:90-116]()`.

To mitigate open redirect vulnerabilities, post-authentication redirection is filtered by `safeNextPath`, ensuring that only relative internal paths are honored `[frontend/src/pages/AuthPage.tsx:13-17]()`:

```typescript
function safeNextPath(raw: string | null, fallback = '/') {
  if (!raw) return fallback
  if (!raw.startsWith('/') || raw.startsWith('//') || raw.includes('://')) return fallback
  return raw
}
```
*Sources: [frontend/src/pages/AuthPage.tsx:1-206](), [frontend/src/lib/validateAuthForm.ts:1-10]()*

### Validation Logic
Input sanitization is performed client-side prior to invoking API gateways:
- `isValidEmailInput`: Strips whitespace, validates the presence of an `@` symbol, and checks against a strict regex `[frontend/src/lib/validateAuthForm.ts:2-6]()`.
- `isValidAuthPassword`: Enforces a length constraint between `6` and `64` characters `[frontend/src/lib/validateAuthForm.ts:8-10]()`.

```mermaid
graph TD
    subgraph "Auth Routing & Validation"
        A["AuthPage.tsx"] -->|Evaluates Mode| B{Mode Selector}
        B -->|login / register| C["isValidEmailInput()"]
        B -->|login / register / reset| D["isValidAuthPassword()"]
        C -->|Valid| E["api.login() / api.register()"]
        D -->|Valid| F["api.resetPassword()"]
        E -->|Success Token| G["localStorage.setItem('token')"]
        G --> H["safeNextPath()"]
        H --> I["navigate(nextPath)"]
    end
```
*Sources: [frontend/src/pages/AuthPage.tsx:67-145](), [frontend/src/lib/validateAuthForm.ts:1-10]()*

---

## 2. User Settings & Management

The `SettingsPage` component (`frontend/src/pages/SettingsPage.tsx`) provides a sidebar-driven dashboard divided into account management and workspace operations `[frontend/src/pages/SettingsPage.tsx:1-68]()`.

### Sidebar Navigation & Tab Routing
Tabs are statically defined in `SIDE_ITEMS` and validated at runtime via `TAB_IDS` `[frontend/src/pages/SettingsPage.tsx:42-61]()`:
- **Account Group**: `account`, `subscription`, `team` (coming soon), `api`, `notify` (coming soon), `security`.
- **Work Group**: `projects`, `kepu`, `tools`, `assets`.

URL synchronization is handled via `useSearchParams`, replacing the history stack when switching partitions `[frontend/src/pages/SettingsPage.tsx:136-142]()`:

```typescript
function selectTab(next: SettingsTab) {
  setTab(next)
  const sp = new URLSearchParams(params)
  if (next === 'account') sp.delete('tab')
  else sp.set('tab', next)
  setParams(sp, { replace: true })
}
```
*Sources: [frontend/src/pages/SettingsPage.tsx:18-176]()*

---

## 3. Asset Library & Picker Subsystem

The asset management layer spans project-level steps (`AssetsStep.tsx`), a global asset repository (`AssetLibraryPage.tsx`), and a cross-project modal picker (`GlobalAssetPickerModal.tsx`) `[frontend/src/pages/drama/AssetsStep.tsx:1-70]`, [frontend/src/pages/drama/AssetLibraryPage.tsx:1-88]`, [frontend/src/pages/drama/GlobalAssetPickerModal.tsx:1-60]().

### Asset Categorization & Normalization
Assets are categorized into `character`, `scene`, `prop`, and `voice`. Normalization functions parse array payloads and filter library-eligible items `[frontend/src/pages/drama/AssetsStep.tsx:61-63]()`:

```typescript
function normalizeAssetList(value: unknown): DramaAsset[] {
  return filterDramaLibraryAssets(Array.isArray(value) ? (value as DramaAsset[]) : [])
}
```

### Global Asset Selection Workflow
`GlobalAssetPickerModal` allows users to query and select generated assets from any project within their scope to import or apply to active nodes `[frontend/src/pages/drama/GlobalAssetPickerModal.tsx:51-128]()`.

```mermaid
graph TD
    subgraph "Asset Management Architecture"
        A["AssetLibraryPage.tsx"] -->|Calls dramaApi.listAssets| B["Normalize & Filter Assets"]
        B --> C["Asset Tabs: character, scene, prop, voice"]
        C --> D["Audio Preview: toggleVoice()"]
        
        E["GlobalAssetPickerModal.tsx"] -->|Opens Modal| F["dramaApi.listAssets(undefined, libraryOnly)"]
        F --> G["filterDramaLibraryAssets()"]
        G --> H["User Selection & onPick() Callback"]
    end
```
*Sources: [frontend/src/pages/drama/AssetsStep.tsx:60-68](), [frontend/src/pages/drama/AssetLibraryPage.tsx:53-87](), [frontend/src/pages/drama/GlobalAssetPickerModal.tsx:80-128]()*

---

## 4. Shared UI Primitives, Icons & Billing Alerts

### SVG Icons (`Icons.tsx`)
`frontend/src/components/ui/Icons.tsx` provides lightweight SVG primitives wrapped in a standard `<Svg>` component (`strokeWidth="1.8"`, `viewBox="0 0 24 24"`) `[frontend/src/components/ui/Icons.tsx:1-25]`. Custom icons like `IconGithub` and `IconPlay` override structural defaults for filled states or specialized paths `[frontend/src/components/ui/Icons.tsx:46-86]()`.

### Billing Alert Host (`BillingAlertHost.tsx`)
`BillingAlertHost` runs as a background background service polling pending billing alerts every 30 seconds or upon window focus `[frontend/src/components/billing/BillingAlertHost.tsx:16-56]()`.

- **Concurrency Control**: Uses `showingRef` to prevent re-entrant modal prompts during rapid focus events or React StrictMode mounts `[frontend/src/components/billing/BillingAlertHost.tsx:18-22]()`.
- **Acknowledgment Flow**: Iterates through pending alerts, displays a modal dialog via `dialog.alert()`, and calls `api.billingAlertAck()` to clear the notification queue `[frontend/src/components/billing/BillingAlertHost.tsx:27-38]()`.

```typescript
const checkAlerts = useCallback(async () => {
  if (!localStorage.getItem('token') || showingRef.current) return
  showingRef.current = true
  try {
    const res = await api.billingAlertsPending()
    const items = (res.items ?? []) as BillingAlertItem[]
    if (!items.length) return
    for (const item of items) {
      await dialog.alert({
        title: item.title || '消费提醒',
        message: item.message,
        confirmText: '知道了',
      })
      try {
        await api.billingAlertAck(item.id)
      } catch {
        // Ignore 404s on concurrent acknowledgments
      }
    }
  } catch {
    // Silently ignore network failures when unauthenticated
  } finally {
    showingRef.current = false
  }
}, [])
```
*Sources: [frontend/src/components/billing/BillingAlertHost.tsx:1-58](), [frontend/src/components/ui/Icons.tsx:1-25]()*, [frontend/src/components/billing/PricingWalletCard.tsx:1-70]()

---

# Page: Internationalization & Theming

# Internationalization & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- frontend/package-lock.json
- frontend/package.json
- frontend/src/i18n/locales/en/pages.ts
- frontend/src/i18n/locales/en/shell.ts
- frontend/src/i18n/locales/zh/pages.ts
- frontend/src/i18n/locales/zh/shell.ts
- frontend/src/styles/printfilm.css

</details>



## Purpose and Scope

This page covers the implementation details of the internationalization (i18n) and visual theming systems within the `PRINTFILM` user-facing frontend (`frontend/`). It details the structure of the multi-language locale bundles (`en` and `zh`), the partitioning of dictionary keys between application shell components and marketing/studio pages, and the CSS design tokens and layout classes established in `printfilm.css`.

---

## 1. Internationalization (i18n) Architecture & Locale Bundles

The frontend supports bilingual operation (`zh` for Chinese and `en` for English). The localization bundles are organized into modular TypeScript files under `frontend/src/i18n/locales/`, separated by scope (`shell` and `pages`).

### Locale Directory Layout
- **Chinese Shell Bundle**: `frontend/src/i18n/locales/zh/shell.ts` [frontend/src/i18n/locales/zh/shell.ts:1-222]()
- **English Shell Bundle**: `frontend/src/i18n/locales/en/shell.ts` [frontend/src/i18n/locales/en/shell.ts:1-207]()
- **Chinese Pages Bundle**: `frontend/src/i18n/locales/zh/pages.ts` [frontend/src/i18n/locales/zh/pages.ts:1-211]()
- **English Pages Bundle**: `frontend/src/i18n/locales/en/pages.ts` [frontend/src/i18n/locales/en/pages.ts:1-138]()

Sources: `frontend/src/i18n/locales/zh/shell.ts`, `frontend/src/i18n/locales/en/shell.ts`, `frontend/src/i18n/locales/zh/pages.ts`, `frontend/src/i18n/locales/en/pages.ts`

---

## 2. Shell & Pages Dictionaries Structure

The dictionaries are strictly typed using `as const` assertions to provide type-safe translation keys across components. 

### Shell Dictionary (`shell.ts`)
The shell dictionary handles global layout elements, status badges, authentication strings, and general UI primitives:
- `meta`: Application title and global meta description.
- `common`: Action buttons (`save`, `cancel`, `delete`, `download`), pagination labels, and common states (`loading`, `saved`).
- `nav`: Top navigation bar items (`workbench`, `drama`, `kepu`, `tools`, `assets`, `pricing`, `help`, `login`).
- `auth`: Sign-in, registration, password reset flows, and validation error messages.
- `settings`: Account profile tabs, subscription indicators, and security options.
- `status` / `shotStatus`: Project state labels (`DRAFT`, `SCRIPTING`, `IMAGING`, `VIDEOING`, `DONE`, `FAILED`).

```typescript
// Example slice from zhShell status enum
export const zhShell = {
  status: {
    DRAFT: '草稿',
    SCRIPTING: '拆分镜中',
    IMAGING: '出图中',
    VIDEOING: '生成带配音视频',
    DONE: '已完成',
    FAILED: '失败',
  },
} as const
```
Sources: [frontend/src/i18n/locales/zh/shell.ts:193-222](), [frontend/src/i18n/locales/en/shell.ts:194-207]()

### Pages Dictionary (`pages.ts`)
The pages dictionary isolates copy specific to marketing, helper documentation, contact forms, and standalone tools:
- `home`: Hero headlines, product card descriptions, workflow steps, and audience tags.
- `help`: FAQ items, guide steps, and search placeholders.
- `contact`: Support topics, contact channel descriptions, and email drafting helpers.
- `tools`: Standalone creative tools copy.

Sources: [frontend/src/i18n/locales/zh/pages.ts:1-211](), [frontend/src/i18n/locales/en/pages.ts:1-138]()

---

## 3. Design Tokens & Styling (`printfilm.css`)

The application layout and design tokens are declared in `frontend/src/styles/printfilm.css`. The stylesheet defines the primary shell containers, responsive utility classes, and custom variables representing the SaaS design system.

### Core Shell Classes & Layout Tokens

| CSS Class / Selector | Role & Behavior |
|----------------------|-----------------|
| `.pf-shell` | Root flex container enforcing `min-height: 100vh`/`100dvh`, background token `--pf-bg`, and ink token `--pf-ink`. [frontend/src/styles/printfilm.css:3-10]() |
| `.pf-shell-main` | Centered content area with a max-width constraint (1280px default, 1440px for `.wide`, and flush padding for `.flush`). [frontend/src/styles/printfilm.css:12-30]() |
| `.pf-nav` | Sticky top navigation bar featuring a CSS grid layout (`1fr auto 1fr`), backdrop blur, and bottom border line. [frontend/src/styles/printfilm.css:32-45]() |
| `.pf-nav-lang` | Pill-shaped language selector component housing localized switch buttons. [frontend/src/styles/printfilm.css:133-159]() |
| `.pf-ws-hero` | Studio workspace hero section featuring glowing background radial gradients and typography clamps. [frontend/src/styles/printfilm.css:221-273]() |
| `.pf-ws-product` | Interactive product switcher cards with hover elevation and variable accent gradients (`.pf-ws-product-drama`, `.pf-ws-product-kepu`). [frontend/src/styles/printfilm.css:290-323]() |

Sources: [frontend/src/styles/printfilm.css:1-323]()

---

## 4. Natural Language Space to Code Entity Space Mappings

To bridge natural language concepts (such as user interface requirements and localization labels) with their concrete implementation in the codebase, the following mappings associate domain ideas with code entities.

### Diagram 1: Localization Space to TypeScript Bundle Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserInterfaceLocaleStrings"]
        B["ChineseShellDictionary"]
        C["EnglishShellDictionary"]
        D["PageContentDictionary"]
    end

    subgraph "CodeEntitySpace"
        E["zhShell" / "frontend/src/i18n/locales/zh/shell.ts"]
        F["enShell" / "frontend/src/i18n/locales/en/shell.ts"]
        G["zhPages" / "frontend/src/i18n/locales/zh/pages.ts"]
        H["enPages" / "frontend/src/i18n/locales/en/pages.ts"]
    end

    A --> B
    A --> C
    A --> D
    B --> E
    C --> F
    D --> G
    D --> H
```
*Title: Mapping Localization Concepts to Locale Bundles*
Sources: [frontend/src/i18n/locales/zh/shell.ts:1-222](), [frontend/src/i18n/locales/en/shell.ts:1-207](), [frontend/src/i18n/locales/zh/pages.ts:1-211](), [frontend/src/i18n/locales/en/pages.ts:1-138]()

### Diagram 2: Visual Theming Space to CSS Selectors

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        I["ApplicationShellContainer"]
        J["StickyNavigationToolbar"]
        K["WorkspaceHeroSection"]
        L["ProductCardSwitchers"]
    end

    subgraph "CodeEntitySpace"
        M[".pf-shell" / "frontend/src/styles/printfilm.css"]
        N[".pf-nav" / "frontend/src/styles/printfilm.css"]
        O[".pf-ws-hero" / "frontend/src/styles/printfilm.css"]
        P[".pf-ws-product" / "frontend/src/styles/printfilm.css"]
    end

    I --> M
    J --> N
    K --> O
    L --> P
```
*Title: Mapping Visual Shell Components to CSS Selectors*
Sources: [frontend/src/styles/printfilm.css:3-323]()

---

# Page: Billing & Payments

# Billing & Payments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/lib/tokenfreeRecommendedModels.ts
- backend/app/services/billing/pricing.py
- backend/app/services/tokenfree_pricing.py
- backend/tests/test_tokenfree_pricing.py
- docs/BILLING.md

</details>



The **Billing & Payments** subsystem provides a transparent, zero-markup financial ledger and metering platform for PRINTFILM. It tracks AI model consumption across upstream gateways (such as TokenFree and Kie), manages user balances in renminbi cents (`fen`), pre-authorizes task costs, and processes top-up orders via the ePay integration. 

This page serves as the parent overview for billing operations. For granular implementation details, refer to the child pages:
- **Pricing & Cost Resolution** ([Pricing & Cost Resolution](#7.1))
- **Estimates, Freeze & Settlement** ([Estimates, Freeze & Settlement](#7.2))
- **Payments & Orders (ePay)** ([Payments & Orders (ePay)](#7.3))

---

## 1. Zero-Markup Billing Model & Core Architecture

PRINTFILM operates on a strict zero-markup pricing structure where user charges mirror exact upstream vendor costs without artificial inflation (`charge_fen = cost_fen`) [docs/BILLING.md:1-17](). All internal financial tracking and wallet balances are denominated in **cents (`fen`)** [docs/BILLING.md:1-7](). Every AI invocation—whether chat, image generation, video synthesis, or text-to-speech—is tied to a lightweight `TaskRun` entity to guarantee auditable usage lines (`usage_events`) and transactional wallet mutations (`wallet_ledger`) [docs/BILLING.md:1-9,89]().

### Diagram: TaskRun Billing Architecture
```mermaid
graph TD
    subgraph "Execution Layer"
        A["TaskRun Executor"] -->| "freeze_for_task()" | B["Billing Service"]
        A -->| "record_line()" | C["Usage Events Table"]
        A -->| "settle_task()" | B
    end
    subgraph "Persistence Layer"
        B -->| "Mutate Balance" | D["Wallet Ledger"]
        C -->| "Log Metrics" | E["usage_events"]
    end
```
**Sources:** `docs/BILLING.md:52-89`, `backend/app/services/billing/pricing.py:1-65`

---

## 7.1 Pricing & Cost Resolution

The pricing and cost resolution module synchronizes official upstream rates from TokenFree (`/api/pricing`), parses New API quota consumption, resolves Kie credit multipliers, and computes exact per-capability charges for text, image, video, and audio operations [docs/BILLING.md:35-46](). It maintains fallback token unit pricing and recommended model catalogs [backend/app/services/tokenfree_pricing.py:70-148, backend/app/services/billing/pricing.py:23-48]().

For deep technical details on rate synchronization, quota conversion formulas, and model capability routing, see [Pricing & Cost Resolution](#7.1).

**Sources:** `docs/BILLING.md:35-46`, `backend/app/services/tokenfree_pricing.py:70-148`, `backend/app/services/billing/pricing.py:23-48`

---

## 7.2 Estimates, Freeze & Settlement

Task execution follows a pre-authorization lifecycle managed by the runtime platform. Before a pipeline or asynchronous task executes, `freeze_for_task()` reserves estimated funds in the user's wallet [docs/BILLING.md:52-66](). During execution, usage lines are appended via `record_line()`, and upon task completion, `settle_task()` deducts actual costs, releases unused frozen capital, and logs audit entries in `wallet_ledger` [docs/BILLING.md:52-89](). Ephemeral operations (`run_billed_ephemeral`) handle synchronous chat, tool calls, and lightweight asset seeding [docs/BILLING.md:97-101]().

For detailed workflows on pre-authorization estimates, multi-phase pipelines, wallet freezes, and ephemeral task handling, see [Estimates, Freeze & Settlement](#7.2).

**Sources:** `docs/BILLING.md:52-133`, `admin/src/lib/tokenfreeRecommendedModels.ts:1-35`

---

## 7.3 Payments & Orders (ePay)

Top-ups and user balance replenishment are handled via the ePay integration (`pay.gitcc.com`), supporting payment methods such as Alipay and WeChat Pay [docs/BILLING.md:1-8](). The billing API exposes SKUs, generates QR payload requests via MD5-signed POST calls to `/mapi.php`, and processes asynchronous webhook notifications with idempotent order recording (`/api/billing/epay/notify`) [docs/BILLING.md:142-158]().

For complete details regarding SKU definitions, order expiration timers, QR code payloads, frontend `PaymentModal` states, and notification verification, see [Payments & Orders (ePay)](#7.3).

**Sources:** `docs/BILLING.md:1-8, 134-158`, `backend/app/services/billing/pricing.py:10-17`

---

# Page: Pricing & Cost Resolution

# Pricing & Cost Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/lib/tokenfreeRecommendedModels.ts
- backend/app/services/billing/pricing.py
- backend/app/services/tokenfree_pricing.py
- backend/tests/test_record_seedream_image_usage.py
- backend/tests/test_seedream_billing_usage.py
- backend/tests/test_tokenfree_pricing.py
- docs/BILLING.md

</details>



## Purpose & Scope
This page details the pricing and cost resolution subsystem of `printfilm`. The platform operates on a **zero-markup billing model** where user charges match upstream TokenFree official costs (`charge_fen = cost_fen`). This subsystem handles official rate synchronization (`/api/pricing`), upstream quota parsing, Kie credits conversion, fallback pricing rules for images/videos/tokens, and per-capability charge computation.

Sources: `docs/BILLING.md:1-48` [docs/BILLING.md:1-48](), `backend/app/services/tokenfree_pricing.py:1-40` [backend/app/services/tokenfree_pricing.py:1-40](), `backend/app/services/billing/pricing.py:1-22` [backend/app/services/billing/pricing.py:1-22]()

---

## 1. Core Principles & Zero-Markup Settlement

All AI calls are associated with a `task_run_id` creating a lightweight `TaskRun`. The base currency of the wallet ledger is **fen (分)** (1 RMB = 100 fen). 

The platform enforces a strict zero-markup rule:
```python
def user_charge_fen(cost_fen: int, settings: Settings | None = None) -> int:
    """用户扣费 = TokenFree / 上游成本，不再乘 markup。"""
    if cost_fen <= 0:
        return 0
    return max(1, int(cost_fen))
```
Sources: `docs/BILLING.md:3-17` [docs/BILLING.md:3-17](), `backend/app/services/billing/pricing.py:59-64` [backend/app/services/billing/pricing.py:59-64]()

---

## 2. TokenFree Official Rates Sync & Logical Models

The service `tokenfree_pricing.py` communicates with the TokenFree upstream to synchronize official pricing rates via `/api/pricing`. 

### Key Classes & Functions
- `OfficialRate`: Dataclass holding model pricing attributes (`model`, `billing`, `usd_per_call`, `cny_per_call`, `cny_in_per_1m`, `cny_out_per_1m`, `model_ratio`, `capability`) [backend/app/services/tokenfree_pricing.py:155-171]().
- `capability_from_tokenfree_meta()`: Infers capability (`text`, `image`, `video`, `audio`) from upstream tag strings and endpoint types [backend/app/services/tokenfree_pricing.py:173-214]().
- `parse_pricing_payload()`: Converts upstream JSON rate sheets into normalized `OfficialRate` structures [backend/tests/test_tokenfree_pricing.py:49-62]().
- Frontend counterpart `admin/src/lib/tokenfreeRecommendedModels.ts` defines preset model mappings (`PRESET_MODELS`) and alias resolvers (`resolvePresetAlias`, `clampDefaultToPreset`) for admin configuration [admin/src/lib/tokenfreeRecommendedModels.ts:1-80]().

Sources: `backend/app/services/tokenfree_pricing.py:1-214` [backend/app/services/tokenfree_pricing.py:1-214](), `admin/src/lib/tokenfreeRecommendedModels.ts:1-80` [admin/src/lib/tokenfreeRecommendedModels.ts:1-80]()

---

## 3. Upstream Cost Resolution & Quota Parsing

When a task concludes, `parse_upstream_cost_fen()` [backend/app/services/billing/pricing.py:106-150]() inspects the execution payload for upstream cost indicators in a prioritized sequence:

1. **Explicit Cost Fields**: Checks `cost_fen` or `cost_cents` in raw usage blocks.
2. **New API Quota (`quota_consumed` / `quota`)**: Converts upstream quota units to RMB fen [backend/app/services/billing/pricing.py:124-128](). Formula: `500000 quota = 1 USD`.
3. **Kie Credits (`creditsConsumed`)**: Converts Kie generation credits using `kie_credits_to_cost_fen()` [backend/app/services/billing/pricing.py:143-149](). Default rate is `3.5 fen` per credit ($0.005/credit at ~7 CNY/USD).
4. **Token-based / Fallback Tiers**: Applies provider per-million token rates or capability-specific catalogue price tiers (e.g., Kie sunburst image tiers or resolution-based video reference seconds) [backend/app/services/billing/pricing.py:171-197]().

Sources: `docs/BILLING.md:35-46` [docs/BILLING.md:35-46](), `backend/app/services/billing/pricing.py:106-197` [backend/app/services/billing/pricing.py:106-197]()

---

## 4. Per-Capability Charge Computation

`charge_fen_for_usage()` computes the final cost and charge tuple `(cost_fen, charge_fen, used_upstream_cost)` [backend/app/services/billing/pricing.py:171-197]():

```mermaid
Title: "Billing Cost Resolution Pipeline"
graph TD
    subgraph "Invocation_Payload"
        Payload[RawUsageResponse]
    end

    subgraph "Cost_Resolution_Code"
        ParseUpstream["parse_upstream_cost_fen()"]
        CheckQuota{{"Has Quota or Credits?"}}
        ExtractQuota["QuotaToCostFen()"]
        ExtractKie["KieCreditsToCostFen()"]
        FallbackPricing["Catalog / Token Fallback"]
        UserCharge["user_charge_fen()"]
    end

    Payload --> ParseUpstream
    ParseUpstream --> CheckQuota
    CheckQuota -- "New API Quota" --> ExtractQuota
    CheckQuota -- "Kie Credits" --> ExtractKie
    CheckQuota -- "None" --> FallbackPricing
    ExtractQuota --> UserCharge
    ExtractKie --> UserCharge
    FallbackPricing --> UserCharge
```
Sources: `backend/app/services/billing/pricing.py:171-197` [backend/app/services/billing/pricing.py:171-197]()

---

## 5. Mapping Natural Language to Code Entity Space

The following diagram maps high-level billing concepts and natural language operations to their exact code entities across the FastAPI backend and admin workspace.

```mermaid
Title: "Natural Language to Code Entity Space Mapping"
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Sync["TokenFree Official Rates Sync"]
        NL_Quota["Quota & Token Parsing"]
        NL_Kie["Kie Credits Settlement"]
        NL_Preset["Recommended Model Presets"]
    end

    subgraph "CodeEntitySpace"
        CP["backend/app/services/tokenfree_pricing.py:parse_pricing_payload()"]
        PUC["backend/app/services/billing/pricing.py:parse_upstream_cost_fen()"]
        KCF["backend/app/services/billing/pricing.py:kie_credits_to_cost_fen()"]
        RP["admin/src/lib/tokenfreeRecommendedModels.ts:PRESET_MODELS"]
    end

    NL_Sync --> CP
    NL_Quota --> PUC
    NL_Kie --> KCF
    NL_Preset --> RP
```
Sources: `backend/app/services/tokenfree_pricing.py:1-60` [backend/app/services/tokenfree_pricing.py:1-60](), `backend/app/services/billing/pricing.py:45-150` [backend/app/services/billing/pricing.py:45-150](), `admin/src/lib/tokenfreeRecommendedModels.ts:1-24` [admin/src/lib/tokenfreeRecommendedModels.ts:1-24]()

---

# Page: Estimates, Freeze & Settlement

# Estimates, Freeze & Settlement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/billing/ephemeral.py
- backend/app/services/billing/estimates.py
- backend/app/services/billing/settlement.py
- backend/app/services/drama/billing_util.py
- backend/app/services/kepu_stages.py
- backend/tests/test_billing_settlement.py
- backend/tests/test_fragment_video_estimate.py
- backend/tests/test_kepu_native_audio.py
- backend/tests/test_kepu_phase_billing.py

</details>



## Purpose & Scope
This page details the pre-authorization estimation, phase-based incremental billing (particularly for the Kepu short-video pipeline), wallet ledger freeze/settle/refund mechanics, and synchronous ephemeral task execution within the `printfilm` platform [backend/app/services/billing/estimates.py:1-34](), [backend/app/services/billing/settlement.py:1-16](), [backend/app/services/billing/ephemeral.py:1-25]().

---

## 1. Pre-Authorization & Cost Estimation (`estimate_task_fen`, `estimate_phase_fen`)

Before any task or workflow phase executes, the system computes an estimated cost in `fen` (Chinese cents, where 1 RMB = 100 fen). This ensures that users have sufficient balance before resource-intensive generation begins [backend/app/services/billing/settlement.py:111-133]().

### Estimation Architecture
The entry point for task cost calculation is `estimate_task_fen()`, which inspects the `TaskRun` domain and task type [backend/app/services/billing/estimates.py:157-164](). For instance:
- **Kepu Pipeline Tasks**: `estimate_task_fen()` delegates to `estimate_phase_fen()` based on the project's current operational phase (`script`, `assets`, `videos`, `compose`) [backend/app/services/billing/estimates.py:165-179]().
- **Image Regeneration**: Evaluates official image pricing per resolution and model using `_catalog_image_fen()` [backend/app/services/billing/estimates.py:92-98,181-182]() [backend/app/services/tokenfree_pricing.py:16-20]().
- **Video Generation & Drama Fragments**: Calculates token consumption or duration-based fees using `seedance_video_billing_tokens()` [backend/app/services/drama/billing_util.py:21-25]() and applies a buffer via `_buffered_fen()` [backend/app/services/billing/estimates.py:86-89]().

```mermaid
graph TD
    A["TaskRun"] --> B["estimate_task_fen"]
    B --> C{Domain}
    C -->|kepu & project_pipeline| D["estimate_phase_fen"]
    C -->|kepu & shot_regen_image| E["_catalog_image_fen"]
    C -->|drama / fragment_video| F["seedance_video_billing_tokens"]
    D --> G["_buffered_fen"]
    E --> H["charge_fen_official_image"]
    F --> I["charge_fen_for_tokens"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Task cost estimation routing flow.*

Sources: `backend/app/services/billing/estimates.py:157-185()`, `backend/app/services/billing/settlement.py:111-133()`, `backend/app/services/drama/billing_util.py:21-28()`

---

## 2. Wallet Ledger Freeze, Settlement, & Refunds (`freeze_for_task`, `settle_task`, `_ledger`)

The billing lifecycle transitions tasks through distinct states: unbilled (`none`), reserved/frozen (`frozen`), settled (`settled`), or skipped (`skipped`) [backend/app/services/billing/settlement.py:170-210]().

### Key Functions & Data Flow
1. **Balance Pre-Check (`ensure_balance_for_task`)**: Validates that the user's available balance covers both the current task estimate and any un-frozen pending task commitments (`pending_task_commitment_fen`) [backend/app/services/billing/settlement.py:87-133](). Raises a `ValueError` with a `402` HTTP status mapper if funds are insufficient [backend/app/services/billing/settlement.py:111-133]() [backend/app/tests/test_billing_settlement.py:26-30]().
2. **Freezing (`freeze_for_task`)**: Acquires row-level locks on both the task (`_lock_task`) and the user (`_lock_user`) [backend/app/services/billing/settlement.py:63-84,171-181](). Deducts the estimated amount from `balance_fen`, increments `frozen_fen`, and appends a ledger entry via `_ledger()` with `kind="freeze"` [backend/app/services/billing/settlement.py:191-204]().
3. **Settlement (`settle_task`)**: Reconciles the frozen amount against actual recorded `UsageEvent` rows once the task completes [backend/app/services/billing/settlement.py:208-212](). Excess frozen funds are refunded to `balance_fen` (releasing `frozen_fen`), while under-estimations charge the remaining balance.

```mermaid
graph TD
    A["ensure_balance_for_task"] -->|Sufficient| B["freeze_for_task"]
    A -->|Insufficient| C["ValueError / 402"]
    B --> D["_lock_task & _lock_user"]
    D --> E["_ledger kind=freeze"]
    E --> F["TaskExecution"]
    F --> G["settle_task"]
    G --> H["Reconcile UsageEvents"]
    H -->|Refund Excess| I["Wallet balance updated"]
    H -->|Charge Deficit| I

    classDef default stroke:#000,fill:none;
```
*Figure 2: Balance verification, freezing, and settlement lifecycle.*

Sources: `backend/app/services/billing/settlement.py:39-212()`, `backend/app/tests/test_billing_settlement.py:37-111()`

---

## 3. Kepu Stage-Based Incremental Billing

To prevent over-authorization, the Kepu (science short-video) pipeline does not charge for the entire video upfront. Instead, billing is evaluated incrementally per pipeline phase [backend/tests/test_kepu_phase_billing.py:1-2]().

### Phase Resolution (`resolve_kepu_billing_phase`)
The function `resolve_kepu_billing_phase()` inspects project assets and shot completion states to determine the active billing phase [backend/app/services/kepu_stages.py:70-83]():
- **`script`**: Evaluates LLM token estimates for script generation [backend/app/services/billing/estimates.py:141-143]().
- **`assets`**: Estimates costs for missing shot images and full-project narration/TTS [backend/app/services/billing/estimates.py:100-119]() [backend/app/services/kepu_stages.py:76-79]().
- **`videos`**: Estimates costs exclusively for remaining un-rendered shot videos [backend/app/services/billing/estimates.py:123-134]() [backend/app/services/kepu_stages.py:80-81]().
- **`compose`**: Minimal estimation (1 fen) for final FFmpeg muxing [backend/app/services/billing/estimates.py:151-152]().

```mermaid
graph TD
    A["resolve_kepu_billing_phase"] --> B{Shots Exist?}
    B -->|No| C["script phase"]
    B -->|Yes| D{Images or Audio Missing?}
    D -->|Yes| E["assets phase"]
    D -->|No| F{Videos Missing?}
    F -->|Yes| G["videos phase"]
    F -->|No| H["compose phase"]

    classDef default stroke:#000,fill:none;
```
*Figure 3: Kepu pipeline phase resolution logic.*

Sources: `backend/app/services/kepu_stages.py:70-83()`, `backend/app/services/billing/estimates.py:136-155()`, `backend/tests/test_kepu_phase_billing.py:40-113()`

---

## 4. Ephemeral Tasks & Synchronous Execution (`run_billed_ephemeral`)

For lightweight, synchronous interactions such as studio tools, open APIs, and chat utilities, tasks bypass the asynchronous scheduler queue via ephemeral helpers [backend/app/services/billing/ephemeral.py:1-40]().

### Execution Flow
1. **Creation (`create_ephemeral_task_row`)**: Instantiates a `TaskRun` row initialized with step configurations from `get_task_handler()` [backend/app/services/billing/ephemeral.py:26-81]().
2. **Immediate Freeze (`freeze_for_task`)**: Pre-authorizes funds immediately [backend/app/services/billing/ephemeral.py:117-126](). If the balance is insufficient, the task fails with an `insufficient_balance` error code without altering ledger history [backend/app/services/billing/ephemeral.py:119-126]().
3. **Scoped Execution (`billing_scope`)**: Executes the provided coroutine callback within a `billing_scope(task.id)` context to track associated `UsageEvent` records [backend/app/services/billing/ephemeral.py:141-143]().
4. **Deferred Polling Option (`run_billed_ephemeral_deferred`)**: For tasks that submit asynchronous jobs to upstream providers, the task enters an `awaiting_poll` state, deferring settlement until upstream convergence [backend/app/services/billing/ephemeral.py:187-224]().

```mermaid
graph TD
    A["API Request / Chat / Tool"] --> B["create_ephemeral_task_row"]
    B --> C["freeze_for_task"]
    C -->|Success| D["billing_scope context"]
    C -->|Insufficient Balance| E["Fail task: insufficient_balance"]
    D --> F["Execute callback executor"]
    F --> G["settle_task"]
    G --> H["Commit & Refresh TaskRun"]

    classDef default stroke:#000,fill:none;
```
*Figure 4: Ephemeral task execution and billing scope flow.*

Sources: `backend/app/services/billing/ephemeral.py:26-224()`

---

# Page: Payments & Orders (ePay)

# Payments & Orders (ePay)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/billing.py
- backend/app/services/epay.py
- backend/tests/test_epay_qr_payload.py
- frontend/src/components/billing/PaymentModal.tsx
- frontend/src/components/layout/AppShell.tsx
- frontend/src/components/layout/SiteNav.tsx
- frontend/src/pages/ContactPage.tsx
- frontend/src/pages/HomePage.tsx
- frontend/src/pages/LegalDocPage.tsx
- frontend/src/pages/PricingPage.tsx

</details>



This page details the ePay integration subsystem within PRINTFILM, responsible for handling fiat top-ups, SKU catalog management, cryptographic request signing, MAPI payload negotiation (QR vs. redirect modes), and real-time frontend settlement via `PaymentModal`.

---

## 1. Purpose & Scope

The ePay subsystem integrates third-party payment gateways (specifically `pay.gitcc.com`) supporting Alipay (`alipay`) and WeChat Pay (`wxpay`) [backend/app/services/epay.py:2] to fund user wallet balances in `fen` (1 CNY = 100 fen). It handles order generation, webhook notifications, client IP forwarding, WAF bypass considerations, and frontend polling loops.

Sources: `backend/app/services/epay.py`, `backend/app/api/billing.py`, `frontend/src/components/billing/PaymentModal.tsx`

---

## 2. ePay Client Implementation & Signing

The backend ePay client [backend/app/services/epay.py:1-198] handles parameter sorting, MD5/HMAC request signing, submit field assembly, and HTTP MAPI interactions with the gateway.

### Cryptographic Signing & Verification
Parameters are sorted alphabetically, filtering out `sign`, `sign_type`, and empty/null values. The concatenated string is appended with the merchant secret key (`epay_key`) and hashed via MD5 [backend/app/services/epay.py:18-28]:

```python
def _sign_pairs(params: dict[str, Any], key: str) -> str:
    items = []
    for k in sorted(params.keys()):
        if k in {"sign", "sign_type"}:
            continue
        v = params[k]
        if v is None or v == "":
            continue
        items.append(f"{k}={v}")
    raw = "&".join(items) + str(key)
    return hashlib.md5(raw.encode("utf-8")).hexdigest().lower()
```
*Cited from `backend/app/services/epay.py` lines 18-28.*

Webhook notifications and callback parameters are verified using `hmac.compare_digest` against the recomputed signature [backend/app/services/epay.py:36-42].

### Submit Field Construction & WAF Workarounds
`build_submit_fields` [backend/app/services/epay.py:44-83] constructs standard gateway parameters. Crucially, `notify_url` avoids paths containing `/api/` to prevent web application firewall (WAF) blocks on upstream payment hosts [backend/app/services/epay.py:62-64]:

```python
    if not notify:
        notify = f"{s.public_base_url.rstrip('/')}/epay/notify"
    if not ret:
        ret = f"{s.public_base_url.rstrip('/')}/pricing?paid=1"
```
*Cited from `backend/app/services/epay.py` lines 63-66.*

### MAPI Payment Creation & Payload Routing
`create_mapi_payment` [backend/app/services/epay.py:114-197] submits an HTTP POST request to `{epay_api_url}/mapi.php` with `device="pc"`. It inspects the response for native QR codes (`qrcode`, `urlscheme`, `img`) versus cashier redirect URLs (`payurl`) [backend/app/services/epay.py:160-186]:

```python
    qr_payload = ""
    if qrcode and not _is_epay_cashier_url(qrcode, s.epay_api_url):
        qr_payload = qrcode
    elif urlscheme:
        qr_payload = urlscheme
    elif _is_image_url(img):
        qr_payload = img

    if qr_payload:
        pay_mode = "qr"
    elif payurl:
        pay_mode = "redirect"
    else:
        raise ValueError(f"易支付未返回可用支付链接（{pay_type}）")
```
*Cited from `backend/app/services/epay.py` lines 160-186.*

Sources: `backend/app/services/epay.py`, `backend/tests/test_epay_qr_payload.py`

---

## 3. Billing & Orders API

The billing router [backend/app/api/billing.py:31-180] provides endpoints for checking wallet balances, listing SKUs, and instantiating orders.

### Order Creation Flow (`POST /billing/orders`)
When a user selects a recharge SKU and payment method, `create_order` [backend/app/api/billing.py:123-180] performs the following steps:
1. Cleans up expired pending orders for the user [backend/app/api/billing.py:131].
2. Validates the requested SKU identifier against `billing.SKUS` [backend/app/api/billing.py:132-134].
3. Generates a unique trade number using the format `PF{timestamp}{user_id:04d}{uuid}` [backend/app/api/billing.py:135].
4. Persists an `Order` ORM model with `status="pending"` [backend/app/api/billing.py:136-146].
5. Invokes `epay.create_mapi_payment()` and returns checkout details [backend/app/api/billing.py:149-180].

```python
@router.post("/orders")
async def create_order(
    body: CreateOrderBody,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    await billing.close_expired_pending_orders(db, user_id=user.id)
    sku = billing.sku_by_id(body.sku_id)
    if not sku:
        raise HTTPException(status_code=400, detail="未知充值包")
    out_trade_no = f"PF{int(time.time())}{user.id:04d}{uuid.uuid4().hex[:8]}"
    order = Order(
        out_trade_no=out_trade_no,
        user_id=user.id,
        sku_id=sku["id"],
        amount_fen=int(sku["amount_fen"]),
        credit_fen=int(sku["credit_fen"]),
        pay_type=body.pay_type,
        status="pending",
    )
    db.add(order)
    await db.commit()
    ...
```
*Cited from `backend/app/api/billing.py` lines 123-146.*

Sources: `backend/app/api/billing.py`

---

## 4. Frontend Checkout & Payment Modal

The frontend pricing page (`PricingPage.tsx`) and `PaymentModal.tsx` manage the user interaction lifecycle from SKU selection to QR code scanning or cashier redirection.

### PaymentModal Lifecycle & Polling
`PaymentModal` [frontend/src/components/billing/PaymentModal.tsx:40-191] initializes a countdown timer (`expire_seconds`, default 300s) and runs two concurrent background loops:
1. **Ticker Loop**: Decrements remaining seconds every 250ms and triggers order expiration if time runs out [frontend/src/components/billing/PaymentModal.tsx:132-141].
2. **Polling Loop**: Queries `api.getBillingOrder(checkout.out_trade_no)` every 2 seconds to check if `status === 'paid'` or `status === 'closed'` [frontend/src/components/billing/PaymentModal.tsx:143-160].

```typescript
    const poll = window.setInterval(async () => {
      if (!checkout.out_trade_no) return
      try {
        const order = await api.getBillingOrder(checkout.out_trade_no)
        if (order.status === 'paid') {
          setStatus('paid')
          window.clearInterval(poll)
          window.clearInterval(tick)
          handlePaid()
        } else if (order.status === 'closed') {
          setStatus('expired')
          window.clearInterval(poll)
          window.clearInterval(tick)
        }
      } catch {
        /* ignore transient poll errors */
      }
    }, 2000)
```
*Cited from `frontend/src/components/billing/PaymentModal.tsx` lines 143-160.*

Sources: `frontend/src/pages/PricingPage.tsx`, `frontend/src/components/billing/PaymentModal.tsx`

---

## 5. Architecture & Data Flow Diagrams

### Diagram 1: Order Creation and ePay Gateway Interaction (Code Space Mapping)
This sequence diagram illustrates how backend modules and API endpoints interact when creating an order and communicating with ePay MAPI.

```mermaid
sequenceDiagram
    participant Client as "PricingPage.tsx"
    participant API as "billing.py [/billing/orders]"
    participant DB as "Database [Order Model]"
    participant EpaySvc as "epay.py [create_mapi_payment]"
    participant Gateway as "ePay Gateway [mapi.php]"

    Client->>API: "create_order(CreateOrderBody)"
    API->>DB: "close_expired_pending_orders()"
    API->>DB: "add(Order{status: pending})"
    API->>EpaySvc: "create_mapi_payment(out_trade_no, money_yuan, pay_type)"
    EpaySvc->>Gateway: "HTTP POST /mapi.php (with signed fields)"
    Gateway-->>EpaySvc: "JSON response (qrcode / payurl / code_url)"
    EpaySvc-->>API: "Parsed payload & pay_mode (qr / redirect)"
    API-->>Client: "OrderCheckout response (qr_payload, submit_url)"
```
*Sources: `frontend/src/pages/PricingPage.tsx`, `backend/app/api/billing.py`, `backend/app/services/epay.py`*

### Diagram 2: Payment Modal State Machine & Polling
This state machine diagram details the operational states of `PaymentModal.tsx` during user checkout.

```mermaid
stateDiagram-v2
    [*] --> Waiting : "Open modal with PayCheckout"
    Waiting --> Redirecting : "pay_mode == redirect (window.open)"
    Waiting --> RenderingQR : "pay_mode == qr (QRCode.toDataURL)"
    
    RenderingQR --> PollingLoop : "QR painted successfully"
    Redirecting --> PollingLoop : "Cashier opened in new tab"

    state PollingLoop {
        [*] --> CheckStatus
        CheckStatus --> WaitingApi : "Every 2s (api.getBillingOrder)"
        WaitingApi --> CheckStatus : "Status: pending"
    }

    PollingLoop --> Paid : "Order status == paid"
    PollingLoop --> Expired : "Order status == closed / timeout <= 0"

    Paid --> [*] : "Trigger onPaid() & refresh wallet"
    Expired --> [*] : "Display expired notice & call closeBillingOrder"
```
*Sources: `frontend/src/components/billing/PaymentModal.tsx`*

---

# Page: Admin Console

# Admin Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/App.tsx
- admin/src/components/layout/AdminLayout.tsx
- admin/src/pages/FinanceListPage.tsx

</details>



The Admin Console serves as the operator dashboard and backend control center for the PRINTFILM SaaS platform. It provides centralized control over system configurations, upstream model routing, financial ledgers, user accounts, project workflows, and asynchronous task queues. The console is built as a dedicated React single-page application located in the `admin/` directory [admin/src/App.tsx:34-62]() and operates behind administrative authentication guards `RequireAdmin` [admin/src/App.tsx:24-31]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Operator Dashboard"] --> B["System Settings & Routing"]
      A --> C["Finance & Daily Ledger"]
      A --> D["User & Project Management"]
      A --> E["Task Queue Monitoring"]
    end

    subgraph "Code Entity Space"
      B --> F["SettingsPage [admin/src/App.tsx:56]"]
      C --> G["FinanceListPage [admin/src/pages/FinanceListPage.tsx:28]"]
      D --> H["UsersPage [admin/src/App.tsx:41]"]
      D --> I["ProjectsPage [admin/src/App.tsx:44]"]
      E --> J["QueuesPage [admin/src/App.tsx:55]"]
      A --> K["DashboardPage [admin/src/App.tsx:40]"]
    end
```
Sources: `[admin/src/App.tsx:24-62]`, `[admin/src/pages/FinanceListPage.tsx:28-165]`

---

## 8.1 Admin Settings & Routing Panels

The administration settings subsystem manages global runtime parameters, encryption keys for upstream AI gateways, model routing catalogs, and site-level configurations. Operators can configure environment variables, secure API secrets, and adjust fallback behaviors directly through dedicated settings panels.

For details, see [Admin Settings & Routing Panels](#8.1).

Sources: `[admin/src/App.tsx:56-56]`

---

## 8.2 Dashboard, Stats & Finance

The dashboard and finance modules aggregate operational metrics, platform KPIs, and monetization ledgers. Operators can view daily financial breakdowns including local charges, calculated costs, token consumption volumes, and official upstream costs synced from TokenFree integration providers [admin/src/pages/FinanceListPage.tsx:27-58]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      T1["Daily Finance Summary"] --> T2["Local Charge vs Cost Calculation"]
      T1 --> T3["TokenFree Cost Sync"]
      T1 --> T4["Profit Margin Analysis"]
    end

    subgraph "Code Entity Space"
      T2 --> T5["FinanceListPage [admin/src/pages/FinanceListPage.tsx:28]"]
      T3 --> T6["syncOfficial [admin/src/pages/FinanceListPage.tsx:47]"]
      T4 --> T7["profitClass [admin/src/pages/FinanceListPage.tsx:21]"]
    end
```
Sources: `[admin/src/pages/FinanceListPage.tsx:21-165]`

For details, see [Dashboard, Stats & Finance](#8.2).

---

## 8.3 Users, Projects & Queues Management

The user and project management panels handle accounts, role assignments, audit logs for published works, and lifecycle controls for both Kepu (short-video) and Drama (AI series) projects [admin/src/components/layout/AdminLayout.tsx:86-118](). Additionally, the task center offers real-time visibility into asynchronous job execution queues and runtime worker pools [admin/src/components/layout/AdminLayout.tsx:122-132]().

For details, see [Users, Projects & Queues Management](#8.3).

Sources: `[admin/src/components/layout/AdminLayout.tsx:86-132]`, `[admin/src/App.tsx:41-55]`

---

# Page: Admin Settings & Routing Panels

# Admin Settings & Routing Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/api/client.ts
- admin/src/components/settings/RuntimeSettingsPanel.tsx
- admin/src/components/settings/SecretField.tsx
- admin/src/components/settings/SettingsPanel.tsx
- admin/src/components/settings/SiteSettingsPanel.tsx
- admin/src/components/tasks/TaskDetailDialog.tsx
- admin/src/lib/statusLabels.ts
- admin/src/pages/QueuesPage.tsx
- admin/src/pages/SettingsPage.tsx
- backend/app/api/admin/settings.py
- backend/app/main.py
- backend/app/schemas_settings.py

</details>



## Purpose & Scope

This page documents the technical implementation of the Admin Settings and Routing subsystem within the `printfilm` platform. It covers the backend FastAPI settings endpoints, Pydantic data schemas, frontend React operator panels (Routing, Runtime, Site, OSS, and Payment), secure secret field masking, and environment variable bootstrapping. 

---

## 1. Settings Endpoints & Pydantic Schemas

The admin settings subsystem exposes REST endpoints under `/api/admin/settings` (defined in `backend/app/api/admin/settings.py`) to manage upstream AI model configurations, logical routing rules, infrastructure keys, and runtime parameters. The state is governed by Pydantic v2 schemas defined in `backend/app/schemas_settings.py`.

### Key Endpoints and Implementation

- `GET /settings/models`: Invokes `get_admin_model_settings()` to retrieve active model parameters from the database, falling back to environment variables (`backend/app/api/admin/settings.py:64-70`).
- `PATCH /settings/models`: Invokes `patch_admin_model_settings(db, body)` to apply partial updates and validate inputs (`backend/app/api/admin/settings.py:73-85`).
- `POST /settings/models/import-env`: Invokes `import_admin_model_settings_from_env(db)` to ingest values from system environment variables into the database while skipping empty secret keys to protect existing encrypted ciphertexts (`backend/app/api/admin/settings.py:87-99`).
- `GET /settings/routing` & `PATCH /settings/routing`: Manage provider channel bindings and logical model routing via `get_admin_routing_settings()` and `patch_admin_routing_settings()` (`backend/app/api/admin/settings.py:41-61`).

```mermaid
graph TD
    Client["Admin Console (SettingsPage.tsx)"] -->|HTTP GET/PATCH| API["FastAPI Router (backend/app/api/admin/settings.py)"]
    API -->|Validates/Serializes| Schema["Pydantic Schemas (backend/app/schemas_settings.py)"]
    API -->|Reads/Writes| Service["Model Settings Service (app/services/model_settings.py)"]
    Service -->|Persists| DB["PostgreSQL Database"]

    sub-graph Sources
        S1["Sources: backend/app/api/admin/settings.py:41-99"]
        S2["Sources: backend/app/schemas_settings.py:21-145"]
    end
```
*Diagram 1: Data flow bridging administrative HTTP requests to backend service routines and persistence layers.*

**Sources:** `backend/app/api/admin/settings.py:41-99`, `backend/app/schemas_settings.py:21-145`

---

## 2. Frontend Panels & UI Component Architecture

The admin frontend settings module (`admin/src/pages/SettingsPage.tsx`) implements a tabbed workspace utilizing a centralized save context (`admin/src/components/settings/SettingsSaveContext.tsx`) and modular container components (`admin/src/components/settings/SettingsPanel.tsx`).

### Component Breakdown

- `SettingsPage`: Root page component that manages tab switching between Routing, Runtime, OSS, Payment, and Site settings (`admin/src/pages/SettingsPage.tsx:51-82`). It wraps content inside a `SettingsSaveProvider` to hoist individual tab save handlers to the unified page header.
- `SiteSettingsPanel`: Manages `public_base_url`, `ffmpeg_path`, and `ffprobe_path` configuration (`admin/src/components/settings/SiteSettingsPanel.tsx:11-114`).
- `RuntimeSettingsPanel`: Controls pipeline execution concurrency (`pipeline_image_concurrency`, `pipeline_video_concurrency`), polling intervals, and video generation limits (`admin/src/components/settings/RuntimeSettingsPanel.tsx:15-188`).
- `SettingsTabShell`: Registers the active tab's save action with the page header slot (`admin/src/components/settings/SettingsPanel.tsx:39-62`).

```mermaid
graph TD
    Page["SettingsPage (admin/src/pages/SettingsPage.tsx)"] --> Header["SettingsPageHeader"]
    Header --> SaveContext["SettingsSaveProvider"]
    Page --> Tabs["Tab Selector (routing, runtime, oss, payment, site)"]
    Tabs --> Site["SiteSettingsPanel"]
    Tabs --> Runtime["RuntimeSettingsPanel"]
    Site --> Shell["SettingsTabShell"]
    Runtime --> Shell
    Shell -->|"Registers onSave()"| SaveContext

    sub-graph Sources
        S1["Sources: admin/src/pages/SettingsPage.tsx:25-90"]
        S2["Sources: admin/src/components/settings/SiteSettingsPanel.tsx:11-114"]
        S3["Sources: admin/src/components/settings/SettingsPanel.tsx:31-62"]
    end
```
*Diagram 2: Frontend component hierarchy and state hoisting flow for system settings.*

**Sources:** `admin/src/pages/SettingsPage.tsx:25-90`, `admin/src/components/settings/SiteSettingsPanel.tsx:11-114`, `admin/src/components/settings/SettingsPanel.tsx:31-62`

---

## 3. Secret Field Masking & Environment Import

To protect sensitive API credentials (such as OpenAI keys, TokenFree keys, OSS secrets, and SMTP passwords), the backend masks secret values during read operations and implements conditional patching.

### Secret Masking & Patching Logic

- **Read Phase**: `AdminModelSettingsOut` returns boolean presence flags (e.g., `has_openai_api_key`, `has_ark_api_key`, `has_oss_access_key_id`) while setting raw secret string fields to empty strings (`backend/app/schemas_settings.py:24-48`).
- **Patch Phase**: `AdminModelSettingsPatch` accepts optional strings and boolean clearing flags (e.g., `clear_openai_api_key`) (`backend/app/schemas_settings.py:146-211`). If a secret field is omitted or left blank without an explicit clear flag, the existing stored secret remains untouched.
- **Environment Import**: The `admin_import_model_settings_from_env` endpoint reads OS environment variables, importing non-empty settings into the database table while skipping unconfigured secret fields (`backend/app/api/admin/settings.py:87-99`).
- **UI Component**: The `SecretField` component provides a password-masked input with an inline status indicator (`"已配置"`) and a clear action button (`admin/src/components/settings/SecretField.tsx:14-48`).

```mermaid
graph TD
    Input["User Input / SecretField.tsx"] -->|PATCH /settings/models| API["admin_patch_model_settings"]
    API -->|Validates Patch| Schema["AdminModelSettingsPatch"]
    Schema -->|Conditional Update| Service["patch_admin_model_settings()"]
    Service -->|Check blank / clear flag| DB[(Database Store)]
    DB -->|Mask Secrets| Out["AdminModelSettingsOut (has_keys: bool)"]

    sub-graph Sources
        S1["Sources: backend/app/api/admin/settings.py:73-85"]
        S2["Sources: backend/app/schemas_settings.py:21-48,146-211"]
        S3["Sources: admin/src/components/settings/SecretField.tsx:14-48"]
    end
```
*Diagram 3: End-to-end secret processing flow from the UI secret component to database masking.*

**Sources:** `backend/app/api/admin/settings.py:73-85`, `backend/app/schemas_settings.py:21-48`, `backend/app/schemas_settings.py:146-211`, `admin/src/components/settings/SecretField.tsx:14-48`

---

# Page: Dashboard, Stats & Finance

# Dashboard, Stats & Finance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/index.css
- admin/src/pages/DashboardPage.tsx
- admin/src/pages/DramaProjectsPage.tsx
- admin/src/pages/OrdersPage.tsx
- admin/src/pages/ProjectsPage.tsx
- admin/src/pages/dashboard/DashboardInsightGrid.tsx
- admin/src/pages/dashboard/DashboardKpiCard.tsx
- admin/src/pages/dashboard/DashboardPeriodKpis.tsx
- admin/src/pages/dashboard/UsageDistributionChart.tsx
- admin/src/pages/dashboard/UsageTrendChart.tsx
- admin/src/pages/dashboard/dashboardInsightMaps.tsx
- admin/src/pages/dashboard/dashboardMetrics.ts
- backend/app/api/admin/dashboard.py
- backend/app/api/admin/finance.py
- backend/app/services/admin/finance.py
- backend/app/services/admin/stats.py
- backend/tests/test_admin_finance.py
- backend/tests/test_admin_stats.py

</details>



This page details the operator dashboard, statistical aggregation services, financial reconciliation, and financial data management APIs within the PRINTFILM admin console subsystem. It covers backend SQL aggregation models, query parameter validation, API routes, and frontend dashboard components.

---

## 1. Admin Stats & Aggregation Service

The backend statistical engine aggregates multi-dimensional usage data from `UsageEvent`, `Order`, `Project`, and `DramaProject` models to support the operator dashboard KPIs, trend analysis, and user rankings [backend/app/services/admin/stats.py:12-13]().

### Core Aggregation Functions

- **`build_admin_dashboard_stats`**: Assembles comprehensive dashboard metrics for a given window ($1, 7, 14,$ or $30$ days), applying domain and capability filters [backend/app/services/admin/stats.py:144-151]().
- **`_usage_window_totals`**: Computes total call counts, total user charges (`charge_fen`), and total execution costs (`cost_fen`) within a specific time window [backend/app/services/admin/stats.py:80-102]().
- **`_group_usage`**: Groups usage events by capability or domain, calculating totals and ordering results by descending charge volume [backend/app/services/admin/stats.py:105-142]().

```mermaid
graph TD
    A["HTTP GET /api/admin/stats"] --> B["admin_stats() in backend/app/api/admin/dashboard.py"]
    B --> C["build_admin_dashboard_stats() in backend/app/services/admin/stats.py"]
    C --> D["_usage_window_totals() (Window Sums)"]
    C --> E["_group_usage() (By Capability & Domain)"]
    C --> F["Daily Series Padding & SQL CAST(created_at, Date)"]
    D --> G["Return AdminStatsOut Schema"]
    E --> G
    F --> G

    subcode ["Code Entity Space"]
        B:::code
        C:::code
        D:::code
        E:::code
    end

    classDef code font-family:monospace;
    
    %% Sources: backend/app/api/admin/dashboard.py:41-80, backend/app/services/admin/stats.py:80-151
```

Sources: `backend/app/services/admin/stats.py:80-151` [backend/app/services/admin/stats.py:80-151](), `backend/app/api/admin/dashboard.py:41-80` [backend/app/api/admin/dashboard.py:41-80]()

---

## 2. Financial Daily Control & Cost Reconciliation

Financial reconciliation matches local execution costs against upstream official API expenditures (from TokenFree) to calculate daily margins and profitability [backend/app/services/admin/finance.py:1-2]().

### Reconciliation Logic

- **`build_finance_daily_list`**: Queries local daily usage via `_local_usage_daily` and merges it with upstream snapshot rows from `UpstreamUsageDaily` [backend/app/services/admin/finance.py:58-76]().
- **`_profit_fen`**: Determines net profit in fen. It prioritizes actual upstream official costs (`actual_cost_fen`) when available, falling back to local estimated costs (`cost_fen`) if upstream data is absent [backend/app/services/admin/finance.py:52-55]().

```mermaid
graph TD
    A["build_finance_daily_list()"] --> B["_local_usage_daily() (SQL GROUP BY CAST AS Date)"]
    A --> C["Query UpstreamUsageDaily table"]
    B --> D["Merge Local & Upstream By Date Key"]
    C --> D
    D --> E["_profit_fen() Calculation"]
    E --> F["Return AdminFinanceDailyOut Schema"]

    subcode ["Code Entity Space"]
        A:::code
        B:::code
        E:::code
    end

    classDef code font-family:monospace;

    %% Sources: backend/app/services/admin/finance.py:20-135
```

Sources: `backend/app/services/admin/finance.py:20-135` [backend/app/services/admin/finance.py:20-135]()

---

## 3. Admin Dashboard & Finance APIs

The admin router exposes secured REST endpoints protected by `get_current_admin` [backend/app/api/admin/dashboard.py:47]().

### Endpoints and Parameter Validation

- `GET /api/admin/stats`: Accepts `days` (restricted to fixed tiers: $1, 7, 14, 30$), `domain`, `capability`, and `top_metric` (`charge`, `cost`, `calls`) [backend/app/api/admin/dashboard.py:41-49]().
- `GET /api/admin/stats/upstream-usage`: Retrieves upstream usage comparisons over the last $N$ days [backend/app/api/admin/dashboard.py:82-90]().
- `POST /api/admin/stats/upstream-usage/sync`: Triggers manual synchronization of upstream usage snapshots [backend/app/api/admin/dashboard.py:93-105]().
- `GET /api/admin/finance/daily`: Returns daily financial breakdowns including charge, local cost, actual upstream cost, tokens, and profit margin percentage [backend/app/api/admin/finance.py:15-23]().
- `POST /api/admin/finance/daily/sync`: Refreshes official cost snapshots and returns updated daily finance items [backend/app/api/admin/finance.py:26-39]().

Validation helper functions enforce allowed query options:
- `_validate_stats_days(raw: int) -> int` [backend/app/api/admin/dashboard.py:25-30]()
- `_normalize_top_metric(raw: str) -> str` [backend/app/api/admin/dashboard.py:33-38]()

Sources: `backend/app/api/admin/dashboard.py:21-105` [backend/app/api/admin/dashboard.py:21-105](), `backend/app/api/admin/finance.py:15-40` [backend/app/api/admin/finance.py:15-39]()

---

## 4. Frontend Console Integration

The admin frontend implements interactive dashboards (`DashboardPage`) and transaction management (`OrdersPage`) leveraging React state synchronization with backend statistical APIs [admin/src/pages/DashboardPage.tsx:73-81]().

### Key Frontend Components

- **`DashboardPage`**: Provides section tab switching (`overview`, `finance`, `usage`, `projects`), gradient KPI card headers (`DashboardKpiCard`, `DashboardPeriodKpis`), and interactive chart widgets (`UsageTrendChart`, `UsageDistributionChart`, `TopUsersRankingChart`) [admin/src/pages/DashboardPage.tsx:32-41]().
- **`DashboardPeriodKpis`**: Secondary KPI grid reflecting dynamic time windows, calculating range-bound calls, charges, gross profit, and profit percentages [admin/src/pages/dashboard/DashboardPeriodKpis.tsx:15-56]().
- **`OrdersPage`**: Tabbed management console (`orders`, `ledger`, `usage`) allowing operators to filter recharge orders, wallet ledger entries, and granular task usage events [admin/src/pages/OrdersPage.tsx:27-77]().

Sources: `admin/src/pages/DashboardPage.tsx:73-182` [admin/src/pages/DashboardPage.tsx:73-182](), `admin/src/pages/OrdersPage.tsx:27-124` [admin/src/pages/OrdersPage.tsx:27-124](), `admin/src/pages/dashboard/DashboardPeriodKpis.tsx:15-56` [admin/src/pages/dashboard/DashboardPeriodKpis.tsx:15-56]()

---

# Page: Users, Projects & Queues Management

# Users, Projects & Queues Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/components/admin/UserDetailDrawer.tsx
- admin/src/components/settings/SecretField.tsx
- admin/src/components/settings/SettingsPanel.tsx
- admin/src/components/tasks/TaskDetailDialog.tsx
- admin/src/lib/statusLabels.ts
- admin/src/pages/QueuesPage.tsx
- admin/src/pages/UsersPage.tsx
- admin/src/pages/dashboard/DashboardFilters.tsx
- admin/src/pages/dashboard/TopUsersRankingChart.tsx
- backend/app/api/admin/drama_projects.py
- backend/app/api/admin/projects.py
- backend/app/services/admin/__init__.py

</details>



## Purpose and Scope
This page documents the administrative capabilities for managing users, projects (both standard AI short-video "Kepu" projects and serialized "Drama" projects), and monitoring asynchronous task queues within the PRINTFILM admin console. Operators use these tools to inspect user balances, audit financial ledgers, troubleshoot failing project generation pipelines, and monitor task queue throughput in real time.

Sources: `admin/src/pages/UsersPage.tsx`, `admin/src/components/admin/UserDetailDrawer.tsx`, `backend/app/api/admin/projects.py`, `backend/app/api/admin/drama_projects.py`, `admin/src/pages/QueuesPage.tsx`, `admin/src/components/tasks/TaskDetailDialog.tsx`

---

## 1. User Management & Detail Drawer

The user management subsystem enables administrators to query platform users, adjust role permissions (`user` vs `admin`), and inspect or modify wallet balances denominated in RMB fen.

### Implementation Details
* **User List View (`UsersPage`)**: Located in `admin/src/pages/UsersPage.tsx`, this component manages search input (`q`), role filters, pagination, and platform summary statistics [admin/src/pages/UsersPage.tsx:25-74]. It communicates with backend REST endpoints to fetch user rows and updates balances via PATCH requests [admin/src/pages/UsersPage.tsx:96-103].
* **Balance Accounting**: Monetary values are stored as integers representing fen (cents) in the database but rendered as yuan using `fenToYuan()` utilities [admin/src/pages/UsersPage.tsx:85-94].
* **User Detail Drawer (`UserDetailDrawer`)**: Implemented in `admin/src/components/admin/UserDetailDrawer.tsx`, this drawer provides a tabbed interface aggregating user metadata, recent orders, wallet ledger entries, and usage events for a selected `userId` [admin/src/components/admin/UserDetailDrawer.tsx:33-87].

```mermaid
graph TD
    subgraph "Frontend Code Space"
    UP["UsersPage.tsx"] -->|search/filter| API_U["api /api/admin/users"]
    UP -->|click user| UDD["UserDetailDrawer.tsx"]
    UDD -->|fetch orders| API_O["api /api/admin/orders"]
    UDD -->|fetch ledger| API_L["api /api/admin/ledger"]
    UDD -->|fetch usage| API_UE["api /api/admin/usage-events"]
    end

    subgraph "Backend REST Controllers"
    API_U -->|list_users| DB[(Database)]
    API_O -->|list_orders| DB
    API_L -->|list_ledger| DB
    API_UE -->|list_usage_events| DB
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class UP,UDD,API_U,API_O,API_L,API_UE,DB default;
```
*Figure 1: User management data flow and component hierarchy bridging frontend UI components to backend endpoints.*

Sources: `admin/src/pages/UsersPage.tsx:1-118`, `admin/src/components/admin/UserDetailDrawer.tsx:33-105`

---

## 2. Project & Drama Project Admin APIs

Operators require dedicated triage views for production failures across two distinct project models: Standard Kepu short-video projects (`Project`) and Serialized Drama projects (`DramaProject`).

### Project Triage API (`/api/admin/projects`)
Defined in `backend/app/api/admin/projects.py`, this router handles paginated listing and deep inspection of short-video projects [backend/app/api/admin/projects.py:25-96].
* **Joins & Aggregations**: Automatically joins with the owner `User` model, counts associated `Shot` records, and aggregates financial charges via `aggregate_usage_summary()` [backend/app/api/admin/projects.py:36-64].
* **Detail Payload (`AdminProjectDetailOut`)**: Returns full project attributes along with associated shot summaries (`AdminShotBriefOut`) and recent task run executions (`AdminTaskBriefOut`) [backend/app/api/admin/projects.py:113-168].

### Drama Project Triage API (`/api/admin/drama-projects`)
Defined in `backend/app/api/admin/drama_projects.py`, this router oversees serialized AI comic-drama projects [backend/app/api/admin/drama_projects.py:1-19].
* **Relationships**: Loads related `DramaEpisode`, `DramaAsset`, and `DramaScript` entities using SQLAlchemy `selectinload` and correlated scalar subqueries [backend/app/api/admin/drama_projects.py:103-119].
* **Status Extraction**: Extracts summary statuses from script params (`_script_status`) and generation statuses from asset params (`_asset_generation_status`) [backend/app/api/admin/drama_projects.py:68-87].

```mermaid
graph TD
    subgraph "Code Entity Space: backend/app/api/admin"
    REQ_P["list_projects()"] -->|SQLAlchemy| DB_P[(Project & Shot Models)]
    REQ_DP["list_drama_projects()"] -->|SQLAlchemy| DB_DP[(DramaProject & DramaEpisode Models)]
    REQ_P --> USG["aggregate_usage_summary()"]
    REQ_DP --> USG
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class REQ_P,REQ_DP,DB_P,DB_DP,USG default;
```
*Figure 2: Backend admin API architecture for project inspection and usage aggregation.*

Sources: `backend/app/api/admin/projects.py:25-169`, `backend/app/api/admin/drama_projects.py:90-263`

---

## 3. Task Queue Monitoring & Unified Task Platform

The task queue monitoring interface provides operators with complete visibility into asynchronous background tasks, step execution, billing deductions, and failure debugging.

### Monitoring & Polling (`QueuesPage`)
* **Auto-Refresh**: Implemented in `admin/src/pages/QueuesPage.tsx`, the queue monitor polls `/api/admin/tasks/stats` and `/api/admin/tasks` on a fixed interval (`REFRESH_MS = 15000` ms) [admin/src/pages/QueuesPage.tsx:19, 117-172].
* **Filtering**: Supports composite filters including task domain (`domain`), execution status (`status`), task type (`task_type`), and user ID [admin/src/pages/QueuesPage.tsx:109-136].
* **Cancellation**: Operators can trigger task cancellation via POST requests to `/api/admin/tasks/{id}/cancel` for non-terminal tasks [admin/src/pages/QueuesPage.tsx:178-188].

### Task Detail Dialog (`TaskDetailDialog`)
* **Tabular Breakdown**: Found in `admin/src/components/tasks/TaskDetailDialog.tsx`, the dialog organizes deep inspection into five tabs: `overview`, `billing`, `steps`, `events`, and raw `json` [admin/src/components/tasks/TaskDetailDialog.tsx:26].
* **Status Translation**: Statuses, domains, and task types are mapped to human-readable Chinese strings using `admin/src/lib/statusLabels.ts` (e.g., `TASK_STATUS_LABELS`, `TASK_DOMAIN_LABELS`, `TASK_TYPE_LABELS`) [admin/src/lib/statusLabels.ts:57-103].

Sources: `admin/src/pages/QueuesPage.tsx:89-188`, `admin/src/components/tasks/TaskDetailDialog.tsx:126-211`, `admin/src/lib/statusLabels.ts:57-103`

---

# Page: Testing & Quality

# Testing & Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/pytest.ini
- backend/requirements-dev.txt
- backend/tests/conftest.py
- backend/tests/test_billing_integration.py

</details>



## Purpose and Scope

The `printfilm` backend relies on a comprehensive `pytest` suite designed to validate core domain logic, task state transitions, and billing mechanics [backend/tests/test_billing_integration.py:1-197] under simulated concurrent conditions. Because AI pipelines involve non-deterministic upstream calls and credit ledgers, testing prioritizes database transaction isolation, mocking external pricing networks, and validating strict pre-authorization rules.

This page serves as a high-level overview of the testing methodology. For detailed implementation guides and coverage breakdowns, see the child pages:
- [Test Infrastructure](#9.1) — conftest fixtures, pytest.ini configuration, development requirements, and integration test patterns.
- [Domain Test Coverage Map](#9.2) — coverage of pricing, seedance segments, fragments, task runtimes, and TTS fallbacks.

---

## Test Suite Architecture & Conventions

The test suite is structured around `pytest` and `pytest-asyncio`, configured via `[pytest]` settings in `backend/pytest.ini` [backend/pytest.ini:1-6]. Test dependencies are declared in `backend/requirements-dev.txt` [backend/requirements-dev.txt:1-4]. To prevent accidental modification or pollution of production data, integration tests enforce automatic database name derivation and transaction rollback per test case [backend/tests/conftest.py:1-166].

```mermaid
graph TD
    pytestIni["pytest.ini"] --> testRunner["pytest Runner"]
    devReqs["requirements-dev.txt"] --> testRunner
    testRunner --> conftest["conftest.py Fixtures"]
    conftest --> dbSession["db_session (AsyncSession)"]
    dbSession --> billingTest["test_billing_integration.py"]

    style pytestIni fill:#none
    style testRunner fill:#none
    style devReqs fill:#none
    style conftest fill:#none
    style dbSession fill:#none
    style billingTest fill:#none
```
*Figure 1: Test execution and fixture bootstrapping flow.*

Sources: [backend/pytest.ini:1-5](), [backend/requirements-dev.txt:1-3](), [backend/tests/conftest.py:1-165](), [backend/tests/test_billing_integration.py:1-197]()

---

## Child Page References

- **Test Infrastructure**: Covers the details of `_resolve_test_database_url` and `_ensure_test_database` in `backend/tests/conftest.py`, `skip_tokenfree_pricing_network` and `billing_enabled` test fixtures, and session rollback strategies. See [Test Infrastructure](#9.1).
- **Domain Test Coverage Map**: Details specific test files covering billing lifecycle verification (`test_freeze_settle_refunds_unused_estimate`, `test_ensure_balance_rejects_insufficient_funds`), task state management, and edge-case mocking. See [Domain Test Coverage Map](#9.2).

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/pytest.ini
- backend/requirements-dev.txt
- backend/tests/conftest.py
- backend/tests/test_billing_integration.py

</details>



The purpose of this page is to describe the test infrastructure for the `printfilm` backend (`backend/tests/`) [backend/tests/conftest.py:1](). It covers test configuration (`pytest.ini`), development dependencies (`requirements-dev.txt`), database isolation patterns via `conftest.py`, and core integration test practices such as wallet billing lifecycle verification (`backend/tests/test_billing_integration.py`) [backend/tests/test_billing_integration.py:1]().

---

## 1. Development & Test Dependencies

The development and testing environment builds upon the main backend runtime requirements by adding modern asynchronous testing frameworks (`pytest`, `pytest-asyncio`) [backend/requirements-dev.txt:1-3]().

- **`pytest` (8.3.5)**: The core testing framework used for discovering and running unit and integration tests.
- **`pytest-asyncio` (0.25.3)**: Provides support for testing asynchronous `async def` test functions natively with automatic event loop scope management.

Sources: [backend/requirements-dev.txt:1-3]()

---

## 2. Pytest Configuration

The test suite behavior is configured via `pytest.ini` [backend/pytest.ini:1-5]() at the backend root directory. It enforces automatic asynchronous mode execution and sets up the import paths for the test runner.

```ini
[pytest]
asyncio_mode = auto
asyncio_default_fixture_loop_scope = function
testpaths = tests
pythonpath = .
```

- `asyncio_mode = auto`: Automatically treats all `async def` test functions as coroutines without requiring explicit `@pytest.mark.asyncio` markers on every single test.
- `asyncio_default_fixture_loop_scope = function`: Sets the asyncio loop scope isolation to individual test functions.
- `testpaths = tests`: Tells pytest to scan the `tests/` directory for test suites.
- `pythonpath = .`: Ensures the root package directory is included in `sys.path`.

Sources: [backend/pytest.ini:1-5]()

---

## 3. Test Fixtures and Database Isolation (`conftest.py`)

Integration tests run against a real PostgreSQL instance. To ensure safety, data isolation, and avoid corrupting development or production databases, `conftest.py` implements a strict database derivation and rollback strategy [backend/tests/conftest.py:1-123]().

### Database Isolation Architecture

```mermaid
graph TD
    subgraph "Test Execution"
        A[pytest starts] --> B[db_session fixture]
        B --> C[_resolve_test_database_url]
        C --> D{Contains test?}
        D -->|No| E[Append _test suffix]
        D -->|Yes| F[Use raw URL]
        E --> G[_ensure_test_database]
        G --> H[Connect to postgres maint db]
        H --> I[CREATE DATABASE <name>_test]
        I --> J[create_async_engine]
        J --> K[Base.metadata.create_all]
        K --> L[_apply_schema_patches]
        L --> M[Start outer transaction & savepoint]
        M --> N[Yield AsyncSession to test]
        N --> O[Rollback outer transaction]
    end
```
*Figure 9.1.1: Database isolation and test setup flow.*

Sources: [backend/tests/conftest.py:1-123]()

### Key Conftest Functions & Fixtures

1. **`_resolve_test_database_url(raw_url: str)`**: Parses the database URL and dynamically appends `_test` to the database name if it doesn't already contain `test` [backend/tests/conftest.py:28-37](). It protects against running tests against production database names by running validation regex `_DB_NAME_RE` [backend/tests/conftest.py:25]().
2. **`_ensure_test_database(test_url: str, test_name: str)`**: Connects to the default `postgres` maintenance database under `AUTOCOMMIT` isolation to safely create the target test database if it does not yet exist [backend/tests/conftest.py:40-53]().
3. **`skip_tokenfree_pricing_network`**: An autouse fixture that mocks out external network requests to TokenFree pricing services during tests, falling back to local defaults to keep tests fast and deterministic [backend/tests/conftest.py:56-69]().
4. **`billing_enabled`**: A fixture that explicitly enables billing flags and sets a predictable estimation buffer (`1.0`) [backend/tests/conftest.py:71-78]().
5. **`db_session`**: An async fixture that sets up all ORM models (`app.models`, `app.models_agent`, `app.models_api`, `app.models_drama`, `app.models_settings`, `app.models_tasks`), runs schema patches, and wraps each test in an outer transaction rollback block (`join_transaction_mode="create_savepoint"`) so that changes never persist across tests [backend/tests/conftest.py:79-123]().
6. **`make_user` & `make_task`**: Helper factories used across integration tests to seed test user profiles with customizable balances and `TaskRun` entities [backend/tests/conftest.py:125-165]().

Sources: [backend/tests/conftest.py:1-165]()

---

## 4. Integration Test Patterns

Integration tests combine FastAPI database sessions, asynchronous service execution, and mock components to validate end-to-end subsystem behavior. A primary example is the billing ledger integration test suite (`backend/tests/test_billing_integration.py`) [backend/tests/test_billing_integration.py:1-197]().

### Task Billing & Ledger Lifecycle Flow

```mermaid
sequenceDiagram
    participant Test as test_freeze_settle_refunds
    participant DB as db_session (PostgreSQL)
    participant User as User Model
    participant Task as TaskRun Model
    participant Billing as Settlement / Usage Service

    Test->>DB: make_user(balance_fen=10000)
    Test->>DB: make_task(domain="drama", task_type="agent_chat")
    Test->>Billing: freeze_for_task(db_session, task)
    Billing->>User: Deduct funds & increment frozen_fen
    Billing->>Task: Update billing_status = "frozen"
    
    Note over Test, Billing: Record usage inside billing scope
    Test->>Billing: billing_scope(task.id) -> record_line(...)
    
    Test->>Billing: settle_task(db_session, task.id)
    Billing->>User: Settle usage, release remaining frozen funds (refund)
    Billing->>Task: Update billing_status = "settled"
    Billing->>DB: Create settled UsageEvent record
```
*Figure 9.1.2: Sequence flow for freeze, usage recording, and settlement verification in integration tests.*

Sources: [backend/tests/test_billing_integration.py:24-70]()

### Test Coverage Highlights in `test_billing_integration.py`
- **`test_freeze_settle_refunds_unused_estimate`**: Validates the full financial loop: pre-authorization freeze, partial token consumption inside a `billing_scope`, and final settlement with automatic refund of unused frozen balances [backend/tests/test_billing_integration.py:24-70]().
- **`test_ensure_balance_rejects_insufficient_funds`**: Asserts that tasks cannot be queued when a user's wallet balance is insufficient [backend/tests/test_billing_integration.py:72-80]().
- **`test_billing_disabled_skips_wallet_but_settles_usage`**: Ensures that when billing is globally toggled off via configuration settings, wallet locks are bypassed while usage lines are still correctly tracked [backend/tests/test_billing_integration.py:168-197]().

Sources: [backend/tests/test_billing_integration.py:24-197]()

---

# Page: Domain Test Coverage Map

# Domain Test Coverage Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/tests/test_episode_video_cancel_clear.py
- backend/tests/test_media_model_presets.py
- backend/tests/test_seedance_create_error_format.py
- backend/tests/test_seedance_resolutions.py
- backend/tests/test_seedream_size_pro_cap.py
- backend/tests/test_visual_prompt_incoming.py

</details>



This page documents the backend test suite coverage map for PRINTFILM, focusing on domain-specific validations, model pricing presets, Seedance segment parameters, drama fragments, task runtime mechanics, and Text-to-Speech (TTS) fallbacks. It details which test files cover each critical domain and how to run them locally.

---

## 1. Scope & Execution Overview

The backend test suite is built on `pytest` and resides in `backend/tests/`. It covers foundational infrastructure (`conftest.py`), model routing, generation payloads, asset management, and billing.

### Running the Tests
To execute the domain test suite inside the backend container or virtual environment:
```bash
# Run all tests
pytest

# Run a specific domain test file
pytest backend/tests/test_media_model_presets.py

# Run with verbose output and live logs
pytest -v -s backend/tests/test_seedance_resolutions.py
```

Sources:
- `backend/tests/test_media_model_presets.py:1-139` ()
- `backend/tests/test_seedance_resolutions.py:1-113` ()

---

## 2. Domain Test Coverage Matrix

The following map associates key system capabilities and subsystems with their corresponding test implementation files and code paths:

| Domain / Capability | Primary Test File | Key Validations & Assertions | Code Entities Tested |
| :--- | :--- | :--- | :--- |
| **Model Presets & Pricing** | `backend/tests/test_media_model_presets.py` | Preset channel model coverage, alias clamping (`seedance-2.5` $\to$ `seedance-2-5`), media catalog builders | `app.services.media_model_presets`, `app.services.media_catalog` |
| **Seedance Resolutions & Duration** | `backend/tests/test_seedance_resolutions.py` | Mini/Fast vs 2.5 resolution limits, MiniMax duration clamps (`4s` to `15s`), 1080p restrictions | `app.services.seedance_resolutions`, `app.services.drama.build_seedance_generate_body` |
| **Seedream Pro Pixels & Size** | `backend/tests/test_seedream_size_pro_cap.py` | Pro max pixel threshold (`4,624,220`), 3K resolution downscaling, compact model 1K force | `app.services.drama.seedream_options` |
| **Visual Prompt Resolution** | `backend/tests/test_visual_prompt_incoming.py` | Ensuring incoming task prompts override stored legacy `visualPrompt` values | `app.services.drama.visual_prompt`, `DramaAsset`, `DramaProject` |
| **Episode Video Caching & Cancel** | `backend/tests/test_episode_video_cancel_clear.py` | In-process cancellation flag management and idempotent clearing | `app.services.drama.jobs` |
| **Seedance Error Localization** | `backend/tests/test_seedance_create_error_format.py` | Translating upstream API error codes/messages (e.g., audio duration) into localized Chinese labels | `app.services.ark` (`_format_seedance_create_error`) |

Sources:
- `backend/tests/test_media_model_presets.py:1-139` ()
- `backend/tests/test_seedance_resolutions.py:1-113` ()
- `backend/tests/test_seedream_size_pro_cap.py:1-53` ()
- `backend/tests/test_visual_prompt_incoming.py:1-57` ()
- `backend/tests/test_episode_video_cancel_clear.py:1-20` ()
- `backend/tests/test_seedance_create_error_format.py:1-37` ()

---

## 3. Natural Language to Code Entity Mapping

The diagram below connects high-level domain concepts (Pricing, Seedance Segments, Task Runtime, TTS Fallbacks) directly to their implementing modules and validation functions in the codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_Pricing["Model Pricing & Presets"]
        NL_Seedance["Seedance Segments & Resolutions"]
        NL_Seedream["Seedream Pro Size Limits"]
        NL_Prompt["Visual Prompt Overrides"]
        NL_Errors["Seedance Error Localization"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE_Presets["app/services/media_model_presets.py"]
        CE_Resolutions["app/services/seedance_resolutions.py"]
        CE_Seedream["app/services/drama/seedream_options.py"]
        CE_Prompt["app/services/drama/visual_prompt.py"]
        CE_Ark["app/services/ark.py"]
        
        CE_TestPresets["backend/tests/test_media_model_presets.py"]
        CE_TestResolutions["backend/tests/test_seedance_resolutions.py"]
        CE_TestSeedream["backend/tests/test_seedream_size_pro_cap.py"]
        CE_TestPrompt["backend/tests/test_visual_prompt_incoming.py"]
        CE_TestErrors["backend/tests/test_seedance_create_error_format.py"]
    end

    NL_Pricing --> CE_Presets
    NL_Seedance --> CE_Resolutions
    NL_Seedream --> CE_Seedream
    NL_Prompt --> CE_Prompt
    NL_Errors --> CE_Ark

    CE_Presets --> CE_TestPresets
    CE_Resolutions --> CE_TestResolutions
    CE_Seedream --> CE_TestSeedream
    CE_Prompt --> CE_TestPrompt
    CE_Ark --> CE_TestErrors
```

Sources:
- `backend/tests/test_media_model_presets.py:1-29` ()
- `backend/tests/test_seedance_resolutions.py:1-15` ()
- `backend/tests/test_seedream_size_pro_cap.py:1-9` ()
- `backend/tests/test_visual_prompt_incoming.py:1-12` ()
- `backend/tests/test_seedance_create_error_format.py:1-27` ()

---

## 4. Detailed Test Suite Architecture

### Model Presets and Clamping Validation
The test suite in `backend/tests/test_media_model_presets.py` verifies that logical models (such as `kimi-k2.6`, `seedream-5-0-pro`, `gpt-image-2`, `seedance-2-5`, `MiniMax-H3`, and `gemini-3.1-flash-tts`) correctly resolve capability buckets and clamp unallowed options.

```mermaid
graph TD
    InputModel["Raw Model ID / Alias"] --> CheckPreset{"is_preset_model()"}
    CheckPreset -->|False| ClampDefault["clamp_default_to_preset()"]
    CheckPreset -->|True| ValidateCaps["model_generation_options()"]
    ClampDefault --> ValidateCaps
    ValidateCaps --> CheckRes["Allowed Resolutions & Aspect Ratios"]
    ValidateCaps --> CheckDur["Duration Bounds (Min/Max)"]
```

For instance, `test_build_body_clamps_minimax_duration` ensures that requesting a 30-second duration on `MiniMax-H3` is automatically clamped to 15 seconds, and resolution is downgraded to `720p` [backend/tests/test_media_model_presets.py:51-66]().

Sources:
- `backend/tests/test_media_model_presets.py:1-139` ()

### Seedance Resolution and Audio Constraint Verification
Seedance models enforce strict resolution and audio duration bounds. `backend/tests/test_seedance_resolutions.py` validates that:
1. Mini and Fast variants exclude `1080p` and fall back to `480p` or `720p` [backend/tests/test_seedance_resolutions.py:11-14]().
2. Seedance 2.5 allows full `1080p` support [backend/tests/test_seedance_resolutions.py:16-23]().
3. Upstream errors indicating audio duration shorter than `1.8s` are formatted with localized content labels (e.g., character or scene names) via `_format_seedance_create_error` [backend/tests/test_seedance_create_error_format.py:6-28]().

Sources:
- `backend/tests/test_seedance_resolutions.py:1-73` ()
- `backend/tests/test_seedance_create_error_format.py:1-37` ()

---

## 5. Summary of Key Test Assertions

- **Pixel Cap Enforcements**: `test_pro_clamps_3k_to_2k_pixel` ensures that Seedream Pro model requests never exceed `4,624,220` total pixels, protecting upstream gateway connections from payload rejection [backend/tests/test_seedream_size_pro_cap.py:11-20]().
- **Prompt Precedence**: `test_incoming_prompt_beats_stored_visual_prompt` verifies that newly provided generation prompts take precedence over outdated `visualPrompt` entries stored in project assets [backend/tests/test_visual_prompt_incoming.py:11-36]().
- **State Cleanup**: `test_clear_episode_video_cancelled_removes_inprocess_flag` checks process-level cancellation safety flags for episode generation tasks [backend/tests/test_episode_video_cancel_clear.py:10-15]().

Sources:
- `backend/tests/test_seedream_size_pro_cap.py:11-53` ()
- `backend/tests/test_visual_prompt_incoming.py:11-57` ()
- `backend/tests/test_episode_video_cancel_clear.py:1-20` ()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- admin/src/lib/tokenfreeRecommendedModels.ts
- backend/app/api/drama/episodes.py
- backend/app/services/ark.py
- backend/app/services/billing/pricing.py
- backend/app/services/drama/access.py
- backend/app/services/drama/jobs.py
- backend/app/services/ffmpeg_compose.py
- backend/app/services/seedance_segments.py
- backend/app/services/seedream_text_soften.py
- backend/app/services/tokenfree_pricing.py
- backend/tests/test_seedance_segments.py
- backend/tests/test_seedream_text_soften.py
- backend/tests/test_tokenfree_pricing.py
- docs/BILLING.md
- frontend/src/components/drama/DramaGenTaskDetail.tsx
- frontend/src/i18n/locales/en/shell.ts
- frontend/src/i18n/locales/zh/shell.ts
- frontend/src/lib/dramaGenError.ts
- frontend/src/pages/drama/canvas/CanvasAssetNode.tsx
- frontend/src/pages/drama/canvas/CanvasStore.tsx
- frontend/src/pages/drama/canvas/canvas.css
- frontend/src/styles/printfilm.css

</details>



### Purpose and Scope
This document defines the core domain terms, architectural concepts, models, and subsystem identifiers used across the `PRINTFILM` codebase. It serves as a technical reference linking high-level natural language terminology to specific code entities, database models, and service modules.

---

## 1. Core Product & Pipeline Domain Terms

### Kepu (AI Short Video Pipeline)
`Kepu` refers to the template-driven, science/marketing short-video pipeline. It transforms a user topic or script into a storyboard, generates images and videos per shot, and composes them via FFmpeg into a polished video with auto-synced narration [README.md:8-8(), README.md:45-52()].
* **Code Entities**: Defined in [backend/app/services/seedance_segments.py:1-5]() and composed in [backend/app/services/ark.py:1-3]().

### Drama (AI 漫剧 - Serialized Comic Drama)
`Drama` is the multi-episode narrative pipeline designed for serialized comic dramas. It manages projects, episodes, fragments (shots), and a centralized asset library (characters, scenes, props) with a React Flow canvas editor [README.md:36-44(), backend/app/models_drama.py:1-24()].
* **Code Entities**: Routers and services located in [backend/app/api/drama/episodes.py:1-100]() and [backend/app/services/drama/jobs.py:1-56()].

### segment_script
A structured script format used in multi-shot generation. Each shot contains production cues, narration, and `@duration:N` beats that dictate clip length and pacing [backend/app/services/seedance_segments.py:1-5()].
* **Code Entities**: Parsed and expanded via `prepare_fragment_content` in [backend/app/backend/app/services/drama/build_fragments.py]() and `build_seedance_prompt`.

### Style Lock
A mechanism to maintain visual consistency across distinct shots and generated assets. It applies rigorous prompt prefixes (e.g., turnaround board templates, subject style tags) and text softeners to prevent drift [backend/app/services/ark.py:144-189(), backend/app/services/seedream_text_soften.py:1-5()].
* **Code Entities**: `soften_seedream_input_text` and `compact_seedream_prompt_for_retry` in [backend/app/services/seedream_text_soften.py:100-123()].

### Tail-Frame Link
The practice of passing the ending frame (last frame URL) of a preceding shot as an image input prompt (i2v) to the subsequent shot to ensure visual continuity in motion sequences.
* **Code Entities**: Managed via `ensure_fragment_last_frame_url` and `read_fragment_last_frame_url` in [backend/app/api/drama/episodes.py:53-56()].

### Character Bible (Asset Library)
The centralized repository of reusable entities (characters, scenes, props) bound to a drama project, ensuring consistent visual representations via generated reference images and metadata [README.md:36-44(), backend/app/models_drama.py:19-24()].
* **Code Entities**: `DramaAsset` and `DramaFragmentAssetRef` models in [backend/app/models_drama.py:18-24()].

### Ken Burns Effect
A panning and zooming visual effect applied dynamically to static images during FFmpeg composition to simulate motion when video generation is bypassed (`image_text` mode) [README.md:49-52(), backend/app/services/ffmpeg_compose.py:1-1()].
* **Code Entities**: Implemented in [backend/app/services/ffmpeg_compose.py]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Kepu Short Video"]
        B["Drama Comic Series"]
        C["Style Lock"]
        D["Tail-Frame Link"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        E["backend/app/services/seedance_segments.py"]
        F["backend/app/models_drama.py"]
        G["backend/app/services/seedream_text_soften.py"]
        H["backend/app/api/drama/episodes.py::ensure_fragment_last_frame_url"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [README.md:36-52](), [backend/app/services/seedance_segments.py:1-5](), [backend/app/models_drama.py:18-24](), [backend/app/services/seedream_text_soften.py:1-5](), [backend/app/api/drama/episodes.py:53-56]()*

---

## 2. AI Model & Gateway Domain Terms

### Seedream
Volcengine’s image generation model family (e.g., `seedream-5-0-pro`) utilized for rendering character turnaround boards, background scenes, and individual keyframes [README.md:184-185(), backend/app/services/ark.py:1-3()].
* **Code Entities**: Handled in [backend/app/services/ark.py:106-141()] and text-softened in [backend/app/services/seedream_text_soften.py:1-5()].

### Seedance
Volcengine’s video generation model family (e.g., `seedance-2-5`) characterized by native audio/speech synchronization capabilities, producing clips with embedded dialogue or narration [README.md:68-68(), README.md:186-186()].
* **Code Entities**: Configured in [backend/app/services/seedance_segments.py:1-5()] and orchestrated via [backend/app/services/ark.py:1-3()].

### TokenFree
The upstream New API gateway proxy (`https://www.tokenfree.com/v1`) that normalizes OpenAI-compatible chat, image, video, and audio requests across multiple underlying AI providers [README.md:88-88(), README.md:161-163()].
* **Code Entities**: Pricing and metadata resolution in [backend/app/services/tokenfree_pricing.py:1-15()].

### Ark
The Volcengine underlying platform and direct HTTP gateway client used when bypassing proxy layers for native Ark endpoints [backend/app/services/ark.py:1-3()].
* **Code Entities**: `ArkGateway` and timeout/error handlers defined in [backend/app/services/ark.py:85-141()].

### Logical Model
An abstract platform-level model identifier (e.g., `model_image`, `model_video`) mapped dynamically to physical upstream model deployments via routing configuration [backend/app/services/ark.py:22-27()].
* **Code Entities**: Resolved via `resolve_logical_model` in [backend/app/services/logical_model_router.py]().

### OSS / TOS
Cloud Object Storage services (Alibaba Cloud OSS or Volcengine TOS) used for persisting generated media assets, audio chunks, and composite video outputs.
* **Code Entities**: Storage client utility wrapper in [backend/app/services/storage.py:67-67()].

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        I["Seedream Image Gen"]
        J["Seedance Video Gen"]
        K["TokenFree Gateway"]
        L["Logical Model"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        M["backend/app/services/ark.py::_raise_seedream_http_error"]
        N["backend/app/services/seedance_segments.py"]
        O["backend/app/services/tokenfree_pricing.py"]
        P["backend/app/services/logical_model_router.py::resolve_logical_model"]
    end

    I --> M
    J --> N
    K --> O
    L --> P

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [README.md:88-88](), [backend/app/services/ark.py:22-141](), [backend/app/services/seedance_segments.py:1-5](), [backend/app/services/tokenfree_pricing.py:1-15]() *

---

## 3. Billing, Tasks & Financial Domain Terms

### Fen
The foundational financial currency unit throughout the database and ledger, measured in hundredths of a Chinese Yuan (100 Fen = 1 Yuan) [docs/BILLING.md:7-7()].

### TaskRun
An in-process execution unit managed by the platform task platform. It encapsulates a specific job type (`task_type`), domain (`kepu`, `drama`, `studio`, `api`), target bindings, and lifecycle status without requiring external brokers like Celery [docs/BILLING.md:9-9(), backend/app/models_tasks.py:1-1()].
* **Code Entities**: Created and managed in `app.services.tasks.service` [backend/app/services/drama/jobs.py:187-207()].

### usage_events
Detailed billing consumption records tied to a `task_run_id`. Each event records the domain, capability (`llm`, `image`, `video`, `tts`), token counts or usage quotas, and settlement status [docs/BILLING.md:70-79()].

### Wallet Ledger
The immutable financial ledger (`wallet_ledger`) recording all balance adjustments, pre-authorization freezes, settlements, and refunds referencing specific task runs [docs/BILLING.md:89-89()].

### ePay
The third-party payment gateway integration (`pay.gitcc.com`) utilized for QR code scanning and asynchronous payment notifications (Webhooks) [docs/BILLING.md:8-8(), docs/BILLING.md:134-150()].

### NIO Phase (Kepu Phases)
The sequential execution stages of a Kepu short video project pipeline: Scripting (`script`), Asset Generation (`assets`), Video Generation (`videos`), and Composition (`compose`) [docs/BILLING.md:122-125()].

```mermaid
sequenceDiagram
    participant Client
    participant TaskRuntime as TaskPlatform (TaskRun)
    participant Billing as Billing Service
    participant Wallet as Wallet Ledger

    Client->>TaskRuntime: create_task()
    TaskRuntime->>Billing: freeze_for_task(task_run_id)
    Billing->>Wallet: balance -= estimate, frozen += estimate
    Note over TaskRuntime: Execute AI Capability (LLM / Video / Image)
    TaskRuntime->>Billing: record_line(billing_key, usage)
    TaskRuntime->>Billing: settle_task(task_run_id)
    Billing->>Wallet: Deduct actual fee, unfreeze remainder
```
*Sources: [docs/BILLING.md:54-67](), [backend/app/models_tasks.py](), [backend/app/services/drama/jobs.py:187-207()]*

---

## Summary Reference Table

| Term | Domain | Code Reference | Description |
| :--- | :--- | :--- | :--- |
| **Kepu** | Short Video | [README.md:45-52]() | Template-driven science/marketing video pipeline. |
| **Drama** | Comic Series | [backend/app/models_drama.py:1-24]() | Serialized multi-episode comic drama subsystem. |
| **Seedream** | AI Model | [backend/app/services/ark.py:106-141]() | Volcengine image generation model family. |
| **Seedance** | AI Model | [backend/app/services/seedance_segments.py:1-5]() | Volcengine video generation model with native audio. |
| **TokenFree** | Gateway | [backend/app/services/tokenfree_pricing.py:1-15]() | Upstream New API OpenAI-compatible gateway proxy. |
| **TaskRun** | Task Platform | [backend/app/models_tasks.py]() | In-process execution record for tracking job lifecycles. |
| **Fen** | Billing | [docs/BILLING.md:7-7()] | Base monetary unit representing 0.01 CNY. |
| **usage_events** | Billing | [docs/BILLING.md:70-79()] | Detailed token/quota consumption event rows. |

*Sources: [README.md:45-52](), [backend/app/models_drama.py:1-24](), [backend/app/services/ark.py:106-141](), [backend/app/services/seedance_segments.py:1-5](), [backend/app/services/tokenfree_pricing.py:1-15](), [docs/BILLING.md:7-79()]*