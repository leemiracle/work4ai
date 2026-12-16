<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · page 2 storyteller-web Backend Service · fetched 2026-11-16 -->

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

