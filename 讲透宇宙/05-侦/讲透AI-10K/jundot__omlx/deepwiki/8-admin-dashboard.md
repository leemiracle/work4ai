<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 8 Admin Dashboard · fetched 2026-11-19 -->

# Admin Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-web/omlx_web/static/css/tailwind.css](apps/omlx-web/omlx_web/static/css/tailwind.css)
- [apps/omlx-web/omlx_web/templates/dashboard/_models.html](apps/omlx-web/omlx_web/templates/dashboard/_models.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_navbar.html](apps/omlx-web/omlx_web/templates/dashboard/_navbar.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_settings.html](apps/omlx-web/omlx_web/templates/dashboard/_settings.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_usage.html](apps/omlx-web/omlx_web/templates/dashboard/_usage.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_api_endpoints.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_api_endpoints.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_applications.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_applications.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_claude_code.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_claude_code.html)
- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



The Admin Dashboard provides a web-based management interface for monitoring, configuring, and controlling the oMLX server [omlx/admin/routes.py:2-9](). Built on a FastAPI backend [omlx/admin/routes.py:31-32]() and an Alpine.js reactive frontend [omlx/admin/static/js/dashboard.js:101-102](), it offers comprehensive control over model loading [omlx/engine_pool.py:5-11](), global and per-model settings [omlx/model_settings.py:1-6](), real-time monitoring [omlx/admin/routes.py:6-7](), benchmarks [omlx/admin/benchmark.py:121-127](), and model downloads [omlx/admin/hf_downloader.py:1-5]().

Sources: [omlx/admin/routes.py:1-10](), [omlx/admin/static/js/dashboard.js:100-110](), [omlx/engine_pool.py:1-12]()

## Overview

The dashboard interface is structured around core operational tabs and backend controllers that expose administrative routes [omlx/admin/routes.py:4-9](). It uses Tailwind CSS for layout rendering and supports extensive localization [omlx/admin/i18n/en.json:1-10](). 

For API endpoint details consumed by external systems, see [OpenAI-Compatible API](#4.1) and [Anthropic Messages API](#4.2). For general server configurations, see [Configuration](#7).

Sources: [omlx/admin/routes.py:4-9](), [omlx/admin/i18n/en.json:1-15]()

## Architecture

### Backend and Frontend Component Flow

The following diagram maps high-level user interface elements to their respective backend route handlers and state management classes in the codebase.

Title: "Dashboard Component to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space: Frontend UI"
        BrowserUI["Web Browser Client"]
        DashboardJS["AlpineJS State Object dashboard()"]
    end

    subgraph "Code Entity Space: Backend Routing & Auth"
        APIRouterInstance["APIRouter omlx/admin/routes.py"]
        RequireAdminDep["Dependency require_admin omlx/admin/auth.py"]
        GlobalSettingsCls["GlobalSettings omlx/settings.py"]
        EnginePoolCls["EnginePool omlx/engine_pool.py"]
    end

    BrowserUI -->|"HTTP GET/POST"| APIRouterInstance
    DashboardJS -->|"JSON Fetch Requests"| APIRouterInstance
    APIRouterInstance -->|"Depends on"| RequireAdminDep
    APIRouterInstance -->|"Reads/Writes"| GlobalSettingsCls
    APIRouterInstance -->|"Manages"| EnginePoolCls
```

Sources: [omlx/admin/routes.py:28-40](), [omlx/admin/auth.py:112-120](), [omlx/settings.py:189-195](), [omlx/engine_pool.py:15-22]()

### Tab Navigation and Route Routing

The frontend dispatches tab selection events directly to specialized backend REST endpoints.

Title: "Tab Navigation and Route Execution"
```mermaid
graph LR
    subgraph "Frontend Tabs dashboard.js"
        StatusTab["Status Tab mainTab=status"]
        SettingsTab["Settings Tab mainTab=settings"]
        ModelsTab["Models Tab mainTab=models"]
    end

    subgraph "Backend Endpoints omlx/admin/routes.py"
        StatsRoute["GET /admin/api/stats"]
        SettingsRoute["GET/POST /admin/api/global-settings"]
        ModelsRoute["GET /admin/api/models"]
    end

    StatusTab --> StatsRoute
    SettingsTab --> SettingsRoute
    ModelsTab --> ModelsRoute
```

Sources: [omlx/admin/routes.py:5-9](), [omlx/admin/static/js/dashboard.js:89-92]()

---

## Child Feature Areas

The admin dashboard features are modularized into several dedicated functional areas covered by the child pages below.

### Admin API Routes
The backend API layer provides authentication, model management, settings modification, and statistics retrieval endpoints protected by administrative access control [omlx/admin/routes.py:4-9](). For details, see [Admin API Routes](#8.1).
Sources: [omlx/admin/routes.py:1-40]()

### Dashboard UI Components
The user interface is powered by Alpine.js components [omlx/admin/static/js/dashboard.js:101-102]() handling reactive state [omlx/admin/templates/dashboard/_settings.html:2-6](), active model visualizers [omlx/admin/templates/dashboard/blocks/_active_models.html:1-5](), and global configuration panels [omlx/admin/templates/dashboard/blocks/_claude_code.html:1-8](). For details, see [Dashboard UI Components](#8.2).
Sources: [omlx/admin/static/js/dashboard.js:100-115](), [omlx/admin/templates/dashboard/_settings.html:1-10]()

### Model Downloader
Model integration leverages HuggingFace and ModelScope client utilities for discovery, search filtering, downloads, and remote repository uploads [omlx/admin/hf_downloader.py:1-10](). For details, see [Model Downloader](#8.3).
Sources: [omlx/admin/hf_downloader.py:1-20]()

### Benchmark Tool
Performance and evaluation capabilities are exposed through dedicated benchmarking tools measuring prefill tokens, generation throughput, and memory limits [omlx/admin/benchmark.py:121-127](). For details, see [Benchmark Tool](#8.4).
Sources: [omlx/admin/benchmark.py:120-130]()

### Chat Interface
Interactive model testing is supported via a multi-turn chat UI integrated directly into the administrative control panel [omlx/admin/i18n/en.json:35-42](). For details, see [Chat Interface](#8.5).
Sources: [omlx/admin/i18n/en.json:30-45]()

### Internationalization
The i18n system manages dynamic locale translation files covering multiple natural languages with seamless switching logic [omlx/admin/i18n/en.json:1-10](). For details, see [Internationalization](#8.6).
Sources: [omlx/admin/i18n/en.json:1-20]()

### Authentication and Security
Security measures include session token lifecycle controls [omlx/admin/auth.py:45-55](), lockout protection [omlx/admin/auth.py:110-115](), and sub-key restrictions for programmatic API access [omlx/admin/routes.py:80-90](). For details, see [Authentication and Security](#8.7).
Sources: [omlx/admin/auth.py:45-60](), [omlx/admin/routes.py:75-95]()

### Real-Time Monitoring
Live operational telemetry tracks token processing rates, cache memory distribution, GPU keep-warm intervals [omlx/engine_pool.py:105-118](), and active model residency [omlx/admin/templates/dashboard/blocks/_active_models.html:5-15](). For details, see [Real-Time Monitoring](#8.8).
Sources: [omlx/engine_pool.py:105-120](), [omlx/admin/templates/dashboard/blocks/_active_models.html:1-20]()

---

