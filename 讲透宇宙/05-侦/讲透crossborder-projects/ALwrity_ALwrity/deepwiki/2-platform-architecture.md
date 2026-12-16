<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · page 2 Platform Architecture · fetched 2026-11-19 -->

# Platform Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/Procfile](backend/Procfile)
- [backend/alwrity_utils/dependency_manager.py](backend/alwrity_utils/dependency_manager.py)
- [backend/alwrity_utils/production_optimizer.py](backend/alwrity_utils/production_optimizer.py)
- [backend/alwrity_utils/router_manager.py](backend/alwrity_utils/router_manager.py)
- [backend/api/__init__.py](backend/api/__init__.py)
- [backend/app.py](backend/app.py)
- [backend/gunicorn_config.py](backend/gunicorn_config.py)
- [backend/main.py](backend/main.py)
- [backend/render-build.sh](backend/render-build.sh)
- [backend/requirements-podcast.txt](backend/requirements-podcast.txt)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/services/blog_writer/research/exa_provider.py](backend/services/blog_writer/research/exa_provider.py)
- [backend/start_alwrity_backend.py](backend/start_alwrity_backend.py)
- [backend/utils/stability_utils.py](backend/utils/stability_utils.py)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/shared/FeatureRoute.tsx](frontend/src/components/shared/FeatureRoute.tsx)
- [frontend/src/components/shared/ProtectedRoute.tsx](frontend/src/components/shared/ProtectedRoute.tsx)
- [frontend/src/utils/demoMode.ts](frontend/src/utils/demoMode.ts)

</details>



This page outlines the core technical architecture of ALwrity, covering the FastAPI backend bootstrapping process, modular router management [backend/alwrity_utils/router_manager.py:1-50](), feature flags (`ALWRITY_ENABLED_FEATURES`) [backend/app.py:38-44](), multi-tenant database handling, authentication middleware, the React frontend shell (`frontend/src/App.tsx`) [frontend/src/App.tsx:1-40](), and deployment workflows (`backend/render-build.sh`) [backend/render-build.sh:1-43](). 

ALwrity is built as an AI-powered digital-marketing content operating system, pairing a modular Python FastAPI backend with a React Single Page Application (SPA). The sections below provide high-level summaries of each foundational component and link to specialized child pages for deep technical specifications.

---

## 2.1. Backend Bootstrap, Feature Flags & Router Manager

The backend application starts via `backend/start_alwrity_backend.py` [backend/start_alwrity_backend.py:1-22]() or directly through `backend/app.py` [backend/app.py:1-36](). The application initializes global typing constructs [backend/app.py:11-16](), loads environment variables [backend/app.py:18-28](), and evaluates the `ALWRITY_ENABLED_FEATURES` environment variable [backend/app.py:38-44]() to determine whether to run in `full` mode or a resource-efficient `feature-only` mode (such as `podcast`-only mode).

The `RouterManager` [backend/alwrity_utils/router_manager.py:1-13]() dynamically registers core and optional FastAPI routers [backend/alwrity_utils/router_manager.py:15-74]() based on the active feature flags, preventing heavy AI model registries or unused studio modules from consuming server memory.

```mermaid
title "Backend Initialization and Router Registration Flow"
graph TD
    A["start_alwrity_backend.py"] -->|Executes| B["backend/app.py"]
    B -->|Calls| C["get_enabled_features()"]
    C -->|Evaluates| D{"_is_full_mode()"}
    D -->|True| E["Load CORE & OPTIONAL Registries"]
    D -->|False| F["Load Lean/Feature-Specific Registry"]
    E --> G["RouterManager(app)"]
    F --> G
    G -->|Mounts| H["FastAPI app Instance"]
```

