<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 13 Configuration Reference · fetched 2026-11-16 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/backup/dump.go](cmd/docker-mcp/backup/dump.go)
- [cmd/docker-mcp/backup/restore.go](cmd/docker-mcp/backup/restore.go)
- [cmd/docker-mcp/backup/types.go](cmd/docker-mcp/backup/types.go)
- [cmd/docker-mcp/commands/feature.go](cmd/docker-mcp/commands/feature.go)
- [cmd/docker-mcp/commands/feature_test.go](cmd/docker-mcp/commands/feature_test.go)
- [cmd/docker-mcp/commands/gateway.go](cmd/docker-mcp/commands/gateway.go)
- [cmd/docker-mcp/commands/gateway_test.go](cmd/docker-mcp/commands/gateway_test.go)
- [docs/generator/reference/docker_mcp_feature_enable.yaml](docs/generator/reference/docker_mcp_feature_enable.yaml)
- [docs/generator/reference/mcp_feature_enable.md](docs/generator/reference/mcp_feature_enable.md)

</details>



This page describes all configuration files, feature flags, and environment variables used by the Docker MCP Gateway. It covers file formats, default locations, how files relate to each other, and how the gateway loads them at startup.

For documentation on the CLI commands that manipulate these files (e.g., `docker mcp config`, `docker mcp feature`, `docker mcp server enable`), see the [CLI Reference](#12). For how the gateway loads and watches configuration at runtime, see [Configuration System](#3.2).

---

## Overview

The gateway uses several distinct configuration files, each controlling a different aspect of behavior. Most files live under `~/.docker/mcp/` and are resolved relative to that directory when relative paths are given.

| File | Default Location | Purpose |
|---|---|---|
| `registry.yaml` | `~/.docker/mcp/registry.yaml` | List of enabled MCP servers (Legacy) |
| `config.yaml` | `~/.docker/mcp/config.yaml` | Per-server configuration values (Legacy) |
| `tools.yaml` | `~/.docker/mcp/tools.yaml` | Tool allowlists per server (Legacy) |
| `docker-mcp.yaml` | `~/.docker/mcp/catalogs/docker-mcp.yaml` | Default Docker MCP catalog |
| `config.json` | `~/.docker/config.json` | Feature flag storage (Docker CLI config) |
| `mcp-toolkit.db` | `~/.docker/mcp/mcp-toolkit.db` | SQLite database for profiles and working sets (Modern) |

In-container deployments (when `DOCKER_MCP_IN_CONTAINER=1`) use a different set of defaults and load the catalog from a remote URL instead of a local file. See [Standalone Gateway Deployment](#11.1) for details.

Sources: [cmd/docker-mcp/commands/gateway.go:33-60](), [cmd/docker-mcp/commands/feature.go:20-23]()

---

## Configuration File Relationships

**How configuration files are assembled at gateway startup:**

```mermaid
flowchart TD
    A["gateway run"] --> B["setLegacyDefaults()"]
    B --> C["registry.yaml\n~/.docker/mcp/registry.yaml"]
    B --> D["config.yaml\n~/.docker/mcp/config.yaml"]
    B --> E["tools.yaml\n~/.docker/mcp/tools.yaml"]
    B --> F["docker-mcp.yaml\n~/.docker/mcp/catalogs/"]
    C --> G["loadRegistryWithConfig()"]
    D --> G
    G --> H["Enabled servers + merged config"]
    E --> I["Tool allowlist filtering"]
    F --> J["Server definitions\n(catalog)"]
    H --> K["Gateway\nclient pool"]
    I --> K
    J --> K
```

Sources: [cmd/docker-mcp/commands/gateway.go:125-138](), [cmd/docker-mcp/backup/dump.go:12-56]()

---

## Default Path Resolution

The `setLegacyDefaults` function sets the following defaults when the gateway is not using the profiles/working-set mode:

```
On-host (default):
  --catalog    → docker-mcp.yaml          (relative to ~/.docker/mcp/catalogs/)
  --registry   → registry.yaml            (relative to ~/.docker/mcp/)
  --config     → config.yaml              (relative to ~/.docker/mcp/)
  --tools-config → tools.yaml             (relative to ~/.docker/mcp/)

In-container (DOCKER_MCP_IN_CONTAINER=1):
  --catalog    → https://desktop.docker.com/mcp/catalog/v2/catalog.yaml
  (registry, config, tools-config are not defaulted)
```

All of these defaults can be overridden via CLI flags. Multiple files of each type can be supplied; they are merged in the order provided.

Sources: [cmd/docker-mcp/commands/gateway.go:33-60](), [cmd/docker-mcp/commands/gateway.go:109-111]()

---

## Catalog Path Precedence

When determining which catalog files to load, the gateway applies this priority order:

```mermaid
flowchart LR
    D["Default catalogs\n(--catalog flag)"] --> M["buildUniqueCatalogPaths()"]
    C["Configured catalogs\n(catalog management system)"] --> M
    A["Additional catalogs\n(--additional-catalog flag)"] --> M
    M --> R["Final ordered\ncatalog list\n(duplicates removed)"]
```

Sources: [cmd/docker-mcp/commands/gateway.go:125-134](), [cmd/docker-mcp/commands/gateway_test.go:171-227]()

---

## Configuration Files

Detailed format documentation for each file is in the child pages of this section:

- **[registry.yaml](#13.3)** — Stores the list of servers the user has enabled via `docker mcp server enable`. Each entry maps a server name to its image or remote reference.
- **[config.yaml](#13.4)** — Stores per-server configuration key-value pairs. Values here are merged with registry entries before the gateway starts backend containers.
- **[tools.yaml](#13.5)** — Defines tool allowlists. When present for a server, the gateway filters out any tool not in the allowlist.
- **[catalog.yaml](#13.6)** — Defines available MCP servers that users can enable.
- **[Profile Database Schema](#13.7)** — Documents the SQLite schema used in modern mode for profiles and catalogs.

---

## Feature Flags

Feature flags are stored in the Docker CLI configuration file at `~/.docker/config.json` under the `features` key. They are read at gateway startup.

**Storage format in `~/.docker/config.json`:**

```json
{
  "features": {
    "dynamic-tools": "enabled",
    "oauth-interceptor": "enabled",
    "mcp-oauth-dcr": "disabled"
  }
}
```

**Available feature flags:**

| Feature Flag | Default | Description |
|---|---|---|
| `oauth-interceptor` | disabled | Intercepts GitHub OAuth 401 responses and provides OAuth URLs automatically |
| `mcp-oauth-dcr` | **enabled** | Dynamic Client Registration for OAuth — auto-registers public OAuth clients |
| `dynamic-tools` | **enabled** | Exposes built-in management tools (`mcp-find`, `mcp-add`, `mcp-remove`) |
| `tool-name-prefix` | disabled | Prefixes every tool name with its server name (e.g., `github:search`) |
| `use-embeddings` | disabled | Enables vector similarity search for tool discovery |
| `profiles` | disabled | Enables `docker mcp profile` commands (CE mode only) |

Feature flags are managed via `docker mcp feature enable <name>` and `docker mcp feature disable <name>`. See [Feature Flags](#13.1) for the detailed reference page.

**Feature flag evaluation flow:**

```mermaid
flowchart TD
    CF["~/.docker/config.json\nfeatures map"] --> E["isFeatureEnabledFromConfig()"]
    E --> DEF{"Key present\nin map?"}
    DEF -- "No" --> DFLTS{"Default-enabled\nfeature?\nmcp-oauth-dcr\ndynamic-tools"}
    DFLTS -- "Yes" --> TRUE["true"]
    DFLTS -- "No" --> FALSE["false"]
    DEF -- "Yes" --> VAL{"value ==\n'enabled'?"}
    VAL -- "Yes" --> TRUE
    VAL -- "No" --> FALSE
```

Sources: [cmd/docker-mcp/commands/feature.go:57-62](), [cmd/docker-mcp/commands/feature_test.go:42-78](), [cmd/docker-mcp/commands/gateway_test.go:10-51]()

---

## Environment Variables

The following environment variables are recognized by the gateway. Full details are in [Environment Variables](#13.2).

| Variable | Purpose | Default |
|---|---|---|
| `DOCKER_MCP_IN_CONTAINER` | Switches to in-container mode with container-appropriate defaults | unset |
| `CLAUDE_CONFIG_DIR` | Directory for Claude Desktop configuration integration | unset |
| `DOCKER_MCP_METRICS_INTERVAL` | Interval for exporting telemetry metrics | unset |

Sources: [cmd/docker-mcp/commands/gateway.go:33-46]()

---

## Secrets Configuration

The `--secrets` flag controls how the gateway resolves secret values for MCP servers. It accepts a colon-separated list of sources:

| Value | Behavior |
|---|---|
| `docker-desktop` | Reads secrets from Docker Desktop's Secrets Engine |
| `/path/to/.env` | Reads key-value pairs from a `.env` file |
| `docker-desktop:/run/secrets/mcp_secret:/.env` | Checks multiple sources in order (first match wins) |

The on-host default is `docker-desktop`. The in-container default is `docker-desktop:/run/secrets/mcp_secret:/.env`.

Sources: [cmd/docker-mcp/commands/gateway.go:37-60]()

---

## Runtime Configuration (Working Sets / Profiles)

When the `profiles` feature is enabled, the gateway can load configuration from a named working set stored in the SQLite database (`~/.docker/mcp/mcp-toolkit.db`) instead of flat YAML files.

In this mode, the `--profile` flag is mutually exclusive with legacy flags like `--servers`, `--registry`, and `--config`. If no profile is specified and the feature is enabled, it defaults to the `default` profile.

See [Profile Integration with Gateway](#4.7) and [Working Set Concepts](#4.1) for details.

Sources: [cmd/docker-mcp/commands/gateway.go:71-88](), [cmd/docker-mcp/commands/feature.go:90-94]()

---

