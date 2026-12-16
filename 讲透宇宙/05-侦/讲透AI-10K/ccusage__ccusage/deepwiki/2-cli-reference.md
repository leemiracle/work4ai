<!-- source: DeepWiki mcp.deepwiki.com · repo ccusage/ccusage · page 2 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ccusage/README.md](apps/ccusage/README.md)
- [apps/ccusage/config-schema.json](apps/ccusage/config-schema.json)
- [docs/guide/cli-options.md](docs/guide/cli-options.md)
- [docs/guide/config-files.md](docs/guide/config-files.md)
- [docs/guide/configuration.md](docs/guide/configuration.md)
- [docs/guide/environment-variables.md](docs/guide/environment-variables.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [rust/crates/ccusage-cli/src/types.rs](rust/crates/ccusage-cli/src/types.rs)
- [rust/crates/ccusage/build.rs](rust/crates/ccusage/build.rs)
- [rust/crates/ccusage/src/cli.rs](rust/crates/ccusage/src/cli.rs)

</details>



The `ccusage` command-line interface provides a fast, local-first tool for analyzing token usage and estimated costs across a wide range of coding agent CLIs [apps/ccusage/README.md:24-25](). It processes local log files from sources like Claude Code, Codex, and others, turning them into human-readable tables or structured JSON data [apps/ccusage/README.md:61-63]().

The CLI is implemented in Rust for performance [rust/crates/ccusage/src/cli.rs:12-29]() and distributed via npm as a platform-specific binary wrapper [apps/ccusage/README.md:108-118]().

### Command Overview

The primary command structure follows the pattern `ccusage [source] [report-type] [flags]`. If no source is specified, `ccusage` defaults to an aggregated report of all detected sources [apps/ccusage/README.md:82-83]().

#### Report Types
| Command | Description |
| :--- | :--- |
| `daily` | Groups usage by day (default view) [apps/ccusage/README.md:113](). |
| `weekly` | Groups usage by week [apps/ccusage/README.md:115](). |
| `monthly` | Groups usage by month [apps/ccusage/README.md:116](). |
| `session` | Groups usage by individual agent session IDs [apps/ccusage/README.md:117](). |
| `blocks` | Claude Code specific 5-hour billing windows [apps/ccusage/README.md:118](). |
| `statusline` | Minimal output for terminal status lines (Beta) [apps/ccusage/README.md:119](). |

For a complete breakdown of output formats and column definitions, see **[Report Commands](#2.1)**.

### System Mapping: CLI to Code

The following diagram maps the high-level CLI commands to the internal Rust structures and functions that handle parsing and execution.

**CLI Parsing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        A["ccusage claude daily --json"]
    end

    subgraph "Code Entity Space (Rust)"
        B["Cli struct (ccusage-cli)"]
        C["Command::Daily(DailyArgs)"]
        D["AgentReportKind::Daily"]
        E["SharedArgs"]
        F["CliConfig trait"]
    end

    A -->|"Parsed by parse() in cli.rs"| B
    B -->|"Enum Variant"| C
    C -->|"Report Type"| D
    B -->|"Global Flags"| E
    E -->|"Config resolution"| F
```
Sources: [rust/crates/ccusage/src/cli.rs:12-29](), [rust/crates/ccusage-cli/src/types.rs:6-29](), [rust/crates/ccusage-cli/src/types.rs:136-142]()

### Global Options

These flags can be applied to any report command to modify data processing or output.

*   **Filtering**: Use `--since` and `--until` (format: `YYYY-MM-DD` or `YYYYMMDD`) to restrict the date range [docs/guide/cli-options.md:13-21](). Use `--last [N]` to show the most recent periods [docs/guide/cli-options.md:28-41]().
*   **Formatting**: Use `--json` for machine-readable output [docs/guide/cli-options.md:52-54](). Use `--breakdown` to see per-model cost breakdowns [docs/guide/cli-options.md:56-58](). Use `--no-cost` to hide financial data [docs/guide/cli-options.md:60-62]().
*   **Cost Controls**: Use `--mode` flag to toggle between `auto`, `calculate` (re-derive from tokens), and `display` (use costs as logged by the agent) [docs/guide/cli-options.md:72-83]().
*   **Environment**: Use `--offline` to prevent the CLI from fetching the latest pricing data and use the embedded snapshot instead [docs/guide/cli-options.md:102-105]().

For a full list of environment variables and configuration file schemas, see **[Configuration](#2.2)**.

### Execution Flow

When a command is executed, the CLI follows a specific precedence for resolving settings from various configuration sources (CLI args, env vars, config files) before loading data from local directories [docs/guide/configuration.md:14-24]().

**Configuration and Data Resolution**
```mermaid
graph TD
    subgraph "Configuration Priority (ConfigContext)"
        P1["1. CLI Flags (SharedArgs)"]
        P2["2. --config [file]"]
        P3["3. Environment Variables"]
        P4["4. ccusage.json (ConfigContext)"]
    end

    subgraph "Core Processing"
        Parser["Adapter Parsers (rust/crates/ccusage/src/adapter/)"]
        Loader["Loader (loader.rs)"]
        Engine["Pricing Engine (PricingMap)"]
        Formatter["ccusage-terminal Rendering"]
    end

    P1 --> Parser
    P2 --> Parser
    P3 --> Parser
    P4 --> Parser
    Parser --> Loader
    Loader --> Engine
    Engine --> Formatter
```
Sources: [docs/guide/configuration.md:16-24](), [rust/crates/ccusage/src/cli.rs:12-29](), [rust/crates/ccusage-cli/src/types.rs:31-56]()

### Programmatic Usage

The CLI is designed to be pipe-friendly. By using the `--json` flag, users can integrate `ccusage` into shell scripts or tools like `jq` [docs/guide/cli-options.md:251-265](). The tool supports standard flags and environment variables like `NO_COLOR` to disable formatting when needed [docs/guide/environment-variables.md:127-134]().

For the full JSON schema and field descriptions, see **[JSON Output](#2.3)**.

---

### Child Pages
*   **[Report Commands](#2.1)**: Detailed documentation of all report sub-commands (daily, weekly, monthly, session, blocks, statusline) and their specific flags.
*   **[Configuration](#2.2)**: Reference for `ccusage.json`, environment variables, and priority logic.
*   **[JSON Output](#2.3)**: Schema reference for structured data export and integration with tools like `jq`.

---