For details, see [Backend Bootstrap, Feature Flags & Router Manager](#2.1).

Sources: `backend/app.py` [backend/app.py:1-57](), `backend/start_alwrity_backend.py` [backend/start_alwrity_backend.py:1-50](), `backend/alwrity_utils/router_manager.py` [backend/alwrity_utils/router_manager.py:1-50]()

---

## 2.2. Multi-Tenant Database & Workspaces

ALwrity utilizes SQLAlchemy [backend/requirements.txt:23-24]() to manage database connections and models. The persistence layer supports multi-tenant isolation through per-user SQLite database engines, isolated workspace directory paths for generated assets, and automated migration scripts. 

Database setup scripts (`services/database.py`) [backend/main.py:102-104]() handle initialization, connection pooling, and session teardown lifecycle hooks across API endpoints.

For details, see [Multi-Tenant Database & Workspaces](#2.2).

Sources: `backend/requirements.txt` [backend/requirements.txt:22-25](), `backend/main.py` [backend/main.py:100-105]()

---

## 2.3. Middleware, Auth & API Key Injection

Request lifecycles are governed by a stack of custom middleware layered onto the FastAPI application (`backend/main.py`) [backend/main.py:174-180](). Security and authentication are enforced via Clerk integration (`fastapi-clerk-auth`) [backend/requirements.txt:18-21](), validating JSON Web Tokens (JWT) on protected routes. 

Additional middleware layers handle CORS origins (supporting dynamic tunnels like ngrok) [backend/main.py:156-180](), rate limiting [backend/main.py:184](), structured logging (`loguru`) [backend/app.py:76](), and per-user API key context injection for third-party LLM and media providers.

For details, see [Middleware, Auth & API Key Injection](#2.3).

Sources: `backend/main.py` [backend/main.py:147-190](), `backend/requirements.txt` [backend/requirements.txt:17-21]()

---

## 2.4. Frontend Shell: Routing, API Client & Shared UI

The frontend application (`frontend/src/App.tsx`) [frontend/src/App.tsx:1-40]() acts as the single-page shell enclosing provider contexts (`OnboardingProvider`, `SubscriptionProvider`) [frontend/src/App.tsx:7-8](), client-side routing, and CopilotKit integration wrappers [frontend/src/App.tsx:11](). 

Route protection is enforced via `ProtectedRoute` [frontend/src/components/shared/ProtectedRoute.tsx:1-15]() and `FeatureRoute` [frontend/src/utils/demoMode.ts:91-94](), which inspect authentication state and feature flags (`demoMode.ts`) [frontend/src/utils/demoMode.ts:53-86]() to conditionally render studio dashboards or redirect users to onboarding flows.

```mermaid
title "Frontend App Tree and Route Protection Hierarchy"
graph TD
    A["App.tsx"] -->|Wraps| B["ClerkProvider"]
    B --> C["SubscriptionProvider"]
    C --> D["OnboardingProvider"]
    D --> E["BrowserRouter"]
    E --> F["ProtectedRoute.tsx"]
    F -->|Validates| G["useAuth() & shouldSkipOnboarding()"]
    G -->|Authorized| H["Lazy Loaded Studio Components"]
```

For details, see [Frontend Shell: Routing, API Client & Shared UI](#2.4).

Sources: `frontend/src/App.tsx` [frontend/src/App.tsx:1-40](), `frontend/src/components/shared/ProtectedRoute.tsx` [frontend/src/components/shared/ProtectedRoute.tsx:1-15](), `frontend/src/utils/demoMode.ts` [frontend/src/utils/demoMode.ts:50-95]()

---

## 2.5. Deployment & Operations

ALwrity supports containerized and cloud deployments (such as Render) utilizing `Procfile` [backend/Procfile:1-2](), Gunicorn with Uvicorn workers (`gunicorn_config.py`) [backend/gunicorn_config.py:1-15](), and build orchestration scripts (`backend/render-build.sh`) [backend/render-build.sh:1-43](). 

To optimize container build times and memory footprints on free-tier infrastructure, dependencies are modularized across requirements files (`requirements.txt` [backend/requirements.txt:1-14] vs `requirements-podcast.txt` [backend/requirements-podcast.txt:1-22]), allowing lean deployments to omit heavy NLP and machine learning packages.

For details, see [Deployment & Operations](#2.5).

Sources: `backend/Procfile` [backend/Procfile:1-2](), `backend/render-build.sh` [backend/render-build.sh:1-43](), `backend/gunicorn_config.py` [backend/gunicorn_config.py:1-30](), `backend/requirements.txt` [backend/requirements.txt:1-15](), `backend/requirements-podcast.txt` [backend/requirements-podcast.txt:1-25]()

---

