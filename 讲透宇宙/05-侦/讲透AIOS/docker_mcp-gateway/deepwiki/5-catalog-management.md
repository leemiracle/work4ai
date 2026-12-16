<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 5 Catalog Management · fetched 2026-11-16 -->

# Catalog Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/catalog_next/catalog.go](pkg/catalog_next/catalog.go)
- [pkg/catalog_next/catalog_test.go](pkg/catalog_next/catalog_test.go)
- [pkg/catalog_next/pull.go](pkg/catalog_next/pull.go)
- [pkg/catalog_next/show.go](pkg/catalog_next/show.go)
- [pkg/catalog_next/show_test.go](pkg/catalog_next/show_test.go)
- [pkg/db/catalog.go](pkg/db/catalog.go)
- [pkg/db/catalog_test.go](pkg/db/catalog_test.go)
- [pkg/db/migrations/006_pull_record.up.sql](pkg/db/migrations/006_pull_record.up.sql)
- [pkg/db/pull_record.go](pkg/db/pull_record.go)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/format.go](pkg/workingset/format.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)
- [pkg/workingset/show.go](pkg/workingset/show.go)

</details>



This document covers the catalog management system in Docker MCP Gateway. Catalogs are collections of MCP server definitions that can be created, shared, and distributed via OCI registries. The system provides sophisticated pull strategies, server management operations, and integration with profiles (WorkingSets).

