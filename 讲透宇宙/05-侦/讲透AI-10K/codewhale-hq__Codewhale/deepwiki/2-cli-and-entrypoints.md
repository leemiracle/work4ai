<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 2 CLI and Entrypoints · fetched 2026-11-19 -->

# CLI and Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/provider.rs](crates/config/src/provider.rs)
- [crates/config/src/provider_defaults.rs](crates/config/src/provider_defaults.rs)
- [crates/config/src/provider_kind.rs](crates/config/src/provider_kind.rs)
- [crates/config/src/tests.rs](crates/config/src/tests.rs)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/config/models.rs](crates/tui/src/config/models.rs)
- [crates/tui/src/config/tests.rs](crates/tui/src/config/tests.rs)
- [crates/tui/src/config_persistence.rs](crates/tui/src/config_persistence.rs)
- [crates/tui/src/lib.rs](crates/tui/src/lib.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/receipts.rs](crates/tui/src/receipts.rs)
- [crates/tui/src/receipts/tests.rs](crates/tui/src/receipts/tests.rs)
- [crates/tui/src/tools/review.rs](crates/tui/src/tools/review.rs)
- [crates/tui/src/tools/review_hunks.rs](crates/tui/src/tools/review_hunks.rs)
- [crates/tui/src/tools/review_pr.rs](crates/tui/src/tools/review_pr.rs)
- [crates/tui/src/tools/shell.rs](crates/tui/src/tools/shell.rs)
- [crates/tui/src/tools/shell/tests.rs](crates/tui/src/tools/shell/tests.rs)
- [crates/tui/src/tools/tasks.rs](crates/tui/src/tools/tasks.rs)
- [crates/tui/src/tui/model_picker.rs](crates/tui/src/tui/model_picker.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [docs/RECEIPTS.md](docs/RECEIPTS.md)

</details>



This page provides a high-level overview of the `codewhale` binary, its command-line interface (CLI), and various non-interactive entry points into the Codewhale system. It serves as a parent page, linking to child pages for detailed explanations of each topic.

## Codewhale Binary and Command Surface

The `codewhale` binary is the primary interface for interacting with Codewhale. It offers a rich set of subcommands for various operations, from interactive coding sessions to configuration management and headless execution. The CLI is built using `clap` [crates/cli/src/lib.rs:84-90]().

### CLI Structure

The main `Cli` struct [crates/cli/src/lib.rs:91-177]() defines the top-level options and subcommands. Global options like `--provider`, `--model`, `--api-key`, and `--base-url` allow for runtime overrides of configuration settings [crates/cli/src/lib.rs:98-139]().

The `codewhale` command can be invoked with a direct prompt for an interactive session, or with a subcommand to perform specific tasks.

```mermaid
graph TD
    A[codewhale] --> B{Global Options};
    A --> C{Prompt (Interactive)};
    A --> D{Subcommands};

    B --> B1[--provider];
    B --> B2[--model];
    B --> B3[--api-key];
    B --> B4[--base-url];
    B --> B5[--telemetry];
    B --> B6[--approval-policy];
    B --> B7[--sandbox-mode];
    B --> B8[--continue / --resume];
    B --> B9[--set KEY=VALUE];

    D --> D1[exec];
    D --> D2[doctor];
    D --> D3[review];
    D --> D4[sessions];
    D --> D5[auth];
    D --> D6[config];
    D --> D7[providers];
    D --> D8[skills];
    D --> D9[plugins];
    D --> D10[update];
    D --> D11[completions];
    D --> D12[web];
    D --> D13[eval];
    D --> D14[version];
```
**Diagram: Codewhale CLI Structure**

Sources:
- [crates/cli/src/lib.rs:84-177]()

For a detailed breakdown of each subcommand and its options, see [Command Surface and Dispatch](#2.1).

## Non-Interactive Entrypoints and Agent Protocols

Beyond the interactive terminal UI, Codewhale provides several non-interactive surfaces for automation, integration with other tools, and headless execution. These entry points are crucial for scenarios where a human operator is not directly interacting with the TUI.

### Headless Execution

The `codewhale exec` subcommand is designed for non-interactive runs, allowing Codewhale to execute tasks and return results without launching the full TUI [crates/cli/src/lib.rs:167](). This is particularly useful for scripting, CI/CD pipelines, or automated workflows.

### Agent Communication Protocols (ACP and MCP)

Codewhale utilizes specific protocols for agent communication, enabling integrations with external systems like IDEs.

*   **ACP (Agent Communication Protocol)**: This protocol facilitates communication between Codewhale and external clients, often over standard I/O. It allows for programmatic control and data exchange with a running Codewhale instance.
*   **MCP (Multi-Agent Communication Protocol)**: MCP enables more complex interactions, particularly for multi-agent orchestration and integration with external services or extension hosts. It supports server modes for persistent connections and richer data exchange.

These protocols are fundamental for building editor extensions (e.g., VS Code) and other automated tools that leverage Codewhale's capabilities.

For a detailed discussion on headless execution, ACP, MCP, and editor integrations, see [Headless Exec and Agent Protocols](#2.2).

Sources:
- [crates/cli/src/lib.rs:167]()
- [crates/tui/src/acp_server.rs]()
- [crates/tui/src/mcp.rs]()
- [crates/tui/src/mcp_server.rs]()

---

