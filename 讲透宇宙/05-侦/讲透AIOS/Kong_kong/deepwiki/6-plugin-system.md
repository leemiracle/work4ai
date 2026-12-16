<!-- source: DeepWiki mcp.deepwiki.com · repo Kong/kong · page 6 Plugin System · fetched 2026-11-16 -->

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