For information about how catalogs relate to profiles, see [Profile and Working Set Management](#4). For details about the legacy catalog system, see [Legacy vs Modern Catalogs](#5.6).

## Overview

Catalogs are collections of **available** MCP server definitions that can be:

- Created from profiles, legacy catalogs, community registries, or server references [cmd/docker-mcp/commands/catalog_next.go:48-53]()
- Stored locally in a SQLite database with OCI artifact support [pkg/catalog_next/catalog.go:109-145]()
- Pushed to and pulled from OCI registries for sharing [pkg/catalog_next/push.go:1-50](), [pkg/catalog_next/pull.go:1-38]()
- Used as sources when adding servers to profiles [pkg/workingset/server.go:47-53]()
- Updated with sophisticated pull strategies (missing, always, duration-based, etc.) [pkg/catalog_next/catalog.go:199-216]()

Catalogs are **decoupled from profiles**: a catalog defines what servers are available, while profiles define which servers are actually used together. This separation enables:

1. **Library of Definitions**: Maintain server definitions without activating them.
2. **Sharing**: Distribute catalogs via OCI registries.
3. **Versioning**: Tag catalogs with versions (e.g., `myorg/catalog:v1.0`) [cmd/docker-mcp/commands/catalog_next.go:123-145]().
4. **Reusability**: One catalog can supply servers to multiple profiles.

**Sources:** [pkg/catalog_next/catalog.go:16-70](), [cmd/docker-mcp/commands/catalog_next.go:17-33](), [docs/profiles.md:5-16]()

## Catalog System Architecture

**Catalog Data Model**

The modern catalog system uses a database-backed architecture with OCI artifact support. The core data structures defined in `pkg/catalog_next/catalog.go` are:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `Catalog` | In-memory representation | `Ref`, `Source`, `Title`, `Servers[]`, `Policy` |
| `CatalogWithDigest` | Catalog with content hash | Extends `Catalog` with `Digest` field |
| `CatalogSummary` | List view for CLI | `Ref`, `Digest`, `Title`, `Policy` |
| `CatalogArtifact` | OCI artifact payload | `Title`, `Servers[]` |
| `Server` | Server definition in catalog | `Type`, `Tools[]`, `Snapshot` |

**Code Entity Bridge: Catalog Storage**

The following diagram associates the logical catalog concepts with the specific code entities that handle them.

```mermaid
graph TB
    subgraph "Database Entities (pkg/db)"
        DB_Catalog["db.Catalog struct<br/>Ref, Digest, Title, Source"]
        DB_Server["db.CatalogServer struct<br/>ServerType, Snapshot, Image"]
        DB_Pull["db.PullRecord struct<br/>Ref, FirstPulled"]
    end
    
    subgraph "Logic Entities (pkg/catalog_next)"
        Logic_Catalog["catalognext.Catalog struct<br/>NewFromDb(), ToDb()"]
        Logic_Server["catalognext.Server struct<br/>Type, Snapshot, Policy"]
        Pull_Eval["PullOptionEvaluator class<br/>Evaluate()"]
    end
    
    subgraph "OCI Space (pkg/oci)"
        OCI_Art["CatalogArtifact struct<br/>application/vnd.mcp.catalog.v1+yaml"]
        OCI_Svc["oci.Service interface<br/>ReadArtifact(), WriteArtifact()"]
    end

    Logic_Catalog -- "ToDb()" --> DB_Catalog
    DB_Catalog -- "NewFromDb()" --> Logic_Catalog
    Logic_Catalog -- "Validate()" --> Logic_Server
    OCI_Art -- "ReadArtifact()" --> Logic_Catalog
    Pull_Eval -- "checks" --> DB_Pull
```

**Sources:** [pkg/catalog_next/catalog.go:16-145](), [pkg/db/catalog.go:1-50](), [pkg/db/pull_record.go:1-15]()

## Catalog Creation and Sources

Catalogs can be created from multiple sources. The `catalognext.Create` function acts as the central coordinator for these operations [pkg/catalog_next/create.go:1-200]().

**Natural Language to Code: Catalog Sources**

This diagram maps user-facing creation sources to the internal prefix constants used to track origin.

```mermaid
graph LR
    User_Cmd["'docker mcp catalog create'"] -- "--from-profile" --> WS_Src["SourcePrefixWorkingSet<br/>'profile:'"]
    User_Cmd -- "--from-legacy-catalog" --> Leg_Src["SourcePrefixLegacyCatalog<br/>'legacy-catalog:'"]
    User_Cmd -- "--from-community-registry" --> Reg_Src["SourcePrefixRegistry<br/>'registry:'"]
    User_Cmd -- "--server" --> OCI_Src["SourcePrefixOCI<br/>'oci:'"]

    WS_Src --> DB["dao.UpsertCatalog()"]
    Leg_Src --> DB
    Reg_Src --> DB
    OCI_Src --> DB
```

**Creation Logic Details:**
- **From Profile**: Extracts server snapshots from an existing `db.WorkingSet` [cmd/docker-mcp/commands/catalog_next.go:111]().
- **From Community Registry**: Converts servers from the official MCP registry format (including OCI and PyPI package resolution) [cmd/docker-mcp/commands/catalog_next.go:113]().
- **Server References**: Resolves individual strings (e.g., `docker://`, `file://`) using `workingset.ResolveServersFromString` [pkg/workingset/server.go:48]().

**Sources:** [cmd/docker-mcp/commands/catalog_next.go:36-121](), [pkg/catalog_next/catalog.go:43-49](), [pkg/workingset/server.go:25-53]()

## Pull Options and Update Strategy

The gateway uses a sophisticated pull system to manage catalog updates. These options are parsed by the `PullOptionEvaluator` [pkg/catalog_next/catalog.go:223-233]().

| Option | Behavior |
|--------|----------|
| `missing` | Pull only if the catalog is not in the local database. |
| `never` | Skip all remote checks. |
| `always` | Pull from the registry every time the catalog is accessed. |
| `initial` | Pull only if the catalog has never been pulled (tracked in `pull_record` table). |
| `exists` | Pull only if the catalog already exists locally. |
| `duration` | Appending `@<duration>` (e.g., `exists@6h`) forces a pull if the local copy is older than the specified interval. |

**Sources:** [pkg/catalog_next/catalog.go:199-233](), [pkg/catalog_next/show.go:32-79](), [pkg/db/pull_record.go:26-34]()

## Catalog Operations

The CLI provides a suite of commands for managing the catalog lifecycle [cmd/docker-mcp/commands/catalog_next.go:17-34]().

### Core Commands
- **ls**: Lists all catalogs stored in the local database [cmd/docker-mcp/commands/catalog_next.go:26]().
- **show**: Displays the detailed YAML/JSON definition of a catalog, including its servers and tools [pkg/catalog_next/show.go:21-114]().
- **push/pull**: Synchronizes local catalogs with OCI registries [pkg/catalog_next/pull.go:17-38](), [pkg/catalog_next/push.go:1-50]().
- **tag**: Creates a new reference for an existing catalog [cmd/docker-mcp/commands/catalog_next.go:123-145]().
- **server add/remove**: Modifies the list of servers within a specific catalog [pkg/catalog_next/server.go:267-427]().

### Server Snapshots
When a catalog is pulled or created, the system generates a `ServerSnapshot`. This snapshot captures the state of the server (its tools, name, and configuration requirements) so the gateway can function even if the original source is offline [pkg/catalog_next/pull.go:59-73]().

**Sources:** [cmd/docker-mcp/commands/catalog_next.go:17-34](), [pkg/catalog_next/catalog.go:69-70](), [pkg/catalog_next/show.go:88-114]()

## OCI Artifact Storage

Catalogs are stored as OCI artifacts with the media type `application/vnd.mcp.catalog.v1+yaml` [pkg/catalog_next/pull.go:47]().

1. **Serialization**: The `CatalogArtifact` struct is marshaled to YAML [pkg/catalog_next/catalog.go:147-149]().
2. **Digest**: A content-addressable digest is generated from the YAML payload [pkg/catalog_next/catalog.go:133-145]().
3. **Storage**: The artifact is pushed to a standard OCI registry, making it shareable across different MCP Gateway installations.

**Sources:** [pkg/catalog_next/catalog.go:16-32](), [pkg/catalog_next/pull.go:41-56](), [pkg/oci/artifact.go]()

## Legacy vs Modern Catalogs

The gateway is transitioning from a file-based system to a database-backed system.

- **Legacy Catalogs**: Simple JSON files typically served over HTTP. The gateway can still import these via the `--from-legacy-catalog` flag during creation [cmd/docker-mcp/commands/catalog_next.go:71-72]().
- **Modern Catalogs**: Database-backed, supporting OCI distribution, versioning, and complex pull strategies.

**Sources:** [cmd/docker-mcp/commands/catalog_next.go:40-41](), [pkg/catalog_next/catalog.go:45]()

## Registry Server Conversion

The gateway includes logic to convert servers from the **MCP Community Registry** into the internal catalog format.

- **OCI Packages**: Directly converted to `image` type servers [pkg/catalog_next/catalog.go:63-64]().
- **PyPI Packages**: Optionally included using the `--include-pypi` flag [cmd/docker-mcp/commands/catalog_next.go:91-93]().
- **Validation**: Converted servers undergo validation to ensure unique names and valid snapshots [pkg/catalog_next/catalog.go:164-197]().

**Sources:** [cmd/docker-mcp/commands/catalog_next.go:113-118](), [pkg/catalog_next/catalog.go:72-93](), [pkg/registryapi/client.go]()

---

