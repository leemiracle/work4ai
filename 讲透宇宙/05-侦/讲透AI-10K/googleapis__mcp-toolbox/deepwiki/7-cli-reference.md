<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 7 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.golangci.yaml](.golangci.yaml)
- [cmd/internal/config.go](cmd/internal/config.go)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/internal/invoke/command.go](cmd/internal/invoke/command.go)
- [cmd/internal/invoke/command_test.go](cmd/internal/invoke/command_test.go)
- [cmd/internal/migrate/command.go](cmd/internal/migrate/command.go)
- [cmd/internal/migrate/command_test.go](cmd/internal/migrate/command_test.go)
- [cmd/internal/options.go](cmd/internal/options.go)
- [cmd/internal/options_test.go](cmd/internal/options_test.go)
- [cmd/internal/skills/command.go](cmd/internal/skills/command.go)
- [cmd/internal/skills/command_test.go](cmd/internal/skills/command_test.go)
- [cmd/internal/skills/generator.go](cmd/internal/skills/generator.go)
- [cmd/internal/skills/generator_test.go](cmd/internal/skills/generator_test.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [docs/en/documentation/configuration/prebuilt-configs/_index.md](docs/en/documentation/configuration/prebuilt-configs/_index.md)
- [docs/en/documentation/configuration/skills/_index.md](docs/en/documentation/configuration/skills/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [docs/en/reference/cli.md](docs/en/reference/cli.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [internal/testutils/mocks.go](internal/testutils/mocks.go)
- [internal/tools/toolsets_test.go](internal/tools/toolsets_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)

</details>



The `mcp-toolbox` binary serves as the primary command-line interface for interacting with the MCP Toolbox for Databases. This CLI provides comprehensive control and management capabilities through subcommands that enable running the server, invoking tools directly, generating AI agent-compatible skills, and migrating legacy configurations.

## Command Overview

The CLI leverages the `cobra` library framework to implement the root command named `toolbox`, which manages global flags and directs specific tasks to subcommands instantiated in the codebase [cmd/root.go:47-134]().

### Key Subcommands

| Subcommand        | Purpose                                                  |
|-------------------|----------------------------------------------------------|
| `serve`           | Start the MCP server supporting both Stdio and SSE transports. Initializes configured data sources, tools, and server resources. |
| `invoke`          | Directly execute a tool from the command line, useful for testing and scripting. |
| `skills-generate` | Generate portable skill packages (including `SKILL.md` and Node.js scripts) for AI agent integration. |
| `migrate`         | Convert legacy nested YAML configuration files into the v1.0.0 flat format for compatibility with modern MCP Toolbox versions. |

The subcommands are registered on the root CLI command during initialization and share common tooling options [cmd/root.go:97-134]().

## Global and Server Flags

These flags are defined globally and govern configuration, server lifecycle behavior, network settings, and observability options for the MCP Toolbox instance when serving or otherwise interacting with tools.

### Configuration and Reloading

- `--config`: Specifies a single YAML file path containing the tool configuration [docs/en/reference/cli.md:31-31]().
- `--configs`: Specifies multiple YAML files to merge as tool configurations [docs/en/reference/cli.md:32-32]().
- `--config-folder`: Directory path with YAML tool configuration files; all `.yaml` and `.yml` files are merged [docs/en/reference/cli.md:33-33]().
- `--prebuilt`: Load prebuilt database and tool configurations optimized for common sources like `postgres`, `bigquery`, and `alloydb-postgres` [internal/prebuiltconfigs/prebuiltconfigs_test.go:24-66]().
- `--disable-reload`: Disable dynamic auto-reloading of updated config files at runtime [cmd/root.go:121-121]().
- `--poll-interval`: Interval in seconds to poll config files for changes if auto-reload is enabled [cmd/root.go:123-123]().
- `--ignore-unknown-tools`: Skip and warn on unknown or unsupported tool types instead of failing at startup [cmd/root.go:122-122]().

### Network and Transport Configuration

- `--address` (`-a`): The network interface address for the server to bind (default `127.0.0.1`) [internal/server/config.go:44-44]().
- `--port` (`-p`): The port number the server listens on (default `5000`) [internal/server/config.go:46-46]().
- `--stdio`: Enables the MCP Server to use the Stdio transport protocol instead of HTTP [internal/server/config.go:81-81]().
- `--allowed-origins`: List of origins allowed for Cross-Origin Resource Sharing (CORS) [internal/server/config.go:97-97]().
- `--allowed-hosts`: List of hosts allowed to access the server (prevents DNS rebinding attacks) [internal/server/config.go:99-99]().
- `--tls-cert` / `--tls-key`: PEM encoded TLS certificate and private key files for HTTPS support [internal/server/config.go:48-50]().

### Observability, API, and Runtime

- `--log-level`: Logging verbosity threshold (`debug`, `info`, `warn`, `error`) [internal/server/config.go:134-153]().
- `--logging-format`: Logging format, either `standard` or `json` [internal/server/config.go:108-137]().
- `--ui`: Enables the embedded web UI served at `/ui` endpoint [internal/server/config.go:89-89]().
- `--enable-api`: Activate the legacy `/api` REST endpoint [internal/server/config.go:91-91]().
- `--telemetry-gcp`: Enable exporting traces and metrics to Google Cloud Monitoring [internal/server/config.go:75-76]().
- `--telemetry-otlp`: Export telemetry via OpenTelemetry Protocol to specified endpoint [internal/server/config.go:77-77]().
- `--sql-commenter`: Prepend SQLCommenter-formatted comments to executed SQL statements for observability [internal/server/config.go:83-83]().

Sources: [cmd/root.go:116-125](), [internal/server/config.go:40-115](), [docs/en/reference/cli.md:11-40]()

## Subcommand Overview

### serve

The `serve` subcommand launches the MCP server to listen for tool invocation requests. It initializes all configured data sources, authentication services, embedding models, tools, prompts, resources, and groups. The server supports SSE over HTTP as well as Stdio transport modes.

This command handles dynamic reloading of configuration files unless disabled, and manages telemetry and logging as per configured flags [cmd/internal/serve/command.go:20-58]().

### invoke

The `invoke` subcommand enables direct invocation of a specified tool from the CLI with parameters. This is primarily intended for testing and scripting purposes in a CLI context, without requiring an MCP client to send requests.

A typical usage pattern:
```
toolbox invoke <tool-name> [parameters...]
```
This executes the given tool with specified parameters and outputs the result, facilitating quick local validation or automation workflows [cmd/internal/invoke/command.go:10-46]().

### skills-generate

This command generates agent-ready skills from the toolbox configuration. It produces a `SKILL.md` manifest file summarizing the skill and a directory of Node.js scripts to invoke the tooling for AI agents.

Skill generation can target a specific toolset or group, or encompass all tools if not filtered. The generated skill structure is compatible with the agentskills.io format and supports several customization flags such as license headers and invocation mode (e.g., `npx` or binary) [cmd/internal/skills/command.go:40-80]().

For detailed usage and implementation, see [Agent Skills Generation](#7.1) child page.

### migrate

The `migrate` subcommand automates the process of upgrading legacy nested YAML configurations into the current flat v1.0.0 format. It validates the new configuration and supports dry-run mode for safety. This facilitates seamless upgrades of existing toolbox deployments [cmd/internal/migrate/command.go:30-60]().

For detailed instructions and design, see [Configuration Migration (migrate command)](#7.2) child page.

## CLI to Server Configuration Flow

The diagram below illustrates how the CLI input binds to server runtime entities, focusing on configuration parsing and initialization.

```mermaid
graph TD
    CLI["Command Line: toolbox <subcommand> [flags]"]
    PersistFlags["Global Flags Parsing\n(e.g. --config, --port)"]
    ToolboxOpts["internal.ToolboxOptions struct"]
    ServerCfg["server.ServerConfig"]
    Initialize["server.InitializeConfigs(ctx, cfg)"]
    Sources["sources.Source map"]
    Auths["auth.AuthService map"]
    Embeddings["embeddingmodels.EmbeddingModel map"]
    Tools["tools.Tool map"]
    Prompts["prompts.Prompt map"]
    Resources["resources.Resource map"]
    Groups["group.Group map"]

    CLI --> PersistFlags
    PersistFlags --> ToolboxOpts
    ToolboxOpts --> ServerCfg
    ServerCfg --> Initialize
    Initialize --> Sources
    Initialize --> Auths
    Initialize --> Embeddings
    Initialize --> Tools
    Initialize --> Prompts
    Initialize --> Resources
    Initialize --> Groups
```

Sources: [cmd/root.go:97-134](), [internal/server/server.go:75-193]()

## Skills-Generate Logical Flow

This diagram maps the natural user intent of generating skills for AI agents to the internal code modules handling skills generation and file output.

```mermaid
graph TD
  NL["Natural Language Input: 'Generate skills for my BigQuery toolset'"]

  SCmd["cmd/internal/skills/NewCommand()"]
  Run["cmd/internal/skills/command.go: run()"]
  Collect["collectContents() - Collect tools and descriptions"]
  Gen["cmd/internal/skills/generateSkillMarkdown()"]
  MDFile["Output: SKILL.md"]
  NodeJS["Node.js scripts (*.js)"]
  EnvMapping["Environment Variable Mapping"]
  ExecScripts["SpawnNodeProcess with child_process"]

  NL --> SCmd
  SCmd --> Run
  Run --> Collect
  Run --> Gen
  Gen --> MDFile
  Gen --> NodeJS
  NodeJS --> EnvMapping
  NodeJS --> ExecScripts
```

Sources: [cmd/internal/skills/command.go:56-80](), [cmd/internal/skills/generator.go:60-270]()

## Child Pages

- [Agent Skills Generation](#7.1) — Comprehensive detail on the `skills-generate` subcommand, including SKILL.md templates, Node.js script generation per tool, environment variable mappings, and integration with agentskills.io. Also covers maintainer skills for triaging and review automation.

- [Configuration Migration (migrate command)](#7.2) — Detailed description and examples of the `migrate` subcommand for upgrading legacy nested YAML tool configurations to the v1.0.0 flat format, including validation and dry-run options.

---

For a deep dive into the usage, flags, and behavior of each subcommand, please refer to their respective child pages listed above.

Sources:  
[cmd/root.go:47-134](), [cmd/internal/serve/command.go:10-75](), [cmd/internal/invoke/command.go:10-45](), [cmd/internal/skills/command.go:40-80](), [cmd/internal/migrate/command.go:25-60](), [internal/server/config.go:35-113](), [docs/en/reference/cli.md:10-41]()

---

