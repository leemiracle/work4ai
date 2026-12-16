<!-- source: DeepWiki mcp.deepwiki.com · repo Kong/kong · page 10 Glossary · fetched 2026-11-16 -->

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