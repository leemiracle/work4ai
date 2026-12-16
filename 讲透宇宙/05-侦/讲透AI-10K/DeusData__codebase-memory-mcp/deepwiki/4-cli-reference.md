<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · page 4 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [src/cli/cli.c](src/cli/cli.c)
- [src/cli/cli.h](src/cli/cli.h)
- [src/cli/hook_augment.c](src/cli/hook_augment.c)
- [src/main.c](src/main.c)
- [tests/test_cli.c](tests/test_cli.c)

</details>



This page provides a high-level overview of the command-line interface (CLI) usage for the `codebase-memory-mcp` binary. It covers the main commands: `install`, `uninstall`, `update`, `config`, `hook-augment`, the generic `cli` tool mode, and the version/self-update mechanism. For detailed explanations and implementation specifics, refer to the linked child pages covering client adapters, agent profiles, and configuration file editing.

---

## Command Dispatch Overview

When `codebase-memory-mcp` is invoked with command-line arguments, it dispatches to the relevant handler based on the first argument. If no recognized subcommand is provided, it runs the MCP server on stdio using JSON-RPC 2.0.

```mermaid
flowchart TD
    A["main(argc, argv)"] --> B{"argv[1]?"}
    B -- "--version" --> B1["Print version and exit"]
    B -- "install" --> C["cbm_cli_install(args)"]
    B -- "uninstall" --> D["cbm_cli_uninstall(args)"]
    B -- "update" --> E["cbm_cli_update(args)"]
    B -- "cli" --> F["run_cli(args)"]
    B -- "hook-augment" --> H["cbm_cmd_hook_augment()"]
    B -- "config" --> I["cbm_cli_config(args)"]
    B -- "(none/other)" --> G["Start MCP server"]
    G --> G1["cbm_mcp_server_new()"]
    G1 --> G2["cbm_mcp_server_run()"]
```

- Dispatching occurs in `src/main.c`, inspecting `argv[1]` and selecting handlers accordingly.
- The `hook-augment` command is implemented as a lightweight augmenter to integrate with AI coding environments without blocking progress.
- The generic `cli` subcommand runs individual MCP tools with JSON argument parsing.

Sources: [src/main.c:250-300](), [src/cli/hook_augment.c:1-17](), [src/cli/cli.h:35]()

---

## CLI Commands

### `--version`

Outputs the current version of the binary and exits.

```bash
codebase-memory-mcp --version
```

- Uses the `CBM_VERSION` macro (usually set at build time, defaults to `"dev"`).
- Can be queried programmatically via `cbm_cli_get_version()` and set with `cbm_cli_set_version()`.

Sources: [src/cli/cli.c:99-101](), [src/cli/cli.h:21-26]()

---

### `install`

Installs MCP integration by registering the binary as an MCP server with supported AI agents and editors, and installing skill files.

```bash
codebase-memory-mcp install [--dry-run] [--force] [--yes]
```

- Detects user shell RC files (e.g., `.bashrc`, `.zshrc`) for environment setup using `cbm_detect_shell_rc`.
- Installs skill files (e.g., `SKILL.md`) into directories like `~/.claude/skills/`.
- Handles per-agent MCP registration:
  - Claude Code hooks via `cbm_upsert_claude_hooks`.
  - Editor MCP config installs for Cursor/Windsurf/Gemini (`cbm_install_editor_mcp`), VS Code (`cbm_install_vscode_mcp`), Zed (`cbm_install_zed_mcp`).
- The entire publish operation uses a transactional activation sequence (`cbm_activation_transaction_t`) to guarantee atomicity and rollback on failure.

Sources: [src/cli/cli.h:72](), [src/cli/cli.h:114-120](), [src/cli/cli.h:129-147](), [src/cli/cli.h:150-165](), [src/cli/cli.h:180-190](), [src/cli/activation_transaction.h:60-81]()

---

### `uninstall`

Removes MCP registrations and skill files.

```bash
codebase-memory-mcp uninstall [--dry-run]
```

- Removes editor MCP config entries only if the current binary matches installed paths (to avoid erroneous removals).
- Deletes installed skill files.

Sources: [src/cli/cli.h:118-133]()

---

### `update`

Self-updates the installed binary, validating integrity and ensuring safe replacement.

```bash
codebase-memory-mcp update [--dry-run]
```

- Compares current and candidate versions using `cbm_compare_versions` which handles semver with `v` prefixes and `-dev` suffixes.
- Uses a transactional maintenance lock to drain active MCP sessions before a binary swap.
- Performs an atomic binary replacement using platform-appropriate rename strategies.
- On Windows, uses a custom rename workaround (`config_posix_rename_handle`) to handle open file locks.

Sources: [src/cli/cli.h:65, 105-115](), [src/cli/cli.c:150-190](), [src/cli/config_text_edit.c:100-115]()

---

### `config`

Manages persistent runtime configuration such as UI enablement and port settings.

- Configuration is stored in `~/.cache/codebase-memory-mcp/config.json`.
- Read-modify-write operations use `yyjson` and careful file replacement to preserve formatting and atomicity.

