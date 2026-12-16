# Page: Overview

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

# Page: Repository Layout & Workspace Structure

# Repository Layout & Workspace Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/hakari.toml](.config/hakari.toml)
- [.env](.env)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [_database/sql/migrations_squashed/user_tables/user_sessions.sql](_database/sql/migrations_squashed/user_tables/user_sessions.sql)
- [crates/api_clients/artcraft/artcraft_api_defs/src/lib.rs](crates/api_clients/artcraft/artcraft_api_defs/src/lib.rs)
- [crates/lib/actix_cors_configs/Cargo.toml](crates/lib/actix_cors_configs/Cargo.toml)
- [crates/lib/actix_helpers/Cargo.toml](crates/lib/actix_helpers/Cargo.toml)
- [crates/lib/deprecated/http_server_common/Cargo.toml](crates/lib/deprecated/http_server_common/Cargo.toml)
- [crates/lib/url_config/Cargo.toml](crates/lib/url_config/Cargo.toml)
- [crates/schema/database/mysql_queries/src/queries/mod.rs](crates/schema/database/mysql_queries/src/queries/mod.rs)
- [crates/schema/database/mysql_testing/src/fixtures/mod.rs](crates/schema/database/mysql_testing/src/fixtures/mod.rs)
- [crates/schema/database/mysql_testing/src/lib.rs](crates/schema/database/mysql_testing/src/lib.rs)
- [crates/schema/public/enums/src/by_table/mod.rs](crates/schema/public/enums/src/by_table/mod.rs)
- [crates/schema/public/tokens/src/prefixes.rs](crates/schema/public/tokens/src/prefixes.rs)
- [crates/schema/public/tokens/src/tokens/mod.rs](crates/schema/public/tokens/src/tokens/mod.rs)
- [crates/service/plugins/billing/Cargo.toml](crates/service/plugins/billing/Cargo.toml)
- [crates/service/plugins/user_traits_component/Cargo.toml](crates/service/plugins/user_traits_component/Cargo.toml)
- [crates/service/web/dummy_service/Cargo.toml](crates/service/web/dummy_service/Cargo.toml)
- [crates/service/web/storyteller_web/Cargo.toml](crates/service/web/storyteller_web/Cargo.toml)
- [crates/service/web/storyteller_web/src/api_doc_cli.rs](crates/service/web/storyteller_web/src/api_doc_cli.rs)
- [crates/service/web/storyteller_web/src/api_doc_server.rs](crates/service/web/storyteller_web/src/api_doc_server.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/update_gpt_image_job_status_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/update_gpt_image_job_status_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/support.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/support.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tts/enqueue_infer_tts_handler/enqueue_infer_tts_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tts/enqueue_infer_tts_handler/enqueue_infer_tts_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/mod.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/mod.rs](crates/service/web/storyteller_web/src/http_server/routes/mod.rs)
- [crates/service/web/storyteller_web/src/main.rs](crates/service/web/storyteller_web/src/main.rs)
- [crates/workspace-build-acceleration/Cargo.toml](crates/workspace-build-acceleration/Cargo.toml)
- [frontend/libs/api/package.json](frontend/libs/api/package.json)
- [frontend/libs/api/src/lib/LocalApi.ts](frontend/libs/api/src/lib/LocalApi.ts)
- [frontend/libs/tauri-api/package.json](frontend/libs/tauri-api/package.json)
- [script/netlify_build_docs.sh](script/netlify_build_docs.sh)

</details>



This document details the directory layout, Cargo workspace configuration (`Cargo.toml`), Nx frontend workspace (`frontend/`), and operational directories of the `artcraft-services` monorepo. It serves as a navigational reference for developers tracing code entities across backend Rust crates, frontend applications, and supporting infrastructural assets.

---

## 1. Root Directory & Workspace Architecture

The repository combines a Rust backend workspace and an Nx TypeScript/React frontend workspace alongside database migrations, observability configurations, and deployment scripts. Workspace members and dependency resolution are governed at the root level.

Title: Root Workspace Layout and Configuration Mapping
```mermaid
flowchart TD
    Root["artcraft-services_root"] --> Crates["crates_backend_workspace"]
    Root --> Frontend["frontend_nx_workspace"]
    Root --> Database["_database_migrations"]
    Root --> Metrics["_metrics_dashboards"]
    Root --> Tools["_tools_auxiliary"]
    Root --> Includes["includes_dictionaries"]
    Root --> Script["script_operational"]

    Crates --> CargoToml["Cargo.toml"]:::code
    Frontend --> NxJson["frontend/nx.json"]:::code
    Database --> MigrationDir["_database/sql/migrations/"]:::code

    Crates --> ApiClients["crates/api_clients/"]
    Crates --> Cli["crates/cli/"]
    Crates --> Lib["crates/lib/"]
    Crates --> Schema["crates/schema/"]
    Crates --> Service["crates/service/"]
    Crates --> Vendor["crates/vendor/"]

    Frontend --> Apps["frontend/apps/"]
    Frontend --> Libs["frontend/libs/"]

    classDef code stroke:#333,stroke-dasharray: 5 5;
```
Sources: [Cargo.toml:1-178](), [README.md:120-134]()

---

## 2. Backend Rust Workspace (`crates/`)

The backend is structured as a multi-crate Cargo workspace managed via the root `[Cargo.toml:1-180]()`. The `crates/` directory is partitioned into functional domains: `api_clients`, `cli`, `lib`, `schema`, `service`, and `vendor`.

### 2.1 API Clients (`crates/api_clients/`)
Encapsulates wrappers and custom implementations for external HTTP services and internal generation routing:
*   `artcraft_api_defs`: Shared Rust request, response, and error contracts [Cargo.toml:9]()
*   `artcraft_api_keys`: API key validation and management [Cargo.toml:10]()
*   `artcraft_client`: First-party HTTP client libraries [Cargo.toml:11]()
*   `artcraft_router`: Generation provider router normalizing requests across backends [Cargo.toml:12]()
*   Provider-specific clients: `fal_client`, `grok_api_client`, `kinovi_web_client`, `worldlabs_api_client`, `beeble_client`, `runwayml_client`, etc. [Cargo.toml:17-29]()

### 2.2 CLI Tools (`crates/cli/`)
Houses operational command-line binaries divided into development seeding utilities and production database management tools:
*   `devenv/`: Development utilities including `dev-database-seed` and `dev-upload-media-file` [Cargo.toml:32-33]()
*   `production/`: Production administrative tools such as `db-backfill`, `db-backup`, `db-cleanup`, `elasticsearch-cli`, `kubectl-pod-cleanup`, `lru-delete-models`, `migration-tool`, and `support-tool` [Cargo.toml:34-41]()

### 2.3 Shared Rust Libraries (`crates/lib/`)
Contains atomic utilities, cross-cutting concerns, and primitive wrappers:
*   `actix_artcraft`: Actix session management and HTTP authentication helpers [Cargo.toml:44](), [crates/service/web/storyteller_web/src/main.rs:22]()
*   `actix_cors_configs`: CORS registries and SharedArrayBuffer policy configurations [Cargo.toml:45](), [crates/service/web/storyteller_web/src/main.rs:23-24]()
*   `bootstrap`: Environment bootstrap and configuration loading logic [Cargo.toml:47](), [crates/service/web/storyteller_web/src/main.rs:34]()
*   `caching/`: Memory and Redis caching layers (`memory_caching`, `redis_caching`) [Cargo.toml:48-49]()
*   `files/`: File system operations, hashing, image processing, media handling, and MIME type identification [Cargo.toml:61-66]()
*   `logging`: Centralized logging setup and trace formatting [Cargo.toml:74]()
*   `metrics`: Datadog metric collectors and counters [Cargo.toml:76]()

### 2.4 Data Schema & Query Layer (`crates/schema/`)
Defines database layouts, validation tokens, and strongly-typed enums shared between services:
*   `buckets/bucket_paths`: S3/R2 object storage layout definitions [Cargo.toml:102]()
*   `config/`: Configuration mapping for services like `rootly_config` and `shared_env_var_config` [Cargo.toml:105-106]()
*   `database/`: Elasticsearch schemas, database migration runner, `mysql_queries`, `mysql_testing`, and Redis schemas [Cargo.toml:109-114]()
*   `public/`: Strongly-typed identifiers, public enums, and request tokens (`composite_identifiers`, `enums`, `tokens`, `trace_id`) [Cargo.toml:118-122]()

### 2.5 Services & Job Workers (`crates/service/`)
Implements executable backend binaries, background workers, and modular plugins:
*   `job/`: Asynchronous workers including `gmicloud_job`, `grok_api_job`, `seedance2_pro_job`, `video_thumbnail_job`, `user_spend_analytics_job`, and `worldlabs_job` [Cargo.toml:125-130]()
*   `web/`: HTTP services containing `storyteller_web` (the main Actix-web monolith defined in `crates/service/web/storyteller_web/Cargo.toml`) and `dummy_service` [Cargo.toml:131-132]()
*   `plugins/`: Reusable service domains such as `billing`, `billing_artcraft`, `component_traits`, and `user_traits_component` [Cargo.toml:144-147]()

### 2.6 Vendored Code (`crates/vendor/`)
*   Contains vendored dependencies like `limitation` and the `Symphonia` audio decoding ecosystem [Cargo.toml:157-174]()

Title: Backend Crate Architecture and Dependency Flow
```mermaid
flowchart LR
    StorytellerWeb["storyteller-web\ncrates/service/web/storyteller_web"] --> ArtcraftRouter["artcraft_router\ncrates/api_clients/artcraft/artcraft_router"]
    StorytellerWeb --> MySQLQueries["mysql_queries\ncrates/schema/database/mysql_queries"]
    StorytellerWeb --> BillingComp["billing_component\ncrates/service/plugins/billing"]
    ArtcraftRouter --> ProviderClients["Provider Clients\ncrates/api_clients/*"]
    MySQLQueries --> DB[(MySQL Database)]
    
    style StorytellerWeb stroke:#000,stroke-width:1px
    style ArtcraftRouter stroke:#000,stroke-width:1px
    style MySQLQueries stroke:#000,stroke-width:1px
    style BillingComp stroke:#000,stroke-width:1px
```
Sources: [Cargo.toml:9-148](), [README.md:13-63](), [crates/service/web/storyteller_web/Cargo.toml:35-106]()

---

## 3. Frontend Nx Workspace (`frontend/`)

The frontend workspace uses Nx and Vite to manage React/TypeScript applications and shared component packages.

### 3.1 Frontend Applications (`frontend/apps/`)
*   `artcraft-webapp`: The primary browser application hosted at `app.getartcraft.com` [README.md:106]()
*   `artcraft-website-next`: The Next.js marketing and landing page site [README.md:107]()
*   `artcraft-dashboard`: Internal administrative and moderation single-page application
*   `genhub`: Community gallery and asset discovery interface
*   `video-info-website`: Standalone inspection utility for video assets

### 3.2 Shared Frontend Libraries (`frontend/libs/`)
*   `api/`: HTTP client implementations, API host selection, and client models [README.md:108]()
*   `components/`: Reusable UI primitives, editors, prompt inputs (`PromptBox`), and modal systems (`GalleryModal`, `LightboxModal`) [README.md:110]()
*   `omni-gen/`: Core generation state logic and configuration schemas [README.md:109]()
*   `tauri-api/`: Bridge bindings for desktop execution contexts [README.md:111]()

Sources: [README.md:100-117](), [Cargo.toml:1-178]()

---

## 4. Operational & Supporting Directories

The root workspace includes several non-code directories used for database provisioning, observability, and deployments:

| Directory | Purpose | Key Contents |
| :--- | :--- | :--- |
| `_database/` | Database management assets | SQL migration files, squashed schema dumps, and testing fixtures [README.md:134](), [.env:11]() |
| `_metrics/` | Observability configurations | Datadog dashboards and alerting definitions |
| `_tools/` | Auxiliary operational scripts | Database connection helpers and local environment scaffolds |
| `includes/` | Static dictionaries & config | Binary include dictionaries and container blocklists [README.md:144]() |
| `script/` | Deployment & maintenance scripts | Backup shell scripts, database connect utilities, and CI tasks [.env:32-34]() |

Sources: [README.md:134-144](), [.env:11](), [.gitignore:29-34]()

---

# Page: Getting Started & Development Workflow

# Getting Started & Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sqlx/query-03919ba8286d18980ecaa0038df76f43f5388db0d3838181fa8f15f4cbb932af.json](.sqlx/query-03919ba8286d18980ecaa0038df76f43f5388db0d3838181fa8f15f4cbb932af.json)
- [.sqlx/query-258ac40d3fab39f110e1e82d50e73542423bfe9a21f8127e6cd83214c1726e25.json](.sqlx/query-258ac40d3fab39f110e1e82d50e73542423bfe9a21f8127e6cd83214c1726e25.json)
- [.sqlx/query-62b3e2e058331a6819acd98c634b3bf2d10aa38d43b49ab69fb8637497beec2f.json](.sqlx/query-62b3e2e058331a6819acd98c634b3bf2d10aa38d43b49ab69fb8637497beec2f.json)
- [.sqlx/query-6ca0fcdf495624cf347f612586868f6dea93f52d9f942a92dcd2b3e6aba7c63c.json](.sqlx/query-6ca0fcdf495624cf347f612586868f6dea93f52d9f942a92dcd2b3e6aba7c63c.json)
- [.sqlx/query-96599b4854248d84188b092db84edb50dc5402bb7771fd8ea96a96ad43e732c0.json](.sqlx/query-96599b4854248d84188b092db84edb50dc5402bb7771fd8ea96a96ad43e732c0.json)
- [.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json](.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json)
- [.sqlx/query-d88098343686ded52a71fc45a1b96d28ea3003975d6e7d20eee2022aa31d8189.json](.sqlx/query-d88098343686ded52a71fc45a1b96d28ea3003975d6e7d20eee2022aa31d8189.json)
- [.sqlx/query-f1d41ad17cb01f5aef0ce2eea042ccb3e5e649365a0befaf0f46492b75523442.json](.sqlx/query-f1d41ad17cb01f5aef0ce2eea042ccb3e5e649365a0befaf0f46492b75523442.json)
- [AGENTS.md](AGENTS.md)
- [Cranky.toml](Cranky.toml)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mark_minimax_job_failure.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mark_minimax_job_failure.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mark_minimax_job_success.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mark_minimax_job_success.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/minimax_worker_model.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/minimax_worker_model.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/obtain_minimax_job.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/obtain_minimax_job.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/mod.rs)
- [crates/lib/bootstrap/Cargo.toml](crates/lib/bootstrap/Cargo.toml)
- [crates/lib/bootstrap/src/bootstrap.rs](crates/lib/bootstrap/src/bootstrap.rs)
- [crates/lib/bootstrap/src/lib.rs](crates/lib/bootstrap/src/lib.rs)
- [crates/lib/server_environment/Cargo.toml](crates/lib/server_environment/Cargo.toml)
- [crates/lib/server_environment/src/lib.rs](crates/lib/server_environment/src/lib.rs)
- [crates/lib/sqlx_mysql_helpers/Cargo.toml](crates/lib/sqlx_mysql_helpers/Cargo.toml)
- [crates/lib/url_config/src/lib.rs](crates/lib/url_config/src/lib.rs)
- [crates/lib/url_config/src/third_party_url_redirector.rs](crates/lib/url_config/src/third_party_url_redirector.rs)
- [crates/service/web/storyteller_web/config/storyteller-web.development.env](crates/service/web/storyteller_web/config/storyteller-web.development.env)
- [frontend/README.md](frontend/README.md)
- [frontend/apps/artcraft-desktop-website/index.html](frontend/apps/artcraft-desktop-website/index.html)
- [frontend/apps/artcraft-desktop-website/netlify.toml](frontend/apps/artcraft-desktop-website/netlify.toml)
- [frontend/apps/artcraft-desktop-website/package.json](frontend/apps/artcraft-desktop-website/package.json)
- [frontend/apps/artcraft-desktop-website/public/artcraft-icon.svg](frontend/apps/artcraft-desktop-website/public/artcraft-icon.svg)
- [frontend/apps/artcraft-desktop-website/public/images/artcraft-desktop-screenshot.jpg](frontend/apps/artcraft-desktop-website/public/images/artcraft-desktop-screenshot.jpg)
- [frontend/apps/artcraft-desktop-website/public/images/og-image.png](frontend/apps/artcraft-desktop-website/public/images/og-image.png)
- [frontend/apps/artcraft-desktop-website/src/styles.css](frontend/apps/artcraft-desktop-website/src/styles.css)
- [frontend/apps/artcraft-desktop-website/vite.config.ts](frontend/apps/artcraft-desktop-website/vite.config.ts)
- [frontend/apps/artcraft-webapp/src/config/github_download_links.ts](frontend/apps/artcraft-webapp/src/config/github_download_links.ts)
- [frontend/apps/artcraft-webapp/src/main.tsx](frontend/apps/artcraft-webapp/src/main.tsx)
- [frontend/apps/artcraft-website-next/src/lib/download-links.ts](frontend/apps/artcraft-website-next/src/lib/download-links.ts)
- [script/common/frontend_preflight.sh](script/common/frontend_preflight.sh)
- [script/rust/sqlx_codegen_database.sh](script/rust/sqlx_codegen_database.sh)
- [script/website/unix_frontend_webapp_dev.sh](script/website/unix_frontend_webapp_dev.sh)
- [script/website/unix_frontend_website_dev.sh](script/website/unix_frontend_website_dev.sh)

</details>



## Purpose and Scope

This page details the local environment bootstrap process, configuration management, build acceleration mechanisms, linter rules via Cranky, `sqlx` offline query cache generation, frontend workflows, and code-style conventions for the `artcraft-services` monorepo. It serves as the primary technical reference for setting up a development workspace and maintaining adherence to codebase standards.

---

## 1. Environment Bootstrap & Configuration

Application startup and configuration parsing are handled by the `bootstrap` crate (`[crates/lib/bootstrap/src/bootstrap.rs:1-161]()`). When services such as `storyteller-web` start up, they invoke `bootstrap()` to initialize environment logging, detect the local or container environment (`ServerEnvironment`), resolve hostnames and cluster metadata, and load hierarchical `.env` configuration files.

### Configuration Loading Flow

The bootstrap routine searches for environment configuration files across workspace search directories based on the active `ServerEnvironment` (`[crates/lib/bootstrap/src/bootstrap.rs:118-161]()`).

```mermaid
graph TD
    A["bootstrap() [crates/lib/bootstrap/src/bootstrap.rs:55-116]"] --> B["init_all_with_default_logging() [crates/lib/bootstrap/src/bootstrap.rs:59]"]
    B --> C["ServerEnvironment::from_str() [crates/lib/bootstrap/src/bootstrap.rs:65]"]
    C --> D["load_env_config_files() [crates/lib/bootstrap/src/bootstrap.rs:118-161]"]
    D --> E["{app_name}.common.env"]
    D --> F["{app_name}.development.env"]
    D --> G["{app_name}.development-secrets.env"]
    G --> H["secrets/artcraft-backup (fallback) [crates/lib/bootstrap/src/bootstrap.rs:149]"]

    sub-graph-sources
    classDef default fill:none,stroke:none;
```
*Sources: `[crates/lib/bootstrap/src/bootstrap.rs:55-161]()*`

In development environments, applications ingest default development configurations, such as those defined in `[crates/service/web/storyteller_web/config/storyteller-web.development.env:1-60]`, which configure server flags, worker counts, MySQL pool limits, Redis bindings, and Stripe test secrets.

```rust
// Example environment config structure in storyteller-web.development.env
SERVER_ENVIRONMENT='development'
COOKIE_SECURE=false
COOKIE_DOMAIN=.jungle.horse
NUM_WORKERS=16
MYSQL_MAX_CONNECTIONS=50
REDIS_0_URL="redis://localhost/0"
```
*Sources: `[crates/service/web/storyteller_web/config/storyteller-web.development.env:1-40]()*`

---

## 2. Build Acceleration & Dependency Management

To mitigate long compilation times across a large workspace containing multiple HTTP services, job workers, and client libraries, the repository leverages workspace-level dependency hacking and cargo features. Crated libraries depend on shared workspace build configurations to minimize redundant monorepo recompilation overhead.

*Sources: `[Cargo.toml:1-40]()`, `[crates/lib/bootstrap/Cargo.toml:1-30]()`*

---

## 3. Cranky Lint Configuration

Rust and Clippy lints are strictly controlled via `Cranky.toml` at the repository root (`[Cranky.toml:1-70]()`). Cranky persists lints that are either unimplemented in standard Clippy or enforced with elevated severity.

### Enforced Lint Categories

| Category          | Denied Lints                                                                     | Purpose                                                    |
|-------------------|----------------------------------------------------------------------------------|------------------------------------------------------------|
| Safety & Memory   | `"unsafe_code"`, `"clippy::as_ptr_cast_mut"`, `"clippy::borrow_as_ptr"`          | Eliminate undefined pointer casts and unsafe blocks.       |
| Concurrency       | `"clippy::await_holding_lock"`                                                   | Prevent holding mutex guards across `.await` suspension points.|
| Performance       | `"clippy::cmp_owned"`, `"clippy::useless_vec"`, `"clippy::format_in_format_args"`| Avoid unnecessary heap allocations and redundant clones.   |
| Code Style        | `"clippy::needless_return"`, `"clippy::redundant_field_names"`                   | Maintain idiomatic, clean expressions.                     |

*Sources: `[Cranky.toml:5-57]()*`

---

## 4. SQLx Offline Codegen Scripts

MySQL queries across the codebase rely on compile-time checked `sqlx::query!` and `sqlx::query_as!` macros (`[AGENTS.md:74-75]()`). Because CI environments and certain build containers do not have live database access during compilation, the repository commits an offline query JSON cache under the workspace root `.sqlx/` directory.

### Query Cache Generation Pipeline

The query cache is regenerated against a live development MySQL database using the shell script `[script/rust/sqlx_codegen_database.sh:1-64]()`.

```mermaid
graph TD
    A["sqlx_codegen_database.sh [script/rust/sqlx_codegen_database.sh:1-64]"] --> B["cargo clean -p mysql_queries [script/rust/sqlx_codegen_database.sh:56]"]
    B --> C["SQLX_OFFLINE=false [script/rust/sqlx_codegen_database.sh:59]"]
    C --> D["cargo sqlx prepare --database-url [script/rust/sqlx_codegen_database.sh:33-34]"]
    D --> E["Extract JSON to staging_dir [script/rust/sqlx_codegen_database.sh:24,37]"]
    E --> F["Replace .sqlx/*.json in workspace root [script/rust/sqlx_codegen_database.sh:40-45]"]

    sub-graph-sources
    classDef default fill:none,stroke:none;
```
*Sources: `[script/rust/sqlx_codegen_database.sh:30-51]()*`

Individual query descriptors map SQL strings to strongly typed Rust structs. For instance, user session validation queries are cached in `.sqlx/` JSON files like `[.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json:1-102]()`.

```json
{
  "db_name": "MySQL",
  "query": "\nSELECT\n  users.token as `user_token: UserToken`,\n  users.username,\n...",
  "hash": "cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6"
}
```
*Sources: `[.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json:1-102]()*`

---

## 5. Frontend & Monorepo Development

Frontend applications and shared component libraries are structured within an Nx monorepo located under `frontend/` (`[AGENTS.md:34-40]()`). 

### Frontend Workspace Structure

* `frontend/apps/artcraft-webapp/`: Main browser application (`app.getartcraft.com`) (`[AGENTS.md:35]`)
* `frontend/apps/artcraft-website-next/`: Next.js public marketing site (`getartcraft.com`) (`[AGENTS.md:36]`)
* `frontend/libs/`: Shared React components, Zustand stores, and Three.js view elements (`[AGENTS.md:38,80]`)

Typechecking and linting are executed via package scripts within the respective application directories (`[frontend/README.md:1-120]()`). Development launcher scripts like `[script/website/unix_frontend_webapp_dev.sh:1-42]()` handle port freeing and environment configuration (`[script/website/unix_frontend_webapp_dev.sh:15-21]()`).

*Sources: `[frontend/README.md:1-120]()`, `[script/website/unix_frontend_webapp_dev.sh:1-42]()`*

---

## 6. Agent & Code-Style Conventions

All contributors and coding agents must adhere to the formatting and architectural rules specified in `[AGENTS.md:1-127]()`.

### Code Layout Rules

1. **Top-to-Bottom Reading Order**: Files must be structured with constants first, the primary public struct/enum next, subordinate types below, and `impl` blocks following their type definitions (`[AGENTS.md:83-98]()`).
2. **Method Ordering**: Within `impl` blocks, constructors (`new`, `from_*`) appear first, followed by public methods, and finally private helper methods (`[AGENTS.md:95-97]()`).
3. **MySQL Separation**: Application and service crates (such as `storyteller-web`) must contain **zero** direct `sqlx::query!` macros. All database access must be encapsulated within the `mysql_queries` crate (`[AGENTS.md:75]()`).
4. **Markdown Formatting**: Tables must be space-padded so columns align in plain text (`[AGENTS.md:112-127]()`).

*Sources: `[AGENTS.md:1-127]()*`

---

# Page: storyteller-web Backend Service

# storyteller-web Backend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/hakari.toml](.config/hakari.toml)
- [.env](.env)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [_database/sql/migrations_squashed/user_tables/user_sessions.sql](_database/sql/migrations_squashed/user_tables/user_sessions.sql)
- [crates/api_clients/artcraft/artcraft_api_defs/src/lib.rs](crates/api_clients/artcraft/artcraft_api_defs/src/lib.rs)
- [crates/lib/actix_cors_configs/Cargo.toml](crates/lib/actix_cors_configs/Cargo.toml)
- [crates/lib/actix_helpers/Cargo.toml](crates/lib/actix_helpers/Cargo.toml)
- [crates/lib/deprecated/http_server_common/Cargo.toml](crates/lib/deprecated/http_server_common/Cargo.toml)
- [crates/lib/url_config/Cargo.toml](crates/lib/url_config/Cargo.toml)
- [crates/schema/database/mysql_queries/src/queries/mod.rs](crates/schema/database/mysql_queries/src/queries/mod.rs)
- [crates/schema/database/mysql_testing/src/fixtures/mod.rs](crates/schema/database/mysql_testing/src/fixtures/mod.rs)
- [crates/schema/database/mysql_testing/src/lib.rs](crates/schema/database/mysql_testing/src/lib.rs)
- [crates/schema/public/enums/src/by_table/mod.rs](crates/schema/public/enums/src/by_table/mod.rs)
- [crates/schema/public/tokens/src/prefixes.rs](crates/schema/public/tokens/src/prefixes.rs)
- [crates/schema/public/tokens/src/tokens/mod.rs](crates/schema/public/tokens/src/tokens/mod.rs)
- [crates/service/plugins/billing/Cargo.toml](crates/service/plugins/billing/Cargo.toml)
- [crates/service/plugins/user_traits_component/Cargo.toml](crates/service/plugins/user_traits_component/Cargo.toml)
- [crates/service/web/dummy_service/Cargo.toml](crates/service/web/dummy_service/Cargo.toml)
- [crates/service/web/storyteller_web/Cargo.toml](crates/service/web/storyteller_web/Cargo.toml)
- [crates/service/web/storyteller_web/src/api_doc_cli.rs](crates/service/web/storyteller_web/src/api_doc_cli.rs)
- [crates/service/web/storyteller_web/src/api_doc_server.rs](crates/service/web/storyteller_web/src/api_doc_server.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/update_gpt_image_job_status_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/update_gpt_image_job_status_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/support.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/support.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tts/enqueue_infer_tts_handler/enqueue_infer_tts_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tts/enqueue_infer_tts_handler/enqueue_infer_tts_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/mod.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/mod.rs](crates/service/web/storyteller_web/src/http_server/routes/mod.rs)
- [crates/service/web/storyteller_web/src/main.rs](crates/service/web/storyteller_web/src/main.rs)
- [crates/workspace-build-acceleration/Cargo.toml](crates/workspace-build-acceleration/Cargo.toml)
- [frontend/libs/api/package.json](frontend/libs/api/package.json)
- [frontend/libs/api/src/lib/LocalApi.ts](frontend/libs/api/src/lib/LocalApi.ts)
- [frontend/libs/tauri-api/package.json](frontend/libs/tauri-api/package.json)
- [script/netlify_build_docs.sh](script/netlify_build_docs.sh)

</details>



`storyteller-web` is the primary Actix-web HTTP monolith in the backend workspace (`crates/service/web/storyteller_web`) [README.md:13-18](). It orchestrates user authentication, sessions, account management, Stripe billing, media library storage, and generation request flows across upstream provider integrations.

Title: "storyteller-web Startup and Lifecycle Architecture"
```mermaid
flowchart TD
    Main["main (crates/service/web/storyteller_web/src/main.rs:80-88)"] -->|Calls| Bootstrap["bootstrap (crates/lib/bootstrap/src/bootstrap.rs)"]
    Bootstrap -->|Reads Config| Env["ServerEnvironment (crates/lib/server_environment/src/lib.rs)"]
    Main -->|Invokes| SetupDeps["setup_dependencies (crates/service/web/storyteller_web/src/startup/build_dependencies.rs)"]
    SetupDeps -->|Constructs| ServerState["ServerState (crates/service/web/storyteller_web/src/state/server_state.rs)"]
    Main -->|Spawns| BackgroundThreads["Expire Login Challenges & Health Checkers (crates/service/web/storyteller_web/src/main.rs:116-161)"]
    Main -->|Starts| HttpServer["Actix HttpServer (crates/service/web/storyteller_web/src/main.rs:160-170)"]
    HttpServer -->|Registers| AddRoutes["add_routes (crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs:13-31)"]
```
Sources: [crates/service/web/storyteller_web/src/main.rs:76-170](), [crates/service/web/storyteller_web/src/state/server_state.rs:45-134]()

---

## 2.1. Startup, Server State & Configuration

The bootstrap sequence initializes environment configuration files, sets up logging via `easyenv` [README.md:129](), and compiles dependency handles into an application-wide `ServerState` struct [crates/service/web/storyteller_web/src/state/server_state.rs:45-134](). `setup_dependencies` configures database connection pools, Redis caching clients, S3-compatible bucket clients, and rate limiters [crates/service/web/storyteller_web/src/startup/build_dependencies.rs](). Background threads are spawned from `src/main.rs` for periodic maintenance tasks such as login challenge expiration and database health checks [crates/service/web/storyteller_web/src/main.rs:111-152]().

For details, see [Startup, Server State & Configuration](#2.1).

Sources: [crates/service/web/storyteller_web/src/main.rs:76-170](), [crates/service/web/storyteller_web/src/state/server_state.rs:45-134]()

---

## 2.2. Routing, Middleware & CORS

HTTP routing is registered through `add_routes` and `application_routes` [README.md:87](). The Actix-web middleware pipeline executes security, tracing, and metric collection checks on every incoming request. Key middleware components include `TraceIdMiddleware`, `MetricsMiddleware`, `PushbackFilter`, `BannedIpFilter`, and `BannedCidrFilter` [crates/service/web/storyteller_web/src/main.rs:22-51](). CORS configurations are established dynamically using registries defined in `actix_cors_configs` [crates/service/web/storyteller_web/src/main.rs:23-24]().

Title: "Actix Middleware and Routing Pipeline"
```mermaid
flowchart LR
    Req["Incoming HTTP Request"] --> Trace["TraceIdMiddleware"]
    Trace --> Metrics["MetricsMiddleware"]
    Metrics --> IpFilter["BannedIpFilter / BannedCidrFilter"]
    IpFilter --> Pushback["PushbackFilter"]
    Pushback --> Router["application_routes / add_routes"]
```
Sources: [crates/service/web/storyteller_web/src/main.rs:22-51](), [crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs:13-31]()

---

## 2.3. API Documentation (OpenAPI/utoipa)

`storyteller-web` integrates `utoipa` to generate OpenAPI documentation specs directly from endpoint handlers. The `docs` binary (`src/api_doc_server.rs`) and `docs-cli` (`src/api_doc_cli.rs`) compile and serve the Swagger UI interface locally [crates/service/web/storyteller_web/Cargo.toml:15-26](), publishing documentation assets like `api_docs.html`.

For details, see [API Documentation (OpenAPI/utoipa)](#2.3).

Sources: [crates/service/web/storyteller_web/Cargo.toml:15-26](), [crates/service/web/storyteller_web/src/api_doc_server.rs:41-57]()

---

## 2.4. Auth, Users & Sessions

Authentication routes handle user registration, credential login, Google SSO integration, and session management via `HttpUserSessionManager` [crates/service/web/storyteller_web/src/main.rs:22](). Additional capabilities include desktop login bridges, API key validations, static token sets, and feature flag evaluations.

For details, see [Auth, Users & Sessions](#2.4).

Sources: [crates/service/web/storyteller_web/src/main.rs:22-42]()

---

## 2.5. Media Files API

The Media Files API manages listing, retrieval, searching, editing, and deletion of media assets. It supports rich folder taxonomies, tagging, bookmarks, and user ratings, utilizing opaque cursors for pagination across large libraries.

For details, see [Media Files API](#2.5).

Sources: [README.md:14-16]()

---

## 2.6. Moderation & Admin Endpoints

Admin and moderation routes provide staff audit logging, user lookup and impersonation capabilities, IP and CIDR ban management, wallets and ledger inspection, comment moderation, beta key distribution, and user spend analytics dashboards.

For details, see [Moderation & Admin Endpoints](#2.6).

Sources: [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/dashboards/moderator_list_databox_dashboards_handler.rs:1-1]()

---

## 2.7. Legacy Endpoints: TTS, Weights & Prompts

Legacy subsystems maintain backward compatibility for text-to-speech (TTS) model CRUD operations, model weight retrieval, prompt context structures, and character definitions [crates/service/web/storyteller_web/Cargo.toml:94]().

For details, see [Legacy Endpoints: TTS, Weights & Prompts](#2.7).

Sources: [crates/service/web/storyteller_web/Cargo.toml:94-94](), [crates/service/web/storyteller_web/src/state/server_state.rs:1-15]()

---

# Page: Startup, Server State & Configuration

# Startup, Server State & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/lib/data/primitives/src/truncate_str.rs](crates/lib/data/primitives/src/truncate_str.rs)
- [crates/schema/database/redis_schema/src/keys/craft_apps/craft_app_release_redis_key.rs](crates/schema/database/redis_schema/src/keys/craft_apps/craft_app_release_redis_key.rs)
- [crates/schema/database/redis_schema/src/keys/craft_apps/craft_apps_release_backoff_redis_key.rs](crates/schema/database/redis_schema/src/keys/craft_apps/craft_apps_release_backoff_redis_key.rs)
- [crates/schema/database/redis_schema/src/keys/craft_apps/mod.rs](crates/schema/database/redis_schema/src/keys/craft_apps/mod.rs)
- [crates/schema/database/redis_schema/src/keys/mod.rs](crates/schema/database/redis_schema/src/keys/mod.rs)
- [crates/service/web/dummy_service/src/endpoints/dummy_app_state_handler.rs](crates/service/web/dummy_service/src/endpoints/dummy_app_state_handler.rs)
- [crates/service/web/dummy_service/src/endpoints/dummy_health_check_handler.rs](crates/service/web/dummy_service/src/endpoints/dummy_health_check_handler.rs)
- [crates/service/web/dummy_service/src/endpoints/dummy_queue_stats_handler.rs](crates/service/web/dummy_service/src/endpoints/dummy_queue_stats_handler.rs)
- [crates/service/web/dummy_service/src/endpoints/mod.rs](crates/service/web/dummy_service/src/endpoints/mod.rs)
- [crates/service/web/dummy_service/src/endpoints/root_handler.rs](crates/service/web/dummy_service/src/endpoints/root_handler.rs)
- [crates/service/web/dummy_service/src/endpoints/simple_pushback_handler.rs](crates/service/web/dummy_service/src/endpoints/simple_pushback_handler.rs)
- [crates/service/web/dummy_service/src/endpoints/status_alert_handler.rs](crates/service/web/dummy_service/src/endpoints/status_alert_handler.rs)
- [crates/service/web/dummy_service/src/env_args.rs](crates/service/web/dummy_service/src/env_args.rs)
- [crates/service/web/dummy_service/src/main.rs](crates/service/web/dummy_service/src/main.rs)
- [crates/service/web/dummy_service/src/server_state.rs](crates/service/web/dummy_service/src/server_state.rs)
- [crates/service/web/storyteller_web/src/configs/plans/plan.rs](crates/service/web/storyteller_web/src/configs/plans/plan.rs)
- [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs](crates/service/web/storyteller_web/src/configs/plans/plan_list.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_permissions.rs](crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_permissions.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_premium_info.rs](crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_premium_info.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_server_info.rs](crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_server_info.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_status_alert.rs](crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_status_alert.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_user_info.rs](crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_user_info.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_user_locale.rs](crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/get_user_locale.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/app_state/components/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/get_app_state_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/app_state/get_app_state_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/app_state/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/craft_apps/get_craft_apps_release_info_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/craft_apps/get_craft_apps_release_info_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/misc/detect_locale_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/misc/detect_locale_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/dashboards/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/dashboards/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/dashboards/moderator_list_databox_dashboards_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/dashboards/moderator_list_databox_dashboards_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/service/health_check_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/service/health_check_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/service/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/service/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/service/public_info_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/service/public_info_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/service/status_alert_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/service/status_alert_handler.rs)
- [crates/service/web/storyteller_web/src/startup/build_dependencies.rs](crates/service/web/storyteller_web/src/startup/build_dependencies.rs)
- [crates/service/web/storyteller_web/src/startup/mod.rs](crates/service/web/storyteller_web/src/startup/mod.rs)
- [crates/service/web/storyteller_web/src/startup/setup_dashboards.rs](crates/service/web/storyteller_web/src/startup/setup_dashboards.rs)
- [crates/service/web/storyteller_web/src/state/craft_apps_release_cache.rs](crates/service/web/storyteller_web/src/state/craft_apps_release_cache.rs)
- [crates/service/web/storyteller_web/src/state/mod.rs](crates/service/web/storyteller_web/src/state/mod.rs)
- [crates/service/web/storyteller_web/src/state/server_state.rs](crates/service/web/storyteller_web/src/state/server_state.rs)
- [crates/service/web/storyteller_web/src/threads/poll_craft_app_releases_thread/config.rs](crates/service/web/storyteller_web/src/threads/poll_craft_app_releases_thread/config.rs)
- [crates/service/web/storyteller_web/src/threads/poll_craft_app_releases_thread/fallback.rs](crates/service/web/storyteller_web/src/threads/poll_craft_app_releases_thread/fallback.rs)
- [crates/service/web/storyteller_web/src/threads/poll_craft_app_releases_thread/github.rs](crates/service/web/storyteller_web/src/threads/poll_craft_app_releases_thread/github.rs)
- [crates/service/web/storyteller_web/src/threads/poll_craft_app_releases_thread/mod.rs](crates/service/web/storyteller_web/src/threads/poll_craft_app_releases_thread/mod.rs)
- [crates/service/web/storyteller_web/src/threads/poll_craft_app_releases_thread/poll_craft_app_releases.rs](crates/service/web/storyteller_web/src/threads/poll_craft_app_releases_thread/poll_craft_app_releases.rs)
- [frontend/apps/artcraft-dashboard/src/components/MediaCard.tsx](frontend/apps/artcraft-dashboard/src/components/MediaCard.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/ExploreMedia.tsx](frontend/apps/artcraft-dashboard/src/pages/ExploreMedia.tsx)

</details>



## Purpose and Scope
This page documents the bootstrap sequence, dependency injection wiring, core configuration management, and baseline operational endpoints for the `storyteller-web` backend service and its lightweight counterpart `dummy_service`. It details how environment variables are parsed via `easyenv`, how `ServerState` aggregates database connection pools (`MySqlPool`), Redis caching layers, Elasticsearch transports, and cloud storage bucket clients, how subscription plans and quotas are structured, and how system health and application state are surfaced through endpoints like `/v1/app_state` and `/_status`.

Sources: 
- `crates/service/web/storyteller_web/src/state/server_state.rs:46-134` [crates/service/web/storyteller_web/src/state/server_state.rs:46-134]()
- `crates/service/web/storyteller_web/src/startup/build_dependencies.rs:63-68` [crates/service/web/storyteller_web/src/startup/build_dependencies.rs:63-68]()

---

## 1. Service Bootstrap & Dependency Injection (`setup_dependencies`)

The backend service bootstrap sequence is orchestrated by `setup_dependencies` in `crates/service/web/storyteller_web/src/startup/build_dependencies.rs`. This function reads runtime environment variables using the `easyenv` crate, establishes database and cache connections, initializes cloud storage bucket clients, and packages everything into a `SetupResult` containing the shared `ServerState` instance.

### Initialization Flow
1. **Database Connection**: Calls `connect_to_database()` to obtain a `MySqlPool` using `sqlx`, wrapping it in `FirehosePublisher` and `BadgeGranter` mediators [crates/service/web/storyteller_web/src/startup/build_dependencies.rs:70-84]().
2. **Redis & Caching**: Opens a Redis client connection pool using `r2d2`, instantiating `RedisTtlCache` for short-lived item caching [crates/service/web/storyteller_web/src/startup/build_dependencies.rs:85-94]().
3. **Elasticsearch**: Connects to the Elasticsearch transport layer via `get_elasticsearch_client()` [crates/service/web/storyteller_web/src/startup/build_dependencies.rs:95-96]().
4. **Environment Parsing**: Reads configuration parameters such as `BIND_ADDRESS`, `NUM_WORKERS`, `COOKIE_SECRET`, and cookie domain properties [crates/service/web/storyteller_web/src/startup/build_dependencies.rs:98-108]().
5. **Storage Buckets**: Validates S3-compatible or GCS environment variables (`ACCESS_KEY`, `SECRET_KEY`, `REGION_NAME`, `W2L_PRIVATE_DOWNLOAD_BUCKET_NAME`, etc.) to construct `LegacyBucketClient` instances for private, public, and garbage-collected assets [crates/service/web/storyteller_web/src/startup/build_dependencies.rs:116-143]().

```mermaid
graph TD
  main["main()"] -->|Calls| setup_dependencies["setup_dependencies()"]
  setup_dependencies -->|Connects| connect_to_database["connect_to_database() -> MySqlPool"]
  setup_dependencies -->|Connects| redis["Client::open() -> r2d2::Pool<Client>"]
  setup_dependencies -->|Connects| elasticsearch["get_elasticsearch_client() -> Elasticsearch"]
  setup_dependencies -->|Reads Envs| easyenv["easyenv variables"]
  setup_dependencies -->|Builds| buckets["LegacyBucketClient (Private/Public)"]
  setup_dependencies -->|Returns| SetupResult["SetupResult (server_state, pager_worker)"]

  classDef default font-family:monospace;
```
*Figure 1: Natural language to code mapping of the bootstrap dependency injection pipeline (`setup_dependencies`).*

Sources:
- `crates/service/web/storyteller_web/src/startup/build_dependencies.rs:69-143` [crates/service/web/storyteller_web/src/startup/build_dependencies.rs:69-143]()

---

## 2. Server State Architecture (`ServerState`)

Every HTTP handler in `storyteller-web` receives a thread-safe reference to `ServerState` wrapped in an Actix `web::Data<Arc<ServerState>>`. The `ServerState` struct (`crates/service/web/storyteller_web/src/state/server_state.rs`) aggregates global system resources, configuration flags, rate limiters, storage clients, and in-memory caches.

### Key Fields in `ServerState`
- `env_config`: Runtime worker counts, bind addresses, and cookie security flags (`EnvConfig`) [crates/service/web/storyteller_web/src/state/server_state.rs:48]().
- `mysql_pool`: The primary `MySqlPool` for relational data operations [crates/service/web/storyteller_web/src/state/server_state.rs:76]().
- `elasticsearch`: Elasticsearch client for full-text search indexing [crates/service/web/storyteller_web/src/state/server_state.rs:78]().
- `redis_pool` & `redis_ttl_cache`: Redis connection pool and TTL caching layer [crates/service/web/storyteller_web/src/state/server_state.rs:80-82]().
- `session_cookie_manager` & `avt_cookie_manager`: Cookie managers for user sessions and anonymous visitor tracking (AVT) [crates/service/web/storyteller_web/src/state/server_state.rs:86-87]().
- `private_bucket_client`, `public_bucket_client`, `auto_gc_bucket_client`: Storage clients for media assets [crates/service/web/storyteller_web/src/state/server_state.rs:94-96]().
- `inference_providers`: Registered AI generation provider clients [crates/service/web/storyteller_web/src/state/server_state.rs:102]().
- `pager`: Alerting and pager integration (`Pager`) [crates/service/web/storyteller_web/src/state/server_state.rs:106]().
- `ip_ban_list` & `cidr_ban_set`: Security filters for banned IPs and CIDR blocks [crates/service/web/storyteller_web/src/state/server_state.rs:114-116]().

Sources:
- `crates/service/web/storyteller_web/src/state/server_state.rs:46-138` [crates/service/web/storyteller_web/src/state/server_state.rs:46-138]()

---

## 3. Configuration Directories & Plan Lists

Subscription tiers, rate-limiting quotas, and feature flags are managed via static configurations located in `crates/service/web/storyteller_web/src/configs/`.

### Plan Definitions (`plan.rs` & `plan_list.rs`)
The system distinguishes between synthetic plans (used for logged-out/logged-in free tiers), loyalty rewards, and paid Stripe-backed subscription tiers. Each plan is constructed using `PlanBuilder` and stored in lazy statics (`once_cell::sync::Lazy`).

- `FREE_LOGGED_OUT_PLAN`: Synthetic plan enforcing strict priority levels and character limits (e.g., TTS max length 1024) for unauthenticated visitors [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs:13-23]().
- `FREE_LOGGED_IN_PLAN`: Baseline plan for authenticated users without active subscriptions [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs:41-51]().
- `LOYALTY_PLANS`: Special reward tiers (e.g., `fakeyou_contributor`) granting higher priorities to model creators without requiring paid subscriptions [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs:54-69]().
- `PRODUCTION_PREMIUM_PLANS`: Production paid tiers (`fakeyou_plus`, `fakeyou_pro`, `fakeyou_elite`) mapped directly to Stripe product and price IDs [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs:120-174]().

Sources:
- `crates/service/web/storyteller_web/src/configs/plans/plan.rs:21-87` [crates/service/web/storyteller_web/src/configs/plans/plan.rs:21-87]()
- `crates/service/web/storyteller_web/src/configs/plans/plan_list.rs:13-174` [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs:13-174]()

---

## 4. Debugging & Companion Service (`dummy_service`)

The workspace includes a lightweight companion binary located at `crates/service/web/dummy_service/src/main.rs`. This service runs an Actix-web server configured for rapid debugging and health verification without launching the full monolithic pipeline.

### Endpoints Served by `dummy_service`
- `GET /`: Handled by `root_handler` [crates/service/web/dummy_service/src/main.rs:102]()
- `GET /_status`: Handled by `dummy_health_check_handler` [crates/service/web/dummy_service/src/main.rs:103]()
- `GET /v1/app_state`: Handled by `dummy_app_state_handler` [crates/service/web/dummy_service/src/main.rs:104]()
- `GET /v1/stats/queues`: Handled by `dummy_queue_stats_handler` [crates/service/web/dummy_service/src/main.rs:105]()
- `GET /v1/status_alert_check`: Handled by `status_alert_handler` [crates/service/web/dummy_service/src/main.rs:106]()
- Default fallback: Routes unmatched traffic to `simple_pushback_handler` [crates/service/web/dummy_service/src/main.rs:108]()

Sources:
- `crates/service/web/dummy_service/src/main.rs:38-108` [crates/service/web/dummy_service/src/main.rs:38-108]()

---

## 5. Core Operational Endpoints: App State & Health Checks

The backend exposes critical diagnostic and bootstrap state endpoints to coordinate client-side initialization and cluster monitoring.

### App State (`GET /v1/app_state`)
Implemented in `get_app_state_handler.rs`, this endpoint aggregates server metadata, user session information, permissions, premium subscription status, and active system alerts into a single payload (`AppStateResponse`). This avoids multiple parallel client roundtrips and optimizes Core Web Vitals [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/get_app_state_handler.rs:93-176]().

### Health Checks (`GET /_status`)
Implemented in `health_check_handler.rs`, the health check endpoint inspects `ServerState.health_check_status`. If the database check fails or consecutive failures exceed thresholds, it triggers automated alerts via the `Pager` worker and responds with `500 Internal Server Error` [crates/service/web/storyteller_web/src/http_server/endpoints/service/health_check_handler.rs:62-129]().

```mermaid
graph TD
  client["Frontend Client"] -->|GET /v1/app_state| get_app_state_handler["get_app_state_handler()"]
  client -->|GET /_status| get_health_check_handler["get_health_check_handler()"]
  client -->|GET /v1/status_alert_check| status_alert_handler["status_alert_handler()"]

  get_app_state_handler -->|Queries Session| SessionChecker["SessionChecker"]
  get_app_state_handler -->|Reads State| ServerState["ServerState"]
  
  get_health_check_handler -->|Inspects Status| HealthCheckStatus["HealthCheckStatus"]
  get_health_check_handler -->|If Unhealthy| Pager["Pager::enqueue_page()"]

  classDef default font-family:monospace;
```
*Figure 2: Natural language to code mapping for operational state and health check request flows.*

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/app_state/get_app_state_handler.rs:116-176` [crates/service/web/storyteller_web/src/http_server/endpoints/app_state/get_app_state_handler.rs:116-176]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/service/health_check_handler.rs:62-129` [crates/service/web/storyteller_web/src/http_server/endpoints/service/health_check_handler.rs:62-129]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/service/status_alert_handler.rs:69-101` [crates/service/web/storyteller_web/src/http_server/endpoints/service/status_alert_handler.rs:69-101]()

---

# Page: Routing, Middleware & CORS

# Routing, Middleware & CORS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_clients/artcraft/artcraft_api_defs/src/generate/cost_estimate/estimate_splat_cost.rs](crates/api_clients/artcraft/artcraft_api_defs/src/generate/cost_estimate/estimate_splat_cost.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/generate/cost_estimate/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/generate/cost_estimate/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/generate/image/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/generate/image/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/generate/image/multi_function/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/generate/image/multi_function/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/generate/image/multi_function/nano_banana_pro_multi_function_image_gen.rs](crates/api_clients/artcraft/artcraft_api_defs/src/generate/image/multi_function/nano_banana_pro_multi_function_image_gen.rs)
- [crates/api_clients/artcraft/artcraft_client/src/endpoints/generate/cost_estimate/mod.rs](crates/api_clients/artcraft/artcraft_client/src/endpoints/generate/cost_estimate/mod.rs)
- [crates/api_clients/artcraft/artcraft_client/src/endpoints/generate/cost_estimate/splat/estimate_splat_cost.rs](crates/api_clients/artcraft/artcraft_client/src/endpoints/generate/cost_estimate/splat/estimate_splat_cost.rs)
- [crates/api_clients/artcraft/artcraft_client/src/endpoints/generate/cost_estimate/splat/mod.rs](crates/api_clients/artcraft/artcraft_client/src/endpoints/generate/cost_estimate/splat/mod.rs)
- [crates/lib/actix_cors_configs/src/allowlist_regression_tests.rs](crates/lib/actix_cors_configs/src/allowlist_regression_tests.rs)
- [crates/lib/actix_cors_configs/src/configs/artcraft_2d.rs](crates/lib/actix_cors_configs/src/configs/artcraft_2d.rs)
- [crates/lib/actix_cors_configs/src/configs/artcraft_3d.rs](crates/lib/actix_cors_configs/src/configs/artcraft_3d.rs)
- [crates/lib/actix_cors_configs/src/configs/artcraft_admin_dashboard.rs](crates/lib/actix_cors_configs/src/configs/artcraft_admin_dashboard.rs)
- [crates/lib/actix_cors_configs/src/configs/artcraft_desktop.rs](crates/lib/actix_cors_configs/src/configs/artcraft_desktop.rs)
- [crates/lib/actix_cors_configs/src/configs/artcraft_webapp.rs](crates/lib/actix_cors_configs/src/configs/artcraft_webapp.rs)
- [crates/lib/actix_cors_configs/src/configs/artcraft_website.rs](crates/lib/actix_cors_configs/src/configs/artcraft_website.rs)
- [crates/lib/actix_cors_configs/src/configs/development_only.rs](crates/lib/actix_cors_configs/src/configs/development_only.rs)
- [crates/lib/actix_cors_configs/src/configs/fakeyou.rs](crates/lib/actix_cors_configs/src/configs/fakeyou.rs)
- [crates/lib/actix_cors_configs/src/configs/legacy.rs](crates/lib/actix_cors_configs/src/configs/legacy.rs)
- [crates/lib/actix_cors_configs/src/configs/mod.rs](crates/lib/actix_cors_configs/src/configs/mod.rs)
- [crates/lib/actix_cors_configs/src/configs/realseedance.rs](crates/lib/actix_cors_configs/src/configs/realseedance.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller.rs](crates/lib/actix_cors_configs/src/configs/storyteller.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller_board.rs](crates/lib/actix_cors_configs/src/configs/storyteller_board.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller_render.rs](crates/lib/actix_cors_configs/src/configs/storyteller_render.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs](crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs)
- [crates/lib/actix_cors_configs/src/configs/tauri.rs](crates/lib/actix_cors_configs/src/configs/tauri.rs)
- [crates/lib/actix_cors_configs/src/cors.rs](crates/lib/actix_cors_configs/src/cors.rs)
- [crates/lib/actix_cors_configs/src/deployed_desktop_client_origin_tests.rs](crates/lib/actix_cors_configs/src/deployed_desktop_client_origin_tests.rs)
- [crates/lib/actix_cors_configs/src/lib.rs](crates/lib/actix_cors_configs/src/lib.rs)
- [crates/lib/actix_cors_configs/src/testing.rs](crates/lib/actix_cors_configs/src/testing.rs)
- [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter.rs](crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter.rs)
- [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter_middleware.rs](crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter_middleware.rs)
- [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_set.rs](crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_set.rs)
- [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/load_cidr_ban_set_from_file.rs](crates/lib/actix_helpers/src/middleware/banned_cidr_filter/load_cidr_ban_set_from_file.rs)
- [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/mod.rs](crates/lib/actix_helpers/src/middleware/banned_cidr_filter/mod.rs)
- [crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter.rs](crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter.rs)
- [crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter_middleware.rs](crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter_middleware.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter_middleware.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter_middleware.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/disabled_endpoints.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/disabled_endpoints.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/exact_match_disabled_endpoints.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/exact_match_disabled_endpoints.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/mod.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/mod.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/prefix_disabled_endpoints.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/prefix_disabled_endpoints.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/mod.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/mod.rs)
- [crates/lib/actix_helpers/src/middleware/mod.rs](crates/lib/actix_helpers/src/middleware/mod.rs)
- [crates/lib/domains/src/fakeyou.rs](crates/lib/domains/src/fakeyou.rs)
- [crates/lib/domains/src/lib.rs](crates/lib/domains/src/lib.rs)
- [crates/lib/domains/src/storyteller.rs](crates/lib/domains/src/storyteller.rs)
- [crates/schema/public/enums/src/common/generation/common_resolution.rs](crates/schema/public/enums/src/common/generation/common_resolution.rs)
- [crates/schema/public/enums/src/common/generation/common_splat_model.rs](crates/schema/public/enums/src/common/generation/common_splat_model.rs)
- [crates/schema/public/enums/src/common/generation/mod.rs](crates/schema/public/enums/src/common/generation/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/middleware/mod.rs](crates/service/web/storyteller_web/src/http_server/middleware/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs](crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/generate_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/generate_routes.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/bucket_urls/bucket_url_from_str_path.rs](crates/service/web/storyteller_web/src/http_server/web_utils/bucket_urls/bucket_url_from_str_path.rs)

</details>



## Purpose and Scope
This page documents the routing architecture, middleware stack, and Cross-Origin Resource Sharing (CORS) configurations for the `storyteller-web` HTTP service within the `artcraft-services` monorepo. It details how incoming HTTP requests are routed through modular endpoint registrations, filtered by security and operational middleware (such as pushback, banned IP/CIDR, and disabled endpoints), and authorized via fine-grained CORS registries supporting multi-product web frontends and desktop clients.

Sources:
- `crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs:13-31` ()
- `crates/lib/actix_cors_configs/src/cors.rs:22-34` ()

---

## 1. Routing Architecture & Endpoint Registries

The `storyteller-web` routing subsystem organizes HTTP endpoints into discrete operational groups using Actix-web's service configuration pattern. The top-level entry point `add_routes` delegates request handling to legacy routers, core product application routes, and infrastructure/health check service routes [crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs:13-31]().

```mermaid
graph TD
    subgraph "Routing Entrypoint"
        Incoming["Incoming Request"] --> AR[add_routes]
    end
    
    subgraph "Route Families"
        AR --> ALR[add_legacy_routes]
        AR --> AAR[add_application_routes]
        AR --> ASR[add_service_routes]
    end
    
    subgraph "Application Domains"
        AAR --> MOD[add_moderator_routes]
        AAR --> GEN[add_generate_routes]
        AAR --> OMNI[add_omni_api_routes]
        AAR --> MED[add_media_file_routes]
        AAR --> USR[add_user_routes]
    end

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: High-level routing delegation flow from `add_routes` down to specific module routers.*

Sources:
- `crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs:13-31` ()
- `crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs:38-99` ()

### Application Route Subsystems
The core surface area is registered via `add_application_routes`, which mounts feature-specific routers onto the Actix `App` instance [crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs:38-99](). Major endpoint domains include:
- **Generation & AI**: `/v1/generate/...` (`add_generate_routes`), `/v1/omni_gen/...` (`add_omni_gen_routes`), and API-key authenticated generation endpoints `/v1/omni_api/...` (`add_omni_api_routes`) [crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs:53-55]().
- **Media & Organization**: `/v1/media_files/...`, `/v1/folders/...`, and `/v1/tags/...` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs:64-66]().
- **User & Account Management**: `/create_account`, `/session`, `/login`, `/logout` managed by `add_user_routes` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs:86]().
- **Billing & Subscriptions**: `/v1/wallets/...`, `/v1/credits/...`, `/v1/stripe_artcraft/...`, and `/v1/subscriptions/...` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs:89-92]().

Sources:
- `crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs:38-99` ()

---

## 2. Middleware Pipeline & Request Filtering

Requests passing into `storyteller-web` traverse a strict middleware stack designed for observability, rate control, and edge security. 

### Trace IDs & Metrics
Every incoming request is injected with a distributed trace identifier (`trace id`) to correlate logs across asynchronous background tasks and microservice hops. Concurrently, metrics collectors record response latencies, status code distributions, and endpoint-level throughput.

### Pushback & Rate Limiting
To mitigate Denial-of-Service (DoS) vectors and resource exhaustion during peak generation loads, the `PushbackFilter` middleware inspects request headers and client identifiers against rate-limiting criteria, returning HTTP 429 (Too Many Requests) when downstream capacity is saturated [crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs:51-61](). The `PushbackError` type is used to represent this specific error [crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs:25-49](). Health check endpoints (`/` and `/_status`) and requests from Google HTTP Load Balancers or Kubernetes probes are explicitly bypassed to prevent service disruption [crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs:103-118]().

```mermaid
graph TD
    A[Incoming Request] --> B{PushbackFilterMiddleware};
    B -- "Bypass conditions met?" --> C{Service.call(req)};
    B -- "Bypass conditions NOT met?" --> D[Log Dropped Request];
    D --> E[Return 429 Too Many Requests];

    subgraph "Bypass Conditions"
        BC1["global_429_pushback_filter_enabled is false"]
        BC2["Request path is '/' or '/_status'"]
        BC3["User-Agent is 'GoogleHC' (Google Load Balancer)"]
        BC4["User-Agent is 'kube-probe' (K8s Health Check)"]
        BC5["'bypass-pushback-filter' header is present"]
    end

    B -- "Check Feature Flag" --> BC1;
    B -- "Check Path" --> BC2;
    B -- "Check User-Agent" --> BC3;
    B -- "Check User-Agent" --> BC4;
    B -- "Check Custom Header" --> BC5;

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#fcc,stroke:#333,stroke-width:2px
    style E fill:#fcc,stroke:#333,stroke-width:2px
```
*Figure 2: Pushback Filter Middleware Logic.*

Sources:
- `crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs:51-61` ()
- `crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs:25-49` ()
- `crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs:103-118` ()

### Banned IP/CIDR & Disabled Endpoints
- **Banned IP/CIDR Filters**: The `BannedCidrFilterMiddleware` and `BannedIpFilterMiddleware` evaluate client peer addresses against blocklists, instantly rejecting connections from malicious or abused netblocks [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter_middleware.rs]() and [crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter_middleware.rs]().
- **Disabled Endpoints**: The `DisabledEndpointFilterMiddleware` allows administrators or automated flags to dynamically disable specific routes or feature families without requiring full service redeployments [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter_middleware.rs](). This is configured via `DisabledEndpointFilter` [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter.rs]().

Sources:
- `crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs:1-1` ()
- `crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter_middleware.rs` ()
- `crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter_middleware.rs` ()
- `crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter_middleware.rs` ()
- `crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter.rs` ()

---

## 3. CORS Configuration Registries & Domain Lists

Cross-Origin Resource Sharing (CORS) is managed centrally by the `actix_cors_configs` library crate, providing isolated registries for FakeYou, Storyteller, Artcraft web/desktop apps, Tauri clients, and legacy services [crates/lib/actix_cors_configs/src/cors.rs:22-90](). The `build_cors_config` function is the primary entry point for constructing the CORS policy based on the `ServerEnvironment` [crates/lib/actix_cors_configs/src/cors.rs:22-27]().

```mermaid
graph TD
    subgraph "CORS Configuration Flow"
        A[ServerEnvironment] --> B{build_cors_config};
        B --> C{do_build_cors_config(is_production)};

        subgraph "CORS Registries (crates/lib/actix_cors_configs/src/configs/)"
            C --> AF[add_fakeyou];
            C --> AST[add_storyteller];
            C --> ATA[add_tauri];
            C --> A2D[add_artcraft_2d];
            C --> A3D[add_artcraft_3d];
            C --> AWEB[add_artcraft_webapp];
            C --> AWEBSITE[add_artcraft_website];
            C --> AADMIN[add_artcraft_admin_dashboard];
            C --> AREAL[add_realseedance];
            C --> ALEGACY[add_legacy_trumped];
            C --> ADEV[add_development_only];
        end

        C --> D[Cors.block_on_origin_mismatch(true)];
        D --> E[Cors.allowed_methods(...)];
        E --> F[Cors.supports_credentials()];
        F --> G[Cors.allowed_headers(...)];
        G --> H[Cors.max_age(3600)];
        H --> I[Final Cors Policy];
    end

    classDef default stroke:#333,fill:#fff;
```
*Figure 3: CORS configuration assembly pipeline mapping environment parameters to allowed origin rules.*

The `configs` module [crates/lib/actix_cors_configs/src/configs/mod.rs:1-15]() contains individual modules for each product or environment, such as `artcraft_2d`, `artcraft_3d`, `artcraft_webapp`, `artcraft_website`, `tauri`, `storyteller`, `fakeyou`, and `development_only`. Each of these modules defines specific allowed origins.

Sources:
- `crates/lib/actix_cors_configs/src/cors.rs:22-90` ()
- `crates/lib/actix_cors_configs/src/configs/mod.rs:1-16` ()

### Key CORS Behaviors & Security Posture
- **Strict Origin Mismatch Handling**: The configuration explicitly sets `.block_on_origin_mismatch(true)` [crates/lib/actix_cors_configs/src/cors.rs:77](). This forces a strict server-side rejection (HTTP 400) for unlisted origins, maintaining a strong security posture.
- **Client Credentials & Headers**: Supports authenticated requests (`.supports_credentials()`) [crates/lib/actix_cors_configs/src/cors.rs:79]() and permits custom headers such as `session`, `x-requested-with` (Tabulator Ajax), and `x-artcraft-version` [crates/lib/actix_cors_configs/src/cors.rs:85-87]().
- **Tauri & Desktop Integration**: Desktop builds utilize custom URI schemes and localhost bindings. For instance, `add_tauri` registers both `http://tauri.localhost` (Windows) and `tauri://localhost` (macOS) [crates/lib/actix_cors_configs/src/configs/tauri.rs:3-11]().
- **Netlify Preview and Branch Deploys**: Frontend apps deployed on Netlify (e.g., `storyteller-3d.netlify.app`, `artcraft-website.netlify.app`) utilize dynamic origin validation functions (`netlify_branch_domain_matches`) to seamlessly authorize branch previews and pull request builds [crates/lib/actix_cors_configs/src/configs/artcraft_3d.rs:12-14](), [crates/lib/actix_cors_configs/src/configs/artcraft_website.rs:21-23]().
- **Localhost Development**: Various `localhost` ports are allowed for development purposes, such as `http://localhost:5173` for `storyteller_studio` [crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs:22]() and `http://localhost:4200` for `artcraft_website` [crates/lib/actix_cors_configs/src/configs/artcraft_website.rs:17]().

Sources:
- `crates/lib/actix_cors_configs/src/cors.rs:22-90` ()
- `crates/lib/actix_cors_configs/src/configs/tauri.rs:3-11` ()
- `crates/lib/actix_cors_configs/src/configs/artcraft_3d.rs:6-22` ()
- `crates/lib/actix_cors_configs/src/configs/artcraft_website.rs:8-24` ()
- `crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs:22` ()
- `crates/lib/actix_cors_configs/src/configs/artcraft_website.rs:17` ()

---

# Page: API Documentation (OpenAPI/utoipa)

# API Documentation (OpenAPI/utoipa)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish-cpu.yml](.github/workflows/docker-publish-cpu.yml)
- [.github/workflows_inactive/ci.yml](.github/workflows_inactive/ci.yml)
- [.sqlx/query-c2ee41eb6bc1a6a551411998155423142411010f298f0815eacc7d9c3138bdd8.json](.sqlx/query-c2ee41eb6bc1a6a551411998155423142411010f298f0815eacc7d9c3138bdd8.json)
- [build/service_cpu.Dockerfile](build/service_cpu.Dockerfile)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/list.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/list.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/user_spend_events/list_top_spenders_for_window.rs](crates/schema/database/mysql_queries/src/queries/user_spend_events/list_top_spenders_for_window.rs)
- [crates/schema/database/mysql_queries/src/queries/user_spend_events/mod.rs](crates/schema/database/mysql_queries/src/queries/user_spend_events/mod.rs)
- [crates/service/job/deprecated/inference_job/config/inference-job.development.env](crates/service/job/deprecated/inference_job/config/inference-job.development.env)
- [crates/service/job/user_spend_analytics_job/src/job/backfill_user_summaries.rs](crates/service/job/user_spend_analytics_job/src/job/backfill_user_summaries.rs)
- [crates/service/web/storyteller_web/src/docs/api_doc.rs](crates/service/web/storyteller_web/src/docs/api_doc.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs)
- [frontend/api_docs.html](frontend/api_docs.html)
- [frontend/apps/artcraft-dashboard/public/artcraft-icon.svg](frontend/apps/artcraft-dashboard/public/artcraft-icon.svg)
- [frontend/apps/artcraft-dashboard/src/App.tsx](frontend/apps/artcraft-dashboard/src/App.tsx)
- [frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts](frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts)
- [frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx](frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx)
- [frontend/apps/artcraft-dashboard/src/components/app-sidebar.tsx](frontend/apps/artcraft-dashboard/src/components/app-sidebar.tsx)
- [frontend/apps/artcraft-dashboard/src/components/nav-main.tsx](frontend/apps/artcraft-dashboard/src/components/nav-main.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx](frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx](frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx](frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx](frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx](frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx)
- [frontend/apps/artcraft-desktop-website/script/netlify_build.sh](frontend/apps/artcraft-desktop-website/script/netlify_build.sh)
- [frontend/apps/video-info-website/_redirects](frontend/apps/video-info-website/_redirects)
- [frontend/apps/video-info-website/netlify.toml](frontend/apps/video-info-website/netlify.toml)
- [frontend/apps/video-info-website/script/netlify_build.sh](frontend/apps/video-info-website/script/netlify_build.sh)
- [frontend/clean_modules.sh](frontend/clean_modules.sh)
- [script/database/copy_user_account.py](script/database/copy_user_account.py)

</details>



The purpose of this page is to document the API generation, registry infrastructure, and publishing pipeline for the `storyteller-web` Actix-web service within the `artcraft-services` monorepo. It details how compile-time OpenAPI specifications are structured via `utoipa`, served using dedicated binaries (`docs` and `docs-cli`), and published for developers and clients.

Sources: `[crates/service/web/storyteller_web/Cargo.toml:15-26](), [crates/service/web/storyteller_web/src/docs/api_doc.rs:1-3]()`

---

## 1. The `api_doc.rs` Registry Architecture

The central OpenAPI specification registry is implemented in `crates/service/web/storyteller_web/src/docs/api_doc.rs`. Rather than relying on runtime annotation parsing or hand-written YAML/JSON configuration, `storyteller-web` leverages the `utoipa` crate to introspect Rust types and handler paths at compile time.

The `ApiDoc` derive macro consolidates all public data structures, request filters, common responses, and HTTP handler paths into a single OpenAPI struct. The file imports paths and models spanning core states, user settings, moderation, media files, inference jobs, and workflows (`[crates/service/web/storyteller_web/src/docs/api_doc.rs:1-81]()`).

### Registry Component Map (Code Entity Space)

```mermaid
flowchart TD
    ApiDoc["ApiDoc (utoipa::OpenApi)"] --> CommonReq["Common Requests\nAutoProductCategory\nMediaFileTokenPathInfo"]
    ApiDoc --> CommonRes["Common Responses\nPaginationCursors\nPaginationPage\nSimpleResponse"]
    ApiDoc --> MediaHandlers["Media File Handlers\nupload_image_media_file_handler\nget_media_file_handler\nlist_media_files_handler"]
    ApiDoc --> JobHandlers["Inference Job Handlers\nget_inference_job_status_handler\nterminate_inference_job_handler"]
    ApiDoc --> ModHandlers["Moderation & Admin Handlers\nmoderator_user_lookup_handler\nadd_ip_ban_handler"]

    subgraph CodeSpace["Code Entities in api_doc.rs"]
        ApiDoc
        CommonReq
        CommonRes
        MediaHandlers
        JobHandlers
        ModHandlers
    end
```

Sources: `[crates/service/web/storyteller_web/src/docs/api_doc.rs:1-81]()`

---

## 2. Docs Server & CLI Binaries

To facilitate local development and CI generation of the API specification, `storyteller-web` defines separate binaries in its `Cargo.toml`: `docs` and `docs-cli` (`[crates/service/web/storyteller_web/Cargo.toml:19-25]()`).

### The Documentation Server (`docs`)

The `docs` binary starts a lightweight Actix-web server dedicated solely to hosting the Swagger UI interface and the raw OpenAPI JSON specification (`[crates/service/web/storyteller_web/src/api_doc_server.rs:41-57]()`). It binds to `localhost:8989` by default.

### Documentation Data Flow (Code Entity Space)

```mermaid
flowchart LR
    ApiDocStruct["ApiDoc::openapi()"] --> SwaggerUiService["SwaggerUi::new(\"/{_:.*}\")"]
    SwaggerUiService --> HttpServerBind["HttpServer::new(...)\n.bind(\"localhost:8989\")"]
    HttpServerBind --> BrowserClient["Developer Browser\nhttp://localhost:8989"]
    ApiDocStruct --> JsonEndpoint["GET /api-docs/openapi.json"]

    subgraph ServiceSpace["api_doc_server.rs"]
        ApiDocStruct
        SwaggerUiService
        HttpServerBind
        JsonEndpoint
    end
```

Sources: `[crates/service/web/storyteller_web/Cargo.toml:19-25](), [crates/service/web/storyteller_web/src/api_doc_server.rs:41-57]()`

---

## 3. Publishing & Frontend Integration

API documentation artifacts are integrated into frontend distribution and static publishing pipelines. The repository includes pre-rendered HTML interfaces and deployment scripts:

* `frontend/api_docs.html`: A static distribution page containing embedded Swagger or Scalar UI bindings (`[frontend/api_docs.html]()`).
* Publishing scripts bundle and distribute documentation endpoints for downstream client generation and developer inspection.

Sources: `[frontend/api_docs.html]()`

---

## 4. API Conventions & Schema Mapping

When designing or registering endpoints in `storyteller-web`, developers must adhere to specific structural conventions enforced by `utoipa` and shared across `artcraft_api_defs`:

1. **Pagination Cursors:** List endpoints return paginated responses wrapped with `PaginationPage` and metadata from `PaginationCursors` (`[crates/service/web/storyteller_web/src/docs/api_doc.rs:11-12]()`).
2. **Error Handling:** Standardized failure payloads use `SimpleResponse` or specialized domain error enums like `MediaFileUploadError` (`[crates/service/web/storyteller_web/src/docs/api_doc.rs:14](), [crates/service/web/storyteller_web/src/docs/api_doc.rs:67]()`).
3. **Strongly-Typed Tokens:** Path and query parameters utilize wrapper types such as `MediaFileTokenPathInfo` rather than raw strings to ensure robust type translation in generated OpenAPI specifications (`[crates/service/web/storyteller_web/src/docs/api_doc.rs:4]()`).

Sources: `[crates/service/web/storyteller_web/src/docs/api_doc.rs:4-14](), [crates/service/web/storyteller_web/src/docs/api_doc.rs:67]()`

---

# Page: Auth, Users & Sessions

# Auth, Users & Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sqlx/query-ff9690b62bcc93212ecf9698d9ae1d12e6284fd4a8259986f6967bf5c29462f1.json](.sqlx/query-ff9690b62bcc93212ecf9698d9ae1d12e6284fd4a8259986f6967bf5c29462f1.json)
- [_database/sql/migrations/2026-04-03-175727-0000_alter_users_add_maybe_landing_url/down.sql](_database/sql/migrations/2026-04-03-175727-0000_alter_users_add_maybe_landing_url/down.sql)
- [_database/sql/migrations/2026-04-03-175727-0000_alter_users_add_maybe_landing_url/up.sql](_database/sql/migrations/2026-04-03-175727-0000_alter_users_add_maybe_landing_url/up.sql)
- [_database/sql/migrations_squashed/user_tables/users.sql](_database/sql/migrations_squashed/user_tables/users.sql)
- [_database/sql/user_login_challenges.md](_database/sql/user_login_challenges.md)
- [crates/api_clients/artcraft/artcraft_api_defs/src/stripe_artcraft/create_create_new_user_account_and_subscription_checkout.rs](crates/api_clients/artcraft/artcraft_api_defs/src/stripe_artcraft/create_create_new_user_account_and_subscription_checkout.rs)
- [crates/api_clients/artcraft/artcraft_api_keys/Cargo.toml](crates/api_clients/artcraft/artcraft_api_keys/Cargo.toml)
- [crates/api_clients/artcraft/artcraft_api_keys/src/lib.rs](crates/api_clients/artcraft/artcraft_api_keys/src/lib.rs)
- [crates/api_clients/artcraft/artcraft_api_keys/src/parse_from_header_value.rs](crates/api_clients/artcraft/artcraft_api_keys/src/parse_from_header_value.rs)
- [crates/cli/devenv/dev-database-seed/src/seeding/users.rs](crates/cli/devenv/dev-database-seed/src/seeding/users.rs)
- [crates/lib/actix_artcraft/src/requests/get_request_signup_source_enum.rs](crates/lib/actix_artcraft/src/requests/get_request_signup_source_enum.rs)
- [crates/lib/actix_artcraft/src/requests/mod.rs](crates/lib/actix_artcraft/src/requests/mod.rs)
- [crates/schema/database/mysql_queries/Cargo.toml](crates/schema/database/mysql_queries/Cargo.toml)
- [crates/schema/database/mysql_queries/src/queries/api_keys/insert_api_key.rs](crates/schema/database/mysql_queries/src/queries/api_keys/insert_api_key.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_email_and_password.rs](crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_email_and_password.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_google_sso.rs](crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_google_sso.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_stripe_checkout.rs](crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_stripe_checkout.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_generic.rs](crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_generic.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_sessions/mod.rs](crates/schema/database/mysql_queries/src/queries/users/user_sessions/mod.rs)
- [crates/schema/database/mysql_testing/src/fixtures/login_challenges.rs](crates/schema/database/mysql_testing/src/fixtures/login_challenges.rs)
- [crates/schema/public/enums/src/by_table/users/user_feature_flag.rs](crates/schema/public/enums/src/by_table/users/user_feature_flag.rs)
- [crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/stripe_artcraft_create_subscription_checkout_with_user_signup_handler.rs](crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/stripe_artcraft_create_subscription_checkout_with_user_signup_handler.rs)
- [crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/user_creation_case.rs](crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/user_creation_case.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/minimax_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/minimax_video_models.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/endpoint_integration_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/endpoint_integration_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/handlers.rs](crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/handlers.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs](crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/models/video/omni_gen_video_models_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/models/video/omni_gen_video_models_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_referral_codes/create_referral_code_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_referral_codes/create_referral_code_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/create_account_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/create_account_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/check_claims.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/check_claims.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/google_sso_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/google_sso_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_existing_sso_account.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_existing_sso_account.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account_for_existing_user.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account_for_existing_user.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account_for_new_user.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account_for_new_user.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/login_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/login_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/mod.rs](crates/service/web/storyteller_web/src/http_server/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/requests/mod.rs](crates/service/web/storyteller_web/src/http_server/requests/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/user_lookup/user_session/session_utils/lookup/user_session_feature_flags.rs](crates/service/web/storyteller_web/src/http_server/user_lookup/user_session/session_utils/lookup/user_session_feature_flags.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/get_authorization_header_api_key.rs](crates/service/web/storyteller_web/src/http_server/web_utils/get_authorization_header_api_key.rs)
- [crates/service/web/storyteller_web/src/util/enroll_in_studio.rs](crates/service/web/storyteller_web/src/util/enroll_in_studio.rs)
- [crates/service/web/storyteller_web/src/util/generate_api_key.rs](crates/service/web/storyteller_web/src/util/generate_api_key.rs)
- [frontend/apps/artcraft-webapp/src/pages/login/desktop-login.spec.tsx](frontend/apps/artcraft-webapp/src/pages/login/desktop-login.spec.tsx)
- [frontend/apps/artcraft-webapp/src/pages/login/login-bridge-continuation.spec.tsx](frontend/apps/artcraft-webapp/src/pages/login/login-bridge-continuation.spec.tsx)
- [frontend/libs/login/src/lib/desktop-login-approval.tsx](frontend/libs/login/src/lib/desktop-login-approval.tsx)

</details>



## Overview & Scope
The Auth, Users & Sessions subsystem manages user onboarding, authentication mechanisms (credentials, Google SSO, and the desktop login bridge), API keys, feature flag gating, and session lifecycle provenance within the `storyteller-web` Actix-web backend. 

Sources: [crates/service/web/storyteller_web/src/http_server/endpoints/users/create_account_handler.rs:147-173](), [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/google_sso_handler.rs:118-139]()

---

## Account Creation & Password Authentication
New accounts created via email and password are processed through `create_account_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/users/create_account_handler.rs:147-173](). The payload includes usernames, password confirmations, email addresses, and optional attribution metadata such as landing and referral URLs [crates/service/web/storyteller_web/src/http_server/endpoints/users/create_account_handler.rs:35-61]().

Validation routines ensure usernames are free of slurs [crates/service/web/storyteller_web/src/http_server/endpoints/users/create_account_handler.rs:165-167]() and adhere to reserved keyword lists. Passwords are validated and hashed using bcrypt (`bcrypt_hash_password`) before persistence via MySQL queries [crates/service/web/storyteller_web/src/http_server/endpoints/users/create_account_handler.rs:29]().

### Account Creation Data Flow

```mermaid
graph TD
    Client["Client POST /v1/create_account"] --> Handler["create_account_handler"]
    Handler --> Validate["validate_username / validate_passwords"]
    Validate --> Hash["bcrypt_hash_password"]
    Hash --> DB["create_account_from_email_and_password"]
    DB --> Session["create_user_session_with_executor"]
    Session --> Response["CreateAccountSuccessResponse (signed_session)"]

    sub:Client["CreateAccountRequest"]
    sub:Handler["create_account_handler.rs"]
    sub:DB["mysql_queries"]
```
*Figure 1: Account creation flow from payload receipt to session minting.*

Sources: [crates/service/web/storyteller_web/src/http_server/endpoints/users/create_account_handler.rs:35-173]()

---

## Google SSO Integration
Google Single Sign-On handles both registration and authentication through `google_sso_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/google_sso_handler.rs:118-139](). 

Incoming JSON payloads carry a `google_credential` JWT, which is verified against Google's public signing certificates (`GoogleSignInCert`) [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/google_sso_handler.rs:137-140](). The subsystem checks claims, resolves canonical email formats, and routes the transaction:
1. **Existing SSO Record**: Logs in directly.
2. **Missing SSO Record, Existing Email**: Links the new Google subject ID to the existing user record [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account.rs:33-78]().
3. **Completely New Account**: Generates a random username [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account_for_new_user.rs:54-56](), inserts a new user record [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account_for_new_user.rs:61](), enrolls them in studio defaults, and creates a Google sign-in mapping [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account_for_new_user.rs:112]().

Sources: [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/google_sso_handler.rs:76-166](), [crates/service/web/storyteller_web/src/http_server/endpoints/users/google_sso/handle_new_sso_account.rs:14-78]()

---

## Login Challenges & Desktop Login Bridge
The desktop login bridge allows desktop apps or secondary devices to securely authenticate by prompting a logged-in browser session. Inspired by RFC 8628 (OAuth Device Authorization), it relies on short-lived **login challenges** [_database/sql/user_login_challenges.md:13-14]().

### Security Credentials and Tokens
Three independent 32-byte cryptographically secure pseudorandom number generator (CSPRNG) values are generated per challenge, stored as SHA-256 digests in `BINARY(32)` columns:
* **Approval Token**: Sent to the desktop/browser link for authenticated review and consent [_database/sql/user_login_challenges.md:57]()
* **Device Token**: Retained solely by the initiating desktop app for polling status [_database/sql/user_login_challenges.md:58]()
* **Confirmation Code**: An 8-character string drawn from `BCDFGHJKLMNPQRSTVWXZ` (e.g., displayed as `WDJB-MJHT`) for visual verification [_database/sql/user_login_challenges.md:59-61]()

### Challenge State Machine

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> approved: "authenticated approval"
    pending --> failed: "user_declined"
    pending --> failed: "expired"
    approved --> failed: "expired before redemption"
    approved --> redeemed: "atomically mint one session"
    redeemed --> [*]
    failed --> [*]
```
*Figure 2: Lifecycle states for user login challenges.*

Sources: [_database/sql/user_login_challenges.md:46-116](), [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs:31-91]()

---

## API Keys
Programmatic access is mediated by API keys generated via `create_api_key_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs:35-93](). 

Authenticated users submit a name and optional description. The backend enforces length constraints (max 255 chars for names, 512 for descriptions) [crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs:17-18](), generates a secure secret via `generate_api_key()` [crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs:71](), and persists a record linked to the owner's `user_token` [crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs:73-79](). The full secret value is returned **strictly once** in the response body [crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs:20-22]() and cannot be queried again.

Sources: [crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs:1-93]()

---

## Feature Flags & Permissions
User capabilities are governed by comma-separated sets of feature flags stored in the `users` table and parsed into `UserSessionFeatureFlags` [crates/schema/public/enums/src/by_table/users/user_feature_flag.rs:11-17](), [crates/service/web/storyteller_web/src/http_server/user_lookup/user_session/session_utils/lookup/user_session_feature_flags.rs:25-38]().

Key feature flags include:
* `ExploreMedia`: Grants media-listing access [crates/schema/public/enums/src/by_table/users/user_feature_flag.rs:18-20]()
* `Studio`: Grants access to Storyteller Studio workflows [crates/schema/public/enums/src/by_table/users/user_feature_flag.rs:23-24]()
* `Upload3d`: Controls 3D model upload authorization [crates/schema/public/enums/src/by_table/users/user_feature_flag.rs:26-28]()
* `Minimax` / `MinimaxPriority`: Gates access to Minimax video generation models [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/models/video/omni_gen_video_models_handler.rs:16-21]()

`UserSessionFeatureFlags` maintains an internal `BTreeSet<UserFeatureFlag>` order to prevent unnecessary React component re-renders when flags are serialized or updated [crates/service/web/storyteller_web/src/http_server/user_lookup/user_session/session_utils/lookup/user_session_feature_flags.rs:7-10]().

Sources: [crates/schema/public/enums/src/by_table/users/user_feature_flag.rs:11-123](), [crates/service/web/storyteller_web/src/http_server/user_lookup/user_session/session_utils/lookup/user_session_feature_flags.rs:5-116](), [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/models/video/omni_gen_video_models_handler.rs:16-87]()

---

# Page: Media Files API

# Media Files API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sqlx/query-3ce0af2b4111883eeba5621cd1f5b6bbae8de275b5e738550b56db2b630ce8d3.json](.sqlx/query-3ce0af2b4111883eeba5621cd1f5b6bbae8de275b5e738550b56db2b630ce8d3.json)
- [crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/legacy_media_file_cover_image_details.rs](crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/legacy_media_file_cover_image_details.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/media_file_origin_details.rs](crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/media_file_origin_details.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/pagination_cursors.rs](crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/pagination_cursors.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/simple_entity_stats.rs](crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/simple_entity_stats.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/folders/common.rs](crates/api_clients/artcraft/artcraft_api_defs/src/folders/common.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/job/list_media_files_by_job.rs](crates/api_clients/artcraft/artcraft_api_defs/src/media_file/job/list_media_files_by_job.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/job/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/media_file/job/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/list_media_files_for_user_v2.rs](crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/list_media_files_for_user_v2.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/user_media_file_list_item.rs](crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/user_media_file_list_item.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list_session_project_media_files.rs](crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list_session_project_media_files.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/media_file/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/folders/media_files/list_folder_media_files.rs](crates/schema/database/mysql_queries/src/queries/folders/media_files/list_folder_media_files.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/job/list_media_files_by_source_job.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/job/list_media_files_by_source_job.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/job/mod.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/job/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/get/mod.rs](crates/schema/database/mysql_queries/src/queries/media_files/get/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/list/list_session_project_media_files.rs](crates/schema/database/mysql_queries/src/queries/media_files/list/list_session_project_media_files.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/list/mod.rs](crates/schema/database/mysql_queries/src/queries/media_files/list/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/mod.rs](crates/service/web/storyteller_web/src/http_server/common_responses/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/featured_items/create_featured_item_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/featured_items/create_featured_item_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/featured_items/delete_featured_item_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/featured_items/delete_featured_item_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/featured_items/get_is_featured_item_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/featured_items/get_is_featured_item_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/folders/folder/folder_info_conversion.rs](crates/service/web/storyteller_web/src/http_server/endpoints/folders/folder/folder_info_conversion.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/folders/folder/list_folders_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/folders/folder/list_folders_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/folders/media_files/list_folder_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/folders/media_files/list_folder_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/folders/subfolder/list_subfolders_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/folders/subfolder/list_subfolders_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/delete/delete_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/delete/delete_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/change_media_file_visibility_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/change_media_file_visibility_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/rename_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/rename_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/set_media_file_cover_image_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/set_media_file_cover_image_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/update_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/update_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/get/batch_get_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/get/batch_get_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/get/get_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/get/get_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/job/list_media_files_by_job_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/job/list_media_files_by_job_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/job/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/job/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_featured_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_featured_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_by_batch_token_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_by_batch_token_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_v2_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_v2_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_pinned_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_pinned_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/user_media_file_response.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/user_media_file_response.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/search/search_featured_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/search/search_featured_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/search/search_session_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/search/search_session_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/staff_audit_logs/moderator_list_staff_audit_logs_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/staff_audit_logs/moderator_list_staff_audit_logs_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_emails/moderator_list_email_address_changes_for_user_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_emails/moderator_list_email_address_changes_for_user_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_referrals/moderator_list_global_user_referrals_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_referrals/moderator_list_global_user_referrals_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_referrals/moderator_list_user_referrals_for_user_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_referrals/moderator_list_user_referrals_for_user_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_sessions/moderator_list_user_session_impersonation_requests_for_user_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_sessions/moderator_list_user_session_impersonation_requests_for_user_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_sessions/moderator_list_user_session_impersonation_requests_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_sessions/moderator_list_user_session_impersonation_requests_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tags/list_media_files_with_tag_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tags/list_media_files_with_tag_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tags/list_tagged_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tags/list_tagged_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tags/list_tags_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tags/list_tags_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tags/list_untagged_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tags/list_untagged_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/batch_get_user_bookmarks_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/batch_get_user_bookmarks_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/create_user_bookmark_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/create_user_bookmark_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/delete_user_bookmark_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/delete_user_bookmark_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/list_user_bookmarks_for_entity_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/list_user_bookmarks_for_entity_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/list_user_bookmarks_for_session_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/list_user_bookmarks_for_session_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/list_user_bookmarks_for_user_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/list_user_bookmarks_for_user_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/batch_get_user_rating_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/batch_get_user_rating_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/get_user_rating_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/get_user_rating_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/set_user_rating_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/set_user_rating_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/delete/delete_weight_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/delete/delete_weight_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/update/set_model_weight_cover_image_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/update/set_model_weight_cover_image_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/media_files_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/media_files_routes.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/user_media_endpoint_tests.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/user_media_endpoint_tests.rs)

</details>



The Media Files API powers the storage, discovery, retrieval, organization, and interaction with all user-generated and system-generated assets across the `storyteller-web` service. It handles listing endpoints with advanced filtering, Elasticsearch-backed search capabilities, single and batch file retrievals, user bookmarking, rating systems, folders, and tags.

For low-level upload processing, validation, and format-specific handlers, see [Media Upload Pipeline](#2.5.1). For bucket URL construction, domain resolution, and CDN integrations, see [CDN Links & Media Domains](#2.5.2).

---

## 1. Listing & Searching Endpoints

The listing and searching subsystem allows clients to query media files globally, per user, or by batch tokens using either cursor-based or page-based pagination. Global listings support filtering by coarse-grained `MediaFileClass` (image, video, etc.), `MediaFileType` (mimetype/format analogues like `png`, `mp4`, `glb`), and `MediaFileEngineCategory` (3D scene/animation categories).

Key listing and search handlers include:
- `list_media_files_handler`: Queries general media files with pagination cursors and visibility constraints [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_handler.rs:40-154]().
- `list_media_files_for_user_handler`: Retrieves paginated media files owned by a specific username, applying view-as access controls (Author, Moderator, AnotherUser) [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_handler.rs:29-178]().
- `list_featured_media_files_handler`: Lists media files that have been explicitly marked as "featured" [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_featured_media_files_handler.rs:41-145]().
- `search_featured_media_files_handler`: Interfaces with Elasticsearch to perform typeahead-supported keyword searches across featured media items [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/search/search_featured_media_files_handler.rs]().
- `list_media_files_by_batch_token_handler`: Fetches all media assets generated together under a shared batch token [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_by_batch_token_handler.rs:41-161]().

```mermaid
graph TD
    Client["Client Request"] -->|GET /v1/media_files/list| ListHandler["list_media_files_handler"]
    Client -->|GET /v1/media_files/list/featured| ListFeaturedHandler["list_featured_media_files_handler"]
    Client -->|GET /v1/media_files/search_featured| SearchHandler["search_featured_media_files_handler"]
    Client -->|GET /v1/media_files/batch/{token}| BatchHandler["list_media_files_by_batch_token_handler"]
    
    ListHandler --> DB1["mysql_queries::list_media_files"]
    ListFeaturedHandler --> DB3["mysql_queries::list_featured_media_files"]
    SearchHandler --> ES["elasticsearch_schema::search_media_files"]
    BatchHandler --> DB2["mysql_queries::list_media_files_by_batch_token"]
    
    ListHandler --> Resp["ListMediaFilesSuccessResponse"]
    ListFeaturedHandler --> Resp4["ListFeaturedMediaFilesSuccessResponse"]
    SearchHandler --> Resp2["SearchFeaturedMediaFilesSuccessResponse"]
    BatchHandler --> Resp3["ListMediaFilesByBatchSuccessResponse"]
```
*Sources: [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_handler.rs:40-154](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_featured_media_files_handler.rs:41-145](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/search/search_featured_media_files_handler.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_by_batch_token_handler.rs:41-161]() *

---

## 2. Retrieval & Mutation Endpoints

Individual media files are identified by strongly-typed `MediaFileToken` identifiers (prefixed tokens). Retrieval handlers populate rich metadata including coarse classes, media types, batch references, prompt tokens, duration, original filenames, and CDN links.

- `get_media_file_handler`: Resolves single media file records by `MediaFileToken` path parameter, returning `GetMediaFileSuccessResponse` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/get/get_media_file_handler.rs:40-154]().
- `batch_get_media_files_handler`: Accepts a `HashSet` of mixed entity tokens via query parameters to fetch multiple records efficiently in a single round-trip [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/get/batch_get_media_files_handler.rs:40-154]().
- Editing and Deletion routes under `endpoints::media_files::edit` and `endpoints::media_files::delete` handle property updates and resource removal [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/mod.rs:1-9](). Specific editing endpoints include `rename_media_file_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/rename_media_file_handler.rs](), `set_media_file_cover_image_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/set_media_file_cover_image_handler.rs](), and `change_media_file_visibility_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/change_media_file_visibility_handler.rs](). The `delete_media_file_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/delete/delete_media_file_handler.rs] handles media file deletion.

Sources: [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/get/get_media_file_handler.rs:40-154](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/get/batch_get_media_files_handler.rs:40-154](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/mod.rs:1-9](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/rename_media_file_handler.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/set_media_file_cover_image_handler.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/edit/change_media_file_visibility_handler.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/delete/delete_media_file_handler.rs]()

---

## 3. Folders, Tags, Bookmarks & Ratings

Media assets can be organized into user-defined folders, categorized with tags, bookmarked, and rated. 

- Bookmarks (`create_user_bookmark_handler`): Validates token prefix constraints against `UserBookmarkEntityType::MediaFile`, manages transactional locks, and updates global entity statistics [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/create_user_bookmark_handler.rs:38-168](). User bookmark listings support filtering by specific entity scopes and file types [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/list_user_bookmarks_for_user_handler.rs:42-180](). Bookmarks can also be deleted via `delete_user_bookmark_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/delete_user_bookmark_handler.rs]().
- Ratings (`set_user_rating_handler`): Records binary or scaled user ratings via `UserRatingEntityType::MediaFile`, verifying token prefixes and adjusting aggregated rating counts [crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/set_user_rating_handler.rs:31-161](). User ratings can be retrieved individually or in batches using `get_user_rating_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/get_user_rating_handler.rs]() and `batch_get_user_rating_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/batch_get_user_rating_handler.rs]().
- Folders & Tags: Handlers under `endpoints::folders` provide functionality for listing folders (`list_folders_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/folders/folder/list_folders_handler.rs]()), subfolders (`list_subfolders_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/folders/subfolder/list_subfolders_handler.rs]()), and media files within a folder (`list_folder_media_files_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/folders/media_files/list_folder_media_files_handler.rs]()).

```mermaid
graph TD
    UserAction["User Bookmark / Rating Request"] --> Validate["Token Prefix Check (MediaFileToken)"]
    Validate -->|Valid| Tx["MySQL Transaction"]
    Tx --> UpsertBookmark["upsert_user_bookmark / upsert_user_rating"]
    Tx --> Stats["upsert_entity_stats_on_*_event"]
    Stats --> Success["Return Updated Entity Stats"]
```
*Sources: [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/create_user_bookmark_handler.rs:38-168](), [crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/set_user_rating_handler.rs:31-161](), [crates/service/web/storyteller_web/src/http_server/endpoints/user_bookmarks/delete_user_bookmark_handler.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/get_user_rating_handler.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/user_ratings/batch_get_user_rating_handler.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/folders/folder/list_folders_handler.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/folders/subfolder/list_subfolders_handler.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/folders/media_files/list_folder_media_files_handler.rs]() *

---

## 4. Pagination Cursors & Response Shapes

API responses standardize pagination using two distinct strategies depending on the endpoint design:
1. `PaginationCursors`: Used by cursor-based listing and search routes (e.g., `list_media_files_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_handler.rs:87](), `list_featured_media_files_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_featured_media_files_handler.rs:98]()) supporting forward and reverse traversal tokens.
2. `PaginationPage`: Used by offset-based user and batch listings (`list_media_files_for_user_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_handler.rs:75](), `list_media_files_by_batch_token_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_by_batch_token_handler.rs:55]()), exposing `current` page index, `size`, and total counts.

Response envelopes uniformly wrap results in success booleans, items vectors, and pagination objects.

Sources: [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_handler.rs:40-88](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_handler.rs:29-76](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_featured_media_files_handler.rs:98](), [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_by_batch_token_handler.rs:55]()

---

# Page: Media Upload Pipeline

# Media Upload Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/down.sql](_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/down.sql)
- [_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/up.sql](_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/up.sql)
- [crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_audio.rs](crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_audio.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_image.rs](crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_image.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_video.rs](crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_video.rs)
- [crates/api_clients/kinovi_web_client/src/requests/poll_orders/poll_orders.rs](crates/api_clients/kinovi_web_client/src/requests/poll_orders/poll_orders.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_executor.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_executor.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_from_job.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_from_job.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/mod.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/insert_media_file_from_studio_scene_render.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/insert_media_file_from_studio_scene_render.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/insert_cover_media_file.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/insert_cover_media_file.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/mod.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/mod.rs)
- [crates/schema/public/enums/src/common/platform_type.rs](crates/schema/public/enums/src/common/platform_type.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/mod.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/mod.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_one_order.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_one_order.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_audio_job.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_audio_job.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/common_web_error.rs](crates/service/web/storyteller_web/src/http_server/common_responses/common_web_error.rs)
- [crates/service/web/storyteller_web/src/http_server/deprecated_endpoints/workflows/enqueue/enqueue_face_fusion_workflow_handler.rs](crates/service/web/storyteller_web/src/http_server/deprecated_endpoints/workflows/enqueue/enqueue_face_fusion_workflow_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/deprecated_endpoints/workflows/enqueue/enqueue_live_portrait_workflow_handler.rs](crates/service/web/storyteller_web/src/http_server/deprecated_endpoints/workflows/enqueue/enqueue_live_portrait_workflow_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/upload/upload_snapshot_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/upload/upload_snapshot_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_audio_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_audio_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_error.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_error.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/upload_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/upload_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_image_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_image_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_engine_asset_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_engine_asset_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_scene_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_scene_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/extract_and_upload_pmx_files.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/extract_and_upload_pmx_files.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/upload_pmx_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/upload_pmx_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_saved_scene_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_saved_scene_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_scene_snapshot_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_scene_snapshot_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/extract_frames_from_zip.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/extract_frames_from_zip.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/ffmpeg_frames_to_mp4.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/ffmpeg_frames_to_mp4.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/frame_type.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/frame_type.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/upload_studio_shot_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/upload_studio_shot_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_video_new/upload_new_video_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_video_new/upload_new_video_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_video_old/upload_video_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_video_old/upload_video_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/model_download/enqueue_gptsovits_model_download_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/model_download/enqueue_gptsovits_model_download_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_audio_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_audio_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_image_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_image_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_video_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_video_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/helpers/hydrate_router_request.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/helpers/hydrate_router_request.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/omni_api_parity_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/omni_api_parity_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/quicktime_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/quicktime_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/change_password_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/change_password_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/edit_email_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/edit_email_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/edit_username_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/edit_username_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_cover_image.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_cover_image.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/update/update_weight_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/update/update_weight_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/open_zip_archive.rs](crates/service/web/storyteller_web/src/http_server/web_utils/open_zip_archive.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/scoped_temp_dir_creator.rs](crates/service/web/storyteller_web/src/http_server/web_utils/scoped_temp_dir_creator.rs)

</details>



## Purpose and Scope
The Media Upload Pipeline (`crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/mod.rs` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/mod.rs:1-15]()) manages the end-to-end ingestion of user uploads, system-generated intermediate assets, 3D models, scenes, studio renders, audio tracks, and images into the `artcraft-services` platform. It provides specialized Actix-web handlers that enforce rate-limiting, authentication/authorization (`read_upload_session`), duplicate prevention via idempotency tokens (`insert_idempotency_token`), mimetype verification, file hashing (`sha256_hash_bytes`), archive extraction (for PMX and studio shots), media validation (`ffprobe` / audio decoders), and specialized database insert builders (`MediaFileInsertBuilder` and `insert_media_file_from_file_upload`).

Sources: 
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/mod.rs:1-16`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs:54-156`()

---

## Handler Taxonomy & Route Structure
The upload subsystem exposes granular HTTP endpoints under `/v1/media_files/upload/`, each tailored to a specific asset category:

| Endpoint Route | Handler Function | Primary Responsibilities |
| -------------- | ---------------- | ------------------------ |
| `POST /v1/media_files/upload/image` | `upload_image_media_file_handler` | Ingests JPEGs, PNGs, GIFs, WebP files with optional prompt/batch mapping. |
| `POST /v1/media_files/upload/audio` | `upload_audio_media_file_handler` | Ingests AAC, MP3, OGG, WAV, and FLAC tracks; decodes basic audio metadata. |
| `POST /v1/media_files/upload/new_scene` | `upload_new_scene_media_file_handler` | Saves a new project scene for the first time, returning a persistent `MediaFileToken`. |
| `POST /v1/media_files/upload/new_engine_asset` | `upload_new_engine_asset_media_file_handler` | Uploads engine assets (characters, animations) categorised by `MediaFileEngineCategory`. |
| `POST /v1/media_files/upload/pmx` | `upload_pmx_media_file_handler` | Unpacks MMD PMX model zip archives, extracts texture maps (`.png`, `.tga`), and uploads assets. |
| `POST /v1/media_files/upload/studio_shot` | `upload_studio_shot_media_file_handler` | Accepts zipped render frames, extracts them, and runs `ffmpeg` to encode an MP4 video. |
| `POST /v1/media_files/upload/scene_snapshot` | `upload_scene_snapshot_media_file_handler` | Captures and persists pre-render scene state snapshots. |

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_image_media_file_handler.rs:102-124`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_audio_media_file_handler.rs:94-116`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_scene_media_file_handler.rs:71-93`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_engine_asset_media_file_handler.rs:92-114`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/upload_pmx_media_file_handler.rs:84-106`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/upload_studio_shot_media_file_handler.rs:79-101`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_scene_snapshot_media_file_handler.rs:70-92`()

---

## Generic Upload Processing & Control Flow
Generic processing is driven by `process_upload_media_file` and helper utilities. Incoming multipart streams are drained, validated, hashed, checked against Redis rate limiters, and committed via SQL transaction queries.

```mermaid
graph TD
    Client["Client Multipart Request"] -->|POST /v1/media_files/upload/*| Handler[upload_image_media_file_handler]
    Handler -->|Acquire Pool Connection| Pool["server_state.mysql_pool"]
    Handler -->|Authenticate Session| SessionChk["read_upload_session"]
    SessionChk -->|Check Rate Limit| RateLimiter["redis_rate_limiters.file_upload_logged_in"]
    RateLimiter -->|Validate Token| Idempotency["validate_idempotency_token_format"]
    Idempotency -->|Record Token| InsertIdempotency["insert_idempotency_token"]
    InsertIdempotency -->|Drain Stream| Drain["drain_multipart_request"]
    Drain -->|Compute Hash| Hasher["sha256_hash_bytes"]
    Hasher -->|Validate Mimetype| MimeChk["get_mimetype_for_bytes"]
    MimeChk -->|Persist Metadata| DBInsert["insert_media_file_from_file_upload"]
    DBInsert -->|Return Token| Success["UploadSuccessResponse"]

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs:54-156`(), `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_image_media_file_handler.rs:120-167`()*

---

## Specialized Media Handlers

### 1. Image and Audio Uploads
Image (`upload_image_media_file_handler`) and audio (`upload_audio_media_file_handler`) handlers enforce strict MIME whitelist validations (`ALLOWED_MIME_TYPES`). Audio processing extracts basic properties (duration, bitrate, sample rate) using `decode_basic_audio_bytes_info` from the `media` crate.

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_image_media_file_handler.rs:92-124`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_audio_media_file_handler.rs:75-116`()

### 2. PMX 3D Archives & Engine Assets
PMX model uploads (`upload_pmx_media_file_handler`) require moderator privileges (`require_moderator`) and process zip archives via `extract_and_upload_pmx_files`. 

```mermaid
graph TD
    UploadReq["upload_pmx_media_file_handler"] -->|Require Moderator| ModCheck["require_moderator"]
    ModCheck -->|Extract Zip Archive| ZipProc["extract_and_upload_pmx_files"]
    ZipProc -->|Check Mime Type| MimeVal["get_mimetype_for_bytes"]
    MimeVal -->|Iterate Entries| ZipArchive["zip::ZipArchive"]
    ZipArchive -->|Filter Relevant Files| FilterEnt["get_relevant_zip_entries"]
    FilterEnt -->|Keep Largest PMX| LargestPmx["keep_only_largest_pmx_file"]
    LargestPmx -->|Upload Assets to Bucket| BucketClient["LegacyBucketClient::upload_file_with_content_type"]
    BucketClient -->|Hash Check| ShaHash["sha256_hash_bytes"]
    ShaHash -->|Insert DB Record| InsertSpec["insert_media_file_from_file_upload"]

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/upload_pmx_media_file_handler.rs:102-170`(), `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/extract_and_upload_pmx_files.rs:41-146`()*

### 3. Studio Shots & Video Rendering
Studio renders (`upload_studio_shot_media_file_handler`) accept zip archives containing rendered frame sequences. The pipeline extracts frames using `extract_frames_from_zip`, compiles them into an MP4 container using `ffmpeg_frames_to_mp4`, hashes the resulting file with `sha256_hash_file`, and persists the record via `insert_media_file_from_studio_scene_render`.

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/upload_studio_shot_media_file_handler.rs:97-162`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/extract_frames_from_zip.rs:1-40`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/ffmpeg_frames_to_mp4.rs:1-50`()

---

## Validation, Idempotency & Hashing
To prevent duplicate uploads and protect storage infrastructure, the pipeline enforces several mandatory validation stages:
- **Idempotency Token Format**: Checked against strict UUID requirements using `validate_idempotency_token_format`.
- **Database Idempotency Locking**: Recorded immediately via `insert_idempotency_token`.
- **Content Integrity**: Computed via SHA-256 (`sha256_hash_bytes` / `sha256_hash_file`).
- **Rate Limiting**: Differentiated between anonymous and authenticated callers (`redis_rate_limiters.file_upload_logged_in` vs `file_upload_logged_out`).

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs:81-115`()
- `crates/service/web/storyteller_web/src/http_server/validations/validate_idempotency_token_format/`()

---

## Insert Builders & Database Persistence
Finalized media assets are written to MySQL using dedicated insert query builders (`mysql_queries` crate). Depending on the origin category, handlers utilize either `MediaFileInsertBuilder` for generic files or `insert_media_file_from_file_upload` / `insert_media_file_from_studio_scene_render` for specialized asset classes.

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs:20-22`()
- `crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs`()
- `crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/insert_media_file_from_file_upload.rs`()

---

# Page: CDN Links & Media Domains

# CDN Links & Media Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sqlx/query-d6dfca49327b2b31078517c5926ae51cc2490b17d8c94a97fefd3decdf8e5664.json](.sqlx/query-d6dfca49327b2b31078517c5926ae51cc2490b17d8c94a97fefd3decdf8e5664.json)
- [crates/api_clients/artcraft/artcraft_api_defs/src/jobs/list_session_jobs.rs](crates/api_clients/artcraft/artcraft_api_defs/src/jobs/list_session_jobs.rs)
- [crates/lib/actix_cors_configs/src/configs/artcraft_desktop.rs](crates/lib/actix_cors_configs/src/configs/artcraft_desktop.rs)
- [crates/lib/actix_cors_configs/src/configs/fakeyou.rs](crates/lib/actix_cors_configs/src/configs/fakeyou.rs)
- [crates/lib/actix_cors_configs/src/configs/mod.rs](crates/lib/actix_cors_configs/src/configs/mod.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller.rs](crates/lib/actix_cors_configs/src/configs/storyteller.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller_board.rs](crates/lib/actix_cors_configs/src/configs/storyteller_board.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller_render.rs](crates/lib/actix_cors_configs/src/configs/storyteller_render.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs](crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs)
- [crates/lib/actix_cors_configs/src/configs/tauri.rs](crates/lib/actix_cors_configs/src/configs/tauri.rs)
- [crates/lib/actix_cors_configs/src/cors.rs](crates/lib/actix_cors_configs/src/cors.rs)
- [crates/lib/actix_cors_configs/src/deployed_desktop_client_origin_tests.rs](crates/lib/actix_cors_configs/src/deployed_desktop_client_origin_tests.rs)
- [crates/lib/domains/src/fakeyou.rs](crates/lib/domains/src/fakeyou.rs)
- [crates/lib/domains/src/lib.rs](crates/lib/domains/src/lib.rs)
- [crates/lib/domains/src/storyteller.rs](crates/lib/domains/src/storyteller.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/batch_get_inference_job_status.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/batch_get_inference_job_status.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/get_inference_job_status.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/get_inference_job_status.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/job_status.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/job_status.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/list_session_jobs.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/list_session_jobs.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/get/batch_get_media_files.rs](crates/schema/database/mysql_queries/src/queries/media_files/get/batch_get_media_files.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/list/list_media_files_for_elastic_search_backfill_using_cursor.rs](crates/schema/database/mysql_queries/src/queries/media_files/list/list_media_files_for_elastic_search_backfill_using_cursor.rs)
- [crates/schema/database/mysql_queries/src/queries/prompt_context_items/get_first_imageref_for_prompt.rs](crates/schema/database/mysql_queries/src/queries/prompt_context_items/get_first_imageref_for_prompt.rs)
- [crates/schema/database/mysql_queries/src/queries/prompt_context_items/mod.rs](crates/schema/database/mysql_queries/src/queries/prompt_context_items/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs](crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs)
- [crates/schema/public/enums/src/by_table/media_files/media_file_type.rs](crates/schema/public/enums/src/by_table/media_files/media_file_type.rs)
- [crates/service/job/deprecated/inference_job/src/job/job_types/format_conversion/fbx_to_gltf/process_job.rs](crates/service/job/deprecated/inference_job/src/job/job_types/format_conversion/fbx_to_gltf/process_job.rs)
- [crates/service/job/worldlabs_job/src/process_job/process_successful_job.rs](crates/service/job/worldlabs_job/src/process_job/process_successful_job.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/cover_image_links.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/cover_image_links.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_file_cover_image_details.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/media_file_cover_image_details.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/mod.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/weights_cover_image_details.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/weights_cover_image_details.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/utils/estimates/estimate_job_progress.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/utils/estimates/estimate_job_progress.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/helpers/get_media_domain.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/helpers/get_media_domain.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_batch_generated_redux_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_batch_generated_redux_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_prompt_imageref_cover.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_prompt_imageref_cover.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_glb_payload.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_glb_payload.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_mesh_payload.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_mesh_payload.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/bucket_urls/bucket_url_from_str_path.rs](crates/service/web/storyteller_web/src/http_server/web_utils/bucket_urls/bucket_url_from_str_path.rs)

</details>



### Purpose & Scope
This page details the media domain abstraction, Content Delivery Network (CDN) URL resolution, bucket path translation, and the generation of derived asset links (such as video thumbnails and cover images) across the backend services. It covers how `MediaDomain` selects between product families (FakeYou and Storyteller), how `cdn_link.rs` maps environments to production or development R2/CDN endpoints, and how API responses format these paths for client consumption.

---

## 1. MediaDomain Resolution & Environment Handling

The backend supports multiple product surfaces under a unified media backend. The `MediaDomain` enum distinguishes whether a request originates from or targets the FakeYou or Storyteller product lines [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs:5-10](). Regardless of the domain variant, Storyteller media assets are currently served from the underlying FakeYou CDN infrastructure [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs:14-16]().

```mermaid
graph TD
    sub:HttpRequest["HttpRequest"] -->|parsed by| fnGetMediaDomain["get_media_domain"]
    fnGetMediaDomain -->|returns| enumMediaDomain["MediaDomain"]
    enumMediaDomain -->|passed to| fnNewCdnUrl["MediaDomain::new_cdn_url"]
    fnNewCdnUrl -->|references| constFakeYouCDN["FAKEYOU_CDN"]
    
    sub:ServerEnvironment["ServerEnvironment"] -->|combined with| enumMediaDomain
    enumMediaDomain --> fnCdnDomain["cdn_domain"]
    fnCdnDomain -->|resolves to| domainTarget["Domain"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Natural Language to Code Entity Space mapping for `MediaDomain` and CDN URL resolution.*

Sources: 
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs:5-23`
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs`

---

## 2. CDN Link Construction & Domain Routing

CDN hosts and URLs are computed dynamically based on the active `MediaDomain` and the `ServerEnvironment` (Development vs. Production) [crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs]().

*   **Production CDN:** Maps to `FAKEYOU_CDN` (`https://cdn-2.fakeyou.com`) for both `MediaDomain::FakeYou` and `MediaDomain::Storyteller` [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs:14-16]().
*   **Development CDN:** For development environments, media is served from a Cloudflare R2 staging bucket, `FAKEYOU_DEV_CDN` (`https://pub-c8a4a5bdbdb048f286b77bdf9f786ff2.r2.dev`) [crates/lib/domains/src/fakeyou.rs]().

```rust
// Core functions defined in crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs
pub fn get_cdn_host(media_domain: MediaDomain, server_environment: ServerEnvironment) -> &'static str {
  cdn_domain(media_domain, server_environment).https_link_without_path()
}

pub fn new_cdn_url(media_domain: MediaDomain, server_environment: ServerEnvironment) -> Url {
  cdn_domain(media_domain, server_environment).https_url().clone()
}
```

CORS policies are explicitly configured to allow cross-origin media fetching and API coordination across all designated frontends, desktop clients (`tauri.rs`), and studio domains (`storyteller.rs`) [crates/lib/actix_cors_configs/src/cors.rs:36-90](). The `actix_cors_configs` crate contains modules for various applications and services, such as `artcraft_desktop` [crates/lib/actix_cors_configs/src/configs/artcraft_desktop.rs](), `storyteller` [crates/lib/actix_cors_configs/src/configs/storyteller.rs](), `storyteller_studio` [crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs](), and `tauri` [crates/lib/actix_cors_configs/src/configs/tauri.rs](). These configurations ensure that requests from these origins are properly handled.

Sources:
- `crates/lib/actix_cors_configs/src/cors.rs:36-90`
- `crates/lib/actix_cors_configs/src/configs/mod.rs:1-15`
- `crates/lib/actix_cors_configs/src/configs/tauri.rs:1-11`
- `crates/lib/actix_cors_configs/src/configs/storyteller.rs:1-65`
- `crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs:1-24`
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs`
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs:14-16`
- `crates/lib/domains/src/fakeyou.rs`
- `crates/lib/domains/src/storyteller.rs:1-38`

---

## 3. Bucket URL Construction & Media Files API Integration

When jobs complete successfully, API responses populate `MediaLinks` structures via `MediaLinksBuilder` [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs:120-135](). These builders take raw bucket paths (such as `MediaFileBucketPath`) and prepend the appropriate CDN domain root. The `get_media_domain` helper function determines the correct `MediaDomain` based on the incoming `HttpRequest` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/helpers/get_media_domain.rs]().

```mermaid
graph TD
    dbRecord["GenericInferenceJobStatus"] -->|processed by| fnGetStatus["get_inference_job_status_handler"]
    fnGetStatus -->|extracts domain| fnGetMediaDomain["get_media_domain"]
    fnGetMediaDomain -->|supplies| structMediaDomain["MediaDomain"]
    structMediaDomain -->|builds links| classMediaLinksBuilder["MediaLinksBuilder"]
    classMediaLinksBuilder -->|outputs| responsePayload["ResultDetailsResponse"]
    responsePayload -->|contains| structMediaLinks["MediaLinks"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Data flow for converting database job records into API responses containing CDN `MediaLinks`.*

The `list_session_jobs_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs:120-128]() and `batch_get_inference_job_status_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs:125-139]() also utilize this pattern to construct media links for job results.

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs:120-135`
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs:120-128`
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs:125-139`
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/helpers/get_media_domain.rs`

---

## 4. Cover Images and Thumbnail Versions

Media assets managed through the platform often require secondary representations, including scaled preview images, static cover art, and animated video thumbnails.

*   **Video Thumbnails (`VideoThumbnailInfo`):** Generated asynchronously via background worker jobs (`video_thumbnail_job`) and linked via structured metadata to allow clients to render timeline previews without loading full-resolution video streams [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_links_builder.rs]().
*   **Cover Images:** Managed via `weights_cover_image_details.rs` and `media_file_cover_image_details.rs`, providing dedicated database fields and CDN URL resolution routines for model weights, folder icons, and user-uploaded cover art [crates/service/web/storyteller_web/src/http_server/common_responses/media/weights_cover_image_details.rs](), [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_file_cover_image_details.rs](). The `MediaFileType` enum defines various media types, including `Jpg`, `Png`, `Mp4`, etc., which are relevant for determining appropriate cover image and thumbnail generation strategies [crates/schema/public/enums/src/by_table/media_files/media_file_type.rs:95-105]().

Sources:
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/weights_cover_image_details.rs`
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/media_file_cover_image_details.rs`
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/media_links_builder.rs`
- `crates/schema/public/enums/src/by_table/media_files/media_file_type.rs:95-105`

---

# Page: Moderation & Admin Endpoints

# Moderation & Admin Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish-cpu.yml](.github/workflows/docker-publish-cpu.yml)
- [.github/workflows_inactive/ci.yml](.github/workflows_inactive/ci.yml)
- [.sqlx/query-3390084f700ef2444691a02c691a59ccdd66bc8b096547e89c68b58b04dd44e4.json](.sqlx/query-3390084f700ef2444691a02c691a59ccdd66bc8b096547e89c68b58b04dd44e4.json)
- [.sqlx/query-97599bdc5467b8750d2546cc6f78457c26d93c3be52921ad9b3531fd88498194.json](.sqlx/query-97599bdc5467b8750d2546cc6f78457c26d93c3be52921ad9b3531fd88498194.json)
- [.sqlx/query-c2ee41eb6bc1a6a551411998155423142411010f298f0815eacc7d9c3138bdd8.json](.sqlx/query-c2ee41eb6bc1a6a551411998155423142411010f298f0815eacc7d9c3138bdd8.json)
- [.sqlx/query-d023eb33c9a06f8b07b1e5d1e255dbb730244bbd764a49d519473e50751a3ddc.json](.sqlx/query-d023eb33c9a06f8b07b1e5d1e255dbb730244bbd764a49d519473e50751a3ddc.json)
- [.sqlx/query-fd92483d9f1849d5b7f04076446fa98688fec46bb1cba20d005bc8dad4d1c093.json](.sqlx/query-fd92483d9f1849d5b7f04076446fa98688fec46bb1cba20d005bc8dad4d1c093.json)
- [_database/sql/migrations/2026-06-03-022928-0000_user_email_changes/down.sql](_database/sql/migrations/2026-06-03-022928-0000_user_email_changes/down.sql)
- [_database/sql/migrations/2026-06-03-022928-0000_user_email_changes/up.sql](_database/sql/migrations/2026-06-03-022928-0000_user_email_changes/up.sql)
- [_database/sql/migrations_squashed/user_tables/user_email_changes.sql](_database/sql/migrations_squashed/user_tables/user_email_changes.sql)
- [build/service_cpu.Dockerfile](build/service_cpu.Dockerfile)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/alerts/moderation_send_alert.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/alerts/moderation_send_alert.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/list.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/list.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/user/user_lookup.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/user/user_lookup.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/user/user_lookup_by_stripe_customer_id.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/user/user_lookup_by_stripe_customer_id.rs)
- [crates/lib/caching/redis_caching/src/redis_ttl_cache.rs](crates/lib/caching/redis_caching/src/redis_ttl_cache.rs)
- [crates/schema/database/mysql_queries/src/queries/user_spend_events/list_top_spenders_for_window.rs](crates/schema/database/mysql_queries/src/queries/user_spend_events/list_top_spenders_for_window.rs)
- [crates/schema/database/mysql_queries/src/queries/user_spend_events/mod.rs](crates/schema/database/mysql_queries/src/queries/user_spend_events/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/users/mod.rs](crates/schema/database/mysql_queries/src/queries/users/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user/get/lookup_user_for_moderation.rs](crates/schema/database/mysql_queries/src/queries/users/user/get/lookup_user_for_moderation.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_email_changes/insert_user_email_change.rs](crates/schema/database/mysql_queries/src/queries/users/user_email_changes/insert_user_email_change.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_email_changes/list_user_email_changes_for_user.rs](crates/schema/database/mysql_queries/src/queries/users/user_email_changes/list_user_email_changes_for_user.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_email_changes/mod.rs](crates/schema/database/mysql_queries/src/queries/users/user_email_changes/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_subscriptions/lookup_users_by_stripe_customer_id.rs](crates/schema/database/mysql_queries/src/queries/users/user_subscriptions/lookup_users_by_stripe_customer_id.rs)
- [crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_action.rs](crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_action.rs)
- [crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_entity_type.rs](crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_entity_type.rs)
- [crates/service/job/user_spend_analytics_job/src/job/backfill_user_summaries.rs](crates/service/job/user_spend_analytics_job/src/job/backfill_user_summaries.rs)
- [crates/service/web/storyteller_web/src/docs/api_doc.rs](crates/service/web/storyteller_web/src/docs/api_doc.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/analytics/log_browser_session_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/analytics/log_browser_session_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/create_beta_keys_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/create_beta_keys_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/edit_beta_key_distributed_flag_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/edit_beta_key_distributed_flag_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/edit_beta_key_note_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/edit_beta_key_note_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/list_beta_keys_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/list_beta_keys_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/redeem_beta_key_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/redeem_beta_key_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/comments/create_comment_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/comments/create_comment_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/comments/delete_comment_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/comments/delete_comment_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/comments/list_comments_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/comments/list_comments_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/comments/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/comments/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/alerts/moderation_send_alert_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/alerts/moderation_send_alert_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/info/moderator_token_info_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/info/moderator_token_info_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/ip_bans/add_ip_ban.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/ip_bans/add_ip_ban.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/ip_bans/delete_ip_ban.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/ip_bans/delete_ip_ban.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/ip_bans/get_ip_ban.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/ip_bans/get_ip_ban.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/ip_bans/list_ip_bans.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/ip_bans/list_ip_bans.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/jobs/get_tts_inference_queue_count.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/jobs/get_tts_inference_queue_count.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/jobs/user/list_user_jobs_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/jobs/user/list_user_jobs_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user/moderator_user_lookup_by_stripe_customer_id_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user/moderator_user_lookup_by_stripe_customer_id_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user/moderator_user_lookup_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user/moderator_user_lookup_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/wallet_ledger_entries/list_wallet_ledger_entries_by_wallet_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/wallet_ledger_entries/list_wallet_ledger_entries_by_wallet_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/wallets/list_user_wallets_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/wallets/list_user_wallets_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/wallets/moderator_add_banked_balance_to_wallet_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/wallets/moderator_add_banked_balance_to_wallet_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tts/delete_tts_model.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tts/delete_tts_model.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tts/edit_tts_model.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tts/edit_tts_model.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tts/get_tts_model.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tts/get_tts_model.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/edit_profile_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/edit_profile_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/mod.rs](crates/service/web/storyteller_web/src/http_server/web_utils/mod.rs)
- [frontend/apps/artcraft-dashboard/public/artcraft-icon.svg](frontend/apps/artcraft-dashboard/public/artcraft-icon.svg)
- [frontend/apps/artcraft-dashboard/src/App.tsx](frontend/apps/artcraft-dashboard/src/App.tsx)
- [frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts](frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts)
- [frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx](frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx)
- [frontend/apps/artcraft-dashboard/src/components/app-sidebar.tsx](frontend/apps/artcraft-dashboard/src/components/app-sidebar.tsx)
- [frontend/apps/artcraft-dashboard/src/components/nav-main.tsx](frontend/apps/artcraft-dashboard/src/components/nav-main.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx](frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx](frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx](frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx](frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx](frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx)

</details>



## Purpose and Scope

The moderation and administration API family provides backend capabilities for staff operators, platform administrators, and customer support engineers. Hosted within the `storyteller-web` Actix-web monolith (`crates/service/web/storyteller_web/`), these endpoints handle restricted operations such as user lookup, session impersonation, IP ban list management, staff audit logging, credit wallet and ledger inspection, beta key provisioning, comment moderation, and granular spend analytics. Access to these routes is strictly gated by administrative authorization guards (`require_moderator`).

---

## 1. Route Registration and Authorization

Moderation routes are assembled into the Actix application router via `add_moderator_routes` inside `crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs`. 

Every request hitting the `/v1/moderation/*` or associated administrative namespace passes through session validation logic. Handlers invoke `require_moderator` to verify that the requesting user's session holds administrative privileges before executing database queries or mutating state.

```rust
pub fn add_moderator_routes<T, B> (app: App<T>) -> App<T>
  where
      B: MessageBody,
      T: ServiceFactory<
        ServiceRequest,
        Config = (),
        Response = ServiceResponse<B>,
...
```
[crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:60-66]()

Sources: `crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:60-66`

---

## 2. Universal Token Info Resolver

The moderation suite includes an entity resolution endpoint located at `/v1/moderation/token_info/{token}` (`moderator_get_token_info_handler`). Given an opaque prefixed token (such as user tokens, media file tokens, model weights, inference jobs, or prompt tokens), the resolver inspects the token prefix and fetches the canonical entity record from MySQL, returning a JSON-serialized payload.

```mermaid
graph TD
    Client["ClientRequest[/v1/moderation/token_info/{token}]"] --> Handler["moderator_get_token_info_handler"]
    Handler --> Guard["require_moderator"]
    Guard --> Extractor["get_entity_from_token"]
    Extractor -->|UserToken/U:| UserQuery["get_user_profile_by_token"]
    Extractor -->|MediaFileToken/MF:| MediaQuery["get_media_file"]
    Extractor -->|ModelWeightToken/weight:| WeightQuery["get_weight_by_token"]
    Extractor -->|InferenceJobToken/job:| JobQuery["get_inference_job_status"]
    Extractor -->|PromptToken/prompt:| PromptQuery["get_prompt"]
    Extractor -->|Fallback:| UsernameQuery["get_user_profile_by_username"]
    UserQuery --> Resp["ModeratorTokenInfoResponse"]
    MediaQuery --> Resp
    WeightQuery --> Resp
    JobQuery --> Resp
    PromptQuery --> Resp
    UsernameQuery --> Resp
```
*Figure 1: Token resolution pipeline bridging natural identifiers to database queries.*

The `get_entity_from_token` function [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/info/moderator_token_info_handler.rs:84-127]() dispatches to specific database queries based on the token prefix:
- `UserToken` (or legacy "U:") -> `get_user_profile_by_token` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/info/moderator_token_info_handler.rs:86-91]()
- `MediaFileToken` -> `get_media_file` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/info/moderator_token_info_handler.rs:93-98]()
- `ModelWeightToken` -> `get_weight_by_token` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/info/moderator_token_info_handler.rs:100-105]()
- `InferenceJobToken` -> `get_inference_job_status` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/info/moderator_token_info_handler.rs:107-112]()
- `PromptToken` -> `get_prompt` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/info/moderator_token_info_handler.rs:114-119]()
- If no prefix matches, it attempts a username lookup via `get_user_profile_by_username` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/info/moderator_token_info_handler.rs:122-124]().

Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/info/moderator_token_info_handler.rs:58-127`

---

## 3. Beta Key Lifecycle Management

Staff operators can provision, list, and redeem beta keys to grant early access to products like the Studio tier (`BetaKeyProduct::Studio`). The beta key subsystem spans three core handlers:

- **Creation**: `create_beta_keys_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/create_beta_keys_handler.rs:58-111]() bulk-generates lowercase Crockford entropy tokens (up to 100 per batch) via `crockford_entropy_lower(8)` [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/create_beta_keys_handler.rs:90](), optionally linking a referrer username and note. The keys are inserted using `insert_batch_beta_keys` [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/create_beta_keys_handler.rs:93-100]().
- **Listing**: `list_beta_keys_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/list_beta_keys_handler.rs:107-164]() queries beta keys with filters (`All`, `Redeemed`, `Unredeemed`) and pagination parameters. It uses `list_beta_keys` [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/list_beta_keys_handler.rs:157-163]() for database retrieval.
- **Redemption**: `redeem_beta_key_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/redeem_beta_key_handler.rs:50-156]() processes user-submitted keys inside a database transaction, updating feature flags (`UserFeatureFlag::Studio`, `UserFeatureFlag::VideoStyleTransfer`) and marking the key as redeemed. The `enroll_in_studio` function [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/redeem_beta_key_handler.rs:97-156]() handles the transactional logic, including `set_user_feature_flags_transactional` [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/redeem_beta_key_handler.rs:118-124]() and `redeem_beta_key` [crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/redeem_beta_key_handler.rs:141-143]().

```mermaid
graph TD
    CreateReq["CreateBetaKeysRequest"] --> CreateH["create_beta_keys_handler"]
    CreateH --> RequireMod["require_moderator"]
    RequireMod --> Gen["crockford_entropy_lower(8)"]
    Gen --> InsertDB["insert_batch_beta_keys"]
    
    RedeemReq["RedeemBetaKeyRequest"] --> RedeemH["redeem_beta_key_handler"]
    RedeemH --> RequireUser["require_user_session"]
    RequireUser --> GetKey["get_beta_key_by_value"]
    GetKey --> CheckRedeemed{maybe_redeemed_at?}
    CheckRedeemed -->|None| Tx["mysql_pool.begin()"]
    Tx --> SetFlags["set_user_feature_flags_transactional"]
    SetFlags --> SetStudio["set_can_access_studio_transactional"]
    SetStudio --> MarkRedeemed["redeem_beta_key"]
    MarkRedeemed --> Commit["transaction.commit()"]
```
*Figure 2: Beta key generation and transactional redemption workflow.*

Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/create_beta_keys_handler.rs:58-111`, `crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/list_beta_keys_handler.rs:107-164`, `crates/service/web/storyteller_web/src/http_server/endpoints/beta_keys/redeem_beta_key_handler.rs:50-156`

---

## 4. Submodules & Operational Endpoints

The moderation module (`crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs`) organizes disparate administrative utilities into focused sub-packages. The `add_moderator_routes` function [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:60-362]() registers all these endpoints.

| Submodule | Key Operations & Handlers |
| :--- | :--- |
| `alerts` | `moderation_send_alert_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:37]() |
| `dashboards` | `moderator_list_databox_dashboards_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:38]() |
| `debug_logs` | `moderation_list_all_debug_logs_handler`, `moderation_list_debug_logs_for_token_handler`, `moderation_list_debug_logs_for_user_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:40-42]() |
| `info` | `moderator_get_token_info_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:16]() |
| `ip_bans` | `add_ip_ban_handler`, `delete_ip_ban_handler`, `get_ip_ban_handler`, `list_ip_bans_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:17-20]() |
| `jobs` | `kill_generic_inference_jobs_handler`, `list_user_jobs_handler`, `get_tts_inference_queue_count_handler`, `kill_tts_inference_jobs_handler`, `moderation_get_job_by_token_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:15, 21, 28-29, 43]() |
| `staff_audit_logs` | `moderator_list_staff_audit_logs_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:39]() for tracking administrative actions |
| `user` | `moderation_ban_user_handler`, `moderator_list_subscribing_users_by_signup_date`, `moderator_list_users_by_signup_date`, `moderator_user_lookup_by_stripe_customer_id_handler`, `moderator_user_lookup_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:30, 33-36]() |
| `user_emails` | `moderator_change_user_email_handler`, `moderator_list_email_address_changes_for_user_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:31-32]() |
| `user_feature_flags` | `moderator_edit_user_feature_flags_handler`, `moderator_list_all_available_user_feature_flags_handler`, `moderator_list_user_feature_flags_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:44-46]() |
| `user_referrals` | `moderator_list_global_user_referrals_handler`, `moderator_list_user_referrals_for_user_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:48-49]() |
| `user_sessions` | `moderator_list_user_session_impersonation_requests_for_user_handler`, `moderator_list_user_session_impersonation_requests_handler`, `moderator_user_session_impersonation_request_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:47, 50-51]() |
| `user_stripe_data` | `moderator_get_user_stripe_customer_ids_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:52]() |
| `user_spend_summaries` | `moderator_get_user_spend_summary_handler`, `moderator_reengagement_list_handler`, `moderator_top_users_list_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:53-55]() |
| `user_daily_spends` | `moderator_user_daily_spends_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:56]() |
| `top_spenders` | `moderator_list_top_spenders_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:57]() |
| `user_spend_events` | `moderator_list_user_spend_events_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:58]() |
| `wallet_ledger_entries` | `list_wallet_ledger_entries_by_wallet_handler`, `moderator_get_wallet_ledger_entry_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:22-23]() |
| `wallets` | `list_user_wallets_handler`, `moderator_add_banked_balance_to_wallet_handler`, `moderator_create_wallet_for_user_handler`, `moderator_get_wallet_handler` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:24-27]() |

Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs:1-21`, `crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:17-58`

---

# Page: Legacy Endpoints: TTS, Weights & Prompts

# Legacy Endpoints: TTS, Weights & Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_clients/artcraft/artcraft_api_defs/src/prompts/batch_get_prompts.rs](crates/api_clients/artcraft/artcraft_api_defs/src/prompts/batch_get_prompts.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/prompts/get_prompt.rs](crates/api_clients/artcraft/artcraft_api_defs/src/prompts/get_prompt.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/prompts/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/prompts/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/prompt_context_items/batch_list_prompt_context_items.rs](crates/schema/database/mysql_queries/src/queries/prompt_context_items/batch_list_prompt_context_items.rs)
- [crates/schema/database/mysql_queries/src/queries/prompts/batch_get_prompts.rs](crates/schema/database/mysql_queries/src/queries/prompts/batch_get_prompts.rs)
- [crates/schema/database/mysql_queries/src/queries/prompts/mod.rs](crates/schema/database/mysql_queries/src/queries/prompts/mod.rs)
- [crates/service/web/storyteller_web/src/configs/static_api_tokens.rs](crates/service/web/storyteller_web/src/configs/static_api_tokens.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/characters/common.rs](crates/service/web/storyteller_web/src/http_server/endpoints/characters/common.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/characters/create_character_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/characters/create_character_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/characters/delete_character_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/characters/delete_character_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/characters/edit_character_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/characters/edit_character_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/characters/list_characters_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/characters/list_characters_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/characters/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/characters/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/prompts/batch_get_prompts_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/prompts/batch_get_prompts_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/prompts/get_prompt_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/prompts/get_prompt_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/prompts/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/prompts/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/trending/list_trending_tts_models.rs](crates/service/web/storyteller_web/src/http_server/endpoints/trending/list_trending_tts_models.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tts/get_pending_tts_inference_job_count.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tts/get_pending_tts_inference_job_count.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tts/list_tts_models.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tts/list_tts_models.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/get/get_weight_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/get/get_weight_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_available_weights_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_available_weights_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_featured_weights_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_featured_weights_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_pinned_weights_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_pinned_weights_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_weights_by_user_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_weights_by_user_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/search/search_model_weights_http_get_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/search/search_model_weights_http_get_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/search/search_model_weights_http_post_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/search/search_model_weights_http_post_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/search/search_model_weights_impl.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/search/search_model_weights_impl.rs)
- [crates/service/web/storyteller_web/src/http_server/user_lookup/mod.rs](crates/service/web/storyteller_web/src/http_server/user_lookup/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/get_host_header.rs](crates/service/web/storyteller_web/src/http_server/web_utils/get_host_header.rs)
- [crates/service/web/storyteller_web/src/util/encrypted_sort_id.rs](crates/service/web/storyteller_web/src/util/encrypted_sort_id.rs)
- [crates/service/web/storyteller_web/src/util/http_download_url_to_bytes.rs](crates/service/web/storyteller_web/src/util/http_download_url_to_bytes.rs)
- [crates/service/web/storyteller_web/src/util/http_download_url_to_tempfile.rs](crates/service/web/storyteller_web/src/util/http_download_url_to_tempfile.rs)

</details>



## Purpose and Scope
This page documents the implementation, data flows, and route handlers for legacy and transitional API endpoints within the `storyteller-web` Actix-web service. These include the Text-to-Speech (TTS) model CRUD and inference enqueue, model weights management (searching, listing, pinned fetching, and individual lookup), prompt retrieval with associated context items, and the Characters API.

---

## 2.7.1 TTS Endpoints & Synthetic Inference Enqueue
TTS model inference has been deprecated and shut down in production. To prevent older client versions from crashing or raising unhandled HTTP exceptions, the API exposes stub handlers that return canned success payloads or empty lists.

### Implementation Details
*   **`get_pending_tts_inference_job_count_handler`**: This endpoint is retired and always returns a hardcoded `pending_job_count: 0` without touching the database or cache. It also specifies a very long `refresh_interval_millis` to discourage polling [crates/service/web/storyteller_web/src/http_server/endpoints/tts/get_pending_tts_inference_job_count.rs:25-42]().
*   **`list_tts_models_handler`**: This handler retrieves TTS models, potentially from a cache (`server_state.caches.ephemeral.tts_model_list`), or from the database via `list_tts_models_for_migration` [crates/service/web/storyteller_web/src/http_server/endpoints/tts/list_tts_models.rs:81-111](). It filters models based on user session visibility (`Visibility::Public`, `Visibility::Hidden`, `Visibility::Private`) [crates/service/web/storyteller_web/src/http_server/endpoints/tts/list_tts_models.rs:145-154](). A feature flag `disable_tts_model_list_endpoint` can completely disable database access for this endpoint [crates/service/web/storyteller_web/src/http_server/endpoints/tts/list_tts_models.rs:71-79]().

### Data Flow Diagram: TTS Model Listing
```mermaid
graph TD
    Client["FrontendClient"] -->|GET /v1/tts/models| ListTtsModels["list_tts_models_handler"]
    ListTtsModels -->|Check disable_tts_model_list_endpoint| FeatureFlagCheck{{"Feature Flag 'disable_tts_model_list_endpoint' enabled?"}}
    FeatureFlagCheck -- No --> CacheCheck{{"Cache Hit?"}}
    FeatureFlagCheck -- Yes --> EmptyResponse["Return Empty List (HTTP 429)"]

    CacheCheck -- Yes --> CachedModels["Serve from Cache"]
    CacheCheck -- No --> AcquireMySQL["Acquire MySQL Connection"]
    AcquireMySQL --> QueryDB["list_tts_models_for_migration()"]
    QueryDB --> FetchCategories["fetch_and_build_tts_model_category_map_with_connection()"]
    FetchCategories --> StoreCache["Store in Cache"]
    StoreCache --> ModelsFromDB["Serve Models from DB"]

    CachedModels --> SessionCheck["Check User Session"]
    ModelsFromDB --> SessionCheck
    SessionCheck --> FilterVisibility["Filter Models by Visibility"]
    FilterVisibility --> Response["ListTtsModelsSuccessResponse"]
    Response --> Client
```
Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/tts/list_tts_models.rs:71-159`

---

## 2.7.2 Model Weights APIs: Search, Listing, Pinned & Individual Retrieval
Model weights (RVC, LoRA, checkpoints, voices) are managed via several endpoints under `/v1/weights/`. Certain legacy search capabilities have been disabled or stubbed out to reduce Elasticsearch dependency, while listing, pinned caching, and individual retrieval remain fully operational against MySQL and Redis.

### Key Route Handlers
*   **Search Weights**: `search_model_weights_impl` is retired; it returns an empty vector to safely satisfy legacy clients without querying Elasticsearch [crates/service/web/storyteller_web/src/http_server/endpoints/weights/search/search_model_weights_impl.rs:143-153]().
*   **List Available Weights**: `list_available_weights_handler` parses query parameters (`ListAvailableWeightsQuery`) and queries MySQL using `ListWeightsQueryBuilder` with cursor-based pagination [crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_available_weights_handler.rs:31-187](). It uses `SortKeyCrypto` to encrypt/decrypt pagination cursors [crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_available_weights_handler.rs:169-174]().
*   **List Featured Weights**: `list_featured_weights_handler` is deprecated and returns an empty list [crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_featured_weights_handler.rs:112-134]().
*   **List Pinned Weights**: `list_pinned_weights_handler` reads comma-separated model tokens from Redis under the key `pinned_weights_list`, then bulk-fetches records via `list_weights_by_tokens` [crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_pinned_weights_handler.rs:75-141]().
*   **Get Weight by Token**: `get_weight_handler` queries MySQL via `get_weight_by_token`, validates private visibility permissions, and builds cover image details [crates/service/web/storyteller_web/src/http_server/endpoints/weights/get/get_weight_handler.rs:102-168]().
*   **List Weights by User**: `list_weights_by_user_handler` scopes model weights to a specific creator username, adjusting visibility filters (`ViewAs::Author`, `ViewAs::Moderator`, `ViewAs::AnotherUser`) [crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_weights_by_user_handler.rs:120-168]().

### Diagram: Weights Resolution and Pinned Cache Flow
```mermaid
graph TD
  Client["WebClient"] -->|GET /v1/weights/list_pinned| ListPinned["list_pinned_weights_handler"]
  ListPinned -->|reads REDIS_KEY ("pinned_weights_list")| RedisPool["redis_pool"]
  RedisPool -->|returns token string (e.g., "token1,token2")| ListPinned
  ListPinned -->|calls list_weights_by_tokens()| MySQLPool["mysql_pool"]
  MySQLPool -->|returns Weight records| ListPinned
  ListPinned -->|builds cover image & stats| Response["ListPinnedWeightsSuccessResponse"]
  Response --> Client
```
Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/weights/list/list_pinned_weights_handler.rs:109-150`, `crates/service/web/storyteller_web/src/http_server/endpoints/weights/get/get_weight_handler.rs:102-168`, `crates/service/web/storyteller_web/src/http_server/endpoints/weights/search/search_model_weights_impl.rs:143-153`

---

## 2.7.3 Prompts & Context Items Retrieval
Prompt objects represent historical generation configurations. The `get_prompt_handler` retrieves a prompt by its token, decodes optional generation arguments, checks moderator privileges, and aggregates linked context items (such as input images or reference assets).

### Implementation Details
1.  **Session & Auth**: `ServerState::session_checker` validates the user session from the request headers to determine if `is_moderator` is true [crates/service/web/storyteller_web/src/http_server/endpoints/prompts/get_prompt_handler.rs:42-53]().
2.  **Prompt Query**: `get_prompt_from_connection` fetches the core prompt entity from MySQL [crates/service/web/storyteller_web/src/http_server/endpoints/prompts/get_prompt_handler.rs:57-63]().
3.  **Context Items**: `list_prompt_context_items` fetches associated media references, mapping them through `MediaFileBucketPath` and `MediaLinksBuilder` [crates/service/web/storyteller_web/src/http_server/endpoints/prompts/get_prompt_handler.rs:116-143]().

```rust
pub async fn get_prompt_handler(
  http_request: HttpRequest,
  path: Path<GetPromptPathInfo>,
  server_state: web::Data<Arc<ServerState>>,
) -> Result<Json<GetPromptSuccessResponse>, CommonWebError> {
  let mut mysql_connection = server_state.mysql_pool.acquire().await?;
  let prompt_token = path.into_inner().token;
  
  let result = get_prompt_from_connection(&prompt_token, &mut mysql_connection)
    .await?
    .ok_or(CommonWebError::NotFound)?;
    
  let items = list_prompt_context_items(&result.token, &mut mysql_connection).await.unwrap_or_default();
  // ... maps items and builds response ...
}
```

### Diagram: Prompt & Context Items Resolution Pipeline
```mermaid
graph TD
  Client["FrontendClient"] -->|GET /v1/prompts/{token}| GetPrompt["get_prompt_handler"]
  GetPrompt -->|session check| SessionChecker["server_state.session_checker"]
  GetPrompt -->|queries prompt (get_prompt_from_connection)| MySQLPool["server_state.mysql_pool"]
  GetPrompt -->|queries context items (list_prompt_context_items)| MySQLPool
  MySQLPool -- PromptRecord --> GetPrompt
  MySQLPool -- ContextItemRecords --> GetPrompt
  GetPrompt -->|Process other_args, build MediaLinksBuilder| PromptInfo["PromptInfo"]
  GetPrompt -->|JSON Response| Client
```
Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/prompts/get_prompt_handler.rs:35-184`

---

## 2.7.4 Characters API
The Characters API allows users to create, edit, and manage character entities, often linked to AI generation models.

### Key Handlers
*   **Create Character**: `create_character_handler` handles the creation of new characters.
    1.  **Authentication**: Requires an API or web session [crates/service/web/storyteller_web/src/http_server/endpoints/characters/create_character_handler.rs:57-67]().
    2.  **Input Validation**: Validates idempotency token format and character name/description lengths [crates/service/web/storyteller_web/src/http_server/endpoints/characters/create_character_handler.rs:73-90]().
    3.  **Image Lookup**: Retrieves the CDN URL for the reference image media token [crates/service/web/storyteller_web/src/http_server/endpoints/characters/create_character_handler.rs:93-107]().
    4.  **Idempotency**: Inserts an idempotency token to prevent duplicate creations [crates/service/web/storyteller_web/src/http_server/endpoints/characters/create_character_handler.rs:109-115]().
    5.  **Kinovi Integration**: Uploads the image to Kinovi's CDN and then calls Kinovi's `generate_character` API [crates/service/web/storyteller_web/src/http_server/endpoints/characters/create_character_handler.rs:118-146]().
    6.  **Database Records**: Creates a pending character record and an associated generic inference job in a MySQL transaction [crates/service/web/storyteller_web/src/http_server/endpoints/characters/create_character_handler.rs:159-177]().
*   **Edit Character**: `edit_character_handler` allows modification of a character's name or description.
    1.  **Authentication**: Requires an API or web session [crates/service/web/storyteller_web/src/http_server/endpoints/characters/edit_character_handler.rs:39-46]().
    2.  **Character Lookup**: Fetches the character by token [crates/service/web/storyteller_web/src/http_server/endpoints/characters/edit_character_handler.rs:53-58]().
    3.  **Ownership Check**: Verifies if the user is the owner or a moderator [crates/service/web/storyteller_web/src/http_server/endpoints/characters/edit_character_handler.rs:61-70]().
    4.  **Update Logic**: Determines what fields (name, description) need updating [crates/service/web/storyteller_web/src/http_server/endpoints/characters/edit_character_handler.rs:74-98]().
    5.  **Kinovi Update**: If the name is changed and the character has a Kinovi ID, it updates the character on Kinovi via `kinovi_web_client::requests::update_character::update_character` [crates/service/web/storyteller_web/src/http_server/endpoints/characters/edit_character_handler.rs:103-125]().
    6.  **Database Update**: Updates the character's name and description in the local database [crates/service/web/storyteller_web/src/http_server/endpoints/characters/edit_character_handler.rs:130-136]().

### Diagram: Character Creation Flow
```mermaid
graph TD
    Client["FrontendClient"] -->|POST /v1/character/create| CreateCharHandler["create_character_handler"]
    CreateCharHandler -->|require_api_or_web_session()| AuthSystem["SessionChecker / AvtCookieManager"]
    AuthSystem -- UserSession --> CreateCharHandler
    CreateCharHandler -->|Validate Input (idempotency, lengths)| InputValidation
    CreateCharHandler -->|lookup_media_file_urls_as_map()| MySQLPool["server_state.mysql_pool"]
    MySQLPool -- ImageCDNUrl --> CreateCharHandler
    CreateCharHandler -->|insert_idempotency_token()| MySQLPool
    CreateCharHandler -->|upload_to_kinovi()| KinoviCDN["Kinovi CDN"]
    KinoviCDN -- SeedanceImageUrl --> CreateCharHandler
    CreateCharHandler -->|generate_character()| KinoviAPI["Kinovi API"]
    KinoviAPI -- KinoviCharacterDetails --> CreateCharHandler
    CreateCharHandler -->|Begin Transaction| MySQLPool
    CreateCharHandler -->|create_pending_character()| MySQLPool
    CreateCharHandler -->|insert_generic_inference_job_for_kinovi_web_character_with_apriori_job_token()| MySQLPool
    CreateCharHandler -->|Commit Transaction| MySQLPool
    MySQLPool -- CharacterToken --> CreateCharHandler
    CreateCharHandler -->|CreateCharacterResponse| Client
```
Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/characters/create_character_handler.rs:50-177`, `crates/service/web/storyteller_web/src/http_server/endpoints/characters/edit_character_handler.rs:31-141`

---

# Page: Generation Platform (OmniGen / OmniAPI)

# Generation Platform (OmniGen / OmniAPI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_clients/artcraft/artcraft_router/src/api/router_video_model.rs](crates/api_clients/artcraft/artcraft_router/src/api/router_video_model.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kinovi_batch_tests.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kinovi_batch_tests.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/mod.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/mod.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/video_generation_request.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/video_generation_request.rs)
- [crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs](crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs)
- [crates/schema/public/enums/src/common/generation/common_model_type.rs](crates/schema/public/enums/src/common/generation/common_model_type.rs)
- [crates/schema/public/enums/src/common/generation/common_video_model.rs](crates/schema/public/enums/src/common/generation/common_video_model.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/happy_horse_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/happy_horse_video_models.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/mod.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/mod.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p5_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p5_video_models.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/video_models.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p5/seedance_2p5_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p5/seedance_2p5_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_kinovi_batch_count.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_kinovi_batch_count.rs)

</details>



## Purpose and Scope

The Generation Platform serves as the unified backend engine for multimodal AI asset creation within `artcraft-services`, covering video, image, 3D, splat, and audio generation. It coordinates request validation, dynamic credit-based cost estimation, provider routing, secure billing, asynchronous job tracking, and external webhook ingestion.

This platform exposes two primary HTTP endpoint families:
- **`omni_gen`**: Unified endpoints utilized by web sessions (cookies) and internal clients [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:41-87]().
- **`omni_api`**: API-key authenticated endpoints tailored for external developers, featuring URL-based media input ingestion [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:44-111]().

As a parent page, this document outlines the core architecture and high-level request lifecycle. Detailed subsystem implementations are delegated to child pages.

```mermaid
title "Generation Request Lifecycle Architecture"

subgraph "Entrypoints"
  OmniGenRoute["omni_gen_video_generate_handler"]
  OmniApiRoute["omni_api_video_generate_handler"]
end

subgraph "Core Processing"
  Validate["validate_video_request"]
  CostEst["omni_gen_video_cost_handler"]
  Pipeline["run_pipeline_v2"]
end

subgraph "Routing & Providers"
  Builder["GenerateVideoRequestBuilder"]
  Router["RouterProvider"]
end

OmniGenRoute --> Validate
OmniApiRoute --> Validate
Validate --> CostEst
CostEst --> Pipeline
Pipeline --> Builder
Builder --> Router
```

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:41-87()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:44-111()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-84()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:55-90()`

---

## 3.1 Video Generation Pipeline

The video generation subsystem processes text-to-video and image-to-video requests across multiple model families, including Seedance (2.0, 2.5), Kling, Veo, Sora, and Grok. Requests undergo strict parameter hydration and validation via `validate_video_request` before being dispatched through `run_pipeline_v2` [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:55-90]().

The pipeline manages batch limits, keyframe constraints, and reference media bindings without holding database connections open during long-running external inference calls.

For details, see [Video Generation Pipeline](#3.1).

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:51-51()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:55-90()`

---

## 3.2 Image, 3D & Audio Generation

In addition to video, the platform handles diverse generative modalities defined under `CommonModelType` [crates/schema/public/enums/src/common/generation/common_model_type.rs:19-33](). This includes state-of-the-art image synthesis and editing models (GPT Image, Nano Banana, Seedream, Flux, Recraft), 3D mesh and splat endpoints, and audio generation handlers. Each modality supports specific constraint validation and pricing models.

For details, see [Image, 3D & Audio Generation](#3.2).

Sources:
- `crates/schema/public/enums/src/common/generation/common_model_type.rs:19-33()`

---

## 3.3 artcraft_router & Provider Clients

The `artcraft_router` crate acts as the abstraction layer between unified API requests and underlying vendor execution targets [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs:1-76](). Using `GenerateVideoRequestBuilder`, requests are mapped to specific provider modules (`RouterProvider::Artcraft`, `RouterProvider::KinoviWeb`, `RouterProvider::Fal`, `RouterProvider::GrokApi`). Provider clients handle payload serialization, authentication, and response parsing.

For details, see [artcraft_router & Provider Clients](#3.3).

Sources:
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs:1-76()`

---

## 3.4 Cost Estimation & Credits

The billing architecture operates on a credit model where 1 credit equals 1 USD cent (`100 credits = $1.00`) [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs:1-4](). The platform provides real-time pricing quotes via endpoints like `omni_gen_video_cost_handler` and `estimate_video_cost_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-84](). Costs are computed using exact integer or precise floating-point pricing functions that account for resolution, duration, batch size, and reference video input seconds [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs:21-30](). Wallet debits occur synchronously prior to dispatch, with automated refunds issued upon API execution failure.

For details, see [Cost Estimation & Credits](#3.4).

Sources:
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs:1-30()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-84()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs:33-78()`

---

## 3.5 Inference Jobs & Webhooks

Asynchronous generation tasks are tracked in the database using the `generic_inference_jobs` schema (`InferenceModelType`) [crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs:14-29](). Status and progress poll endpoints allow clients to monitor active jobs. Furthermore, webhook handlers process asynchronous success and failure callbacks from external vendors (such as Fal and Beeble), recording debug logs and triggering wallet refunds when necessary.

For details, see [Inference Jobs & Webhooks](#3.5).

Sources:
- `crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs:14-29()`

---

```mermaid
title "Generation Platform Component Mapping"

subgraph "API Layer"
  OmniGen["omni_gen_video_generate_handler"]
  OmniApi["omni_api_video_generate_handler"]
  CostHandler["omni_gen_video_cost_handler"]
end

subgraph "Business Logic & Routing"
  Pipeline["run_pipeline_v2"]
  Builder["GenerateVideoRequestBuilder"]
  SeedanceCost["seedance_2p5_usd_cents"]
end

subgraph "Persistence & Schema"
  InferenceJobs["generic_inference_jobs"]
  ModelTypes["InferenceModelType"]
end

OmniGen --> Pipeline
OmniApi --> Pipeline
CostHandler --> SeedanceCost
Pipeline --> Builder
Builder --> InferenceJobs
InferenceJobs --> ModelTypes
```

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:41-87()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:44-111()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-84()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:55-90()`
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs:1-76()`
- `crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs:14-29()`

---

# Page: Video Generation Pipeline

# Video Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/cost_and_generate_requests/omni_gen_video_cost_and_generate_request.rs](crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/cost_and_generate_requests/omni_gen_video_cost_and_generate_request.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/cost_response/omni_gen_video_cost_response.rs](crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/cost_response/omni_gen_video_cost_response.rs)
- [crates/api_clients/artcraft/artcraft_router/src/api/router_video_model.rs](crates/api_clients/artcraft/artcraft_router/src/api/router_video_model.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/grok_imagine_video_1p5/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/grok_imagine_video_1p5/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/grok_imagine_video_1p5/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/grok_imagine_video_1p5/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/grok_imagine_video_1p5/request.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/grok_imagine_video_1p5/request.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kinovi_batch_tests.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kinovi_batch_tests.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/mod.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/mod.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/video_generation_request.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/video_generation_request.rs)
- [crates/api_clients/rootly_client/src/requests/create_alert/create_alert.rs](crates/api_clients/rootly_client/src/requests/create_alert/create_alert.rs)
- [crates/lib/pager/src/client/pager.rs](crates/lib/pager/src/client/pager.rs)
- [crates/lib/pager/src/client/pager_builder.rs](crates/lib/pager/src/client/pager_builder.rs)
- [crates/lib/pager/src/client/pager_client.rs](crates/lib/pager/src/client/pager_client.rs)
- [crates/lib/pager/src/error/mod.rs](crates/lib/pager/src/error/mod.rs)
- [crates/lib/pager/src/error/pager_error.rs](crates/lib/pager/src/error/pager_error.rs)
- [crates/lib/pager/src/notification/generate_deduplication_key.rs](crates/lib/pager/src/notification/generate_deduplication_key.rs)
- [crates/lib/pager/src/notification/mod.rs](crates/lib/pager/src/notification/mod.rs)
- [crates/lib/pager/src/notification/notification_details.rs](crates/lib/pager/src/notification/notification_details.rs)
- [crates/lib/pager/src/notification/notification_details_builder.rs](crates/lib/pager/src/notification/notification_details_builder.rs)
- [crates/lib/pager/src/notification/notification_urgency.rs](crates/lib/pager/src/notification/notification_urgency.rs)
- [crates/lib/pager/src/worker/pager_worker.rs](crates/lib/pager/src/worker/pager_worker.rs)
- [crates/lib/pager/src/worker/pager_worker_message_queue.rs](crates/lib/pager/src/worker/pager_worker_message_queue.rs)
- [crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs](crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs)
- [crates/schema/public/enums/src/common/generation/common_model_type.rs](crates/schema/public/enums/src/common/generation/common_model_type.rs)
- [crates/schema/public/enums/src/common/generation/common_video_model.rs](crates/schema/public/enums/src/common/generation/common_video_model.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/happy_horse_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/happy_horse_video_models.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/mod.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/mod.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p5_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p5_video_models.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/video_models.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/seedance_2p0_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/seedance_2p0_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/shared_utils/video/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/shared_utils/video/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/shared_utils/video/validate_seedance_2p0_limits.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/shared_utils/video/validate_seedance_2p0_limits.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/shared_utils/video/validate_video_request.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/shared_utils/video/validate_video_request.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/audio/omni_gen_audio_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/audio/omni_gen_audio_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/image/omni_gen_image_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/image/omni_gen_image_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/mesh/omni_gen_mesh_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/mesh/omni_gen_mesh_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/splat/omni_gen_splat_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/splat/omni_gen_splat_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p5/seedance_2p5_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p5/seedance_2p5_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/audio/validate_audio_request.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/audio/validate_audio_request.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/map_router_cost_error.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/map_router_cost_error.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_kinovi_batch_count.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_kinovi_batch_count.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_seedance_2p0_limits.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_seedance_2p0_limits.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_video_request.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_video_request.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_when_image_required.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_when_image_required.rs)
- [crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_common_web_error.rs](crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_common_web_error.rs)
- [crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_status_code_fallback.rs](crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_status_code_fallback.rs)
- [crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/request_debugging_metadata.rs](crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/request_debugging_metadata.rs)
- [crates/service/web/storyteller_web/src/util/text_contains_cjk.rs](crates/service/web/storyteller_web/src/util/text_contains_cjk.rs)

</details>



This page documents the video generation pipeline within `artcraft-services`, covering the unified generation endpoints (`omni_gen` and `omni_api`), request hydration and validation logic, execution via `run_pipeline_v2`, wallet billing, cost estimation, and the supported model families (Seedance, Kling, Veo, Sora, and Grok).

---

## 1. Entry Points & Handlers (`omni_gen` vs `omni_api`)

The video generation platform exposes two primary HTTP endpoints for creating videos:
- **`omni_gen`**: Designed for cookie-authenticated web sessions, API keys, and MCP sessions. Implemented at `omni_gen_video_generate_handler` in `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:41-87`.
- **`omni_api`**: Designed exclusively for API-key-authenticated clients, supporting direct URL-based media inputs (`start_frame_image_url`, `reference_video_urls`, etc.). Implemented at `omni_api_video_generate_handler` in `crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:44-111`.

Both handlers perform initial validation and authentication before delegating to the authoritative shared generation core (`run_authenticated_video_generation`). The `omni_api` handler additionally executes `ingest_url_inputs` to download and register external URLs into user-owned media files before conversion.

```mermaid
graph TD
    A["HttpRequest"] --> B{"Authentication Type"}
    B -->|Cookie/API/MCP| C["omni_gen_video_generate_handler"]
    B -->|API-Key Only| D["omni_api_video_generate_handler"]
    
    C --> E["validate_video_request"]
    D --> F["check_request & validate_video_request"]
    
    D -->|Has URL Inputs| G["ingest_url_inputs"]
    G --> H["to_omni_gen_request"]
    
    E --> I["run_authenticated_video_generation"]
    H --> I
    
    subsource1["Sources: crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:41-87, crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:44-111"]
    style subsource1 fill:none,stroke:none
```

Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:41-87`, `crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:44-111`

---

## 2. Request Validation & Hydration

Before any billing or database-mutating operations occur, incoming requests undergo strict validation to prevent doomed generation states (e.g., requesting a model variant like `grok_imagine_video_1p5` without attaching a required image reference).

- **`validate_video_request`**: Validates prompt lengths, model-specific constraints, and mandatory reference rules across `omni_gen` and `omni_api` payloads [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:51](), [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:59]().
- **`validate_seedance_2p0_limits`**: Specific validation for Seedance 2.0 models, checking prompt length and reference image counts [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/seedance_2p0_multi_function_video_gen_handler.rs:108]().
- **`hydrate_to_router_request`**: Translates high-level API request structs into router-level configuration builders (`GenerateVideoRequestBuilder`), mapping aspect ratios, resolutions, bitrates, and media references [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:42]().

Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:51`, `crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:55-60`, `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-43`, `crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/seedance_2p0_multi_function_video_gen_handler.rs:108`

---

## 3. Pipeline Execution: `run_pipeline_v2`

The core generation pipeline is managed by `run_pipeline_v2` located in `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:55`.

### Architecture & Database Connection Isolation
Because external provider calls (`upload_and_generate`) can take many seconds or minutes, `run_pipeline_v2` deliberately releases the pooled database connection before invoking external APIs. It acquires short-lived pooled connections exclusively for ledger billing and refund writes, preventing database connection pool starvation (`PoolTimedOut`) [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:51-55].

### Provider Mapping & Model Rewriting
The pipeline maps `RouterVideoModel` enums to concrete `RouterProvider` instances (such as `RouterProvider::KinoviWeb`, `RouterProvider::GrokApi`, or `RouterProvider::Fal`) [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:70-90]. It also rewrites specific execution model aliases to their base models while preserving the original model identity for accurate credit pricing [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:106-121].

```mermaid
graph TD
    A["run_pipeline_v2"] --> B["Map RouterVideoModel to RouterProvider"]
    B --> C["Apply Execution Model Aliases"]
    C --> D["Resolve Media Tokens to URLs"]
    D --> E["Build Exec Request via build2"]
    E --> F["Calculate Cost & Bill Wallet"]
    F --> G["Drop Database Pool Connection"]
    G --> H["Invoke External Provider API"]
    H -->|Success| I["Return PipelineResult"]
    H -->|Failure| J["Refund Wallet on Failure"]

    subsource2["Sources: crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:55-136"]
    style subsource2 fill:none,stroke:none
```

Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:31-136`

---

## 4. Cost Estimation & Billing

Cost calculation is handled prior to generation execution via dedicated cost endpoints:
- **`omni_gen_video_cost_handler`**: Estimates costs for authenticated/session users, supporting frontend hints (`estimate_only`) and best-effort reference video probing [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-84]().
- **`estimate_video_cost_handler`**: Public unauthenticated endpoint at `/v1/generate/cost_estimate/video` [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs:33-78]().

### Credit Model
ArtCraft credits directly equal USD cents ($1.00 = 100\text{ credits}$). For high-precision models (such as Seedance 2.0/2.5 families), pricing rates are calculated in centi-cents (hundredths of a cent per second) using integer arithmetic and rounded up to whole cents via `.div_ceil(100)` [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs:14-30].

For Seedance 2.5 Ultra, pricing depends on resolution, output duration, and total reference video input seconds (clamped to `MAX_BILLED_INPUT_SECONDS`). Batch count multiplies the total before rounding [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/cost.rs:7-12].

Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-84`, `crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs:33-78`, `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs:1-30`, `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/cost.rs:7-12`

---

## 5. Supported Model Families

The pipeline routes requests across several major video generation model families defined in `CommonVideoModel` and `RouterVideoModel`:

| Model Family | Key Variants | Supported Resolutions | Max Duration | Special Features |
| :--- | :--- | :--- | :--- | :--- |
| **Seedance** | `Seedance2p0`, `Seedance2p0Fast`, `Seedance2p5`, `Seedance2p5Ultra`, `Seedance2p5Preview`, `Seedance2p0Mini` | 480p, 720p, 1080p, 4K | Up to 30s | Start/end keyframes, image/video/audio references. Video references bill input seconds on top of output duration [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p5_video_models.rs:10-60](). |
| **Kling** | `Kling16Pro`, `Kling21Pro`, `Kling21Master`, `Kling2p5TurboPro`, `Kling2p6Pro`, `Kling3p0Standard`, `Kling3p0Pro` | 720p, 1080p | Standard | High-fidelity motion generation and prompt adherence [crates/schema/public/enums/src/common/generation/common_video_model.rs:30-50](). |
| **Veo & Sora** | `Veo2`, `Veo3`, `Veo3Fast`, `Veo3p1`, `Sora2`, `Sora2Pro` | 720p, 1080p | Standard | Advanced cinematic rendering and multi-reference conditioning [crates/schema/public/enums/src/common/generation/common_video_model.rs:119-142](). |
| **Grok** | `GrokImagineVideo`, `GrokImagineVideo1p5` | Standard | Standard | xAI Grok video integration; v1.5 strictly requires an image input [crates/schema/public/enums/src/common/generation/common_video_model.rs:18-22](). |

Sources: `crates/schema/public/enums/src/common/generation/common_video_model.rs:1-207`, `crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p5_video_models.rs:1-152`, `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs:1-76`

---

# Page: Image, 3D & Audio Generation

# Image, 3D & Audio Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/providers/artcraft/build_common.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/providers/artcraft/build_common.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_2/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_2/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3_fast/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3_fast/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3p1/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3p1/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3p1/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3p1/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3p1_fast/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3p1_fast/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3p1_fast/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/veo_3p1_fast/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/vidu_q3/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/vidu_q3/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/vidu_q3_turbo/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/vidu_q3_turbo/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/first_party/minimax_h3_ultra_cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/first_party/minimax_h3_ultra_cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/first_party/mod.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/first_party/mod.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/mod.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/first_party/minimax_h3/insert_generic_inference_job_for_first_party_minimax_h3_with_apriori_job_token.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/first_party/minimax_h3/insert_generic_inference_job_for_first_party_minimax_h3_with_apriori_job_token.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/first_party/minimax_h3/mod.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/first_party/minimax_h3/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/first_party/mod.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/first_party/mod.rs)
- [crates/schema/public/enums/src/by_table/debug_logs/debug_log_type.rs](crates/schema/public/enums/src/by_table/debug_logs/debug_log_type.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/veo_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/veo_video_models.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/common/generation_debug_logs.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/common/generation_debug_logs.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/common/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/common/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/edit/gemini_25_flash_edit_image_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/edit/gemini_25_flash_edit_image_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/edit/gpt_image_1_edit_image_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/edit/gpt_image_1_edit_image_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/edit/qwen_edit_image_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/edit/qwen_edit_image_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/bytedance_seedream_v4_multi_function_image_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/bytedance_seedream_v4_multi_function_image_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/bytedance_seedream_v4p5_multi_function_image_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/bytedance_seedream_v4p5_multi_function_image_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/gpt_image_1p5_multi_function_image_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/gpt_image_1p5_multi_function_image_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/nano_banana_multi_function_image_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/nano_banana_multi_function_image_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/nano_banana_pro_multi_function_image_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/nano_banana_pro_multi_function_image_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/text/generate_gpt_image_1_text_to_image_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/text/generate_gpt_image_1_text_to_image_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/object/generate_hunyuan_2_0_image_to_3d_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/object/generate_hunyuan_2_0_image_to_3d_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/object/generate_hunyuan_2_1_image_to_3d_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/object/generate_hunyuan_2_1_image_to_3d_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/image/generate_seedance_1_0_lite_image_to_video_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/image/generate_seedance_1_0_lite_image_to_video_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/image/generate_seedance_1_0_pro_image_to_video_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/image/generate_seedance_1_0_pro_image_to_video_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/kling_2p5_turbo_pro_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/kling_2p5_turbo_pro_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/kling_2p6_pro_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/kling_2p6_pro_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/kling_3p0_pro_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/kling_3p0_pro_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/kling_3p0_standard_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/kling_3p0_standard_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/seedance_1p5_pro_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/seedance_1p5_pro_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/sora_2_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/sora_2_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/sora_2_pro_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/sora_2_pro_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/veo_3p1_fast_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/veo_3p1_fast_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/veo_3p1_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/veo_3p1_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/image/omni_api_image_generate_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/image/omni_api_image_generate_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/image/pipeline_v2/run_pipeline_v2.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/image/pipeline_v2/run_pipeline_v2.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/omni_gen_image_generate_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/omni_gen_image_generate_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/pipeline_v2/run_pipeline_v2.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/pipeline_v2/run_pipeline_v2.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/first_party_minimax_h3/enqueue_first_party_minimax_h3_job.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/first_party_minimax_h3/enqueue_first_party_minimax_h3_job.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/first_party_minimax_h3/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/first_party_minimax_h3/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/helpers/write_prompt_records.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/helpers/write_prompt_records.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/beeble/beeble_webhook_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/beeble/beeble_webhook_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_failure/handle_failed_fal_webhook.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_failure/handle_failed_fal_webhook.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/handle_successful_fal_webhook.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/handle_successful_fal_webhook.rs)
- [frontend/apps/artcraft-dashboard/src/components/DebugLogCard.tsx](frontend/apps/artcraft-dashboard/src/components/DebugLogCard.tsx)
- [frontend/apps/artcraft-dashboard/src/types/index.ts](frontend/apps/artcraft-dashboard/src/types/index.ts)

</details>



## Purpose and Scope
This page covers the technical implementation of image generation and editing handlers, 3D mesh/splat/object generation endpoints, audio generation pipelines, and associated cost/billing handlers within `storyteller-web` and `artcraft_router`. It details how user requests flow through OmniGen/OmniAPI or specialized multi-function endpoints, get validated and billed, and are dispatched to upstream providers (such as Fal, Kinovi, or internal first-party workers) before returning results via webhook processors.

---

## 1. Image Generation & Multi-Function Handlers

Image generation is exposed via unified endpoints (`/v1/omni_gen/generate/image` and `/v1/omni_api/generate/image`) as well as dedicated multi-function endpoints (`/v1/generate/image/multi_function/*`). 

### Unified OmniGen / OmniAPI Image Pipeline
The unified image handlers orchestrate idempotency checks, media token resolution, and request hydration before invoking `run_pipeline_v2`.

- **OmniGen Image Handler**: Defined in `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/omni_gen_image_generate_handler.rs:63-142` [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/omni_gen_image_generate_handler.rs:63-142](). It accepts a `Json<OmniGenImageCostAndGenerateRequest>` authenticated via web sessions, API keys, or MCP sessions.
- **OmniAPI Image Handler**: Defined in `crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/image/omni_api_image_generate_handler.rs:62-140` [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/image/omni_api_image_generate_handler.rs:62-140](). It handles API-key authenticated callers and automatically ingests URL inputs via `ingest_url_inputs`.
- **Pipeline Execution (`run_pipeline_v2`)**: Defined in `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/pipeline_v2/run_pipeline_v2.rs:46-110` [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/pipeline_v2/run_pipeline_v2.rs:46-110](). This function calculates costs, debits wallets, writes provider request debug logs, drops the database connection to prevent pool starvation during long-running HTTP requests, and invokes `finalize_and_generate`.

```mermaid
graph TD
    A["HTTP Request"] --> B["omni_gen_image_generate_handler"]
    B --> C["validate_idempotency_token_format"]
    C --> D["lookup_media_files_as_cdn_url_list_and_map"]
    D --> E["hydrate_to_router_request"]
    E --> F["run_pipeline_v2"]
    F --> G["estimate_cost_in_credits"]
    F --> H["attempt_wallet_deduction_else_common_web_error"]
    F --> I["drop(mysql_connection)"]
    I --> J["finalize_and_generate"]
```
*Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/omni_gen_image_generate_handler.rs:47-142` [], `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/pipeline_v2/run_pipeline_v2.rs:46-110` []*

### Multi-Function & Edit Handlers
Specialized endpoints support complex multi-model image workflows (text-to-image, image-to-image, editing, and inpainting):
- **Nano Banana Multi-Function**: `nano_banana_multi_function_image_gen_handler` (`crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/nano_banana_multi_function_image_gen_handler.rs:61-123`) [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/nano_banana_multi_function_image_gen_handler.rs:61-123]().
- **Nano Banana Pro**: `nano_banana_pro_multi_function_image_gen_handler` (`crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/nano_banana_pro_multi_function_image_gen_handler.rs:59-128`) [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/nano_banana_pro_multi_function_image_gen_handler.rs:59-128]().
- **GPT Image 1.5 Multi-Function**: `gpt_image_1p5_multi_function_image_gen_handler` (`crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/gpt_image_1p5_multi_function_image_gen_handler.rs:58-132`) [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/multi_function/gpt_image_1p5_multi_function_image_gen_handler.rs:58-132](). Supports masks and input fidelity controls.
- **GPT Image 1 Edit**: `gpt_image_1_edit_image_handler` (`crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/edit/gpt_image_1_edit_image_handler.rs:54-143`) [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/edit/gpt_image_1_edit_image_handler.rs:54-143]().
- **Gemini 2.5 Flash Edit**: `gemini_25_flash_edit_image_handler` (`crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/edit/gemini_25_flash_edit_image_handler.rs:52-146`) [crates/service/web/storyteller_web/src/http_server/endpoints/generate/image/edit/gemini_25_flash_edit_image_handler.rs:52-146]().

---

## 2. Router Request Builders & Model Mapping

The `artcraft_router` crate abstracts model-specific details. Helper functions like `build_artcraft_omni_image_request` (`crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/providers/artcraft/build_common.rs:26-54`) [crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/providers/artcraft/build_common.rs:26-54]() normalize router builder configurations into unified payload structures.

- **Batch Limits**: `max_batch_count` (`crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/providers/artcraft/build_common.rs:58-63`) [crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/providers/artcraft/build_common.rs:58-63]() enforces model-specific limits (Seedream 5.0 Pro/Ultra accept up to 8 images; other models cap at 4).
- **Provider Routing**: `provider_for_model` (`crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/pipeline_v2/run_pipeline_v2.rs:128-137`) [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/pipeline_v2/run_pipeline_v2.rs:128-137]() maps models like Midjourney and Seedream to `RouterProvider::KinoviWeb`, while routing others to `RouterProvider::Fal`.

---

## 3. 3D Mesh, Splat & Object Endpoints

Object and 3D asset generation (such as Hunyuan 3D 2.0/2.1 and Tripo 3D) are initiated via endpoints like `generate_hunyuan_2_0_image_to_3d_handler` and `generate_hunyuan_2_1_image_to_3d_handler`. 

When asynchronous generation completes, external providers invoke webhooks (`handle_successful_fal_webhook` in `crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/handle_successful_fal_webhook.rs:24-153`) [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/handle_successful_fal_webhook.rs:24-153]().

### Diagram: Fal Webhook Processing for 3D Assets
```mermaid
graph TD
    A["Fal Webhook Payload"] --> B["handle_successful_fal_webhook"]
    B --> C{"Extracted Contents Type"}
    C -- "model_glb" --> D["process_model_glb_payload"]
    C -- "model_mesh" --> E["process_model_mesh_payload"]
    C -- "model_obj" --> F["process_model_obj_payload"]
    C -- "audio" --> G["process_audio_payload"]
    C -- "image / images" --> H["process_image_payload"]
    D --> I["MediaFileInsertBuilder"]
    E --> I
    F --> I
    G --> I
    H --> I
```
*Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/handle_successful_fal_webhook.rs:24-153` []*

- **GLB Priority**: GLB files take precedence over `model_mesh` archives. `process_model_glb_payload` extracts standard and PBR variants alongside cover images (`extracted.thumbnail` or `extracted.rendered_image`).
- **Gaussian Splats**: Triposplat `.ply` files arrive via the `model_mesh` payload handler but are processed as gaussian splat assets rather than meshes (`crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/handle_successful_fal_webhook.rs:138-142`) [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/handle_successful_fal_webhook.rs:138-142]().

---

## 4. Audio Generation & Webhook Processing

Audio generation payloads are ingested via Fal or Beeble webhooks (`beeble_webhook_handler` in `crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/beeble/beeble_webhook_handler.rs:53-156`) [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/beeble/beeble_webhook_handler.rs:53-156]() and routed through `process_audio_payload`.

### Diagram: Beeble Webhook Processing for Audio
```mermaid
graph TD
    A["Beeble Webhook Request (Bytes)"] --> B["beeble_webhook_handler"]
    B --> C["parse_beeble_webhook"]
    C --> D{"BeebleWebhookStatus"}
    D -- "Completed" --> E["handle_completed"]
    D -- "Failed" --> F["handle_failed"]
    E --> G["get_inference_job_by_beeble_id_from_connection"]
    E --> H["process_audio_payload"]
    H --> I["http_download_url_to_bytes"]
    I --> J["sha256_hash_bytes"]
    J --> K["ffprobe_get_info"]
    K --> L["MediaFileInsertBuilder"]
    L --> M["mark_fal_generic_inference_job_successfully_done"]
    F --> N["mark_job_failed_by_token_from_connection"]
```
*Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/beeble/beeble_webhook_handler.rs:53-156` [], `crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/handle_successful_fal_webhook.rs:100-105` []*

- **Webhook Parsing & Verification**: Payloads are parsed into `BeebleWebhookPayload` or `WebhookSuccessData`, matched against job tokens in the database, and logged via `insert_debug_log`.
- **Media Ingestion**: Successful audio/video assets are downloaded, hashed (`sha256_hash_bytes`), inspected with `ffprobe`, and inserted into media storage buckets using `MediaFileInsertBuilder`.

---

## 5. Cost Handlers & Credit Deductions

Credit accounting operates on the rule that `1 credit = 1 USD cent`.
- **Cost Estimation**: The router executes an estimation pass (`estimate_cost_in_credits` in `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/pipeline_v2/run_pipeline_v2.rs:157-172`) [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/pipeline_v2/run_pipeline_v2.rs:157-172]() by cloning the builder, setting the provider to `RouterProvider::Artcraft`, and calling `estimate_cost()`.
- **Wallet Deduction**: `attempt_wallet_deduction_else_common_web_error` (`crates/service/web/storyteller_web/src/billing/wallets/attempt_wallet_deduction.rs`) debits user balances prior to dispatching external inference requests, creating immutable ledger entries tied to the job token.
- **First-Party Minimax H3 Cost**: For first-party models like Minimax H3 Ultra, costs are estimated directly using `estimate_minimax_h3_ultra_cost_usd_cents` (`crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/first_party/minimax_h3_ultra_cost.rs`) [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/first_party/minimax_h3_ultra_cost.rs]() before wallet deduction (`crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/first_party_minimax_h3/enqueue_first_party_minimax_h3_job.rs:89-102`) [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/first_party_minimax_h3/enqueue_first_party_minimax_h3_job.rs:89-102]().
*Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/image/pipeline_v2/run_pipeline_v2.rs:157-172` [], `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/first_party_minimax_h3/enqueue_first_party_minimax_h3_job.rs:89-102` [], `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/first_party/minimax_h3_ultra_cost.rs` []*

---

# Page: artcraft_router & Provider Clients

# artcraft_router & Provider Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/models/omni_gen_video_models.rs](crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/models/omni_gen_video_models.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/providers/artcraft/qwen_edit_2511_angles/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/providers/artcraft/qwen_edit_2511_angles/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_1_6_pro/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_1_6_pro/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_1_6_pro/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_1_6_pro/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_2_1_master/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_2_1_master/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_2_1_pro/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_2_1_pro/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_2_5_turbo_pro/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_2_5_turbo_pro/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_2_6_pro/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_2_6_pro/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_3p0_pro/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_3p0_pro/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_3p0_standard/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_3p0_standard/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_1p0_lite/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_1p0_lite/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_1p0_lite/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_1p0_lite/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_1p5_pro/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_1p5_pro/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/sora_2/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/sora_2/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/sora_2_pro/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/sora_2_pro/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/grok_api/grok_imagine_video_1p5/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/grok_api/grok_imagine_video_1p5/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/grok_api/grok_imagine_video_1p5/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/grok_api/grok_imagine_video_1p5/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/grok_api/grok_imagine_video_1p5/request.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/grok_api/grok_imagine_video_1p5/request.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/happy_horse_1p0/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/happy_horse_1p0/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0_fast/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0_fast/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/draft.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/draft.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5_preview/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5_preview/build.rs)
- [crates/api_clients/grok_api_client/src/api/requests/files/get_file_metadata/get_file_metadata.rs](crates/api_clients/grok_api_client/src/api/requests/files/get_file_metadata/get_file_metadata.rs)
- [crates/api_clients/grok_api_client/src/api/requests/files/upload_file/upload_file.rs](crates/api_clients/grok_api_client/src/api/requests/files/upload_file/upload_file.rs)
- [crates/api_clients/grok_api_client/src/api/requests/images/image_edit/image_edit.rs](crates/api_clients/grok_api_client/src/api/requests/images/image_edit/image_edit.rs)
- [crates/api_clients/grok_api_client/src/api/requests/videos/video_generation/cost.rs](crates/api_clients/grok_api_client/src/api/requests/videos/video_generation/cost.rs)
- [crates/api_clients/grok_api_client/src/api/requests/videos/video_generation/video_generation.rs](crates/api_clients/grok_api_client/src/api/requests/videos/video_generation/video_generation.rs)
- [crates/api_clients/grok_api_client/src/api/requests/videos/video_status/video_status.rs](crates/api_clients/grok_api_client/src/api/requests/videos/video_status/video_status.rs)
- [crates/api_clients/grok_api_client/src/api/types/video_types/video_model.rs](crates/api_clients/grok_api_client/src/api/types/video_types/video_model.rs)
- [crates/api_clients/grok_api_client/src/error/classify_grok_http_error.rs](crates/api_clients/grok_api_client/src/error/classify_grok_http_error.rs)
- [crates/api_clients/grok_api_client/src/error/grok_specific_api_error.rs](crates/api_clients/grok_api_client/src/error/grok_specific_api_error.rs)
- [crates/api_clients/kinovi_web_client/costs_wan_3p0.md](crates/api_clients/kinovi_web_client/costs_wan_3p0.md)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_happy_horse_1p0.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_happy_horse_1p0.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p0.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p0.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p0_fast.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p0_fast.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p0_mini.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p0_mini.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p5.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p5.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p5_preview.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p5_preview.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_image_to_video.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_image_to_video.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_prime_image_to_video.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_prime_image_to_video.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_prime_ref_to_video.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_prime_ref_to_video.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_prime_text_to_video.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_prime_text_to_video.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_ref_to_video.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_ref_to_video.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_text_to_video.rs](crates/api_clients/kinovi_web_client/src/generate/video/generate_wan_3p0_text_to_video.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/mod.rs](crates/api_clients/kinovi_web_client/src/generate/video/mod.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0.rs](crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0.rs)
- [crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0_test_data/01_wan_ref_to_video_without_ref.json](crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0_test_data/01_wan_ref_to_video_without_ref.json)
- [crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0_test_data/02_wan_text_to_video.json](crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0_test_data/02_wan_text_to_video.json)
- [crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0_test_data/03_wan_image_to_video.json](crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0_test_data/03_wan_image_to_video.json)
- [crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0_tests.rs](crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0_tests.rs)
- [crates/api_clients/kinovi_web_client/src/requests/workflow_run_task/workflow_run_task.rs](crates/api_clients/kinovi_web_client/src/requests/workflow_run_task/workflow_run_task.rs)
- [crates/api_clients/kinovi_web_client/src/test_utils/assert_batch_cost.rs](crates/api_clients/kinovi_web_client/src/test_utils/assert_batch_cost.rs)
- [crates/api_clients/kinovi_web_client/src/test_utils/mod.rs](crates/api_clients/kinovi_web_client/src/test_utils/mod.rs)
- [crates/service/job/grok_api_job/src/jobs/video_polling_job/process_job/process_failed_job.rs](crates/service/job/grok_api_job/src/jobs/video_polling_job/process_job/process_failed_job.rs)

</details>



The `artcraft_router` crate and its associated provider client libraries (`kinovi_web_client`, `grok_api_client`, and first-party vendor integration crates) form the abstraction and translation layer between high-level generic generation requests (video, image, audio, 3D assets) and upstream AI provider APIs. The router normalizes input parameters, enforces mismatch mitigation strategies, evaluates cost estimates, and constructs provider-specific wire payloads.

---

## 1. Overview & Workspace Architecture

The generation routing pipeline separates the API request shape from provider implementations. When a client submits a generation request, `artcraft_router` converts generic inputs via builder patterns into provider drafts or execution payloads.

```mermaid
graph TD
    ClientReq["API Request Handler"] --> Router["artcraft_router::generate"]
    Router --> Builder["GenerateVideoRequestBuilder"]
    Builder --> Strategy["RequestMismatchMitigationStrategy"]
    Strategy --> KinoviBuild["providers::kinovi::seedance_2p5::build"]
    Strategy --> ArtcraftBuild["providers::artcraft::kling_1_6_pro::build"]
    KinoviBuild --> KinoviClient["kinovi_web_client::workflow_run_task"]
    ArtcraftBuild --> FirstParty["First-Party Vendor SDKs"]

    subgraph "Code Entity Space"
      Router
      Builder
      Strategy
      KinoviBuild
      KinoviClient
    end
```
**Sources:**
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/build.rs:21-24`()
- `crates/api_clients/kinovi_web_client/src/requests/workflow_run_task/workflow_run_task.rs:18-22`()

---

## 2. Request Builders & Mitigation Strategies

The router handles capability mismatches between user requests and specific model constraints using `RequestMismatchMitigationStrategy`. Builders inspect parameters suchs as aspect ratios, durations, resolutions, and optional reference media.

Supported strategies include:
- `RequestMismatchMitigationStrategy::ErrorOut`: Fails immediately if the model does not support a requested parameter.
- `RequestMismatchMitigationStrategy::PayMoreUpgrade`: Upgrades parameters to the nearest supported tier.
- `RequestMismatchMitigationStrategy::PayLessDowngrade`: Downgrades parameters to fit model limits.

For example, Seedance 2.5 distinguishes between keyframe modality and reference modality (`KinoviSeedance2p5Modality`), ensuring mutually exclusive options fail validation early [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/build.rs:37-42]().

```mermaid
graph TD
    UserRequest["RouterAspectRatio & Resolution"] --> BuilderCheck["GenerateVideoRequestBuilder"]
    BuilderCheck --> Strat{RequestMismatchMitigationStrategy}
    Strat -->|"ErrorOut"| ErrState["ArtcraftRouterError::Client"]
    Strat -->|"PayMoreUpgrade"| UpPlan["Nearest Supported Tier (Upgrade)"]
    Strat -->|"PayLessDowngrade"| DownPlan["Nearest Supported Tier (Downgrade)"]
    UpPlan --> FinalDraft["VideoGenerationDraftOrRequest"]
    DownPlan --> FinalDraft

    subgraph "Code Entity Space"
      BuilderCheck["GenerateVideoRequestBuilder"]
      Strat["RequestMismatchMitigationStrategy"]
      ErrState["ArtcraftRouterError"]
      FinalDraft["VideoGenerationDraftOrRequest"]
    end
```
**Sources:**
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/build.rs:27-100`()
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0/build.rs:24-53`()

---

## 3. Kinovi Web Client & Provider Modules

The `kinovi_web_client` crate encapsulates communications with Kinovi generation endpoints, managing sessions (`KinoviWebSession`) and executing workflow tasks (`workflow_run_task`) [crates/api_clients/kinovi_web_client/src/requests/workflow_run_task/workflow_run_task.rs:18-22]().

### Model-Specific Implementations
- **Seedance 2.5**: Supports keyframe (image-to-video) and reference modes, 480p/720p/1080p resolutions, and input video duration clamping (`MAX_BILLED_INPUT_SECONDS`, `MIN_BILLED_INPUT_SECONDS`) [crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p5.rs:15-24]().
- **Seedance 2.0 & 2.0 Fast/Mini**: Provides multi-resolution pricing tiers, base rates, and reference video surcharges [crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p0.rs:84-109](), [crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p0_fast.rs:80-104]().
- **Happy Horse 1.0**: Maps custom aspect ratios and resolutions (`KinoviHappyHorse1p0OutputResolution`) to wire parameters [crates/api_clients/kinovi_web_client/src/generate/video/generate_happy_horse_1p0.rs:21-47]().
- **Wan 3.0 & Wan 3.0 Prime**: Manages text-to-video, image-to-video, and reference-to-video modalities with dedicated credit calculation tables (`WAN_CREDIT_HUNDREDTHS_PER_SECOND`) [crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0.rs:39-71]().

**Sources:**
- `crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p5.rs:27-74`()
- `crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p0.rs:25-43`()
- `crates/api_clients/kinovi_web_client/src/generate/video/generate_happy_horse_1p0.rs:22-29`()
- `crates/api_clients/kinovi_web_client/src/generate/video/wan_3p0.rs:44-71`()

---

## 4. Grok API Client & Other Vendors

The `grok_api_client` crate handles asynchronous video generation and status polling endpoints [crates/api_clients/grok_api_client/src/api/requests/videos/video_generation/video_generation.rs](). It defines specific video models (`VideoModel`) and error classification middleware to handle transient failures or rate limits from upstream Grok services.

Other vendor directories under `artcraft_router` provide specialized routing logic for first-party models (such as Kling 1.6/2.1/3.0, Sora 2, and Qwen image editing) [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_1_6_pro/cost.rs]().

**Sources:**
- `crates/api_clients/grok_api_client/src/api/requests/videos/video_generation/video_generation.rs`()
- `crates/api_clients/grok_api_client/src/api/types/video_types/video_model.rs`()
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kling_1_6_pro/cost.rs`()

---

## 5. Cost Calculation & Model Enums

Cost estimation is implemented via traits like `KinoviCostCalculatorTrait` [crates/api_clients/kinovi_web_client/src/pricing/kinovi_cost_calculator_trait.rs](), allowing requests to compute generation costs across different pricing tiers (`KinoviPricingTier`, such as Consumer vs. Enterprise).

```rust
pub trait KinoviCostCalculatorTrait {
    type Cost;
    fn calculate_costs(&self, tier: KinoviPricingTier) -> Self::Cost;
}
```

For instance, `KinoviSeedance2p5CostState` bridges router drafts and requests to compute authoritative credit charges and USD cents rounded up [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/cost.rs:18-40]().

The `artcraft_api_defs` crate defines common enums for generation parameters, such as `CommonVideoModel`, `CommonAspectRatio`, `CommonResolution`, and `CommonBitrate` [crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/models/omni_gen_video_models.rs:1-7](). These enums provide a standardized interface for the frontend and other services to interact with the generation platform, abstracting away provider-specific details.

```mermaid
graph TD
    RouterDraft["VideoGenerationDraftRequest"] --> CostState["KinoviSeedance2p5CostState"]
    CostState --> KinoviRequest["GenerateSeedance2p5Request"]
    KinoviRequest -- "calculate_costs(tier)" --> CostEstimate["VideoGenerationCostEstimate"]

    subgraph "Code Entity Space"
      RouterDraft["VideoGenerationDraftRequest"]
      CostState["KinoviSeedance2p5CostState"]
      KinoviRequest["GenerateSeedance2p5Request"]
      CostEstimate["VideoGenerationCostEstimate"]
    end
```
**Sources:**
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p5/cost.rs:18-123`()
- `crates/api_clients/kinovi_web_client/src/generate/video/generate_seedance_2p0_fast.rs:127-167`()
- `crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/models/omni_gen_video_models.rs:1-7`()

---

# Page: Cost Estimation & Credits

# Cost Estimation & Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_tools/postman/collections/ArtCraft API/generate/cost/Estimate Image Cost.request.yaml](_tools/postman/collections/ArtCraft API/generate/cost/Estimate Image Cost.request.yaml)
- [crates/api_clients/artcraft/artcraft_api_defs/src/generate/cost_estimate/estimate_image_cost.rs](crates/api_clients/artcraft/artcraft_api_defs/src/generate/cost_estimate/estimate_image_cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/api/router_image_model.rs](crates/api_clients/artcraft/artcraft_router/src/api/router_image_model.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/generate_image_request_builder.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/generate_image_request_builder.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/image_generation_request.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/image_generation_request.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/providers/artcraft/mod.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_image/providers/artcraft/mod.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/build_common.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/build_common.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp_fast/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp_fast/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp_mini/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp_mini/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp_mini/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp_mini/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bpu/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bpu/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bpu_fast/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bpu_fast/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bpu_mini/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bpu_mini/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bpu_mini/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bpu_mini/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_fast/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_fast/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0_fast/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0_fast/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0_mini/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0_mini/build.rs)
- [crates/schema/public/enums/src/common/generation/common_image_model.rs](crates/schema/public/enums/src/common/generation/common_image_model.rs)
- [crates/schema/public/enums/src/common/generation/common_quality.rs](crates/schema/public/enums/src/common/generation/common_quality.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/image_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/image_models.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p0_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p0_video_models.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/image/estimate_image_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/image/estimate_image_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_fast_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_fast_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_mini_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_mini_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_tests.rs)
- [frontend/libs/api-enums/src/lib/common/generation/CommonImageModel.ts](frontend/libs/api-enums/src/lib/common/generation/CommonImageModel.ts)
- [frontend/libs/api-enums/src/lib/common/generation/CommonQuality.ts](frontend/libs/api-enums/src/lib/common/generation/CommonQuality.ts)
- [frontend/libs/api-enums/src/lib/common/generation/CommonVideoModel.ts](frontend/libs/api-enums/src/lib/common/generation/CommonVideoModel.ts)
- [frontend/libs/api-enums/src/lib/common/generation/index.ts](frontend/libs/api-enums/src/lib/common/generation/index.ts)
- [frontend/libs/components/pricing-modal/src/lib/convert/imageModelToCommonImageModel.ts](frontend/libs/components/pricing-modal/src/lib/convert/imageModelToCommonImageModel.ts)
- [frontend/libs/components/pricing-modal/src/lib/convert/index.ts](frontend/libs/components/pricing-modal/src/lib/convert/index.ts)
- [frontend/libs/components/pricing-modal/src/lib/convert/stringToCommonQuality.ts](frontend/libs/components/pricing-modal/src/lib/convert/stringToCommonQuality.ts)
- [frontend/libs/components/pricing-modal/src/lib/convert/stringToCommonVideoResolution.ts](frontend/libs/components/pricing-modal/src/lib/convert/stringToCommonVideoResolution.ts)
- [frontend/libs/components/pricing-modal/src/lib/convert/videoModelToCommonVideoModel.ts](frontend/libs/components/pricing-modal/src/lib/convert/videoModelToCommonVideoModel.ts)
- [frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal-store.ts](frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal-store.ts)
- [frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal.tsx](frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal.tsx)
- [frontend/libs/components/pricing-modal/src/lib/useImageCostEstimate.ts](frontend/libs/components/pricing-modal/src/lib/useImageCostEstimate.ts)
- [frontend/libs/components/pricing-modal/src/lib/useVideoCostEstimate.ts](frontend/libs/components/pricing-modal/src/lib/useVideoCostEstimate.ts)
- [frontend/libs/tauri-api/src/index.ts](frontend/libs/tauri-api/src/index.ts)
- [frontend/libs/tauri-api/src/lib/artcraft/task_queue/GetTaskQueue.ts](frontend/libs/tauri-api/src/lib/artcraft/task_queue/GetTaskQueue.ts)
- [frontend/libs/tauri-api/src/lib/cost_estimate/EstimateImageCost.ts](frontend/libs/tauri-api/src/lib/cost_estimate/EstimateImageCost.ts)
- [frontend/libs/tauri-api/src/lib/cost_estimate/EstimateVideoCost.ts](frontend/libs/tauri-api/src/lib/cost_estimate/EstimateVideoCost.ts)

</details>



The purpose of this page is to document the cost estimation and credit accounting architecture within `artcraft-services`. It details the fundamental credit model (where 1 credit equals 1 USD cent), per-model cost functions implemented in the router and provider crates, cost estimation HTTP endpoints, and the wallet debit and refund lifecycle.

---

## 1. Credit Model & Currency Equivalence

The platform operates on a unified credit system where credits have a direct fixed peg to United States currency: **100 credits = $1.00 USD**, meaning **1 credit = 1 USD cent**. 

Across provider calculation modules, fractional per-second rates (stored as `f64`) or centi-cent integers (`u64`) are multiplied by generation parameters (duration, resolution scaling factors, and batch size) and rounded according to specific rounding rules before being translated into integer credit values [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0/cost.rs:7-29]().

```mermaid
graph TD
    A["User Request Params"] --> B["Per-Second Rate Lookup"]
    B --> C["Multiplication (Duration × Batch)"]
    C --> D["Resolution-Specific Rounding"]
    D --> E["Integer USD Cents"]
    E --> F["1:1 Credit Conversion"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1.1: Currency conversion pipeline from generation parameters to wallet debits.*

Sources:
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0/cost.rs:7-29` [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0/cost.rs:7-29]()

---

## 2. Per-Model Cost Functions & Calculation Logic

Model generation costs are computed dynamically by inspecting request state structures. Different model families implement custom cost evaluation structs.

### Seedance 2.0 Family Cost Calculation
The base ArtCraft provider for Seedance 2.0 uses `ArtcraftSeedance2p0CostState`, which evaluates resolution tiers (`480p`, `720p`, `1080p`, `4K`), duration in seconds, batch count, and whether video references are attached [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0/cost.rs:30-48]().

```rust
pub struct ArtcraftSeedance2p0CostState {
  pub resolution: CommonResolution,
  pub duration_seconds: u16,
  pub batch_count: u16,
  pub has_video_reference: bool,
}
```
*[crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0/cost.rs:30-35]()*

The function `estimate_cost(&self)` branches based on whether a video reference surcharge applies or if standard resolution pricing is used [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0/cost.rs:50-99](). Similarly, `ArtcraftSeedance2p0FastCostState` implements optimized rates for fast-tier models [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_fast/cost.rs:26-44](). The `ArtcraftSeedance2p0BytePlusMiniCostState` uses a shared pricing function `seedance_2p0_byteplus_mini_usd_cents` for its cost estimation [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp_mini/cost.rs:28-35]().

### Kinovi Integration & Enterprise Costs
When routed through third-party partners like Kinovi, `KinoviSeedance2p0CostState` invokes the underlying `kinovi_web_client` calculator to derive enterprise-discounted credit costs and authoritative USD cents [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0/cost.rs:11-42]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Req[("GenerateVideoRequestBuilder")] --> CostState["ArtcraftSeedance2p0CostState"]
        CostState --> Est["estimate_cost()"]
        Est --> EstRes["VideoGenerationCostEstimate"]
        KinoviCost["KinoviSeedance2p0CostState"] --> Calc["calculate_enterprise_costs()"]
        Calc --> EstRes
        MiniCost["ArtcraftSeedance2p0BytePlusMiniCostState"] --> SharedFn["seedance_2p0_byteplus_mini_usd_cents()"]
        SharedFn --> EstRes
    end

    style Req fill:#fff,stroke:#333,stroke-width:2px
    style EstRes fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2.1: Code entity relationships for video cost estimation state objects.*

Sources:
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0/cost.rs:30-99` [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0/cost.rs:30-99]()
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_fast/cost.rs:26-44` [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_fast/cost.rs:26-44]()
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0/cost.rs:11-42` [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/kinovi/seedance_2p0/cost.rs:11-42]()
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp_mini/cost.rs:28-35` [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_bp_mini/cost.rs:28-35]()

---

## 3. Cost Estimation HTTP Endpoints & Router Integration

Cost estimation endpoints allow clients to query generation expenses prior to initiating a task. These endpoints do not require authentication for viewing estimates and do not mutate wallet balances.

For image generation, `estimate_image_cost_handler` maps incoming API parameters into a `GenerateImageRequestBuilder` with a mitigation strategy of `RequestMismatchMitigationStrategy::PayLessDowngrade` [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/image/estimate_image_cost_handler.rs:35-64]():

```rust
pub async fn estimate_image_cost_handler(
  request: Json<EstimateImageCostRequest>,
) -> Result<Json<EstimateImageCostResponse>, HandlerError> {
  let router_provider = map_provider(request.provider, request.model)?;
  let router_model = map_image_model(request.model)?;
  // ...
  let router_request = GenerateImageRequestBuilder {
    model: router_model,
    provider: router_provider,
    prompt: None, // NB: Prompt is immaterial to cost estimation
    image_inputs: None, // TODO: Only some models charge for this - we'll need to add later.
    resolution: router_resolution,
    aspect_ratio: router_aspect_ratio,
    quality: router_quality,
    image_batch_count: request.image_batch_count,
    request_mismatch_mitigation_strategy: RequestMismatchMitigationStrategy::PayLessDowngrade,
    generation_mode_mismatch_strategy: Some(GenerationModeMismatchStrategy::GenerateAnyway),
    idempotency_token: None,
    horizontal_angle: None,
    vertical_angle: None,
    zoom: None,
  };

  let estimate = router_request.build2()
    .and_then(|dor| dor.estimate_cost())
    .map_err(|e| HandlerError::InvalidInput(format!("{}", e)))?;
  // ...
}
```
*[crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/image/estimate_image_cost_handler.rs:35-74]*()

The `map_provider` and `map_image_model` functions translate the API's `GenerationProvider` and `CommonImageModel` enums into the router's internal `RouterProvider` and `RouterImageModel` types [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/image/estimate_image_cost_handler.rs:116-157]().

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/image/estimate_image_cost_handler.rs:35-74` [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/image/estimate_image_cost_handler.rs:35-74]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/image/estimate_image_cost_handler.rs:116-157` [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/image/estimate_image_cost_handler.rs:116-157]()

---

## 4. Wallet Debits, Transaction Ledgers & Refunds

When a generation request moves from estimation to execution, the backend interfaces with the user's wallet ledger stored in MySQL:
1. **Pre-debit Authorization**: The estimated credit amount is deducted from the user's wallet prior to job queue dispatch.
2. **Job Tracking & Failures**: If an inference job encounters a fatal provider failure, automated refund handlers credit the deducted amount back to the user's wallet.
3. **Testing Assertions**: Comprehensive test harnesses (such as `seedance_2p0_tests.rs` and `seedance_2p0_fast_tests.rs`) drive real endpoints against test databases, verifying exact wallet credit deltas across combinations of resolutions, durations, and batch sizes [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_tests.rs:1-92]() [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_fast_tests.rs:1-89]().

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_tests.rs:1-92` [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_tests.rs:1-92]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_fast_tests.rs:1-89` [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p0/seedance_2p0_fast_tests.rs:1-89]()

---

## 5. Frontend Cost Breakdown & Client Integration

The frontend exposes cost estimators through React hooks and Tauri API bindings. 

- **Tauri Commands**: Desktop API wrappers expose methods such as `EstimateImageCost`, `EstimateVideoCost`, and `EstimateSplatCost` [frontend/libs/tauri-api/src/index.ts:48-50]().
- **UI Components**: The `CostBreakdownModal` queries active model lists (`useSelectedModel`, `useSelectedProviderForModel`) and hooks (`useVideoCostEstimate`, `useImageCostEstimate`, `useSplatCostEstimate`, `useMeshCostEstimate`) to render real-time pricing information in the user's preferred currency [frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal.tsx:64-149]().

```mermaid
graph TD
    Modal["CostBreakdownModal"] --> Store["useCostBreakdownModalStore"]
    Store --> Hook["useVideoCostEstimate / useImageCostEstimate / useSplatCostEstimate / useMeshCostEstimate"]
    Hook --> TauriAPI["Tauri API Command Wrappers"]
    TauriAPI --> Backend["Backend Estimation Endpoint"]

    style Modal fill:#fff,stroke:#333,stroke-width:2px
    style Backend fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 5.1: Frontend-to-backend data flow for interactive pricing modals.*

Sources:
- `frontend/libs/tauri-api/src/index.ts:48-50` [frontend/libs/tauri-api/src/index.ts:48-50]()
- `frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal.tsx:64-149` [frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal.tsx:64-149]()

---

# Page: Inference Jobs & Webhooks

# Inference Jobs & Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sqlx/query-d6dfca49327b2b31078517c5926ae51cc2490b17d8c94a97fefd3decdf8e5664.json](.sqlx/query-d6dfca49327b2b31078517c5926ae51cc2490b17d8c94a97fefd3decdf8e5664.json)
- [crates/api_clients/artcraft/artcraft_api_defs/src/jobs/list_session_jobs.rs](crates/api_clients/artcraft/artcraft_api_defs/src/jobs/list_session_jobs.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/batch_get_inference_job_status.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/batch_get_inference_job_status.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/get_inference_job_status.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/get_inference_job_status.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/job_status.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/job_status.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/list_session_jobs.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/list_session_jobs.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/get/batch_get_media_files.rs](crates/schema/database/mysql_queries/src/queries/media_files/get/batch_get_media_files.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/list/list_media_files_for_elastic_search_backfill_using_cursor.rs](crates/schema/database/mysql_queries/src/queries/media_files/list/list_media_files_for_elastic_search_backfill_using_cursor.rs)
- [crates/schema/database/mysql_queries/src/queries/prompt_context_items/get_first_imageref_for_prompt.rs](crates/schema/database/mysql_queries/src/queries/prompt_context_items/get_first_imageref_for_prompt.rs)
- [crates/schema/database/mysql_queries/src/queries/prompt_context_items/mod.rs](crates/schema/database/mysql_queries/src/queries/prompt_context_items/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs](crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs)
- [crates/schema/public/enums/src/by_table/media_files/media_file_type.rs](crates/schema/public/enums/src/by_table/media_files/media_file_type.rs)
- [crates/service/job/deprecated/inference_job/src/job/job_types/format_conversion/fbx_to_gltf/process_job.rs](crates/service/job/deprecated/inference_job/src/job/job_types/format_conversion/fbx_to_gltf/process_job.rs)
- [crates/service/job/worldlabs_job/src/process_job/process_successful_job.rs](crates/service/job/worldlabs_job/src/process_job/process_successful_job.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/cover_image_links.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/cover_image_links.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_file_cover_image_details.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/media_file_cover_image_details.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/mod.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/weights_cover_image_details.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/weights_cover_image_details.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/utils/estimates/estimate_job_progress.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/utils/estimates/estimate_job_progress.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/helpers/get_media_domain.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/helpers/get_media_domain.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_batch_generated_redux_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_batch_generated_redux_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_prompt_imageref_cover.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_prompt_imageref_cover.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_glb_payload.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_glb_payload.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_mesh_payload.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_mesh_payload.rs)

</details>



## Purpose and Scope
This page details the implementation of generic inference job tracking, HTTP status and progress polling endpoints, and external webhook ingestion pipelines (specifically Fal and Beeble) within `artcraft-services`. It covers how asynchronous generation tasks are requested, tracked across states, estimated for UI progress bars, resolved via webhooks, and mapped to media file assets.

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs` [1-123]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs` [1-148]()

---

## 1. Generic Inference Job Tracking & State Architecture

Inference jobs are stored centrally in the `generic_inference_jobs` table. The backend exposes status checking primitives that abstract over multiple downstream provider integrations (Fal, Kinovi, Grok, internal worker models, etc.). Jobs move through state machines defined by `JobStatusPlus`, supporting states like `Pending`, `Started`, `AttemptFailed`, `CompleteSuccess`, `CompleteFailure`, `Dead`, `CancelledByUser`, and `CancelledBySystem`.

### Job Status Query & Handler Mapping
The HTTP API provides three main routes for querying job states:
1. Session-based listing (`/v1/jobs/session`) (`[crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs:35-59]()`)
2. Single-job status (`/v1/jobs/job/{token}`) (`[crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs:136-153]()`)
3. Batch-job status (`/v1/jobs/batch`) (`[crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs:141-158]()`)

```mermaid
graph TD
    Client[ClientHTTP] -->|GET /v1/jobs/session| ListHandler[list_session_jobs_handler]
    Client -->|GET /v1/jobs/job/{token}| GetHandler[get_inference_job_status_handler]
    Client -->|GET /v1/jobs/batch| BatchHandler[batch_get_inference_job_status_handler]

    ListHandler -->|list_session_jobs_from_connection| MySQL[(MySQL generic_inference_jobs)]
    GetHandler -->|get_inference_job_status| MySQL
    BatchHandler -->|batch_get_inference_job_status| MySQL

    ListHandler -->|write_job_keepalives| Redis[(Redis Keepalive Pool)]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Client,MySQL,Redis default;
```
*Diagram 1: Code entity and database interaction topology for inference job status polling endpoints.*

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs` [35-123]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs` [136-163]()
- `crates/schema/database/mysql_queries/src/queries/generic_inference/web/get_inference_job_status.rs` [24-35]()

---

## 2. Status & Progress Endpoints

### Polling & Downsampling
The session jobs endpoint (`[crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs:35-123]`) retrieves jobs associated with the current user's session or anonymous visitor tracking token (`avt_token`) over the last 36 hours. To prevent excessively large payloads, successful audio results are retained while other completed successful items can be downsampled.

### Progress Percentage Estimation
Because external inference providers do not always stream fine-grained progress metrics, `artcraft-services` computes a deterministic progress estimation (`[crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/utils/estimates/estimate_job_progress.rs:30-104]()`) based on job categories and elapsed wall-clock time (`database_clock` minus `maybe_first_started_at`).

```mermaid
graph TD
    JobInput[GenericInferenceJobStatus] --> CheckStatus{JobStatusPlus}
    CheckStatus -->|Pending / AttemptFailed| Return0["Return 0%"]
    CheckStatus -->|CompleteSuccess / Dead / Cancelled| Return100["Return 100%"]
    CheckStatus -->|Started| CalcDuration["Calculate Elapsed Duration"]

    CalcDuration --> MatchCat{InferenceCategory}
    MatchCat -->|TextToSpeech| EstTTS["TTS Avg: 7s"]
    MatchCat -->|VoiceConversion| EstVC["VC Avg: 90s"]
    MatchCat -->|ImageGeneration| EstImg["Image Gen Avg: 70s"]
    MatchCat -->|Workflow| EstWorkflow["Comfy Workflow Estimate"]

    EstTTS --> Clamp["Clamp to max 95% until complete"]
    EstVC --> Clamp
    EstImg --> Clamp
    EstWorkflow --> Clamp

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class JobInput,CheckStatus,MatchCat,Clamp default;
```
*Diagram 2: Flow of progress percentage estimation for active inference jobs.*

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/utils/estimates/estimate_job_progress.rs` [30-104]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs` [50-117]()

---

## 3. Webhook Success & Failure Processing (Fal & Beeble)

When third-party generators complete an inference request, they post payloads back to webhook endpoints managed by `storyteller-web`. These payloads are parsed and mapped into media assets and database records.

### Model Mesh & GLB Payload Processing
For 3D object generation tasks (e.g., Hunyuan 3D, TripoSplat), webhooks deliver model mesh data (`ModelMeshData`) or GLB packages (`ModelGlbData`). 
- **Download & Retries**: Files are downloaded via `http_download_url_to_bytes` with an automatic retry if the payload length is suspiciously small (`[crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_mesh_payload.rs:128-148]()`).
- **Metadata Resolution**: Mime types are resolved inspecting magic bytes first, followed by Fal headers and filename extensions (`[crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_mesh_payload.rs:150-165]()`).
- **Storage & Media Record Creation**: The file is uploaded to the public bucket using generated bucket paths, and a media record is inserted via `MediaFileInsertBuilder` (`[crates/service/job/worldlabs_job/src/process_job/process_successful_job.rs:92-135]()`).
- **Cover Images & Fallbacks**: Preprocessed segmentation images or thumbnails are attached as cover images. If absent, the system falls back to the prompt's image reference (`try_to_attach_prompt_imageref_cover`) (`[crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_mesh_payload.rs:50-65]()`).

```mermaid
graph TD
    FalWebhook[Fal Webhook] --> FalProcessSuccess[handle_successful_fal_webhook]
    FalProcessSuccess --> ModelMeshData{ModelMeshData}
    ModelMeshData -->|ModelMesh/ModelObj| ProcessMesh[process_model_mesh_payload]
    ModelMeshData -->|ModelGlb| ProcessGlb[process_model_glb_payload]

    ProcessMesh --> DownloadMesh[http_download_url_to_bytes]
    ProcessGlb --> DownloadGlb[http_download_url_to_bytes]

    DownloadMesh --> ResolveMetadata[resolve_file_metadata_with_file_name]
    DownloadGlb --> ResolveMetadata

    ResolveMetadata --> UploadToBucket[Public Bucket Upload]
    UploadToBucket --> MediaFileInsert[MediaFileInsertBuilder]
    MediaFileInsert --> MySQL[(MySQL media_files)]

    ProcessMesh --> AttachCoverImage[try_to_attach_preprocessed_image]
    ProcessMesh --> AttachPromptImageRef[try_to_attach_prompt_imageref_cover]
    ProcessGlb --> AttachThumbnail[try_to_attach_thumbnail]
    AttachThumbnail --> AttachCoverImage
    ProcessGlb --> AttachPromptImageRef

    AttachCoverImage --> MySQL
    AttachPromptImageRef --> MySQL

    MediaFileInsert --> MarkJobDone[mark_generic_inference_job_successfully_done_by_token]
    MarkJobDone --> MySQL

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class FalWebhook,MySQL default;
```
*Diagram 3: Data flow for processing Fal webhooks for model mesh and GLB payloads.*

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_mesh_payload.rs` [26-168]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_glb_payload.rs` [73-169]()
- `crates/service/job/worldlabs_job/src/process_job/process_successful_job.rs` [27-165]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/mod.rs` [1-12]()
- `crates/schema/database/mysql_queries/src/queries/prompt_context_items/get_first_imageref_for_prompt.rs` [1-12]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_prompt_imageref_cover.rs` [1-12]()

---

## 4. Debug Logs, Keepalives & Operational Error Handling

- **Redis Keepalives**: For non-premium users, frontend polling triggers keepalive checks. The list session handler extracts records requiring keepalive (`is_keepalive_required`) and calls `write_job_keepalives` to refresh Redis TTL entries (`[crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs:113-118]`).
- **Fail-Open Strategy**: Secondary variant uploads (such as PBR-textured GLB variants or auxiliary thumbnails) fail open: if a secondary asset upload fails, a warning is logged, an alert is dispatched via `Pager`, and the primary generation job succeeds rather than failing the entire user request (`[crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_glb_payload.rs:133-148]()`).
- **Failure Categories**: Permanent and transient failures populate `maybe_failure_category` (`FrontendFailureCategory`) to allow frontend clients to render localized error messages (`[crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs:110-112]()`).

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs` [113-118]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_glb_payload.rs` [133-148]()
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs` [110-117]()

---

# Page: Background Jobs, CLIs & Operational Tooling

# Background Jobs, CLIs & Operational Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_gif_preview.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_gif_preview.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_webp_preview.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_webp_preview.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs](crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/run_thumbnail_ffmpeg.rs](crates/lib/ffmpeg_utils/src/ffmpeg/run_thumbnail_ffmpeg.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/webp_ffmpeg_binary.rs](crates/lib/ffmpeg_utils/src/ffmpeg/webp_ffmpeg_binary.rs)
- [crates/service/job/video_thumbnail_job/Cargo.toml](crates/service/job/video_thumbnail_job/Cargo.toml)
- [crates/service/job/video_thumbnail_job/README.md](crates/service/job/video_thumbnail_job/README.md)
- [crates/service/job/video_thumbnail_job/config/video-thumbnail-job.development.env](crates/service/job/video_thumbnail_job/config/video-thumbnail-job.development.env)
- [crates/service/job/video_thumbnail_job/src/job/main_loop.rs](crates/service/job/video_thumbnail_job/src/job/main_loop.rs)
- [crates/service/job/video_thumbnail_job/src/job/memory_monitor.rs](crates/service/job/video_thumbnail_job/src/job/memory_monitor.rs)
- [crates/service/job/video_thumbnail_job/src/job/mod.rs](crates/service/job/video_thumbnail_job/src/job/mod.rs)
- [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs](crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs)
- [crates/service/job/video_thumbnail_job/src/job_dependencies.rs](crates/service/job/video_thumbnail_job/src/job_dependencies.rs)
- [crates/service/job/video_thumbnail_job/src/main.rs](crates/service/job/video_thumbnail_job/src/main.rs)
- [crates/service/job/video_thumbnail_job/src/startup/mod.rs](crates/service/job/video_thumbnail_job/src/startup/mod.rs)

</details>





This page provides a high-level overview of asynchronous background workers, production command-line interfaces (CLIs), observability integrations, metrics dashboards, and deployment packaging within the `artcraft-services` monorepo. 

For deep technical dives into specific operational subsystems, refer to the child pages:
- [Job Services](#4.1) — Details on `video_thumbnail_job`, `seedance2_pro_job`, and helper libraries.
- [Production CLIs](#4.2) — Details on `support-tool`, backfill scripts, and maintenance utilities.
- [Observability: Logging, Pager & Metrics](#4.3) — Details on tracing, NewRelic, Rootly alerts, and Datadog dashboards.
- [Deployment & CI](#4.4) — Details on container builds, GitHub Actions, Netlify, and exclusion ban lists.

```mermaid
graph TD
    subgraph "Job Services"
        VTJ["video-thumbnail-job<br><i>crates/service/job/video_thumbnail_job</i>"]
        S2J["seedance2-pro-job<br><i>crates/service/job/seedance2_pro_job</i>"]
    end

    subgraph "Operational Tooling"
        ST["support-tool<br><i>crates/cli/production/support-tool</i>"]
        DB["db-backfill / db-cleanup<br><i>crates/cli/production/</i>"]
    end

    subgraph "Data & Infra"
        DBPool[("(MySqlPool)<br><i>sqlx::MySqlPool</i>")]
        Bucket["LegacyBucketClient<br><i>cloud_storage</i>"]
        PagerClient["Pager<br><i>pager::client::pager</i>"]
    end

    VTJ --> DBPool
    VTJ --> Bucket
    VTJ --> PagerClient
    ST --> DBPool
```
Sources: `crates/service/job/video_thumbnail_job/src/main.rs:47-198`, `crates/cli/production/support-tool/src/commands/run.rs:1-42`

---

## 4.1 Job Services

Asynchronous background jobs run independently of the core `storyteller-web` HTTP monolith to handle heavy tasks such as video thumbnail generation, external API provider synchronization, and user spend analytics aggregation. These services bootstrap database connections via `sqlx` and poll internal tables for pending work items.

The `video-thumbnail-job` worker demonstrates this architecture by consuming video assets from S3-compatible buckets, invoking `ffmpeg` via blocking threads to extract frames and build previews, and updating state back into MySQL [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:32-154](). Workers incorporate dedicated retry caching, exponential backoff, memory monitoring (`cgroup` v2 inspection), and sharding support (`NUMBER_OF_SHARDS` / `SHARD_INDEX`) to distribute load across multi-pod Kubernetes deployments [crates/service/job/video_thumbnail_job/src/main.rs:106-163](). The `ffmpeg_utils` crate provides helper functions like `ffmpeg_video_first_frame_to_jpg_thumbnail`, `ffmpeg_video_gif_preview`, and `ffmpeg_video_webp_preview` for media processing [crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs:1-8]().

```mermaid
graph TD
    Main["main()<br><i>video_thumbnail_job/src/main.rs</i>"] --> ML["main_loop()<br><i>job/main_loop.rs</i>"]
    ML --> Batch["run_batch_cycle()<br><i>job/main_loop.rs</i>"]
    Batch --> ListQ["list_video_media_files_without_thumbnails_for_job()<br><i>mysql_queries</i>"]
    Batch --> Proc["process_single_media_file()<br><i>job/process_single_media_file.rs</i>"]
    Proc --> Down["download_video()"]
    Proc --> FFM_JPG["spawn_blocking(ffmpeg_video_first_frame_to_jpg_thumbnail)<br><i>ffmpeg_utils/ffmpeg_video_first_frame_to_jpg_thumbnail.rs</i>"]
    Proc --> FFM_GIF["spawn_blocking(ffmpeg_video_gif_preview)<br><i>ffmpeg_utils/ffmpeg_video_gif_preview.rs</i>"]
    Proc --> FFM_WEBP["spawn_blocking(ffmpeg_video_webp_preview)<br><i>ffmpeg_utils/ffmpeg_video_webp_preview.rs</i>"]
    Proc --> Up["LegacyBucketClient::upload_filename()<br><i>cloud_storage</i>"]
```
Sources: `crates/service/job/video_thumbnail_job/src/main.rs:47-198`, `crates/service/job/video_thumbnail_job/src/job/main_loop.rs:21-121`, `crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:32-154`, `crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs:1-9`, `crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs:1-12`, `crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_gif_preview.rs:1-12`, `crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_webp_preview.rs:1-12`

For details, see [Job Services](#4.1).

---

## 4.2 Production CLIs

Operational tasks, data migrations, safety backfills, and direct vendor inspection utilities are structured as standalone binary crates housed under `crates/cli/production/`. 

The primary administrative binary is `support-tool`, which provides a structured command hierarchy for interacting with external generation platforms (such as the direct Kinovi API or the internal Omni API) and running support audits [crates/cli/production/support-tool/src/commands/run.rs:15-32](). Argument normalization allows underscores to be omitted in subcommand inputs, easing operational friction during incident response [crates/cli/production/support-tool/AGENTS.md:37-38](). Other CLI targets handle Elasticsearch index re-indexing, bulk database cleanups, and development environment data seeding.

For details, see [Production CLIs](#4.2).

Sources: `crates/cli/production/support-tool/src/commands/run.rs:1-42`, `crates/cli/production/support-tool/AGENTS.md:1-75`

---

## 4.3 Observability: Logging, Pager & Metrics

Reliability across background workers and HTTP APIs is maintained via structured logging (`easyenv`, `log`), distributed trace identifiers, and automated alerting integrations. 

Critical infrastructure failures invoke the internal `pager` crate, spawning dedicated OS threads (`std::thread::spawn`) to execute blocking condition-variable loops (`pager_worker.run()`) without starving the `tokio` asynchronous runtime [crates/service/job/video_thumbnail_job/src/main.rs:165-175](). Metrics emission integrates with Datadog dashboards located in `_metrics/`, while APM tracing leverages vendor SDKs like NewRelic. The `JobStats` struct [crates/service/job/video_thumbnail_job/src/job_dependencies.rs:5]() tracks success and failure counts for jobs, which can be used for metrics.

For details, see [Observability: Logging, Pager & Metrics](#4.3).

Sources: `crates/service/job/video_thumbnail_job/src/main.rs:165-175`, `crates/service/job/video_thumbnail_job/src/job/alert_on_error.rs:1-20`, `crates/service/job/video_thumbnail_job/src/job_dependencies.rs:5`

---

## 4.4 Deployment & CI

Containerization and continuous delivery workflows orchestrate the compilation, packaging, and publishing of Rust microservices, job runners, and frontend assets.

Dockerfiles build container images using workspace-level dependency acceleration (`workspace-build-acceleration` via cargo-hakari) [crates/service/job/video_thumbnail_job/Cargo.toml:19-20](). GitHub Actions workflows handle CI testing, semantic tagging, and registry publishing, while Netlify manages frontend SPA deployments. Strict binary inclusion and exclusion lists (`includes/` and `container_includes`) prevent unauthorized code or secrets from leaking into production artifacts.

For details, see [Deployment & CI](#4.4).

Sources: `crates/service/job/video_thumbnail_job/Cargo.toml:1-51`

---

# Page: Job Services

# Job Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sqlx/query-1703bc63ce65d98cbcad81d515cbcf211a943c533e38e887d2c12713c78b687d.json](.sqlx/query-1703bc63ce65d98cbcad81d515cbcf211a943c533e38e887d2c12713c78b687d.json)
- [crates/lib/concurrency/Cargo.toml](crates/lib/concurrency/Cargo.toml)
- [crates/lib/concurrency/src/lib.rs](crates/lib/concurrency/src/lib.rs)
- [crates/lib/concurrency/src/relaxed_atomic_bool.rs](crates/lib/concurrency/src/relaxed_atomic_bool.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_gif_preview.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_gif_preview.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_webp_preview.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_webp_preview.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs](crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/run_thumbnail_ffmpeg.rs](crates/lib/ffmpeg_utils/src/ffmpeg/run_thumbnail_ffmpeg.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/webp_ffmpeg_binary.rs](crates/lib/ffmpeg_utils/src/ffmpeg/webp_ffmpeg_binary.rs)
- [crates/schema/config/rootly_config/src/services.rs](crates/schema/config/rootly_config/src/services.rs)
- [crates/schema/database/mysql_queries/src/errors/database_query_error.rs](crates/schema/database/mysql_queries/src/errors/database_query_error.rs)
- [crates/service/job/seedance2_pro_job/Cargo.toml](crates/service/job/seedance2_pro_job/Cargo.toml)
- [crates/service/job/seedance2_pro_job/src/http_server/endpoints/health_check_handler.rs](crates/service/job/seedance2_pro_job/src/http_server/endpoints/health_check_handler.rs)
- [crates/service/job/seedance2_pro_job/src/http_server/http_server_shared_state.rs](crates/service/job/seedance2_pro_job/src/http_server/http_server_shared_state.rs)
- [crates/service/job/seedance2_pro_job/src/http_server/run_http_server.rs](crates/service/job/seedance2_pro_job/src/http_server/run_http_server.rs)
- [crates/service/job/seedance2_pro_job/src/job_dependencies.rs](crates/service/job/seedance2_pro_job/src/job_dependencies.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/character_polling_job/character_polling_main_loop.rs](crates/service/job/seedance2_pro_job/src/jobs/character_polling_job/character_polling_main_loop.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/credits_checking_job/credits_checking_main_loop.rs](crates/service/job/seedance2_pro_job/src/jobs/credits_checking_job/credits_checking_main_loop.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/credits_checking_job/mod.rs](crates/service/job/seedance2_pro_job/src/jobs/credits_checking_job/mod.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/mod.rs](crates/service/job/seedance2_pro_job/src/jobs/mod.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_polling_job/order_polling_main_loop.rs](crates/service/job/seedance2_pro_job/src/jobs/order_polling_job/order_polling_main_loop.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/order_processing_main_loop.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/order_processing_main_loop.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_image_job.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_image_job.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_video_job.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_video_job.rs)
- [crates/service/job/seedance2_pro_job/src/main.rs](crates/service/job/seedance2_pro_job/src/main.rs)
- [crates/service/job/video_thumbnail_job/Cargo.toml](crates/service/job/video_thumbnail_job/Cargo.toml)
- [crates/service/job/video_thumbnail_job/README.md](crates/service/job/video_thumbnail_job/README.md)
- [crates/service/job/video_thumbnail_job/config/video-thumbnail-job.development.env](crates/service/job/video_thumbnail_job/config/video-thumbnail-job.development.env)
- [crates/service/job/video_thumbnail_job/src/http_server/run_http_server.rs](crates/service/job/video_thumbnail_job/src/http_server/run_http_server.rs)
- [crates/service/job/video_thumbnail_job/src/job/main_loop.rs](crates/service/job/video_thumbnail_job/src/job/main_loop.rs)
- [crates/service/job/video_thumbnail_job/src/job/memory_monitor.rs](crates/service/job/video_thumbnail_job/src/job/memory_monitor.rs)
- [crates/service/job/video_thumbnail_job/src/job/mod.rs](crates/service/job/video_thumbnail_job/src/job/mod.rs)
- [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs](crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs)
- [crates/service/job/video_thumbnail_job/src/job_dependencies.rs](crates/service/job/video_thumbnail_job/src/job_dependencies.rs)
- [crates/service/job/video_thumbnail_job/src/main.rs](crates/service/job/video_thumbnail_job/src/main.rs)
- [crates/service/job/video_thumbnail_job/src/startup/mod.rs](crates/service/job/video_thumbnail_job/src/startup/mod.rs)

</details>



### Purpose and Scope
The `artcraft-services` monorepo includes a suite of dedicated background worker services located under `crates/service/job/` [build/service_cpu.Dockerfile:136-150](). These asynchronous binaries operate independently from the main `storyteller-web` Actix-web HTTP monolith, handling high-latency, compute-heavy, or polling-based tasks such as video thumbnail generation, external third-party generation polling (`seedance2_pro_job`), spend analytics aggregation (`user_spend_analytics_job`), and provider-specific synchronization (Worldlabs, Grok, email delivery, and Elasticsearch indexing).

---

## 1. Background Job Architecture & Common Helpers

Background job binaries share a common startup pattern using the `bootstrap` crate [crates/service/job/video_thumbnail_job/src/main.rs:50-55](), MySQL connection pooling via `sqlx` [crates/service/job/video_thumbnail_job/src/main.rs:66-69](), S3-compatible cloud storage operations via `LegacyBucketClient` [crates/service/job/video_thumbnail_job/src/main.rs:95-103](), and centralized telemetry/alerting via the `pager` library.

Shared primitives in `jobs_common` manage cross-job concerns, most notably `JobStats` for incrementing operational success and failure metrics [crates/service/job/video_thumbnail_job/src/main.rs:178]().

```mermaid
graph TD
    sub5["Bootstrap & Environment"]
    sub5 -->|calls| fn_bootstrap["bootstrap::bootstrap"]
    sub5 -->|reads env| fn_env["easyenv::get_env_*"]

    sub6["Storage & Persistence"]
    sub6 -->|connects| db_pool["sqlx::MySqlPool"]
    sub6 -->|manages| s3_client["LegacyBucketClient"]

    sub7["Job Binaries"]
    sub7 --> bin_thumb["video-thumbnail-job"]
    sub7 --> bin_seedance["seedance2-pro-job"]
    sub7 --> bin_spend["user-spend-analytics-job"]

    bin_thumb --> fn_bootstrap
    bin_seedance --> fn_bootstrap
    bin_spend --> db_pool

    style fn_bootstrap fill:#none,stroke:#333,stroke-width:2px
    style db_pool fill:#none,stroke:#333,stroke-width:2px
    style bin_thumb fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: Architectural mapping of common initialization and infrastructure crates used by background workers.*

Sources: [crates/service/job/video_thumbnail_job/src/main.rs:48-103](), [crates/service/job/seedance2_pro_job/src/main.rs:75-128](), [build/service_cpu.Dockerfile:136-150]()

---

## 2. Video Thumbnail Job (`video_thumbnail_job`)

The `video-thumbnail-job` binary polls the database for video media files lacking thumbnails, downloads them from object storage, processes preview frames using `ffmpeg`, and uploads generated previews back to the S3 bucket [crates/service/job/video_thumbnail_job/src/main.rs:48-198](), [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:32-154]().

### Main Loop & Batch Processing
The execution begins in `main()` which sets up the MySQL pool, configures worker concurrency, initializes `RetryBackoff`, and spawns the main polling loop (`main_loop`) [crates/service/job/video_thumbnail_job/src/main.rs:48-198](), [crates/service/job/video_thumbnail_job/src/job/main_loop.rs:21-53]().

```rust
// Core batch cycle iteration
async fn run_batch_cycle(deps: &JobDependencies, retry_cache: &mut RetryBackoff) -> anyhow::Result<u64>
```
* `run_batch_cycle` queries pages of media files without thumbnails via `list_video_media_files_without_thumbnails_for_job` [crates/service/job/video_thumbnail_job/src/job/main_loop.rs:57-74]().
* Files are filtered by optional sharding parameters (`NUMBER_OF_SHARDS`, `SHARD_INDEX`) and checked against the `RetryBackoff` cache [crates/service/job/video_thumbnail_job/src/job/main_loop.rs:90-94](), [crates/service/job/video_thumbnail_job/src/job/main_loop.rs:138]().
* `process_page` processes tasks concurrently up to `worker_config.concurrency` using `buffer_unordered` [crates/service/job/video_thumbnail_job/src/job/main_loop.rs:126-151]().

### Thumbnail Generation Pipeline
For each eligible video file, `process_single_media_file` executes the following steps [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:32-154]():
1. **Download:** Downloads the source video into a temporary directory managed by `TempDir` [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:46-54]().
2. **JPG First Frame:** Extracts the first frame as a static JPEG preview using `ffmpeg_video_first_frame_to_jpg_thumbnail` [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:65-83]() and uploads with suffix `VIDEO_STATIC_JPG_THUMBNAIL_SUFFIX` [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:87-97]().
3. **Animated GIF Preview:** Generates an animated GIF preview using `ffmpeg_video_gif_preview` (retained for legacy macOS Catalina support) [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:99-129]().
4. **Animated WebP Preview:** Generates an animated WebP preview using `ffmpeg_video_webp_preview` (Thumbnail Version 2 standard) [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:131-154]().

```mermaid
graph TD
    db_query["list_video_media_files_without_thumbnails_for_job"] -->|media files batch| filter_shard["Shard & Retry Filter"]
    filter_shard -->|eligible files| process_page_fn["process_page()"]
    process_page_fn -->|concurrency buffer| download_vid["process_single_media_file()"]

    download_vid -->|TempDir storage| ffmpeg_jpg["ffmpeg_video_first_frame_to_jpg_thumbnail"]
    download_vid -->|TempDir storage| ffmpeg_gif["ffmpeg_video_gif_preview"]
    download_vid -->|TempDir storage| ffmpeg_webp["ffmpeg_video_webp_preview"]

    ffmpeg_jpg --> upload_s3["LegacyBucketClient::upload_filename"]
    ffmpeg_gif --> upload_s3
    ffmpeg_webp --> upload_s3

    upload_s3 -->|success / failure| retry_cache["RetryBackoff Record"]

    style db_query fill:#none,stroke:#333,stroke-width:2px
    style process_page_fn fill:#none,stroke:#333,stroke-width:2px
    style download_vid fill:#none,stroke:#333,stroke-width:2px
    style upload_s3 fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: Execution flow of `video-thumbnail-job` bridging database queries to FFmpeg processing and S3 uploads.*

Sources: [crates/service/job/video_thumbnail_job/src/main.rs:47-198](), [crates/service/job/video_thumbnail_job/src/job/main_loop.rs:21-170](), [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:32-154]()

---

## 3. Seedance 2 Pro Job (`seedance2_pro_job`)

The `seedance2-pro-job` binary orchestrates asynchronous video generation orders via third-party providers (Kinovi / Volcengine / BytePlus) [crates/service/job/seedance2_pro_job/src/main.rs:75-191](). It uses a multi-threaded producer-consumer architecture communicating through an in-memory hand-off structure named `OrderReconciler` [crates/service/job/seedance2_pro_job/src/main.rs:185]().

### Producer-Consumer Loop Structure
*   **`order_polling_main_loop` (Producer):** Periodically queries non-terminal `KinoviWeb` jobs from the database (`list_pending_kinovi_web_video_jobs`), walks Kinovi's remote order list newest-first (`walk_orders`), and stages completed or failed orders into the shared `OrderReconciler` [crates/service/job/seedance2_pro_job/src/jobs/order_polling_job/order_polling_main_loop.rs:42-174]().
*   **`order_processing_main_loop` (Consumer):** Pulls staged finished orders from `OrderReconciler`, downloads the resulting media files using `download_client`, uploads them to S3 storage, and updates database state.
*   **Support Loops:** Includes supplementary background loops like `character_polling_main_loop` and `credits_checking_main_loop` [crates/service/job/seedance2_pro_job/src/main.rs:31-34]().

```mermaid
graph TD
    db_pending["list_pending_kinovi_web_video_jobs"] --> poll_loop["order_polling_main_loop"]
    poll_loop -->|poll_orders API| kinovi_api["Kinovi Web Client"]
    kinovi_api -->|order status complete| reconciler["OrderReconciler (Producer-Consumer Hand-off)"]

    reconciler --> process_loop["order_processing_main_loop"]
    process_loop -->|download CDN media| s3_upload["LegacyBucketClient Upload"]
    s3_upload --> db_complete["Update Database Job Status"]

    style poll_loop fill:#none,stroke:#333,stroke-width:2px
    style reconciler fill:#none,stroke:#333,stroke-width:2px
    style process_loop fill:#none,stroke:#333,stroke-width:2px
    style kinovi_api fill:#none,stroke:#333,stroke-width:2px
```
*Figure 3: Data flow between `order_polling_main_loop`, `OrderReconciler`, and `order_processing_main_loop` in `seedance2_pro_job`.*

Sources: [crates/service/job/seedance2_pro_job/src/main.rs:31-191](), [crates/service/job/seedance2_pro_job/src/jobs/order_polling_job/order_polling_main_loop.rs:42-174]()

---

## 4. Analytics & Specialty Jobs

In addition to thumbnail generation and seedance processing, the monorepo compiles several specialized worker binaries optimized for data maintenance, analytics aggregation, and third-party integrations [build/service_cpu.Dockerfile:141-150]().

| Binary Name | Primary Responsibility |
| :--- | :--- |
| `user-spend-analytics-job` | Aggregates user credit consumption, spending history, and re-engagement metrics. |
| `worldlabs-job` | Synchronizes and processes Worldlabs 3D generation jobs and assets. |
| `grok-api-job` | Manages background polling and interaction loops for Grok AI model providers. |
| `email-sender-job` | Processes outbound transactional and notification emails. |
| `es-update-job` | Synchronizes database state changes to Elasticsearch search indices. |
| `analytics-job` | General-purpose telemetry and session analytics ingestion worker. |

Sources: [build/service_cpu.Dockerfile:136-150]()

---

# Page: Production CLIs

# Production CLIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/dictionaries/bt.xml](.idea/dictionaries/bt.xml)
- [.sqlx/query-295ac99103e49c817d545d5a7b8a819a839885245c60f8ce2c13a73155917942.json](.sqlx/query-295ac99103e49c817d545d5a7b8a819a839885245c60f8ce2c13a73155917942.json)
- [.sqlx/query-47a6c402aad596530aef2c71c1e621bf73a386d754a79c5150cd30dc8ee2170f.json](.sqlx/query-47a6c402aad596530aef2c71c1e621bf73a386d754a79c5150cd30dc8ee2170f.json)
- [.sqlx/query-d2d05678aa1c4c3b2d95bbb2ed563c2fc8b587c0480354a42f11409d9671afbe.json](.sqlx/query-d2d05678aa1c4c3b2d95bbb2ed563c2fc8b587c0480354a42f11409d9671afbe.json)
- [crates/cli/production/db-backfill/Cargo.toml](crates/cli/production/db-backfill/Cargo.toml)
- [crates/cli/production/db-backfill/src/args.rs](crates/cli/production/db-backfill/src/args.rs)
- [crates/cli/production/db-backfill/src/main.rs](crates/cli/production/db-backfill/src/main.rs)
- [crates/cli/production/db-backfill/src/operations/calculate_legacy_tts_results_usages/calculate_legacy_tts_results_usages.rs](crates/cli/production/db-backfill/src/operations/calculate_legacy_tts_results_usages/calculate_legacy_tts_results_usages.rs)
- [crates/cli/production/db-backfill/src/operations/calculate_legacy_tts_results_usages/mod.rs](crates/cli/production/db-backfill/src/operations/calculate_legacy_tts_results_usages/mod.rs)
- [crates/cli/production/db-backfill/src/operations/calculate_legacy_tts_results_usages/sub_args.rs](crates/cli/production/db-backfill/src/operations/calculate_legacy_tts_results_usages/sub_args.rs)
- [crates/cli/production/db-backfill/src/operations/calculate_model_weights_usages/mod.rs](crates/cli/production/db-backfill/src/operations/calculate_model_weights_usages/mod.rs)
- [crates/cli/production/db-backfill/src/operations/calculate_model_weights_usages/run_migration.rs](crates/cli/production/db-backfill/src/operations/calculate_model_weights_usages/run_migration.rs)
- [crates/cli/production/db-backfill/src/operations/calculate_model_weights_usages/run_migration_old.rs](crates/cli/production/db-backfill/src/operations/calculate_model_weights_usages/run_migration_old.rs)
- [crates/cli/production/db-backfill/src/operations/calculate_model_weights_usages/sub_args.rs](crates/cli/production/db-backfill/src/operations/calculate_model_weights_usages/sub_args.rs)
- [crates/cli/production/db-backfill/src/operations/mod.rs](crates/cli/production/db-backfill/src/operations/mod.rs)
- [crates/cli/production/db-backup/Cargo.toml](crates/cli/production/db-backup/Cargo.toml)
- [crates/cli/production/db-backup/src/main.rs](crates/cli/production/db-backup/src/main.rs)
- [crates/cli/production/db-cleanup/Cargo.toml](crates/cli/production/db-cleanup/Cargo.toml)
- [crates/cli/production/db-cleanup/src/cli_args.rs](crates/cli/production/db-cleanup/src/cli_args.rs)
- [crates/cli/production/db-cleanup/src/main.rs](crates/cli/production/db-cleanup/src/main.rs)
- [crates/cli/production/db-cleanup/src/operations/delete_all_anonymous_user_images/delete_all_anonymous_user_images.rs](crates/cli/production/db-cleanup/src/operations/delete_all_anonymous_user_images/delete_all_anonymous_user_images.rs)
- [crates/cli/production/db-cleanup/src/operations/delete_all_anonymous_user_images/mod.rs](crates/cli/production/db-cleanup/src/operations/delete_all_anonymous_user_images/mod.rs)
- [crates/cli/production/db-cleanup/src/operations/delete_user_files/delete_user_files.rs](crates/cli/production/db-cleanup/src/operations/delete_user_files/delete_user_files.rs)
- [crates/cli/production/db-cleanup/src/operations/migrate_media_files_enum_values/migrate_media_files_enum_values.rs](crates/cli/production/db-cleanup/src/operations/migrate_media_files_enum_values/migrate_media_files_enum_values.rs)
- [crates/cli/production/db-cleanup/src/operations/migrate_media_files_enum_values/mod.rs](crates/cli/production/db-cleanup/src/operations/migrate_media_files_enum_values/mod.rs)
- [crates/cli/production/db-cleanup/src/operations/migrate_media_files_enum_values/query_pair.rs](crates/cli/production/db-cleanup/src/operations/migrate_media_files_enum_values/query_pair.rs)
- [crates/cli/production/db-cleanup/src/operations/mod.rs](crates/cli/production/db-cleanup/src/operations/mod.rs)
- [crates/cli/production/db-cleanup/src/util/constants.rs](crates/cli/production/db-cleanup/src/util/constants.rs)
- [crates/cli/production/db-cleanup/src/util/mod.rs](crates/cli/production/db-cleanup/src/util/mod.rs)
- [crates/cli/production/elasticsearch-cli/src/cli_args.rs](crates/cli/production/elasticsearch-cli/src/cli_args.rs)
- [crates/cli/production/elasticsearch-cli/src/main.rs](crates/cli/production/elasticsearch-cli/src/main.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/media_files/create_dimensional_media_file_documents.rs](crates/cli/production/elasticsearch-cli/src/plans/media_files/create_dimensional_media_file_documents.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/mod.rs](crates/cli/production/elasticsearch-cli/src/plans/mod.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/create_all_model_weight_documents.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/create_all_model_weight_documents.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/asserts.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/asserts.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/evaluate_model_weights_search.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/evaluate_model_weights_search.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/mod.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/mod.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/print_debugging.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/print_debugging.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/search.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/search.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/test_cases/mod.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/test_cases/mod.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/test_cases/test_search_term_zelda.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/test_cases/test_search_term_zelda.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/test_cases/test_upvoted_models.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/test_cases/test_upvoted_models.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/test_cases/test_use_count.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/evaluate/test_cases/test_use_count.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/mod.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/mod.rs)
- [crates/cli/production/elasticsearch-cli/src/plans/model_weights/test_search_model_weights_documents.rs](crates/cli/production/elasticsearch-cli/src/plans/model_weights/test_search_model_weights_documents.rs)
- [crates/cli/production/support-tool/AGENTS.md](crates/cli/production/support-tool/AGENTS.md)
- [crates/cli/production/support-tool/src/commands/kinovi_web/account.rs](crates/cli/production/support-tool/src/commands/kinovi_web/account.rs)
- [crates/cli/production/support-tool/src/commands/kinovi_web/dispatch.rs](crates/cli/production/support-tool/src/commands/kinovi_web/dispatch.rs)
- [crates/cli/production/support-tool/src/commands/kinovi_web/mod.rs](crates/cli/production/support-tool/src/commands/kinovi_web/mod.rs)
- [crates/cli/production/support-tool/src/commands/kinovi_web/state.rs](crates/cli/production/support-tool/src/commands/kinovi_web/state.rs)
- [crates/cli/production/support-tool/src/commands/kinovi_web/subcommands/account_info.rs](crates/cli/production/support-tool/src/commands/kinovi_web/subcommands/account_info.rs)
- [crates/cli/production/support-tool/src/commands/kinovi_web/subcommands/audit_credits.rs](crates/cli/production/support-tool/src/commands/kinovi_web/subcommands/audit_credits.rs)
- [crates/cli/production/support-tool/src/commands/kinovi_web/subcommands/audit_orders.rs](crates/cli/production/support-tool/src/commands/kinovi_web/subcommands/audit_orders.rs)
- [crates/cli/production/support-tool/src/commands/kinovi_web/subcommands/audit_payments.rs](crates/cli/production/support-tool/src/commands/kinovi_web/subcommands/audit_payments.rs)
- [crates/cli/production/support-tool/src/commands/run.rs](crates/cli/production/support-tool/src/commands/run.rs)
- [crates/lib/jobs_common/src/job_progress_reporter/job_progress_reporter.rs](crates/lib/jobs_common/src/job_progress_reporter/job_progress_reporter.rs)
- [crates/lib/jobs_common/src/job_progress_reporter/noop_job_progress_reporter.rs](crates/lib/jobs_common/src/job_progress_reporter/noop_job_progress_reporter.rs)
- [crates/lib/jobs_common/src/job_progress_reporter/redis_job_progress_reporter.rs](crates/lib/jobs_common/src/job_progress_reporter/redis_job_progress_reporter.rs)
- [crates/lib/jobs_common/src/lib.rs](crates/lib/jobs_common/src/lib.rs)
- [crates/lib/jobs_common/src/redis_job_status_logger.rs](crates/lib/jobs_common/src/redis_job_status_logger.rs)
- [crates/lib/jobs_common/src/semi_persistent_cache_dir.rs](crates/lib/jobs_common/src/semi_persistent_cache_dir.rs)

</details>



## Purpose and Scope

The `artcraft-services` monorepo houses a dedicated suite of operational, maintenance, and data management command-line interface (CLI) tools located under `crates/cli/production/`. These binaries perform database backfills, schema cleanups, Elasticsearch reindexing, backups, and direct backend support tasks against production or staging environments. This page documents the architecture, data flow, key execution paths, and implementation details of these CLIs.

Sources:
- `crates/cli/production/db-backfill/src/main.rs:25-88`()
- `crates/cli/production/db-cleanup/src/main.rs:36-63`()
- `crates/cli/production/elasticsearch-cli/src/main.rs:32-86`()

---

## Common CLI Architecture & Secrets Loading

Production CLIs share common patterns for initialization, asynchronous execution via `tokio`, database pool configuration (`sqlx`), and environment-specific secrets management. Because database connection strings and API keys often contain special characters (such as `$`, `#`, or `=`), these binaries avoid standard `.env` parsers that mangle values. Instead, they implement custom verbatim parsers like `load_secrets_file` in `db-backfill` [crates/cli/production/db-backfill/src/main.rs:96-130]().

```mermaid
graph TD
  Start["main()"] --> InitLogging["init_all_with_default_logging()"]
  InitLogging --> LoadSecrets["load_secrets_file(path)"]
  LoadSecrets --> ParseArgs["parse_cli_args()"]
  ParseArgs --> ConnectDB["get_mysql(env_var_name)"]
  ConnectDB --> DispatchAction["match command.sub_command"]

  subgraph "Code Entity Space"
    Start
    LoadSecrets
    ParseArgs
    ConnectDB
    DispatchAction
  end
```
*Figure 1: Common CLI Initialization and Secret Loading Data Flow.*

Sources:
- `crates/cli/production/db-backfill/src/main.rs:23-88`()
- `crates/cli/production/db-backfill/src/main.rs:96-130`()

---

## `db-backfill`: Historical Data Reconstruction

The `db-backfill` binary (`crates/cli/production/db-backfill/`) executes heavy data backfills and historical migrations, such as recalculating model weight usage counts and synchronizing user spend events with Stripe [crates/cli/production/db-backfill/src/main.rs:67-85]().

### Key Operations
1. **`CalculateModelWeightsUsages`**: Iterates through inclusive date ranges using `generate_dates_inclusive`, invokes `count_all_model_usages_on_date`, and upserts aggregated counts via `upsert_model_weight_usage_count_for_date` [crates/cli/production/db-backfill/src/operations/calculate_model_weights_usages/run_migration.rs:33-62]().
2. **`BackfillUserSpendEvents`**: Connects to a read replica (`MYSQL_READ_URL`) and a write target (`MYSQL_WRITE_URL`), querying Stripe REST endpoints (`StripeApi`) to populate financial telemetry [crates/cli/production/db-backfill/src/main.rs:76-84]().

Sources:
- `crates/cli/production/db-backfill/src/main.rs:67-85`()
- `crates/cli/production/db-backfill/src/operations/calculate_model_weights_usages/run_migration.rs:25-66`()

---

## `db-cleanup`: Schema Migrations & Pruning

The `db-cleanup` binary (`crates/cli/production/db-cleanup/`) handles hard/soft deletion of database records and large-scale inline table updates [crates/cli/production/db-cleanup/src/main.rs:36-63]().

```mermaid
graph TD
  Main["main()"] --> ParseCli["parse_cli_args()"]
  ParseCli --> ConnectMySQL["get_mysql()"]
  ConnectMySQL --> ActionMatch["match args.action"]
  
  ActionMatch -->|DeleteUserFiles| DelFiles["delete_user_files()"]
  ActionMatch -->|MigrateMediaFilesEnumValues| MigEnum["migrate_media_files_enum_values()"]
  
  DelFiles --> LoopFiles["list_media_files_for_user()"]
  LoopFiles --> DeleteOne["delete_media_file_as_mod()"]
  
  MigEnum --> QueryPairRun["QueryPair::run_migration()"]
  QueryPairRun --> CountQuery["run_count_query()"]
  QueryPairRun --> MigrateQuery["run_migrate_query()"]

  subgraph "Code Entity Space"
    Main
    ParseCli
    ConnectMySQL
    DelFiles
    MigEnum
    LoopFiles
    DeleteOne
    QueryPairRun
    CountQuery
    MigrateQuery
  end
```
*Figure 2: `db-cleanup` Execution Flow and `QueryPair` Migration Architecture.*

### Enum Value Migration (`QueryPair`)
Mass updates on large tables (e.g., `media_files`) are structured around the `QueryPair` pattern (`crates/cli/production/db-cleanup/src/operations/migrate_media_files_enum_values/query_pair.rs`) [crates/cli/production/db-cleanup/src/operations/migrate_media_files_enum_values/query_pair.rs:11-16](). It pairs a counting query with a bounded batch update query (`LIMIT 50000` or `100000`) executed iteratively in a loop with throttling delays to prevent database lock contention [crates/cli/production/db-cleanup/src/operations/migrate_media_files_enum_values/query_pair.rs:20-47]().

Sources:
- `crates/cli/production/db-cleanup/src/main.rs:36-63`()
- `crates/cli/production/db-cleanup/src/operations/migrate_media_files_enum_values/query_pair.rs:11-78`()
- `crates/cli/production/db-cleanup/src/operations/delete_user_files/delete_user_files.rs:17-37`()

---

## `elasticsearch-cli`: Operational Indexing Tool

The `elasticsearch-cli` crate (`crates/cli/production/elasticsearch-cli/`) manages synchronization between MySQL relational data and Elasticsearch indices [crates/cli/production/elasticsearch-cli/src/main.rs:1-10]().

### Reindexing Pipeline
- **Index Definitions**: Reads structural JSON definitions from `_database/elasticsearch/index_definitions/` [crates/cli/production/elasticsearch-cli/src/plans/media_files/create_dimensional_media_file_documents.rs:175-194]().
- **Cursors & Bulk Insertion**: Employs cursor-based pagination (e.g., `list_media_files_for_elastic_search_backfill_using_cursor`) to fetch large datasets in batches, mapping relational records into Elasticsearch document structures (`MediaFileDocument`), and executing bulk requests (`elasticsearch.bulk()`) [crates/cli/production/elasticsearch-cli/src/plans/media_files/create_dimensional_media_file_documents.rs:34-95,145-153]().

```mermaid
graph TD
  Main["main()"] --> ParseArgs["parse_cli_args()"]
  ParseArgs --> GetMySQL["get_mysql(env)"]
  ParseArgs --> GetElasticsearch["get_elasticsearch_client(env)"]
  GetMySQL --> ActionMatch["match args.action"]
  GetElasticsearch --> ActionMatch

  ActionMatch -->|ReindexMediaFiles| CreateMediaDocs["create_dimensional_media_file_documents()"]
  CreateMediaDocs --> CreateIndex["create_media_file_index()"]
  CreateIndex --> CreateIndexIfNotExists["create_index_if_not_exists()"]
  CreateMediaDocs --> ListMediaFiles["list_media_files_for_elastic_search_backfill_using_cursor()"]
  ListMediaFiles --> LoopResults["for result in results"]
  LoopResults --> CreateDocument["create_document_from_record()"]
  CreateDocument --> BulkIndex["elasticsearch.bulk()"]

  subgraph "Code Entity Space"
    Main
    ParseArgs
    GetMySQL
    GetElasticsearch
    ActionMatch
    CreateMediaDocs
    CreateIndex
    CreateIndexIfNotExists
    ListMediaFiles
    LoopResults
    CreateDocument
    BulkIndex
  end
```
*Figure 3: `elasticsearch-cli` Media File Reindexing Flow.*

Sources:
- `crates/cli/production/elasticsearch-cli/src/main.rs:32-86`()
- `crates/cli/production/elasticsearch-cli/src/plans/media_files/create_dimensional_media_file_documents.rs:21-96`()

---

## `support-tool` & `db-backup`

- **`support-tool`**: Implements administrative subcommands via `clap` (`crates/cli/production/support-tool/src/commands/run.rs`) [crates/cli/production/support-tool/src/commands/run.rs:15-31](). It delegates to domain-specific modules such as `kinovi_web` (direct Kinovi API interactions) and `artcraft` (Omni API support tasks like credit audits and order inspection) [crates/cli/production/support-tool/src/commands/run.rs:33-42]().
- **`db-backup`**: Operational utility for triggering and verifying database snapshots and backup archives.

Sources:
- `crates/cli/production/support-tool/src/commands/run.rs:1-42`()

---

# Page: Observability: Logging, Pager & Metrics

# Observability: Logging, Pager & Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_clients/rootly_client/src/requests/create_alert/create_alert.rs](crates/api_clients/rootly_client/src/requests/create_alert/create_alert.rs)
- [crates/lib/easyenv/Cargo.toml](crates/lib/easyenv/Cargo.toml)
- [crates/lib/easyenv/src/error.rs](crates/lib/easyenv/src/error.rs)
- [crates/lib/easyenv/src/lib.rs](crates/lib/easyenv/src/lib.rs)
- [crates/lib/easyenv/src/logging.rs](crates/lib/easyenv/src/logging.rs)
- [crates/lib/easyenv/src/tests_common.rs](crates/lib/easyenv/src/tests_common.rs)
- [crates/lib/easyenv/src/types/boolean.rs](crates/lib/easyenv/src/types/boolean.rs)
- [crates/lib/easyenv/src/types/duration.rs](crates/lib/easyenv/src/types/duration.rs)
- [crates/lib/easyenv/src/types/mod.rs](crates/lib/easyenv/src/types/mod.rs)
- [crates/lib/easyenv/src/types/num.rs](crates/lib/easyenv/src/types/num.rs)
- [crates/lib/easyenv/src/types/pathbuf.rs](crates/lib/easyenv/src/types/pathbuf.rs)
- [crates/lib/easyenv/src/types/string.rs](crates/lib/easyenv/src/types/string.rs)
- [crates/lib/logging/Cargo.toml](crates/lib/logging/Cargo.toml)
- [crates/lib/logging/src/lib.rs](crates/lib/logging/src/lib.rs)
- [crates/lib/pager/Cargo.toml](crates/lib/pager/Cargo.toml)
- [crates/lib/pager/src/client/pager.rs](crates/lib/pager/src/client/pager.rs)
- [crates/lib/pager/src/client/pager_builder.rs](crates/lib/pager/src/client/pager_builder.rs)
- [crates/lib/pager/src/client/pager_client.rs](crates/lib/pager/src/client/pager_client.rs)
- [crates/lib/pager/src/error/mod.rs](crates/lib/pager/src/error/mod.rs)
- [crates/lib/pager/src/error/pager_error.rs](crates/lib/pager/src/error/pager_error.rs)
- [crates/lib/pager/src/notification/generate_deduplication_key.rs](crates/lib/pager/src/notification/generate_deduplication_key.rs)
- [crates/lib/pager/src/notification/mod.rs](crates/lib/pager/src/notification/mod.rs)
- [crates/lib/pager/src/notification/notification_details.rs](crates/lib/pager/src/notification/notification_details.rs)
- [crates/lib/pager/src/notification/notification_details_builder.rs](crates/lib/pager/src/notification/notification_details_builder.rs)
- [crates/lib/pager/src/notification/notification_urgency.rs](crates/lib/pager/src/notification/notification_urgency.rs)
- [crates/lib/pager/src/worker/pager_worker.rs](crates/lib/pager/src/worker/pager_worker.rs)
- [crates/lib/pager/src/worker/pager_worker_message_queue.rs](crates/lib/pager/src/worker/pager_worker_message_queue.rs)
- [crates/lib/storyteller_root/src/lib.rs](crates/lib/storyteller_root/src/lib.rs)
- [crates/lib/storyteller_root/src/paths/env_get_path.rs](crates/lib/storyteller_root/src/paths/env_get_path.rs)
- [crates/lib/storyteller_root/src/paths/mod.rs](crates/lib/storyteller_root/src/paths/mod.rs)
- [crates/lib/storyteller_root/src/paths/seed_tool_data_root.rs](crates/lib/storyteller_root/src/paths/seed_tool_data_root.rs)
- [crates/lib/storyteller_root/src/paths/storyteller_frontend_root.rs](crates/lib/storyteller_root/src/paths/storyteller_frontend_root.rs)
- [crates/lib/storyteller_root/src/paths/storyteller_ml_root.rs](crates/lib/storyteller_root/src/paths/storyteller_ml_root.rs)
- [crates/lib/storyteller_root/src/paths/storyteller_root.rs](crates/lib/storyteller_root/src/paths/storyteller_root.rs)
- [crates/lib/storyteller_root/src/paths/storyteller_rust_root.rs](crates/lib/storyteller_root/src/paths/storyteller_rust_root.rs)
- [crates/schema/trace_id/Cargo.toml](crates/schema/trace_id/Cargo.toml)
- [crates/schema/trace_id/src/lib.rs](crates/schema/trace_id/src/lib.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/seedance_2p0_multi_function_video_gen_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/seedance_2p0_multi_function_video_gen_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_common_web_error.rs](crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_common_web_error.rs)
- [crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_status_code_fallback.rs](crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_status_code_fallback.rs)
- [crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/request_debugging_metadata.rs](crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/request_debugging_metadata.rs)
- [crates/vendor/limitation/CHANGELOG.md](crates/vendor/limitation/CHANGELOG.md)
- [crates/vendor/limitation/CODE_OF_CONDUCT.md](crates/vendor/limitation/CODE_OF_CONDUCT.md)
- [crates/vendor/limitation/Cargo.toml](crates/vendor/limitation/Cargo.toml)
- [crates/vendor/limitation/LICENSE.txt](crates/vendor/limitation/LICENSE.txt)
- [crates/vendor/limitation/Makefile.toml](crates/vendor/limitation/Makefile.toml)
- [crates/vendor/limitation/README.md](crates/vendor/limitation/README.md)
- [crates/vendor/limitation/README.tpl](crates/vendor/limitation/README.tpl)
- [crates/vendor/limitation/src/lib.rs](crates/vendor/limitation/src/lib.rs)
- [crates/vendor/newrelic-telemetry-sdk-rust/Cargo.toml](crates/vendor/newrelic-telemetry-sdk-rust/Cargo.toml)
- [crates/vendor/newrelic-telemetry-sdk-rust/src/client.rs](crates/vendor/newrelic-telemetry-sdk-rust/src/client.rs)
- [crates/vendor/newrelic-telemetry-sdk-rust/tests/common/mod.rs](crates/vendor/newrelic-telemetry-sdk-rust/tests/common/mod.rs)
- [crates/vendor/newrelic-telemetry-sdk-rust/tests/spans.rs](crates/vendor/newrelic-telemetry-sdk-rust/tests/spans.rs)

</details>



### Purpose and Scope
This page documents the observability architecture across the `artcraft-services` monorepo. It covers structured logging and environment variable parsing via the `logging` and `easyenv` crates `[crates/lib/logging/Cargo.toml:1-32](), [crates/lib/easyenv/Cargo.toml:1-32]()`, request tracing via the `trace_id` crate `[crates/schema/trace_id/Cargo.toml:1-10]()`, New Relic telemetry integration via `newrelic-telemetry` `[crates/vendor/newrelic-telemetry-sdk-rust/Cargo.toml:1-33]()`, Rootly-backed incident paging via the `pager` crate `[crates/lib/pager/src/client/pager_client.rs:1-208]()`, Actix-web error alerting middleware (`error_alerting_middleware`), and Datadog dashboard definitions located in `_metrics/`.

Sources: `[crates/lib/logging/Cargo.toml:1-32](), [crates/lib/easyenv/Cargo.toml:1-32](), [crates/lib/pager/src/client/pager_client.rs:1-208](), [crates/vendor/newrelic-telemetry-sdk-rust/Cargo.toml:1-33](), [crates/schema/trace_id/Cargo.toml:1-10]()`

---

## 1. Logging and Environment Management (`logging` & `easyenv`)

The `easyenv` library acts as the interface between services and their environment variables, providing strongly-typed parsing for booleans, durations, numbers, and pathbufs `[crates/lib/easyenv/src/lib.rs:1-68]()`. It bundles `env_logger` configuration to initialize the logging subsystem (`init_env_logger`) `[crates/lib/easyenv/src/logging.rs:1-30]()`.

The `logging` crate wraps `env_logger`, `log`, and `trace_id` to provide unified logging across backend daemons and workers `[crates/lib/logging/Cargo.toml:1-32]()`.

### Diagram: Logging and Environment Initialization Flow

```mermaid
graph TD
    subgraph "Initialization"
        A["env::vars()"] --> B["easyenv::init_all_with_default_logging()"]
        B --> C["easyenv::init_env_logger()"]
    end
    subgraph "Execution"
        D["ActixWebMiddleware"] --> E["log::info! / log::error!"]
        E --> F["env_logger::Builder"]
        F --> G["Stderr / Stdout"]
    end
    C --> D
```
Sources: `[crates/lib/easyenv/src/lib.rs:1-68](), [crates/lib/logging/Cargo.toml:1-32](), [crates/lib/easyenv/src/logging.rs:1-30]()`

---

## 2. Request Tracing (`trace_id`)

Incoming HTTP requests in `storyteller-web` are assigned a request-scoped trace identifier via the `trace_id` crate `[crates/schema/trace_id/src/lib.rs:1-10]()`. This identifier is stored in a Tokio task-local storage container, allowing background logging calls, downstream HTTP clients, and error alerting builders to automatically pick up the trace context without explicitly passing it through function arguments `[crates/lib/pager/src/notification/notification_details_builder.rs:40-42]()`. For example, `NotificationDetailsBuilder` has a `trace_id` field that can be automatically filled `[crates/lib/pager/src/notification/notification_details_builder.rs:40-42]()`.

Sources: `[crates/lib/pager/src/notification/notification_details_builder.rs:40-42](), [crates/schema/trace_id/src/lib.rs:1-10]()`

---

## 3. Pager & Rootly Alerting (`pager` crate)

The `pager` crate handles dispatching alerts and incidents to external paging providers, primarily Rootly `[crates/lib/pager/src/client/pager_client.rs:1-208]()`.

### Key Components

*   `PagerClient`: Manages client configurations (`PagerClientConfig::NoOp` or `PagerClientConfig::Rootly`), storing the `RootlyApiKey`, urgency mappings, and target routing IDs `[crates/lib/pager/src/client/pager_client.rs:14-57]()`. The `send_page` method dispatches the notification based on the configured backend `[crates/lib/pager/src/client/pager_client.rs:90-101]()`.
*   `NotificationDetails`: Contains all metadata associated with an alert, including HTTP request context, error chains, user tokens, and trace IDs `[crates/lib/pager/src/notification/notification_details.rs:1-87]()`. It also provides `build_enriched_description` to format the alert message `[crates/lib/pager/src/notification/notification_details.rs:99-154]()`.
*   `NotificationDetailsBuilder`: Fluent builder for constructing `NotificationDetails` instances from errors or custom titles `[crates/lib/pager/src/notification/notification_details_builder.rs:8-221]()`. It offers methods like `from_title` and `from_error` for initialization `[crates/lib/pager/src/notification/notification_details_builder.rs:49-112]()`.
*   `generate_deduplication_key`: Computes a hex-encoded SHA-256 hash based on the notification title, error status, HTTP method, path, status code, and the current hour (`hours_since_epoch`) to prevent alert storms while allowing re-alerting across hour boundaries `[crates/lib/pager/src/notification/generate_deduplication_key.rs:7-39]()`. This key is used by Rootly to deduplicate alerts `[crates/lib/pager/src/client/pager_client.rs:156]()`.

### Diagram: Pager Client and Deduplication Data Flow

```mermaid
graph TD
    subgraph "Alert Origin"
        A["NotificationDetailsBuilder"] -->|build()| B["NotificationDetails"]
    end
    subgraph "Deduplication"
        B --> C["NotificationDetails::to_deduplication_key()"]
        C -->|Calls generate_deduplication_key()| D["deduplication_key (SHA-256 Hash + Hour)"]
    end
    subgraph "Dispatch"
        B --> E["PagerClient::send_page()"]
        D --> E
        E -->|Rootly API (create_alert)| F["rootly_client::create_alert::create_alert()"]
    end
```
Sources: `[crates/lib/pager/src/client/pager_client.rs:1-208](), [crates/lib/pager/src/notification/notification_details.rs:1-87](), [crates/lib/pager/src/notification/notification_details_builder.rs:8-221](), [crates/lib/pager/src/notification/generate_deduplication_key.rs:7-39]()`

---

## 4. Error Alerting Middleware

The `storyteller-web` service includes an error alerting middleware that intercepts HTTP responses and evaluates status codes and error types. When unhandled or fallback errors occur (such as an untyped HTTP 500), `check_status_code_fallback` constructs a pager notification and enqueues it `[crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_status_code_fallback.rs:1-56]()`. This function uses `NotificationDetailsBuilder` to populate various fields from the request metadata `[crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_status_code_fallback.rs:28-44]()`.

```rust
// Example invocation pattern in check_status_code_fallback.rs
let notification = NotificationDetailsBuilder::from_title(summary)
    .set_description(Some(description))
    .set_urgency(Some(NotificationUrgency::Medium))
    .set_http_method(Some(method.to_string()))
    .set_http_path(Some(path.to_string()))
    .set_trace_id(metadata.trace_id.clone())
    .set_http_status_code(Some(status_code))
    .build();
```
The `pager.enqueue_page(notification)` call then sends this notification to the pager worker `[crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_status_code_fallback.rs:46]()`.

Sources: `[crates/service/web/storyteller_web/src/http_server/middleware/error_alerting_middleware/handlers/check_status_code_fallback.rs:1-56]()`

---

## 5. New Relic Vendor SDK & Datadog Metrics (`_metrics`)

### New Relic Telemetry SDK
The monorepo vendor directory contains `newrelic-telemetry`, an internal Rust client SDK for pushing spans, metrics, and events to New Relic's telemetry APIs `[crates/vendor/newrelic-telemetry-sdk-rust/Cargo.toml:1-33]()`. It supports async client execution via hyper, tokio, and flate2 compression `[crates/vendor/newrelic-telemetry-sdk-rust/Cargo.toml:8-9]()`. The `newrelic-telemetry` crate provides a `Client` for sending telemetry data `[crates/vendor/newrelic-telemetry-sdk-rust/src/client.rs:1-10]()`.

### Datadog Dashboards (`_metrics`)
Dashboard configurations and metric queries are stored under the root `_metrics/` directory. These dashboards track key performance indicators including:
*   HTTP request rates, latencies (p95, p99), and status code distributions across `storyteller-web`.
*   Video and image generation queue depths and execution times for background jobs (e.g., `seedance2_pro_job` `[crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/seedance_2p0_multi_function_video_gen_handler.rs:1-141]()`).
*   Wallet deduction success rates and credit ledger mutation latencies.

Sources: `[crates/vendor/newrelic-telemetry-sdk-rust/Cargo.toml:1-33](), [crates/vendor/newrelic-telemetry-sdk-rust/src/client.rs:1-10](), [crates/service/web/storyteller_web/src/http_server/endpoints/generate/video/multi_function/seedance_2p0_multi_function_video_gen_handler.rs:1-141]()`

---

# Page: Deployment & CI

# Deployment & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish-cpu.yml](.github/workflows/docker-publish-cpu.yml)
- [.github/workflows_inactive/ci.yml](.github/workflows_inactive/ci.yml)
- [.sqlx/query-c2ee41eb6bc1a6a551411998155423142411010f298f0815eacc7d9c3138bdd8.json](.sqlx/query-c2ee41eb6bc1a6a551411998155423142411010f298f0815eacc7d9c3138bdd8.json)
- [build/service_cpu.Dockerfile](build/service_cpu.Dockerfile)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/list.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/list.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/mod.rs)
- [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter.rs](crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter.rs)
- [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter_middleware.rs](crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter_middleware.rs)
- [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_set.rs](crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_set.rs)
- [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/load_cidr_ban_set_from_file.rs](crates/lib/actix_helpers/src/middleware/banned_cidr_filter/load_cidr_ban_set_from_file.rs)
- [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/mod.rs](crates/lib/actix_helpers/src/middleware/banned_cidr_filter/mod.rs)
- [crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter.rs](crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter.rs)
- [crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter_middleware.rs](crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter_middleware.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter_middleware.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter_middleware.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/disabled_endpoints.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/disabled_endpoints.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/exact_match_disabled_endpoints.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/exact_match_disabled_endpoints.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/mod.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/mod.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/prefix_disabled_endpoints.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/prefix_disabled_endpoints.rs)
- [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/mod.rs](crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/mod.rs)
- [crates/lib/actix_helpers/src/middleware/mod.rs](crates/lib/actix_helpers/src/middleware/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/user_spend_events/list_top_spenders_for_window.rs](crates/schema/database/mysql_queries/src/queries/user_spend_events/list_top_spenders_for_window.rs)
- [crates/schema/database/mysql_queries/src/queries/user_spend_events/mod.rs](crates/schema/database/mysql_queries/src/queries/user_spend_events/mod.rs)
- [crates/service/job/deprecated/inference_job/config/inference-job.development.env](crates/service/job/deprecated/inference_job/config/inference-job.development.env)
- [crates/service/job/user_spend_analytics_job/src/job/backfill_user_summaries.rs](crates/service/job/user_spend_analytics_job/src/job/backfill_user_summaries.rs)
- [crates/service/web/storyteller_web/src/docs/api_doc.rs](crates/service/web/storyteller_web/src/docs/api_doc.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/middleware/mod.rs](crates/service/web/storyteller_web/src/http_server/middleware/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs](crates/service/web/storyteller_web/src/http_server/middleware/pushback_filter_middleware.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs)
- [frontend/api_docs.html](frontend/api_docs.html)
- [frontend/apps/artcraft-dashboard/public/artcraft-icon.svg](frontend/apps/artcraft-dashboard/public/artcraft-icon.svg)
- [frontend/apps/artcraft-dashboard/src/App.tsx](frontend/apps/artcraft-dashboard/src/App.tsx)
- [frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts](frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts)
- [frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx](frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx)
- [frontend/apps/artcraft-dashboard/src/components/app-sidebar.tsx](frontend/apps/artcraft-dashboard/src/components/app-sidebar.tsx)
- [frontend/apps/artcraft-dashboard/src/components/nav-main.tsx](frontend/apps/artcraft-dashboard/src/components/nav-main.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx](frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx](frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx](frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx](frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx](frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx)
- [frontend/apps/artcraft-desktop-website/script/netlify_build.sh](frontend/apps/artcraft-desktop-website/script/netlify_build.sh)
- [frontend/apps/video-info-website/_redirects](frontend/apps/video-info-website/_redirects)
- [frontend/apps/video-info-website/netlify.toml](frontend/apps/video-info-website/netlify.toml)
- [frontend/apps/video-info-website/script/netlify_build.sh](frontend/apps/video-info-website/script/netlify_build.sh)
- [frontend/clean_modules.sh](frontend/clean_modules.sh)
- [script/database/copy_user_account.py](script/database/copy_user_account.py)

</details>



## Purpose & Scope
This page details the deployment architecture, continuous integration (CI) pipelines, containerization scripts, frontend hosting configurations, and static resource include/ban lists used across the `artcraft-services` monorepo. It documents how Rust backend services and jobs are compiled and published via GitHub Actions and Docker, how Next.js frontends are deployed on Netlify, and how safety dictionaries and container includes are managed.

---

## 1. GitHub Actions Publishing Workflows
The monorepo automates container publishing through GitHub Actions workflows. Specifically, `[ .github/workflows/docker-publish-cpu.yml ]()` handles building and pushing the CPU-optimized multi-binary Rust image to the GitHub Container Registry (GHCR).

### Workflow Mechanics & Trigger Triggers
The workflow triggers on manual dispatches (`workflow_dispatch`) or pushes to `main` and `test` branches [.github/workflows/docker-publish-cpu.yml:6-13](). To optimize CI resource utilization, it restricts execution using path filters that target only files affecting the container build [.github/workflows/docker-publish-cpu.yml:14-27]().

```mermaid
graph TD
  A["PushToMainOrTest"] --> B{PathFilterCheck}
  B -->|MatchesCargoOrCrates| C["github-ubuntu-64core Runner"]
  C --> D["FreeDiskSpaceStep"]
  D --> E["SetupDockerBuildx"]
  E --> F["LoginToGHCR"]
  F --> G["ComputeDockerTags"]
  G --> H["BuildAndPushAction"]
  H --> I["GHCRemoteRegistry"]

  classDef default font-family:monospace;
```
*Sources: [.github/workflows/docker-publish-cpu.yml:6-109]()*

### Execution Steps
1. **Runner Provisioning**: Uses a high-performance premium runner (`github-ubuntu-64core`) to accelerate compilation [.github/workflows/docker-publish-cpu.yml:40]().
2. **Disk Space Reclamation**: Purges pre-installed toolchains (Android SDK, .NET, CodeQL) and unused docker caches to prevent out-of-disk failures during heavy Cargo compilation [.github/workflows/docker-publish-cpu.yml:52-59]().
3. **BuildKit & Authentication**: Initializes Docker Buildx and authenticates against `ghcr.io` [.github/workflows/docker-publish-cpu.yml:63-71]().
4. **Tagging**: Generates 12-character short SHAs alongside semantic tags (`latest`, commit SHA) [.github/workflows/docker-publish-cpu.yml:76-90]().
5. **Push with Caching**: Invokes `docker/build-push-action@v6` using GitHub Actions cache backend (`type=gha`, `mode=max`) to preserve intermediate Rust compilation layers [.github/workflows/docker-publish-cpu.yml:91-105]().

*Sources: [.github/workflows/docker-publish-cpu.yml:1-118]()*

---

## 2. Multi-Stage Docker Builds
The backend services are containerized via `[ build/service_cpu.Dockerfile ]()`, an Ubuntu Jammy-based multi-stage Dockerfile that compiles all workspace binaries in a single optimized compilation pass.

### Build Pipeline Stages
```mermaid
graph TD
  A["ubuntu:jammy final-container"] --> E["final"]
  B["ubuntu:jammy rust-base"] --> C["builder"]
  C -->|CopyLockFilesAndCrates| D["CargoBuildRelease"]
  D -->|Binaries| E

  classDef default font-family:monospace;
```
*Sources: [build/service_cpu.Dockerfile:6-168]()*

1. **`final-container`**: Installs runtime system dependencies (`ffmpeg`, `rsync`, `vim`) required by media processing and container administration [build/service_cpu.Dockerfile:6-27]().
2. **`rust-base`**: Establishes the toolchain environment, installing Rust `1.93.0`, CMake, OpenSSL dev headers, and build essentials [build/service_cpu.Dockerfile:33-57]().
3. **`builder`**: Copies Cargo manifests, `.sqlx` offline query caches, database migrations, and source crates, then executes a parallel release build for all target binaries [build/service_cpu.Dockerfile:96-150]().
4. **`final`**: Merges runtime binaries and dependencies from `builder` into `final-container` [build/service_cpu.Dockerfile:161-168]().

### Compiled Binaries
The container packages ten core executables compiled in release mode with `SQLX_OFFLINE=true`:
* HTTP Server: `storyteller-web` [build/service_cpu.Dockerfile:140]()
* Workers & Jobs: `user-spend-analytics-job`, `seedance2-pro-job`, `worldlabs-job`, `video-thumbnail-job`, `grok-api-job`, `analytics-job`, `email-sender-job`, `es-update-job` [build/service_cpu.Dockerfile:141-149]()
* Utilities: `dummy-service` [build/service_cpu.Dockerfile:146]()

*Sources: [build/service_cpu.Dockerfile:1-226]()*

---

## 3. Frontend Hosting & Netlify Builds
The monorepo includes several frontend applications deployed via Netlify. This section details the build processes for `artcraft-desktop-website` and `video-info-website`.

### `artcraft-desktop-website` Netlify Build
The `artcraft-desktop-website` application is built using an Nx command within the Netlify environment. The build script `[ frontend/apps/artcraft-desktop-website/script/netlify_build.sh ]()` executes `npx --no-install nx build @frontend/artcraft-desktop-website` to produce the necessary static assets.

```mermaid
graph TD
  A["NetlifyBuildTrigger"] --> B["frontend/apps/artcraft-desktop-website/script/netlify_build.sh"]
  B --> C["npx nx build @frontend/artcraft-desktop-website"]
  C --> D["apps/artcraft-desktop-website/dist/ Output"]

  classDef default font-family:monospace;
```
*Sources: [frontend/apps/artcraft-desktop-website/script/netlify_build.sh:1-11]()*

### `video-info-website` Netlify Build
Similarly, the `video-info-website` is built using Nx. Its build script `[ frontend/apps/video-info-website/script/netlify_build.sh ]()` runs `npx --no-install nx build @frontend/video-info-website`. Additionally, it copies Netlify-specific configuration files, such as `_redirects`, into the build output directory to ensure proper routing and behavior on Netlify.

```mermaid
graph TD
  A["NetlifyBuildTrigger"] --> B["frontend/apps/video-info-website/script/netlify_build.sh"]
  B --> C["npx nx build @frontend/video-info-website"]
  C --> D["Copy _redirects to dist/"]
  D --> E["apps/video-info-website/dist/ Output"]

  classDef default font-family:monospace;
```
*Sources: [frontend/apps/video-info-website/script/netlify_build.sh:1-15]()*

### Frontend Build Cleanup
The `[ frontend/clean_modules.sh ]()` script is used to remove build artifacts and Node.js modules from the frontend workspace. This includes `dist/` directories for various applications and libraries, the Nx cache (`.nx/`), and `node_modules/`. It also attempts to reset Nx using `npx --no-install nx reset`.

```mermaid
graph TD
  A["clean_modules.sh"] --> B["Remove apps/*/dist/"]
  A --> C["Remove libs/*/dist/"]
  A --> D["npx nx reset"]
  A --> E["Remove ./.nx/"]
  A --> F["Remove ./node_modules/"]

  classDef default font-family:monospace;
```
*Sources: [frontend/clean_modules.sh:1-64]()*

---

## 4. Resource Include Files & Ban Lists
Container environments and backend moderation pipelines rely on static dictionaries and ban lists located under the `includes/` directory.

### Directory Structure & Safety Dictionaries
* **Path**: `includes/binary_includes/safety/`
* **Artifacts**: 
  * `banned_slurs.txt`
  * `dictionary_racist_terms.txt`
  * `dictionary_sex_terms.txt`
  * `dictionary_children_terms.txt`
* **Purpose**: These dictionaries are embedded at compile time or loaded by backend text validation modules (such as `crates/lib/user_input_common/`) to screen user prompts, usernames, and comments for slurs and policy violations.

```mermaid
graph TD
  A["includes/binary_includes/safety/banned_slurs.txt"] --> C["user_input_common Validation"]
  B["includes/binary_includes/safety/dictionary_racist_terms.txt"] --> C
  C --> D["Storyteller Web API & Workers"]

  classDef default font-family:monospace;
```
*Sources: [includes/binary_includes/safety/banned_slurs.txt]()*, [crates/lib/user_input_common/src/lib.rs]()

### IP and CIDR Ban Lists
The `storyteller-web` service implements middleware to filter requests based on banned IP addresses and CIDR ranges. These lists are loaded from files within the `includes/` directory.

*   **Banned IP Filter**: The `BannedIpFilter` middleware [crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter_middleware.rs]() checks incoming request IP addresses against a list of banned IPs. This list is managed by the `BannedIpSet` [crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter.rs]() which can be loaded from a file.
*   **Banned CIDR Filter**: Similarly, the `BannedCidrFilter` middleware [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter_middleware.rs]() filters requests based on banned CIDR ranges. The `load_cidr_ban_set_from_file` function [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/load_cidr_ban_set_from_file.rs]() is responsible for loading these ranges into a `BannedCidrSet` [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_set.rs]().
*   **Disabled Endpoint Filter**: The `DisabledEndpointFilter` middleware [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter_middleware.rs]() allows for disabling specific API endpoints, either by exact match or prefix match, using configurations defined in `DisabledEndpoints` [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/disabled_endpoints.rs](), `ExactMatchDisabledEndpoints` [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/exact_match_disabled_endpoints.rs](), and `PrefixDisabledEndpoints` [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/prefix_disabled_endpoints.rs]().

```mermaid
graph TD
  A[Incoming Request] --> B{Actix Middleware Chain}
  B --> C{BannedIpFilter}
  C -->|Banned IP| D[Block Request]
  C -->|Not Banned| E{BannedCidrFilter}
  E -->|Banned CIDR| D
  E -->|Not Banned| F{DisabledEndpointFilter}
  F -->|Disabled Endpoint| D
  F -->|Enabled Endpoint| G[Process Request]

  subgraph "Configuration Files"
    H[includes/banned_ips.txt]
    I[includes/banned_cidrs.txt]
    J[includes/disabled_endpoints.txt]
  end

  H --> C
  I --> E
  J --> F

  classDef default font-family:monospace;
```
*Sources: [crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter_middleware.rs](), [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_filter_middleware.rs](), [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoint_filter_middleware.rs](), [crates/lib/actix_helpers/src/middleware/banned_ip_filter/banned_ip_filter.rs](), [crates/lib/actix_helpers/src/middleware/banned_cidr_filter/banned_cidr_set.rs](), [crates/lib/actix_helpers/src/middleware/disabled_endpoint_filter/disabled_endpoints/disabled_endpoints.rs]()*

---

# Page: Data Layer: Schema, Queries & Migrations

# Data Layer: Schema, Queries & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/down.sql](_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/down.sql)
- [_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/up.sql](_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/up.sql)
- [_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/down.sql](_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/down.sql)
- [_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/up.sql](_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/up.sql)
- [_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/down.sql](_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/down.sql)
- [_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/up.sql](_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/up.sql)
- [_database/sql/migrations_squashed/media_files.sql](_database/sql/migrations_squashed/media_files.sql)
- [crates/schema/public/enums/src/by_table/media_files/media_file_class.rs](crates/schema/public/enums/src/by_table/media_files/media_file_class.rs)
- [crates/schema/public/enums/src/by_table/media_files/mod.rs](crates/schema/public/enums/src/by_table/media_files/mod.rs)

</details>



This section provides a high-level overview of the `artcraft-services` data layer architecture, covering MySQL schema definitions, versioned migrations, the `mysql_queries` crate with `sqlx` offline compilation caches, shared enums, and API request/response contracts.

Sources: [`_database/sql/migrations_squashed/media_files.sql:1-15`](), [`script/rust/sqlx_codegen_database.sh:1-15`]()

---

## 5.1. SQL Migrations & Table Design

The database layer relies on structured MySQL schema migrations stored under `_database/sql/migrations/` alongside manually maintained squashed views such as [`_database/sql/migrations_squashed/media_files.sql`](). Key entities include core operational tables for users, media assets (`media_files`), financial ledgers (`wallets`), analytics/spend events, and authentication challenges. Tables make heavy use of tokenized primary/public identifiers (e.g., `UserToken`, `MediaFileToken`) rather than raw auto-incrementing integers for external APIs, while online DDL statements (`ALGORITHM=INPLACE, LOCK=NONE`) are utilized for heavy schema modifications like composite index additions ([`_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/up.sql`]()). The `media_files` table, for instance, includes fields like `maybe_thumbnail_version` ([`_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/up.sql`]()) and `maybe_project_type` ([`_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/up.sql`]()) to store specific metadata about media assets.

For details, see [SQL Migrations & Table Design](#5.1).

### Diagram: Schema & Entity Mapping Space

```mermaid
title "Schema Entities to Code Struct Mapping"
graph TD
  subgraph "Database Table"
    MF["media_files table"]
    UB["user_bookmarks table"]
  end

  subgraph "Rust Code Entities"
    MFT["MediaFileType enum<br>crates/schema/public/enums/src/by_table/media_files/media_file_type.rs"]
    MFC["MediaFileClass enum<br>crates/schema/public/enums/src/by_table/media_files/media_file_class.rs"]
    MFPT["MediaFileProjectType enum<br>crates/schema/public/enums/src/by_table/media_files/media_file_project_type.rs"]
    UBR["UserBookmark struct<br>crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs"]
  end

  MF -->|"maps column type"| MFT
  MF -->|"maps category"| MFC
  MF -->|"maps project type"| MFPT
  UB -->|"queries & decodes via FromRow"| UBR
```

Sources: [`_database/sql/migrations_squashed/media_files.sql:1-50`](), [`crates/schema/public/enums/src/by_table/media_files/media_file_class.rs:1-50`](), [`_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/up.sql:1-18`](), [`crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs:1-30`](), [`_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/up.sql:1-17`]()

---

## 5.2. mysql_queries Crate & sqlx Offline Cache

Database access is encapsulated within the `mysql_queries` crate, organizing queries by operational domain (users, media files, jobs). It implements keyset pagination patterns, dynamic insert builders, and strongly typed `sqlx::FromRow` mappings. To support build environments without a live database connection, `sqlx` offline compilation relies on workspace-root JSON query metadata caches stored in `.sqlx/` (such as `.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json`), which are regenerated using `script/rust/sqlx_codegen_database.sh`.

For details, see [mysql_queries Crate & sqlx Offline Cache](#5.2).

### Diagram: Query Compilation & Offline Cache Pipeline

```mermaid
title "sqlx Query Compilation Pipeline"
graph LR
  Script["script/rust/sqlx_codegen_database.sh"] -->|"cargo sqlx prepare"| LiveDB[(MySQL Development DB)]
  LiveDB -->|"Emits JSON Metadata"| Staging["Staging Directory /tmp/"]
  Staging -->|"Replaces Cache"| RootCache[".sqlx/ Query JSON Cache"]
  RootCache -->|"SQLX_OFFLINE=true"| Compile["mysql_queries Crate Compilation"]
```

Sources: [`script/rust/sqlx_codegen_database.sh:1-65`](), `.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json:1-25`, `crates/schema/database/mysql_queries/src/queries/media_files/get/batch_get_media_files.rs:1-40`

---

## 5.3. Shared Enums, Tokens & API Definitions

Data contracts across the workspace are strictly decoupled using shared crates. The `enums` crate ([`crates/schema/public/enums/src/by_table/media_files/mod.rs`]()) houses domain classifications (such as `MediaFileType` and `MediaFileClass` ([`crates/schema/public/enums/src/by_table/media_files/media_file_class.rs:1-50`]())) with serialization rules and database codecs (`impl_mysql_enum_coders!`). These enums are designed to be robust, with `to_str` and `from_str` implementations and comprehensive test coverage to ensure consistency and prevent issues with database serialization ([`crates/schema/public/enums/src/by_table/media_files/media_file_class.rs:58-194`]()). Alongside domain enums, the `artcraft_api_defs` crate defines request and response payload structures shared between the Rust backend services and frontend applications.

For details, see [Shared Enums, Tokens & API Definitions](#5.3).

Sources: [`crates/schema/public/enums/src/by_table/media_files/media_file_class.rs:1-194`](), [`crates/schema/public/enums/src/by_table/media_files/mod.rs:1-9`](), `crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs:1-20`

---

# Page: SQL Migrations & Table Design

# SQL Migrations & Table Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/down.sql](_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/down.sql)
- [_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/up.sql](_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/up.sql)
- [_database/sql/migrations/2026-06-03-022928-0000_user_email_changes/down.sql](_database/sql/migrations/2026-06-03-022928-0000_user_email_changes/down.sql)
- [_database/sql/migrations/2026-06-03-022928-0000_user_email_changes/up.sql](_database/sql/migrations/2026-06-03-022928-0000_user_email_changes/up.sql)
- [_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/down.sql](_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/down.sql)
- [_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/up.sql](_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/up.sql)
- [_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/down.sql](_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/down.sql)
- [_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/up.sql](_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/up.sql)
- [_database/sql/migrations_squashed/media_files.sql](_database/sql/migrations_squashed/media_files.sql)
- [_database/sql/migrations_squashed/user_tables/user_email_changes.sql](_database/sql/migrations_squashed/user_tables/user_email_changes.sql)
- [_database/sql/user_login_challenges.md](_database/sql/user_login_challenges.md)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/alerts/moderation_send_alert.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/alerts/moderation_send_alert.rs)
- [crates/schema/database/mysql_queries/src/queries/users/mod.rs](crates/schema/database/mysql_queries/src/queries/users/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_email_changes/insert_user_email_change.rs](crates/schema/database/mysql_queries/src/queries/users/user_email_changes/insert_user_email_change.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_email_changes/list_user_email_changes_for_user.rs](crates/schema/database/mysql_queries/src/queries/users/user_email_changes/list_user_email_changes_for_user.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_email_changes/mod.rs](crates/schema/database/mysql_queries/src/queries/users/user_email_changes/mod.rs)
- [crates/schema/database/mysql_testing/src/fixtures/login_challenges.rs](crates/schema/database/mysql_testing/src/fixtures/login_challenges.rs)
- [crates/schema/public/enums/src/by_table/media_files/media_file_class.rs](crates/schema/public/enums/src/by_table/media_files/media_file_class.rs)
- [crates/schema/public/enums/src/by_table/media_files/mod.rs](crates/schema/public/enums/src/by_table/media_files/mod.rs)
- [crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_action.rs](crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_action.rs)
- [crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_entity_type.rs](crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_entity_type.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/endpoint_integration_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/endpoint_integration_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/handlers.rs](crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/handlers.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs](crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/alerts/moderation_send_alert_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/alerts/moderation_send_alert_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/wallets/moderator_add_banked_balance_to_wallet_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/wallets/moderator_add_banked_balance_to_wallet_handler.rs)
- [frontend/apps/artcraft-webapp/src/pages/login/desktop-login.spec.tsx](frontend/apps/artcraft-webapp/src/pages/login/desktop-login.spec.tsx)
- [frontend/apps/artcraft-webapp/src/pages/login/login-bridge-continuation.spec.tsx](frontend/apps/artcraft-webapp/src/pages/login/login-bridge-continuation.spec.tsx)
- [frontend/libs/login/src/lib/desktop-login-approval.tsx](frontend/libs/login/src/lib/desktop-login-approval.tsx)

</details>



This page documents the database architecture, SQL migration runner patterns, squashed schema references, and key table designs within the `artcraft-services` backend. It covers the schema for asset tracking (`media_files`), user management, wallets, analytics events, and the cryptographic device login challenge bridge (`user_login_challenges`).

---

## 1. Migration Infrastructure & Squashed Schema Workflow

Database changes are managed via versioned migration directories containing `up.sql` and `down.sql` files under `_database/sql/migrations/`. To simplify bootstrapping and schema comprehension, the repository maintains manually squashed views of core table definitions under `_database/sql/migrations_squashed/`. 

- Migrations run sequentially via SQLx-compatible runners.
- Schema modifications (such as altering `user_sessions` or adding columns to `media_files`) require dual-deploy strategies where structural additions (nullable columns or new tables) precede application code releases.
- Materialized schemas under `_database/sql/migrations_squashed/user_tables/` and related directories serve as the single source of truth for table definitions [_database/sql/user_login_challenges.md:16-29]().

Sources:
- `_database/sql/user_login_challenges.md:16-29`

---

## 2. Core Table: `media_files` & Asset Classification

The `media_files` table stores records for both direct user uploads and downstream machine learning inference or processing results. Assets are classified by coarse classes (`media_class`), specific formats (`media_type`), and originating product subsystems (`origin_product_category`).

```mermaid
graph TD
  A["ClientRequest"] --> B["handlers.rs"]
  B --> C["media_files Table"]
  C --> D["MediaFileType::try_from_mime_type"]
  D --> E["MediaFileClass::to_media_class"]

  classDef default stroke:#000,fill:none;
```
*Figure 1: Media file ingestion and classification data flow linking API routes to database models.*

- **Primary Identification:** Files are indexed by a public `token` (`VARCHAR(32)`) alongside an auto-incrementing internal `id` used exclusively for database replication [_database/sql/migrations_squashed/media_files.sql:15-20]().
- **Origin Tracking:** `origin_category` categorizes ingestion channels (`inference`, `upload`, `device_api`, `studio`), while `origin_product_category` scopes assets to specific product suites (`face_animator`, `studio`, `tts`, `image_gen`) [_database/sql/migrations_squashed/media_files.sql:28-63]().
- **Type Resolution:** File extensions and mime types map to `MediaFileType` variants, which resolve programmatically to broad classes like `Audio`, `Image`, `Video`, `Mesh`, `Splat`, `Dimensional`, and `Project` [crates/schema/public/enums/src/by_table/media_files/media_file_class.rs:16-199]().

Sources:
- `_database/sql/migrations_squashed/media_files.sql:15-150`
- `crates/schema/public/enums/src/by_table/media_files/media_file_class.rs:16-214`

---

## 3. Core Table: `users`, `wallets`, & Audit Logs

User accounts, cryptographic API credentials, financial ledgers, and administrative actions are governed by strict database constraints and enum mappings:
- **Users & Sessions:** Managed through `users` and `user_sessions`. Cookie-based sessions incorporate a nullable provenance column (`maybe_creation_type` mapping to `UserWebSessionCreationType`) to track whether a session originated via `DirectLogin`, `DeviceApproval`, or `Impersonation` [_database/sql/user_login_challenges.md:22-38]().
- **Staff Audit Logs:** Sensitive administrative operations—such as mutating feature flags, adjusting wallet banked balances, or issuing bans—are recorded in `staff_audit_logs`. The `StaffAuditAction` enum enumerates valid actions like `ImpersonateUserRequest`, `BanUser`, `AddWalletBankedBalance`, and `EditUserFeatureFlags` [crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_action.rs:8-47]().
  - The `StaffAuditAction::SendAlert` variant is used when staff send a manual alert via the pager system [crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_action.rs:36-37](), which is logged by the `moderation_send_alert_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/alerts/moderation_send_alert_handler.rs:80-81]().
  - The `StaffAuditAction::AddWalletBankedBalance` variant is used when staff add banked balance to a wallet [crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_action.rs:32-33](), handled by `moderator_add_banked_balance_to_wallet_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/wallets/moderator_add_banked_balance_to_wallet_handler.rs:80-81]().
  - The `StaffAuditAction::ChangeUserEmail` variant is used when staff change a user's email address [crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_action.rs:44-45](). This action is recorded in the `user_email_changes` table, which tracks historical email modifications [crates/schema/database/mysql_queries/src/queries/users/user_email_changes/insert_user_email_change.rs:1-40]().

Sources:
- `_database/sql/user_login_challenges.md:22-38`
- `crates/schema/public/enums/src/by_table/staff_audit_logs/staff_audit_action.rs:8-47`
- `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/alerts/moderation_send_alert_handler.rs:80-81`
- `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/wallets/moderator_add_banked_balance_to_wallet_handler.rs:80-81`
- `crates/schema/database/mysql_queries/src/queries/users/user_email_changes/insert_user_email_change.rs:1-40`

---

## 4. Core Table & Device Login Bridge: `user_login_challenges`

The `user_login_challenges` table implements an ArtCraft session bridge enabling desktop applications to authenticate securely by leveraging an authenticated browser session (borrowing design patterns from RFC 8628 device authorization) [_database/sql/user_login_challenges.md:8-14]().

```mermaid
stateDiagram-v2
  [*] --> pending: create_challenge
  pending --> approved: decide_challenge (approve=true)
  pending --> failed: decide_challenge (approve=false)
  pending --> failed: expiration_deadline
  approved --> failed: expiration_deadline_before_redemption
  approved --> redeemed: mark_redeemed (mint session)
  redeemed --> [*]
  failed --> [*]
```
*Figure 2: State machine governing `user_login_challenges` lifecycle transitions.*

### Cryptographic Security & Credential Isolation
Challenges generate two independent 32-byte CSPRNG secrets encoded as unpadded base64url strings (43 ASCII characters). The database stores only the SHA-256 digest in uniquely indexed `BINARY(32)` columns (`approval_token_sha256` and `device_token_sha256`) [_database/sql/user_login_challenges.md:46-50]().

| Credential | Destination | Purpose |
| :--- | :--- | :--- |
| `token` | Internal Logs / Support | Identifying rows without authentication [_database/sql/user_login_challenges.md:54-56]() |
| `approval_token` | Desktop URL / QR Code | Authenticated approval or decline via browser session [_database/sql/user_login_challenges.md:57-57]() |
| `device_token` | Initiating Desktop App | Polling and collecting the authorized session [_database/sql/user_login_challenges.md:58-58]() |
| `confirmation_code` | Visual UI Comparison | 8-character human-readable code (`BCDFGHJKLMNPQRSTVWXZ`) [_database/sql/user_login_challenges.md:59-61]() |

### Code Entity Mapping
```mermaid
graph TD
  sub5["security.rs"] -->|request_ip [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs:31-33]()| sub1
  sub5 -->|new_secret [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs:35-39]() & secret_hash [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs:41-50]()| sub2
  sub5 -->|require_approval_origin [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs:59-71]()| sub2
  sub2["handlers.rs::create / review / decide"] -->|create_challenge / lock_by_device| sub3["mysql_queries"]
  sub3 -->|executes SQL transaction| sub4[("MySQL Database")]

  classDef default stroke:#000,fill:none;
```
*Figure 3: Mapping natural language device login flows to concrete Rust modules (`handlers.rs`, `security.rs`, and `mysql_queries`).*

- **Security & Rate Limiting Helpers:** Implemented in `crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs`, handling secret generation [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs:35-39](), SHA-256 digest computation [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs:41-50](), origin checks [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs:59-71](), and in-memory rate limiting [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs:75-91]().
- **HTTP Endpoints:** Configured and executed in `crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/handlers.rs`, providing `/create`, `/review`, `/decide`, and `/poll` routes under `/v1/login_challenges` with strict `Cache-Control: no-store` headers [crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/handlers.rs:30-32]().
- **Frontend Integration:** The frontend application (`artcraft-webapp`) handles the user-facing aspects of the login challenge.
  - `DesktopLoginApproval` component [frontend/libs/login/src/lib/desktop-login-approval.tsx:15-108]() manages the UI for reviewing and deciding on login challenges, including displaying the confirmation code and requesting IP.
  - The `LoginChallengesApi` client [frontend/libs/login/src/lib/desktop-login-approval.tsx:3-3]() is used to `review` [frontend/libs/login/src/lib/desktop-login-approval.tsx:30-30]() and `decide` [frontend/libs/login/src/lib/desktop-login-approval.tsx:70-70]() on challenges.
  - The `login-bridge-context` [frontend/libs/login/src/lib/desktop-login-approval.tsx:4-4]() is used to capture and clear the approval token from session storage.
  - Frontend tests ensure the flow correctly preserves the consent destination through various authentication paths (Google SSO, password login, password reset) without exposing bridge tokens to external providers [frontend/apps/artcraft-webapp/src/pages/login/login-bridge-continuation.spec.tsx:52-107]().
  - The `DesktopLogin` page [frontend/apps/artcraft-webapp/src/pages/login/desktop-login.spec.tsx:15-136]() specifically handles the `/login/desktop` route, processing the `approval_token` from the URL fragment and interacting with the API.

Sources:
- `_database/sql/user_login_challenges.md:46-116`
- `crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/security.rs:31-91`
- `crates/service/web/storyteller_web/src/http_server/endpoints/login_challenges/handlers.rs:30-115`
- `frontend/libs/login/src/lib/desktop-login-approval.tsx:15-108`
- `frontend/libs/login/src/lib/desktop-login-approval.tsx:3-3`
- `frontend/libs/login/src/lib/desktop-login-approval.tsx:30-30`
- `frontend/libs/login/src/lib/desktop-login-approval.tsx:70-70`
- `frontend/libs/login/src/lib/desktop-login-approval.tsx:4-4`
- `frontend/apps/artcraft-webapp/src/pages/login/login-bridge-continuation.spec.tsx:52-107`
- `frontend/apps/artcraft-webapp/src/pages/login/desktop-login.spec.tsx:15-136`

---

## 5. Analytics SQL & Backfill Operations

Analytical queries and background aggregations (such as user spend analytics and quota calculations) run against normalized event ledgers. 
- Spend events and credit debits aggregate metrics across generation jobs.
- Operational CLIs (`db-backfill`, `db-cleanup`, `db-backup`) interact directly with MySQL connection pools via SQLx query bindings to maintain data integrity across asynchronous workers and background job loops.

Sources:
- `_database/sql/user_login_challenges.md:1-116`

---

# Page: mysql_queries Crate & sqlx Offline Cache

# mysql_queries Crate & sqlx Offline Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sqlx/query-03919ba8286d18980ecaa0038df76f43f5388db0d3838181fa8f15f4cbb932af.json](.sqlx/query-03919ba8286d18980ecaa0038df76f43f5388db0d3838181fa8f15f4cbb932af.json)
- [.sqlx/query-258ac40d3fab39f110e1e82d50e73542423bfe9a21f8127e6cd83214c1726e25.json](.sqlx/query-258ac40d3fab39f110e1e82d50e73542423bfe9a21f8127e6cd83214c1726e25.json)
- [.sqlx/query-314904656a333caa75a8644e73f4d338b7bd6f68c7ea9e37b5bc7f7b257bf34d.json](.sqlx/query-314904656a333caa75a8644e73f4d338b7bd6f68c7ea9e37b5bc7f7b257bf34d.json)
- [.sqlx/query-4d45f5ce213627465e991eaec9b509100e22c614367b67ab026b5edd70927ea5.json](.sqlx/query-4d45f5ce213627465e991eaec9b509100e22c614367b67ab026b5edd70927ea5.json)
- [.sqlx/query-57a63d507ccd60824e0cf346a6aa3d69b1e34361294f7e90733a497cb8643908.json](.sqlx/query-57a63d507ccd60824e0cf346a6aa3d69b1e34361294f7e90733a497cb8643908.json)
- [.sqlx/query-62b3e2e058331a6819acd98c634b3bf2d10aa38d43b49ab69fb8637497beec2f.json](.sqlx/query-62b3e2e058331a6819acd98c634b3bf2d10aa38d43b49ab69fb8637497beec2f.json)
- [.sqlx/query-6c0a2cb31a3241fc6cd0b6738901a31bd91298f131d3b87744c698e92eaec34b.json](.sqlx/query-6c0a2cb31a3241fc6cd0b6738901a31bd91298f131d3b87744c698e92eaec34b.json)
- [.sqlx/query-6ca0fcdf495624cf347f612586868f6dea93f52d9f942a92dcd2b3e6aba7c63c.json](.sqlx/query-6ca0fcdf495624cf347f612586868f6dea93f52d9f942a92dcd2b3e6aba7c63c.json)
- [.sqlx/query-8bd7ddec0966c742754a278000902c7d5059237ef312c638817a465dcb1979de.json](.sqlx/query-8bd7ddec0966c742754a278000902c7d5059237ef312c638817a465dcb1979de.json)
- [.sqlx/query-96599b4854248d84188b092db84edb50dc5402bb7771fd8ea96a96ad43e732c0.json](.sqlx/query-96599b4854248d84188b092db84edb50dc5402bb7771fd8ea96a96ad43e732c0.json)
- [.sqlx/query-a3cf13dd4272af3b8fbcddba1f1ea711e64f57fb114886d60d4ae2937c56841d.json](.sqlx/query-a3cf13dd4272af3b8fbcddba1f1ea711e64f57fb114886d60d4ae2937c56841d.json)
- [.sqlx/query-ae34c2ce11250786962be50f167f15f6d2d023afe2bb31994d21a1007d81e0a0.json](.sqlx/query-ae34c2ce11250786962be50f167f15f6d2d023afe2bb31994d21a1007d81e0a0.json)
- [.sqlx/query-be70e3bd4a946da7bd66a29a94e659b25f40a33ef5973a8ff34bfabe08db4051.json](.sqlx/query-be70e3bd4a946da7bd66a29a94e659b25f40a33ef5973a8ff34bfabe08db4051.json)
- [.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json](.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json)
- [.sqlx/query-cfeb095db83dfad895835d509818ecccc6cb9da2b32b5155e5ca29d56d3b7fc0.json](.sqlx/query-cfeb095db83dfad895835d509818ecccc6cb9da2b32b5155e5ca29d56d3b7fc0.json)
- [.sqlx/query-d243270734f48fce2f5072ddbde224abf24858c6484995949c98382aa58840a7.json](.sqlx/query-d243270734f48fce2f5072ddbde224abf24858c6484995949c98382aa58840a7.json)
- [.sqlx/query-d88098343686ded52a71fc45a1b96d28ea3003975d6e7d20eee2022aa31d8189.json](.sqlx/query-d88098343686ded52a71fc45a1b96d28ea3003975d6e7d20eee2022aa31d8189.json)
- [.sqlx/query-f1d41ad17cb01f5aef0ce2eea042ccb3e5e649365a0befaf0f46492b75523442.json](.sqlx/query-f1d41ad17cb01f5aef0ce2eea042ccb3e5e649365a0befaf0f46492b75523442.json)
- [_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/down.sql](_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/down.sql)
- [_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/up.sql](_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/up.sql)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mark_minimax_job_failure.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mark_minimax_job_failure.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mark_minimax_job_success.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mark_minimax_job_success.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/minimax_worker_model.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/minimax_worker_model.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/obtain_minimax_job.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/minimax_jobs/obtain_minimax_job.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/internal/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/internal/mod.rs)
- [crates/api_clients/kinovi_web_client/src/requests/poll_orders/poll_orders.rs](crates/api_clients/kinovi_web_client/src/requests/poll_orders/poll_orders.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_executor.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_executor.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_from_job.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_from_job.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/mod.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/insert_media_file_from_studio_scene_render.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/insert_media_file_from_studio_scene_render.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/insert_cover_media_file.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/insert_cover_media_file.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/mod.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/mod.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/mod.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/mod.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_one_order.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_one_order.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_audio_job.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_audio_job.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_cover_image.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_cover_image.rs)
- [script/rust/sqlx_codegen_database.sh](script/rust/sqlx_codegen_database.sh)

</details>



The `mysql_queries` crate (`crates/schema/database/mysql_queries`) serves as the core data access layer for the backend workspace, housing all parameterized SQL queries, domain-specific query builders, transaction managers, and insert pipelines targeting MySQL. Because production builds compile without live database connectivity, the workspace relies on the SQLx offline query cache (`.sqlx/` JSON metadata files) maintained by automated shell tooling.

---

## 1. Query Module Organization & Insert Builders

Queries are partitioned hierarchically by domain entities (e.g., `media_files`, `model_weights`, `users`, `wallets`). Within each domain directory, operations are split into specialized folders such as `list`, `create`, `update`, and `filters`.

For complex mutation flows, the crate implements fluent builder structs that mimic an ORM while preserving compile-time type safety via SQLx. For example, `MediaFileInsertBuilder` manages optional and mandatory fields for inserting records into `media_files`:

```rust
pub struct MediaFileInsertBuilder {
  maybe_creator_user_token: Option<UserToken>,
  maybe_creator_anonymous_visitor_token: Option<AnonymousVisitorTrackingToken>,
  creator_ip_address: Option<String>,
  creator_set_visibility: Visibility,
  media_file_class: MediaFileClass,
  media_file_type: Option<MediaFileType>,
  // ... additional media and origin metadata fields
}
```
Cited from `[crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs:26-95]()`

The builder delegates execution to generic transaction wrappers like `insert_media_file_generic`, which acquire connection pools, allocate per-user synthetic IDs transactionally, and invoke low-level executors (`[crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic.rs:119-125]()`).

```mermaid
graph TD
    A["MediaFileInsertBuilder"] -->|builds configuration| B["insert_media_file_generic"]
    B -->|acquires transaction pool| C["transactional_increment_generic_synthetic_id"]
    B -->|calls executor| D["insert_media_file_generic_executor"]
    D -->|persists row via SQLx| E["MySQL Database"]
```
Sources: `[crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs:26-95]`, `[crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic.rs:119-125]()`

A concrete example of `MediaFileInsertBuilder` usage can be seen in the `process_successful_audio_job` function, where it's used to prepare media file records before committing them to the database within a transaction. This ensures that all related media files and the job status are updated atomically. `[crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_audio_job.rs:101-106]()`

```mermaid
graph TD
    subgraph "Kinovi Order Processing"
        A[("KinoviWebClient::poll_orders")] --> B{{"process_one_order"}};
        B --> C{"TaskStatus::Completed"};
        C --> D{"OrderMediaType::Audio"};
        D --> E["process_successful_audio_job"];
    end

    subgraph "Audio Job Processing"
        E --> F["Download Audio Bytes"];
        F --> G["MediaFileInsertBuilder::new()"];
        G --> H["MediaFileInsertBuilder::insert_acquire()"];
        H --> I["MySQL Transaction"];
        I --> J["mark_generic_inference_job_successfully_done_by_token_with_executor"];
        J --> K["Transaction Commit"];
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
Sources: `[crates/api_clients/kinovi_web_client/src/requests/poll_orders/poll_orders.rs:151-194]`, `[crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_one_order.rs:15-61]`, `[crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_audio_job.rs:30-151]`, `[crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs:97-131]()`

---

## 2. Keyset Pagination & Optimized Query Patterns

To prevent performance degradation on large tables, list queries enforce keyset and bounded subquery pagination patterns. 

For instance, `list_media_files_for_user` splits pagination into two phases:
1. It selects a bounded page of primary keys (`id`) from a derived subquery utilizing an explicit index hint (`FORCE INDEX (idx_creator_created_at)`) to avoid expensive index-merge operations.
2. It joins large auxiliary tables (`prompts`, `model_weights`, `entity_stats`) only against the restricted ID subset.

```rust
pub async fn list_media_files_for_user<'c, T>(
  args: ListMediaFileForUserArgs<'_, T>,
) -> Result<Vec<MediaFileListItem>, sqlx::Error>
where
  T: Executor<'c, Database = MySql>,
{
  let order = if args.sort_ascending { " ASC" } else { " DESC" };
  let mut query = QueryBuilder::<MySql>::new(format!("SELECT {RESULT_FIELDS} FROM (SELECT m.id "));
  query.push("FROM media_files m FORCE INDEX (idx_creator_created_at) ");
  args.filters.push_predicates(&mut query);
  query.push(" ORDER BY m.created_at").push(order).push(", m.id").push(order);
  query.push(" LIMIT ").push_bind(args.limit as u64);
  query.push(" OFFSET ").push_bind(args.offset as u64);
  // Outer join phase...
```
Cited from `[crates/schema/database/mysql_queries/src/queries/media_files/list/list_media_files_for_user.rs:64-98]()`

Sources: `[crates/schema/database/mysql_queries/src/queries/media_files/list/list_media_files_for_user.rs:1-98]()`

---

## 3. SQLx Offline Cache & Regeneration Workflow

SQLx compile-time query verification normally requires an active database connection during compilation. To support offline CI/CD pipelines and containerized builds, SQLx uses an offline JSON cache stored in the workspace root `.sqlx/` directory. Each query macro output corresponds to a specific JSON descriptor containing parameter and column type descriptions:

- `[.sqlx/query-314904656a333caa75a8644e73f4d338b7bd6f68c7ea9e37b5bc7f7b257bf34d.json:1-25]()`: Validates parameter bindings for user badge lookups.
- `[.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json:1-102]()`: Validates session authentication queries.
- `[.sqlx/query-62b3e2e058331a6819acd98c634b3bf2d10aa38d43b49ab69fb8637497beec2f.json:1-113]()`: Validates API key authentication queries.
- `[.sqlx/query-6c0a2cb31a3241fc6cd0b6738901a31bd91298f131d3b87744c698e92eaec34b.json:1-142]()`: Validates model weight retrieval queries.
- `[.sqlx/query-a3cf13dd4272af3b8fbcddba1f1ea711e64f57fb114886d60d4ae2937c56841d.json:1-155]()`: Another example of model weight retrieval query.

### Regeneration Script
When database schemas or queries change, developers regenerate the query cache using `script/rust/sqlx_codegen_database.sh`. The script operates through the following sequence:
1. Cleans cached build artifacts for `mysql_queries` to force macro re-expansion (`[script/rust/sqlx_codegen_database.sh:56-56]()`).
2. Temporarily disables offline mode by setting `SQLX_OFFLINE=false` (`[script/rust/sqlx_codegen_database.sh:59-59]()`).
3. Connects to the development database URL and executes `cargo sqlx prepare` (`[script/rust/sqlx_codegen_database.sh:30-38]()`).
4. Atomically stages and replaces the `.sqlx/` JSON files (`[script/rust/sqlx_codegen_database.sh:40-51]()`).

```mermaid
graph TD
    A["script/rust/sqlx_codegen_database.sh"] -->|cargo clean -p mysql_queries| B["mysql_queries Crate"]
    B -->|SQLX_OFFLINE=false cargo sqlx prepare| C["Live MySQL Database"]
    C -->|generates query metadata JSON| D[".sqlx/query-*.json Cache"]
    D -->|SQLX_OFFLINE=true allows compilation| E["storyteller_web Production Build"]
```
Sources: `[script/rust/sqlx_codegen_database.sh:1-65]`, `[.sqlx/query-314904656a333caa75a8644e73f4d338b7bd6f68c7ea9e37b5bc7f7b257bf34d.json:1-25]`, `[.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json:1-102]`, `[.sqlx/query-62b3e2e058331a6819acd98c634b3bf2d10aa38d43b49ab69fb8637497beec2f.json:1-113]`, `[.sqlx/query-6c0a2cb31a3241fc6cd0b6738901a31bd91298f131d3b87744c698e92eaec34b.json:1-142]`, `[.sqlx/query-a3cf13dd4272af3b8fbcddba1f1ea711e64f57fb114886d60d4ae2937c56841d.json:1-155]()`

---

## 4. mysql_testing Fixtures & Integration Verification

Integration tests for query modules reside in the `mysql_testing` crate (`crates/schema/database/mysql_testing`). These tests spin up test harnesses or execute against seeded MySQL instances to verify complex repository logic, such as user media library filters, pagination boundaries, and transactional consistency.

Sources: `[crates/schema/database/mysql_testing/tests/user_media_library.rs]()`

---

# Page: Shared Enums, Tokens & API Definitions

# Shared Enums, Tokens & API Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_database/sql/migrations_squashed/user_tables/user_sessions.sql](_database/sql/migrations_squashed/user_tables/user_sessions.sql)
- [crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/legacy_media_file_cover_image_details.rs](crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/legacy_media_file_cover_image_details.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/media_file_origin_details.rs](crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/media_file_origin_details.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/simple_entity_stats.rs](crates/api_clients/artcraft/artcraft_api_defs/src/common/responses/simple_entity_stats.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/lib.rs](crates/api_clients/artcraft/artcraft_api_defs/src/lib.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/list_media_files_for_user_v2.rs](crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/list_media_files_for_user_v2.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/user_media_file_list_item.rs](crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/user_media_file_list_item.rs)
- [crates/api_clients/artcraft/artcraft_client/src/datatypes/common_enums/generation/api_client_generation_provider.rs](crates/api_clients/artcraft/artcraft_client/src/datatypes/common_enums/generation/api_client_generation_provider.rs)
- [crates/schema/database/mysql_queries/src/queries/mod.rs](crates/schema/database/mysql_queries/src/queries/mod.rs)
- [crates/schema/database/mysql_testing/src/fixtures/mod.rs](crates/schema/database/mysql_testing/src/fixtures/mod.rs)
- [crates/schema/database/mysql_testing/src/lib.rs](crates/schema/database/mysql_testing/src/lib.rs)
- [crates/schema/public/enums/src/by_table/mod.rs](crates/schema/public/enums/src/by_table/mod.rs)
- [crates/schema/public/enums/src/common/generation_provider.rs](crates/schema/public/enums/src/common/generation_provider.rs)
- [crates/schema/public/tokens/src/prefixes.rs](crates/schema/public/tokens/src/prefixes.rs)
- [crates/schema/public/tokens/src/tokens/mod.rs](crates/schema/public/tokens/src/tokens/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/update_gpt_image_job_status_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/update_gpt_image_job_status_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_v2_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_v2_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/user_media_file_response.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/user_media_file_response.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/common_utils/try_parse_generation_provider.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/common_utils/try_parse_generation_provider.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/support.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/support.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/add_routes.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/add_application_routes.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/mod.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/user_media_endpoint_tests.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/user_media_endpoint_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/mod.rs](crates/service/web/storyteller_web/src/http_server/routes/mod.rs)
- [frontend/apps/artcraft-webapp/public/images/services/minimax.svg](frontend/apps/artcraft-webapp/public/images/services/minimax.svg)
- [frontend/libs/api-enums/src/lib/common/generation_provider.ts](frontend/libs/api-enums/src/lib/common/generation_provider.ts)
- [frontend/libs/common/src/lib/enums/GenerationProvider.ts](frontend/libs/common/src/lib/enums/GenerationProvider.ts)
- [frontend/libs/components/model-selector/src/lib/provider-icons.tsx](frontend/libs/components/model-selector/src/lib/provider-icons.tsx)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelCreator.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelCreator.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIconForId.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIconForId.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIcons.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIcons.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelDescriptions.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelDescriptions.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelFamilies.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelFamilies.ts)
- [frontend/libs/model-list/src/lib/lists/AllModelsById.ts](frontend/libs/model-list/src/lib/lists/AllModelsById.ts)
- [frontend/libs/omni-gen/src/index.ts](frontend/libs/omni-gen/src/index.ts)
- [frontend/libs/omni-gen/src/lib/omni-gen-hooks.ts](frontend/libs/omni-gen/src/lib/omni-gen-hooks.ts)

</details>



## Purpose and Scope

This leaf page details the implementation of shared data contracts, public enums, feature flags, and token prefix conventions across the `artcraft-services` monorepo. Specifically, it covers `crates/schema/public` (enums and unique token ID prefixes) and `artcraft_api_defs` (request/response DTO contracts shared between the Rust Actix-web backend and the TypeScript frontend clients).

Sources: `[crates/schema/public/enums/src/by_table/users/user_feature_flag.rs:1-160]`, `[crates/schema/public/tokens/src/prefixes.rs:1-186]`, `[crates/api_clients/artcraft/artcraft_api_defs/src/lib.rs:1-23]()`

---

## 1. Public Enums & Feature Flags

The `crates/schema/public/enums` library houses domain enums that are persisted to MySQL databases and shared across internal microservices. A primary example is `UserFeatureFlag`, which manages granular access to beta models, developer tooling, and experimental features [crates/schema/public/enums/src/by_table/users/user_feature_flag.rs:17-64].

`UserFeatureFlag` values are stored in the database as comma-separated `VARCHAR` fields inside the `users` table and parsed at runtime using `UserSessionFeatureFlags` [crates/schema/public/enums/src/by_table/users/user_feature_flag.rs:11-16], `[crates/service/web/storyteller_web/src/http_server/user_lookup/user_session/session_utils/lookup/user_session_feature_flags.rs:25-38]`.

### Feature Flag Evaluation and Enforcement

Endpoints evaluate user sessions against required feature flags to gate access to assets like Minimax models or QuickTime video output formats [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/models/video/omni_gen_video_models_handler.rs:34-115].

```mermaid
graph TD
    sub53_Client["Client Request"] --> sub53_Handler["omni_gen_video_models_handler"]
    sub53_Handler --> sub53_Session["session_checker.maybe_get_user_session_from_connection"]
    sub53_Session --> sub53_Flags["UserSessionFeatureFlags::new"]
    sub53_Flags --> sub53_Check{"can_use_minimax()"}
    sub53_Check -- "True" --> sub53_Full["Expose Minimax Models"]
    sub53_Check -- "False" --> sub53_Filtered["remove_models() Gated Set"]
```
*Figure 1: Feature flag evaluation flow for video model visibility.*

Sources: `[crates/schema/public/enums/src/by_table/users/user_feature_flag.rs:17-64]`, `[crates/service/web/storyteller_web/src/http_server/user_lookup/user_session/session_utils/lookup/user_session_feature_flags.rs:25-38]`, `[crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/models/video/omni_gen_video_models_handler.rs:34-115]()`

---

## 2. Token Prefixes & Entity Identification

To eliminate ambiguity when manually debugging database records, every primary key and token in the system carries a distinct prefix implemented via the `PrefixGenerator` trait [crates/schema/public/tokens/src/prefixes.rs:9-21, 108-110].

### Modern Stripe-Style vs. Legacy Prefixes

The codebase transitioned from legacy colon-suffixed identifiers (e.g., `U:` for users, `API:` for external API tokens) to modern Stripe-style underscore-suffixed prefixes [crates/schema/public/tokens/src/prefixes.rs:13-21]. Underscore-terminated tokens allow operators to double-click and select the entire string across all major operating systems during log analysis or database queries.

```mermaid
graph TD
    sub53_TokenInput["Raw Token String"] --> sub53_Classifier{Prefix Match}
    sub53_Classifier -->|"user_*"| sub53_EntityUser["TokenPrefix::User"]
    sub53_Classifier -->|"api_key_*"| sub53_EntityApiKey["TokenPrefix::ApiKey"]
    sub53_Classifier -->|"m_*"| sub53_EntityMedia["TokenPrefix::MediaFile"]
    sub53_Classifier -->|"API: / INT_API:"| sub53_EntityLegacy["LegacyTokenPrefix (Colon-suffixed)"]
```
*Figure 2: Token prefix namespace routing and classification.*

Key mappings defined in `TokenPrefix` include:
- `User`: `"user_"` [crates/schema/public/tokens/src/prefixes.rs:144]
- `ApiKey`: `"api_key_"` [crates/schema/public/tokens/src/prefixes.rs:116]
- `MediaFile`: `"m_"` [crates/schema/public/tokens/src/prefixes.rs:133]
- `InferenceJob`: `"jinf_"` [crates/schema/public/tokens/src/prefixes.rs:129]

Sources: `[crates/schema/public/tokens/src/prefixes.rs:9-186]()`

---

## 3. API Definitions & Contracts (`artcraft_api_defs`)

The `artcraft_api_defs` crate defines all request bodies, query parameter structs, and response serialization contracts shared between backend endpoints and frontend API clients [crates/api_clients/artcraft/artcraft_api_defs/src/lib.rs:1-23].

### Endpoint DTO Integration

Handlers such as `create_api_key_handler` import their strongly typed contracts directly from `artcraft_api_defs` [crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs:8-34]. For instance, `CreateApiKeyRequest` and `CreateApiKeySuccessResponse` dictate the payload shape for `/v1/api_keys/create` [crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs:23-39].

The `artcraft_api_defs` crate is organized into modules corresponding to different API domains, mirroring the endpoint structure in `storyteller_web` [crates/api_clients/artcraft/artcraft_api_defs/src/lib.rs:1-24], [crates/service/web/storyteller_web/src/http_server/endpoints/mod.rs:1-41]. For example, `artcraft_api_defs::media_file::list` contains definitions for listing media files, which are used by `list_media_files_for_user_v2_handler` [crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/mod.rs:1-4], [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_v2_handler.rs:1-30].

```mermaid
graph TD
    sub53_Frontend["Frontend Client (TypeScript)"] --> sub53_ApiDefs["artcraft_api_defs (Rust/TypeScript)"]
    sub53_ApiDefs --> sub53_Backend["storyteller_web (Rust)"]

    sub53_ApiDefs -- "Request/Response Structs" --> sub53_Generate["artcraft_api_defs::generate"]
    sub53_ApiDefs -- "Request/Response Structs" --> sub53_MediaFile["artcraft_api_defs::media_file"]
    sub53_ApiDefs -- "Request/Response Structs" --> sub53_Users["artcraft_api_defs::users"]

    sub53_Backend -- "Uses" --> sub53_GenerateHandler["endpoints::generate::*"]
    sub53_Backend -- "Uses" --> sub53_MediaFileHandler["endpoints::media_files::*"]
    sub53_Backend -- "Uses" --> sub53_UsersHandler["endpoints::users::*"]

    sub53_GenerateHandler -- "Handles" --> sub53_OmniGenVideoRequest["OmniGenVideoCostAndGenerateRequest"]
    sub53_MediaFileHandler -- "Handles" --> sub53_ListMediaFilesRequest["ListMediaFilesForUserV2Request"]
    sub53_UsersHandler -- "Handles" --> sub53_CreateAccountRequest["CreateAccountRequest"]
```
*Figure 3: `artcraft_api_defs` integration with frontend and backend.*

Sources: `[crates/api_clients/artcraft/artcraft_api_defs/src/lib.rs:1-23]`, `[crates/service/web/storyteller_web/src/http_server/endpoints/api_keys/create_api_key_handler.rs:23-39]`, `[crates/api_clients/artcraft/artcraft_api_defs/src/media_file/list/mod.rs:1-4]`, `[crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_media_files_for_user_v2_handler.rs:1-30]`, `[crates/service/web/storyteller_web/src/http_server/endpoints/mod.rs:1-41]()`

---

## 4. Generation Provider Enums

The `GenerationProvider` enum, defined in `crates/schema/public/enums/src/common/generation_provider.rs`, represents the various AI model providers integrated into the platform. This enum is crucial for routing generation requests, displaying provider-specific icons in the frontend, and tracking costs.

The enum is also mirrored in the frontend at `frontend/libs/api-enums/src/lib/common/generation_provider.ts` to ensure type safety and consistency across the full stack.

```typescript
// frontend/libs/api-enums/src/lib/common/generation_provider.ts
export enum GenerationProvider {
  Artcraft = "artcraft",
  Fal = "fal",
  Grok = "grok",
  Midjourney = "midjourney",
  Sora = "sora",
  WorldLabs = "world_labs",
  Higgsfield = "higgsfield",
  Krea = "krea",
  Leonardo = "leonardo",
  Magnific = "magnific",
  Openart = "openart",
  Picsart = "picsart",
  Pixverse = "pixverse",
  Runway = "runway",
}
```
[frontend/libs/api-enums/src/lib/common/generation_provider.ts:2-17]()

### Provider Icon Mapping

The frontend component `provider-icons.tsx` maps `GenerationProvider` values to `ModelCreator` enums to retrieve appropriate icons for display in the UI [frontend/libs/components/model-selector/src/lib/provider-icons.tsx:6-17]. This allows for a consistent visual representation of model creators and generation providers.

```typescript
// frontend/libs/components/model-selector/src/lib/provider-icons.tsx
const GENERATION_PROVIDER_TO_CREATOR: Partial<Record<GenerationProvider, ModelCreator>> = {
  [GenerationProvider.Artcraft]: ModelCreator.ArtCraft,
  [GenerationProvider.Grok]: ModelCreator.Grok,
  [GenerationProvider.Midjourney]: ModelCreator.Midjourney,
  [GenerationProvider.Sora]: ModelCreator.OpenAi,
  [GenerationProvider.WorldLabs]: ModelCreator.WorldLabs,
  [GenerationProvider.Fal]: ModelCreator.Fal,
  [GenerationProvider.Higgsfield]: ModelCreator.Higgsfield,
  [GenerationProvider.Krea]: ModelCreator.Krea,
  [GenerationProvider.Openart]: ModelCreator.OpenArt,
  [GenerationProvider.Runway]: ModelCreator.Runway,
};
```
[frontend/libs/components/model-selector/src/lib/provider-icons.tsx:6-17]()

The `ModelCreator` enum itself is defined in `frontend/libs/model-list/src/lib/classes/metadata/ModelCreator.ts` and provides a comprehensive list of model creators, including those not directly mapped to a `GenerationProvider`. Icons for these creators are resolved via `ModelCreatorIcons.ts` [frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIcons.ts:9-31].

```mermaid
graph TD
    sub53_GenProvider["GenerationProvider (Rust/TS)"] --> sub53_ProviderIconMap["GENERATION_PROVIDER_TO_CREATOR (TS)"]
    sub53_ProviderIconMap --> sub53_ModelCreator["ModelCreator (TS)"]
    sub53_ModelCreator --> sub53_GetCreatorIcon["getCreatorIcon()"]
    sub53_GetCreatorIcon --> sub53_IconPath["/images/services/{creator}.svg"]

    sub53_ModelId["Model ID (e.g., 'flux', 'sora')"] --> sub53_GetCreatorIconPathForModelId["getCreatorIconPathForModelId()"]
    sub53_GetCreatorIconPathForModelId --> sub53_ModelList["ALL_MODELS_LIST"]
    sub53_GetCreatorIconPathForModelId --> sub53_ModelIdPrefixCreators["MODEL_ID_PREFIX_CREATORS"]
    sub53_ModelIdPrefixCreators --> sub53_ModelCreator

    sub53_BackendService["storyteller_web"] --> sub53_TryParseGenProvider["try_parse_generation_provider()"]
    sub53_TryParseGenProvider --> sub53_GenProvider
```
*Figure 4: Generation Provider and Model Creator icon resolution flow.*

Sources: `[crates/schema/public/enums/src/common/generation_provider.rs:1-20]`, `[frontend/libs/api-enums/src/lib/common/generation_provider.ts:2-17]`, `[frontend/libs/components/model-selector/src/lib/provider-icons.tsx:6-17]`, `[frontend/libs/model-list/src/lib/classes/metadata/ModelCreator.ts:1-40]`, `[frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIcons.ts:9-31]`, `[frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIconForId.ts:12-38]`, `[crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/common_utils/try_parse_generation_provider.rs:1-20]()`

---

# Page: Billing & Subscriptions

# Billing & Subscriptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/service/plugins/billing/src/stripe/helpers/common_metadata_keys.rs](crates/service/plugins/billing/src/stripe/helpers/common_metadata_keys.rs)
- [crates/service/plugins/billing/src/stripe/helpers/enums/subscription_status_to_reusable_type.rs](crates/service/plugins/billing/src/stripe/helpers/enums/subscription_status_to_reusable_type.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs](crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_json_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_json_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_redirect_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_redirect_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/checkout_session/checkout_session_completed_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/checkout_session/checkout_session_completed_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_deleted_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_deleted_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_updated_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_updated_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer_subscription/common.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer_subscription/common.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_failed.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_failed.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_succeeded_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_succeeded_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_updated_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_updated_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/stripe_webhook_error.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/stripe_webhook_error.rs)
- [crates/service/plugins/billing/src/stripe/traits/mod.rs](crates/service/plugins/billing/src/stripe/traits/mod.rs)
- [crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs](crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs)

</details>



This page provides a high-level overview of the billing and subscription subsystem within `artcraft-services`. The billing infrastructure integrates with Stripe to handle checkout sessions, customer portal redirections, subscription management, and asynchronous webhooks, while tracking user credits and spend analytics across both the Actix-web backend and the Nx/Vite frontend.

As a parent page, this document outlines the core architecture and connects the high-level workflows to their respective child pages. For deep technical details, implementation specifics, and endpoint lists, consult the child pages:
- **[Stripe Checkout & Webhooks](#6.1)**: Detailed coverage of billing plugin crates, checkout session creation (JSON and redirect flows), the customer portal, webhook event handlers, and the signup-with-checkout pipeline.
- **[Plans, Pricing UI & Spend Analytics](#6.2)**: Comprehensive guide to plan list configurations, subscription state libraries, pricing and credit modals, user spend summaries, and re-engagement scoring.

---

## 1. Billing Architecture & Stripe Integration Overview

The backend billing features are primarily housed within dedicated plugin crates under `crates/service/plugins/billing/` [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs:1-14](). These modules abstract Stripe's API contracts and bridge internal user tokens with Stripe customers, subscriptions, and checkout sessions.

When a user initiates a plan purchase or credit top-up, the service resolves internal product keys to Stripe product identifiers using lookup traits [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:42-48](). Metadata such as `user_token`, `username`, `email`, and `tolt_referral` are securely attached to Stripe checkout sessions and subscriptions to maintain traceability between external payments and internal user accounts [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:114-128]().

```mermaid
graph TD
  sub5[""ClientFrontendRequest""] -->|"/v1/billing/stripe/checkout/create_redirect"| sub1[""stripe_create_checkout_session_json_handler""]
  sub1 --> sub2[""stripe_create_checkout_session_shared""]
  sub2 -->|Lookup| sub3[""InternalProductToStripeLookup""]
  sub2 -->|Create Session| sub4[""stripe::Client""]
  sub4 -->|Stripe API| Stripe[""Stripe Checkout Service""]

  sub-wh[""Stripe Webhook""] -->|POST /v1/billing/stripe/webhook| sub6[""stripe_webhook_handler""]
  sub6 -->|Verify IP & Signature| sub7[""Webhook Event Handlers""]
  sub7 -->|Database Log| DB[""MySqlPool""]
```
*Figure 1: High-level architectural flow mapping external client requests and Stripe webhooks to backend handler routines.*

**Sources:**
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs:1-90`
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:33-147`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs:36-141`

---

## 2. Stripe Checkout & Webhooks

The checkout and webhook subsystem handles the end-to-end financial transaction lifecycle. Users can trigger checkouts via JSON response endpoints returning a redirect URL (`stripe_create_checkout_session_json_handler`) or direct query redirect handlers (`stripe_create_checkout_session_redirect_handler`) [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs:35-90](), [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs:25-57](). The shared logic for creating these sessions is encapsulated in `stripe_create_checkout_session_shared` [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:33-36](). This function handles product key lookups, user metadata retrieval, and constructs the Stripe `CreateCheckoutSession` object, including success and cancel URLs, and attaches relevant metadata like `METADATA_USER_TOKEN`, `METADATA_USERNAME`, `METADATA_EMAIL`, and `METADATA_TOLT_REFERRAL` [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:114-128]().

Inbound webhooks are received by `stripe_webhook_handler`, which validates client IP addresses against Stripe's known ranges, verifies signatures using secret signing keys, and logs events idempotently to prevent duplicate processing [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs:44-110](). Once validated, events are dispatched to specific handlers such as `checkout_session_completed_handler`, `customer_created_handler`, and `invoice_updated_handler` [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs:125-141](). Each handler processes the specific Stripe event type and updates the internal system accordingly. For example, `customer_created_handler` extracts the `user_token` from metadata to link the Stripe customer to an internal user [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs:13-17](). Errors during webhook processing are handled by `StripeWebhookError` [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/stripe_webhook_error.rs:11-14]().

```mermaid
graph TD
    A[User Initiates Checkout] --> B{Is JSON or Redirect?}
    B -- JSON --> C["stripe_create_checkout_session_json_handler"]
    B -- Redirect --> D["stripe_create_checkout_session_redirect_handler"]
    C --> E["stripe_create_checkout_session_shared"]
    D --> E
    E --> F{Lookup Internal Product}
    F --> G["InternalProductToStripeLookup::lookup_stripe_product_from_internal_product_key"]
    G --> H{Lookup User Metadata}
    H --> I["InternalUserLookup::lookup_user_from_http_request"]
    I --> J{Check Existing Subscriptions}
    J -- No Existing --> K["CreateCheckoutSession (Stripe API)"]
    J -- Existing --> L["CreateCheckoutSessionError::UserAlreadyHasPlan"]
    K --> M["Stripe Checkout URL"]
    M --> N[User Redirected to Stripe]
    N --> O[Stripe Processes Payment]
    O --> P["Stripe Webhook Event"]
    P --> Q["stripe_webhook_handler"]
    Q --> R{Verify IP & Signature}
    R -- Valid --> S{Log Event Idempotently}
    S --> T["get_stripe_webhook_event_log_by_id"]
    T -- New Event --> U{Dispatch to Specific Handler}
    U -- "checkout.session.completed" --> V["checkout_session_completed_handler"]
    U -- "customer.created" --> W["customer_created_handler"]
    U -- "invoice.payment_succeeded" --> X["invoice_payment_succeeded_handler"]
    U -- Other Events --> Y["Other Webhook Handlers"]
    V --> Z[Update Internal State]
    W --> Z
    X --> Z
    Y --> Z
    Z --> AA["internal_session_cache_purge::best_effort_purge_session_cache"]
    AA --> BB[Session Cache Purged]
```
*Figure 2: Detailed flow of Stripe checkout session creation and webhook processing, showing key functions and data flows.*

For further details on checkout creation parameters, error management, customer portal integrations, and specific webhook event handlers, see **[Stripe Checkout & Webhooks](#6.1)**.

**Sources:**
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs:36-90`
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs:25-57`
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:33-147`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs:36-141`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs:8-26`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/stripe_webhook_error.rs:11-14`

---

## 3. Plans, Pricing UI & Spend Analytics

Subscription tiers, pricing models, and user credit ledgers are managed in coordination with frontend UI components and backend analytics jobs. The platform maps internal plan identifiers to feature tiers, governing access to generation resources (such as OmniGen video and image pipelines).

User spend metrics and credit balances are continuously tracked to support usage analytics and re-engagement campaigns. When purchases complete, session caches are purged on a best-effort basis to ensure immediate reflection of updated plan states across user sessions [crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs:22-40](). This is achieved by the `InternalSessionCachePurgeImpl` which deletes relevant Redis cache keys associated with the user's session token [crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs:31-36]().

For comprehensive documentation on plan list configurations, pricing modals, credit management widgets, and spend analytics summaries, see **[Plans, Pricing UI & Spend Analytics](#6.2)**.

**Sources:**
- `crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs:22-40`

---

# Page: Stripe Checkout & Webhooks

# Stripe Checkout & Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_database/sql/migrations/2026-04-03-175727-0000_alter_users_add_maybe_landing_url/down.sql](_database/sql/migrations/2026-04-03-175727-0000_alter_users_add_maybe_landing_url/down.sql)
- [_database/sql/migrations/2026-04-03-175727-0000_alter_users_add_maybe_landing_url/up.sql](_database/sql/migrations/2026-04-03-175727-0000_alter_users_add_maybe_landing_url/up.sql)
- [_database/sql/migrations_squashed/user_tables/users.sql](_database/sql/migrations_squashed/user_tables/users.sql)
- [crates/api_clients/artcraft/artcraft_api_defs/src/stripe_artcraft/create_create_new_user_account_and_subscription_checkout.rs](crates/api_clients/artcraft/artcraft_api_defs/src/stripe_artcraft/create_create_new_user_account_and_subscription_checkout.rs)
- [crates/cli/devenv/dev-database-seed/src/seeding/users.rs](crates/cli/devenv/dev-database-seed/src/seeding/users.rs)
- [crates/lib/actix_artcraft/src/requests/get_request_signup_source_enum.rs](crates/lib/actix_artcraft/src/requests/get_request_signup_source_enum.rs)
- [crates/lib/actix_artcraft/src/requests/mod.rs](crates/lib/actix_artcraft/src/requests/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_email_and_password.rs](crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_email_and_password.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_google_sso.rs](crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_google_sso.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_stripe_checkout.rs](crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_stripe_checkout.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_generic.rs](crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_generic.rs)
- [crates/service/plugins/billing/src/stripe/helpers/common_metadata_keys.rs](crates/service/plugins/billing/src/stripe/helpers/common_metadata_keys.rs)
- [crates/service/plugins/billing/src/stripe/helpers/enums/subscription_status_to_reusable_type.rs](crates/service/plugins/billing/src/stripe/helpers/enums/subscription_status_to_reusable_type.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs](crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_json_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_json_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_redirect_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_redirect_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/checkout_session/checkout_session_completed_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/checkout_session/checkout_session_completed_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_deleted_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_deleted_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_updated_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_updated_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer_subscription/common.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer_subscription/common.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_failed.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_failed.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_succeeded_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_succeeded_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_updated_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_updated_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/stripe_webhook_error.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/stripe_webhook_error.rs)
- [crates/service/plugins/billing/src/stripe/traits/mod.rs](crates/service/plugins/billing/src/stripe/traits/mod.rs)
- [crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/stripe_artcraft_create_subscription_checkout_with_user_signup_handler.rs](crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/stripe_artcraft_create_subscription_checkout_with_user_signup_handler.rs)
- [crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/user_creation_case.rs](crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/user_creation_case.rs)
- [crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs](crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/create_account_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/create_account_handler.rs)

</details>





### Purpose and Scope

This page documents the technical implementation of Stripe billing integrations within the `artcraft-services` backend. It covers Stripe Checkout session generation (supporting both JSON API responses and HTTP redirects), the specialized signup-with-checkout onboarding flow where provisional user accounts are eagerly provisioned, Stripe Customer Portal endpoints, and the webhook event processing pipeline that synchronizes Stripe state with internal MySQL databases.

---

## 1. Checkout Session Creation (JSON & Redirect Handlers)

The backend exposes two HTTP endpoints for creating Stripe Checkout sessions, both delegating core business logic to a shared helper function `stripe_create_checkout_session_shared`.

- **JSON Endpoint**: `stripe_create_checkout_session_json_handler` accepts a POST/GET JSON payload containing an internal plan key and optional Tolt referral codes, returning the Stripe checkout redirect URL as a JSON response [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs:1-90]().
- **Redirect Endpoint**: `stripe_create_checkout_session_redirect_handler` accepts query parameters and immediately responds with an HTTP `302 Found` redirect pointing directly to the Stripe-hosted checkout page [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs:1-57]().

### Shared Checkout Execution Logic

The core function `stripe_create_checkout_session_shared` performs the following validation and construction steps:
1. **Product Translation**: Translates the internal product key into a Stripe product/price ID using `InternalProductToStripeLookup` [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:42-48]().
2. **User Authentication**: Looks up the current user via `InternalUserLookup` from the incoming `HttpRequest` [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:50-62](). If unauthenticated, it returns an `InvalidSession` error.
3. **Subscription Guard**: Verifies that `user_metadata.existing_subscription_keys` is empty to prevent multiple active subscriptions under current business constraints [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:64-70]().
4. **URL Resolution**: Resolves success and cancel URLs, falling back to frontend redirect paths via `ThirdPartyUrlRedirector` [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:72-82]().
5. **Metadata Attachment**: Attaches internal user tokens, usernames, email addresses, and Tolt referrals to the Stripe Checkout Session metadata [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:114-129]().
6. **Session Mode**: Configures the session as `CheckoutSessionMode::Subscription` if it is a recurring plan, attaching metadata to the subscription data object [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:135-145]().

```mermaid
title "Stripe Checkout Session Creation Data Flow"

graph TD
    Client["Client App"] -->|HTTP Request| JsonHandler["stripe_create_checkout_session_json_handler"]
    Client -->|Query Params| RedirectHandler["stripe_create_checkout_session_redirect_handler"]
    
    JsonHandler --> Shared["stripe_create_checkout_session_shared"]
    RedirectHandler --> Shared
    
    Shared --> Lookup["InternalProductToStripeLookup"]
    Shared --> UserLookup["InternalUserLookup"]
    
    UserLookup -->|User Metadata| Shared
    Lookup -->|Stripe Product ID| Shared
    
    Shared -->|Create Session API| StripeAPI["Stripe API Client"]
    StripeAPI -->|Redirect URL| Shared
    
    Shared -->|JSON URL| JsonHandler
    Shared -->|302 Location Header| RedirectHandler
```

Sources: 
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs:50-90`
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs:25-57`
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:33-145`

---

## 2. Signup-with-Checkout Flow (Eager User Provisioning)

To minimize user friction during onboarding, the platform supports a combined signup and subscription checkout endpoint: `CREATE_NEW_USER_ACCOUNT_AND_SUBSCRIPTION_CHECKOUT_URL_PATH` (`/v1/stripe_artcraft/user_signup/subscription_checkout`) [crates/api_clients/artcraft/artcraft_api_defs/src/stripe_artcraft/create_create_new_user_account_and_subscription_checkout.rs:5-8]().

### Implementation Workflow

1. **Request Reception**: The `StripeArtcraftCreateSubscriptionCheckoutWithUserSignupRequest` payload specifies the desired subscription plan, billing cadence (`PlanBillingCadence`), and referral tracking parameters [crates/api_clients/artcraft/artcraft_api_defs/src/stripe_artcraft/create_create_new_user_account_and_subscription_checkout.rs:8-30]().
2. **Provisional Account Creation**: `user_creation_case` attempts up to three times to provision an account transactionally using `create_account_from_stripe_checkout` to avoid username or synthetic email collisions [crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/user_creation_case.rs:26-113]().
3. **Database Representation**: The resulting record in the `users` table is flagged as temporary and eagerly provisioned with synthetic attributes:
   - `is_temporary = true`: Indicates the user hasn't completed onboarding via billing confirmation [_database/sql/migrations_squashed/user_tables/users.sql:21-21]().
   - `was_eagerly_provisioned = true`: A permanent label indicating automated creation [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_generic.rs:54-55]().
   - `email_is_synthetic = true`: A placeholder email address (`generate_random_synthetic_email`) that will be overwritten once Stripe webhooks confirm the actual customer details [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_generic.rs:30-33]().
   - `password_hash = "*"` and `is_without_password = true`: No password exists until the user finishes account setup [crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_stripe_checkout.rs:16-79]().
4. **Session & Checkout Generation**: A database user session is created via `create_user_session_with_executor`, and a Stripe subscription checkout session is initialized, returning both the signed session and the Stripe redirect URL [crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/user_creation_case.rs:142-164]().

```mermaid
title "Signup-With-Checkout Architecture & Eager Provisioning"

graph TD
    Request["StripeArtcraftCreateSubscriptionCheckoutWithUserSignupRequest"] -->|POST| Handler["user_creation_case"]
    
    Handler -->|Begin MySQL Tx| DB[(MySQL Database)]
    Handler -->|Generate Random Username & Synthetic Email| Gen["generate_random_username / generate_random_synthetic_email"]
    
    Gen --> Insert["create_account_from_stripe_checkout"]
    Insert -->|is_temporary = true, email_is_synthetic = true| DB
    
    DB -->|UserToken & Session| SessionGen["create_user_session_with_executor"]
    SessionGen --> StripeCall["create_subscription_checkout_session"]
    
    StripeCall -->|Stripe API| Stripe["Stripe Billing"]
    Stripe -->|Redirect URL & Signed Session| Response["StripeArtcraftCreateSubscriptionCheckoutWithUserSignupResponse"]
```

Sources:
- `crates/api_clients/artcraft/artcraft_api_defs/src/stripe_artcraft/create_create_new_user_account_and_subscription_checkout.rs:5-70`
- `crates/service/plugins/billing_artcraft/src/endpoints/checkout_with_user_signup/user_creation_case.rs:26-164`
- `crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_from_stripe_checkout.rs:18-93`
- `_database/sql/migrations_squashed/user_tables/users.sql:10-107`
- `crates/schema/database/mysql_queries/src/queries/users/user/create/create_account_generic.rs:30-55`

---

## 3. Customer Portal Integration

The billing plugin provides customer portal endpoints allowing users to manage active subscriptions, update payment methods, and view billing history.

- **JSON Endpoint**: `stripe_create_customer_portal_session_json_handler` generates a Stripe Billing Portal session and returns the destination portal URL as a JSON payload [crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_json_handler.rs]().
- **Redirect Endpoint**: `stripe_create_customer_portal_session_redirect_handler` directly redirects the user agent to the customer portal URL using an HTTP `302 Found` response [crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_redirect_handler.rs]().

Both handlers resolve the internal user's stored `maybe_stripe_customer_id` [_database/sql/migrations_squashed/user_tables/users.sql:87-87]() and invoke the Stripe SDK to construct a portal session configured with return URLs pointing back into the frontend application.

Sources:
- `crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_json_handler.rs`
- `crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_redirect_handler.rs`
- `_database/sql/migrations_squashed/user_tables/users.sql:85-88`

---

## 4. Stripe Webhook Event Handlers

Incoming webhook events from Stripe are received and verified by the main router `stripe_webhook_handler.rs` before being dispatched to dedicated event handlers.

### Key Event Handlers

| Stripe Event Type | Handler Module | Responsibilities |
| :--- | :--- | :--- |
| `checkout.session.completed` | `checkout_session_completed_handler.rs` | Finalizes eagerly provisioned accounts, clears `is_temporary`, updates email addresses from Stripe customer objects, and links `maybe_stripe_customer_id`. |
| `customer.created` | `customer_created_handler.rs` | Maps Stripe customer IDs to internal user records. |
| `customer.updated` | `customer_updated_handler.rs` | Synchronizes customer metadata, default payment methods, and billing details. |
| `customer.deleted` | `customer_deleted_handler.rs` | Handles customer deletion and cascades subscription terminations. |
| `invoice.payment_succeeded` | `invoice_payment_succeeded_handler.rs` | Grants credits, records payment ledgers, and extends subscription validity windows. |
| `invoice.payment_failed` | `invoice_payment_failed.rs` | Triggers grace period logic, notifications, or suspension flags on delinquent accounts. |
| `invoice.updated` | `invoice_updated_handler.rs` | Updates invoice state tracking. |

Sources:
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/checkout_session/checkout_session_completed_handler.rs`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_succeeded_handler.rs`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_failed.rs`

---

# Page: Plans, Pricing UI & Spend Analytics

# Plans, Pricing UI & Spend Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish-cpu.yml](.github/workflows/docker-publish-cpu.yml)
- [.github/workflows_inactive/ci.yml](.github/workflows_inactive/ci.yml)
- [.sqlx/query-c2ee41eb6bc1a6a551411998155423142411010f298f0815eacc7d9c3138bdd8.json](.sqlx/query-c2ee41eb6bc1a6a551411998155423142411010f298f0815eacc7d9c3138bdd8.json)
- [build/service_cpu.Dockerfile](build/service_cpu.Dockerfile)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/list.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/list.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/user_spend_events/list_top_spenders_for_window.rs](crates/schema/database/mysql_queries/src/queries/user_spend_events/list_top_spenders_for_window.rs)
- [crates/schema/database/mysql_queries/src/queries/user_spend_events/mod.rs](crates/schema/database/mysql_queries/src/queries/user_spend_events/mod.rs)
- [crates/service/job/user_spend_analytics_job/src/job/backfill_user_summaries.rs](crates/service/job/user_spend_analytics_job/src/job/backfill_user_summaries.rs)
- [crates/service/web/storyteller_web/src/configs/plans/plan.rs](crates/service/web/storyteller_web/src/configs/plans/plan.rs)
- [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs](crates/service/web/storyteller_web/src/configs/plans/plan_list.rs)
- [crates/service/web/storyteller_web/src/docs/api_doc.rs](crates/service/web/storyteller_web/src/docs/api_doc.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs)
- [frontend/apps/artcraft-dashboard/public/artcraft-icon.svg](frontend/apps/artcraft-dashboard/public/artcraft-icon.svg)
- [frontend/apps/artcraft-dashboard/src/App.tsx](frontend/apps/artcraft-dashboard/src/App.tsx)
- [frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts](frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts)
- [frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx](frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx)
- [frontend/apps/artcraft-dashboard/src/components/app-sidebar.tsx](frontend/apps/artcraft-dashboard/src/components/app-sidebar.tsx)
- [frontend/apps/artcraft-dashboard/src/components/nav-main.tsx](frontend/apps/artcraft-dashboard/src/components/nav-main.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx](frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx](frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx](frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx](frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx](frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx)
- [frontend/apps/artcraft-webapp/src/components/topbar/topbar.tsx](frontend/apps/artcraft-webapp/src/components/topbar/topbar.tsx)
- [frontend/apps/artcraft-webapp/src/lib/download-media-zip.ts](frontend/apps/artcraft-webapp/src/lib/download-media-zip.ts)
- [frontend/apps/artcraft-webapp/src/pages/pricing/pricing.tsx](frontend/apps/artcraft-webapp/src/pages/pricing/pricing.tsx)
- [frontend/libs/components/pricing-modal/src/lib/cost-calculator-button.tsx](frontend/libs/components/pricing-modal/src/lib/cost-calculator-button.tsx)
- [frontend/libs/components/pricing-modal/src/lib/credits-modal.tsx](frontend/libs/components/pricing-modal/src/lib/credits-modal.tsx)
- [frontend/libs/components/pricing-modal/src/lib/pricing-modal-store.ts](frontend/libs/components/pricing-modal/src/lib/pricing-modal-store.ts)
- [frontend/libs/components/pricing-modal/src/lib/pricing-modal.tsx](frontend/libs/components/pricing-modal/src/lib/pricing-modal.tsx)
- [frontend/libs/components/pricing-table/package.json](frontend/libs/components/pricing-table/package.json)
- [frontend/libs/components/pricing-table/src/lib/pricing-table.tsx](frontend/libs/components/pricing-table/src/lib/pricing-table.tsx)
- [frontend/libs/components/pricing-table/src/lib/website-pricing-table.css](frontend/libs/components/pricing-table/src/lib/website-pricing-table.css)
- [frontend/libs/components/pricing-table/src/lib/website-pricing-table.tsx](frontend/libs/components/pricing-table/src/lib/website-pricing-table.tsx)
- [frontend/libs/state/subscription/package.json](frontend/libs/state/subscription/package.json)
- [frontend/libs/state/subscription/src/index.ts](frontend/libs/state/subscription/src/index.ts)
- [frontend/libs/state/subscription/src/lib/subscription-plans.ts](frontend/libs/state/subscription/src/lib/subscription-plans.ts)
- [frontend/libs/state/subscription/src/lib/subscription-state.ts](frontend/libs/state/subscription/src/lib/subscription-state.ts)
- [frontend/libs/state/subscription/tsconfig.spec.json](frontend/libs/state/subscription/tsconfig.spec.json)
- [frontend/libs/state/subscription/vite.config.ts](frontend/libs/state/subscription/vite.config.ts)

</details>



## Purpose and Scope
This page documents the billing plan configurations, subscription state libraries, interactive pricing and credit modals, responsive pricing tables, and the backend user spend analytics and re-engagement scoring systems across the Rust backend (`storyteller-web`) and TypeScript frontend (`artcraft-webapp`, `artcraft-dashboard`).

---

## 1. Plan List Configurations & Backend Models
The Rust backend defines subscription tiers, synthetic free tiers, loyalty reward plans, and production stripe-backed premium plans in `crates/service/web/storyteller_web/src/configs/plans/plan_list.rs` using `PlanBuilder` and once-cell lazy evaluation [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs:1-174]().

### Key Plan Configurations
- **Free & Synthetic Plans**: `FREE_LOGGED_OUT_PLAN`, `FREE_LOGGED_OUT_FIRST_TRY_PLAN`, and `FREE_LOGGED_IN_PLAN` configure priority levels and character length limits for unauthenticated and authenticated free users [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs:13-51]().
- **Loyalty Rewards**: `LOYALTY_PLANS` include contributor tiers like `fakeyou_contributor` for users who publish models without a paid subscription [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs:54-69]().
- **Production Premium Plans**: `PRODUCTION_PREMIUM_PLANS` registers tiers such as `fakeyou_plus`, `fakeyou_pro`, and newer price points (`fakeyou_plus_plan`, `fakeyou_pro_plan`), linking Stripe product IDs, Stripe price IDs, monthly dollar costs, and priority weights [crates/service/web/storyteller_web/src/configs/plans/plan_list.rs:120-174]().

Sources: `crates/service/web/storyteller_web/src/configs/plans/plan_list.rs`

---

## 2. Frontend Subscription State & Plans Library
The frontend manages subscription definitions and user state in `frontend/libs/state/subscription/` [frontend/libs/state/subscription/src/lib/subscription-plans.ts:1-83]().

- **`SUBSCRIPTION_PLANS`**: Exports structured details for the Free tier and paid tiers (`artcraft_basic`, `artcraft_pro`, `artcraft_max`), specifying monthly/yearly pricing, promotional pricing, color schemes, and feature bullet lists (e.g., credit allowances and video generation limits) [frontend/libs/state/subscription/src/lib/subscription-plans.ts:3-80]().
- **`SUBSCRIPTION_PLANS_BY_SLUG`**: A lookup `Map` providing $O(1)$ access to plan details by their string identifiers [frontend/libs/state/subscription/src/lib/subscription-plans.ts:82-83]().

Sources: `frontend/libs/state/subscription/src/lib/subscription-plans.ts`

---

## 3. Pricing UI, Modals & Interactive Tables
Frontend applications present pricing and credit acquisition interfaces through modular components interacting with Tauri native commands or web APIs.

- **Pricing Page**: Located at `frontend/apps/artcraft-webapp/src/pages/pricing/pricing.tsx`, it checks user session status via `UsersApi` and active subscriptions via `BillingApi`, handles promotional reference banners (e.g., `ref=sd2fakeyou`), and renders the `PricingTable` and `CreditsModal` [frontend/apps/artcraft-webapp/src/pages/pricing/pricing.tsx:11-161]().
- **Pricing Modal & Content**: `frontend/libs/components/pricing-modal/src/lib/pricing-modal.tsx` provides yearly/monthly cadence toggles, hierarchical tier comparisons, and invokes Tauri commands (`storyteller_open_subscription_purchase_command`, `storyteller_open_customer_portal_cancel_plan_command`) for checkout and subscription lifecycle management [frontend/libs/components/pricing-modal/src/lib/pricing-modal.tsx:42-95]().
- **Credits Modal**: `frontend/libs/components/pricing-modal/src/lib/credits-modal.tsx` provides one-time credit pack purchases ranging from 1,000 to 10,000 credits, invoking `storyteller_open_credits_purchase_command` via Stripe [frontend/libs/components/pricing-modal/src/lib/credits-modal.tsx:17-60]().

Sources: 
- `frontend/apps/artcraft-webapp/src/pages/pricing/pricing.tsx`
- `frontend/libs/components/pricing-modal/src/lib/pricing-modal.tsx`
- `frontend/libs/components/pricing-modal/src/lib/credits-modal.tsx`

---

## 4. User Spend Analytics & Re-engagement Scoring
Moderation and administrative tooling track user generation expenditures, wallet ledgers, and re-engagement metrics.

### Moderation Endpoints
Registered via `add_moderator_routes` in `crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs`, the moderation API includes handlers for user spend analytics [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:53-58]():
- `moderator_get_user_spend_summary_handler`: Retrieves aggregated spend totals and credit consumption metrics for a specific user.
- `moderator_reengagement_list_handler`: Lists inactive or dropping users based on re-engagement scoring models.
- `moderator_top_users_list_handler` / `moderator_list_top_spenders_handler`: Identifies high-value power users.
- `moderator_user_daily_spends_handler` & `moderator_list_user_spend_events_handler`: Audit granular generation and transaction events.

### Payments Namespace Resolution
`resolve_payments_namespace` in `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs` parses optional query parameters to resolve the target `PaymentsNamespace` (defaulting to `PaymentsNamespace::Artcraft`) [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs:25-34]().

Sources:
- `crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs`
- `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs`

---

## 5. Architecture & Flow Diagrams

### Subscription & Credit Purchase Flow
```mermaid
graph TD
    UI["PricingContent / CreditsModal"] -->|invoke| Tauri["Tauri API Command<br/>storyteller_open_subscription_purchase_command<br/>storyteller_open_credits_purchase_command"]
    Tauri --> Web["storyteller-web Backend Service"]
    Web --> Stripe["Stripe Checkout Session / Portal"]
    Stripe --> Webhook["Stripe Webhook Handlers"]
    Webhook --> DB["MySQL Database<br/>wallets & subscriptions tables"]
```
Sources: `frontend/libs/components/pricing-modal/src/lib/pricing-modal.tsx`, `frontend/libs/components/pricing-modal/src/lib/credits-modal.tsx`

### Spend Analytics & Moderation Routing
```mermaid
graph TD
    Dashboard["artcraft-dashboard SPA<br/>ModerationApi.ts"] -->|HTTP Request| Router["add_moderator_routes<br/>moderation_routes.rs"]
    Router --> Namespace["resolve_payments_namespace<br/>moderation/mod.rs"]
    Namespace --> Handlers["Spend Summaries & Re-engagement Handlers<br/>moderator_get_user_spend_summary_handler<br/>moderator_reengagement_list_handler<br/>moderator_top_users_list_handler"]
    Handlers --> DB["user_spend_events & wallets Database"]
```
Sources: `crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs`, `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs`

---

# Page: Frontend Monorepo

# Frontend Monorepo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/.gitignore](frontend/.gitignore)
- [frontend/apps/genhub/index.html](frontend/apps/genhub/index.html)
- [frontend/apps/genhub/package.json](frontend/apps/genhub/package.json)
- [frontend/apps/genhub/src/app/app.tsx](frontend/apps/genhub/src/app/app.tsx)
- [frontend/apps/genhub/src/components/ui/button.tsx](frontend/apps/genhub/src/components/ui/button.tsx)
- [frontend/apps/genhub/src/components/ui/select.tsx](frontend/apps/genhub/src/components/ui/select.tsx)
- [frontend/apps/genhub/src/components/ui/tabs.tsx](frontend/apps/genhub/src/components/ui/tabs.tsx)
- [frontend/apps/genhub/src/main.tsx](frontend/apps/genhub/src/main.tsx)
- [frontend/apps/genhub/src/styles.css](frontend/apps/genhub/src/styles.css)
- [frontend/apps/genhub/tsconfig.app.json](frontend/apps/genhub/tsconfig.app.json)
- [frontend/apps/genhub/tsconfig.json](frontend/apps/genhub/tsconfig.json)
- [frontend/apps/genhub/vite.config.ts](frontend/apps/genhub/vite.config.ts)
- [frontend/libs/components/toaster/vite.config.ts](frontend/libs/components/toaster/vite.config.ts)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/tsconfig.json](frontend/tsconfig.json)

</details>



The frontend workspace for the `artcraft-services` codebase is structured as an Nx and Vite-based monorepo located in the `frontend/` directory. It manages multiple React/Remix/Next.js single-page applications and a rich set of shared component libraries, UI primitives, state stores, and typed API client modules.

For full details on the workspace structure and configuration, refer to the root package configuration [frontend/package.json:1-123]() and the TypeScript project references [frontend/tsconfig.json:1-202]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Frontend Monorepo Workspace"] --> sub6["CodeEntitySpace: Monorepo Root"]
    sub6 --> workspacePkg["frontend/package.json:1-123"]
    workspacePkg --> tsConfig["frontend/tsconfig.json:1-203"]
    tsConfig --> apiLib["libs/api"]
    tsConfig --> webApp["apps/artcraft-webapp"]
    tsConfig --> genHub["apps/genhub"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [frontend/package.json:1-123](), [frontend/tsconfig.json:1-202]()

---

## 7.1 artcraft-webapp Application

The primary user-facing single-page application is housed in `apps/artcraft-webapp`. It provides the core application shell, sidebars, navigation bars, media library interfaces, and specialized creation suites (`create-image`, `create-video`, `create-audio`, `create-object`, and `create-world`). Authentication, OAuth flows, and settings modals are also integrated here.

For detailed routing, app shell layout, and generation workflows, see [artcraft-webapp Application](#7.1).

Sources: [frontend/package.json:123](), [frontend/tsconfig.json:49-50]()

---

## 7.2 Shared Component Libraries

The `frontend/libs/components/` directory contains a modular design system and complex UI subsystems. These include standard primitives (buttons, modals, tooltips, popovers, sliders) as well as advanced components like the `PromptBox` suite, gallery virtualized grids, 3D/canvas editing views (`PageScene`, `PageDraw`, `Viewer3D`), and model selectors. The build configuration for these libraries, such as `toaster`, uses Vite with `dts` plugin for type generation [frontend/libs/components/toaster/vite.config.ts:1-63]().

For detailed breakdowns of individual component libraries, see [Shared Component Libraries](#7.2).

Sources: [frontend/tsconfig.json:13-36](), [frontend/tsconfig.json:52-58](), [frontend/tsconfig.json:67-78](), [frontend/libs/components/toaster/vite.config.ts:1-63]()

---

## 7.3 Frontend API Clients

Contained within `libs/api`, the `@storyteller/api` package exposes typed class wrappers and data models for interacting with the backend HTTP services. This layer manages authentication state via `ApiManager`, session headers, host configuration stores (`StorytellerApiHostStore`), and domain-specific clients such as `UsersApi`, `BillingApi`, `OmniGenApi`, `MediaUploadApi`, and `GalleryModalApi`. The `StorytellerApiHostStore` is used in applications like `genhub` to configure API endpoints, especially in development mode [frontend/apps/genhub/src/main.tsx:9-13]().

For more information on the API client classes and Tauri integration wrappers, see [Frontend API Clients](#7.3).

```mermaid
graph TD
    sub7["NaturalLanguageSpace: Frontend API Layer"] --> sub8["CodeEntitySpace: Api Modules"]
    sub8 --> apiMgr["ApiManager"]
    sub8 --> hostStore["StorytellerApiHostStore"]
    sub8 --> usersApi["UsersApi"]
    sub8 --> billingApi["BillingApi"]
    sub8 --> omniGenApi["OmniGenApi"]
    sub8 --> mediaUploadApi["MediaUploadApi"]

    apiMgr --> usersApi
    apiMgr --> billingApi
    apiMgr --> omniGenApi
    apiMgr --> mediaUploadApi
    hostStore -- "Configures" --> apiMgr

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [frontend/package-lock.json:190-193](), [frontend/tsconfig.json:7-8](), [frontend/apps/genhub/src/main.tsx:9-13]()

---

## 7.4 Marketing Site (artcraft-website-next)

The marketing and public-facing site (`apps/artcraft-website-next`) is built on Next.js. It features the landing page hero, galaxy and wordmark tunables, product release pages, pricing tiers, media sharing endpoints with oEmbed support, tutorials, press kits, and Netlify edge deployment configurations. This application is explicitly excluded from the main workspace glob patterns [frontend/package.json:120-121]().

For detailed architecture of the Next.js marketing application, see [Marketing Site (artcraft-website-next)](#7.4).

Sources: [frontend/package.json:120-121]()

---

## 7.5 Other Frontend Apps: dashboard, genhub, desktop-website

The monorepo includes several supplementary frontend applications:
- **`artcraft-dashboard`**: An administrative SPA for user moderation, platform spend analytics, and staff user profile management. This app is also excluded from the main workspace glob patterns [frontend/package.json:118-119]().
- **`genhub`**: A community gallery and generation showcase application utilizing React, Remix, and Tailwind CSS [frontend/apps/genhub/package.json:1-26] [frontend/apps/genhub/tsconfig.json:1-23]. Its Vite configuration includes `tailwindcss` plugin and `nxViteTsPaths` [frontend/apps/genhub/vite.config.ts:1-42](). It uses UI components like `Tabs` and `Button` from `radix-ui` and `class-variance-authority` [frontend/apps/genhub/src/components/ui/tabs.tsx:1-88](), [frontend/apps/genhub/src/components/ui/button.tsx:1-66]().
- **`artcraft-desktop-website` & `video-info-website`**: Informational landing pages for client desktop software and video asset metadata.

For details on these secondary apps, see [Other Frontend Apps: dashboard, genhub, desktop-website](#7.5).

Sources: [frontend/package.json:118-119](), [frontend/apps/genhub/package.json:1-26](), [frontend/apps/genhub/tsconfig.json:1-22](), [frontend/apps/genhub/vite.config.ts:1-42](), [frontend/apps/genhub/src/components/ui/tabs.tsx:1-88](), [frontend/apps/genhub/src/components/ui/button.tsx:1-66]()

---

# Page: artcraft-webapp Application

# artcraft-webapp Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/performance/user-media-library.md](docs/performance/user-media-library.md)
- [frontend/README.md](frontend/README.md)
- [frontend/apps/artcraft-webapp/index.html](frontend/apps/artcraft-webapp/index.html)
- [frontend/apps/artcraft-webapp/public/images/artcraft-icon.png](frontend/apps/artcraft-webapp/public/images/artcraft-icon.png)
- [frontend/apps/artcraft-webapp/public/images/og-image.png](frontend/apps/artcraft-webapp/public/images/og-image.png)
- [frontend/apps/artcraft-webapp/src/app/app.tsx](frontend/apps/artcraft-webapp/src/app/app.tsx)
- [frontend/apps/artcraft-webapp/src/components/auth/GoogleLoginButton.tsx](frontend/apps/artcraft-webapp/src/components/auth/GoogleLoginButton.tsx)
- [frontend/apps/artcraft-webapp/src/components/auth/auth-layout.tsx](frontend/apps/artcraft-webapp/src/components/auth/auth-layout.tsx)
- [frontend/apps/artcraft-webapp/src/components/auth/index.ts](frontend/apps/artcraft-webapp/src/components/auth/index.ts)
- [frontend/apps/artcraft-webapp/src/components/auth/signup-form.tsx](frontend/apps/artcraft-webapp/src/components/auth/signup-form.tsx)
- [frontend/apps/artcraft-webapp/src/components/credits-modal.tsx](frontend/apps/artcraft-webapp/src/components/credits-modal.tsx)
- [frontend/apps/artcraft-webapp/src/components/generation-gallery/CreateMediaPageShell.tsx](frontend/apps/artcraft-webapp/src/components/generation-gallery/CreateMediaPageShell.tsx)
- [frontend/apps/artcraft-webapp/src/components/global-action-reminder.tsx](frontend/apps/artcraft-webapp/src/components/global-action-reminder.tsx)
- [frontend/apps/artcraft-webapp/src/components/insufficient-credits-modal.tsx](frontend/apps/artcraft-webapp/src/components/insufficient-credits-modal.tsx)
- [frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx](frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx)
- [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx](frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx)
- [frontend/apps/artcraft-webapp/src/components/motion/page-transition.tsx](frontend/apps/artcraft-webapp/src/components/motion/page-transition.tsx)
- [frontend/apps/artcraft-webapp/src/components/motion/reveal.tsx](frontend/apps/artcraft-webapp/src/components/motion/reveal.tsx)
- [frontend/apps/artcraft-webapp/src/components/settings-modal/AccountSection.tsx](frontend/apps/artcraft-webapp/src/components/settings-modal/AccountSection.tsx)
- [frontend/apps/artcraft-webapp/src/components/settings-modal/ApiKeySection.tsx](frontend/apps/artcraft-webapp/src/components/settings-modal/ApiKeySection.tsx)
- [frontend/apps/artcraft-webapp/src/components/settings-modal/BillingSection.tsx](frontend/apps/artcraft-webapp/src/components/settings-modal/BillingSection.tsx)
- [frontend/apps/artcraft-webapp/src/components/settings-modal/SettingsModal.tsx](frontend/apps/artcraft-webapp/src/components/settings-modal/SettingsModal.tsx)
- [frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx](frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx)
- [frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx](frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx)
- [frontend/apps/artcraft-webapp/src/components/signup-cta-modal.tsx](frontend/apps/artcraft-webapp/src/components/signup-cta-modal.tsx)
- [frontend/apps/artcraft-webapp/src/components/topbar/breadcrumbs.tsx](frontend/apps/artcraft-webapp/src/components/topbar/breadcrumbs.tsx)
- [frontend/apps/artcraft-webapp/src/components/topbar/task-queue.tsx](frontend/apps/artcraft-webapp/src/components/topbar/task-queue.tsx)
- [frontend/apps/artcraft-webapp/src/components/ui/use-media-query.ts](frontend/apps/artcraft-webapp/src/components/ui/use-media-query.ts)
- [frontend/apps/artcraft-webapp/src/lib/billing.ts](frontend/apps/artcraft-webapp/src/lib/billing.ts)
- [frontend/apps/artcraft-webapp/src/lib/download-media.ts](frontend/apps/artcraft-webapp/src/lib/download-media.ts)
- [frontend/apps/artcraft-webapp/src/lib/login-bridge-context.ts](frontend/apps/artcraft-webapp/src/lib/login-bridge-context.ts)
- [frontend/apps/artcraft-webapp/src/lib/motion.ts](frontend/apps/artcraft-webapp/src/lib/motion.ts)
- [frontend/apps/artcraft-webapp/src/lib/session.ts](frontend/apps/artcraft-webapp/src/lib/session.ts)
- [frontend/apps/artcraft-webapp/src/main.tsx](frontend/apps/artcraft-webapp/src/main.tsx)
- [frontend/apps/artcraft-webapp/src/pages/forgot-password/forgot-password.tsx](frontend/apps/artcraft-webapp/src/pages/forgot-password/forgot-password.tsx)
- [frontend/apps/artcraft-webapp/src/pages/forgot-password/verify-reset.tsx](frontend/apps/artcraft-webapp/src/pages/forgot-password/verify-reset.tsx)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/extraction-panel.tsx](frontend/apps/artcraft-webapp/src/pages/frame-extractor/extraction-panel.tsx)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/frame-extractor.tsx](frontend/apps/artcraft-webapp/src/pages/frame-extractor/frame-extractor.tsx)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/frames-grid.tsx](frontend/apps/artcraft-webapp/src/pages/frame-extractor/frames-grid.tsx)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/index.ts](frontend/apps/artcraft-webapp/src/pages/frame-extractor/index.ts)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/extract-frames.ts](frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/extract-frames.ts)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/frame-actions.ts](frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/frame-actions.ts)
- [frontend/apps/artcraft-webapp/src/pages/home/home.tsx](frontend/apps/artcraft-webapp/src/pages/home/home.tsx)
- [frontend/apps/artcraft-webapp/src/pages/library/folder-move.spec.ts](frontend/apps/artcraft-webapp/src/pages/library/folder-move.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/folder-move.ts](frontend/apps/artcraft-webapp/src/pages/library/folder-move.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.spec.ts](frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts](frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library.tsx](frontend/apps/artcraft-webapp/src/pages/library/library.tsx)
- [frontend/apps/artcraft-webapp/src/pages/library/move-folder-dialog.tsx](frontend/apps/artcraft-webapp/src/pages/library/move-folder-dialog.tsx)
- [frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.spec.ts](frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.ts](frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.ts)
- [frontend/apps/artcraft-webapp/src/pages/login/desktop-login.tsx](frontend/apps/artcraft-webapp/src/pages/login/desktop-login.tsx)
- [frontend/apps/artcraft-webapp/src/pages/login/login.tsx](frontend/apps/artcraft-webapp/src/pages/login/login.tsx)
- [frontend/apps/artcraft-webapp/src/pages/signup/signup.tsx](frontend/apps/artcraft-webapp/src/pages/signup/signup.tsx)
- [frontend/apps/artcraft-webapp/tsconfig.app.json](frontend/apps/artcraft-webapp/tsconfig.app.json)
- [frontend/apps/artcraft-webapp/tsconfig.json](frontend/apps/artcraft-webapp/tsconfig.json)
- [frontend/libs/api/src/lib/BillingApi.ts](frontend/libs/api/src/lib/BillingApi.ts)
- [frontend/libs/api/src/lib/FoldersApi.ts](frontend/libs/api/src/lib/FoldersApi.ts)
- [frontend/libs/api/src/lib/UserApiKeysApi.ts](frontend/libs/api/src/lib/UserApiKeysApi.ts)
- [frontend/libs/api/src/lib/UsersApi.ts](frontend/libs/api/src/lib/UsersApi.ts)
- [frontend/libs/common/src/lib/utils/referral.ts](frontend/libs/common/src/lib/utils/referral.ts)
- [frontend/libs/components/gallery-modal/src/lib/GalleryFolderChip.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryFolderChip.tsx)
- [frontend/libs/components/promptbox/src/lib/common/AudioReferenceRow.tsx](frontend/libs/components/promptbox/src/lib/common/AudioReferenceRow.tsx)
- [script/common/frontend_preflight.sh](script/common/frontend_preflight.sh)
- [script/website/unix_frontend_webapp_dev.sh](script/website/unix_frontend_webapp_dev.sh)
- [script/website/unix_frontend_website_dev.sh](script/website/unix_frontend_website_dev.sh)

</details>



## Purpose and Scope

The `artcraft-webapp` application (`frontend/apps/artcraft-webapp/`) is the primary React/Vite single-page application that serves as the main web interface for the ArtCraft platform. It provides the application shell, routing, sidebar/topbar navigation, authentication and signup flows, settings management, and entry points into media generation and library management.

As a parent wiki page, this document provides a high-level architectural overview of the application container. Detailed technical implementations for generation workflows and media library management are covered in the following child pages:
- For creation interfaces, generation stores, and job polling, see [Create Pages & Generation UX](#7.1.1).
- For asset organization, folder management, tag filtering, and the media lightbox, see [Library, Folders, Tags & Lightbox](#7.1.2).

---

## 1. App Shell & Routing Architecture

The core routing structure of `artcraft-webapp` is defined in `frontend/apps/artcraft-webapp/src/app/app.tsx` using `react-router-dom` [frontend/apps/artcraft-webapp/src/app/app.tsx:1-52](). The application wraps authenticated routes in `RequireAuth` and `ProtectedLayout`, managing session verification, layout states, and global sidebar injections [frontend/apps/artcraft-webapp/src/app/app.tsx:74-136](). The `App` component also initializes global keybinds via `useGlobalKeybinds` [frontend/apps/artcraft-webapp/src/app/app.tsx:141-142]().

```mermaid
graph TD
  App["App Route Container<br/>frontend/apps/artcraft-webapp/src/app/app.tsx"] --> AuthLayout["AuthLayout<br/>frontend/apps/artcraft-webapp/src/components/auth/auth-layout.tsx"]
  App --> ProtectedLayout["ProtectedLayout<br/>frontend/apps/artcraft-webapp/src/app/app.tsx"]
  AuthLayout --> LoginRoute["Login / Signup Routes<br/>frontend/apps/artcraft-webapp/src/pages/login/login.tsx"]
  ProtectedLayout --> AppSidebar["AppSidebar<br/>frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx"]
  ProtectedLayout --> TopBar["TopBar<br/>frontend/apps/artcraft-webapp/src/components/topbar/topbar.tsx"]
  ProtectedLayout --> Outlet["ProtectedContent Outlet<br/>frontend/apps/artcraft-webapp/src/app/app.tsx"]
  Outlet --> Home["Home Page<br/>frontend/apps/artcraft-webapp/src/pages/home/home.tsx"]
  Outlet --> CreateImage["Create Image<br/>frontend/apps/artcraft-webapp/src/pages/create-image.tsx"]
  Outlet --> Library["Library<br/>frontend/apps/artcraft-webapp/src/pages/library/library.tsx"]
```

Sources: `frontend/apps/artcraft-webapp/src/app/app.tsx`, `frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx`

---

## 2. Sidebar & Topbar Navigation

Navigation through creative modules, generation studios, and asset managers is driven by `AppSidebar` (`frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx`) [frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx:1-44](). The sidebar organizes routes into static groups: primary navigation, generation suites (`CREATE_ITEMS_STATIC`), studio editors (`STUDIO_ITEMS_STATIC`), and resource links [frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx:53-142](). The "Edit 3D" item's `href` is dynamically updated based on the user's `lastVisitedSceneToken` from `useSceneCacheStore` [frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx:95-105](). The `LibraryFoldersNav` component integrates folder navigation directly into the sidebar [frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx:43]().

```mermaid
graph TD
  Sidebar["AppSidebar<br/>frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx"] --> Primary["PRIMARY_ITEMS<br/>Home"]
  Sidebar --> Create["CREATE_ITEMS_STATIC<br/>Image / Video / Audio / 3D Object / 3D World"]
  Sidebar --> Studio["STUDIO_ITEMS_STATIC<br/>Edit Image / Edit 3D / Edit Video / BG Change / Moodboard / Frame Extract"]
  Sidebar --> LibraryFoldersNav["LibraryFoldersNav<br/>frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx"]
  Sidebar --> Resources["RESOURCES_ITEMS<br/>Tutorials / News / FAQ"]
  Sidebar --> Support["SUPPORT_ITEMS<br/>Join Discord"]
```

Sources: `frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx`, `frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx`

---

## 3. Authentication & Signup Flows

Authentication mechanisms are split between credential login (`Login`), account creation (`SignupForm`), and third-party SSO (`GoogleLoginButton`) [frontend/apps/artcraft-webapp/src/pages/login/login.tsx:19-52](), [frontend/apps/artcraft-webapp/src/components/auth/signup-form.tsx:28-87](). The `UsersApi` client (`@storyteller/api`) handles API calls for login, signup, and session management [frontend/libs/api/src/lib/UsersApi.ts:118-162](), [frontend/libs/api/src/lib/UsersApi.ts:205-241](). Upon successful authentication, `refreshSession` validates cookies, checks subscription status via `hasActiveSubscription`, and coordinates redirections [frontend/apps/artcraft-webapp/src/pages/login/login.tsx:54-67](), [frontend/apps/artcraft-webapp/src/components/auth/signup-form.tsx:89-101](). The `main.tsx` entry point also captures landing context and logs web referrals [frontend/apps/artcraft-webapp/src/main.tsx:57-69]().

```mermaid
graph TD
  User["User Interaction"] --> LoginForm["Login Form<br/>frontend/apps/artcraft-webapp/src/pages/login/login.tsx"]
  User --> SignupForm["Signup Form<br/>frontend/apps/artcraft-webapp/src/components/auth/signup-form.tsx"]
  User --> GoogleLoginButton["GoogleLoginButton<br/>frontend/apps/artcraft-webapp/src/components/auth/GoogleLoginButton.tsx"]

  LoginForm --> UsersApi_Login["UsersApi.Login()<br/>frontend/libs/api/src/lib/UsersApi.ts"]
  SignupForm --> UsersApi_Signup["UsersApi.Signup()<br/>frontend/libs/api/src/lib/UsersApi.ts"]
  GoogleLoginButton --> GoogleOAuthProvider["GoogleOAuthProvider<br/>frontend/apps/artcraft-webapp/src/main.tsx"]

  UsersApi_Login --> RefreshSession["refreshSession()<br/>frontend/apps/artcraft-webapp/src/lib/session.ts"]
  UsersApi_Signup --> RefreshSession
  GoogleOAuthProvider --> RefreshSession

  RefreshSession --> HasActiveSubscription["hasActiveSubscription()<br/>frontend/apps/artcraft-webapp/src/lib/billing.ts"]
  HasActiveSubscription --> Navigation["Navigate to Home / Pricing / Redirect"]
```

Sources: `frontend/apps/artcraft-webapp/src/pages/login/login.tsx`, `frontend/apps/artcraft-webapp/src/components/auth/signup-form.tsx`, `frontend/libs/api/src/lib/UsersApi.ts`, `frontend/apps/artcraft-webapp/src/lib/session.ts`, `frontend/apps/artcraft-webapp/src/main.tsx`

---

## 4. Settings Modal & Preferences

The `SettingsModal` component (`frontend/apps/artcraft-webapp/src/components/settings-modal/SettingsModal.tsx`) manages user preferences across five discrete tabs: General, Keybinds, Account, Billing, and API Keys [frontend/apps/artcraft-webapp/src/components/settings-modal/SettingsModal.tsx:22-35](). General settings configure features such as "Enter to generate" (`useEnterToGenerateStore`), video audio playback defaults (`useLightboxSoundStore`), and model picker grouping structures (`useModelPickerStyleStore`) via dedicated Zustand stores [frontend/apps/artcraft-webapp/src/components/settings-modal/SettingsModal.tsx:107-167](). Each tab (`AccountSection`, `ApiKeySection`, `BillingSection`) is a separate component [frontend/apps/artcraft-webapp/src/components/settings-modal/SettingsModal.tsx:18-20]().

```mermaid
graph TD
  SettingsModal["SettingsModal<br/>frontend/apps/artcraft-webapp/src/components/settings-modal/SettingsModal.tsx"] --> GeneralPanel["GeneralPanel<br/>(Enter to Generate, Lightbox Sound, Model Picker Style)"]
  SettingsModal --> KeybindsSettings["KeybindsSettings<br/>@storyteller/keybinds"]
  SettingsModal --> AccountPanel["AccountSection<br/>frontend/apps/artcraft-webapp/src/components/settings-modal/AccountSection.tsx"]
  SettingsModal --> BillingPanel["BillingSection<br/>frontend/apps/artcraft-webapp/src/components/settings-modal/BillingSection.tsx"]
  SettingsModal --> ApiKeysPanel["ApiKeySection<br/>frontend/apps/artcraft-webapp/src/components/settings-modal/ApiKeySection.tsx"]
```

Sources: `frontend/apps/artcraft-webapp/src/components/settings-modal/SettingsModal.tsx`

---

## 5. Summary of Child Modules

As noted in the scope, complex sub-systems are documented in dedicated child pages:
- **Creation Pages:** See [Create Pages & Generation UX](#7.1.1) for image, video, audio, object, and world generation pages, along with their associated Zustand stores (`useCreateImageStore`, `useCreateVideoStore`) and polling APIs (`generate-image-api.ts`, `generate-video-api.ts`).
- **Library & Lightbox:** See [Library, Folders, Tags & Lightbox](#7.1.2) for asset management, folder tokens (`library-folders-store.ts`), tag navigation, and lightbox viewing. The `Library` page (`frontend/apps/artcraft-webapp/src/pages/library/library.tsx`) handles routing for different media types, folders, and tags [frontend/apps/artcraft-webapp/src/pages/library/library.tsx:181-207]().

Sources: `frontend/apps/artcraft-webapp/src/pages/create-image.tsx`, `frontend/apps/artcraft-webapp/src/pages/create-video.tsx`, `frontend/apps/artcraft-webapp/src/pages/library/library.tsx`

---

# Page: Create Pages & Generation UX

# Create Pages & Generation UX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/apps/artcraft-webapp/src/components/generation-gallery/GenerationGalleryGrid.tsx](frontend/apps/artcraft-webapp/src/components/generation-gallery/GenerationGalleryGrid.tsx)
- [frontend/apps/artcraft-webapp/src/components/generation-gallery/GenerationGalleryList.tsx](frontend/apps/artcraft-webapp/src/components/generation-gallery/GenerationGalleryList.tsx)
- [frontend/apps/artcraft-webapp/src/components/generation-gallery/useGenerationJobs.ts](frontend/apps/artcraft-webapp/src/components/generation-gallery/useGenerationJobs.ts)
- [frontend/apps/artcraft-webapp/src/components/lightbox/shared.ts](frontend/apps/artcraft-webapp/src/components/lightbox/shared.ts)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/MediaReferenceRow.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/MediaReferenceRow.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/PromptFullscreen.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/PromptFullscreen.tsx)
- [frontend/apps/artcraft-webapp/src/components/topbar/ActiveSceneTitle.tsx](frontend/apps/artcraft-webapp/src/components/topbar/ActiveSceneTitle.tsx)
- [frontend/apps/artcraft-webapp/src/components/topbar/TopBarActions.tsx](frontend/apps/artcraft-webapp/src/components/topbar/TopBarActions.tsx)
- [frontend/apps/artcraft-webapp/src/lib/cost-estimate-api.ts](frontend/apps/artcraft-webapp/src/lib/cost-estimate-api.ts)
- [frontend/apps/artcraft-webapp/src/lib/recreate.ts](frontend/apps/artcraft-webapp/src/lib/recreate.ts)
- [frontend/apps/artcraft-webapp/src/lib/resolve-model-setting.ts](frontend/apps/artcraft-webapp/src/lib/resolve-model-setting.ts)
- [frontend/apps/artcraft-webapp/src/lib/send-to-prompt.ts](frontend/apps/artcraft-webapp/src/lib/send-to-prompt.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-audio/create-audio.tsx](frontend/apps/artcraft-webapp/src/pages/create-audio/create-audio.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-image/create-image-store.ts](frontend/apps/artcraft-webapp/src/pages/create-image/create-image-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx](frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-image/generate-image-api.ts](frontend/apps/artcraft-webapp/src/pages/create-image/generate-image-api.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-object/components/MeshDeckSlots.tsx](frontend/apps/artcraft-webapp/src/pages/create-object/components/MeshDeckSlots.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-object/components/MeshInputsRow.tsx](frontend/apps/artcraft-webapp/src/pages/create-object/components/MeshInputsRow.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-object/components/mesh-upload.ts](frontend/apps/artcraft-webapp/src/pages/create-object/components/mesh-upload.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-object/create-object.tsx](frontend/apps/artcraft-webapp/src/pages/create-object/create-object.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts](frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-video/create-video.tsx](frontend/apps/artcraft-webapp/src/pages/create-video/create-video.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.spec.ts](frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts](frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-world/components/ReferenceVideoSlot.tsx](frontend/apps/artcraft-webapp/src/pages/create-world/components/ReferenceVideoSlot.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-world/create-world-store.ts](frontend/apps/artcraft-webapp/src/pages/create-world/create-world-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-world/create-world.tsx](frontend/apps/artcraft-webapp/src/pages/create-world/create-world.tsx)
- [frontend/apps/artcraft-webapp/src/styles.css](frontend/apps/artcraft-webapp/src/styles.css)
- [frontend/libs/api/src/index.ts](frontend/libs/api/src/index.ts)
- [frontend/libs/api/src/lib/ApiManager.ts](frontend/libs/api/src/lib/ApiManager.ts)
- [frontend/libs/api/src/lib/OmniGenApi.ts](frontend/libs/api/src/lib/OmniGenApi.ts)
- [frontend/libs/api/src/lib/enums/UserFeatures.ts](frontend/libs/api/src/lib/enums/UserFeatures.ts)
- [frontend/libs/components/generation-list/src/index.ts](frontend/libs/components/generation-list/src/index.ts)
- [frontend/libs/components/generation-list/src/lib/GalleryCard.tsx](frontend/libs/components/generation-list/src/lib/GalleryCard.tsx)
- [frontend/libs/components/generation-list/src/lib/GalleryRow.tsx](frontend/libs/components/generation-list/src/lib/GalleryRow.tsx)
- [frontend/libs/components/generation-list/src/lib/GenerationGridView.tsx](frontend/libs/components/generation-list/src/lib/GenerationGridView.tsx)
- [frontend/libs/components/generation-list/src/lib/GenerationListView.tsx](frontend/libs/components/generation-list/src/lib/GenerationListView.tsx)
- [frontend/libs/components/promptbox/src/index.ts](frontend/libs/components/promptbox/src/index.ts)
- [frontend/libs/components/promptbox/src/lib/PromptBoxAudio.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxAudio.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptFullscreenModal.tsx](frontend/libs/components/promptbox/src/lib/PromptFullscreenModal.tsx)
- [frontend/libs/components/promptbox/src/lib/common/videoFiles.ts](frontend/libs/components/promptbox/src/lib/common/videoFiles.ts)
- [frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.spec.tsx](frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.spec.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.tsx](frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/usePromptBoxDrop.tsx](frontend/libs/components/promptbox/src/lib/deck/usePromptBoxDrop.tsx)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelMapping.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelMapping.ts)

</details>



## Purpose and Scope
This page details the implementation of the generation creation workspace in `artcraft-webapp` (`frontend/apps/artcraft-webapp/`). It covers the primary creation pages (`CreateImage`, `CreateVideo`, `CreateAudio`, `CreateObject`, `CreateWorld`), their associated Zustand state stores, the `PromptBox` and `MediaReferenceRow` components, API invocation modules (`generate-image-api`, `generate-video-api`), the generation gallery grid and list layouts, and async job polling loops.

---

## 1. Create Pages & Store Architecture
The create workspace consists of isolated pages for each media modality. Each page binds a domain-specific Zustand store that manages sticky UI settings (such as aspect ratio, resolution, batch count, and model selection) independently from temporary prompt states.

For instance, `CreateImage` ([frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx:117-197]()) initializes hooks from `useCreateImageStore` ([frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx:127-128]()) to read UI states and resolve effective model options against fetched metadata from `useOmniGenImageModels` ([frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx:124-190]()). Similarly, `CreateVideo` ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video.tsx:1-87]()) consumes `useCreateVideoStore` ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:96-101]()) to track video model tokens like `DEFAULT_MODEL_ID = "seedance_2p5"` ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video.tsx:90-90]()), reference decks, and trimming properties.

The Zustand stores, such as `useCreateVideoStore` ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:96-101]()), are persisted using `zustand/middleware/persist` ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:97-97]()). This ensures that UI settings and pending batches are retained across sessions. The `migrate` function within the persistence configuration handles schema changes, for example, updating default model IDs or input modes for existing persisted state ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:197-217]()).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User selects model and prompt"]
    end

    subgraph "Code Entity Space"
        PageComponent["CreateImage / CreateVideo / CreateAudio / CreateObject / CreateWorld"]
        ZustandStore["useCreateImageStore / useCreateVideoStore / ..."]
        ModelResolver["resolveModelOption / resolveModelCount"]
        PromptBoxComp["PromptBox"]
        EnqueueApi["enqueueImageGeneration / enqueueVideoGeneration / ..."]
        OmniGenModelsHook["useOmniGenImageModels / useOmniGenVideoModels / ..."]
    end

    UserAction --> PageComponent
    PageComponent -- "Reads UI state" --> ZustandStore
    PageComponent -- "Fetches model info" --> OmniGenModelsHook
    OmniGenModelsHook --> ModelResolver
    ZustandStore --> ModelResolver
    ModelResolver -- "Provides effective settings" --> PromptBoxComp
    PromptBoxComp -- "Submits generation request" --> EnqueueApi

    style PageComponent fill:#f9f,stroke:#333,stroke-width:2px
    style ZustandStore fill:#ccf,stroke:#333,stroke-width:2px
    style ModelResolver fill:#cfc,stroke:#333,stroke-width:2px
    style PromptBoxComp fill:#ffc,stroke:#333,stroke-width:2px
    style EnqueueApi fill:#fcc,stroke:#333,stroke-width:2px
    style OmniGenModelsHook fill:#cff,stroke:#333,stroke-width:2px
```
**Diagram: Create Page Data Flow**

Sources: `frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx:117-197`, `frontend/apps/artcraft-webapp/src/pages/create-video/create-video.tsx:1-87`, `frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:96-101`, `frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:197-217`

---

## 2. PromptBox Suite & Media References
The `PromptBox` component ([frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx:51-131]()) provides a unified text input area with support for `@`-mentions, prompt expansion, drag-and-drop file uploads, and reference decks. It integrates `MentionTextarea` ([frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx:31-31]()) for character mentions and `ReferenceDeck` ([frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx:31-31]()) for visual references.

The `MediaReferenceRow` component ([frontend/apps/artcraft-webapp/src/components/prompt-box/MediaReferenceRow.tsx:48-63]()) handles video and audio reference attachments, enforcing duration boundaries (`maxVideoRefDuration`, `maxAudioRefDuration`) and verifying file types via helpers like `isVideoFile` ([frontend/libs/components/promptbox/src/lib/common/videoFiles.ts:1-1]()) and `isAudioFile` ([frontend/libs/components/promptbox/src/lib/common/audioFiles.ts:1-1]()). Underpinning this upload flow is `useDeckMedia` ([frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.tsx:122-145]()), a headless state machine managing client-side preview object URLs, upload progress states, and media token resolution. The `usePromptBoxDrop` hook ([frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx:60-65]()) enables drag-and-drop functionality, routing files by MIME type and providing visual feedback (`DropDragState`) ([frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx:14-14]()).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserDrop["User drops video/audio file onto PromptBox"]
        UserPaste["User pastes file (clipboard)"]
    end

    subgraph "Code Entity Space"
        PromptBoxComp["PromptBox (frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx)"]
        PromptBoxDropZone["usePromptBoxDrop (frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx)"]
        MediaReferenceRow["MediaReferenceRow (frontend/apps/artcraft-webapp/src/components/prompt-box/MediaReferenceRow.tsx)"]
        DeckMediaHook["useDeckMedia (frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.tsx)"]
        FileValidation["isVideoFile / isAudioFile"]
        DurationCheck["getVideoDuration / getAudioDuration"]
        UploadFunctions["uploadVideo / uploadAudio"]
        RefStateUpdate["onReferenceVideosChange / onReferenceAudiosChange"]
    end

    UserDrop --> PromptBoxDropZone
    UserPaste --> PromptBoxDropZone
    PromptBoxDropZone -- "Routes files" --> MediaReferenceRow
    MediaReferenceRow -- "Manages uploads" --> DeckMediaHook
    DeckMediaHook -- "Validates file type" --> FileValidation
    DeckMediaHook -- "Checks duration" --> DurationCheck
    DeckMediaHook -- "Initiates upload" --> UploadFunctions
    UploadFunctions -- "Updates state" --> RefStateUpdate

    style PromptBoxComp fill:#ffc,stroke:#333,stroke-width:2px
    style PromptBoxDropZone fill:#cff,stroke:#333,stroke-width:2px
    style MediaReferenceRow fill:#cfc,stroke:#333,stroke-width:2px
    style DeckMediaHook fill:#fcc,stroke:#333,stroke-width:2px
    style FileValidation fill:#f9f,stroke:#333,stroke-width:2px
    style DurationCheck fill:#f9f,stroke:#333,stroke-width:2px
    style UploadFunctions fill:#ccf,stroke:#333,stroke-width:2px
    style RefStateUpdate fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: PromptBox and Media Reference Flow**

Sources: `frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx:51-131`, `frontend/apps/artcraft-webapp/src/components/prompt-box/MediaReferenceRow.tsx:48-63`, `frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.tsx:122-145`, `frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx:60-65`, `frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx:14-14`, `frontend/libs/components/promptbox/src/lib/common/videoFiles.ts:1-1`, `frontend/libs/components/promptbox/src/lib/common/audioFiles.ts:1-1`

---

## 3. Generation API Modules & Request Hydration
When a user submits a prompt, the client builds a strongly-typed request payload defined in `OmniGenApi.ts` ([frontend/libs/api/src/lib/OmniGenApi.ts:50-70]()) and invokes execution handlers such as `enqueueVideoGeneration` ([frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts:5-5]()). These functions interact with the `OmniGenApi` client ([frontend/libs/api/src/lib/OmniGenApi.ts:1-1]()) to send requests to the backend.

On the backend, incoming requests hit Actix-web endpoints that call `hydrate_to_router_request` (`crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/helpers/hydrate_router_request.rs:22-88`). This function converts API parameters into typed `GenerateVideoRequestBuilder` structures, mapping enums for models, aspect ratios, resolutions, and associating reference media file tokens (`ImageRef::MediaFileToken`, `VideoListRef::MediaFileTokens`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        SubmitClick["User clicks 'Generate'"]
    end

    subgraph "Code Entity Space"
        ClientPage["CreateImage / CreateVideo / CreateAudio"]
        EnqueueFunction["enqueueImageGeneration / enqueueVideoGeneration / ..."]
        OmniGenApiModule["OmniGenApi (frontend/libs/api/src/lib/OmniGenApi.ts)"]
        OmniGenRequestTypes["OmniGenImageRequest / OmniGenVideoRequest / OmniGenAudioRequest"]
        BackendEndpoint["/v1/omni_gen/generate/image /video /audio"]
        HydrateFunction["hydrate_to_router_request (backend)"]
        RouterRequestBuilder["GenerateVideoRequestBuilder / ..."]
        ArtcraftRouter["artcraft_router (backend)"]
    end

    SubmitClick --> ClientPage
    ClientPage -- "Calls" --> EnqueueFunction
    EnqueueFunction -- "Constructs & Sends" --> OmniGenRequestTypes
    OmniGenRequestTypes -- "Via" --> OmniGenApiModule
    OmniGenApiModule -- "HTTP POST" --> BackendEndpoint
    BackendEndpoint -- "Processes with" --> HydrateFunction
    HydrateFunction -- "Builds" --> RouterRequestBuilder
    RouterRequestBuilder -- "Dispatches to" --> ArtcraftRouter
```
**Diagram: Generation Request Flow**

Sources: `frontend/libs/api/src/lib/OmniGenApi.ts:50-70`, `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/helpers/hydrate_router_request.rs:22-88`, `frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts:5-5`, `frontend/libs/api/src/lib/OmniGenApi.ts:1-1`

---

## 4. Generation Gallery & Job Polling UX
Generated assets appear in the generation gallery, which supports both grid (`GenerationGridView` [frontend/libs/components/generation-list/src/lib/GenerationGridView.tsx:1-1]()) and list views (`GenerationListView` [frontend/libs/components/generation-list/src/lib/GenerationListView.tsx:1-1]()). These views are composed of `GalleryCard` ([frontend/libs/components/generation-list/src/lib/GalleryCard.tsx:1-1]()) and `GalleryRow` ([frontend/libs/components/generation-list/src/lib/GalleryRow.tsx:1-1]()) components respectively. Real-time progress and completion states are monitored via the `useGenerationJobs` hook ([frontend/apps/artcraft-webapp/src/components/generation-gallery/useGenerationJobs.ts:1-4]()), which polls active inference job tokens.

When an inference job completes successfully, the gallery refreshes data via `useGalleryData` and updates UI items, while failure events trigger appropriate error toasts or credit refunds. The `startVideoPolling` function ([frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts:50-50]()) is responsible for initiating the polling loop for video generation jobs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        JobEnqueued["Generation job enqueued"]
        UserViewsGallery["User views generation gallery"]
    end

    subgraph "Code Entity Space"
        EnqueueFunction["enqueueImageGeneration / enqueueVideoGeneration"]
        JobToken["inference_job_token"]
        PollingInitiator["startPolling / startVideoPolling"]
        UseGenerationJobsHook["useGenerationJobs (frontend/apps/artcraft-webapp/src/components/generation-gallery/useGenerationJobs.ts)"]
        BackendJobStatusEndpoint["GET /v1/omni_gen/jobs/{token}"]
        JobStateCheck{"Job Status"}
        GalleryComponents["GenerationGalleryGrid / GenerationGalleryList"]
        GalleryItemUpdate["GalleryCard / GalleryRow"]
        ErrorHandling["toast.error"]
        UseGalleryDataHook["useGalleryData"]
    end

    EnqueueFunction --> JobToken
    JobToken --> PollingInitiator
    PollingInitiator --> UseGenerationJobsHook
    UseGenerationJobsHook -- "Polls" --> BackendJobStatusEndpoint
    BackendJobStatusEndpoint --> JobStateCheck
    JobStateCheck -- "Pending" --> UseGenerationJobsHook
    JobStateCheck -- "Success" --> UseGalleryDataHook
    UseGalleryDataHook --> GalleryComponents
    GalleryComponents --> GalleryItemUpdate
    JobStateCheck -- "Failed" --> ErrorHandling
    
    style EnqueueFunction fill:#fcc,stroke:#333,stroke-width:2px
    style JobToken fill:#cfc,stroke:#333,stroke-width:2px
    style PollingInitiator fill:#cff,stroke:#333,stroke-width:2px
    style UseGenerationJobsHook fill:#ccf,stroke:#333,stroke-width:2px
    style BackendJobStatusEndpoint fill:#f9f,stroke:#333,stroke-width:2px
    style JobStateCheck fill:#ffc,stroke:#333,stroke-width:2px
    style GalleryComponents fill:#cfc,stroke:#333,stroke-width:2px
    style GalleryItemUpdate fill:#cff,stroke:#333,stroke-width:2px
    style ErrorHandling fill:#fcc,stroke:#333,stroke-width:2px
    style UseGalleryDataHook fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Generation Gallery and Job Polling**

Sources: `frontend/apps/artcraft-webapp/src/components/generation-gallery/useGenerationJobs.ts:1-30`, `frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts:50-50`, `frontend/libs/components/generation-list/src/lib/GenerationGridView.tsx:1-1`, `frontend/libs/components/generation-list/src/lib/GenerationListView.tsx:1-1`, `frontend/libs/components/generation-list/src/lib/GalleryCard.tsx:1-1`, `frontend/libs/components/generation-list/src/lib/GalleryRow.tsx:1-1`

---

# Page: Library, Folders, Tags & Lightbox

# Library, Folders, Tags & Lightbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/performance/user-media-library.md](docs/performance/user-media-library.md)
- [frontend/apps/artcraft-webapp/src/app/app.tsx](frontend/apps/artcraft-webapp/src/app/app.tsx)
- [frontend/apps/artcraft-webapp/src/components/global-action-reminder.tsx](frontend/apps/artcraft-webapp/src/components/global-action-reminder.tsx)
- [frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx](frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx)
- [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx](frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx)
- [frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx](frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx)
- [frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx](frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx)
- [frontend/apps/artcraft-webapp/src/components/sidebar/library-tags-nav.tsx](frontend/apps/artcraft-webapp/src/components/sidebar/library-tags-nav.tsx)
- [frontend/apps/artcraft-webapp/src/components/tags/TagsSection.tsx](frontend/apps/artcraft-webapp/src/components/tags/TagsSection.tsx)
- [frontend/apps/artcraft-webapp/src/components/topbar/breadcrumbs.tsx](frontend/apps/artcraft-webapp/src/components/topbar/breadcrumbs.tsx)
- [frontend/apps/artcraft-webapp/src/lib/download-media.ts](frontend/apps/artcraft-webapp/src/lib/download-media.ts)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/extraction-panel.tsx](frontend/apps/artcraft-webapp/src/pages/frame-extractor/extraction-panel.tsx)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/frame-extractor.tsx](frontend/apps/artcraft-webapp/src/pages/frame-extractor/frame-extractor.tsx)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/frames-grid.tsx](frontend/apps/artcraft-webapp/src/pages/frame-extractor/frames-grid.tsx)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/index.ts](frontend/apps/artcraft-webapp/src/pages/frame-extractor/index.ts)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/extract-frames.ts](frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/extract-frames.ts)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/frame-actions.ts](frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/frame-actions.ts)
- [frontend/apps/artcraft-webapp/src/pages/home/home.tsx](frontend/apps/artcraft-webapp/src/pages/home/home.tsx)
- [frontend/apps/artcraft-webapp/src/pages/library/folder-move.spec.ts](frontend/apps/artcraft-webapp/src/pages/library/folder-move.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/folder-move.ts](frontend/apps/artcraft-webapp/src/pages/library/folder-move.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.spec.ts](frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts](frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library-tags-store.ts](frontend/apps/artcraft-webapp/src/pages/library/library-tags-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library.tsx](frontend/apps/artcraft-webapp/src/pages/library/library.tsx)
- [frontend/apps/artcraft-webapp/src/pages/library/move-folder-dialog.tsx](frontend/apps/artcraft-webapp/src/pages/library/move-folder-dialog.tsx)
- [frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.spec.ts](frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.ts](frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.ts)
- [frontend/libs/api/src/lib/FoldersApi.ts](frontend/libs/api/src/lib/FoldersApi.ts)
- [frontend/libs/components/button/tsconfig.json](frontend/libs/components/button/tsconfig.json)
- [frontend/libs/components/button/tsconfig.lib.json](frontend/libs/components/button/tsconfig.lib.json)
- [frontend/libs/components/gallery-modal/src/lib/GalleryFolderChip.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryFolderChip.tsx)
- [frontend/libs/components/lightbox-modal/src/index.ts](frontend/libs/components/lightbox-modal/src/index.ts)
- [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx](frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx)
- [frontend/libs/components/lightbox-modal/src/lib/tags/TagsSection.tsx](frontend/libs/components/lightbox-modal/src/lib/tags/TagsSection.tsx)

</details>



## Purpose and Scope
This document details the architecture, state management, and component implementations for the user media library interface within the `artcraft-webapp` frontend application (`frontend/apps/artcraft-webapp/`). It covers the primary `Library` page routing, the Zustand-backed folder and selection stores, sidebar hierarchical navigation components, tag chip input mechanics, and the media viewing `Lightbox` alongside its metadata details panel.

---

## 1. Library Page Architecture & Routing

The user library is structured as a single-page workspace mounted at `/library` with dynamic parameter support (`/library/:slug`) [frontend/apps/artcraft-webapp/src/app/app.tsx:175-175](). The core container component `Library` inspects the route parameters to determine the active navigation mode, category filter, or asset categorization state [frontend/apps/artcraft-webapp/src/pages/library/library.tsx:181-207]().

Route segments (`slug`) map to specific filtering behaviors:
- Static tabs like `/library/folders`, `/library/folderless`, and `/library/tags` dictate top-level structural views.
- Media class filters (e.g., `images`, `videos`, `audio`, `meshes`, `splats`) map to `ROUTE_TO_FILTER` dictionaries and call backend list endpoints with restricted `FilterMediaClasses` enums [frontend/apps/artcraft-webapp/src/pages/library/library.tsx:90-140]().
- Token prefixes such as `folder_` or `tag_` load scoped subsets of media belonging to a specific folder ID or tag token [frontend/apps/artcraft-webapp/src/pages/library/library.tsx:189-192]().

Breadcrumb navigation is resolved dynamically by `resolveCrumbs()` based on the current `pathname`, ensuring correct UI hierarchy rendering in the application topbar [frontend/apps/artcraft-webapp/src/components/topbar/breadcrumbs.tsx:45-73]().

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub5_1["All Assets / Media Classes"] --> sub6["Code Entity Space"]
    sub5_2["Folder View"] --> sub6
    sub5_3["Tag Navigation"] --> sub6

    sub6["App Router & Library Component"] -->|"match /library/:slug"| A["Library() in library.tsx"]
    A -->|"parse route slug"| B{"Slug Type?"}
    B -->|"/library/folders"| C["onFoldersRoute = true"]
    B -->|"/library/folderless"| D["onFolderlessRoute = true"]
    B -->|"/library/tags or tag_*"| E["onTagsRoute = true"]
    B -->|"images/videos/audio"| F["filterParam active -> ROUTE_TO_FILTER"]
    
    A --> G["Breadcrumbs() in breadcrumbs.tsx"]
    G -->|"resolveCrumbs()"| H["Render dynamic UI breadcrumb chain"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H code;
```
*Figure 1: Bridging Natural Language library views to `Library` route resolution and component state.*

### Sources
- [frontend/apps/artcraft-webapp/src/app/app.tsx:175-175]()
- [frontend/apps/artcraft-webapp/src/pages/library/library.tsx:90-207]()
- [frontend/apps/artcraft-webapp/src/components/topbar/breadcrumbs.tsx:45-73]()

---

## 2. Folder State Management & Move Dialogs

Folder structures and bulk selection states are isolated inside dedicated Zustand stores rather than localized page state, preventing unnecessary re-renders across grid tiles [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts:14-197]().

### Stores & State Containers
- `useLibrarySelectionStore`: Manages a `Set<string>` of selected item IDs, exposing optimized toggle, batch addition, and clearing actions [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts:19-51]().
- `useLibraryFoldersStore`: Manages folder metadata (`UiFolder`), active folder selection, paginated folder media caches, and modal states for creation and renaming [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts:66-121]().

Folders are rendered in the gallery grid using `GalleryFolderChip`, which manages custom covers, auto-generated $2\times2$ collages from recent media items, favorite star badges, and drag-and-drop drop targets via `.folder-drag-over` CSS states [frontend/libs/components/gallery-modal/src/lib/GalleryFolderChip.tsx:42-79]().

Sidebar navigation is handled by `LibraryFoldersNav`, which computes the active folder ancestor branch and recursively renders tree nodes [frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx:32-118]().

```mermaid
graph TD
    sub1["Natural Language Space"]
    sub1_1["Folder Selection Store"] --> sub2["Code Entity Space"]
    sub1_2["Folder Metadata & Media Cache"] --> sub2

    sub2["Zustand Store Module"] --> A["useLibrarySelectionStore"]
    sub2 --> B["useLibraryFoldersStore"]
    
    A -->|"toggle(id), setIds()"| C["Set<string> selected IDs"]
    B -->|"loadFolders()"| D["FoldersApi client"]
    B -->|"loadFolderMedia()"| E["MediaFilesApi client"]
    
    B --> F["GalleryFolderChip in GalleryFolderChip.tsx"]
    F -->|"render cover/collage"| G["DOM Element data-folder-id"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G code;
```
*Figure 2: Zustand folder and selection state architecture mapping to API clients and UI chips.*

### Sources
- [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts:14-197]()
- [frontend/libs/components/gallery-modal/src/lib/GalleryFolderChip.tsx:42-79]()
- [frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx:32-118]()

---

## 3. Tag Navigation & Chip Input

Tags provide secondary categorical indexing for media files. The sidebar component `LibraryTagsNav` extracts the user's top-used tags via `compareTagsByUseCount` and renders interactive filter rows with context menus for renaming and deletion [frontend/apps/artcraft-webapp/src/components/sidebar/library-tags-nav.tsx:24-47]().

Tag creation and modification inside modals or details panels are powered by `TagChipInput` [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx:31-38](). 

### Key Behaviors of `TagChipInput`:
- **Autocomplete & Filtering**: Filters `suggestions` against the current draft query while omitting existing chips (case-insensitive checks) [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx:54-64]().
- **Commit Mechanics**: Splits comma-separated raw text inputs, trims whitespace, rejects local duplicates, and triggers visual flashing on already-existing chips via `flashChip()` [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx:77-97]().
- **Keyboard Navigation**: Supports `Enter` and `,` to commit drafts or select highlighted autocomplete items, and `Backspace` on an empty draft to remove the trailing chip [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx:106-126]().

### Sources
- [frontend/apps/artcraft-webapp/src/components/sidebar/library-tags-nav.tsx:24-47]()
- [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx:31-126]()

---

## 4. Lightbox Media Viewer & Metadata Details

The `Lightbox` component provides an immersive media viewing experience accompanied by a comprehensive metadata drawer (`LightboxDetails`) [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx:63-76](), [frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx:78-93]().

### Data Flow & Operations
1. **Token Initialization**: When `mediaToken` changes, `Lightbox` queries `MediaFilesApi.GetMediaFileByToken` to retrieve file metadata, including creator information, creation timestamp, and associated prompt tokens [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx:107-135]().
2. **Prompt Hydration**: If a prompt token is present, `PromptsApi.GetPromptsByToken` is invoked to fetch prompt text, provider details, model configuration, and generation parameters [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx:132-140]().
3. **Batch Carousel Discovery**: Discovers batch tokens (`maybe_batch_token`) and fetches sibling media items via `MediaFilesApi.GetMediaFilesByBatchToken` to construct a carousel [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx:129-195]().
4. **Metadata & Action Controls**: `LightboxDetails` renders structured info rows (`InfoRow`), prompt copying utilities with visual feedback (`useCopyFeedback`), share link generation (`SHARE_URL_BASE`), and audio preview handlers [frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx:46-176]().

```mermaid
graph TD
    sub3["Natural Language Space"]
    sub3_1["Media Token Change"] --> sub4["Code Entity Space"]
    sub3_2["Prompt & Batch Data Fetch"] --> sub4
    sub3_3["Metadata Display & Actions"] --> sub4

    sub4["Lightbox Component"] --> A["useEffect on mediaToken change"]
    A --> B["MediaFilesApi.GetMediaFileByToken"]
    B --> C{"mediaResponse.success?"}
    C -->|Yes| D["setCreator, setCreatedAt, setDiscoveredBatchToken"]
    D --> E{"file.maybe_prompt_token?"}
    E -->|Yes| F["PromptsApi.GetPromptsByToken"]
    F --> G["setPromptData"]
    D --> H{"effectiveBatchToken?"}
    H -->|Yes| I["MediaFilesApi.GetMediaFilesByBatchToken"]
    I --> J["setBatchImages, setBatchTokens"]
    
    sub4 --> K["LightboxDetails Component"]
    K -->|"props: promptData, mediaToken, mediaUrl, creator, etc."| L["Render InfoRow, TagsSection, action buttons"]
    L --> M["handleCopyPrompt, handleCopyShareLink, handleAudioToggle"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,J,K,L,M code;
```
*Figure 3: Lightbox data flow from media token change to metadata display and user actions.*

### Sources
- [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx:63-195]()
- [frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx:46-176]()

---

# Page: Shared Component Libraries

# Shared Component Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/apps/artcraft-webapp/src/components/prompt-box/CharactersModal.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/CharactersModal.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/ImagePromptRow.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/ImagePromptRow.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/index.ts](frontend/apps/artcraft-webapp/src/components/prompt-box/index.ts)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/MobilePromptForm.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/MobilePromptForm.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/SettingsDrawer.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/SettingsDrawer.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/types.ts](frontend/apps/artcraft-webapp/src/components/prompt-box/types.ts)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/upload-media.ts](frontend/apps/artcraft-webapp/src/components/prompt-box/upload-media.ts)
- [frontend/apps/artcraft-webapp/src/components/ui/sheet.tsx](frontend/apps/artcraft-webapp/src/components/ui/sheet.tsx)
- [frontend/apps/artcraft-webapp/src/components/ui/sidebar.tsx](frontend/apps/artcraft-webapp/src/components/ui/sidebar.tsx)
- [frontend/libs/api/src/lib/CharactersApi.ts](frontend/libs/api/src/lib/CharactersApi.ts)
- [frontend/libs/api/src/lib/models/Character.ts](frontend/libs/api/src/lib/models/Character.ts)
- [frontend/libs/components/button/src/lib/ToggleButton.tsx](frontend/libs/components/button/src/lib/ToggleButton.tsx)
- [frontend/libs/components/button/src/lib/button.tsx](frontend/libs/components/button/src/lib/button.tsx)
- [frontend/libs/components/gallery-modal/tsconfig.json](frontend/libs/components/gallery-modal/tsconfig.json)
- [frontend/libs/components/gallery-modal/tsconfig.lib.json](frontend/libs/components/gallery-modal/tsconfig.lib.json)
- [frontend/libs/components/input/src/lib/input.tsx](frontend/libs/components/input/src/lib/input.tsx)
- [frontend/libs/components/label/src/lib/label.tsx](frontend/libs/components/label/src/lib/label.tsx)
- [frontend/libs/components/lightbox-modal/tsconfig.json](frontend/libs/components/lightbox-modal/tsconfig.json)
- [frontend/libs/components/lightbox-modal/tsconfig.lib.json](frontend/libs/components/lightbox-modal/tsconfig.lib.json)
- [frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx](frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx)
- [frontend/libs/components/popover/src/lib/popover.tsx](frontend/libs/components/popover/src/lib/popover.tsx)
- [frontend/libs/components/promptbox/src/lib/CharactersModal.tsx](frontend/libs/components/promptbox/src/lib/CharactersModal.tsx)
- [frontend/libs/components/promptbox/src/lib/MentionChipMenu.tsx](frontend/libs/components/promptbox/src/lib/MentionChipMenu.tsx)
- [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx](frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx)
- [frontend/libs/components/promptbox/src/lib/common/GenerationCountPicker.tsx](frontend/libs/components/promptbox/src/lib/common/GenerationCountPicker.tsx)
- [frontend/libs/components/promptbox/src/lib/common/ResolutionPicker.tsx](frontend/libs/components/promptbox/src/lib/common/ResolutionPicker.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/DeckCard.tsx](frontend/libs/components/promptbox/src/lib/deck/DeckCard.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/KeyframeCards.tsx](frontend/libs/components/promptbox/src/lib/deck/KeyframeCards.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx](frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/deckTypes.ts](frontend/libs/components/promptbox/src/lib/deck/deckTypes.ts)
- [frontend/libs/components/promptbox/tsconfig.json](frontend/libs/components/promptbox/tsconfig.json)
- [frontend/libs/components/promptbox/tsconfig.lib.json](frontend/libs/components/promptbox/tsconfig.lib.json)
- [frontend/libs/components/select/src/lib/select.tsx](frontend/libs/components/select/src/lib/select.tsx)
- [frontend/libs/components/tooltip/src/lib/tooltip.tsx](frontend/libs/components/tooltip/src/lib/tooltip.tsx)
- [frontend/libs/model-list/src/lib/classes/properties/CommonResolution.ts](frontend/libs/model-list/src/lib/classes/properties/CommonResolution.ts)

</details>



## Purpose and Scope

The `frontend/libs/components` workspace in the Nx frontend monorepo houses the reusable design system primitives, specialized composite widgets, and complex media-handling components used across `artcraft-webapp`, `artcraft-dashboard`, and desktop applications.

This page serves as a high-level overview of the shared component infrastructure, detailing primitive styling elements, tooltips, popovers, and navigation links to specialized child suites.

Sources: [frontend/libs/components/promptbox/tsconfig.json:1-76](), [frontend/libs/components/lightbox-modal/tsconfig.json:1-58]()

---

## Component Library Architecture

The shared component architecture is structured around layered Nx libraries, ranging from low-level style primitives (buttons, labels, inputs) to complex editing suites (PromptBoxes, 3D viewers, and media galleries).

```mermaid
graph TD
  UIButton["ui-button"] --> ButtonFile["frontend/libs/components/button/src/lib/button.tsx"]
  UITooltip["ui-tooltip"] --> TooltipFile["frontend/libs/components/tooltip/src/lib/tooltip.tsx"]
  UIPopover["ui-popover"] --> PopoverFile["frontend/libs/components/popover/src/lib/popover.tsx"]
  UIPromptBox["ui-promptbox"] --> MentionFile["frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx"]
  UIPromptBox --> DeckFile["frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx"]
  UIModelSelector["ui-model-selector"] --> SelectorFile["frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx"]

  sub0["Natural Language: Primitives"] -.-> UIButton
  sub1["Natural Language: Tooltips"] -.-> UITooltip
  sub2["Natural Language: Popovers"] -.-> UIPopover
  sub3["Natural Language: Mention Engine"] -.-> UIPromptBox
  sub4["Natural Language: Model Picker"] -.-> UIModelSelector
```

Sources: [frontend/libs/components/button/src/lib/button.tsx:1-163](), [frontend/libs/components/tooltip/src/lib/tooltip.tsx:1-40](), [frontend/libs/components/popover/src/lib/popover.tsx:1-27](), [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:1-35](), [frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx:1-25]()

---

## Core Primitives: Buttons, Popovers & Tooltips

The foundational layer provides base components configured for dark-themed creative web apps.
- **Buttons (`@storyteller/ui-button`)**: Supports variants (`primary`, `secondary`, `action`, `destructive`, `ghost`), loading spinners, icon placement (`iconFlip`), and custom link wrapping (`as="link"`) [frontend/libs/components/button/src/lib/button.tsx:15-39]().
- **Tooltips (`@storyteller/ui-tooltip`)**: Provides positioning (`top`, `bottom`, `left`, `right`), interactive hover targets, and body-portal rendering for complex stacking contexts [frontend/libs/components/tooltip/src/lib/tooltip.tsx:6-39]().
- **Popovers (`@storyteller/ui-popover`)**: Integrates Headless UI popover primitives with custom dropdown menus, provider selector submenus, and portal tooltips (`PortalTooltip`, `InfoHint`) [frontend/libs/components/popover/src/lib/popover.tsx:10-55]().

Sources: [frontend/libs/components/button/src/lib/button.tsx:1-163](), [frontend/libs/components/tooltip/src/lib/tooltip.tsx:1-56](), [frontend/libs/components/popover/src/lib/popover.tsx:1-160]()

---

## Overview of Child Component Suites

To keep this overview concise, detailed documentation for composite component families has been partitioned into dedicated child pages:

### 1. PromptBox Suite
Covered in detail under [PromptBox Suite](#7.2.1), this includes `PromptBox2D`/`3D`/`Image`/`Video`/`Edit`/`Audio`, mention chip textareas (`MentionTextarea.tsx`), reference decks (`ReferenceDeck.tsx`), and character management modals (`CharactersModal.tsx`).
- Sources: [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:1-58](), [frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx:1-67](), [frontend/libs/components/promptbox/src/lib/CharactersModal.tsx:1-30]()

### 2. Gallery, Lightbox & Modal System
Covered in detail under [Gallery, Lightbox & Modal System](#7.2.2), this encompasses base modal dialogs, `GalleryModal` with caching and virtualization, drag-and-drop ordering (`galleryDnd`), and media viewing via `LightboxModal`.

### 3. Model List & Model Selector
Covered in detail under [Model List & Model Selector](#7.2.3), detailing the `Model` class hierarchy (`ImageModel`, `VideoModel`, `Object3DModel`), model catalogs, metadata mapping, creator icons, and `ClassyModelSelector` [frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx:25-53]().
- Sources: [frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx:1-53]()

### 4. 3D Editors: PageScene, PageDraw & Viewer3D
Covered in detail under [3D Editors: PageScene, PageDraw & Viewer3D](#7.2.4), this covers the 3D scene engine, timeline animation editor, `PageDraw` paint tools, and `Viewer3D` asset inspector components.

---

## Modal and Viewer Hierarchy

```mermaid
graph LR
  ModalPrimitive["Modal Primitive (ui-modal)"] --> GalleryMod["GalleryModal (ui-gallery-modal)"]
  ModalPrimitive --> LightboxMod["LightboxModal (lightbox-modal)"]
  ModalPrimitive --> CharMod["CharactersModal (ui-promptbox)"]
  Viewer3D["Viewer3D (viewer-3d)"] --> LightboxMod

  sub0["Natural Language: Gallery Container"] -.-> GalleryMod
  sub1["Natural Language: Lightbox Viewer"] -.-> LightboxMod
  sub2["Natural Language: Character Dialog"] -.-> CharMod
  sub3["Natural Language: 3D Asset Inspector"] -.-> Viewer3D
```

Sources: [frontend/libs/components/promptbox/src/lib/CharactersModal.tsx:158-163](), [frontend/libs/components/lightbox-modal/tsconfig.json:1-50]()

---

## Summary Table of Shared Libraries

| Library Package | Workspace Path | Primary Responsibilities |
| :--- | :--- | :--- |
| `@storyteller/ui-button` | `frontend/libs/components/button` | Styled buttons, loading states, icon buttons, link wrappers [frontend/libs/components/button/src/lib/button.tsx:1-163]() |
| `@storyteller/ui-tooltip` | `frontend/libs/components/tooltip` | Viewport-aware tooltips, portal mounting, interactive delays [frontend/libs/components/tooltip/src/lib/tooltip.tsx:1-56]() |
| `@storyteller/ui-popover` | `frontend/libs/components/popover` | Headless UI popover wrappers, dropdown lists, info hints [frontend/libs/components/popover/src/lib/popover.tsx:1-160]() |
| `@storyteller/ui-promptbox`| `frontend/libs/components/promptbox` | Rich prompt textareas, mention chips, reference decks [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:1-58]() |
| `@storyteller/ui-model-selector` | `frontend/libs/components/model-selector` | Model catalog dropdowns, provider selection submenus [frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx:25-53]() |

Sources: [frontend/libs/components/button/src/lib/button.tsx:1-163](), [frontend/libs/components/tooltip/src/lib/tooltip.tsx:1-56](), [frontend/libs/components/popover/src/lib/popover.tsx:1-160](), [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:1-58](), [frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx:25-53]()

---

# Page: PromptBox Suite

# PromptBox Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/apps/artcraft-webapp/src/components/prompt-box/CharactersModal.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/CharactersModal.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/ImagePromptRow.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/ImagePromptRow.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/index.ts](frontend/apps/artcraft-webapp/src/components/prompt-box/index.ts)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/MobilePromptForm.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/MobilePromptForm.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/SettingsDrawer.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/SettingsDrawer.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/types.ts](frontend/apps/artcraft-webapp/src/components/prompt-box/types.ts)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/upload-media.ts](frontend/apps/artcraft-webapp/src/components/prompt-box/upload-media.ts)
- [frontend/apps/artcraft-webapp/src/components/ui/sheet.tsx](frontend/apps/artcraft-webapp/src/components/ui/sheet.tsx)
- [frontend/apps/artcraft-webapp/src/components/ui/sidebar.tsx](frontend/apps/artcraft-webapp/src/components/ui/sidebar.tsx)
- [frontend/libs/api/src/lib/CharactersApi.ts](frontend/libs/api/src/lib/CharactersApi.ts)
- [frontend/libs/api/src/lib/models/Character.ts](frontend/libs/api/src/lib/models/Character.ts)
- [frontend/libs/components/button/src/lib/ToggleButton.tsx](frontend/libs/components/button/src/lib/ToggleButton.tsx)
- [frontend/libs/components/button/src/lib/button.tsx](frontend/libs/components/button/src/lib/button.tsx)
- [frontend/libs/components/input/src/lib/input.tsx](frontend/libs/components/input/src/lib/input.tsx)
- [frontend/libs/components/label/src/lib/label.tsx](frontend/libs/components/label/src/lib/label.tsx)
- [frontend/libs/components/model-selector/src/index.ts](frontend/libs/components/model-selector/src/index.ts)
- [frontend/libs/components/model-selector/src/lib/classy-model-selector-store.ts](frontend/libs/components/model-selector/src/lib/classy-model-selector-store.ts)
- [frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx](frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx)
- [frontend/libs/components/model-selector/src/lib/defaultModelForPage.ts](frontend/libs/components/model-selector/src/lib/defaultModelForPage.ts)
- [frontend/libs/components/model-selector/src/lib/model-pages.ts](frontend/libs/components/model-selector/src/lib/model-pages.ts)
- [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx](frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx)
- [frontend/libs/components/popover/src/lib/popover.tsx](frontend/libs/components/popover/src/lib/popover.tsx)
- [frontend/libs/components/promptbox/src/lib/CharactersModal.tsx](frontend/libs/components/promptbox/src/lib/CharactersModal.tsx)
- [frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx](frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx)
- [frontend/libs/components/promptbox/src/lib/MentionChipMenu.tsx](frontend/libs/components/promptbox/src/lib/MentionChipMenu.tsx)
- [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx](frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx](frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx](frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/DeckCard.tsx](frontend/libs/components/promptbox/src/lib/deck/DeckCard.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/KeyframeCards.tsx](frontend/libs/components/promptbox/src/lib/deck/KeyframeCards.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx](frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/deckTypes.ts](frontend/libs/components/promptbox/src/lib/deck/deckTypes.ts)
- [frontend/libs/components/promptbox/src/lib/promptStore.ts](frontend/libs/components/promptbox/src/lib/promptStore.ts)
- [frontend/libs/components/select/src/lib/select.tsx](frontend/libs/components/select/src/lib/select.tsx)
- [frontend/libs/components/tooltip/src/lib/tooltip.tsx](frontend/libs/components/tooltip/src/lib/tooltip.tsx)
- [frontend/libs/model-list/src/index.ts](frontend/libs/model-list/src/index.ts)
- [frontend/libs/model-list/src/lib/classes/ImageModel.ts](frontend/libs/model-list/src/lib/classes/ImageModel.ts)
- [frontend/libs/model-list/src/lib/classes/Model.ts](frontend/libs/model-list/src/lib/classes/Model.ts)
- [frontend/libs/model-list/src/lib/classes/Object3DModel.ts](frontend/libs/model-list/src/lib/classes/Object3DModel.ts)
- [frontend/libs/model-list/src/lib/classes/VideoModel.ts](frontend/libs/model-list/src/lib/classes/VideoModel.ts)
- [frontend/libs/model-list/src/lib/legacy/ModelConfig.ts](frontend/libs/model-list/src/lib/legacy/ModelConfig.ts)
- [frontend/libs/model-list/src/lib/lists/AllModels.ts](frontend/libs/model-list/src/lib/lists/AllModels.ts)
- [frontend/libs/model-list/src/lib/lists/ImageModels.ts](frontend/libs/model-list/src/lib/lists/ImageModels.ts)
- [frontend/libs/model-list/src/lib/lists/Object3DModels.ts](frontend/libs/model-list/src/lib/lists/Object3DModels.ts)
- [frontend/libs/model-list/src/lib/lists/VideoModels.ts](frontend/libs/model-list/src/lib/lists/VideoModels.ts)
- [frontend/libs/tauri-api/src/lib/enqueue/EnqueueImageToVideo.ts](frontend/libs/tauri-api/src/lib/enqueue/EnqueueImageToVideo.ts)
- [frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts](frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts)
- [frontend/libs/tauri-api/src/lib/sora/SoraImageRemix.ts](frontend/libs/tauri-api/src/lib/sora/SoraImageRemix.ts)

</details>



## Purpose and Scope

The PromptBox Suite (`frontend/libs/components/promptbox`) provides a modular, high-performance set of React components and state stores for user prompt input, reference media management, model parameter tuning, and generation execution across 2D, 3D, Image, Video, Edit, and Audio creation surfaces. This suite serves as the primary creative input interface for `artcraft-webapp` and Tauri desktop clients, integrating rich text formatting, drag-and-drop file handling, character tagging via `@`-mentions, and modal fullscreen editing.

Sources: `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:1-55`()

---

## State Management: Prompt Stores

Prompt configuration state across modalities is decoupled from UI rendering components using Zustand stores defined in `frontend/libs/components/promptbox/src/lib/promptStore.ts`. Separate store contracts maintain isolated states for different media workflows:

- **`usePrompt2DStore` / `usePromptStore`**: Manages `prompt`, `aspectRatio` (`"wide" | "tall" | "square"`), `resolution` (`"1k" | "2k" | "4k"`), `useSystemPrompt`, `referenceImages`, and `generationCount` [frontend/libs/components/promptbox/src/lib/promptStore.ts:37-67]().
- **`usePrompt3DStore`**: Extends text prompt state with `promptHistory` (capped at 20 entries, newest-first, de-duplicated) [frontend/libs/components/promptbox/src/lib/promptStore.ts:73-107]().
- **`usePromptImageStore`**: Adds modern typed descriptors like `commonAspectRatio`, `commonResolution`, and `commonQuality` alongside legacy fields [frontend/libs/components/promptbox/src/lib/promptStore.ts:110-151]().
- **`usePromptVideoStore`**: Manages complex video generation inputs including `referenceVideos`, `referenceAudios`, `endFrameImage`, `generateWithSound`, `duration`, `bitrate`, and `inputMode` (`"keyframe" | "reference"`) [frontend/libs/components/promptbox/src/lib/promptStore.ts:156-196]().

```mermaid
graph TD
    A["User Input Action"] --> B["usePromptVideoStore"]
    A --> C["usePromptImageStore"]
    A --> D["usePrompt3DStore"]
    A --> E["usePrompt2DStore"]
    B --> F["PromptBoxVideo Component"]
    C --> G["PromptBoxImage Component"]
    D --> H["PromptBox3D Component"]
    E --> I["PromptBox2D Component"]
```
Sources: `frontend/libs/components/promptbox/src/lib/promptStore.ts:1-196`()

---

## Modality-Specific Prompt Boxes

The suite provides specialized input boxes tailored to each target generation domain:

### PromptBox2D & PromptBoxImage
Designed for text-to-image and image-to-image pipelines. They integrate aspect ratio selection (`wide`, `tall`, `square`), resolution scaling (`1K`, `2K`, `4K`), generation count configuration via `GenerationCountPicker`, and an embedded `ImagePromptRow` for reference image management [frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx:30-72](), [frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx:40-65]().

### PromptBoxVideo
Handles complex video generation models (e.g., Kling, Grok Video, Sora). It supports resolution selectors (`720p`, `480p`), aspect ratio configurations, sound generation toggles (`generateWithSound`), video duration sliders, and multi-modal reference decks [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:85-117](). The available resolutions and aspect ratios are dynamically determined by the `selectedModel`'s `sizeOptions` [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:19-20](), [frontend/libs/model-list/src/lib/lists/VideoModels.ts:22-37]().

### PromptBox3D
Integrates 3D scene controls, camera list management, focal length dragging states, grid visibility, and dual build modes (`manual` vs `prompted`) [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:46-103]().

### PromptBoxEdit & PromptBoxAudio
`PromptBoxEdit` manages inpainting, masked editing, undo/redo hooks (`onUndo`, `onRedo`), and drawing tools [frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx:24-51](). `PromptBoxAudio` handles audio prompt generation constraints.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_IMG["Text-to-Image Prompt"]
        NL_VID["Video Duration & Audio"]
        NL_3D["Scene Camera & Prompt"]
    end
    subgraph "CodeEntitySpace"
        CB_IMG["PromptBoxImage.tsx"]
        CB_VID["PromptBoxVideo.tsx"]
        CB_3D["PromptBox3D.tsx"]
        STORE_IMG["usePromptImageStore"]
        STORE_VID["usePromptVideoStore"]
        STORE_3D["usePrompt3DStore"]
    end
    NL_IMG --> CB_IMG
    NL_VID --> CB_VID
    NL_3D --> CB_3D
    CB_IMG --> STORE_IMG
    CB_VID --> STORE_VID
    CB_3D --> STORE_3D
```
Sources: `frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx:30-72`(), `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:85-117`(), `frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:46-103`(), `frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx:24-51`(), `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:19-20`(), `frontend/libs/model-list/src/lib/lists/VideoModels.ts:22-37`()

---

## MentionTextarea & Chip System

`MentionTextarea` (`MentionTextarea.tsx`) is a rich text contenteditable wrapper that enables inline `@`-mentions for characters, images, videos, and audio assets [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:30-58](). It supports dynamic character loading via `CharactersApi` [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:175-176]() and manages mention selections to identify specific character tokens [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:160-164]().

- **Atomic Chips**: Mentions render as inline atomic elements (`CHIP_CLASS`) containing a small thumbnail image and name span [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:85-89](). The `rendersAsChip` function determines if a `MentionItem` should be rendered as a visual chip (e.g., characters, images) or plain text (e.g., video, audio) [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:143-145]().
- **Serialization**: Because standard `innerText` fails to serialize chips properly (omitting the `@` prefix), `serializeEditor()` walks the DOM tree to construct the accurate plain-text prompt string [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:163-180]().
- **Normalization**: `normalizeHTML()` round-trips generated markup through a hidden container to prevent serialization drift [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:117-125]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_MENTION["User types @CharacterName"]
    end
    subgraph "CodeEntitySpace"
        TA["MentionTextarea.tsx"]
        CHIP["MentionChipMenu.tsx"]
        SER["serializeEditor()"]
        STORE["usePromptVideoStore"]
        API["CharactersApi"]
    end
    NL_MENTION --> TA
    TA --> CHIP
    TA --> SER
    SER --> STORE
    TA -- "Loads characters" --> API
```
Sources: `frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:1-191`(), `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:160-164`(), `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:175-176`(), `frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:143-145`()

---

## Reference Decks, Keyframe Cards & Drop Zones

The suite manages multi-media reference inputs through specialized sub-components:

- **`ReferenceDeck` & `KeyframeCards`**: Render horizontal sorting strips for reference images, videos, and audio items using `@dnd-kit` sensors and sorting strategies [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:31-33](), [frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx:29-44](). `ReferenceDeck` is a generic component that displays `DeckItem`s, which can be images, videos, or audio, and provides actions for adding new items [frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx](), [frontend/libs/components/promptbox/src/lib/deck/deckTypes.ts](). `KeyframeCards` is specifically used in `PromptBoxVideo` for managing keyframe images [frontend/libs/components/promptbox/src/lib/deck/KeyframeCards.tsx]().
- **`useDeckMedia`**: Hook providing upload queue states, gallery integration, and slot limit checks. It processes image, video, and audio files for display and upload [frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.ts]().
- **`usePromptBoxDrop` & `PromptBoxDropOverlay`**: Handle global drag-and-drop file ingestion, verifying file mime types against supported modalities (images, videos, audio) before pushing to the deck [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:34-38](). The `PromptBoxDropOverlay` provides visual feedback during drag operations [frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx:159-166]().

Sources: `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:31-38`(), `frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx:29-44`(), `frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx`(), `frontend/libs/components/promptbox/src/lib/deck/deckTypes.ts`(), `frontend/libs/components/promptbox/src/lib/deck/KeyframeCards.tsx`(), `frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.ts`(), `frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx:159-166`()

---

## Fullscreen Mode & Modals

To support deep prompt authoring, prompt boxes integrate with `PromptFullscreenModal` and the `useFullscreenPrompt` hook [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:50-53](). When expanded, the prompt editor transitions into a modal overlay, locking background interaction while preserving store state and enabling large multiline text manipulation. The `PromptFullscreenButton` component triggers this mode [frontend/libs/components/promptbox/src/lib/PromptFullscreenButton.tsx]().

Sources: `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:50-53`(), `frontend/libs/components/promptbox/src/lib/PromptFullscreenButton.tsx`()

---

# Page: Gallery, Lightbox & Modal System

# Gallery, Lightbox & Modal System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/apps/artcraft-webapp/src/pages/pagescene/demo-output-overlay.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/demo-output-overlay.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/other-scenes-overlay.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/other-scenes-overlay.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/splash/example-scenes.ts](frontend/apps/artcraft-webapp/src/pages/pagescene/splash/example-scenes.ts)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/splash/useSceneSplashActions.ts](frontend/apps/artcraft-webapp/src/pages/pagescene/splash/useSceneSplashActions.ts)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/use-prompt-prefill-from-output.ts](frontend/apps/artcraft-webapp/src/pages/pagescene/use-prompt-prefill-from-output.ts)
- [frontend/apps/artcraft-webapp/tailwind.config.js](frontend/apps/artcraft-webapp/tailwind.config.js)
- [frontend/apps/artcraft-webapp/vite.config.ts](frontend/apps/artcraft-webapp/vite.config.ts)
- [frontend/libs/api/src/lib/GalleryModalApi.ts](frontend/libs/api/src/lib/GalleryModalApi.ts)
- [frontend/libs/common/src/lib/utils/thumbnail-utils.ts](frontend/libs/common/src/lib/utils/thumbnail-utils.ts)
- [frontend/libs/components/button-dropdown/src/lib/button-dropdown.tsx](frontend/libs/components/button-dropdown/src/lib/button-dropdown.tsx)
- [frontend/libs/components/gallery-modal/src/index.ts](frontend/libs/components/gallery-modal/src/index.ts)
- [frontend/libs/components/gallery-modal/src/lib/GalleryDragComponent.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryDragComponent.tsx)
- [frontend/libs/components/gallery-modal/src/lib/GalleryDraggableItem.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryDraggableItem.tsx)
- [frontend/libs/components/gallery-modal/src/lib/GalleryItemMenuItems.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryItemMenuItems.tsx)
- [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx](frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx)
- [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts](frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts)
- [frontend/libs/components/gallery-modal/src/lib/galleryModalSignals.ts](frontend/libs/components/gallery-modal/src/lib/galleryModalSignals.ts)
- [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx](frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx)
- [frontend/libs/components/modal/src/lib/modal.module.css](frontend/libs/components/modal/src/lib/modal.module.css)
- [frontend/libs/components/modal/src/lib/modal.tsx](frontend/libs/components/modal/src/lib/modal.tsx)
- [frontend/libs/components/pagescene/src/lib/Stage3D.tsx](frontend/libs/components/pagescene/src/lib/Stage3D.tsx)
- [frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx](frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/AspectRatioMenu/AspectRatioMenu.tsx](frontend/libs/components/pagescene/src/lib/comps/AspectRatioMenu/AspectRatioMenu.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/CameraStatusPill/CameraStatusPill.tsx](frontend/libs/components/pagescene/src/lib/comps/CameraStatusPill/CameraStatusPill.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/CompletionModal/CompletionModal.tsx](frontend/libs/components/pagescene/src/lib/comps/CompletionModal/CompletionModal.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Controls3D/Controls3D.tsx](frontend/libs/components/pagescene/src/lib/comps/Controls3D/Controls3D.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/ControlsTopButtons.tsx](frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/ControlsTopButtons.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/ExitCameraView/ExitCameraView.tsx](frontend/libs/components/pagescene/src/lib/comps/ExitCameraView/ExitCameraView.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/RecordControls/RecordControls.tsx](frontend/libs/components/pagescene/src/lib/comps/RecordControls/RecordControls.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/SceneModePill/SceneModePill.tsx](frontend/libs/components/pagescene/src/lib/comps/SceneModePill/SceneModePill.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineTrackRow.tsx](frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineTrackRow.tsx)

</details>



This leaf page documents the technical implementation of the core frontend UI modal and asset management primitives within the `artcraft-services` monorepo: the `@storyteller/ui-modal` primitive layer, `@storyteller/ui-gallery-modal` (featuring client-side caching, bidirectionally virtualized date groups, and folder/marquee organization), `galleryDnd` (cross-component drag-and-drop), and `@storyteller/ui-lightbox-modal` (media viewing, Embla carousels, audio playback, 3D asset inspection, and metadata tagging).

---

## 1. Modal Primitive, Registry & ESC Stacking

The base modal primitive is built on top of `@radix-ui/react-dialog` [frontend/libs/components/modal/src/lib/modal.tsx:2]() combined with `react-spring` [frontend/libs/components/modal/src/lib/modal.tsx:10]() for mount/unmount animations. To handle multi-modal stacks, nested dialogs, and robust keyboard navigation, it implements a global module-level registry and escape-key dispatcher [frontend/libs/components/modal/src/lib/modal.tsx:33-120]().

### Registry and Z-Index Stack
Each mounted modal registers itself into a global `modalRegistry` array containing its unique identifier, computed z-index, closure callback, and escape-handling preference [frontend/libs/components/modal/src/lib/modal.tsx:33-40](). 

```mermaid
graph TD
    User["User Presses Escape"] --> GlobalListener["Window Keydown Listener"]
    GlobalListener --> CheckSafe["Check OUTSIDE_SAFE_SELECTOR"]
    CheckSafe -- "Found Active Dropdown" --> Ignore["Ignore Modal Dismiss"]
    CheckSafe -- "Clear" --> TopModal["getTopEscapableModal()"]
    TopModal --> DispatchClose["Invoke top.onClose()"]

    subgraph "Code Entities"
    GlobalListener -.->|Dispatches| ModalFile["frontend/libs/components/modal/src/lib/modal.tsx:108"]
    TopModal -.->|Filters by zIndex| Registry["modalRegistry (modal.tsx:40)"]
    DispatchClose -.->|Executes| CloseCallback["ModalRegistryEntry.onClose()"]
    end
```
Sources: [frontend/libs/components/modal/src/lib/modal.tsx:33-120]()

### Stranded Body Lock Recovery
Because `react-spring` owns the leave animation rather than Radix's internal presence manager, rapid closing and opening sequences can occasionally interrupt the leave spring mid-flight, leaving behind an invisible `pointer-events: none` property on the `<body>` element [frontend/libs/components/modal/src/lib/modal.tsx:43-55](). 

The `releaseStrandedBodyLock` function enforces safety by deferring a verification check past the leave animation settling time (`LEAVE_ANIMATION_SETTLE_MS`), ensuring that if no registered modals or active Radix dialogs remain on screen, the body pointer events lock is forcibly cleaned up [frontend/libs/components/modal/src/lib/modal.tsx:59-81]().

Sources: [frontend/libs/components/modal/src/lib/modal.tsx:18-120]()

---

## 2. GalleryModal Caching & Virtualization

`GalleryModal` manages media browsing, filtering by media class, and asset organization [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:1-106]().

### Module-Level Gallery Cache
To ensure instant content rendering across modal open/close transitions, items are persisted in a module-level `Map` structure (`galleryCacheMap`) [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:97-108](). 

```typescript
interface GalleryCacheEntry {
  items: GalleryItem[];
  pageIndex: number;
  hasMore: boolean;
  timestamp: number;
  cursor?: string; // Keyset cursor for mesh/splat tabs
}
```
* `clearGalleryCache()` is invoked upon user logout to prevent leaking stale session assets into subsequent user sessions [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:111-114]().

### Bidirectional Virtualized Date Groups (`LazyDateGroup`)
To handle large asset collections smoothly, items are bucketed into date groups wrapped by `LazyDateGroup` [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:167-184](). 
* **Intersection Observer**: Monitors items entering or leaving an 800px root margin buffer relative to the scroll container [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:208-214]().
* **Placeholder Sizing**: Retains the last measured height reference (`measuredHeightRef`) to keep the vertical scrollbar stable during mount and unmount cycles [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:194-202]().

```mermaid
graph TD
    ScrollContainer["Scroll Container Viewport"] --> Observer["IntersectionObserver (800px margin)"]
    Observer --> StateCheck{Is Near Viewport?}
    StateCheck -- "Yes" --> MountGroup["Render Actual Grid Content"]
    StateCheck -- "No" --> UnmountGroup["Render Height-Preserving Placeholder"]
    MountGroup --> Measure["Measure Height via measuredHeightRef"]
    Measure --> UnmountGroup

    subgraph "Code Entities"
    Observer -.->|Defined in| LazyFile["frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:208"]
    MountGroup -.->|Component| GroupComp["LazyDateGroup (gallery-modal.tsx:184)"]
    end
```
Sources: [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:97-215]()

---

## 3. Drag-and-Drop System (`galleryDnd`)

The `galleryDnd` utility manages dragging items out of the gallery modal and dropping them onto canvas surfaces or folders [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:9-33]().

### Drag Lifecycle & Transparency
1. **Pointer Down**: Initiated via `onPointerDown()` requiring a left-click (`event.button === 0`) [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:118-123]().
2. **Threshold Check**: Dragging activates once the cursor moves past `dragThreshold = 5` pixels [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:35](). A floating count preview chip is created via `createDragPreview()` [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:40-67]().
3. **Modal Transparency**: As the pointer moves outside the bounding rectangle of the modal (`isOutsideModal()`), the modal becomes pointer-transparent (`galleryModalDraggingUnder.value = true`), allowing drops to pass through to underlying elements like full-screen 3D editors [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:143-209](). The `galleryDragHidesImmediately` signal [frontend/libs/components/gallery-modal/src/lib/galleryModalSignals.ts:18]() can be set by host pages (e.g., `/edit-3d` [frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx:130-135]()) to hide the gallery immediately upon drag start, optimizing for canvas drops.
4. **Folder Drop Events**: `galleryDnd` dispatches a custom `FOLDER_DROP_EVENT` when an item is dropped onto a folder chip [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:320-321](). The target folder is identified geometrically using `folderIdAt()` [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:161-177]().
5. **Drop Feedback**: Successful drops trigger an expanding brand-colored ring animation (`spawnDropRipple()`) [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:86-114]().

Sources: [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:1-209](), [frontend/libs/components/gallery-modal/src/lib/galleryModalSignals.ts:1-28](), [frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx:130-135]()

---

## 4. LightboxModal Media Viewer

The `LightboxModal` component provides full-screen inspection of images, videos, audio streams, and 3D assets [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:48-127]().

```mermaid
graph TD
    Lightbox["LightboxModal (lightbox-modal.tsx:99)"] --> MediaCheck{Determine mediaClass}
    MediaCheck -- "image" --> ImgView["Standard Responsive Image View"]
    MediaCheck -- "video" --> VidView["HTML5 Video / Animated Preview"]
    MediaCheck -- "audio" --> AudioView["WaveformAudioPlayer & HTMLAudioElement"]
    MediaCheck -- "dimensional/mesh/splat" --> Viewer3D["Viewer3D Engine Instance"]
    
    Lightbox --> MetaPanel["Prompt Metadata & TagsSection"]

    subgraph "Code Entities"
    Viewer3D -.->|Imported from| ViewerPkg["@storyteller/ui-viewer-3d (lightbox-modal.tsx:9)"]
    AudioView -.->|Imported from| AudioPkg["@storyteller/ui-audio-player (lightbox-modal.tsx:10)"]
    MetaPanel -.->|Imported from| TagPkg["TagsSection (lightbox-modal.tsx:46)"]
    end
```
Sources: [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:1-189]()

### Key Subsystems
* **Audio Playback**: Managed via an internal `Audio` element ref and toggled using `handleAudioToggle()`, supporting independent volume configuration [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:158-187]().
* **3D Asset Inspection**: Leverages `Viewer3D` for rendering `.glb`, `.gltf`, `.fbx`, `.spz`, `.obj`, and `.ply` assets [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:9](), determined via extension checks (`is3DModelUrl`) [frontend/libs/common/src/lib/utils/thumbnail-utils.ts:183-193]().
* **Tagging & Autocomplete**: Incorporates `TagsSection` [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:46]() for managing media tags.

Sources: [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:1-189](), [frontend/libs/common/src/lib/utils/thumbnail-utils.ts:1-193]()

---

# Page: Model List & Model Selector

# Model List & Model Selector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_clients/artcraft/artcraft_client/src/datatypes/common_enums/generation/api_client_generation_provider.rs](crates/api_clients/artcraft/artcraft_client/src/datatypes/common_enums/generation/api_client_generation_provider.rs)
- [crates/schema/public/enums/src/common/generation_provider.rs](crates/schema/public/enums/src/common/generation_provider.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/common_utils/try_parse_generation_provider.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/common_utils/try_parse_generation_provider.rs)
- [frontend/apps/artcraft-webapp/public/images/services/minimax.svg](frontend/apps/artcraft-webapp/public/images/services/minimax.svg)
- [frontend/libs/api-enums/src/lib/common/generation_provider.ts](frontend/libs/api-enums/src/lib/common/generation_provider.ts)
- [frontend/libs/common/src/lib/enums/GenerationProvider.ts](frontend/libs/common/src/lib/enums/GenerationProvider.ts)
- [frontend/libs/components/model-selector/src/index.ts](frontend/libs/components/model-selector/src/index.ts)
- [frontend/libs/components/model-selector/src/lib/classy-model-selector-store.ts](frontend/libs/components/model-selector/src/lib/classy-model-selector-store.ts)
- [frontend/libs/components/model-selector/src/lib/defaultModelForPage.ts](frontend/libs/components/model-selector/src/lib/defaultModelForPage.ts)
- [frontend/libs/components/model-selector/src/lib/model-pages.ts](frontend/libs/components/model-selector/src/lib/model-pages.ts)
- [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx](frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx)
- [frontend/libs/components/model-selector/src/lib/provider-icons.tsx](frontend/libs/components/model-selector/src/lib/provider-icons.tsx)
- [frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx](frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx](frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx](frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx)
- [frontend/libs/components/promptbox/src/lib/promptStore.ts](frontend/libs/components/promptbox/src/lib/promptStore.ts)
- [frontend/libs/model-list/src/index.ts](frontend/libs/model-list/src/index.ts)
- [frontend/libs/model-list/src/lib/classes/ImageModel.ts](frontend/libs/model-list/src/lib/classes/ImageModel.ts)
- [frontend/libs/model-list/src/lib/classes/Model.ts](frontend/libs/model-list/src/lib/classes/Model.ts)
- [frontend/libs/model-list/src/lib/classes/Object3DModel.ts](frontend/libs/model-list/src/lib/classes/Object3DModel.ts)
- [frontend/libs/model-list/src/lib/classes/VideoModel.ts](frontend/libs/model-list/src/lib/classes/VideoModel.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelCreator.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelCreator.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIconForId.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIconForId.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIcons.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIcons.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelDescriptions.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelDescriptions.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelFamilies.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelFamilies.ts)
- [frontend/libs/model-list/src/lib/legacy/ModelConfig.ts](frontend/libs/model-list/src/lib/legacy/ModelConfig.ts)
- [frontend/libs/model-list/src/lib/lists/AllModels.ts](frontend/libs/model-list/src/lib/lists/AllModels.ts)
- [frontend/libs/model-list/src/lib/lists/AllModelsById.ts](frontend/libs/model-list/src/lib/lists/AllModelsById.ts)
- [frontend/libs/model-list/src/lib/lists/ImageModels.ts](frontend/libs/model-list/src/lib/lists/ImageModels.ts)
- [frontend/libs/model-list/src/lib/lists/Object3DModels.ts](frontend/libs/model-list/src/lib/lists/Object3DModels.ts)
- [frontend/libs/model-list/src/lib/lists/VideoModels.ts](frontend/libs/model-list/src/lib/lists/VideoModels.ts)
- [frontend/libs/omni-gen/src/index.ts](frontend/libs/omni-gen/src/index.ts)
- [frontend/libs/omni-gen/src/lib/omni-gen-hooks.ts](frontend/libs/omni-gen/src/lib/omni-gen-hooks.ts)
- [frontend/libs/tauri-api/src/lib/enqueue/EnqueueImageToVideo.ts](frontend/libs/tauri-api/src/lib/enqueue/EnqueueImageToVideo.ts)
- [frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts](frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts)
- [frontend/libs/tauri-api/src/lib/sora/SoraImageRemix.ts](frontend/libs/tauri-api/src/lib/sora/SoraImageRemix.ts)

</details>



The `model-list` and `model-selector` libraries (`frontend/libs/model-list` and `frontend/libs/components/model-selector`) provide the client-side class hierarchy, catalogs, capability metadata, creator icons, and page-specific selection hooks that power generation workflows across the frontend monorepo [frontend/libs/model-list/src/index.ts:1-29](), [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:1-155](). 

---

## 1. Model Class Hierarchy

To overcome Vite minification and class-name mangling issues in production bundles, models rely on a base `Model` class paired with typed subclasses (`ImageModel`, `VideoModel`, `Object3DModel`, `SplatModel`) that carry a explicit string discriminant property (`kind`) [frontend/libs/model-list/src/lib/classes/ImageModel.ts:10-15]().

```mermaid
graph TD
    Model["Model (Base Class)"] --> ImageModel["ImageModel (kind: image_model)"]
    Model --> VideoModel["VideoModel (kind: video_model)"]
    Model --> Object3DModel["Object3DModel (kind: object_3d_model)"]
    Model --> SplatModel["SplatModel (kind: splat_model)"]

    ImageModel --> ImageCatalog["IMAGE_MODELS (ImageModels.ts)"]
    VideoModel --> VideoCatalog["VIDEO_MODELS (VideoModels.ts)"]
    Object3DModel --> Object3DCatalog["OBJECT_3D_MODELS (Object3DModels.ts)"]
    SplatModel --> SplatCatalog["SPLAT_MODELS (SplatModels.ts)"]

    style Model fill:#fff,stroke:#333,stroke-width:2px
    style ImageModel fill:#fff,stroke:#333,stroke-width:2px
    style VideoModel fill:#fff,stroke:#333,stroke-width:2px
    style Object3DModel fill:#fff,stroke:#333,stroke-width:2px
    style SplatModel fill:#fff,stroke:#333,stroke-width:2px
```

*   **`Model`**: The root abstract class that holds shared identity properties: `id`, `tauriId`, `fullName`, `selectorName`, `selectorDescription`, `selectorBadges`, `category`, `creator`, `providers`, `progressBarTime`, and `maxPromptLength`.
*   **`ImageModel`**: Extends `Model` with image generation and editing attributes: `maxGenerationCount`, `defaultGenerationCount`, `canEditImages`, `usesInpaintingMask`, `canUseImagePrompt`, `maxImagePromptCount`, `canTextToImage`, `canEditAngles`, `canChangeResolution`, `canChangeAspectRatio`, and aspect ratio/resolution option lists [frontend/libs/model-list/src/lib/classes/ImageModel.ts:10-63]().
*   **`VideoModel`**: Extends `Model` with video generation metadata: `startFrame`, `endFrame`, `requiresImage`, `textToVideoSupported`, `generateWithSound`, `durationOptions`, `resolutionOptions`, and `sizeOptions` [frontend/libs/model-list/src/lib/classes/VideoModel.ts:1-146]().
*   **`Object3DModel` & `SplatModel`**: Manage 3D assets and Gaussian splatting generation configurations.

Sources:
- `frontend/libs/model-list/src/lib/classes/ImageModel.ts:10-63`
- `frontend/libs/model-list/src/lib/classes/VideoModel.ts:1-229`
- `frontend/libs/model-list/src/index.ts:1-30`

---

## 2. Model Catalogs & Metadata Mapping

Concrete model instances are statically declared in feature-specific listing modules and aggregated into central registries [frontend/libs/model-list/src/lib/lists/ImageModels.ts:11-37](), [frontend/libs/model-list/src/lib/lists/VideoModels.ts:6-39]().

```mermaid
graph TD
    TextPrompt["Text-to-Image UI Input"] --> ImageModelClass["ImageModel Class Instance"]
    VideoPrompt["Video Generation UI Input"] --> VideoModelClass["VideoModel Class Instance"]
    
    ImageModelClass --> ImageList["IMAGE_MODELS (ImageModels.ts)"]
    VideoModelClass --> VideoList["VIDEO_MODELS (VideoModels.ts)"]
    
    ImageList --> AllModelsRegistry["AllModels.ts (ALL_MODELS)"]
    VideoList --> AllModelsRegistry
    
    AllModelsRegistry --> SelectorStore["Model Selector & Pages (model-selectors-for-pages.tsx)"]

    style TextPrompt fill:#fff,stroke:#333,stroke-width:2px
    style VideoPrompt fill:#fff,stroke:#333,stroke-width:2px
    style ImageModelClass fill:#fff,stroke:#333,stroke-width:2px
    style VideoModelClass fill:#fff,stroke:#333,stroke-width:2px
    style ImageList fill:#fff,stroke:#333,stroke-width:2px
    style VideoList fill:#fff,stroke:#333,stroke-width:2px
    style AllModelsRegistry fill:#fff,stroke:#333,stroke-width:2px
    style SelectorStore fill:#fff,stroke:#333,stroke-width:2px
```

*   **`IMAGE_MODELS`**: Contains definitions for models such as Grok (`grok_image`), Midjourney (`midjourney`), Flux Pro 1.1 Ultra (`flux_pro_1_1_ultra`), and Nano Banana (`nano_banana`) [frontend/libs/model-list/src/lib/lists/ImageModels.ts:11-200]().
*   **`VIDEO_MODELS`**: Contains definitions for video generators like Grok Video (`grok_video`), Kling 1.6 Pro (`kling_1_6_pro`), and Kling 3.0 Standard (`kling_3p0_standard`) [frontend/libs/model-list/src/lib/lists/VideoModels.ts:6-193]().
*   **`ModelTag` & `ModelCreator`**: Enums used to classify model capabilities and publishers (e.g., `ModelCreator.BlackForestLabs`, `ModelTag.InstructiveEdit`) [frontend/libs/model-list/src/lib/lists/ImageModels.ts:3-4]().

Sources:
- `frontend/libs/model-list/src/lib/lists/ImageModels.ts:11-200`
- `frontend/libs/model-list/src/lib/lists/VideoModels.ts:6-193`
- `frontend/libs/model-list/src/index.ts:1-30`

---

## 3. Model Creator Icons & Branding

The UI renders publisher badges and creator logos next to model options using mapping functions [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:31-39](). 
*   **`ModelCreator`**: Enumerates underlying creators (Grok, Midjourney, BlackForestLabs, Google, Kling, etc.).
*   **`getCreatorListIcon`**: Resolves an SVG icon or React component for a given `ModelCreator` instance, falling back to generic category icons (`ImageIcon`, `FilmIcon`, `BoxIcon`) when needed [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:31-50]().

Sources:
- `frontend/libs/model-list/src/index.ts:1-30`
- `frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:31-50`

---

## 4. Model Selector Stores & Page Subsetting

Because backend omni-generation endpoints do not hold UI-specific capability flags, the frontend maintains capability filtering hooks in `model-selectors-for-pages.tsx` [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:52-61]().

### Page-Specific Builders & Hooks
*   **`buildTextToImagePageList` / `useTextToImagePageModelList`**: Filters `IMAGE_MODELS` where `canTextToImage` is true [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:63-67](), [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:127-130]().
*   **`buildCanvas2dPageList` / `useCanvas2dPageModelList`**: Selects models supporting image editing or tagged with `ModelTag.InstructiveEdit` [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:69-77](), [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:132-135]().
*   **`buildImageEditorPageList` / `useImageEditorPageModelList`**: Isolates models with `canEditImages === true` [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:87-91](), [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:142-145]().
*   **`buildImageToVideoPageList` / `useImageToVideoPageModelList`**: Filters video models, omitting specialized utilities like `switch_x` [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:99-105](), [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:152-155]().

PromptBox components (`PromptBoxVideo`, `PromptBoxImage`, `PromptBox2D`, `PromptBox3D`, `PromptBoxEdit`) accept an optional `modelSelector` React node slot to render these filtered selectors directly into the generation toolbar [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:100-116](), [frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx:53-56](), [frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx:62-65](), [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:129-130](), [frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx:70-72]().

Sources:
- `frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:1-156`
- `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:100-116`
- `frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx:53-56`
- `frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx:62-65`
- `frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:129-130`
- `frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx:70-72`

---

# Page: 3D Editors: PageScene, PageDraw & Viewer3D

# 3D Editors: PageScene, PageDraw & Viewer3D

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/apps/artcraft-webapp/src/pages/pagedraw/base-image-selector.tsx](frontend/apps/artcraft-webapp/src/pages/pagedraw/base-image-selector.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagedraw/pagedraw.tsx](frontend/apps/artcraft-webapp/src/pages/pagedraw/pagedraw.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagedraw/web-adapter.tsx](frontend/apps/artcraft-webapp/src/pages/pagedraw/web-adapter.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/web-adapter.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/web-adapter.tsx)
- [frontend/libs/api/src/lib/MediaFilesApi.ts](frontend/libs/api/src/lib/MediaFilesApi.ts)
- [frontend/libs/api/src/lib/ProjectsApi.ts](frontend/libs/api/src/lib/ProjectsApi.ts)
- [frontend/libs/api/src/lib/TagsApi.ts](frontend/libs/api/src/lib/TagsApi.ts)
- [frontend/libs/components/generation-list/src/lib/useGenerationJobs.ts](frontend/libs/components/generation-list/src/lib/useGenerationJobs.ts)
- [frontend/libs/components/pagedraw/src/index.ts](frontend/libs/components/pagedraw/src/index.ts)
- [frontend/libs/components/pagedraw/src/lib/BlankCanvasModal.tsx](frontend/libs/components/pagedraw/src/lib/BlankCanvasModal.tsx)
- [frontend/libs/components/pagedraw/src/lib/HistoryStack.tsx](frontend/libs/components/pagedraw/src/lib/HistoryStack.tsx)
- [frontend/libs/components/pagedraw/src/lib/PageDraw.tsx](frontend/libs/components/pagedraw/src/lib/PageDraw.tsx)
- [frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx](frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx)
- [frontend/libs/components/pagedraw/src/lib/adapter.ts](frontend/libs/components/pagedraw/src/lib/adapter.ts)
- [frontend/libs/components/pagedraw/src/lib/components/ui/ContextMenu.tsx](frontend/libs/components/pagedraw/src/lib/components/ui/ContextMenu.tsx)
- [frontend/libs/components/pagedraw/src/lib/components/ui/SideToolbar.tsx](frontend/libs/components/pagedraw/src/lib/components/ui/SideToolbar.tsx)
- [frontend/libs/components/pagedraw/src/lib/components/ui/SliderWithIndicator.tsx](frontend/libs/components/pagedraw/src/lib/components/ui/SliderWithIndicator.tsx)
- [frontend/libs/components/pagedraw/src/lib/components/ui/SplitPane.tsx](frontend/libs/components/pagedraw/src/lib/components/ui/SplitPane.tsx)
- [frontend/libs/components/pagedraw/src/lib/pagedraw.css](frontend/libs/components/pagedraw/src/lib/pagedraw.css)
- [frontend/libs/components/pagedraw/src/lib/stores/SceneState.ts](frontend/libs/components/pagedraw/src/lib/stores/SceneState.ts)
- [frontend/libs/components/pagedraw/src/lib/types.ts](frontend/libs/components/pagedraw/src/lib/types.ts)
- [frontend/libs/components/pagedraw/src/lib/utilities/generatePipeline.ts](frontend/libs/components/pagedraw/src/lib/utilities/generatePipeline.ts)
- [frontend/libs/components/pagedraw/src/lib/utilities/generatePipeline.worker.ts](frontend/libs/components/pagedraw/src/lib/utilities/generatePipeline.worker.ts)
- [frontend/libs/components/pagescene/CLAUDE.md](frontend/libs/components/pagescene/CLAUDE.md)
- [frontend/libs/components/pagescene/src/index.ts](frontend/libs/components/pagescene/src/index.ts)
- [frontend/libs/components/pagescene/src/lib/PageSceneStore.ts](frontend/libs/components/pagescene/src/lib/PageSceneStore.ts)
- [frontend/libs/components/pagescene/src/lib/actions/timeline.ts](frontend/libs/components/pagescene/src/lib/actions/timeline.ts)
- [frontend/libs/components/pagescene/src/lib/adapter.ts](frontend/libs/components/pagescene/src/lib/adapter.ts)
- [frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/LoadUserScenes/LoadUserScenes.tsx](frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/LoadUserScenes/LoadUserScenes.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/ScenePicker/SceneCard.tsx](frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/ScenePicker/SceneCard.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Timeline/MotionPopover.tsx](frontend/libs/components/pagescene/src/lib/comps/Timeline/MotionPopover.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineClipRow.tsx](frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineClipRow.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineEditor.tsx](frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineEditor.tsx)
- [frontend/libs/components/pagescene/src/lib/engine/EngineStoreBridge.ts](frontend/libs/components/pagescene/src/lib/engine/EngineStoreBridge.ts)
- [frontend/libs/components/pagescene/src/lib/engine/animation/CharacterAnimationManager.ts](frontend/libs/components/pagescene/src/lib/engine/animation/CharacterAnimationManager.ts)
- [frontend/libs/components/pagescene/src/lib/engine/editor/TimelineController.ts](frontend/libs/components/pagescene/src/lib/engine/editor/TimelineController.ts)
- [frontend/libs/components/pagescene/src/lib/engine/timeline/types.ts](frontend/libs/components/pagescene/src/lib/engine/timeline/types.ts)
- [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx](frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx)

</details>



This page details the architecture, state management, UI composition, and rendering pipelines for the 3D and 2D canvas editors (`pagescene`, `pagedraw`, `viewer-3d`), alongside asset upload modals within the frontend workspace.

---

## 1. PageScene Engine Architecture & State Management

The `pagescene` library (`frontend/libs/components/pagescene`) implements a full Three.js scene editor complete with object manipulation, cameras, lighting, and an animation timeline.

Data flows unidirectionally from the underlying Three.js engine through a typed event bus and `EngineStoreBridge`, updating the central Zustand store (`PageSceneStore.ts`) which drives React UI components `[frontend/libs/components/pagescene/CLAUDE.md:58-64]`.

```mermaid
graph TD
    ThreeEngine[""Three.js Editor & Scene""] -->|Events| EventBus[""Typed Event Bus""]
    EventBus -->|Sync| Bridge[""EngineStoreBridge.ts""]
    Bridge -->|Updates| Store[""PageSceneStore.ts""]
    Store -->|Re-renders| ReactUI[""Stage3DBody.tsx & Controls3D""]
    ReactUI -->|Dispatches| Actions[""actions/ (timeline, scene)""]
    Actions -->|Mutates| ThreeEngine
```
*Sources: `frontend/libs/components/pagescene/CLAUDE.md:58-64`, `frontend/libs/components/pagescene/src/lib/PageSceneStore.ts:1-212`*

The central state interface `PageSceneState` manages scene contents, active cameras, mode selections (`build` vs `record`), transform controls, and timeline data `[frontend/libs/components/pagescene/src/lib/PageSceneStore.ts:166-212]`.

Sources: `frontend/libs/components/pagescene/CLAUDE.md:58-64`, `frontend/libs/components/pagescene/src/lib/PageSceneStore.ts:1-212`

---

## 2. Stage3D UI: Layout, Controls, Outliner & Timeline

`Stage3DBody` serves as the primary composition container for the 3D editor workspace, mounting canvases, toolbars, the `Outliner` panel, and the animation timeline `[frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx:1-145]()`.

```mermaid
graph TD
    Stage3D[""Stage3D.tsx""] --> Body[""Stage3DBody.tsx""]
    Body --> Canvas[""EditorCanvas / EngineCanvases""]
    Body --> TopControls[""Controls3D.tsx & ControlsTopButtons.tsx""]
    Body --> Outliner[""Outliner.tsx""]
    Body --> Timeline[""TimelineEditor.tsx & TimelineClipRow.tsx""]
    Timeline --> Motion[""MotionPopover.tsx""]
```
*Sources: `frontend/libs/components/pagescene/src/lib/Stage3D.tsx:4-5`(), `frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx:1-145`(), `frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineEditor.tsx:1-68`()*

### Timeline & Animation Clips
The expanded multi-track timeline (`TimelineEditor`) replaces the prompt box when active, providing per-object track rows, keyframe editing, and clip lanes `[frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineEditor.tsx:42-82]`.

Each animated object can have shared clip rows (`TimelineClipRow`) supporting drag-and-drop movement, edge trimming, loop toggling, and baked clip inspection `[frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineClipRow.tsx:48-61]`. Easing and transitions between keyframes or clips are configured using `MotionPopover`. The `TimelineController` manages the underlying animation data, including `TimelineUndoSnapshot` for undo/redo functionality `[frontend/libs/components/pagescene/src/lib/engine/editor/TimelineController.ts:35-38]`. Actions like `addKeyframe`, `deleteKeyframe`, `moveKeyframe`, `setKeyframeEasing`, `addClipToCharacter`, and `addBakedClipToObject` are dispatched via `timeline.ts` to interact with the `TimelineController` `[frontend/libs/components/pagescene/src/lib/actions/timeline.ts:31-182]`.

Sources: `frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx:1-145`(), `frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineEditor.tsx:1-168`(), `frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineClipRow.tsx:1-181`(), `frontend/libs/components/pagescene/src/lib/engine/editor/TimelineController.ts:35-38`(), `frontend/libs/components/pagescene/src/lib/actions/timeline.ts:31-182`()

---

## 3. PageDraw: 2D Paint Surface, Konva Integration & 3D Interop

`PageDraw` (`frontend/libs/components/pagedraw`) provides a 2D painting and inpainting surface built on Konva (`react-konva`).

### Paint Surface & Layers
`PaintSurface` manages discrete Konva layers, including the background layer (`BG_LAYER_ID`), the drawing/stroke layer (`DRAW_LAYER_ID`), and the hidden inpaint mask layer (`INPAINT_LAYER_ID`) `[frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx:60-62]`. The `useSceneStore` manages the state for the paint surface, including `baseImageBitmap`, `brushOpacity`, `currentShape`, `shapeColor`, and actions like `selectNode`, `addLineNode`, `addNode`, `updateLineNode`, `updateNode`, `moveNode`, `moveLineNode`, `saveState`, and `setActiveTool` `[frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx:111-125]`.

```mermaid
graph TD
    PageDrawContainer[""PageDraw.tsx""] --> PaintSurface[""PaintSurface.tsx""]
    PaintSurface --> BgLayer[""BG_LAYER_ID (Base Image / Checkerboard)""]
    PaintSurface --> DrawLayer[""DRAW_LAYER_ID (Shapes & Strokes)""]
    PaintSurface --> MaskLayer[""INPAINT_LAYER_ID (Inpaint Mask)""]
    PaintSurface --> Transformer[""Konva.Transformer""]
    PageDrawContainer --> Overlay[""Model3DOverlay.tsx""]
```
*Sources: `frontend/libs/components/pagedraw/src/lib/PageDraw.tsx:1-53`(), `frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx:60-62`(), `frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx:111-125`()*

### 3D Model Overlay Interop
`Model3DOverlay` and `render3DModel` utilities allow 3D assets to be rendered directly into 2D canvas layers with scrub controls (`Edit3DScrubControls`) for positioning 3D models within 2D compositions `[frontend/libs/components/pagedraw/src/lib/PageDraw.tsx:43-52]`. The `Edit3DButton` component provides a UI element to trigger editing of a 3D node `[frontend/libs/components/pagedraw/src/lib/PageDraw.tsx:91-162]`.

Sources: `frontend/libs/components/pagedraw/src/lib/PageDraw.tsx:1-162`(), `frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx:1-125`()

---

## 4. Viewer3D & Asset Upload Modals

The `viewer-3d` package (`frontend/libs/components/viewer-3d`) implements a standalone Three.js viewer capable of rendering GLTF/GLB models and Gaussian splat assets (`SplatMesh` via `@sparkjsdev/spark`) `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:1-10]`.

### Key Viewer Features
- **Camera Framing**: Automatically computes bounding boxes (`computeModelBox`) with fallback traversals for bone/node hierarchies to avoid NaN camera projections `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:26-40]`.
- **Animation Playback**: Manages `THREE.AnimationMixer` and clip selectors for rigged meshes `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:73-77]`.
- **Skeleton & Rig Helpers**: Supports `THREE.SkeletonHelper` for standard rigs and custom `NodeHierarchyHelper` for mesh-less skeleton exports `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:79-88]`.
- **Rest Pose Preservation**: Captures local transforms at load time to safely reset models without corruption from inverse bind matrices `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:105-116]`.
- **Model Loading**: Uses `GLTFLoader` for GLB/GLTF models and `SplatMesh` for Gaussian splats `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:4-5]`. The `modelUrl` and `previewUrl` props determine the asset to load `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:43-44]`.

### Upload Modals
Specialized asset upload components (`UploadFiles3D.tsx`, `UploadFilesSplat.tsx`) handle file validation, preview generation on canvas (`loadPreviewOnCanvas.ts`), and direct API integration for 3D meshes and splats. The `MediaFilesApi` is used for listing and retrieving media files, which can include 3D assets `[frontend/libs/api/src/lib/MediaFilesApi.ts:1-216]`. The `useGenerationJobs` hook also handles 3D media classes like "object" and "splat" for tracking generation progress and displaying thumbnails `[frontend/libs/components/generation-list/src/lib/useGenerationJobs.ts:72-77]`.

Sources: `frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:1-184`(), `frontend/libs/api/src/lib/MediaFilesApi.ts:1-216`(), `frontend/libs/components/generation-list/src/lib/useGenerationJobs.ts:72-77`()

---

# Page: Frontend API Clients

# Frontend API Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_tools/postman/collections/ArtCraft API/generate/cost/Estimate Image Cost.request.yaml](_tools/postman/collections/ArtCraft API/generate/cost/Estimate Image Cost.request.yaml)
- [crates/api_clients/artcraft/artcraft_api_defs/src/generate/cost_estimate/estimate_image_cost.rs](crates/api_clients/artcraft/artcraft_api_defs/src/generate/cost_estimate/estimate_image_cost.rs)
- [frontend/apps/artcraft-webapp/index.html](frontend/apps/artcraft-webapp/index.html)
- [frontend/apps/artcraft-webapp/public/images/artcraft-icon.png](frontend/apps/artcraft-webapp/public/images/artcraft-icon.png)
- [frontend/apps/artcraft-webapp/public/images/og-image.png](frontend/apps/artcraft-webapp/public/images/og-image.png)
- [frontend/apps/artcraft-webapp/src/components/auth/GoogleLoginButton.tsx](frontend/apps/artcraft-webapp/src/components/auth/GoogleLoginButton.tsx)
- [frontend/apps/artcraft-webapp/src/components/auth/auth-layout.tsx](frontend/apps/artcraft-webapp/src/components/auth/auth-layout.tsx)
- [frontend/apps/artcraft-webapp/src/components/auth/index.ts](frontend/apps/artcraft-webapp/src/components/auth/index.ts)
- [frontend/apps/artcraft-webapp/src/components/auth/signup-form.tsx](frontend/apps/artcraft-webapp/src/components/auth/signup-form.tsx)
- [frontend/apps/artcraft-webapp/src/components/credits-modal.tsx](frontend/apps/artcraft-webapp/src/components/credits-modal.tsx)
- [frontend/apps/artcraft-webapp/src/components/generation-gallery/CreateMediaPageShell.tsx](frontend/apps/artcraft-webapp/src/components/generation-gallery/CreateMediaPageShell.tsx)
- [frontend/apps/artcraft-webapp/src/components/insufficient-credits-modal.tsx](frontend/apps/artcraft-webapp/src/components/insufficient-credits-modal.tsx)
- [frontend/apps/artcraft-webapp/src/components/motion/page-transition.tsx](frontend/apps/artcraft-webapp/src/components/motion/page-transition.tsx)
- [frontend/apps/artcraft-webapp/src/components/motion/reveal.tsx](frontend/apps/artcraft-webapp/src/components/motion/reveal.tsx)
- [frontend/apps/artcraft-webapp/src/components/settings-modal/AccountSection.tsx](frontend/apps/artcraft-webapp/src/components/settings-modal/AccountSection.tsx)
- [frontend/apps/artcraft-webapp/src/components/signup-cta-modal.tsx](frontend/apps/artcraft-webapp/src/components/signup-cta-modal.tsx)
- [frontend/apps/artcraft-webapp/src/components/topbar/task-queue.tsx](frontend/apps/artcraft-webapp/src/components/topbar/task-queue.tsx)
- [frontend/apps/artcraft-webapp/src/components/ui/use-media-query.ts](frontend/apps/artcraft-webapp/src/components/ui/use-media-query.ts)
- [frontend/apps/artcraft-webapp/src/lib/billing.ts](frontend/apps/artcraft-webapp/src/lib/billing.ts)
- [frontend/apps/artcraft-webapp/src/lib/login-bridge-context.ts](frontend/apps/artcraft-webapp/src/lib/login-bridge-context.ts)
- [frontend/apps/artcraft-webapp/src/lib/motion.ts](frontend/apps/artcraft-webapp/src/lib/motion.ts)
- [frontend/apps/artcraft-webapp/src/lib/session.ts](frontend/apps/artcraft-webapp/src/lib/session.ts)
- [frontend/apps/artcraft-webapp/src/pages/forgot-password/forgot-password.tsx](frontend/apps/artcraft-webapp/src/pages/forgot-password/forgot-password.tsx)
- [frontend/apps/artcraft-webapp/src/pages/forgot-password/verify-reset.tsx](frontend/apps/artcraft-webapp/src/pages/forgot-password/verify-reset.tsx)
- [frontend/apps/artcraft-webapp/src/pages/login/desktop-login.tsx](frontend/apps/artcraft-webapp/src/pages/login/desktop-login.tsx)
- [frontend/apps/artcraft-webapp/src/pages/login/login.tsx](frontend/apps/artcraft-webapp/src/pages/login/login.tsx)
- [frontend/apps/artcraft-webapp/src/pages/signup/signup.tsx](frontend/apps/artcraft-webapp/src/pages/signup/signup.tsx)
- [frontend/libs/api-enums/src/lib/common/generation/CommonImageModel.ts](frontend/libs/api-enums/src/lib/common/generation/CommonImageModel.ts)
- [frontend/libs/api-enums/src/lib/common/generation/CommonQuality.ts](frontend/libs/api-enums/src/lib/common/generation/CommonQuality.ts)
- [frontend/libs/api-enums/src/lib/common/generation/CommonVideoModel.ts](frontend/libs/api-enums/src/lib/common/generation/CommonVideoModel.ts)
- [frontend/libs/api-enums/src/lib/common/generation/index.ts](frontend/libs/api-enums/src/lib/common/generation/index.ts)
- [frontend/libs/api/src/lib/BillingApi.ts](frontend/libs/api/src/lib/BillingApi.ts)
- [frontend/libs/api/src/lib/EngineApi.ts](frontend/libs/api/src/lib/EngineApi.ts)
- [frontend/libs/api/src/lib/MediaUploadApi.ts](frontend/libs/api/src/lib/MediaUploadApi.ts)
- [frontend/libs/api/src/lib/PasswordResetApi.ts](frontend/libs/api/src/lib/PasswordResetApi.ts)
- [frontend/libs/api/src/lib/PromptsApi.ts](frontend/libs/api/src/lib/PromptsApi.ts)
- [frontend/libs/api/src/lib/UserBookmarksApi.ts](frontend/libs/api/src/lib/UserBookmarksApi.ts)
- [frontend/libs/api/src/lib/UsersApi.ts](frontend/libs/api/src/lib/UsersApi.ts)
- [frontend/libs/api/src/lib/WeightsApi.ts](frontend/libs/api/src/lib/WeightsApi.ts)
- [frontend/libs/api/src/lib/models/UserBookmark.ts](frontend/libs/api/src/lib/models/UserBookmark.ts)
- [frontend/libs/api/src/lib/models/Users.ts](frontend/libs/api/src/lib/models/Users.ts)
- [frontend/libs/common/src/lib/utils/referral.ts](frontend/libs/common/src/lib/utils/referral.ts)
- [frontend/libs/components/pricing-modal/src/lib/convert/imageModelToCommonImageModel.ts](frontend/libs/components/pricing-modal/src/lib/convert/imageModelToCommonImageModel.ts)
- [frontend/libs/components/pricing-modal/src/lib/convert/index.ts](frontend/libs/components/pricing-modal/src/lib/convert/index.ts)
- [frontend/libs/components/pricing-modal/src/lib/convert/stringToCommonQuality.ts](frontend/libs/components/pricing-modal/src/lib/convert/stringToCommonQuality.ts)
- [frontend/libs/components/pricing-modal/src/lib/convert/stringToCommonVideoResolution.ts](frontend/libs/components/pricing-modal/src/lib/convert/stringToCommonVideoResolution.ts)
- [frontend/libs/components/pricing-modal/src/lib/convert/videoModelToCommonVideoModel.ts](frontend/libs/components/pricing-modal/src/lib/convert/videoModelToCommonVideoModel.ts)
- [frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal-store.ts](frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal-store.ts)
- [frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal.tsx](frontend/libs/components/pricing-modal/src/lib/cost-breakdown-modal.tsx)
- [frontend/libs/components/pricing-modal/src/lib/useImageCostEstimate.ts](frontend/libs/components/pricing-modal/src/lib/useImageCostEstimate.ts)
- [frontend/libs/components/pricing-modal/src/lib/useVideoCostEstimate.ts](frontend/libs/components/pricing-modal/src/lib/useVideoCostEstimate.ts)
- [frontend/libs/components/vfx/vite.config.ts](frontend/libs/components/vfx/vite.config.ts)
- [frontend/libs/tauri-api/src/index.ts](frontend/libs/tauri-api/src/index.ts)
- [frontend/libs/tauri-api/src/lib/artcraft/task_queue/GetTaskQueue.ts](frontend/libs/tauri-api/src/lib/artcraft/task_queue/GetTaskQueue.ts)
- [frontend/libs/tauri-api/src/lib/cost_estimate/EstimateImageCost.ts](frontend/libs/tauri-api/src/lib/cost_estimate/EstimateImageCost.ts)
- [frontend/libs/tauri-api/src/lib/cost_estimate/EstimateVideoCost.ts](frontend/libs/tauri-api/src/lib/cost_estimate/EstimateVideoCost.ts)

</details>



This page details the implementation, architecture, and data flow of the frontend API client layers across the `artcraft-services` monorepo. It covers the `@storyteller/api` package (including `ApiManager`, `StorytellerApiHostStore`, and domain-specific clients like `UsersApi`, `OmniGenApi`, `BillingApi`, and `PromptsApi`), shared enums in `@storyteller/api-enums`, and the Tauri bridge wrappers in `@storyteller/tauri-api`.

Sources: `frontend/libs/api/src/index.ts`, `frontend/libs/tauri-api/src/index.ts` [frontend/libs/api/src/index.ts:1-37](), [frontend/libs/tauri-api/src/index.ts:1-55]()

---

## 1. Core API Architecture & Base Managers

The frontend communication layer is built around a centralized base manager pattern that handles endpoint host resolution, request headers, credential embedding, session storage tokens, and unified error parsing.

### ApiManager & StorytellerApiHostStore

The `ApiManager` class serves as the abstract parent for all domain-specific API clients in `frontend/libs/api/src/lib/ApiManager.ts`. It interacts with `StorytellerApiHostStore` to dynamically retrieve the target backend scheme and host (`frontend/libs/api/src/lib/config/StorytellerApiHostStore.ts`).

```mermaid
graph TD
    subgraph "Code Entity Space"
      Client["UsersApi / OmniGenApi"] -->|extends| AM["ApiManager"]
      AM -->|calls getApiSchemeAndHost()| HostStore["StorytellerApiHostStore"]
      AM -->|executes fetch| FetchProxy["FetchProxy @storyteller/tauri-utils"]
    end
```
Sources: `frontend/libs/api/src/lib/UsersApi.ts`, `frontend/libs/api/src/index.ts` [frontend/libs/api/src/lib/UsersApi.ts:1-48](), [frontend/libs/api/src/index.ts:35-35]()

Session headers and authentication tokens are managed globally via session helper utilities (`buildSessionHeaders`, `storeSignedSession`, `clearSignedSession`). When executed inside desktop Tauri runtimes or web contexts, requests leverage `FetchProxy` from `@storyteller/tauri-utils` to bypass CORS constraints or attach desktop authentication contexts.

Sources: `frontend/libs/api/src/lib/UsersApi.ts`, `frontend/libs/api/src/index.ts` [frontend/libs/api/src/lib/UsersApi.ts:1-48](), [frontend/libs/api/src/index.ts:35-37]()

---

## 2. Specialized API Client Classes

Domain services are encapsulated into distinct client classes exported by `@storyteller/api` [frontend/libs/api/src/index.ts:1-37]().

### UsersApi

`UsersApi` handles user sessions, profile lookups, authentication credentials, registration, and web referral recording [frontend/libs/api/src/lib/UsersApi.ts:1-241]().

```mermaid
graph TD
    subgraph "Code Entity Space"
      SignupForm["SignupForm (artcraft-webapp)"] -->|calls| UsersApiSignup["UsersApi.Signup()"]
      UsersApiSignup -->|POST /v1/create_account| CreateAccountEndpoint["/v1/create_account"]
      LoginPage["Login (artcraft-webapp)"] -->|calls| UsersApiLogin["UsersApi.Login()"]
      UsersApiLogin -->|POST /v1/login| LoginEndpoint["/v1/login"]
      UsersApiLogin -->|stores token| StoreSession["storeSignedSession()"]
      GoogleLoginButton["GoogleLoginButton"] -->|calls| UsersApiGoogleSSO["UsersApi.GoogleSSO()"]
      UsersApiGoogleSSO -->|POST /v1/google_sso| GoogleSSOEndpoint["/v1/google_sso"]
    end
```
Sources: `frontend/libs/api/src/lib/UsersApi.ts` [frontend/libs/api/src/lib/UsersApi.ts:118-162](), [frontend/libs/api/src/lib/UsersApi.ts:205-241](), `frontend/apps/artcraft-webapp/src/components/auth/signup-form.tsx` [frontend/apps/artcraft-webapp/src/components/auth/signup-form.tsx:58-77](), `frontend/apps/artcraft-webapp/src/pages/login/login.tsx` [frontend/apps/artcraft-webapp/src/pages/login/login.tsx:35-39](), `frontend/apps/artcraft-webapp/src/components/auth/GoogleLoginButton.tsx` [frontend/apps/artcraft-webapp/src/components/auth/GoogleLoginButton.tsx:37-44]()

Key methods on `UsersApi`:
- `GetSession()`: Queries `/v1/session` to inspect logged-in state, `UserInfo`, and onboarding flags [frontend/libs/api/src/lib/UsersApi.ts:50-90]().
- `Login({ usernameOrEmail, password })`: Authenticates against `/v1/login` and persists signed session tokens [frontend/libs/api/src/lib/UsersApi.ts:118-162]().
- `Signup(...)`: Registers new users via `/v1/create_account` supporting referral and landing tracking attributes [frontend/libs/api/src/lib/UsersApi.ts:205-241]().
- `GoogleSSO({ credential, ... })`: Handles Google OAuth SSO flow [frontend/libs/api/src/lib/UsersApi.ts:300-339]().

Sources: `frontend/libs/api/src/lib/UsersApi.ts` [frontend/libs/api/src/lib/UsersApi.ts:1-241]()

### BillingApi

`BillingApi` manages user subscriptions, loyalty programs, and checkout flows for plans and credit packs [frontend/libs/api/src/lib/BillingApi.ts:1-232]().

```mermaid
graph TD
    subgraph "Code Entity Space"
      PricingPage -->|calls| BillingApiListSubscriptions["BillingApi.ListActiveSubscriptions()"]
      BillingApiListSubscriptions -->|GET /v1/billing/active_subscriptions| ActiveSubscriptionsEndpoint["/v1/billing/active_subscriptions"]
      PricingPage -->|calls| BillingApiSubscriptionCheckout["BillingApi.SubscriptionCheckout()"]
      BillingApiSubscriptionCheckout -->|POST /v1/stripe_artcraft/checkout/subscription| SubscriptionCheckoutEndpoint["/v1/stripe_artcraft/checkout/subscription"]
      CreditsModal -->|calls| BillingApiCreditsPackCheckout["BillingApi.CreditsPackCheckout()"]
      BillingApiCreditsPackCheckout -->|POST /v1/stripe_artcraft/checkout/credits_pack| CreditsPackCheckoutEndpoint["/v1/stripe_artcraft/checkout/credits_pack"]
    end
```
Sources: `frontend/libs/api/src/lib/BillingApi.ts` [frontend/libs/api/src/lib/BillingApi.ts:6-31](), [frontend/libs/api/src/lib/BillingApi.ts:93-129](), [frontend/libs/api/src/lib/BillingApi.ts:169-202]()

Key methods on `BillingApi`:
- `ListActiveSubscriptions()`: Retrieves current user subscriptions and loyalty program status [frontend/libs/api/src/lib/BillingApi.ts:6-31]().
- `UserSignupSubscriptionCheckout(...)`: Initiates a Stripe checkout session for a new user's subscription [frontend/libs/api/src/lib/BillingApi.ts:34-91]().
- `SubscriptionCheckout(...)`: Initiates a Stripe checkout session for an existing user's subscription [frontend/libs/api/src/lib/BillingApi.ts:93-129]().
- `SwitchPlan(...)`: Redirects to Stripe portal to switch subscription plans [frontend/libs/api/src/lib/BillingApi.ts:131-167]().
- `CreditsPackCheckout(...)`: Initiates a Stripe checkout session for purchasing credit packs [frontend/libs/api/src/lib/BillingApi.ts:169-202]().
- `GetPortalUrl()`: Retrieves the URL for the Stripe customer portal [frontend/libs/api/src/lib/BillingApi.ts:204-232]().

Sources: `frontend/libs/api/src/lib/BillingApi.ts` [frontend/libs/api/src/lib/BillingApi.ts:1-232]()

### OmniGenApi

`OmniGenApi` coordinates generative AI pipelines for images, videos, and audio models [frontend/libs/api/src/lib/OmniGenApi.ts:1-201](). It defines strongly-typed request and response structures matching backend Actix endpoints.

- **Image Requests**: `OmniGenImageRequest`, `OmniGenImageCostResponse`, and `OmniGenImageGenerateResponse` manage prompts, aspect ratios, resolutions, batches, and inference job token generation (`inference_job_token`) [frontend/libs/api/src/lib/OmniGenApi.ts:10-38]().
- **Video Requests**: `OmniGenVideoRequest` handles advanced references (start/end frames, reference images, videos, audio, and character tokens) alongside `OmniGenEstimateFields` for duration-based cost estimation [frontend/libs/api/src/lib/OmniGenApi.ts:45-86]().
- **Audio Requests**: `OmniGenAudioRequest` supports models like `suno_music`, `suno_remix`, and `seed_audio_1p0` with parameters for BPM, musical keys, sample rates, and pitch shifts [frontend/libs/api/src/lib/OmniGenApi.ts:87-168]().

Sources: `frontend/libs/api/src/lib/OmniGenApi.ts` [frontend/libs/api/src/lib/OmniGenApi.ts:1-201]()

### PromptsApi & Job Polling

`PromptsApi` handles prompt retrieval (`GetPromptsByToken`, `BatchGetPrompts`), snapshot uploads (`uploadSceneSnapshot`), and asynchronous generation job polling (`pollJobSession`) [frontend/libs/api/src/lib/PromptsApi.ts:1-176]().

```mermaid
graph TD
    subgraph "Code Entity Space"
      CreateVideoPage["CreateVideoPage (artcraft-webapp)"] -->|polls job| PromptsApiPoll["PromptsApi.pollJobSession()"]
      PromptsApiPoll -->|GET /v1/jobs/job/{jobToken}| BackendJob["storyteller-web Jobs Endpoint"]
      BackendJob -->|returns status & cdn_url| ParseResult["Map media_links cdn_url & thumbnail_template"]
    end
```
Sources: `frontend/libs/api/src/lib/PromptsApi.ts` [frontend/libs/api/src/lib/PromptsApi.ts:6-80]()

Sources: `frontend/libs/api/src/lib/PromptsApi.ts` [frontend/libs/api/src/lib/PromptsApi.ts:1-176]()

---

## 3. Shared Enums and API Contracts

Type safety across frontend applications (`artcraft-webapp`, dashboard) and the backend Rust service (`storyteller-web`) is maintained through shared enums (`@storyteller/api-enums`) and definitions (`artcraft_api_defs`).

- **Generation Enums**: Common options for aspect ratios (`CommonAspectRatio`), resolutions (`CommonResolution`), qualities (`CommonQuality`), and video models (`CommonVideoModel`, e.g., `seedance_2p5`) map directly between TypeScript interfaces and Rust server enums [crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/models/omni_gen_video_models.rs:1-10](), [frontend/libs/api-enums/src/lib/common/generation/CommonVideoModel.ts:1-2]().
- **Normalization Helpers**: Frontend mapping utilities (such as `effectivePromptMaxLength` and `isSeedanceVideoModelId` in `ModelMapping.ts`) parse model capabilities and adjust validation rules dynamically (e.g., waiving prompt character limits when CJK characters are present) [frontend/libs/model-list/src/lib/classes/metadata/ModelMapping.ts:1-30]().

Sources: `frontend/libs/api/src/index.ts`, `crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/models/omni_gen_video_models.rs`, `frontend/libs/model-list/src/lib/classes/metadata/ModelMapping.ts`, `frontend/libs/api-enums/src/lib/common/generation/CommonVideoModel.ts` [frontend/libs/api/src/index.ts:1-37](), [crates/api_clients/artcraft/artcraft_api_defs/src/omni_gen/models/omni_gen_video_models.rs:1-11](), [frontend/libs/model-list/src/lib/classes/metadata/ModelMapping.ts:1-30](), [frontend/libs/api-enums/src/lib/common/generation/CommonVideoModel.ts:1-2]()

---

## 4. Tauri API Command Wrappers

For desktop Tauri builds, `@storyteller/tauri-api` provides direct Rust command wrappers that replace or augment HTTP endpoints with native IPC bindings [frontend/libs/tauri-api/src/index.ts:1-55]().

```mermaid
graph TD
    subgraph "Code Entity Space"
      DesktopApp["ArtCraft Desktop App"] -->|invokes wrapper| TauriApi["@storyteller/tauri-api"]
      TauriApi -->|GenerateImage.ts| RustCommand1["generate_image command"]
      TauriApi -->|GetFalApiKey.ts| RustCommand2["fal_get_api_key command"]
      TauriApi -->|EstimateVideoCost.ts| RustCommand3["estimate_video_cost command"]
      TauriApi -->|GetTaskQueue.ts| RustCommand4["get_task_queue_command"]
    end
```
Sources: `frontend/libs/tauri-api/src/index.ts` [frontend/libs/tauri-api/src/index.ts:1-55](), `frontend/libs/tauri-api/src/lib/artcraft/task_queue/GetTaskQueue.ts` [frontend/libs/tauri-api/src/lib/artcraft/task_queue/GetTaskQueue.ts:51-54]()

Notable wrapper categories in `@storyteller/tauri-api`:
- **Generation Commands**: `GenerateImage`, `GenerateVideo`, `GenerateOmni`, and enqueuers (`EnqueueTextToImage`, `EnqueueImageToVideo`) [frontend/libs/tauri-api/src/index.ts:15-18](), [frontend/libs/tauri-api/src/index.ts:55-55]().
- **Cost Estimation**: `EstimateImageCost`, `EstimateVideoCost`, `EstimateSplatCost` [frontend/libs/tauri-api/src/index.ts:48-50]().
- **Provider Credentials**: `GetFalApiKey`, `SetFalApiKey`, `GetOpenAIApiKey`, `SetOpenAIApiKey`, and Sora session management [frontend/libs/tauri-api/src/index.ts:23-32](), [frontend/libs/tauri-api/src/index.ts:39-44]().
- **Task Queue & Utility**: Task queue management (`GetTaskQueue`, `MarkTaskAsDismissed`, `TasksNukeAll`), download directory tools, and preference updates [frontend/libs/tauri-api/src/index.ts:3-8](), [frontend/libs/tauri-api/src/index.ts:37-38](). The `GetTaskQueue` command invokes `get_task_queue_command` and processes the returned `TaskQueueItem`s, converting timestamps to `Date` objects [frontend/libs/tauri-api/src/lib/artcraft/task_queue/GetTaskQueue.ts:51-85]().

Sources: `frontend/libs/tauri-api/src/index.ts` [frontend/libs/tauri-api/src/index.ts:1-55](), `frontend/libs/tauri-api/src/lib/artcraft/task_queue/GetTaskQueue.ts` [frontend/libs/tauri-api/src/lib/artcraft/task_queue/GetTaskQueue.ts:1-85]()

---

# Page: Marketing Site (artcraft-website-next)

# Marketing Site (artcraft-website-next)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/apps/artcraft-website-next/.gitignore](frontend/apps/artcraft-website-next/.gitignore)
- [frontend/apps/artcraft-website-next/TUNER.md](frontend/apps/artcraft-website-next/TUNER.md)
- [frontend/apps/artcraft-website-next/netlify.toml](frontend/apps/artcraft-website-next/netlify.toml)
- [frontend/apps/artcraft-website-next/next.config.ts](frontend/apps/artcraft-website-next/next.config.ts)
- [frontend/apps/artcraft-website-next/package-lock.json](frontend/apps/artcraft-website-next/package-lock.json)
- [frontend/apps/artcraft-website-next/package.json](frontend/apps/artcraft-website-next/package.json)
- [frontend/apps/artcraft-website-next/playwright.config.ts](frontend/apps/artcraft-website-next/playwright.config.ts)
- [frontend/apps/artcraft-website-next/src/app/apps/[slug]/page.tsx](frontend/apps/artcraft-website-next/src/app/apps/[slug]/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/apps/page.tsx](frontend/apps/artcraft-website-next/src/app/apps/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/beta/page.tsx](frontend/apps/artcraft-website-next/src/app/beta/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/download/page.tsx](frontend/apps/artcraft-website-next/src/app/download/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/faq/[slug]/page.tsx](frontend/apps/artcraft-website-next/src/app/faq/[slug]/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/faq/page.tsx](frontend/apps/artcraft-website-next/src/app/faq/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/globals.css](frontend/apps/artcraft-website-next/src/app/globals.css)
- [frontend/apps/artcraft-website-next/src/app/layout.tsx](frontend/apps/artcraft-website-next/src/app/layout.tsx)
- [frontend/apps/artcraft-website-next/src/app/media/[token]/oembed/route.ts](frontend/apps/artcraft-website-next/src/app/media/[token]/oembed/route.ts)
- [frontend/apps/artcraft-website-next/src/app/media/[token]/page.tsx](frontend/apps/artcraft-website-next/src/app/media/[token]/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/media/[token]/player/route.ts](frontend/apps/artcraft-website-next/src/app/media/[token]/player/route.ts)
- [frontend/apps/artcraft-website-next/src/app/news/[slug]/page.tsx](frontend/apps/artcraft-website-next/src/app/news/[slug]/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/news/page.tsx](frontend/apps/artcraft-website-next/src/app/news/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/page.tsx](frontend/apps/artcraft-website-next/src/app/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/press-kit/page.tsx](frontend/apps/artcraft-website-next/src/app/press-kit/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/pricing/page.tsx](frontend/apps/artcraft-website-next/src/app/pricing/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/support/page.tsx](frontend/apps/artcraft-website-next/src/app/support/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/tutorials/[slug]/page.tsx](frontend/apps/artcraft-website-next/src/app/tutorials/[slug]/page.tsx)
- [frontend/apps/artcraft-website-next/src/app/tutorials/page.tsx](frontend/apps/artcraft-website-next/src/app/tutorials/page.tsx)
- [frontend/apps/artcraft-website-next/src/components/analytics.tsx](frontend/apps/artcraft-website-next/src/components/analytics.tsx)
- [frontend/apps/artcraft-website-next/src/components/apps/app-card.tsx](frontend/apps/artcraft-website-next/src/components/apps/app-card.tsx)
- [frontend/apps/artcraft-website-next/src/components/apps/app-downloads.tsx](frontend/apps/artcraft-website-next/src/components/apps/app-downloads.tsx)
- [frontend/apps/artcraft-website-next/src/components/apps/app-icon-row.tsx](frontend/apps/artcraft-website-next/src/components/apps/app-icon-row.tsx)
- [frontend/apps/artcraft-website-next/src/components/apps/app-sections.tsx](frontend/apps/artcraft-website-next/src/components/apps/app-sections.tsx)
- [frontend/apps/artcraft-website-next/src/components/apps/launcher-callout.tsx](frontend/apps/artcraft-website-next/src/components/apps/launcher-callout.tsx)
- [frontend/apps/artcraft-website-next/src/components/apps/share-bar.tsx](frontend/apps/artcraft-website-next/src/components/apps/share-bar.tsx)
- [frontend/apps/artcraft-website-next/src/components/beta/beta-form.tsx](frontend/apps/artcraft-website-next/src/components/beta/beta-form.tsx)
- [frontend/apps/artcraft-website-next/src/components/campaign/auth-gate-modal.tsx](frontend/apps/artcraft-website-next/src/components/campaign/auth-gate-modal.tsx)
- [frontend/apps/artcraft-website-next/src/components/campaign/example-videos.tsx](frontend/apps/artcraft-website-next/src/components/campaign/example-videos.tsx)
- [frontend/apps/artcraft-website-next/src/components/campaign/h3-promptbox.tsx](frontend/apps/artcraft-website-next/src/components/campaign/h3-promptbox.tsx)
- [frontend/apps/artcraft-website-next/src/components/dev/tuner-panel.tsx](frontend/apps/artcraft-website-next/src/components/dev/tuner-panel.tsx)
- [frontend/apps/artcraft-website-next/src/components/download/crafting-apps-callout.tsx](frontend/apps/artcraft-website-next/src/components/download/crafting-apps-callout.tsx)
- [frontend/apps/artcraft-website-next/src/components/download/download-page.tsx](frontend/apps/artcraft-website-next/src/components/download/download-page.tsx)
- [frontend/apps/artcraft-website-next/src/components/intro-conductor.tsx](frontend/apps/artcraft-website-next/src/components/intro-conductor.tsx)
- [frontend/apps/artcraft-website-next/src/components/landing/crafting-apps.tsx](frontend/apps/artcraft-website-next/src/components/landing/crafting-apps.tsx)
- [frontend/apps/artcraft-website-next/src/components/landing/features.tsx](frontend/apps/artcraft-website-next/src/components/landing/features.tsx)
- [frontend/apps/artcraft-website-next/src/components/landing/final-cta.tsx](frontend/apps/artcraft-website-next/src/components/landing/final-cta.tsx)
- [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy-tunables.ts](frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy-tunables.ts)
- [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy.tsx](frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy.tsx)
- [frontend/apps/artcraft-website-next/src/components/landing/hero-viewport.tsx](frontend/apps/artcraft-website-next/src/components/landing/hero-viewport.tsx)
- [frontend/apps/artcraft-website-next/src/components/landing/hero-wordmark.tsx](frontend/apps/artcraft-website-next/src/components/landing/hero-wordmark.tsx)
- [frontend/apps/artcraft-website-next/src/components/landing/hero.tsx](frontend/apps/artcraft-website-next/src/components/landing/hero.tsx)
- [frontend/apps/artcraft-website-next/src/components/landing/section-shell.tsx](frontend/apps/artcraft-website-next/src/components/landing/section-shell.tsx)
- [frontend/apps/artcraft-website-next/src/components/landing/studio-intro.tsx](frontend/apps/artcraft-website-next/src/components/landing/studio-intro.tsx)
- [frontend/apps/artcraft-website-next/src/components/landing/wordmark-tunables.ts](frontend/apps/artcraft-website-next/src/components/landing/wordmark-tunables.ts)
- [frontend/apps/artcraft-website-next/src/components/media/audio-player.module.css](frontend/apps/artcraft-website-next/src/components/media/audio-player.module.css)
- [frontend/apps/artcraft-website-next/src/components/media/audio-player.tsx](frontend/apps/artcraft-website-next/src/components/media/audio-player.tsx)
- [frontend/apps/artcraft-website-next/src/components/media/audio-waveform.tsx](frontend/apps/artcraft-website-next/src/components/media/audio-waveform.tsx)
- [frontend/apps/artcraft-website-next/src/components/media/media-page.tsx](frontend/apps/artcraft-website-next/src/components/media/media-page.tsx)
- [frontend/apps/artcraft-website-next/src/components/media/media-preview.tsx](frontend/apps/artcraft-website-next/src/components/media/media-preview.tsx)
- [frontend/apps/artcraft-website-next/src/components/press-kit/press-kit-gallery.tsx](frontend/apps/artcraft-website-next/src/components/press-kit/press-kit-gallery.tsx)
- [frontend/apps/artcraft-website-next/src/components/pricing/credits-cta.tsx](frontend/apps/artcraft-website-next/src/components/pricing/credits-cta.tsx)
- [frontend/apps/artcraft-website-next/src/components/pricing/credits-modal.tsx](frontend/apps/artcraft-website-next/src/components/pricing/credits-modal.tsx)
- [frontend/apps/artcraft-website-next/src/components/pricing/pricing-table.tsx](frontend/apps/artcraft-website-next/src/components/pricing/pricing-table.tsx)
- [frontend/apps/artcraft-website-next/src/components/reveal-manager.tsx](frontend/apps/artcraft-website-next/src/components/reveal-manager.tsx)
- [frontend/apps/artcraft-website-next/src/components/ruler/heading-flow.tsx](frontend/apps/artcraft-website-next/src/components/ruler/heading-flow.tsx)
- [frontend/apps/artcraft-website-next/src/components/ruler/scroll-ruler.tsx](frontend/apps/artcraft-website-next/src/components/ruler/scroll-ruler.tsx)
- [frontend/apps/artcraft-website-next/src/components/site-footer.tsx](frontend/apps/artcraft-website-next/src/components/site-footer.tsx)
- [frontend/apps/artcraft-website-next/src/components/theme-toggle.tsx](frontend/apps/artcraft-website-next/src/components/theme-toggle.tsx)
- [frontend/apps/artcraft-website-next/src/lib/api.ts](frontend/apps/artcraft-website-next/src/lib/api.ts)
- [frontend/apps/artcraft-website-next/src/lib/craft-launcher.ts](frontend/apps/artcraft-website-next/src/lib/craft-launcher.ts)
- [frontend/apps/artcraft-website-next/src/lib/crafting-app-releases.ts](frontend/apps/artcraft-website-next/src/lib/crafting-app-releases.ts)
- [frontend/apps/artcraft-website-next/src/lib/crafting-apps.ts](frontend/apps/artcraft-website-next/src/lib/crafting-apps.ts)
- [frontend/apps/artcraft-website-next/src/lib/fetch-public-media.ts](frontend/apps/artcraft-website-next/src/lib/fetch-public-media.ts)
- [frontend/apps/artcraft-website-next/src/lib/landing-data.ts](frontend/apps/artcraft-website-next/src/lib/landing-data.ts)
- [frontend/apps/artcraft-website-next/src/lib/links.ts](frontend/apps/artcraft-website-next/src/lib/links.ts)
- [frontend/apps/artcraft-website-next/src/lib/media-sharing.ts](frontend/apps/artcraft-website-next/src/lib/media-sharing.ts)
- [frontend/apps/artcraft-website-next/src/lib/media.ts](frontend/apps/artcraft-website-next/src/lib/media.ts)
- [frontend/apps/artcraft-website-next/src/lib/pricing-data.ts](frontend/apps/artcraft-website-next/src/lib/pricing-data.ts)
- [frontend/apps/artcraft-website-next/src/lib/theme-colors.ts](frontend/apps/artcraft-website-next/src/lib/theme-colors.ts)
- [frontend/apps/artcraft-website-next/src/lib/tuner.ts](frontend/apps/artcraft-website-next/src/lib/tuner.ts)
- [frontend/apps/artcraft-website-next/src/lib/webgl-support.ts](frontend/apps/artcraft-website-next/src/lib/webgl-support.ts)
- [frontend/apps/artcraft-website-next/tests/fixtures/README.md](frontend/apps/artcraft-website-next/tests/fixtures/README.md)
- [frontend/apps/artcraft-website-next/tests/fixtures/api-server.mjs](frontend/apps/artcraft-website-next/tests/fixtures/api-server.mjs)
- [frontend/apps/artcraft-website-next/tests/fixtures/audio.ts](frontend/apps/artcraft-website-next/tests/fixtures/audio.ts)
- [frontend/apps/artcraft-website-next/tests/media.spec.ts](frontend/apps/artcraft-website-next/tests/media.spec.ts)

</details>



### Purpose and Scope
The `artcraft-website-next` application is a production Next.js 15+ (App Router) marketing and distribution site located at `frontend/apps/artcraft-website-next/` [frontend/apps/artcraft-website-next/next.config.ts:1-70](). It handles public-facing landing experiences, interactive WebGL 3D hero components, desktop app releases and documentation hubs, pricing infrastructure, media file share views with oEmbed capabilities, press kits, and redirection registries. This document details its architecture, core configuration, custom WebGL/Three.js renderers, GSAP animation orchestration, app release catalogs, and billing integration flows.

---

## 1. Core Architecture & Configuration

The site runs on Next.js with Turbopack enabled [frontend/apps/artcraft-website-next/next.config.ts:13](). Global styling relies on Tailwind CSS v4, configured via CSS custom properties and `@theme inline` blocks in `src/app/globals.css` [frontend/apps/artcraft-website-next/src/app/globals.css:1-103](). 

Key configuration components include:
- **Rewrites & Redirects**: `nextConfig` defines redirects for legacy Stripe paths, renamed desktop apps (e.g., DrawCraft to VectorCraft, PrintCraft to PdfCraft), legacy query-string media links (`/media?media=<token>` to `/media/<token>`), and rewrites `/cdn-media/*` to proxy external CDN assets safely avoiding CORS restrictions [frontend/apps/artcraft-website-next/next.config.ts:15-69]().
- **Html Limited Bots**: `htmlLimitedBots: /.*/` forces Next.js to wait for `generateMetadata` execution before streaming responses, ensuring share previews populate correctly for crawlers [frontend/apps/artcraft-website-next/next.config.ts:5-9]().
- **Theme Synchronization Script**: Injected directly into the `<head>` via `RootLayout`, an inline script checks `localStorage` for `"artcraft-theme"` or system preferences to set `data-theme` and `data-intro` attributes before hydration, preventing theme flashing or logo flash frames [frontend/apps/artcraft-website-next/src/app/layout.tsx:97-125]().

```mermaid
graph TD
    A[IncomingRequest] -->|Next.js Router| B[next.config.ts]
    B -->|Redirects| C["Legacy Routes (/apps/drawcraft, /media?media=...)"]
    B -->|Standard Route| E[RootLayout src/app/layout.tsx]
    E -->|Executes Theme Script| F["DOM HTML (data-theme & data-intro)"]
    F --> G[Client Hydration & MotionProvider]
Sources:
- frontend/apps/artcraft-website-next/next.config.ts:15-69
- frontend/apps/artcraft-website-next/src/app/layout.tsx:97-125
```
Sources: [frontend/apps/artcraft-website-next/next.config.ts:1-70](), [frontend/apps/artcraft-website-next/src/app/layout.tsx:97-125]()

---

## 2. Hero Galaxy & WebGL Rendering Engine

The landing hero features an interactive WebGL galaxy (`HeroGalaxy`) implemented via `@react-three/fiber` and Three.js [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy.tsx:1-4](). Showcase cards emerge from a central wordmark along logarithmic spiral arms, scaling, unblurring, and fading as they travel outward [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy.tsx:19-25]().

### Shader Implementation & Performance Budgets
- **Vertex Shader (`CARD_VERT`)**: Evaluates model transformations, bows the plane toward the camera based on `uCurve` and radial distance `d2`, and adds a local cursor warp bulge via `uMouse` and `uSize` [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy.tsx:61-82]().
- **Fragment Shader (`CARD_FRAG`)**: Implements dynamic Poisson-disk sampling for multi-tap pseudo-gaussian blur (`TAPS[12]`) proportional to `uBlur`, chromatic aberration near edges via `uAber`, rounded rectangle signed-distance field (SDF) clipping, and dynamic UI frame rendering [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy.tsx:84-164]().
- **Decode & Culling Budget**: To prevent WebGL context exhaustion, only the sharpest outer cards (`MAX_PLAYING = 8`) maintain active video decoders. Inner or obscured cards pause after a grace period (`CULL_HOLD_S = 1.2`, `PARK_DELAY_MS = 2500`) [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy.tsx:41-50]().

### Tunable Constants Architecture
Tunable parameters are registered through `defineTunables` and can be manipulated live via the dev tuner panel (`TUNER.md`):
- `galaxyLayoutTuner`: Controls arm count, winding turns, track pitch (`rMaxFrac`), birth radius, card density limits, and deduplication thresholds [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy-tunables.ts:9-112]().
- `galaxyMobileTuner`: Overrides layout metrics when viewport megapixels drop below `mobMpx` [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy-tunables.ts:114-187]().
- `galaxyMotionTuner`: Governs idle conveyor speed, scroll scrub velocity, and global rotational velocity [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy-tunables.ts:190-215]().

```mermaid
graph TD
    A[HeroGalaxyComponent] -->|R3F Canvas| B[HeroGalaxyShaderMaterial]
    B -->|Vertex Operations| C[CARD_VERT: uCurve & uWarp]
    B -->|Fragment Operations| D[CARD_FRAG: Poisson Blur & Chromatic Aberration]
    E[TunerStores] -->|galaxyLayoutTuner| A
    E -->|galaxyMotionTuner| A
    F[DecoderBudgetManager] -->|Max 8 Active Decoders| A
Sources:
- frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy.tsx:39-164
- frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy-tunables.ts:9-215
```
Sources: [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy.tsx:1-165](), [frontend/apps/artcraft-website-next/src/components/landing/hero-galaxy-tunables.ts:1-215]()

---

## 3. Progressive Enhancement & Animation Pipeline

The site uses GSAP (GreenSock Animation Platform) and ScrollTrigger for scroll-linked and viewport-entry reveals (`RevealManager`) [frontend/apps/artcraft-website-next/src/components/reveal-manager.tsx:1-29]().

### Reveal Strategy
- **Server-Side Rendered Visibility**: Elements marked with `[data-reveal]` render fully visible in the HTML payload for crawlers and non-JS clients [frontend/apps/artcraft-website-next/src/components/reveal-manager.tsx:23-27]().
- **Client Hydration & GSAP MatchMedia**: Once JavaScript initializes, `RevealManager` registers a matchMedia query for `prefers-reduced-motion: no-preference`, hides elements, and triggers choreographed entry timelines [frontend/apps/artcraft-website-next/src/components/reveal-manager.tsx:30-33]().
- **Choreo & Group Staggering**: `[data-choreo]` elements draw underlying vector rules (`[data-draw-rule]`), corner ticks (`[data-draw-tick]`), and section eyebrows (`[data-draw-eyebrow]`) sequentially upon entering 88% of the viewport [frontend/apps/artcraft-website-next/src/components/reveal-manager.tsx:39-76](). `[data-reveal-group]` elements coordinate staggered child reveals, with hero groups slaved directly to the master `introClock` timeline [frontend/apps/artcraft-website-next/src/components/reveal-manager.tsx:92-123]().

```mermaid
graph TD
    A[DOM Payload Rendered] -->|Fully Visible SSR| B[Client Hydration]
    B --> C{Reduced Motion Pref?}
    C -->|Yes| D[Keep Default Static Visibility]
    C -->|No| E[RevealManager Initialization]
    E -->|GSAP MatchMedia| F[Register ScrollTrigger for data-reveal]
    E -->|Hero Section| G[Bind to introClock Master Timeline]
    F --> H[Animate autoAlpha, y, and blur on Enter]
Sources:
- frontend/apps/artcraft-website-next/src/components/reveal-manager.tsx:23-146
```
Sources: [frontend/apps/artcraft-website-next/src/components/reveal-manager.tsx:1-157]()

---

## 4. Desktop App Releases & Ecosystem

Crafting Apps (`photocraft`, `vectorcraft`, `filmcraft`, `lightcraft`, `pdfcraft`, `effectcraft`, `designcraft`, `figcraft`, `wordcraft`, `soundcraft`, `deckcraft`, `cadcraft`, `gridcraft`) are managed centrally via type-safe release catalogs in `crafting-app-releases.ts` [frontend/apps/artcraft-website-next/src/lib/crafting-app-releases.ts:1-216]().

### Release Data Flow & Assets
- **Release Version Registry**: `CRAFT_APP_RELEASES` maps each `CraftAppSlug` to a `CraftRelease` structure containing version tags, file slugs, and asset lists [frontend/apps/artcraft-website-next/src/lib/crafting-app-releases.ts:38-46,208-216]().
- **Platform Bundles**: Assets are organized into standard groups (`macOS`, `Windows`, `Linux`, `Other`) supporting `.dmg`, `.msi`, `.AppImage`, `.flatpak`, `.deb`, `.rpm`, `.tar.gz`, and portable `.zip` archives [frontend/apps/artcraft-website-next/src/lib/crafting-app-releases.ts:19-198]().
- **OS-Aware Download UI**: `AppGetIt` inspects the visitor's operating system and architecture to surface the recommended download button first, while exposing alternate architectures and checksum files (`SHA256SUMS.txt`) in secondary menus [frontend/apps/artcraft-website-next/src/components/apps/app-sections.tsx:105-180]().

```mermaid
graph TD
    A[CRAFT_APP_RELEASES Registry] -->|App Slug & Version| B[craftRelease Helper]
    B --> C[CRAFT_RELEASE_ASSETS Definitions]
    C -->|macOS Universal| D[AppPlatformDownloads Component]
    C -->|Windows MSI / Portable| D
    C -->|Linux AppImage / Flatpak / Deb / RPM| D
    D -->|Client OS Detection| E[Surface Recommended Binary First]
Sources:
- frontend/apps/artcraft-website-next/src/lib/crafting-app-releases.ts:38-217
- frontend/apps/artcraft-website-next/src/components/apps/app-sections.tsx:105-180
```
Sources: [frontend/apps/artcraft-website-next/src/lib/crafting-app-releases.ts:1-216](), [frontend/apps/artcraft-website-next/src/components/apps/app-sections.tsx:105-281]()

---

## 5. Pricing, Checkout & Campaign Flows

The pricing module (`PricingTable`) handles tier selection, billing cadence toggling (`yearly` vs `monthly`), and Stripe checkout session initialization [frontend/apps/artcraft-website-next/src/components/pricing/pricing-table.tsx:1-128]().

### Checkout State Machine
1. **Unauthenticated User**: Invokes `userSignupSubscriptionCheckout` with referral context attributes captured from cookies (`getReferrer`, `getLandingUrl`, `getReferralUsername`, `getReferralCode`) [frontend/apps/artcraft-website-next/src/components/pricing/pricing-table.tsx:89-115]().
2. **Authenticated User (No Plan)**: Invokes `subscriptionCheckout` for standard subscription initiation [frontend/apps/artcraft-website-next/src/components/pricing/pricing-table.tsx:89, 118]().
3. **Authenticated User (Active Plan)**: Invokes `switchPlan` for seamless Stripe tier migration or redirects to the Stripe customer portal via `getPortalUrl` [frontend/apps/artcraft-website-next/src/components/pricing/pricing-table.tsx:89, 116, 123-128]().

### Campaign Query Parameters
The pricing page (`PricingPage`) parses incoming `searchParams` to support specialized campaign flows, such as the `sd2fakeyou` referral code which dynamically swaps the standard header for the Seedance 2.0 early-access pitch and embedded Vimeo reels [frontend/apps/artcraft-website-next/src/app/pricing/page.tsx:17-38, 101-153]().

```mermaid
graph TD
    A[User Clicks Plan CTA] --> B{User Authenticated?}
    B -->|No| C[userSignupSubscriptionCheckout with Referral Cookies]
    B -->|Yes| D{Active Plan Exists?}
    D -->|No| E[subscriptionCheckout API Call]
    D -->|Yes| F{Same Plan?}
    F -->|Yes| G[No-op / Return]
    F -->|No| H[switchPlan API Call]
    C --> I[Stripe Checkout Redirect URL]
    E --> I
    H --> I
Sources:
- frontend/apps/artcraft-website-next/src/components/pricing/pricing-table.tsx:85-121
```
Sources: [frontend/apps/artcraft-website-next/src/components/pricing/pricing-table.tsx:1-421](), [frontend/apps/artcraft-website-next/src/app/pricing/page.tsx:1-153]()

---

# Page: Other Frontend Apps: dashboard, genhub, desktop-website

# Other Frontend Apps: dashboard, genhub, desktop-website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish-cpu.yml](.github/workflows/docker-publish-cpu.yml)
- [.github/workflows_inactive/ci.yml](.github/workflows_inactive/ci.yml)
- [.sqlx/query-c2ee41eb6bc1a6a551411998155423142411010f298f0815eacc7d9c3138bdd8.json](.sqlx/query-c2ee41eb6bc1a6a551411998155423142411010f298f0815eacc7d9c3138bdd8.json)
- [AGENTS.md](AGENTS.md)
- [build/service_cpu.Dockerfile](build/service_cpu.Dockerfile)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/list.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/list.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/mod.rs](crates/api_clients/artcraft/artcraft_api_defs/src/moderation/top_spenders/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/user_spend_events/list_top_spenders_for_window.rs](crates/schema/database/mysql_queries/src/queries/user_spend_events/list_top_spenders_for_window.rs)
- [crates/schema/database/mysql_queries/src/queries/user_spend_events/mod.rs](crates/schema/database/mysql_queries/src/queries/user_spend_events/mod.rs)
- [crates/service/job/user_spend_analytics_job/src/job/backfill_user_summaries.rs](crates/service/job/user_spend_analytics_job/src/job/backfill_user_summaries.rs)
- [crates/service/web/storyteller_web/src/docs/api_doc.rs](crates/service/web/storyteller_web/src/docs/api_doc.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs](crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs)
- [frontend/.gitignore](frontend/.gitignore)
- [frontend/apps/artcraft-dashboard/public/artcraft-icon.svg](frontend/apps/artcraft-dashboard/public/artcraft-icon.svg)
- [frontend/apps/artcraft-dashboard/src/App.tsx](frontend/apps/artcraft-dashboard/src/App.tsx)
- [frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts](frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts)
- [frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx](frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx)
- [frontend/apps/artcraft-dashboard/src/components/app-sidebar.tsx](frontend/apps/artcraft-dashboard/src/components/app-sidebar.tsx)
- [frontend/apps/artcraft-dashboard/src/components/nav-main.tsx](frontend/apps/artcraft-dashboard/src/components/nav-main.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx](frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx](frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx](frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx](frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx)
- [frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx](frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx)
- [frontend/apps/artcraft-desktop-website/index.html](frontend/apps/artcraft-desktop-website/index.html)
- [frontend/apps/artcraft-desktop-website/netlify.toml](frontend/apps/artcraft-desktop-website/netlify.toml)
- [frontend/apps/artcraft-desktop-website/package.json](frontend/apps/artcraft-desktop-website/package.json)
- [frontend/apps/artcraft-desktop-website/public/artcraft-icon.svg](frontend/apps/artcraft-desktop-website/public/artcraft-icon.svg)
- [frontend/apps/artcraft-desktop-website/public/images/artcraft-desktop-screenshot.jpg](frontend/apps/artcraft-desktop-website/public/images/artcraft-desktop-screenshot.jpg)
- [frontend/apps/artcraft-desktop-website/public/images/og-image.png](frontend/apps/artcraft-desktop-website/public/images/og-image.png)
- [frontend/apps/artcraft-desktop-website/src/styles.css](frontend/apps/artcraft-desktop-website/src/styles.css)
- [frontend/apps/artcraft-desktop-website/vite.config.ts](frontend/apps/artcraft-desktop-website/vite.config.ts)
- [frontend/apps/artcraft-webapp/src/config/github_download_links.ts](frontend/apps/artcraft-webapp/src/config/github_download_links.ts)
- [frontend/apps/artcraft-website-next/src/lib/download-links.ts](frontend/apps/artcraft-website-next/src/lib/download-links.ts)
- [frontend/apps/genhub/index.html](frontend/apps/genhub/index.html)
- [frontend/apps/genhub/package.json](frontend/apps/genhub/package.json)
- [frontend/apps/genhub/src/app/app.tsx](frontend/apps/genhub/src/app/app.tsx)
- [frontend/apps/genhub/src/components/ui/button.tsx](frontend/apps/genhub/src/components/ui/button.tsx)
- [frontend/apps/genhub/src/components/ui/select.tsx](frontend/apps/genhub/src/components/ui/select.tsx)
- [frontend/apps/genhub/src/components/ui/tabs.tsx](frontend/apps/genhub/src/components/ui/tabs.tsx)
- [frontend/apps/genhub/src/main.tsx](frontend/apps/genhub/src/main.tsx)
- [frontend/apps/genhub/src/styles.css](frontend/apps/genhub/src/styles.css)
- [frontend/apps/genhub/tsconfig.app.json](frontend/apps/genhub/tsconfig.app.json)
- [frontend/apps/genhub/tsconfig.json](frontend/apps/genhub/tsconfig.json)
- [frontend/apps/genhub/vite.config.ts](frontend/apps/genhub/vite.config.ts)
- [frontend/libs/components/help-menu/src/lib/help-menu-store.ts](frontend/libs/components/help-menu/src/lib/help-menu-store.ts)
- [frontend/libs/components/help-menu/src/lib/help-menu.tsx](frontend/libs/components/help-menu/src/lib/help-menu.tsx)
- [frontend/libs/components/help-menu/tsconfig.json](frontend/libs/components/help-menu/tsconfig.json)
- [frontend/libs/components/help-menu/tsconfig.lib.json](frontend/libs/components/help-menu/tsconfig.lib.json)
- [frontend/libs/components/toaster/vite.config.ts](frontend/libs/components/toaster/vite.config.ts)
- [frontend/libs/markdown-content/NEWS_POSTS.md](frontend/libs/markdown-content/NEWS_POSTS.md)
- [frontend/libs/markdown-content/src/lib/content/news/welcome.md](frontend/libs/markdown-content/src/lib/content/news/welcome.md)
- [frontend/libs/markdown-content/src/lib/content/news/world-models-for-film.md](frontend/libs/markdown-content/src/lib/content/news/world-models-for-film.md)
- [frontend/libs/markdown-content/src/lib/pages/NewsIndex.tsx](frontend/libs/markdown-content/src/lib/pages/NewsIndex.tsx)
- [frontend/libs/markdown-content/src/lib/pages/NewsPost.tsx](frontend/libs/markdown-content/src/lib/pages/NewsPost.tsx)
- [frontend/libs/markdown-content/src/lib/utils/markdown.ts](frontend/libs/markdown-content/src/lib/utils/markdown.ts)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/tsconfig.json](frontend/tsconfig.json)

</details>



This page documents the secondary frontend applications and shared content libraries residing within the `frontend/` workspace [AGENTS.md:34-40]() of the `artcraft-services` repository. These applications complement the main browser webapp (`artcraft-webapp`) and primary public site (`artcraft-website-next`) by providing administrative moderation tools, community gallery experiences, desktop-focused landing pages, and a shared markdown publishing library.

---

## 1. `artcraft-dashboard`: Admin SPA Architecture & Moderation Flow

The `artcraft-dashboard` application is an administrative Single Page Application (SPA) designed for staff moderators, support agents, and finance operations. It interfaces directly with backend moderation routes [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:60-66]() and data contracts defined in the API definitions crate [crates/api_clients/artcraft/artcraft_api_defs/src/moderation/mod.rs:1-12]().

### Architecture & Key Views
The dashboard relies on a modular set of pages and layout components:
- **App Shell & Navigation**: Orchestrated through `App.tsx` [frontend/apps/artcraft-dashboard/src/App.tsx]() with a sidebar component (`app-sidebar.tsx`) and navigation controls (`nav-main.tsx`).
- **User Profiles & Billing**: `UserProfile.tsx` [frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx]() and `UserBillingSection.tsx` [frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx]() render user metadata, Stripe customer IDs, feature flags, and wallet ledger details.
- **Spend Tracking & Analytics**: `UserSpendHistory.tsx` [frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx](), `UserSpendSummary.tsx` [frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx](), `SpendEvents.tsx` [frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx](), and `ReengagementList.tsx` [frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx]() query spend summaries, event logs, and identify churn risks.
- **API Client Layer**: `ModerationApi.ts` [frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts]() wraps HTTP calls to moderation endpoints such as top spenders [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs](), user lookups [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user/moderator_user_lookup_handler.rs](), debug logs [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/debug_logs/moderation_list_all_debug_logs_handler.rs](), and feature flag editors [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_feature_flags/moderator_edit_user_feature_flags_handler.rs]().

```mermaid
graph TD
    DashboardApp["Frontend SPA: App.tsx"] --> Nav["Navigation: app-sidebar.tsx"]
    DashboardApp --> ModApi["API Client: ModerationApi.ts"]
    ModApi --> BackendRoutes["Backend: add_moderator_routes"]
    
    BackendRoutes --> UserLookups["User Lookups & Wallets"]
    BackendRoutes --> SpendAnalytics["Spend Analytics & Reengagement"]
    BackendRoutes --> StaffAudit["Staff Audit Logs & Bans"]

    subgraph "Dashboard Pages"
        UserProfile["UserProfile.tsx"]
        SpendHistory["UserSpendHistory.tsx"]
        Reengagement["ReengagementList.tsx"]
        SpendEvents["SpendEvents.tsx"]
    end

    DashboardApp --> UserProfile
    DashboardApp --> SpendHistory
    DashboardApp --> Reengagement
    DashboardApp --> SpendEvents
```

Sources: `frontend/apps/artcraft-dashboard/src/App.tsx` [frontend/apps/artcraft-dashboard/src/App.tsx](), `frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts` [frontend/apps/artcraft-dashboard/src/api/ModerationApi.ts](), `crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs` [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs](), `frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx` [frontend/apps/artcraft-dashboard/src/pages/UserProfile.tsx](), `frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx` [frontend/apps/artcraft-dashboard/src/components/UserBillingSection.tsx](), `frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx` [frontend/apps/artcraft-dashboard/src/pages/UserSpendHistory.tsx](), `frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx` [frontend/apps/artcraft-dashboard/src/pages/UserSpendSummary.tsx](), `frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx` [frontend/apps/artcraft-dashboard/src/pages/SpendEvents.tsx](), `frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx` [frontend/apps/artcraft-dashboard/src/pages/ReengagementList.tsx](), `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/top_spenders/moderator_list_top_spenders_handler.rs](), `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user/moderator_user_lookup_handler.rs` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user/moderator_user_lookup_handler.rs](), `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/debug_logs/moderation_list_all_debug_logs_handler.rs` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/debug_logs/moderation_list_all_debug_logs_handler.rs](), `crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_feature_flags/moderator_edit_user_feature_flags_handler.rs` [crates/service/web/storyteller_web/src/http_server/endpoints/moderation/user_feature_flags/moderator_edit_user_feature_flags_handler.rs]()

---

## 2. `genhub`: Community Gallery Application

`genhub` is a specialized frontend application located at `frontend/apps/genhub/` [frontend/apps/genhub/package.json:1-26]() focused on community-driven generation sharing, showcasing public creations, and interactive gallery curation.

### Configuration & Dependencies
- Built using Vite [frontend/apps/genhub/vite.config.ts]() and styled with Tailwind CSS (supporting Tailwind v4 and modern CSS features) [frontend/apps/genhub/package.json:6-25]().
- Integrates UI primitives from Radix UI (`radix-ui`), command menus (`cmdk`), masonry grids (`react-masonry-css`), and resizable panels (`react-resizable-panels`) [frontend/apps/genhub/package.json:15-18]().
- Relies on `react-helmet-async` for head tag and SEO management across community feeds [frontend/apps/genhub/package.json:15]().

```mermaid
graph TD
    GenHubApp["GenHub Application Workspace: apps/genhub/"] --> ViteConfig["Build: vite.config.ts"]
    GenHubApp --> PackageDeps["Dependencies: package.json"]
    
    PackageDeps --> Styling["Tailwind CSS v4 & PostCSS"]
    PackageDeps --> Layout["Components: react-masonry-css & react-resizable-panels"]
    PackageDeps --> UIPrims["Primitives: radix-ui & cmdk"]
```

Sources: `frontend/apps/genhub/package.json` [frontend/apps/genhub/package.json](), `frontend/apps/genhub/vite.config.ts` [frontend/apps/genhub/vite.config.ts]()

---

## 3. `desktop-website` & `video-info-website`: Static Landing Sites

The monorepo contains dedicated static and lightweight sites under `frontend/apps/` designed for specific distribution channels and informational campaigns:

- **`artcraft-desktop-website`**: A Vite-powered static landing page (`desktop.getartcraft.com`) [AGENTS.md:37]() configured with Netlify deployment (`netlify.toml`) [frontend/apps/artcraft-desktop-website/netlify.toml](). It showcases desktop application screenshots (`artcraft-desktop-screenshot.jpg`) [frontend/apps/artcraft-desktop-website/public/images/artcraft-desktop-screenshot.jpg]() and brand assets.
- **`video-info-website`**: An informational micro-site structured as an Nx workspace project [frontend/tsconfig.json:46]() targeting video capabilities and metadata overviews.

```mermaid
graph TD
    DesktopApp["Desktop Website: apps/artcraft-desktop-website"] --> ViteBuild["Vite Build: vite.config.ts"]
    DesktopApp --> NetlifyDeploy["Netlify Config: netlify.toml"]
    
    VideoInfo["Video Info Website: apps/video-info-website"] --> WorkspaceRef["Nx TsConfig Reference: tsconfig.json"]
```

Sources: `frontend/apps/artcraft-desktop-website/netlify.toml` [frontend/apps/artcraft-desktop-website/netlify.toml](), `frontend/tsconfig.json:46` [frontend/tsconfig.json:46](), `frontend/apps/artcraft-desktop-website/public/images/artcraft-desktop-screenshot.jpg` [frontend/apps/artcraft-desktop-website/public/images/artcraft-desktop-screenshot.jpg](), `frontend/apps/artcraft-desktop-website/vite.config.ts` [frontend/apps/artcraft-desktop-website/vite.config.ts]()

---

## 4. `markdown-content` Library: Articles, News, and Rendering Pipeline

The shared TypeScript library `frontend/libs/markdown-content` powers blog posts, news announcements, tutorials, and documentation across multiple frontend apps.

### Core Architecture & File Structure
- **Index and Post Views**: `NewsIndex.tsx` lists available articles, while `NewsPost.tsx` [frontend/libs/markdown-content/src/lib/pages/NewsPost.tsx]() renders individual markdown entries with frontmatter parsing.
- **Utility Parser**: `markdown.ts` [frontend/libs/markdown-content/src/lib/utils/markdown.ts]() handles markdown-to-HTML transformation and custom token replacement (such as embedded YouTube tags `@youtube(...)` or local asset references).
- **Content Library**: Articles such as `world-models-for-film.md` [frontend/libs/markdown-content/src/lib/content/news/world-models-for-film.md]() combine structured frontmatter (`title`, `abstract`, `date`) with rich technical narratives and visual embeds.

```mermaid
graph TD
    MarkdownLib["Markdown Content Library: libs/markdown-content"] --> IndexPage["Index View: NewsIndex.tsx"]
    MarkdownLib --> PostPage["Post View: NewsPost.tsx"]
    MarkdownLib --> ParserUtil["Parser Utility: markdown.ts"]
    
    ParserUtil --> ContentFiles["Markdown Files: world-models-for-film.md"]
    PostPage --> ContentFiles
```

Sources: `frontend/libs/markdown-content/src/lib/pages/NewsPost.tsx` [frontend/libs/markdown-content/src/lib/pages/NewsPost.tsx](), `frontend/libs/markdown-content/src/lib/utils/markdown.ts` [frontend/libs/markdown-content/src/lib/utils/markdown.ts](), `frontend/libs/markdown-content/src/lib/content/news/world-models-for-film.md` [frontend/libs/markdown-content/src/lib/content/news/world-models-for-film.md]()

---

# Page: Shared Rust Libraries

# Shared Rust Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/lib/data/primitives/Cargo.toml](crates/lib/data/primitives/Cargo.toml)
- [crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs](crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs)
- [crates/lib/data/primitives/src/iterators/mod.rs](crates/lib/data/primitives/src/iterators/mod.rs)
- [crates/lib/data/primitives/src/lazy_any_option_true.rs](crates/lib/data/primitives/src/lazy_any_option_true.rs)
- [crates/lib/data/primitives/src/lib.rs](crates/lib/data/primitives/src/lib.rs)
- [crates/lib/data/primitives/src/numerics/i32_to_u32_zero_clamped.rs](crates/lib/data/primitives/src/numerics/i32_to_u32_zero_clamped.rs)
- [crates/lib/data/primitives/src/numerics/mod.rs](crates/lib/data/primitives/src/numerics/mod.rs)
- [crates/lib/data/primitives/src/numerics/remap_range_f64.rs](crates/lib/data/primitives/src/numerics/remap_range_f64.rs)
- [crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs](crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs)
- [crates/lib/data/primitives/src/numerics/u64_to_u32_saturating.rs](crates/lib/data/primitives/src/numerics/u64_to_u32_saturating.rs)
- [crates/lib/data/primitives/src/optional_false_to_none.rs](crates/lib/data/primitives/src/optional_false_to_none.rs)
- [crates/lib/data/primitives/src/str/first_letter_uppercase.rs](crates/lib/data/primitives/src/str/first_letter_uppercase.rs)
- [crates/lib/data/primitives/src/str/mod.rs](crates/lib/data/primitives/src/str/mod.rs)
- [crates/lib/users/src/username/generate_random_username.rs](crates/lib/users/src/username/generate_random_username.rs)
- [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs](crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs)
- [includes/binary_includes/usernames/atoms/username_adjectives.txt](includes/binary_includes/usernames/atoms/username_adjectives.txt)
- [includes/binary_includes/usernames/atoms/username_nouns.txt](includes/binary_includes/usernames/atoms/username_nouns.txt)
- [includes/binary_includes/usernames/atoms/username_nouns_animals.txt](includes/binary_includes/usernames/atoms/username_nouns_animals.txt)

</details>



The purpose of this page is to provide a high-level overview of the shared Rust libraries and supporting utility crates under `crates/lib/` and related directories that underpin all services within the `artcraft-services` monorepo. These libraries encapsulate primitive converters, data structures, media processing pipelines, input validations, and configuration frameworks used across the backend monolith and background workers.

This is a parent page. For detailed technical specifications, see the child pages:
- [Core Utilities & Primitives](#8.1)
- [Media, Files & Input Validation](#8.2)

---

## 1. Overview of Shared Infrastructure

The monorepo's shared Rust codebase is modularized to prevent circular dependencies while providing uniform logic for core application needs. Crates inside `crates/lib/` and associated domain folders handle low-level data primitives, user handling, file validation, configuration resolution, and environment setup. 

To bridge natural language concepts to their concrete implementations, the following diagrams map overarching system responsibilities to code entities.

```mermaid
graph TD
    CoreUtils[""Core Utilities & Primitives""] --> PrimitivesCrate[""crates/lib/data/primitives/src/lib.rs""]
    CoreUtils --> Iterators[""primitives::iterators""]
    CoreUtils --> Numerics[""primitives::numerics""]
    
    subgraph NaturalLanguageSpace
        CoreUtils
    end
    
    subgraph CodeEntitySpace
        PrimitivesCrate
        Iterators
        Numerics
    end
```
Sources: [crates/lib/data/primitives/src/lib.rs:1-31](), [crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs:1-12](), [crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs:1-11]()

---

## 2. Core Utilities & Primitives

The core utilities crate (`primitives`) provides foundational data type transformations, numeric clamping, and iteration helpers. It is designed to be dependency-light so it can be safely embedded in low-level modules and database queries [crates/lib/data/primitives/Cargo.toml:19-29](). For example, `primitives::numerics` contains utilities like `u64_to_i32_saturating` [crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs:4]() for safe type conversions, and `primitives::iterators` includes `iterate_trimmed_lines_without_comments` [crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs:5]() for parsing configuration files.

For comprehensive coverage of primitive wrappers, file system helpers, URL configuration utilities, environment bootstrap routines (`easyenv`, `bootstrap`), caching primitives, and concurrency models, refer to [Core Utilities & Primitives](#8.1).

```mermaid
graph TD
    MediaVal[""Media & Input Validation""] --> UsernameVal[""validate_username""]
    MediaVal --> UsernameGen[""generate_random_username""]
    MediaVal --> AdjectivesFile[""username_adjectives.txt""]
    MediaVal --> NounsFile[""username_nouns.txt""]
    MediaVal --> AnimalNounsFile[""username_nouns_animals.txt""]
    
    subgraph NaturalLanguageSpace
        MediaVal
    end
    
    subgraph CodeEntitySpace
        UsernameVal[""crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs""]
        UsernameGen[""crates/lib/users/src/username/generate_random_username.rs""]
        AdjectivesFile[""includes/binary_includes/usernames/atoms/username_adjectives.txt""]
        NounsFile[""includes/binary_includes/usernames/atoms/username_nouns.txt""]
        AnimalNounsFile[""includes/binary_includes/usernames/atoms/username_nouns_animals.txt""]
    end
```
Sources: [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:1-65](), [crates/lib/users/src/username/generate_random_username.rs:1-32](), [includes/binary_includes/usernames/atoms/username_adjectives.txt:1-5](), [includes/binary_includes/usernames/atoms/username_nouns.txt:1-5](), [includes/binary_includes/usernames/atoms/username_nouns_animals.txt:1-5]()

---

## 3. Media, Files & Input Validation

The validation and media pipeline subsystems manage binary file asset verification, MIME type checking, video/image transcoding hooks (`ffmpeg_utils`), and user input hygiene (including text profanity and reserved-prefix checks). 

Username validation logic, implemented in `validate_username` [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:37](), enforces strict length constraints (e.g., `USERNAME_MAX_LENGTH` [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:5]()) and guards against collision with internal entity ID prefixes (such as `user_`, `wallet_`, `cus_`, and `m_`) [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:7-35](). Random onboarding username generators, found in `generate_random_username` [crates/lib/users/src/username/generate_random_username.rs:31](), stitch together curated dictionaries of adjectives and animal nouns from binary assets [crates/lib/users/src/username/generate_random_username.rs:10-27](). These dictionaries are loaded from files like `username_adjectives.txt` [crates/lib/users/src/username/generate_random_username.rs:10](), `username_nouns.txt` [crates/lib/users/src/username/generate_random_username.rs:11](), and `username_nouns_animals.txt` [crates/lib/users/src/username/generate_random_username.rs:12]().

For deeper documentation on image/video processing, MIME dictionaries, and slur/latin checks, see [Media, Files & Input Validation](#8.2).

Sources: [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:1-65](), [crates/lib/users/src/username/generate_random_username.rs:1-42]()

---

# Page: Core Utilities & Primitives

# Core Utilities & Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cranky.toml](Cranky.toml)
- [crates/lib/caching/memory_caching/Cargo.toml](crates/lib/caching/memory_caching/Cargo.toml)
- [crates/lib/caching/memory_caching/src/arc_sieve.rs](crates/lib/caching/memory_caching/src/arc_sieve.rs)
- [crates/lib/caching/memory_caching/src/arc_ttl_sieve.rs](crates/lib/caching/memory_caching/src/arc_ttl_sieve.rs)
- [crates/lib/caching/memory_caching/src/lib.rs](crates/lib/caching/memory_caching/src/lib.rs)
- [crates/lib/caching/memory_caching/src/multi_item_ttl_cache.rs](crates/lib/caching/memory_caching/src/multi_item_ttl_cache.rs)
- [crates/lib/caching/memory_caching/src/single_item_ttl_cache.rs](crates/lib/caching/memory_caching/src/single_item_ttl_cache.rs)
- [crates/lib/caching/redis_caching/Cargo.toml](crates/lib/caching/redis_caching/Cargo.toml)
- [crates/lib/caching/redis_caching/src/lib.rs](crates/lib/caching/redis_caching/src/lib.rs)
- [crates/lib/data/primitives/Cargo.toml](crates/lib/data/primitives/Cargo.toml)
- [crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs](crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs)
- [crates/lib/data/primitives/src/iterators/mod.rs](crates/lib/data/primitives/src/iterators/mod.rs)
- [crates/lib/data/primitives/src/lazy_any_option_true.rs](crates/lib/data/primitives/src/lazy_any_option_true.rs)
- [crates/lib/data/primitives/src/lib.rs](crates/lib/data/primitives/src/lib.rs)
- [crates/lib/data/primitives/src/numerics/i32_to_u32_zero_clamped.rs](crates/lib/data/primitives/src/numerics/i32_to_u32_zero_clamped.rs)
- [crates/lib/data/primitives/src/numerics/mod.rs](crates/lib/data/primitives/src/numerics/mod.rs)
- [crates/lib/data/primitives/src/numerics/remap_range_f64.rs](crates/lib/data/primitives/src/numerics/remap_range_f64.rs)
- [crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs](crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs)
- [crates/lib/data/primitives/src/numerics/u64_to_u32_saturating.rs](crates/lib/data/primitives/src/numerics/u64_to_u32_saturating.rs)
- [crates/lib/data/primitives/src/optional_false_to_none.rs](crates/lib/data/primitives/src/optional_false_to_none.rs)
- [crates/lib/data/primitives/src/str/first_letter_uppercase.rs](crates/lib/data/primitives/src/str/first_letter_uppercase.rs)
- [crates/lib/data/primitives/src/str/mod.rs](crates/lib/data/primitives/src/str/mod.rs)
- [crates/lib/easyenv/src/error.rs](crates/lib/easyenv/src/error.rs)
- [crates/lib/easyenv/src/lib.rs](crates/lib/easyenv/src/lib.rs)
- [crates/lib/easyenv/src/tests_common.rs](crates/lib/easyenv/src/tests_common.rs)
- [crates/lib/easyenv/src/types/boolean.rs](crates/lib/easyenv/src/types/boolean.rs)
- [crates/lib/easyenv/src/types/duration.rs](crates/lib/easyenv/src/types/duration.rs)
- [crates/lib/easyenv/src/types/mod.rs](crates/lib/easyenv/src/types/mod.rs)
- [crates/lib/easyenv/src/types/num.rs](crates/lib/easyenv/src/types/num.rs)
- [crates/lib/easyenv/src/types/pathbuf.rs](crates/lib/easyenv/src/types/pathbuf.rs)
- [crates/lib/easyenv/src/types/string.rs](crates/lib/easyenv/src/types/string.rs)
- [crates/lib/files/filesys/Cargo.toml](crates/lib/files/filesys/Cargo.toml)
- [crates/lib/files/filesys/src/file_lines/iterate_file_lines.rs](crates/lib/files/filesys/src/file_lines/iterate_file_lines.rs)
- [crates/lib/files/filesys/src/file_lines/iterate_trimmed_file_lines_without_comments.rs](crates/lib/files/filesys/src/file_lines/iterate_trimmed_file_lines_without_comments.rs)
- [crates/lib/files/filesys/src/file_lines/mod.rs](crates/lib/files/filesys/src/file_lines/mod.rs)
- [crates/lib/files/filesys/src/is_filesystem_full_error.rs](crates/lib/files/filesys/src/is_filesystem_full_error.rs)
- [crates/lib/files/filesys/src/lib.rs](crates/lib/files/filesys/src/lib.rs)
- [crates/lib/files/filesys/src/rename_across_devices.rs](crates/lib/files/filesys/src/rename_across_devices.rs)
- [crates/lib/storyteller_root/src/lib.rs](crates/lib/storyteller_root/src/lib.rs)
- [crates/lib/storyteller_root/src/paths/env_get_path.rs](crates/lib/storyteller_root/src/paths/env_get_path.rs)
- [crates/lib/storyteller_root/src/paths/mod.rs](crates/lib/storyteller_root/src/paths/mod.rs)
- [crates/lib/storyteller_root/src/paths/seed_tool_data_root.rs](crates/lib/storyteller_root/src/paths/seed_tool_data_root.rs)
- [crates/lib/storyteller_root/src/paths/storyteller_frontend_root.rs](crates/lib/storyteller_root/src/paths/storyteller_frontend_root.rs)
- [crates/lib/storyteller_root/src/paths/storyteller_ml_root.rs](crates/lib/storyteller_root/src/paths/storyteller_ml_root.rs)
- [crates/lib/storyteller_root/src/paths/storyteller_root.rs](crates/lib/storyteller_root/src/paths/storyteller_root.rs)
- [crates/lib/storyteller_root/src/paths/storyteller_rust_root.rs](crates/lib/storyteller_root/src/paths/storyteller_rust_root.rs)
- [crates/lib/url_config/src/lib.rs](crates/lib/url_config/src/lib.rs)
- [crates/lib/url_config/src/third_party_url_redirector.rs](crates/lib/url_config/src/third_party_url_redirector.rs)
- [crates/lib/users/src/username/generate_random_username.rs](crates/lib/users/src/username/generate_random_username.rs)
- [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs](crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs)
- [crates/service/web/storyteller_web/src/util/mod.rs](crates/service/web/storyteller_web/src/util/mod.rs)
- [crates/service/web/storyteller_web/src/util/title_to_url_slug.rs](crates/service/web/storyteller_web/src/util/title_to_url_slug.rs)
- [includes/binary_includes/usernames/atoms/username_adjectives.txt](includes/binary_includes/usernames/atoms/username_adjectives.txt)
- [includes/binary_includes/usernames/atoms/username_nouns.txt](includes/binary_includes/usernames/atoms/username_nouns.txt)
- [includes/binary_includes/usernames/atoms/username_nouns_animals.txt](includes/binary_includes/usernames/atoms/username_nouns_animals.txt)

</details>



This page documents the core utility libraries and foundational primitives located under `crates/lib/` and utility modules within `crates/service/web/storyteller_web/src/util/`. These primitives underpin all Rust backend services, CLI tools, and background workers by providing robust abstractions for filesystem operations, strongly-typed environment configuration, workspace path resolution, URL redirection, and string/numeric transformations.

---

## 1. Primitives Library (`primitives`)

The `primitives` crate encapsulates converters, formatters, and utility functions operating on Rust's core primitive types (`bool`, `str`, numeric types). It enforces strict compile-time safety by forbidding private interfaces and unchecked operations (`[crates/lib/data/primitives/src/lib.rs:7-9]()`).

### Key Modules and Data Flows

- **`truncate_str`**: Safely truncates UTF-8 string slices to a maximum character/byte length without splitting multi-byte characters (`[crates/lib/data/primitives/src/lib.rs:30]()`).
- **`trim_or_empty`**: Normalizes whitespace or collapses empty values (`[crates/lib/data/primitives/src/lib.rs:29]()`).
- **Numerics & Iterators**: Provides range-mapping utilities like `remap_range_f64` (`[crates/lib/data/primitives/src/numerics/remap_range_f64.rs]()`), saturating numeric conversions (`u64_to_i32_saturating` (`[crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs]()`)), and trimmed-line iteration (`iterate_trimmed_lines_without_comments` (`[crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs]()`)).

```mermaid
graph TD
    InputString["Incoming String Slice"] --> TruncateModule["primitives::truncate_str"]
    TruncateModule --> SafeOutput["Safe UTF-8 Slice"]
    
    NumericInput["Raw Numeric Type"] --> SatisModule["primitives::numerics (e.g. u64_to_i32_saturating)"]
    SatisModule --> ClampedOutput["Clamped Numeric Value"]

    sub5["crates/lib/data/primitives/src/lib.rs:1-32"]
```
*Sources: `crates/lib/data/primitives/src/lib.rs:1-32`, `crates/lib/data/primitives/src/numerics/remap_range_f64.rs`(), `crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs`(), `crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs`()*

---

## 2. Filesystem Operations (`filesys`)

The `filesys` crate simplifies common filesystem interactions, file checks, line-by-line file iteration, and robust file renaming across physical boundaries (`[crates/lib/files/filesys/src/lib.rs:1-36]()`).

### Cross-Device Renaming Implementation

Standard filesystem renames (`std::fs::rename`) fail on Linux when moving files across physical storage devices (returning `EXDEV`, error code `18`) (`[crates/lib/files/filesys/src/rename_across_devices.rs:47]()`). The `filesys::rename_across_devices` function intercepts this error, falls back to an explicit copy followed by deletion, and validates byte counts to detect full storage volumes (`[crates/lib/files/filesys/src/rename_across_devices.rs:36-81]()`).

```mermaid
graph TD
    Start["Call rename_across_devices(from, to)"] --> TryRename["std::fs::rename(from, to)"]
    TryRename -- "Success" --> ReturnOk["Return Ok(())"]
    TryRename -- "EXDEV / Cross-Device Error" --> CheckSpace["Check if Filesystem Full"]
    CheckSpace -- "Full" --> ErrStorage["Err(RenameError::StorageFull)"]
    CheckSpace -- "Not Full" --> DoCopy["std::fs::copy(from, to)"]
    DoCopy --> VerifyBytes["Compare num_bytes_copied == original_file_size"]
    VerifyBytes -- "Mismatch / Full" --> ErrStorage
    VerifyBytes -- "Match" --> RemoveSrc["std::fs::remove_file(from)"]
    RemoveSrc --> ReturnOk

    sub5["crates/lib/files/filesys/src/rename_across_devices.rs:36-81"]
```
*Sources: `crates/lib/files/filesys/src/rename_across_devices.rs:36-81`(), `crates/lib/files/filesys/src/lib.rs:1-37`()*

---

## 3. Environment Configuration (`easyenv` & `server_environment`)

The `easyenv` crate bridges applications and their runtime environment variables, enabling strongly-typed configuration loading and default-file cascading (`[crates/lib/easyenv/src/lib.rs:1-68]()`).

### Supported Getters
- **Booleans**: `get_env_bool_optional`, `get_env_bool_or_default`, `get_env_bool_required` (`[crates/lib/easyenv/src/lib.rs:42-44]()`). These are defined in `crates/lib/easyenv/src/types/boolean.rs`().
- **Durations**: `get_env_duration_seconds_optional`, `get_env_duration_seconds_or_default` (`[crates/lib/easyenv/src/lib.rs:45-47]()`). These are defined in `crates/lib/easyenv/src/types/duration.rs`().
- **Numerics**: `get_env_num`, `try_get_env_num_optional` (`[crates/lib/easyenv/src/lib.rs:48-49]()`). These are defined in `crates/lib/easyenv/src/types/num.rs`().
- **PathBufs**: `get_env_pathbuf_optional`, `get_env_pathbuf_or_default`, `get_env_pathbuf_required` (`[crates/lib/easyenv/src/lib.rs:50-52]()`). These are defined in `crates/lib/easyenv/src/types/pathbuf.rs`().
- **Strings**: `get_env_string_optional`, `get_env_string_or_default`, `get_env_string_required` (`[crates/lib/easyenv/src/lib.rs:53-55]()`). These are defined in `crates/lib/easyenv/src/types/string.rs`().

*Sources: `crates/lib/easyenv/src/lib.rs:1-68`(), `crates/lib/easyenv/src/types/boolean.rs`(), `crates/lib/easyenv/src/types/duration.rs`(), `crates/lib/easyenv/src/types/num.rs`(), `crates/lib/easyenv/src/types/pathbuf.rs`(), `crates/lib/easyenv/src/types/string.rs`()*

---

## 4. Workspace Root Resolution (`storyteller_root`)

The `storyteller_root` library resolves absolute paths to monorepo workspace subdirectories (`storyteller_rust_root`, `storyteller_frontend_root`, `storyteller_ml_root`) at runtime, inspecting environment variables or traversing parent directories to locate workspace markers (`[crates/lib/storyteller_root/src/lib.rs:1-20]()`).
Specifically, it provides functions like `storyteller_root` (`[crates/lib/storyteller_root/src/paths/storyteller_root.rs]()`), `storyteller_frontend_root` (`[crates/lib/storyteller_root/src/paths/storyteller_frontend_root.rs]()`), `storyteller_rust_root` (`[crates/lib/storyteller_root/src/paths/storyteller_rust_root.rs]()`), and `storyteller_ml_root` (`[crates/lib/storyteller_root/src/paths/storyteller_ml_root.rs]()`). These functions often rely on `env_get_path` (`[crates/lib/storyteller_root/src/paths/env_get_path.rs]()`) to retrieve paths from environment variables.

*Sources: `crates/lib/storyteller_root/src/lib.rs:1-20`(), `crates/lib/storyteller_root/src/paths/storyteller_root.rs`(), `crates/lib/storyteller_root/src/paths/storyteller_frontend_root.rs`(), `crates/lib/storyteller_root/src/paths/storyteller_rust_root.rs`(), `crates/lib/storyteller_root/src/paths/storyteller_ml_root.rs`(), `crates/lib/storyteller_root/src/paths/env_get_path.rs`()*

---

## 5. URL Configuration & Redirects (`url_config`)

The `url_config` crate manages third-party service callbacks, OAuth redirects, and payment gateways (such as Stripe Checkout) across different runtime environments (`[crates/lib/url_config/src/third_party_url_redirector.rs:10-17]()`).

### `ThirdPartyUrlRedirector`

The `ThirdPartyUrlRedirector` struct evaluates incoming HTTP request headers, extracts the host, and maps development or production domains to their respective frontend endpoints (`[crates/lib/url_config/src/third_party_url_redirector.rs:17-76]()`). It handles specific domain mappings for `fakeyou.com`, `storyteller.io`, and `storyteller.ai` across `Production` and `Development` environments. For `Development` on `localhost`, it adjusts the port for the redirect (`[crates/lib/url_config/src/third_party_url_redirector.rs:43-64]()`).

```mermaid
graph TD
    Req["Incoming HttpRequest"] --> ExtHost["get_request_host(http_request)"]
    ExtHost --> MatchEnv{"ServerEnvironment"}
    MatchEnv -- "Production" --> ProdMap["Map api.fakeyou.com -> fakeyou.com, api.storyteller.io -> storyteller.io, api.storyteller.ai -> storyteller.ai"]
    MatchEnv -- "Development" --> DevMap["Map api.dev.fakeyou.com -> dev.fakeyou.com, api.dev.storyteller.io -> dev.storyteller.io, api.dev.storyteller.ai -> dev.storyteller.ai, localhost:PORT -> localhost:PORT+1000"]
    ProdMap --> BuildURL["Uri::builder().scheme(https).authority(target).build()"]
    DevMap --> BuildURL
    BuildURL --> ReturnURL["Return Result<String, Error>"]

    sub5["crates/lib/url_config/src/third_party_url_redirector.rs:29-76"]
```
*Sources: `crates/lib/url_config/src/third_party_url_redirector.rs:17-77`()*

---

## 6. Caching (`memory_caching`)

The `memory_caching` crate provides in-memory caching mechanisms, including time-to-live (TTL) based caches and sieves.

### Key Modules
- **`arc_sieve`**: A basic sieve cache for `Arc` wrapped items.
- **`arc_ttl_sieve`**: A sieve cache that also incorporates TTL for `Arc` wrapped items (`[crates/lib/caching/memory_caching/src/arc_ttl_sieve.rs]()`).
- **`multi_item_ttl_cache`**: A cache designed to store multiple items with individual TTLs.
- **`single_item_ttl_cache`**: A cache for a single item with a TTL (`[crates/lib/caching/memory_caching/src/single_item_ttl_cache.rs]()`).
- **`ttl_key_counter`**: A utility for counting keys with TTL.

These modules are designed to be toggled for warnings and forbid specific patterns to ensure code quality (`[crates/lib/caching/memory_caching/src/lib.rs:7-11]()`).

*Sources: `crates/lib/caching/memory_caching/src/lib.rs:1-22`(), `crates/lib/caching/memory_caching/src/arc_ttl_sieve.rs`(), `crates/lib/caching/memory_caching/src/single_item_ttl_cache.rs`()*

---

## 7. Slugging and Username Validation Primitives

In addition to core libraries, `storyteller_web` implements specialized string normalization and validation utilities used across account creation and model management pipelines.

### URL Slugging (`title_to_url_slug`)
The `title_to_url_slug` function converts raw model or entity titles into sanitized URL-safe slugs by stripping brackets, version strings (`v1.0`, `Version 2`), and unsafe punctuation (`[crates/service/web/storyteller_web/src/util/title_to_url_slug.rs:41-96]()`). It uses several `regex::Regex` patterns to achieve this, including `PARENS_AND_BRACKETS_REGEX`, `VERSION_REGEX`, `SPACE_AND_DASH_COLLAPSE_REGEX`, and `UNSAFE_CONTROL_CODE_REGEX` (`[crates/service/web/storyteller_web/src/util/title_to_url_slug.rs:7-37]()`).

### Username Validation (`validate_username`)
The `validate_username` function enforces strict length constraints (3 to 16 characters), regex matching (`^[A-Za-z0-9_\-]{3,16}$`), and rejects reserved ID/token prefixes (e.g., `user_`, `wallet_`, `cus_`, `m_`, `folder_`) to prevent namespace collisions (`[crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:4-65]()`). The `generate_random_username` function (`[crates/lib/users/src/username/generate_random_username.rs]()`) uses lists of adjectives, nouns, and animal names from `includes/binary_includes/usernames/atoms/` to create unique usernames (`[includes/binary_includes/usernames/atoms/username_adjectives.txt]()`, `[includes/binary_includes/usernames/atoms/username_nouns.txt]()`, `[includes/binary_includes/usernames/atoms/username_nouns_animals.txt]()`).

```mermaid
graph TD
    RawUser["Raw Username String"] --> LenCheck["Check Length (3 <= len <= 16)"]
    LenCheck -- "Invalid" --> ErrLen["Err('username too short/long')"]
    LenCheck -- "Valid" --> RegexCheck["Match USERNAME_REGEX"]
    RegexCheck -- "No Match" --> ErrRegex["Err('invalid characters')"]
    RegexCheck -- "Match" --> PrefixCheck["Check against RESERVED_USERNAME_PREFIXES (user_, wallet_, cus_, m_, etc.)"]
    PrefixCheck -- "Matches Prefix" --> ErrPrefix["Err('Reserved prefix error')"]
    PrefixCheck -- "Clean" --> OkUser["Ok(())"]

    sub5["crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:37-65"]
```
*Sources: `crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:37-65`(), `crates/service/web/storyteller_web/src/util/title_to_url_slug.rs:7-96`(), `crates/lib/users/src/username/generate_random_username.rs`(), `includes/binary_includes/usernames/atoms/username_adjectives.txt`(), `includes/binary_includes/usernames/atoms/username_nouns.txt`(), `includes/binary_includes/usernames/atoms/username_nouns_animals.txt`()*

---

# Page: Media, Files & Input Validation

# 8.2 Media, Files & Input Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/lib/data/primitives/src/numerics/i64_to_u64_zero_clamped.rs](crates/lib/data/primitives/src/numerics/i64_to_u64_zero_clamped.rs)
- [crates/lib/data/primitives/src/numerics/u64_to_i64_saturating.rs](crates/lib/data/primitives/src/numerics/u64_to_i64_saturating.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_gif_preview.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_gif_preview.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_webp_preview.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_webp_preview.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs](crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/run_thumbnail_ffmpeg.rs](crates/lib/ffmpeg_utils/src/ffmpeg/run_thumbnail_ffmpeg.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/webp_ffmpeg_binary.rs](crates/lib/ffmpeg_utils/src/ffmpeg/webp_ffmpeg_binary.rs)
- [crates/lib/files/images/Cargo.toml](crates/lib/files/images/Cargo.toml)
- [crates/lib/files/images/src/image_info/image_info.rs](crates/lib/files/images/src/image_info/image_info.rs)
- [crates/lib/files/images/src/image_info/image_info_error.rs](crates/lib/files/images/src/image_info/image_info_error.rs)
- [crates/lib/files/images/src/image_info/mod.rs](crates/lib/files/images/src/image_info/mod.rs)
- [crates/lib/files/images/src/lib.rs](crates/lib/files/images/src/lib.rs)
- [crates/lib/files/images/src/resize_image_file_preserving_aspect.rs](crates/lib/files/images/src/resize_image_file_preserving_aspect.rs)
- [crates/lib/files/images/src/resize_preserving_aspect.rs](crates/lib/files/images/src/resize_preserving_aspect.rs)
- [crates/lib/files/media/Cargo.toml](crates/lib/files/media/Cargo.toml)
- [crates/lib/files/mimetypes/Cargo.toml](crates/lib/files/mimetypes/Cargo.toml)
- [crates/lib/files/mimetypes/src/custom/custom_infer.rs](crates/lib/files/mimetypes/src/custom/custom_infer.rs)
- [crates/lib/files/mimetypes/src/lib.rs](crates/lib/files/mimetypes/src/lib.rs)
- [crates/lib/files/mimetypes/src/mimetype_info/file_extension.rs](crates/lib/files/mimetypes/src/mimetype_info/file_extension.rs)
- [crates/lib/files/mimetypes/src/mimetype_info/mimetype_info.rs](crates/lib/files/mimetypes/src/mimetype_info/mimetype_info.rs)
- [crates/lib/files/mimetypes/src/mimetype_info/mod.rs](crates/lib/files/mimetypes/src/mimetype_info/mod.rs)
- [crates/lib/files/mimetypes/src/mimetype_to_extension.rs](crates/lib/files/mimetypes/src/mimetype_to_extension.rs)
- [crates/lib/files/videos/Cargo.toml](crates/lib/files/videos/Cargo.toml)
- [crates/lib/files/videos/src/get_mp4_info.rs](crates/lib/files/videos/src/get_mp4_info.rs)
- [crates/lib/files/videos/src/lib.rs](crates/lib/files/videos/src/lib.rs)
- [crates/lib/user_input_common/Cargo.toml](crates/lib/user_input_common/Cargo.toml)
- [crates/lib/user_input_common/src/check_for_slurs.rs](crates/lib/user_input_common/src/check_for_slurs.rs)
- [crates/lib/user_input_common/src/latin_alphabet.rs](crates/lib/user_input_common/src/latin_alphabet.rs)
- [crates/lib/user_input_common/src/lib.rs](crates/lib/user_input_common/src/lib.rs)
- [crates/service/job/video_thumbnail_job/Cargo.toml](crates/service/job/video_thumbnail_job/Cargo.toml)
- [crates/service/job/video_thumbnail_job/README.md](crates/service/job/video_thumbnail_job/README.md)
- [crates/service/job/video_thumbnail_job/config/video-thumbnail-job.development.env](crates/service/job/video_thumbnail_job/config/video-thumbnail-job.development.env)
- [crates/service/job/video_thumbnail_job/src/job/main_loop.rs](crates/service/job/video_thumbnail_job/src/job/main_loop.rs)
- [crates/service/job/video_thumbnail_job/src/job/memory_monitor.rs](crates/service/job/video_thumbnail_job/src/job/memory_monitor.rs)
- [crates/service/job/video_thumbnail_job/src/job/mod.rs](crates/service/job/video_thumbnail_job/src/job/mod.rs)
- [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs](crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs)
- [crates/service/job/video_thumbnail_job/src/job_dependencies.rs](crates/service/job/video_thumbnail_job/src/job_dependencies.rs)
- [crates/service/job/video_thumbnail_job/src/main.rs](crates/service/job/video_thumbnail_job/src/main.rs)
- [crates/service/job/video_thumbnail_job/src/startup/mod.rs](crates/service/job/video_thumbnail_job/src/startup/mod.rs)
- [crates/service/web/storyteller_web/src/configs/reserved_names.rs](crates/service/web/storyteller_web/src/configs/reserved_names.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_video_new/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_video_new/mod.rs)
- [includes/binary_includes/safety/banned_slurs.txt](includes/binary_includes/safety/banned_slurs.txt)
- [includes/binary_includes/safety/dictionary_children_terms.txt](includes/binary_includes/safety/dictionary_children_terms.txt)
- [includes/binary_includes/safety/dictionary_potential_minor_terms.txt](includes/binary_includes/safety/dictionary_potential_minor_terms.txt)
- [includes/binary_includes/safety/dictionary_racist_terms.txt](includes/binary_includes/safety/dictionary_racist_terms.txt)
- [includes/binary_includes/safety/dictionary_sex_terms.txt](includes/binary_includes/safety/dictionary_sex_terms.txt)

</details>



This page details the core technical components in the ArtCraft codebase that handle media files and input validation. It covers functionality around file types (images, videos, mimetypes), video thumbnail generation using FFmpeg utilities, user input sanitization against slurs and Latin alphabet normalization, and username generation and validation processes. It also overviews the dictionaries used for input safety checks, including banned slurs and sensitive term lists.

## 1. Media Files Support Libraries

The codebase organizes media-related utilities into logical crates under `crates/lib/files/`:

- **Images crate** (`files/images`): Library for image manipulation including resizing and extracting image info.
- **Videos crate** (`files/videos`): Video-specific utilities for processing video files and extracting information.
- **Media crate** (`files/media`): General media processing utilities (not detailed here).
- **Mimetypes crate** (`files/mimetypes`): Helpers for mapping mimetype strings to file extensions and related info.

These crates provide the foundational abstractions and helpers to support backend services that deal with media uploads, processing, and delivery.

### Videos Crate Highlights

The `files/videos` crate implements functions related to video processing and analysis. The main entry includes the submodule:

- `get_mp4_info`: Provides utilities for parsing MP4 container metadata and codecs [crates/lib/files/videos/src/lib.rs:21](). This crate is integrated with FFmpeg tools in the codebase to support video manipulation operations.

The crate enforces strict code hygiene with compiler forbids to prevent unused code, imports, or unsafe unchecked behaviors, ensuring reliability given the complexity of video file handling [crates/lib/files/videos/src/lib.rs:7-21]().

### Mimetypes Crate

The `files/mimetypes` crate maps MIME types to corresponding file extensions and provides helper structs for MIME info. This aids in validating and processing media file uploads by type.

Sources: `crates/lib/files/images/src/lib.rs`(), `crates/lib/files/videos/src/lib.rs`(), `crates/lib/files/mimetypes/src/lib.rs`()

---

## 2. Video Thumbnail Generation Worker: `video-thumbnail-job`

A key backend component for media processing is the *video thumbnail generation job*, implemented in the service job crate `video-thumbnail-job`. Its role is to:

- Poll media files without thumbnails.
- Download the original videos from a public bucket.
- Generate different types of thumbnails (JPG, animated GIF, animated WebP) using FFmpeg.
- Upload generated thumbnails back to the bucket.
- Update the database to mark thumbnails as created.

### Structure and Lifecycle

- **Entry point**: `src/main.rs` performs bootstrap and environment config loading, initializes dependencies such as MySQL Pool, Bucket Client, FFmpeg binary path resolver, and worker concurrency settings [crates/service/job/video_thumbnail_job/src/main.rs:47-198]().
- **Job Loop** (in `job/main_loop.rs`): Runs an async loop polling the DB in pages for media files missing thumbnails, distributes processing with concurrency control, manages retries with backoff, and applies optional sharding [crates/service/job/video_thumbnail_job/src/job/main_loop.rs:21-170]().
- **Thumbnail Processing** (in `job/process_single_media_file.rs`): Downloads individual videos then runs blocking FFmpeg calls to produce JPG first frame thumbnails, animated GIF previews (for compatibility), and animated WebP previews (main modern format) [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:32-154]().
- **Metrics and Monitoring**: Tracks job stats (success/fails), memory usage, and logs detailed thumbnail timing events [crates/service/job/video_thumbnail_job/README.md:47-81]().

### Key Functions and Data Flow

```mermaid
flowchart TB
  A[Main entry (src/main.rs)] -->|bootstraps| B[JobDependencies setup]
  B --> C[main_loop::main_loop]
  C -->|Poll DB pages| D[list_video_media_files_without_thumbnails_for_job]
  D --> E[Select media files for processing]
  E -->|Concurrency control| F[process_page]
  F -->|Calls| G[process_single_media_file]
  G -->|Call blocking FFmpeg tasks| H[ffmpeg_video_first_frame_to_jpg_thumbnail]
  G -->|Call blocking FFmpeg tasks| I[ffmpeg_video_gif_preview]
  G -->|Call blocking FFmpeg tasks| J[ffmpeg_video_webp_preview]
  G -->|Upload thumbnails| K[public_bucket_client.upload_filename]
  G -->|Update DB with thumbnail metadata| L[update_video_media_file_with_thumbnail]
```
**Video Thumbnail Job Processing Flow**

**Details**:

- `main.rs` sets up environment variables such as bucket access keys, polling intervals, concurrency, and temp directories. It ensures the FFmpeg WebP binary is available, critical for generating animated previews [crates/service/job/video_thumbnail_job/src/main.rs:40-200]().

- `main_loop.rs` orchestrates fetching pages of media files without thumbnails via MySQL queries. Advanced filtering checks shard indices if sharding is enabled. It uses a `RetryBackoff` cache to dynamically throttle attempts on failing files and avoids wasted resource retries. The loop processes pages asynchronously but limits concurrency during thumbnail generation to bound memory and CPU usage [crates/service/job/video_thumbnail_job/src/job/main_loop.rs:21-170]().

- Each media file is passed to `process_single_media_file`, which downloads the video into a temporary directory, then sequentially runs FFmpeg commands on blocking threads to extract thumbnails:
  - `ffmpeg_video_first_frame_to_jpg_thumbnail`: grabs the first video frame and encodes to JPG [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:74-77]().
  - `ffmpeg_video_gif_preview`: encodes a small animated GIF preview [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:105-108]().
  - `ffmpeg_video_webp_preview`: encodes an animated WebP preview, preferred for modern usage [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:138-141]().

- After thumbnail generation, the job uploads the files back to the public bucket. The DB record is updated to mark the existence of thumbnails [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:90-95]().

- Job configuration and runtime behavior (retry intervals, concurrency, polling) are well documented in the `video-thumbnail-job` README with environment variable explanations (e.g. `VIDEO_THUMBNAIL_CONCURRENCY`, `VIDEO_THUMBNAIL_POLL_INTERVAL_MILLIS`) [crates/service/job/video_thumbnail_job/README.md:1-102]().

Sources: `crates/service/job/video_thumbnail_job/src/main.rs`(), `crates/service/job/video_thumbnail_job/src/job/main_loop.rs`(), `crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs`(), `crates/service/job/video_thumbnail_job/README.md`()

---

## 3. FFmpeg Utilities

FFmpeg integration code lives behind the `ffmpeg_utils` crate, which wraps FFmpeg binary calls and provides convenience methods for various media operations.

- The crate exports modules such as:
  - `ffmpeg_video_first_frame_to_jpg_thumbnail` [crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs:4]()
  - `ffmpeg_video_gif_preview` [crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs:5]()
  - `ffmpeg_video_webp_preview` [crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs:6]()
  - Utilities to resolve and verify the `ffmpeg` binary (`webp_ffmpeg_binary`) [crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs:8]().

These modules abstract away subprocess management, argument construction, and error handling related to FFmpeg runs.

```mermaid
graph LR
  FFMPEG_UTILS[ffmpeg_utils crate] --> T1[ffmpeg_video_first_frame_to_jpg_thumbnail]
  FFMPEG_UTILS --> T2[ffmpeg_video_gif_preview]
  FFMPEG_UTILS --> T3[ffmpeg_video_webp_preview]
  FFMPEG_UTILS --> B[webp_ffmpeg_binary resolver]
```
**FFmpeg Utilities Module Structure**

These utilities are called from worker processes (such as the thumbnail job) on blocking threads to avoid async runtime blocking.

Sources: `crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs`() and related submodules.

---

## 4. User Input Common: Slur Detection and Latin Alphabet Normalization

User input validation and sanitization are handled by the `user_input_common` crate, which provides functionality to check user-supplied strings for offensive content or normalization purposes.

### Latin Alphabet to ASCII Mapping

The submodule `latin_alphabet.rs` builds a static lookup map from extended Latin characters (with diacritics) to ASCII equivalents. This aids in normalizing user input by converting accented letters to base Latin ASCII forms. This normalization reduces evasion by character variants.

- The map is a static `Lazy<HashMap<String, String>>` built from arrays of Unicode characters with their ASCII replacements [crates/lib/user_input_common/src/latin_alphabet.rs:11-12]().
- It iterates over Latin-1 Supplement, Latin Extended-A and B blocks, and partially over Greek letters [crates/lib/user_input_common/src/latin_alphabet.rs:10-136]().
- Certain characters map to multiple ASCII characters (e.g., "Æ" → "AE") [crates/lib/user_input_common/src/latin_alphabet.rs:22]().
- Comments note characters requiring TODO handling or incomplete coverage [crates/lib/user_input_common/src/latin_alphabet.rs:32, 45, 46, 63, 76, 79, 105, 110, 121, 134]().

### Slur Checking

- The crate also contains slur checks (in `check_for_slurs.rs`) that consult lists of banned terms, filtered by matching against normalized input.
- These slur dictionaries come from binary included files such as `includes/binary_includes/safety/banned_slurs.txt` and related term lists for racist terms, potential minor terms, sex terms, children terms, etc.
- Input strings are scanned against these dictionaries to reject or flag inappropriate usernames, content, or other user inputs.

### Username Generation and Validation

- While the exact username generation code is outside the immediate input shown, the validation functionality is integrated in the common crate with references from the web service routes (`storyteller_web`).
- Reserved names are defined in `storyteller_web/src/configs/reserved_names.rs` for further input filtering at higher layers.

Sources: `crates/lib/user_input_common/src/latin_alphabet.rs`(), `crates/lib/user_input_common/src/check_for_slurs.rs`(), `includes/binary_includes/safety/banned_slurs.txt`()

---

## 5. Binaries and Dictionary Includes

The system includes a collection of dictionary files in `includes/binary_includes` containing sensitive term lists:

| Dictionary File                             | Purpose                                     |
|--------------------------------------------|---------------------------------------------|
| `safety/banned_slurs.txt`                   | Explicit slurs and banned offensive words  |
| `safety/dictionary_racist_terms.txt`        | Racist terms beyond banned slurs            |
| `safety/dictionary_sex_terms.txt`            | Sexual content related terms                 |
| `safety/dictionary_children_terms.txt`       | Terms to protect minors, underage mentions  |
| `safety/dictionary_potential_minor_terms.txt`| Terms that might relate to minors and youth |

These dictionaries are loaded as binary includes at compile time to minimize runtime overhead and facilitate fast lookups.

The dictionaries are referenced by input validation in the `user_input_common` crate and enforced across API endpoints to prevent abuse and offensive content.

Sources: `includes/binary_includes/safety/banned_slurs.txt`(), `includes/binary_includes/safety/dictionary_racist_terms.txt`(), `includes/binary_includes/safety/dictionary_sex_terms.txt`(), `includes/binary_includes/safety/dictionary_children_terms.txt`(), `includes/binary_includes/safety/dictionary_potential_minor_terms.txt`()

---

## 6. Summary Diagram: From Natural Language Concepts to Code Entities

```mermaid
graph LR
  NL_Media_Files["Natural Language: Media Files"]
  NL_Video_Thumbnails["Natural Language: Video Thumbnails"]
  NL_Input_Sanitization["Natural Language: Input Sanitization / Validation"]

  NL_Media_Files -->|Uses| Files_Crate["crates/lib/files/{images,videos,media,mimetypes}"]
  NL_Video_Thumbnails -->|Runs| Video_Thumbnail_Job["video-thumbnail-job job crate"]
  NL_Video_Thumbnails -->|Uses| FFMPEG_Utils["ffmpeg_utils crate"]
  NL_Input_Sanitization -->|Implemented in| User_Input_Common["user_input_common crate"]
  NL_Input_Sanitization -->|Uses data| Dictionary_Includes["includes/binary_includes safety dictionaries"]

  Files_Crate -->|Includes| Videos["videos crate at crates/lib/files/videos"]
  Files_Crate -->|Includes| Images["images crate at crates/lib/files/images"]
  Files_Crate -->|Includes| Mimetypes["mimetypes crate at crates/lib/files/mimetypes"]

  Video_Thumbnail_Job -->|Entry| MainRs["src/main.rs"]
  Video_Thumbnail_Job -->|Main Loop| JobMainLoop["job/main_loop.rs"]
  Video_Thumbnail_Job -->|Process Media| ProcessSingleMediaFile["job/process_single_media_file.rs"]

  FFMPEG_Utils -->|Modules| FfmpegFirstFrame["ffmpeg_video_first_frame_to_jpg_thumbnail"]
  FFMPEG_Utils -->|Modules| FfmpegGifPreview["ffmpeg_video_gif_preview"]
  FFMPEG_Utils -->|Modules| FfmpegWebpPreview["ffmpeg_video_webp_preview"]

  User_Input_Common -->|Modules| LatinAlphabet["latin_alphabet.rs"]
  User_Input_Common -->|Modules| SlurCheck["check_for_slurs.rs"]

  Dictionary_Includes -->|Files| BannedSlurs["banned_slurs.txt"]
  Dictionary_Includes -->|Files| RacistTerms["dictionary_racist_terms.txt"]
  Dictionary_Includes -->|Files| ChildrenTerms["dictionary_children_terms.txt"]
```
**Natural Language Concepts to Code Entities Mapping**

Sources: `crates/lib/files/images/`(), `crates/lib/files/videos/`(), `crates/lib/files/media/`(), `crates/lib/files/mimetypes/`(), `crates/service/job/video_thumbnail_job/`(), `crates/lib/ffmpeg_utils/`(), `crates/lib/user_input_common/`(), `includes/binary_includes/safety/`()

---

## 7. Detailed Example: Thumbnail Job Processing Flow

```mermaid
sequenceDiagram
  participant Main as MainLoop (video-thumbnail-job/src/job/main_loop.rs)
  participant DB as MySQL DB
  participant Proc as process_single_media_file
  participant FF1 as ffmpeg_video_first_frame_to_jpg_thumbnail
  participant FFg as ffmpeg_video_gif_preview
  participant FFw as ffmpeg_video_webp_preview
  participant Bucket as LegacyBucketClient (GCS/S3)

  Main->>DB: Query media_files without thumbnails (pagination)
  DB-->>Main: Media file list
  Main->>Proc: Process each media file (concurrent limit)
  Proc->>Bucket: Download video file to temp dir
  Proc->>FF1: Generate JPG thumbnail (blocking tokio task)
  FF1-->>Proc: JPG thumbnail created
  Proc->>Bucket: Upload JPG thumbnail
  Proc->>FFg: Generate animated GIF preview
  FFg-->>Proc: GIF preview created
  Proc->>Bucket: Upload GIF thumbnail
  Proc->>FFw: Generate animated WebP preview
  FFw-->>Proc: WebP preview created
  Proc->>Bucket: Upload WebP thumbnail
  Proc->>DB: Update media_files with thumbnail metadata
  Proc-->>Main: Processing result success/failure
```
**Video Thumbnail Job Detailed Processing Flow**

Sources: `crates/service/job/video_thumbnail_job/src/job/main_loop.rs`(), `crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs`()

---

## 8. Key Traits and Classes Overview

| Concept | Code Entity | Description |
|---------|-------------|-------------|
| Job dependencies container | `JobDependencies` [crates/service/job/video_thumbnail_job/src/job_dependencies.rs:18-56]() | Holds database pool, bucket client, environment settings, config, and state shared across the video thumbnail job. |
| Sharding info | `ShardInfo` [crates/service/job/video_thumbnail_job/src/job_dependencies.rs:13-16]() | Configuration to distribute media processing across multiple parallel workers. |
| Temporary downloaded video | `DownloadedFile` [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:22-25]() | Holds a temp directory and path for a downloaded video file, cleaned up on drop. |
| Retry backoff cache | `RetryBackoff` [crates/service/job/video_thumbnail_job/src/job/retry_backoff.rs]() | Tracks media file IDs to avoid retrying failing media too rapidly. |
| Thumbnail timing logger | `ThumbnailTiming` [crates/service/job/video_thumbnail_job/src/job/thumbnail_timing.rs]() | Measures duration and success events for stages of thumbnail generation. |
| FFmpeg thumbnail commands | `FfmpegVideoFirstFrameToJpgThumbnailArgs` and similar [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs]() | Argument structs for thumbnail generator functions. |

Sources: `crates/service/job/video_thumbnail_job/src/job_dependencies.rs`(), `crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs`(), `crates/service/job/video_thumbnail_job/src/job/retry_backoff.rs`(), `crates/service/job/video_thumbnail_job/src/job/thumbnail_timing.rs`(), `crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs`()

---

## 9. Implementation Notes

- The video thumbnail job is developed with robustness and observability in mind, including detailed logging, memory monitoring, and pager alert integration for failures.
- Long-running blocking FFmpeg commands are carefully run on dedicated Tokio blocking threads to maintain async runtime responsiveness.
- Failures are retried with exponential backoff, controlled by a configurable retry cache.
- Environment variables configure concurrency, polling intervals, and other parameters, allowing flexible deployment tuning.
- The Latin alphabet normalization table in `user_input_common` is extensive but incomplete. Some characters are marked TODO for special handling [crates/lib/user_input_common/src/latin_alphabet.rs:32, 45, 46, 63, 76, 79, 105, 110, 121, 134]().
- Slur and sensitive term detection uses offline precompiled binary dictionaries for performance.

Sources: `crates/service/job/video_thumbnail_job/README.md`(), `crates/lib/user_input_common/src/latin_alphabet.rs`()

---

## 10. References to Source Code Files

- Video thumbnail job main entry and setup: `crates/service/job/video_thumbnail_job/src/main.rs:40-198`()
- Video thumbnail job main loop with concurrency and retry: `crates/service/job/video_thumbnail_job/src/job/main_loop.rs:21-170`()
- Individual media file thumbnail processing logic: `crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:20-155`()
- Job dependencies and config struct: `crates/service/job/video_thumbnail_job/src/job_dependencies.rs:12-56`()
- FFmpeg utility module entry: `crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs:1-10`()
- Latin alphabet normalization static map: `crates/lib/user_input_common/src/latin_alphabet.rs:1-136`()
- Banned slurs and dictionaries: Project path `includes/binary_includes/safety/` directory
- Video thumbnail job environment variable docs: `crates/service/job/video_thumbnail_job/README.md:1-103`()

---

# End of Section 8.2: Media, Files & Input Validation

Sources:
`crates/service/job/video_thumbnail_job/src/main.rs`(),
`crates/service/job/video_thumbnail_job/src/job/main_loop.rs`(),
`crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs`(),
`crates/service/job/video_thumbnail_job/src/job_dependencies.rs`(),
`crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs`(),
`crates/lib/files/videos/src/lib.rs`(),
`crates/lib/user_input_common/src/latin_alphabet.rs`(),
`crates/service/job/video_thumbnail_job/README.md`(),
`includes/binary_includes/safety/banned_slurs.txt`() and related files.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/hakari.toml](.config/hakari.toml)
- [.env](.env)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/api_clients/artcraft/artcraft_router/src/api/router_video_model.rs](crates/api_clients/artcraft/artcraft_router/src/api/router_video_model.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kinovi_batch_tests.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kinovi_batch_tests.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/mod.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/mod.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/video_generation_request.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/video_generation_request.rs)
- [crates/lib/actix_cors_configs/Cargo.toml](crates/lib/actix_cors_configs/Cargo.toml)
- [crates/lib/actix_helpers/Cargo.toml](crates/lib/actix_helpers/Cargo.toml)
- [crates/lib/deprecated/http_server_common/Cargo.toml](crates/lib/deprecated/http_server_common/Cargo.toml)
- [crates/lib/url_config/Cargo.toml](crates/lib/url_config/Cargo.toml)
- [crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs](crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs)
- [crates/schema/public/enums/src/common/generation/common_model_type.rs](crates/schema/public/enums/src/common/generation/common_model_type.rs)
- [crates/schema/public/enums/src/common/generation/common_video_model.rs](crates/schema/public/enums/src/common/generation/common_video_model.rs)
- [crates/service/plugins/billing/Cargo.toml](crates/service/plugins/billing/Cargo.toml)
- [crates/service/plugins/user_traits_component/Cargo.toml](crates/service/plugins/user_traits_component/Cargo.toml)
- [crates/service/web/dummy_service/Cargo.toml](crates/service/web/dummy_service/Cargo.toml)
- [crates/service/web/storyteller_web/Cargo.toml](crates/service/web/storyteller_web/Cargo.toml)
- [crates/service/web/storyteller_web/src/api_doc_cli.rs](crates/service/web/storyteller_web/src/api_doc_cli.rs)
- [crates/service/web/storyteller_web/src/api_doc_server.rs](crates/service/web/storyteller_web/src/api_doc_server.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/happy_horse_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/happy_horse_video_models.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/mod.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/mod.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p5_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p5_video_models.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/video_models.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p5/seedance_2p5_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p5/seedance_2p5_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_kinovi_batch_count.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_kinovi_batch_count.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/tts/enqueue_infer_tts_handler/enqueue_infer_tts_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/tts/enqueue_infer_tts_handler/enqueue_infer_tts_handler.rs)
- [crates/service/web/storyteller_web/src/main.rs](crates/service/web/storyteller_web/src/main.rs)
- [crates/workspace-build-acceleration/Cargo.toml](crates/workspace-build-acceleration/Cargo.toml)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/demo-output-overlay.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/demo-output-overlay.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/other-scenes-overlay.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/other-scenes-overlay.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/splash/example-scenes.ts](frontend/apps/artcraft-webapp/src/pages/pagescene/splash/example-scenes.ts)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/splash/useSceneSplashActions.ts](frontend/apps/artcraft-webapp/src/pages/pagescene/splash/useSceneSplashActions.ts)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/use-prompt-prefill-from-output.ts](frontend/apps/artcraft-webapp/src/pages/pagescene/use-prompt-prefill-from-output.ts)
- [frontend/apps/artcraft-webapp/tailwind.config.js](frontend/apps/artcraft-webapp/tailwind.config.js)
- [frontend/apps/artcraft-webapp/vite.config.ts](frontend/apps/artcraft-webapp/vite.config.ts)
- [frontend/libs/api/package.json](frontend/libs/api/package.json)
- [frontend/libs/api/src/lib/GalleryModalApi.ts](frontend/libs/api/src/lib/GalleryModalApi.ts)
- [frontend/libs/api/src/lib/LocalApi.ts](frontend/libs/api/src/lib/LocalApi.ts)
- [frontend/libs/common/src/lib/utils/thumbnail-utils.ts](frontend/libs/common/src/lib/utils/thumbnail-utils.ts)
- [frontend/libs/components/button-dropdown/src/lib/button-dropdown.tsx](frontend/libs/components/button-dropdown/src/lib/button-dropdown.tsx)
- [frontend/libs/components/gallery-modal/src/index.ts](frontend/libs/components/gallery-modal/src/index.ts)
- [frontend/libs/components/gallery-modal/src/lib/GalleryDragComponent.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryDragComponent.tsx)
- [frontend/libs/components/gallery-modal/src/lib/GalleryDraggableItem.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryDraggableItem.tsx)
- [frontend/libs/components/gallery-modal/src/lib/GalleryItemMenuItems.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryItemMenuItems.tsx)
- [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx](frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx)
- [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts](frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts)
- [frontend/libs/components/gallery-modal/src/lib/galleryModalSignals.ts](frontend/libs/components/gallery-modal/src/lib/galleryModalSignals.ts)
- [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx](frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx)
- [frontend/libs/components/modal/src/lib/modal.module.css](frontend/libs/components/modal/src/lib/modal.module.css)
- [frontend/libs/components/modal/src/lib/modal.tsx](frontend/libs/components/modal/src/lib/modal.tsx)
- [frontend/libs/components/pagescene/src/lib/Stage3D.tsx](frontend/libs/components/pagescene/src/lib/Stage3D.tsx)
- [frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx](frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/AspectRatioMenu/AspectRatioMenu.tsx](frontend/libs/components/pagescene/src/lib/comps/AspectRatioMenu/AspectRatioMenu.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/CameraStatusPill/CameraStatusPill.tsx](frontend/libs/components/pagescene/src/lib/comps/CameraStatusPill/CameraStatusPill.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/CompletionModal/CompletionModal.tsx](frontend/libs/components/pagescene/src/lib/comps/CompletionModal/CompletionModal.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Controls3D/Controls3D.tsx](frontend/libs/components/pagescene/src/lib/comps/Controls3D/Controls3D.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/ControlsTopButtons.tsx](frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/ControlsTopButtons.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/ExitCameraView/ExitCameraView.tsx](frontend/libs/components/pagescene/src/lib/comps/ExitCameraView/ExitCameraView.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/RecordControls/RecordControls.tsx](frontend/libs/components/pagescene/src/lib/comps/RecordControls/RecordControls.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/SceneModePill/SceneModePill.tsx](frontend/libs/components/pagescene/src/lib/comps/SceneModePill/SceneModePill.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineTrackRow.tsx](frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineTrackRow.tsx)
- [frontend/libs/tauri-api/package.json](frontend/libs/tauri-api/package.json)
- [script/netlify_build_docs.sh](script/netlify_build_docs.sh)

</details>



## Purpose and Scope

This page provides technical definitions and code pointers for core terms, architectural components, database abstractions, and frontend systems specific to the `artcraft-services` codebase. Each entry details the role of the component, its implementation boundaries, and its primary file paths.

---

## Backend & Core Services

### storyteller-web
The primary Actix-web HTTP server monolith. It serves user sessions, authentication, media libraries, generation endpoints, background worker coordination, and Stripe billing integrations.
* **Code Pointers:** [crates/service/web/storyteller_web/src/main.rs:1-322]()

### OmniGen vs OmniAPI
* **OmniGen:** The unified application-facing generation endpoints (`/v1/omni_gen/generate/*`) authenticated via user session cookies or frontend bearer tokens.
* **OmniAPI:** The programmatic API-key-authenticated endpoints (`/v1/omni_api/generate/*`) designed for external programmatic callers. Both delegate to shared underlying generation pipelines.
* **Code Pointers:** [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:1-87](), [README.md:67-84]()

### artcraft_router
A shared Rust client library and routing engine responsible for adapting unified generation requests and calculating cost estimates across multiple upstream provider implementations.
* **Code Pointers:** [Cargo.toml:12](), [README.md:39-41]()

### Kinovi
An upstream third-party generation provider integrated via a dedicated API client crate.
* **Code Pointers:** [Cargo.toml:27](), [crates/service/web/storyteller_web/Cargo.toml:89]()

### Seedance
A first-party generation model family (such as Seedance 2.5) managed directly within the `artcraft_router` provider module.
* **Code Pointers:** [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/cost.rs:1-30]()

### ViewAs
An administrative mechanism enabling staff users to execute operations and inspect database queries within the execution context of another user account.
* **Code Pointers:** [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:1-40]()

### Inference Job
A persistent, asynchronous generation task tracked in MySQL that records parameters, progress, provider webhook states, and output artifacts.
* **Code Pointers:** [README.md:40-41](), [crates/service/web/storyteller_web/src/http_server/endpoints/tts/enqueue_infer_tts_handler/enqueue_infer_tts_handler.rs:1-46]()

### Batch Token
A strongly-typed string token used to group multiple media assets or generation outputs created within a single batch submission.
* **Code Pointers:** [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:92]()

### Pushback Filter
An HTTP middleware component that evaluates incoming requests against rate-limiting rules, abusive pattern detectors, and server load thresholds to throttle traffic.
* **Code Pointers:** [crates/service/web/storyteller_web/src/main.rs:50](), [crates/service/web/storyteller_web/Cargo.toml:31-35]()

### Hakari Workspace-Hack
A Cargo workspace optimization crate (`workspace-build-acceleration`) used to pre-configure shared dependency feature sets and reduce compilation time across the workspace.
* **Code Pointers:** [crates/service/web/storyteller_web/Cargo.toml:31-32]()

### Feature Flags
Dynamic configuration toggles used across backend services and frontend applications to gate experimental capabilities or rollout rollbacks.
* **Code Pointers:** [crates/service/web/storyteller_web/src/docs/api_doc.rs:24-27]()

### Staff Audit Logs
Immutable audit trails recording administrative modifications, user impersonation sessions, and moderation actions.
* **Code Pointers:** [crates/service/web/storyteller_web/src/http_server/routes/application_routes/moderation_routes.rs:1-25]()

### Beta Keys
Access control tokens required to unlock restricted platform tiers, experimental features, or early-access pipelines.
* **Code Pointers:** [crates/service/web/storyteller_web/src/docs/api_doc.rs:34-38]()

### Login Challenge
An ephemeral authentication token mechanism used to securely bridge login flows between external clients, web sessions, and native desktop applications.
* **Code Pointers:** [crates/service/web/storyteller_web/src/main.rs:59](), [crates/service/web/storyteller_web/src/docs/api_doc.rs:1-20]()

### Sources
- Sources: [Cargo.toml](), [README.md](), [crates/service/web/storyteller_web/src/main.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/tts/enqueue_infer_tts_handler/enqueue_infer_tts_handler.rs](), [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx]()

---

## Data, Billing & Caching

### MediaFileToken / MediaFileClass / MediaFileType
* **MediaFileToken:** Strongly-typed prefixed identifiers for media records (`mfile_...`).
* **MediaFileClass:** Categorization of asset classes (image, video, audio, 3D object, scene).
* **MediaFileType:** Detailed mime-type and structural classification.
* **Code Pointers:** [crates/schema/public/tokens/](), [crates/schema/public/enums/]()

### Credits
The internal billing unit representing 1 USD cent, used across wallet balances, cost estimation APIs, and subscription tiers.
* **Code Pointers:** [README.md:37-38]()

### Payments Namespace
A validation and error-testing subsystem used during generation requests to simulate billing failures, insufficient funds, and payment gateway exceptions.
* **Code Pointers:** [crates/service/web/storyteller_web/src/http_server/endpoints/generate/common/payments_error_test/]()

### Spend Events
Granular transactional log entries recording credit debits, refunds, and cost allocations per user wallet.
* **Code Pointers:** [README.md:52]()

### Re-engagement Score
An analytical metric computed for user profiles to quantify churn risk and predict return probability based on platform activity frequency.
* **Code Pointers:** [crates/service/plugins/billing/Cargo.toml:1-20]()

### Sieve Cache
A high-performance caching implementation utilized in backend and data layers to optimize frequent lookup queries and model metadata resolution.
* **Code Pointers:** [crates/service/web/storyteller_web/src/main.rs:150-151]()

### Sources
- Sources: [Cargo.toml](), [README.md](), [crates/service/web/storyteller_web/src/main.rs](), [crates/service/web/storyteller_web/src/http_server/endpoints/generate/common/payments_error_test/](), [crates/service/plugins/billing/Cargo.toml]()

---

## Frontend & UI Systems

### PageScene
The primary 3D engine, viewport, and timeline editor component in the frontend workspace for constructing 3D environments and stage compositions.
* **Code Pointers:** [frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx:1-100]()

### PromptBox
A multi-modal prompt input suite supporting 2D text, 3D parameters, image references, video parameters, and audio generation controls.
* **Code Pointers:** [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:86-88]()

### ReferenceDeck
A keyframe and reference image management strip embedded inside PromptBox interfaces to supply image-to-image or video-to-video context.
* **Code Pointers:** [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:133-139]()

### Mention Chip
An interactive autocomplete inline token widget supported within PromptBox text areas for referencing user accounts or media assets.
* **Code Pointers:** [frontend/libs/components/modal/src/lib/modal.tsx:125-130]()

### GalleryModal Cache
A module-level Map cache in the gallery modal component that preserves fetched gallery items across modal open and close cycles for instant UI rendering.
* **Code Pointers:** [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:97-115]()

### Sources
- Sources: [README.md](), [frontend/libs/components/modal/src/lib/modal.tsx](), [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx](), [frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx]()

---

## Architecture to Code Mapping

The following diagrams bridge high-level system concepts to their concrete code entities.

### Backend & Routing Architecture Mapping
```mermaid
flowchart TD
  subgraph "NaturalLanguageSpace"
    A["storyteller-web Monolith"]
    B["OmniGen / OmniAPI Endpoints"]
    C["Generation Router"]
    D["Pushback Filter"]
  end

  subgraph "CodeEntitySpace"
    E["storyteller_web (main.rs)"]
    F["omni_gen_video_generate_handler.rs"]
    G["artcraft_router crate"]
    H["PushbackFilter middleware"]
  end

  A --> E
  B --> F
  C --> G
  D --> H
```
- Sources: [README.md:11-32](), [crates/service/web/storyteller_web/src/main.rs:1-75](), [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:1-45]()

### Frontend Component Architecture Mapping
```mermaid
flowchart TD
  subgraph "NaturalLanguageSpace"
    I["GalleryModal Cache"]
    J["PromptBox Suite"]
    K["PageScene Engine"]
    L["Mention Chip UI"]
  end

  subgraph "CodeEntitySpace"
    M["galleryCacheMap (gallery-modal.tsx)"]
    N["PromptBox components"]
    O["3D Editor views"]
    P["OUTSIDE_SAFE_SELECTOR (modal.tsx)"]
  end

  I --> M
  J --> N
  K --> O
  L --> P
```
- Sources: [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:97-115](), [frontend/libs/components/modal/src/lib/modal.tsx:125-130]()