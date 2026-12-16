<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 14 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [cmd/docker-mcp/secret-management/secret/secretsengine.go](cmd/docker-mcp/secret-management/secret/secretsengine.go)
- [docs/database/README.md](docs/database/README.md)
- [docs/profiles.md](docs/profiles.md)
- [pkg/catalog/types.go](pkg/catalog/types.go)
- [pkg/contextkeys/keys.go](pkg/contextkeys/keys.go)
- [pkg/db/db.go](pkg/db/db.go)
- [pkg/db/db_test.go](pkg/db/db_test.go)
- [pkg/db/migration_test.go](pkg/db/migration_test.go)
- [pkg/db/testdata/migrations/001_create_users.up.sql](pkg/db/testdata/migrations/001_create_users.up.sql)
- [pkg/db/testdata/migrations/002_create_posts.up.sql](pkg/db/testdata/migrations/002_create_posts.up.sql)
- [pkg/db/testdata/migrations/003_add_email.up.sql](pkg/db/testdata/migrations/003_add_email.up.sql)
- [pkg/db/workingset.go](pkg/db/workingset.go)
- [pkg/gateway/clientpool.go](pkg/gateway/clientpool.go)
- [pkg/gateway/clientpool_test.go](pkg/gateway/clientpool_test.go)
- [pkg/gateway/dynamic_mcps.go](pkg/gateway/dynamic_mcps.go)
- [pkg/gateway/handlers.go](pkg/gateway/handlers.go)
- [pkg/gateway/mcpadd.go](pkg/gateway/mcpadd.go)
- [pkg/gateway/reload.go](pkg/gateway/reload.go)
- [pkg/gateway/run.go](pkg/gateway/run.go)
- [pkg/interceptors/interceptors.go](pkg/interceptors/interceptors.go)
- [pkg/mcp/remote.go](pkg/mcp/remote.go)
- [pkg/mcp/remote_test.go](pkg/mcp/remote_test.go)
- [pkg/oauth/credhelper.go](pkg/oauth/credhelper.go)
- [pkg/oauth/dcr_registration_test.go](pkg/oauth/dcr_registration_test.go)
- [pkg/oauth/notification_monitor.go](pkg/oauth/notification_monitor.go)
- [pkg/oauth/notification_monitor_test.go](pkg/oauth/notification_monitor_test.go)
- [pkg/oauth/provider.go](pkg/oauth/provider.go)
- [pkg/workingset/create_test.go](pkg/workingset/create_test.go)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)
- [pkg/workingset/show_test.go](pkg/workingset/show_test.go)
- [pkg/workingset/tools.go](pkg/workingset/tools.go)
- [pkg/workingset/tools_test.go](pkg/workingset/tools_test.go)
- [pkg/workingset/workingset.go](pkg/workingset/workingset.go)
- [pkg/workingset/workingset_test.go](pkg/workingset/workingset_test.go)

</details>



This page defines core terminology, domain concepts, and technical jargon used within the `mcp-gateway` codebase. It serves as a reference for engineers to understand the mapping between high-level architectural concepts and their specific implementations in the code.

## Core System Entities

### Gateway
The central runtime component that acts as a multi-client, multi-server bridge. It manages the lifecycle of MCP server connections and exposes a unified interface to AI clients.
*   **Implementation**: Defined by the `Gateway` struct in `pkg/gateway/run.go`.
*   **Key Function**: `Run(ctx context.Context)` [pkg/gateway/run.go:139-221]() initializes telemetry, policy clients, and transport listeners.

### Profile (WorkingSet)
A named collection of MCP servers and their associated configurations (secrets, environment variables, tool allowlists). It allows users to group servers for specific contexts (e.g., "coding", "devops").
*   **Implementation**: Represented by the `WorkingSet` struct in `pkg/workingset/workingset.go`.
*   **Storage**: Persisted in SQLite via the `WorkingSet` table and converted to/from DB models using `NewFromDb` [pkg/workingset/workingset.go:100-143]() and `ToDb` [pkg/workingset/workingset.go:145-186]().

### Catalog
A repository or collection of available MCP server definitions. Modern catalogs are stored as OCI artifacts.
*   **Implementation**: Handled primarily in `pkg/catalog_next` (modern) and `pkg/catalog` (legacy).
*   **Server Definition**: Defined by the `Server` struct in `pkg/catalog/types.go` [pkg/catalog/types.go:21-47]().

