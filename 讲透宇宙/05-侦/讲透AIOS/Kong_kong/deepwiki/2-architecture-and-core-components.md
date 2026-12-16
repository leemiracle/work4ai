<!-- source: DeepWiki mcp.deepwiki.com · repo Kong/kong · page 2 Architecture and Core Components · fetched 2026-11-16 -->

# Architecture and Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.requirements](.requirements)
- [CHANGELOG.md](CHANGELOG.md)
- [COPYRIGHT](COPYRIGHT)
- [UPGRADE.md](UPGRADE.md)
- [build/openresty/wasmx/filters/variables.bzl](build/openresty/wasmx/filters/variables.bzl)
- [build/openresty/wasmx/wasmx_repositories.bzl](build/openresty/wasmx/wasmx_repositories.bzl)
- [changelog/3.8.0/kong/bump-wasmtime.yml](changelog/3.8.0/kong/bump-wasmtime.yml)
- [changelog/unreleased/kong/bump-ngx-wasm-module.yml](changelog/unreleased/kong/bump-ngx-wasm-module.yml)
- [changelog/unreleased/kong/remove-datakit.yml](changelog/unreleased/kong/remove-datakit.yml)
- [kong-admin-api.yml](kong-admin-api.yml)
- [kong.conf.default](kong.conf.default)
- [kong/cache/init.lua](kong/cache/init.lua)
- [kong/cmd/prepare.lua](kong/cmd/prepare.lua)
- [kong/cmd/utils/prefix_handler.lua](kong/cmd/utils/prefix_handler.lua)
- [kong/conf_loader/init.lua](kong/conf_loader/init.lua)
- [kong/constants.lua](kong/constants.lua)
- [kong/global.lua](kong/global.lua)
- [kong/init.lua](kong/init.lua)
- [kong/meta.lua](kong/meta.lua)
- [kong/pdk/client.lua](kong/pdk/client.lua)
- [kong/pdk/ctx.lua](kong/pdk/ctx.lua)
- [kong/pdk/init.lua](kong/pdk/init.lua)
- [kong/pdk/ip.lua](kong/pdk/ip.lua)
- [kong/pdk/router.lua](kong/pdk/router.lua)
- [kong/runloop/handler.lua](kong/runloop/handler.lua)
- [kong/runloop/plugins_iterator.lua](kong/runloop/plugins_iterator.lua)
- [kong/templates/kong_defaults.lua](kong/templates/kong_defaults.lua)
- [kong/templates/nginx.lua](kong/templates/nginx.lua)
- [kong/templates/nginx_kong.lua](kong/templates/nginx_kong.lua)
- [kong/templates/nginx_kong_stream.lua](kong/templates/nginx_kong_stream.lua)
- [spec/01-unit/03-conf_loader_spec.lua](spec/01-unit/03-conf_loader_spec.lua)
- [spec/01-unit/04-prefix_handler_spec.lua](spec/01-unit/04-prefix_handler_spec.lua)
- [spec/02-integration/02-cmd/09-prepare_spec.lua](spec/02-integration/02-cmd/09-prepare_spec.lua)
- [spec/02-integration/07-sdk/04-plugin-config_spec.lua](spec/02-integration/07-sdk/04-plugin-config_spec.lua)
- [spec/fixtures/1.2_custom_nginx.template](spec/fixtures/1.2_custom_nginx.template)
- [spec/fixtures/custom_nginx.template](spec/fixtures/custom_nginx.template)
- [spec/kong_tests.conf](spec/kong_tests.conf)
- [t/01-pdk/05-client/00-phase_checks.t](t/01-pdk/05-client/00-phase_checks.t)
- [t/01-pdk/13-router/00-phase_checks.t](t/01-pdk/13-router/00-phase_checks.t)

</details>



This document provides a comprehensive overview of Kong Gateway's core architecture, covering the fundamental components that make up the gateway engine, its initialization process, and how these components work together to process requests. This includes the core gateway functionality, AI/LLM integration capabilities, plugin system, routing engine, and configuration management.

