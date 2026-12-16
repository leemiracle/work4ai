<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 3 Gateway Service · fetched 2026-11-19 -->

# Gateway Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/durable-tools/src/tensorzero_client/client_ext.rs](crates/durable-tools/src/tensorzero_client/client_ext.rs)
- [crates/evaluations/src/lib.rs](crates/evaluations/src/lib.rs)
- [crates/evaluations/src/types.rs](crates/evaluations/src/types.rs)
- [crates/evaluations/tests/e2e/tests.rs](crates/evaluations/tests/e2e/tests.rs)
- [crates/gateway/src/main.rs](crates/gateway/src/main.rs)
- [crates/gateway/src/router.rs](crates/gateway/src/router.rs)
- [crates/gateway/tests/auth.rs](crates/gateway/tests/auth.rs)
- [crates/tensorzero-auth/Cargo.toml](crates/tensorzero-auth/Cargo.toml)
- [crates/tensorzero-auth/src/middleware.rs](crates/tensorzero-auth/src/middleware.rs)
- [crates/tensorzero-client/Cargo.toml](crates/tensorzero-client/Cargo.toml)
- [crates/tensorzero-client/src/lib.rs](crates/tensorzero-client/src/lib.rs)
- [crates/tensorzero-core/src/client/mod.rs](crates/tensorzero-core/src/client/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs](crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs)
- [crates/tensorzero-core/src/db/postgres/deployment_queries.rs](crates/tensorzero-core/src/db/postgres/deployment_queries.rs)
- [crates/tensorzero-core/src/howdy.rs](crates/tensorzero-core/src/howdy.rs)
- [crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs](crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs)
- [crates/tensorzero-core/src/relay.rs](crates/tensorzero-core/src/relay.rs)
- [crates/tensorzero-core/src/utils/gateway.rs](crates/tensorzero-core/src/utils/gateway.rs)
- [crates/tensorzero-core/tests/e2e/feedback.rs](crates/tensorzero-core/tests/e2e/feedback.rs)
- [crates/tensorzero-core/tests/e2e/howdy.rs](crates/tensorzero-core/tests/e2e/howdy.rs)
- [crates/tensorzero-core/tests/e2e/mcp/list_tools.rs](crates/tensorzero-core/tests/e2e/mcp/list_tools.rs)
- [crates/tensorzero-core/tests/e2e/mcp/mod.rs](crates/tensorzero-core/tests/e2e/mcp/mod.rs)
- [crates/tensorzero-mcp/src/handler.rs](crates/tensorzero-mcp/src/handler.rs)
- [crates/tensorzero-mcp/src/lib.rs](crates/tensorzero-mcp/src/lib.rs)
- [crates/tensorzero-optimizers/Cargo.toml](crates/tensorzero-optimizers/Cargo.toml)
- [crates/tensorzero-optimizers/src/gepa/evaluate.rs](crates/tensorzero-optimizers/src/gepa/evaluate.rs)
- [crates/tensorzero-optimizers/tests/common/mod.rs](crates/tensorzero-optimizers/tests/common/mod.rs)

</details>



## Purpose and Scope

The Gateway Service is the main orchestration layer of TensorZero, responsible for accepting inference requests, routing them through the core engine, and managing the lifecycle of system components. This document covers the gateway's initialization, state management, and operational modes. For information about specific API endpoints and request routing, see [Request Routing and API Endpoints](#3.2). For authentication and rate limiting mechanisms, see [Authentication and Rate Limiting](#3.3).

## Architecture Overview

The Gateway Service operates as either a standalone HTTP server or an embedded in-process gateway. Both modes share the same core infrastructure but differ in how they accept requests.

