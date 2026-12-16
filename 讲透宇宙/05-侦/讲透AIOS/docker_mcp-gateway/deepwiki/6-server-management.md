<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 6 Server Management · fetched 2026-11-16 -->

# Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/server.go](cmd/docker-mcp/commands/server.go)
- [cmd/docker-mcp/server/enable.go](cmd/docker-mcp/server/enable.go)
- [cmd/docker-mcp/server/ls.go](cmd/docker-mcp/server/ls.go)
- [cmd/docker-mcp/server/registry_config.go](cmd/docker-mcp/server/registry_config.go)
- [cmd/docker-mcp/server/secret_config.go](cmd/docker-mcp/server/secret_config.go)
- [cmd/docker-mcp/server/server_test.go](cmd/docker-mcp/server/server_test.go)
- [docs/generator/reference/docker_mcp_server_enable.yaml](docs/generator/reference/docker_mcp_server_enable.yaml)
- [docs/generator/reference/mcp_server_enable.md](docs/generator/reference/mcp_server_enable.md)

</details>



Server management encompasses the operations for enabling, disabling, configuring, and inspecting individual MCP servers within the Docker MCP Gateway system. This page provides an overview of server management concepts and workflows. For profile-based server management in modern mode, see [Profile Server Management](#4.3). For catalog operations that define available servers, see [Catalog Management](#5).

## Server Management Modes

The MCP Gateway supports two distinct server management modes depending on whether the `profiles` feature flag is enabled:

**Legacy Mode (profiles feature disabled):**
- Servers are enabled/disabled in `registry.yaml` via `docker mcp server enable/disable`.
- Configuration stored in `config.yaml` as a flat map of server names to config values.
- Single global set of enabled servers managed via file-based state.

**Modern Mode (profiles feature enabled):**
- Servers managed through profiles/working sets via `docker mcp profile server add/remove`.
- Configuration stored in SQLite database with profile isolation.
- Multiple profiles can have different enabled servers.
- The `docker mcp server` commands become obsolete in this mode [cmd/docker-mcp/commands/server.go:28-33]().

This page focuses on legacy mode server management. For modern mode, see [Profile Server Management](#4.3).

Sources: [cmd/docker-mcp/commands/server.go:22-34]()

## Server Management Architecture

```mermaid
graph TB
    subgraph "CLI Commands [cmd/docker-mcp/commands/server.go]"
        EnableCmd["docker mcp server enable<br/>(server.Enable)"]
        DisableCmd["docker mcp server disable<br/>(server.Disable)"]
        ListCmd["docker mcp server ls<br/>(server.List)"]
        InspectCmd["docker mcp server inspect<br/>(server.Inspect)"]
    end
    
    subgraph "Configuration Files [pkg/config]"
        RegistryYAML["registry.yaml<br/>(config.Registry)"]
        ConfigYAML["config.yaml<br/>(config.ParseConfig)"]
        CatalogYAML["catalog files<br/>(catalog.Catalog)"]
    end
    
    subgraph "Data Operations [cmd/docker-mcp/server]"
        ReadRegistry["config.ReadRegistry"]
        ParseRegistry["config.ParseRegistryConfig"]
        WriteRegistry["config.WriteRegistry"]
        GetCatalog["catalog.Get/GetWithOptions"]
        LoadMerged["loadRegistryWithConfig"]
    end
    
    subgraph "Server State Entities"
        Tile["config.Tile<br/>{Ref, Config}"]
        Server["catalog.Server<br/>{Description, Secrets, OAuth, Config}"]
        ListEntry["ListEntry<br/>{Name, Secrets, Config, OAuth, Policy}"]
    end
    
    subgraph "Status Calculation [cmd/docker-mcp/server/ls.go]"
        ValidateConfig["validateConfigRequirements"]
        GetSecrets["getConfiguredSecretNames"]
        CheckOAuth["OAuth status check"]
        ConfigStatus["ConfigStatus<br/>(None/Required/Partial/Done)"]
    end
    
    EnableCmd --> ReadRegistry
    DisableCmd --> ReadRegistry
    ListCmd --> LoadMerged
    
    LoadMerged --> ReadRegistry
    ReadRegistry --> RegistryYAML
    
    EnableCmd --> GetCatalog
    DisableCmd --> GetCatalog
    ListCmd --> GetCatalog
    
    GetCatalog --> CatalogYAML
    
    EnableCmd --> WriteRegistry
    DisableCmd --> WriteRegistry
    WriteRegistry --> RegistryYAML
    
    RegistryYAML -.contains.-> Tile
    CatalogYAML -.contains.-> Server
    
    ListCmd --> ValidateConfig
    ListCmd --> GetSecrets
    ListCmd --> CheckOAuth
    
    ValidateConfig --> ConfigStatus
    GetSecrets --> ConfigStatus
    CheckOAuth --> ConfigStatus
    
    ConfigStatus --> ListEntry
    
    InspectCmd --> GetCatalog
    InspectCmd --> Server
```

**Server Management Data Flow**

Sources: [cmd/docker-mcp/server/enable.go:18-131](), [cmd/docker-mcp/server/ls.go:36-181](), [cmd/docker-mcp/server/registry_config.go:14-52]()

## Registry and Tile Model

The `registry.yaml` file stores the list of enabled servers using a map structure defined in `config.Registry` [cmd/docker-mcp/server/enable.go:43-45]().

| Component | Type | Description |
|-----------|------|-------------|
| `config.Registry` | struct | Top-level registry structure containing a `Servers` map. |
| `config.Tile` | struct | Per-server entry with `Ref` (unused in legacy) and `Config`. |
| Server Name | string | Map key identifying the server, must match catalog entry. |

The registry acts as an allowlist. When a server is enabled, it is added to the map [cmd/docker-mcp/server/enable.go:59-61](). On every update, the system cleans the registry by removing servers no longer present in the catalog [cmd/docker-mcp/server/enable.go:48-54]().

Sources: [cmd/docker-mcp/server/enable.go:43-54](), [cmd/docker-mcp/server/registry_config.go:14-52]()

## Server Enable Workflow

```mermaid
sequenceDiagram
    participant CLI as docker mcp server enable
    participant Enable as server.Enable
    participant Registry as config.ReadRegistry
    participant Catalog as catalog.GetWithOptions
    participant OAuth as pkg/oauth
    
    CLI->>Enable: serverNames, mcpOAuthDcrEnabled
    Enable->>Registry: Read registry.yaml
    Registry-->>Enable: config.Registry
    
    Enable->>Catalog: Get catalog data
    Catalog-->>Enable: catalog.Catalog
    
    Enable->>Enable: Filter registry (remove missing from catalog)
    
    loop For each serverName in add
        Enable->>Catalog: Validate existence
        alt Found
            Enable->>Enable: Add config.Tile to updatedRegistry
            
            alt mcpOAuthDcrEnabled AND HasExplicitOAuthProviders
                alt IsCEMode
                    Enable-->>CLI: Hint: run oauth authorize
                else Desktop Mode
                    Enable->>OAuth: RegisterProviderForLazySetup
                end
            else Remote server + mcpOAuthDcrEnabled
                Enable->>OAuth: RegisterProviderForDynamicDiscovery
            end
        else Not Found
            Enable-->>CLI: Return error
        end
    end
    
    Enable->>Registry: config.WriteRegistry (YAML)
    Enable-->>CLI: Success + Tip hints
```

**Server Enable Process**

The enable workflow validates servers against the catalog and handles OAuth registration if the `mcp-oauth-dcr` feature is enabled [cmd/docker-mcp/server/enable.go:63-91]().

Sources: [cmd/docker-mcp/server/enable.go:22-131]()

## Configuration Status System

Server configuration status is calculated across three dimensions: **Secrets**, **Config**, and **OAuth**. The `ConfigStatus` type defines four possible states [cmd/docker-mcp/server/ls.go:17-24]():

| Status | Value | Meaning |
|--------|-------|---------|
| `ConfigStatusNone` | `"none"` | No configuration needed for this dimension. |
| `ConfigStatusRequired` | `"required"` | Configuration needed but not set. |
| `ConfigStatusPartial` | `"partial"` | Some configuration set but not all. |
| `ConfigStatusDone` | `"done"` | All configuration complete. |

### Secrets Status Calculation

The system queries Docker Desktop secrets via `getConfiguredSecretNames()` [cmd/docker-mcp/server/secret_config.go:11-25](). Status is determined by comparing required secrets in the catalog against configured names:
- `ConfigStatusDone`: All required secrets present [cmd/docker-mcp/server/ls.go:130]().
- `ConfigStatusPartial`: Some but not all secrets present [cmd/docker-mcp/server/ls.go:132]().
- `ConfigStatusRequired`: No secrets present [cmd/docker-mcp/server/ls.go:134]().

Sources: [cmd/docker-mcp/server/ls.go:124-137](), [cmd/docker-mcp/server/secret_config.go:9-25]()

### Config Status Calculation

Config status uses JSON Schema validation to determine completeness:
1. `collectFields()` extracts required config field paths from the schema [cmd/docker-mcp/server/registry_config.go:90-102]().
2. `flattenMap()` converts nested user config to dot-notation keys [cmd/docker-mcp/server/registry_config.go:125-144]().
3. `validateConfigRequirements()` compares keys and counts non-empty values [cmd/docker-mcp/server/registry_config.go:147-191]().

Sources: [cmd/docker-mcp/server/registry_config.go:146-191]()

### OAuth Status Calculation

The system checks authorized apps via the `desktop.AuthClient` [cmd/docker-mcp/server/ls.go:73-80](). It matches authorized apps by either the provider name or the server name (for Dynamic Client Registration) [cmd/docker-mcp/server/ls.go:142-160]().

Sources: [cmd/docker-mcp/server/ls.go:140-167]()

## Server List and Inspect

The `docker mcp server ls` command displays enabled servers and their status [cmd/docker-mcp/commands/server.go:36-137](). It uses batch policy evaluation via `policyClient.EvaluateBatch` for efficiency [cmd/docker-mcp/server/ls.go:101-104]().

The `docker mcp server inspect` command provides details:
- For server names: Returns the catalog definition as JSON [cmd/docker-mcp/commands/server.go:175-187]().
- For OCI references: Inspects the artifact directly via `oci.InspectArtifact` [cmd/docker-mcp/commands/server.go:170-173]().

Sources: [cmd/docker-mcp/commands/server.go:36-189](), [cmd/docker-mcp/server/ls.go:36-181]()

## Configuration Data Flow

```mermaid
graph LR
    subgraph "Input Sources"
        RegistryYAML["registry.yaml<br/>(Enabled List)"]
        ConfigYAML["config.yaml<br/>(User Values)"]
    end
    
    subgraph "Merging [server.loadRegistryWithConfig]"
        ReadReg["config.ReadRegistry"]
        ReadConf["config.ReadConfig"]
        Merge["Merge user values into<br/>config.Tile.Config"]
    end
    
    subgraph "Output"
        MergedReg["config.Registry<br/>(Single source of truth)"]
    end
    
    RegistryYAML --> ReadReg
    ConfigYAML --> ReadConf
    ReadReg --> Merge
    ReadConf --> Merge
    Merge --> MergedReg
```

**Configuration Merge Strategy**

`config.yaml` is the single source of truth for all config values. The `loadRegistryWithConfig` function ignores any `Config` values in `registry.yaml` and populates the `config.Tile` structure directly from `config.yaml` [cmd/docker-mcp/server/registry_config.go:12-52]().

Sources: [cmd/docker-mcp/server/registry_config.go:12-52]()

---

