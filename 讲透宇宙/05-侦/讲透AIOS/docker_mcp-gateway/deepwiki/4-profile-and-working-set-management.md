<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 4 Profile and Working Set Management · fetched 2026-11-16 -->

# Profile and Working Set Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/db/workingset.go](pkg/db/workingset.go)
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



This page provides a high-level overview of the Profile system (internally referred to as **Working Sets**), the primary configuration unit for grouping and managing MCP servers in the Docker MCP Gateway. 

Profiles allow you to organize collections of MCP servers as a single unit, decoupled from the global catalogs. This enables users to switch between different server configurations for different contexts (e.g., a "coding" profile vs. a "data-analysis" profile).

---

## Core Concepts

A **Profile** (represented by the `WorkingSet` struct) is a named collection of MCP servers and their associated configurations. Unlike catalogs, which are repositories of available servers, a profile represents an active configuration of servers ready for use by the Gateway.

### Key Components of a Profile
- **Servers**: A list of `Server` objects, each defining a type (image, registry, or remote) and its specific configuration [pkg/workingset/workingset.go:52-75]().
- **Snapshots**: Each server in a profile includes a `ServerSnapshot`, which caches the server's metadata (tools, name, description) so the profile can be inspected without active server connections [pkg/workingset/workingset.go:88-90]().
- **Secrets**: A map of secret configurations, typically referencing the `docker-desktop-store` [pkg/workingset/workingset.go:84-86]().
- **Policy**: Optional security decisions associated with the profile or individual servers [pkg/workingset/workingset.go:40-41]().

For a deep dive into these structures, see [Working Set Concepts](#4.1).

---

## System Architecture

The profile system bridges user intent (CLI commands) to persistent storage (SQLite) and runtime execution (Gateway).

**Profile Management Flow**

```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["\"docker mcp profile\""]
        CREATE["\"createWorkingSetCommand()\""]
        SERVER_ADD["\"workingsetServerCommand()\""]
        CONFIG["\"configWorkingSetCommand()\""]
    end

    subgraph "Logic Layer (pkg/workingset)"
        WS_CREATE["\"workingset.Create()\""]
        WS_ADD["\"workingset.AddServers()\""]
        WS_RESOLVE["\"workingset.ResolveServersFromString()\""]
        WS_STRUCT["\"WorkingSet struct\""]
    end

    subgraph "Data Layer (pkg/db)"
        DAO["\"db.DAO\""]
        DB_WS["\"db.WorkingSet (Table)\""]
    end

    CMD --> CREATE
    CMD --> SERVER_ADD
    CMD --> CONFIG

    CREATE --> WS_CREATE
    SERVER_ADD --> WS_ADD
    WS_CREATE --> WS_RESOLVE
    WS_ADD --> WS_RESOLVE
    
    WS_CREATE --> DAO
    WS_ADD --> DAO
    DAO --> DB_WS
    
    WS_STRUCT -- "ToDb()" --> DB_WS
    DB_WS -- "NewFromDb()" --> WS_STRUCT
```
Sources: [cmd/docker-mcp/commands/workingset.go:19-40](), [pkg/workingset/workingset.go:100-186](), [pkg/workingset/server.go:25-101]()

---

## Server Resolution and Types

When adding a server to a profile using the `--server` flag, the system resolves the URI into a specific `ServerType` [pkg/workingset/workingset.go:45-49]():

| URI Prefix | Server Type | Description |
|---|---|---|
| `docker://` | `image` | A self-describing Docker image containing an MCP server. |
| `catalog://` | `image/remote` | A reference to a server defined within an OCI catalog. |
| `https://` | `registry` | A reference to the MCP Community Registry. |
| `file://` | `image/remote` | A local YAML/JSON file defining server parameters. |

**Code Entity Mapping: Resolution**

```mermaid
graph LR
    URI["\"String URI\""] --> RESOLVE["\"ResolveServersFromString()\""]
    RESOLVE --> TYPE_CHECK{"\"Scheme?\""}
    
    TYPE_CHECK -- "docker://" --> IMG["\"ServerTypeImage\""]
    TYPE_CHECK -- "https://" --> REG["\"ServerTypeRegistry\""]
    TYPE_CHECK -- "catalog://" --> CAT["\"Resolved from Catalog\""]
    TYPE_CHECK -- "file://" --> FILE["\"Resolved from File\""]

    IMG --> SNAP["\"ServerSnapshot\""]
    REG --> SNAP
    CAT --> SNAP
```
Sources: [pkg/workingset/workingset.go:608-636](), [pkg/workingset/workingset.go:439-540](), [pkg/workingset/workingset.go:646-692]()

For details on how these URIs are parsed, see [Server Resolution](#4.5).

---

## Management Operations

The CLI provides a full suite of commands for lifecycle management:

- **Creation**: `docker mcp profile create` handles ID generation from names and initial server resolution [cmd/docker-mcp/commands/workingset.go:131-170]().
- **Server Management**: Add or remove servers from existing profiles. Removing a server triggers a cleanup of orphaned Dynamic Client Registration (DCR) entries for OAuth [pkg/workingset/server.go:103-155]().
- **Configuration**: Set server-specific environment variables or arguments via `docker mcp profile config` [cmd/docker-mcp/commands/workingset.go:42-75]().
- **Tool Control**: Enable or disable specific tools within a server using dot notation (e.g., `server.tool`) [cmd/docker-mcp/commands/workingset.go:77-129]().

For detailed command guides, see:
- [Creating and Managing Profiles](#4.2)
- [Profile Server Management](#4.3)
- [Profile Configuration](#4.4)

---

## Sharing and Persistence

Profiles are persisted in a local SQLite database using the `db.DAO` [pkg/db/workingset.go:107-116](). They can also be:
- **Exported/Imported**: Converted to/from YAML/JSON files for local sharing [cmd/docker-mcp/commands/workingset.go:27-28]().
- **Pushed/Pulled**: Distributed as OCI artifacts to registries, allowing team-wide sharing of standard "Working Sets" [cmd/docker-mcp/commands/workingset.go:31-32]().

For details on sharing, see [Profile Sharing and Import/Export](#4.6).

---

## Runtime Integration

When the Gateway runs, it can be restricted to a specific profile using the `--profile` flag. The Gateway loads the `WorkingSet` from the database, resolves the secrets, and initializes the MCP clients for each server defined in the set.

For details on this process, see [Profile Integration with Gateway](#4.7).

---
**Sources:**
- [cmd/docker-mcp/commands/workingset.go:19-170]()
- [pkg/workingset/workingset.go:33-90]()
- [pkg/workingset/server.go:25-155]()
- [pkg/db/workingset.go:26-56]()

---