**Gateway Service Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        MainBinary["main() in gateway/src/main.rs"]
        EmbeddedClient["ClientBuilder::build() in embedded mode"]
    end
    
    subgraph "Gateway Handle"
        GatewayHandle["GatewayHandle"]
        AppStateData["SwappableAppStateData"]
        DropLogic["Drop Handler with cleanup"]
    end
    
    subgraph "HTTP Server (Standalone Mode Only)"
        AxumServer["axum::serve with TcpListener"]
        AxumRouter["Router from router::build_axum_router()"]
    end
    
    subgraph "Core State"
        Config["Arc<Config>"]
        ClickHouseConn["ClickHouseConnectionInfo"]
        PostgresConn["PostgresConnectionInfo"]
        ValkeyConn["ValkeyConnectionInfo"]
        HttpClient["TensorzeroHttpClient"]
        CacheManager["CacheManager"]
        RateLimitManager["RateLimitingManager"]
        ShutdownToken["CancellationToken"]
    end
    
    MainBinary -->|creates| GatewayHandle
    EmbeddedClient -->|creates| GatewayHandle
    GatewayHandle -->|contains| AppStateData
    GatewayHandle -->|contains| DropLogic
    
    MainBinary -->|spawns| AxumServer
    AxumServer -->|uses| AxumRouter
    AxumRouter -->|accesses| AppStateData
    
    AppStateData -->|owns| Config
    AppStateData -->|owns| ClickHouseConn
    AppStateData -->|owns| PostgresConn
    AppStateData -->|owns| ValkeyConn
    AppStateData -->|owns| HttpClient
    AppStateData -->|owns| CacheManager
    AppStateData -->|owns| RateLimitManager
    AppStateData -->|owns| ShutdownToken
```

Sources: [crates/gateway/src/main.rs:1-125](), [crates/tensorzero-core/src/utils/gateway.rs:1-200](), [crates/tensorzero-core/src/client/mod.rs:52-72]()

## Initialization Sequence

The gateway initialization follows a multi-stage process that sets up observability, loads configuration (either from disk or database), establishes database connections, and initializes the application state.

**Gateway Startup Flow**

```mermaid
sequenceDiagram
    participant Main as main()
    participant Args as GatewayArgs
    participant Observability as observability::setup
    participant ConfigLoader as load_startup_config
    participant GH as GatewayHandle::new
    participant DB as Database Setup
    participant State as SwappableAppStateData
    participant Server as axum::serve
    
    Main->>Args: parse CLI args
    Main->>Observability: setup_observability(log_format)
    Note over Observability: Initialize tracing and metrics
    
    alt config_file provided
        Main->>ConfigLoader: load_config_from_path_glob
        ConfigLoader-->>Main: StartupConfig (glob)
    else ENABLE_CONFIG_IN_DATABASE flag
        Main->>ConfigLoader: load_startup_config_from_database
        ConfigLoader-->>Main: StartupConfig (postgres)
    end
    
    Main->>Observability: setup_metrics(config)
    
    Main->>GH: GatewayHandle::new(config, tools, whitelist)
    GH->>DB: setup_clickhouse(config, url)
    DB-->>GH: ClickHouseConnectionInfo
    GH->>DB: setup_postgres(config, url)
    DB-->>GH: PostgresConnectionInfo
    GH->>DB: setup_valkey(url)
    DB-->>GH: ValkeyConnectionInfo
    GH->>State: new_with_database_and_http_client()
    State-->>GH: SwappableAppStateData
    GH-->>Main: GatewayHandle
    
    Main->>Server: axum::serve(listener, router)
    Server->>Server: with_graceful_shutdown(token)
