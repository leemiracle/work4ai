<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · page 7 Backend Application & API · fetched 2026-11-19 -->

# Backend Application & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/auth.ts](console/src/api/modules/auth.ts)
- [console/src/pages/Login/index.tsx](console/src/pages/Login/index.tsx)
- [console/src/plugins/usePluginLoader.ts](console/src/plugins/usePluginLoader.ts)
- [src/qwenpaw/app/_app.py](src/qwenpaw/app/_app.py)
- [src/qwenpaw/app/auth.py](src/qwenpaw/app/auth.py)
- [src/qwenpaw/app/rate_limiter.py](src/qwenpaw/app/rate_limiter.py)
- [src/qwenpaw/app/routers/__init__.py](src/qwenpaw/app/routers/__init__.py)
- [src/qwenpaw/app/routers/agent_scoped.py](src/qwenpaw/app/routers/agent_scoped.py)
- [src/qwenpaw/app/routers/agent_status.py](src/qwenpaw/app/routers/agent_status.py)
- [src/qwenpaw/app/routers/auth.py](src/qwenpaw/app/routers/auth.py)
- [src/qwenpaw/app/routers/frontend_plugin.py](src/qwenpaw/app/routers/frontend_plugin.py)
- [tests/unit/app/routers/test_provider_oauth_router.py](tests/unit/app/routers/test_provider_oauth_router.py)

</details>



The QwenPaw backend is a high-performance asynchronous application built on **FastAPI**, serving as the orchestration layer connecting the React-based Web Console frontend, the AgentScope-based agent runtime, and various external messaging platforms (channels). It manages multiple isolated agent workspaces, orchestrates task scheduling (such as Cron jobs and Heartbeat), and exposes a secure, authenticated API surface for frontend, CLI clients, and plugins.

