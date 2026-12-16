# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.busted](.busted)
- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.luacheckrc](.luacheckrc)
- [.requirements](.requirements)
- [CHANGELOG.md](CHANGELOG.md)
- [COPYRIGHT](COPYRIGHT)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [UPGRADE.md](UPGRADE.md)
- [build/openresty/wasmx/filters/variables.bzl](build/openresty/wasmx/filters/variables.bzl)
- [build/openresty/wasmx/wasmx_repositories.bzl](build/openresty/wasmx/wasmx_repositories.bzl)
- [changelog/3.8.0/kong/bump-wasmtime.yml](changelog/3.8.0/kong/bump-wasmtime.yml)
- [changelog/unreleased/kong/bump-ngx-wasm-module.yml](changelog/unreleased/kong/bump-ngx-wasm-module.yml)
- [changelog/unreleased/kong/remove-datakit.yml](changelog/unreleased/kong/remove-datakit.yml)
- [kong-admin-api.yml](kong-admin-api.yml)
- [kong.conf.default](kong.conf.default)
- [kong/cmd/prepare.lua](kong/cmd/prepare.lua)
- [kong/cmd/utils/prefix_handler.lua](kong/cmd/utils/prefix_handler.lua)
- [kong/conf_loader/init.lua](kong/conf_loader/init.lua)
- [kong/constants.lua](kong/constants.lua)
- [kong/init.lua](kong/init.lua)
- [kong/meta.lua](kong/meta.lua)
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

</details>



## Purpose and Scope

This document provides an overview of Kong Gateway, a cloud-native, platform-agnostic, scalable API, LLM, and MCP (Model Context Protocol) Gateway. Kong serves as a central layer for orchestrating microservices, conventional API traffic, and agentic LLM/MCP traffic with high performance and extensibility via plugins [README.md:6-9]().

For detailed information about specific components, refer to the following sections:
- Architecture and core components: [Architecture and Core Components](#2)
- Admin API and management: [Admin API and Management Interface](#3)
- Database and configuration management: [Database Layer](#4)
- Plugin development and system: [Plugin System](#6)
- Clustering and hybrid deployments: [Clustering and Hybrid Mode](#7)

## High-Level Architecture

Kong Gateway operates as a reverse proxy built on top of OpenResty/Nginx, providing API gateway functionality, AI/LLM routing capabilities, and MCP traffic governance. The gateway initializes via `Kong.init()` in the Nginx `init_by_lua_block` phase [kong/templates/nginx_kong.lua:48-55]().

### System Component Map

```mermaid
graph TB
    subgraph "Client Layer"
        Clients["Client Applications"]
        AIClients["AI/LLM Clients"]
        MCPClients["MCP Clients"]
    end
    
    subgraph "Kong Gateway Core [kong/init.lua]"
        AdminAPI["Admin API<br/>(Port :8001)"]
        ProxyAPI["Proxy API<br/>(Port :8000)"]
        KongManager["Kong Manager<br/>(Port :8002)"]
        
        subgraph "Request Processing [kong/runloop/handler.lua]"
            Router["Router<br/>kong.router"]
            PluginEngine["PluginsIterator<br/>kong.runloop.plugins_iterator"]
            Balancer["Balancer<br/>kong.runloop.balancer"]
        end
        
        subgraph "AI & MCP Layer"
            AIProxy["ai-proxy plugin"]
            LLMDrivers["LLM Drivers<br/>(OpenAI, Bedrock, Gemini, etc.)"]
            MCPGateway["MCP Gateway"]
        end
    end
    
    subgraph "Data & Configuration [kong/db]"
        Database[(Database<br/>PostgreSQL)]
        DeclarativeConfig["Declarative Config<br/>(YAML/JSON)"]
        LMDB["LMDB Cache<br/>(DB-less mode)"]
    end
    
    subgraph "External Services"
        Upstreams["Upstream Services"]
        LLMProviders["LLM Providers<br/>(Anthropic, Huggingface, etc.)"]
        MCPServers["MCP Servers"]
    end
    
    Clients --> ProxyAPI
    AIClients --> ProxyAPI
    MCPClients --> ProxyAPI
    
    ProxyAPI --> Router
    Router --> PluginEngine
    PluginEngine --> AIProxy
    PluginEngine --> Balancer
    Balancer --> Upstreams
    
    AIProxy --> LLMDrivers
    LLMDrivers --> LLMProviders
    MCPGateway --> MCPServers
    
    AdminAPI --> Database
    AdminAPI --> DeclarativeConfig
    KongManager --> AdminAPI
    
    Database --> Router
    DeclarativeConfig --> LMDB
    LMDB --> Router
```

Sources: [README.md:43-54](), [kong/init.lua:68-91](), [kong/templates/nginx_kong.lua:65-164](), [kong/runloop/handler.lua:1-20]()

## Core Capabilities Overview

Kong Gateway provides comprehensive traffic management capabilities across three primary domains:

### API Gateway Functionality
Kong manages standard API traffic through a series of Nginx phases, including `rewrite`, `access`, `header_filter`, `body_filter`, and `log` [kong/templates/nginx_kong.lua:145-163]().

- **Routing**: Expression-based or traditional matching via `kong.router` [kong/runloop/handler.lua:4-5]().
- **Traffic Control**: Rate limiting, request transformation, and size limiting via bundled plugins [kong/constants.lua:15-19]().
- **Load Balancing**: Upstream target management and health checking [kong/runloop/balancer.lua:5]().

### AI and LLM Integration
Kong provides a universal LLM API that routes across multiple providers. Recent updates include support for the Hugging Face inference API [CHANGELOG.md:164-167]() and Boto3 SDKs for AWS Bedrock [CHANGELOG.md:44-45]().

```mermaid
graph TB
    subgraph "AI Request Flow [kong/constants.lua]"
        AIRequest["AI API Request"]
        AIProxy["ai-proxy plugin"]
        LLMRouter["LLM Provider Driver"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI"]
        Anthropic["Anthropic"]
        Bedrock["AWS Bedrock"]
        Gemini["GCP Gemini"]
        Huggingface["Hugging Face API"]
        Ollama["Ollama"]
    end
    
    subgraph "AI Features"
        PromptGuard["ai-prompt-guard"]
        PromptTemplate["ai-prompt-template"]
        AIMetrics["AI Observability"]
    end
    
    AIRequest --> AIProxy
    AIProxy --> LLMRouter
    AIProxy --> PromptGuard
    AIProxy --> PromptTemplate
    
    LLMRouter --> OpenAI
    LLMRouter --> Anthropic
    LLMRouter --> Bedrock
    LLMRouter --> Gemini
    LLMRouter --> Huggingface
    LLMRouter --> Ollama
```

### MCP (Model Context Protocol) Support
Kong acts as a gateway for MCP traffic, providing governance, security, and observability for agentic workflows [README.md:6-9](). This includes autogeneration of MCP interfaces from existing RESTful APIs [README.md:65-66]().

Sources: [README.md:52-71](), [CHANGELOG.md:44-52](), [kong/constants.lua:39-44]()

## Technology Stack

Kong Gateway is built on a high-performance stack defined in the project requirements [.requirements:1-34]().

### Core Runtime Components

| Component | Version | Purpose |
|-----------|---------|---------|
| OpenResty | 1.27.1.2 | Nginx-based platform with LuaJIT [kong/meta.lua:27]() |
| OpenSSL | 3.4.1 | Secure communication and cryptography [.requirements:7]() |
| ATC Router | 1.7.1 | High-performance routing engine [.requirements:23]() |
| LMDB | 1.6.0 | Embedded database for DB-less mode [.requirements:19]() |

### Code-to-Platform Mapping

```mermaid
graph TB
    subgraph "Nginx/OpenResty Layer"
        ngx_lua["lua-kong-nginx-module"]
        wasm_mod["ngx_wasm_module"]
    end
    
    subgraph "Kong Core Logic [kong/init.lua]"
        PDK["Plugin Development Kit (kong.pdk)"]
        Runloop["Runloop Handler (kong.runloop)"]
        DB["DAO Layer (kong.db)"]
    end
    
    subgraph "External Dependencies"
        LibExpat["libexpat 2.6.4"]
        Ada["ADA URL Parser 2.9.2"]
        Wasmtime["Wasmtime 26.0.0"]
    end
    
    ngx_lua --> Runloop
    Runloop --> PDK
    Runloop --> DB
    wasm_mod --> Wasmtime
    Runloop --> Ada
```

Sources: [.requirements:1-34](), [kong/meta.lua:1-29](), [CHANGELOG.md:34-35]()

## Deployment Models

Kong Gateway supports multiple operational modes, configured via `kong.conf` [kong.conf.default:1-20]().

### 1. Database-backed Mode
Uses PostgreSQL (default) to store configuration entities like `services`, `routes`, and `plugins` [kong.conf.default:121](). This mode supports the full Admin API for dynamic updates.

### 2. DB-less (Declarative) Mode
Configuration is loaded from a YAML/JSON file specified by `declarative_config` [kong.conf.default:154](). Kong uses LMDB for high-performance local caching of this configuration [kong.conf.default:48-49]().

### 3. Hybrid Mode
Separates the **Control Plane (CP)**, which manages configuration and the Admin API, from the **Data Plane (DP)**, which proxies traffic. Communication is handled via a secured cluster listener [kong.conf.default:32-33]().

Sources: [kong.conf.default:203](), [kong/init.lua:201-218](), [README.md:68-70]()

## Development and Operations

### Build and Test
Kong uses a `Makefile` to orchestrate the development environment, including Rust toolchain installation for Wasm components and `luarocks` for dependency management [Makefile:74-83, 112-123]().
- **Unit Tests**: `make test` executes specs in `spec/01-unit` [Makefile:160-161]().
- **Integration Tests**: `make test-integration` executes specs in `spec/02-integration` [Makefile:163-164]().

### CLI Management
The `kong` CLI provides commands for lifecycle management:
- `kong start`: Launches the gateway using the generated Nginx configuration [kong.conf.default:7-8]().
- `kong drain`: New in 3.9.0, triggers a 503 on the `/status/ready` endpoint for graceful shutdown [CHANGELOG.md:153-155]().

Sources: [Makefile:1-171](), [CHANGELOG.md:153-156]()

---

# Page: Architecture and Core Components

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

# Page: Kong Gateway Core and AI Features

# Kong Gateway Core and AI Features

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
- [changelog/unreleased/kong/fix-ai-gemini-multimodal.yml](changelog/unreleased/kong/fix-ai-gemini-multimodal.yml)
- [changelog/unreleased/kong/fix_ai_proxy_preserve_mode.yml](changelog/unreleased/kong/fix_ai_proxy_preserve_mode.yml)
- [changelog/unreleased/kong/remove-datakit.yml](changelog/unreleased/kong/remove-datakit.yml)
- [kong-admin-api.yml](kong-admin-api.yml)
- [kong.conf.default](kong.conf.default)
- [kong/cmd/prepare.lua](kong/cmd/prepare.lua)
- [kong/cmd/utils/prefix_handler.lua](kong/cmd/utils/prefix_handler.lua)
- [kong/conf_loader/init.lua](kong/conf_loader/init.lua)
- [kong/constants.lua](kong/constants.lua)
- [kong/init.lua](kong/init.lua)
- [kong/llm/drivers/anthropic.lua](kong/llm/drivers/anthropic.lua)
- [kong/llm/drivers/azure.lua](kong/llm/drivers/azure.lua)
- [kong/llm/drivers/bedrock.lua](kong/llm/drivers/bedrock.lua)
- [kong/llm/drivers/cohere.lua](kong/llm/drivers/cohere.lua)
- [kong/llm/drivers/gemini.lua](kong/llm/drivers/gemini.lua)
- [kong/llm/drivers/llama2.lua](kong/llm/drivers/llama2.lua)
- [kong/llm/drivers/mistral.lua](kong/llm/drivers/mistral.lua)
- [kong/llm/drivers/openai.lua](kong/llm/drivers/openai.lua)
- [kong/llm/drivers/shared.lua](kong/llm/drivers/shared.lua)
- [kong/llm/plugin/base.lua](kong/llm/plugin/base.lua)
- [kong/llm/plugin/ctx.lua](kong/llm/plugin/ctx.lua)
- [kong/llm/plugin/shared-filters/normalize-json-response.lua](kong/llm/plugin/shared-filters/normalize-json-response.lua)
- [kong/llm/plugin/shared-filters/normalize-request.lua](kong/llm/plugin/shared-filters/normalize-request.lua)
- [kong/llm/plugin/shared-filters/normalize-sse-chunk.lua](kong/llm/plugin/shared-filters/normalize-sse-chunk.lua)
- [kong/llm/plugin/shared-filters/parse-json-response.lua](kong/llm/plugin/shared-filters/parse-json-response.lua)
- [kong/llm/plugin/shared-filters/parse-request.lua](kong/llm/plugin/shared-filters/parse-request.lua)
- [kong/llm/plugin/shared-filters/parse-sse-chunk.lua](kong/llm/plugin/shared-filters/parse-sse-chunk.lua)
- [kong/llm/plugin/shared-filters/serialize-analytics.lua](kong/llm/plugin/shared-filters/serialize-analytics.lua)
- [kong/meta.lua](kong/meta.lua)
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
- [spec/03-plugins/38-ai-proxy/01-unit_spec.lua](spec/03-plugins/38-ai-proxy/01-unit_spec.lua)
- [spec/fixtures/1.2_custom_nginx.template](spec/fixtures/1.2_custom_nginx.template)
- [spec/fixtures/custom_nginx.template](spec/fixtures/custom_nginx.template)
- [spec/kong_tests.conf](spec/kong_tests.conf)

</details>



This document covers Kong Gateway's core functionality and AI integration capabilities. It describes the fundamental gateway architecture, AI/LLM proxy capabilities, multi-provider AI support, and advanced routing features that form the foundation of Kong's cloud-native API gateway platform.

For information about Kong's initialization and startup process, see [Initialization and Lifecycle](#2.2). For details about the request processing pipeline, see [Request Processing Pipeline](#2.3). For AI-specific plugin implementations, see [AI and LLM Plugins](#6.3).

## Core Gateway Architecture

Kong Gateway operates as a cloud-native API gateway built on OpenResty/Nginx with extensive Lua-based extensibility. The core architecture integrates traditional API gateway functionality with advanced AI capabilities.

Title: Kong Core Architecture and Dependency Map
```mermaid
graph TB
    subgraph "Kong Gateway Core [kong/init.lua]"
        KongMeta["kong/meta.lua<br/>Version: 3.10.0"]
        KongInit["kong/init.lua<br/>Main Initialization"]
        KongRouter["kong/router.lua<br/>Request Routing"]
        PluginSystem["kong/runloop/plugins_iterator.lua<br/>Plugin Framework"]
        KongGlobal["kong/global.lua<br/>PDK 'kong' object"]
    end
    
    subgraph "OpenResty Foundation"
        Nginx["nginx binary<br/>OpenResty 1.27.1.2"]
        LuaJIT["LuaJIT Runtime<br/>Embedded in Nginx"]
        KongNginxModule["lua-kong-nginx-module<br/>C Extensions"]
    end
    
    subgraph "Core Dependencies [.requirements]"
        OpenSSL["OpenSSL 3.4.1<br/>TLS/Crypto"]
        LMDB["lua-resty-lmdb 1.6.0<br/>Configuration Cache"]
        Events["lua-resty-events 0.3.1<br/>Inter-worker Communication"]
        ATCRouter["ATC_ROUTER<br/>Expression Router"]
        Ada["ADA 2.9.2<br/>URL Parser"]
    end
    
    subgraph "AI Infrastructure [kong/llm/]"
        AIDriver["kong/llm/plugin/base.lua<br/>Plugin Interface"]
        AIProviders["kong/llm/drivers/<br/>Provider Implementations"]
        AIPlugins["kong/constants.lua<br/>AI Plugin Map"]
    end
    
    KongInit --> Nginx
    KongInit --> PluginSystem
    KongInit --> KongGlobal
    KongRouter --> ATCRouter
    PluginSystem --> AIPlugins
    AIPlugins --> AIDriver
    AIDriver --> AIProviders
    
    Nginx --> LuaJIT
    Nginx --> KongNginxModule
    LuaJIT --> OpenSSL
    LuaJIT --> LMDB
    LuaJIT --> Events
    LuaJIT --> Ada
```

**Sources:** [kong/meta.lua:1-30](), [kong/init.lua:1-100](), [.requirements:1-34](), [kong/constants.lua:39-44](), [kong/runloop/handler.lua:17-20]()

## AI Integration Architecture

Kong's AI capabilities are built around a unified LLM driver framework that supports multiple AI providers through a consistent interface. The architecture enables seamless integration with various AI services while maintaining performance and reliability.

Title: AI Request Lifecycle and LLM Driver Entity Space
```mermaid
graph TB
    subgraph "AI Request Flow [kong/llm/plugin/]"
        ClientRequest["Client AI Request"]
        AIProxy["ai-proxy plugin<br/>[kong/constants.lua:39]"]
        AITransformer["ai-request-transformer<br/>[kong/llm/plugin/shared-filters/parse-request.lua]"]
        AIGuard["ai-prompt-guard<br/>[kong/constants.lua:42]"]
    end
    
    subgraph "LLM Driver Framework [kong/llm/drivers/]"
        LLMShared["kong/llm/drivers/shared.lua<br/>Common Driver Logic"]
        ProviderFactory["kong/llm/plugin/base.lua<br/>Driver Instantiation"]
        AICtx["kong/llm/plugin/ctx.lua<br/>AI Request Context"]
    end
    
    subgraph "AI Provider Drivers [kong/llm/drivers/]"
        OpenAI["openai.lua<br/>OpenAI Driver"]
        Azure["azure.lua<br/>Azure OpenAI Driver"]
        Anthropic["anthropic.lua<br/>Anthropic Driver"]
        Bedrock["bedrock.lua<br/>AWS Bedrock Driver"]
        Gemini["gemini.lua<br/>Google Gemini Driver"]
        HuggingFace["huggingface.lua<br/>HF Driver"]
    end
    
    subgraph "AI Runtime Features"
        Streaming["SSE Parsing<br/>normalize-sse-chunk.lua"]
        Analytics["AI Analytics<br/>serialize-analytics.lua"]
        JSONNorm["JSON Normalization<br/>normalize-json-response.lua"]
    end
    
    ClientRequest --> AIProxy
    AIProxy --> AITransformer
    AITransformer --> AIGuard
    AIGuard --> ProviderFactory
    
    ProviderFactory --> AICtx
    AICtx --> OpenAI
    AICtx --> Azure
    AICtx --> Bedrock
    AICtx --> Gemini
    
    AIProxy --> Streaming
    AIProxy --> Analytics
    AIProxy --> JSONNorm
```

**Sources:** [CHANGELOG.md:44-98](), [CHANGELOG.md:164-167](), [kong/constants.lua:39-44](), [kong/llm/plugin/ctx.lua:1-10](), [kong/llm/drivers/shared.lua:1-20]()

## Multi-Provider AI Support

Kong supports a comprehensive range of AI providers through standardized interfaces. Each provider implementation handles authentication, request formatting, and response processing specific to that service.

| Provider | Driver File | Supported Features | Authentication |
|----------|-------------|-------------------|----------------|
| OpenAI | `kong/llm/drivers/openai.lua` | Chat, Completions, Functions, Streaming | API Key |
| Azure OpenAI | `kong/llm/drivers/azure.lua` | Chat, Completions, Functions, Streaming | API Key, Entra ID |
| Anthropic Claude | `kong/llm/drivers/anthropic.lua` | Messages API, Functions, Streaming | API Key |
| AWS Bedrock | `kong/llm/drivers/bedrock.lua` | Converse API, Boto3 SDK support | AWS Credentials |
| Google Gemini | `kong/llm/drivers/gemini.lua` | GenerateContent, Google GenAI SDK | API Key, Cloud Auth |
| Hugging Face | `kong/llm/drivers/huggingface.lua` | Inference API, Text Generation | API Token |
| Mistral | `kong/llm/drivers/mistral.lua` | Chat Completions, Streaming | API Key |
| Cohere | `kong/llm/drivers/cohere.lua` | Generate, Chat, Functions | API Key |

**Sources:** [CHANGELOG.md:44-45](), [CHANGELOG.md:164-167](), [CHANGELOG.md:540-547](), [kong/llm/drivers/bedrock.lua:1-10](), [kong/llm/drivers/gemini.lua:1-10]()

## Advanced Routing and System Configuration

Kong provides sophisticated routing capabilities through both traditional and expression-based routers. Configuration is managed via `kong.conf` and template-driven Nginx generation.

### System Configuration Defaults
Kong's core behavior is governed by defaults defined in the codebase, which can be overridden via environment variables (prefixed with `KONG_`).

| Property | Default Value | Description |
|----------|---------------|-------------|
| `database` | `postgres` | Primary data store for configuration |
| `router_flavor` | `traditional_compatible` | Determines the routing engine used |
| `mem_cache_size` | `128m` | Size of the in-memory cache for DB entities |
| `role` | `traditional` | Node role in a cluster (CP/DP/Traditional) |
| `wasm` | `off` | Enable/Disable WebAssembly support |

**Sources:** [kong.conf.default:121-223](), [kong/templates/kong_defaults.lua:50-203]()

### Routing Architecture
The routing system matches incoming requests to configured Services and Routes using either path-based logic or the ATC expression engine.

Title: Router Execution and ATC Integration
```mermaid
graph LR
    subgraph "Nginx Phase Execution"
        Rewrite["rewrite_by_lua_block"]
        Access["access_by_lua_block"]
    end
    
    subgraph "Kong Router Engine [kong/runloop/handler.lua]"
        Router["ROUTER object"]
        RouterCache["ROUTER_CACHE [lrucache]"]
        Rebuild["rebuild() function"]
    end
    
    subgraph "ATC Router Engine"
        ATCLib["libatc_router.so"]
        ATCLogic["Expression Evaluation"]
    end
    
    Rewrite --> Router
    Access --> Router
    Router --> RouterCache
    RouterCache -- "Cache Miss" --> Rebuild
    Rebuild --> ATCLib
    ATCLib --> ATCLogic
```

**Sources:** [kong/runloop/handler.lua:61-100](), [kong/runloop/handler.lua:233-244](), [kong/templates/nginx_kong.lua:145-152]()

## Core System Shared Memory (SHM)
Kong utilizes several Nginx shared memory zones for inter-worker communication and caching. These are defined in the Nginx template and validated during initialization.

| SHM Name | Default Size | Purpose |
|----------|--------------|---------|
| `kong` | `5m` | Node-wide state, ID, and basic metrics |
| `kong_db_cache` | `MEM_CACHE_SIZE` | Primary cache for configuration entities |
| `kong_locks` | `8m` | Mutexes for worker-level operations |
| `kong_healthchecks` | `5m` | Upstream target health status |
| `kong_secrets` | `5m` | Storage for decrypted sensitive values |

**Sources:** [kong/templates/nginx_kong.lua:15-24](), [kong/init.lua:40-47](), [kong/constants.lua:189-198]()

---

# Page: Initialization and Lifecycle

# Initialization and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong.conf.default](kong.conf.default)
- [kong/cmd/health.lua](kong/cmd/health.lua)
- [kong/cmd/init.lua](kong/cmd/init.lua)
- [kong/cmd/migrations.lua](kong/cmd/migrations.lua)
- [kong/cmd/prepare.lua](kong/cmd/prepare.lua)
- [kong/cmd/quit.lua](kong/cmd/quit.lua)
- [kong/cmd/reload.lua](kong/cmd/reload.lua)
- [kong/cmd/restart.lua](kong/cmd/restart.lua)
- [kong/cmd/start.lua](kong/cmd/start.lua)
- [kong/cmd/stop.lua](kong/cmd/stop.lua)
- [kong/cmd/utils/migrations.lua](kong/cmd/utils/migrations.lua)
- [kong/cmd/utils/nginx_signals.lua](kong/cmd/utils/nginx_signals.lua)
- [kong/cmd/utils/prefix_handler.lua](kong/cmd/utils/prefix_handler.lua)
- [kong/conf_loader/init.lua](kong/conf_loader/init.lua)
- [kong/constants.lua](kong/constants.lua)
- [kong/db/init.lua](kong/db/init.lua)
- [kong/db/strategies/connector.lua](kong/db/strategies/connector.lua)
- [kong/db/strategies/postgres/connector.lua](kong/db/strategies/postgres/connector.lua)
- [kong/init.lua](kong/init.lua)
- [kong/runloop/handler.lua](kong/runloop/handler.lua)
- [kong/runloop/plugins_iterator.lua](kong/runloop/plugins_iterator.lua)
- [kong/templates/kong_defaults.lua](kong/templates/kong_defaults.lua)
- [kong/templates/nginx.lua](kong/templates/nginx.lua)
- [kong/templates/nginx_kong.lua](kong/templates/nginx_kong.lua)
- [kong/templates/nginx_kong_stream.lua](kong/templates/nginx_kong_stream.lua)
- [spec/01-unit/03-conf_loader_spec.lua](spec/01-unit/03-conf_loader_spec.lua)
- [spec/01-unit/04-prefix_handler_spec.lua](spec/01-unit/04-prefix_handler_spec.lua)
- [spec/02-integration/02-cmd/02-start_stop_spec.lua](spec/02-integration/02-cmd/02-start_stop_spec.lua)
- [spec/02-integration/02-cmd/03-reload_spec.lua](spec/02-integration/02-cmd/03-reload_spec.lua)
- [spec/02-integration/02-cmd/04-version_spec.lua](spec/02-integration/02-cmd/04-version_spec.lua)
- [spec/02-integration/02-cmd/05-check_spec.lua](spec/02-integration/02-cmd/05-check_spec.lua)
- [spec/02-integration/02-cmd/06-restart_spec.lua](spec/02-integration/02-cmd/06-restart_spec.lua)
- [spec/02-integration/02-cmd/07-health_spec.lua](spec/02-integration/02-cmd/07-health_spec.lua)
- [spec/02-integration/02-cmd/08-quit_spec.lua](spec/02-integration/02-cmd/08-quit_spec.lua)
- [spec/02-integration/02-cmd/09-prepare_spec.lua](spec/02-integration/02-cmd/09-prepare_spec.lua)
- [spec/02-integration/02-cmd/10-migrations_spec.lua](spec/02-integration/02-cmd/10-migrations_spec.lua)
- [spec/02-integration/03-db/01-db_spec.lua](spec/02-integration/03-db/01-db_spec.lua)
- [spec/02-integration/03-db/11-postgres-ro_spec.lua](spec/02-integration/03-db/11-postgres-ro_spec.lua)
- [spec/02-integration/07-sdk/04-plugin-config_spec.lua](spec/02-integration/07-sdk/04-plugin-config_spec.lua)
- [spec/fixtures/1.2_custom_nginx.template](spec/fixtures/1.2_custom_nginx.template)
- [spec/fixtures/custom_nginx.template](spec/fixtures/custom_nginx.template)
- [spec/kong_tests.conf](spec/kong_tests.conf)

</details>



This document covers Kong Gateway's startup process, worker initialization, configuration loading, and Nginx integration. It explains how Kong initializes its core components, loads configurations, sets up workers, and integrates with the underlying Nginx server to handle requests.

For information about request processing after initialization, see [Request Processing Pipeline](2.3). For details about configuration management, see [Configuration Management System](2.4).

## Overview

Kong Gateway follows a multi-phase initialization process that prepares the system for handling requests. The initialization occurs at two main levels: the master process initialization (`Kong.init()`) and worker process initialization (`Kong.init_worker()`). This process involves loading configurations, setting up database connections, initializing plugins, building routers, and preparing the Nginx integration.

### Startup Sequence Diagram

The following diagram bridges the high-level startup phases to the specific code entities responsible for them.

```mermaid
graph TB
    Start["Kong Startup"] --> ConfigLoad["Configuration Loading"]
    ConfigLoad --> MasterInit["Kong.init()"]
    MasterInit --> NginxStart["Nginx Master Process"]
    NginxStart --> WorkerSpawn["Worker Process Spawn"]
    WorkerSpawn --> WorkerInit["Kong.init_worker()"]
    WorkerInit --> Ready["Ready to Handle Requests"]
    
    ConfigLoad -- "uses" --> conf_loader["kong.conf_loader.init"]
    MasterInit -- "defined in" --> kong_init["kong.init.init()"]
    WorkerInit -- "defined in" --> kong_init_worker["kong.init.init_worker()"]
    
    subgraph "Code Entities"
    conf_loader
    kong_init
    kong_init_worker
    end
```

Sources: [kong/init.lua:636-810](), [kong/init.lua:813-1024](), [kong/conf_loader/init.lua:212-500]()

## Configuration Loading Process

Kong's configuration system merges settings from multiple sources with a defined precedence order. The `conf_loader` module handles this complex process of loading, validating, and processing configuration values.

### Configuration Sources and Precedence

Kong prioritizes configuration sources to allow for flexible deployment environments:

1.  **Custom Configuration**: Values passed directly to the loader (e.g., via CLI arguments).
2.  **Environment Variables**: Variables prefixed with `KONG_` (e.g., `KONG_DATABASE=postgres`).
3.  **Configuration File**: Settings defined in the `kong.conf` file.
4.  **Default Values**: Hardcoded defaults in the codebase.

```mermaid
graph LR
    Defaults["Default Configuration"] --> FileConfig["Configuration File"]
    FileConfig --> EnvVars["Environment Variables"]
    EnvVars --> CustomConf["Custom Configuration"]
    
    CustomConf --> Merged["Merged Configuration"]
    Merged --> Validation["Validation & Processing"]
    Validation --> FinalConfig["Final Configuration"]
    
    Defaults -.- DefaultsFile["kong/templates/kong_defaults.lua"]
    FileConfig -.- ConfigFile["kong.conf"]
    EnvVars -.- EnvExample["KONG_DATABASE"]
    CustomConf -.- CLIExample["--database"]
```

### Configuration Processing Pipeline

The configuration loading follows these key steps in `kong.conf_loader.load()` [kong/conf_loader/init.lua:212-500]():

1.  **Load Defaults**: Read base configuration from `kong.templates.kong_defaults` [kong/conf_loader/init.lua:220-223]().
2.  **Process Environment Variables**: Override with `KONG_*` environment variables using `kong.cmd.utils.env` [kong/conf_loader/init.lua:260-265]().
3.  **Dynamic Properties**: Inject Nginx directives based on Kong settings [kong/conf_loader/init.lua:107-124]().
4.  **Vault Resolution**: Dereference any vault-based configuration values (e.g., secrets stored in environment variables or external providers) [kong/conf_loader/init.lua:350-360]().

Sources: [kong/conf_loader/init.lua:212-500](), [kong/templates/kong_defaults.lua:1-230](), [kong/conf_loader/init.lua:62-124]()

## Master Process Initialization (Kong.init)

The master process initialization (`Kong.init()`) prepares Kong's core systems before any worker processes start. This phase is executed once within the Nginx `init_by_lua_block`.

### Key Initialization Tasks

*   **Shared Memory Validation**: Kong ensures that all required `lua_shared_dict` entries (defined in `kong.constants.DICTS`) are present in the Nginx configuration [kong/init.lua:40-47]().
*   **Database Schema Check**: If a database is used, Kong verifies the schema state and migration status using `db:schema_state()` [kong/init.lua:674-691]().
*   **Plugin Schema Loading**: Kong loads schemas for all plugins listed in `loaded_plugins` to ensure configuration validity [kong/init.lua:715-718]().
*   **Clustering Setup**: In Hybrid mode, the Control Plane (CP) or Data Plane (DP) components are initialized, including the RPC manager if enabled [kong/init.lua:701-713]().

```lua
-- Plugin and Vault schema loading in kong/init.lua
assert(db.vaults:load_vault_schemas(config.loaded_vaults))
assert(db.plugins:load_plugin_schemas(config.loaded_plugins))
```

Sources: [kong/init.lua:636-810](), [kong/constants.lua:189-198](), [kong/init.lua:40-47]()

## Worker Process Initialization (Kong.init_worker)

Worker process initialization (`Kong.init_worker()`) prepares individual worker processes to handle requests. Each worker process executes this independently within the `init_worker_by_lua_block`.

### Worker Initialization Flow

1.  **Random Seed**: Initialize the random number generator for the worker [kong/init.lua:830-833]().
2.  **Event Systems**: Initialize `worker_events` for inter-worker communication and `cluster_events` for inter-node communication [kong/init.lua:856-870]().
3.  **Cache Systems**: Initialize the `db_cache` and `core_cache` using `kong.global.init_cache` [kong/init.lua:872-886]().
4.  **Router and Plugins**: Build the initial router instance and plugin iterator [kong/init.lua:975-985]().
5.  **Plugin init_worker**: Execute the `init_worker` phase for every enabled plugin [kong/init.lua:987-995]().

### DB-less and Declarative Config

In DB-less mode, the worker is responsible for loading the declarative configuration from a file or the Control Plane [kong/init.lua:912-960]().

```lua
-- Declarative config loading in kong/init.lua
if is_dbless(kong.configuration) then
  local declarative = require "kong.db.declarative"
  ok, err = declarative.load_from_file(kong.configuration.declarative_config)
end
```

Sources: [kong/init.lua:813-1024](), [kong/init.lua:856-886](), [kong/init.lua:912-960]()

## Nginx Integration and Template System

Kong generates the `nginx.conf` file dynamically based on its own configuration and a set of OpenResty-compatible templates.

### Nginx Phase Integration

The generated configuration maps Nginx phases to Kong's Lua entry points:

| Nginx Phase | Kong Entry Point | File:Line |
| :--- | :--- | :--- |
| `init_by_lua_block` | `Kong.init()` | [kong/templates/nginx_kong.lua:53-55]() |
| `init_worker_by_lua_block` | `Kong.init_worker()` | [kong/templates/nginx_kong.lua:57-59]() |
| `ssl_certificate_by_lua_block` | `Kong.ssl_certificate()` | [kong/templates/nginx_kong.lua:129-131]() |
| `rewrite_by_lua_block` | `Kong.rewrite()` | [kong/templates/nginx_kong.lua:145-147]() |
| `access_by_lua_block` | `Kong.access()` | [kong/templates/nginx_kong.lua:149-151]() |
| `balancer_by_lua_block` | `Kong.balancer()` | [kong/templates/nginx_kong.lua:85-87]() |
| `log_by_lua_block` | `Kong.log()` | [kong/templates/nginx_kong.lua:161-163]() |

### Template Generation

The `kong.cmd.utils.prefix_handler` module is responsible for compiling these templates into the final Nginx configuration within the Kong prefix directory [kong/cmd/utils/prefix_handler.lua:249-337]().

Sources: [kong/templates/nginx_kong.lua:1-220](), [kong/cmd/utils/prefix_handler.lua:1-100]()

## Router and Plugin System Initialization

The `kong.runloop.handler` manages the lifecycle of the router and the plugin iterator. These are rebuilt whenever the configuration changes.

### Router Rebuilding

The router is built by fetching all routes and services from the database (or LMDB in DB-less mode) and passing them to the `kong.router` module [kong/runloop/handler.lua:347-437]().

```mermaid
graph TD
    RouterUpdate["Router Update"] --> FetchRoutes["Fetch Routes/Services"]
    FetchRoutes --> FilterSubsystem["Filter by Subsystem (http/stream)"]
    FilterSubsystem --> BuildATC["Build ATC Router"]
    BuildATC --> UpdateGlobal["Update Global ROUTER Variable"]
    
    FetchRoutes -- "uses" --> db_routes["kong.db.routes"]
    BuildATC -- "uses" --> router_new["kong.router.new()"]
```

### Plugin Iterator

The `PluginsIterator` [kong/runloop/plugins_iterator.lua:1-200]() determines the execution order of plugins for each request. It filters plugins based on the current subsystem (e.g., HTTP vs Stream) and the specific protocols supported by the plugin [kong/runloop/plugins_iterator.lua:141-154]().

Sources: [kong/runloop/handler.lua:347-437](), [kong/runloop/plugins_iterator.lua:1-200](), [kong/runloop/plugins_iterator.lua:141-154]()

## Error Handling and Recovery

Kong tracks initialization errors to prevent unsafe request processing. If `Kong.init_worker()` fails, the error is stashed, and subsequent requests may be rejected or logged with an alert [kong/init.lua:168-198]().

```lua
-- Error stashing in kong/init.lua
stash_init_worker_error = function(err)
  -- ... insert error into init_worker_errors ...
  return ngx_log(ngx_CRIT, "worker initialization error: ", err,
                           "; this node must be restarted")
end
```

Sources: [kong/init.lua:160-198](), [kong/init.lua:182-184]()

---

# Page: Request Processing Pipeline

# Request Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/dynamic-set-tls-in-pdk-set_scheme.yml](changelog/unreleased/kong/dynamic-set-tls-in-pdk-set_scheme.yml)
- [changelog/unreleased/kong/fix-pdk-clear-query-arg-space-encoding.yml](changelog/unreleased/kong/fix-pdk-clear-query-arg-space-encoding.yml)
- [kong.conf.default](kong.conf.default)
- [kong/cmd/prepare.lua](kong/cmd/prepare.lua)
- [kong/cmd/utils/prefix_handler.lua](kong/cmd/utils/prefix_handler.lua)
- [kong/conf_loader/init.lua](kong/conf_loader/init.lua)
- [kong/constants.lua](kong/constants.lua)
- [kong/error_handlers.lua](kong/error_handlers.lua)
- [kong/init.lua](kong/init.lua)
- [kong/pdk/request.lua](kong/pdk/request.lua)
- [kong/pdk/response.lua](kong/pdk/response.lua)
- [kong/pdk/service.lua](kong/pdk/service.lua)
- [kong/pdk/service/request.lua](kong/pdk/service/request.lua)
- [kong/pdk/service/response.lua](kong/pdk/service/response.lua)
- [kong/runloop/handler.lua](kong/runloop/handler.lua)
- [kong/runloop/plugins_iterator.lua](kong/runloop/plugins_iterator.lua)
- [kong/templates/kong_defaults.lua](kong/templates/kong_defaults.lua)
- [kong/templates/nginx.lua](kong/templates/nginx.lua)
- [kong/templates/nginx_kong.lua](kong/templates/nginx_kong.lua)
- [kong/templates/nginx_kong_stream.lua](kong/templates/nginx_kong_stream.lua)
- [spec/01-unit/03-conf_loader_spec.lua](spec/01-unit/03-conf_loader_spec.lua)
- [spec/01-unit/04-prefix_handler_spec.lua](spec/01-unit/04-prefix_handler_spec.lua)
- [spec/02-integration/02-cmd/09-prepare_spec.lua](spec/02-integration/02-cmd/09-prepare_spec.lua)
- [spec/02-integration/05-proxy/04-plugins_triggering_spec.lua](spec/02-integration/05-proxy/04-plugins_triggering_spec.lua)
- [spec/02-integration/05-proxy/12-error_default_type_spec.lua](spec/02-integration/05-proxy/12-error_default_type_spec.lua)
- [spec/02-integration/05-proxy/13-error_handlers_spec.lua](spec/02-integration/05-proxy/13-error_handlers_spec.lua)
- [spec/02-integration/07-sdk/04-plugin-config_spec.lua](spec/02-integration/07-sdk/04-plugin-config_spec.lua)
- [spec/fixtures/1.2_custom_nginx.template](spec/fixtures/1.2_custom_nginx.template)
- [spec/fixtures/custom_nginx.template](spec/fixtures/custom_nginx.template)
- [spec/fixtures/custom_plugins/kong/plugins/init-worker-lua-error/handler.lua](spec/fixtures/custom_plugins/kong/plugins/init-worker-lua-error/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/init-worker-lua-error/schema.lua](spec/fixtures/custom_plugins/kong/plugins/init-worker-lua-error/schema.lua)
- [spec/kong_tests.conf](spec/kong_tests.conf)
- [t/01-pdk/04-request/00-phase_checks.t](t/01-pdk/04-request/00-phase_checks.t)
- [t/01-pdk/04-request/15-get_raw_body.t](t/01-pdk/04-request/15-get_raw_body.t)
- [t/01-pdk/04-request/16-get_body.t](t/01-pdk/04-request/16-get_body.t)
- [t/01-pdk/04-request/18-get_forwarded_path.t](t/01-pdk/04-request/18-get_forwarded_path.t)
- [t/01-pdk/06-service-request/00-phase_checks.t](t/01-pdk/06-service-request/00-phase_checks.t)
- [t/01-pdk/06-service-request/14-clear_query_arg.t](t/01-pdk/06-service-request/14-clear_query_arg.t)
- [t/01-pdk/07-service-response/00-phase_checks.t](t/01-pdk/07-service-response/00-phase_checks.t)
- [t/01-pdk/08-response/00-phase_checks.t](t/01-pdk/08-response/00-phase_checks.t)
- [t/01-pdk/08-response/01-get_status.t](t/01-pdk/08-response/01-get_status.t)
- [t/01-pdk/08-response/02-get_header.t](t/01-pdk/08-response/02-get_header.t)
- [t/01-pdk/08-response/03-get_headers.t](t/01-pdk/08-response/03-get_headers.t)
- [t/01-pdk/08-response/04-set_status.t](t/01-pdk/08-response/04-set_status.t)
- [t/01-pdk/08-response/05-set_header.t](t/01-pdk/08-response/05-set_header.t)
- [t/01-pdk/08-response/06-add_header.t](t/01-pdk/08-response/06-add_header.t)
- [t/01-pdk/08-response/07-clear_header.t](t/01-pdk/08-response/07-clear_header.t)
- [t/01-pdk/08-response/08-set_headers.t](t/01-pdk/08-response/08-set_headers.t)
- [t/01-pdk/08-response/09-set_raw_body.t](t/01-pdk/08-response/09-set_raw_body.t)
- [t/01-pdk/08-response/10-set_body.t](t/01-pdk/08-response/10-set_body.t)
- [t/01-pdk/08-response/11-exit.t](t/01-pdk/08-response/11-exit.t)
- [t/01-pdk/08-response/12-get_source.t](t/01-pdk/08-response/12-get_source.t)
- [t/01-pdk/08-response/13-error.t](t/01-pdk/08-response/13-error.t)
- [t/01-pdk/08-response/14-get_raw_body.t](t/01-pdk/08-response/14-get_raw_body.t)
- [t/01-pdk/09-service/00-phase_checks.t](t/01-pdk/09-service/00-phase_checks.t)
- [t/01-pdk/09-service/03-set-tls-cert-key.t](t/01-pdk/09-service/03-set-tls-cert-key.t)
- [t/01-pdk/09-service/04-set-retries.t](t/01-pdk/09-service/04-set-retries.t)
- [t/01-pdk/09-service/05-set-timeouts.t](t/01-pdk/09-service/05-set-timeouts.t)

</details>



This document describes how Kong Gateway processes incoming requests through its Nginx-based architecture, covering the flow from initial request receipt through response delivery. It details the execution phases, plugin integration points, and request routing mechanisms that comprise Kong's core request processing pipeline.

For information about Kong's initialization and startup process, see [Initialization and Lifecycle](2.2). For details about configuration management, see [Configuration Management System](2.4). For routing implementation specifics, see [Router Implementation](5.1).

## Overview

Kong Gateway processes requests through a series of well-defined phases implemented via Nginx's Lua integration. Each phase serves a specific purpose in the request lifecycle, from SSL termination and routing to load balancing and response modification. The pipeline is designed to be highly extensible through Kong's plugin system, which hooks into specific phases to provide authentication, transformation, logging, and other capabilities.

The request processing pipeline operates within two main contexts:
- **HTTP subsystem**: Handles HTTP/HTTPS, gRPC/gRPCs traffic via the proxy listeners [kong/templates/nginx_kong.lua:90-217]().
- **Stream subsystem**: Handles TCP/TLS/UDP traffic via the stream listeners [kong/templates/nginx_kong_stream.lua:75-140]().

## Nginx Integration and Phase Architecture

Kong leverages Nginx's modular phase-based architecture to process requests. The integration is defined in the Nginx configuration template and executed through Lua handlers.

### Nginx Configuration Template

The core Nginx server configuration establishes the phase handlers by mapping Nginx directive blocks to the `Kong` global object methods:

```mermaid
graph TD
    subgraph "Nginx Configuration (nginx_kong.lua)"
    A["server { ... }"] --> B["ssl_certificate_by_lua_block"]
    A --> C["rewrite_by_lua_block"]
    A --> D["access_by_lua_block"]
    A --> E["header_filter_by_lua_block"]
    A --> F["body_filter_by_lua_block"]
    A --> G["log_by_lua_block"]
    end

    subgraph "Kong Core Entry Points (init.lua)"
    B --> B1["Kong.ssl_certificate()"]
    C --> C1["Kong.rewrite()"]
    D --> D1["Kong.access()"]
    E --> E1["Kong.header_filter()"]
    F --> F1["Kong.body_filter()"]
    G --> G1["Kong.log()"]
    end

    subgraph "Upstream Block"
    H["upstream kong_upstream { ... }"] --> I["balancer_by_lua_block"]
    I --> I1["Kong.balancer()"]
    end
```

**Nginx Phase Integration**
Sources: [kong/templates/nginx_kong.lua:129-163](), [kong/templates/nginx_kong.lua:85-88]()

### Core Phase Functions

All phase handlers are implemented in the main Kong module and follow a consistent pattern of context initialization, plugin execution, and phase-specific processing. The `Kong` global object is initialized in `kong/init.lua` [kong/init.lua:65]().

**Kong Phase Handler Functions**
Sources: [kong/init.lua:1034-1464]()

## Request Processing Flow

The request processing pipeline follows a sequential flow through multiple phases, each with specific responsibilities and plugin execution patterns.

### HTTP Request Flow

For HTTP/HTTPS requests, the processing follows this sequence:

```mermaid
sequenceDiagram
    participant C as "Client"
    participant N as "Nginx (Worker Process)"
    participant K as "kong.init.lua"
    participant PI as "kong.runloop.plugins_iterator"
    participant R as "kong.router"
    participant B as "kong.runloop.balancer"
    participant U as "Upstream Service"

    C->>N: HTTPS Request
    N->>K: Kong.ssl_certificate()
    K->>PI: execute_global_plugins_iterator("certificate")
    
    N->>K: Kong.rewrite()
    K->>R: Router matching (via runloop.rewrite.before)
    K->>PI: execute_global_plugins_iterator("rewrite")
    
    N->>K: Kong.access()
    K->>PI: execute_collecting_plugins_iterator("access")
    Note over K,PI: Authentication/Authorization/AI-Proxy
    
    N->>B: Kong.balancer()
    B->>B: balancer.execute()
    B->>U: Forward Request
    
    U->>N: Response Headers
    N->>K: Kong.header_filter()
    K->>PI: execute_collected_plugins_iterator("header_filter")
    
    N->>K: Kong.body_filter()
    K->>PI: execute_collected_plugins_iterator("body_filter")
    
    N->>K: Kong.log()
    K->>PI: execute_collected_plugins_iterator("log")
    
    N->>C: Final Response
```

**HTTP Request Processing Sequence**
Sources: [kong/init.lua:1112-1464](), [kong/runloop/plugins_iterator.lua:29-65](), [kong/runloop/handler.lua:1001-1188]()

### Stream Request Flow

For TCP/TLS/UDP streams, the flow is handled by the `preread` phase instead of `access`/`rewrite`:

```mermaid
graph TD
    A["Client Connection"] --> B["Kong.preread()"]
    B --> C["Plugin Execution (PI)"]
    C --> D["Service/Route Resolution"]
    D --> E["Kong.balancer()"]
    E --> F["Upstream Connection"]
    F --> G["Kong.log()"]
```

**Stream Processing Flow**
Sources: [kong/init.lua:1058-1109](), [kong/templates/nginx_kong_stream.lua:75-140]()

## Phase-Specific Processing

### SSL Certificate Phase
The SSL certificate phase handles dynamic SSL certificate selection for HTTPS requests before the TLS handshake completes. It calls `certificate.execute()` to find matching SNIs and certificates in the database or cache [kong/init.lua:1034-1051]().

### Rewrite Phase
The rewrite phase performs initial request processing. It is the first phase where the router attempts to identify the Route and Service for the request via `runloop.rewrite.before()` [kong/init.lua:1145-1153]().

### Access Phase
The access phase is the primary plugin execution phase. It handles authentication, authorization, and request transformation. It uses the "collecting" iterator pattern, meaning it identifies all plugins that should run for the matched Route/Service/Consumer combination [kong/runloop/plugins_iterator.lua:60]().

### Balancer Phase
The balancer phase selects and connects to upstream targets. It integrates with Kong's internal load balancer to handle retries and health checks [kong/init.lua:1270-1349](). It uses `ngx.balancer` to set the peer address and timeouts [kong/init.lua:124-128]().

## Plugin Execution Patterns

Kong implements different plugin execution patterns based on the processing phase:

### Plugin Iterator Types

| Iterator Type | Phases | Description |
| :--- | :--- | :--- |
| **Global Iterator** | `certificate`, `rewrite` | Executes plugins that are configured globally or before route matching is finalized [kong/runloop/plugins_iterator.lua:44-51](). |
| **Collecting Iterator** | `access` (HTTP), `preread` (Stream) | Collects all plugins applicable to the specific Route, Service, and Consumer found during matching [kong/runloop/plugins_iterator.lua:60-61](). |
| **Collected Iterator** | `header_filter`, `body_filter`, `log` | Executes the set of plugins previously identified during the collecting phase [kong/runloop/plugins_iterator.lua:53-58](). |

**Plugin Iterator Implementation**
Sources: [kong/runloop/plugins_iterator.lua:29-65]()

## Router Integration

The request processing pipeline integrates closely with Kong's routing system. The router is retrieved and updated via `get_updated_router()` in the runloop handler [kong/runloop/handler.lua:1001-1005]().

### Router Update and Selection
Kong checks if the router needs to be rebuilt based on configuration changes using a rebuild counter stored in shared memory [kong/runloop/handler.lua:65-68]().

```mermaid
graph TD
    subgraph "kong.runloop.handler"
    A["Kong.rewrite()"] --> B["runloop.rewrite.before()"]
    B --> C["get_updated_router()"]
    C --> D["rebuild('router', ...)"]
    D --> E["Router:select()"]
    E --> F["Match Route & Service"]
    end
```

**Router Integration Points**
Sources: [kong/runloop/handler.lua:233-245](), [kong/runloop/handler.lua:1001-1015]()

## Error Handling and Response Flow

### Delayed Response Mechanism
The pipeline supports early response termination (e.g., if a plugin fails authentication). If a plugin or the core sets `ctx.delayed_response`, Kong will stop further execution of the current phase and flush the response to the client [kong/init.lua:1211-1221]().

### Error Handlers
When Nginx encounters an error (like a 404 or 500), it redirects to the `/kong_error_handler` location [kong/templates/nginx_kong.lua:103-105](). This triggers `kong_error_handlers`, which generates formatted responses based on the `error_default_type` configuration [kong/error_handlers.lua]().

Sources: [kong/init.lua:80](), [kong/templates/nginx_kong.lua:103-105]()

---

# Page: Configuration Management System

# Configuration Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong.conf.default](kong.conf.default)
- [kong/cmd/prepare.lua](kong/cmd/prepare.lua)
- [kong/cmd/utils/inject_confs.lua](kong/cmd/utils/inject_confs.lua)
- [kong/cmd/utils/prefix_handler.lua](kong/cmd/utils/prefix_handler.lua)
- [kong/cmd/utils/process_secrets.lua](kong/cmd/utils/process_secrets.lua)
- [kong/cmd/vault.lua](kong/cmd/vault.lua)
- [kong/conf_loader/constants.lua](kong/conf_loader/constants.lua)
- [kong/conf_loader/init.lua](kong/conf_loader/init.lua)
- [kong/conf_loader/parse.lua](kong/conf_loader/parse.lua)
- [kong/constants.lua](kong/constants.lua)
- [kong/db/dao/vaults.lua](kong/db/dao/vaults.lua)
- [kong/db/schema/vault_loader.lua](kong/db/schema/vault_loader.lua)
- [kong/init.lua](kong/init.lua)
- [kong/pdk/vault.lua](kong/pdk/vault.lua)
- [kong/runloop/handler.lua](kong/runloop/handler.lua)
- [kong/runloop/plugins_iterator.lua](kong/runloop/plugins_iterator.lua)
- [kong/templates/kong_defaults.lua](kong/templates/kong_defaults.lua)
- [kong/templates/nginx.lua](kong/templates/nginx.lua)
- [kong/templates/nginx_kong.lua](kong/templates/nginx_kong.lua)
- [kong/templates/nginx_kong_stream.lua](kong/templates/nginx_kong_stream.lua)
- [spec/01-unit/03-conf_loader_spec.lua](spec/01-unit/03-conf_loader_spec.lua)
- [spec/01-unit/04-prefix_handler_spec.lua](spec/01-unit/04-prefix_handler_spec.lua)
- [spec/01-unit/23-vaults_spec.lua](spec/01-unit/23-vaults_spec.lua)
- [spec/02-integration/02-cmd/09-prepare_spec.lua](spec/02-integration/02-cmd/09-prepare_spec.lua)
- [spec/02-integration/02-cmd/14-vault_spec.lua](spec/02-integration/02-cmd/14-vault_spec.lua)
- [spec/02-integration/04-admin_api/19-vaults_spec.lua](spec/02-integration/04-admin_api/19-vaults_spec.lua)
- [spec/02-integration/07-sdk/04-plugin-config_spec.lua](spec/02-integration/07-sdk/04-plugin-config_spec.lua)
- [spec/02-integration/13-vaults/01-vault_spec.lua](spec/02-integration/13-vaults/01-vault_spec.lua)
- [spec/02-integration/13-vaults/02-env_vault_spec.lua](spec/02-integration/13-vaults/02-env_vault_spec.lua)
- [spec/02-integration/13-vaults/03-mock_spec.lua](spec/02-integration/13-vaults/03-mock_spec.lua)
- [spec/fixtures/1.2_custom_nginx.template](spec/fixtures/1.2_custom_nginx.template)
- [spec/fixtures/custom_nginx.template](spec/fixtures/custom_nginx.template)
- [spec/fixtures/custom_vaults/kong/vaults/mock/init.lua](spec/fixtures/custom_vaults/kong/vaults/mock/init.lua)
- [spec/fixtures/custom_vaults/kong/vaults/mock/schema.lua](spec/fixtures/custom_vaults/kong/vaults/mock/schema.lua)
- [spec/kong_tests.conf](spec/kong_tests.conf)

</details>



This document covers Kong Gateway's configuration management system, which handles loading, validating, merging, and applying configuration from multiple sources across different deployment modes. The system supports both traditional database-backed deployments and declarative (DB-less) configurations.

## Configuration Architecture Overview

Kong's configuration management operates through a multi-layered system that processes configuration from various sources and applies them according to a strict precedence hierarchy.

Title: Configuration Management Data Flow
```mermaid
graph TB
    subgraph "Configuration Sources"
        DefaultConf["kong.conf.default<br/>Built-in Defaults"]
        ConfigFile["kong.conf<br/>Configuration File"]
        EnvVars["KONG_* Environment<br/>Variables"]
        CustomConf["Custom Configuration<br/>Parameters"]
    end
    
    subgraph "Configuration Loading"
        ConfLoader["conf_loader.load()"]
        Validation["Schema Validation<br/>& Type Conversion"]
        Merging["Source Merging<br/>with Precedence"]
    end
    
    subgraph "Configuration Application"
        TemplateEngine["Template Processing<br/>nginx.conf Generation"]
        DBConfig["Database Configuration<br/>Entity Management"]
        DeclarativeConfig["Declarative Configuration<br/>YAML/JSON Processing"]
    end
    
    subgraph "Runtime Management"
        InitPhase["init() Phase<br/>Configuration Setup"]
        InitWorkerPhase["init_worker() Phase<br/>Worker Initialization"]
        RuntimeReload["Runtime Reload<br/>Configuration Updates"]
    end
    
    DefaultConf --> ConfLoader
    ConfigFile --> ConfLoader
    EnvVars --> ConfLoader
    CustomConf --> ConfLoader
    
    ConfLoader --> Validation
    Validation --> Merging
    Merging --> TemplateEngine
    Merging --> DBConfig
    Merging --> DeclarativeConfig
    
    TemplateEngine --> InitPhase
    DBConfig --> InitPhase
    DeclarativeConfig --> InitPhase
    
    InitPhase --> InitWorkerPhase
    InitWorkerPhase --> RuntimeReload
```

Sources: [kong/conf_loader/init.lua:212-370](), [kong/init.lua:562-614](), [kong/templates/kong_defaults.lua:1-231]()

## Configuration Source Hierarchy

Kong processes configuration from multiple sources with a defined precedence order, where higher precedence sources override lower ones. This is primarily implemented in the `load` function of the configuration loader.

| Precedence | Source | Description | Code Entity |
|------------|--------|-------------|-------------|
| 1 (Highest) | Custom Parameters | Runtime-provided configuration | `custom_conf` argument |
| 2 | Environment Variables | `KONG_` prefixed variables | `KONG_` env vars |
| 3 | Configuration File | `kong.conf` file | `path` argument |
| 4 (Lowest) | Default Values | Built-in defaults | `kong.templates.kong_defaults` |

Title: Precedence Merging Logic
```mermaid
graph LR
    subgraph "Configuration Precedence Flow"
        Defaults["kong_defaults.lua<br/>Default Values"] --> FileConf["load_config_file()<br/>Configuration File"]
        FileConf --> EnvVars["KONG_* Environment<br/>Variables"]
        EnvVars --> CustomParams["custom_conf<br/>Highest Precedence"]
    end
    
    subgraph "Merging Process"
        CustomParams --> Merge["tablex.merge()<br/>Precedence Merging"]
        Merge --> ValidatedConf["Validated Configuration<br/>Final Result"]
    end
```

Sources: [kong/conf_loader/init.lua:212-370](), [kong/conf_loader/init.lua:161-170](), [kong/templates/kong_defaults.lua:1-230]()

## Configuration Loading Process

The configuration loading process in `conf_loader.load()` handles merging multiple configuration sources while applying validation and transformation rules.

### Key Loading Functions
*   `load(path, custom_conf, opts)`: The main entry point for loading the configuration [kong/conf_loader/init.lua:212-212]().
*   `load_config(thing)`: Parses a configuration string into a Lua table [kong/conf_loader/init.lua:127-127]().
*   `aliased_properties(conf)`: Handles backward compatibility for renamed properties [kong/conf_loader/init.lua:62-62]().
*   `deprecated_properties(conf, opts)`: Logs warnings for deprecated configuration keys [kong/conf_loader/init.lua:81-81]().

Title: Internal Loading Pipeline
```mermaid
graph TB
    subgraph "Phase 1: Source Loading"
        LoadDefaults["load_config(kong_default_conf)<br/>Base Configuration"]
        LoadFile["load_config_file(path)<br/>if Present"]
        LoadEnv["Process KONG_* Environment<br/>Variables"]
        LoadCustom["Apply custom_conf"]
    end
    
    subgraph "Phase 2: Processing"
        AliasProps["aliased_properties()<br/>Backward Compatibility"]
        DeprecatedProps["deprecated_properties()<br/>Warning Generation"]
        DynamicProps["dynamic_properties()<br/>Directive Generation"]
    end
    
    subgraph "Phase 3: Validation"
        CheckParse["check_and_parse()<br/>Schema Validation"]
        ProcessSecrets["process_secrets()<br/>Vault Dereferencing"]
        FinalConfig["Final Configuration Object"]
    end
    
    LoadDefaults --> LoadFile
    LoadFile --> LoadEnv
    LoadEnv --> LoadCustom
    LoadCustom --> AliasProps
    
    AliasProps --> DeprecatedProps
    DeprecatedProps --> DynamicProps
    
    DynamicProps --> CheckParse
    CheckParse --> ProcessSecrets
    ProcessSecrets --> FinalConfig
```

Sources: [kong/conf_loader/init.lua:212-370](), [kong/conf_loader/init.lua:62-124](), [kong/conf_loader/init.lua:127-153]()

## Declarative Configuration System

In DB-less mode, Kong utilizes a declarative configuration system. The `kong.db.declarative` module handles YAML/JSON parsing and loading into the LMDB cache.

*   **LMDB Storage**: Configuration is stored in an LMDB environment, defined by `lmdb_environment_path` [kong/templates/kong_defaults.lua:48-48]().
*   **Hash Validation**: Kong tracks configuration changes using an MD5 hash stored in `DECLARATIVE_HASH_KEY` [kong/constants.lua:213-213]().
*   **Reload Mechanism**: The `rebuild` function in the runloop ensures that the router and plugin iterator are updated when configuration versions change [kong/runloop/handler.lua:233-245]().

Sources: [kong/constants.lua:210-218](), [kong/runloop/handler.lua:233-245](), [kong/templates/kong_defaults.lua:48-50]()

## Configuration Template Processing

Kong generates the final Nginx configuration using the Penlight template engine and several predefined templates.

### Templates
*   `nginx_kong.lua`: The main HTTP subsystem template [kong/templates/nginx_kong.lua:1-612]().
*   `nginx.lua`: The top-level Nginx configuration template.
*   `kong_defaults.lua`: Default values for all Kong configuration parameters [kong/templates/kong_defaults.lua:1-230]().

Title: Nginx Configuration Generation
```mermaid
graph LR
    subgraph "Template Sources"
        MainTemplate["nginx.lua<br/>Main Template"]
        KongTemplate["nginx_kong.lua<br/>Kong HTTP Template"]
        StreamTemplate["nginx_kong_stream.lua<br/>Stream Template"]
    end
    
    subgraph "Template Processing"
        CompileEnv["prefix_handler.compile_kong_conf()<br/>Template Variables"]
        PlTemplate["pl_template.substitute()<br/>Substitution"]
    end
    
    subgraph "Generated Output"
        NginxConf["nginx-kong.conf<br/>Final Configuration"]
        InjectConf["nginx-kong-inject.conf<br/>Directive Injection"]
    end
    
    MainTemplate --> CompileEnv
    KongTemplate --> CompileEnv
    StreamTemplate --> CompileEnv
    
    CompileEnv --> PlTemplate
    PlTemplate --> NginxConf
    PlTemplate --> InjectConf
```

Sources: [kong/cmd/utils/prefix_handler.lua:1-8](), [kong/templates/nginx_kong.lua:1-15](), [kong/templates/kong_defaults.lua:1-230]()

## Runtime Configuration Management

During runtime, Kong monitors configuration state and triggers rebuilds of internal components like the router and plugin iterator.

### Component Rebuilding
*   **Router**: Triggered when `ROUTERS_REBUILD_COUNTER_KEY` is incremented [kong/runloop/handler.lua:67-68]().
*   **Plugins Iterator**: Updated via the `rebuild` function using a coroutine mutex to ensure atomicity [kong/runloop/handler.lua:233-245]().
*   **Shared Memory**: The `reset_kong_shm` function manages the `kong` shared dictionary, preserving critical keys like `kong:node_id` across reloads [kong/init.lua:221-246]().

Sources: [kong/runloop/handler.lua:64-74](), [kong/runloop/handler.lua:233-245](), [kong/init.lua:221-250]()

## Configuration Entities and Caching

Kong entities are categorized by their caching strategy in the `ENTITY_CACHE_STORE` [kong/constants.lua:156-174]().

| Entity Type | Cache Store | Description |
|-------------|-------------|-------------|
| `services` | `core_cache` | Upstream service definitions |
| `routes` | `core_cache` | URL routing rules |
| `plugins` | `core_cache` | Plugin configurations |
| `consumers` | `cache` | API consumers |
| `upstreams` | `core_cache` | Load balancer upstreams |

Sources: [kong/constants.lua:137-174]()

## SSL and Certificate Management

The configuration system handles automatic generation and management of SSL certificates for various listeners.

*   `gen_default_ssl_cert(kong_config, target)`: Generates self-signed certificates for proxy, admin, or status listeners if not provided [kong/cmd/utils/prefix_handler.lua:104-104]().
*   `gen_default_dhparams(kong_config)`: Generates Diffie-Hellman parameters based on configuration [kong/cmd/utils/prefix_handler.lua:71-71]().
*   **Shared Dicts**: SSL sessions and certificates are cached in shared dictionaries like `kong` (5m) and `kong_locks` (8m) [kong/templates/nginx_kong.lua:15-16]().

Sources: [kong/cmd/utils/prefix_handler.lua:71-199](), [kong/templates/nginx_kong.lua:15-25]()

---

# Page: Admin API and Management Interface

# Admin API and Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/busted](bin/busted)
- [bin/kong](bin/kong)
- [changelog/unreleased/kong/fix-duplicate-content-type.yml](changelog/unreleased/kong/fix-duplicate-content-type.yml)
- [kong/api/api_helpers.lua](kong/api/api_helpers.lua)
- [kong/api/arguments.lua](kong/api/arguments.lua)
- [kong/api/arguments_decoder.lua](kong/api/arguments_decoder.lua)
- [kong/api/endpoints.lua](kong/api/endpoints.lua)
- [kong/api/init.lua](kong/api/init.lua)
- [kong/api/routes/certificates.lua](kong/api/routes/certificates.lua)
- [kong/api/routes/consumers.lua](kong/api/routes/consumers.lua)
- [kong/api/routes/health.lua](kong/api/routes/health.lua)
- [kong/api/routes/kong.lua](kong/api/routes/kong.lua)
- [kong/api/routes/plugins.lua](kong/api/routes/plugins.lua)
- [kong/db/dao/certificates.lua](kong/db/dao/certificates.lua)
- [kong/db/dao/snis.lua](kong/db/dao/snis.lua)
- [kong/db/schema/entities/certificates.lua](kong/db/schema/entities/certificates.lua)
- [kong/db/schema/entities/consumers.lua](kong/db/schema/entities/consumers.lua)
- [kong/db/schema/entities/plugins.lua](kong/db/schema/entities/plugins.lua)
- [kong/db/schema/entities/snis.lua](kong/db/schema/entities/snis.lua)
- [kong/globalpatches.lua](kong/globalpatches.lua)
- [kong/pdk/nginx.lua](kong/pdk/nginx.lua)
- [kong/status/init.lua](kong/status/init.lua)
- [spec/01-unit/01-db/03-arguments_spec.lua](spec/01-unit/01-db/03-arguments_spec.lua)
- [spec/02-integration/04-admin_api/02-kong_routes_spec.lua](spec/02-integration/04-admin_api/02-kong_routes_spec.lua)
- [spec/02-integration/04-admin_api/03-consumers_routes_spec.lua](spec/02-integration/04-admin_api/03-consumers_routes_spec.lua)
- [spec/02-integration/04-admin_api/04-plugins_routes_spec.lua](spec/02-integration/04-admin_api/04-plugins_routes_spec.lua)
- [spec/02-integration/04-admin_api/06-certificates_routes_spec.lua](spec/02-integration/04-admin_api/06-certificates_routes_spec.lua)
- [spec/02-integration/04-admin_api/21-truncated_arguments_spec.lua](spec/02-integration/04-admin_api/21-truncated_arguments_spec.lua)
- [spec/02-integration/08-status_api/01-core_routes_spec.lua](spec/02-integration/08-status_api/01-core_routes_spec.lua)
- [spec/02-integration/08-status_api/02-targets_routes_spec.lua](spec/02-integration/08-status_api/02-targets_routes_spec.lua)
- [spec/fixtures/prometheus/metrics.conf](spec/fixtures/prometheus/metrics.conf)
- [t/01-pdk/10-nginx/00-phase_checks.t](t/01-pdk/10-nginx/00-phase_checks.t)

</details>



Kong Gateway provides comprehensive administrative interfaces for configuration management, monitoring, and operational control. This page covers the RESTful Admin API endpoints and the Kong Manager web-based user interface that enable administrators to configure services, routes, plugins, and other Kong entities.

For detailed information about specific Admin API endpoints, see [Admin API Endpoints](#3.1). For Kong Manager UI functionality, see [Kong Manager UI](#3.2). For database-level configuration management, see [Configuration Management System](#2.4).

## Admin API Architecture

Kong's Admin API is a [Lapis](http://leafo.net/lapis/) application defined in `kong/api/init.lua`. It serves as the primary programmatic interface for managing all Kong Gateway entities. The API provides RESTful endpoints that support standard HTTP methods and multiple content types, including JSON, multipart form-data, and URL-encoded forms [kong/api/api_helpers.lua:28-38]().

```mermaid
graph TB
    subgraph "Admin API Core [kong/api/init.lua]"
        [LapisApp] --> [EndpointsLoader]
        [EndpointsLoader] --> [CoreRoutes]
        [EndpointsLoader] --> [DAORoutes]
        [EndpointsLoader] --> [PluginRoutes]
    end
    
    subgraph "Request Processing [kong/api/endpoints.lua]"
        [Request] --> [ArgumentsParser]
        [ArgumentsParser] --> [SchemaValidation]
        [SchemaValidation] --> [DAO_Operation]
    end
    
    subgraph "Data Access [kong/db/dao/]"
        [DAO_Operation] --> [ServicesDAO]
        [DAO_Operation] --> [RoutesDAO]
        [DAO_Operation] --> [PluginsDAO]
    end

    [CoreRoutes] --> [kong/api/routes/kong.lua]
    [CoreRoutes] --> [kong/api/routes/health.lua]
    [DAORoutes] --> [kong/api/endpoints.lua]
```

**Sources:** [kong/api/init.lua:16-43](), [kong/api/endpoints.lua:204-242](), [kong/api/api_helpers.lua:28-38]()

## Core Administrative Endpoints

The Admin API provides standardized CRUD operations across all Kong entities. The `kong/api/endpoints.lua` file contains the logic for auto-generating these routes based on the entity schemas [kong/api/init.lua:91-95]().

| Endpoint Pattern | HTTP Methods | Purpose | Implementation |
|-----------------|--------------|---------|----------------|
| `/` | GET | Node information and config | [kong/api/routes/kong.lua:73-149]() |
| `/endpoints` | GET | List all available Admin API paths | [kong/api/routes/kong.lua:150-184]() |
| `/{entity}` | GET, POST | List and create entities | [kong/api/endpoints.lua:227-231]() |
| `/{entity}/{id}` | GET, PATCH, DELETE | Individual entity operations | [kong/api/endpoints.lua:244-253]() |
| `/schemas/{name}` | GET | Retrieve entity schema definition | [kong/api/routes/kong.lua:185-197]() |

```mermaid
graph LR
    subgraph "Entity Route Generation"
        [DAO_Schema] --> [Endpoints.new]
        [Endpoints.new] --> [Lapis_Routes]
    end
    
    subgraph "Standard Handlers [kong/api/endpoints.lua]"
        [Lapis_Routes] -- "GET" --> [page_handler]
        [Lapis_Routes] -- "POST" --> [insert_handler]
        [Lapis_Routes] -- "PATCH" --> [update_handler]
        [Lapis_Routes] -- "DELETE" --> [delete_handler]
    end
```

**Sources:** [kong/api/init.lua:91-104](), [kong/api/endpoints.lua:227-253](), [kong/api/routes/kong.lua:73-184]()

## Kong Manager Integration

Kong Manager is the official web-based GUI. It interacts with the Admin API to provide a visual interface for managing the cluster. The Admin API facilitates this by providing CORS headers via `api_helpers.cors_filter` [kong/api/init.lua:22]() and exposing schemas so the UI can dynamically generate forms [kong/api/routes/kong.lua:185-197]().

**Sources:** [kong/api/init.lua:19-23](), [kong/api/routes/kong.lua:185-197]()

## Configuration Management Flow

The Admin API supports both traditional database-backed configuration and declarative configuration (DB-less mode). In DB-less mode, the `/config` endpoint is used to reload the entire state of the gateway [kong/api/init.lua:33-36]().

```mermaid
graph TB
    subgraph "Input Processing"
        [HTTP_Payload] --> [normalize_nested_params]
        [normalize_nested_params] --> [Arguments_decode]
    end
    
    subgraph "Validation [kong/db/schema/]"
        [Arguments_decode] --> [Schema_validate]
        [Schema_validate] --> [Auto_fields_process]
    end
    
    subgraph "Persistence"
        [Auto_fields_process] --> [DAO_insert_update]
    end
```

**Sources:** [kong/api/api_helpers.lua:90-150](), [kong/api/endpoints.lua:215-225](), [kong/api/routes/kong.lua:33-46]()

## Request and Response Handling

The Admin API implements comprehensive content type support and error handling. It uses a custom error mapping to translate internal DAO errors into HTTP status codes [kong/api/endpoints.lua:25-40]().

### Content Type Support
The API handles multiple formats through `kong/api/arguments.lua`:
- `application/json`
- `application/x-www-form-urlencoded`
- `multipart/form-data` [kong/api/api_helpers.lua:43-45]()

### Error Mapping
| Internal Error Code | HTTP Status |
|---------------------|-------------|
| `SCHEMA_VIOLATION` | 400 Bad Request |
| `UNIQUE_VIOLATION` | 409 Conflict |
| `NOT_FOUND` | 404 Not Found |
| `DATABASE_ERROR` | 500 Internal Server Error |

**Sources:** [kong/api/endpoints.lua:25-40](), [kong/api/api_helpers.lua:43-45]()

## Status and Monitoring Endpoints

Kong provides specialized endpoints for system monitoring and health checking, typically loaded via `kong.api.routes.health` [kong/api/init.lua:33-36]().

- `/status`: Returns basic information about the node's internal state (connections, database status) [spec/02-integration/04-admin_api/02-kong_routes_spec.lua:194-210]().
- `/status/ready`: Used for load balancer health checks.
- `/`: Returns version, node ID, and configuration [kong/api/routes/kong.lua:130-147]().

**Sources:** [kong/api/init.lua:33-36](), [kong/api/routes/kong.lua:130-147](), [spec/02-integration/04-admin_api/02-kong_routes_spec.lua:194-210]()

## CLI Administration

The `kong` CLI tool (located at `bin/kong`) provides an alternative interface for administrative tasks such as starting, stopping, and running migrations [bin/kong:19-35]().

```mermaid
graph LR
    [bin/kong] --> [kong/cmd/init.lua]
    [kong/cmd/init.lua] --> [CommandModules]
    
    subgraph "CommandModules [kong/cmd/]"
        [start]
        [stop]
        [migrations]
        [config]
    end
```

**Sources:** [bin/kong:19-35](), [bin/kong:135-141]()

---

# Page: Admin API Endpoints

# Admin API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/busted](bin/busted)
- [bin/kong](bin/kong)
- [changelog/unreleased/kong/fix-duplicate-content-type.yml](changelog/unreleased/kong/fix-duplicate-content-type.yml)
- [kong/api/api_helpers.lua](kong/api/api_helpers.lua)
- [kong/api/arguments.lua](kong/api/arguments.lua)
- [kong/api/arguments_decoder.lua](kong/api/arguments_decoder.lua)
- [kong/api/endpoints.lua](kong/api/endpoints.lua)
- [kong/api/init.lua](kong/api/init.lua)
- [kong/api/routes/certificates.lua](kong/api/routes/certificates.lua)
- [kong/api/routes/consumers.lua](kong/api/routes/consumers.lua)
- [kong/api/routes/health.lua](kong/api/routes/health.lua)
- [kong/api/routes/kong.lua](kong/api/routes/kong.lua)
- [kong/api/routes/plugins.lua](kong/api/routes/plugins.lua)
- [kong/api/routes/upstreams.lua](kong/api/routes/upstreams.lua)
- [kong/db/dao/certificates.lua](kong/db/dao/certificates.lua)
- [kong/db/dao/snis.lua](kong/db/dao/snis.lua)
- [kong/db/dao/targets.lua](kong/db/dao/targets.lua)
- [kong/db/schema/entities/certificates.lua](kong/db/schema/entities/certificates.lua)
- [kong/db/schema/entities/consumers.lua](kong/db/schema/entities/consumers.lua)
- [kong/db/schema/entities/plugins.lua](kong/db/schema/entities/plugins.lua)
- [kong/db/schema/entities/snis.lua](kong/db/schema/entities/snis.lua)
- [kong/db/schema/entities/targets.lua](kong/db/schema/entities/targets.lua)
- [kong/db/schema/entities/upstreams.lua](kong/db/schema/entities/upstreams.lua)
- [kong/globalpatches.lua](kong/globalpatches.lua)
- [kong/pdk/nginx.lua](kong/pdk/nginx.lua)
- [kong/status/init.lua](kong/status/init.lua)
- [spec/01-unit/01-db/01-schema/08-targets_spec.lua](spec/01-unit/01-db/01-schema/08-targets_spec.lua)
- [spec/01-unit/01-db/01-schema/09-upstreams_spec.lua](spec/01-unit/01-db/01-schema/09-upstreams_spec.lua)
- [spec/01-unit/01-db/03-arguments_spec.lua](spec/01-unit/01-db/03-arguments_spec.lua)
- [spec/01-unit/01-db/07-dao/02-tags_spec.lua](spec/01-unit/01-db/07-dao/02-tags_spec.lua)
- [spec/02-integration/04-admin_api/02-kong_routes_spec.lua](spec/02-integration/04-admin_api/02-kong_routes_spec.lua)
- [spec/02-integration/04-admin_api/03-consumers_routes_spec.lua](spec/02-integration/04-admin_api/03-consumers_routes_spec.lua)
- [spec/02-integration/04-admin_api/04-plugins_routes_spec.lua](spec/02-integration/04-admin_api/04-plugins_routes_spec.lua)
- [spec/02-integration/04-admin_api/06-certificates_routes_spec.lua](spec/02-integration/04-admin_api/06-certificates_routes_spec.lua)
- [spec/02-integration/04-admin_api/07-upstreams_routes_spec.lua](spec/02-integration/04-admin_api/07-upstreams_routes_spec.lua)
- [spec/02-integration/04-admin_api/08-targets_routes_spec.lua](spec/02-integration/04-admin_api/08-targets_routes_spec.lua)
- [spec/02-integration/04-admin_api/21-truncated_arguments_spec.lua](spec/02-integration/04-admin_api/21-truncated_arguments_spec.lua)
- [spec/02-integration/08-status_api/01-core_routes_spec.lua](spec/02-integration/08-status_api/01-core_routes_spec.lua)
- [spec/02-integration/08-status_api/02-targets_routes_spec.lua](spec/02-integration/08-status_api/02-targets_routes_spec.lua)
- [spec/fixtures/prometheus/metrics.conf](spec/fixtures/prometheus/metrics.conf)
- [t/01-pdk/10-nginx/00-phase_checks.t](t/01-pdk/10-nginx/00-phase_checks.t)

</details>



## Purpose and Scope

The Admin API Endpoints system provides RESTful HTTP endpoints for managing Kong Gateway's configuration entities including services, routes, upstreams, targets, plugins, and other core resources. This system serves as Kong's primary management interface, enabling CRUD (Create, Read, Update, Delete) operations on all configuration objects through standardized HTTP endpoints. The Admin API is hosted by the internal Nginx server and is typically accessed on port `8001`.

For information about the web-based management interface, see [Kong Manager UI](#3.2). For details about Kong's data persistence layer, see [Database Layer](#4).

## Architecture Overview

The Admin API is built on a layered architecture that separates HTTP endpoint handling, business logic, and data persistence. It utilizes the [Lapis](http://leafo.net/lapis/) web framework to route requests to specific handlers.

```mermaid
graph TB
    subgraph "HTTP Layer (kong/api/init.lua)"
        AdminClient["Admin Client"] --> AdminServer["Lapis Application<br/>(app)"]
        AdminServer --> Helpers["api_helpers.lua<br/>CORS & Filters"]
    end
    
    subgraph "Routing Layer (kong/api/routes/)"
        AdminServer --> RouteHandlers["Route Handlers"]
        RouteHandlers --> KongRoutes["kong.lua (Base Info)"]
        RouteHandlers --> UpstreamRoutes["upstreams.lua"]
        RouteHandlers --> PluginRoutes["plugins.lua"]
    end
    
    subgraph "Business Logic Layer (kong/api/endpoints.lua)"
        RouteHandlers --> Endpoints["endpoints.lua<br/>Common CRUD Operations"]
        Endpoints --> EntityValidation["Schema Validation<br/>(kong/db/schema)"]
        Endpoints --> ArgParsing["arguments.lua<br/>Type Inference"]
    end
    
    subgraph "Data Access Layer (kong/db/dao/)"
        Endpoints --> DAOLayer["DAO Layer"]
        DAOLayer --> TargetsDAO["targets.lua"]
        DAOLayer --> UpstreamsDAO["upstreams.lua"]
    end
    
    subgraph "Storage Layer"
        DAOLayer --> Database["Database<br/>(PostgreSQL)"]
        DAOLayer --> DeclarativeConfig["Declarative Config<br/>(LMDB)"]
    end
```

**Sources:** [kong/api/init.lua:16-36](), [kong/api/endpoints.lua:204-260](), [kong/api/routes/upstreams.lua:1-124]()

## Core Endpoint Categories

The Admin API organizes endpoints into logical resource groups. While many are auto-generated from database schemas, several core entities have custom logic.

| Resource Type | Base Path | Key Operations | Implementation |
|---------------|-----------|----------------|----------------|
| Base Info | `/` | Node status, config, PIDs | [kong/api/routes/kong.lua:73-149]() |
| Endpoints | `/endpoints` | List all registered paths | [kong/api/routes/kong.lua:150-184]() |
| Upstreams | `/upstreams` | CRUD, health monitoring | [kong/api/routes/upstreams.lua:124-261]() |
| Targets | `/upstreams/:u/targets` | CRUD, health control | [kong/db/dao/targets.lua:40-145]() |
| Plugins | `/plugins` | CRUD, reports integration | [kong/api/routes/plugins.lua:113-174]() |
| Schemas | `/schemas/:name` | Entity schema inspection | [kong/api/routes/kong.lua:185-197]() |

### System Information Endpoint (`/`)
The root endpoint provides a comprehensive overview of the node's state, including the `node_id` retrieved via `knode.get_id()`, Nginx worker PIDs, and the current configuration (with sensitive values removed via `configuration.remove_sensitive()`).

**Sources:** [kong/api/routes/kong.lua:114-147](), [spec/02-integration/04-admin_api/02-kong_routes_spec.lua:74-102]()

## Request Processing Pipeline

Admin API requests follow a standardized processing pipeline that ensures consistent validation and response formatting. The `endpoints.lua` module acts as a generic controller for DAO operations.

```mermaid
sequenceDiagram
    participant Client
    participant App as "Lapis App (init.lua)"
    participant Endpoints as "endpoints.lua"
    participant DAO as "DAO Layer"
    participant DB as "Database"

    Client->>App: HTTP POST /upstreams
    App->>Endpoints: post_collection_endpoint()
    Endpoints->>Endpoints: extract_options(args, schema)
    Note over Endpoints: Handles Workspace ID & Tags
    Endpoints->>DAO: dao:insert(args, opts)
    DAO->>DAO: schema:validate()
    DAO->>DB: INSERT INTO...
    DB-->>DAO: Success
    DAO-->>Endpoints: Entity Object
    Endpoints-->>App: kong.response.exit(201, data)
    App-->>Client: HTTP 201 Created
```

**Sources:** [kong/api/endpoints.lua:140-188](), [kong/api/endpoints.lua:223-226](), [kong/api/init.lua:91-95]()

## Health Management Integration

The Admin API provides direct integration with Kong's load balancer to monitor and control upstream target health.

### Health Status Endpoints
- `GET /upstreams/:upstreams/health`: Returns health status for all targets. If `balancer_health=1` is passed, it returns the raw balancer state.
- `PUT /upstreams/:upstreams/targets/:targets/healthy`: Manually marks a target as healthy in the load balancer.
- `PUT /upstreams/:upstreams/targets/:targets/unhealthy`: Manually marks a target as unhealthy.

The logic for manual health overrides is implemented in `set_target_health`, which calls `db.targets:post_health`.

**Sources:** [kong/api/routes/upstreams.lua:13-53](), [kong/api/routes/upstreams.lua:125-170](), [kong/db/dao/targets.lua:242-247]()

### Health Status Response Format
The response includes the `node_id` and an array of targets with their statuses (e.g., `HEALTHY`, `UNHEALTHY`, `DNS_ERROR`).

**Sources:** [kong/api/routes/upstreams.lua:163-169](), [kong/db/dao/targets.lua:235-250]()

## Target Management Operations

Targets represent the backend instances for an Upstream. Unlike other entities, targets are often managed via sub-routes of Upstreams.

### Target Normalization
When a target is inserted or upserted, the `_TARGETS:insert` method calls `format_target`, which uses `tools_ip.normalize_ip` to ensure the target follows the `host:port` format. If no port is provided, it defaults to `8000`.

**Sources:** [kong/db/dao/targets.lua:31-37](), [kong/db/dao/targets.lua:40-51]()

### Target Versioning (Cleanup)
In the DAO, `upsert` logic ensures backward compatibility. If an entity with the same target string exists, Kong compares `created_at` timestamps to determine if the existing record should be replaced.

**Sources:** [kong/db/dao/targets.lua:69-85]()

## Plugin Configuration Handling

The Plugins Admin API (`/plugins`) includes specialized logic for validating and patching configurations.

1. **Read-Before-Write**: In `patch_plugin`, if the plugin `name` is missing from the request body, the API performs a `select_entity` to retrieve the name from the database to ensure proper schema validation of the `config` field.
2. **Form-Encoding Support**: The API uses `arguments.decode` to handle complex nested configuration tables submitted via `application/x-www-form-urlencoded`.
3. **Reports**: Successful plugin operations trigger a background timer (`reports_timer`) to send anonymous usage telemetry (if enabled).

**Sources:** [kong/api/routes/plugins.lua:18-63](), [kong/api/routes/plugins.lua:77-110]()

## Error Handling and Response Codes

Kong maps internal DAO error codes to HTTP status codes using the `ERRORS_HTTP_CODES` table in `endpoints.lua`.

| DAO Error Code | HTTP Status | Description |
|----------------|-------------|-------------|
| `INVALID_PRIMARY_KEY` | 400 | Malformed UUID or ID |
| `SCHEMA_VIOLATION` | 400 | Validation failed against entity schema |
| `UNIQUE_VIOLATION` | 409 | Entity with same unique key exists |
| `NOT_FOUND` | 404 | Resource does not exist |
| `DATABASE_ERROR` | 500 | Connection or query failure |

**Sources:** [kong/api/endpoints.lua:25-40](), [kong/api/endpoints.lua:117-137]()

## Content Type Support

The Admin API supports multiple input formats. The `api_helpers.normalize_nested_params` function is used to transform dotted keys (e.g., `config.timeout=5000`) into nested Lua tables.

- `application/json`: Parsed natively.
- `application/x-www-form-urlencoded`: Decoded and normalized for nested fields.
- `multipart/form-data`: Supported for file-based configuration (e.g., certificates).

**Sources:** [kong/api/api_helpers.lua:90-150](), [spec/02-integration/04-admin_api/08-targets_routes_spec.lua:6-14]()

---

# Page: Kong Manager UI

# Kong Manager UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/busted](bin/busted)
- [bin/kong](bin/kong)
- [changelog/unreleased/kong/fix-duplicate-content-type.yml](changelog/unreleased/kong/fix-duplicate-content-type.yml)
- [kong/api/api_helpers.lua](kong/api/api_helpers.lua)
- [kong/api/arguments.lua](kong/api/arguments.lua)
- [kong/api/arguments_decoder.lua](kong/api/arguments_decoder.lua)
- [kong/api/endpoints.lua](kong/api/endpoints.lua)
- [kong/api/init.lua](kong/api/init.lua)
- [kong/api/routes/health.lua](kong/api/routes/health.lua)
- [kong/api/routes/kong.lua](kong/api/routes/kong.lua)
- [kong/globalpatches.lua](kong/globalpatches.lua)
- [kong/pdk/nginx.lua](kong/pdk/nginx.lua)
- [kong/status/init.lua](kong/status/init.lua)
- [spec/01-unit/01-db/03-arguments_spec.lua](spec/01-unit/01-db/03-arguments_spec.lua)
- [spec/02-integration/04-admin_api/02-kong_routes_spec.lua](spec/02-integration/04-admin_api/02-kong_routes_spec.lua)
- [spec/02-integration/04-admin_api/21-truncated_arguments_spec.lua](spec/02-integration/04-admin_api/21-truncated_arguments_spec.lua)
- [spec/02-integration/08-status_api/01-core_routes_spec.lua](spec/02-integration/08-status_api/01-core_routes_spec.lua)
- [spec/02-integration/08-status_api/02-targets_routes_spec.lua](spec/02-integration/08-status_api/02-targets_routes_spec.lua)
- [spec/fixtures/prometheus/metrics.conf](spec/fixtures/prometheus/metrics.conf)
- [t/01-pdk/10-nginx/00-phase_checks.t](t/01-pdk/10-nginx/00-phase_checks.t)

</details>



## Purpose and Scope

Kong Manager UI is Kong Gateway's web-based administrative interface that provides a graphical user interface for configuring and monitoring Kong entities. It serves as a frontend to the Admin API, offering intuitive forms, dashboards, and navigation for managing services, routes, plugins, consumers, and other Kong configuration entities.

The UI acts as a consumer of the Lapis-based Admin API defined in `kong/api/init.lua` [kong/api/init.lua:16-130](). It provides a visual layer over the RESTful endpoints like `/services`, `/routes`, and `/plugins` [kong/api/endpoints.lua:313-400]().

## Architecture Overview

Kong Manager UI operates as a web application that communicates with Kong's Admin API. The Admin API serves as the bridge between the UI and the underlying data storage (PostgreSQL or DB-less LMDB).

```mermaid
graph TB
    subgraph "Kong Manager UI Layer"
        Browser["Web Browser"]
        KongManagerUI["Kong Manager UI<br/>Static Assets"]
    end

    subgraph "Admin API (Lapis Application)"
        AdminAPI["kong.api.init"]
        Router["Lapis Router"]
        Endpoints["kong.api.endpoints"]
    end
    
    subgraph "Data Access Layer"
        DAO["kong.db.dao"]
        PostgreSQL[("PostgreSQL")]
        LMDB[("LMDB (DB-less)")]
    end
    
    Browser --> KongManagerUI
    KongManagerUI --> AdminAPI
    AdminAPI --> Router
    Router --> Endpoints
    Endpoints --> DAO
    DAO --> PostgreSQL
    DAO --> LMDB
```

**Kong Manager UI Data Flow**

Sources: [kong/api/init.lua:16-130](), [kong/api/endpoints.lua:1-40](), [kong/api/routes/kong.lua:73-149]()

## Admin API Integration

Kong Manager UI relies on specific core routes to discover the gateway's capabilities and schema definitions.

### Entity Discovery and Schema Validation
The UI uses the `/schemas` endpoints to dynamically generate forms. By fetching the schema for an entity (e.g., `/schemas/services`), the UI knows which fields are required, their types, and validation rules [kong/api/routes/kong.lua:185-197]().

Key discovery endpoints:
- `GET /`: Returns node information, including enabled plugins and gateway edition (Community vs. Enterprise) [kong/api/routes/kong.lua:73-148]().
- `GET /endpoints`: Lists all registered Admin API paths, allowing the UI to map available features [kong/api/routes/kong.lua:150-184]().
- `POST /schemas/:db_entity_name/validate`: Allows the UI to perform dry-run validations of entity configurations before submission [kong/api/routes/kong.lua:208-215]().

### Argument Handling and Normalization
When the UI submits forms, Kong's backend employs `kong.api.arguments` to parse and normalize the data. This supports complex structures like nested tables and arrays often found in plugin configurations [kong/api/arguments.lua:154-223]().

```mermaid
graph LR
    subgraph "Input Processing"
        RawInput["Form Data / JSON"]
        Decoder["kong.api.arguments_decoder"]
        Normalizer["api_helpers.normalize_nested_params"]
    end

    subgraph "Schema Logic"
        InferValue["arguments.infer_value"]
        SchemaValidate["Schema:validate()"]
    end

    RawInput --> Decoder
    Decoder --> Normalizer
    Normalizer --> InferValue
    InferValue --> SchemaValidate
```

Sources: [kong/api/arguments.lua:154-223](), [kong/api/api_helpers.lua:90-150](), [kong/api/routes/kong.lua:33-46]()

## Core Components and Features

### Entity Management Interface
The UI facilitates the management of core Kong objects. These are backed by DAOs (Data Access Objects) that generate the corresponding Admin API routes [kong/api/init.lua:91-95]().

| Entity | Backend DAO | API Route |
|--------|-------------|-----------|
| Services | `kong.db.services` | `/services` |
| Routes | `kong.db.routes` | `/routes` |
| Plugins | `kong.db.plugins` | `/plugins` |
| Upstreams | `kong.db.upstreams` | `/upstreams` |
| Targets | `kong.db.targets` | `/upstreams/:id/targets` |

### Plugin Management
Kong Manager dynamically renders plugin configuration forms. It differentiates between:
- **Available Plugins**: Plugins installed on the server [kong/api/routes/kong.lua:119-126]().
- **Enabled Plugins**: Plugins currently active in the cluster [kong/api/routes/kong.lua:81-93]().

The UI utilizes `api_helpers.schema_to_jsonable` to convert Lua-based schemas into a JSON format that the frontend can interpret to build dynamic forms [kong/api/api_helpers.lua:155-232]().

## Status and Monitoring

Kong Manager provides a dashboard for node health and status. This is powered by the Status API (separate from the Admin API) [kong/status/init.lua:12-75]().

### Status Endpoints
- `/status`: Provides server metrics (connections, requests) and database reachability [kong/api/routes/health.lua:60-100]().
- `/status/ready`: Indicates if the node is ready to accept traffic [kong/status/ready.lua:1-15]().

```mermaid
sequenceDiagram
    participant UI as Kong Manager UI
    participant SAPI as Status API
    participant Core as Kong Core (ngx.shared.kong)

    UI->>SAPI: GET /status
    SAPI->>Core: Get worker PIDs & Metrics
    Core-->>SAPI: connections_active, total_requests
    SAPI-->>UI: JSON Status Report
```

Sources: [kong/api/routes/kong.lua:95-112](), [kong/status/init.lua:28-31](), [spec/02-integration/08-status_api/01-core_routes_spec.lua:23-50]()

## Implementation Details

### Request Handling
The backend uses Lapis as the web framework. All Admin API requests go through a set of filters:
1. `cors_filter`: Handles Cross-Origin Resource Sharing, essential for the UI to run on a different domain/port than the API [kong/api/init.lua:22]().
2. `before_filter`: Pre-processes requests, such as setting up workspace contexts [kong/api/init.lua:23]().

### Error Handling
Errors encountered during UI operations are translated into standard HTTP status codes via `ERRORS_HTTP_CODES` mapping [kong/api/endpoints.lua:25-40](). This ensures the UI can provide meaningful feedback (e.g., 409 for Unique Violation, 400 for Schema Violation) [kong/api/endpoints.lua:117-137]().

Sources: [kong/api/init.lua:16-25](), [kong/api/endpoints.lua:25-40](), [kong/api/api_helpers.lua:28-38]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/fix-error-flattening-json.yml](changelog/unreleased/kong/fix-error-flattening-json.yml)
- [changelog/unreleased/kong/fix-nil-reference-schema-checker.yml](changelog/unreleased/kong/fix-nil-reference-schema-checker.yml)
- [kong/cmd/health.lua](kong/cmd/health.lua)
- [kong/cmd/init.lua](kong/cmd/init.lua)
- [kong/cmd/migrations.lua](kong/cmd/migrations.lua)
- [kong/cmd/quit.lua](kong/cmd/quit.lua)
- [kong/cmd/reload.lua](kong/cmd/reload.lua)
- [kong/cmd/restart.lua](kong/cmd/restart.lua)
- [kong/cmd/start.lua](kong/cmd/start.lua)
- [kong/cmd/stop.lua](kong/cmd/stop.lua)
- [kong/cmd/utils/migrations.lua](kong/cmd/utils/migrations.lua)
- [kong/cmd/utils/nginx_signals.lua](kong/cmd/utils/nginx_signals.lua)
- [kong/db/dao/init.lua](kong/db/dao/init.lua)
- [kong/db/errors.lua](kong/db/errors.lua)
- [kong/db/init.lua](kong/db/init.lua)
- [kong/db/schema/init.lua](kong/db/schema/init.lua)
- [kong/db/schema/metaschema.lua](kong/db/schema/metaschema.lua)
- [kong/db/strategies/connector.lua](kong/db/strategies/connector.lua)
- [kong/db/strategies/postgres/connector.lua](kong/db/strategies/postgres/connector.lua)
- [kong/db/strategies/postgres/init.lua](kong/db/strategies/postgres/init.lua)
- [kong/tools/cjson.lua](kong/tools/cjson.lua)
- [spec/01-unit/01-db/01-schema/01-schema_spec.lua](spec/01-unit/01-db/01-schema/01-schema_spec.lua)
- [spec/01-unit/01-db/01-schema/02-metaschema_spec.lua](spec/01-unit/01-db/01-schema/02-metaschema_spec.lua)
- [spec/01-unit/01-db/01-schema/11-declarative_config/05-error-flattening_spec.lua](spec/01-unit/01-db/01-schema/11-declarative_config/05-error-flattening_spec.lua)
- [spec/01-unit/01-db/02-db-errors_spec.lua](spec/01-unit/01-db/02-db-errors_spec.lua)
- [spec/01-unit/01-db/04-dao_spec.lua](spec/01-unit/01-db/04-dao_spec.lua)
- [spec/02-integration/02-cmd/02-start_stop_spec.lua](spec/02-integration/02-cmd/02-start_stop_spec.lua)
- [spec/02-integration/02-cmd/10-migrations_spec.lua](spec/02-integration/02-cmd/10-migrations_spec.lua)
- [spec/02-integration/03-db/01-db_spec.lua](spec/02-integration/03-db/01-db_spec.lua)
- [spec/02-integration/03-db/11-postgres-ro_spec.lua](spec/02-integration/03-db/11-postgres-ro_spec.lua)

</details>



This document covers Kong's data persistence layer, including schema management, database abstraction, and data access patterns. The Database Layer provides a unified interface for managing Kong's configuration entities across different storage backends, with support for both traditional database deployments and database-less declarative configurations.

For information about database-less (declarative) configuration specifically, see [Declarative Configuration (DB-less Mode)](#4.3). For details about schema migration procedures, see [Migrations System](#4.4).

## Architecture Overview

Kong's Database Layer implements a multi-tier architecture that abstracts database operations behind a consistent API while supporting multiple storage strategies.

Title: Database Layer Architecture
```mermaid
graph TB
    subgraph "Application Layer"
        AdminAPI["Admin API"]
        CoreLogic["Kong Core Logic"]
    end
    
    subgraph "Database Layer"
        DBInterface["DB Interface<br/>(kong.db)"]
        DAOLayer["DAO Layer<br/>(kong.db.dao)"]
        SchemaSystem["Schema System<br/>(kong.db.schema)"]
        ErrorHandling["Error Handling<br/>(kong.db.errors)"]
    end
    
    subgraph "Strategy Layer"
        PostgresStrategy["PostgreSQL Strategy<br/>(kong.db.strategies.postgres)"]
        OffStrategy["Declarative Strategy<br/>(database=off)"]
    end
    
    subgraph "Connector Layer"
        PostgresConnector["PostgreSQL Connector<br/>(postgres/connector.lua)"]
        LMDB["LMDB Cache<br/>(declarative mode)"]
    end
    
    subgraph "Storage Layer"
        PostgresDB[("PostgreSQL Database")]
        ConfigFiles["YAML/JSON Config Files"]
    end
    
    AdminAPI --> DBInterface
    CoreLogic --> DBInterface
    DBInterface --> DAOLayer
    DBInterface --> SchemaSystem
    DAOLayer --> PostgresStrategy
    DAOLayer --> OffStrategy
    PostgresStrategy --> PostgresConnector
    OffStrategy --> LMDB
    PostgresConnector --> PostgresDB
    LMDB --> ConfigFiles
    
    SchemaSystem --> ErrorHandling
    DAOLayer --> ErrorHandling
```

Sources: [kong/db/init.lua:30-124](), [kong/db/dao/init.lua:33-47](), [kong/db/init.lua:96-124]()

## Core Components

### DB Interface

The `DB` class (defined in `kong/db/init.lua`) is the central hub. It initializes the schema definitions for core entities, loads the appropriate database strategy, and instantiates the Data Access Objects (DAOs).

Title: DB Class and Lifecycle Entities
```mermaid
graph LR
    subgraph "DB Class Structure"
        DB["DB<br/>(kong.db.init)"]
        Strategies["strategies"]
        Connector["connector"]
        DAOs["daos"]
        Errors["errors"]
    end
    
    subgraph "Key Methods"
        InitConnector["init_connector()"]
        InitWorker["init_worker()"]
        Connect["connect()"]
        Reset["reset()"]
        Truncate["truncate()"]
    end
    
    DB --> Strategies
    DB --> Connector
    DB --> DAOs
    DB --> Errors
    
    DB --> InitConnector
    DB --> InitWorker
    DB --> Connect
    DB --> Reset
    DB --> Truncate
```

**Key Responsibilities:**
- **DAO Initialization**: Iterates through `CORE_ENTITIES` to load schemas and create DAO instances [kong/db/init.lua:58-86]().
- **Connection Lifecycle**: Manages `connect()`, `setkeepalive()`, and `close()` by delegating to the strategy connector [kong/db/init.lua:179-206]().
- **Version Compatibility**: Checks if the database version meets the minimum requirements defined in `constants` [kong/db/init.lua:251-271]().
- **Worker Initialization**: Sets up background tasks (like TTL cleanup) in `init_worker()` [kong/db/init.lua:165-176]().

Sources: [kong/db/init.lua:30-124](), [kong/db/init.lua:137-162](), [kong/db/init.lua:209-241]()

### Schema System

The schema system handles the definition and validation of Kong entities. It uses a `metaschema` to validate the entity definitions themselves before they are used to validate data.

**Core Schema Types:**

| Type | Description | Example Usage |
|------|-------------|---------------|
| `string` | Text fields with validation | Route names, hostnames |
| `number`/`integer` | Numeric values with range checks | Timeouts, port numbers |
| `array`/`set` | Collections of elements | Tags, allowed methods |
| `map` | Key-value dictionaries | Headers, configuration |
| `record` | Nested object structures | Plugin configurations |
| `foreign` | References to other entities | Service references in routes |

**Validation Rules:**
The `Schema` class provides a suite of validators including `between`, `eq`, `match`, `one_of`, and `len_min` [kong/db/schema/init.lua:64-117](). It also supports `entity_checks` for cross-field validation like `at_least_one_of` or `mutually_exclusive` [kong/db/schema/metaschema.lua:164-172]().

Sources: [kong/db/schema/init.lua:144-156](), [kong/db/schema/metaschema.lua:47-69](), [kong/db/schema/metaschema.lua:177-213]()

### DAO Layer

The `DAO` (Data Access Object) provides the interface for CRUD operations. It wraps the database strategy and ensures all data passing through it is validated against the entity's `Schema`.

**DAO Features:**
- **Validation**: Automatically validates entities during `insert` and `update` operations [kong/db/dao/init.lua:79-136]().
- **Pagination**: Supports paginated results via `page()` and `each()` iterators [kong/db/dao/init.lua:148-170]().
- **Workspaces**: Handles workspace-scoping for entities [kong/db/dao/init.lua:176-189]().
- **TTL**: Manages Time-To-Live for entities that support it [kong/db/dao/init.lua:196-205]().

Sources: [kong/db/dao/init.lua:34-47](), [kong/db/dao/init.lua:148-170](), [kong/db/dao/init.lua:172-205]()

## Database Strategies

Kong supports different storage backends (strategies). The strategy implementation is responsible for translating DAO commands into database-specific queries (e.g., SQL for PostgreSQL).

### PostgreSQL Strategy

The PostgreSQL strategy uses the `pgmoon` library for communication. It handles SQL generation, connection pooling, and specific Postgres data types like arrays and JSONB.

Title: PostgreSQL Strategy Components
```mermaid
graph TB
    subgraph "PostgreSQL Implementation"
        PgStrategy["PostgreSQL Strategy<br/>(kong/db/strategies/postgres/init.lua)"]
        PgConnector["PostgreSQL Connector<br/>(kong/db/strategies/postgres/connector.lua)"]
    end

    subgraph "Core Logic"
        Compile["compile()<br/>(Query Interpolation)"]
        Expand["expand()<br/>(Row to Entity)"]
        Collapse["collapse()<br/>(Entity to Row)"]
        Escape["escape_literal()"]
    end

    PgStrategy --> Compile
    PgStrategy --> Expand
    PgStrategy --> Collapse
    PgConnector --> PgStrategy
    PgStrategy --> Escape
```

**PostgreSQL Connector Features:**
- **Connection Logic**: Handles `luasocket` vs `nginx` socket types based on the execution phase [kong/db/strategies/postgres/connector.lua:190-211]().
- **Schema Management**: Manages search paths and schema resets [kong/db/strategies/postgres/connector.lua:150-184]().
- **TTL Cleanup**: Implements the logic to find and clean up expired rows [kong/db/strategies/postgres/connector.lua:83-147]().

Sources: [kong/db/strategies/postgres/init.lua:54-63](), [kong/db/strategies/postgres/init.lua:165-226](), [kong/db/strategies/postgres/connector.lua:190-234]()

## Command Line Integration

The database layer is heavily utilized by the Kong CLI for lifecycle management and migrations.

- **`kong start`**: Initializes the database connector and checks migration state before starting Nginx [kong/cmd/start.lua:67-82]().
- **`kong migrations`**: Provides commands like `bootstrap`, `up`, `finish`, and `reset` to manage the database schema [kong/cmd/migrations.lua:177-214]().

Sources: [kong/cmd/start.lua:67-82](), [kong/cmd/migrations.lua:11-52](), [kong/cmd/migrations.lua:177-214]()

---

# Page: Schema System and Data Modeling

# Schema System and Data Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/fix-error-flattening-json.yml](changelog/unreleased/kong/fix-error-flattening-json.yml)
- [changelog/unreleased/kong/fix-nil-reference-schema-checker.yml](changelog/unreleased/kong/fix-nil-reference-schema-checker.yml)
- [kong/db/dao/init.lua](kong/db/dao/init.lua)
- [kong/db/dao/plugins.lua](kong/db/dao/plugins.lua)
- [kong/db/errors.lua](kong/db/errors.lua)
- [kong/db/migrations/core/014_230_to_270.lua](kong/db/migrations/core/014_230_to_270.lua)
- [kong/db/schema/entities/routes.lua](kong/db/schema/entities/routes.lua)
- [kong/db/schema/entities/routes_subschemas.lua](kong/db/schema/entities/routes_subschemas.lua)
- [kong/db/schema/entities/services.lua](kong/db/schema/entities/services.lua)
- [kong/db/schema/init.lua](kong/db/schema/init.lua)
- [kong/db/schema/metaschema.lua](kong/db/schema/metaschema.lua)
- [kong/db/schema/plugin_loader.lua](kong/db/schema/plugin_loader.lua)
- [kong/db/schema/typedefs.lua](kong/db/schema/typedefs.lua)
- [kong/db/strategies/postgres/init.lua](kong/db/strategies/postgres/init.lua)
- [kong/tools/cjson.lua](kong/tools/cjson.lua)
- [spec/01-unit/01-db/01-schema/01-schema_spec.lua](spec/01-unit/01-db/01-schema/01-schema_spec.lua)
- [spec/01-unit/01-db/01-schema/02-metaschema_spec.lua](spec/01-unit/01-db/01-schema/02-metaschema_spec.lua)
- [spec/01-unit/01-db/01-schema/03-typedefs_spec.lua](spec/01-unit/01-db/01-schema/03-typedefs_spec.lua)
- [spec/01-unit/01-db/01-schema/05-services_spec.lua](spec/01-unit/01-db/01-schema/05-services_spec.lua)
- [spec/01-unit/01-db/01-schema/06-routes_spec.lua](spec/01-unit/01-db/01-schema/06-routes_spec.lua)
- [spec/01-unit/01-db/01-schema/11-declarative_config/05-error-flattening_spec.lua](spec/01-unit/01-db/01-schema/11-declarative_config/05-error-flattening_spec.lua)
- [spec/01-unit/01-db/02-db-errors_spec.lua](spec/01-unit/01-db/02-db-errors_spec.lua)
- [spec/01-unit/01-db/04-dao_spec.lua](spec/01-unit/01-db/04-dao_spec.lua)
- [spec/01-unit/01-db/07-dao/01-plugins_spec.lua](spec/01-unit/01-db/07-dao/01-plugins_spec.lua)
- [spec/02-integration/03-db/02-db_core_entities_spec.lua](spec/02-integration/03-db/02-db_core_entities_spec.lua)
- [spec/02-integration/03-db/03-plugins_spec.lua](spec/02-integration/03-db/03-plugins_spec.lua)
- [spec/02-integration/04-admin_api/09-routes_routes_spec.lua](spec/02-integration/04-admin_api/09-routes_routes_spec.lua)
- [spec/02-integration/04-admin_api/10-services_routes_spec.lua](spec/02-integration/04-admin_api/10-services_routes_spec.lua)
- [spec/02-integration/10-external-plugins/03-wasm_spec.lua](spec/02-integration/10-external-plugins/03-wasm_spec.lua)
- [spec/fixtures/custom_plugins/kong/plugins/invalid-schema/handler.lua](spec/fixtures/custom_plugins/kong/plugins/invalid-schema/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/invalid-schema/schema.lua](spec/fixtures/custom_plugins/kong/plugins/invalid-schema/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rewriter/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rewriter/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rewriter/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rewriter/schema.lua)

</details>



This page describes Kong's schema system, which provides the foundation for defining, validating, and transforming data models throughout the codebase. For information about database access patterns, see [Database Strategies and Connectors](4.2).

## Overview

Kong's schema system allows developers to:

1.  Define data structures for entities like Routes, Services, Plugins, etc.
2.  Specify validation rules for fields and cross-field constraints.
3.  Transform data during processing (e.g., generating UUIDs or timestamps).
4.  Support different storage strategies through a unified interface.

The system is built on several key components that work together to provide a robust data modeling framework.

### Code Entity Mapping
The following diagram bridges the natural language concepts of data modeling to the specific Lua classes and modules used in the Kong codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Entity Definition"]
        B["Data Validation"]
        C["Database Operations"]
    end

    subgraph "Code Entity Space"
        A --> D["kong.db.schema.entity"]
        A --> E["kong.db.schema.typedefs"]
        B --> F["kong.db.schema.init (Schema class)"]
        B --> G["kong.db.schema.metaschema"]
        C --> H["kong.db.dao.init (DAO class)"]
        C --> I["kong.db.strategies.postgres.init"]
    end

    D -- "instantiates" --> F
    F -- "validated by" --> G
    H -- "uses" --> F
    H -- "delegates to" --> I
```
Sources:
- `kong/db/schema/init.lua` [1-57]()
- `kong/db/dao/init.lua` [33-35]()
- `kong/db/schema/metaschema.lua` [1-4]()

## Core Components

### Schema Class
The `Schema` class (defined in `kong/db/schema/init.lua`) provides the foundational structure for data modeling. It manages field types, validators, and entity-level checks.

Key responsibilities include:
*   **Validation**: Running `Schema:validate(entity)` to ensure all fields meet their constraints [kong/db/schema/init.lua:88-90]().
*   **Auto-fields**: Processing `Schema:process_auto_fields(entity, context)` to inject values like `id` or `created_at` [kong/db/schema/init.lua:73-77]().
*   **Subschemas**: Handling specialized versions of an entity based on a `subschema_key` [kong/db/schema/init.lua:127-132]().

### Metaschema
The metaschema is a schema for validating other schemas. It ensures that schema definitions (like the one for `services`) conform to the expected structure. It defines valid field attributes such as `type`, `required`, `default`, and `unique` [kong/db/schema/metaschema.lua:177-195]().

### DAO (Data Access Object)
The `DAO` class (defined in `kong/db/dao/init.lua`) acts as the intermediary between the high-level Schema and the low-level Database Strategy.

```mermaid
sequenceDiagram
    participant Client
    participant DAO as "kong.db.dao.init"
    participant Schema as "kong.db.schema.init"
    participant Strategy as "kong.db.strategies.postgres"
    
    Client->>DAO: insert(entity)
    DAO->>DAO: validate_options_value(options)
    DAO->>Schema: process_auto_fields(entity, "insert")
    Note over Schema: Generates UUIDs/Timestamps
    DAO->>Schema: validate(entity)
    Schema-->>DAO: ok, err_t
    DAO->>Strategy: insert(entity)
    Strategy-->>DAO: result, err
    DAO-->>Client: result, err
```
Sources:
- `kong/db/dao/init.lua` [172-205](), [83-89]()
- `kong/db/schema/init.lua` [56-57]()
- `kong/db/strategies/postgres/init.lua` [229-232]()

## Schema Definition Structure

A schema is defined as a Lua table containing metadata and a `fields` list.

### Valid Types
Kong supports a strict set of types for fields, verified during schema initialization:
*   `string`, `number`, `boolean`, `integer`
*   `array`, `set` (unique elements)
*   `map`, `record` (nested structures)
*   `foreign` (references to other entities)
*   `json` (supports dynamic JSON schema validation)

Sources:
- `kong/db/schema/init.lua` [144-156]()

### Field Validators
Fields include specific validation rules. Common validators include:
*   `between`: Range check for numbers [kong/db/schema/init.lua:81]().
*   `len_min` / `len_max`: Length constraints for strings or arrays [kong/db/schema/init.lua:83-84]().
*   `one_of`: Enum-like restriction [kong/db/schema/init.lua:92]().
*   `match`: Regex pattern matching [kong/db/schema/init.lua:85]().

### Entity Checks
Entity checks provide cross-field validation logic.
*   `at_least_one_of`: Ensures at least one field in a set is non-empty [kong/db/schema/init.lua:110]().
*   `conditional`: Validates a field based on the value of another field [kong/db/schema/init.lua:109]().
*   `mutually_exclusive_sets`: Prevents fields from different groups being set simultaneously [kong/db/schema/init.lua:116]().

## Implementation Examples

### Service Entity
The `services` schema demonstrates the use of `typedefs` and `entity_checks`.

```lua
-- From kong/db/schema/entities/services.lua
return {
  name = "services",
  primary_key = { "id" },
  workspaceable = true,
  fields = {
    { id                 = typedefs.uuid, },
    { protocol           = typedefs.protocol { required = true, default = "http" } },
    { host               = typedefs.host { required = true } },
    { port               = typedefs.port { required = true, default = 80 }, },
    -- ...
  },
  entity_checks = {
    { conditional = { if_field = "protocol",
                      if_match = { one_of = { "tcp", "tls", "udp", "grpc", "grpcs" }},
                      then_field = "path",
                      then_match = { eq = null }}},
  },
}
```
Sources:
- `kong/db/schema/entities/services.lua` [21-56]()

### Route Entity and Flavor-based Validation
The `routes` entity changes its validation logic based on the `router_flavor` (e.g., `traditional` vs `expressions`). If `expressions` flavor is used, it invokes the ATC router validator [kong/db/schema/entities/routes.lua:102-108]().

```lua
-- From kong/db/schema/entities/routes.lua
if kong_router_flavor == "traditional_compatible" or kong_router_flavor == "expressions" then
  local router = require("resty.router.router")
  -- ... logic to validate expression syntax ...
  validate_route = function(entity)
     local schema = get_schema(entity.protocols)
     local exp = amending_expression(entity)
     return router.validate(schema, exp)
  end
end
```
Sources:
- `kong/db/schema/entities/routes.lua` [45-108]()

## Data Transformation and Storage

### Postgres Strategy
The Postgres strategy (`kong/db/strategies/postgres/init.lua`) is responsible for converting Lua types into SQL literals.
*   **Collapsing**: Nested Lua tables (records) are "collapsed" into flat database columns [kong/db/strategies/postgres/init.lua:108-118]().
*   **Escaping**: Types like `array` or `json` are encoded into Postgres-specific formats (e.g., `JSONB[]` or `UUID[]`) [kong/db/strategies/postgres/init.lua:207-218]().

### Error Handling
Database errors are caught and mapped back to schema violations using `kong/db/errors.lua`. For example, a Postgres "unique constraint violation" is converted into a `UNIQUE_VIOLATION` error code (5) for the Admin API to return a 409 Conflict [kong/db/errors.lua:43](), [kong/db/strategies/postgres/init.lua:233-236]().

Sources:
- `kong/db/strategies/postgres/init.lua` [108-118](), [207-218](), [233-236]()
- `kong/db/errors.lua` [38-60]()
- `kong/db/schema/typedefs.lua` [247-266]()

---

# Page: Database Strategies and Connectors

# Database Strategies and Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/cluster_events/init.lua](kong/cluster_events/init.lua)
- [kong/cluster_events/strategies/off.lua](kong/cluster_events/strategies/off.lua)
- [kong/cluster_events/strategies/postgres.lua](kong/cluster_events/strategies/postgres.lua)
- [kong/cmd/health.lua](kong/cmd/health.lua)
- [kong/cmd/init.lua](kong/cmd/init.lua)
- [kong/cmd/migrations.lua](kong/cmd/migrations.lua)
- [kong/cmd/quit.lua](kong/cmd/quit.lua)
- [kong/cmd/reload.lua](kong/cmd/reload.lua)
- [kong/cmd/restart.lua](kong/cmd/restart.lua)
- [kong/cmd/start.lua](kong/cmd/start.lua)
- [kong/cmd/stop.lua](kong/cmd/stop.lua)
- [kong/cmd/utils/migrations.lua](kong/cmd/utils/migrations.lua)
- [kong/cmd/utils/nginx_signals.lua](kong/cmd/utils/nginx_signals.lua)
- [kong/concurrency.lua](kong/concurrency.lua)
- [kong/db/dao/tags.lua](kong/db/dao/tags.lua)
- [kong/db/declarative/import.lua](kong/db/declarative/import.lua)
- [kong/db/init.lua](kong/db/init.lua)
- [kong/db/strategies/connector.lua](kong/db/strategies/connector.lua)
- [kong/db/strategies/off/init.lua](kong/db/strategies/off/init.lua)
- [kong/db/strategies/off/tags.lua](kong/db/strategies/off/tags.lua)
- [kong/db/strategies/postgres/connector.lua](kong/db/strategies/postgres/connector.lua)
- [spec/01-unit/17-concurrency_spec.lua](spec/01-unit/17-concurrency_spec.lua)
- [spec/02-integration/01-helpers/01-helpers_spec.lua](spec/02-integration/01-helpers/01-helpers_spec.lua)
- [spec/02-integration/02-cmd/02-start_stop_spec.lua](spec/02-integration/02-cmd/02-start_stop_spec.lua)
- [spec/02-integration/02-cmd/10-migrations_spec.lua](spec/02-integration/02-cmd/10-migrations_spec.lua)
- [spec/02-integration/03-db/01-db_spec.lua](spec/02-integration/03-db/01-db_spec.lua)
- [spec/02-integration/03-db/07-tags_spec.lua](spec/02-integration/03-db/07-tags_spec.lua)
- [spec/02-integration/03-db/11-postgres-ro_spec.lua](spec/02-integration/03-db/11-postgres-ro_spec.lua)
- [spec/02-integration/03-db/14-dao_spec.lua](spec/02-integration/03-db/14-dao_spec.lua)
- [spec/02-integration/04-admin_api/14-tags_spec.lua](spec/02-integration/04-admin_api/14-tags_spec.lua)
- [spec/02-integration/06-invalidations/01-cluster_events_spec.lua](spec/02-integration/06-invalidations/01-cluster_events_spec.lua)
- [spec/03-plugins/25-oauth2/04-invalidations_spec.lua](spec/03-plugins/25-oauth2/04-invalidations_spec.lua)
- [spec/helpers/wait.lua](spec/helpers/wait.lua)

</details>



This document covers Kong's database abstraction layer, including the strategy pattern for supporting multiple database backends, connector implementations for database-specific operations, and the integration with Kong's schema validation system. This layer provides a unified interface for database operations across different storage backends.

For information about schema definitions and validation rules, see [Schema System and Data Modeling](#4.1). For database-less operation using YAML/JSON configuration, see [Declarative Configuration (DB-less Mode)](#4.3). For database schema versioning and upgrades, see [Migrations System](#4.4).

## Architecture Overview

Kong's database layer follows a strategy pattern that separates database-agnostic logic from database-specific implementations. The system supports multiple database backends through pluggable strategies and connectors.

```mermaid
graph TB
    subgraph "Database Abstraction Layer"
        DB["DB (kong/db/init.lua)"]
        DAO["DAO (kong/db/dao/init.lua)"]
        Schema["Schema System"]
        Errors["Error Handling"]
    end
    
    subgraph "Strategy Layer"
        StrategyFactory["Strategies.new()"]
        PostgresStrategy["PostgreSQL Strategy"]
        OffStrategy["Off Strategy (DB-less)"]
    end
    
    subgraph "Connector Layer"
        ConnectorBase["Connector Base"]
        PostgresConnector["PostgreSQL Connector<br/>(pgmoon integration)"]
        OffConnector["Off Connector<br/>(LMDB/Memory)"]
    end
    
    subgraph "Database Backends"
        PostgresDB[("PostgreSQL Database")]
        LMDBStore[("LMDB Store")]
    end
    
    DB --> DAO
    DB --> StrategyFactory
    DAO --> PostgresStrategy
    DAO --> OffStrategy
    PostgresStrategy --> PostgresConnector
    OffStrategy --> OffConnector
    PostgresConnector --> PostgresDB
    OffConnector --> LMDBStore
    
    Schema --> DAO
    Errors --> DAO
```

**Database Strategy and Connector Architecture**

The architecture consists of three main layers: the database abstraction layer providing unified interfaces, the strategy layer implementing database-specific logic, and the connector layer handling low-level database operations.

Sources: [kong/db/init.lua:90-95](), [kong/db/init.lua:36-49]()

## Database Strategies

Kong supports multiple database strategies that can be selected via configuration. Each strategy implements the same interface but provides different storage backends.

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `postgres` | PostgreSQL database backend | Production deployments requiring persistence |
| `off` | Database-less mode using declarative config | Stateless deployments, GitOps workflows |

### Strategy Selection and Initialization

The strategy is selected during database initialization based on the `database` configuration parameter. During `DB.new`, Kong loads the core entity schemas, validates them against the metaschema, and then initializes the strategy and connector.

```mermaid
graph LR
    Config["kong_config.database"] --> StrategyFactory["Strategies.new()"]
    StrategyFactory --> PostgresCheck{{"database == 'postgres'"}}
    StrategyFactory --> OffCheck{{"database == 'off'"}}
    
    PostgresCheck -->|Yes| PostgresStrategy["PostgreSQL Strategy"]
    OffCheck -->|Yes| OffStrategy["Off Strategy"]
    
    PostgresStrategy --> PostgresConnector["PostgreSQL Connector"]
    OffStrategy --> OffConnector["Off Connector"]
    
    PostgresConnector --> Schemas["Load Schemas"]
    OffConnector --> Schemas
    
    Schemas --> DAOs["Generate DAOs"]
```

**Strategy Selection and Component Initialization Flow**

Sources: [kong/db/init.lua:36-49](), [kong/db/init.lua:90-95](), [kong/db/init.lua:109-118]()

### PostgreSQL Strategy

The PostgreSQL strategy provides full CRUD operations, transactions, and advanced features like foreign key constraints and migrations.

Key components:
- **Connector**: `PostgresConnector` using the `pgmoon` library [kong/db/strategies/postgres/connector.lua:2-3]().
- **Connection pooling**: Managed via `ngx.semaphore` and `pgmoon`'s keepalive [kong/db/strategies/postgres/connector.lua:4-20]().
- **TTL Support**: Since PostgreSQL doesn't natively support TTL on rows, Kong implements a worker-based cleanup. The connector identifies tables requiring TTL and sorts them by dependency order to avoid foreign key violations during cleanup [kong/db/strategies/postgres/connector.lua:83-147]().

Sources: [kong/db/strategies/postgres/connector.lua:1-41](), [kong/db/init.lua:165-176]()

### Off Strategy (Database-less)

The `off` strategy enables Kong to operate without a traditional database by loading configuration from declarative files.

Key components:
- **LMDB storage**: Uses `resty.lmdb` for high-performance in-memory/disk-persisted key-value storage [kong/db/strategies/off/init.lua:2-3]().
- **Configuration loading**: Configuration is loaded into LMDB using transactions [kong/db/declarative/import.lua:2-3]().
- **Indexing**: Implements manual indexing for primary keys (`I|`), unique fields (`U|`), and foreign keys (`F|`) to facilitate fast lookups [kong/db/declarative/import.lua:248-270]().

Sources: [kong/db/strategies/off/init.lua:1-24](), [kong/db/declarative/import.lua:1-80]()

## Connector Interface

All database connectors implement a common interface. This ensures consistent behavior across different database backends, allowing the `DB` class to proxy calls like `connect`, `close`, and `reset` directly to the connector [kong/db/init.lua:179-216]().

### Core Connector Methods

| Method | Role |
|--------|------|
| `init()` | Prepares the connector (e.g., connection checks) [kong/db/init.lua:144](). |
| `init_worker()` | Runs worker-specific logic, such as TTL cleanup timers [kong/db/init.lua:170](). |
| `connect()` | Establishes a raw connection to the backend [kong/db/init.lua:179-186](). |
| `setkeepalive()` | Returns the connection to the pool [kong/db/init.lua:189-196](). |
| `reset()` | Wipes the database schema/store [kong/db/init.lua:209-216](). |

Sources: [kong/db/init.lua:137-216](), [kong/db/strategies/postgres/connector.lua:190-234]()

## PostgreSQL Connector Implementation

The PostgreSQL connector handles low-level communication with the database.

**Connection Lifecycle**:
1. **Connect**: Uses `pgmoon` to create a new connection. It detects the Nginx phase to decide between `luasocket` (init phases) and `nginx` cosockets [kong/db/strategies/postgres/connector.lua:190-199]().
2. **Setup**: Configures the schema search path and time zone (UTC) upon connection establishment [kong/db/strategies/postgres/connector.lua:222-231]().
3. **Keepalive**: Implements `setkeepalive` to either disconnect (if using luasocket) or return the cosocket to the Nginx pool [kong/db/strategies/postgres/connector.lua:242-261]().

**Schema Management**:
The connector provides a `reset` method that identifies all tables in the current schema and drops them using `CASCADE` to ensure a clean state [kong/db/strategies/postgres/connector.lua:150-184]().

Sources: [kong/db/strategies/postgres/connector.lua:150-261]()

## Off Strategy Implementation (LMDB)

In DB-less mode, the `off` strategy simulates a relational database using LMDB.

**Entity Construction**:
When retrieving data, the strategy unmarshalls the binary data from LMDB and processes "auto fields" (like defaults and workspace IDs) to match the expected DAO output [kong/db/strategies/off/init.lua:67-83]().

**Tag Filtering**:
Since LMDB is a key-value store, complex queries like tag filtering are performed in Lua. The strategy iterates over entity keys and applies `matches_condition` logic to filter results [kong/db/strategies/off/init.lua:159-216]().

Sources: [kong/db/strategies/off/init.lua:67-83](), [kong/db/strategies/off/init.lua:159-216]()

## CLI and Migration Integration

The database layer is heavily utilized by Kong's CLI commands for lifecycle management.

```mermaid
sequenceDiagram
    participant CLI as "kong migrations"
    participant DB as "kong.db.init"
    participant Conn as "Connector"
    
    CLI->>DB: new(conf)
    CLI->>DB: init_connector()
    DB->>Conn: connect()
    CLI->>DB: schema_state()
    
    alt command == 'bootstrap'
        CLI->>DB: schema_bootstrap()
    else command == 'reset'
        CLI->>DB: schema_reset()
        DB->>Conn: reset()
    end
```

**CLI Migration Execution Flow**

Sources: [kong/cmd/migrations.lua:100-103](), [kong/cmd/migrations.lua:177-201](), [kong/cmd/utils/migrations.lua:177-211]()

### Connection Management in CLI
CLI commands like `start` and `migrations` instantiate the DB object and must explicitly call `init_connector` to verify connectivity and version compatibility before proceeding [kong/cmd/start.lua:67-68](), [kong/cmd/migrations.lua:100-101]().

Sources: [kong/cmd/start.lua:67-69](), [kong/cmd/migrations.lua:100-101]()

---

# Page: Declarative Configuration (DB-less Mode)

# Declarative Configuration (DB-less Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/api/routes/config.lua](kong/api/routes/config.lua)
- [kong/cluster_events/init.lua](kong/cluster_events/init.lua)
- [kong/cluster_events/strategies/off.lua](kong/cluster_events/strategies/off.lua)
- [kong/cluster_events/strategies/postgres.lua](kong/cluster_events/strategies/postgres.lua)
- [kong/cmd/config.lua](kong/cmd/config.lua)
- [kong/concurrency.lua](kong/concurrency.lua)
- [kong/db/dao/tags.lua](kong/db/dao/tags.lua)
- [kong/db/declarative/import.lua](kong/db/declarative/import.lua)
- [kong/db/declarative/init.lua](kong/db/declarative/init.lua)
- [kong/db/migrations/core/012_213_to_220.lua](kong/db/migrations/core/012_213_to_220.lua)
- [kong/db/schema/others/declarative_config.lua](kong/db/schema/others/declarative_config.lua)
- [kong/db/strategies/off/init.lua](kong/db/strategies/off/init.lua)
- [kong/db/strategies/off/tags.lua](kong/db/strategies/off/tags.lua)
- [kong/templates/kong_yml.lua](kong/templates/kong_yml.lua)
- [spec/01-unit/01-db/01-schema/11-declarative_config/01-validate_spec.lua](spec/01-unit/01-db/01-schema/11-declarative_config/01-validate_spec.lua)
- [spec/01-unit/01-db/01-schema/11-declarative_config/02-process_auto_fields_spec.lua](spec/01-unit/01-db/01-schema/11-declarative_config/02-process_auto_fields_spec.lua)
- [spec/01-unit/01-db/01-schema/11-declarative_config/03-flatten_spec.lua](spec/01-unit/01-db/01-schema/11-declarative_config/03-flatten_spec.lua)
- [spec/01-unit/17-concurrency_spec.lua](spec/01-unit/17-concurrency_spec.lua)
- [spec/02-integration/01-helpers/01-helpers_spec.lua](spec/02-integration/01-helpers/01-helpers_spec.lua)
- [spec/02-integration/02-cmd/11-config_spec.lua](spec/02-integration/02-cmd/11-config_spec.lua)
- [spec/02-integration/03-db/07-tags_spec.lua](spec/02-integration/03-db/07-tags_spec.lua)
- [spec/02-integration/03-db/08-declarative_spec.lua](spec/02-integration/03-db/08-declarative_spec.lua)
- [spec/02-integration/03-db/14-dao_spec.lua](spec/02-integration/03-db/14-dao_spec.lua)
- [spec/02-integration/04-admin_api/14-tags_spec.lua](spec/02-integration/04-admin_api/14-tags_spec.lua)
- [spec/02-integration/04-admin_api/15-off_spec.lua](spec/02-integration/04-admin_api/15-off_spec.lua)
- [spec/02-integration/06-invalidations/01-cluster_events_spec.lua](spec/02-integration/06-invalidations/01-cluster_events_spec.lua)
- [spec/02-integration/11-dbless/01-respawn_spec.lua](spec/02-integration/11-dbless/01-respawn_spec.lua)
- [spec/02-integration/11-dbless/02-workers_spec.lua](spec/02-integration/11-dbless/02-workers_spec.lua)
- [spec/02-integration/11-dbless/03-config_persistence_spec.lua](spec/02-integration/11-dbless/03-config_persistence_spec.lua)
- [spec/03-plugins/25-oauth2/04-invalidations_spec.lua](spec/03-plugins/25-oauth2/04-invalidations_spec.lua)
- [spec/config.ld](spec/config.ld)
- [spec/helpers/wait.lua](spec/helpers/wait.lua)
- [spec/internal/asserts.lua](spec/internal/asserts.lua)
- [spec/internal/cmd.lua](spec/internal/cmd.lua)
- [spec/internal/conf.lua](spec/internal/conf.lua)
- [spec/internal/constants.lua](spec/internal/constants.lua)
- [spec/internal/dns.lua](spec/internal/dns.lua)
- [spec/internal/grpc.lua](spec/internal/grpc.lua)
- [spec/internal/wait.lua](spec/internal/wait.lua)
- [spec/ldoc.css](spec/ldoc.css)

</details>



Kong Gateway's declarative configuration system enables database-less operation by loading configuration from YAML or JSON files. This mode allows Kong to run without an external database (like PostgreSQL) by storing configuration in an embedded **LMDB** database. Configuration is loaded via the Admin API `/config` endpoint or the `kong config` CLI commands.

## Architecture Overview

The declarative configuration system consists of several key components that work together to parse, validate, and load configuration files into Kong's runtime.

**Declarative Configuration Architecture**

```mermaid
graph TB
    subgraph "InputSources"
        ["YAML Config Files"]
        ["JSON Config Files"]
        ["/config Admin API"]
        ["kong config CLI"]
    end
    
    subgraph "CoreProcessing"
        ["declarative.init"]
        ["declarative_config.load()"]
        ["Schema Validation"]
        ["flatten()"]
    end
    
    subgraph "Storage"
        ["LMDB (resty.lmdb)"]
        ["DECLARATIVE_HASH_KEY"]
    end
    
    subgraph "Runtime"
        ["Kong Router"]
        ["Plugin System"]
        ["Services & Routes"]
    end
    
    InputSources --> ["declarative.init"]
    ["declarative.init"] --> ["declarative_config.load()"]
    ["declarative_config.load()"] --> ["Schema Validation"]
    ["Schema Validation"] --> ["flatten()"]
    
    ["flatten()"] --> ["LMDB (resty.lmdb)"]
    ["flatten()"] --> ["DECLARATIVE_HASH_KEY"]
    
    ["LMDB (resty.lmdb)"] --> Runtime
```

Sources: [kong/db/declarative/init.lua:1-49](), [kong/db/schema/others/declarative_config.lua:1-42](), [kong/api/routes/config.lua:87-192](), [kong/cmd/config.lua:43-141]()

## Configuration File Processing

The declarative configuration system processes files through multiple stages: parsing, validation, flattening, and loading into the cache.

**Configuration Processing Pipeline**

```mermaid
graph LR
    subgraph "ParseStage"
        ["parse_file()"]
        ["parse_string()"]
        ["unserialize()"]
    end
    
    subgraph "ValidationStage"
        ["schema:flatten()"]
        ["on_the_fly_migration()"]
    end
    
    subgraph "LoadingStage"
        ["load_into_cache_with_events()"]
        ["load_into_db()"]
        ["LMDB Storage"]
    end
    
    ["parse_file()"] --> ["parse_string()"]
    ["parse_string()"] --> ["unserialize()"]
    ["unserialize()"] --> ["on_the_fly_migration()"]
    ["on_the_fly_migration()"] --> ["schema:flatten()"]
    
    ["schema:flatten()"] --> ["load_into_cache_with_events()"]
    ["schema:flatten()"] --> ["load_into_db()"]
    ["load_into_cache_with_events()"] --> ["LMDB Storage"]
```

Sources: [kong/db/declarative/init.lua:92-239](), [kong/db/declarative/import.lua:107-157](), [kong/api/routes/config.lua:130-151]()

## Schema System and Entity Definitions

The declarative configuration uses a dynamic schema system that adapts based on enabled plugins and supports nested entity relationships. The `DeclarativeConfig` schema is produced by `declarative_config.load` [kong/db/schema/others/declarative_config.lua:977-1047]().

### Nesting and Flattening
Declarative files allow nesting (e.g., `routes` inside `services`). The `flatten()` function [kong/db/schema/others/declarative_config.lua:851-959]() converts this nested structure into a flat list of entities indexed by UUIDs or primary keys.

**Entity Relationships in Code**
- `nest_foreign_relationships`: Replaces foreign keys with nested records [kong/db/schema/others/declarative_config.lua:195-225]().
- `reference_foreign_by_name`: Allows referencing entities by their `name` field instead of UUID [kong/db/schema/others/declarative_config.lua:228-251]().
- `pk_string`: Generates a stable unique string key for LMDB storage [kong/db/schema/others/declarative_config.lua:49-78]().

Sources: [kong/db/schema/others/declarative_config.lua:49-251](), [kong/db/schema/others/declarative_config.lua:851-959]()

## Admin API Integration

The `/config` endpoint (defined in `kong/api/routes/config.lua`) is the primary interface for DB-less management.

| Method | Endpoint | Purpose | Code Entity |
|--------|----------|---------|---------------|
| GET | `/config` | Export current cached config | `declarative.export_from_db()` [kong/api/routes/config.lua:88-110]() |
| POST | `/config` | Load new declarative config | `hydrate_config_from_request()` [kong/api/routes/config.lua:111-190]() |

### POST /config Logic
1. **Hydration**: Extracts config from request body or params [kong/api/routes/config.lua:42-67]().
2. **Hash Check**: If `check_hash=1` is passed, compares MD5 of new config with `declarative.get_current_hash()` [kong/api/routes/config.lua:121-134]().
3. **Parsing**: Calls `dc:parse_table()` to validate and flatten [kong/api/routes/config.lua:137]().
4. **Loading**: Calls `load_into_cache_with_events()` to update LMDB and notify workers [kong/api/routes/config.lua:151]().

Sources: [kong/api/routes/config.lua:1-193](), [kong/db/declarative/init.lua:147-152]()

## CLI Command Interface

The `kong config` CLI tool (implemented in `kong/cmd/config.lua`) provides utilities for managing declarative files.

| Command | Function | Description |
|---------|----------|-------------|
| `init` | `generate_init()` | Generates a default `kong.yml` [kong/cmd/config.lua:35-40]() |
| `parse` | `dc:parse_file()` | Validates file syntax without loading [kong/cmd/config.lua:133-138]() |
| `db_import` | `declarative.load_into_db()` | Imports a file into a **running database** (Postgres) [kong/cmd/config.lua:111-120]() |
| `db_export` | `declarative.export_from_db()` | Exports DB contents to a file [kong/cmd/config.lua:14-32]() |

Sources: [kong/cmd/config.lua:1-180](), [kong/templates/kong_yml.lua:1-69]()

## Database Abstraction (The "off" Strategy)

When `database = off`, Kong uses a specific DAO strategy located in `kong/db/strategies/off/init.lua`. This strategy simulates database operations using LMDB lookups.

**DB-less Lookup Flow**

```mermaid
graph TB
    subgraph "DAOInterface"
        ["db.services:select()"]
        ["db.routes:each()"]
    end
    
    subgraph "OffStrategy"
        ["select_by_key()"]
        ["page_for_prefix()"]
        ["construct_entity()"]
    end
    
    subgraph "LMDBAccess"
        ["resty.lmdb.get()"]
        ["resty.lmdb.prefix.page()"]
    end
    
    ["db.services:select()"] --> ["select_by_key()"]
    ["db.routes:each()"] --> ["page_for_prefix()"]
    
    ["select_by_key()"] --> ["resty.lmdb.get()"]
    ["page_for_prefix()"] --> ["resty.lmdb.prefix.page()"]
    
    ["resty.lmdb.get()"] --> ["construct_entity()"]
    ["construct_entity()"] --> ["marshaller.unmarshall()"]
```

- **Key Formatting**: LMDB keys are prefixed by type: `I|` for items, `U|` for unique fields, and `F|` for foreign keys [kong/db/declarative/import.lua:248-270]().
- **Unmarshalling**: Data stored in LMDB is unmarshalled using `marshaller.unmarshall` before being returned to the PDK [kong/db/strategies/off/init.lua:67-83]().
- **Tags**: Filtering by tags in DB-less mode is handled by `filter_tag_items` in memory during pagination [kong/db/strategies/off/init.lua:204-235]().

Sources: [kong/db/strategies/off/init.lua:1-156](), [kong/db/declarative/import.lua:248-270](), [kong/db/declarative/marshaller.lua]()

## Error Handling

The system provides detailed error reporting for configuration issues.
- **Pretty Printing**: `pretty_print_error` [kong/db/declarative/init.lua:54-73]() formats nested schema validation errors into human-readable strings.
- **LMDB Limits**: If the configuration exceeds `lmdb_map_size`, the system returns a `413 Payload Too Large` with the message "Configuration does not fit in LMDB database" [kong/api/routes/config.lua:172-178]().
- **Concurrency**: If a load is already in progress, it returns `429 Too Many Requests` with a `Retry-After` header [kong/api/routes/config.lua:154-158]().

Sources: [kong/db/declarative/init.lua:54-73](), [kong/api/routes/config.lua:153-182]()

---

# Page: Migrations System

# Migrations System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/clustering/services/sync/hooks.lua](kong/clustering/services/sync/hooks.lua)
- [kong/clustering/services/sync/rpc.lua](kong/clustering/services/sync/rpc.lua)
- [kong/clustering/services/sync/strategies/postgres.lua](kong/clustering/services/sync/strategies/postgres.lua)
- [kong/db/declarative/export.lua](kong/db/declarative/export.lua)
- [kong/db/migrations/core/000_base.lua](kong/db/migrations/core/000_base.lua)
- [kong/db/migrations/core/005_120_to_130.lua](kong/db/migrations/core/005_120_to_130.lua)
- [kong/db/migrations/core/006_130_to_140.lua](kong/db/migrations/core/006_130_to_140.lua)
- [kong/db/migrations/core/007_140_to_150.lua](kong/db/migrations/core/007_140_to_150.lua)
- [kong/db/migrations/core/008_150_to_200.lua](kong/db/migrations/core/008_150_to_200.lua)
- [kong/db/migrations/core/009_200_to_210.lua](kong/db/migrations/core/009_200_to_210.lua)
- [kong/db/migrations/core/010_210_to_211.lua](kong/db/migrations/core/010_210_to_211.lua)
- [kong/db/migrations/core/016_280_to_300.lua](kong/db/migrations/core/016_280_to_300.lua)
- [kong/db/migrations/core/024_380_to_390.lua](kong/db/migrations/core/024_380_to_390.lua)
- [kong/db/migrations/core/025_390_to_3100.lua](kong/db/migrations/core/025_390_to_3100.lua)
- [kong/db/migrations/core/init.lua](kong/db/migrations/core/init.lua)
- [kong/db/migrations/operations/200_to_210.lua](kong/db/migrations/operations/200_to_210.lua)
- [kong/db/migrations/operations/212_to_213.lua](kong/db/migrations/operations/212_to_213.lua)
- [kong/db/schema/entities/ca_certificates.lua](kong/db/schema/entities/ca_certificates.lua)
- [kong/db/schema/entities/vaults.lua](kong/db/schema/entities/vaults.lua)
- [kong/plugins/acl/migrations/002_130_to_140.lua](kong/plugins/acl/migrations/002_130_to_140.lua)
- [kong/plugins/acl/migrations/003_200_to_210.lua](kong/plugins/acl/migrations/003_200_to_210.lua)
- [kong/plugins/acl/migrations/004_212_to_213.lua](kong/plugins/acl/migrations/004_212_to_213.lua)
- [kong/plugins/bot-detection/migrations/001_200_to_210.lua](kong/plugins/bot-detection/migrations/001_200_to_210.lua)
- [kong/plugins/ip-restriction/migrations/001_200_to_210.lua](kong/plugins/ip-restriction/migrations/001_200_to_210.lua)
- [kong/plugins/oauth2/migrations/004_200_to_210.lua](kong/plugins/oauth2/migrations/004_200_to_210.lua)
- [kong/plugins/oauth2/migrations/005_210_to_211.lua](kong/plugins/oauth2/migrations/005_210_to_211.lua)
- [scripts/upgrade-tests/docker-compose.yml](scripts/upgrade-tests/docker-compose.yml)
- [scripts/upgrade-tests/luarocks-system-lua](scripts/upgrade-tests/luarocks-system-lua)
- [scripts/upgrade-tests/source-versions](scripts/upgrade-tests/source-versions)
- [scripts/upgrade-tests/test-upgrade-path.sh](scripts/upgrade-tests/test-upgrade-path.sh)
- [spec/01-unit/19-hybrid/05-validate-versions_spec.lua](spec/01-unit/19-hybrid/05-validate-versions_spec.lua)
- [spec/02-integration/04-admin_api/16-ca_certificates_routes_spec.lua](spec/02-integration/04-admin_api/16-ca_certificates_routes_spec.lua)
- [spec/05-migration/db/migrations/core/016_280_to_300_spec.lua](spec/05-migration/db/migrations/core/016_280_to_300_spec.lua)
- [spec/05-migration/db/migrations/core/024_380_to_390_spec.lua](spec/05-migration/db/migrations/core/024_380_to_390_spec.lua)
- [spec/05-migration/db/migrations/core/025_390_to_3100_spec.lua](spec/05-migration/db/migrations/core/025_390_to_3100_spec.lua)
- [spec/05-migration/plugins/http-log/migrations/001_280_to_300_spec.lua](spec/05-migration/plugins/http-log/migrations/001_280_to_300_spec.lua)
- [spec/05-migration/plugins/post-function/migrations/001_280_to_300_spec.lua](spec/05-migration/plugins/post-function/migrations/001_280_to_300_spec.lua)
- [spec/05-migration/plugins/pre-function/migrations/001_280_to_300_spec.lua](spec/05-migration/plugins/pre-function/migrations/001_280_to_300_spec.lua)
- [spec/fixtures/custom_plugins/kong/plugins/with-migrations/migrations/001_14_to_15.lua](spec/fixtures/custom_plugins/kong/plugins/with-migrations/migrations/001_14_to_15.lua)

</details>



The Migrations System manages database schema versioning, migration execution, and upgrade procedures for Kong Gateway. It provides a comprehensive framework for evolving database schemas across different Kong versions while maintaining data consistency and supporting multi-node deployments.

For information about database layer abstractions and connectors, see [Database Strategies and Connectors](#4.2). For declarative configuration management without databases, see [Declarative Configuration (DB-less Mode)](#4.3).

## Migration Lifecycle and Phases

Kong's migration system operates through distinct phases that allow for safe, coordinated database schema evolution across cluster nodes.

### Migration Phase Flow

```mermaid
flowchart TD
    Bootstrap["bootstrap"] --> NewInstall["New Installation"]
    NewInstall --> RunUp["Run Up Migrations"]
    RunUp --> RunTeardown["Run Teardown Migrations"]
    RunTeardown --> Executed["Migration Executed"]
    
    ExistingDB["Existing Database"] --> CheckState["Check Migration State"]
    CheckState --> HasNew{{"Has New Migrations?"}}
    HasNew -->|Yes| Up["migrations up"]
    HasNew -->|No| UpToDate["Up to Date"]
    
    Up --> RunUpOnly["Run Up Phase Only"]
    RunUpOnly --> Pending["Migration Pending"]
    Pending --> Finish["migrations finish"]
    Finish --> RunTeardownOnly["Run Teardown Phase"]
    RunTeardownOnly --> Executed
    
    Reset["migrations reset"] --> DropSchema["Drop All Tables"]
    DropSchema --> Bootstrap
```

Sources: `[kong/db/migrations/core/init.lua:1-26]()`, `[scripts/upgrade-tests/test-upgrade-path.sh:173-194]()`

### Migration States

| State | Description | Database Record |
|-------|-------------|-----------------|
| **New** | Migration not yet executed | Not in `schema_meta` |
| **Executed** | Migration completed both phases | In `executed` array |
| **Pending** | Migration completed up phase only | In `pending` array |
| **Missing** | Migration exists in code but not in database | Gap in migration sequence |

Sources: `[scripts/upgrade-tests/test-upgrade-path.sh:124-126]()`, `[kong/db/migrations/core/init.lua:1-26]()`

## Migration Commands

Kong provides several CLI commands for managing database migrations, each serving specific lifecycle phases.

### Command Architecture

```mermaid
flowchart TD
    CLI["kong migrations COMMAND"] --> Bootstrap["bootstrap"]
    CLI --> Up["up"]
    CLI --> Finish["finish"]
    CLI --> Reset["reset"]
    CLI --> Status["status"]
    
    Bootstrap --> SchemaBootstrap["schema_bootstrap()"]
    Bootstrap --> RunMigrations["run_migrations(up+teardown)"]
    
    Up --> ClusterMutex1["cluster_mutex(MIGRATIONS_MUTEX_KEY)"]
    Up --> RunUpOnly["run_migrations(up_only)"]
    
    Finish --> ClusterMutex2["cluster_mutex(MIGRATIONS_MUTEX_KEY)"]
    Finish --> RunTeardownOnly["run_migrations(teardown_only)"]
    
    Reset --> ClusterMutex3["cluster_mutex(MIGRATIONS_MUTEX_KEY)"]
    Reset --> SchemaReset["schema_reset()"]
    
    Status --> JSONOutput["JSON Output"]
```

Sources: `[scripts/upgrade-tests/test-upgrade-path.sh:122-124]()`, `[scripts/upgrade-tests/test-upgrade-path.sh:175-194]()`

### Command Implementations

#### Bootstrap
Initializes a fresh database with all required schemas and runs all migrations to completion.

```bash
# Executed via CLI
kong migrations bootstrap
```

Sources: `[scripts/upgrade-tests/test-upgrade-path.sh:176-176]()`

#### Up
Executes the "up" phase of new migrations, leaving teardown steps pending for later execution. This allows for a "dual-running" state where old nodes can still function while new nodes are deployed.

```bash
# Executed via CLI
kong migrations up --force
```

Sources: `[scripts/upgrade-tests/test-upgrade-path.sh:185-185]()`

#### Finish
Completes pending migrations by executing their teardown phases. This typically involves dropping old columns or tables that are no longer needed.

```bash
# Executed via CLI
kong migrations finish
```

Sources: `[scripts/upgrade-tests/test-upgrade-path.sh:191-191]()`

## Database Schema Versioning

Kong tracks migration state using metadata and maintains a strict sequence of core migrations.

### Core Migration Sequence

Core migrations are defined in an ordered list to ensure sequential execution.

```lua
-- kong/db/migrations/core/init.lua
return {
  "000_base",
  "003_100_to_110",
  -- ...
  "016_280_to_300",
  "025_390_to_3100",
}
```

Sources: `[kong/db/migrations/core/init.lua:1-26]()`

### Migration Module Structure

Each migration file exports strategy-specific operations. A common pattern is separating low-level SQL operations from high-level migration logic.

```mermaid
classDiagram
    class MigrationModule {
        +table postgres
    }
    class PostgresOps {
        +string up
        +function up_f
        +function teardown
    }
    MigrationModule --> PostgresOps
```

Sources: `[kong/db/migrations/core/016_280_to_300.lua:61-168]()`, `[kong/db/migrations/core/009_200_to_210.lua:126-195]()`

## Implementation Examples

### SQL-based Migration (Up Phase)
Most migrations use raw SQL for schema modifications like creating tables or adding columns.

```sql
-- Example from 000_base.lua
CREATE TABLE IF NOT EXISTS "services" (
  "id"               UUID                       PRIMARY KEY,
  "name"             TEXT                       UNIQUE,
  -- ...
);
```

Sources: `[kong/db/migrations/core/000_base.lua:46-59]()`

### Logic-based Migration (Teardown Phase)
The `teardown` phase often uses Lua logic to transform data using a database connector.

```lua
-- Example from 005_120_to_130.lua
teardown = function(connector)
  for upstream, err in connector:iterate("SELECT id, algorithm, hash_on FROM upstreams") do
    -- logic to determine algorithm
    local update_query = string.format([[ UPDATE "upstreams" SET "algorithm" = '%s' WHERE "id" = '%s'; ]], algorithm, upstream.id)
    connector:query(update_query)
  end
end
```

Sources: `[kong/db/migrations/core/005_120_to_130.lua:60-91]()`

### Version-Specific Operations
Complex migrations, such as the transition to Workspaces (2.0 to 2.1), use helper modules to encapsulate complex SQL generation.

| File | Role |
|------|------|
| `kong/db/migrations/core/009_200_to_210.lua` | Main migration entry point |
| `kong/db/migrations/operations/200_to_210.lua` | Reusable SQL templates for workspace migration |

Sources: `[kong/db/migrations/core/009_200_to_210.lua:1-120]()`, `[kong/db/migrations/operations/200_to_210.lua:1-152]()`

## Upgrade Testing

Kong uses specialized scripts to verify that migrations correctly transition data from older versions to the current version without downtime.

### Upgrade Path Verification

```mermaid
sequenceDiagram
    participant Test as "Upgrade Test Script"
    participant Old as "Old Kong Container"
    participant DB as "Postgres DB"
    participant New as "New Kong Version"

    Test->>Old: kong migrations bootstrap
    Test->>Old: Run 'setup' phase tests
    Test->>New: kong migrations up
    Test->>Old: Run 'old_after_up' tests
    Test->>New: Run 'new_after_up' tests
    Test->>New: kong migrations finish
    Test->>New: Run 'new_after_finish' tests
```

Sources: `[scripts/upgrade-tests/test-upgrade-path.sh:173-194]()`

## Entity Schema Integration

While migrations handle the physical database schema, the [Schema System and Data Modeling](#4.1) handles logical validation. Some entities, like `ca_certificates`, include transformations that calculate values (e.g., `cert_digest`) during writes, which must be mirrored in migrations during data backfills.

Sources: `[kong/db/schema/entities/ca_certificates.lua:25-36]()`, `[kong/db/migrations/core/009_200_to_210.lua:9-46]()`

---

# Page: Routing and Load Balancing

# Routing and Load Balancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/fix-consistent-hashing-for-hyphenated-pascal-case-headers.yml](changelog/unreleased/kong/fix-consistent-hashing-for-hyphenated-pascal-case-headers.yml)
- [changelog/unreleased/kong/fix-target-deletion.yml](changelog/unreleased/kong/fix-target-deletion.yml)
- [kong/router/atc.lua](kong/router/atc.lua)
- [kong/router/compat.lua](kong/router/compat.lua)
- [kong/router/expressions.lua](kong/router/expressions.lua)
- [kong/router/fields.lua](kong/router/fields.lua)
- [kong/router/init.lua](kong/router/init.lua)
- [kong/router/traditional.lua](kong/router/traditional.lua)
- [kong/router/transform.lua](kong/router/transform.lua)
- [kong/router/utils.lua](kong/router/utils.lua)
- [kong/runloop/balancer/balancers.lua](kong/runloop/balancer/balancers.lua)
- [kong/runloop/balancer/init.lua](kong/runloop/balancer/init.lua)
- [kong/runloop/balancer/targets.lua](kong/runloop/balancer/targets.lua)
- [kong/runloop/balancer/upstreams.lua](kong/runloop/balancer/upstreams.lua)
- [spec/01-unit/08-router_spec.lua](spec/01-unit/08-router_spec.lua)
- [spec/02-integration/05-proxy/02-router_spec.lua](spec/02-integration/05-proxy/02-router_spec.lua)
- [spec/02-integration/05-proxy/05-dns_spec.lua](spec/02-integration/05-proxy/05-dns_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua](spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/03-consistent-hashing_spec.lua](spec/02-integration/05-proxy/10-balancer/03-consistent-hashing_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/04-round-robin_spec.lua](spec/02-integration/05-proxy/10-balancer/04-round-robin_spec.lua)
- [spec/02-integration/06-invalidations/04-balancer_cache_correctness_spec.lua](spec/02-integration/06-invalidations/04-balancer_cache_correctness_spec.lua)
- [spec/fixtures/balancer_utils.lua](spec/fixtures/balancer_utils.lua)
- [spec/fixtures/https_server.lua](spec/fixtures/https_server.lua)
- [spec/fixtures/mock_webserver_tpl.lua](spec/fixtures/mock_webserver_tpl.lua)
- [spec/fixtures/router_path_handling_tests.lua](spec/fixtures/router_path_handling_tests.lua)

</details>



This document covers Kong Gateway's request routing engine and traffic distribution mechanisms. The routing system determines which service should handle incoming requests based on various matching criteria, while the load balancing system distributes traffic across multiple upstream targets and monitors their health.

For information about plugin execution during request processing, see [Request Processing Pipeline](#2.3). For upstream configuration and management via Admin API, see [Admin API Endpoints](#3.1).

## Router Architecture Overview

Kong Gateway provides multiple router implementations that can be selected via the `router_flavor` configuration option [spec/01-unit/08-router_spec.lua:7-12](). The routing system matches incoming requests to configured routes and their associated services.

### Router Flavors and Components

```mermaid
graph TB
    Request["Incoming Request"] --> RouterInit["kong.router.init"]
    RouterInit --> FlavorSelect{{"router_flavor config"}}
    
    FlavorSelect -->|"traditional"| TradRouter["kong.router.traditional"]
    FlavorSelect -->|"expressions"| ExprRouter["kong.router.expressions"]  
    FlavorSelect -->|"traditional_compatible"| CompatRouter["kong.router.compat"]
    
    TradRouter --> RouterExec["Router:exec()"]
    ExprRouter --> ATCRouter["kong.router.atc"]
    CompatRouter --> ATCRouter
    
    ATCRouter --> RouterExec
    RouterExec --> MatchResult["Route Match Result"]
    
    MatchResult --> BalancerInit["kong.runloop.balancer.init"]
    BalancerInit --> TargetSelection["Target Selection"]
    TargetSelection --> UpstreamTarget["Upstream Target"]
```

Sources: [kong/router/atc.lua:1-50](), [kong/router/compat.lua:25-27](), [spec/01-unit/08-router_spec.lua:7-23]()

### Route Matching Process

The router evaluates incoming requests against configured routes using various matching criteria. The available fields depend on whether the subsystem is `http` or `stream` [kong/router/fields.lua:20-49]().

| Matching Field | Traditional Router | Expression Router | Description |
|---|---|---|---|
| **Host** | ✅ | ✅ | HTTP Host header matching [kong/router/fields.lua:69-72]() |
| **Path** | ✅ | ✅ | URI path prefix/regex matching [kong/router/fields.lua:64-67]() |
| **Method** | ✅ | ✅ | HTTP method matching [kong/router/fields.lua:55-62]() |
| **Headers** | ✅ | ✅ | Custom header matching [kong/router/fields.lua:274-282]() |
| **Query Parameters** | ❌ | ✅ | Query string parameter matching [kong/router/fields.lua:285-292]() |
| **Source IP** | ❌ | ✅ | Client IP address matching [kong/router/fields.lua:76-83]() |
| **SNI** | ✅ | ✅ | TLS SNI matching [kong/router/fields.lua:109-116]() |

Sources: [kong/router/fields.lua:20-49](), [kong/router/traditional.lua:183-207](), [kong/router/atc.lua:71-75]()

## Router Implementation Details

For deep technical details on matching logic, see [Router Implementation](#5.1).

### Traditional Router

The traditional router (`kong.router.traditional`) uses categorical indexes for different route attributes. It supports legacy matching logic including path prefixing and regex matching [kong/router/traditional.lua:51-54]().

### Expression Router and ATC Integration

The expression router converts routes into expression syntax and uses the ATC (Atc Tree Compiler) engine for matching [kong/router/atc.lua:159-164](). It uses `resty.router.router` as the underlying execution engine [kong/router/atc.lua:53-56]().

```mermaid
graph TB
    RouteEntity["Route Entity"] --> TransformExp["transform.get_expression()"]
    TransformExp --> ATCExp["ATC Expression String"]
    ATCExp --> ATCCompile["ATC Router Compilation"]
    
    ATCCompile --> ATCContext["resty.router.context"]
    ATCCompile --> ATCRouter["resty.router.router"] 
    ATCCompile --> ATCFields["kong.router.fields"]
    
    RequestParams["Request Parameters"] --> FieldFill["fields:fill_atc_context()"]
    FieldFill --> ContextExec["router:execute(context)"]
    ContextExec --> MatchUUID["Matched Route UUID"]
    
    MatchUUID --> ServiceLookup["services_t[uuid]"]
    MatchUUID --> RouteLookup["routes_t[uuid]"]
    ServiceLookup --> MatchResult["Match Result"]
    RouteLookup --> MatchResult
```

Sources: [kong/router/atc.lua:77-88](), [kong/router/atc.lua:197-206](), [kong/router/compat.lua:12-22]()

## Load Balancing System

For details on balancing algorithms and upstream configuration, see [Balancer and Upstream Management](#5.2).

### Upstream and Target Management

Kong's load balancing system manages upstreams (logical service groups) and targets (individual backend servers). Targets are resolved via DNS and maintained in memory [kong/runloop/balancer/targets.lua:128-136]().

```mermaid
graph TB
    Upstream["Upstream Configuration"] --> BalancerCreate["balancers.create_balancer()"]
    
    Targets["Target List"] --> TargetLoad["load_targets_into_memory()"]
    TargetLoad --> DNSResolve["queryDns(target)"]
    DNSResolve --> BalancerRing["Ring Balancer"]
    
    BalancerRing --> HealthChecker["Health Checker"]
    HealthChecker --> TargetHealth["Target Health Status"]
    
    RequestRouting["Route Match"] --> BalancerExec["balancer.execute()"]
    BalancerExec --> HashCalc["get_value_to_hash()"]
    BalancerExec --> TargetSelect["balancer:getPeer()"]
```

Sources: [kong/runloop/balancer/targets.lua:83-105](), [kong/runloop/balancer/init.lua:107-111](), [kong/runloop/balancer/targets.lua:163-218]()

### Hash-Based Load Balancing

Kong supports consistent hashing for session affinity based on various request attributes such as `consumer`, `ip`, `header`, `cookie`, `path`, `query_arg`, and `uri_capture` [kong/runloop/balancer/init.lua:107-193]().

Sources: [kong/runloop/balancer/init.lua:120-174](), [spec/02-integration/05-proxy/10-balancer/03-consistent-hashing_spec.lua:36-60]()

## Health Checking System

Kong monitors upstream target health through both active and passive health checks. For details, see [Health Checking](#5.3).

```mermaid
graph TB
    UpstreamConfig["Upstream Health Config"] --> ActiveHC["Active Health Checks"]
    UpstreamConfig --> PassiveHC["Passive Health Checks"]
    
    ActiveHC --> Probes["HTTP/TCP Probes"]
    PassiveHC --> Monitor["Response Monitoring"]
    
    Probes --> HealthStatus["Target Health Status"]
    Monitor --> HealthStatus
    
    HealthStatus --> BalancerUpdate["balancer:setAddressStatus()"]
```

Sources: [spec/fixtures/balancer_utils.lua:14-46](), [spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua:104-114]()

## Request Processing Flow

The following sequence illustrates the transition from routing to load balancing:

### End-to-End Request Routing and Load Balancing

```mermaid
sequenceDiagram
    participant Client
    participant Router as "Router (atc.lua)"
    participant Matcher as "ATC Engine"
    participant Balancer as "Balancer (init.lua)" 
    participant Target as "Upstream Target"
    
    Client->>Router: Incoming Request
    Router->>Router: get_atc_context()
    Router->>Matcher: router:execute(context)
    
    Matcher->>Router: Route ID + Service ID
    Router->>Balancer: execute(balancer_data)
    
    Balancer->>Balancer: get_value_to_hash()
    Balancer->>Balancer: get_peer(hash)
    Balancer->>Target: Proxy to IP:Port
    Target->>Client: Response
```

Sources: [kong/router/atc.lua:197-206](), [kong/runloop/balancer/init.lua:107-193](), [spec/02-integration/05-proxy/02-router_spec.lua:186-198]()

---

# Page: Router Implementation

# Router Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [build/kong_crate/BUILD.bazel](build/kong_crate/BUILD.bazel)
- [build/kong_crate/crates.bzl](build/kong_crate/crates.bzl)
- [build/kong_crate/deps.bzl](build/kong_crate/deps.bzl)
- [build/openresty/atc_router/BUILD.atc_router.bazel](build/openresty/atc_router/BUILD.atc_router.bazel)
- [changelog/unreleased/kong/bump-atc-router.yml](changelog/unreleased/kong/bump-atc-router.yml)
- [crate_locks/README.md](crate_locks/README.md)
- [crate_locks/atc_router.Cargo.lock](crate_locks/atc_router.Cargo.lock)
- [crate_locks/atc_router.lock](crate_locks/atc_router.lock)
- [kong/router/atc.lua](kong/router/atc.lua)
- [kong/router/compat.lua](kong/router/compat.lua)
- [kong/router/expressions.lua](kong/router/expressions.lua)
- [kong/router/fields.lua](kong/router/fields.lua)
- [kong/router/init.lua](kong/router/init.lua)
- [kong/router/traditional.lua](kong/router/traditional.lua)
- [kong/router/transform.lua](kong/router/transform.lua)
- [kong/router/utils.lua](kong/router/utils.lua)
- [spec/01-unit/08-router_spec.lua](spec/01-unit/08-router_spec.lua)
- [spec/02-integration/05-proxy/02-router_spec.lua](spec/02-integration/05-proxy/02-router_spec.lua)
- [spec/fixtures/router_path_handling_tests.lua](spec/fixtures/router_path_handling_tests.lua)

</details>



## Purpose and Scope

This document covers Kong Gateway's router implementation, which is responsible for matching incoming requests to configured routes and determining the appropriate upstream service for request proxying. The router system supports multiple routing strategies including traditional pattern-based routing and modern expression-based routing.

For information about load balancing and upstream target management, see [Balancer and Upstream Management](5.2). For health checking functionality, see [Health Checking](5.3).

## Router Architecture Overview

Kong's router system supports multiple routing "flavors" that can be selected via the `router_flavor` configuration option. The main router module acts as a facade that delegates to the appropriate implementation based on the configured flavor.

### Router System Architecture

```mermaid
graph TB
    subgraph "Router Interface"
        RouterInit["kong.router"]
        RouterNew["Router.new()"]
    end
    
    subgraph "Router Flavors"
        Traditional["kong.router.traditional"]
        Expressions["kong.router.expressions"] 
        Compat["kong.router.compat"]
    end
    
    subgraph "Core Implementation"
        ATC["kong.router.atc"]
        Fields["kong.router.fields"]
        Transform["kong.router.transform"]
        Utils["kong.router.utils"]
    end
    
    subgraph "External Dependencies"
        RestyRouter["resty.router.router"]
        RestySchema["resty.router.schema"]
        RestyContext["resty.router.context"]
    end
    
    RouterInit --> Traditional
    RouterInit --> Expressions
    RouterInit --> Compat
    
    Expressions --> ATC
    Compat --> ATC
    
    ATC --> RestyRouter
    ATC --> Fields
    
    Traditional --> Utils
    ATC --> Utils
    
    Fields --> Transform
    Transform --> Utils
    
    ATC --> RestySchema
    ATC --> RestyContext
```

Sources: [spec/01-unit/08-router_spec.lua:16-22](), [kong/router/atc.lua:53-56](), [kong/router/expressions.lua:4-5](), [kong/router/compat.lua:4-5]()

## Router Flavors

Kong supports three router flavors, each optimized for different use cases and compatibility requirements.

| Flavor | Implementation | Use Case | ATC Router |
|--------|---------------|----------|------------|
| `traditional` | `kong.router.traditional` | Legacy compatibility, simple routing | No |
| `expressions` | `kong.router.expressions` | Complex routing with expression language | Yes |
| `traditional_compatible` | `kong.router.compat` | Traditional routes on ATC infrastructure | Yes |

### Flavor Selection Logic

```mermaid
graph TD
    Start["Router.new()"] --> CheckFlavor{"router_flavor config"}
    
    CheckFlavor -->|"traditional"| CreateTraditional["Traditional Router"]
    CheckFlavor -->|"expressions"| CreateExpressions["Expressions Router"] 
    CheckFlavor -->|"traditional_compatible"| CreateCompat["Compat Router"]
    
    CreateTraditional --> TraditionalImpl["kong.router.traditional.new()"]
    CreateExpressions --> ATCImpl["kong.router.expressions.new()"]
    CreateCompat --> CompatImpl["kong.router.compat.new()"]
    
    ATCImpl --> ATCNew["kong.router.atc.new()"]
    CompatImpl --> ATCNew
```

Sources: [spec/01-unit/08-router_spec.lua:87-89](), [kong/router/compat.lua:25-27](), [kong/router/expressions.lua:73-75]()

## Route Matching Process

The router matching process involves evaluating incoming request parameters against configured route criteria to find the best matching route.

### Request Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant Router as "kong.router.atc"
    participant Cache as "resty.lrucache"
    participant Matcher as "resty.router.router"
    
    Client->>Router: select(req_method, req_uri, ...)
    Router->>Router: check_select_params()
    
    Router->>Cache: get(cache_key)
    alt Cache Hit
        Cache-->>Router: return match_t
    else Cache Miss
        Router->>Matcher: match(context)
        Matcher-->>Router: return route_id
        Router->>Router: resolve route and service by ID
        Router->>Cache: set(cache_key, match_t)
    end
    
    Router-->>Client: return match_t
```

Sources: [kong/router/atc.lua:443-507](), [kong/router/utils.lua:67-104](), [kong/router/traditional.lua:1193-1265]()

### Route Matching Criteria

The router evaluates multiple criteria when matching routes:

```mermaid
graph LR
    subgraph "HTTP Route Criteria"
        Method["http.method"]
        Host["http.host"] 
        Path["http.path"]
        Headers["http.headers.*"]
        Queries["http.queries.*"]
    end
    
    subgraph "Network Criteria"
        SrcIP["net.src.ip"]
        SrcPort["net.src.port"]
        DstIP["net.dst.ip"] 
        DstPort["net.dst.port"]
        Protocol["net.protocol"]
    end
    
    subgraph "TLS Criteria"
        SNI["tls.sni"]
    end
    
    Request["Incoming Request"] --> Method
    Request --> Host
    Request --> Path
    Request --> Headers
    Request --> SrcIP
    Request --> SNI
```

Sources: [kong/router/fields.lua:20-49](), [kong/router/transform.lua:334-453]()

## ATC Router Implementation

The ATC (Advanced Traffic Control) router is the modern implementation used by both `expressions` and `traditional_compatible` flavors. It leverages the external `atc-router` Rust library (via FFI) for high-performance route matching.

### ATC Router Components

```mermaid
graph TB
    subgraph "ATC Router Structure"
        ATCRouter["ATC Router Instance"]
        ATCContext["resty.router.context"]
        ATCFields["kong.router.fields"]
        ATCMatcher["resty.router.router"]
        ATCRoutes["routes table"]
        ATCServices["services table"]
    end
    
    subgraph "Caching Layer"
        PositiveCache["resty.lrucache (matches)"]
        NegativeCache["resty.lrucache (misses)"]
    end
    
    ATCRouter --> ATCContext
    ATCRouter --> ATCFields  
    ATCRouter --> ATCMatcher
    ATCRouter --> ATCRoutes
    ATCRouter --> ATCServices
    ATCRouter --> PositiveCache
    ATCRouter --> NegativeCache
    
    ATCFields --> FieldAccessors["FIELDS_FUNCS"]
    ATCMatcher --> ExpressionEngine["Rust atc-router"]
```

Sources: [kong/router/atc.lua:197-206](), [kong/router/fields.lua:52-100](), [crate_locks/atc_router.lock:150-169]()

### ATC Route Building Process

```mermaid
sequenceDiagram
    participant Builder as "atc.new_from_scratch"
    participant Transform as "kong.router.transform"
    participant Router as "resty.router.router"
    
    loop For each route
        Builder->>Transform: get_exp_and_priority(route)
        Transform-->>Builder: expression, priority
        Builder->>Router: add_matcher(priority, route_id, expression)
        Router-->>Builder: success
    end
    
    Builder->>Builder: setmetatable with _MT
```

Sources: [kong/router/atc.lua:159-206](), [kong/router/atc.lua:136-156]()

## Traditional Router Implementation

The traditional router provides the original Kong routing implementation with optimized data structures for pattern-based matching.

### Traditional Router Data Structures

```mermaid
graph TB
    subgraph "Matching Rules Bitmask"
        HostBit["HOST (0x40)"]
        HeaderBit["HEADER (0x20)"]
        URIBit["URI (0x10)"]
        MethodBit["METHOD (0x08)"]
        SNIBit["SNI (0x04)"]
        SrcBit["SRC (0x02)"]
        DstBit["DST (0x01)"]
    end
    
    subgraph "Route Categories"
        MATCH_RULES["MATCH_RULES"]
        SORTED_MATCH_RULES["SORTED_MATCH_RULES"]
    end
```

Sources: [kong/router/traditional.lua:183-206](), [kong/router/traditional.lua:209-213]()

## Route Transformation

The transformation system converts route configurations into expressions or internal representations for efficient matching.

### Expression Generation Process

```mermaid
graph LR
    subgraph "Route Fields"
        Hosts["route.hosts"]
        Paths["route.paths"] 
        Methods["route.methods"]
        Headers["route.headers"]
    end
    
    subgraph "Transform Functions"
        GenField["gen_for_field"]
        GenNets["gen_for_nets"]
    end
    
    subgraph "Expression Builder"
        LogicalAND["&&"]
        LogicalOR["||"]
    end
    
    Hosts --> GenField
    Paths --> GenField
    Methods --> GenField
    Headers --> GenField
    
    GenField --> LogicalOR
```

Sources: [kong/router/transform.lua:140-167](), [kong/router/transform.lua:194-260]()

### Priority Calculation

Route priority determines matching order when multiple routes could match a request. In ATC, this is often derived from the `priority` field or calculated based on the complexity of the route criteria.

Sources: [kong/router/transform.lua:8-9](), [kong/router/expressions.lua:8-9]()

## Field System

The field system provides a uniform interface for accessing request attributes across different router implementations.

### Field Type Hierarchy

```mermaid
graph TB
    subgraph "HTTP Fields"
        HTTPMethod["http.method"]
        HTTPHost["http.host"]
        HTTPPath["http.path"]
        HTTPHeaders["http.headers.*"]
    end
    
    subgraph "Network Fields"
        NetProtocol["net.protocol"]
        NetSrcIP["net.src.ip"]
        NetDstIP["net.dst.ip"] 
    end
    
    subgraph "Field Accessors"
        FIELDS_FUNCS["FIELDS_FUNCS"]
        GetMethod["ngx.req.get_method"]
        GetHeaders["ngx.req.get_headers"]
    end
    
    HTTPMethod --> FIELDS_FUNCS
    HTTPHeaders --> FIELDS_FUNCS
    FIELDS_FUNCS --> GetMethod
    FIELDS_FUNCS --> GetHeaders
```

Sources: [kong/router/fields.lua:20-49](), [kong/router/fields.lua:52-100]()

## Caching and Performance

The router implements multiple caching strategies to optimize performance for high-traffic scenarios.

### Performance Optimizations

| Optimization | Implementation | Purpose |
|--------------|----------------|---------|
| LRU Caching | `resty.lrucache` | Cache route matches |
| Memoization | `memo_hp` in transform | Cache host:port splitting |
| Yield Points | `kong.tools.yield` | Prevent blocking during route building |
| Regex Limits | `(*LIMIT_MATCH=10000)` | Prevent regex DoS in traditional router |

Sources: [kong/router/atc.lua:5](), [kong/router/transform.lua:70-100](), [kong/router/atc.lua:10](), [kong/router/traditional.lua:51]()

---

# Page: Balancer and Upstream Management

# Balancer and Upstream Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/fix-consistent-hashing-for-hyphenated-pascal-case-headers.yml](changelog/unreleased/kong/fix-consistent-hashing-for-hyphenated-pascal-case-headers.yml)
- [changelog/unreleased/kong/fix-target-deletion.yml](changelog/unreleased/kong/fix-target-deletion.yml)
- [kong/api/routes/dns.lua](kong/api/routes/dns.lua)
- [kong/api/routes/upstreams.lua](kong/api/routes/upstreams.lua)
- [kong/db/dao/key_sets.lua](kong/db/dao/key_sets.lua)
- [kong/db/dao/keys.lua](kong/db/dao/keys.lua)
- [kong/db/dao/targets.lua](kong/db/dao/targets.lua)
- [kong/db/migrations/core/017_300_to_310.lua](kong/db/migrations/core/017_300_to_310.lua)
- [kong/db/schema/entities/key_sets.lua](kong/db/schema/entities/key_sets.lua)
- [kong/db/schema/entities/keys.lua](kong/db/schema/entities/keys.lua)
- [kong/db/schema/entities/targets.lua](kong/db/schema/entities/targets.lua)
- [kong/db/schema/entities/upstreams.lua](kong/db/schema/entities/upstreams.lua)
- [kong/runloop/balancer/balancers.lua](kong/runloop/balancer/balancers.lua)
- [kong/runloop/balancer/init.lua](kong/runloop/balancer/init.lua)
- [kong/runloop/balancer/targets.lua](kong/runloop/balancer/targets.lua)
- [kong/runloop/balancer/upstreams.lua](kong/runloop/balancer/upstreams.lua)
- [spec/01-unit/01-db/01-schema/08-targets_spec.lua](spec/01-unit/01-db/01-schema/08-targets_spec.lua)
- [spec/01-unit/01-db/01-schema/09-upstreams_spec.lua](spec/01-unit/01-db/01-schema/09-upstreams_spec.lua)
- [spec/01-unit/01-db/07-dao/02-tags_spec.lua](spec/01-unit/01-db/07-dao/02-tags_spec.lua)
- [spec/02-integration/03-db/18-keys_spec.lua](spec/02-integration/03-db/18-keys_spec.lua)
- [spec/02-integration/03-db/19-key-sets_spec.lua](spec/02-integration/03-db/19-key-sets_spec.lua)
- [spec/02-integration/04-admin_api/07-upstreams_routes_spec.lua](spec/02-integration/04-admin_api/07-upstreams_routes_spec.lua)
- [spec/02-integration/04-admin_api/08-targets_routes_spec.lua](spec/02-integration/04-admin_api/08-targets_routes_spec.lua)
- [spec/02-integration/04-admin_api/21-admin-api-keys_spec.lua](spec/02-integration/04-admin_api/21-admin-api-keys_spec.lua)
- [spec/02-integration/05-proxy/05-dns_spec.lua](spec/02-integration/05-proxy/05-dns_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua](spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/02-least-connections_spec.lua](spec/02-integration/05-proxy/10-balancer/02-least-connections_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/03-consistent-hashing_spec.lua](spec/02-integration/05-proxy/10-balancer/03-consistent-hashing_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/04-round-robin_spec.lua](spec/02-integration/05-proxy/10-balancer/04-round-robin_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/07-latency_spec.lua](spec/02-integration/05-proxy/10-balancer/07-latency_spec.lua)
- [spec/02-integration/06-invalidations/04-balancer_cache_correctness_spec.lua](spec/02-integration/06-invalidations/04-balancer_cache_correctness_spec.lua)
- [spec/02-integration/08-status_api/05-dns_client_spec.lua](spec/02-integration/08-status_api/05-dns_client_spec.lua)
- [spec/03-plugins/39-ai-request-transformer/01-transformer_spec.lua](spec/03-plugins/39-ai-request-transformer/01-transformer_spec.lua)
- [spec/fixtures/balancer_utils.lua](spec/fixtures/balancer_utils.lua)
- [spec/fixtures/custom_plugins/kong/plugins/dummy/handler.lua](spec/fixtures/custom_plugins/kong/plugins/dummy/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/dummy/schema.lua](spec/fixtures/custom_plugins/kong/plugins/dummy/schema.lua)
- [spec/fixtures/https_server.lua](spec/fixtures/https_server.lua)
- [spec/fixtures/mock_webserver_tpl.lua](spec/fixtures/mock_webserver_tpl.lua)

</details>



This document covers Kong Gateway's load balancing and upstream management system, which distributes incoming requests across multiple backend services (targets) within upstream groups. For information about routing requests to upstreams, see [Router Implementation](#5.1). For health checking specifics, see [Health Checking](#5.3).

## Architecture Overview

Kong's balancer system consists of several interconnected components that work together to distribute traffic across upstream targets while monitoring their health status.

### Core Balancer Architecture

```mermaid
graph TB
    subgraph "Request Processing"
        ReqFlow["Request Flow"]
        BalancerExec["balancer.execute()"]
        GetPeer["balancer:getPeer()"]
        TargetSelect["Target Selection"]
    end
    
    subgraph "Balancer Engine"
        BalancerInit["balancer/init.lua"]
        Balancers["balancers.lua"]
        Upstreams["upstreams.lua"]
        Targets["targets.lua"]
    end
    
    subgraph "Health Management"
        HealthCheckers["healthcheckers.lua"]
        ActiveHC["Active Health Checks"]
        PassiveHC["Passive Health Checks"]
        HealthStatus["Health Status Updates"]
    end
    
    subgraph "Data Layer"
        TargetsDAO["targets.dao"]
        UpstreamsSchema["upstreams.schema"]
        TargetsSchema["targets.schema"]
    end
    
    subgraph "Admin API"
        UpstreamsAPI["upstreams.routes"]
        TargetsAPI["targets endpoints"]
        HealthAPI["health endpoints"]
    end
    
    ReqFlow --> BalancerExec
    BalancerExec --> GetPeer
    GetPeer --> TargetSelect
    
    BalancerInit --> Balancers
    BalancerInit --> Upstreams
    BalancerInit --> Targets
    BalancerInit --> HealthCheckers
    
    HealthCheckers --> ActiveHC
    HealthCheckers --> PassiveHC
    HealthStatus --> BalancerExec
    
    Targets --> TargetsDAO
    TargetsDAO --> TargetsSchema
    Upstreams --> UpstreamsSchema
    
    UpstreamsAPI --> TargetsDAO
    TargetsAPI --> TargetsDAO
    HealthAPI --> HealthCheckers
```

Sources: [kong/runloop/balancer/init.lua:6-10](), [kong/api/routes/upstreams.lua:124-170](), [kong/runloop/balancer/upstreams.lua:31-40]()

### Request Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant Router
    participant BalancerInit as "balancer/init"
    participant Balancer as "Ring Balancer"
    participant HealthChecker
    participant Target
    
    Client->>Router: HTTP Request
    Router->>BalancerInit: execute(balancer_data)
    BalancerInit->>BalancerInit: get_value_to_hash()
    BalancerInit->>Balancer: getPeer(hash_value)
    Balancer->>HealthChecker: check target health
    HealthChecker-->>Balancer: health status
    Balancer-->>BalancerInit: ip, port, hostname
    BalancerInit->>Target: proxy request
    Target-->>Client: response
```

Sources: [kong/runloop/balancer/init.lua:107-111](), [kong/runloop/balancer/init.lua:178-193]()

## Core Components

### Balancer Engine

The main balancer engine is implemented in `kong/runloop/balancer/init.lua` and provides the primary interface for request load balancing. It utilizes the `ngx.balancer` module to communicate with Nginx's upstream peer selection mechanism.

**Key Functions:**
- `get_value_to_hash(upstream, ctx)`: Calculates the hash key for consistent hashing algorithms based on request attributes like headers, cookies, or IPs [kong/runloop/balancer/init.lua:107-193]().
- `set_cookie(cookie)`: Injects a `Set-Cookie` header into the response when using cookie-based hashing to ensure session persistence [kong/runloop/balancer/init.lua:196-226]().
- `get_query_arg(name)`: A helper that efficiently retrieves and normalizes query arguments for hashing [kong/runloop/balancer/init.lua:62-101]().

### Upstream Management

Upstreams are virtual hostnames that represent a group of targets. They are managed via `kong/runloop/balancer/upstreams.lua`.

**Key Logic:**
- **Caching**: Kong uses `kong.core_cache` to store upstream definitions, indexing them by both ID and workspace-prefixed name [kong/runloop/balancer/upstreams.lua:75-80](), [kong/runloop/balancer/upstreams.lua:131-157]().
- **Event Handling**: Changes to upstreams (create/update/delete) trigger balancer re-creation or state updates through an event queue [kong/runloop/balancer/upstreams.lua:171-218]().
- **Lifecycle**: `do_upstream_event` handles stopping healthcheckers and recreating balancers when upstream configurations change [kong/runloop/balancer/upstreams.lua:193-216]().

### Target Management

Targets represent individual backend servers. The logic for managing targets in memory and resolving them via DNS resides in `kong/runloop/balancer/targets.lua` and `kong/db/dao/targets.lua`.

**DNS Resolution:**
- `resolve_targets(targets_list)`: Iterates through targets and triggers DNS queries [kong/runloop/balancer/targets.lua:145-151]().
- `queryDns(target)`: Uses `kong.resty.dns.client` to resolve hostnames into IP addresses [kong/runloop/balancer/targets.lua:48]().
- **Renewal**: Kong maintains a `renewal_heap` to track when DNS records expire and need refreshing [kong/runloop/balancer/targets.lua:38-40]().

**DAO Behavior:**
- `_TARGETS:page_for_upstream`: Filters out "inactive" targets (weight=0) and only returns the most recent entry for each host:port combination [kong/db/dao/targets.lua:176-229]().
- `_TARGETS:page_for_upstream_with_health`: Enriches target records with real-time health information from the runloop balancer [kong/db/dao/targets.lua:235-281]().

## Load Balancing Algorithms

Kong supports multiple algorithms defined in the upstream schema [kong/db/schema/entities/upstreams.lua:185-188]():

| Algorithm | Description |
|-----------|-------------|
| `round-robin` | Distributes requests sequentially across targets based on weight. |
| `consistent-hashing` | Uses a hash of a request attribute to consistently map to a target. |
| `least-connections` | Tracks active connections and routes to the target with the fewest. |
| `latency` | Routes based on historical response latency of targets. |

### Consistent Hashing

The implementation in `get_value_to_hash` supports multiple sources for the hash key [kong/runloop/balancer/init.lua:107-193]():

- **Header**: Normalizes hyphenated headers (e.g., `X-LB-Hash`) to Nginx variable format (`http_x_lb_hash`) [kong/runloop/balancer/init.lua:132-137]().
- **Cookie**: Extracts the value from the specified cookie name [kong/runloop/balancer/init.lua:138-140]().
- **URI Capture**: Uses regex capture groups from the router match results [kong/runloop/balancer/init.lua:167-172]().

### Least Connections

The `least-connections` algorithm is validated through integration tests ensuring that servers with higher processing times (holding connections longer) receive proportionally fewer requests [spec/02-integration/05-proxy/10-balancer/02-least-connections_spec.lua:69-113]().

## Health Checking and Target Status

Health status is integrated directly into the upstream management layer.

### Active and Passive Health Checks
Upstream configurations define complex health check parameters for both active probing and passive monitoring [kong/db/schema/entities/upstreams.lua:91-128]():

- **Active**: Proactively probes targets at a specific `interval` using `http_path` and `http_statuses` [kong/db/schema/entities/upstreams.lua:92-113]().
- **Passive**: Monitors live traffic and trips a circuit breaker after a threshold of `tcp_failures`, `timeouts`, or `http_failures` [kong/db/schema/entities/upstreams.lua:114-127]().

### Health API and Status
The Admin API allows manual health overrides and status retrieval:
- `POST /upstreams/:upstreams/targets/:target/healthy`: Manually marks a target as healthy [kong/api/routes/upstreams.lua:13-53]().
- `GET /upstreams/:upstreams/health`: Retrieves the health status of all targets for an upstream, including per-IP address health if a hostname resolves to multiple IPs [kong/api/routes/upstreams.lua:125-170]().

## Data Flow Diagram: Code Entity Space

The following diagram maps the logical flow of target management from the Admin API through the DAO to the Runloop Balancer.

```mermaid
graph LR
    subgraph "Admin API Layer"
        UpstreamRoutes["kong/api/routes/upstreams.lua"]
    end

    subgraph "Data Access Layer"
        TargetsDAO["kong/db/dao/targets.lua"]
        TargetsSchema["kong/db/schema/entities/targets.lua"]
    end

    subgraph "Runloop / Engine"
        RunloopBalancer["kong/runloop/balancer/init.lua"]
        TargetsManager["kong/runloop/balancer/targets.lua"]
        UpstreamsManager["kong/runloop/balancer/upstreams.lua"]
    end

    UpstreamRoutes -- "POST /targets" --> TargetsDAO
    TargetsDAO -- "validate" --> TargetsSchema
    TargetsDAO -- "on_target_event" --> TargetsManager
    TargetsManager -- "create_balancer" --> RunloopBalancer
    RunloopBalancer -- "get_upstream" --> UpstreamsManager
```

Sources: [kong/api/routes/upstreams.lua:177-182](), [kong/db/dao/targets.lua:40-51](), [kong/runloop/balancer/targets.lua:163-218](), [kong/runloop/balancer/upstreams.lua:75-80]()

## Target Selection Logic

When a request arrives, the balancer must select a peer. If a hostname resolves to multiple IP addresses, Kong treats them as separate entities for health checking but grouped under a single target entity.

```mermaid
graph TD
    A["balancer.execute()"] --> B["upstreams.get_upstream_by_name()"]
    B --> C["balancer.get_balancer()"]
    C --> D{"Hash Algorithm?"}
    D -- "Yes" --> E["get_value_to_hash()"]
    D -- "No" --> F["Peer Selection"]
    E --> F
    F --> G["balancer:getPeer()"]
    G --> H["ngx.balancer.set_current_peer()"]
```

Sources: [kong/runloop/balancer/init.lua:107-111](), [kong/runloop/balancer/upstreams.lua:131-157](), [spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua:139-179]()

Sources:
- `kong/runloop/balancer/init.lua`
- `kong/runloop/balancer/upstreams.lua`
- `kong/runloop/balancer/targets.lua`
- `kong/db/dao/targets.lua`
- `kong/api/routes/upstreams.lua`
- `kong/db/schema/entities/upstreams.lua`
- `spec/02-integration/05-proxy/10-balancer/02-least-connections_spec.lua`

---

# Page: Health Checking

# Health Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/fix-consistent-hashing-for-hyphenated-pascal-case-headers.yml](changelog/unreleased/kong/fix-consistent-hashing-for-hyphenated-pascal-case-headers.yml)
- [changelog/unreleased/kong/fix-target-deletion.yml](changelog/unreleased/kong/fix-target-deletion.yml)
- [kong/resty/dns/client.lua](kong/resty/dns/client.lua)
- [kong/runloop/balancer/balancers.lua](kong/runloop/balancer/balancers.lua)
- [kong/runloop/balancer/init.lua](kong/runloop/balancer/init.lua)
- [kong/runloop/balancer/targets.lua](kong/runloop/balancer/targets.lua)
- [kong/runloop/balancer/upstreams.lua](kong/runloop/balancer/upstreams.lua)
- [spec/01-unit/09-balancer/01-generic_spec.lua](spec/01-unit/09-balancer/01-generic_spec.lua)
- [spec/01-unit/09-balancer/02-least_connections_spec.lua](spec/01-unit/09-balancer/02-least_connections_spec.lua)
- [spec/01-unit/09-balancer/03-consistent_hashing_spec.lua](spec/01-unit/09-balancer/03-consistent_hashing_spec.lua)
- [spec/01-unit/09-balancer/04-round_robin_spec.lua](spec/01-unit/09-balancer/04-round_robin_spec.lua)
- [spec/01-unit/09-balancer/06-latency_spec.lua](spec/01-unit/09-balancer/06-latency_spec.lua)
- [spec/01-unit/21-dns-client/01-utils_spec.lua](spec/01-unit/21-dns-client/01-utils_spec.lua)
- [spec/01-unit/21-dns-client/02-client_spec.lua](spec/01-unit/21-dns-client/02-client_spec.lua)
- [spec/01-unit/21-dns-client/03-client_cache_spec.lua](spec/01-unit/21-dns-client/03-client_cache_spec.lua)
- [spec/02-integration/05-proxy/05-dns_spec.lua](spec/02-integration/05-proxy/05-dns_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua](spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/03-consistent-hashing_spec.lua](spec/02-integration/05-proxy/10-balancer/03-consistent-hashing_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/04-round-robin_spec.lua](spec/02-integration/05-proxy/10-balancer/04-round-robin_spec.lua)
- [spec/02-integration/06-invalidations/04-balancer_cache_correctness_spec.lua](spec/02-integration/06-invalidations/04-balancer_cache_correctness_spec.lua)
- [spec/fixtures/balancer_utils.lua](spec/fixtures/balancer_utils.lua)
- [spec/fixtures/https_server.lua](spec/fixtures/https_server.lua)
- [spec/fixtures/mock_webserver_tpl.lua](spec/fixtures/mock_webserver_tpl.lua)
- [spec/helpers/dns.lua](spec/helpers/dns.lua)

</details>



Health checking in Kong Gateway provides active and passive monitoring mechanisms to automatically detect and respond to the availability of upstream services. This system enables Kong to route traffic only to healthy upstream targets, improving the reliability and resilience of your API architecture. For information about the overall load balancing system, see [Balancer and Upstream Management](#5.2).

## Overview of Health Checking System

Kong's health checking system operates on two complementary levels:

1. **Active Health Checks**: Kong proactively sends periodic requests to upstream targets to verify their health status.
2. **Passive Health Checks**: Kong monitors actual production traffic and tracks failures (timeouts, connection errors, or bad HTTP status codes) to detect unhealthy targets.

Both systems work together to maintain an accurate view of upstream target health and ensure optimal routing decisions.

### Health Checking System Architecture

```mermaid
flowchart TD
    subgraph "kong.runloop.balancer"
        balancer_init["init.lua"]
        healthcheckers["healthcheckers.lua"]
        balancers["balancers.lua"]
        targets_lua["targets.lua"]
    end

    subgraph "Admin API"
        upstreams_routes["api/routes/upstreams.lua\n/upstreams/:id/health"]
    end

    subgraph "lua-resty-healthcheck"
        healthcheck_lib["healthcheck.new()"]
    end

    subgraph "Upstream Targets"
        target1["target1:8080"]
        target2["target2:8080 (UNHEALTHY)"]
        target3["target3:8080"]
    end

    Client[("Client")] --> balancer_init
    balancer_init --> balancers
    balancers --> healthcheckers
    healthcheckers --> healthcheck_lib
    healthcheck_lib -- "Active Checks" --> target1
    healthcheck_lib -- "Active Checks" --> target2
    healthcheck_lib -- "Active Checks" --> target3
    
    balancer_init -- "Report Passive Results" --> healthcheckers
    healthcheckers -- "Passive Monitor" --> target1
    
    upstreams_routes --> healthcheckers
    balancers --> target1
    balancers --> target3
    
    targets_lua -- "Resolve DNS" --> target1
```

Sources:
- [kong/runloop/balancer/healthcheckers.lua:1-100]()
- [kong/runloop/balancer/init.lua:1-100]()
- [kong/runloop/balancer/targets.lua:9-13]()

## Health Checking Architecture

Kong's health checking architecture integrates multiple components to provide comprehensive upstream target monitoring. It relies heavily on the `lua-resty-healthcheck` library but wraps it in Kong-specific logic to handle dynamic target updates and clustering.

### Health Checking Component Integration

```mermaid
flowchart TD
    subgraph "kong.runloop.balancer"
        hc_create["healthcheckers.lua:create_healthchecker()"]
        hc_get["healthcheckers.lua:get_upstream_health()"]
        balancers_create["balancers.lua:create_balancer()"]
        targets_resolve["targets.lua:resolve_targets()"]
    end
    
    subgraph "kong.api.routes"
        upstreams_health["api/routes/upstreams.lua:/upstreams/:upstreams/health"]
    end
    
    subgraph "lua-resty-healthcheck"
        hc_new["healthcheck.new()"]
        hc_report["healthcheck:report_http_status()"]
    end
    
    balancers_create --> hc_create
    hc_create --> hc_new
    balancers_create --> targets_resolve
    upstreams_health --> hc_get
    hc_get --> hc_report
```

Sources:
- [kong/runloop/balancer/balancers.lua:161-164]()
- [kong/runloop/balancer/healthcheckers.lua:22-50]()
- [kong/runloop/balancer/targets.lua:145-151]()

### Key Components

1.  **`healthcheckers.lua`**: Manages the lifecycle of health checker instances via `create_healthchecker()`. It maps Kong's upstream configuration to the underlying library settings.
2.  **`balancers.lua`**: When a balancer is created or recreated via `create_balancer_exclusive`, it triggers the creation of a corresponding health checker. [kong/runloop/balancer/balancers.lua:161-164]()
3.  **`targets.lua`**: Responsible for DNS resolution of targets before they are added to the health checker. It uses `targets_M.resolve_targets` to ensure targets have valid IP addresses. [kong/runloop/balancer/targets.lua:145-151]()
4.  **`init.lua`**: The entry point for the balancer runloop. It handles hashing and peer selection while reporting passive health results (implicitly through the balancer state). [kong/runloop/balancer/init.lua:107-193]()

## Health Check Configuration

Health checks are configured at the `upstream` level. The structure includes both `active` and `passive` sub-configurations.

### Default Health Check Configuration

The following defaults are used within the testing framework and reflect standard Kong behavior:

| Category | Setting | Default Value |
| :--- | :--- | :--- |
| **Active Healthy** | interval | 0 (disabled) |
| | http_statuses | `[200, 302]` |
| | successes | 2 |
| **Active Unhealthy** | interval | 0 (disabled) |
| | http_statuses | `[429, 404, 500-505]` |
| | tcp_failures | 2 |
| | timeouts | 3 |
| | http_failures | 5 |
| **Passive Healthy** | http_statuses | `[200-208, 300-308]` |
| | successes | 5 |
| **Passive Unhealthy** | http_statuses | `[429, 500, 503]` |
| | tcp_failures | 2 |
| | timeouts | 7 |
| | http_failures | 5 |

Sources:
- [spec/fixtures/balancer_utils.lua:14-46]()

## Active Health Checks

Active health checks proactively probe targets. If a target fails to respond correctly, it is marked as `UNHEALTHY` and removed from the balancer's active rotation.

### Active Health Check Logic
The health checker uses the protocol defined in the upstream (HTTP, HTTPS, or TCP). For HTTP/HTTPS, it checks the `http_path` and validates the response against `http_statuses`.

### DNS Integration
Active health checks are sensitive to DNS changes. `targets.lua` maintains a `renewal_heap` to periodically refresh DNS records for targets. If a target's IP changes via DNS, the health checker must be updated. [kong/runloop/balancer/targets.lua:38-41]()

## Passive Health Checks

Passive health checks (circuit breakers) monitor the traffic flowing through Kong. They do not generate new traffic but observe the results of proxy requests.

### Passive Reporting Flow
When a request is proxied, Kong's balancer reports the outcome:
1.  **HTTP Status**: Reported via the underlying health checker's `report_http_status`.
2.  **TCP Failures**: Reported if a connection cannot be established.
3.  **Timeouts**: Reported if the upstream fails to respond within the configured timeout.

In the integration tests, `client_requests` simulates this by hitting the proxy and then verifying the upstream health status via the Admin API. [spec/fixtures/balancer_utils.lua:129-184]()

## Target Health States

Target health is tracked per IP address. A single target (hostname) might resolve to multiple IP addresses.

| State | Description |
| :--- | :--- |
| `HEALTHY` | Target is responding correctly to probes and traffic. |
| `UNHEALTHY` | Target has exceeded failure thresholds. |
| `DNS_ERROR` | The hostname could not be resolved to any IP addresses. |

If a target resolves to multiple IPs, Kong reports health for each IP separately. [spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua:139-179]()

## DNS and Health Checks

The health checking system is tightly coupled with the DNS client.

1.  **Resolution**: Targets are resolved using `kong.resty.dns.client`. [kong/runloop/balancer/targets.lua:9-12]()
2.  **Caching**: DNS results are cached with a TTL. When the TTL expires, `targets.lua` triggers a background re-query. [kong/runloop/balancer/targets.lua:109-121]()
3.  **Address Management**: If an SRV record points to an A record, Kong handles the 2-level resolution to ensure the health checker monitors the final IP addresses. [spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua:93-103]()

### DNS Client Interaction

```mermaid
sequenceDiagram
    participant T as targets.lua
    participant D as dns/client.lua
    participant H as healthcheckers.lua
    
    T->>D: toip(hostname)
    D-->>T: IP Address List
    T->>H: create_healthchecker(targets)
    H->>H: add_target(ip, port)
    Note over T,D: DNS TTL expires
    T->>D: queryDns(target)
    D-->>T: New IP List
    T->>H: Update health checker targets
```

Sources:
- [kong/runloop/balancer/targets.lua:145-151]()
- [kong/resty/dns/client.lua:164-181]()

## Admin API for Health Monitoring

The Admin API provides endpoints to inspect and manually override health status.

*   **Upstream Health**: `GET /upstreams/{name_or_id}/health` returns the health status of all targets. [spec/fixtures/balancer_utils.lua:262-264]()
*   **Manual Health Override**: `PUT /upstreams/{id}/targets/{target}/{address}/{status}` allows manually marking a specific IP as `healthy` or `unhealthy`. [spec/fixtures/balancer_utils.lua:85-102]()

## Implementation Details: `balancers.lua`

The `create_balancer_exclusive` function is critical for health check initialization:
1.  It fetches targets from the DB. [kong/runloop/balancer/balancers.lua:106]()
2.  It resolves those targets into IP addresses. [kong/runloop/balancer/balancers.lua:143]()
3.  It calls `healthcheckers.create_healthchecker(balancer, upstream)`. [kong/runloop/balancer/balancers.lua:161]()

If a balancer is recreated (e.g., due to a configuration change), the old health checker is stopped via `healthcheckers.stop_healthchecker`. [kong/runloop/balancer/balancers.lua:185]()

Sources:
- [kong/runloop/balancer/balancers.lua:101-171]()
- [kong/runloop/balancer/balancers.lua:181-207]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/cache/init.lua](kong/cache/init.lua)
- [kong/db/dao/plugins.lua](kong/db/dao/plugins.lua)
- [kong/db/schema/plugin_loader.lua](kong/db/schema/plugin_loader.lua)
- [kong/global.lua](kong/global.lua)
- [kong/pdk/client.lua](kong/pdk/client.lua)
- [kong/pdk/ctx.lua](kong/pdk/ctx.lua)
- [kong/pdk/init.lua](kong/pdk/init.lua)
- [kong/pdk/ip.lua](kong/pdk/ip.lua)
- [kong/pdk/router.lua](kong/pdk/router.lua)
- [spec/01-unit/01-db/07-dao/01-plugins_spec.lua](spec/01-unit/01-db/07-dao/01-plugins_spec.lua)
- [spec/02-integration/03-db/03-plugins_spec.lua](spec/02-integration/03-db/03-plugins_spec.lua)
- [spec/02-integration/10-external-plugins/03-wasm_spec.lua](spec/02-integration/10-external-plugins/03-wasm_spec.lua)
- [spec/fixtures/custom_plugins/kong/plugins/invalid-schema/handler.lua](spec/fixtures/custom_plugins/kong/plugins/invalid-schema/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/invalid-schema/schema.lua](spec/fixtures/custom_plugins/kong/plugins/invalid-schema/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rewriter/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rewriter/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rewriter/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rewriter/schema.lua)
- [t/01-pdk/05-client/00-phase_checks.t](t/01-pdk/05-client/00-phase_checks.t)
- [t/01-pdk/13-router/00-phase_checks.t](t/01-pdk/13-router/00-phase_checks.t)

</details>



Kong's Plugin System provides a modular, extensible architecture that allows developers to enhance gateway functionality through custom and built-in plugins. This system enables authentication, traffic control, observability, AI integration, and other cross-cutting concerns to be implemented as reusable components that execute at specific phases in the request lifecycle.

This document covers the plugin architecture, execution model, development patterns, and built-in plugin implementations. For detailed information, see the following child pages:

- **[Plugin Architecture and PDK](#6.1)** — Plugin development framework, execution phases, and Plugin Development Kit APIs.
- **[Authentication Plugins](#6.2)** — OAuth2, JWT, Key Auth, Basic Auth, HMAC Auth, and LDAP authentication implementations.
- **[AI and LLM Plugins](#6.3)** — AI-proxy plugin, LLM provider integration, prompt guarding, and AI traffic management.
- **[Observability Plugins](#6.4)** — Prometheus metrics collection, Zipkin distributed tracing, OpenTelemetry, and monitoring capabilities.

## Plugin Architecture and Core Components

Kong's plugin system is built around a phase-based execution model where plugins hook into stages of request processing. The system supports multiple languages and runtimes, including Lua, Go, and Wasm [kong/db/dao/plugins.lua:162-176]().

### Plugin System Components

The following diagram maps high-level system components to their respective code entities:

```mermaid
graph TB
    subgraph "Natural Language Space"
        PDK_NL["Plugin Development Kit (PDK)"]
        Loader_NL["Plugin Loader"]
        DAO_NL["Plugin Database Access (DAO)"]
        Context_NL["Request Context"]
    end

    subgraph "Code Entity Space"
        PDK_Code["kong.pdk (kong/pdk/init.lua)"]
        Loader_Code["plugin_loader (kong/db/schema/plugin_loader.lua)"]
        DAO_Code["Plugins DAO (kong/db/dao/plugins.lua)"]
        Ctx_Code["kong.ctx (kong/pdk/ctx.lua)"]
    end

    PDK_NL -.-> PDK_Code
    Loader_NL -.-> Loader_Code
    DAO_NL -.-> DAO_Code
    Context_NL -.-> Ctx_Code

    PDK_Code --> Ctx_Code
    Loader_Code --> DAO_Code
    DAO_Code --> PDK_Code
```
Sources: [kong/pdk/init.lua:1-12](), [kong/db/schema/plugin_loader.lua:13-15](), [kong/db/dao/plugins.lua:11-12](), [kong/pdk/ctx.lua:1-3]()

### Plugin Execution Flow

Plugins are loaded and validated by the `Plugins` DAO, which ensures they implement valid versioning and priority schemes [kong/db/dao/plugins.lua:184-198](). Each plugin can implement handlers for specific phases like `access`, `header_filter`, or `log` [kong/pdk/private/phases.lua:5-10]().

```mermaid
sequenceDiagram
    participant Client
    participant Nginx["Nginx (OpenResty)"]
    participant Handler["Plugin Handler (kong.plugins.<name>.handler)"]
    participant PDK["PDK (kong.pdk)"]

    Client->>Nginx: Request
    Nginx->>Handler: access(conf)
    Handler->>PDK: kong.request.get_headers()
    PDK-->>Handler: Headers
    Handler->>Handler: Execute Logic
    Handler->>Nginx: Allow/Deny
    Nginx->>Client: Response
```
Sources: [kong/db/dao/plugins.lua:162-164](), [kong/pdk/init.lua:71-73](), [kong/pdk/client.lua:52-63]()

## Plugin Development Kit (PDK) and Standard Patterns

The PDK is a set of Lua functions namespaced under the global `kong` table [kong/pdk/init.lua:8-10](). It provides a stable interface for plugins to interact with the gateway core, request/response data, and the database [kong/pdk/init.lua:107-117]().

### PDK Modules
| Module | Purpose | Key Functions |
|---|---|---|
| `kong.client` | Client info | `get_ip()`, `get_credential()` [kong/pdk/client.lua:52-167]() |
| `kong.ctx` | Request context | `shared`, `plugin` (namespaced storage) [kong/pdk/ctx.lua:32-94]() |
| `kong.router` | Routing info | `get_route()`, `get_service()` [kong/pdk/router.lua:30-60]() |
| `kong.ip` | Trusted IPs | `is_trusted(address)` [kong/pdk/ip.lua:24-31]() |
| `kong.cache` | DB Caching | `get(key, opts, cb)` [kong/cache/init.lua:166-177]() |

For details, see [Plugin Architecture and PDK](#6.1).

## Plugin Configuration and Schema System

Every plugin must define a schema in `schema.lua` [kong/db/schema/plugin_loader.lua:17-18](). This schema is used by the `MetaSchema` to validate configuration during Admin API requests [kong/db/schema/plugin_loader.lua:31-34]().

### Validation Logic
The `Plugins` DAO performs protocol matching, ensuring that a plugin's supported protocols (e.g., `http`, `grpc`) match the associated `Route` or `Service` [kong/db/dao/plugins.lua:25-81]().

Sources: [kong/db/dao/plugins.lua:56-81](), [kong/db/schema/plugin_loader.lua:46-60]()

## Built-in Plugin Categories

Kong organizes its extensive plugin library into functional categories:

### Authentication Plugins
Plugins like `key-auth` and `jwt` use `kong.client.authenticate(consumer, credential)` to associate a request with a Kong Consumer [kong/pdk/client.lua:153-167]().
For details, see [Authentication Plugins](#6.2).

### AI and LLM Plugins
These plugins facilitate integration with Large Language Models, providing proxying, transformation, and security for AI traffic.
For details, see [AI and LLM Plugins](#6.3).

### Observability Plugins
This category includes plugins for metrics (Prometheus), tracing (Zipkin, OpenTelemetry), and logging. They typically hook into the `log` phase to record telemetry after the request is finished [kong/pdk/private/phases.lua:27]().
For details, see [Observability Plugins](#6.4).

## Plugin Registration and Loading

The `plugin_loader` utility dynamically requires plugin modules [kong/db/schema/plugin_loader.lua:6-18](). It supports:
1. **Lua Plugins**: Standard OpenResty-based plugins.
2. **Wasm Plugins**: High-performance filters running in the WasmX runtime [kong/db/dao/plugins.lua:165-169]().
3. **Plugin Servers**: External processes (e.g., Go, Python) communicating via socket [kong/db/dao/plugins.lua:171-176]().

Sources: [kong/db/dao/plugins.lua:159-180](), [kong/db/schema/plugin_loader.lua:16-43]()

---

# Page: Plugin Architecture and PDK

# Plugin Architecture and PDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/dynamic-set-tls-in-pdk-set_scheme.yml](changelog/unreleased/kong/dynamic-set-tls-in-pdk-set_scheme.yml)
- [changelog/unreleased/kong/fix-admin-api-route-path-response-error.yml](changelog/unreleased/kong/fix-admin-api-route-path-response-error.yml)
- [changelog/unreleased/kong/fix-escape-dots-in-logging-plugins.yml](changelog/unreleased/kong/fix-escape-dots-in-logging-plugins.yml)
- [changelog/unreleased/kong/fix-pdk-clear-query-arg-space-encoding.yml](changelog/unreleased/kong/fix-pdk-clear-query-arg-space-encoding.yml)
- [kong/cache/init.lua](kong/cache/init.lua)
- [kong/db/dao/plugins.lua](kong/db/dao/plugins.lua)
- [kong/db/schema/plugin_loader.lua](kong/db/schema/plugin_loader.lua)
- [kong/global.lua](kong/global.lua)
- [kong/pdk/client.lua](kong/pdk/client.lua)
- [kong/pdk/ctx.lua](kong/pdk/ctx.lua)
- [kong/pdk/init.lua](kong/pdk/init.lua)
- [kong/pdk/ip.lua](kong/pdk/ip.lua)
- [kong/pdk/log.lua](kong/pdk/log.lua)
- [kong/pdk/private/phases.lua](kong/pdk/private/phases.lua)
- [kong/pdk/request.lua](kong/pdk/request.lua)
- [kong/pdk/response.lua](kong/pdk/response.lua)
- [kong/pdk/router.lua](kong/pdk/router.lua)
- [kong/pdk/service.lua](kong/pdk/service.lua)
- [kong/pdk/service/request.lua](kong/pdk/service/request.lua)
- [kong/pdk/service/response.lua](kong/pdk/service/response.lua)
- [kong/runloop/plugin_servers/init.lua](kong/runloop/plugin_servers/init.lua)
- [kong/runloop/plugin_servers/process.lua](kong/runloop/plugin_servers/process.lua)
- [spec/01-unit/01-db/07-dao/01-plugins_spec.lua](spec/01-unit/01-db/07-dao/01-plugins_spec.lua)
- [spec/01-unit/10-log_serializer_spec.lua](spec/01-unit/10-log_serializer_spec.lua)
- [spec/02-integration/03-db/03-plugins_spec.lua](spec/02-integration/03-db/03-plugins_spec.lua)
- [spec/02-integration/05-proxy/03-upstream_headers_spec.lua](spec/02-integration/05-proxy/03-upstream_headers_spec.lua)
- [spec/02-integration/05-proxy/14-server_tokens_spec.lua](spec/02-integration/05-proxy/14-server_tokens_spec.lua)
- [spec/02-integration/10-external-plugins/03-wasm_spec.lua](spec/02-integration/10-external-plugins/03-wasm_spec.lua)
- [spec/03-plugins/01-tcp-log/01-tcp-log_spec.lua](spec/03-plugins/01-tcp-log/01-tcp-log_spec.lua)
- [spec/03-plugins/02-udp-log/01-udp-log_spec.lua](spec/03-plugins/02-udp-log/01-udp-log_spec.lua)
- [spec/03-plugins/04-file-log/01-log_spec.lua](spec/03-plugins/04-file-log/01-log_spec.lua)
- [spec/03-plugins/05-syslog/01-log_spec.lua](spec/03-plugins/05-syslog/01-log_spec.lua)
- [spec/03-plugins/07-loggly/01-log_spec.lua](spec/03-plugins/07-loggly/01-log_spec.lua)
- [spec/fixtures/custom_plugins/kong/plugins/invalid-schema/handler.lua](spec/fixtures/custom_plugins/kong/plugins/invalid-schema/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/invalid-schema/schema.lua](spec/fixtures/custom_plugins/kong/plugins/invalid-schema/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rewriter/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rewriter/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rewriter/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rewriter/schema.lua)
- [t/01-pdk/02-log/00-phase_checks.t](t/01-pdk/02-log/00-phase_checks.t)
- [t/01-pdk/02-log/05-set_serialize_value.t](t/01-pdk/02-log/05-set_serialize_value.t)
- [t/01-pdk/04-request/00-phase_checks.t](t/01-pdk/04-request/00-phase_checks.t)
- [t/01-pdk/04-request/15-get_raw_body.t](t/01-pdk/04-request/15-get_raw_body.t)
- [t/01-pdk/04-request/16-get_body.t](t/01-pdk/04-request/16-get_body.t)
- [t/01-pdk/04-request/18-get_forwarded_path.t](t/01-pdk/04-request/18-get_forwarded_path.t)
- [t/01-pdk/05-client/00-phase_checks.t](t/01-pdk/05-client/00-phase_checks.t)
- [t/01-pdk/05-client/09-load-consumer.t](t/01-pdk/05-client/09-load-consumer.t)
- [t/01-pdk/06-service-request/00-phase_checks.t](t/01-pdk/06-service-request/00-phase_checks.t)
- [t/01-pdk/06-service-request/14-clear_query_arg.t](t/01-pdk/06-service-request/14-clear_query_arg.t)
- [t/01-pdk/07-service-response/00-phase_checks.t](t/01-pdk/07-service-response/00-phase_checks.t)
- [t/01-pdk/08-response/00-phase_checks.t](t/01-pdk/08-response/00-phase_checks.t)
- [t/01-pdk/08-response/01-get_status.t](t/01-pdk/08-response/01-get_status.t)
- [t/01-pdk/08-response/02-get_header.t](t/01-pdk/08-response/02-get_header.t)
- [t/01-pdk/08-response/03-get_headers.t](t/01-pdk/08-response/03-get_headers.t)
- [t/01-pdk/08-response/04-set_status.t](t/01-pdk/08-response/04-set_status.t)
- [t/01-pdk/08-response/05-set_header.t](t/01-pdk/08-response/05-set_header.t)
- [t/01-pdk/08-response/06-add_header.t](t/01-pdk/08-response/06-add_header.t)
- [t/01-pdk/08-response/07-clear_header.t](t/01-pdk/08-response/07-clear_header.t)
- [t/01-pdk/08-response/08-set_headers.t](t/01-pdk/08-response/08-set_headers.t)
- [t/01-pdk/08-response/09-set_raw_body.t](t/01-pdk/08-response/09-set_raw_body.t)
- [t/01-pdk/08-response/10-set_body.t](t/01-pdk/08-response/10-set_body.t)
- [t/01-pdk/08-response/11-exit.t](t/01-pdk/08-response/11-exit.t)
- [t/01-pdk/08-response/12-get_source.t](t/01-pdk/08-response/12-get_source.t)
- [t/01-pdk/08-response/13-error.t](t/01-pdk/08-response/13-error.t)
- [t/01-pdk/08-response/14-get_raw_body.t](t/01-pdk/08-response/14-get_raw_body.t)
- [t/01-pdk/09-service/00-phase_checks.t](t/01-pdk/09-service/00-phase_checks.t)
- [t/01-pdk/09-service/03-set-tls-cert-key.t](t/01-pdk/09-service/03-set-tls-cert-key.t)
- [t/01-pdk/09-service/04-set-retries.t](t/01-pdk/09-service/04-set-retries.t)
- [t/01-pdk/09-service/05-set-timeouts.t](t/01-pdk/09-service/05-set-timeouts.t)
- [t/01-pdk/13-router/00-phase_checks.t](t/01-pdk/13-router/00-phase_checks.t)
- [t/02-global/01-init-pdk.t](t/02-global/01-init-pdk.t)
- [t/02-global/02-set-named-ctx.t](t/02-global/02-set-named-ctx.t)
- [t/02-global/03-namespaced_log.t](t/02-global/03-namespaced_log.t)

</details>



This document covers Kong Gateway's extensible plugin architecture and the Plugin Development Kit (PDK) that enables custom plugin development. It explains how plugins are loaded, configured, executed during request processing, and how the PDK provides APIs for plugin functionality.

For information about specific authentication plugins, see [Authentication Plugins](#6.2). For AI and LLM plugin implementations, see [AI and LLM Plugins](#6.3). For observability plugins, see [Observability Plugins](#6.4).

## Plugin Architecture Overview

Kong's plugin architecture provides a modular system for extending gateway functionality through configurable plugins that execute during specific phases of request processing. The architecture supports Lua plugins, external plugins (Go, Python, JavaScript), and Wasm plugins.

```mermaid
graph TB
    subgraph "Plugin Loading System"
        PluginLoader["kong.db.schema.plugin_loader"]
        DAOP["kong.db.dao.plugins"]
        WasmP["kong.runloop.wasm.plugins"]
        ExtP["kong.runloop.plugin_servers"]
    end
    
    subgraph "Plugin Management"
        PluginsIterator["PluginsIterator<br/>(kong/runloop/plugins_iterator.lua)"]
        PluginCache["Plugin Cache<br/>(kong.cache)"]
    end
    
    subgraph "Plugin Execution"
        RequestPipeline["Request Pipeline<br/>(kong/runloop/handler.lua)"]
        PDKAPI["PDK API<br/>(kong.pdk)"]
        PluginHandlers["Plugin Handlers<br/>(handler.lua)"]
    end
    
    PluginLoader --> DAOP
    DAOP --> WasmP
    DAOP --> ExtP
    DAOP --> PluginsIterator
    PluginCache --> PluginsIterator
    PluginsIterator --> RequestPipeline
    RequestPipeline --> PluginHandlers
    PDKAPI -.-> PluginHandlers
```

**Core Plugin Architecture Components**

The system supports multiple runtime environments for plugins. The DAO layer handles the resolution of plugin code regardless of its source (Lua, Wasm, or external process).

- **Lua Plugins**: Native Kong plugins loaded via `load_module_if_exists` [kong/db/dao/plugins.lua:163]().
- **External Plugins**: Managed by `plugin_servers`, allowing development in Go, Python, or JS [kong/runloop/plugin_servers/init.lua:75-98]().
- **Wasm Plugins**: High-performance binary plugins loaded via the Wasm runtime [kong/db/dao/plugins.lua:165]().

Sources: [kong/db/dao/plugins.lua:162-177](), [kong/runloop/plugin_servers/init.lua:75-105](), [kong/db/schema/plugin_loader.lua:1-10]()

## Plugin Development Kit (PDK)

The PDK is a set of Lua functions and variables guaranteed to be forward-compatible. It is accessible via the `kong` global variable [kong/pdk/init.lua:8-13]().

```mermaid
graph LR
    subgraph "PDK Construction"
        PDKNew["PDK.new<br/>(kong/pdk/init.lua)"]
        GlobalInit["_GLOBAL.init_pdk<br/>(kong/global.lua)"]
    end
    
    subgraph "PDK Modules"
        Request["kong.request<br/>(kong/pdk/request.lua)"]
        Response["kong.response<br/>(kong/pdk/response.lua)"]
        ServiceReq["kong.service.request<br/>(kong/pdk/service/request.lua)"]
        LogPDK["kong.log<br/>(kong/pdk/log.lua)"]
        ClientPDK["kong.client<br/>(kong/pdk/client.lua)"]
    end
    
    GlobalInit --> PDKNew
    PDKNew --> Request
    PDKNew --> Response
    PDKNew --> ServiceReq
    PDKNew --> LogPDK
    PDKNew --> ClientPDK
```

### Key PDK Modules

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| `kong.request` | Inspect client requests | `get_method()`, `get_headers()`, `get_query()` [kong/pdk/request.lua:91-217]() |
| `kong.response` | Manipulate downstream responses | `exit()`, `set_status()`, `set_header()` [kong/pdk/response.lua:196-230]() |
| `kong.service.request` | Modify requests sent to Upstreams | `set_path()`, `set_method()`, `add_header()` [kong/pdk/service/request.lua:98-212]() |
| `kong.log` | Namespaced logging facility | `info()`, `notice()`, `err()`, `serialize()` [kong/pdk/log.lua:214-250]() |
| `kong.client` | Retrieve client metadata | `get_ip()`, `get_credential()`, `load_consumer()` [kong/pdk/client.lua:44-173]() |

Sources: [kong/pdk/init.lua:193-212](), [kong/global.lua:161-169](), [kong/pdk/request.lua:1-10](), [kong/pdk/response.lua:1-12]()

## Plugin Lifecycle and Phases

Plugins must define a `PRIORITY` and `VERSION` [kong/db/dao/plugins.lua:184-190](). They implement specific handlers corresponding to Nginx phases.

### Phase Execution Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant K as Kong (PDK)
    participant P as Plugin Handler
    participant U as Upstream Service

    C->>K: Request
    Note over K: rewrite phase
    K->>P: rewrite(conf)
    Note over K: access phase
    K->>P: access(conf)
    
    K->>U: Proxy Request
    U->>K: Response
    
    Note over K: header_filter phase
    K->>P: header_filter(conf)
    Note over K: body_filter phase
    K->>P: body_filter(conf)
    Note over K: log phase
    K->>P: log(conf)
    K->>C: Final Response
```

**Phase Constraints**: PDK functions are restricted by phase. For example, `kong.response.get_status()` can only be called in `header_filter`, `response`, `body_filter`, `log`, or `admin_api` phases [kong/pdk/response.lua:197](). Attempting to call it in `access` would result in an error via the `phase_checker` [kong/pdk/private/phases.lua:67-94]().

Sources: [kong/pdk/private/phases.lua:9-28](), [kong/db/dao/plugins.lua:200-209](), [kong/pdk/response.lua:202-206]()

## Logging and Serialization

The `kong.log` module provides namespaced logging, meaning logs are automatically prefixed with the plugin's name [kong/pdk/log.lua:5-9]().

### Log Serialization
The `serialize` function creates a standard JSON representation of the request/response cycle, often used by logging plugins (TCP/UDP/File log). It captures:
- **Latencies**: Kong, Proxy, and Request latencies [spec/01-unit/10-log_serializer_spec.lua:77-82]().
- **Entities**: Matching Route, Service, and Consumer [spec/01-unit/10-log_serializer_spec.lua:118-131]().
- **Tries**: Upstream balancer attempts and failure states [spec/01-unit/10-log_serializer_spec.lua:155-160]().

Sources: [kong/pdk/log.lua:1-10](), [spec/01-unit/10-log_serializer_spec.lua:67-108]()

## Plugin Loading and Configuration

Plugins are validated against a schema during insertion or update in the database.

1. **Protocol Validation**: Kong ensures that the plugin's supported protocols match the associated Route or Service [kong/db/dao/plugins.lua:25-53]().
2. **Conflict Checking**: A plugin cannot implement both the modern `response` handler and the legacy `header_filter`/`body_filter` handlers simultaneously [kong/db/dao/plugins.lua:200-209]().
3. **PDK Injection**: Before execution, Kong swaps the global `kong.log` instance with a namespaced one for the specific plugin [kong/global.lua:132-149]().

Sources: [kong/db/dao/plugins.lua:56-81](), [kong/db/dao/plugins.lua:200-209](), [kong/global.lua:132-149]()

---

# Page: Authentication Plugins

# Authentication Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/cache/warmup.lua](kong/cache/warmup.lua)
- [kong/conf_loader/listeners.lua](kong/conf_loader/listeners.lua)
- [kong/plugins/acl/acls.lua](kong/plugins/acl/acls.lua)
- [kong/plugins/acl/api.lua](kong/plugins/acl/api.lua)
- [kong/plugins/acl/daos.lua](kong/plugins/acl/daos.lua)
- [kong/plugins/acl/groups.lua](kong/plugins/acl/groups.lua)
- [kong/plugins/acl/handler.lua](kong/plugins/acl/handler.lua)
- [kong/plugins/basic-auth/access.lua](kong/plugins/basic-auth/access.lua)
- [kong/plugins/basic-auth/crypto.lua](kong/plugins/basic-auth/crypto.lua)
- [kong/plugins/basic-auth/daos.lua](kong/plugins/basic-auth/daos.lua)
- [kong/plugins/basic-auth/handler.lua](kong/plugins/basic-auth/handler.lua)
- [kong/plugins/basic-auth/schema.lua](kong/plugins/basic-auth/schema.lua)
- [kong/plugins/correlation-id/handler.lua](kong/plugins/correlation-id/handler.lua)
- [kong/plugins/correlation-id/schema.lua](kong/plugins/correlation-id/schema.lua)
- [kong/plugins/hmac-auth/access.lua](kong/plugins/hmac-auth/access.lua)
- [kong/plugins/hmac-auth/daos.lua](kong/plugins/hmac-auth/daos.lua)
- [kong/plugins/hmac-auth/handler.lua](kong/plugins/hmac-auth/handler.lua)
- [kong/plugins/hmac-auth/schema.lua](kong/plugins/hmac-auth/schema.lua)
- [kong/plugins/jwt/daos.lua](kong/plugins/jwt/daos.lua)
- [kong/plugins/jwt/handler.lua](kong/plugins/jwt/handler.lua)
- [kong/plugins/jwt/jwt_parser.lua](kong/plugins/jwt/jwt_parser.lua)
- [kong/plugins/jwt/schema.lua](kong/plugins/jwt/schema.lua)
- [kong/plugins/key-auth/daos.lua](kong/plugins/key-auth/daos.lua)
- [kong/plugins/key-auth/handler.lua](kong/plugins/key-auth/handler.lua)
- [kong/plugins/key-auth/migrations/002_130_to_140.lua](kong/plugins/key-auth/migrations/002_130_to_140.lua)
- [kong/plugins/key-auth/schema.lua](kong/plugins/key-auth/schema.lua)
- [kong/plugins/ldap-auth/access.lua](kong/plugins/ldap-auth/access.lua)
- [kong/plugins/ldap-auth/asn1.lua](kong/plugins/ldap-auth/asn1.lua)
- [kong/plugins/ldap-auth/handler.lua](kong/plugins/ldap-auth/handler.lua)
- [kong/plugins/ldap-auth/ldap.lua](kong/plugins/ldap-auth/ldap.lua)
- [kong/plugins/ldap-auth/schema.lua](kong/plugins/ldap-auth/schema.lua)
- [kong/plugins/oauth2/access.lua](kong/plugins/oauth2/access.lua)
- [kong/plugins/oauth2/daos.lua](kong/plugins/oauth2/daos.lua)
- [kong/plugins/oauth2/schema.lua](kong/plugins/oauth2/schema.lua)
- [spec/01-unit/01-db/08-cache_warmup_spec.lua](spec/01-unit/01-db/08-cache_warmup_spec.lua)
- [spec/01-unit/01-db/09-no_broadcast_crud_event_spec.lua](spec/01-unit/01-db/09-no_broadcast_crud_event_spec.lua)
- [spec/03-plugins/09-key-auth/02-access_spec.lua](spec/03-plugins/09-key-auth/02-access_spec.lua)
- [spec/03-plugins/10-basic-auth/03-access_spec.lua](spec/03-plugins/10-basic-auth/03-access_spec.lua)
- [spec/03-plugins/11-correlation-id/01-access_spec.lua](spec/03-plugins/11-correlation-id/01-access_spec.lua)
- [spec/03-plugins/16-jwt/01-jwt_parser_spec.lua](spec/03-plugins/16-jwt/01-jwt_parser_spec.lua)
- [spec/03-plugins/16-jwt/03-access_spec.lua](spec/03-plugins/16-jwt/03-access_spec.lua)
- [spec/03-plugins/16-jwt/04-invalidations_spec.lua](spec/03-plugins/16-jwt/04-invalidations_spec.lua)
- [spec/03-plugins/16-jwt/fixtures.lua](spec/03-plugins/16-jwt/fixtures.lua)
- [spec/03-plugins/18-acl/02-access_spec.lua](spec/03-plugins/18-acl/02-access_spec.lua)
- [spec/03-plugins/18-acl/03-invalidations_spec.lua](spec/03-plugins/18-acl/03-invalidations_spec.lua)
- [spec/03-plugins/19-hmac-auth/03-access_spec.lua](spec/03-plugins/19-hmac-auth/03-access_spec.lua)
- [spec/03-plugins/19-hmac-auth/04-invalidations_spec.lua](spec/03-plugins/19-hmac-auth/04-invalidations_spec.lua)
- [spec/03-plugins/20-ldap-auth/01-access_spec.lua](spec/03-plugins/20-ldap-auth/01-access_spec.lua)
- [spec/03-plugins/20-ldap-auth/02-invalidations_spec.lua](spec/03-plugins/20-ldap-auth/02-invalidations_spec.lua)
- [spec/03-plugins/20-ldap-auth/02-schema_spec.lua](spec/03-plugins/20-ldap-auth/02-schema_spec.lua)
- [spec/03-plugins/20-ldap-auth/03-decode_spec.lua](spec/03-plugins/20-ldap-auth/03-decode_spec.lua)
- [spec/03-plugins/25-oauth2/01-schema_spec.lua](spec/03-plugins/25-oauth2/01-schema_spec.lua)
- [spec/03-plugins/25-oauth2/02-api_spec.lua](spec/03-plugins/25-oauth2/02-api_spec.lua)
- [spec/03-plugins/25-oauth2/03-access_spec.lua](spec/03-plugins/25-oauth2/03-access_spec.lua)

</details>



Authentication plugins in Kong Gateway validate client credentials and identify consumers before requests reach upstream services. This page covers the built-in authentication implementations, including their data flow, key functions, and configuration patterns.

## Authentication Plugin Architecture

All Kong authentication plugins integrate with the request processing pipeline, typically executing in the `access` phase. They utilize the Kong Cache to minimize database round-trips for credential validation.

### System Components and Code Entities

The following diagram maps high-level authentication concepts to specific code entities and data structures within the Kong codebase.

```mermaid
flowchart TD
    subgraph "Request Entities"
        Req["kong.request"]
        Headers["kong.request.get_headers()"]
        Query["kong.request.get_query()"]
    end

    subgraph "Authentication Logic"
        AuthHandler["Plugin:access() / handler.lua"]
        LoadCred["load_credential()"]
        SetConsumer["set_consumer()"]
    end

    subgraph "Data & Cache"
        KCache["kong.cache"]
        DB_Creds["kong.db.*_credentials"]
        DB_Consumers["kong.db.consumers"]
    end

    Req --> AuthHandler
    AuthHandler -- "Extracts" --> Headers
    AuthHandler -- "Calls" --> LoadCred
    LoadCred -- "Lookup" --> KCache
    KCache -- "Miss" --> DB_Creds
    AuthHandler -- "Identifies" --> DB_Consumers
    AuthHandler -- "Authenticates" --> SetConsumer
    SetConsumer -- "Sets PDK" --> AuthPDK["kong.client.authenticate()"]
```
Sources: 
- `kong/plugins/key-auth/handler.lua:183-212` []()
- `kong/plugins/jwt/handler.lua:110-147` []()
- `kong/plugins/basic-auth/access.lua:116-151` []()

### Execution Priority

Authentication plugins are assigned high priority values to ensure they execute before transformation or rate-limiting plugins.

| Plugin | Class/File | Priority |
|--------|------------|----------|
| **JWT** | `JwtHandler` | 1450 |
| **OAuth2** | `oauth2/access.lua` | 1400 |
| **Key Auth** | `KeyAuthHandler` | 1250 |
| **Basic Auth** | `basic-auth/handler.lua` | 1100 |
| **HMAC Auth** | `hmac-auth/handler.lua` | 1030 |
| **LDAP Auth** | `ldap-auth/handler.lua` | 1000 |

Sources:
- `kong/plugins/jwt/handler.lua:18` []()
- `kong/plugins/key-auth/handler.lua:22` []()

## Authentication Modes: AND vs OR

Kong supports multi-plugin authentication flows. The behavior is determined by the `conf.anonymous` property.

1.  **Logical AND (Default)**: If `conf.anonymous` is not set, the plugin requires valid credentials. If missing or invalid, it immediately returns `401 Unauthorized` via `kong.response.error`.
2.  **Logical OR (Anonymous Fallback)**: If `conf.anonymous` is set, the plugin checks if a previous plugin has already authenticated the request using `kong.client.get_credential()`. If not, and the current plugin fails to authenticate, it sets the consumer to the configured anonymous consumer instead of rejecting the request.

```mermaid
flowchart TD
    Start["Plugin Execute"] --> AuthCheck["kong.client.get_credential()?"]
    AuthCheck -- "Already Authenticated" --> Exit["Exit (Logical OR Success)"]
    AuthCheck -- "Not Authenticated" --> TryAuth["do_authentication(conf)"]
    
    TryAuth -- "Success" --> SetPrimary["set_consumer(consumer, credential)"]
    TryAuth -- "Failure" --> AnonCheck["Is conf.anonymous set?"]
    
    AnonCheck -- "No (Logical AND)" --> Reject["kong.response.error(401)"]
    AnonCheck -- "Yes (Logical OR)" --> SetAnon["set_anonymous_consumer(conf.anonymous)"]
    
    SetPrimary --> Continue["Continue Pipeline"]
    SetAnon --> Continue
```
Sources:
- `kong/plugins/key-auth/handler.lua:239-249` []()
- `kong/plugins/basic-auth/access.lua:204-230` []()
- `kong/plugins/jwt/handler.lua:286-309` []()

## Implementation Details

### JWT Authentication
The JWT plugin uses a custom parser `kong.plugins.jwt.jwt_parser` to decode and verify tokens.
- **Token Retrieval**: Checks query params, cookies, and headers (e.g., `Authorization: Bearer <token>`). [kong/plugins/jwt/handler.lua:28-98]()
- **Secret Lookup**: Uses the `key_claim_name` (default `iss`) to find a matching credential in `kong.db.jwt_secrets`. [kong/plugins/jwt/handler.lua:190-207]()
- **Signature Verification**: Supports HS256, RS256, ES256, and others via `openssl` bindings. [kong/plugins/jwt/jwt_parser.lua:35-107]()

### OAuth 2.0
The OAuth2 plugin is the most complex, handling multiple grant types and token persistence.
- **Grant Types**: Supports `authorization_code`, `client_credentials`, `password`, and `refresh_token`. [kong/plugins/oauth2/access.lua:53-56]()
- **Token Generation**: Generates random strings for tokens and stores them in `kong.db.oauth2_tokens` with a TTL. [kong/plugins/oauth2/access.lua:123-180]()
- **PKCE**: Implements Proof Key for Code Exchange using `code_challenge` and `code_verifier`. [kong/plugins/oauth2/access.lua:40-42]()

### HMAC Authentication
Validates requests based on a signature calculated from request components (headers, method, URI).
- **Signature Calculation**: Concatenates configured headers and signs them using the credential's secret. [kong/plugins/hmac-auth/access.lua:130-166]()
- **Clock Skew**: Prevents replay attacks by validating the `Date` or `X-Date` header against `ngx.time()`. [kong/plugins/hmac-auth/access.lua:202-219]()
- **Body Validation**: Optionally validates the `Digest` header against a SHA-256 hash of the raw body. [kong/plugins/hmac-auth/access.lua:222-238]()

### LDAP Authentication
Authenticates users against an external LDAP server using a search-and-bind pattern.
- **Credential Extraction**: Decodes Basic Auth credentials from the `Authorization` header. [kong/plugins/ldap-auth/access.lua:26-61]()
- **LDAP Bind**: Performs a synchronous TCP connection to the LDAP host and executes a `bind_request`. [kong/plugins/ldap-auth/access.lua:64-123]()
- **Caching**: Authenticated results are cached using a hash of the username/password to avoid repeated LDAP hits. [kong/plugins/ldap-auth/access.lua:126-141]()

## Credential Data Modeling

Each plugin defines its own Data Access Object (DAO) for storing credentials.

| Plugin | DAO Table | Key Fields |
|--------|-----------|------------|
| **Key Auth** | `keyauth_credentials` | `key`, `consumer_id` |
| **Basic Auth** | `basicauth_credentials` | `username`, `password`, `consumer_id` |
| **JWT** | `jwt_secrets` | `key`, `secret`, `rsa_public_key`, `algorithm` |
| **OAuth2** | `oauth2_credentials` | `client_id`, `client_secret`, `redirect_uris` |

Sources:
- `kong/plugins/oauth2/daos.lua:22-62` []()
- `kong/plugins/key-auth/handler.lua:36-49` []()
- `kong/plugins/jwt/handler.lua:101-107` []()

## Common Helper Functions

### `set_consumer(consumer, credential)`
This function is standardized across plugins to finalize the authentication process. It:
1. Calls `kong.client.authenticate(consumer, credential)`.
2. Sets upstream headers like `X-Consumer-ID`, `X-Consumer-Username`, and `X-Credential-Identifier`.
3. Clears or sets the `X-Anonymous-Consumer` header.

Sources:
- `kong/plugins/key-auth/handler.lua:52-87` []()
- `kong/plugins/basic-auth/access.lua:116-151` []()
- `kong/plugins/jwt/handler.lua:110-147` []()
- `kong/plugins/hmac-auth/access.lua:241-260` []()

---

# Page: AI and LLM Plugins

# AI and LLM Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/deprecate-llm-upstream-url.yml](changelog/unreleased/kong/deprecate-llm-upstream-url.yml)
- [changelog/unreleased/kong/fix-ai-gemini-multimodal.yml](changelog/unreleased/kong/fix-ai-gemini-multimodal.yml)
- [changelog/unreleased/kong/fix-ai-proxy-gemini-incorrect-model-name.yml](changelog/unreleased/kong/fix-ai-proxy-gemini-incorrect-model-name.yml)
- [changelog/unreleased/kong/fix_ai_proxy_preserve_mode.yml](changelog/unreleased/kong/fix_ai_proxy_preserve_mode.yml)
- [kong/llm/adapters/bedrock.lua](kong/llm/adapters/bedrock.lua)
- [kong/llm/adapters/gemini.lua](kong/llm/adapters/gemini.lua)
- [kong/llm/drivers/anthropic.lua](kong/llm/drivers/anthropic.lua)
- [kong/llm/drivers/azure.lua](kong/llm/drivers/azure.lua)
- [kong/llm/drivers/bedrock.lua](kong/llm/drivers/bedrock.lua)
- [kong/llm/drivers/cohere.lua](kong/llm/drivers/cohere.lua)
- [kong/llm/drivers/gemini.lua](kong/llm/drivers/gemini.lua)
- [kong/llm/drivers/llama2.lua](kong/llm/drivers/llama2.lua)
- [kong/llm/drivers/mistral.lua](kong/llm/drivers/mistral.lua)
- [kong/llm/drivers/openai.lua](kong/llm/drivers/openai.lua)
- [kong/llm/drivers/shared.lua](kong/llm/drivers/shared.lua)
- [kong/llm/init.lua](kong/llm/init.lua)
- [kong/llm/plugin/base.lua](kong/llm/plugin/base.lua)
- [kong/llm/plugin/ctx.lua](kong/llm/plugin/ctx.lua)
- [kong/llm/plugin/shared-filters/normalize-json-response.lua](kong/llm/plugin/shared-filters/normalize-json-response.lua)
- [kong/llm/plugin/shared-filters/normalize-request.lua](kong/llm/plugin/shared-filters/normalize-request.lua)
- [kong/llm/plugin/shared-filters/normalize-sse-chunk.lua](kong/llm/plugin/shared-filters/normalize-sse-chunk.lua)
- [kong/llm/plugin/shared-filters/parse-json-response.lua](kong/llm/plugin/shared-filters/parse-json-response.lua)
- [kong/llm/plugin/shared-filters/parse-request.lua](kong/llm/plugin/shared-filters/parse-request.lua)
- [kong/llm/plugin/shared-filters/parse-sse-chunk.lua](kong/llm/plugin/shared-filters/parse-sse-chunk.lua)
- [kong/llm/plugin/shared-filters/serialize-analytics.lua](kong/llm/plugin/shared-filters/serialize-analytics.lua)
- [kong/llm/schemas/init.lua](kong/llm/schemas/init.lua)
- [kong/plugins/ai-prompt-decorator/filters/decorate-prompt.lua](kong/plugins/ai-prompt-decorator/filters/decorate-prompt.lua)
- [kong/plugins/ai-prompt-decorator/handler.lua](kong/plugins/ai-prompt-decorator/handler.lua)
- [kong/plugins/ai-prompt-decorator/schema.lua](kong/plugins/ai-prompt-decorator/schema.lua)
- [kong/plugins/ai-prompt-guard/filters/guard-prompt.lua](kong/plugins/ai-prompt-guard/filters/guard-prompt.lua)
- [kong/plugins/ai-prompt-guard/handler.lua](kong/plugins/ai-prompt-guard/handler.lua)
- [kong/plugins/ai-prompt-guard/schema.lua](kong/plugins/ai-prompt-guard/schema.lua)
- [kong/plugins/ai-prompt-template/schema.lua](kong/plugins/ai-prompt-template/schema.lua)
- [kong/plugins/ai-proxy/handler.lua](kong/plugins/ai-proxy/handler.lua)
- [kong/plugins/ai-proxy/schema.lua](kong/plugins/ai-proxy/schema.lua)
- [kong/plugins/ai-request-transformer/handler.lua](kong/plugins/ai-request-transformer/handler.lua)
- [kong/plugins/ai-request-transformer/schema.lua](kong/plugins/ai-request-transformer/schema.lua)
- [kong/plugins/ai-response-transformer/handler.lua](kong/plugins/ai-response-transformer/handler.lua)
- [kong/plugins/ai-response-transformer/schema.lua](kong/plugins/ai-response-transformer/schema.lua)
- [spec/02-integration/05-proxy/24-buffered_spec.lua](spec/02-integration/05-proxy/24-buffered_spec.lua)
- [spec/03-plugins/38-ai-proxy/00-config_spec.lua](spec/03-plugins/38-ai-proxy/00-config_spec.lua)
- [spec/03-plugins/38-ai-proxy/01-unit_spec.lua](spec/03-plugins/38-ai-proxy/01-unit_spec.lua)
- [spec/03-plugins/38-ai-proxy/02-openai_integration_spec.lua](spec/03-plugins/38-ai-proxy/02-openai_integration_spec.lua)
- [spec/03-plugins/38-ai-proxy/03-anthropic_integration_spec.lua](spec/03-plugins/38-ai-proxy/03-anthropic_integration_spec.lua)
- [spec/03-plugins/38-ai-proxy/04-cohere_integration_spec.lua](spec/03-plugins/38-ai-proxy/04-cohere_integration_spec.lua)
- [spec/03-plugins/38-ai-proxy/05-azure_integration_spec.lua](spec/03-plugins/38-ai-proxy/05-azure_integration_spec.lua)
- [spec/03-plugins/38-ai-proxy/06-mistral_integration_spec.lua](spec/03-plugins/38-ai-proxy/06-mistral_integration_spec.lua)
- [spec/03-plugins/38-ai-proxy/07-llama2_integration_spec.lua](spec/03-plugins/38-ai-proxy/07-llama2_integration_spec.lua)
- [spec/03-plugins/38-ai-proxy/08-encoding_integration_spec.lua](spec/03-plugins/38-ai-proxy/08-encoding_integration_spec.lua)
- [spec/03-plugins/38-ai-proxy/09-streaming_integration_spec.lua](spec/03-plugins/38-ai-proxy/09-streaming_integration_spec.lua)
- [spec/03-plugins/38-ai-proxy/11-gemini_integration_spec.lua](spec/03-plugins/38-ai-proxy/11-gemini_integration_spec.lua)
- [spec/03-plugins/39-ai-request-transformer/02-integration_spec.lua](spec/03-plugins/39-ai-request-transformer/02-integration_spec.lua)
- [spec/03-plugins/40-ai-response-transformer/01-transformer_spec.lua](spec/03-plugins/40-ai-response-transformer/01-transformer_spec.lua)
- [spec/03-plugins/40-ai-response-transformer/02-integration_spec.lua](spec/03-plugins/40-ai-response-transformer/02-integration_spec.lua)
- [spec/03-plugins/41-ai-prompt-decorator/01-unit_spec.lua](spec/03-plugins/41-ai-prompt-decorator/01-unit_spec.lua)
- [spec/03-plugins/41-ai-prompt-decorator/02-integration_spec.lua](spec/03-plugins/41-ai-prompt-decorator/02-integration_spec.lua)
- [spec/03-plugins/42-ai-prompt-guard/00-config_spec.lua](spec/03-plugins/42-ai-prompt-guard/00-config_spec.lua)
- [spec/03-plugins/42-ai-prompt-guard/01-unit_spec.lua](spec/03-plugins/42-ai-prompt-guard/01-unit_spec.lua)
- [spec/03-plugins/42-ai-prompt-guard/02-integration_spec.lua](spec/03-plugins/42-ai-prompt-guard/02-integration_spec.lua)
- [spec/fixtures/ai-proxy/gemini/llm-v1-chat/responses/good.json](spec/fixtures/ai-proxy/gemini/llm-v1-chat/responses/good.json)
- [spec/fixtures/ai-proxy/gemini/request-transformer/response-in-json.json](spec/fixtures/ai-proxy/gemini/request-transformer/response-in-json.json)

</details>



This document covers Kong's AI and Large Language Model (LLM) integration capabilities, including the `ai-proxy` plugin for LLM provider integration, AI transformer plugins for request/response manipulation, prompt guarding, and AI traffic management.

## Overview

Kong Gateway serves as an AI Gateway, providing a unified interface for multiple LLM providers. The AI plugin ecosystem enables organizations to route, transform, secure, and monitor AI traffic through a unified gateway using a standardized request/response format (OpenAI-compatible) regardless of the backend provider.

### AI Plugin Architecture

The AI subsystem is built on a "MetaPlugin" architecture defined in `kong/llm/plugin/base.lua`. This framework allows plugins to register "filters" that execute across different stages of the request lifecycle, specifically tailored for LLM operations.

```mermaid
graph TB
    subgraph "Kong AI Plugin Layer [kong/llm/plugin/base.lua]"
        AIProxy["ai-proxy [kong/plugins/ai-proxy/handler.lua]"]
        AIRequestTransformer["ai-request-transformer"]
        AIResponseTransformer["ai-response-transformer"]
        AIPromptGuard["ai-prompt-guard"]
    end
    
    subgraph "Driver Layer [kong/llm/drivers/]"
        Shared["shared.lua"]
        OpenAIDriver["openai.lua"]
        AnthropicDriver["anthropic.lua"]
        BedrockDriver["bedrock.lua"]
        GeminiDriver["gemini.lua"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI"]
        Anthropic["Anthropic"]
        Bedrock["AWS Bedrock"]
        Gemini["Google Gemini"]
    end
    
    AIProxy --> OpenAIDriver
    AIProxy --> AnthropicDriver
    AIProxy --> BedrockDriver
    AIProxy --> GeminiDriver
    
    OpenAIDriver --> Shared
    AnthropicDriver --> Shared
    BedrockDriver --> Shared
    GeminiDriver --> Shared
    
    OpenAIDriver --> OpenAI
    AnthropicDriver --> Anthropic
    BedrockDriver --> Bedrock
    GeminiDriver --> Gemini
```

Sources: [kong/llm/plugin/base.lua:29-64](), [kong/plugins/ai-proxy/handler.lua:1-19]()

## AI-Proxy Plugin

The `ai-proxy` plugin is the primary component for LLM integration. It abstracts provider-specific APIs into a unified format.

### Lifecycle and Stages
The AI plugins use a custom execution pipeline defined by `STAGES` in the base class:
1. **REQ_INTROSPECTION**: Analyze the incoming request.
2. **REQ_TRANSFORMATION**: Convert Kong/OpenAI format to provider format.
3. **RES_INTROSPECTION**: Analyze the provider response.
4. **RES_TRANSFORMATION**: Convert provider response back to Kong format.
5. **STREAMING**: Handle Server-Sent Events (SSE) or chunked responses.

Sources: [kong/llm/plugin/base.lua:7-20](), [kong/plugins/ai-proxy/handler.lua:8-17]()

### Provider Drivers
Each provider has a driver that implements `to_format` (request transformation) and `from_format` (response transformation).

| Provider | Driver File | Key Features |
|----------|-------------|--------------|
| OpenAI | `kong/llm/drivers/openai.lua` | Native format, subrequest handling [kong/llm/drivers/openai.lua:118-171]() |
| Anthropic | `kong/llm/drivers/anthropic.lua` | Claude prompt flattening, tool choice mapping [kong/llm/drivers/anthropic.lua:21-46]() |
| Bedrock | `kong/llm/drivers/bedrock.lua` | AWS Signature V4, Converse API support [kong/llm/drivers/bedrock.lua:10-11]() |
| Gemini | `kong/llm/drivers/gemini.lua` | Content safety handling, multimodal image parsing [kong/llm/drivers/gemini.lua:39-55]() |
| Cohere | `kong/llm/drivers/cohere.lua` | Chat history re-ordering [kong/llm/drivers/cohere.lua:155-180]() |

### Data Flow: Request Transformation
When a request enters `ai-proxy`, it is normalized and then passed to the driver's `to_format` function.

```mermaid
sequenceDiagram
    participant C as Client
    participant P as ai-proxy [handler.lua]
    participant F as shared-filters/parse-request.lua
    participant D as drivers/anthropic.lua
    participant U as Upstream LLM
    
    C->>P: POST /v1/chat/completions (OpenAI Format)
    P->>F: run_stage(REQ_INTROSPECTION)
    F-->>P: request_table
    P->>D: to_format(request_table, model_info)
    Note over D: transformers_to["llm/v1/chat"]
    D-->>P: Anthropic JSON Body
    P->>U: Forward to api.anthropic.com
```

Sources: [kong/llm/plugin/base.lua:75-91](), [kong/llm/drivers/anthropic.lua:158-178](), [kong/llm/plugin/shared-filters/parse-request.lua:1-20]()

## AI Prompt Guard Plugin

The `ai-prompt-guard` plugin acts as a security layer, inspecting the content of the `messages` or `prompt` fields before they are sent to the LLM.

### Implementation Details
- **Filters**: It uses the `guard-prompt` filter during the `REQ_INTROSPECTION` stage.
- **Validation**: It checks against regex patterns or blocked strings defined in the plugin configuration.
- **Role Matching**: Can be configured to only guard `user` roles or `match_all_roles`.

Sources: [kong/plugins/ai-prompt-guard/handler.lua:1-15](), [kong/plugins/ai-prompt-guard/filters/guard-prompt.lua:1-30]()

## AI Observability and Analytics

Kong tracks AI usage (tokens, costs, latency) through the `serialize-analytics` filter.

### Log Entry Structure
The `shared.lua` file defines a standard set of keys for logging AI traffic:
- `usage`: `prompt_tokens`, `completion_tokens`, `total_tokens`, `cost`.
- `meta`: `provider_name`, `request_model`, `response_model`, `llm_latency`.
- `payload`: `request`, `response`.

Sources: [kong/llm/drivers/shared.lua:26-55](), [kong/llm/plugin/shared-filters/serialize-analytics.lua:1-25]()

### Cost and Token Calculation
Drivers extract token counts from provider responses. For example, the Cohere driver extracts `billed_units`:
```lua
-- From kong/llm/drivers/cohere.lua
metadata = {
  completion_tokens = event.response.meta.billed_units.output_tokens or 0,
  prompt_tokens = event.response.meta.billed_units.input_tokens or 0,
}
```
Sources: [kong/llm/drivers/cohere.lua:104-124](), [kong/llm/drivers/shared.lua:86-92]()

## Streaming Support

Streaming is handled by the `STREAMING` stage in the MetaPlugin. It processes chunks of data as they arrive from the upstream LLM.

### Streaming Flow
1. **Header Filter**: Detects `text/event-stream` or `application/x-ndjson`.
2. **Body Filter**: Executes `parse-sse-chunk` and `normalize-sse-chunk`.
3. **Driver Hook**: Each driver provides a `handle_stream_event` function to convert provider chunks into OpenAI-compatible chunks.

```mermaid
graph LR
    subgraph "Streaming Pipeline [kong/llm/plugin/base.lua]"
        SSE_Parse["parse-sse-chunk.lua"]
        SSE_Norm["normalize-sse-chunk.lua"]
        Driver_Stream["driver:handle_stream_event()"]
    end
    
    Upstream["Upstream SSE Chunk"] --> SSE_Parse
    SSE_Parse --> SSE_Norm
    SSE_Norm --> Driver_Stream
    Driver_Stream --> Client["Client (OpenAI Chunk)"]
```

Sources: [kong/llm/plugin/base.lua:109-143](), [kong/llm/drivers/shared.lua:78-84](), [kong/llm/drivers/gemini.lua:84-163]()

## Multimodal and Image Handling

The Gemini and Anthropic drivers support multimodal inputs (e.g., images). The Gemini driver specifically includes a utility to parse base64 data URLs into the format expected by Google's API.

- **Function**: `image_url_to_components(img)`
- **Behavior**: Splits a data URL (e.g., `data:image/png;base64,...`) into `mimetype`, `encoding`, and `data` components.

Sources: [kong/llm/drivers/gemini.lua:188-218](), [kong/llm/drivers/gemini.lua:221-237]()

---

# Page: Observability Plugins

# Observability Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/prometheus-upstream-metrics-toggle.yml](changelog/unreleased/kong/prometheus-upstream-metrics-toggle.yml)
- [kong/pdk/tracing.lua](kong/pdk/tracing.lua)
- [kong/plugins/datadog/handler.lua](kong/plugins/datadog/handler.lua)
- [kong/plugins/datadog/schema.lua](kong/plugins/datadog/schema.lua)
- [kong/plugins/datadog/statsd_logger.lua](kong/plugins/datadog/statsd_logger.lua)
- [kong/plugins/opentelemetry/handler.lua](kong/plugins/opentelemetry/handler.lua)
- [kong/plugins/opentelemetry/schema.lua](kong/plugins/opentelemetry/schema.lua)
- [kong/plugins/prometheus/api.lua](kong/plugins/prometheus/api.lua)
- [kong/plugins/prometheus/exporter.lua](kong/plugins/prometheus/exporter.lua)
- [kong/plugins/prometheus/handler.lua](kong/plugins/prometheus/handler.lua)
- [kong/plugins/prometheus/prometheus.lua](kong/plugins/prometheus/prometheus.lua)
- [kong/plugins/prometheus/schema.lua](kong/plugins/prometheus/schema.lua)
- [kong/plugins/prometheus/serve.lua](kong/plugins/prometheus/serve.lua)
- [kong/plugins/prometheus/wasmx.lua](kong/plugins/prometheus/wasmx.lua)
- [kong/plugins/statsd/constants.lua](kong/plugins/statsd/constants.lua)
- [kong/plugins/statsd/log.lua](kong/plugins/statsd/log.lua)
- [kong/plugins/statsd/schema.lua](kong/plugins/statsd/schema.lua)
- [kong/plugins/statsd/statsd_logger.lua](kong/plugins/statsd/statsd_logger.lua)
- [kong/plugins/zipkin/handler.lua](kong/plugins/zipkin/handler.lua)
- [kong/plugins/zipkin/reporter.lua](kong/plugins/zipkin/reporter.lua)
- [kong/plugins/zipkin/schema.lua](kong/plugins/zipkin/schema.lua)
- [kong/plugins/zipkin/span.lua](kong/plugins/zipkin/span.lua)
- [spec/03-plugins/06-statsd/01-log_spec.lua](spec/03-plugins/06-statsd/01-log_spec.lua)
- [spec/03-plugins/06-statsd/02-schema_spec.lua](spec/03-plugins/06-statsd/02-schema_spec.lua)
- [spec/03-plugins/06-statsd/03-allow_status_codes_spec.lua](spec/03-plugins/06-statsd/03-allow_status_codes_spec.lua)
- [spec/03-plugins/08-datadog/01-log_spec.lua](spec/03-plugins/08-datadog/01-log_spec.lua)
- [spec/03-plugins/08-datadog/02-schema_spec.lua](spec/03-plugins/08-datadog/02-schema_spec.lua)
- [spec/03-plugins/26-prometheus/02-access_spec.lua](spec/03-plugins/26-prometheus/02-access_spec.lua)
- [spec/03-plugins/26-prometheus/03-custom-serve_spec.lua](spec/03-plugins/26-prometheus/03-custom-serve_spec.lua)
- [spec/03-plugins/26-prometheus/04-status_api_spec.lua](spec/03-plugins/26-prometheus/04-status_api_spec.lua)
- [spec/03-plugins/26-prometheus/05-metrics_spec.lua](spec/03-plugins/26-prometheus/05-metrics_spec.lua)
- [spec/03-plugins/26-prometheus/09-wasmx_spec.lua](spec/03-plugins/26-prometheus/09-wasmx_spec.lua)
- [spec/03-plugins/34-zipkin/zipkin_no_endpoint_spec.lua](spec/03-plugins/34-zipkin/zipkin_no_endpoint_spec.lua)
- [spec/03-plugins/34-zipkin/zipkin_spec.lua](spec/03-plugins/34-zipkin/zipkin_spec.lua)
- [spec/03-plugins/37-opentelemetry/01-otlp_spec.lua](spec/03-plugins/37-opentelemetry/01-otlp_spec.lua)
- [spec/03-plugins/37-opentelemetry/03-propagation_spec.lua](spec/03-plugins/37-opentelemetry/03-propagation_spec.lua)
- [spec/03-plugins/37-opentelemetry/04-exporter_spec.lua](spec/03-plugins/37-opentelemetry/04-exporter_spec.lua)
- [spec/03-plugins/37-opentelemetry/05-otelcol_spec.lua](spec/03-plugins/37-opentelemetry/05-otelcol_spec.lua)

</details>



This document covers Kong Gateway's observability plugins that provide monitoring, metrics collection, and distributed tracing capabilities. These plugins enable operators to monitor Kong's performance, track request flows, and integrate with external observability systems.

For information about Kong's core plugin architecture, see [Plugin Architecture and PDK](6.1). For details about AI-specific monitoring capabilities, see [AI and LLM Plugins](6.3).

## Overview

Kong Gateway includes several primary observability plugins that handle metrics, logging, and tracing:

| Plugin | Purpose | Output Format | Integration |
|--------|---------|---------------|-------------|
| **Prometheus** | Metrics collection and exposure | Prometheus metrics format | Prometheus, Grafana |
| **OpenTelemetry** | Traces, Logs, and Metrics (OTLP) | OTLP (Protobuf over HTTP/gRPC) | OTEL Collector, Honeycomb, Jaeger |
| **Zipkin** | Distributed tracing | Zipkin JSON format | Zipkin, Jaeger |
| **Datadog** | Metrics collection | StatsD / Datadog Agent | Datadog |
| **StatsD** | Metrics collection | StatsD protocol | Graphite, Telegraf |

These plugins integrate deeply with Kong's request processing pipeline to capture comprehensive observability data with minimal performance impact.

## Prometheus Plugin Architecture

The Prometheus plugin collects and exposes metrics about Kong's operation, request processing, and system health. It uses a specialized library `prometheus.lua` which manages a shared memory dictionary for cross-worker aggregation.

### Core Components and Data Flow

```mermaid
graph TB
    subgraph "Request Processing [kong/plugins/prometheus/handler.lua]"
        ReqHandler["PrometheusHandler:log()"]
        Serializer["kong.log.serialize()"]
    end
    
    subgraph "Metrics Collection [kong/plugins/prometheus/exporter.lua]"
        Exporter["exporter.log()"]
        MetricsStore["ngx.shared.prometheus_metrics"]
        Counter["resty.counter (per-worker)"]
    end
    
    subgraph "Metrics Exposure [kong/plugins/prometheus/api.lua]"
        AdminAPI["Admin API /metrics"]
        StatusAPI["Status API /metrics"]
    end
    
    subgraph "Logic [kong/plugins/prometheus/prometheus.lua]"
        PromLib["Prometheus class"]
        SyncInterval["Worker Sync Interval"]
    end
    
    ReqHandler --> Serializer
    Serializer --> Exporter
    Exporter --> PromLib
    PromLib --> Counter
    Counter -- "Periodic Flush" --> MetricsStore
    
    AdminAPI --> Exporter
    StatusAPI --> Exporter
    Exporter --> MetricsStore
```

Sources: [kong/plugins/prometheus/handler.lua:27-62](), [kong/plugins/prometheus/exporter.lua:43-50](), [kong/plugins/prometheus/prometheus.lua:4-13]()

### Key Metrics Collected

The Prometheus plugin collects the following metric categories:

#### HTTP Request Metrics
- `http_requests_total`: Counter with `service`, `route`, `code`, `source`, `workspace`, `consumer` labels [kong/plugins/prometheus/exporter.lua:115-117]().
- `kong_latency_ms`: Histogram of latency added by Kong and enabled plugins [kong/plugins/prometheus/exporter.lua:123-127]().
- `upstream_latency_ms`: Histogram of latency added by upstream response [kong/plugins/prometheus/exporter.lua:128-132]().

#### System Metrics
- `nginx_connections_total`: Gauge of Nginx connection states by subsystem [kong/plugins/prometheus/exporter.lua:53-56]().
- `datastore_reachable`: Gauge indicating if the database is reachable from Kong [kong/plugins/prometheus/exporter.lua:64-68]().
- `memory_workers_lua_vms_bytes`: Allocated bytes in worker Lua VM [kong/plugins/prometheus/exporter.lua:93-96]().

#### AI/LLM Metrics
- `ai_llm_requests_total`: Counter of AI requests by provider/model [kong/plugins/prometheus/exporter.lua:159-161]().
- `ai_llm_tokens_total`: Counter of AI tokens (prompt, completion, total) [kong/plugins/prometheus/exporter.lua:167-169]().

Sources: [kong/plugins/prometheus/exporter.lua:53-177]()

## OpenTelemetry (OTEL) Plugin

The OpenTelemetry plugin is the modern standard for observability in Kong, supporting Traces and Logs via the OTLP protocol.

### Implementation Detail

The plugin hooks into the `access`, `header_filter`, and `log` phases. It leverages the `kong.observability` internal modules for OTLP encoding and propagation.

```mermaid
graph LR
    subgraph "Plugin Entry [kong/plugins/opentelemetry/handler.lua]"
        OTEL_H["OpenTelemetryHandler"]
    end

    subgraph "Tracing [kong/plugins/opentelemetry/traces.lua]"
        OTEL_T["otel_traces"]
    end

    subgraph "Logging [kong/plugins/opentelemetry/logs.lua]"
        OTEL_L["otel_logs"]
    end

    subgraph "Internal SDK"
        PDK_T["kong.pdk.tracing"]
        OTLP_E["kong.observability.otlp.proto"]
    end

    OTEL_H -- "access()" --> OTEL_T
    OTEL_H -- "log()" --> OTEL_L
    OTEL_T -- "uses" --> PDK_T
    OTEL_L -- "encodes" --> OTLP_E
```

Sources: [kong/plugins/opentelemetry/handler.lua:32-68](), [kong/pdk/tracing.lua:1-64]()

## Zipkin Plugin Architecture

The Zipkin plugin provides distributed tracing by creating and propagating trace spans across requests.

### Core Components

```mermaid
graph TB
    subgraph "Trace Context [kong/pdk/tracing.lua]"
        TraceID["trace_id (16 bytes)"]
        SpanID["span_id (8 bytes)"] 
        ParentID["parent_id"]
    end
    
    subgraph "Plugin Logic [kong/plugins/zipkin/handler.lua]"
        InitReq["initialize_request()"]
        Access["ZipkinLogHandler:access()"]
        Log["ZipkinLogHandler:log()"]
    end
    
    subgraph "Reporting [kong/plugins/zipkin/reporter.lua]"
        Reporter["zipkin_reporter:report()"]
        Queue["kong.tools.queue"]
        HTTPEndpoint["Zipkin HTTP API"]
    end
    
    InitReq --> TraceID
    Access --> Reporter
    Log --> Reporter
    Reporter --> Queue
    Queue --> HTTPEndpoint
```

Sources: [kong/plugins/zipkin/handler.lua:100-152](), [kong/plugins/zipkin/reporter.lua:59-120](), [kong/pdk/tracing.lua:57-64]()

### Header Propagation Support

The Zipkin plugin supports multiple tracing header formats through the `propagation` module:
- **B3 / B3-Single**: Standard Zipkin headers [kong/plugins/zipkin/schema.lua:58-65]().
- **W3C**: `traceparent` and `tracestate` headers.
- **Jaeger / Datadog / Instana**: Vendor-specific propagation [kong/plugins/zipkin/schema.lua:59-60]().

Sources: [kong/plugins/zipkin/handler.lua:105-110](), [kong/plugins/zipkin/schema.lua:58-65]()

## Datadog and StatsD Plugins

These plugins use a UDP-based approach for metrics collection, sending data to a local agent or collector.

### Data Flow

1. **Log Phase**: The plugin's `log()` method is called [kong/plugins/datadog/handler.lua:108-118]().
2. **Serialization**: Kong's log message is serialized via `kong.log.serialize()` [kong/plugins/datadog/handler.lua:113]().
3. **Queueing**: Metrics are enqueued using `kong.tools.queue` to avoid blocking the request [kong/plugins/datadog/handler.lua:109-114]().
4. **StatsD Logging**: The `statsd_logger` sends formatted strings (e.g., `kong.latency:100|ms|#tag:value`) over UDP [kong/plugins/datadog/handler.lua:51-100]().

Sources: [kong/plugins/datadog/handler.lua:51-118](), [kong/plugins/datadog/statsd_logger.lua:1-20]()

## Performance and Resource Management

### Shared Memory Usage
The Prometheus plugin relies on the `prometheus_metrics` shared dictionary [kong/plugins/prometheus/exporter.lua:44-50](). If this dictionary is full, metrics collection will fail with errors logged to the Nginx error log.

### Queue System
Observability plugins that send data over the network (Zipkin, Datadog, OpenTelemetry) utilize the `kong.tools.queue` module [kong/plugins/zipkin/reporter.lua:111-116](). This allows for:
- **Batching**: Sending multiple spans/metrics in a single HTTP request [kong/plugins/zipkin/reporter.lua:26-47]().
- **Retries**: Configurable retry logic if the observability backend is unavailable.
- **Resource Limits**: Preventing the log queue from consuming excessive memory.

Sources: [kong/plugins/zipkin/reporter.lua:111-120](), [kong/plugins/datadog/handler.lua:109-114](), [kong/plugins/zipkin/schema.lua:76]()

### Sampling
Distributed tracing plugins support a `sample_ratio` (0.0 to 1.0) to control the percentage of requests that generate traces, significantly reducing overhead in high-traffic environments [kong/plugins/zipkin/schema.lua:52-54](), [kong/pdk/tracing.lua:68-96]().

Sources: [kong/plugins/zipkin/schema.lua:52-54](), [kong/pdk/tracing.lua:68-96]()

---

# Page: Clustering and Hybrid Mode

# Clustering and Hybrid Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/clustering/control_plane.lua](kong/clustering/control_plane.lua)
- [kong/clustering/data_plane.lua](kong/clustering/data_plane.lua)
- [kong/clustering/init.lua](kong/clustering/init.lua)
- [kong/clustering/rpc/concentrator.lua](kong/clustering/rpc/concentrator.lua)
- [kong/clustering/rpc/future.lua](kong/clustering/rpc/future.lua)
- [kong/clustering/rpc/json_rpc_v2.lua](kong/clustering/rpc/json_rpc_v2.lua)
- [kong/clustering/rpc/manager.lua](kong/clustering/rpc/manager.lua)
- [kong/clustering/rpc/socket.lua](kong/clustering/rpc/socket.lua)
- [kong/clustering/services/sync/init.lua](kong/clustering/services/sync/init.lua)
- [kong/clustering/utils.lua](kong/clustering/utils.lua)
- [spec/02-integration/07-sdk/03-cluster_spec.lua](spec/02-integration/07-sdk/03-cluster_spec.lua)
- [spec/02-integration/09-hybrid_mode/01-sync_spec.lua](spec/02-integration/09-hybrid_mode/01-sync_spec.lua)
- [spec/02-integration/09-hybrid_mode/02-start_stop_spec.lua](spec/02-integration/09-hybrid_mode/02-start_stop_spec.lua)
- [spec/02-integration/09-hybrid_mode/03-pki_spec.lua](spec/02-integration/09-hybrid_mode/03-pki_spec.lua)
- [spec/02-integration/09-hybrid_mode/04-cp_cluster_sync_spec.lua](spec/02-integration/09-hybrid_mode/04-cp_cluster_sync_spec.lua)
- [spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua](spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua)
- [spec/02-integration/09-hybrid_mode/08-lazy_export_spec.lua](spec/02-integration/09-hybrid_mode/08-lazy_export_spec.lua)
- [spec/02-integration/09-hybrid_mode/10-forward-proxy_spec.lua](spec/02-integration/09-hybrid_mode/10-forward-proxy_spec.lua)
- [spec/02-integration/09-hybrid_mode/13-deprecations_spec.lua](spec/02-integration/09-hybrid_mode/13-deprecations_spec.lua)
- [spec/02-integration/09-hybrid_mode/14-dp_privileged_agent_spec.lua](spec/02-integration/09-hybrid_mode/14-dp_privileged_agent_spec.lua)
- [spec/03-plugins/09-key-auth/04-hybrid_mode_spec.lua](spec/03-plugins/09-key-auth/04-hybrid_mode_spec.lua)
- [spec/03-plugins/11-correlation-id/02-schema_spec.lua](spec/03-plugins/11-correlation-id/02-schema_spec.lua)

</details>



Kong's clustering architecture enables distributed deployment through a hybrid mode that separates control plane and data plane responsibilities. This architecture allows for scalable, resilient API gateway deployments where configuration management is centralized while traffic processing is distributed.

## 1. Control Plane and Data Plane Architecture

Kong's hybrid mode separates functionality into Control Plane (CP) and Data Plane (DP) nodes, each with distinct responsibilities and initialization processes.

### Kong Clustering Architecture

```mermaid
graph TD
    subgraph "Control Plane Cluster"
        CP1["control_plane.lua"]
        CP2["control_plane.lua"]
        AdminAPI["Admin API"]
        CPDB[("Database<br>PostgreSQL/Cassandra")]
        
        CPWebSocket["handle_cp_websocket()"]
        CPExport["export_deflated_reconfigure_payload()"]
        CPPush["push_config()"]
    end
    
    subgraph "Data Plane Cluster"
        DP1["data_plane.lua"]
        DP2["data_plane.lua"]
        DP3["data_plane.lua"]
        
        DPCommunicate["communicate()"]
        DPConnect["clustering_utils.connect_cp()"]
        DPLMDB[("LMDB<br>declarative_config")]
    end
    
    subgraph "Sync Communication"
        WSConnection["WebSocket Connection<br>/v1/outlet"]
        BasicInfo["basic_info message"]
        ReconfigureMsg["reconfigure message"]
        PingPong["ping/pong frames"]
    end
    
    AdminAPI --> CPDB
    CP1 --> CPWebSocket
    CP1 --> CPExport
    CP1 --> CPPush
    
    DP1 --> DPCommunicate
    DP1 --> DPConnect
    DPCommunicate --> DPLMDB
    
    CPWebSocket <--> WSConnection
    DPConnect <--> WSConnection
    
    WSConnection --> BasicInfo
    WSConnection --> ReconfigureMsg
    WSConnection --> PingPong
```

### Control Plane Components

The Control Plane implements the following core components:

- **Admin API**: Configuration management interface.
- **Database Storage**: PostgreSQL or Cassandra for persistent configuration.
- **`control_plane.lua`**: Main CP logic with `handle_cp_websocket()` [kong/clustering/control_plane.lua:191-201]() for DP connections.
- **Configuration Export**: `export_deflated_reconfigure_payload()` [kong/clustering/control_plane.lua:113-163]() for config distribution.
- **Push Service**: `push_config()` [kong/clustering/control_plane.lua:166-184]() broadcasts changes to connected DPs.

### Data Plane Components

Data Planes operate independently with these key components:

- **`data_plane.lua`**: Main DP logic with `communicate()` [kong/clustering/data_plane.lua:200-221]() for CP connection.
- **LMDB Storage**: Local `declarative_config` database for configuration caching [kong/clustering/data_plane.lua:59-63]().
- **Connection Management**: `clustering_utils.connect_cp()` [kong/clustering/utils.lua:69-114]() handles WebSocket connections.
- **Proxy Engine**: Serves API traffic using locally cached configuration.

### Initialization Flow

```mermaid
sequenceDiagram
    participant Init as "clustering/init.lua"
    participant CP as "control_plane.lua" 
    participant DP as "data_plane.lua"
    participant Utils as "clustering/utils.lua"
    
    Init->>Init: "new(conf)"
    Init->>Init: "get_cluster_cert(conf)"
    Init->>Init: "get_cluster_cert_key(conf)"
    
    alt "role == control_plane"
        Init->>CP: "init_cp_worker(basic_info)"
        CP->>CP: "new(clustering)"
        CP->>CP: "init_worker(basic_info)"
    else "role == data_plane"
        Init->>DP: "init_dp_worker(basic_info)"
        DP->>DP: "new(clustering)"
        DP->>Utils: "is_dp_worker_process()"
        DP->>DP: "init_worker(basic_info)"
    end
```

Sources:
- [kong/clustering/init.lua:33-45]()
- [kong/clustering/init.lua:76-92]()
- [kong/clustering/control_plane.lua:96-110]()
- [kong/clustering/data_plane.lua:46-74]()
- [kong/clustering/utils.lua:163-171]()

## 2. Configuration Synchronization

Kong supports two synchronization mechanisms between Control Plane and Data Plane. For details, see [Configuration Synchronization](#7.2).

1. **Sync v1**: WebSocket-based configuration synchronization (traditional).
2. **Sync v2**: RPC-based synchronization with delta updates (advanced).

### WebSocket Communication Protocol

Data Planes establish WebSocket connections to Control Planes using specific message types and flow patterns.

#### WebSocket Connection Flow

```mermaid
sequenceDiagram
    participant DP as "data_plane.lua"
    participant Utils as "clustering_utils"
    participant CP as "control_plane.lua"
    participant DB as "clustering_data_planes"
    
    DP->>Utils: "connect_cp(self, '/v1/outlet')"
    Utils->>CP: "WebSocket connection"
    
    DP->>CP: "basic_info message"
    Note over DP,CP: Contains plugins_list, process_conf, filters, labels
    
    CP->>CP: "check_version_compatibility()"
    CP->>CP: "check_configuration_compatibility()"
    CP->>DB: "upsert() DP status"
    
    CP->>DP: "deflated_reconfigure_payload"
    
    par "Health Check Loop"
        loop "Every PING_INTERVAL (30s)"
            DP->>CP: "send_ping(hash)"
            CP->>DP: "send_pong()"
            CP->>DB: "update() last_seen"
        end
    and "Configuration Updates"
        CP->>DP: "send_binary(deflated_payload)"
        DP->>DP: "config_helper.update()"
        DP->>CP: "send_ping(new_hash)"
    end
```

### Sync Version Negotiation

The system determines which sync version to use based on capabilities during worker initialization [kong/clustering/data_plane.lua:109-137]().

```mermaid
flowchart TD
    DPStart["DP Worker Init"] --> CheckRPC{"kong.sync available?"}
    
    CheckRPC -->|No| StartV1["Start communicate()"]
    CheckRPC -->|Yes| WaitCaps["Wait for capabilities"]
    
    WaitCaps --> CheckCaps{"CP supports kong.sync.v2?"}
    CheckCaps -->|Yes| UseV2["run_communicate = false<br>Use RPC Sync v2"]
    CheckCaps -->|No| UseV1["run_communicate = true<br>Start communicate()"]
    
    UseV1 --> StartV1
    StartV1 --> WebSocketSync["WebSocket Sync v1"]
    UseV2 --> RPCSync["RPC Sync v2"]
```

Sources:
- [kong/clustering/data_plane.lua:85-137]()
- [kong/clustering/data_plane.lua:200-255]()
- [kong/clustering/control_plane.lua:191-236]()
- [kong/clustering/utils.lua:69-114]()

## 3. RPC Communication System

Kong implements an advanced RPC (Remote Procedure Call) system for Sync v2, enabling efficient bidirectional communication and delta-based configuration updates. For details, see [RPC Communication System](#7.3).

### RPC Sync v2 Architecture

```mermaid
graph TD
    subgraph "Control Plane RPC"
        SyncInit["services/sync/init.lua"]
        SyncRPC["services/sync/rpc.lua"]
        SyncStrategy["strategies/postgres.lua"]
        SyncHooks["sync/hooks.lua"]
    end
    
    subgraph "RPC Framework"
        RPCManager["rpc/manager.lua"]
        RPCSocket["rpc/socket.lua"]
        JSONRPCv2["rpc/json_rpc_v2.lua"]
    end
    
    subgraph "Data Plane RPC"
        DPSync["DP sync/rpc.lua"]
        LMDB["LMDB Operations"]
    end
    
    SyncInit --> SyncRPC
    SyncRPC --> SyncStrategy
    SyncInit --> SyncHooks
    
    SyncRPC --> RPCManager
    RPCManager --> RPCSocket
    RPCSocket --> JSONRPCv2
    
    RPCManager <--> DPSync
    DPSync --> LMDB
```

### Configuration Hash Management

The system maintains configuration integrity through hash validation [kong/clustering/data_plane.lua:140-163]().

| Component | Hash Usage |
|-----------|------------|
| `DECLARATIVE_EMPTY_CONFIG_HASH` | Default hash for empty configuration [kong/constants.lua]() |
| `declarative.get_current_hash()` | Returns current DP configuration hash [kong/db/declarative/init.lua]() |
| `calculate_config_hash()` | Computes hash from configuration table [kong/clustering/config_helper.lua]() |
| `send_ping(hash)` | DP reports current hash to CP [kong/clustering/data_plane.lua:149]() |

Sources:
- [kong/clustering/services/sync/init.lua:14-38]()
- [kong/clustering/rpc/manager.lua:63-86]()
- [kong/clustering/rpc/socket.lua:46-57]()
- [kong/clustering/data_plane.lua:140-163]()

## 4. Data Plane Status Tracking

Kong maintains comprehensive tracking of Data Plane status and connectivity through the `clustering_data_planes` entity. For architecture details, see [Control Plane and Data Plane Architecture](#7.1).

### Status API Endpoints

Kong provides Admin API endpoints for monitoring Data Plane status [spec/02-integration/09-hybrid_mode/01-sync_spec.lua:66-88]().

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/clustering/data-planes` | GET | List all connected Data Planes with full status. |
| `/clustering/status` | GET | Legacy endpoint (deprecated) for DP status. |

### Compatibility Checking

The Control Plane performs multiple compatibility checks when Data Planes connect via `compat.lua` [kong/clustering/control_plane.lua:187-188]().

```mermaid
flowchart TD
    DPConnect["DP Connection"] --> VersionCheck["check_version_compatibility()"]
    
    VersionCheck --> MajorCheck{"Major version compatible?"}
    MajorCheck -->|No| RejectKong["KONG_VERSION_INCOMPATIBLE"]
    MajorCheck -->|Yes| MinorCheck{"Minor version compatible?"}
    
    MinorCheck -->|No| RejectKong
    MinorCheck -->|Yes| PluginCheck["check_configuration_compatibility()"]
    
    PluginCheck --> PluginSetCheck{"Plugin sets compatible?"}
    PluginSetCheck -->|No| RejectPluginSet["PLUGIN_SET_INCOMPATIBLE"]
    PluginSetCheck -->|Yes| PluginVersionCheck{"Plugin versions compatible?"}
    
    PluginVersionCheck -->|No| RejectPluginVersion["PLUGIN_VERSION_INCOMPATIBLE"]
    PluginVersionCheck -->|Yes| AcceptNormal["NORMAL"]
```

Sources:
- [kong/clustering/control_plane.lua:187-188]()
- [kong/clustering/control_plane.lua:244-278]()
- [spec/02-integration/09-hybrid_mode/01-sync_spec.lua:58-98]()

## 5. Connection Management and Security

Kong implements comprehensive connection management and security features for hybrid mode deployments, including mutual TLS and OCSP revocation checks.

### TLS and Certificate Management

| Feature | Description |
|---------|-------------|
| **mTLS** | DP must present a certificate validated by CP [kong/clustering/init.lua:57-62](). |
| **PKI Mode** | Support for standard CA-signed certificates [spec/02-integration/09-hybrid_mode/03-pki_spec.lua:28-30](). |
| **OCSP** | Revocation checking for DP certificates [spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua:38](). |

### Connection Health Monitoring

Kong maintains connection health through ping/pong mechanisms and timeout detection.

| Component | Timeout | Purpose |
|-----------|---------|---------|
| `PING_INTERVAL` | 30 seconds | DP ping frequency [kong/constants.lua](). |
| `PING_WAIT` | 45 seconds | CP pong timeout [kong/clustering/data_plane.lua:34](). |
| `CLUSTERING_TIMEOUT` | 5 seconds | WebSocket operation timeout [kong/constants.lua](). |

Sources:
- [kong/clustering/init.lua:57-62]()
- [kong/clustering/utils.lua:63-66]()
- [kong/clustering/data_plane.lua:33-34]()
- [spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua:34-48]()

## 6. Error Handling and Fault Tolerance

Kong's clustering system implements comprehensive error handling and fault tolerance mechanisms to ensure system reliability.

### Connection Recovery Mechanisms

If a connection is broken, the Data Plane enters a reconnection loop with a random delay [kong/clustering/data_plane.lua:209-219]().

```mermaid
flowchart TD
    ConnectionLoss["Connection Lost"] --> SetDisconnected["set_control_plane_connected(false)"]
    SetDisconnected --> ReconnectDelay["Random delay 5-10 seconds"]
    ReconnectDelay --> ReconnectAttempt["Retry communicate()"]
```

### Error Reporting System

Data Planes can report configuration errors back to Control Planes via `send_error()` [kong/clustering/data_plane.lua:169-197]().

Sources:
- [kong/clustering/data_plane.lua:77-82]()
- [kong/clustering/data_plane.lua:169-197]()
- [kong/clustering/data_plane.lua:209-221]()

---

# Page: Control Plane and Data Plane Architecture

# Control Plane and Data Plane Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/feat-cors-skip-return-acao-when-no-origin-in-request.yml](changelog/unreleased/kong/feat-cors-skip-return-acao-when-no-origin-in-request.yml)
- [changelog/unreleased/kong/fix-cors-allow-empty-string-origin.yml](changelog/unreleased/kong/fix-cors-allow-empty-string-origin.yml)
- [kong/clustering/compat/checkers.lua](kong/clustering/compat/checkers.lua)
- [kong/clustering/compat/init.lua](kong/clustering/compat/init.lua)
- [kong/clustering/compat/removed_fields.lua](kong/clustering/compat/removed_fields.lua)
- [kong/clustering/compat/version.lua](kong/clustering/compat/version.lua)
- [kong/clustering/config_helper.lua](kong/clustering/config_helper.lua)
- [kong/clustering/control_plane.lua](kong/clustering/control_plane.lua)
- [kong/clustering/data_plane.lua](kong/clustering/data_plane.lua)
- [kong/clustering/init.lua](kong/clustering/init.lua)
- [kong/clustering/rpc/concentrator.lua](kong/clustering/rpc/concentrator.lua)
- [kong/clustering/rpc/future.lua](kong/clustering/rpc/future.lua)
- [kong/clustering/rpc/json_rpc_v2.lua](kong/clustering/rpc/json_rpc_v2.lua)
- [kong/clustering/rpc/manager.lua](kong/clustering/rpc/manager.lua)
- [kong/clustering/rpc/socket.lua](kong/clustering/rpc/socket.lua)
- [kong/clustering/services/sync/init.lua](kong/clustering/services/sync/init.lua)
- [kong/clustering/utils.lua](kong/clustering/utils.lua)
- [kong/plugins/cors/handler.lua](kong/plugins/cors/handler.lua)
- [kong/plugins/cors/schema.lua](kong/plugins/cors/schema.lua)
- [kong/plugins/zipkin/request_tags.lua](kong/plugins/zipkin/request_tags.lua)
- [kong/tools/emmy_debugger.lua](kong/tools/emmy_debugger.lua)
- [spec/01-unit/19-hybrid/02-clustering_spec.lua](spec/01-unit/19-hybrid/02-clustering_spec.lua)
- [spec/01-unit/19-hybrid/03-compat_spec.lua](spec/01-unit/19-hybrid/03-compat_spec.lua)
- [spec/02-integration/07-sdk/03-cluster_spec.lua](spec/02-integration/07-sdk/03-cluster_spec.lua)
- [spec/02-integration/09-hybrid_mode/01-sync_spec.lua](spec/02-integration/09-hybrid_mode/01-sync_spec.lua)
- [spec/02-integration/09-hybrid_mode/02-start_stop_spec.lua](spec/02-integration/09-hybrid_mode/02-start_stop_spec.lua)
- [spec/02-integration/09-hybrid_mode/03-pki_spec.lua](spec/02-integration/09-hybrid_mode/03-pki_spec.lua)
- [spec/02-integration/09-hybrid_mode/04-cp_cluster_sync_spec.lua](spec/02-integration/09-hybrid_mode/04-cp_cluster_sync_spec.lua)
- [spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua](spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua)
- [spec/02-integration/09-hybrid_mode/08-lazy_export_spec.lua](spec/02-integration/09-hybrid_mode/08-lazy_export_spec.lua)
- [spec/02-integration/09-hybrid_mode/09-config-compat_spec.lua](spec/02-integration/09-hybrid_mode/09-config-compat_spec.lua)
- [spec/02-integration/09-hybrid_mode/10-forward-proxy_spec.lua](spec/02-integration/09-hybrid_mode/10-forward-proxy_spec.lua)
- [spec/02-integration/09-hybrid_mode/13-deprecations_spec.lua](spec/02-integration/09-hybrid_mode/13-deprecations_spec.lua)
- [spec/02-integration/09-hybrid_mode/14-dp_privileged_agent_spec.lua](spec/02-integration/09-hybrid_mode/14-dp_privileged_agent_spec.lua)
- [spec/03-plugins/09-key-auth/04-hybrid_mode_spec.lua](spec/03-plugins/09-key-auth/04-hybrid_mode_spec.lua)
- [spec/03-plugins/11-correlation-id/02-schema_spec.lua](spec/03-plugins/11-correlation-id/02-schema_spec.lua)
- [spec/03-plugins/13-cors/01-access_spec.lua](spec/03-plugins/13-cors/01-access_spec.lua)
- [spec/03-plugins/13-cors/02-schema_spec.lua](spec/03-plugins/13-cors/02-schema_spec.lua)
- [spec/fixtures/forward-proxy-server.lua](spec/fixtures/forward-proxy-server.lua)

</details>



## Purpose and Scope

This document covers Kong Gateway's hybrid mode architecture, which separates the gateway into Control Plane (CP) and Data Plane (DP) components for scalable deployment. The Control Plane manages configuration and provides administrative interfaces, while Data Planes handle traffic proxying in a database-less mode. 

For information about Kong's core request processing pipeline, see [Request Processing Pipeline](#2.3). For details about Kong's configuration management in traditional mode, see [Configuration Management System](#2.4).

## Architecture Overview

Kong's hybrid mode implements a distributed architecture where Control Planes manage configuration and Data Planes handle traffic processing. The separation allows for independent scaling and simplified deployment patterns.

Title: CP/DP System Architecture and Entities
```mermaid
graph TB
    subgraph "Control Plane Cluster"
        CP1["kong.clustering.control_plane"]
        CP2["kong.clustering.control_plane"]
        AdminAPI["Admin API<br/>/admin-api"]
        KongManager["Kong Manager UI"]
        DB[(Database<br/>PostgreSQL/Cassandra)]
    end

    subgraph "Data Plane Cluster"  
        DP1["kong.clustering.data_plane"]
        DP2["kong.clustering.data_plane"]
        DP3["kong.clustering.data_plane"]
        Cache["Local Config Cache<br/>LMDB"]
    end

    subgraph "Communication Protocols"
        WSSync["WebSocket Sync v1<br/>/v1/outlet"]
        RPCSync["RPC Sync v2<br/>kong.sync.v2"]
    end

    subgraph "Security Layer"
        TLS["mTLS Authentication<br/>kong.clustering.tls"]
        PKI["PKI Mode"]
        Shared["Shared Certificate Mode"]
    end

    AdminAPI --> CP1
    KongManager --> AdminAPI
    CP1 --> DB
    CP2 --> DB

    CP1 -.-> WSSync
    CP1 -.-> RPCSync
    WSSync --> DP1
    RPCSync --> DP2
    DP1 --> Cache
    DP2 --> Cache
    DP3 --> Cache

    TLS --> PKI
    TLS --> Shared
    PKI -.-> WSSync
    Shared -.-> RPCSync
```

**Sources:** [kong/clustering/init.lua:33-45](), [kong/clustering/control_plane.lua:96-110](), [kong/clustering/data_plane.lua:46-74]()

## Control Plane Architecture

The Control Plane manages Kong's configuration state and provides administrative interfaces. It requires database connectivity and serves as the source of truth for all configuration.

Title: Control Plane Internal Logic
```mermaid
graph TB
    subgraph "Control Plane Components"
        CP["kong.clustering.control_plane.new"]
        Export["export_deflated_reconfigure_payload"]
        PushConfig["push_config"]
        HandleWS["handle_cp_websocket"]
        VersionCheck["check_version_compatibility"]
    end

    subgraph "Configuration Management"
        DBExport["kong.db.declarative.export_config"]
        ConfigHash["calculate_config_hash"]
        Payload["deflated_reconfigure_payload"]
        Events["kong.clustering.events"]
    end

    subgraph "Client Management"
        Clients["clients = setmetatable({}, { __mode = 'k' })"]
        Queue["queue_semaphore"]
        ReadThread["wb:recv_frame"]
        WriteThread["wb:send_binary"]
    end

    subgraph "Admin API"
        Status["/clustering/data-planes"]
        DeprecatedAPI["/clustering/status"]
    end

    CP --> Export
    Export --> DBExport
    DBExport --> ConfigHash
    ConfigHash --> Payload

    CP --> PushConfig
    PushConfig --> Clients
    Clients --> Queue

    CP --> HandleWS
    HandleWS --> VersionCheck
    HandleWS --> ReadThread
    HandleWS --> WriteThread

    Events --> PushConfig
    Status --> CP
    DeprecatedAPI --> CP
```

**Sources:** [kong/clustering/control_plane.lua:96-110](), [kong/clustering/control_plane.lua:113-163](), [kong/clustering/control_plane.lua:166-184](), [kong/clustering/control_plane.lua:191-200]()

### Configuration Export and Distribution

The Control Plane exports configuration from the database and distributes it to connected Data Planes:

| Function | Purpose | Location |
|----------|---------|----------|
| `export_deflated_reconfigure_payload()` | Exports and compresses config | [kong/clustering/control_plane.lua:113-163]() |
| `push_config()` | Distributes config to all DPs | [kong/clustering/control_plane.lua:166-184]() |
| `calculate_config_hash()` | Creates config fingerprint | [kong/clustering/config_helper.lua:11-11]() |

The configuration export process involves:
1. Calling `declarative.export_config()` to get current database state [kong/clustering/control_plane.lua:114-114]()
2. Calculating configuration hash for change detection [kong/clustering/control_plane.lua:132-132]()
3. JSON encoding and gzip compression of payload [kong/clustering/control_plane.lua:144-154]()
4. Distributing to all connected Data Planes via `push_config` [kong/clustering/control_plane.lua:166-184]()

**Sources:** [kong/clustering/control_plane.lua:113-163](), [kong/clustering/control_plane.lua:166-184]()

## Data Plane Architecture

Data Planes operate in database-less mode, receiving configuration from Control Planes and handling traffic proxying. They maintain local configuration cache and establish persistent connections to Control Planes.

Title: Data Plane Lifecycle and Config Sync
```mermaid
graph TB
    subgraph "Data Plane Components"
        DP["kong.clustering.data_plane.new"]
        Communicate["communicate"]
        InitWorker["init_worker"]
        ErrorReporting["error_reporting"]
    end

    subgraph "Connection Management"
        Connect["clustering_utils.connect_cp"]
        BasicInfo["basic_info payload"]
        Labels["cluster_dp_labels"]
    end

    subgraph "Configuration Sync"
        ConfigThread["config_thread"]
        ReadThread["read_thread"] 
        WriteThread["write_thread"]
    end

    subgraph "Local Storage"
        DeclarativeConfig["kong.db.declarative_config"]
        ConfigHelper["kong.clustering.config_helper.update"]
        LMDB["LMDB Cache"]
    end

    DP --> InitWorker
    InitWorker --> Communicate
    Communicate --> Connect
    Connect --> BasicInfo

    BasicInfo --> Labels

    Communicate --> ConfigThread
    Communicate --> ReadThread
    Communicate --> WriteThread

    ConfigThread --> ConfigHelper
    ConfigHelper --> DeclarativeConfig
    DeclarativeConfig --> LMDB
```

**Sources:** [kong/clustering/data_plane.lua:46-74](), [kong/clustering/data_plane.lua:85-137](), [kong/clustering/data_plane.lua:200-221]()

### Connection and Sync V2 Fallback

Data Planes attempt to use the RPC-based Sync V2 if available. If the Control Plane does not support `kong.sync.v2`, the Data Plane falls back to the legacy WebSocket `communicate()` loop.

| Method | Role | Logic |
|--------|------|-------|
| `init_worker` | Startup | Registers for `clustering:jsonrpc` events to check for Sync V2 support. [kong/clustering/data_plane.lua:110-136]() |
| `communicate` | Legacy Sync | Establishes WebSocket connection to `/v1/outlet`. [kong/clustering/data_plane.lua:211-211]() |
| `send_ping` | Heartbeat | Sends current config hash to CP to verify synchronization. [kong/clustering/data_plane.lua:140-163]() |

**Sources:** [kong/clustering/data_plane.lua:110-136](), [kong/clustering/data_plane.lua:140-163](), [kong/clustering/data_plane.lua:211-211]()

## RPC Communication System

Kong uses an RPC manager to handle bidirectional communication between nodes, particularly for Sync V2 and cross-node events.

| Component | Description | Location |
|-----------|-------------|----------|
| `kong.clustering.rpc.manager` | Manages RPC sockets and capabilities. | [kong/clustering/rpc/manager.lua:63-86]() |
| `kong.clustering.rpc.socket` | Wraps WebSocket for asynchronous RPC calls. | [kong/clustering/rpc/socket.lua:46-57]() |
| `kong.clustering.rpc.json_rpc_v2` | Implements JSON-RPC 2.0 protocol. | [kong/clustering/rpc/json_rpc_v2.lua]() |

**Sources:** [kong/clustering/rpc/manager.lua:63-86](), [kong/clustering/rpc/socket.lua:46-57]()

## Version and Configuration Compatibility

The Control Plane performs compatibility checks and transformations to ensure that newer configuration features are not sent to older Data Planes that cannot process them.

### Field Stripping and Transformation
The `kong.clustering.compat` module handles removing fields or changing values based on the Data Plane's version.

| DP Version | Transformation | Source |
|------------|----------------|--------|
| < 3.4.0 | Removes `sync_rate` from `rate-limiting` plugin. | [kong/clustering/compat/removed_fields.lua:91-98]() |
| < 3.8.0 | Removes `ai_metrics` from `prometheus` plugin. | [kong/clustering/compat/removed_fields.lua:212-214]() |
| < 3.10.0 | Removes `allow_origin_absent` from `cors` plugin. | [kong/clustering/compat/removed_fields.lua:233-236]() |

**Sources:** [kong/clustering/compat/removed_fields.lua:1-254](), [kong/clustering/compat/checkers.lua:49-115]()

### AI Provider Compatibility
The Control Plane can downgrade AI providers to `openai` in "preserve" mode if the DP version does not support a specific provider (e.g., HuggingFace added in 3.9.0).

**Sources:** [kong/clustering/compat/checkers.lua:50-115]()

## Status Monitoring

Data Plane status is tracked in the `clustering_data_planes` database table. The Control Plane updates this table based on pings and RPC capability announcements.

| Field | Purpose | Source |
|-------|---------|--------|
| `sync_status` | Current sync state (normal, incompatible, etc). | [kong/clustering/control_plane.lua:242-242]() |
| `rpc_capabilities` | List of supported RPC features (e.g., `kong.sync.v2`). | [kong/clustering/rpc/manager.lua:169-209]() |
| `last_seen` | Timestamp of the last communication. | [kong/clustering/rpc/manager.lua:196-196]() |

**Sources:** [kong/clustering/rpc/manager.lua:169-209](), [kong/clustering/control_plane.lua:242-242]()

---

# Page: Configuration Synchronization

# Configuration Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/clustering/services/sync/hooks.lua](kong/clustering/services/sync/hooks.lua)
- [kong/clustering/services/sync/rpc.lua](kong/clustering/services/sync/rpc.lua)
- [kong/clustering/services/sync/strategies/postgres.lua](kong/clustering/services/sync/strategies/postgres.lua)
- [kong/clustering/services/sync/validate.lua](kong/clustering/services/sync/validate.lua)
- [kong/db/declarative/export.lua](kong/db/declarative/export.lua)
- [kong/db/migrations/core/000_base.lua](kong/db/migrations/core/000_base.lua)
- [kong/db/migrations/core/006_130_to_140.lua](kong/db/migrations/core/006_130_to_140.lua)
- [kong/db/migrations/core/024_380_to_390.lua](kong/db/migrations/core/024_380_to_390.lua)
- [kong/db/migrations/core/025_390_to_3100.lua](kong/db/migrations/core/025_390_to_3100.lua)
- [kong/db/migrations/core/init.lua](kong/db/migrations/core/init.lua)
- [spec/01-unit/19-hybrid/04-validate_deltas_spec.lua](spec/01-unit/19-hybrid/04-validate_deltas_spec.lua)
- [spec/01-unit/19-hybrid/05-validate-versions_spec.lua](spec/01-unit/19-hybrid/05-validate-versions_spec.lua)
- [spec/02-integration/07-sdk/03-cluster_spec.lua](spec/02-integration/07-sdk/03-cluster_spec.lua)
- [spec/02-integration/09-hybrid_mode/01-sync_spec.lua](spec/02-integration/09-hybrid_mode/01-sync_spec.lua)
- [spec/02-integration/09-hybrid_mode/02-start_stop_spec.lua](spec/02-integration/09-hybrid_mode/02-start_stop_spec.lua)
- [spec/02-integration/09-hybrid_mode/03-pki_spec.lua](spec/02-integration/09-hybrid_mode/03-pki_spec.lua)
- [spec/02-integration/09-hybrid_mode/04-cp_cluster_sync_spec.lua](spec/02-integration/09-hybrid_mode/04-cp_cluster_sync_spec.lua)
- [spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua](spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua)
- [spec/02-integration/09-hybrid_mode/08-lazy_export_spec.lua](spec/02-integration/09-hybrid_mode/08-lazy_export_spec.lua)
- [spec/02-integration/09-hybrid_mode/10-forward-proxy_spec.lua](spec/02-integration/09-hybrid_mode/10-forward-proxy_spec.lua)
- [spec/02-integration/09-hybrid_mode/13-deprecations_spec.lua](spec/02-integration/09-hybrid_mode/13-deprecations_spec.lua)
- [spec/02-integration/09-hybrid_mode/14-dp_privileged_agent_spec.lua](spec/02-integration/09-hybrid_mode/14-dp_privileged_agent_spec.lua)
- [spec/02-integration/18-hybrid_rpc/07-notification_spec.lua](spec/02-integration/18-hybrid_rpc/07-notification_spec.lua)
- [spec/02-integration/18-hybrid_rpc/08-sync_v2_get_delta_spec.lua](spec/02-integration/18-hybrid_rpc/08-sync_v2_get_delta_spec.lua)
- [spec/02-integration/18-hybrid_rpc/09-notify_new_version_spec.lua](spec/02-integration/18-hybrid_rpc/09-notify_new_version_spec.lua)
- [spec/02-integration/18-hybrid_rpc/10-validate_deltas_spec.lua](spec/02-integration/18-hybrid_rpc/10-validate_deltas_spec.lua)
- [spec/03-plugins/09-key-auth/04-hybrid_mode_spec.lua](spec/03-plugins/09-key-auth/04-hybrid_mode_spec.lua)
- [spec/03-plugins/11-correlation-id/02-schema_spec.lua](spec/03-plugins/11-correlation-id/02-schema_spec.lua)
- [spec/05-migration/db/migrations/core/024_380_to_390_spec.lua](spec/05-migration/db/migrations/core/024_380_to_390_spec.lua)
- [spec/05-migration/db/migrations/core/025_390_to_3100_spec.lua](spec/05-migration/db/migrations/core/025_390_to_3100_spec.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-get-delta-test/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-get-delta-test/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-get-delta-test/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-get-delta-test/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-notification-test/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-notification-test/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-notification-test/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-notification-test/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-notify-new-version-test/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-notify-new-version-test/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-notify-new-version-test/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-notify-new-version-test/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-validation-test/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-validation-test/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-validation-test/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-validation-test/schema.lua)

</details>



## Purpose and Scope

Configuration Synchronization is the mechanism by which Kong Gateway's Control Plane (CP) propagates configuration changes to Data Plane (DP) nodes in a hybrid deployment. This document covers the two primary synchronization methods: WebSocket-based sync (v1) and RPC-based sync (v2), with a focus on delta propagation, validation, and cluster state management.

For information about the overall hybrid mode architecture, see [Control Plane and Data Plane Architecture](#7.1). For details about the advanced RPC communication system, see [RPC Communication System](#7.3).

## Sync Methods Overview

Kong supports two configuration synchronization methods that can operate independently or as fallbacks:

| Method | Protocol | File Location | Primary Use |
|--------|----------|---------------|-------------|
| Sync v1 | WebSocket | `kong/clustering/data_plane.lua`, `kong/clustering/control_plane.lua` | Legacy sync, fallback mode |
| Sync v2 | RPC | `kong/clustering/services/sync/` | Modern, delta-based bidirectional sync |

The DP automatically negotiates which sync method to use based on CP capabilities and configuration settings.

Sources: [kong/clustering/data_plane.lua:110-136](), [kong/clustering/services/sync/rpc.lua:167-173]()

## RPC-Based Sync (Sync v2)

Sync v2 utilizes the RPC communication layer to provide more efficient updates and better state tracking. It is primarily implemented in `kong/clustering/services/sync/rpc.lua`.

### CP Initialization and Callbacks
On the CP, the sync service registers two primary RPC callbacks to handle DP requests and errors.

```mermaid
graph TD
    subgraph "RPC_Callback_Registration"
    A["_M:init_cp()"] --> B["register: kong.sync.v2.get_delta"]
    A --> C["register: kong.sync.v2.notify_validation_error"]
    end

    subgraph "Delta_Logic"
    B --> D["Check latest_version via strategy"]
    D --> E{Version Match?}
    E -->|No| F["full_sync_result()"]
    E -->|Yes| G["empty_sync_result()"]
    F --> H["declarative.export_config_sync()"]
    end

    subgraph "State_Management"
    B --> I["kong.db.clustering_data_planes:upsert()"]
    I --> J["Update last_seen, config_hash, sync_status"]
    end
```
RPC Sync v2 CP Logic

The CP uses `_M:init_cp` to register handlers. When a DP calls `get_delta`, the CP updates the DP's status in the database [kong/clustering/services/sync/rpc.lua:104-114]() and decides whether to send a full configuration export based on version hashes [kong/clustering/services/sync/rpc.lua:119-131]().

Sources: [kong/clustering/services/sync/rpc.lua:67-132]()

### DP Initialization and Sync Loop
The DP registers for notifications from the CP and triggers synchronization when a new version is detected.

```mermaid
graph TD
    A["_M:init_dp()"] --> B["register: kong.sync.v2.notify_new_version"]
    B --> C["Check current LMDB version"]
    C --> D{New Version?}
    D -->|Yes| E["sync_once()"]
    E --> F["kong.rpc:notify('control_plane', 'kong.sync.v2.get_delta')"]
```
RPC Sync v2 DP Logic

Sources: [kong/clustering/services/sync/rpc.lua:135-164](), [kong/clustering/services/sync/rpc.lua:211-218]()

## Delta Propagation and Validation

Sync v2 moves away from full-payload pushes toward delta management. Before deltas are applied to the local LMDB storage on the DP, they undergo strict validation.

### Delta Validation Process
The `validate_deltas` function in `kong/clustering/services/sync/validate.lua` ensures that incoming changes are schema-compliant and referentially sound.

1.  **Workspace Validation**: Ensures every entity or delta has a valid `ws_id` [kong/clustering/services/sync/validate.lua:48-55]().
2.  **Entity Schema Validation**: Runs the entity through its DAO schema using `process_auto_fields` and `validate` [kong/clustering/services/sync/validate.lua:75-78]().
3.  **Reference Validation**: Checks foreign key integrity across the batch of deltas using `validate_references_sync` [kong/clustering/services/sync/validate.lua:103]().

### Local Storage Update (LMDB)
Once validated, deltas are applied within an LMDB transaction.

```lua
-- From kong/clustering/services/sync/rpc.lua:221-230
local function lmdb_update(db, t, delta, is_full_sync)
  local delta_type = delta.type
  local delta_entity = delta.entity
  -- logic for inserting or deleting entities for the transaction
end
```

Sources: [kong/clustering/services/sync/validate.lua:32-121](), [kong/clustering/services/sync/rpc.lua:221-230]()

## CP Hooks and Change Detection

The CP monitors database changes to trigger sync events across the cluster. This is handled by `kong/clustering/services/sync/hooks.lua`.

### DAO Hooks
The system registers hooks for `insert`, `update`, and `delete` operations on all entities where `db_export` is enabled [kong/clustering/services/sync/hooks.lua:99-191]().

-   **Pre-hook**: Begins a sync strategy transaction [kong/clustering/services/sync/hooks.lua:115]().
-   **Post-hook**: Commits the transaction and records a new delta version [kong/clustering/services/sync/hooks.lua:78-95]().
-   **Notification**: After a change, `notify_all_nodes()` iterates through all DPs with the `kong.sync.v2` capability and sends a `notify_new_version` RPC call [kong/clustering/services/sync/hooks.lua:54-75]().

Sources: [kong/clustering/services/sync/hooks.lua:54-75](), [kong/clustering/services/sync/hooks.lua:99-191]()

## Cluster State Management

The CP maintains a real-time view of the cluster state by tracking DP metadata in the `clustering_data_planes` table.

| Field | Description | Source |
| :--- | :--- | :--- |
| `config_hash` | The current version of configuration the DP is running. | [kong/clustering/services/sync/rpc.lua:112]() |
| `rpc_capabilities` | List of RPC services supported by the DP. | [kong/clustering/services/sync/rpc.lua:113]() |
| `last_seen` | Timestamp of the last successful RPC interaction. | [kong/clustering/services/sync/rpc.lua:105]() |
| `sync_status` | Status code (e.g., `NORMAL`). | [kong/clustering/services/sync/rpc.lua:111]() |

### Connection Monitoring
The CP uses a "purge delay" (`cluster_data_plane_purge_delay`) to clean up stale DP records. Status updates occur whenever a DP requests a delta [kong/clustering/services/sync/rpc.lua:104-114]().

Sources: [kong/clustering/services/sync/rpc.lua:68-114](), [kong/db/schema/entities/clustering_data_planes.lua:12-52]()

## Error Handling and Feedback

If a DP fails to validate or apply a configuration delta, it sends a `notify_validation_error` back to the CP.

```lua
-- From kong/clustering/services/sync/rpc.lua:195-207
local function notify_error(ver, err_t)
  local msg = {
    version = ver,
    error = err_t,
  }
  local ok, err = kong.rpc:notify("control_plane",
                                  "kong.sync.v2.notify_validation_error",
                                  msg)
end
```

The CP logs these errors for administrative visibility [kong/clustering/services/sync/rpc.lua:74-79]().

Sources: [kong/clustering/services/sync/rpc.lua:74-79](), [kong/clustering/services/sync/rpc.lua:195-207]()

---

# Page: RPC Communication System

# RPC Communication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/clustering/control_plane.lua](kong/clustering/control_plane.lua)
- [kong/clustering/data_plane.lua](kong/clustering/data_plane.lua)
- [kong/clustering/init.lua](kong/clustering/init.lua)
- [kong/clustering/rpc/concentrator.lua](kong/clustering/rpc/concentrator.lua)
- [kong/clustering/rpc/future.lua](kong/clustering/rpc/future.lua)
- [kong/clustering/rpc/json_rpc_v2.lua](kong/clustering/rpc/json_rpc_v2.lua)
- [kong/clustering/rpc/manager.lua](kong/clustering/rpc/manager.lua)
- [kong/clustering/rpc/socket.lua](kong/clustering/rpc/socket.lua)
- [kong/clustering/services/sync/init.lua](kong/clustering/services/sync/init.lua)
- [kong/clustering/services/sync/validate.lua](kong/clustering/services/sync/validate.lua)
- [kong/clustering/utils.lua](kong/clustering/utils.lua)
- [spec/01-unit/19-hybrid/04-validate_deltas_spec.lua](spec/01-unit/19-hybrid/04-validate_deltas_spec.lua)
- [spec/02-integration/01-helpers/05-rpc-mock_spec.lua](spec/02-integration/01-helpers/05-rpc-mock_spec.lua)
- [spec/02-integration/18-hybrid_rpc/01-rpc_spec.lua](spec/02-integration/18-hybrid_rpc/01-rpc_spec.lua)
- [spec/02-integration/18-hybrid_rpc/04-concentrator_spec.lua](spec/02-integration/18-hybrid_rpc/04-concentrator_spec.lua)
- [spec/02-integration/18-hybrid_rpc/05-sync-rpc_spec.lua](spec/02-integration/18-hybrid_rpc/05-sync-rpc_spec.lua)
- [spec/02-integration/18-hybrid_rpc/07-notification_spec.lua](spec/02-integration/18-hybrid_rpc/07-notification_spec.lua)
- [spec/02-integration/18-hybrid_rpc/08-sync_v2_get_delta_spec.lua](spec/02-integration/18-hybrid_rpc/08-sync_v2_get_delta_spec.lua)
- [spec/02-integration/18-hybrid_rpc/09-notify_new_version_spec.lua](spec/02-integration/18-hybrid_rpc/09-notify_new_version_spec.lua)
- [spec/02-integration/18-hybrid_rpc/10-validate_deltas_spec.lua](spec/02-integration/18-hybrid_rpc/10-validate_deltas_spec.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-concentrator-test/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-concentrator-test/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-concentrator-test/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-concentrator-test/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-debug/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-debug/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-debug/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-debug/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-get-delta-test/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-get-delta-test/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-get-delta-test/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-get-delta-test/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-hello-test/api.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-hello-test/api.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-hello-test/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-hello-test/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-hello-test/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-hello-test/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-notification-test/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-notification-test/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-notification-test/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-notification-test/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-notify-new-version-test/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-notify-new-version-test/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-notify-new-version-test/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-notify-new-version-test/schema.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-validation-test/handler.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-validation-test/handler.lua)
- [spec/fixtures/custom_plugins/kong/plugins/rpc-validation-test/schema.lua](spec/fixtures/custom_plugins/kong/plugins/rpc-validation-test/schema.lua)
- [spec/helpers/rpc_mock/cp.lua](spec/helpers/rpc_mock/cp.lua)
- [spec/helpers/rpc_mock/default.lua](spec/helpers/rpc_mock/default.lua)
- [spec/helpers/rpc_mock/dp.lua](spec/helpers/rpc_mock/dp.lua)
- [spec/helpers/rpc_mock/readme.md](spec/helpers/rpc_mock/readme.md)

</details>



## Purpose and Scope

The RPC Communication System provides advanced bidirectional communication capabilities for Kong's hybrid mode deployments, implementing the sync v2 protocol. This system enables real-time configuration synchronization and remote procedure calls between Control Plane (CP) and Data Plane (DP) nodes using JSON-RPC 2.0 over WebSocket connections.

This document covers the RPC sync v2 implementation and clustering protocols. For information about the overall hybrid mode architecture, see [Control Plane and Data Plane Architecture](#7.1). For WebSocket-based configuration synchronization (sync v1), see [Configuration Synchronization](#7.2).

## RPC Architecture Overview

The RPC system consists of three primary architectural layers that handle different aspects of remote communication:

```mermaid
graph TB
    subgraph "Control Plane"
        CPManager["kong.clustering.rpc.manager<br/>(Control Plane)"]
        CPConcentrator["kong.clustering.rpc.concentrator<br/>(Multi-node Router)"]
        CPSocket1["kong.clustering.rpc.socket<br/>(WebSocket Wrapper)"]
        CPSocket2["kong.clustering.rpc.socket<br/>(WebSocket Wrapper)"]
        CPDB[("PostgreSQL<br/>clustering_rpc_requests")]
    end
    
    subgraph "Data Plane 1"
        DP1Manager["kong.clustering.rpc.manager<br/>(Data Plane)"]
        DP1Socket["kong.clustering.rpc.socket<br/>(WebSocket Wrapper)"]
        DP1Sync["kong.clustering.services.sync.rpc<br/>(Sync Handler)"]
    end
    
    subgraph "Data Plane 2"
        DP2Manager["kong.clustering.rpc.manager<br/>(Data Plane)"]
        DP2Socket["kong.clustering.rpc.socket<br/>(WebSocket Wrapper)"]
        DP2Sync["kong.clustering.services.sync.rpc<br/>(Sync Handler)"]
    end
    
    CPManager --> CPConcentrator
    CPManager --> CPSocket1
    CPManager --> CPSocket2
    CPConcentrator --> CPDB
    
    DP1Manager --> DP1Socket
    DP1Manager --> DP1Sync
    DP2Manager --> DP2Socket
    DP2Manager --> DP2Sync
    
    CPSocket1 -.->|"WebSocket<br/>JSON-RPC 2.0"| DP1Socket
    CPSocket2 -.->|"WebSocket<br/>JSON-RPC 2.0"| DP2Socket
    CPConcentrator -.->|"Database Events"| DP1Socket
    CPConcentrator -.->|"Database Events"| DP2Socket
```

**RPC Manager Layer**: Orchestrates connections, capability negotiation, and routing decisions between direct WebSocket connections and database-mediated concentrator routing.

**Communication Layer**: Handles WebSocket connections, JSON-RPC 2.0 protocol implementation, and message serialization with Snappy compression.

**Synchronization Layer**: Implements configuration delta propagation, version management, and LMDB transaction handling for sync v2 protocol.

Sources: [kong/clustering/rpc/manager.lua:1-86](), [kong/clustering/rpc/socket.lua:1-57](), [kong/clustering/services/sync/init.lua:1-40]()

## Core Components

### RPC Manager

The `rpc.manager` serves as the central coordination point for all RPC operations. It is instantiated during worker initialization via `kong.clustering.rpc.manager.new(conf, node_id)`.

```mermaid
graph TB
    subgraph "Manager Responsibilities"
        ConnMgmt["Connection Management<br/>clients[node_id]"]
        CapNeg["Capability Negotiation<br/>client_capabilities"]
        Routing["Call Routing<br/>local vs concentrator"]
        MetaHandling["Metadata Handling<br/>kong.meta.v1.hello"]
    end
    
    subgraph "Connection Types"
        DirectConn["Direct WebSocket<br/>_local_call()"]
        ConcentratorConn["Concentrator Routing<br/>Database-mediated"]
    end
    
    subgraph "Client Information"
        NodeInfo["client_info[node_id]<br/>ip, version, labels"]
        Capabilities["client_capabilities[node_id]<br/>set, list"]
    end
    
    ConnMgmt --> DirectConn
    ConnMgmt --> ConcentratorConn
    CapNeg --> Capabilities
    CapNeg --> NodeInfo
    Routing --> DirectConn
    Routing --> ConcentratorConn
```

The manager maintains connection state through `clients[node_id]` mappings [kong/clustering/rpc/manager.lua:66-68]() and performs intelligent routing based on node availability and capabilities via `_find_node_and_check_capability` [kong/clustering/rpc/manager.lua:133-164]().

Sources: [kong/clustering/rpc/manager.lua:63-86](), [kong/clustering/rpc/manager.lua:133-164](), [kong/clustering/rpc/manager.lua:433-491]()

### Socket Wrapper

The `rpc.socket` provides WebSocket abstraction with JSON-RPC 2.0 protocol handling. It wraps the `resty.websocket` object and manages the lifecycle of the connection.

| Component | Responsibility | Implementation |
|-----------|---------------|----------------|
| Read Thread | Message reception and parsing | [kong/clustering/rpc/socket.lua:247-252]() |
| Write Thread | Message transmission and batching | [kong/clustering/rpc/socket.lua:361-365]() |
| Interest Registry | Response callback mapping | [kong/clustering/rpc/socket.lua:225-239]() |
| Queue Management | Outgoing message buffering | [kong/clustering/rpc/socket.lua:68-88]() |

The socket implements bidirectional communication with automatic ping/pong handling and supports both single and batch RPC operations via `process_rpc_msg` [kong/clustering/rpc/socket.lua:133-242]().

Sources: [kong/clustering/rpc/socket.lua:46-57](), [kong/clustering/rpc/socket.lua:133-242](), [kong/clustering/rpc/socket.lua:245-439]()

### Concentrator

The `rpc.concentrator` enables database-mediated communication for scenarios where direct WebSocket connections are not available, typically when the target DP is connected to a different CP worker or node.

```mermaid
graph TB
    subgraph "Concentrator Architecture"
        EventLoop["Event Loop<br/>_event_loop()"]
        SubUnsub["Subscription Queue<br/>sub_unsub"]
        Interest["Interest Registry<br/>interest[id]"]
        WorkerID["Worker Identification<br/>UUID-based"]
    end
    
    subgraph "Database Tables"
        RPCRequests[("clustering_rpc_requests<br/>node_id, reply_to, payload")]
        PGNotify[("PostgreSQL NOTIFY/LISTEN<br/>rpc:req:<node_id>")]
    end
    
    subgraph "Communication Channels"
        RequestChan["Request Channel<br/>rpc:req:<node_id>"]
        ResponseChan["Response Channel<br/>rpc:resp:<worker_uuid>"]
    end
    
    EventLoop --> SubUnsub
    EventLoop --> Interest
    EventLoop --> RPCRequests
    SubUnsub --> PGNotify
    RPCRequests --> RequestChan
    Interest --> ResponseChan
```

The concentrator uses PostgreSQL's LISTEN/NOTIFY mechanism to route RPC calls through the database when direct connections are unavailable [kong/clustering/rpc/manager.lua:147-150]().

Sources: [kong/clustering/rpc/manager.lua:80-83](), [kong/clustering/rpc/manager.lua:143-164]()

## Communication Protocols

### JSON-RPC 2.0 Implementation

Kong implements a complete JSON-RPC 2.0 protocol [kong/clustering/rpc/json_rpc_v2.lua](). The `rpc.socket` processes these frames, identifying whether they are calls, notifications, or responses.

```mermaid
graph LR
    subgraph "Request Message"
        ReqJSON["jsonrpc: '2.0'<br/>method: string<br/>params: array<br/>id: number"]
    end
    
    subgraph "Response Message"  
        RespJSON["jsonrpc: '2.0'<br/>result: any<br/>id: number"]
    end
    
    subgraph "Error Message"
        ErrorJSON["jsonrpc: '2.0'<br/>error: object<br/>id: number"]
    end
    
    subgraph "Notification"
        NotifyJSON["jsonrpc: '2.0'<br/>method: string<br/>params: array"]
    end
    
    ReqJSON --> RespJSON
    ReqJSON --> ErrorJSON
    ReqJSON -.->|"no response"| NotifyJSON
```

| Error Code | Meaning | Usage |
|------------|---------|-------|
| -32700 | Parse Error | Malformed JSON |
| -32600 | Invalid Request | Missing required fields |
| -32601 | Method Not Found | Unknown RPC method [kong/clustering/rpc/socket.lua:164]() |
| -32603 | Internal Error | Server-side processing error [kong/clustering/rpc/socket.lua:201]() |
| -32000 | Server Error | Application-specific error [kong/clustering/rpc/socket.lua:105]() |

Sources: [kong/clustering/rpc/socket.lua:133-242](), [kong/clustering/rpc/json_rpc_v2.lua:1-50]()

### Capability Negotiation

During the initial handshake, DP and CP negotiate supported features. The DP sends its capability list (e.g., `kong.sync.v2`) in the `kong.meta.v1.hello` call [kong/clustering/rpc/manager.lua:226-230]().

```mermaid
sequenceDiagram
    participant DP as "Data Plane"
    participant CP as "Control Plane"
    
    DP->>CP: WebSocket Connect
    Note over DP,CP: Sec-WebSocket-Protocol: kong.meta.v1
    
    CP->>DP: Protocol Selection
    Note over DP,CP: Sec-WebSocket-Protocol: kong.meta.v1
    
    DP->>CP: kong.meta.v1.hello
    Note over DP: rpc_capabilities<br/>rpc_frame_encodings<br/>kong_version, kong_node_id
    
    CP->>DP: Capability Response  
    Note over CP: rpc_capabilities<br/>rpc_frame_encoding: x-snappy-framed
    
    Note over DP,CP: Connection Established<br/>RPC Ready
```

The CP records these capabilities in the `clustering_data_planes` table to allow the concentrator to route calls appropriately [kong/clustering/rpc/manager.lua:195-205]().

Sources: [kong/clustering/rpc/manager.lua:213-240](), [kong/clustering/rpc/manager.lua:169-209](), [kong/clustering/data_plane.lua:107-136]()

## Synchronization Flow

### Sync v2 Protocol Implementation

The RPC-based sync v2 protocol provides improvements over WebSocket sync v1 by using incremental deltas and explicit versioning. The DP registers for the `clustering:jsonrpc` "connected" event to initiate sync [kong/clustering/services/sync/init.lua:64-87]().

```mermaid
graph TB
    subgraph "Sync v2 Flow"
        NotifyVersion["kong.sync.v2.notify_new_version<br/>CP → DP notification"]
        GetDelta["kong.sync.v2.get_delta<br/>DP → CP request"]
        ApplyDeltas["Delta Application<br/>LMDB transaction"]
        StatusUpdate["Status Update<br/>DP → CP notification"]
    end
    
    subgraph "Version Management"
        CPVersion["Control Plane<br/>latest_version"]
        DPVersion["Data Plane<br/>current_version"]
        VersionCheck{"version comparison"}
    end
    
    subgraph "Delta Processing"
        FullSync["Full Sync<br/>full_sync: true"]
        IncrementalSync["Incremental Sync<br/>deltas array"]
        LMDBCommit["LMDB Commit<br/>t:commit()"]
    end
    
    NotifyVersion --> GetDelta
    GetDelta --> CPVersion
    DPVersion --> VersionCheck
    VersionCheck -->|"version mismatch"| FullSync
    VersionCheck -->|"version match"| IncrementalSync
    FullSync --> ApplyDeltas
    IncrementalSync --> ApplyDeltas
    ApplyDeltas --> LMDBCommit
    LMDBCommit --> StatusUpdate
```

### Delta Validation

Before applying deltas, the DP validates them using `kong.clustering.services.sync.validate.validate_deltas` [kong/clustering/services/sync/validate.lua:32-121](). This ensures schema compliance and workspace integrity.

| Validation Check | Purpose |
|------------------|---------|
| Workspace ID | Ensures entity belongs to a valid workspace [validate.lua:49-55]() |
| Schema Validation | Validates entity fields against DAO schemas [validate.lua:65-78]() |
| Reference Sync | Validates foreign key relationships [validate.lua:99-107]() |

Sources: [kong/clustering/services/sync/validate.lua:32-121](), [kong/clustering/services/sync/init.lua:64-93](), [spec/01-unit/19-hybrid/04-validate_deltas_spec.lua:88-118]()

## Database Integration

### Strategy and Hooks

The sync system uses database strategies (primarily PostgreSQL) to track configuration versions. On the CP, DAO hooks are registered to detect changes and notify Data Planes.

| Hook Component | Role |
|----------------|------|
| `register_dao_hooks` | Attaches hooks to all managed DAOs [kong/clustering/services/sync/init.lua:35]() |
| `notify_all_nodes` | Triggers a version notification to all DPs [kong/clustering/services/sync/init.lua:49]() |
| `clustering_push_config` | Worker event handler for config propagation [kong/clustering/services/sync/init.lua:48]() |

Sources: [kong/clustering/services/sync/init.lua:14-38](), [kong/clustering/services/sync/init.lua:41-54](), [kong/clustering/control_plane.lua:166-184]()

### RPC Request Persistence

When a call is routed via the concentrator, the CP writes the request to the database. Other CP workers listen for these requests and forward them to locally connected DPs.

| Field | Description |
|-------|-------------|
| `node_id` | Target DP node ID [kong/clustering/rpc/manager.lua:90]() |
| `rpc_capabilities` | List of supported RPC methods [kong/clustering/rpc/manager.lua:204]() |
| `last_seen` | Heartbeat timestamp for node liveness [kong/clustering/rpc/manager.lua:196]() |

Sources: [kong/clustering/rpc/manager.lua:147-164](), [kong/clustering/rpc/manager.lua:169-209]()

---

# Page: Development and Operations

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.busted](.busted)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.editorconfig](.editorconfig)
- [.github/matrix-commitly.yml](.github/matrix-commitly.yml)
- [.github/matrix-full.yml](.github/matrix-full.yml)
- [.github/workflows/autodocs.yml](.github/workflows/autodocs.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/buildifier.yml](.github/workflows/buildifier.yml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/upgrade-tests.yml](.github/workflows/upgrade-tests.yml)
- [.gitignore](.gitignore)
- [.luacheckrc](.luacheckrc)
- [BUILD.bazel](BUILD.bazel)
- [DEVELOPER.md](DEVELOPER.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [build/README.md](build/README.md)
- [build/nfpm/rules.bzl](build/nfpm/rules.bzl)
- [build/package/nfpm.yaml](build/package/nfpm.yaml)
- [scripts/explain_manifest/config.py](scripts/explain_manifest/config.py)
- [scripts/release-kong.sh](scripts/release-kong.sh)
- [spec/02-integration/05-proxy/27-unbuffered_spec.lua](spec/02-integration/05-proxy/27-unbuffered_spec.lua)

</details>



This page covers Kong Gateway's development workflow, build system, testing infrastructure, and operational tooling. It provides guidance for contributors on setting up development environments, running tests, and understanding the automated build and release processes.

For information about Kong's runtime architecture and request processing, see [Architecture and Core Components](#2). For details about the Kong CLI usage in production deployments, see [Command Line Interface](#8.4).

## Development Environment Overview

Kong Gateway uses a hybrid build system combining Bazel for dependency management and compilation with Make for developer convenience. The development environment supports local development with hot reloading, comprehensive testing, and integration with external services.

```mermaid
graph TB
    subgraph "Development Environment"
        ["make dev"]
        ["bazel build //build:kong"]
        ["install-dev-rocks"]
        ["install-rust-toolchain"]
    end
    
    subgraph "Build Artifacts"
        ["kong-dev-venv.sh"]
        ["bazel-bin/build/kong-dev/openresty"]
        ["Dev Rocks: busted, luacheck, ldoc"]
        ["bin/grpcurl, bin/h2client"]
    end
    
    subgraph "Configuration Files"
        [".luacheckrc"]
        [".busted"]
        [".editorconfig"] 
        [".gitignore"]
    end
    
    ["make dev"] --> ["install-dev-rocks"]
    ["make dev"] --> ["install-rust-toolchain"]
    ["make dev"] --> ["bin/grpcurl, bin/h2client"]
    ["bazel build //build:kong"] --> ["kong-dev-venv.sh"]
    ["bazel build //build:kong"] --> ["bazel-bin/build/kong-dev/openresty"]
    ["install-dev-rocks"] --> ["Dev Rocks: busted, luacheck, ldoc"]
    
    [".luacheckrc"] --> "Lua Code Linting"
    [".busted"] --> "Test Configuration"
    [".editorconfig"] --> "Code Formatting"
    [".gitignore"] --> "Version Control"
```

Sources: [Makefile:1-221](), [.luacheckrc:1-77](), [.gitignore:1-48](), [DEVELOPER.md:2-19]()

## Build System Architecture

Kong uses Bazel as the primary build system with Make providing developer-friendly targets. The build process manages OpenResty compilation, Lua dependency installation, and external tool setup. For details, see [Development Workflow and Build System](#8.1).

```mermaid
graph TB
    subgraph "Make Targets"
        ["make dev"]
        ["make test"]
        ["make lint"]
        ["make build-release"]
        ["make package/deb"]
        ["make package/rpm"]
    end
    
    subgraph "Bazel Build System"
        ["check-bazel"]
        ["bazel build //build:kong"]
        ["bazel build //build:venv"]
        ["bazel build //build:install-openresty"]
        ["bazel build --config release"]
    end
    
    subgraph "External Dependencies"
        ["bin/bazel"]
        ["bin/grpcurl"]
        ["bin/h2client"]
        ["Rust Toolchain"]
    end
    
    subgraph "Generated Artifacts"
        ["kong executable"]
        ["kong-dev-venv.sh"]
        ["kong.deb"]
        ["kong.rpm"]
    end
    
    ["make dev"] --> ["check-bazel"]
    ["make dev"] --> ["bin/grpcurl"]
    ["make dev"] --> ["bin/h2client"]
    ["make dev"] --> ["Rust Toolchain"]
    
    ["check-bazel"] --> ["bin/bazel"]
    ["bazel build //build:kong"] --> ["kong executable"]
    ["bazel build //build:venv"] --> ["kong-dev-venv.sh"]
    ["bazel build //build:install-openresty"] --> "OpenResty Installation"
    
    ["make build-release"] --> ["bazel build --config release"]
    ["make package/deb"] --> ["kong.deb"]
    ["make package/rpm"] --> ["kong.rpm"]
```

Sources: [Makefile:39-221](), [Makefile:59-72](), [Makefile:86-110](), [Makefile:127-137](), [build/README.md:1-173]()

## Testing Framework Infrastructure

Kong's testing infrastructure is built around the Busted testing framework with extensive helper utilities for setting up test environments and managing databases. For details, see [Testing Framework and Utilities](#8.2).

```mermaid
graph TB
    subgraph "Test Framework Core"
        ["bin/busted"]
        ["spec/helpers.lua"]
        ["spec/kong_tests.conf"]
    end
    
    subgraph "Test Helper Modules"
        ["spec.internal.db"]
        ["spec.internal.client"]
        ["spec.internal.shell"]
    end
    
    subgraph "Test Utilities"
        ["get_db_utils()"]
        ["proxy_client()"]
        ["admin_client()"]
        ["start_kong()"]
        ["stop_kong()"]
    end
    
    subgraph "Test Categories"
        ["spec/01-unit/"]
        ["spec/02-integration/"]
        ["spec/03-plugins/"]
    end
    
    ["bin/busted"] --> ["spec/helpers.lua"]
    ["spec/helpers.lua"] --> ["spec.internal.db"]
    ["spec/helpers.lua"] --> ["spec.internal.client"]
    ["spec/helpers.lua"] --> ["spec.internal.shell"]
    
    ["spec.internal.db"] --> ["get_db_utils()"]
    ["spec.internal.client"] --> ["proxy_client()"]
    ["spec.internal.client"] --> ["admin_client()"]
    ["spec.internal.shell"] --> ["start_kong()"]
    ["spec.internal.shell"] --> ["stop_kong()"]
```

Sources: [Makefile:160-171](), [.luacheckrc:66-77](), [DEVELOPER.md:48-64]()

## CI/CD Pipeline and Release Process

Kong utilizes GitHub Actions for automated testing, packaging, and releases across multiple operating systems and architectures. For details, see [CI/CD Pipeline and Release Process](#8.3).

| Workflow | Purpose | Trigger |
|----------|---------|---------|
| `Package & Release` | Builds official packages and Docker images | Schedule, Tag, Dispatch |
| `Build & Test` | PR validation, linting, and functional tests | Pull Request, Push |
| `Performance Test` | RPS, latency, and flamegraph benchmarks | Schedule, PR Comment |
| `Upgrade Tests` | Validates migration paths between versions | PR (migration files) |

Sources: [.github/workflows/release.yml:1-30](), [.github/workflows/build_and_test.yml:1-30](), [.github/workflows/perf.yml:1-10](), [.github/workflows/upgrade-tests.yml:1-20]()

## Command Line Interface

The Kong CLI is the primary interface for managing the gateway's lifecycle, from initialization to configuration validation. For details, see [Command Line Interface](#8.4).

| Command | Role | Source Pointer |
|---------|------|----------------|
| `kong start` | Starts Kong processes | `bin/kong` |
| `kong stop` | Gracefully stops Kong | `bin/kong` |
| `kong reload` | Reloads Nginx configuration | `bin/kong` |
| `kong health` | Checks node health | `bin/kong-health` |

Sources: [Makefile:5](), [README.md:45-47]()

## Code Quality and Linting

Kong enforces code quality through automated linting and formatting rules.

```mermaid
graph TB
    subgraph "Luacheck Configuration"
        [".luacheckrc"]
        ["std = 'ngx_lua'"]
        ["globals: _KONG, kong, ngx.IS_CLI"]
        ["ignore: whitespace warnings"]
    end
    
    subgraph "Lint Targets"
        ["make lint"]
        ["luacheck -q ."]
        ["grep #only|#o spec"]
    end
    
    [".luacheckrc"] --> ["std = 'ngx_lua'"]
    [".luacheckrc"] --> ["globals: _KONG, kong, ngx.IS_CLI"]
    ["make lint"] --> ["luacheck -q ."]
    ["make lint"] --> ["grep #only|#o spec"]
```

Sources: [.luacheckrc:1-77](), [Makefile:152-155]()

## External Tool Integration

Kong's development environment integrates several external tools for enhanced development and testing capabilities.

| Tool | Version | Purpose |
|------|---------|---------|
| Bazelisk | 1.25.0 | Bazel version management |
| grpcurl | 1.8.5 | gRPC testing utility |
| h2client | 0.4.4 | HTTP/2 testing client |
| Rust Toolchain | stable | Rust/WASM development |

Sources: [Makefile:44-49](), [Makefile:59-83]()

## Development Rock Dependencies

Kong's development environment includes several Lua rocks that provide testing, documentation, and code quality tools.

```mermaid
graph TB
    subgraph "Development Rocks"
        ["DEV_ROCKS"]
        ["busted 2.2.0"]
        ["luacheck 1.2.0"]
        ["ldoc 1.5.0"]
        ["luacov 0.16.0"]
    end
    
    subgraph "Installation"
        ["install-dev-rocks"]
        ["luarocks install"]
    end
    
    ["DEV_ROCKS"] --> ["busted 2.2.0"]
    ["DEV_ROCKS"] --> ["luacheck 1.2.0"]
    ["DEV_ROCKS"] --> ["ldoc 1.5.0"]
    ["DEV_ROCKS"] --> ["luacov 0.16.0"]
    ["install-dev-rocks"] --> ["luarocks install"]
```

Sources: [Makefile:4](), [Makefile:112-123](), [Makefile:204-215]()

---

# Page: Development Workflow and Build System

# Development Workflow and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [.busted](.busted)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.editorconfig](.editorconfig)
- [.github/matrix-commitly.yml](.github/matrix-commitly.yml)
- [.github/matrix-full.yml](.github/matrix-full.yml)
- [.github/workflows/autodocs.yml](.github/workflows/autodocs.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/buildifier.yml](.github/workflows/buildifier.yml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/upgrade-tests.yml](.github/workflows/upgrade-tests.yml)
- [.gitignore](.gitignore)
- [.luacheckrc](.luacheckrc)
- [BUILD.bazel](BUILD.bazel)
- [DEVELOPER.md](DEVELOPER.md)
- [LICENSE](LICENSE)
- [MODULE.bazel](MODULE.bazel)
- [Makefile](Makefile)
- [README.md](README.md)
- [build/BUILD.bazel](build/BUILD.bazel)
- [build/README.md](build/README.md)
- [build/build_system.bzl](build/build_system.bzl)
- [build/cross_deps/libxcrypt/BUILD.libxcrypt.bazel](build/cross_deps/libxcrypt/BUILD.libxcrypt.bazel)
- [build/cross_deps/libyaml/BUILD.libyaml.bazel](build/cross_deps/libyaml/BUILD.libyaml.bazel)
- [build/kong_bindings.bzl](build/kong_bindings.bzl)
- [build/libexpat/BUILD.libexpat.bazel](build/libexpat/BUILD.libexpat.bazel)
- [build/luarocks/BUILD.luarocks.bazel](build/luarocks/BUILD.luarocks.bazel)
- [build/luarocks/lua/BUILD.bazel](build/luarocks/lua/BUILD.bazel)
- [build/luarocks/lua/BUILD.lua.bazel](build/luarocks/lua/BUILD.lua.bazel)
- [build/luarocks/lua/lua_repositories.bzl](build/luarocks/lua/lua_repositories.bzl)
- [build/luarocks/lua/patches/lua-cross.patch](build/luarocks/lua/patches/lua-cross.patch)
- [build/luarocks/luarocks_repositories.bzl](build/luarocks/luarocks_repositories.bzl)
- [build/luarocks/templates/luarocks_exec.sh](build/luarocks/templates/luarocks_exec.sh)
- [build/luarocks/templates/luarocks_target.sh](build/luarocks/templates/luarocks_target.sh)
- [build/nfpm/rules.bzl](build/nfpm/rules.bzl)
- [build/openresty/BUILD.bazel](build/openresty/BUILD.bazel)
- [build/openresty/BUILD.openresty.bazel](build/openresty/BUILD.openresty.bazel)
- [build/openresty/atc_router/atc_router_repositories.bzl](build/openresty/atc_router/atc_router_repositories.bzl)
- [build/openresty/brotli/BUILD.bazel](build/openresty/brotli/BUILD.bazel)
- [build/openresty/brotli/brotli_repositories.bzl](build/openresty/brotli/brotli_repositories.bzl)
- [build/openresty/openssl/openssl.bzl](build/openresty/openssl/openssl.bzl)
- [build/openresty/repositories.bzl](build/openresty/repositories.bzl)
- [build/openresty/snappy/BUILD.bazel](build/openresty/snappy/BUILD.bazel)
- [build/openresty/snappy/snappy_repositories.bzl](build/openresty/snappy/snappy_repositories.bzl)
- [build/package/nfpm.yaml](build/package/nfpm.yaml)
- [build/platforms/distro/BUILD](build/platforms/distro/BUILD)
- [build/repositories.bzl](build/repositories.bzl)
- [build/templates/venv-commons](build/templates/venv-commons)
- [build/templates/venv.fish](build/templates/venv.fish)
- [build/templates/venv.sh](build/templates/venv.sh)
- [build/toolchain/BUILD](build/toolchain/BUILD)
- [build/toolchain/bindings.bzl](build/toolchain/bindings.bzl)
- [build/toolchain/cc_toolchain_config.bzl](build/toolchain/cc_toolchain_config.bzl)
- [build/toolchain/managed_toolchain.bzl](build/toolchain/managed_toolchain.bzl)
- [build/toolchain/repositories.bzl](build/toolchain/repositories.bzl)
- [kong/clustering/rpc/callbacks.lua](kong/clustering/rpc/callbacks.lua)
- [kong/plugins/zipkin/README.md](kong/plugins/zipkin/README.md)
- [scripts/dependency_services/00-create-pg-db.sh](scripts/dependency_services/00-create-pg-db.sh)
- [scripts/dependency_services/common.sh](scripts/dependency_services/common.sh)
- [scripts/dependency_services/docker-compose-test-services.yml](scripts/dependency_services/docker-compose-test-services.yml)
- [scripts/dependency_services/up.fish](scripts/dependency_services/up.fish)
- [scripts/dependency_services/up.sh](scripts/dependency_services/up.sh)
- [scripts/explain_manifest/config.py](scripts/explain_manifest/config.py)
- [scripts/release-kong.sh](scripts/release-kong.sh)
- [spec/02-integration/05-proxy/27-unbuffered_spec.lua](spec/02-integration/05-proxy/27-unbuffered_spec.lua)

</details>



This document covers Kong Gateway's development workflow, build system architecture, and associated tooling. It explains how developers set up local environments, build the codebase, run tests, and contribute to the project through the CI/CD pipeline.

For information about Kong's core runtime architecture, see [Architecture and Core Components](#2). For details about specific testing frameworks and utilities, see [Testing Framework and Utilities](#8.2). For CI/CD pipeline specifics and release processes, see [CI/CD Pipeline and Release Process](#8.3).

## Build System Architecture

Kong Gateway uses **Bazel** as its primary build system, with a **Makefile** wrapper that provides convenient commands for common development tasks. The build system supports cross-platform compilation, multiple package formats, and both development and production builds.

### Bazel-Based Build Architecture

The build system is designed to handle complex dependencies including OpenResty, LuaJIT, and various native C libraries.

| Component | Role | Source |
|-----------|------|--------|
| `Makefile` | High-level entry points for developers | [Makefile:1-221]() |
| `BUILD.bazel` | Core build targets for the gateway | [build/BUILD.bazel:1-339]() |
| `WORKSPACE` / `MODULE.bazel` | External dependency management | [.gitignore:45-46]() |
| `.bazelrc` | Build flags and configuration profiles | [.bazelrc]() |

**Build Data Flow:**

```mermaid
flowchart TD
    Developer["Developer"] --> MakeTargets["make dev, make build-kong"]
    MakeTargets --> BazelCommands["bazel build //build:kong"]
    
    BazelCommands --> BuildTargets["Build Targets"]
    BuildTargets --> KongBuild["//build:kong"]
    BuildTargets --> VenvBuild["//build:venv"] 
    BuildTargets --> PackageBuild["//build:package"]
    
    KongBuild --> Dependencies["Dependencies"]
    Dependencies --> OpenResty["OpenResty + LuaJIT"]
    Dependencies --> LuaRocks["LuaRocks + Lua Libraries"]
    Dependencies --> NativeLibs["Native Libraries (OpenSSL, etc.)"]
    
    VenvBuild --> DevEnvironment["Development Environment"]
    DevEnvironment --> DevRocks["Development Dependencies"]
    DevEnvironment --> TestingTools["busted, luacheck, grpcurl"]
    
    PackageBuild --> Packages["Package Outputs"]
    Packages --> DebPackage["kong_deb"]
    Packages --> RpmPackage["kong_el8, kong_aws2"]
    
    BuildConfig["build/BUILD.bazel"] --> BazelCommands
    MakefileConfig["Makefile"] --> MakeTargets
    BazelRC[".bazelrc"] --> BazelCommands
```

Sources: [build/BUILD.bazel:245-257](), [Makefile:1-221](), [build/BUILD.bazel:40-61]()

### Core Build Targets and Commands

The build system provides several key entry points:

| Make Target | Bazel Equivalent | Purpose |
|-------------|------------------|---------|
| `make dev` | `bazel build //build:venv` + dev rocks | Full development environment setup [Makefile:125-126]() |
| `make build-kong` | `bazel build //build:kong` | Build Kong runtime dependencies [Makefile:94-95]() |
| `make build-release` | `bazel build //build:kong --config release` | Production build [Makefile:127-129]() |
| `make test` | `$(VENV) $(TEST_CMD) spec/01-unit` | Run unit test suites [Makefile:160-161]() |

**Development Environment Setup:**
The `make dev` target automates the installation of the Rust toolchain, building the Bazel virtual environment, and installing Lua development rocks.

```mermaid
flowchart LR
    MakeDev["make dev"] --> InstallRust["install-rust-toolchain"]
    MakeDev --> BuildVenv["build-venv"]
    MakeDev --> InstallDevRocks["install-dev-rocks"]
    MakeDev --> DownloadTools["bin/grpcurl, bin/h2client"]
    
    BuildVenv --> BazelVenv["bazel build //build:venv"]
    BazelVenv --> VenvScript["bazel-bin/build/kong-dev-venv.sh"]
    
    InstallDevRocks --> DevDependencies["DEV_ROCKS"]
    DevDependencies --> Busted["busted 2.2.0"]
    DevDependencies --> LuaCheck["luacheck 1.2.0"]
    DevDependencies --> LDoc["ldoc 1.5.0"]
    DevDependencies --> LuaCov["luacov 0.16.0"]
```

Sources: [Makefile:125-126](), [Makefile:4](), [Makefile:112-123](), [Makefile:74-84]()

## Development Environment Configuration

### Local Development Setup

Kong provides multiple approaches for setting up a development environment:

**Bazel-Based Development (Recommended):**
1. **Build virtual environment**: `make build-venv` creates the activation script [Makefile:97-102]().
2. **Activate environment**: Source the generated script: `source bazel-bin/build/kong-dev-venv.sh`.
3. **Install development dependencies**: `make install-dev-rocks` uses `luarocks` within the venv to install tools like `busted` [Makefile:112-123]().
4. **Start Kong**: Use the `kong` binary within the venv.

**Manual Build from Source:**
Developers can manually install system dependencies (e.g., `libyaml-dev`, `libprotobuf-dev`) and use the `Makefile` to bootstrap the environment [DEVELOPER.md:90-139]().

### Build System Configuration

The build system uses Bazel feature flags to enable or disable specific components during compilation.

| Flag | Purpose | Source |
|------|---------|--------|
| `--//:debug=true` | Enables LuaJIT assertions and Valgrind support | [build/openresty/BUILD.openresty.bazel:27-41]() |
| `--//:wasmx=true` | Enables WasmX module and filters | [build/BUILD.bazel:186-195]() |
| `--//:simdjson=true` | Enables simdjson FFI bindings | [build/BUILD.bazel:157-163]() |
| `--config release` | Optimizes build for production | [Makefile:129]() |

Sources: [build/openresty/BUILD.openresty.bazel:126-163](), [build/BUILD.bazel:102-164]()

### Cross-Platform Build Support

Kong utilizes Bazel platforms for cross-compilation. Target configurations are defined in the build matrix files.

**Supported Cross-Build Targets:**
- `//:generic-crossbuild-aarch64`: Generic ARM64 Linux [.github/matrix-full.yml:21]()
- `//:rhel9-crossbuild-aarch64`: RHEL 9 ARM64 [.github/matrix-full.yml:57]()
- `//:aws2-crossbuild-x86_64`: Amazon Linux 2 x86_64 [.github/matrix-full.yml:66]()

## CI/CD Integration and Build Pipeline

### GitHub Actions Workflow Architecture

The CI/CD pipeline is split into several functional workflows:
- **Build & Test**: Triggered on PRs and pushes to master to ensure code quality [.github/workflows/build_and_test.yml:1-23]().
- **Package & Release**: Builds official packages and Docker images [.github/workflows/release.yml:1-30]().
- **Performance Test**: Runs RPS and latency benchmarks [.github/workflows/perf.yml:1-8]().

```mermaid
flowchart TD
    Triggers["Trigger Events"] --> PRTrigger["Pull Request"]
    Triggers --> PushTrigger["Push to master"]
    
    PRTrigger --> BuildAndTest[".github/workflows/build_and_test.yml"]
    
    BuildAndTest --> Metadata["Metadata Job"]
    BuildAndTest --> Build["Build Job"]
    BuildAndTest --> Lint["Lint & Doc Tests"]
    BuildAndTest --> Busted["Busted Tests (Parallelized)"]
    
    Metadata --> KongVersion["grep-kong-version.sh"]
    Build --> BazelBuild["make build-kong"]
    
    Busted --> RunnerMatrix["7 Parallel Runners"]
    RunnerMatrix --> Postgres["Service: Postgres 13"]
    RunnerMatrix --> Redis["Service: Redis"]
```

Sources: [.github/workflows/build_and_test.yml:36-40](), [.github/workflows/build_and_test.yml:174-225]()

### Build Matrix Configuration

The release workflow uses a matrix strategy defined in YAML files to build for multiple distributions.

**Full Release Matrix (`.github/matrix-full.yml`):**
- **Ubuntu**: 20.04, 22.04, 24.04 (AMD64/ARM64) [.github/matrix-full.yml:10-31]()
- **Debian**: 11, 12 [.github/matrix-full.yml:34-41]()
- **RHEL/Rocky**: 8, 9 [.github/matrix-full.yml:44-58]()
- **Amazon Linux**: 2, 2023 [.github/matrix-full.yml:61-76]()

## Testing Integration

### Test Scheduling and Execution

To optimize CI time, Kong uses a test scheduler that chunks tests based on historical runtime data.

```mermaid
flowchart TD
    Scheduler["gateway-test-scheduler"] --> Runtimes[".ci/runtimes.json"]
    Scheduler --> Suites[".ci/test_suites.json"]
    
    Scheduler --> Chunks["test-chunk.*.json"]
    Chunks --> Runner1["Runner 1"]
    Chunks --> RunnerN["Runner 7"]
    
    Runner1 --> Busted["bin/busted"]
    Busted --> Unit["spec/01-unit"]
    Busted --> Integration["spec/02-integration"]
    Busted --> Plugins["spec/03-plugins"]
```

Sources: [.github/workflows/build_and_test.yml:144-159](), [Makefile:160-170]()

### Development Testing Commands

| Command | Target Directory | Description |
|---------|------------------|-------------|
| `make test` | `spec/01-unit` | Fast unit tests [Makefile:160-161]() |
| `make test-integration` | `spec/02-integration` | Integration tests requiring services [Makefile:163-164]() |
| `make test-plugins` | `spec/03-plugins` | Tests for bundled plugins [Makefile:166-167]() |
| `make lint` | `.` | Runs `luacheck` and custom grep checks [Makefile:152-155]() |

## Package Building and Release

### Package Generation Pipeline

The build system generates `.deb` and `.rpm` packages using `nfpm`.

```mermaid
flowchart TD
    Bazel["Bazel Build"] --> DebTarget[":kong_deb"]
    Bazel --> RpmTarget[":kong_el8"]
    
    DebTarget --> NFPM["NFPM (package/nfpm.yaml)"]
    RpmTarget --> NFPM
    
    NFPM --> Artifacts["bazel-bin/pkg/"]
    Artifacts --> FinalDeb["kong.amd64.deb"]
    Artifacts --> FinalRpm["kong.el8.amd64.rpm"]
```

Sources: [Makefile:131-137](), [build/BUILD.bazel:7-8](), [.github/matrix-full.yml:121-207]()

### Docker Image Pipeline

Official images are built for multiple architectures and pushed to Docker Hub.

- **Base Images**: Ubuntu, Debian, and RHEL UBI [.github/matrix-full.yml:89-109]()
- **Organization**: `kong` (Official) or `kong-dev` (Pre-release) [.github/workflows/release.yml:35-37]()
- **Platforms**: `linux/amd64`, `linux/arm64` [.github/matrix-full.yml:94]()

## Development Tools and Utilities

### Code Quality and Linting

Kong enforces strict linting rules to maintain the Lua codebase.

- **Luacheck**: Configured in `.luacheckrc` with custom globals like `ngx` and `kong` [.luacheckrc:1-11]().
- **Copyright Check**: Script to ensure license headers are present [Makefile:157-158]().
- **Misspelling Check**: Automated script for spec files [.github/workflows/build_and_test.yml:122-123]().

### Performance Testing

The performance suite measures RPS and latency across different versions.

- **Infrastructure**: Uses Terraform to provision "bring-your-own" (BYO) instances [.github/workflows/perf.yml:196-199]().
- **Suites**:
    - `01-rps`: Measures throughput for baseline and single-route scenarios [.github/workflows/perf.yml:150-153]().
    - `02-flamegraph`: Generates SVG flamegraphs for profiling [.github/workflows/perf.yml:144-148]().

Sources: [.github/workflows/perf.yml:1-208]()

---

# Page: Testing Framework and Utilities

# Testing Framework and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/luacov-stats-aggregator.lua](.ci/luacov-stats-aggregator.lua)
- [.luacov](.luacov)
- [bin/kong-health](bin/kong-health)
- [kong/cmd/utils/kill.lua](kong/cmd/utils/kill.lua)
- [kong/tools/timestamp.lua](kong/tools/timestamp.lua)
- [kong/tools/utils.lua](kong/tools/utils.lua)
- [spec/01-unit/05-utils_spec.lua](spec/01-unit/05-utils_spec.lua)
- [spec/01-unit/06-timestamp_spec.lua](spec/01-unit/06-timestamp_spec.lua)
- [spec/02-integration/01-helpers/03-http_mock_spec.lua](spec/02-integration/01-helpers/03-http_mock_spec.lua)
- [spec/04-perf/01-rps/01-simple_spec.lua](spec/04-perf/01-rps/01-simple_spec.lua)
- [spec/04-perf/01-rps/02-balancer_spec.lua](spec/04-perf/01-rps/02-balancer_spec.lua)
- [spec/04-perf/01-rps/03-plugin_iterator_spec.lua](spec/04-perf/01-rps/03-plugin_iterator_spec.lua)
- [spec/04-perf/01-rps/04-simple_hybrid_spec.lua](spec/04-perf/01-rps/04-simple_hybrid_spec.lua)
- [spec/04-perf/01-rps/05-prometheus.lua](spec/04-perf/01-rps/05-prometheus.lua)
- [spec/04-perf/02-flamegraph/01-simple_spec.lua](spec/04-perf/02-flamegraph/01-simple_spec.lua)
- [spec/04-perf/02-flamegraph/03-plugin_iterator_spec.lua](spec/04-perf/02-flamegraph/03-plugin_iterator_spec.lua)
- [spec/04-perf/02-flamegraph/05-prometheus.lua](spec/04-perf/02-flamegraph/05-prometheus.lua)
- [spec/fixtures/admin_api.lua](spec/fixtures/admin_api.lua)
- [spec/fixtures/blueprints.lua](spec/fixtures/blueprints.lua)
- [spec/helpers.lua](spec/helpers.lua)
- [spec/helpers/http_mock.lua](spec/helpers/http_mock.lua)
- [spec/helpers/http_mock/asserts.lua](spec/helpers/http_mock/asserts.lua)
- [spec/helpers/http_mock/clients.lua](spec/helpers/http_mock/clients.lua)
- [spec/helpers/http_mock/debug_port.lua](spec/helpers/http_mock/debug_port.lua)
- [spec/helpers/http_mock/nginx_instance.lua](spec/helpers/http_mock/nginx_instance.lua)
- [spec/helpers/http_mock/tapping.lua](spec/helpers/http_mock/tapping.lua)
- [spec/helpers/http_mock/template.lua](spec/helpers/http_mock/template.lua)
- [spec/helpers/perf.lua](spec/helpers/perf.lua)
- [spec/helpers/perf/drivers/docker.lua](spec/helpers/perf/drivers/docker.lua)
- [spec/helpers/perf/drivers/terraform.lua](spec/helpers/perf/drivers/terraform.lua)
- [spec/helpers/perf/git.lua](spec/helpers/perf/git.lua)
- [spec/helpers/perf/utils.lua](spec/helpers/perf/utils.lua)
- [spec/renderdocs.sh](spec/renderdocs.sh)
- [t/01-pdk/02-log/01-sanity.t](t/01-pdk/02-log/01-sanity.t)
- [t/01-pdk/05-client/01-get_ip.t](t/01-pdk/05-client/01-get_ip.t)
- [t/01-pdk/05-client/02-get_forwarded_ip.t](t/01-pdk/05-client/02-get_forwarded_ip.t)
- [t/01-pdk/05-client/03-get_port.t](t/01-pdk/05-client/03-get_port.t)
- [t/01-pdk/05-client/04-get_forwarded_port.t](t/01-pdk/05-client/04-get_forwarded_port.t)
- [t/01-pdk/05-client/08-get_protocol.t](t/01-pdk/05-client/08-get_protocol.t)
- [t/01-pdk/10-nginx/01-get_subsystem.t](t/01-pdk/10-nginx/01-get_subsystem.t)
- [t/Util.pm](t/Util.pm)
- [t/pdk.luacov](t/pdk.luacov)

</details>



Kong uses a comprehensive testing framework built around the Busted test framework, with extensive helper utilities, mocking infrastructure, and performance benchmarking tools. This system ensures the reliability and correctness of Kong's codebase through automated validation of functionality and prevention of regressions.

## Purpose and Components

The Kong testing framework provides a complete testing infrastructure including:
- **Busted Test Framework**: Lua-based testing framework with BDD-style syntax.
- **Test Helpers**: Comprehensive utilities in `spec.helpers` for Kong-specific testing [spec/helpers.lua:1-6]().
- **Mocking Utilities**: TCP/UDP/HTTP server mocking and service simulation [spec/helpers.lua:182-206]().
- **Testing Infrastructure**: Database management, Kong instance orchestration, and test configuration [spec/helpers.lua:86-93]().
- **Performance Testing**: Drivers for Docker and Terraform to run benchmarks [spec/helpers/perf.lua:45-72]().

### Testing Framework Architecture

```mermaid
graph TD
    subgraph "Busted Test Framework"
        BustedBin["bin/busted"]
        BustedConfig[".busted<br/>Configuration"]
    end
    
    subgraph "Test Helper Modules"
        SpecHelpers["spec.helpers<br/>(Main Entry Point)"]
        InternalDB["spec.internal.db"]
        InternalServer["spec.internal.server"]
        InternalClient["spec.internal.client"]
        PerfHelpers["spec.helpers.perf"]
    end
    
    subgraph "Test Categories"
        UnitTests["spec/01-unit/"]
        IntegrationTests["spec/02-integration/"] 
        PerfTests["spec/04-perf/"]
    end
    
    subgraph "Testing Infrastructure"
        TestKongInstance["Kong Test Instance"]
        MockServers["Mock Servers<br/>(http_mock)"]
        TestDatabase["kong_tests Database"]
        PerfDrivers["Perf Drivers<br/>(Docker/Terraform)"]
    end
    
    BustedBin --> SpecHelpers
    
    SpecHelpers --> InternalDB
    SpecHelpers --> InternalServer
    SpecHelpers --> InternalClient
    SpecHelpers --> PerfHelpers
    
    UnitTests --> SpecHelpers
    IntegrationTests --> SpecHelpers
    PerfTests --> PerfHelpers
    
    PerfHelpers --> PerfDrivers
    InternalServer --> MockServers
    InternalDB --> TestDatabase
```

Sources: [spec/helpers.lua:17-30](), [spec/helpers/perf.lua:1-12](), [spec/helpers.lua:78-151]()

## Core Testing Utilities: spec/helpers.lua

The heart of Kong's testing framework is the `spec.helpers` module. It reloads internal modules to ensure a clean state when environment or global variables change [spec/helpers.lua:10-30]().

### Key Helper Functions and Constants

The `spec.helpers` module exports utilities organized by functionality:

| Category | Exports | Purpose |
|----------|---------|---------|
| **Database** | `db`, `blueprints`, `bootstrap_database` | Managed DB access and entity generation [spec/helpers.lua:86-90]() |
| **Clients** | `http_client`, `grpc_client`, `http2_client` | Specialized clients for testing Kong endpoints [spec/helpers.lua:144-146]() |
| **Execution** | `execute`, `kong_exec` | Shell and Kong CLI command execution [spec/helpers.lua:139-141]() |
| **Wait/Sync** | `wait_until`, `pwait_until`, `wait_pid` | Polling and process synchronization [spec/helpers.lua:148-150]() |
| **Mocks** | `dns_mock`, `mock_upstream_url` | Network and service simulation [spec/helpers.lua:99-101, 140]() |

### Blueprints and Data Modeling
Kong uses a **Blueprint** system to quickly insert entities into the test database. Blueprints handle default values and sequences (e.g., `upstream-1`, `service-host-2.test`) [spec/fixtures/blueprints.lua:108-115]().

```mermaid
graph LR
    BP["Blueprint:build()"] --> Insert["Blueprint:insert()"]
    Insert --> DAO["DAO:insert()"]
    DAO --> DB[("PostgreSQL / LMDB")]
    
    subgraph "Sequence Generation"
        SNI["sni_seq"]
        SVC["service_host_seq"]
    end
    SNI -.-> BP
    SVC -.-> BP
```

Sources: [spec/fixtures/blueprints.lua:10-22](), [spec/fixtures/blueprints.lua:108-124]()

## Performance Testing Framework

Kong includes a specialized performance testing suite in `spec/helpers/perf.lua`. It supports multiple infrastructure "drivers" to run benchmarks in different environments [spec/helpers/perf.lua:45-72]().

### Performance Drivers
- **Docker Driver**: Runs Kong, Postgres, and Upstream workers as local containers [spec/helpers/perf/drivers/docker.lua:180-200]().
- **Terraform Driver**: Provisions cloud infrastructure (Equinix Metal, AWS, DigitalOcean) for high-scale testing [spec/helpers/perf/drivers/terraform.lua:20-52, 91-102]().

### Performance Test Workflow
Performance tests typically follow a lifecycle of setup, load generation, and result collection:

1. **Setup**: Provision instances via `perf.setup()` [spec/04-perf/01-rps/01-simple_spec.lua:43]().
2. **Configuration**: Start Kong with specific versions/configs using `perf.start_kong()` [spec/04-perf/01-rps/01-simple_spec.lua:111-115]().
3. **Load Generation**: Execute load using tools like `wrk` via `perf.start_load()` [spec/04-perf/01-rps/01-simple_spec.lua:59-65]().
4. **Analysis**: Collect results and generate flamegraphs [spec/helpers/perf.lua:25-30]().

Sources: [spec/helpers/perf.lua:156-183](), [spec/04-perf/01-rps/01-simple_spec.lua:40-75]()

## Unit and Integration Utilities

### General Utilities
The `kong.tools.utils` module aggregates several specialized toolsets used in tests:
- `kong.tools.table`: Table manipulation and merging [kong/tools/utils.lua:22]().
- `kong.tools.uuid`: UUID validation for entity IDs [kong/tools/utils.lua:23](), [spec/01-unit/05-utils_spec.lua:59-79]().
- `kong.tools.timestamp`: High-precision UTC timing [kong/tools/timestamp.lua:1-24]().

### PDK Phase Checking
For testing the Plugin Development Kit (PDK), Kong uses `t/Util.pm` (a Perl module for Test::Nginx integration) to verify that PDK methods are called in valid phases [t/Util.pm:37-41](). The `phase_check_functions` utility executes PDK methods twice—once with phase checking disabled and once enabled—to ensure strict enforcement [t/Util.pm:67-185]().

## Test Execution and Environment

### Environment Variables
Testing behavior is often controlled via environment variables:
- `KONG_PG_PORT`: Custom port for the test database [spec/helpers/perf/drivers/docker.lua:128]().
- `PERF_TEST_DRIVER`: Selects between `docker` or `terraform` [spec/helpers/perf.lua:93]().
- `PERF_TEST_VERSIONS`: A comma-separated list of Kong versions to benchmark [spec/04-perf/01-rps/01-simple_spec.lua:9-12]().

### Wait and Assertion Logic
The `wait_until` function in `spec.helpers` (via `spec.internal.wait`) is critical for handling asynchronous state changes in Nginx [spec/helpers.lua:148](). It polls a predicate function until it returns true or a timeout is reached.

Sources: [spec/helpers.lua:148-150](), [spec/helpers/perf/utils.lua:91-124]()

## Summary of Key Entities

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `spec.helpers` | `spec/helpers.lua` | Primary entry point for all test utilities. |
| `perf` | `spec/helpers/perf.lua` | Controller for performance benchmarking. |
| `Blueprint` | `spec/fixtures/blueprints.lua` | Factory for generating valid Kong entities. |
| `execute` | `spec/helpers/perf/utils.lua` | Wrapper for `ngx.pipe` to run shell commands. |
| `get_timestamps` | `kong/tools/timestamp.lua` | Provides consistent timing for TTL/rate-limiting tests. |

Sources: [spec/helpers.lua:6-30](), [spec/helpers/perf.lua:1-12](), [spec/fixtures/blueprints.lua:6-13](), [spec/helpers/perf/utils.lua:23-83](), [kong/tools/timestamp.lua:46-69]()

---

# Page: CI/CD Pipeline and Release Process

# CI/CD Pipeline and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [.ci/test_suites.json](.ci/test_suites.json)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/matrix-commitly.yml](.github/matrix-commitly.yml)
- [.github/matrix-full.yml](.github/matrix-full.yml)
- [.github/workflows/autodocs.yml](.github/workflows/autodocs.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/buildifier.yml](.github/workflows/buildifier.yml)
- [.github/workflows/changelog-requirement.yml](.github/workflows/changelog-requirement.yml)
- [.github/workflows/changelog-validation.yml](.github/workflows/changelog-validation.yml)
- [.github/workflows/label-check.yml](.github/workflows/label-check.yml)
- [.github/workflows/label-schema.yml](.github/workflows/label-schema.yml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update-test-runtime-statistics.yml](.github/workflows/update-test-runtime-statistics.yml)
- [.github/workflows/upgrade-tests.yml](.github/workflows/upgrade-tests.yml)
- [BUILD.bazel](BUILD.bazel)
- [DEVELOPER.md](DEVELOPER.md)
- [build/README.md](build/README.md)
- [build/dockerfiles/deb.Dockerfile](build/dockerfiles/deb.Dockerfile)
- [build/dockerfiles/rpm.Dockerfile](build/dockerfiles/rpm.Dockerfile)
- [build/luarocks/templates/luarocks_make.sh](build/luarocks/templates/luarocks_make.sh)
- [build/nfpm/repositories.bzl](build/nfpm/repositories.bzl)
- [build/nfpm/rules.bzl](build/nfpm/rules.bzl)
- [build/package/nfpm.yaml](build/package/nfpm.yaml)
- [build/package/postinstall.sh](build/package/postinstall.sh)
- [kong-latest.rockspec](kong-latest.rockspec)
- [kong/cmd/utils/timer.lua](kong/cmd/utils/timer.lua)
- [kong/plugins/standard-webhooks/handler.lua](kong/plugins/standard-webhooks/handler.lua)
- [kong/plugins/standard-webhooks/internal.lua](kong/plugins/standard-webhooks/internal.lua)
- [kong/plugins/standard-webhooks/schema.lua](kong/plugins/standard-webhooks/schema.lua)
- [scripts/explain_manifest/config.py](scripts/explain_manifest/config.py)
- [scripts/explain_manifest/fixtures/amazonlinux-2-amd64.txt](scripts/explain_manifest/fixtures/amazonlinux-2-amd64.txt)
- [scripts/explain_manifest/fixtures/amazonlinux-2023-amd64.txt](scripts/explain_manifest/fixtures/amazonlinux-2023-amd64.txt)
- [scripts/explain_manifest/fixtures/amazonlinux-2023-arm64.txt](scripts/explain_manifest/fixtures/amazonlinux-2023-arm64.txt)
- [scripts/explain_manifest/fixtures/debian-11-amd64.txt](scripts/explain_manifest/fixtures/debian-11-amd64.txt)
- [scripts/explain_manifest/fixtures/debian-12-amd64.txt](scripts/explain_manifest/fixtures/debian-12-amd64.txt)
- [scripts/explain_manifest/fixtures/el8-amd64.txt](scripts/explain_manifest/fixtures/el8-amd64.txt)
- [scripts/explain_manifest/fixtures/el9-amd64.txt](scripts/explain_manifest/fixtures/el9-amd64.txt)
- [scripts/explain_manifest/fixtures/el9-arm64.txt](scripts/explain_manifest/fixtures/el9-arm64.txt)
- [scripts/explain_manifest/fixtures/ubuntu-20.04-amd64.txt](scripts/explain_manifest/fixtures/ubuntu-20.04-amd64.txt)
- [scripts/explain_manifest/fixtures/ubuntu-22.04-amd64.txt](scripts/explain_manifest/fixtures/ubuntu-22.04-amd64.txt)
- [scripts/explain_manifest/fixtures/ubuntu-22.04-arm64.txt](scripts/explain_manifest/fixtures/ubuntu-22.04-arm64.txt)
- [scripts/explain_manifest/suites.py](scripts/explain_manifest/suites.py)
- [scripts/grep-kong-version.sh](scripts/grep-kong-version.sh)
- [scripts/make-release](scripts/make-release)
- [scripts/release-kong.sh](scripts/release-kong.sh)
- [scripts/release-lib.sh](scripts/release-lib.sh)
- [scripts/validate-rockspec](scripts/validate-rockspec)
- [spec/01-unit/02-rockspec_meta_spec.lua](spec/01-unit/02-rockspec_meta_spec.lua)
- [spec/01-unit/12-plugins_order_spec.lua](spec/01-unit/12-plugins_order_spec.lua)
- [spec/01-unit/13-plugins_version_spec.lua](spec/01-unit/13-plugins_version_spec.lua)
- [spec/02-integration/05-proxy/27-unbuffered_spec.lua](spec/02-integration/05-proxy/27-unbuffered_spec.lua)
- [spec/02-integration/17-admin_gui/02-log_spec.lua](spec/02-integration/17-admin_gui/02-log_spec.lua)
- [spec/03-plugins/44-standard-webhooks/01-unit_spec.lua](spec/03-plugins/44-standard-webhooks/01-unit_spec.lua)
- [spec/03-plugins/44-standard-webhooks/02-integration_spec.lua](spec/03-plugins/44-standard-webhooks/02-integration_spec.lua)
- [spec/busted-ci-helper.lua](spec/busted-ci-helper.lua)
- [spec/fixtures/aws-sam.lua](spec/fixtures/aws-sam.lua)

</details>



This document covers Kong Gateway's continuous integration, continuous deployment (CI/CD) pipeline, and release automation processes. It details the GitHub Actions workflows, build system integration, testing infrastructure, and package distribution mechanisms that enable automated testing, building, and releasing of Kong Gateway across multiple platforms and package formats.

For information about the development workflow and build system setup, see [Development Workflow and Build System](#8.1). For details about testing frameworks and utilities, see [Testing Framework and Utilities](#8.2).

## Pipeline Overview

Kong Gateway uses a comprehensive CI/CD pipeline built on GitHub Actions that handles automated testing, building, packaging, and releasing across multiple platforms and package formats. The pipeline is designed to support both continuous integration for pull requests and automated releases for tagged versions.

### Main CI/CD Workflows

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        BuildTest["build_and_test.yml<br/>Main CI Pipeline"]
        Release["release.yml<br/>Package & Release"]
        Perf["perf.yml<br/>Performance Testing"]
        Upgrade["upgrade-tests.yml<br/>Migration Testing"]
        Autodocs["autodocs.yml<br/>Documentation"]
        Buildifier["buildifier.yml<br/>Code Formatting"]
    end
    
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to master"]
        Schedule["Scheduled Runs"]
        Manual["Manual Dispatch"]
        Tag["Release Tag"]
    end
    
    subgraph "Outputs"
        Packages["DEB/RPM Packages"]
        Images["Docker Images"]
        Reports["Test Reports"]
        Docs["Documentation Updates"]
    end
    
    PR --> BuildTest
    PR --> Perf
    PR --> Upgrade
    Push --> BuildTest
    Push --> Release
    Schedule --> BuildTest
    Schedule --> Perf
    Manual --> Release
    Manual --> Autodocs
    Tag --> Release
    
    BuildTest --> Reports
    Release --> Packages
    Release --> Images
    Perf --> Reports
    Upgrade --> Reports
    Autodocs --> Docs
    
    Push --> Buildifier
```

**Sources:** [.github/workflows/build_and_test.yml:1-22]() [.github/workflows/release.yml:1-30]() [.github/workflows/perf.yml:1-8]() [.github/workflows/upgrade-tests.yml:1-58]() [.github/workflows/autodocs.yml:1-139]() [.github/workflows/buildifier.yml:1-56]()

## Build and Test Pipeline

The main CI pipeline is implemented in `build_and_test.yml` and provides comprehensive testing across multiple dimensions including unit tests, integration tests, performance tests, and upgrade compatibility tests.

### Build Matrix and Test Scheduling

The pipeline uses a sophisticated test scheduling system that distributes tests across multiple runners for parallel execution:

```mermaid
graph TB
    subgraph "Test Scheduling"
        TestSuites[".ci/test_suites.json<br/>Test Definitions"]
        Runtimes[".ci/runtimes.json<br/>Historical Data"]
        Scheduler["gateway-test-scheduler<br/>Test Distribution"]
    end
    
    subgraph "Test Execution"
        Runner1["busted-tests runner 1"]
        Runner2["busted-tests runner 2"]
        Runner3["busted-tests runner 3"]
        Runner4["busted-tests runner 4"]
        Runner5["busted-tests runner 5"]
        Runner6["busted-tests runner 6"]
        Runner7["busted-tests runner 7"]
    end
    
    subgraph "Services"
        Postgres["PostgreSQL 13"]
        Redis["Redis"]
        Grpcbin["kong/grpcbin"]
        Zipkin["Zipkin Tracing"]
        RedisAuth["Redis Stack Server"]
    end
    
    TestSuites --> Scheduler
    Runtimes --> Scheduler
    Scheduler --> Runner1
    Scheduler --> Runner2
    Scheduler --> Runner3
    Scheduler --> Runner4
    Scheduler --> Runner5
    Scheduler --> Runner6
    Scheduler --> Runner7
    
    Runner1 --> Postgres
    Runner1 --> Redis
    Runner1 --> Grpcbin
    Runner1 --> Zipkin
    Runner1 --> RedisAuth
```

**Sources:** [.github/workflows/build_and_test.yml:144-159]() [.github/workflows/build_and_test.yml:174-182]() [.github/workflows/build_and_test.yml:183-225]()

### Test Environment Configuration

The pipeline configures extensive test services and environment variables:

- **PostgreSQL 13**: Configured with `POSTGRES_USER: kong` and health checks for integration tests [.github/workflows/build_and_test.yml:184-192]().
- **Redis**: Multiple instances for caching and session tests, including a stack server for authenticated Redis [.github/workflows/build_and_test.yml:200-225]().
- **gRPC test server**: Uses `kong/grpcbin` on ports 15002 and 15003 [.github/workflows/build_and_test.yml:194-198]().
- **Zipkin**: OpenZipkin container for distributed tracing tests [.github/workflows/build_and_test.yml:208-211]().
- **File Descriptors**: Automatically bumps `nofile` limits to 65536 on runners to prevent resource exhaustion during high-concurrency tests [.github/workflows/build_and_test.yml:228-232]().

**Sources:** [.github/workflows/build_and_test.yml:183-232]()

## Release and Packaging System

The release pipeline handles building and distributing Kong Gateway packages across multiple Linux distributions and architectures.

### Package Build Matrix

Kong Gateway builds packages for multiple target platforms using a build matrix system defined in `.github/matrix-full.yml`:

```mermaid
graph TB
    subgraph "Build Matrix Configuration"
        MatrixFull[".github/matrix-full.yml<br/>Complete Build Matrix"]
        MatrixCommit[".github/matrix-commitly.yml<br/>PR Build Matrix"]
    end
    
    subgraph "Package Types"
        DebPackages["DEB Packages<br/>Ubuntu, Debian"]
        RpmPackages["RPM Packages<br/>RHEL, Amazon Linux"]
    end
    
    subgraph "Architectures"
        Amd64["x86_64/amd64"]
        Arm64["aarch64/arm64"]
    end
    
    subgraph "Target Distributions"
        Ubuntu2004["Ubuntu 20.04"]
        Ubuntu2204["Ubuntu 22.04"]
        Ubuntu2404["Ubuntu 24.04"]
        Debian11["Debian 11"]
        Debian12["Debian 12"]
        RHEL8["RHEL 8"]
        RHEL9["RHEL 9"]
        AmazonLinux2["Amazon Linux 2"]
        AmazonLinux2023["Amazon Linux 2023"]
    end
    
    MatrixFull --> DebPackages
    MatrixFull --> RpmPackages
    
    DebPackages --> Ubuntu2004
    DebPackages --> Ubuntu2204
    DebPackages --> Ubuntu2404
    DebPackages --> Debian11
    DebPackages --> Debian12
    
    RpmPackages --> RHEL8
    RpmPackages --> RHEL9
    RpmPackages --> AmazonLinux2
    RpmPackages --> AmazonLinux2023
    
    Amd64 --> DebPackages
    Amd64 --> RpmPackages
    Arm64 --> DebPackages
    Arm64 --> RpmPackages
```

**Sources:** [.github/matrix-full.yml:1-212]() [.github/matrix-commitly.yml:1-25]() [.github/workflows/release.yml:111-120]()

### Build Process Architecture

The build process uses Bazel as the primary build system and containerized environments for consistent builds. The workflow dynamically selects between `matrix-commitly.yml` and `matrix-full.yml` based on whether it is a `FULL_RELEASE` [.github/workflows/release.yml:74-77]().

| Feature | Implementation |
| :--- | :--- |
| **Primary Build Tool** | Bazel (version 1.20.0 via bazelisk) [.github/workflows/release.yml:196-199]() |
| **Packaging Logic** | nFPM (via Bazel rules) [build/nfpm/rules.bzl:8-52]() |
| **Version Detection** | `scripts/grep-kong-version.sh` [.github/workflows/release.yml:67]() |
| **Caching** | GitHub Actions cache for Bazel and Git objects [.github/workflows/release.yml:135-142]() |

**Sources:** [.github/workflows/release.yml:46-200]() [build/nfpm/rules.bzl:8-52]()

## Docker Image Pipeline

The pipeline builds and distributes Docker images for Kong Gateway across multiple base distributions, supporting multi-arch builds for `linux/amd64` and `linux/arm64` [.github/matrix-full.yml:94]().

### Image Build and Distribution

```mermaid
graph TB
    subgraph "Image Build Process"
        PackageArtifacts["Package Artifacts<br/>from build-packages"]
        DockerBuild["docker/build-push-action"]
        ImageRegistry["Docker Hub Registry"]
    end
    
    subgraph "Base Images"
        UbuntuBase["ubuntu:24.04"]
        DebianBase["debian:12-slim"]
        RHELBase["registry.access.redhat.com/ubi9"]
    end
    
    subgraph "Output Images"
        UbuntuImage["kong/kong:*-ubuntu"]
        DebianImage["kong/kong:*-debian"]
        RHELImage["kong/kong:*-rhel"]
    end
    
    PackageArtifacts --> DockerBuild
    UbuntuBase --> DockerBuild
    DebianBase --> DockerBuild
    RHELBase --> DockerBuild
    
    DockerBuild --> UbuntuImage
    DockerBuild --> DebianImage
    DockerBuild --> RHELImage
    
    UbuntuImage --> ImageRegistry
    DebianImage --> ImageRegistry
    RHELImage --> ImageRegistry
```

**Sources:** [.github/matrix-full.yml:78-109]() [.github/workflows/release.yml:35-38]()

## Performance Testing Pipeline

The performance testing system provides automated benchmarking and flamegraph generation. It can be triggered by PR titles starting with `perf(` or by issue comments such as `/perf` or `/flamegraph` [.github/workflows/perf.yml:21-28]().

### Performance Test Infrastructure

The workflow uses Terraform to provision infrastructure and supports "Bring Your Own" (BYO) node configurations for stable benchmarking [.github/workflows/perf.yml:196-200]().

- **RPS Benchmarks**: Suite `01-rps` measures requests per second and latency [.github/workflows/perf.yml:149-153]().
- **Profiling**: Suite `02-flamegraph` generates CPU flamegraphs using `valgrind` and `inkscape` [.github/workflows/perf.yml:144-148]().
- **Concurrency Control**: Uses a GitHub Action Mutex to ensure only one performance test runs at a time to prevent resource contention [.github/workflows/perf.yml:100-111]().

**Sources:** [.github/workflows/perf.yml:81-164]() [.github/workflows/perf.yml:193-203]()

## Release Automation and Manifest Validation

Kong uses a rigorous manifest validation system to ensure that generated packages contain all required dependencies and binaries with correct properties.

### Manifest Validation (explain_manifest)

The `scripts/explain_manifest` suite validates:
- **Binary Properties**: Checks that the Nginx binary has DWARF info for monitoring tools and correct RPATH settings [scripts/explain_manifest/suites.py:41-46]().
- **Shared Libraries**: Ensures that dynamic libraries (like `libatc_router.so` and `libsimdjson_ffi.so`) contain required FFI symbols [scripts/explain_manifest/suites.py:82-89]().
- **Static Linking**: Verifies that PCRE is linked statically and not as a shared library [scripts/explain_manifest/suites.py:48-53]().
- **OpenSSL Version**: Validates that binaries are linked against OpenSSL 3.4.x [scripts/explain_manifest/suites.py:98-105]().

### Release Scripts

- **`scripts/make-release`**: Orchestrates the version bumping and changelog preparation process [scripts/make-release:1-289]().
- **`scripts/release-kong.sh`**: Handles the final distribution of packages to Cloudsmith and other repositories [scripts/release-kong.sh:1-154]().
- **`scripts/grep-kong-version.sh`**: A utility script used by workflows to extract the current version from `kong/meta.lua` [scripts/grep-kong-version.sh:1-16]().

**Sources:** [scripts/explain_manifest/suites.py:24-115]() [scripts/make-release:1-289]() [scripts/release-kong.sh:1-154]()

## Code Quality and Formatting

The pipeline includes automated checks to maintain code health:

| Workflow | Purpose | Tooling |
| :--- | :--- | :--- |
| **Buildifier** | Validates formatting of Bazel files [.github/workflows/buildifier.yml:1-56]() | `buildifier` |
| **Lint Lua** | Static analysis of Lua code [.github/workflows/build_and_test.yml:113-115]() | `make lint` |
| **Changelog Requirement** | Ensures PRs have a corresponding entry in `changelog/unreleased/` [.github/workflows/changelog-requirement.yml:1-68]() | `kong/changed-files` |
| **Rockspec Validation** | Verifies the integrity of the LuaRocks rockspec [.github/workflows/build_and_test.yml:117-120]() | `scripts/validate-rockspec` |
| **Autodocs** | Generates documentation for test helpers and the Admin API [.github/workflows/autodocs.yml:1-139]() | `ldoc` and `scripts/autodoc` |

**Sources:** [.github/workflows/buildifier.yml:1-56]() [.github/workflows/build_and_test.yml:80-128]() [.github/workflows/changelog-requirement.yml:1-68]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autodoc/README.md](autodoc/README.md)
- [autodoc/cli/data.lua](autodoc/cli/data.lua)
- [autodoc/cli/generate.lua](autodoc/cli/generate.lua)
- [autodoc/pdk/ldoc/ldoc.ltp](autodoc/pdk/ldoc/ldoc.ltp)
- [bin/busted](bin/busted)
- [bin/kong](bin/kong)
- [changelog/unreleased/kong/fix-duplicate-content-type.yml](changelog/unreleased/kong/fix-duplicate-content-type.yml)
- [kong/api/api_helpers.lua](kong/api/api_helpers.lua)
- [kong/api/routes/health.lua](kong/api/routes/health.lua)
- [kong/api/routes/kong.lua](kong/api/routes/kong.lua)
- [kong/cmd/health.lua](kong/cmd/health.lua)
- [kong/cmd/init.lua](kong/cmd/init.lua)
- [kong/cmd/migrations.lua](kong/cmd/migrations.lua)
- [kong/cmd/quit.lua](kong/cmd/quit.lua)
- [kong/cmd/reload.lua](kong/cmd/reload.lua)
- [kong/cmd/restart.lua](kong/cmd/restart.lua)
- [kong/cmd/start.lua](kong/cmd/start.lua)
- [kong/cmd/stop.lua](kong/cmd/stop.lua)
- [kong/cmd/utils/migrations.lua](kong/cmd/utils/migrations.lua)
- [kong/cmd/utils/nginx_signals.lua](kong/cmd/utils/nginx_signals.lua)
- [kong/cmd/vault.lua](kong/cmd/vault.lua)
- [kong/db/dao/vaults.lua](kong/db/dao/vaults.lua)
- [kong/db/init.lua](kong/db/init.lua)
- [kong/db/schema/vault_loader.lua](kong/db/schema/vault_loader.lua)
- [kong/db/strategies/connector.lua](kong/db/strategies/connector.lua)
- [kong/db/strategies/postgres/connector.lua](kong/db/strategies/postgres/connector.lua)
- [kong/globalpatches.lua](kong/globalpatches.lua)
- [kong/pdk/cluster.lua](kong/pdk/cluster.lua)
- [kong/pdk/nginx.lua](kong/pdk/nginx.lua)
- [kong/pdk/vault.lua](kong/pdk/vault.lua)
- [kong/status/init.lua](kong/status/init.lua)
- [scripts/autodoc](scripts/autodoc)
- [spec/01-unit/23-vaults_spec.lua](spec/01-unit/23-vaults_spec.lua)
- [spec/02-integration/02-cmd/02-start_stop_spec.lua](spec/02-integration/02-cmd/02-start_stop_spec.lua)
- [spec/02-integration/02-cmd/10-migrations_spec.lua](spec/02-integration/02-cmd/10-migrations_spec.lua)
- [spec/02-integration/02-cmd/14-vault_spec.lua](spec/02-integration/02-cmd/14-vault_spec.lua)
- [spec/02-integration/03-db/01-db_spec.lua](spec/02-integration/03-db/01-db_spec.lua)
- [spec/02-integration/03-db/11-postgres-ro_spec.lua](spec/02-integration/03-db/11-postgres-ro_spec.lua)
- [spec/02-integration/04-admin_api/02-kong_routes_spec.lua](spec/02-integration/04-admin_api/02-kong_routes_spec.lua)
- [spec/02-integration/04-admin_api/19-vaults_spec.lua](spec/02-integration/04-admin_api/19-vaults_spec.lua)
- [spec/02-integration/08-status_api/01-core_routes_spec.lua](spec/02-integration/08-status_api/01-core_routes_spec.lua)
- [spec/02-integration/08-status_api/02-targets_routes_spec.lua](spec/02-integration/08-status_api/02-targets_routes_spec.lua)
- [spec/02-integration/13-vaults/01-vault_spec.lua](spec/02-integration/13-vaults/01-vault_spec.lua)
- [spec/02-integration/13-vaults/02-env_vault_spec.lua](spec/02-integration/13-vaults/02-env_vault_spec.lua)
- [spec/fixtures/prometheus/metrics.conf](spec/fixtures/prometheus/metrics.conf)
- [t/01-pdk/10-nginx/00-phase_checks.t](t/01-pdk/10-nginx/00-phase_checks.t)

</details>



This document covers Kong Gateway's command-line interface (CLI), including the main `kong` binary, command architecture, and core administrative tools. The CLI provides the primary interface for lifecycle management, database migrations, and operational diagnostics.

## CLI Architecture Overview

Kong's CLI is built as a wrapper around OpenResty's `resty` binary. It orchestrates the gateway's startup process by parsing configuration, preparing the prefix directory (servroot), and injecting necessary Nginx directives.

### Command Execution Flow

The CLI follows a multi-stage execution process:
1. **Bootstrap**: The `bin/kong` script sets up the environment and parses global options (`--v`, `--vv`) using `pl.lapp` [bin/kong:8-16]().
2. **Configuration Injection**: For commands that interact with the gateway core, `inject_confs.compile_confs` generates temporary Nginx directives for LMDB, SSL, and shared memory zones [bin/kong:99-117]().
3. **Resty Re-execution**: The script constructs a `resty` command string that includes the injected configurations and an inline Lua snippet to execute the actual command module [bin/kong:135-155]().
4. **Command Logic**: The target module in `kong.cmd.*` is loaded and its `execute` function is called [kong/cmd/init.lua:9-11]().

```mermaid
graph TD
    subgraph "Shell Space"
        KONG_BIN["bin/kong"]
    end

    subgraph "CLI Orchestration (Lua)"
        LAPP["pl.lapp (Parser)"]
        INJECT["inject_confs.compile_confs"]
        CMD_LOADER["kong.cmd.init"]
    end

    subgraph "Command Implementation Space"
        START["kong.cmd.start"]
        MIG["kong.cmd.migrations"]
        VAULT["kong.cmd.vault"]
        STOP["kong.cmd.stop"]
    end

    KONG_BIN --> LAPP
    LAPP --> INJECT
    INJECT --> CMD_LOADER
    CMD_LOADER --> START
    CMD_LOADER --> MIG
    CMD_LOADER --> VAULT
    CMD_LOADER --> STOP
```

Sources: [bin/kong:1-158](), [kong/cmd/init.lua:1-41]()

## Core CLI Components

### Command Dispatcher
The available commands are registered in a lookup table. Some commands are marked to "skip injection" if they do not require a full Nginx environment (e.g., `version`, `health`, `stop`) [bin/kong:18-47]().

| Command | Module | Description |
| :--- | :--- | :--- |
| `start` | `kong.cmd.start` | Prepares the prefix and starts Nginx [kong/cmd/start.lua](). |
| `stop` | `kong.cmd.stop` | Sends a `TERM` signal to the running Nginx process [kong/cmd/utils/nginx_signals.lua:221-223](). |
| `migrations` | `kong.cmd.migrations` | Manages database schema states [kong/cmd/migrations.lua](). |
| `vault` | `kong.cmd.vault` | Administrative tools for secret management [kong/cmd/vault.lua](). |
| `reload` | `kong.cmd.reload` | Sends a `HUP` signal to Nginx for zero-downtime config refresh [kong/cmd/utils/nginx_signals.lua:231-252](). |

Sources: [bin/kong:18-47](), [kong/cmd/utils/nginx_signals.lua:221-252]()

## Primary Operations

### Gateway Startup (`kong start`)
The `start` command is the most complex CLI operation. It ensures the environment is safe for execution before handing control to Nginx.

**Execution Steps:**
1. **Conf Loading**: Loads `kong.conf` and validates settings via `conf_loader` [kong/cmd/start.lua:50-52]().
2. **Running Check**: Verifies if another Kong instance is already using the prefix [kong/cmd/start.lua:56-57]().
3. **Prefix Preparation**: Renders Nginx templates and creates the directory structure via `prefix_handler` [kong/cmd/start.lua:59-60]().
4. **Socket Cleanup**: Scans the prefix for dangling Unix sockets from previous unclean shutdowns and removes them [kong/cmd/start.lua:16-44]().
5. **Migration Check**: If `--run-migrations` is passed, it executes pending migrations before starting [kong/cmd/start.lua:74-80]().
6. **Nginx Launch**: Executes the Nginx binary with the prepared configuration [kong/cmd/utils/nginx_signals.lua:154-197]().

Sources: [kong/cmd/start.lua:16-112](), [kong/cmd/utils/nginx_signals.lua:154-197]()

### Database Migrations (`kong migrations`)
This command manages the evolution of the database schema. It relies on the `kong.db` abstraction layer to interact with PostgreSQL or other supported backends.

**Sub-commands:**
- **`bootstrap`**: Initializes the database and runs all migrations from scratch [kong/cmd/migrations.lua:177-182]().
- **`up`**: Runs new migrations that haven't been applied yet [kong/cmd/migrations.lua:203-208]().
- **`finish`**: Completes migrations that require a multi-step process (e.g., dropping old columns after a transition) [kong/cmd/migrations.lua:210-214]().
- **`reset`**: Wipes the entire database schema [kong/cmd/migrations.lua:184-201]().

```mermaid
graph LR
    subgraph "CLI Command"
        MIG_CMD["kong migrations up"]
    end

    subgraph "Logic Layer"
        MIG_UTILS["kong.cmd.utils.migrations"]
        DB_INIT["kong.db.init"]
    end

    subgraph "Database Layer"
        CONN["kong.db.strategies.postgres.connector"]
        SCHEMA["information_schema.tables"]
    end

    MIG_CMD --> MIG_UTILS
    MIG_UTILS --> DB_INIT
    DB_INIT --> CONN
    CONN --> SCHEMA
```

Sources: [kong/cmd/migrations.lua:177-214](), [kong/db/strategies/postgres/connector.lua:37-41]()

## Secret Management Interface (`kong vault`)

The CLI provides tools to interact with Kong's Vault system, allowing users to resolve references or manage secrets outside of the Admin API.

### Reference Resolution
The CLI can resolve references in the format `{vault://provider/resource/key}`.
1. **Parsing**: The `kong.pdk.vault` module parses the reference string into its components (name, resource, key, config) [kong/pdk/vault.lua:122-182]().
2. **Strategy Loading**: The CLI identifies the appropriate vault strategy (e.g., `env`, `hcvault`) [kong/pdk/vault.lua:214-228]().
3. **Dereferencing**: The CLI attempts to fetch the value. If the reference is used in a configuration file (like `pg_password`), the CLI resolves it during the `start` command execution [spec/02-integration/02-cmd/02-start_stop_spec.lua:135-154]().

Sources: [kong/pdk/vault.lua:122-228](), [spec/02-integration/02-cmd/02-start_stop_spec.lua:135-154]()

## Operational Tools

### Health Checks
The `kong health` command checks the status of a running Kong node. It verifies:
- The existence of the Nginx PID file.
- The health of the internal worker processes.
- The availability of the Admin API `/status` endpoint if configured [spec/02-integration/02-cmd/02-start_stop_spec.lua:19-78]().

### Global Patches and Environment
The CLI execution environment is modified by `kong.globalpatches`. This module:
- Disables the `_G` write guard for CLI/Test contexts [kong/globalpatches.lua:30-35]().
- Implements a blocking `ngx.sleep` for `init` and `init_worker` phases [kong/globalpatches.lua:51-83]().
- Overrides `ngx.timer` with `resty.timerng` for better resource management during CLI operations [kong/globalpatches.lua:87-116]().

Sources: [spec/02-integration/02-cmd/02-start_stop_spec.lua:19-78](), [kong/globalpatches.lua:30-116]()

---

# Page: Upgrade and Compatibility

# Upgrade and Compatibility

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
- [changelog/unreleased/kong/feat-cors-skip-return-acao-when-no-origin-in-request.yml](changelog/unreleased/kong/feat-cors-skip-return-acao-when-no-origin-in-request.yml)
- [changelog/unreleased/kong/fix-cors-allow-empty-string-origin.yml](changelog/unreleased/kong/fix-cors-allow-empty-string-origin.yml)
- [changelog/unreleased/kong/remove-datakit.yml](changelog/unreleased/kong/remove-datakit.yml)
- [kong-admin-api.yml](kong-admin-api.yml)
- [kong/clustering/compat/removed_fields.lua](kong/clustering/compat/removed_fields.lua)
- [kong/clustering/config_helper.lua](kong/clustering/config_helper.lua)
- [kong/db/migrations/core/005_120_to_130.lua](kong/db/migrations/core/005_120_to_130.lua)
- [kong/db/migrations/core/007_140_to_150.lua](kong/db/migrations/core/007_140_to_150.lua)
- [kong/db/migrations/core/008_150_to_200.lua](kong/db/migrations/core/008_150_to_200.lua)
- [kong/db/migrations/core/009_200_to_210.lua](kong/db/migrations/core/009_200_to_210.lua)
- [kong/db/migrations/core/010_210_to_211.lua](kong/db/migrations/core/010_210_to_211.lua)
- [kong/db/migrations/core/016_280_to_300.lua](kong/db/migrations/core/016_280_to_300.lua)
- [kong/db/migrations/operations/200_to_210.lua](kong/db/migrations/operations/200_to_210.lua)
- [kong/db/migrations/operations/212_to_213.lua](kong/db/migrations/operations/212_to_213.lua)
- [kong/db/schema/entities/ca_certificates.lua](kong/db/schema/entities/ca_certificates.lua)
- [kong/db/schema/entities/vaults.lua](kong/db/schema/entities/vaults.lua)
- [kong/meta.lua](kong/meta.lua)
- [kong/plugins/acl/migrations/002_130_to_140.lua](kong/plugins/acl/migrations/002_130_to_140.lua)
- [kong/plugins/acl/migrations/003_200_to_210.lua](kong/plugins/acl/migrations/003_200_to_210.lua)
- [kong/plugins/acl/migrations/004_212_to_213.lua](kong/plugins/acl/migrations/004_212_to_213.lua)
- [kong/plugins/bot-detection/migrations/001_200_to_210.lua](kong/plugins/bot-detection/migrations/001_200_to_210.lua)
- [kong/plugins/cors/handler.lua](kong/plugins/cors/handler.lua)
- [kong/plugins/cors/schema.lua](kong/plugins/cors/schema.lua)
- [kong/plugins/ip-restriction/migrations/001_200_to_210.lua](kong/plugins/ip-restriction/migrations/001_200_to_210.lua)
- [kong/plugins/oauth2/migrations/004_200_to_210.lua](kong/plugins/oauth2/migrations/004_200_to_210.lua)
- [kong/plugins/oauth2/migrations/005_210_to_211.lua](kong/plugins/oauth2/migrations/005_210_to_211.lua)
- [scripts/upgrade-tests/docker-compose.yml](scripts/upgrade-tests/docker-compose.yml)
- [scripts/upgrade-tests/luarocks-system-lua](scripts/upgrade-tests/luarocks-system-lua)
- [scripts/upgrade-tests/source-versions](scripts/upgrade-tests/source-versions)
- [scripts/upgrade-tests/test-upgrade-path.sh](scripts/upgrade-tests/test-upgrade-path.sh)
- [spec/01-unit/19-hybrid/02-clustering_spec.lua](spec/01-unit/19-hybrid/02-clustering_spec.lua)
- [spec/02-integration/04-admin_api/16-ca_certificates_routes_spec.lua](spec/02-integration/04-admin_api/16-ca_certificates_routes_spec.lua)
- [spec/02-integration/09-hybrid_mode/09-config-compat_spec.lua](spec/02-integration/09-hybrid_mode/09-config-compat_spec.lua)
- [spec/03-plugins/13-cors/01-access_spec.lua](spec/03-plugins/13-cors/01-access_spec.lua)
- [spec/03-plugins/13-cors/02-schema_spec.lua](spec/03-plugins/13-cors/02-schema_spec.lua)
- [spec/05-migration/db/migrations/core/016_280_to_300_spec.lua](spec/05-migration/db/migrations/core/016_280_to_300_spec.lua)
- [spec/05-migration/plugins/http-log/migrations/001_280_to_300_spec.lua](spec/05-migration/plugins/http-log/migrations/001_280_to_300_spec.lua)
- [spec/05-migration/plugins/post-function/migrations/001_280_to_300_spec.lua](spec/05-migration/plugins/post-function/migrations/001_280_to_300_spec.lua)
- [spec/05-migration/plugins/pre-function/migrations/001_280_to_300_spec.lua](spec/05-migration/plugins/pre-function/migrations/001_280_to_300_spec.lua)
- [spec/fixtures/custom_plugins/kong/plugins/with-migrations/migrations/001_14_to_15.lua](spec/fixtures/custom_plugins/kong/plugins/with-migrations/migrations/001_14_to_15.lua)

</details>



This document covers Kong Gateway's version upgrade procedures, compatibility matrices, and migration strategies. It details the technical implementation of Kong's migration system, upgrade patterns for different deployment modes, and the processes for maintaining backward compatibility across versions.

## Upgrade Strategies and Patterns

Kong Gateway implements a migration system designed to minimize downtime and ensure data integrity. The system supports multiple upgrade strategies depending on the deployment mode and version compatibility requirements.

### Blue/Green Migration Model

Kong's primary upgrade strategy for Traditional (database-backed) mode employs a Blue/Green migration pattern. This allows two Kong clusters to run simultaneously against the same database during the transition.

```mermaid
graph TB
    subgraph "Blue Cluster (Old Version)"
        BlueNodes["Blue Kong Nodes<br/>(v2.8.x)"]
        BlueDB["Shared Database<br/>(PostgreSQL)"]
    end
    
    subgraph "Green Cluster (New Version)"
        GreenNodes["Green Kong Nodes<br/>(v3.x)"]
    end
    
    subgraph "Migration Process"
        MigrationUp["kong migrations up<br/>(Non-destructive)"]
        MigrationFinish["kong migrations finish<br/>(Destructive)"]
    end
    
    LoadBalancer["Load Balancer"] --> BlueNodes
    LoadBalancer -.->|"Gradual Shift"| GreenNodes
    
    BlueNodes --> BlueDB
    GreenNodes --> BlueDB
    
    MigrationUp --> BlueDB
    MigrationFinish --> BlueDB
    
    TrafficShift["Traffic Management"] --> LoadBalancer
```

**Blue/Green Migration Workflow**

Sources: [UPGRADE.md:7-15](), [UPGRADE.md:112-124]()

### Version Prerequisites and Compatibility

Kong enforces version prerequisites to ensure safe upgrades. For example, upgrading to 3.0.x requires the cluster to be on at least 2.8.x first [UPGRADE.md:102-104]().

| Source Version | Target Version | Migration Strategy | Prerequisites |
|---------------|----------------|-------------------|---------------|
| 1.0.x - 2.2.x | 2.8.x | Blue/Green | [UPGRADE.md:104-104]() |
| 2.7.x or lower | 3.0.x | Two-step | Must upgrade to 2.8.1 first [UPGRADE.md:104-104]() |
| 2.8.x | 3.x | Blue/Green | Check breaking changes [UPGRADE.md:44-47]() |

Sources: [UPGRADE.md:38-48](), [UPGRADE.md:102-110]()

## Migration System Architecture

Kong's migration system is managed via the CLI and the `kong.db.migrations` modules. It uses a `schema_meta` table in the database to track the current state of applied migrations.

### Migration Phases

Kong uses a two-phase migration process to maintain compatibility with older nodes still running during an upgrade:

1.  **`kong migrations up`**: Performs non-destructive changes. New columns may be added with default values, and new tables are created. Old nodes can still read from and write to the database [UPGRADE.md:21-23]().
2.  **`kong migrations finish`**: Performs destructive changes. This phase removes deprecated columns and constraints that are no longer needed by the new version. Once this runs, old nodes are typically no longer compatible [UPGRADE.md:117-117]().

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant CLI as "kong CLI"
    participant DB as "Database (PostgreSQL)"
    
    Admin->>CLI: kong migrations up
    CLI->>DB: Apply non-destructive SQL
    Note over DB: e.g. ALTER TABLE ADD COLUMN ws_id
    DB-->>CLI: Success
    
    Note over Admin: Start New Version Nodes
    
    Admin->>CLI: kong migrations finish
    CLI->>DB: Apply destructive SQL/Cleanup
    Note over DB: e.g. ALTER TABLE DROP COLUMN old_field
    DB-->>CLI: Success
```

Sources: [UPGRADE.md:112-124](), [kong/db/migrations/operations/200_to_210.lua:28-52]()

## Hybrid Mode Compatibility

In Hybrid mode, the Control Plane (CP) and Data Plane (DP) must be coordinated. Kong 3.x CPs include logic to maintain compatibility with older DPs by stripping configuration fields that the older DP version does not recognize.

### Field Stripping for Older DPs

The CP uses a mapping of removed fields indexed by the DP's internal version number to transform configuration before synchronization.

```mermaid
graph TD
    subgraph "Control Plane (v3.10.x)"
        Config["Full Plugin Config<br/>(e.g. CORS with allow_origin_absent)"]
        CompatLogic["kong.clustering.compat.removed_fields"]
    end

    subgraph "Data Plane (v3.4.x)"
        OldDP["DP Node"]
    end

    Config --> CompatLogic
    CompatLogic -->|"Strip allow_origin_absent"| SyncPayload["Compatible Config"]
    SyncPayload -->|"WS Config Sync"| OldDP
```

**CP/DP Compatibility Transformation**

Sources: [kong/clustering/compat/removed_fields.lua:1-10](), [kong/clustering/compat/removed_fields.lua:232-254](), [spec/02-integration/09-hybrid_mode/09-config-compat_spec.lua:123-150]()

### Removed Fields Registry Example
The file `kong/clustering/compat/removed_fields.lua` defines which fields to remove based on the DP version. For instance, for DPs older than 3.10.0, the `cors` plugin's `allow_origin_absent` field is stripped [kong/clustering/compat/removed_fields.lua:233-236]().

## Dependency and Runtime Updates

Kong's core is built on OpenResty and specific versions of OpenSSL and LuaRocks. These are tracked in the `.requirements` file.

| Component | Version | Source |
|-----------|---------|--------|
| OpenResty | 1.27.1.2 | [.requirements:3]() |
| OpenSSL | 3.4.1 | [.requirements:7]() |
| LuaRocks | 3.12.2 | [.requirements:5]() |
| Wasmtime | 26.0.0 | [.requirements:29]() |

### OpenResty and Nginx Templates
Upgrades often involve changes to the Nginx configuration templates located in `kong/templates/`. Users with custom Nginx templates must diff their versions against the new Kong templates to ensure compatibility [UPGRADE.md:62-76]().

```bash
# Example diff for template changes
git diff -w 2.8.0 3.0.0 kong/templates/nginx_kong*.lua
```

Sources: [UPGRADE.md:73-76](), [kong/meta.lua:26-29]()

## Version Metadata
The gateway version is centrally defined in `kong/meta.lua`. This metadata is used for `kong -v` commands and internal compatibility checks.

```lua
-- kong/meta.lua
local version = {
  major = 3,
  minor = 10,
  patch = 0,
}
```

Sources: [kong/meta.lua:1-13]()

## Upgrade Fixes and Changelog
The `CHANGELOG.md` tracks bug fixes and feature additions that may impact compatibility. Recent fixes include:
*   **AI Plugins**: Fixed issues with trailing URLs and streaming responses [CHANGELOG.md:90-95]().
*   **CORS**: Fixed issues with empty string origins [CHANGELOG.md:199-200]().
*   **Memory**: Optimization of memory usage in `lua-resty-events` [CHANGELOG.md:116-117]().

Sources: [CHANGELOG.md:26-100]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.busted](.busted)
- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.luacheckrc](.luacheckrc)
- [.requirements](.requirements)
- [CHANGELOG.md](CHANGELOG.md)
- [COPYRIGHT](COPYRIGHT)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [UPGRADE.md](UPGRADE.md)
- [build/openresty/wasmx/filters/variables.bzl](build/openresty/wasmx/filters/variables.bzl)
- [build/openresty/wasmx/wasmx_repositories.bzl](build/openresty/wasmx/wasmx_repositories.bzl)
- [changelog/3.8.0/kong/bump-wasmtime.yml](changelog/3.8.0/kong/bump-wasmtime.yml)
- [changelog/unreleased/kong/bump-ngx-wasm-module.yml](changelog/unreleased/kong/bump-ngx-wasm-module.yml)
- [changelog/unreleased/kong/fix-error-flattening-json.yml](changelog/unreleased/kong/fix-error-flattening-json.yml)
- [changelog/unreleased/kong/fix-nil-reference-schema-checker.yml](changelog/unreleased/kong/fix-nil-reference-schema-checker.yml)
- [changelog/unreleased/kong/remove-datakit.yml](changelog/unreleased/kong/remove-datakit.yml)
- [kong-admin-api.yml](kong-admin-api.yml)
- [kong.conf.default](kong.conf.default)
- [kong/api/routes/config.lua](kong/api/routes/config.lua)
- [kong/clustering/control_plane.lua](kong/clustering/control_plane.lua)
- [kong/clustering/data_plane.lua](kong/clustering/data_plane.lua)
- [kong/clustering/init.lua](kong/clustering/init.lua)
- [kong/clustering/rpc/concentrator.lua](kong/clustering/rpc/concentrator.lua)
- [kong/clustering/rpc/future.lua](kong/clustering/rpc/future.lua)
- [kong/clustering/rpc/json_rpc_v2.lua](kong/clustering/rpc/json_rpc_v2.lua)
- [kong/clustering/rpc/manager.lua](kong/clustering/rpc/manager.lua)
- [kong/clustering/rpc/socket.lua](kong/clustering/rpc/socket.lua)
- [kong/clustering/services/sync/init.lua](kong/clustering/services/sync/init.lua)
- [kong/clustering/utils.lua](kong/clustering/utils.lua)
- [kong/cmd/config.lua](kong/cmd/config.lua)
- [kong/cmd/prepare.lua](kong/cmd/prepare.lua)
- [kong/cmd/utils/prefix_handler.lua](kong/cmd/utils/prefix_handler.lua)
- [kong/conf_loader/init.lua](kong/conf_loader/init.lua)
- [kong/constants.lua](kong/constants.lua)
- [kong/db/dao/init.lua](kong/db/dao/init.lua)
- [kong/db/declarative/init.lua](kong/db/declarative/init.lua)
- [kong/db/errors.lua](kong/db/errors.lua)
- [kong/db/migrations/core/012_213_to_220.lua](kong/db/migrations/core/012_213_to_220.lua)
- [kong/db/schema/init.lua](kong/db/schema/init.lua)
- [kong/db/schema/metaschema.lua](kong/db/schema/metaschema.lua)
- [kong/db/schema/others/declarative_config.lua](kong/db/schema/others/declarative_config.lua)
- [kong/db/strategies/postgres/init.lua](kong/db/strategies/postgres/init.lua)
- [kong/init.lua](kong/init.lua)
- [kong/meta.lua](kong/meta.lua)
- [kong/router/atc.lua](kong/router/atc.lua)
- [kong/router/compat.lua](kong/router/compat.lua)
- [kong/router/expressions.lua](kong/router/expressions.lua)
- [kong/router/fields.lua](kong/router/fields.lua)
- [kong/router/init.lua](kong/router/init.lua)
- [kong/router/traditional.lua](kong/router/traditional.lua)
- [kong/router/transform.lua](kong/router/transform.lua)
- [kong/router/utils.lua](kong/router/utils.lua)
- [kong/runloop/handler.lua](kong/runloop/handler.lua)
- [kong/runloop/plugins_iterator.lua](kong/runloop/plugins_iterator.lua)
- [kong/templates/kong_defaults.lua](kong/templates/kong_defaults.lua)
- [kong/templates/kong_yml.lua](kong/templates/kong_yml.lua)
- [kong/templates/nginx.lua](kong/templates/nginx.lua)
- [kong/templates/nginx_kong.lua](kong/templates/nginx_kong.lua)
- [kong/templates/nginx_kong_stream.lua](kong/templates/nginx_kong_stream.lua)
- [kong/tools/cjson.lua](kong/tools/cjson.lua)
- [spec/01-unit/01-db/01-schema/01-schema_spec.lua](spec/01-unit/01-db/01-schema/01-schema_spec.lua)
- [spec/01-unit/01-db/01-schema/02-metaschema_spec.lua](spec/01-unit/01-db/01-schema/02-metaschema_spec.lua)
- [spec/01-unit/01-db/01-schema/11-declarative_config/01-validate_spec.lua](spec/01-unit/01-db/01-schema/11-declarative_config/01-validate_spec.lua)
- [spec/01-unit/01-db/01-schema/11-declarative_config/02-process_auto_fields_spec.lua](spec/01-unit/01-db/01-schema/11-declarative_config/02-process_auto_fields_spec.lua)
- [spec/01-unit/01-db/01-schema/11-declarative_config/03-flatten_spec.lua](spec/01-unit/01-db/01-schema/11-declarative_config/03-flatten_spec.lua)
- [spec/01-unit/01-db/01-schema/11-declarative_config/05-error-flattening_spec.lua](spec/01-unit/01-db/01-schema/11-declarative_config/05-error-flattening_spec.lua)
- [spec/01-unit/01-db/02-db-errors_spec.lua](spec/01-unit/01-db/02-db-errors_spec.lua)
- [spec/01-unit/01-db/04-dao_spec.lua](spec/01-unit/01-db/04-dao_spec.lua)
- [spec/01-unit/03-conf_loader_spec.lua](spec/01-unit/03-conf_loader_spec.lua)
- [spec/01-unit/04-prefix_handler_spec.lua](spec/01-unit/04-prefix_handler_spec.lua)
- [spec/01-unit/08-router_spec.lua](spec/01-unit/08-router_spec.lua)
- [spec/02-integration/02-cmd/09-prepare_spec.lua](spec/02-integration/02-cmd/09-prepare_spec.lua)
- [spec/02-integration/02-cmd/11-config_spec.lua](spec/02-integration/02-cmd/11-config_spec.lua)
- [spec/02-integration/03-db/08-declarative_spec.lua](spec/02-integration/03-db/08-declarative_spec.lua)
- [spec/02-integration/04-admin_api/15-off_spec.lua](spec/02-integration/04-admin_api/15-off_spec.lua)
- [spec/02-integration/05-proxy/02-router_spec.lua](spec/02-integration/05-proxy/02-router_spec.lua)
- [spec/02-integration/07-sdk/04-plugin-config_spec.lua](spec/02-integration/07-sdk/04-plugin-config_spec.lua)
- [spec/fixtures/1.2_custom_nginx.template](spec/fixtures/1.2_custom_nginx.template)
- [spec/fixtures/custom_nginx.template](spec/fixtures/custom_nginx.template)
- [spec/fixtures/router_path_handling_tests.lua](spec/fixtures/router_path_handling_tests.lua)
- [spec/kong_tests.conf](spec/kong_tests.conf)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and architectural concepts within the Kong Gateway. It serves as a reference for onboarding engineers to navigate the interactions between Lua modules, Nginx phases, and external dependencies.

## Core Architecture & Modes

### CP/DP (Control Plane / Data Plane)
In **Hybrid Mode**, Kong separates the configuration management from the traffic processing. 
*   **Control Plane (CP)**: Responsible for the Admin API and managing the database. It pushes configuration updates to the Data Planes.
*   **Data Plane (DP)**: Responsible for proxying traffic. It does not connect to the database but receives updates from the CP via a secure connection.

**Implementation**: 
*   `kong.clustering.control_plane` handles CP logic [kong/clustering/control_plane.lua:1]().
*   `kong.clustering.data_plane` handles DP logic [kong/clustering/data_plane.lua:1]().

### DB-less Mode
A deployment mode where Kong does not require a database (PostgreSQL). Configuration is loaded from a YAML/JSON file (see **Declarative Config**).

**Implementation**:
*   The check `config.database == "off"` determines this state [kong/init.lua:215-217]().

### Hybrid Mode
A deployment topology where a cluster consists of one or more Control Planes and multiple Data Planes. Communication is typically secured via mTLS.

### Runloop
The core request processing cycle in Kong. It hooks into Nginx phases (rewrite, access, header_filter, etc.) to execute Kong's internal logic and plugins.

**Implementation**: 
*   Defined in `kong.runloop.handler` [kong/runloop/handler.lua:1]().

### Servroot (Prefix)
The working directory of a Kong instance. It contains generated Nginx configurations, logs, and temporary files. By default, this is `/usr/local/kong/`.

**Implementation**: 
*   Handled by `kong.cmd.utils.prefix_handler` [kong/cmd/utils/prefix_handler.lua:1]().
*   Defined as `prefix` in configuration [kong.conf.default:26]().

---

## Routing & Traffic Management

### ATC (Advanced Traffic Control)
The expression-based routing engine in Kong. It allows for complex matching logic using a domain-specific language (DSL) instead of simple prefix or regex matching.

**Implementation**: 
*   The ATC router is implemented in `kong.router.atc` [kong/router/atc.lua:1]().
*   It utilizes the `atc-router` Rust-based library [ .requirements:23]().

### Balancer
The component responsible for distributing traffic across multiple upstream targets. It supports various algorithms (Round Robin, Consistent Hashing) and handles retries.

**Implementation**: 
*   Logic resides in `kong.runloop.balancer` [kong/runloop/balancer.lua:1]().
*   Integrates with OpenResty's `ngx.balancer` [kong/init.lua:74]().

### Plugin Iterator
An internal utility used during the request runloop to iterate through and execute the list of plugins configured for a specific request.

**Implementation**: 
*   Defined in `kong.runloop.plugins_iterator` [kong/runloop/plugins_iterator.lua:1]().

### Upstream & Target
*   **Upstream**: A virtual hostname representing a backend service (e.g., `my-api`).
*   **Target**: An IP address or hostname with a port (e.g., `10.0.0.1:8080`) belonging to an Upstream.

---

## Data Modeling & Persistence

### DAO (Data Access Object)
The abstraction layer used to interact with the database (PostgreSQL) or the configuration cache. Each entity (Service, Route, etc.) has its own DAO.

**Implementation**: 
*   Base DAO class is in `kong.db.dao` [kong/db/dao/init.lua:1]().

### Strategy
A database-specific implementation of DAO operations. Kong switches between strategies based on the `database` configuration (e.g., `postgres` or `off`).

**Implementation**: 
*   Postgres strategy: `kong.db.strategies.postgres` [kong/db/strategies/postgres/init.lua:1]().

### Schema & Metaschema
*   **Schema**: A definition of an entity's fields, types, and validation rules.
*   **Metaschema**: The schema used to validate the schemas themselves.

**Implementation**: 
*   Schema engine: `kong.db.schema.init` [kong/db/schema/init.lua:56]().
*   Metaschema: `kong.db.schema.metaschema` [kong/db/schema/metaschema.lua:1]().

### Declarative Config
A single YAML or JSON file containing the entire configuration of Kong, used in DB-less and Hybrid modes.

**Implementation**: 
*   Parsed by `kong.db.declarative` [kong/db/declarative/init.lua:1]().

### LMDB
A high-performance embedded transactional database used by Kong in DB-less and Data Plane nodes to store and query configuration in memory.

**Implementation**: 
*   Utilizes `lua-resty-lmdb` [ .requirements:19]().
*   Configured via `lmdb_environment_path` [kong/templates/kong_defaults.lua:48]().

### Cache Key
The string used to identify a specific entity or result in Kong's in-memory cache (`lua_shared_dict`).

---

## Development & Extensibility

### PDK (Plugin Development Kit)
A set of Lua functions and objects provided to plugins to interact with the request/response flow, the database, and other Kong core features.

**Implementation**: 
*   Initialized in the global `kong` table [kong/init.lua:65]().

### Vault
A system for storing and retrieving sensitive data (secrets) like API keys or certificates from external providers (e.g., Environment variables, HashiCorp Vault).

**Implementation**: 
*   Bundled vaults are defined in `kong.constants.BUNDLED_VAULTS` [kong/constants.lua:106]().

### Busted
The unit and integration testing framework used in the Kong codebase.

**Implementation**: 
*   Invoked via `bin/busted` in the Makefile [Makefile:7]().

### WasmX (Wasm Filter)
The subsystem allowing Kong to run WebAssembly (Wasm) filters within the request pipeline.

**Implementation**: 
*   Uses `ngx_wasm_module` [ .requirements:27]().
*   Handled by `kong.runloop.wasm` [kong/runloop/wasm.lua:1]().

### MCP (Multi-Control Plane)
A domain concept referring to Kong's ability to act as a gateway for AI Model Control Protocol traffic.

**Sources**: [README.md:6-8](), [CHANGELOG.md:164-167]()

---

## System Components Mapping

### From Natural Language to Code Entities

The following diagram maps high-level system concepts to their specific implementation classes and files in the repository.

**System Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Request Runloop"]
        B["Configuration Loading"]
        C["Secret Management"]
        D["Clustering"]
    end

    subgraph "Code Entity Space"
        A --> A1["kong.runloop.handler"]
        A1 -.-> A2["kong/runloop/handler.lua"]
        
        B --> B1["kong.conf_loader"]
        B1 -.-> B2["kong/conf_loader/init.lua"]
        
        C --> C1["kong.vaults"]
        C1 -.-> C2["kong/constants.lua"]
        
        D --> D1["kong.clustering.control_plane"]
        D1 -.-> D2["kong/clustering/control_plane.lua"]
    end
```
**Sources**: [kong/runloop/handler.lua:1](), [kong/conf_loader/init.lua:1](), [kong/constants.lua:106](), [kong/clustering/control_plane.lua:1]()

### Request Flow Entity Mapping

The following diagram tracks the transition of a request from the Nginx entry point through Kong's internal components.

**Request Processing Entity Flow**
```mermaid
sequenceDiagram
    participant N as Nginx (nginx_kong.lua)
    participant R as Runloop (handler.lua)
    participant PI as PluginsIterator (plugins_iterator.lua)
    participant B as Balancer (balancer.lua)

    N->>R: Kong.access()
    Note over R: Matches Route via ATC
    R->>PI: get_next()
    loop For each Plugin
        PI->>PI: Execute phase (e.g. access)
    end
    R->>B: Kong.balancer()
    Note over B: Selects Target from Upstream
    B->>N: set_current_peer()
```
**Sources**: [kong/templates/nginx_kong.lua:149](), [kong/runloop/handler.lua:1](), [kong/runloop/plugins_iterator.lua:1](), [kong/runloop/balancer.lua:1]()

---

## Key Terms Summary Table

| Term | Category | Description | Reference |
| :--- | :--- | :--- | :--- |
| **Consumer** | Entity | An abstraction representing a user or a client of an API. | [kong/constants.lua:139]() |
| **Credential** | Entity | Authentication data (e.g., key, JWT) associated with a Consumer. | [kong/constants.lua:119]() |
| **Workspace** | Entity | A logical grouping of Kong entities for multi-tenancy. | [kong/constants.lua:138]() |
| **Rocks** | Dependency | Lua modules/packages managed via LuaRocks. | [Makefile:4]() |
| **Prefix** | System | The filesystem location where Kong's temporary files reside. | [kong.conf.default:26]() |
| **DAO** | Database | The primary interface for performing CRUD on entities. | [kong/db/dao/init.lua:1]() |
| **PDK** | Extensibility | The API provided to developers for writing plugins. | [kong/init.lua:65]() |

**Sources**: [kong/constants.lua:138-147](), [kong/db/dao/init.lua:1](), [Makefile:4](), [kong.conf.default:26]()