For information about specific plugin implementations, see [Plugin System](#6). For database layer details, see [Database Layer](#4). For clustering and deployment patterns, see [Clustering and Hybrid Mode](#7).

## System Overview

Kong Gateway is a cloud-native API gateway built on OpenResty (Nginx + LuaJIT) that provides comprehensive API management, AI/LLM proxy capabilities, and extensible plugin architecture. The gateway operates as a reverse proxy that can handle HTTP/HTTPS, gRPC, TCP, and UDP traffic.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Kong Gateway Core"
        Init["Kong.init()"]
        InitWorker["Kong.init_worker()"]
        RunloopHandler["runloop.handler"]
        PluginsIterator["plugins_iterator"]
        Router["Router"]
    end
    
    subgraph "Request Processing Pipeline"
        Certificate["Kong.ssl_certificate()"]
        Rewrite["Kong.rewrite()"]
        Access["Kong.access()"]
        HeaderFilter["Kong.header_filter()"]
        BodyFilter["body_filter_by_lua_block"]
        Log["Kong.log()"]
        Balancer["Kong.balancer()"]
    end
    
    subgraph "Core Subsystems"
        DB["kong.db"]
        Cache["kong.cache / kong.core_cache"]
        Vault["kong.vault"]
        Clustering["kong.clustering"]
        AdminAPI["Admin API"]
        AIProxy["AI Proxy System"]
    end
    
    subgraph "Configuration"
        ConfLoader["conf_loader"]
        DeclarativeConfig["Declarative Config"]
        Templates["Nginx Templates"]
    end
    
    Init --> InitWorker
    InitWorker --> RunloopHandler
    RunloopHandler --> Router
    RunloopHandler --> PluginsIterator
    
    Certificate --> Rewrite
    Rewrite --> Access
    Access --> Balancer
    Balancer --> HeaderFilter
    HeaderFilter --> BodyFilter
    BodyFilter --> Log
    
    ConfLoader --> Init
    DeclarativeConfig --> DB
    Templates --> Init
    
    DB --> Cache
    Cache --> RunloopHandler
    Vault --> DB
    Clustering --> DB
    AdminAPI --> DB
    AIProxy --> PluginsIterator
```

Sources: [kong/init.lua:65-94](), [kong/runloop/handler.lua:1-100](), [kong/constants.lua:102-155]()

## Core Initialization Flow

Kong's initialization happens in two main phases: `init` and `init_worker`, each handling different aspects of system setup.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Nginx
    participant Kong
    participant ConfLoader as "conf_loader"
    participant DB as "kong.db"
    participant Router
    participant Plugins as "plugins_iterator"
    
    Nginx->>Kong: init_by_lua_block
    Kong->>Kong: Kong.init()
    Kong->>ConfLoader: load configuration
    Kong->>DB: DB.new(config)
    Kong->>DB: db:init_connector()
    Kong->>Router: build initial router
    Kong->>Plugins: load plugin schemas
    
    Nginx->>Kong: init_worker_by_lua_block  
    Kong->>Kong: Kong.init_worker()
    Kong->>DB: db:init_worker()
    Kong->>Kong: init_worker_events
    Kong->>Kong: init_cluster_events
    Kong->>Kong: init_cache
    Kong->>Plugins: execute_init_worker_plugins_iterator
    Kong->>Router: runloop.update_router()
```

### Init Phase Components

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `conf_loader` | Configuration loading and validation | `load()`, `overrides()` |
| `kong.db` | Database connection and schema setup | `DB.new()`, `init_connector()` |
| `kong.vault` | Secrets management initialization | `load_vault_schemas()` |
| `plugin_servers` | External plugin server setup | `load_plugin_schemas()` |
| `declarative` | DB-less configuration parsing | `parse_declarative_config()` |

Sources: [kong/init.lua:541-630](), [kong/conf_loader/init.lua:212-500](), [kong/runloop/handler.lua:233-244]()

### Worker Initialization Components

The `init_worker` phase sets up per-worker state and starts background processes:

```mermaid
graph LR
    InitWorker["Kong.init_worker()"] --> WorkerEvents["kong.worker_events"]
    InitWorker --> ClusterEvents["kong.cluster_events"] 
    InitWorker --> Cache["kong.cache"]
    InitWorker --> CoreCache["kong.core_cache"]
    
    InitWorker --> PluginInit["execute_init_worker_plugins_iterator()"]
    InitWorker --> RouterUpdate["runloop.update_router()"]
    InitWorker --> CacheWarmup["execute_cache_warmup()"]
    
    WorkerEvents --> ClusterEvents
    ClusterEvents --> Cache
    Cache --> CoreCache
    
    subgraph "Conditional Components"
        Clustering["kong.clustering:init_worker()"]
        RPC["kong.rpc:init_worker()"]
        Sync["kong.sync:init_worker()"]
        Wasm["wasm.init_worker()"]
    end
    
    InitWorker --> Clustering
    Clustering --> RPC
    RPC --> Sync
    InitWorker --> Wasm
```

Sources: [kong/init.lua:813-1024](), [kong/runloop/handler.lua:103-109]()

## Request Processing Architecture

Kong processes requests through Nginx's phase-based architecture, with each phase handling specific aspects of request/response processing.

### Nginx Phase Integration

```mermaid
graph TB
    subgraph "SSL/TLS Phase"
        SSLCert["ssl_certificate_by_lua_block"]
        SSLHello["ssl_client_hello_by_lua_block"]
    end
    
    subgraph "HTTP Processing Phases"
        Rewrite["rewrite_by_lua_block"]
        Access["access_by_lua_block"]  
        BalancerPhase["balancer_by_lua_block"]
        HeaderFilter["header_filter_by_lua_block"]
        BodyFilter["body_filter_by_lua_block"]
        LogPhase["log_by_lua_block"]
    end
    
    subgraph "Kong Handlers"
        KongSSL["Kong.ssl_certificate()"]
        KongRewrite["Kong.rewrite()"]
        KongAccess["Kong.access()"]
        KongBalancer["Kong.balancer()"]
        KongHeader["Kong.header_filter()"]
        KongBody["Kong.body_filter()"]
        KongLog["Kong.log()"]
    end
    
    SSLCert --> KongSSL
    SSLHello --> KongSSL
    Rewrite --> KongRewrite
    Access --> KongAccess
    BalancerPhase --> KongBalancer
    HeaderFilter --> KongHeader
    BodyFilter --> KongBody
    LogPhase --> KongLog
    
    KongRewrite --> KongAccess
    KongAccess --> KongBalancer
    KongBalancer --> KongHeader
    KongHeader --> KongBody
    KongBody --> KongLog
```

### Core Request Flow Components

| Phase | Kong Handler | Primary Function | Plugin Execution |
|-------|--------------|------------------|------------------|
| `ssl_certificate` | `Kong.ssl_certificate()` | Certificate resolution | Global plugins only |
| `rewrite` | `Kong.rewrite()` | Request transformation | Global + route-specific |
| `access` | `Kong.access()` | Authentication, routing | All applicable plugins |
| `balancer` | `Kong.balancer()` | Load balancing | None |
| `header_filter` | `Kong.header_filter()` | Response header modification | Collected plugins |
| `body_filter` | `Kong.body_filter()` | Response body modification | Collected plugins |
| `log` | `Kong.log()` | Logging and metrics | Collected plugins |

Sources: [kong/init.lua:1034-1348](), [kong/templates/nginx_kong.lua:145-163]()

## Core Subsystem Integration

Kong's architecture integrates several key subsystems that work together to provide gateway functionality.

### Subsystem Interaction Map

```mermaid
graph TB
    subgraph "Configuration Layer"
        KongConf["kong.configuration"]
        DeclarativeConfig["declarative_config"]
        AdminAPI["Admin API"]
    end
    
    subgraph "Data Layer" 
        KongDB["kong.db"]
        KongCache["kong.cache"]
        KongCoreCache["kong.core_cache"]
        Vault["kong.vault"]
    end
    
    subgraph "Processing Layer"
        Router["Router"]
        PluginsIterator["PluginsIterator"] 
        Balancer["balancer"]
        WasmFilters["wasm filters"]
    end
    
    subgraph "AI/LLM Layer"
        AIProxy["ai-proxy plugin"]
        AITransformers["ai-*-transformer plugins"]
        LLMDrivers["LLM drivers"]
    end
    
    subgraph "Clustering Layer"
        ControlPlane["Control Plane"]
        DataPlane["Data Plane"]
        RPCSync["RPC Sync"]
    end
    
    KongConf --> KongDB
    DeclarativeConfig --> KongDB
    AdminAPI --> KongDB
    
    KongDB --> KongCache
    KongDB --> KongCoreCache
    Vault --> KongDB
    
    KongCache --> Router
    KongCache --> PluginsIterator
    KongCache --> Balancer
    
    PluginsIterator --> AIProxy
    AIProxy --> LLMDrivers
    AITransformers --> LLMDrivers
    
    ControlPlane --> DataPlane
    DataPlane --> RPCSync
    RPCSync --> KongDB
    
    WasmFilters --> PluginsIterator
```

### Key Integration Points

The main integration points between subsystems are:

1. **Configuration → Database**: `conf_loader` validates and loads configuration into `kong.db`.
2. **Database → Cache**: `kong.cache` and `kong.core_cache` provide caching layers over `kong.db`.
3. **Cache → Router**: Router builds route matching from cached service/route entities.
4. **Cache → Plugins**: `PluginsIterator` loads plugin configurations from cache.
5. **Plugins → AI**: AI plugins integrate with LLM drivers (e.g., Hugging Face, OpenAI, Ollama) for request/response processing.
6. **Clustering → Database**: Hybrid mode synchronizes configuration between control/data planes.

Sources: [kong/init.lua:65-95](), [kong/runloop/handler.lua:347-437](), [kong/constants.lua:137-155](), [CHANGELOG.md:164-167]()

## Plugin and Extension Architecture

Kong's extensibility is built around a plugin system that integrates with the request processing pipeline.

### Plugin System Components

```mermaid
graph TB
    subgraph "Plugin Loading"
        PluginSchemas["Plugin Schemas"]
        LoadedPlugins["LOADED_PLUGINS"]
        ConfigurablePlugins["CONFIGURABLE_PLUGINS"]
        PluginServers["External Plugin Servers"]
    end
    
    subgraph "Plugin Execution"
        PluginsIterator["PluginsIterator.new()"]
        GlobalIterator["get_global_iterator()"]
        CollectingIterator["get_collecting_iterator()"]
        CollectedIterator["get_collected_iterator()"]
    end
    
    subgraph "Core Plugin Categories"
        AuthPlugins["Authentication Plugins"]
        AIPlugins["AI/LLM Plugins"] 
        TrafficPlugins["Traffic Control Plugins"]
        ObservabilityPlugins["Observability Plugins"]
    end
    
    subgraph "AI Plugin Ecosystem"
        AIProxyPlugin["ai-proxy"]
        AIPromptGuard["ai-prompt-guard"]
        AITransformers["ai-*-transformer"]
        LLMDrivers["LLM Drivers"]
    end
    
    PluginSchemas --> LoadedPlugins
    LoadedPlugins --> ConfigurablePlugins
    PluginServers --> LoadedPlugins
    
    LoadedPlugins --> PluginsIterator
    PluginsIterator --> GlobalIterator
    PluginsIterator --> CollectingIterator
    PluginsIterator --> CollectedIterator
    
    GlobalIterator --> AuthPlugins
    CollectingIterator --> AIPlugins
    CollectedIterator --> TrafficPlugins
    GlobalIterator --> ObservabilityPlugins
    
    AIPlugins --> AIProxyPlugin
    AIPlugins --> AIPromptGuard  
    AIPlugins --> AITransformers
    AIProxyPlugin --> LLMDrivers
    AITransformers --> LLMDrivers
```

### Plugin Execution Phases

Kong executes plugins in different patterns based on the Nginx phase:

| Execution Pattern | Phases | Purpose |
|------------------|--------|---------|
| Global | `certificate`, `rewrite` | Phase-global plugin execution |
| Collecting | `access` (HTTP), `preread` (Stream) | Collect plugins for downstream phases |
| Collected | `header_filter`, `body_filter`, `log` | Execute collected plugins |

Sources: [kong/runloop/handler.lua:17-20](), [kong/constants.lua:1-47](), [kong/init.lua:81-83]()

## Configuration and Template System

Kong uses a sophisticated configuration system that generates Nginx configuration from templates and manages both traditional database-backed and declarative (DB-less) configuration modes.

### Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Sources"
        DefaultConf["kong_defaults.lua"]
        ConfigFile["kong.conf file"]
        EnvVars["KONG_* environment variables"]
        CustomConf["Custom configuration"]
    end
    
    subgraph "Configuration Processing"
        ConfLoader["conf_loader.load()"]
        Validation["Configuration validation"]
        Templates["Nginx template compilation"]
    end
    
    subgraph "Configuration Modes"
        Traditional["Traditional (database)"]
        Declarative["Declarative (DB-less)"]
        Hybrid["Hybrid Mode"]
    end
    
    DefaultConf --> ConfLoader
    ConfigFile --> ConfLoader
    EnvVars --> ConfLoader
    CustomConf --> ConfLoader
    
    ConfLoader --> Validation
    Validation --> Templates
    
    Templates --> Traditional
    Templates --> Declarative
    Templates --> Hybrid
    
    subgraph "Generated Files"
        NginxConf["nginx.conf"]
        NginxKong["nginx-kong.conf"]  
        NginxStream["nginx-kong-stream.conf"]
    end
    
    Templates --> NginxConf
    Templates --> NginxKong
    Templates --> NginxStream
```

Sources: [kong/conf_loader/init.lua:212-224](), [kong/templates/nginx_kong.lua:1-15](), [kong.conf.default:1-30]()

This architecture provides Kong Gateway with the flexibility to handle diverse API management scenarios while maintaining high performance through its Nginx foundation and extensibility through its plugin ecosystem.

For more detailed information on specific subsystems, please refer to the child pages:
- [Kong Gateway Core and AI Features](#2.1)
- [Initialization and Lifecycle](#2.2)
- [Request Processing Pipeline](#2.3)
- [Configuration Management System](#2.4)

---