```

Sources: [crates/gateway/src/main.rs:73-125](), [crates/gateway/src/main.rs:150-176](), [crates/tensorzero-core/src/utils/gateway.rs:227-492]()

### Startup Stages

#### 1. CLI Argument Parsing
The gateway accepts several command-line arguments defined in `GatewayArgs`:
- `--config-file <path>`: Path to configuration.
- `--default-config`: Use empty default configuration.
- `--bind-address <addr>`: Socket address (default: `0.0.0.0:3000`).
- `--log-format <format>`: JSON or Pretty logs.

Sources: [crates/gateway/src/main.rs:43-44]()

#### 2. Configuration Loading
TensorZero can load its configuration from two primary sources:
- **Local Filesystem**: Loaded via `load_config_from_path_glob` [crates/gateway/src/main.rs:178-180]().
- **Postgres Database**: If the `ENABLE_CONFIG_IN_DATABASE` feature flag is set, it uses `load_startup_config_from_database` [crates/gateway/src/main.rs:150-152](). This requires at least 15 simultaneous connections to parallelize snapshot loading [crates/gateway/src/main.rs:161-163]().

#### 3. Database Connections
The gateway establishes connections to three critical backends:
- **ClickHouse**: Primary store for observability and analytics [crates/tensorzero-core/src/utils/gateway.rs:606-610]().
- **Postgres**: Transactional data, authentication, and rate limiting [crates/tensorzero-core/src/utils/gateway.rs:645-650]().
- **Valkey/Redis**: High-performance caching and distributed rate limiting [crates/tensorzero-core/src/utils/gateway.rs:750-755]().

Sources: [crates/tensorzero-core/src/utils/gateway.rs:606-775]()

## AppStateData Structure

`SwappableAppStateData` is the core state container cloned into each Axum request handler. It contains all shared resources needed for request processing. The `ArcSwap` mechanism allows for atomic hot-swapping of configuration without restarting the service.

**SwappableAppStateData Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `config` | `Arc<Config>` | Active configuration (functions, variants, models) |
| `http_client` | `TensorzeroHttpClient` | Shared client for provider API calls |
| `clickhouse_connection_info` | `ClickHouseConnectionInfo` | ClickHouse connection with batch writer |
| `postgres_connection_info` | `PostgresConnectionInfo` | Postgres connection pool |
| `cache_manager` | `CacheManager` | Manages inference response caching |
| `rate_limiting_manager` | `Arc<RateLimitingManager>` | Manages token buckets for rate limiting |
| `shutdown_token` | `CancellationToken` | Signals shutdown to background tasks |

Sources: [crates/tensorzero-core/src/utils/gateway.rs:163-199]()

## Operational Modes

The gateway can operate in two distinct modes:

### HTTP Gateway Mode
The gateway runs as a standalone Axum server. It builds a router via `router::build_axum_router()` [crates/gateway/src/router.rs:39-44]() and serves it using `axum::serve`. It handles standard HTTP endpoints like `/inference`, `/feedback`, and OpenAI-compatible routes.

Sources: [crates/tensorzero-core/src/client/mod.rs:53-53](), [crates/gateway/src/router.rs:39-44]()

### Embedded Gateway Mode
The gateway logic is used as a library (crate) within another Rust application. Requests are processed via direct function calls to the core engine rather than over the network. This mode is used by the TensorZero Rust client when configured with an embedded gateway.

Sources: [crates/tensorzero-core/src/client/mod.rs:54-58]()

## Lifecycle Management

### Graceful Shutdown
The gateway implements a coordinated shutdown sequence to ensure no data loss:
1. **Signal Received**: `SIGTERM` or `SIGINT` is caught [crates/gateway/src/main.rs:17-17]().
2. **Server Stop**: Axum stops accepting new requests but waits for in-flight ones to finish.
3. **Batch Flush**: The `GatewayHandle` drop logic ensures ClickHouse and Postgres batch writers flush all pending observability data to disk [crates/tensorzero-core/src/utils/gateway.rs:74-160]().
4. **Task Completion**: `deferred_tasks` (TaskTracker) waits for background observability tasks to complete.

Sources: [crates/tensorzero-core/src/utils/gateway.rs:74-160]()

## Child Pages
For more specific details, see the following sub-pages:
- [Gateway Application](#3.1) — Detailed startup sequence, state management, and mode differences.
- [Request Routing and API Endpoints](#3.2) — Axum router structure and specific endpoint behavior.
- [Authentication and Rate Limiting](#3.3) — Implementation of security and traffic control.
- [MCP Server](#3.4) — Details on the Model Context Protocol server embedded within the gateway.

---

