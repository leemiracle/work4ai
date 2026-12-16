<!-- source: DeepWiki mcp.deepwiki.com · repo Kong/kong · page 1 Overview · fetched 2026-11-16 -->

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

