<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 12 CLI Reference · fetched 2026-11-16 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog.go](cmd/docker-mcp/commands/catalog.go)
- [cmd/docker-mcp/commands/import.go](cmd/docker-mcp/commands/import.go)
- [cmd/docker-mcp/commands/mcpregistry_test.go](cmd/docker-mcp/commands/mcpregistry_test.go)
- [cmd/docker-mcp/commands/root.go](cmd/docker-mcp/commands/root.go)
- [docs/generator/reference/docker_mcp.yaml](docs/generator/reference/docker_mcp.yaml)
- [docs/generator/reference/docker_mcp_catalog_import.yaml](docs/generator/reference/docker_mcp_catalog_import.yaml)
- [docs/generator/reference/docker_mcp_gateway_run.yaml](docs/generator/reference/docker_mcp_gateway_run.yaml)
- [docs/generator/reference/mcp.md](docs/generator/reference/mcp.md)
- [docs/generator/reference/mcp_catalog_import.md](docs/generator/reference/mcp_catalog_import.md)
- [docs/generator/reference/mcp_gateway_run.md](docs/generator/reference/mcp_gateway_run.md)
- [docs/generator/reference/mcp_import.md](docs/generator/reference/mcp_import.md)
- [pkg/gateway/config.go](pkg/gateway/config.go)
- [test/testdata/mcpregistry/server.remote.json](test/testdata/mcpregistry/server.remote.json)
- [test/testdata/mcpregistry/server.test.json](test/testdata/mcpregistry/server.test.json)
- [test/testdata/mcpregistry/server_cockroach.json](test/testdata/mcpregistry/server_cockroach.json)
- [test/testdata/mcpregistry/server_filesystem.json](test/testdata/mcpregistry/server_filesystem.json)

</details>



This page provides a comprehensive reference for all `docker mcp` commands, their options, and usage patterns. The Docker MCP Gateway exposes its functionality through a hierarchical command-line interface built on the Docker CLI plugin architecture.