### Client Pool
A management layer within the Gateway that handles the lifecycle of connections to upstream MCP servers. It ensures that connections are reused and properly cleaned up.
*   **Implementation**: `clientPool` struct in `pkg/gateway/run.go:62]() and initialized in `NewGateway` [pkg/gateway/run.go:128]().

---

## Domain Concepts & Jargon

### Dynamic Tools
A feature flag (`DynamicTools`) that, when enabled, injects internal "meta-tools" into the Gateway's tool list. These tools allow an AI model to modify the Gateway's own configuration at runtime.
*   **Key Tools**:
    *   `mcp-find`: Search the catalog [pkg/gateway/dynamic_mcps.go:20-47]().
    *   `mcp-add`: Enable a new server in the current session [pkg/gateway/dynamic_mcps.go:49-75]().
    *   `mcp-config-set`: Update server parameters [pkg/gateway/dynamic_mcps.go:78-103]().
    *   `mcp-activate-profile`: Load an entire profile [pkg/gateway/dynamic_mcps.go:129-151]().

### Server Snapshot
A point-in-time copy of a server's definition (from a catalog or OCI image) stored inside a Profile. This ensures that a Profile remains functional even if the original catalog source changes or becomes unavailable.
*   **Implementation**: `ServerSnapshot` struct in `pkg/workingset/workingset.go:88-90]().

### Tool Allowlist
A mechanism to restrict which tools from an MCP server are exposed to the AI client.
*   **Implementation**: Managed via the `Tools` field (type `ToolList`) in the `Server` struct [pkg/workingset/workingset.go:56]().
*   **Logic**: Updated via `UpdateTools` in `pkg/workingset/workingset.go:118]().

### DCR (Dynamic Client Registration)
A process used for OAuth 2.1 where the Gateway dynamically registers itself as a client with a remote MCP server's authorization server.
*   **Implementation**: Controlled by the `McpOAuthDcrEnabled` flag [pkg/gateway/run.go:112]().

---

## Technical Mapping Diagrams

### From User Intent to Code Entities
The following diagram illustrates how a user's request to "run a profile" maps to specific Go structs and database entities.

**Profile Execution Flow**
```mermaid
graph TD
    User["User CLI: 'docker mcp gateway run --profile dev'"] --> CMD["commands.gatewayRunCommand()"]
    CMD --> WS_CFG["gateway.WorkingSetConfiguration"]
    WS_CFG --> DAO["db.DAO (SQLite)"]
    DAO -- "SELECT * FROM workingsets" --> DB_WS["db.WorkingSet (DB Model)"]
    DB_WS --> WS_STRUCT["workingset.WorkingSet (Domain Model)"]
    WS_STRUCT --> GW["gateway.Gateway"]
    GW --> CP["gateway.clientPool"]
    CP --> MCP_SESS["mcp.ServerSession"]
    
    subgraph "Code Entity Space"
    WS_STRUCT
    GW
    CP
    end
    
    subgraph "Storage Space"
    DB_WS
    DAO
    end
```
Sources: [pkg/gateway/run.go:97-131](), [pkg/workingset/workingset.go:100-143](), [cmd/docker-mcp/commands/workingset.go:19-40]()

### Dynamic Server Management Logic
This diagram shows the relationship between the `Gateway` runtime and the internal tools used for dynamic configuration.

**Dynamic Tool Interaction**
```mermaid
graph LR
    subgraph "Natural Language Space"
    Task["'I need a tool to search GitHub'"]
    end

    Task --> LLM["AI Model / Client"]
    LLM -- "Call 'mcp-find'" --> FIND["gateway.createMcpFindTool"]
    FIND -- "Search" --> CAT["catalog.Catalog"]
    LLM -- "Call 'mcp-add'" --> ADD["gateway.addServerHandler"]
    ADD -- "Update" --> WS_MEM["gateway.Configuration.serverNames"]
    WS_MEM --> RELOAD["gateway.reloadConfiguration"]
    RELOAD -- "Register New Tools" --> MCP_SRV["mcp.Server"]

    subgraph "Code Entity Space"
    FIND
    ADD
    RELOAD
    WS_MEM
    end
```
Sources: [pkg/gateway/dynamic_mcps.go:20-75](), [pkg/gateway/mcpadd.go:25-95](), [pkg/gateway/reload.go:18-80]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **POCI** | Portable OCI - A format for distributing MCP servers as OCI images. | [pkg/catalog/types.go:23]() |
| **SSE** | Server-Sent Events - A transport mechanism for remote MCP communication. | [pkg/gateway/run.go:192]() |
| **Stdio** | Standard Input/Output - The default local transport for MCP servers. | [pkg/gateway/run.go:190]() |
| **DAO** | Data Access Object - The interface for interacting with the SQLite database. | [pkg/db/db.go]() |
| **Configurator** | Interface used to load configuration from different sources (Files vs. Profiles). | [pkg/gateway/run.go:58]() |
| **VectorDB** | Used for AI-powered tool recommendation via embeddings. | [pkg/gateway/run.go:89]() |
| **Interceptors** | Middleware that can modify MCP requests/responses (e.g., for OAuth). | [pkg/interceptors/interceptors.go]() |
| **Secret Provider** | Integration point for retrieving sensitive values (e.g., Docker Desktop Store). | [pkg/workingset/workingset.go:80]() |

Sources: [pkg/gateway/run.go:1-131](), [pkg/catalog/types.go:1-47](), [pkg/workingset/workingset.go:1-87]()