For detailed config file editing mechanisms, see child page [Configuration File Editing](#4.2).

Sources: [src/ui/config.c:35-41](), [src/cli/config_text_edit.c:100-115]()

---

### `hook-augment`

A non-blocking lifecycle and search context augmenter used primarily by Claude Code for `PreToolUse` hooks.

```bash
codebase-memory-mcp hook-augment
```

- Reads a limited hook payload from stdin.
- Extracts identifier-like tokens to run `search_graph` queries for relevant symbols.
- Emits context-only augmentations without blocking or failing the underlying tool.
- Implements an in-process hard deadline (default 2000ms, configurable) to avoid stalls using OS timers and signals.
- Logs deadline timeouts for observability but suppresses output to upstream commands to ensure non-interference.

Sources: [src/cli/hook_augment.c:1-170]()

---

### `cli` Tool Mode

Invokes a single MCP tool with JSON-typed arguments parsed from flags or files.

```bash
codebase-memory-mcp cli <tool_name> [flags]
```

- Parses CLI flags into JSON arguments objects using tool input schemas.
- Supports common flags like `--quiet`, `--progress`, `--verbose`, and `--json`.
- Designed for one-shot command execution with progress feedback and error inspection.
- Inspects tool result envelopes for error flags (`isError: true`) for exit code determination.

Sources: [src/cli/cli.h:40-57](), [src/cli/cli.h:145-160](), [src/main.c:185-232]()

---

## CLI to Code Entity Mapping

This diagram relates natural language CLI elements to their main code entities and files, bridging user concepts and implementation.

```mermaid
graph LR
  subgraph CLI Concepts
    CLI_Install["install"]
    CLI_Uninstall["uninstall"]
    CLI_Update["update"]
    CLI_Config["config"]
    CLI_HookAugment["hook-augment"]
    CLI_CliTool["cli <tool_name>"]
    CLI_Version["--version"]
  end

  subgraph Code Entities
    CE_cbm_cli_install["cbm_cli_install()"]
    CE_cbm_cli_uninstall["cbm_cli_uninstall()"]
    CE_cbm_cli_update["cbm_cli_update()"]
    CE_cbm_cli_config["cbm_cli_config()"]
    CE_cmb_cmd_hook_augment["cbm_cmd_hook_augment()"]
    CE_run_cli["run_cli()"]
    CE_cbm_cli_print_version["cbm_cli_get_version(), cbm_cli_set_version()"]
    CE_ActTx["cbm_activation_transaction_t / activation_transaction.c"]
    CE_ConfigEdit["config_json_like.c / config_yaml_edit.c / config_toml_edit.c"]
    CE_CliParser["cbm_cli_build_args_json()"]
  end

  CLI_Install --> CE_cbm_cli_install
  CLI_Uninstall --> CE_cbm_cli_uninstall
  CLI_Update --> CE_cbm_cli_update
  CLI_Config --> CE_cbm_cli_config
  CLI_HookAugment --> CE_cmb_cmd_hook_augment
  CLI_CliTool --> CE_run_cli
  CLI_Version --> CE_cbm_cli_print_version

  CE_cbm_cli_install -- uses --> CE_ActTx
  CLI_Config -- calls --> CE_ConfigEdit
  CLI_CliTool -- uses --> CE_CliParser
```

Sources: [src/cli/cli.c:1-200](), [src/cli/cli.h:20-100](), [src/cli/hook_augment.c:1-170]()

---

## Related Child Pages

- [Client Adapters and Agent Profiles](#4.1)  
  Learn how AI agents and editors are detected, adapter config is written, and tiered evidence profiles are managed for different client capabilities.

- [Configuration File Editing](#4.2)  
  Explore the surgical JSON/JSONC/YAML/TOML editors and path-based config upserts that preserve user formatting.

- [Runtime Configuration and Logging](#4.3)  
  Understand runtime config storage, get/set/reset operations, logging subsystem, and progress display control.

---

## Exit Codes Summary

| Exit Code                  | Meaning                                                                          |
|----------------------------|----------------------------------------------------------------------------------|
| `EXIT_SUCCESS` (0)          | Operation completed successfully.                                                |
| `EXIT_FAILURE` (1)          | General error or user cancellation.                                             |
| `CLI_ACTIVATION_PARTIAL` (2)| Partial activation where some config changes succeeded but binary swap failed.   |

Source: [src/cli/cli.c:41-50]()

---

This overview connects command usage with the underlying code implementation, exposing the main CLI workflows including installation, uninstallation, update, configuration, tool invocation, and augmentation hooks. For deeper understanding, the linked child pages provide comprehensive technical details for client adapters, configuration management, and runtime services.

Sources:  
[src/main.c:250-300](), [src/cli/cli.c:1-200](), [src/cli/cli.h:20-100](), [src/cli/hook_augment.c:1-170](), [src/ui/config.c:20-50](), [src/cli/config_text_edit.c:100-115]()

---

