<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · page 8 Dashboard and Web Interface · fetched 2026-11-19 -->

# Dashboard and Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FIRST_NOTICE.ja-JP.md](FIRST_NOTICE.ja-JP.md)
- [astrbot/builtin_stars/astrbot/.astrbot-plugin/i18n/ja-JP.json](astrbot/builtin_stars/astrbot/.astrbot-plugin/i18n/ja-JP.json)
- [astrbot/builtin_stars/builtin_commands/.astrbot-plugin/i18n/ja-JP.json](astrbot/builtin_stars/builtin_commands/.astrbot-plugin/i18n/ja-JP.json)
- [astrbot/core/dashboard_assets.py](astrbot/core/dashboard_assets.py)
- [astrbot/core/updater.py](astrbot/core/updater.py)
- [astrbot/core/utils/io.py](astrbot/core/utils/io.py)
- [astrbot/dashboard/api/static_files.py](astrbot/dashboard/api/static_files.py)
- [astrbot/dashboard/server.py](astrbot/dashboard/server.py)
- [dashboard/index.html](dashboard/index.html)
- [dashboard/src/i18n/locales/ja-JP/core/actions.json](dashboard/src/i18n/locales/ja-JP/core/actions.json)
- [dashboard/src/i18n/locales/ja-JP/core/common.json](dashboard/src/i18n/locales/ja-JP/core/common.json)
- [dashboard/src/scss/_variables.scss](dashboard/src/scss/_variables.scss)
- [main.py](main.py)
- [tests/test_dashboard.py](tests/test_dashboard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_updater_socks.py](tests/test_updater_socks.py)
- [tests/unit/test_dashboard_dist_resolution.py](tests/unit/test_dashboard_dist_resolution.py)

</details>



This page provides a high-level overview of AstrBot's web-based management interface, which provides comprehensive control over the entire bot system. The dashboard consists of a FastAPI-based ASGI backend (`AstrBotDashboard`) served by Hypercorn [astrbot/dashboard/server.py:14](), a Vue.js frontend built with Vuetify components, and a RESTful API layer connecting them.

