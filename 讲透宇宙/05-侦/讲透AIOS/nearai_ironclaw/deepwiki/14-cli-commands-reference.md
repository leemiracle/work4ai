<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 14 CLI Commands Reference · fetched 2026-11-16 -->

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app/ironclaw_cli/src/commands/serve.rs](crates/app/ironclaw_cli/src/commands/serve.rs)
- [crates/app/ironclaw_cli/tests/docs_cli_reference.rs](crates/app/ironclaw_cli/tests/docs_cli_reference.rs)
- [crates/app/ironclaw_cli/tests/smoke.rs](crates/app/ironclaw_cli/tests/smoke.rs)
- [crates/extensions/ironclaw_extension_registry/tests/docs_manifest_schema_version.rs](crates/extensions/ironclaw_extension_registry/tests/docs_manifest_schema_version.rs)
- [crates/product/ironclaw_openai_compat/tests/docs_responses_contract.rs](crates/product/ironclaw_openai_compat/tests/docs_responses_contract.rs)
- [crates/product/ironclaw_webui/README.md](crates/product/ironclaw_webui/README.md)
- [crates/product/ironclaw_webui/src/lib.rs](crates/product/ironclaw_webui/src/lib.rs)
- [crates/product/ironclaw_webui/tests/serve_loop.rs](crates/product/ironclaw_webui/tests/serve_loop.rs)
- [docs/api/responses.mdx](docs/api/responses.mdx)
- [docs/internal/plans/2026-08-07-doc-truth-pipeline.md](docs/internal/plans/2026-08-07-doc-truth-pipeline.md)
- [docs/using/cli.mdx](docs/using/cli.mdx)

</details>



This page provides a high-level reference for the `ironclaw` command-line interface. It serves as an entry point for understanding the binary structure, global command groups, and diagnostic tools. Detailed reference for specific command groups is covered in the child pages.

For the interactive REPL experience (slash commands like `/help`, `/undo`, `/compact`), see [CLI Interface (REPL)](_top) (or section 4.1). For the setup wizard invoked on first run, see [Interactive Setup Wizard](_top) (or section 2.2).

---

## Binary Entry Point

The CLI is implemented in `crates/app/ironclaw_cli` using `clap` with derive macros. The root structure `Cli` contains an optional `Command` enum variant. If no subcommand is provided, the runtime defaults to the `serve` command [crates/app/ironclaw_cli/src/commands/serve.rs:93-117](). The application entry point initializes the runtime and dispatches execution based on parsed arguments.

**Natural Language to Code Mapping: CLI Root**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["User types 'ironclaw extension list'"]
    end

    subgraph "Code Entity Space"
        CliStruct["Cli struct (crates/app/ironclaw_cli/src/cli.rs)"]
        CommandEnum["Command enum (crates/app/ironclaw_cli/src/commands/mod.rs)"]
        Handler["handle_extension (crates/app/ironclaw_cli/src/commands/extension.rs)"]
    end

    UserCmd -- "parsed by clap" --> CliStruct
    CliStruct -- "contains" --> CommandEnum
    CommandEnum -- "dispatches to" --> Handler
```
Sources: [crates/app/ironclaw_cli/tests/smoke.rs:1-26](), [crates/app/ironclaw_cli/src/commands/serve.rs:93-117]()

---

## Command Inventory

The `ironclaw` CLI organizes functionality into domain-specific subcommands. This structure allows managing extensions, model providers, system configuration, and background services from a single binary.

**CLI command tree mapping Command enum variants to handler modules**

```mermaid
graph LR
    Cli["Cli struct"]
    
    Cli --> command["command: Option<Command>"]
    
    command --> Onboard["onboard (Setup Wizard)"]
    command --> Serve["serve (Default)"]
    command --> Config["config (Configuration Management)"]
    command --> Doctor["doctor (Diagnostics)"]
    command --> Extension["extension (WASM/Tool Management)"]
    command --> Mcp["mcp (Model Context Protocol)"]
    command --> Models["models (LLM Provider Selection)"]
    command --> Skills["skills (Instruction Gating)"]
    command --> Status["status (Runtime Health)"]
    command --> Service["service (OS Integration)"]

    Onboard --> onboard_logic["Interactive Wizard"]
    Serve --> reborn_runtime["RebornRuntime Composition"]
    Config --> config_child["See Child Page 14.3"]
    Extension --> ext_child["See Child Page 14.2"]
    Mcp --> mcp_child["See Child Page 14.2"]
    Models --> model_child["See Child Page 14.2"]
    Skills --> skills_child["See Child Page 14.3"]
    Service --> service_child["See Child Page 14.1"]
```
Sources: [docs/using/cli.mdx:7-124](), [crates/app/ironclaw_cli/tests/docs_cli_reference.rs:35-74]()

---

## Core Commands

### `ironclaw onboard`
The primary configuration path for new installations. It guides the user through database setup, authentication, and secret encryption using the system keychain [docs/using/cli.mdx:41](). It persists bootstrap variables to the runtime home directory.
For details, see [Serve, Run, and Onboard Commands](#14.1).

### `ironclaw serve`
Starts the unified Reborn runtime, including the WebChat v2 HTTP gateway, SSE/WebSocket broadcasters, and background trigger pollers [docs/using/cli.mdx:21](). This command hosts the always-on personal assistant server.
For details, see [Serve, Run, and Onboard Commands](#14.1).

### `ironclaw status`
Displays a comprehensive health report of the runtime, including the `reborn_home` path, active profile, database connectivity, and model provider status [docs/using/cli.mdx:24]().
For details, see [Serve, Run, and Onboard Commands](#14.1).

---

## Subcommand Groups Reference

Each major functional area of the CLI is detailed in a dedicated child page.

| Subcommand Group | Purpose | Detail Link |
| :--- | :--- | :--- |
| **Serve, Run, and Onboard** | Manage server processes, single-shot execution, REPL, and the onboarding wizard. | [Serve, Run, and Onboard Commands](#14.1) |
| **Extension, Model, and MCP** | Extension search/install/remove, model listing/provider selection, and MCP commands. | [Extension, Model, and MCP Commands](#14.2) |
| **Configuration and Skills** | Dotted-path configuration access (`config.toml`) and skills activation/management. | [Configuration and Skills Commands](#14.3) |

---

## Diagnostic and System Mapping

The CLI interacts with underlying Reborn kernel and substrate crates to report system state and execute commands.

**Natural Language to Code Mapping: Diagnostic Flow**

| CLI Command | Code Entity / Service | Substrate Involved |
| :--- | :--- | :--- |
| `ironclaw serve` | `ServeCommand::execute()` [crates/app/ironclaw_cli/src/commands/serve.rs:120]() | `ironclaw_webui`, `ironclaw_composition` [crates/product/ironclaw_webui/README.md:3-8]() |
| `ironclaw config list` | `ConfigCommand::list()` [docs/using/cli.mdx:44]() | `ironclaw_config`, `ironclaw_secrets` [docs/using/cli.mdx:56-60]() |
| `ironclaw extension search` | `ExtensionCommand::search()` [docs/using/cli.mdx:90]() | `ironclaw_extension_registry` [crates/extensions/ironclaw_extension_registry/tests/docs_manifest_schema_version.rs:1-12]() |

Sources: [docs/using/cli.mdx:1-163](), [crates/app/ironclaw_cli/src/commands/serve.rs:92-121]()

---

