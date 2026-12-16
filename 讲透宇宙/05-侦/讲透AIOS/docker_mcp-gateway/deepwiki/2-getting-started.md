<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/docker-mcp/commands/feature.go](cmd/docker-mcp/commands/feature.go)
- [cmd/docker-mcp/commands/feature_test.go](cmd/docker-mcp/commands/feature_test.go)
- [cmd/docker-mcp/commands/gateway.go](cmd/docker-mcp/commands/gateway.go)
- [cmd/docker-mcp/commands/gateway_test.go](cmd/docker-mcp/commands/gateway_test.go)
- [docs/catalog.md](docs/catalog.md)
- [docs/generator/reference/docker_mcp_feature_enable.yaml](docs/generator/reference/docker_mcp_feature_enable.yaml)
- [docs/generator/reference/mcp_feature_enable.md](docs/generator/reference/mcp_feature_enable.md)
- [docs/mcp-gateway.md](docs/mcp-gateway.md)
- [docs/security.md](docs/security.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [img/enable_toolkit.png](img/enable_toolkit.png)

</details>



This page provides an orientation to the `docker-mcp` CLI plugin: what it is, what you need to run it, and how the pieces fit together before you dive into detailed installation (see [Installation](#2.1)), a step-by-step example (see [Quick Start Guide](#2.2)), or the full command reference (see [CLI Command Overview](#2.3)).

For a deeper explanation of the architecture and terminology, see [System Architecture](#1.1) and [Key Concepts](#1.2).

---

## What You Are Setting Up

`docker-mcp` is a Docker CLI plugin that acts as a gateway between AI clients (Claude Desktop, Cursor, VS Code, etc.) and MCP servers running as Docker containers. You install it once, configure which MCP servers to run, and point your AI client at the gateway.

**Typical data flow:**

```mermaid
flowchart LR
    AI["AI Client\n(e.g. Claude Desktop)"] -->|"MCP protocol"| GW["docker mcp gateway run\n(Gateway.Run)"]
    GW -->|"stdio / Docker exec"| S1["MCP Server A\n(Docker container)"]
    GW -->|"stdio / Docker exec"| S2["MCP Server B\n(Docker container)"]
    GW -->|"stdio / Docker exec"| S3["MCP Server N\n(Docker container)"]
```

Sources: [README.md:226-234](), [docs/mcp-gateway.md:1-12](), [cmd/docker-mcp/commands/gateway.go:183-183]()

---

## Prerequisites

| Requirement | Version / Notes |
|---|---|
| Docker Desktop | 4.59+ with MCP Toolkit feature enabled [README.md:38-44]() |
| Docker Engine (non-Desktop) | Any recent version; set `DOCKER_MCP_IN_CONTAINER=1` [README.md:69-77]() |
| Go | 1.24+ (only required if building from source) [README.md:45-45]() |

**Configuration Modes:**

The gateway operates in two configuration modes controlled by the `profiles` feature flag. In Docker Desktop, profiles are enabled by default. In other environments, they must be enabled manually.

| Mode | When Active | Configuration Storage |
|---|---|---|
| **Modern (Profiles)** | `profiles` feature enabled [cmd/docker-mcp/commands/gateway.go:106-106]() | SQLite database at `~/.docker/mcp/mcp-toolkit.db` |
| **Legacy (Files)** | `profiles` feature disabled [cmd/docker-mcp/commands/gateway.go:61-64]() | YAML files: `registry.yaml`, `catalog.yaml`, `config.yaml` |

To enable profiles mode outside Docker Desktop:
```bash
docker mcp feature enable profiles
```

Sources: [README.md:79-84](), [cmd/docker-mcp/commands/feature.go:90-95](), [cmd/docker-mcp/commands/gateway.go:71-89]()

---

## Plugin Entry Point

The plugin binary is named `docker-mcp`. When placed in `~/.docker/cli-plugins/`, the Docker CLI exposes it as the `docker mcp` subcommand.

**How the binary relates to CLI commands:**

```mermaid
flowchart TD
    BIN["docker-mcp binary"] --> ROOT["commands.Root"]
    ROOT --> GW["gatewayCommand\n(docker mcp gateway)"]
    ROOT --> SRV["serverCommand\n(docker mcp server)"]
    ROOT --> CAT["catalogCommand\n(docker mcp catalog)"]
    ROOT --> PROF["profileCommand\n(docker mcp profile)"]
    ROOT --> CLI["clientCommand\n(docker mcp client)"]
    ROOT --> TOOLS["toolsCommand\n(docker mcp tools)"]
    ROOT --> FEAT["featureCommand\n(docker mcp feature)"]
    
    GW --> RUN["runCmd\n(gateway run)"]
    RUN --> NEWGW["gateway.NewGateway"]
    NEWGW --> GWRUN["Gateway.Run"]
    
    FEAT --> FE["featureEnableCommand\n(feature enable)"]
```

Sources: [cmd/docker-mcp/commands/gateway.go:19-23](), [cmd/docker-mcp/commands/gateway.go:183-183](), [cmd/docker-mcp/commands/feature.go:15-23](), [README.md:47-65]()

---

## Configuration Storage

The gateway stores configuration under `~/.docker/mcp/` by default. The storage mechanism depends on the active mode:

### Modern Mode (Profiles Enabled)
When the `profiles` feature is enabled, the system uses a SQLite database to manage complex relationships between working sets, catalogs, and servers.

| File | Purpose |
|---|---|
| `mcp-toolkit.db` | SQLite database storing profiles, catalogs, servers, and configuration |

### Legacy Mode (Profiles Disabled)
In legacy mode, the gateway relies on flat YAML files for configuration.

| File | Purpose | Default Flag / Path |
|---|---|---|
| `registry.yaml` | Enabled MCP servers | `--registry` [docs/mcp-gateway.md:104-104]() |
| `config.yaml` | Per-server runtime configuration | `--config` [docs/mcp-gateway.md:96-96]() |
| `tools.yaml` | Tool allowlist per server | `--tools-config` [cmd/docker-mcp/commands/gateway.go:30-30]() |
| `docker-mcp.yaml` | Server catalog definitions | `--catalog` [docs/mcp-gateway.md:95-95]() |

Sources: [cmd/docker-mcp/commands/gateway.go:71-89](), [docs/mcp-gateway.md:92-113](), [docs/catalog.md:1-3]()

---

## Typical First-Use Workflow

**Workflow: Modern Mode (Profiles)**

The recommended workflow for users with the `profiles` feature enabled:

```mermaid
sequenceDiagram
    participant U as "User"
    participant CLI as "docker mcp CLI"
    participant DB as "mcp-toolkit.db"
    participant GW as "Gateway.Run"
    participant AI as "AI Client"

    U->>CLI: "docker mcp catalog pull mcp/docker-mcp-catalog"
    CLI->>DB: "Store OCI catalog metadata"
    
    U->>CLI: "docker mcp profile create --name dev --server catalog://.../github"
    CLI->>DB: "Create profile 'dev' with GitHub server"

    U->>CLI: "docker mcp client connect cursor --profile dev"
    CLI-->>U: "Cursor config.json updated"

    U->>GW: "docker mcp gateway run --profile dev"
    GW->>DB: "Load profile 'dev'"
    GW-->>U: "Gateway listening (stdio)"

    AI->>GW: "initialize (MCP protocol)"
    GW-->>AI: "tools/list (GitHub tools)"
```

Sources: [README.md:86-124](), [cmd/docker-mcp/commands/gateway.go:83-87](), [cmd/docker-mcp/commands/feature.go:90-95]()

---

## Key Commands at a Glance

### Modern Mode (Profiles) Commands
| Command | What it does |
|---|---|
| `docker mcp catalog pull <oci-ref>` | Pulls a catalog from an OCI registry [README.md:123-123]() |
| `docker mcp profile create --name <n>` | Creates a new named profile [README.md:100-101]() |
| `docker mcp profile server add <p>` | Adds a server to a profile [README.md:137-138]() |
| `docker mcp profile config <p> --set` | Configures server settings [README.md:148-148]() |
| `docker mcp profile tools <p> --enable` | Enables specific tools [README.md:163-164]() |
| `docker mcp gateway run --profile <p>` | Starts gateway with a specific profile [docs/mcp-gateway.md:34-34]() |

### Legacy Mode (File-based) Commands
| Command | What it does |
|---|---|
| `docker mcp catalog import <file>` | Imports a catalog YAML file [docs/catalog.md:79-80]() |
| `docker mcp server enable <name>` | Adds server to `registry.yaml` [README.md:29-29]() |
| `docker mcp gateway run --servers <s1>` | Starts gateway with specific servers [docs/mcp-gateway.md:19-19]() |

### Universal Commands
| Command | What it does |
|---|---|
| `docker mcp feature enable <flag>` | Enables an experimental feature [cmd/docker-mcp/commands/feature.go:37-37]() |
| `docker mcp tools ls` | Lists all tools currently available [docs/troubleshooting.md:37-37]() |
| `docker mcp tools call <tool>` | Calls a tool directly for testing [docs/troubleshooting.md:43-43]() |

Sources: [README.md:86-172](), [docs/catalog.md:24-133](), [cmd/docker-mcp/commands/feature.go:15-32]()

---

## Transport Modes

The gateway supports three transport modes, selected with `--transport`:

| Mode | Flag | Use case |
|---|---|---|
| `stdio` | *(default)* | Single AI client; client spawns gateway as a subprocess [docs/mcp-gateway.md:12-13]() |
| `sse` | `--transport sse` | Multiple clients; Server-Sent Events over HTTP [docs/mcp-gateway.md:15-16]() |
| `streaming` | `--transport streaming` | Multiple clients; HTTP streaming [docs/mcp-gateway.md:15-16]() |

For `stdio` mode, AI clients (like Claude Desktop) are configured to run the `docker mcp` command directly.

```json
{
    "mcpServers": {
        "MCP_DOCKER": {
            "command": "docker",
            "args": ["mcp", "gateway", "run"]
        }
    }
}
```

Sources: [docs/mcp-gateway.md:39-52](), [cmd/docker-mcp/commands/gateway.go:117-123]()

---

## Troubleshooting First Steps

If the gateway fails to start or tools are missing, use the following flags to inspect the initialization:

*   `--verbose`: Enables detailed logging [docs/mcp-gateway.md:25-25]()
*   `--dry-run`: Starts the gateway to validate config without listening for connections [docs/mcp-gateway.md:98-98]()
*   `--log-calls`: Logs every tool request and response [docs/mcp-gateway.md:101-101]()

Example debug command:
```bash
docker mcp gateway run --verbose --dry-run
```

Sources: [docs/troubleshooting.md:6-20]()

---