For deep technical details, see the child pages:
- [Dashboard Architecture](#8.1) — Backend services, Hypercorn, authentication, API routing, and OpenAPI specs.
- [Provider Management UI](#8.2) — LLM source and instance configuration via `ProviderPage.vue`.
- [Platform Configuration UI](#8.3) — Messaging platform integrations via `PlatformPage.vue`.
- [Extension Management UI](#8.4) — Plugin installation, MCP servers, and skills via `ExtensionPage.vue`.
- [Web Chat Interface](#8.5) — Built-in chat, session management, file browser, and inline GenUI via `ChatPage.vue`.
- [Dynamic Configuration Components](#8.6) — `CONFIG_METADATA`-driven UI generation and validation.
- [System Management Features](#8.7) — Diagnostics, logs, backups, and `TracePage`.
- [Internationalization and Theming](#8.8) — i18n localization, light/dark themes, and SCSS styling.

---

## Backend Architecture

The dashboard backend is implemented as an ASGI application [astrbot/dashboard/server.py:190](). The main server class `AstrBotDashboard` [astrbot/dashboard/server.py:173]() orchestrates all backend components, route handlers, middleware, and static asset resolution in coordination with the core lifecycle [astrbot/dashboard/server.py:181](). Static assets are dynamically resolved and validated through `resolve_dashboard_dist` [astrbot/core/dashboard_assets.py:179]() to ensure version compatibility between the core runtime and the WebUI package [astrbot/core/dashboard_assets.py:71]().

**Dashboard Backend Component Initialization**

```mermaid
graph TB
    subgraph "Dashboard Core [astrbot/dashboard/server.py]"
        A["AstrBotDashboard.__init__"] -- "Initializes" --> B["FastAPIAppAdapter"]
        B -- "static_folder" --> C["data_path"]
        B -- "middleware" --> D["_AuthRateLimiter"]
    end
    
    subgraph "Static Asset Resolution [astrbot/core/dashboard_assets.py]"
        E["resolve_dashboard_dist"] -- "Validates" --> F["_is_dist_compatible"]
        F -- "Checks version" --> G["_read_dashboard_version"]
    end
    
    subgraph "ASGI Routes [astrbot/dashboard/api/static_files.py]"
        H["serve_index"] -- "Returns" --> I["FileResponse"]
        J["serve_static_file"] -- "Handles" --> K["StaticFileService"]
    end
    
    A --> E
    B --> H
```
Sources: [astrbot/dashboard/server.py:173-213](), [astrbot/core/dashboard_assets.py:71-111](), [astrbot/dashboard/api/static_files.py:13-62]()

Authentication and security features include cookie-based JWT sessions (`DASHBOARD_JWT_COOKIE_NAME`) [astrbot/dashboard/services/auth_service.py:29](), rate limiting via `_AuthRateLimiter` [astrbot/dashboard/server.py:51-70](), and passwordless Desktop sessions (`/api/v1/auth/desktop-session`) [astrbot/dashboard/server.py:46](). For further details, see [Dashboard Architecture](#8.1).

Sources: [astrbot/dashboard/server.py:39-171](), [astrbot/dashboard/services/auth_service.py:29](), [main.py:86-107]()

---

## API Route System and Static File Delivery

The dashboard exposes a REST API via FastAPI [astrbot/dashboard/server.py:12]() alongside static file routes managed by `StaticFileService` [astrbot/dashboard/api/static_files.py:10](). Static files such as the Single Page Application's entry point (`index.html`) and bundled assets are served with proper cache controls [astrbot/dashboard/api/static_files.py:25](). In managed desktop environments, asset bundle identifiers trigger cache clearing policies [astrbot/dashboard/api/static_files.py:30]().

**Natural Language Space to Code Entity Space: Asset Resolution and Serving**

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["Serve Dashboard UI"]
        NL2["Resolve WebUI Bundle"]
        NL3["Rate Limit Auth Request"]
    end

    subgraph "Code Entity Space [astrbot/dashboard]"
        CE1["serve_index"] -- "Resolves via" --> CE2["StaticFileService.resolve_index_file"]
        CE3["resolve_dashboard_dist"] -- "Verifies" --> CE4["_is_dist_compatible"]
        CE5["_AuthRateLimiter.acquire"] -- "Protects" --> CE6["_RATE_LIMITED_ENDPOINTS"]
    end

    NL1 --> CE1
    NL2 --> CE3
    NL3 --> CE5
```
Sources: [astrbot/dashboard/api/static_files.py:25-36](), [astrbot/core/dashboard_assets.py:98-111](), [astrbot/dashboard/server.py:39-70]()

---

## Frontend Architecture and Major UI Sections

The frontend is a Single Page Application (SPA) built with Vue.js 3, Vuetify, and Pinia, structured around configuration-driven UI components [dashboard/src/scss/_variables.scss:1-35](). 

### UI Subsections Overview
- **Provider Management**: Configure LLM sources, instances, and model metadata. See [Provider Management UI](#8.2).
- **Platform Configuration**: Manage platform adapters like QQ, Telegram, or Discord. See [Platform Configuration UI](#8.3).
- **Extension Management**: Manage plugins, MCP servers, and skills. See [Extension Management UI](#8.4).
- **Web Chat Interface**: Built-in chat environment with streaming, workspaces, and inline GenUI. See [Web Chat Interface](#8.5).
- **Dynamic Configuration**: Generate forms dynamically using `CONFIG_METADATA`. See [Dynamic Configuration Components](#8.6).
- **System Management**: Diagnostics, logs, backups, and updates. See [System Management Features](#8.7).
- **Internationalization and Theming**: i18n localization, light/dark themes, and SCSS layout styling. See [Internationalization and Theming](#8.8).

Sources: [dashboard/src/scss/_variables.scss:1-134](), [astrbot/dashboard/api/static_files.py:1-67]()

---