For step-by-step tutorials and quick start examples, see [Getting Started](#2). For system architecture concepts, see [System Architecture](#1.1). For configuration file format specifications, see [Configuration Reference](#13).

## Plugin Architecture

The CLI is implemented as a Docker CLI plugin named `docker-mcp`, registered via the `plugin.PersistentPreRunE` hook from `github.com/docker/cli/cli-plugins/plugin` [cmd/docker-mcp/commands/root.go:9-51](). When installed, it appears as `docker mcp`. Two installation modes are supported:

1.  **Docker Desktop Integration**: Bundled as part of the MCP Toolkit, gated by `desktop.CheckFeatureIsEnabled(ctx, "enableDockerMCPToolkit", ...)` [cmd/docker-mcp/commands/root.go:85]().
2.  **Standalone Binary**: Manually installed to `~/.docker/cli-plugins/docker-mcp`.

The root command is constructed by `Root()` in [cmd/docker-mcp/commands/root.go:38-124](). Which subcommands are registered depends on the `features.Features` value passed in, specifically whether `features.IsProfilesFeatureEnabled()` returns true [cmd/docker-mcp/commands/root.go:101-118]().

Sources: [cmd/docker-mcp/commands/root.go:9-118]()

## Command Structure Overview

The `docker mcp` command family is registered in `Root()` at [cmd/docker-mcp/commands/root.go:38-124](). The precise set of available commands depends on whether the `profiles` feature flag is active.

### Command Hierarchy (Default / Profiles Disabled)

**Figure: `docker mcp` subcommand tree — default mode (profiles feature off)**

```mermaid
graph TD
    dockermcp["docker mcp\n(Root)"]

    gateway["gateway\ngatewayCommand()"]
    server["server\nserverCommand()"]
    catalog["catalog\ncatalogCommand()"]
    tools["tools\ntoolsCommand()"]
    client["client\nclientCommand()"]
    config["config\nconfigCommand()"]
    feature["feature\nfeatureCommand()"]
    secret["secret\nsecretCommand()"]
    version["version\nversionCommand()"]

    gatewayrun["gateway run"]

    serverls["server ls"]
    serverenable["server enable"]
    serverdisable["server disable"]
    serverinspect["server inspect"]

    catalogls["catalog ls"]
    catalogshow["catalog show"]
    catalogcreate["catalog create"]
    catalogimport["catalog import"]
    catalogexport["catalog export"]
    catalogfork["catalog fork"]
    catalogrm["catalog rm"]
    catalogupdate["catalog update"]

    toolsls["tools ls"]
    toolscount["tools count"]
    toolsinspect["tools inspect"]
    toolscall["tools call"]

    clientconnect["client connect"]
    clientdisconnect["client disconnect"]
    clientls["client ls"]

    configread["config read"]
    configwrite["config write"]
    configreset["config reset"]

    featureenable["feature enable"]
    featuredisable["feature disable"]
    featurels["feature ls"]

    dockermcp --> gateway
    dockermcp --> server
    dockermcp --> catalog
    dockermcp --> tools
    dockermcp --> client
    dockermcp --> config
    dockermcp --> feature
    dockermcp --> secret
    dockermcp --> version

    gateway --> gatewayrun

    server --> serverls
    server --> serverenable
    server --> serverdisable
    server --> serverinspect

    catalog --> catalogls
    catalog --> catalogshow
    catalog --> catalogcreate
    catalog --> catalogimport
    catalog --> catalogexport
    catalog --> catalogfork
    catalog --> catalogrm
    catalog --> catalogupdate

    tools --> toolsls
    tools --> toolscount
    tools --> toolsinspect
    tools --> toolscall

    client --> clientconnect
    client --> clientdisconnect
    client --> clientls

    config --> configread
    config --> configwrite
    config --> configreset

    feature --> featureenable
    feature --> featuredisable
    feature --> featurels
```

### Feature-Flag Conditional Command Registration

**Figure: Commands registered by `Root()` depending on `features.IsProfilesFeatureEnabled()`**

```mermaid
graph TD
    root["Root()\ncmd/docker-mcp/commands/root.go"]

    always["Always registered"]
    alwayscmds["gatewayCommand()\nserverCommand()\ntoolsCommand()\nclientCommand()\nfeatureCommand()\nsecretCommand()\nversionCommand()\noauthCommand()\nregistryCommand()"]

    profilesoff["profiles feature OFF"]
    profilesoffcmds["catalogCommand()\nconfigCommand()"]

    profileson["profiles feature ON"]
    profilesoncmds["workingSetCommand() → docker mcp profile\ncatalogNextCommand() → docker mcp catalog-next\nobsoleteCommand(\"config\", ...)"]

    root --> always
    always --> alwayscmds

    root --> profilesoff
    profilesoff --> profilesoffcmds

    root --> profileson
    profileson --> profilesoncmds
```

Sources: [cmd/docker-mcp/commands/root.go:38-124](), [docs/generator/reference/docker_mcp.yaml](), [docs/generator/reference/docker_mcp_gateway_run.yaml]()

## Command Groups Overview

Each command group serves a specific purpose within the MCP Gateway ecosystem. The `config` command group is only available when the `profiles` feature is **disabled**; when profiles are enabled, `docker mcp config` is replaced by `docker mcp profile config` [cmd/docker-mcp/commands/root.go:101-109]().

| Command Group | Registered by | Purpose | Details |
| :--- | :--- | :--- | :--- |
| `docker mcp gateway` | `gatewayCommand()` | Start and configure the MCP Gateway runtime | [Gateway Commands](#12.1) |
| `docker mcp server` | `serverCommand()` | Enable, disable, and inspect MCP servers | [Server Commands](#12.2) |
| `docker mcp profile` | `workingSetCommand()` | Create and manage working sets of servers | [Profile Commands](#12.3) |
| `docker mcp catalog` | `catalogCommand()` | Manage server catalogs (Legacy/Modern) | [Catalog Commands](#12.4) |
| `docker mcp tools` | `toolsCommand()` | List, inspect, and call MCP tools | [Tools Commands](#12.5) |
| `docker mcp client` | `clientCommand()` | Configure AI client connections | [Client Commands](#12.6) |
| `docker mcp config` | `configCommand()` | Read/write configuration (Legacy mode) | [Configuration Commands](#12.7) |
| `docker mcp feature` | `featureCommand()` | Manage experimental features | [Feature Commands](#12.8) |
| `docker mcp oauth` | `oauthCommand()` | Revoke and manage OAuth authorizations | [OAuth Commands](#12.9) |
| `docker mcp secret` | `secretCommand()` | Manage secrets in the OS keychain | [Secret Commands](#12.10) |

Sources: [cmd/docker-mcp/commands/root.go:101-118](), [docs/generator/reference/mcp.md:8-18]()

## Common Usage Patterns

### Catalog Management
Users can import catalogs from URLs or files. When the `--mcp-registry` flag is used, specific servers can be imported from an MCP registry into an existing catalog [cmd/docker-mcp/commands/catalog.go:38-73]().

```bash
# Import from URL
docker mcp catalog import https://example.com/my-catalog.yaml

# Import server from MCP registry into existing catalog
docker mcp catalog import my-catalog --mcp-registry https://registry.example.com/server
```

### Gateway Execution
The `gateway run` command is the primary entry point for starting the service. It supports numerous flags for overriding defaults, such as memory limits, CPU allocation, and security settings [docs/generator/reference/mcp_gateway_run.md:8-38]().

```bash
# Start gateway with specific memory and logging
docker mcp gateway run --memory 4Gb --log-calls --verbose
```

Sources: [cmd/docker-mcp/commands/catalog.go:38-73](), [docs/generator/reference/mcp_gateway_run.md:8-38]()

## Global Options and Environment Variables

### Global Flags
Standard Docker CLI flags apply to the `mcp` plugin [docs/generator/reference/docker_mcp.yaml:31-42]().

| Flag | Description |
| :--- | :--- |
| `--help`, `-h` | Display command help |
| `-v`, `--version` | Print version information and quit |

### Key Environment Variables
| Variable | Purpose |
| :--- | :--- |
| `DOCKER_MCP_IN_CONTAINER` | Skips Desktop checks and triggers container-specific logic [cmd/docker-mcp/commands/root.go:67]() |
| `DOCKER_MCP_SHOW_HIDDEN` | Reveals hidden development commands like `oauth` and `registry` [cmd/docker-mcp/commands/root.go:120]() |

Sources: [cmd/docker-mcp/commands/root.go:67-122](), [docs/generator/reference/docker_mcp.yaml:31-42]()

## Technical Specifications

### Default Values Summary
The Gateway runtime uses the following defaults if not specified via CLI flags [docs/generator/reference/docker_mcp_gateway_run.yaml:8-240]():

*   **CPUs**: `1`
*   **Memory**: `2Gb`
*   **Transport**: `stdio`
*   **Block Secrets**: `true`
*   **Watch for Changes**: `true`
*   **Log Calls**: `true`

### File Path Conventions
Configuration and catalogs are resolved relative to `~/.docker/mcp/` by default [docs/generator/reference/docker_mcp_gateway_run.yaml:72-82]().

*   **Catalogs**: `~/.docker/mcp/catalogs/`
*   **Config**: `~/.docker/mcp/config.yaml`
*   **Registry**: `~/.docker/mcp/registry.yaml`

Sources: [docs/generator/reference/docker_mcp_gateway_run.yaml:8-240]()

---

