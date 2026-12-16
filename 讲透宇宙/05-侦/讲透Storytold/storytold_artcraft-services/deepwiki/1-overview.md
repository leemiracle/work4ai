<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/api-conventions.md](.claude/rules/api-conventions.md)
- [.claude/rules/code-style.md](.claude/rules/code-style.md)
- [.claude/rules/testing.md](.claude/rules/testing.md)
- [.config/hakari.toml](.config/hakari.toml)
- [.env](.env)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/CLAUDE.md](crates/CLAUDE.md)
- [crates/api_clients/artcraft/artcraft_api_defs/CLAUDE.md](crates/api_clients/artcraft/artcraft_api_defs/CLAUDE.md)
- [crates/lib/actix_cors_configs/Cargo.toml](crates/lib/actix_cors_configs/Cargo.toml)
- [crates/lib/actix_helpers/Cargo.toml](crates/lib/actix_helpers/Cargo.toml)
- [crates/lib/deprecated/http_server_common/Cargo.toml](crates/lib/deprecated/http_server_common/Cargo.toml)
- [crates/lib/pager/CLAUDE.md](crates/lib/pager/CLAUDE.md)
- [crates/lib/url_config/Cargo.toml](crates/lib/url_config/Cargo.toml)
- [crates/schema/public/enums/CLAUDE.md](crates/schema/public/enums/CLAUDE.md)
- [crates/schema/public/tokens/CLAUDE.md](crates/schema/public/tokens/CLAUDE.md)
- [crates/service/job/CLAUDE.md](crates/service/job/CLAUDE.md)
- [crates/service/job/video_thumbnail_job/src/job/alert_on_error.rs](crates/service/job/video_thumbnail_job/src/job/alert_on_error.rs)
- [crates/service/plugins/billing/Cargo.toml](crates/service/plugins/billing/Cargo.toml)
- [crates/service/plugins/user_traits_component/Cargo.toml](crates/service/plugins/user_traits_component/Cargo.toml)
- [crates/service/web/dummy_service/Cargo.toml](crates/service/web/dummy_service/Cargo.toml)
- [crates/service/web/storyteller_web/CLAUDE.md](crates/service/web/storyteller_web/CLAUDE.md)
- [crates/service/web/storyteller_web/Cargo.toml](crates/service/web/storyteller_web/Cargo.toml)
- [crates/service/web/storyteller_web/src/api_doc_cli.rs](crates/service/web/storyteller_web/src/api_doc_cli.rs)
- [crates/service/web/storyteller_web/src/api_doc_server.rs](crates/service/web/storyteller_web/src/api_doc_server.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tts/enqueue_infer_tts_handler/enqueue_infer_tts_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tts/enqueue_infer_tts_handler/enqueue_infer_tts_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/response_error_helpers.rs](crates/service/web/storyteller_web/src/http_server/web_utils/response_error_helpers.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/serialize_as_json_error.rs](crates/service/web/storyteller_web/src/http_server/web_utils/serialize_as_json_error.rs)
- [crates/service/web/storyteller_web/src/main.rs](crates/service/web/storyteller_web/src/main.rs)
- [crates/service/web/storyteller_web/src/threads/db_health_checker_thread/db_health_checker_thread.rs](crates/service/web/storyteller_web/src/threads/db_health_checker_thread/db_health_checker_thread.rs)
- [crates/workspace-build-acceleration/Cargo.toml](crates/workspace-build-acceleration/Cargo.toml)
- [frontend/libs/api/package.json](frontend/libs/api/package.json)
- [frontend/libs/api/src/lib/LocalApi.ts](frontend/libs/api/src/lib/LocalApi.ts)
- [frontend/libs/tauri-api/package.json](frontend/libs/tauri-api/package.json)
- [script/netlify_build_docs.sh](script/netlify_build_docs.sh)

</details>



### Purpose and Scope

The `artcraft-services` repository is a unified Rust and TypeScript monorepo that houses backend services, HTTP APIs, background processing workers, database access layers, and web frontends for ArtCraft [README.md:1-5](). At its core, the repository coordinates generation pipelines across multiple third-party and first-party AI providers, manages user accounts, handles subscriptions via Stripe, and serves rich media libraries. 