For detailed guides on specific backend subsystems, refer to the following child sections:
- [FastAPI Application & Router Architecture](#7.1)
- [CLI Reference](#7.2)
- [Runner, Sessions & Cron Jobs](#7.3)
- [QwenPaw Hub (Multi-user Deployment)](#7.4)
- [Portability & Import](#7.5)

---

## System Architecture & FastAPI Bootstrap

At its core, the backend is centered on a FastAPI application (`app`) initialized in `src/qwenpaw/app/_app.py` [src/qwenpaw/app/_app.py:15-68](). This application integrates specialized managers and services, including provider and local model managers, and exposes a comprehensive API composed of sub-routers handling distinct concerns like agents, skills, providers, crons, authentication, files, configuration, and messaging [src/qwenpaw/app/_app.py:15-68](), [src/qwenpaw/app/routers/__init__.py:40-75]().

The application lifecycle is controlled via FastAPI's lifespan event handlers which perform essential runtime migrations, telemetry, plugin initialization, and housekeeping tasks such as browser worker idle reclamation [src/qwenpaw/app/_app.py:11-121](). Middleware components manage authentication, request context (notably agent isolation), runtime boundary enforcement, and CORS [src/qwenpaw/app/_app.py:15-52]().

### Backend Concept to Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["Client HTTP Request / Chat Interaction"]
        ConfigChange["Global Configuration Update"]
    end

    subgraph "Code Entity Space"
        App["FastAPI app instance (src/qwenpaw/app/_app.py)"]
        ProviderMgr["ProviderManager (src/qwenpaw/providers/provider_manager.py)"]
        LocalModelMgr["LocalModelManager (src/qwenpaw/local_models/manager.py)"]
        ApiRouter["api_router (src/qwenpaw/app/routers/__init__.py)"]
        AgentScopeRouter["AgentScopedRouter (src/qwenpaw/app/routers/agent_scoped.py)"]
        AuthMiddleware["AuthMiddleware (src/qwenpaw/app/auth.py)"]
        RuntimeBoundaryMW["RuntimeBoundaryMiddleware (src/qwenpaw/app/auth.py)"]
        AgentContextMW["AgentContextMiddleware (src/qwenpaw/app/routers/agent_scoped.py)"]
        ResponseCompressionMW["ResponseCompressionMiddleware (src/qwenpaw/app/response_compression.py)"]
    end

    UserQuery --> App
    ConfigChange --> App
    App --> AuthMiddleware
    AuthMiddleware --> RuntimeBoundaryMW
    RuntimeBoundaryMW --> ResponseCompressionMW
    ResponseCompressionMW --> ApiRouter
    ApiRouter --> AgentScopeRouter
    AgentScopeRouter --> AgentContextMW
    App --> ProviderMgr
    App --> LocalModelMgr
```

Sources:  
[src/qwenpaw/app/_app.py:15-121](), [src/qwenpaw/app/routers/__init__.py:40-75](), [src/qwenpaw/app/routers/agent_scoped.py:16-64](), [src/qwenpaw/app/_app.py:15-52]()

---

## Router Composition & Agent Scoping

The FastAPI application mounts numerous sub-routers through `src/qwenpaw/app/routers/__init__.py` [src/qwenpaw/app/routers/__init__.py:43-80](), separating global administrative endpoints from agent-scoped operations. 

Agent isolation is achieved using `AgentContextMiddleware` defined in `src/qwenpaw/app/routers/agent_scoped.py` [src/qwenpaw/app/routers/agent_scoped.py:16-64](), which inspects request paths (`/api/agents/{agentId}/...`) and headers (`X-Agent-Id`) to dynamically inject the target agent context into `request.state` and thread-local state [src/qwenpaw/app/routers/agent_scoped.py:31-48](). The `create_agent_scoped_router` function mounts sub-routers like chats, workspace config, crons, and skills under the agent prefix [src/qwenpaw/app/routers/agent_scoped.py:67-112]().

For details on router bootstrap, sub-routers, rate limiting, and migrations, see [FastAPI Application & Router Architecture](#7.1).

Sources:  
[src/qwenpaw/app/routers/__init__.py:40-80](), [src/qwenpaw/app/routers/agent_scoped.py:16-112]()

---

## Authentication, Rate Limiting & Security

QwenPaw includes an optional authentication subsystem configured in `src/qwenpaw/app/auth.py` [src/qwenpaw/app/auth.py:4-16](). It is disabled by default and enabled when `QWENPAW_AUTH_ENABLED` is set [src/qwenpaw/app/auth.py:4-8](). The system uses a single-user model where credentials are registered via API and stored as salted SHA-256 hashed records in `auth.json` [src/qwenpaw/app/auth.py:11-16](), [src/qwenpaw/app/auth.py:124-138]().

Key elements include:
- **Bearer token generation and verification** using HMAC-SHA256 signatures with support for permanent tokens or custom expiry [src/qwenpaw/app/auth.py:157-213]().
- **AuthMiddleware** for protecting restricted endpoints while permitting public paths and static assets [src/qwenpaw/app/auth.py:75-99]().
- **LoginRateLimiter** in `src/qwenpaw/app/rate_limiter.py` [src/qwenpaw/app/rate_limiter.py:8-154]() for tracking failed login attempts across IP and username dimensions, preventing brute-force attacks via temporary account and IP locks [src/qwenpaw/app/rate_limiter.py:14-38]().

### Authentication & Request Flow Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLogin["User Submitting Credentials / API Request"]
    end

    subgraph "Code Entity Space"
        AuthRouter["auth_router (src/qwenpaw/app/routers/auth.py)"]
        RateLimiter["LoginRateLimiter (src/qwenpaw/app/rate_limiter.py)"]
        AuthModule["Auth Module (src/qwenpaw/app/auth.py)"]
        TokenStore["auth.json in SECRET_DIR"]
    end

    UserLogin --> AuthRouter
    AuthRouter --> RateLimiter
    RateLimiter -->|Passes Checks| AuthModule
    AuthModule --> TokenStore
```

Sources:  
[src/qwenpaw/app/auth.py:4-99](), [src/qwenpaw/app/auth.py:124-213](), [src/qwenpaw/app/rate_limiter.py:8-154](), [src/qwenpaw/app/routers/auth.py:51-104]()

---

## Runner, Sessions, Cron Jobs, Hub & Portability

Beyond the core FastAPI application and authentication layers, the backend coordinates several advanced asynchronous runtimes:

- **Runners & Sessions**: Manages agent execution turns, envelope plumbing, session lifecycles, and TaskTracker integrations [src/qwenpaw/app/workspace/workspace.py:141-193](). For details, see [Runner, Sessions & Cron Jobs](#7.3).
- **CLI Reference**: Administrative management via `qwenpaw` CLI commands. For details, see [CLI Reference](#7.2).
- **QwenPaw Hub**: Multi-tenant deployment, authorization, and process isolation. For details, see [QwenPaw Hub (Multi-user Deployment)](#7.4).
- **Portability & Import**: Importing agents, conversations, and skills from external frameworks. For details, see [Portability & Import](#7.5).

Sources:  
[src/qwenpaw/app/workspace/workspace.py:141-193](), [src/qwenpaw/cli/]()

---