For a detailed breakdown of directories and build systems, see [Repository Layout & Workspace Structure](#1.1). For local environment setup, dependency management, and build acceleration details, see [Getting Started & Development Workflow](#1.2).

Sources: [README.md:1-5]()

### System Architecture & Code Entities

The backend is anchored by `storyteller-web` (`crates/service/web/storyteller_web`), an Actix-web HTTP monolith that handles authentication, route dispatching, and core business logic [README.md:11-18](). Requests are routed through `artcraft_router` (`crates/api_clients/artcraft/artcraft_router`) to specific provider clients, while data persistence is managed uniformly via `mysql_queries` (`crates/schema/database/mysql_queries`) [README.md:34-64]().

Diagram: High-Level System Architecture and Code Mapping
```mermaid
flowchart TD
    Client["Clients (Web / Desktop / API)"] -->|HTTP / JSON| WebServer["storyteller-web\n[crates/service/web/storyteller_web/src/main.rs:76-170]()"]
    WebServer --> Router["artcraft_router\n[crates/api_clients/artcraft/artcraft_router]()"]
    Router --> ProviderClients["Provider Clients\n[crates/api_clients]()"]
    ProviderClients -->|Webhooks| WebServer
    WebServer --> DB["mysql_queries\n[crates/schema/database/mysql_queries]()"]
    Workers["Background Workers\n[crates/service/job/]()"] --> DB
```
Sources: [README.md:21-32](), [crates/service/web/storyteller_web/src/main.rs:76-170]()

### Backend Workspace (`crates/`)

The Rust backend is organized as a Cargo workspace containing over 100 member crates [Cargo.toml:1-178](). These are categorized into distinct functional domains:
- **Services & Jobs**: Main HTTP monoliths like `storyteller-web` and asynchronous background workers such as `video_thumbnail_job` and `seedance2_pro_job` [Cargo.toml:125-132]().
- **API Clients & Routers**: Modular integrations with external AI model providers, storage backends, and payment processors [Cargo.toml:9-30]().
- **Schema & Database**: Strongly-typed public enums, composite identifiers, token definitions, and MySQL query modules [Cargo.toml:108-123]().
- **Shared Libraries**: Foundational utilities encompassing logging, metrics, cryptography, and file handling [Cargo.toml:44-88]().

Diagram: Backend Workspace Component Relationships
```mermaid
flowchart LR
    Workspace["Cargo Workspace\n[Cargo.toml:1-6]()"] --> Web["storyteller_web\n[Cargo.toml:132]()"]
    Workspace --> Jobs["crates/service/job/\n[Cargo.toml:125-130]()"]
    Workspace --> Clients["crates/api_clients/\n[Cargo.toml:9-30]()"]
    Workspace --> Schema["crates/schema/\n[Cargo.toml:108-123]()"]
    Workspace --> Libs["crates/lib/\n[Cargo.toml:44-88]()"]
    Web --> Clients
    Web --> Schema
    Web --> Libs
    Jobs --> Schema
```
Sources: [Cargo.toml:1-178]()

### Frontend Workspace (`frontend/`)

The `frontend` directory contains an Nx monorepo managing TypeScript applications and shared libraries [README.md:98-112](). Built primarily with Vite, Zustand, and React, the frontend workspace provides the browser application interface, design system components, 3D workspace editors, and HTTP client SDKs that communicate with `storyteller-web` [README.md:98-113](). 

Sources: [README.md:98-113]()

### Database, Migrations, and Tooling

Database schema changes and migrations are centrally versioned under `_database/` [.env:11](). The project utilizes `sqlx` for compile-time verified SQL queries and supports offline query caching via `.sqlx` JSON artifacts [.env:13-16](). Operational tooling includes dedicated production CLI utilities (such as `db-backfill`, `db-cleanup`, and `migration-tool`) located under `crates/cli/` [Cargo.toml:34-41]().

Sources: [.env:8-16](), [Cargo.toml:34-41]()

### Child Pages

- **[Repository Layout & Workspace Structure](#1.1)** — Detailed walk-through of `crates/`, `frontend/`, `_database/`, `_metrics/`, `_tools/`, and script directories.
- **[Getting Started & Development Workflow](#1.2)** — Local bootstrap instructions, build acceleration via `cargo-hakari`, linting configs, and code-style conventions.

Sources: [README.md:1-134]()

---

