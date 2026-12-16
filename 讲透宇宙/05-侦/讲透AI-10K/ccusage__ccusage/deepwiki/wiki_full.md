# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [apps/ccusage/package.json](apps/ccusage/package.json)
- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



`ccusage` is a high-performance CLI tool designed to analyze token usage and costs from local coding agent data. It supports a wide variety of agents, including Claude Code, GitHub Copilot, and various open-source alternatives, providing detailed reports on spending, token consumption, and session activity [README.md:60-83]().

## Purpose and Scope

The project aims to provide developers and teams with transparency into their AI spending by parsing local logs and applying an embedded pricing engine. It bridges the gap between raw local agent logs (often in JSONL or SQLite formats) and human-readable summaries or structured JSON for further automation [README.md:24-25](), [CLAUDE.md:35-40]().

Key features include:
- **Multi-Agent Support**: Unified reporting for Claude Code, Codex, Copilot, Gemini, and 13+ other sources [README.md:64-81]().
- **Flexible Reporting**: Daily, weekly, monthly, and session-based aggregation [README.md:112-117]().
- **Pricing Engine**: Built-in cost calculation using embedded LiteLLM and models.dev data.
- **Performance**: A core engine written in Rust for near-instant analysis of large log files [CLAUDE.md:38-40]().

For a quick introduction to running the tool, see **[Getting Started](#1.1)**.

## System Architecture

The `ccusage` system is split into a high-performance Rust core and a Node.js distribution layer [CLAUDE.md:44-47]().

### Code Entity Mapping

The following diagram illustrates how natural language concepts map to specific code entities within the repository.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User / Developer"]
        Report["Usage Report"]
        AgentData["Agent Logs"]
        CostCalc["Cost Calculation"]
    end

    subgraph "Code_Entity_Space"
        Launcher["apps/ccusage/src/cli.js"]
        CoreBin["rust/crates/ccusage/src/main.rs"]
        Pricing["rust/crates/ccusage/src/pricing/mod.rs"]
        Adapters["rust/crates/ccusage/src/adapter/mod.rs"]
        TUI["rust/crates/ccusage-terminal/src/lib.rs"]
    end

    User -- "Runs command" --> Launcher
    Launcher -- "Executes" --> CoreBin
    CoreBin -- "Parses logs via" --> Adapters
    Adapters -- "Reads" --> AgentData
    CoreBin -- "Calculates via" --> Pricing
    Pricing -- "Uses" --> CostCalc
    CoreBin -- "Renders via" --> TUI
    TUI -- "Displays" --> Report
```
**Sources:** [apps/ccusage/package.json:17-19](), [CLAUDE.md:38-40](), [apps/ccusage/src/cli.js:1-23](), [CLAUDE.md:44-47]()

### Component Interaction

`ccusage` functions as a "Rust engine in a Node.js shell." The Node.js wrapper handles platform-specific binary resolution, while the Rust binary performs the heavy lifting [apps/ccusage/src/cli.js:1-23]().

```mermaid
sequenceDiagram
    participant User
    participant Node as "Node Launcher (cli.js)"
    participant Rust as "Rust Core (ccusage)"
    participant FS as "Local Filesystem"

    User->>Node: "npx ccusage daily"
    Node->>Node: "getNativePackageName()"
    Node->>Rust: "spawnSync(nativeBinaryPath)"
    Rust->>FS: "Scan default paths (e.g. ~/.claude/projects)"
    FS-->>Rust: "Raw JSONL/SQLite logs"
    Rust->>Rust: "summarize_by_key(BucketKind)"
    Rust-->>User: "Render SimpleTable to stdout"
```
**Sources:** [README.md:86-104](), [CLAUDE.md:38-40](), [apps/ccusage/package.json:33-40](), [apps/ccusage/src/cli.js:1-23]()

## Monorepo Organization

The project uses a `pnpm` workspace to manage both the JavaScript distribution logic and the Rust implementation [package.json:5-9](), [pnpm-workspace.yaml:1-4]().

| Path | Description |
| :--- | :--- |
| `apps/ccusage` | The main Node.js entry point and npm package source [apps/ccusage/package.json:1-41](). |
| `rust/crates/` | The core Rust workspace, containing the CLI engine and terminal UI logic [CLAUDE.md:38-40](). |
| `packages/` | Platform-specific native binary wrappers (e.g., `ccusage-linux-x64`) [package.json:8-8](), [pnpm-lock.yaml:79-89](). |
| `docs/` | VitePress-based documentation site [docs/package.json:1-22](). |
| `nix/` | Nix flake modules for reproducible builds and dev shells [CLAUDE.md:42-43](). |

For a detailed breakdown of the directory structure and build process, see **[Monorepo Layout](#1.2)**.

## Key Architectural Decisions

1.  **Rust Core**: To ensure performance when parsing gigabytes of logs and to provide a robust pricing engine, the logic is implemented in Rust [CLAUDE.md:38-40]().
2.  **Nix-First Development**: The project uses Nix flakes to manage dependencies like `cargo`, `pnpm`, and `rust-toolchain`, ensuring consistency across development and CI [CLAUDE.md:42-43]().
3.  **Embedded Data**: Pricing data from LiteLLM and models.dev is embedded into the binary at compile time, allowing `ccusage` to work offline [CLAUDE.md:10-10]().
4.  **Adapter Pattern**: Each agent source (Claude, Copilot, etc.) is implemented as a modular adapter under `rust/adapters/` and `rust/crates/ccusage/src/adapter/` [CLAUDE.md:14-14](), [CLAUDE.md:44-47]().
5.  **Task Automation**: The project uses `just` as a single entry point for development tasks, delegating to `pnpm` or `nix` as needed [CLAUDE.md:51-51]().

---

### Child Pages
- **[Getting Started](#1.1)**: Installation via `npx`, `bunx`, and `nix`, plus common command examples.
- **[Monorepo Layout](#1.2)**: Deep dive into the workspace structure and how the Node/Rust boundary is managed.

**Sources:** [package.json:1-16](), [CLAUDE.md:1-61](), [apps/ccusage/package.json:1-41](), [docs/package.json:1-22](), [pnpm-workspace.yaml:1-42]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ccusage/README.md](apps/ccusage/README.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [docs/guide/sponsors.md](docs/guide/sponsors.md)
- [docs/index.md](docs/index.md)
- [docs/public/blacksmith.png](docs/public/blacksmith.png)
- [docs/public/ccusage_thumbnail.png](docs/public/ccusage_thumbnail.png)
- [docs/public/coderabbit-logo-dark.svg](docs/public/coderabbit-logo-dark.svg)
- [docs/public/coderabbit-logo.svg](docs/public/coderabbit-logo.svg)

</details>



The `ccusage` CLI is a local-first analysis tool designed to aggregate token usage and estimate costs from various coding agent CLIs [docs/guide/index.md:5-7](). It functions by reading local usage logs—such as JSONL files or SQLite databases—generated by agents like Claude Code, Codex, and others, then presenting that data in human-readable tables or structured JSON [docs/guide/index.md:31-35]().

## Installation Methods

You can run `ccusage` without a permanent global installation using package runners, or install it to your system for persistent access.

### 1. Direct Execution (Recommended)
Package runners are the fastest way to use `ccusage`. They ensure you are always using the latest version without manual updates [docs/guide/installation.md:7-11]().

| Method | Command | Notes |
| :--- | :--- | :--- |
| **bunx** | `bunx ccusage` | **Recommended.** Fastest subsequent runs due to caching [docs/guide/installation.md:38-39](). |
| **npx** | `npx ccusage@latest` | Widely available via Node.js [apps/ccusage/README.md:92](). |
| **Nix** | `nix run github:ccusage/ccusage -- daily` | Reproducible execution via Nix flakes [apps/ccusage/README.md:95](). |
| **pnpm** | `pnpm dlx ccusage` | Efficient alternative for pnpm users [docs/guide/installation.md:24-25](). |

### 2. Global Installation
If you prefer to have the `ccusage` command available globally in your shell:

```bash
# Using npm
npm install -g ccusage

# Using bun
bun install -g ccusage
```
Sources: [docs/guide/installation.md:57-63]()

### 3. Development / Source Install
To build from source or contribute, use the Nix-based development environment:

```bash
git clone https://github.com/ccusage/ccusage.git
cd ccusage
direnv allow  # Loads the Nix dev shell with Rust and Node toolchains
just build    # Compiles the Rust core and prepares the Node launcher
```
Sources: [docs/guide/installation.md:87-109]()

---

## First-Run Walkthrough

When `ccusage` is executed for the first time, it performs **Automatic Source Detection**. It scans default local directories for supported agents [docs/guide/index.md:73-93]().

### Data Flow and System Architecture
The following diagram illustrates how the `ccusage` launcher (Node.js) invokes the core engine (Rust) to process local data.

**System Data Flow: From Agent Logs to Terminal UI**
```mermaid
graph TD
    subgraph "Local_Environment"
        [A1_Claude_Code] -- "JSONL" --> B
        [A2_Codex] -- "JSONL" --> B
        [A3_Hermes_Agent] -- "SQLite" --> B
        [A4_Antigravity] -- "Protobuf/SQLite" --> B
        [A5_Goose] -- "Logs" --> B
        [A6_Copilot] -- "OTEL_JSONL" --> B
    end

    subgraph "ccusage_Core_Rust_Engine"
        B["adapter_layer"] --> C["Aggregation_Engine"]
        C["Aggregation_Engine"] --> D["Pricing_Engine"]
        D["Pricing_Engine"] --> E["ccusage_terminal_UI"]
    end

    subgraph "Output_Space"
        E --> F["Stdout_Table"]
        E --> G["Stdout_JSON"]
    end

    style A1_Claude_Code stroke-dasharray: 5 5
    style A2_Codex stroke-dasharray: 5 5
```
Sources: [docs/guide/index.md:31-35](), [apps/ccusage/README.md:62-82](), [docs/guide/getting-started.md:159-179]()

### Understanding the Report
The default command `ccusage` (alias for `ccusage daily`) produces a table summarizing usage by date [docs/guide/getting-started.md:38-39]().

**Entity Mapping: CLI Output to Code Entities**
```mermaid
graph LR
    subgraph "Terminal_Output"
        T1["'Agent'_Column"]
        T2["'Models'_Column"]
        T3["'Cost_(USD)'_Column"]
        T4["'Cache_Read'_Column"]
    end

    subgraph "Rust_Code_Entities"
        C1["AgentReportKind"]
        C2["ModelAlias"]
        C3["PricingMap"]
        C4["LoadedEntry"]
    end

    T1 --> C1
    T2 --> C2
    T3 --> C3
    T4 --> C4
```
Sources: [docs/guide/getting-started.md:78-86](), [docs/guide/index.md:75-92]()

---

## Quick-Start Examples

### Common Report Commands
By default, commands aggregate **all** detected sources [docs/guide/index.md:45]().

*   **Daily Summary:** `ccusage daily` (or just `ccusage`) [docs/guide/getting-started.md:109]().
*   **Weekly Trends:** `ccusage weekly` [docs/guide/getting-started.md:49]().
*   **Monthly Trends:** `ccusage monthly` [docs/guide/getting-started.md:51]().
*   **Session Breakdown:** `ccusage session` - View individual conversation costs [docs/guide/getting-started.md:131]().
*   **Claude Specific:** `ccusage blocks` - View Claude Code 5-hour billing windows [apps/ccusage/README.md:118]().

### Filtering and Configuration
You can refine reports using flags or environment variables [docs/guide/getting-started.md:110-137]().

```bash
# Filter by date range
ccusage daily --since 2026-05-01 --until 2026-05-16

# Export to JSON for automation
ccusage monthly --json > report.json

# Use Offline Mode (uses embedded pricing data)
ccusage daily --offline
```
Sources: [docs/guide/getting-started.md:109-145](), [apps/ccusage/README.md:142-146]()

### Troubleshooting: No Data Found
If the report is empty, ensure your agent data is in the expected location. You can override paths via environment variables [docs/guide/getting-started.md:182-201]():

| Agent | Environment Variable | Default Path |
| :--- | :--- | :--- |
| **Claude Code** | `CLAUDE_CONFIG_DIR` | `~/.config/claude/projects/` |
| **Codex** | `CODEX_HOME` | `~/.codex` |
| **Copilot** | `COPILOT_OTEL_FILE_EXPORTER_PATH` | `~/.copilot/otel/*.jsonl` |
| **Antigravity** | `ANTIGRAVITY_DATA_DIR` | `~/.gemini/antigravity-cli` |
| **Droid** | `DROID_SESSIONS_DIR` | `~/.factory/sessions` |
| **Codebuff** | `CODEBUFF_DATA_DIR` | `~/.config/manicode` |
| **Hermes Agent** | `HERMES_HOME` | `~/.hermes/state.db` |
| **pi-agent** | `PI_AGENT_DIR` | `~/.pi/agent/sessions` |
| **Goose** | `GOOSE_PATH_ROOT` | `GOOSE_PATH_ROOT` |
| **Kimi** | `KIMI_DATA_DIR` | `~/.kimi` |

Sources: [docs/guide/getting-started.md:182-201](), [docs/guide/index.md:75-92]()

---

# Page: Monorepo Layout

# Monorepo Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ccusage/package.json](apps/ccusage/package.json)
- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [rust/Cargo.toml](rust/Cargo.toml)

</details>



The `ccusage` repository is organized as a high-performance monorepo using `pnpm` workspaces for JavaScript/Node.js components and a Cargo workspace for the Rust core engine. The architecture is designed to deliver a native Rust binary via a lightweight Node.js wrapper, ensuring zero-dependency installation for most users while maintaining the speed and safety of Rust.

### High-Level Architecture

The system follows a "Shell and Core" pattern:
1.  **The Shell (Node.js):** Handles platform detection, binary resolution, and npm distribution.
2.  **The Core (Rust):** Handles data parsing, cost calculation, and terminal UI rendering.
3.  **The Infrastructure (Nix/Just):** Provides reproducible builds, cross-compilation, and task automation.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "User_Space"
        CLI["npx ccusage"]
    end

    subgraph "apps/ccusage_(Node_Launcher)"
        Launcher["src/cli.js"]
    end

    subgraph "packages/*_(Native_Binaries)"
        Bin_Darwin["@ccusage/ccusage-darwin-arm64"]
        Bin_Linux["@ccusage/ccusage-linux-x64"]
        Bin_Win["@ccusage/ccusage-win32-x64"]
    end

    subgraph "rust/crates_(Core_Engine)"
        Core["ccusage (bin)"]
        CLI_P["ccusage-cli (lib)"]
        TUI["ccusage-terminal (lib)"]
    end

    CLI --> Launcher
    Launcher --> Bin_Darwin & Bin_Linux & Bin_Win
    Bin_Darwin -.-> Core
    Core --> CLI_P
    Core --> TUI
```
Sources: [package.json:5-9](), [apps/ccusage/package.json:17-19](), [rust/Cargo.toml:1-7]()

---

### Workspace Structure

The repository is divided into several functional areas defined in the root `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-4]().

| Directory | Purpose | Key Entities |
| :--- | :--- | :--- |
| `apps/ccusage` | The main npm package (Node launcher). | `src/cli.js`, `config-schema.json` |
| `rust/crates` | The Rust implementation (Core). | `ccusage`, `ccusage-cli`, `ccusage-terminal` |
| `rust/adapters` | Agent-specific log parsers. | `claude`, `codex`, `copilot`, `common` |
| `packages/*` | Platform-specific native wrappers. | `ccusage-linux-x64`, `ccusage-darwin-arm64`, etc. |
| `docs` | VitePress documentation site. | `package.json`, `docs/.vitepress/` |
| `nix/` | Build system and CI logic. | `flake.nix` |

#### 1. apps/ccusage (Node Launcher)
This is the entry point for users installing via npm. It does not contain the logic for usage analysis; instead, it acts as a proxy that detects the user's OS and architecture to execute the correct native binary.

*   **Entry Point:** `src/cli.js` defined in the `bin` field [apps/ccusage/package.json:18-18]().
*   **Dependencies:** Uses `optionalDependencies` to link to the platform-specific packages in the workspace [apps/ccusage/package.json:33-40]().
*   **Schema:** Hosts `config-schema.json`, which is generated from Rust types to provide IDE autocompletion for users. The schema is copied to the docs site during build [docs/package.json:8-9]().

#### 2. rust/ (Core Engine & Adapters)
The Rust implementation is managed as a workspace with members located in `rust/adapters/*` and `rust/crates/*` [rust/Cargo.toml:7-7]().

*   **`rust/crates/ccusage`**: The main engine binary. It integrates the various adapters and handles the unified report logic [rust/Cargo.toml:1-7]().
*   **`rust/crates/ccusage-cli`**: Defines the CLI interface and argument parsing [rust/Cargo.toml:37-37]().
*   **`rust/crates/ccusage-terminal`**: A specialized crate for rendering tables and ANSI output, handling terminal size and unicode width [rust/Cargo.toml:41-41]().
*   **`rust/adapters/`**: Contains per-source adapters (e.g., `claude`, `codex`, `gemini`) and `ccusage-adapter-common` which provides shared utilities for all adapters [rust/Cargo.toml:19-36]().
*   **`rust/crates/ccusage-test-support`**: Shared utilities for integration testing and filesystem mocking [rust/Cargo.toml:42-42]().

#### 3. packages/* (Native Binaries)
These are "stub" packages used for distribution. Each package (e.g., `@ccusage/ccusage-linux-x64`) contains the pre-compiled Rust binary for that specific target. The root `pnpm-lock.yaml` tracks these as workspace links [pnpm-lock.yaml:79-89]().

---

### Data Flow: From CLI to Output

The following diagram illustrates how a command like `ccusage daily` flows through the monorepo entities, bridging the Node.js wrapper to the Rust implementation.

**Command Execution Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant N as "apps/ccusage/src/cli.js"
    participant R as "rust/crates/ccusage/src/main.rs"
    participant A as "rust/adapters/*"
    participant C as "rust/crates/ccusage-core"
    participant T as "rust/crates/ccusage-terminal"

    U->>N: Executes 'ccusage daily'
    N->>N: "resolveNativeBinary()"
    N->>R: spawnChildProcess(binary_path)
    R->>R: "parse_args()" via "ccusage-cli"
    R->>A: "load_entries()" via adapter-specific loader
    A-->>R: "Vec<LoadedEntry>"
    R->>C: "calculate_costs()" via PricingMap
    C-->>R: "UsageSummary"
    R->>T: "SimpleTable::render()"
    T-->>U: Printed ANSI Table
```
Sources: [apps/ccusage/package.json:18-18](), [rust/Cargo.toml:19-42](), [pnpm-workspace.yaml:1-4]()

---

### Build & Development Tooling

The monorepo uses `pnpm` for JavaScript dependency management and `Cargo` for Rust. The workspace is configured for strict dependency building and supply chain security [pnpm-workspace.yaml:28-31]().

*   **`pnpm build`**: In `apps/ccusage`, this triggers `scripts/ensure-native-binary.nu` and runs `publint` to verify the package structure [apps/ccusage/package.json:26-26]().
*   **`pnpm dev`**: In `docs`, this copies the `config-schema.json` from the app and starts the VitePress development server [docs/package.json:9-9]().
*   **Shared Dependencies**: The workspace uses a `catalog` for managing shared versions of dependencies like `@types/node` and `vitepress` across packages [pnpm-workspace.yaml:8-16]().

#### Native Package Verification
The monorepo includes a verification step for native packages. Before packing the main `ccusage` app, it ensures the native binaries are correctly placed and the `package.json` files are valid for each platform-specific package in `packages/*`.

Sources: [pnpm-workspace.yaml:1-42](), [apps/ccusage/package.json:25-39](), [docs/package.json:7-10]()

---

# Page: CLI Reference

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

# Page: Report Commands

# Report Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ccusage/justfile](apps/ccusage/justfile)
- [apps/ccusage/test/statusline-test-fable5.json](apps/ccusage/test/statusline-test-fable5.json)
- [docs/guide/blocks-reports.md](docs/guide/blocks-reports.md)
- [docs/guide/daily-reports.md](docs/guide/daily-reports.md)
- [docs/guide/live-monitoring.md](docs/guide/live-monitoring.md)
- [docs/guide/monthly-reports.md](docs/guide/monthly-reports.md)
- [docs/guide/openclaw/index.md](docs/guide/openclaw/index.md)
- [docs/guide/pi/index.md](docs/guide/pi/index.md)
- [docs/guide/session-reports.md](docs/guide/session-reports.md)
- [docs/guide/statusline.md](docs/guide/statusline.md)
- [docs/guide/weekly-reports.md](docs/guide/weekly-reports.md)
- [rust/crates/ccusage-cli-parser/src/cli-help.json](rust/crates/ccusage-cli-parser/src/cli-help.json)
- [rust/crates/ccusage-cli-parser/src/snapshots/ccusage_cli_parser__tests__codex_daily_help.snap](rust/crates/ccusage-cli-parser/src/snapshots/ccusage_cli_parser__tests__codex_daily_help.snap)
- [rust/crates/ccusage/src/commands/mod.rs](rust/crates/ccusage/src/commands/mod.rs)

</details>



The `ccusage` CLI provides a suite of reporting commands to analyze token usage and costs across various AI coding agents. These commands aggregate data from local logs (JSONL, SQLite, etc.) and present them in human-readable tables or structured JSON.

## Core Filtering Flags

All report commands share a common set of arguments defined in the `SharedArgs` struct. These flags allow for precise data slicing across all report types:

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--since` | `-s` | Start date filter (YYYY-MM-DD or YYYYMMDD) |
| `--until` | `-u` | End date filter (inclusive) |
| `--timezone` | `-z` | IANA timezone for date grouping (e.g., `America/New_York`) |
| `--json` | `-j` | Emit structured JSON instead of a table |
| `--breakdown` | `-b` | Show per-model cost/token breakdown within each row |
| `--offline` | `-O` | Use cached pricing data (LiteLLM snapshot) |
| `--mode` | - | Cost calculation mode: `auto`, `calculate`, or `display` |
| `--sections` | - | Emit multiple report types (e.g., `daily,weekly`) in one JSON load |
| `--by-agent` | - | Include per-agent breakdowns in unified report rows |

Sources: `[rust/crates/ccusage-cli-parser/src/cli-help.json:9-28]()`, `[rust/crates/ccusage-cli-parser/src/cli-help.json:63-94]()`, `[rust/crates/ccusage/src/commands/mod.rs:32-40]()`.

### Implementation Flow: CLI to Report
The following diagram illustrates how a CLI command maps to the internal Rust structures and report generation logic.

**Command Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ccusage daily --since 20240101"]
        B["ccusage statusline --cost-source both"]
    end

    subgraph "CodeEntitySpace"
        A --> C["CliStruct"]
        C --> D["Command::Daily(DailyArgs)"]
        D --> E["SharedArgs"]
        
        B --> F["Command::Statusline(StatuslineArgs)"]
        F --> G["CostSource::Both"]
    end

    subgraph "LogicSpace"
        E --> H["BucketKind::Daily"]
        H --> I["UsageSummary"]
        G --> J["StatuslineOutput"]
    end
```
Sources: `[rust/crates/ccusage/src/commands/mod.rs:31-32]()`, `[rust/crates/ccusage/src/commands/mod.rs:276-280]()`.

---

## Daily Report

The `daily` command is the default view and aggregates usage by calendar date.

### Project-Specific Filtering
*   **`--instances` / `-i`**: Instead of a single total, this groups the daily report by project/instance detected from file paths [docs/guide/daily-reports.md:179-185]().
*   **`--project` / `-p`**: Filters the report to a specific project name [docs/guide/daily-reports.md:209-212]().
*   **`--project-aliases`**: Allows mapping directory names to readable labels (e.g., `ccusage=Usage Tracker`) [rust/crates/ccusage-cli-parser/src/cli-help.json:243-245]().

### Data Flow for Daily Aggregation
The `run_daily` function handles the execution logic, calling `load_daily_summaries` and applying filters.

```mermaid
graph LR
    subgraph "DataLoading"
        A["JSONL/SQLiteLogs"] -- "Parser" --> B["LoadedEntry"]
    end

    subgraph "Aggregation"
        B -- "summarize_by_key" --> C["BucketKind::Daily"]
        C -- "ApplyPricing" --> D["UsageSummary"]
    end

    subgraph "Output"
        D -- "print_usage_table" --> E["TerminalUI"]
        D -- "print_json_or_jq" --> F["JSONSerialization"]
    end
```
Sources: `[rust/crates/ccusage/src/commands/mod.rs:31-68]()`, `[docs/guide/daily-reports.md:141-165]()`.

---

## Weekly and Monthly Reports

These commands provide higher-level summaries for trend analysis by grouping daily data into larger buckets.

*   **`weekly`**: Groups usage by week. Users can configure the start day (e.g., `monday`) via `--start-of-week` [docs/guide/weekly-reports.md:45-58](). Implementation is found in `run_weekly` [rust/crates/ccusage/src/commands/mod.rs:108-142]().
*   **`monthly`**: Groups usage by calendar month (YYYY-MM). Useful for long-term budget planning [docs/guide/monthly-reports.md:38-43](). The `run_bucket` function handles generic monthly aggregation [rust/crates/ccusage/src/commands/mod.rs:70-106]().

---

## Session Report

The `session` command groups usage by individual conversation IDs or threads.

*   **Lookup by ID**: Use `ccusage session --id <session-id>` to inspect a single thread [docs/guide/session-reports.md:18-22](). This triggers `run_session_id` [rust/crates/ccusage/src/commands/mod.rs:146-147]().
*   **Sorting**: Sessions are sorted by cost (highest first) by default [docs/guide/session-reports.md:93-95]().
*   **Identifiers**: For Claude Code, session IDs are the filenames in the project data directories [docs/guide/session-reports.md:49-51]().

The logic uses a `SessionAccumulator` to group `LoadedEntry` records by project path and session ID [rust/crates/ccusage/src/commands/mod.rs:153-166]().

---

## Blocks Report

The `blocks` command analyzes usage within **5-hour billing windows**, matching the internal session tracking logic used by Claude Code.

### Key Features
*   **Active Block Tracking**: Shows time remaining, current burn rate, and projected final cost [docs/guide/blocks-reports.md:52-57]().
*   **`--token-limit` / `-t`**: Set a threshold (e.g., `500000` or `max`) to see progress bars and quota warnings [docs/guide/blocks-reports.md:86-96]().
*   **`--session-length`**: Override the default 5-hour duration [rust/crates/ccusage-cli-parser/src/cli-help.json:160-163]().

### Implementation: Block Identification
The core logic resides in `identify_session_blocks` [rust/crates/ccusage/src/commands/mod.rs:24-24](), which groups `LoadedEntry` records into buckets based on activity gaps and rolling windows. The command is handled by `run_blocks` [rust/crates/ccusage/src/commands/mod.rs:205-274]().

---

## Statusline Command

The `statusline` command is a high-performance command designed for integration into shell prompts or IDE status bars, primarily for Claude Code's `statusLine` hook.

### Configuration Options
*   **`--cost-source`**: Determines if the cost is calculated by `ccusage`, taken from the `cc` logs, or `both` for comparison [docs/guide/statusline.md:171-180]().
*   **`--visual-burn-rate`**: Adds visual indicators like emojis (`--visual-burn-rate emoji`) to signify token consumption intensity [docs/guide/statusline.md:81-87]().
*   **`--no-offline`**: Explicitly disable offline mode to fetch the latest pricing from the API [docs/guide/statusline.md:63-73]().

### Output Format
It emits a single line of text with ANSI colors [docs/guide/statusline.md:109-113]():
`🤖 Fable 5 (high) | 💰 $0.23 session / $1.23 today / $0.45 block (2h 45m left) | 🔥 $0.12/hr | 🧠 25,000 (12%)`

### Integration
Claude Code passes session information via `stdin` to the command [docs/guide/statusline.md:154-154](). The command identifies the active 5-hour billing block and calculates real-time burn rates using `calculate_burn_rate` [rust/crates/ccusage/src/commands/mod.rs:16-16](). The logic is implemented in `run_statusline` [rust/crates/ccusage/src/commands/mod.rs:276-476]().

Sources: `[docs/guide/statusline.md:1-180]()`, `[rust/crates/ccusage/src/commands/mod.rs:276-476]()`, `[apps/ccusage/justfile:61-62]()`.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ccusage/config-schema.json](apps/ccusage/config-schema.json)
- [ccusage.example.json](ccusage.example.json)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/guide/all-reports.md](docs/guide/all-reports.md)
- [docs/guide/antigravity/index.md](docs/guide/antigravity/index.md)
- [docs/guide/config-files.md](docs/guide/config-files.md)
- [docs/guide/configuration.md](docs/guide/configuration.md)
- [docs/guide/environment-variables.md](docs/guide/environment-variables.md)
- [docs/guide/source-support-qa.md](docs/guide/source-support-qa.md)
- [nix/cargo-artifacts.nix](nix/cargo-artifacts.nix)
- [rust/crates/ccusage-config/src/config_schema.rs](rust/crates/ccusage-config/src/config_schema.rs)
- [rust/crates/ccusage/build.rs](rust/crates/ccusage/build.rs)
- [rust/crates/ccusage/src/cli.rs](rust/crates/ccusage/src/cli.rs)

</details>



ccusage provides a multi-layered configuration system designed to balance ease of use with deep technical customization. Configuration spans from simple CLI flags for one-off reports to complex JSON schemas for team-wide project standards.

## Configuration Methods and Priority

The system resolves configuration by merging multiple sources in a strict hierarchy. Higher-priority sources override lower-priority ones.

| Priority | Source | Description |
| :--- | :--- | :--- |
| 1 (High) | **CLI Flags** | Arguments passed directly to the binary (e.g., `--json`, `--offline`). |
| 2 | **Custom Config** | A file specified via the `--config <path>` flag. |
| 3 | **Environment Variables** | System-wide variables like `CODEX_HOME` or `LOG_LEVEL`. |
| 4 | **Local Project Config** | `.ccusage/ccusage.json` located in the current working directory. |
| 5 | **User Config** | `~/.config/claude/ccusage.json` or `~/.claude/ccusage.json`. |
| 6 (Low) | **Built-in Defaults** | Hardcoded fallback values within the Rust core. |

### Configuration Data Flow
The following diagram illustrates how the configuration is initialized and how values are merged during command execution.

**Diagram: Configuration Resolution Pipeline**
```mermaid
graph TD
    subgraph "Initialization_Space"
        A["main.rs"] --> B["ccusage::cli::parse()"]
        B --> C["ConfigContext::from_args()"]
    end

    subgraph "Discovery_Space"
        C --> D["scan_config_path()"]
        D -- "found_--config" --> E["load_config_value(path)"]
        D -- "not_found" --> F["discover_config_paths()"]
        F --> G[".ccusage/ccusage.json"]
        F --> H["~/.config/claude/ccusage.json"]
        G & H --> E
    end

    subgraph "Merging_Space"
        E --> I["ConfigContext::option_maps()"]
        I --> J["Merge_defaults"]
        J --> K["Merge_commands_name"]
        K --> L["Merge_agent_defaults"]
        L --> M["Merge_agent_commands_name"]
        M --> N["Final_Config_Context"]
    end

    subgraph "Execution_Space"
        N --> O["Cli::parse_from_with_config()"]
        O --> P["clap::Parser"]
    end
```
Sources: [rust/crates/ccusage/src/cli.rs:12-29](), [docs/guide/configuration.md:16-24]()

## Environment Variables

Environment variables are primarily used for path discovery and global behavior overrides.

### Agent Path Overrides
If an agent's data is stored in a non-standard location, the following variables override the default search paths. Most support comma-separated lists for aggregating multiple directories.

| Variable | Agent Source | Default Path |
| :--- | :--- | :--- |
| `CLAUDE_CONFIG_DIR` | Claude Code | `~/.config/claude`, `~/.claude` |
| `CODEX_HOME` | Codex | `~/.codex` |
| `OPENCODE_DATA_DIR` | OpenCode | `~/.local/share/opencode` |
| `AMP_DATA_DIR` | Amp | `~/.local/share/amp` |
| `DROID_SESSIONS_DIR` | Droid | `~/.factory/sessions` |
| `CODEBUFF_DATA_DIR` | Codebuff | `~/.config/manicode` |
| `HERMES_HOME` | Hermes Agent | `~/.hermes` |
| `PI_AGENT_DIR` | pi-agent | `~/.pi/agent/sessions` |
| `GOOSE_PATH_ROOT` | Goose | Standard data roots |
| `ANTIGRAVITY_DATA_DIR` | Antigravity | `~/.gemini/antigravity-cli` |
| `OPENCLAW_DIR` | OpenClaw | `~/.openclaw` |
| `KILO_DATA_DIR` | Kilo | `~/.local/share/kilo` |
| `KIMI_DATA_DIR` | Kimi | `~/.kimi`, `~/.kimi-code` |
| `QWEN_DATA_DIR` | Qwen | `~/.qwen` |
| `COPILOT_OTEL_FILE_EXPORTER_PATH` | Copilot | Explicit `.jsonl` file |
| `GEMINI_DATA_DIR` | Gemini CLI | `~/.gemini/tmp` |

### Global Control Variables
- `LOG_LEVEL`: Controls verbosity (0=Silent, 3=Info, 5=Trace). [docs/guide/environment-variables.md:59-67]()
- `CCUSAGE_OFFLINE`: Set to `1` to force offline mode (skip network pricing lookups). [docs/guide/environment-variables.md:116-123]()
- `NO_COLOR` / `FORCE_COLOR`: Standard overrides for ANSI terminal output. [docs/guide/environment-variables.md:125-142]()

Sources: [docs/guide/environment-variables.md:9-25](), [docs/guide/environment-variables.md:31-45]()

## JSON Configuration (`ccusage.json`)

The configuration file allows for granular control over every aspect of the reporting engine. It is structured into `defaults`, `commands`, and agent-specific namespaces.

### Configuration Entity Mapping
The configuration structure is defined in the Rust core and exported as a JSON schema.

**Diagram: Configuration Entity Mapping**
```mermaid
classDiagram
    class CcusageConfig {
        <<rust/crates/ccusage-config/src/config_schema.rs>>
        +SharedOptions defaults
        +RootCommandsConfig commands
        +AgentConfigs agents
    }
    class SharedOptions {
        <<rust/crates/ccusage-config/src/config_schema.rs>>
        +String timezone
        +bool breakdown
        +ConfigCostMode mode
        +ConfigPricingOverride pricingOverrides
    }
    class RootCommandsConfig {
        <<rust/crates/ccusage-config/src/config_schema.rs>>
        +DailyOptions daily
        +WeeklyOptions weekly
        +SharedOptions monthly
        +SharedOptions session
    }
    class ConfigPricingOverride {
        <<rust/crates/ccusage-config/src/config_schema.rs>>
        +f64 inputCostPerToken
        +f64 outputCostPerToken
        +f64 fastMultiplier
    }
    CcusageConfig *-- SharedOptions
    CcusageConfig *-- RootCommandsConfig
    RootCommandsConfig *-- SharedOptions
```
Sources: [apps/ccusage/config-schema.json:4-164](), [docs/guide/config-files.md:112-180]()

### Pricing Overrides
Users can override the built-in pricing engine by specifying custom costs per model. This is useful for private LLM deployments or custom enterprise pricing. Overrides are keyed by the raw model name.

```json
{
  "defaults": {
    "pricingOverrides": {
      "gpt-4o": {
        "inputCostPerToken": 0.000005,
        "outputCostPerToken": 0.000015
      },
      "[pi] gpt-5.4": {
        "inputCostPerToken": 0.0000025,
        "outputCostPerToken": 0.000015
      }
    }
  }
}
```
Sources: [apps/ccusage/config-schema.json:113-164](), [ccusage.example.json:10-16]()

## Cost Calculation Modes

The `mode` property in configuration (or `--mode` flag) determines how the engine derives financial data.

1.  **`auto` (Default)**: Uses the agent's pre-calculated cost if available (e.g., recorded in source logs). Falls back to `calculate` if missing. [apps/ccusage/config-schema.json:76-80]()
2.  **`calculate`**: Ignores any pre-calculated values in the logs. Forces a fresh calculation using the internal pricing engine and token counts. [docs/guide/configuration.md:180]()
3.  **`display`**: Only shows costs that were already present in the source logs. If no cost was recorded by the agent, the field remains empty. [docs/guide/configuration.md:180]()

Sources: [apps/ccusage/config-schema.json:75-81](), [docs/guide/antigravity/index.md:63-74]()

## Implementation Details

### Config Loading Logic
The CLI entry point in `main.rs` calls `ccusage::cli::parse()` [rust/crates/ccusage/src/cli.rs:12-29](). This function initializes `ConfigContext` from the raw OS arguments before passing them to the `ccusage_cli_parser`.

The merging logic within a configuration file follows this priority:
1.  Top-level `defaults`
2.  Top-level `commands.<cmd>` (e.g., `daily`)
3.  Agent-specific `defaults` (e.g., `claude.defaults`)
4.  Agent-specific command overrides (e.g., `claude.commands.daily`)

### Named Pi Stores
A unique configuration feature is the ability to define `pi.stores` [docs/guide/config-files.md:285](). These allow users to include additional pi-format session directories (e.g., from forks or tools like `omp`) into unified reports. Store names must match the pattern `^[a-z][a-z0-9_-]{0,31}$`. These stores are additive to the default `pi` agent and prefix models with `[name]` in the output.

### Source Support Criteria
New agents are added to the codebase based on the availability of local usage records. A source is considered "supportable" if its local files include:
- Per-message or per-turn token counts.
- Model identifiers.
- Timestamps for date filtering.
- Session or conversation identifiers.

Sources that only provide transcript text or cloud-only state (like Devin or Grok CLI) are generally excluded to avoid inaccurate estimation. [docs/guide/source-support-qa.md:1-26]()

Sources: [rust/crates/ccusage/src/cli.rs:12-29](), [docs/guide/config-files.md:283-285](), [docs/guide/source-support-qa.md:9-19]()

---

# Page: JSON Output

# JSON Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/cli-options.md](docs/guide/cli-options.md)
- [docs/guide/json-output.md](docs/guide/json-output.md)
- [rust/crates/ccusage-cli/src/types.rs](rust/crates/ccusage-cli/src/types.rs)

</details>



The `ccusage` CLI provides a first-class structured JSON output mode for all report types. This feature is designed for programmatic consumption, allowing users to pipe usage data into tools like `jq`, custom dashboards, or statusline scripts [docs/guide/json-output.md:1-3]().

## Enabling JSON Output

JSON output is activated using the `--json` (or `-j`) flag [rust/crates/ccusage-cli/src/types.rs:38](). This flag is part of the `SharedArgs` struct, making it available across all report commands [rust/crates/ccusage-cli/src/types.rs:31-56]().

### Usage Examples
```bash
# Get daily report as JSON
ccusage daily --json

# Extract only the total cost using jq
ccusage daily --json | jq ".totals.totalCost"

# Remove cost data from the JSON output
ccusage monthly --json --no-cost
```
Sources: [docs/guide/cli-options.md:52-54](), [docs/guide/cli-options.md:60-62](), [docs/guide/cli-options.md:260-265](), [rust/crates/ccusage-cli/src/types.rs:38]()

## Data Flow and Implementation

The transformation from internal Rust structures to JSON occurs in the reporting layer of each adapter and the core aggregator.

### Implementation Logic
1.  **Command Execution**: The CLI parses the `--json` flag into `SharedArgs` [rust/crates/ccusage-cli/src/types.rs:38]().
2.  **Aggregation**: Data is collected into internal structures. For unified reports, this involves grouping `LoadedEntry` records into `UsageSummary` buckets [rust/crates/ccusage-cli/src/types.rs:137-142]().
3.  **Serialization**: The reporting logic converts these structs into `serde_json::Value` objects. Multi-section reports (via `--sections`) combine these into a single JSON object where the invoked command's section is primary [docs/guide/json-output.md:32-38]().
4.  **Output**: The final JSON is printed to `stdout`. If `--no-cost` is present, cost fields are recursively stripped before output [docs/guide/json-output.md:23-30]().

### Entity Mapping: Data to JSON
The following diagram illustrates how internal code entities map to the resulting JSON structure.

**JSON Serialization Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["AgentCommandArgs (Struct)"] -- "contains" --> B["SharedArgs (Struct)"]
        B -- "json: bool" --> C["Output Logic"]
        B -- "no_cost: bool" --> D["Field Stripper"]
        E["AgentReportKind (Enum)"] -- "defines" --> F["JSON Root Keys"]
    end

    subgraph "JSON Output Space"
        F --> G["{ 'daily': [...], 'totals': {...} }"]
        F --> H["{ 'session': [...], 'totals': {...} }"]
        D -- "Removes" --> I["totalCost, costUSD, cost"]
    end

    C --> G
    C --> H
```
Sources: [rust/crates/ccusage-cli/src/types.rs:31-56](), [rust/crates/ccusage-cli/src/types.rs:120-128](), [rust/crates/ccusage-cli/src/types.rs:137-142](), [docs/guide/json-output.md:30]()

## Schema Definitions

### 1. Standard Reports (Daily, Weekly, Monthly)
For aggregated reports, the top-level keys match the report type (e.g., `"daily"`, `"weekly"`, `"monthly"`) [docs/guide/json-output.md:258-278]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `period` | String | The time period identifier (ISO 8601, e.g., "2026-05-16" or "2026-01") [docs/guide/json-output.md:113](). |
| `inputTokens` | Integer | Prompt tokens consumed [docs/guide/json-output.md:269](). |
| `outputTokens` | Integer | Completion tokens generated [docs/guide/json-output.md:270](). |
| `cacheCreationTokens` | Integer | Tokens written to cache [docs/guide/json-output.md:271](). |
| `cacheReadTokens` | Integer | Tokens read from cache [docs/guide/json-output.md:272](). |
| `totalTokens` | Integer | Sum of all token types [docs/guide/json-output.md:273](). |
| `totalCost` | Float | Estimated cost in USD [docs/guide/json-output.md:274](). |
| `modelsUsed` | Array[String] | List of model identifiers active in this period [docs/guide/json-output.md:275](). |
| `modelBreakdowns` | Array[Object] | Per-model token and cost details [docs/guide/json-output.md:276](). |
| `agents` | Array[Object] | (Unified only) Per-agent breakdown when using `--by-agent` [docs/guide/json-output.md:38](). |

Sources: [docs/guide/json-output.md:38-116](), [docs/guide/json-output.md:258-278]()

### 2. Session Reports
Session reports include specific metadata regarding conversation longevity and agent context [docs/guide/json-output.md:194-244]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `period` | String | Usually the session ID or agent-session name [docs/guide/json-output.md:215](). |
| `agent` | String | The agent that created the session (e.g., "claude") [docs/guide/json-output.md:196](). |
| `metadata.lastActivity`| Timestamp | ISO 8601 timestamp of the most recent activity [docs/guide/json-output.md:201](). |
| `metadata.reasoningOutputTokens` | Integer | Tokens used for internal reasoning (e.g. OpenAI o1/o3) [docs/guide/json-output.md:226](). |

Sources: [docs/guide/json-output.md:194-244]()

### 3. Totals Object
Every JSON report includes a `totals` object at the root level representing the sum of all returned rows in that section [docs/guide/json-output.md:245-252]().

```json
"totals": {
  "cacheCreationTokens": 20,
  "cacheReadTokens": 130,
  "inputTokens": 1400,
  "outputTokens": 300,
  "totalCost": 0.0231375,
  "totalTokens": 1850
}
```
Sources: [docs/guide/json-output.md:245-252]()

## Internal Logic: The JSON Pipeline

The following diagram details the flow when the `--json` flag is processed by the CLI.

**Report Generation Pipeline**
```mermaid
sequenceDiagram
    participant CLI as "ccusage-cli"
    participant ARGS as "AgentCommandArgs"
    participant CORE as "rust/crates/ccusage"
    participant OUT as "Standard Output"

    CLI->>ARGS: Parses -j into SharedArgs.json
    CLI->>CORE: Dispatches command with SharedArgs
    CORE->>CORE: Aggregates records into Summary objects
    Note over CORE: If json == true, serialize to Value
    alt Multi-section (--sections)
        CORE->>CORE: Collect daily, weekly, monthly, session
    end
    CORE->>OUT: Write pretty-printed JSON
```
Sources: [rust/crates/ccusage-cli/src/types.rs:38](), [rust/crates/ccusage-cli/src/types.rs:120-128](), [docs/guide/json-output.md:32-38]()

## Multi-Section Unified Reports
When using `--sections` (e.g., `ccusage daily --sections daily,monthly,session --json`), the JSON output contains multiple keys for each requested report type. The invoked command's section is always included and appears first in the JSON object, followed by others in `daily`, `weekly`, `monthly`, `session` order [docs/guide/json-output.md:32-38]().

Sources: [docs/guide/json-output.md:40-254](), [rust/crates/ccusage-cli/src/types.rs:123]()

## Field Stripping (`--no-cost`)
If the `--no-cost` flag is provided, `ccusage` removes cost-related keys (`totalCost`, `cost`, `costUSD`) from the JSON tree [docs/guide/json-output.md:23-30](). This is handled globally via the `no_cost` field in `SharedArgs` [rust/crates/ccusage-cli/src/types.rs:53]().

Sources: [docs/guide/json-output.md:23-30](), [rust/crates/ccusage-cli/src/types.rs:53]()

## Blocks Reports
The `blocks` command provides structured data for the 5-hour billing block subsystem, including burn rates and projections [rust/crates/ccusage-cli/src/types.rs:94-100]().

```json
{
  "blockStart": "2026-05-16T10:00:00.000Z",
  "isActive": true,
  "burnRate": 2400,
  "projectedCost": 12.5,
  "totalTokens": 17018
}
```
Sources: [docs/guide/json-output.md:19-21](), [rust/crates/ccusage-cli/src/types.rs:94-100]()

Sources:
- `docs/guide/json-output.md`
- `docs/guide/cli-options.md`
- `rust/crates/ccusage-cli/src/types.rs`

---

# Page: Rust Core Engine

# Rust Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/crates/ccusage-terminal/Cargo.toml](rust/crates/ccusage-terminal/Cargo.toml)
- [rust/crates/ccusage/Cargo.toml](rust/crates/ccusage/Cargo.toml)
- [rust/crates/ccusage/src/adapter/mod.rs](rust/crates/ccusage/src/adapter/mod.rs)
- [rust/crates/ccusage/src/main.rs](rust/crates/ccusage/src/main.rs)

</details>



The Rust core engine is the performance-critical heart of `ccusage`. It is responsible for discovering agent log files, parsing heterogeneous data formats, calculating costs using embedded pricing data, and aggregating usage into human-readable reports. The engine is designed for high-speed execution, frequently processing thousands of log entries in milliseconds to support "live" monitoring modes.

### Workspace Structure

The Rust implementation is organized as a Cargo workspace where `members` are split between `adapters/` (source-specific logic) and `crates/` (shared core logic) [rust/Cargo.toml:1-8]().

| Crate | Responsibility |
| :--- | :--- |
| `ccusage` | The main binary crate. Orchestrates command dispatch and links all adapters [rust/crates/ccusage/Cargo.toml:1-10](). |
| `ccusage-core` | The engine's kernel. Contains pricing logic, cost calculation, and shared usage types [rust/Cargo.toml:40](). |
| `ccusage-adapter-common` | Shared utilities for adapters, such as file loading and JSONL parsing helpers [rust/Cargo.toml:25](). |
| `ccusage-cli-parser` | Lower-level CLI parsing logic [rust/Cargo.toml:38](). |
| `ccusage-terminal` | Terminal UI primitives. Handles table rendering, ANSI styling, and responsive layout [rust/crates/ccusage-terminal/Cargo.toml:1-9](). |
| `ccusage-test-support` | Testing utilities. Provides filesystem fixtures for integration tests [rust/Cargo.toml:42](). |

Sources: [rust/Cargo.toml:1-42](), [rust/crates/ccusage/Cargo.toml:1-10](), [rust/crates/ccusage-terminal/Cargo.toml:1-9]()

### Build and Distribution

The engine is built with a focus on binary size and portability.
- **Optimization**: The workspace uses specialized profiles for release builds, including `lto = "fat"`, `opt-level = "z"` (optimize for size), and `strip = "symbols"` to minimize binary footprint [rust/Cargo.toml:65-70]().
- **Memory Allocation**: It leverages `mimalloc` on Linux `musl` targets to improve performance during allocation-heavy JSONL parsing [rust/crates/ccusage/Cargo.toml:50-53]().
- **Static Linking**: The binary utilizes the `bundled` feature for `sqlite` to ensure portability across systems without pre-installed database drivers [rust/Cargo.toml:60]().
- **Embedded Data**: Pricing data is managed via `build.rs` and the `fetch-litellm-pricing` feature, allowing the binary to function offline with embedded snapshots [rust/crates/ccusage/Cargo.toml:5-15]().

Sources: [rust/Cargo.toml:60-70](), [rust/crates/ccusage/Cargo.toml:5-53](), [rust/crates/ccusage/src/main.rs:21-23]()

### System Architecture

The following diagram illustrates how the various Rust modules interact to transform raw agent logs into a final report.

**Data Flow: From Logs to UI**
```mermaid
graph TD
    subgraph "CLI Layer [ccusage-cli-parser / ccusage-cli]"
        CLI["Cli Struct"] --> Dispatch["main.rs::main()"]
    end

    subgraph "Core Engine [ccusage / ccusage-core]"
        Dispatch --> Adapters["Agent Adapters\n(rust/adapters/*)"]
        Adapters --> Common["ccusage-adapter-common\n(loader.rs / parser.rs)"]
        Common --> Pricing["Pricing Engine\n(ccusage-core::pricing)"]
        Pricing --> Aggregator["Aggregation Logic\n(ccusage-core::summary)"]
        Aggregator --> Blocks["Billing Block Subsystem\n(ccusage::blocks)"]
    end

    subgraph "UI Layer [ccusage-terminal]"
        Aggregator --> Table["SimpleTable Rendering"]
        Blocks --> Live["Live Monitor / Watch Mode"]
    end

    Logs["Agent Logs\n(JSONL / SQLite / Protobuf)"] -.-> Adapters
```
Sources: [rust/crates/ccusage/src/main.rs:25-64](), [rust/crates/ccusage/src/adapter/mod.rs:1-17](), [rust/Cargo.toml:1-42]()

---

### Subsystems

The engine is divided into several specialized subsystems, each documented in detail on its own child page.

#### [CLI Parsing and Commands](#3.1)
The CLI is parsed using `ccusage-cli-parser` and `ccusage-cli`. The `main.rs` file acts as the entry point, dispatching commands to specific adapter modules or unified commands like `run_daily` [rust/crates/ccusage/src/main.rs:25-50]().

#### [Pricing Engine](#3.2)
Token costs are calculated using the pricing logic in `ccusage-core`. It supports complex scenarios like tiered costs where a threshold determines base vs. overflow rates [rust/crates/ccusage/src/main.rs:138-142](). It uses an internal `fetch_json` mechanism for updating pricing data [rust/crates/ccusage/src/main.rs:26]().

#### [Aggregation and Reporting](#3.3)
This subsystem handles the grouping of raw records into `UsageSummary` rows. It supports various `BucketKind` values (Daily, Weekly, Monthly, Session) to control aggregation granularity [rust/crates/ccusage/src/main.rs:31-33](). The engine utilizes `jiff` for high-performance timezone-aware date handling [rust/Cargo.toml:46-51]().

#### [Blocks and Live Monitoring](#3.4)
The "Blocks" subsystem identifies billing windows (e.g., 5-hour sessions for Claude Code) via `identify_session_blocks` [rust/crates/ccusage/src/main.rs:10-13](). It calculates "burn rates" to project future usage and identifies gaps between active blocks [rust/crates/ccusage/src/main.rs:34]().

#### [Terminal UI (ccusage-terminal)](#3.5)
A lightweight rendering library that provides `SimpleTable` for grid layouts and handles `unicode-width` for correct terminal alignment [rust/crates/ccusage-terminal/Cargo.toml:7-9](). It integrates with `terminal_size` to detect environment constraints at runtime [rust/Cargo.toml:61]().

**Code Entity Map**
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Command Entry** | `fn main()` | [rust/crates/ccusage/src/main.rs:25]() |
| **Terminal Output** | `ccusage-terminal` | [rust/crates/ccusage-terminal/Cargo.toml:2]() |
| **Adapter Dispatch** | `mod adapter` | [rust/crates/ccusage/src/adapter/mod.rs:1]() |
| **Cost Logic** | `fn tiered_cost` | [rust/crates/ccusage/src/main.rs:76]() |
| **Billing Blocks** | `fn identify_session_blocks` | [rust/crates/ccusage/src/main.rs:10]() |
| **Memory Alloc** | `mimalloc::MiMalloc` | [rust/crates/ccusage/src/main.rs:23]() |
| **HTTP Client** | `ureq` | [rust/crates/ccusage/Cargo.toml:42]() |

Sources: [rust/crates/ccusage/Cargo.toml:1-53](), [rust/Cargo.toml:1-74](), [rust/crates/ccusage-terminal/Cargo.toml:1-12](), [rust/crates/ccusage/src/main.rs:1-108](), [rust/crates/ccusage/src/adapter/mod.rs:1-18]()

---

# Page: CLI Parsing and Commands

# CLI Parsing and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ccusage/config-schema.json](apps/ccusage/config-schema.json)
- [docs/guide/config-files.md](docs/guide/config-files.md)
- [docs/guide/configuration.md](docs/guide/configuration.md)
- [docs/guide/environment-variables.md](docs/guide/environment-variables.md)
- [rust/crates/ccusage-cli-parser/src/cli-commands.json](rust/crates/ccusage-cli-parser/src/cli-commands.json)
- [rust/crates/ccusage-cli-parser/src/parser.rs](rust/crates/ccusage-cli-parser/src/parser.rs)
- [rust/crates/ccusage-cli-parser/src/tests.rs](rust/crates/ccusage-cli-parser/src/tests.rs)
- [rust/crates/ccusage-cli/Cargo.toml](rust/crates/ccusage-cli/Cargo.toml)
- [rust/crates/ccusage-core/src/lib.rs](rust/crates/ccusage-core/src/lib.rs)
- [rust/crates/ccusage-test-support/Cargo.toml](rust/crates/ccusage-test-support/Cargo.toml)
- [rust/crates/ccusage/build.rs](rust/crates/ccusage/build.rs)
- [rust/crates/ccusage/src/adapter/mod.rs](rust/crates/ccusage/src/adapter/mod.rs)
- [rust/crates/ccusage/src/cli.rs](rust/crates/ccusage/src/cli.rs)
- [rust/crates/ccusage/src/cli/last_window.rs](rust/crates/ccusage/src/cli/last_window.rs)
- [rust/crates/ccusage/src/main.rs](rust/crates/ccusage/src/main.rs)

</details>



The `ccusage` CLI is built with a bespoke parsing engine located in the `ccusage-cli` and `ccusage-cli-parser` crates. Unlike many Rust projects that use `clap`, `ccusage` implements a custom parser to handle complex subcommand routing (e.g., `ccusage claude daily` vs `ccusage daily`) and to support deep integration with its hierarchical configuration system.

## CLI Structure and Data Flow

The entry point for command-line execution is in `rust/crates/ccusage/src/cli.rs`. The process involves two primary phases: detecting the command context to load configuration, and then performing the full parse using that configuration to populate default values.

### Command Execution Flow

The following diagram illustrates how raw arguments are transformed into executable command structures.

**CLI Dispatch Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Command (e.g., 'ccusage codex daily --json')"]
    end

    subgraph "Code Entity Space"
        Main["rust/crates/ccusage/src/main.rs :: main()"]
        Parse["rust/crates/ccusage/src/cli.rs :: parse()"]
        ConfigCtx["rust/crates/ccusage-config/src/lib.rs :: ConfigContext::from_args()"]
        CliParse["rust/crates/ccusage/src/cli.rs :: Cli::parse_from_with_config()"]
        CmdEnum["rust/crates/ccusage/src/cli.rs :: Command enum"]
    end

    Input --> Main
    Main --> Parse
    Parse --> ConfigCtx
    ConfigCtx -- "Loads ccusage.json" --> CliParse
    CliParse -- "Returns Cli struct" --> CmdEnum
```
Sources: [rust/crates/ccusage/src/cli.rs:12-29](), [rust/crates/ccusage/src/main.rs:25-28](), [rust/crates/ccusage/src/cli.rs:6-6]()

## Key Data Structures

### The `Cli` Struct
The `Cli` struct represents the top-level result of the parsing operation. It contains the detected `Option<Command>` and global `SharedArgs`.

Sources: [rust/crates/ccusage/src/cli.rs:6-6](), [rust/crates/ccusage/src/cli/last_window.rs:101-104]()

### Shared Arguments (`SharedArgs`)
Most commands embed `SharedArgs`, which contain common flags such as:
* `since` / `until`: Date filtering bounds.
* `json`: Enable JSON output mode.
* `mode`: `CostMode` (Auto, Calculate, Display).
* `timezone`: IANA timezone for grouping.
* `offline`: Use cached pricing data.
* `last`: Number of recent periods to include (resolved to `since` by `last_window::resolve`).

Sources: [rust/crates/ccusage/src/cli/last_window.rs:80-86](), [rust/crates/ccusage/src/cli/last_window.rs:11-24](), [docs/guide/configuration.md:175-182]()

### Agent-Specific Routing
The CLI supports both unified reports (aggregating all agents) and agent-focused commands.
* **Unified**: `ccusage daily` maps to `Command::Daily(AgentCommandArgs)` via internal dispatch.
* **Agent**: `ccusage codex daily` maps to `Command::Codex(AgentCommandArgs)`.

The `AgentCommandArgs` struct holds the `shared` arguments, the `AgentReportKind` (Daily, Weekly, Monthly, Session), and agent-specific parameters like `codex_speed`, `pi_path`, or `open_claw_path`.

Sources: [rust/crates/ccusage/src/main.rs:28-50](), [rust/crates/ccusage/src/cli/last_window.rs:88-98](), [rust/crates/ccusage/src/cli/last_window.rs:65-72]()

## Configuration Integration

The parser is "configuration-aware." Before the final argument parsing occurs, `ConfigContext::from_args` scans the arguments to find the `--config` flag or discover a `ccusage.json` file.

### Hierarchical Configuration Priority
Settings are applied in a strict priority order. The `ConfigContext` facilitates merging these layers before the CLI parser finalizes the `Cli` struct.

1. **Command-line arguments** (highest priority).
2. **Custom config file** (via `--config`).
3. **Environment variables** (e.g., `CODEX_HOME`).
4. **Local project config** (`.ccusage/ccusage.json`).
5. **User config** (`~/.config/claude/ccusage.json`).
6. **Built-in defaults** (lowest priority).

Sources: [docs/guide/configuration.md:14-24](), [rust/crates/ccusage/src/cli.rs:17-23]()

## Command Dispatch

The `main.rs` file contains the match statement that routes the parsed `Cli.command` to specific adapter or command runners.

| Command Variant | Logic Execution |
| :--- | :--- |
| `All` / `None` | `adapter::all::run(args)` (Unified report) |
| `Daily` | `commands::run_daily(args)` |
| `Monthly` / `Weekly` | `commands::run_bucket(...)` |
| `Blocks` | `commands::run_blocks(args)` |
| `Codex` / `Amp` / `Droid` / etc. | `adapter::{agent}::run(args)` |

Sources: [rust/crates/ccusage/src/main.rs:28-63]()

## Help Generation and Schema

### CLI Command Definitions
Subcommands and their descriptions are defined in `cli-commands.json`. This file acts as the source of truth for the help system and the parser's command tree.

Sources: [rust/crates/ccusage-cli-parser/src/cli-commands.json:17-108]()

### JSON Schema Generation
To provide autocompletion and validation for `ccusage.json`, the project maintains a `config-schema.json` file. This schema defines the structure for `defaults`, `commands`, and source-specific overrides (e.g., `claude`, `codex`).

**Config Schema Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        ConfigSchema["apps/ccusage/config-schema.json"]
        CliStruct["rust/crates/ccusage/src/cli.rs :: Cli"]
    end

    subgraph "External Integration"
        UserConfig["ccusage.json"]
        IDE["VS Code / JetBrains Autocomplete"]
    end

    CliStruct -- "defines structure for" --> ConfigSchema
    ConfigSchema -. "$schema reference" .-> UserConfig
    ConfigSchema --> IDE
```
Sources: [apps/ccusage/config-schema.json:1-15](), [docs/guide/config-files.md:7-15]()

## Window Resolution (`--last`)

The `last_window::resolve` function is a critical post-parsing step. It converts a relative `--last N` argument into an absolute `--since` date string based on the command's period unit (Day, Week, or Month).

* For `daily --last 1`, it resolves to today's date.
* For `weekly --last 1`, it resolves to the start of the current week.
* It respects the `timezone` and `start_of_week` (e.g., Monday vs Sunday) settings.

Sources: [rust/crates/ccusage/src/cli/last_window.rs:11-24](), [rust/crates/ccusage/src/cli/last_window.rs:115-121](), [rust/crates/ccusage/src/cli/last_window.rs:140-151]()

---

# Page: Pricing Engine

# Pricing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/actions/commit-and-push-main/action.yaml](.github/actions/commit-and-push-main/action.yaml)
- [.github/scripts/update-litellm-lock.nu](.github/scripts/update-litellm-lock.nu)
- [.github/scripts/update-models-dev-lock.nu](.github/scripts/update-models-dev-lock.nu)
- [.github/workflows/update-pricing.yaml](.github/workflows/update-pricing.yaml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [rust/crates/ccusage-core/src/models-dev-pricing.json](rust/crates/ccusage-core/src/models-dev-pricing.json)
- [rust/crates/ccusage-core/src/pricing.rs](rust/crates/ccusage-core/src/pricing.rs)

</details>



The Pricing Engine is responsible for resolving model names to their respective token costs. It manages a multi-layered hierarchy of data sources, including embedded snapshots, network fallbacks, and user-defined overrides.

## Implementation Overview

The core of the engine is the `PricingMap` struct, which stores `Pricing` data and context limits for models. Costs are normalized to a per-token basis.

### Data Flow and Entity Mapping

The following diagram illustrates how raw pricing data from various sources is transformed and stored within the Rust `ccusage-core` crate.

**Pricing Data Resolution Flow**
```mermaid
graph TD
    subgraph "ExternalSources"
        L["LiteLLM GitHub"]
        MD["models.dev API"]
    end

    subgraph "BuildTime_build_rs"
        BR["build.rs"]
        L -- "fetch_pricing_json" --> BR
        BR -- "compact_pricing_json" --> BTP["litellm-pricing.json (OUT_DIR)"]
    end

    subgraph "StaticAssets_rust_crates_ccusage_core_src"
        SD["models-dev-pricing.json"]
        FM["fast-multiplier-overrides.json"]
    end

    subgraph "RuntimeEntitySpace_pricing_rs"
        PM["PricingMap"]
        P["Pricing struct"]
        MO["PricingOverride (CLI/Config)"]
        
        BTP -- "load_json_with_overrides" --> PM
        SD -- "enable_embedded_models_dev_fallback" --> PM
        FM -- "FastMultiplierOverrides::load" --> PM
        MO -- "load_with_overrides" --> PM
        PM -- "get_pricing" --> P
    end

    MD -- "fetch_models_dev_json" --> PM
```
Sources: [rust/crates/ccusage-core/src/pricing.rs:72-78](), [rust/crates/ccusage-core/src/pricing.rs:26-43](), [rust/crates/ccusage-core/src/pricing.rs:14-17]()

## Pricing Sources

### 1. Embedded LiteLLM Data
At build time, `build.rs` fetches the LiteLLM pricing catalog from GitHub. It filters for relevant models (Claude, GPT, etc.) and compacts the JSON to reduce binary size before embedding it via `include_str!`.

*   **Key Source**: `litellm-pricing.json` (generated in `OUT_DIR`) [rust/crates/ccusage-core/src/pricing.rs:14-15]()
*   **Data Structure**: Uses `CompactLiteLlmPricing` with short keys (e.g., `i` for input, `o` for output) to minimize footprint [rust/crates/ccusage-core/src/pricing.rs:112-123]().

### 2. models.dev Snapshots and Fallback
The engine uses `models.dev` as a secondary source for models not found in LiteLLM.
*   **Embedded Snapshot**: A pinned snapshot of Anthropic and Kimi/Moonshot models is committed to the repo at `rust/crates/ccusage-core/src/models-dev-pricing.json` and embedded [rust/crates/ccusage-core/src/pricing.rs:16](). This ensures offline availability for common models like `kimi-k2.6` [rust/crates/ccusage-core/src/models-dev-pricing.json:1-11]().
*   **Network Fallback**: If not in `--offline` mode, the engine can attempt to fetch the live `models.dev` API [rust/crates/ccusage-core/src/pricing.rs:20](). It uses a `ModelsDevPricingCache` with a 60-second retry delay (`MODELS_DEV_FAILURE_RETRY_AFTER`) to manage failures [rust/crates/ccusage-core/src/pricing.rs:21](), [rust/crates/ccusage-core/src/pricing.rs:142-176]().

### 3. Fast Multiplier Overrides
Certain models utilize a "fast" pricing tier. The engine loads overrides from `fast-multiplier-overrides.json` to adjust costs based on model name prefixes or exact matches.
*   **Exact Matches**: Used for specific versions like `gpt-4o-mini` or specific routing variants [rust/crates/ccusage-core/src/pricing.rs:211-213]().
*   **Prefix Matches**: Used for model families [rust/crates/ccusage-core/src/pricing.rs:220-222]().
*   **Resolution**: `multiplier_for` handles normalization (replacing `.` or `@` with `-`) before matching [rust/crates/ccusage-core/src/pricing.rs:219-225]().

## Cost Calculation Logic

The `Pricing` struct holds the raw rates used during aggregation.

| Field | Description |
| :--- | :--- |
| `input` | Base cost per input token. |
| `output` | Base cost per output token. |
| `cache_create` | Cost to write to cache. |
| `cache_read` | Cost to read from cache. |
| `fast_multiplier` | Multiplier applied to base costs for high-speed tiers. |
| `*_above_200k` | Tiered pricing for long-context windows. |

Sources: [rust/crates/ccusage-core/src/pricing.rs:26-43]()

### Logic Flow: `get_pricing`
When a model's cost is requested via `get_pricing`, the engine follows this priority:
1.  **Exact Match**: Check `PricingMap` for the full model ID.
2.  **Date Suffix Stripping**: If the model ends in an 8-digit date (e.g., `claude-3-5-sonnet-20240620`), it strips the date (`MODEL_DATE_SUFFIX_DIGITS`) and tries again [rust/crates/ccusage-core/src/pricing.rs:24]().
3.  **Fallback Sources**: Check embedded `models.dev` data or perform a network fetch if enabled.

### Tiered Pricing
The engine supports tiered pricing for long-context requests. For example, OpenAI models often switch to a higher rate after a specific input token threshold.
*   **Thresholds**: Defaults to 200k tokens (`DEFAULT_LONG_CONTEXT_THRESHOLD_TOKENS`) [rust/crates/ccusage-core/src/pricing.rs:46](), but OpenAI uses 272k (`OPENAI_LONG_CONTEXT_THRESHOLD_TOKENS`) [rust/crates/ccusage-core/src/pricing.rs:51]().
*   **Calculation**: The calculation logic accounts for these thresholds per model [rust/crates/ccusage-core/src/pricing.rs:37-41]().

## Configuration and Overrides

Users can override pricing via the `ccusage.json` config file or CLI flags using the `PricingOverride` struct [rust/crates/ccusage-core/src/pricing.rs:7]().

**Entity Association: Configuration to Code**
```mermaid
graph LR
    subgraph "NaturalLanguage_UserSpace"
        CFG["ccusage.json"]
        FLAG["--price-input"]
    end

    subgraph "CodeEntitySpace"
        PO["ccusage_cli::PricingOverride"]
        LWO["PricingMap::load_with_overrides"]
        GP["PricingMap::get_pricing"]
    end

    CFG -- "deserializes to" --> PO
    FLAG -- "populates" --> PO
    PO -- "passed to" --> LWO
    LWO -- "updates" --> GP
```
Sources: [rust/crates/ccusage-core/src/pricing.rs:7](), [rust/crates/ccusage-core/src/pricing.rs:72-80]()

### Offline Mode
When the `--offline` flag is set, the engine skips all network calls to `models.dev`, relying strictly on the build-time embedded JSON files.

## Pricing Data Pipeline
The pricing data is kept fresh via an automated GitHub Actions workflow [`.github/workflows/update-pricing.yaml:1-6`]().

1.  **LiteLLM Update**: The `.github/scripts/update-litellm-lock.nu` script bumps the `litellm` flake input and checks if the remote `model_prices_and_context_window.json` has changed [`.github/scripts/update-litellm-lock.nu:6-19`]().
2.  **models.dev Update**: The `.github/scripts/update-models-dev-lock.nu` script bumps the `models-dev` input and runs `just gen-models-dev-pricing` to regenerate snapshots [`.github/scripts/update-models-dev-lock.nu:11-23`]().
3.  **Verification**: The workflow runs `nix flake check` and Rust tests to ensure the new pricing data doesn't break the build or aggregation logic [`.github/workflows/update-pricing.yaml:54-61`]().
4.  **Persistence**: If changes are detected, it commits and pushes the updated `flake.lock` and JSON snapshots back to `main` [`.github/workflows/update-pricing.yaml:74-80`]().

Sources: [flake.nix:20-27](), [rust/crates/ccusage-core/src/models-dev-pricing.json:1-10](), [rust/crates/ccusage-core/src/pricing.rs:14-20]()

---

# Page: Aggregation and Reporting

# Aggregation and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/adapters/common/src/lib.rs](rust/adapters/common/src/lib.rs)
- [rust/adapters/opencode/src/lib.rs](rust/adapters/opencode/src/lib.rs)
- [rust/adapters/opencode/src/loader.rs](rust/adapters/opencode/src/loader.rs)
- [rust/crates/ccusage-adapter-all/src/loader.rs](rust/crates/ccusage-adapter-all/src/loader.rs)
- [rust/crates/ccusage-adapter-all/src/report.rs](rust/crates/ccusage-adapter-all/src/report.rs)
- [rust/crates/ccusage-core/src/date_utils.rs](rust/crates/ccusage-core/src/date_utils.rs)
- [rust/crates/ccusage-core/src/summary.rs](rust/crates/ccusage-core/src/summary.rs)

</details>



The aggregation and reporting system transforms raw usage events (`LoadedEntry`) into structured, human-readable summaries (`UsageSummary` or `AllRow`). This process involves grouping data by time buckets or session IDs, resolving model aliases for consistency, calculating costs based on token tiers, and formatting the results for terminal tables or JSON output.

## Data Flow: From Raw Entry to Summary

The transition from raw data to a report follows a pipeline of accumulation and aggregation. The core logic resides in `rust/crates/ccusage-core/src/summary.rs` for general data structures and `rust/crates/ccusage-adapter-all/src/loader.rs` for the multi-agent aggregation logic.

### UsageAccumulator
The `UsageAccumulator` is the internal engine for collapsing multiple `LoadedEntry` records into a single `UsageSummary`. It maintains running totals for tokens, costs, and model-specific breakdowns [rust/crates/ccusage-core/src/summary.rs:39-48]().

- **Token Aggregation**: It sums input, output, and cache tokens using the `TokenCounts` struct [rust/crates/ccusage-core/src/summary.rs:52-54]().
- **Cost Calculation**: It accumulates pre-calculated costs from the entry [rust/crates/ccusage-core/src/summary.rs:55]().
- **Model Resolution**: It resolves model names via `resolve_model_name` [rust/crates/ccusage-core/src/summary.rs:63]() to ensure that variants or aliases are grouped together in the `ModelBreakdown` [rust/crates/ccusage-core/src/summary.rs:71-87]().

### SessionAccumulator
For session-based reporting, the `SessionAccumulator` wraps a `UsageAccumulator` and adds logic to track temporal bounds (earliest/latest activity) and project metadata [rust/crates/ccusage-core/src/summary.rs:117-122](). It extracts the `session_id` and `project_path` from the latest entry in the group to represent the session's final state [rust/crates/ccusage-core/src/summary.rs:150-160]().

### Summary Logic Diagram
This diagram bridges the Natural Language concepts of "Bucketing" and "Accumulation" to the Rust entities implementing them.

"Aggregation Logic Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Raw Log Entry"] --> B["Group by Key"]
        B --> C["Accumulate Totals"]
        C --> D["Final Report Row"]
    end

    subgraph "Code_Entity_Space"
        E["LoadedEntry"] --> F["summarize_by_key"]
        F --> G["UsageAccumulator"]
        G --> H["UsageSummary"]
        H --> I["AllRow"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> I
```
Sources: [rust/crates/ccusage-core/src/summary.rs:14-37](), [rust/crates/ccusage-core/src/summary.rs:39-48](), [rust/crates/ccusage-adapter-all/src/types.rs:20-21]()

---

## Time Bucketing and BucketKind

Reporting supports four primary temporal granularities, defined by `AgentReportKind` and mapped to `BucketKind` for internal aggregation [rust/crates/ccusage-core/src/summary.rs:164-167]().

| Bucket Type | Logic | Implementation |
| :--- | :--- | :--- |
| **Daily** | Groups by ISO date string (YYYY-MM-DD). | `summarize_by_key` with `entry.date` [rust/crates/ccusage-core/src/summary.rs:14-37]() |
| **Weekly** | Groups by the start of the week based on `WeekDay` config. | `summarize_summaries_by_bucket` [rust/crates/ccusage-core/src/summary.rs:181]() |
| **Monthly** | Groups by YYYY-MM prefix. | `summarize_summaries_by_bucket` [rust/crates/ccusage-core/src/summary.rs:180]() |
| **Session** | Groups by unique `session_id`. | `SessionAccumulator` [rust/crates/ccusage-core/src/summary.rs:117-161]() |

Sources: [rust/crates/ccusage-core/src/summary.rs:164-197](), [rust/crates/ccusage-adapter-all/src/loader.rs:91-98]()

---

## Cost Calculation and Pricing

The pricing engine determines the financial impact of usage. It is loaded with overrides from the CLI [rust/crates/ccusage-adapter-all/src/loader.rs:83-89]().

### Pricing Application
Costs are typically calculated during the loading phase within individual adapters. For example, `load_priced_summary_agent_rows` uses a `PricingMap` to attach costs to entries before they are aggregated into summaries [rust/crates/ccusage-adapter-all/src/loader.rs:154-162]().

### Cache Pricing
The engine specifically handles ephemeral cache pricing:
- **Cache Creation**: Tokens used to write to the cache.
- **Cache Read**: Tokens read from an existing cache, typically priced at a discount compared to standard input [rust/crates/ccusage-core/src/summary.rs:102-103]().

Sources: [rust/crates/ccusage-adapter-all/src/loader.rs:83-89](), [rust/crates/ccusage-core/src/summary.rs:55-58](), [rust/crates/ccusage-core/src/summary.rs:100-103]()

---

## Model Alias Resolution

To prevent reports from being fragmented by minor model name variations (e.g., versioned strings vs. generic names), the system uses a resolution layer.

1. **Resolution**: `UsageAccumulator` uses `crate::model_aliases::resolve_model_name(model)` to map raw model strings to canonical names [rust/crates/ccusage-core/src/summary.rs:63]().
2. **Breakdown Grouping**: Once resolved, usage is keyed by the canonical name in the `breakdown_indexes` map to ensure all variants contribute to the same `ModelBreakdown` row [rust/crates/ccusage-core/src/summary.rs:64-87]().

Sources: [rust/crates/ccusage-core/src/summary.rs:62-87]()

---

## Output Formatting

After aggregation, the `AllRow` list is passed to the report module in `ccusage-adapter-all` for either table or JSON generation.

### Terminal Tables
The `print_table` function handles rendering to the terminal [rust/crates/ccusage-adapter-all/src/report.rs:193-198]().
- **Compact Mode**: Triggered by narrow terminal widths. It uses `should_use_compact_layout` to decide which columns to display [rust/crates/ccusage-adapter-all/src/report.rs:206-211]().
- **Styling**: Uses `SimpleTable` from the terminal crate, applying ANSI colors and box titles [rust/crates/ccusage-adapter-all/src/report.rs:213-215]().

### JSON and JQ
If JSON output is requested, the system produces structured data via `report_json_with_agents` [rust/crates/ccusage-adapter-all/src/report.rs:27-36]().
- **Schema**: Includes arrays of rows keyed by the report kind (e.g., "daily", "session") and a "totals" object [rust/crates/ccusage-adapter-all/src/report.rs:32-35]().
- **JQ Integration**: `print_sections_report_json` can spawn a `jq` subprocess and pipe the JSON into it for immediate filtering [rust/crates/ccusage-adapter-all/src/report.rs:73-89]().

### Output System Architecture
"Output Generation Strategy"
```mermaid
graph LR
    subgraph "Aggregation_Result"
        AR["AllRow / AllSectionsLoadResult"]
    end

    subgraph "Formatting_Logic"
        AR --> JSON{"shared.json?"}
        JSON -- "Yes" --> JQ{"shared.jq?"}
        JQ -- "Yes" --> JQProc["print_sections_report_json -> jq process"]
        JQ -- "No" --> JWriter["serde_json::to_writer_pretty"]
        
        JSON -- "No" --> Table["print_table"]
        Table --> Layout["should_use_compact_layout"]
        Layout -- "Yes" --> CTable["SimpleTable (Compact)"]
        Layout -- "No" --> WTable["SimpleTable (Wide)"]
    end
```
Sources: [rust/crates/ccusage-adapter-all/src/report.rs:62-98](), [rust/crates/ccusage-adapter-all/src/report.rs:193-215]()

---

# Page: Blocks and Live Monitoring

# Blocks and Live Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/blocks-reports.md](docs/guide/blocks-reports.md)
- [docs/guide/live-monitoring.md](docs/guide/live-monitoring.md)
- [rust/crates/ccusage-core/src/last_window.rs](rust/crates/ccusage-core/src/last_window.rs)
- [rust/crates/ccusage/src/blocks.rs](rust/crates/ccusage/src/blocks.rs)

</details>



The **Blocks** subsystem is a specialized analysis engine designed to align token usage with Claude Code's **5-hour billing windows**. Unlike standard daily or weekly buckets, blocks represent rolling windows of activity that track session duration, token burn rates, and future usage projections.

## Session Block Identification

The core logic for partitioning raw usage data into blocks resides in the `identify_session_blocks` function [rust/crates/ccusage/src/blocks.rs:53-103](). This algorithm processes a vector of `LoadedEntry` records and groups them based on a configurable session duration (defaulting to 5 hours) [rust/crates/ccusage/src/blocks.rs:55-60]().

### The Partitioning Algorithm
1.  **Sorting**: Entries are sorted by timestamp to ensure chronological processing [rust/crates/ccusage/src/blocks.rs:61-61]().
2.  **Boundary Detection**: A new block is started if the time since the current block's start exceeds the session duration, or if the gap between the current entry and the last entry in the current set exceeds the session duration [rust/crates/ccusage/src/blocks.rs:73-75]().
3.  **Hour Flooring**: Block start times are "floored" to the start of the hour via `floor_to_hour` to align with typical provider billing cycles [rust/crates/ccusage/src/blocks.rs:89-89](), [rust/crates/ccusage/src/blocks.rs:105-107]().
4.  **Gap Identification**: If a significant period of inactivity is detected between entries, a "Gap Block" is inserted via `create_gap_block` to represent idle time [rust/crates/ccusage/src/blocks.rs:83-88](), [rust/crates/ccusage/src/blocks.rs:149-164]().

### Block Creation Flow

The following diagram maps the transition from raw log entries to structured `SessionBlock` entities.

**Diagram: Entry to Block Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Activity"] -- "generates" --> B["JSONL Log Entries"]
        C["5-Hour Window"] -- "defines" --> D["Billing Block"]
    end

    subgraph "Code Entity Space"
        B --> E["LoadedEntry"]
        E -- "passed to" --> F["identify_session_blocks()"]
        F -- "calls" --> G["create_block()"]
        F -- "detects idle" --> H["create_gap_block()"]
        G -- "produces" --> I["SessionBlock struct"]
        H -- "produces" --> I
    end

    I -- "contains" --> J["TokenCounts"]
    I -- "contains" --> K["cost_usd: f64"]
    I -- "tracks" --> L["is_active: bool"]
```
Sources: [rust/crates/ccusage/src/blocks.rs:22-35](), [rust/crates/ccusage/src/blocks.rs:53-147]()

## Active Block Projections

When a block is identified as `is_active` (meaning the current time is within the window and recent activity has occurred), the system calculates real-time metrics to help users manage their quota [rust/crates/ccusage/src/blocks.rs:117-117]().

### Burn Rate Calculation
The burn rate is calculated by `calculate_burn_rate` [rust/crates/ccusage/src/blocks.rs:271-284](). It measures the total tokens consumed relative to the elapsed time in minutes since the block began.
- **Formula**: `total_tokens / minutes_elapsed` [rust/crates/ccusage/src/blocks.rs:280-280]().
- **Minimum duration**: To avoid skewed data from very short sessions, a 1-minute floor is applied [rust/crates/ccusage/src/blocks.rs:278-278]().

### Usage Projection
The `project_block_usage` function [rust/crates/ccusage/src/blocks.rs:286-302]() estimates the final state of the block if the current burn rate continues for the remainder of the window.
- **Projected Tokens**: `current_tokens + (burn_rate * remaining_minutes)` [rust/crates/ccusage/src/blocks.rs:297-297]().
- **Projected Cost**: Calculated by applying the pricing engine to the projected token totals [rust/crates/ccusage/src/blocks.rs:298-298]().

Sources: [rust/crates/ccusage/src/blocks.rs:271-302]()

## Live Monitoring and Statusline

Historically, the system included a dedicated `--live` dashboard [docs/guide/live-monitoring.md:1-4](). In version 18.0.0, this was removed in favor of the `statusline` command for real-time terminal integration [docs/guide/live-monitoring.md:5-7](), [docs/guide/blocks-reports.md:104-108]().

### Statusline Integration
The `statusline` command provides a compact view designed for Claude Code's status line hooks. It integrates the block analysis logic to show:
- **Active Block Cost**: Current 5-hour window spending.
- **Time Remaining**: Time left before the current block expires.
- **Visual Burn Rate**: Token consumption speed with color-coded thresholds.

### Block Display Logic
The `print_blocks_table` function [rust/crates/ccusage/src/blocks.rs:356-481]() handles the visual representation of these windows for the standard `blocks` command. It uses `ccusage_terminal::SimpleTable` to render a multi-line view for active blocks, including:
- **Status Indicators**: ⏰ Active vs ✅ Completed [rust/crates/ccusage/src/blocks.rs:387-396]().
- **Visual Warnings**: If a `--token-limit` is provided, the system displays warning or alert colors when projected usage exceeds thresholds (default 80% for warnings defined in `BLOCKS_WARNING_THRESHOLD`) [rust/crates/ccusage/src/blocks.rs:18-18](), [rust/crates/ccusage/src/blocks.rs:195-204]().

### Data Flow: CLI to Output

**Diagram: Blocks Command Execution**
```mermaid
sequenceDiagram
    participant CLI as "ccusage_cli::Cli"
    participant CMD as "commands::run_blocks"
    participant BLK as "blocks.rs"
    participant TUI as "ccusage_terminal::SimpleTable"

    CLI->>CMD: "AgentCommandArgs { kind: Blocks, .. }"
    CMD->>BLK: "identify_session_blocks(entries, length)"
    BLK-->>CMD: "Vec<SessionBlock>"
    CMD->>BLK: "sort_blocks()"
    CMD->>BLK: "filter_blocks_by_date()"
    
    alt "JSON Output"
        CMD->>BLK: "block_json()"
        CMD->>CLI: "print_json_or_jq()"
    else "Table Output"
        CMD->>BLK: "print_blocks_table()"
        BLK->>TUI: "new()"
        TUI-->>CMD: "Rendered ANSI Table"
    end
```
Sources: [rust/crates/ccusage/src/blocks.rs:53-103](), [rust/crates/ccusage/src/blocks.rs:166-182](), [rust/crates/ccusage/src/blocks.rs:356-481]()

## Key Data Structures

| Struct | Purpose | Source |
| :--- | :--- | :--- |
| `SessionBlock` | Holds all data for a billing window, including entries, costs, and metadata. | [rust/crates/ccusage/src/blocks.rs:23-35]() |
| `BurnRate` | Container for tokens per minute and cost per hour metrics. | [rust/crates/ccusage/src/blocks.rs:37-43]() |
| `Projection` | Stores estimated totals for tokens and cost for an active block. | [rust/crates/ccusage/src/blocks.rs:45-51]() |
| `TokenCounts` | Aggregates input, output, and cache tokens (used within block). | [rust/crates/ccusage/src/blocks.rs:31-31]() |

Sources: [rust/crates/ccusage/src/blocks.rs:23-51]()

---

# Page: Terminal UI (ccusage-terminal)

# Terminal UI (ccusage-terminal)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/crates/ccusage-core/src/progress.rs](rust/crates/ccusage-core/src/progress.rs)
- [rust/crates/ccusage-terminal/README.md](rust/crates/ccusage-terminal/README.md)
- [rust/crates/ccusage-terminal/src/lib.rs](rust/crates/ccusage-terminal/src/lib.rs)
- [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_full_table_with_multiline_cells_and_separators.snap](rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_full_table_with_multiline_cells_and_separators.snap)
- [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_narrow_table_with_wrapping_truncation_and_compact_dates.snap](rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_narrow_table_with_wrapping_truncation_and_compact_dates.snap)
- [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__title__tests__snapshots_multiline_box_title_layout.snap](rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__title__tests__snapshots_multiline_box_title_layout.snap)
- [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__width__tests__snapshots_ansi_truncation_boundary.snap](rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__width__tests__snapshots_ansi_truncation_boundary.snap)
- [rust/crates/ccusage-terminal/src/style.rs](rust/crates/ccusage-terminal/src/style.rs)
- [rust/crates/ccusage-terminal/src/table.rs](rust/crates/ccusage-terminal/src/table.rs)
- [rust/crates/ccusage-terminal/src/terminal.rs](rust/crates/ccusage-terminal/src/terminal.rs)
- [rust/crates/ccusage-terminal/src/title.rs](rust/crates/ccusage-terminal/src/title.rs)
- [rust/crates/ccusage-terminal/src/width.rs](rust/crates/ccusage-terminal/src/width.rs)

</details>



The `ccusage-terminal` crate provides the presentation layer for the `ccusage` CLI. It is responsible for rendering structured data into human-readable terminal output, handling responsive table layouts, ANSI styling, and accurate unicode width calculations.

## Core Components

### SimpleTable Rendering
The primary entity for data display is the `SimpleTable` struct [rust/crates/ccusage-terminal/src/table.rs:15-22](). It supports headers, row alignments, and manual separators. The table is rendered by calculating optimal column widths and expanding cells into multiple physical lines if the content wraps [rust/crates/ccusage-terminal/src/table.rs:67-98]().

**Key Logic:**
- **Alignment:** Columns can be aligned `Left` or `Right` [rust/crates/ccusage-terminal/src/table.rs:10-13]().
- **Multiline Support:** The `expand_multiline_row` function breaks cells into multiple lines to maintain table structure when content exceeds column width [rust/crates/ccusage-terminal/src/table.rs:151-174]().
- **Styling:** Headers are automatically colored blue using the internal styling engine [rust/crates/ccusage-terminal/src/table.rs:74-74]().
- **Separators:** Manual horizontal separators can be inserted between rows using `separator()` [rust/crates/ccusage-terminal/src/table.rs:50-52]().

**Sources:** [rust/crates/ccusage-terminal/src/table.rs:10-98](), [rust/crates/ccusage-terminal/src/table.rs:151-174]()

### Responsive Layout and Compaction
`ccusage-terminal` implements a responsive design that adapts to the user's terminal size.

1.  **Terminal Detection:** The system detects width via the `COLUMNS` environment variable or the `terminal_size` crate [rust/crates/ccusage-terminal/src/terminal.rs:5-11](). The `DEFAULT_TERMINAL_WIDTH` is set to 120 [rust/crates/ccusage-terminal/src/terminal.rs:3-3]().
2.  **Width Fitting:** The `fit_widths_to_terminal` function scales columns proportionally when the total required width exceeds available space [rust/crates/ccusage-terminal/src/table.rs:176-210]().
3.  **Date Compaction:** When space is constrained, the table can "compact" dates (e.g., splitting a full ISO date into two lines: Year and Month-Day) to save horizontal space via `compact_date_row` [rust/crates/ccusage-terminal/src/table.rs:137-149]().

**Sources:** [rust/crates/ccusage-terminal/src/terminal.rs:3-11](), [rust/crates/ccusage-terminal/src/table.rs:137-210]()

### ANSI Color and Style
The `TerminalStyle` struct manages whether color should be rendered based on flags (`color`, `no_color`) and environment variables (`NO_COLOR`, `FORCE_COLOR`) [rust/crates/ccusage-terminal/src/style.rs:15-20](). It supports a standard set of colors (Blue, Green, Grey, Red, Yellow) mapped to ANSI escape codes [rust/crates/ccusage-terminal/src/style.rs:7-13]().

**Sources:** [rust/crates/ccusage-terminal/src/style.rs:7-36]()

### Unicode and ANSI Width Calculation
Standard string length methods fail in terminals due to ANSI escape sequences (0-width) and Unicode characters (multi-column width, e.g., CJK characters).
- `visible_width`: Calculates the actual columns occupied by a string by skipping ANSI escape sequences [rust/crates/ccusage-terminal/src/width.rs:19-35]().
- `char_display_width`: Uses the `unicode-width` crate to determine if a character is double-width (like '表') or zero-width (combining marks) [rust/crates/ccusage-terminal/src/width.rs:41-43]().
- `visible_width_max_line`: Finds the widest line in a potentially multiline string [rust/crates/ccusage-terminal/src/width.rs:45-47]().
- `truncate_to_width`: Shortens a string to a specific display width, ensuring ANSI reset codes are appended to prevent style leakage [rust/crates/ccusage-terminal/src/width.rs:66-105]().

**Sources:** [rust/crates/ccusage-terminal/src/width.rs:19-105]()

---

## Data Flow: From Data to Terminal

The following diagram illustrates how raw summary data is transformed into a formatted terminal table.

### Table Rendering Pipeline
```mermaid
graph TD
    subgraph "Data Input"
        A["Summarized Rows (Vec<String>)"]
    end

    subgraph "ccusage-terminal Entity Space"
        B["SimpleTable::new()"]
        C["SimpleTable::push()"]
        D["SimpleTable::column_widths()"]
        E["fit_widths_to_terminal()"]
        F["SimpleTable::render_lines()"]
    end

    subgraph "Logic & Formatting"
        G["visible_width_max_line()"]
        H["expand_multiline_row()"]
        I["style::color()"]
        TR["truncate_to_width()"]
    end

    A --> B
    A --> C
    B --> D
    C --> D
    D --> G
    D --> E
    E --> F
    F --> H
    F --> I
    H --> TR
    F --> J["Stdout / Terminal"]
```
**Sources:** [rust/crates/ccusage-terminal/src/table.rs:24-149](), [rust/crates/ccusage-terminal/src/width.rs:45-105](), [rust/crates/ccusage-terminal/src/style.rs:22-36]()

---

## Box Title Rendering
For major report sections, the crate provides `print_box_title`. This creates a centered, bordered box around a title string [rust/crates/ccusage-terminal/src/title.rs:6-14]().

**Implementation Details:**
- It automatically calculates the necessary width based on the longest line in the title, with a minimum content width of 40 [rust/crates/ccusage-terminal/src/title.rs:18-24]().
- It uses Unicode box-drawing characters (`╭`, `─`, `╮`, `│`, `╰`, `╯`) [rust/crates/ccusage-terminal/src/title.rs:27-41]().
- It respects the `log_level`; if set to 0 (quiet), the title is suppressed [rust/crates/ccusage-terminal/src/title.rs:8-10]().

### Title Layout Logic
```mermaid
graph LR
    subgraph "Input Space"
        Title["'Report Title'"]
        Style["TerminalStyle"]
    end

    subgraph "ccusage-terminal Logic"
        Calc["box_title_lines()"]
        Width["visible_width()"]
        Repeat["'─'.repeat(content_width)"]
    end

    Title --> Calc
    Style --> Calc
    Calc --> Width
    Width --> Repeat
    Repeat --> Out["Formatted Box String"]
```
**Sources:** [rust/crates/ccusage-terminal/src/title.rs:16-44](), [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__title__tests__snapshots_multiline_box_title_layout.snap:7-12]()

---

## Progress Feedback
The `ccusage-core` crate utilizes `ccusage-terminal` primitives to render a live loading spinner and status line [rust/crates/ccusage-core/src/progress.rs:9-12]().

- **Spinner Line:** Uses `truncate_to_width` to ensure the loading status never wraps and causes terminal flicker [rust/crates/ccusage-core/src/progress.rs:87-92]().
- **TTY Detection:** Progress is only shown if the output is a TTY and not in JSON mode [rust/crates/ccusage-core/src/progress.rs:35-37]().

**Sources:** [rust/crates/ccusage-core/src/progress.rs:9-92]()

---

## Technical Specifications

### Column Width Heuristics
The table calculates initial widths based on content, but applies specific minimums and padding based on the column index and alignment [rust/crates/ccusage-terminal/src/table.rs:115-135]():

| Column Type | Minimum Width | Padding |
| :--- | :--- | :--- |
| First Column (Date/ID) | 10 (or 12 if compact) | +2 |
| Second Column (Models) | 15 | +2 |
| Right-Aligned (Costs/Tokens) | 11 | +3 |
| Default | 10 | +2 |

**Sources:** [rust/crates/ccusage-terminal/src/table.rs:115-135]()

### Truncation and ANSI Boundaries
When a table must be truncated to fit the terminal, the system ensures that ANSI escape codes are not broken mid-sequence, which would corrupt terminal state. The system handles truncation safely by ensuring closing ANSI reset codes (`\x1b[0m`) are preserved even when the visible text is cut off [rust/crates/ccusage-terminal/src/width.rs:100-102]().

**Sources:** [rust/crates/ccusage-terminal/src/width.rs:7-17](), [rust/crates/ccusage-terminal/src/width.rs:66-105](), [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__width__tests__snapshots_ansi_truncation_boundary.snap:5-5]()

---

# Page: Agent Adapters

# Agent Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/crates/ccusage-adapter-all/Cargo.toml](rust/crates/ccusage-adapter-all/Cargo.toml)
- [rust/crates/ccusage-adapter-all/src/lib.rs](rust/crates/ccusage-adapter-all/src/lib.rs)

</details>



The `ccusage` core engine utilizes a modular adapter architecture to support a wide variety of AI coding agents. Each adapter is responsible for discovering local data directories, parsing agent-specific log formats (JSONL, SQLite, Protobuf, etc.), and normalizing the raw data into a standard internal format for aggregation and cost calculation.

## Architecture Overview

Adapters are implemented as independent crates within the `rust/crates/` workspace, such as `ccusage-adapter-claude` or `ccusage-adapter-opencode` [rust/crates/ccusage-adapter-all/Cargo.toml:8-24](). Most adapters follow a standard module layout to ensure consistency and maintainability:

| Module | Responsibility |
| :--- | :--- |
| `mod.rs` | Public entry point and execution logic for the specific agent command. |
| `paths.rs` | Logic for detecting data directories via environment variables or default OS paths. |
| `parser.rs` | Deserialization logic for the agent's specific log format (e.g., JSONL lines or SQLite rows). |
| `loader.rs` | High-level orchestration of path discovery and parsing, often including parallel file reading. |
| `report.rs` | Logic for formatting the specific agent's usage data into tables or JSON objects. |

### Shared Infrastructure
The system provides shared utilities for parallel file processing and data filtering. The `filter_loaded_entries_by_date` utility is used across adapters to ensure that only relevant logs are processed based on user-provided time ranges [rust/crates/ccusage-adapter-all/src/lib.rs:8-8]().

Adapters leverage the `ccusage-core` crate for common types like `Result`, `AgentCommandArgs`, and `AgentReportKind` [rust/crates/ccusage-adapter-all/src/lib.rs:9-9](), [rust/crates/ccusage-adapter-all/src/lib.rs:30-34]().

### Data Flow Diagram
This diagram illustrates how raw agent logs are transformed into a unified internal representation through the adapter layers.

**Adapter Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs 'ccusage daily'"]
    end

    subgraph "Code Entity Space"
        A[/"Raw Logs (JSONL/SQLite/Proto)"/]
        B["paths.rs (Discovery)"]
        C["parser.rs (Deserialization)"]
        D["loader.rs (Orchestration)"]
        E["LoadedEntry (Internal Struct)"]
        F["summarize_by_key (Aggregation)"]
        G["UsageSummary (Normalized)"]

        B -->|Paths| D
        A -->|Bytes| C
        C -->|Structs| D
        D -->|Vec| E
        E --> F
        F --> G
    end

    User --> B
```
Sources: [rust/crates/ccusage-adapter-all/src/lib.rs:36-68](), [rust/crates/ccusage-adapter-all/src/lib.rs:8-9]()

## All-Sources Aggregator

The `ccusage-adapter-all` crate acts as a meta-adapter that aggregates data from every supported agent simultaneously. It is triggered by the top-level `daily`, `weekly`, `monthly`, and `session` commands [rust/crates/ccusage-adapter-all/src/lib.rs:36-68]().

It re-exports all individual adapters under the `adapter` module for unified access [rust/crates/ccusage-adapter-all/src/lib.rs:11-28](). The aggregator supports multi-section reports, allowing users to view daily, weekly, and monthly stats in a single command execution [rust/crates/ccusage-adapter-all/src/lib.rs:40-61]().

**Multi-Agent Loading Logic**
```mermaid
graph LR
    subgraph "ccusage-adapter-all"
        R["run"]
        LS["loader::load_sections"]
        LR["loader::load_rows"]
    end

    subgraph "Specific Adapters"
        CL["adapter::claude"]
        CX["adapter::codex"]
        OC["adapter::opencode"]
        AG["adapter::antigravity"]
        CP["adapter::copilot"]
    end

    R --> LS
    R --> LR
    LS --> CL
    LS --> CX
    LS --> OC
    LR --> AG
    LR --> CP
```
Sources: [rust/crates/ccusage-adapter-all/src/lib.rs:11-28](), [rust/crates/ccusage-adapter-all/src/lib.rs:36-68](), [rust/crates/ccusage-adapter-all/src/lib.rs:70-86]()

## Supported Agents

The following sections provide high-level summaries of adapter groups. Detailed technical specifications are available on their respective child pages.

### Claude Code Adapter
The Claude Code adapter handles logs from Anthropic's CLI. It supports project-based grouping by scanning default directories like `~/.claude/projects/` and `~/.config/claude/projects/`. It handles complex JSONL parsing and deduplication logic.
For details, see [Claude Code Adapter](#4.1).

### Codex Adapter
The Codex adapter processes OpenAI Codex logs. It includes specialized cost calculation logic and handles `CodexGroup` data structures [rust/crates/ccusage-adapter-all/src/lib.rs:5-5](). It also supports fallback model detection for auto-reviews using the `codex-auto-review-fallbacks.json` data file.
For details, see [Codex Adapter](#4.2).

### Other Agent Adapters
`ccusage` supports a wide array of other agents, ranging from those using standard JSONL formats to those using SQLite databases or Protobuf:
* **SQLite-based:** OpenCode, Kilo, and Hermes. These adapters open connections to local `.db` files and query message tables.
* **JSONL/OTEL-based:** Copilot, Amp, Gemini, and Goose.
* **Specialized:** Antigravity (Protobuf wire format) [rust/crates/ccusage-adapter-all/src/lib.rs:13-13](), Droid, Kimi, Pi, Qwen, Codebuff [rust/crates/ccusage-adapter-all/src/lib.rs:10-10](), and OpenClaw.

For details, see [Other Agent Adapters](#4.3).

Sources: [rust/crates/ccusage-adapter-all/Cargo.toml:8-24](), [rust/crates/ccusage-adapter-all/src/lib.rs:11-28](), [rust/crates/ccusage-adapter-all/src/lib.rs:40-61]()

---

# Page: Claude Code Adapter

# Claude Code Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/claude/index.md](docs/guide/claude/index.md)
- [rust/crates/ccusage/src/adapter/mod.rs](rust/crates/ccusage/src/adapter/mod.rs)
- [rust/crates/ccusage/src/main.rs](rust/crates/ccusage/src/main.rs)

</details>



The Claude Code adapter provides deep integration with Anthropic's Claude Code CLI. It is responsible for discovering local data directories, parsing the JSONL usage logs, deduplicating entries across multiple sidechains, and mapping filesystem structures to project and session entities.

## Data Discovery and Paths

Claude Code stores its usage data in a hierarchical directory structure under `projects/`. The adapter scans several default locations and respects environment variable overrides.

### Directory Resolution
The adapter attempts to find valid Claude config directories in the following order:
1. **Environment Variable**: `CLAUDE_CONFIG_DIR` (comma-separated list) [docs/guide/claude/index.md:31-31](), [docs/guide/claude/index.md:59-59]().
2. **XDG Default**: `~/.config/claude/projects/` [docs/guide/claude/index.md:29-29](), [docs/guide/claude/index.md:82-82]().
3. **Legacy/Home**: `~/.claude/projects/` [docs/guide/claude/index.md:29-29](), [docs/guide/claude/index.md:83-83]().

A directory is considered valid if it contains a `projects/` subdirectory [docs/guide/claude/index.md:25-31]().

### Project and Session Mapping
Claude Code organizes data by project name and session ID. The adapter extracts these from the file path:
* **Project**: The directory immediately following `projects/` [docs/guide/claude/index.md:25-29]().
* **Session ID**: Extracted from the filename (stripping the `.jsonl` extension) [docs/guide/claude/index.md:17-19]().

### Path to Entity Mapping
The following diagram illustrates how filesystem entities are translated into `ccusage` internal domain objects.

**Diagram: Filesystem to Domain Mapping**
```mermaid
graph TD
    subgraph "Filesystem (Natural Language Space)"
        DIR["~/.config/claude/projects/"]
        PROJ_DIR["ccusage/"]
        SESS_FILE["session_abc123.jsonl"]
    end

    subgraph "Code Entity Space (rust/crates/ccusage/src/main.rs)"
        load_entries["load_entries()"]
        format_project_name["format_project_name()"]
        TokenUsageRaw["TokenUsageRaw struct"]
    end

    DIR --> PROJ_DIR
    PROJ_DIR --> SESS_FILE
    
    PROJ_DIR -- "processed by" --> format_project_name
    SESS_FILE -- "loaded by" --> load_entries
    
    format_project_name -- "identifies project" --> TokenUsageRaw
    load_entries -- "populates" --> TokenUsageRaw
```
Sources: [rust/crates/ccusage/src/main.rs:7-7](), [rust/crates/ccusage/src/main.rs:145-157](), [docs/guide/claude/index.md:25-31]()

## Data Loading and Parsing

The adapter uses a parallelized loader to handle large volumes of JSONL files efficiently.

### Parallel Execution
Files are processed in chunks. The engine uses `chunk_file_indexes_by_size` to balance the workload across worker threads based on file size [rust/crates/ccusage/src/main.rs:15-15](), [rust/crates/ccusage/src/main.rs:171-204]().

### Sidechain Deduplication
Claude Code often records the same message in multiple files (e.g., a main session and a subagent sidechain). The adapter implements a deduplication strategy to ensure that replayed sidechain copies or advisor iterations do not result in over-billing reports.

### Advisor Support
Claude Code advisor usage (e.g. from sub-iterations) is captured. The adapter processes these records to ensure that sub-iterations are counted under their respective models [docs/guide/claude/index.md:3-3]().

### Implementation Flow
The following diagram describes the data flow from raw bytes to the core engine's reporting structures.

**Diagram: Claude Loader Data Flow**
```mermaid
flowchart LR
    Files["[.jsonl files]"] --> Scanner["load_entries()"]
    Scanner --> Parallel["chunk_file_indexes_by_size()"]
    
    subgraph "Processing Logic (rust/crates/ccusage/src/main.rs)"
        Summarize["summarize_by_key()"]
        Pricing["tiered_cost()"]
    end
    
    Parallel --> Summarize
    Summarize --> Pricing
    Pricing --> Result["UsageSummary / Blocks"]
```
Sources: [rust/crates/ccusage/src/main.rs:7-16](), [rust/crates/ccusage/src/main.rs:138-142](), [rust/crates/ccusage/src/main.rs:171-188]()

## Daily Summary Optimization
The adapter includes specialized logic for loading daily summaries. `load_daily_summaries` provides a faster path for date-based aggregation without requiring the full session-level detail [rust/crates/ccusage/src/main.rs:7-7]().

## Blocks Integration

The Claude Code adapter is the primary consumer of the "Blocks" billing logic. Since Claude Code operates on a 5-hour reset cycle for certain tiers, the adapter provides the necessary session and timestamp data to the `blocks` module [rust/crates/ccusage/src/main.rs:10-13](), [docs/guide/claude/index.md:52-52]().

### Key Technical Details

| Feature | Claude Code Implementation |
| :--- | :--- |
| **Session ID** | Extracted from `.jsonl` filenames [docs/guide/claude/index.md:17-19](). |
| **Data Retention** | Defaults to 30 days; configurable via `cleanupPeriodDays` [docs/guide/claude/index.md:33-37](). |
| **Billing Blocks** | 5-hour window analysis via `identify_session_blocks` [rust/crates/ccusage/src/main.rs:10-13](). |
| **Burn Rate** | Real-time calculation via `calculate_burn_rate` [rust/crates/ccusage/src/main.rs:11-11](). |

Sources: [rust/crates/ccusage/src/main.rs:7-13](), [docs/guide/claude/index.md:25-37](), [docs/guide/claude/index.md:52-52]()

---

# Page: Codex Adapter

# Codex Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/codex/index.md](docs/guide/codex/index.md)
- [rust/adapters/codex/src/loader.rs](rust/adapters/codex/src/loader.rs)
- [rust/adapters/codex/src/parser.rs](rust/adapters/codex/src/parser.rs)
- [rust/adapters/codex/src/types.rs](rust/adapters/codex/src/types.rs)

</details>



The Codex adapter provides support for parsing and aggregating token usage data from OpenAI Codex CLI session logs. It handles local data directory discovery, JSONL parsing with parallel execution, and complex model resolution including fallbacks for legacy logs.

## Overview and Data Flow

The Codex adapter is organized into a standard module layout within `rust/adapters/codex/src/` [rust/adapters/codex/src/mod.rs:1-13](). It is integrated into the global CLI execution flow via the `run` function [rust/adapters/codex/src/mod.rs:38-52]().

### System Architecture Diagram

This diagram bridges the Natural Language Space (User Environment) to the Code Entity Space (Rust Modules).

```mermaid
graph TD
    subgraph "Natural Language Space (User Env)"
        ENV["CODEX_HOME Environment Variable"]
        LOGS["JSONL Session Logs (~/.codex/sessions/*.jsonl)"]
        CONFIG["config.toml (Service Tier)"]
    end

    subgraph "Code Entity Space (ccusage Core)"
        PATHS["paths.rs: codex_usage_sources()"]
        LOADER["loader.rs: load_codex_events()"]
        PARSER["parser.rs: visit_codex_session_file()"]
        AGG["aggregate.rs: load_groups()"]
        REPORT["report.rs: report_from_groups()"]
    end

    ENV --> PATHS
    LOGS --> PARSER
    CONFIG --> SPEED["speed.rs: resolve_codex_speed()"]
    
    PATHS --> LOADER
    LOADER --> PARSER
    PARSER --> AGG
    AGG --> REPORT
    SPEED --> REPORT
```
Sources: [rust/adapters/codex/src/mod.rs:1-13](), [rust/adapters/codex/src/paths.rs:104-116](), [docs/guide/codex/index.md:26-30](), [rust/adapters/codex/src/aggregate.rs:40-43]()

## Data Discovery (CODEX_HOME)

The adapter identifies data sources by checking the `CODEX_HOME` environment variable, falling back to `~/.codex` [rust/adapters/codex/src/paths.rs:104-116](). 

For each home directory, the adapter independently scans:
1. `sessions/` directory for active logs [rust/adapters/codex/src/paths.rs:27-35]().
2. `archived_sessions/` directory for historical logs [rust/adapters/codex/src/paths.rs:36-44]().

If neither exists, it reads the directory directly to support saved `codex exec --json` output [docs/guide/codex/index.md:26]().

### Deduplication Logic
To prevent double-counting, if the same relative JSONL path exists in both `sessions/` and `archived_sessions/`, the active `sessions/` copy is prioritized during file collection [rust/adapters/codex/src/paths.rs:81-97](), [docs/guide/codex/index.md:26]().

Sources: [rust/adapters/codex/src/paths.rs:8-53](), [docs/guide/codex/index.md:26-30]()

## Parsing and Parallel Loading

The adapter uses a high-performance JSONL parser that avoids full deserialization where possible by using `memchr` finders for key fields like `type: "event_msg"` [rust/adapters/codex/src/parser.rs:22-36]().

### Parsing Strategy Diagram

```mermaid
graph TD
    FILE["fs::File"] --> BUF["BufReader (128KB)"]
    BUF --> KIND{"codex_line_usage_kind()"}
    
    KIND -- "Session Log" --> SESS["CodexSessionLogEntry"]
    KIND -- "Headless Log" --> HEAD["CodexLogEntry"]
    
    SESS --> EVENT{"entry_type == 'event_msg'?"}
    EVENT -- "Yes" --> PAYLOAD{"payload.type == 'token_count'?"}
    PAYLOAD -- "Yes" --> USAGE["Extract input/output/cached tokens"]
    
    SESS --> CONTEXT{"entry_type == 'turn_context'?"}
    CONTEXT -- "Yes" --> MODEL["Update current_model"]
```
Sources: [rust/adapters/codex/src/parser.rs:156-202](), [rust/adapters/codex/src/parser.rs:22-36]()

### Implementation Details
- **Parallelism**: Files are processed in parallel using `thread::scope` and `chunk_file_indexes_by_size` in both `loader.rs` and `aggregate.rs` [rust/adapters/codex/src/loader.rs:82-128](), [rust/adapters/codex/src/aggregate.rs:116-165]().
- **Token Deltas**: Codex reports cumulative totals. The parser subtracts `previous_totals` from current events to recover per-turn usage [docs/guide/codex/index.md:48]().
- **Deduplication**: Events are deduped based on a hash of attributes including timestamp, model, and token counts to handle overlapping logs across sessions [rust/adapters/codex/src/loader.rs:149-172]().
- **Fork Detection**: The adapter tracks replayed parent history forked into child sessions using `CodexReplayPlan` and `CodexReplayState` to avoid double-counting replayed prefixes [rust/adapters/codex/src/parser.rs:68-82](), [rust/adapters/codex/src/loader.rs:19]().

Sources: [rust/adapters/codex/src/loader.rs:82-128](), [rust/adapters/codex/src/parser.rs:68-82](), [docs/guide/codex/index.md:48]()

## Model Resolution and Fallbacks

Codex logs sometimes lack explicit model metadata, especially in older builds.

### Auto-Review Fallbacks
For events labeled as `codex-auto-review` [rust/adapters/codex/src/parser.rs:41](), the adapter uses an embedded data file `codex-auto-review-fallbacks.json` [rust/adapters/codex/src/parser.rs:42](). This file maps the log date to the newest known Codex/OpenAI model available on that date [docs/guide/codex/index.md:63](). This mapping is performed by `CODEX_AUTO_REVIEW_FALLBACK_MODELS` [rust/adapters/codex/src/parser.rs:44-48]().

### Legacy Fallback
Logs from early September 2025 that lack `turn_context` metadata fall back to `gpt-5` for pricing purposes [docs/guide/codex/index.md:52](). These entries are marked with `isFallback: true` in the JSON output [rust/adapters/codex/src/report.rs:94]().

Sources: [rust/adapters/codex/src/parser.rs:41-48](), [docs/guide/codex/index.md:49-53](), [rust/adapters/codex/src/report.rs:94]()

## Aggregation and Pricing

Usage is aggregated by `AgentReportKind` (Daily, Weekly, Monthly, Session) [rust/adapters/codex/src/aggregate.rs:40-43]().

### Speed Pricing Logic
Codex supports three speed modes via the `--speed` flag [docs/guide/codex/index.md:40]():
- `auto` (Default): Uses recorded `thread_settings_applied` events in session rollouts. If unclassified, it reads `config.toml` from the `CODEX_HOME` root [docs/guide/codex/index.md:67-69]().
- `fast`: Forces a multiplier (standard LiteLLM multiplier or 2x fallback for models like GPT-5.6 Sol) [docs/guide/codex/index.md:71]().
- `standard`: Forces base pricing.

The resolution logic is handled in `resolve_codex_speed` [rust/adapters/codex/src/speed.rs:19]().

### Cost Calculation Formula
Costs are calculated per million tokens using `calculate_codex_model_cost` [rust/adapters/codex/src/report.rs:128-178]().
- **Non-cached input**: Standard input price.
- **Cached input**: Cache-read price (falls back to input price if missing) [rust/adapters/codex/src/report.rs:146-150]().
- **Output**: Output price (includes reasoning tokens) [docs/guide/codex/index.md:53]().
- **Long Context**: Requests exceeding 272K tokens (OpenAI threshold) are billed at `long_context` rates if available [rust/adapters/codex/src/report.rs:151-161]().

| Field | Meaning |
| :--- | :--- |
| `inputTokens` | Non-cached prompt tokens |
| `cacheReadTokens` | Tokens served from cache |
| `outputTokens` | Total completion tokens (including reasoning) |
| `reasoningOutputTokens` | Informational breakdown of reasoning effort |

Sources: [rust/adapters/codex/src/speed.rs:19](), [docs/guide/codex/index.md:47-54](), [rust/adapters/codex/src/report.rs:128-178]()

---

# Page: Other Agent Adapters

# Other Agent Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/guide/all-reports.md](docs/guide/all-reports.md)
- [docs/guide/amp/index.md](docs/guide/amp/index.md)
- [docs/guide/antigravity/index.md](docs/guide/antigravity/index.md)
- [docs/guide/copilot/index.md](docs/guide/copilot/index.md)
- [docs/guide/kimi/index.md](docs/guide/kimi/index.md)
- [docs/guide/openclaw/index.md](docs/guide/openclaw/index.md)
- [docs/guide/opencode/index.md](docs/guide/opencode/index.md)
- [docs/guide/pi/index.md](docs/guide/pi/index.md)
- [docs/guide/session-reports.md](docs/guide/session-reports.md)
- [docs/guide/source-support-qa.md](docs/guide/source-support-qa.md)
- [nix/cargo-artifacts.nix](nix/cargo-artifacts.nix)
- [rust/adapters/antigravity/Cargo.toml](rust/adapters/antigravity/Cargo.toml)
- [rust/adapters/antigravity/src/lib.rs](rust/adapters/antigravity/src/lib.rs)
- [rust/adapters/antigravity/src/loader.rs](rust/adapters/antigravity/src/loader.rs)
- [rust/adapters/antigravity/src/parser.rs](rust/adapters/antigravity/src/parser.rs)
- [rust/adapters/antigravity/src/paths.rs](rust/adapters/antigravity/src/paths.rs)
- [rust/adapters/antigravity/src/proto.rs](rust/adapters/antigravity/src/proto.rs)
- [rust/adapters/antigravity/src/report.rs](rust/adapters/antigravity/src/report.rs)

</details>



This page documents the specialized adapters for secondary AI agents supported by `ccusage`. While agents like Claude Code and Codex have extensive dedicated infrastructure, the adapters listed here follow a standardized implementation pattern using the `ccusage` core traits and shared JSONL/OTEL parsing utilities.

## Overview of Adapter Architecture

Most adapters in this category are located in `rust/adapters/` and implement a common set of modules:
- `mod.rs` / `lib.rs`: The entry point for the aggregator.
- `parser.rs`: Logic for mapping agent-specific JSON schemas or database rows to the internal `UsageEntry` and `LoadedEntry` types.
- `paths.rs`: Logic for discovering data directories via environment variables or default OS paths.
- `loader.rs`: Logic for reading files from disk and orchestrating the parser.

### Data Flow: From Agent Log to LoadedEntry

The following diagram illustrates how raw logs are transformed into standardized usage records across various "Other" adapters.

**Standardized Adapter Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Filesystem)"
        A1["JSONL Logs (Qwen, Kimi, Pi)"]
        A2["OTEL JSON (Copilot)"]
        A3["Settings JSON (Droid)"]
        A4["SQLite DB (Hermes, Antigravity)"]
    end

    subgraph "Code Entity Space (Rust Core/Adapters)"
        B["LinePrefilter (ccusage-core/src/fast.rs)"]
        C["jsonl::records (ccusage-adapter-common/src/jsonl.rs)"]
        D["parser::parse_line (adapter-specific)"]
        E["LoadedEntry (ccusage-core/src/lib.rs)"]
    end

    A1 --> B
    A2 --> B
    B -- "SIMD Match" --> C
    C -- "Deserialize" --> D
    D -- "Standardize" --> E
    A3 --> D
    A4 --> D
```
Sources: [rust/crates/ccusage-core/src/fast.rs:24-71](), [rust/adapters/qwen/src/parser.rs:107-115]()

---

## Supported Agents and Data Formats

### 1. Copilot (JSONL/OTEL)
The Copilot adapter parses OpenTelemetry (OTEL) traces emitted by the GitHub Copilot CLI. It handles complex deduplication across different record types (Spans vs. Logs).

- **Implementation**: Uses a priority-based selection mechanism. If a `ChatSpan` and an `InferenceLog` refer to the same `response_id`, the adapter selects the higher-fidelity record [rust/adapters/copilot/src/parser.rs:66-72]().
- **Key Fields**: Parses `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, and `gen_ai.usage.reasoning.output_tokens` [rust/adapters/copilot/src/parser.rs:173-189]().
- **Deduplication**: Uses `trace_id` and `span_id` as the primary keys for `dedup_key` [rust/adapters/copilot/src/parser.rs:63-63]().

Sources: [rust/adapters/copilot/src/parser.rs:66-94](), [rust/adapters/copilot/src/loader.rs:34-45](), [docs/guide/copilot/index.md:27-36]()

### 2. Antigravity (SQLite/Protobuf)
Antigravity stores data in per-conversation SQLite databases. Because it uses an unpublished Protobuf schema, `ccusage` decodes blobs by field numbers recovered from the binary descriptors.

- **Protobuf Decoding**: Fields like `input_tokens` (1), `output_tokens` (2), and `cache_read_tokens` (4) are extracted from `ModelUsageStats` blobs [rust/adapters/antigravity/src/proto.rs:10-30]().
- **SQLite Tables**: It reads from `steps` (per invocation) and `gen_metadata` (human-readable model names) [docs/guide/antigravity/index.md:61-62]().
- **Cost Limitations**: Antigravity leaves cost fields unset on consumer accounts. `ccusage` must estimate costs from token counts using LiteLLM pricing [docs/guide/antigravity/index.md:63-69]().

Sources: [rust/adapters/antigravity/src/proto.rs:5-40](), [docs/guide/antigravity/index.md:46-62](), [docs/guide/antigravity/index.md:83-94]()

### 3. Qwen & Kimi
- **Qwen**: Specifically looks for the `usageMetadata` key via `LinePrefilter`. It maps `thoughts_token_count` to reasoning tokens and `cached_content_token_count` to cache reads [rust/adapters/qwen/src/parser.rs:44-55]().
- **Kimi**: Reads from `wire.jsonl` files. It correlates usage with a `config.json` file to determine the active model name [rust/adapters/kimi/src/parser.rs:122-143](). It uses a `LinePrefilter` targeting either `"token_usage"` or `"usage.record"` [rust/adapters/kimi/src/parser.rs:126-126]().

Sources: [rust/adapters/qwen/src/parser.rs:107-115](), [rust/adapters/kimi/src/parser.rs:121-130](), [docs/guide/kimi/index.md:46-54]()

### 4. OpenCode & OpenClaw
- **OpenCode**: Reads message and session JSON files. It parses `tokens` blocks containing `input`, `output`, and `cache` (read/write) counts [docs/guide/opencode/index.md:33-49]().
- **OpenClaw**: Tracks stateful model changes. It parses `model_change` or `model-snapshot` records to determine which model subsequent `usage` records should be billed against [rust/adapters/openclaw/src/parser.rs:180-198]().

Sources: [rust/adapters/openclaw/src/parser.rs:14-43](), [docs/guide/opencode/index.md:33-49](), [docs/guide/openclaw/index.md:58-64]()

### 5. Amp & Pi
- **Amp**: Handles thread files containing a `usage_ledger`. It correlates `tokens` with `to_message_id` to resolve cache usage [rust/adapters/amp/src/parser.rs:86-101]().
- **Pi**: Parses session files using `LinePrefilter` for `"usage"` and `"message"`. It extracts `cacheRead` and `cacheWrite` (creation) tokens from the `usage` block [rust/adapters/pi/src/parser.rs:195-205]().

Sources: [rust/adapters/amp/src/parser.rs:13-53](), [rust/adapters/pi/src/parser.rs:162-210](), [docs/guide/pi/index.md:25-47]()

### 6. Droid & Codebuff
- **Droid**: Reads `.settings.json` files. It performs a reverse latest-wins deduplication to pick the most recent snapshot per `session_id` [rust/adapters/droid/src/loader.rs:41-48]().
- **Codebuff**: Discovers chat files in parallel and dedups by message ID. It extracts usage from either a `metadata.usage` block or a fallback `runState` provider options block [rust/adapters/codebuff/src/loader.rs:106-162]().

Sources: [rust/adapters/droid/src/loader.rs:14-50](), [rust/adapters/codebuff/src/loader.rs:14-53]()

---

## Configuration and Environment Variables

Most adapters allow overriding the default data discovery paths via environment variables.

| Agent | Env Var / Path Logic | Format |
| :--- | :--- | :--- |
| **Antigravity** | `ANTIGRAVITY_DATA_DIR` | SQLite (Protobuf blobs) |
| **Codebuff** | `CODEBUFF_DATA_DIR` | JSON (Project/Chat structure) |
| **Copilot** | `COPILOT_OTEL_FILE_EXPORTER_PATH` | JSONL (OTEL Spans) |
| **Droid** | `DROID_SESSIONS_DIR` | JSON (`.settings.json`) |
| **Kimi** | `KIMI_DATA_DIR` | JSONL (`wire.jsonl`) |
| **OpenCode** | `OPENCODE_DATA_DIR` | JSON (Message/Session files) |
| **OpenClaw** | `OPENCLAW_DIR` | JSONL (Stateful events) |
| **Pi** | `PI_AGENT_DIR` | JSONL (Session logs) |

Sources: [docs/guide/antigravity/index.md:31-35](), [docs/guide/kimi/index.md:23-29](), [docs/guide/opencode/index.md:69-74](), [docs/guide/pi/index.md:77-83]()

---

## Implementation Details: Prefiltering

To maintain high performance when scanning thousands of JSONL lines, adapters use the `LinePrefilter` from `ccusage-core::fast`. This allows the engine to skip non-usage lines using SIMD-accelerated byte searching before attempting a heavy JSON parse.

**Prefilter Integration Example (Qwen)**
```rust
// Only lines containing "usageMetadata" are passed to the JSON parser
let prefilter = LinePrefilter::all(&[br#""usageMetadata""#]);
for record in jsonl::records::<QwenLine>(&content, Some(&prefilter)) {
    // ... parse record
}
```
Sources: [rust/adapters/qwen/src/parser.rs:107-109](), [rust/crates/ccusage-core/src/fast.rs:24-56]()

### Model Aliasing and Pricing
Many of these agents use internal or provider-specific model names. The adapters include normalization logic to map these to standard IDs found in the `PricingMap`.

**Model Normalization Logic**
```mermaid
graph LR
    A["Agent-Specific ID"] --> B{Parser Logic}
    B -- "normalize_droid_model_name" --> C["claude-sonnet-4"]
    B -- "read_model_from_config" --> D["kimi-for-coding"]
    B -- "Pi Store Context" --> E["[pi] model-name"]
    C & D & E --> F["PricingMap::calculate_cost"]
```
Sources: [rust/adapters/droid/src/loader.rs:107-120](), [rust/adapters/kimi/src/parser.rs:132-143](), [rust/adapters/pi/src/parser.rs:211-214]()

---

# Page: Node.js Launcher and npm Distribution

# Node.js Launcher and npm Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ccusage/package.json](apps/ccusage/package.json)
- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [packages/ccusage-darwin-arm64/package.json](packages/ccusage-darwin-arm64/package.json)
- [packages/ccusage-darwin-x64/package.json](packages/ccusage-darwin-x64/package.json)
- [packages/ccusage-linux-arm64/package.json](packages/ccusage-linux-arm64/package.json)
- [packages/ccusage-linux-x64/package.json](packages/ccusage-linux-x64/package.json)
- [packages/ccusage-win32-arm64/package.json](packages/ccusage-win32-arm64/package.json)
- [packages/ccusage-win32-x64/package.json](packages/ccusage-win32-x64/package.json)

</details>



The `ccusage` tool is implemented in Rust for performance and portability, but it is distributed primarily via npm to provide a seamless installation experience for developers using `npx` or `pnpm`. This distribution strategy involves a "launcher" package and six platform-specific "native" packages containing the compiled Rust binaries.

### Distribution Architecture

The system uses a parent-child package relationship. The main `ccusage` package acts as a thin wrapper that detects the user's operating system and architecture, then delegates execution to the appropriate native binary. The main package lists all platform-specific packages as `optionalDependencies` [apps/ccusage/package.json:32-39](), allowing package managers to install only the one matching the current system.

Title: Distribution Flow
```mermaid
graph TD
    subgraph "apps/ccusage [Main Package]"
        CLI["src/cli.js (Launcher)"]
    end

    subgraph "packages/* (Native Packages)"
        D_A64["@ccusage/ccusage-darwin-arm64"]
        D_X64["@ccusage/ccusage-darwin-x64"]
        L_A64["@ccusage/ccusage-linux-arm64"]
        L_X64["@ccusage/ccusage-linux-x64"]
        W_A64["@ccusage/ccusage-win32-arm64"]
        W_X64["@ccusage/ccusage-win32-x64"]
    end

    CLI -- "1. Detect Platform" --> Resolve["resolveNativeBinary()"]
    Resolve -- "2. Load Binary" --> D_A64
    Resolve -- "2. Load Binary" --> L_X64
    Resolve -- "..." --> W_X64
    CLI -- "3. Execute" --> Spawn["spawn(native_binary)"]
```

**Sources:**
- [apps/ccusage/src/cli.js:24-55]() (Platform detection logic)
- [apps/ccusage/src/cli.js:69-84]() (`resolveNativeBinary` implementation)
- [apps/ccusage/package.json:32-39]() (Optional dependencies list)

---

### Platform-Specific Packages

The Rust binary is compiled for six distinct targets. Each target is published as its own npm package with specific `os` and `cpu` fields in its `package.json` to ensure that package managers only download the binary relevant to the host machine [packages/ccusage-darwin-arm64/package.json:14-19]().

| Package Name | OS | Architecture | Binary Path |
|--------------|----|--------------|-------------|
| `@ccusage/ccusage-darwin-arm64` | `darwin` | `arm64` | `bin/ccusage` |
| `@ccusage/ccusage-darwin-x64` | `darwin` | `x64` | `bin/ccusage` |
| `@ccusage/ccusage-linux-arm64` | `linux` | `arm64` | `bin/ccusage` |
| `@ccusage/ccusage-linux-x64` | `linux` | `x64` | `bin/ccusage` |
| `@ccusage/ccusage-win32-arm64` | `win32` | `arm64` | `bin/ccusage.exe` |
| `@ccusage/ccusage-win32-x64` | `win32` | `x64` | `bin/ccusage.exe` |

Each native package includes a `prepack` script that runs `verify-native-package.nu` to ensure the binary exists and is correctly formatted before publication [packages/ccusage-linux-arm64/package.json:25-25](). Linux binaries are specifically noted as "static" in their descriptions to imply compatibility across different distributions [packages/ccusage-linux-x64/package.json:4-4]().

For details, see [Platform-Specific Packages](#5.1).

**Sources:**
- [packages/ccusage-darwin-arm64/package.json:14-19]() (Target constraints)
- [packages/ccusage-linux-x64/package.json:11-13]() (Linux binary file list)
- [packages/ccusage-win32-x64/package.json:12-12]() (Windows exe suffix)
- [packages/ccusage-linux-arm64/package.json:25-25]() (Prepack verification script)
- [packages/ccusage-linux-x64/package.json:4-4]() (Static binary description)

---

### Node Launcher (cli.js)

The `apps/ccusage/src/cli.js` file is the entry point for the npm distribution [apps/ccusage/package.json:17-19](). Its primary responsibility is to bridge the Node.js environment to the native Rust execution.

Title: Launcher Execution Logic
```mermaid
flowchart TD
    START["runCli(process.argv)"] --> RESOLVE["resolveCliRuntime()"]
    RESOLVE --> PKG_NAME["getNativePackageName()"]
    PKG_NAME --> FIND["require.resolve(native_path)"]
    
    FIND -- "Found" --> CHMOD["ensureNativeBinaryExecutable()"]
    FIND -- "Not Found" --> ERROR["Print Error: Reinstall ccusage"]
    
    CHMOD -- "Unix: chmod +x" --> SPAWN["createNativeSpawner()"]
    CHMOD -- "Windows: Skip" --> SPAWN
    
    SPAWN --> EXIT["process.exit(status)"]
```

Key behaviors of the launcher include:
- **Binary Resolution**: Uses `require.resolve` to find the path to the native binary within `node_modules` [apps/ccusage/src/cli.js:72-80]().
- **Permission Management**: Automatically applies `chmod +x` to the binary on Unix-like systems if it lacks executable bits [apps/ccusage/src/cli.js:120-140]().
- **Signal Forwarding**: Correctly handles process signals (like `SIGINT`) by killing the parent process with the same signal received by the child [apps/ccusage/src/cli.js:207-210]().

For details, see [Node Launcher (cli.js)](#5.2).

**Sources:**
- [apps/ccusage/src/cli.js:120-140]() (`ensureNativeBinaryExecutable` implementation)
- [apps/ccusage/src/cli.js:187-212]() (`runCli` main loop)
- [apps/ccusage/src/cli.test.ts:10-35]() (Resolution tests)
- [apps/ccusage/src/cli.test.ts:65-81]() (Chmod repair tests)

---

# Page: Platform-Specific Packages

# Platform-Specific Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/generate-e2e-fixture.nu](.github/scripts/generate-e2e-fixture.nu)
- [.github/scripts/pricing-lock.nu](.github/scripts/pricing-lock.nu)
- [.github/scripts/upsert-pr-comment.nu](.github/scripts/upsert-pr-comment.nu)
- [apps/ccusage/scripts/ensure-native-binary.nu](apps/ccusage/scripts/ensure-native-binary.nu)
- [apps/ccusage/scripts/native-binary.nu](apps/ccusage/scripts/native-binary.nu)
- [apps/ccusage/scripts/stage-native-package.nu](apps/ccusage/scripts/stage-native-package.nu)
- [apps/ccusage/scripts/verify-native-package.nu](apps/ccusage/scripts/verify-native-package.nu)
- [packages/ccusage-darwin-arm64/package.json](packages/ccusage-darwin-arm64/package.json)
- [packages/ccusage-darwin-x64/package.json](packages/ccusage-darwin-x64/package.json)
- [packages/ccusage-linux-arm64/package.json](packages/ccusage-linux-arm64/package.json)
- [packages/ccusage-linux-x64/package.json](packages/ccusage-linux-x64/package.json)
- [packages/ccusage-win32-arm64/package.json](packages/ccusage-win32-arm64/package.json)
- [packages/ccusage-win32-x64/package.json](packages/ccusage-win32-x64/package.json)

</details>



The `ccusage` project distributes its native Rust engine via six platform-specific npm packages under the `@ccusage` scope. These packages contain the pre-compiled binaries for various operating systems and CPU architectures, allowing the main `ccusage` launcher to remain a lightweight JavaScript wrapper that fetches the correct binary for the user's environment.

## Package Architecture

Each native package is a minimal distribution containing only the platform-specific binary and a `package.json` that defines its compatibility requirements.

### Supported Platforms and Architectures

| Package Name | Target OS | Target CPU | Binary Path |
| :--- | :--- | :--- | :--- |
| `@ccusage/ccusage-linux-x64` | Linux | x64 | `bin/ccusage` |
| `@ccusage/ccusage-linux-arm64` | Linux | arm64 | `bin/ccusage` |
| `@ccusage/ccusage-darwin-x64` | macOS | x64 | `bin/ccusage` |
| `@ccusage/ccusage-darwin-arm64` | macOS | arm64 | `bin/ccusage` |
| `@ccusage/ccusage-win32-x64` | Windows | x64 | `bin/ccusage.exe` |
| `@ccusage/ccusage-win32-arm64` | Windows | arm64 | `bin/ccusage.exe` |

Sources: [packages/ccusage-linux-x64/package.json:1-27](), [packages/ccusage-linux-arm64/package.json:1-27](), [packages/ccusage-darwin-x64/package.json:1-27](), [packages/ccusage-darwin-arm64/package.json:1-27](), [packages/ccusage-win32-x64/package.json:1-27](), [packages/ccusage-win32-arm64/package.json:1-27]()

### Package Metadata and Constraints

The `package.json` for each native package uses the `os` and `cpu` fields to inform package managers (like `pnpm`, `npm`, or `yarn`) which package is suitable for the current host.

For example, the `@ccusage/ccusage-linux-x64` package specifies:
- `os`: `["linux"]` [[packages/ccusage-linux-x64/package.json:14-16]()]
- `cpu`: `["x64"]` [[packages/ccusage-linux-x64/package.json:17-19]()]

The `files` array ensures only the necessary binary is included in the published artifact [[packages/ccusage-linux-x64/package.json:11-13]()]. All native packages are configured as `commonjs` [[packages/ccusage-linux-x64/package.json:20]()].

## Build and Linking Strategy

The binaries are built with specific linking strategies to maximize compatibility across different distributions of the same OS.

### Linux: Static Linking
Linux binaries must be fully static to ensure portability across distributions with different `glibc` versions. The verification logic in `ensure-native-binary.nu` uses the `linux_binary_is_static` function, which checks the output of `ldd` for the string "statically linked" or "not a dynamic executable" [[apps/ccusage/scripts/ensure-native-binary.nu:83-86]()].

### macOS: System Library Linking
macOS packages are allowed to link against system dynamic libraries located in `/usr/lib/` or `/System/Library/` [[apps/ccusage/scripts/ensure-native-binary.nu:6]()]. The `darwin_binary_links_only_system_dylibs` function uses `linked-dylibs` (which wraps `otool -L`) to verify that all linked libraries start with these approved prefixes [[apps/ccusage/scripts/ensure-native-binary.nu:87-93]()].

During the staging phase, the `rewrite_darwin_system_libraries` function uses `install_name_tool` to fix links that point to the Nix store (e.g., `libiconv`), redirecting them to standard `/usr/lib/` paths to ensure the binary works on non-Nix systems [[apps/ccusage/scripts/stage-native-package.nu:43-63]()].

### Windows: Native Executables
Windows binaries are distributed with the `.exe` extension [[packages/ccusage-win32-x64/package.json:12]()]. The build process produces `ccusage.exe` via `cargo build` [[apps/ccusage/scripts/ensure-native-binary.nu:27]()].

### Binary Distribution Flow

The following diagram illustrates how binaries move from the Rust build process into their respective npm packages.

**Binary Staging and Package Structure**
```mermaid
graph TD
    subgraph "Rust Build"
        CARGO["cargo build --release"]
    end

    subgraph "Nushell Staging Logic"
        STAGE_SCRIPT["stage-native-package.nu"]
        FINALIZE["finalize_target"]
        CHMOD["chmod 755"]
        REWRITE["rewrite_darwin_system_libraries"]
    end

    CARGO -->|"binary path"| STAGE_SCRIPT
    STAGE_SCRIPT --> FINALIZE
    FINALIZE -- "linux/darwin" --> CHMOD
    FINALIZE -- "darwin" --> REWRITE

    subgraph "NPM Package Structure"
        direction TB
        PKG_JSON["package.json (os/cpu)"]
        BIN_DIR["packages/ccusage-{os}-{arch}/bin"]
    end

    CHMOD --> BIN_DIR
    REWRITE --> BIN_DIR
    BIN_DIR -.-> P_LX64["@ccusage/ccusage-linux-x64"]
    PKG_JSON -.-> P_LX64
```
Sources: [apps/ccusage/scripts/stage-native-package.nu:14-32](), [apps/ccusage/scripts/stage-native-package.nu:33-42](), [apps/ccusage/scripts/ensure-native-binary.nu:27]()

## Verification and Quality Control

To prevent publishing broken or empty packages, every native package includes a `prepack` script that runs two critical checks.

### `verify-native-package.nu`
This script, located at `../../apps/ccusage/scripts/verify-native-package.nu`, is executed during the `prepack` phase of every native package [[packages/ccusage-linux-x64/package.json:25]()]. 

It performs the following checks:
1. **Configuration**: Validates that a binary path is defined in the `files` field of `package.json` via `configured_binary_path` [[apps/ccusage/scripts/verify-native-package.nu:13-19]()].
2. **Existence**: Checks if the resolved binary file exists on disk via `binary_issue` [[apps/ccusage/scripts/verify-native-package.nu:20-28]()].
3. **Executability**: On non-Windows platforms, it uses `executable_issue` (which calls `test -x`) to verify the binary has execution permissions [[apps/ccusage/scripts/verify-native-package.nu:29-37]()].

### `publint`
Each package runs `publint` during the `prepack` phase to ensure the `package.json` structure follows npm best practices [[packages/ccusage-linux-x64/package.json:25]()].

## Selection Mechanism

The `ccusage` ecosystem relies on the package manager to select the correct binary package via `optionalDependencies` defined in the main `ccusage` wrapper.

**Native Package Resolution Logic**
```mermaid
graph TD
    INSTALL["User: pnpm install ccusage"]
    
    subgraph "Package Manager (npm/pnpm/yarn)"
        MATCH{"Match Host OS/CPU"}
        OPT_DEPS["optionalDependencies in apps/ccusage"]
    end

    subgraph "Platform Packages"
        LINUX_X64["@ccusage/ccusage-linux-x64"]
        DARWIN_ARM["@ccusage/ccusage-darwin-arm64"]
        WIN_X64["@ccusage/ccusage-win32-x64"]
    end

    INSTALL --> OPT_DEPS
    OPT_DEPS --> MATCH
    MATCH -- "os: linux, cpu: x64" --> LINUX_X64
    MATCH -- "os: darwin, cpu: arm64" --> DARWIN_ARM
    MATCH -- "os: win32, cpu: x64" --> WIN_X64
```
Sources: [packages/ccusage-linux-x64/package.json:14-19](), [packages/ccusage-darwin-arm64/package.json:14-19](), [packages/ccusage-win32-x64/package.json:14-19]()

At runtime, the Node.js launcher uses these package names to resolve the absolute path to the binary. For more details on the runtime resolution, see [Section 5.2: Node Launcher (cli.js)](./5.2).

Sources:
- `packages/ccusage-linux-x64/package.json`
- `packages/ccusage-linux-arm64/package.json`
- `packages/ccusage-darwin-x64/package.json`
- `packages/ccusage-darwin-arm64/package.json`
- `packages/ccusage-win32-x64/package.json`
- `packages/ccusage-win32-arm64/package.json`
- `apps/ccusage/scripts/ensure-native-binary.nu`
- `apps/ccusage/scripts/stage-native-package.nu`
- `apps/ccusage/scripts/verify-native-package.nu`

---

# Page: Node Launcher (cli.js)

# Node Launcher (cli.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/ccusage/AGENTS.md](apps/ccusage/AGENTS.md)
- [apps/ccusage/eslint.config.js](apps/ccusage/eslint.config.js)
- [apps/ccusage/src/cli.js](apps/ccusage/src/cli.js)
- [apps/ccusage/src/cli.test.ts](apps/ccusage/src/cli.test.ts)

</details>



The `ccusage` npm package serves as a lightweight wrapper for the core Rust engine. The primary entry point is `apps/ccusage/src/cli.js`, a Node.js script responsible for detecting the user's platform and architecture, resolving the appropriate native binary from the `@ccusage/ccusage-{os}-{arch}` packages, and spawning the process with the provided arguments [apps/ccusage/src/cli.js:1-7]().

## Native Binary Resolution

The launcher uses a multi-step resolution process to find the correct binary for the current environment. This ensures that users who install via `npm` or `npx` receive a high-performance native experience without needing a local Rust toolchain.

### Package Name Construction
The `getNativePackageName` function maps the Node.js `process.platform` and `process.arch` to the corresponding scoped npm package name [apps/ccusage/src/cli.js:24-55]().

| Platform | Architecture | Package Name |
| :--- | :--- | :--- |
| `darwin` | `arm64` | `@ccusage/ccusage-darwin-arm64` |
| `darwin` | `x64` | `@ccusage/ccusage-darwin-x64` |
| `linux` | `arm64` | `@ccusage/ccusage-linux-arm64` |
| `linux` | `x64` | `@ccusage/ccusage-linux-x64` |
| `win32` | `arm64` | `@ccusage/ccusage-win32-arm64` |
| `win32` | `x64` | `@ccusage/ccusage-win32-x64` |

### Path Resolution
The `resolveNativeBinary` function uses `require.resolve` to find the absolute path to the binary within the `node_modules` of the resolved native package [apps/ccusage/src/cli.js:69-84](). On Windows, it appends the `.exe` suffix via `getNativeBinarySubpath` [apps/ccusage/src/cli.js:61-63]().

### Runtime Resolution Flow
The following diagram illustrates how `resolveCliRuntime` coordinates the discovery of the executable [apps/ccusage/src/cli.js:90-106]().

**Launcher Resolution Logic**
```mermaid
graph TD
    A["runCli(process.argv)"] --> B["resolveCliRuntime()"]
    B --> C["resolveNativeBinary()"]
    C --> D["getNativePackageName()"]
    D -- "Valid Platform/Arch" --> E["getNativeBinarySubpath()"]
    E --> F["require.resolve(package/subpath)"]
    F -- "Success" --> G["Return Absolute Path"]
    F -- "Failure/Missing" --> H["Return undefined"]
    B -- "nativeBinaryPath is null" --> I["Error: Reinstall ccusage"]
    B -- "nativeBinaryPath exists" --> J["Proceed to Execution"]
```
Sources: [apps/ccusage/src/cli.js:24-106]()

## Execution and Fallbacks

Once a binary path is resolved, the launcher performs final environment checks before execution.

### Chmod Handling
On non-Windows platforms, native binaries may lose their executable bits during certain extraction processes (e.g., specific versions of pnpm or npm). The `ensureNativeBinaryExecutable` function checks the file mode using `statSync` and applies `0o755` via `chmodSync` if the executable bits are missing [apps/ccusage/src/cli.js:120-140]().

### Process Spawning
The launcher uses `node:child_process.spawn` with `stdio: 'inherit'` to ensure the Rust binary has direct access to the terminal for ANSI colors and interactive features [apps/ccusage/src/cli.js:162-180]().

- **Signals**: If the child process is terminated by a signal (e.g., `SIGINT`), the launcher kills its own process with the same signal to ensure correct shell behavior [apps/ccusage/src/cli.js:207-210]().
- **Exit Codes**: The launcher propagates the exit code from the Rust binary back to the parent shell [apps/ccusage/src/cli.js:211-215]().

**Execution Data Flow**
```mermaid
sequenceDiagram
    participant JS as "apps/ccusage/src/cli.js"
    participant FS as "node:fs (statSync/chmodSync)"
    participant RS as "Native Binary (Rust)"
    
    JS->>FS: "statSync(binaryPath)"
    FS-->>JS: "FileMode { mode }"
    alt "is not executable (mode & 0o111 === 0)"
        JS->>FS: "chmodSync(binaryPath, 0o755)"
    end
    JS->>RS: "spawn(command, args, { stdio: 'inherit' })"
    RS-->>JS: "NativeSpawnResult { status, signal }"
    JS->>JS: "process.exit(status)"
```
Sources: [apps/ccusage/src/cli.js:120-212]()

## Testing Suite (cli.test.ts)

The launcher is verified using `node:test`. The test suite mocks system-level calls to ensure resolution logic works across all supported platforms without requiring the actual native packages to be installed during the test run [apps/ccusage/src/cli.test.ts:1-8]().

### Key Test Scenarios
- **Platform Mapping**: Verifies that `resolveNativeBinary` correctly targets `@ccusage/ccusage-darwin-arm64` on Apple Silicon [apps/ccusage/src/cli.test.ts:10-22]().
- **Windows Suffix**: Ensures `.exe` is appended for `win32` platforms [apps/ccusage/src/cli.test.ts:24-35]().
- **Executable Bit Repair**: Mocks a file with `0o644` permissions and verifies that `ensureNativeBinaryExecutable` triggers a `chmod` to `0o755` [apps/ccusage/src/cli.test.ts:65-81]().
- **Main Module Detection**: Validates `isMainModule` logic, which correctly identifies the entry point even when invoked via a symlink in `node_modules/.bin/ccusage` [apps/ccusage/src/cli.test.ts:113-124]().

**Test Suite Coverage**
```mermaid
graph LR
    subgraph "apps/ccusage/src/cli.test.ts"
        T1["resolveNativeBinary tests"]
        T2["resolveCliRuntime tests"]
        T3["ensureNativeBinaryExecutable tests"]
        T4["isMainModule tests"]
    end

    T1 --> F1["getNativePackageName"]
    T1 --> F2["getNativeBinarySubpath"]
    T2 --> F3["resolveCliRuntime"]
    T3 --> F4["chmodSync / statSync mocks"]
    T4 --> F5["realpathSync / fileURLToPath"]
```

Sources: [apps/ccusage/src/cli.test.ts:10-124](), [apps/ccusage/src/cli.js:24-157]()

---

# Page: Build System and Infrastructure

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/actions/build-linux-native-package/action.yaml](.github/actions/build-linux-native-package/action.yaml)
- [.github/actions/build-macos-nix-native-package/action.yaml](.github/actions/build-macos-nix-native-package/action.yaml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [justfile](justfile)
- [nix/checks.nix](nix/checks.nix)
- [nix/darwin-x64-package.nix](nix/darwin-x64-package.nix)
- [nix/dev-shell.nix](nix/dev-shell.nix)
- [nix/static-package.nix](nix/static-package.nix)
- [package.nix](package.nix)
- [rust/crates/ccusage-core/src/models-dev-pricing.json](rust/crates/ccusage-core/src/models-dev-pricing.json)

</details>



The `ccusage` repository utilizes a multi-layered build system designed for reproducibility, cross-platform portability, and automated quality assurance. The infrastructure spans Nix for environment orchestration, Cargo/Crane for Rust compilation, pnpm for JavaScript workspace management, and `just` as a unified task runner.

### System Architecture Overview

The build system is structured to bridge the gap between high-performance Rust binaries and the Node.js distribution ecosystem.

Title: Build System Data Flow
```mermaid
graph TD
    subgraph "Nix Layer (Reproducibility)"
        FLAKE["flake.nix"] --> DEV["dev-shell.nix"]
        FLAKE --> CRANE["crane (Rust Build)"]
        FLAKE --> CHECK["checks.nix"]
    end

    subgraph "Rust Layer (Performance)"
        CRANE --> CARGO["Cargo Workspace"]
        CARGO --> BIN["ccusage binary"]
    end

    subgraph "JS Layer (Distribution)"
        PNPM["pnpm-workspace.yaml"] --> APPS["apps/ccusage (Launcher)"]
        BIN --> PKGS["packages/* (Native Binaries)"]
        PKGS --> NPM["npm registry"]
    end

    JUST["justfile (Task Runner)"] -- "orchestrates" --> FLAKE
    JUST -- "orchestrates" --> CARGO
    JUST -- "orchestrates" --> PNPM
```
Sources: [flake.nix:49-61](), [justfile:1-17]()

---

### Layer 1: Nix Flake and Crane
The foundation of the repository is a Nix flake that provides a hermetic development environment and build pipeline.

*   **Reproducible Builds**: Using `crane`, the system builds Rust crates with granular caching of dependencies [flake.nix:10-10](), [package.nix:96-96]().
*   **Modular Architecture**: The flake uses `flake-parts` to organize logic into modules like `nix/packages.nix`, `nix/checks.nix`, and `nix/dev-shell.nix` [flake.nix:49-61]().
*   **Static and Cross-Platform Packaging**:
    *   **Linux**: Cross-compiles to `musl` for a fully static binary via `ccusage-static` [nix/static-package.nix:8-16]().
    *   **macOS**: Supports both `arm64` (native) and `x64` (cross-compiled) builds, stripping unused dylibs like `libiconv` to ensure portability [nix/darwin-x64-package.nix:1-10](), [package.nix:55-60]().
*   **Quality Gates**: `nix flake check` aggregates multiple linters and testers, including `ccusage-clippy`, `ccusage-fmt`, `ccusage-hawk`, and `gitleaks` [nix/checks.nix:162-178]().
*   **Dev Environment**: `direnv` integration via `.envrc` ensures the shell is automatically populated with the correct toolchain, tracking changes to `flake.lock`, `rust-toolchain.toml`, and the `nix/` directory [.envrc:1-13]().

For details, see [Nix Flake Build System](#6.1).

Sources: [flake.nix:4-37](), [nix/dev-shell.nix:21-111](), [nix/static-package.nix:1-16](), [nix/checks.nix:162-178]()

---

### Layer 2: Task Runner (just)
While Nix handles the "how" of the build, `just` provides a user-friendly interface for developers. It acts as the single entry point for all common operations, importing module-specific justfiles from `apps/ccusage`, `docs`, and `rust` [justfile:14-16]().

| Command | Purpose | Underlying Tool |
| :--- | :--- | :--- |
| `just fmt` | Formats the entire repository | `nix fmt` (treefmt) [justfile:59-60]() |
| `just check` | Runs all CI quality gates locally | `nix flake check` [justfile:63-64]() |
| `just test` | Runs Rust and Node.js test suites | `rust::test` & `test-node` [justfile:47-48]() |
| `just schema` | Regenerates the JSON config schema | `nix run .#generate-schema` [justfile:71-72]() |
| `just update-litellm-pricing` | Updates LiteLLM pricing input | `nix flake update litellm` [justfile:85-87]() |
| `just gen-models-dev-pricing` | Updates committed pricing snapshots | `nix build .#models-dev-pricing` [justfile:90-95]() |

Sources: [justfile:1-102]()

---

### Layer 3: CI/CD Workflows
Automated workflows are managed via GitHub Actions, leveraging specialized runners for performance.

*   **Native Package Matrix**: Builds native binaries for various platforms (e.g., `linux-x64`, `darwin-arm64`) using composite actions that handle Nix caching and staging [.github/actions/build-linux-native-package/action.yaml:26-35](), [.github/actions/build-macos-nix-native-package/action.yaml:23-41]().
*   **Validation**: Every Linux build is verified to be statically linked (no `INTERP` header) to ensure it runs on end-user machines without a Nix store [nix/static-package.nix:98-103](), [.github/actions/build-linux-native-package/action.yaml:44-56]().
*   **Performance Benchmarking**: The system supports generating large fixtures (up to 1GiB) to compare performance across PRs [justfile:55-56]().

For details, see [CI/CD Workflows](#6.2).

Sources: [.github/actions/build-linux-native-package/action.yaml:1-76](), [nix/static-package.nix:98-103]()

---

### Layer 4: Pricing Data Pipeline
A specialized pipeline ensures the binary always has up-to-date token pricing without requiring manual updates.

Title: Pricing Data Integration
```mermaid
graph LR
    LITELLM["litellm (flake input)"] -- "flake.nix" --> PKG_ENV["CCUSAGE_PRICING_JSON_PATH"]
    MODELS_DEV["models-dev (flake input)"] -- "just gen-models-dev-pricing" --> SNAPSHOT["models-dev-pricing.json"]
    PKG_ENV -- "build.rs" --> RUST_BIN["ccusage binary"]
    SNAPSHOT -- "build.rs (embedding)" --> RUST_BIN
```
Sources: [package.nix:44-44](), [justfile:90-91](), [nix/dev-shell.nix:25-25]()

*   **LiteLLM**: Fetched as a flake input [flake.nix:20-23](). The path to its pricing JSON is passed to the Rust build via the `CCUSAGE_PRICING_JSON_PATH` environment variable [package.nix:44-44]().
*   **models.dev**: Transformed into a compact JSON snapshot (`models-dev-pricing.json`) using the `gen-models-dev-pricing` recipe [justfile:90-91](). This file is committed to `rust/crates/ccusage-core/src/` for offline stability [justfile:91-92]().
*   **Codex Fallbacks**: The pipeline also updates `codex-auto-review-fallbacks.json` used by the Codex adapter to resolve unknown model versions [justfile:91-93]().

For details, see [Pricing Data Pipeline](#6.3).

Sources: [flake.nix:20-27](), [justfile:85-102](), [package.nix:44-44](), [rust/crates/ccusage-core/src/models-dev-pricing.json:1-21]()

---

# Page: Nix Flake Build System

# Nix Flake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/rust/SKILL.md](.agents/skills/rust/SKILL.md)
- [.envrc](.envrc)
- [.github/actions/build-linux-native-package/action.yaml](.github/actions/build-linux-native-package/action.yaml)
- [.github/actions/build-macos-nix-native-package/action.yaml](.github/actions/build-macos-nix-native-package/action.yaml)
- [.github/renovate.json](.github/renovate.json)
- [.github/tagpr-template.md](.github/tagpr-template.md)
- [.tagpr](.tagpr)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [justfile](justfile)
- [nix/cargo-hawk.nix](nix/cargo-hawk.nix)
- [nix/checks.nix](nix/checks.nix)
- [nix/darwin-x64-package.nix](nix/darwin-x64-package.nix)
- [nix/dev-shell.nix](nix/dev-shell.nix)
- [nix/git-hooks.nix](nix/git-hooks.nix)
- [nix/oxlint-check.json](nix/oxlint-check.json)
- [nix/packages.nix](nix/packages.nix)
- [nix/static-package.nix](nix/static-package.nix)
- [nix/tests.nix](nix/tests.nix)
- [nix/treefmt.nix](nix/treefmt.nix)
- [package.nix](package.nix)
- [rust/crates/ccusage-core/src/models-dev-pricing.json](rust/crates/ccusage-core/src/models-dev-pricing.json)

</details>



The `ccusage` build system is centered around a Nix Flake architecture that provides reproducible builds, cross-compilation for multiple platforms, and integrated quality gates. It leverages `flake-parts` for modularity and `crane` for efficient Rust compilation with granular dependency caching.

## Flake Architecture

The repository uses a modular `flake.nix` structure powered by `flake-parts` [flake.nix:40-41](). This allows the build logic to be split into logical units located in the `nix/` directory, which are then imported into the main flake [flake.nix:49-61]().

### Build Inputs and Data Flow
The build process integrates external pricing data at compile time. It pins two primary sources of truth:
1.  **LiteLLM**: Used for broad model pricing and context window data [flake.nix:20-23](). The `CCUSAGE_PRICING_JSON_PATH` environment variable points to this snapshot during compilation [package.nix:44-44]().
2.  **models.dev**: Used for specialized Anthropic and fallback model data [flake.nix:24-27](). Snapshots from this input are transformed and committed to the repository via `just gen-models-dev-pricing` [justfile:90-96]().

### Code Entity Space: Flake Modules
| Module | Purpose | Key File |
| :--- | :--- | :--- |
| **Packages** | Native host builds and apps | [nix/packages.nix:1-25]() |
| **Static Build** | Fully static Linux (musl) cross-compilation | [nix/static-package.nix:1-111]() |
| **Darwin Cross** | x86_64 macOS builds on ARM runners | [nix/darwin-x64-package.nix:1-81]() |
| **Checks** | CI quality gates (clippy, fmt, schema, gitleaks) | [nix/checks.nix:1-188]() |
| **Tests** | Rust workspace tests in a derivation | [nix/tests.nix:1-73]() |
| **Dev Shell** | Reproducible development environment | [nix/dev-shell.nix:1-113]() |
| **Formatting** | Unified `treefmt` configuration | [nix/treefmt.nix:1-197]() |

Sources: [flake.nix:49-61](), [package.nix:44-44](), [justfile:90-96]()

## Rust Build Pipeline (Crane)

The project utilizes `crane` to build the Rust core. Crane splits the build into distinct stages to maximize Nix caching by separating dependency compilation from source compilation.

### Build Configuration Diagram
This diagram illustrates how `commonArgs` and `cargoArtifacts` are used by `craneLib` to produce the final binary.

Title: Crane Build Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        B1["Source Code Filter"]
        B2["Dependency Layer"]
        B3["Final Artifact"]
    end

    subgraph "Code Entity Space"
        F1["lib.cleanSourceWith"] -->|src| CA["commonArgs"]
        CA -->|cargoExtraArgs| BDO["craneLib.buildDepsOnly"]
        BDO -->|cargoArtifacts| BP["craneLib.buildPackage"]
        CA --> BP
        BP -->|bin/ccusage| OUT["$out"]
    end

    B1 --- F1
    B2 --- BDO
    B3 --- OUT
```
Sources: [package.nix:21-31](), [package.nix:96-96](), [package.nix:109-146]()

## Multi-Platform Distribution

`ccusage` produces specific builds tailored for different target environments. Linux builds are optimized for portability using static linking, while macOS builds handle cross-architecture requirements.

### Static Linux (musl)
For Linux, the build system produces fully static binaries to ensure they run on any distribution without dependency issues. The `nix/static-package.nix` module handles cross-compilation to `musl` [nix/static-package.nix:40-46]().
*   **Static Verification**: The build includes a `postInstall` check using `readelf` (or the cross-toolchain equivalent) to ensure no `PT_INTERP` header exists, which would indicate a dynamic link [nix/static-package.nix:98-103]().
*   **CI Integration**: The `.github/actions/build-linux-native-package` action invokes `nix build .#ccusage-static` [.github/actions/build-linux-native-package/action.yaml:32-34]() and verifies the result with `ldd` [.github/actions/build-linux-native-package/action.yaml:50-56]().

### macOS (Darwin)
*   **Native Nix Build**: The default package uses `mold` on Linux but `lld` on Darwin for identical-code folding [package.nix:52-60]().
*   **Linker Cleanup**: The build system uses `-Wl,-dead_strip_dylibs` [package.nix:60-60]() and `install_name_tool` [package.nix:120-122]() to strip or redirect unused `libiconv` references that are often injected by the nixpkgs stdenv but absent on standard macOS systems [package.nix:113-128]().
*   **Safety Gate**: A `postInstall` script verifies that every remaining dylib is a macOS system path (`/usr/lib/` or `/System/Library/`) [package.nix:125-128]().

Sources: [nix/static-package.nix:1-111](), [package.nix:52-128](), [.github/actions/build-linux-native-package/action.yaml:1-76]()

## Quality Gates (Checks)

The `nix flake check` command aggregates several validation suites to ensure code quality and security [nix/checks.nix:162-188]().

| Check | Tool | Description |
| :--- | :--- | :--- |
| `ccusage-clippy` | `cargo-clippy` | Lints the entire Rust workspace with `-D warnings` [nix/checks.nix:36-46](). |
| `ccusage-hawk` | `cargo-hawk` | Analyzes item visibility across the workspace [nix/checks.nix:51-62](). |
| `ccusage-fmt` | `cargo-fmt` | Ensures Rust code adheres to formatting standards [nix/checks.nix:63-69](). |
| `config-schema` | `generate-config-schema` | Ensures `apps/ccusage/config-schema.json` is in sync with Rust source [nix/checks.nix:92-117](). |
| `publint` | `publint` | Validates npm package exports for all packages [nix/checks.nix:179-188](). |
| `gitleaks` | `gitleaks` | Scans for secrets in the repository [nix/checks.nix:173-175](). |
| `oxlint` | `oxlint` | High-performance JS/TS linting [nix/checks.nix:170-172](). |

### Config Schema Drift Check
The build system enforces that the JSON schema used by the Node.js launcher matches the Rust `Config` struct. It compiles a temporary binary `generate-config-schema` [nix/checks.nix:73-85](), runs it, and `diff`s the output against the committed version [nix/checks.nix:107-115]().

Sources: [nix/checks.nix:36-188](), [nix/treefmt.nix:28-39]()

## Development Environment

The `devShell` provides a complete toolkit for contributors, managed via `nix/dev-shell.nix`.

### Shell Hook and Integration
When entering the shell (via `nix develop` or `direnv`), the following occurs:
1.  **Toolchain Injection**: The exact Rust version from `rust-toolchain.toml` is loaded [nix/dev-shell.nix:17-17]().
2.  **Auto-Install**: The `shellHook` triggers `just install` if lockfiles are newer than the last install stamp [nix/dev-shell.nix:92-105]().
3.  **Pre-commit Hooks**: `git-hooks.nix` is initialized to run checks on commit [nix/dev-shell.nix:108-108]().

### Unified Formatter (`treefmt`)
The project uses `treefmt` to aggregate multiple formatters into a single command [nix/treefmt.nix:67-193]():
*   **Rust**: `rustfmt` [nix/treefmt.nix:75-79]().
*   **Nix**: `deadnix`, `nixfmt`, `statix` [nix/treefmt.nix:72-74]().
*   **JS/TS**: `oxfmt`, `oxlint` [nix/treefmt.nix:104-109](), [nix/treefmt.nix:159-181]().
*   **Automation**: `schema-gen` (automatically regenerates the config schema during formatting) [nix/treefmt.nix:183-191]().

Title: Dev Environment Components
```mermaid
graph LR
    subgraph "Natural Language Space"
        D1["Development Shell"]
        D2["Automatic Formatting"]
        D3["Pricing Updates"]
    end

    subgraph "Code Entity Space"
        F["flake.nix"] --> DS["dev-shell.nix"]
        F --> TF["treefmt.nix"]
        DS -->|shellHook| JI["just install"]
        TF -->|formatter| SG["schema-gen"]
        TF -->|formatter| OX["oxfmt"]
        TF -->|formatter| RF["rustfmt"]
        
        J["justfile"] -->|update-litellm-pricing| LLM["nix flake update litellm"]
        J -->|gen-models-dev-pricing| MDP["rust/crates/ccusage-core/src/models-dev-pricing.json"]
    end

    D1 --- DS
    D2 --- TF
    D3 --- J
```
Sources: [nix/dev-shell.nix:17-111](), [nix/treefmt.nix:183-191](), [justfile:85-102](), [.envrc:1-14]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/actions/build-windows-native-package/action.yaml](.github/actions/build-windows-native-package/action.yaml)
- [.github/actions/detect-code-changes/action.yaml](.github/actions/detect-code-changes/action.yaml)
- [.github/actions/setup-native-build-cache/action.yaml](.github/actions/setup-native-build-cache/action.yaml)
- [.github/actions/setup-nix-cache/action.yaml](.github/actions/setup-nix-cache/action.yaml)
- [.github/workflows/approve-contributor.yaml](.github/workflows/approve-contributor.yaml)
- [.github/workflows/check-pr-title.yaml](.github/workflows/check-pr-title.yaml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/issue-gate.yaml](.github/workflows/issue-gate.yaml)
- [.github/workflows/pr-gate.yaml](.github/workflows/pr-gate.yaml)
- [.github/workflows/pullfrog.yml](.github/workflows/pullfrog.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)

</details>



The `ccusage` repository utilizes GitHub Actions for continuous integration, multi-platform native builds, and automated releases. The infrastructure is designed to handle a hybrid Rust/Node.js monorepo, ensuring that native binaries for Linux, macOS, and Windows are verified and packaged correctly before being distributed via npm.

## CI Workflow

The CI workflow [[.github/workflows/ci.yaml:1-1]]() is the primary quality gate for all pull requests and pushes to the `main` branch. It utilizes **Blacksmith** high-performance runners, including 32-vCPU Ubuntu [[.github/workflows/ci.yaml:32-32]()] and ARM64 variants [[.github/workflows/ci.yaml:158-158]()], to accelerate build times.

### Security and Preflight Gates
Before heavy build or test jobs execute, the workflow runs several security and linting gates:
*   **tirith-scan**: Scans the repository for security vulnerabilities and ANSI escape sequences in source code using `tirith` [[.github/workflows/ci.yaml:30-101]](). It gates downstream CI on "high" severity findings [[.github/workflows/ci.yaml:61-61]](). Results are uploaded as a SARIF artifact [[.github/workflows/ci.yaml:76-82]()] and then published to the Security tab by a privileged job [[.github/workflows/ci.yaml:107-130]]().
*   **preflight**: Executes `nix build` for `gitleaks` (secret detection) and `treefmt` (which aggregates `actionlint` and `zizmor`) to catch workflow and formatting regressions early [[.github/workflows/ci.yaml:140-154]]().

### Change Detection
To optimize resources, the workflow starts with the `changes` job [[.github/workflows/ci.yaml:11-23]](), which uses a composite action `.github/actions/detect-code-changes` to determine if the commit affects relevant source code. It skips CI for documentation-only changes by checking file paths against `docs/*`, `*.md`, and `*.mdx` [[.github/actions/detect-code-changes/action.yaml:37-41]](). Subsequent jobs are gated by the `code-changed` output [[.github/workflows/ci.yaml:157-157]]().

### Validation and Testing
The workflow executes three main validation paths:
1.  **Check**: Runs `nix flake check` [[.github/workflows/ci.yaml:178-178]]() to validate the entire Nix flake, including clippy and rustfmt.
2.  **Test**: 
    *   **Node.js**: Runs `pnpm test` [[.github/workflows/ci.yaml:197-197]()] to verify the launcher logic in `apps/ccusage`.
    *   **Rust**: Executes the Rust test suite via the Nix build system using `nix build .#ccusage-tests` [[.github/workflows/ci.yaml:183-183]]().
3.  **Build Matrix**: Compiles native binaries across a matrix of platforms/architectures [[.github/workflows/ci.yaml:226-255]()]:
    *   Linux (x64, arm64)
    *   macOS (x64, arm64)
    *   Windows (x64)

### Native Package Staging
Native builds are handled by specialized composite actions:
*   **Linux**: `.github/actions/build-linux-native-package` builds a static binary and verifies it.
*   **macOS**: `.github/actions/build-macos-nix-native-package` builds natively using the Apple SDK.
*   **Windows**: `.github/actions/build-windows-native-package` uses standard `cargo build --release` with the `fetch-litellm-pricing` feature enabled [[.github/actions/build-windows-native-package/action.yaml:21-21]]().

### CI Data Flow
The following diagram illustrates the flow from code change to validation.

**CI Execution Logic**
```mermaid
graph TD
    Trigger["Push / PR"] --> Changes["detect-code-changes"]
    Trigger --> Preflight["preflight (gitleaks + treefmt)"]
    Trigger --> Tirith["tirith-scan"]
    
    Tirith --> Gate["Gate CI Job"]
    Preflight --> Gate
    Changes -->|code-changed: true| Gate
    
    Gate --> Check["nix flake check"]
    Gate --> Test["pnpm test & nix build .#ccusage-tests"]
    Gate --> Matrix["Build Matrix (Linux, Mac, Win)"]
    
    subgraph "Native Build Actions"
        ActionL[".github/actions/build-linux-native-package"]
        ActionM[".github/actions/build-macos-nix-native-package"]
        ActionW[".github/actions/build-windows-native-package"]
    end
    
    Matrix -.-> ActionL
    Matrix -.-> ActionM
    Matrix -.-> ActionW
```
**Sources:** [[.github/workflows/ci.yaml:1-255]](), [[.github/actions/detect-code-changes/action.yaml:1-44]](), [[.github/actions/build-windows-native-package/action.yaml:1-43]]().

---

## Release Workflow

The Release workflow [[.github/workflows/release.yaml:1-1]]() is automated via `tagpr`. It manages versioning, tagging, and multi-platform distribution.

### tagpr Integration
The `tagpr` job [[.github/workflows/release.yaml:19-43]]() creates a release PR when changes are merged to `main`. When that PR is merged, `tagpr` tags the commit and outputs the tag name [[.github/workflows/release.yaml:30-30]]().

### Multi-Package Publish
The release process mirrors the CI build matrix but includes `windows-arm64` using `blacksmith-32vcpu-windows-2025` and `windows-11-arm` runners [[.github/workflows/release.yaml:79-88]](). 
1.  **Binary Preparation**: Binaries are built across the matrix and archived as `.tar` artifacts [[.github/workflows/release.yaml:141-150]]().
2.  **NPM Publish**: The `npm` job restores all native binaries and publishes the root package (`apps/ccusage`) and all platform-specific packages (`packages/ccusage-*`) simultaneously using `pnpm publish` [[.github/workflows/release.yaml:151-151]]().
3.  **Provenance**: Packages are published with `--provenance` to link the npm artifacts to the GitHub Actions run [[.github/workflows/release.yaml:151-151]]().
4.  **Changelog**: The `release` job uses `changelogithub` to generate a GitHub Release with an automated changelog based on conventional commits [[.github/workflows/release.yaml:170-172]]().

**Sources:** [[.github/workflows/release.yaml:1-173]]().

---

## Contribution Gates

The repository implements a strict "Contribution Gate" to manage outside contributions.

### PR and Issue Gating
*   **PR Gate**: The `PR Gate` workflow [[.github/workflows/pr-gate.yaml:1-1]]() automatically closes PRs from users not listed in `.github/APPROVED_CONTRIBUTORS` [[.github/workflows/pr-gate.yaml:26-26]](). It uses `pull_request_target` to access the base repo's file content [[.github/workflows/pr-gate.yaml:10-12]]().
*   **Issue Gate**: Similar logic applies to new issues via `issue-gate.yaml` [[.github/workflows/issue-gate.yaml:1-1]]().
*   **Approval System**: Maintainers can approve users by commenting `lgtm` (for PRs) or `lgtmi` (for issues) on an issue [[.github/workflows/approve-contributor.yaml:35-38]]().
*   **Automated Updates**: The `Approve Contributor` workflow [[.github/workflows/approve-contributor.yaml:1-1]]() parses these comments, updates the `.github/APPROVED_CONTRIBUTORS` file, and commits the change back to the repository [[.github/workflows/approve-contributor.yaml:144-148]]().

**Gate Logic and Entities**
```mermaid
graph LR
    User["Contributor"] -- "Opens PR" --> PRGate[".github/workflows/pr-gate.yaml"]
    PRGate -- "Check Author" --> githubScript["actions/github-script"]
    githubScript -- "Reads" --> List[".github/APPROVED_CONTRIBUTORS"]
    
    List -- "User Missing" --> Close["github.rest.pulls.update (state: closed)"]
    
    Maintainer["Maintainer"] -- "Comments 'lgtm'" --> ApproveWF[".github/workflows/approve-contributor.yaml"]
    ApproveWF -- "Appends User" --> List
    ApproveWF -- "Commits" --> Git["git commit -m 'chore: approve contributor'"]
```
**Sources:** [[.github/workflows/pr-gate.yaml:1-132]](), [[.github/workflows/approve-contributor.yaml:1-172]](), [[.github/workflows/issue-gate.yaml:1-123]]().

---

## Caching Strategy

The project uses a sophisticated caching strategy to handle Nix and Cargo dependencies across different OS environments.

### Nix Cache
The `.github/actions/setup-nix-cache` action uses `nix-community/cache-nix-action` to store non-substitutable Nix store paths [[.github/actions/setup-nix-cache/action.yaml:41-42]]().
*   **Scoping**: To prevent cache collisions between different matrix legs, it uses a `cache-scope` input [[.github/actions/setup-nix-cache/action.yaml:10-16]]().
*   **Key Generation**: The cache key is derived from a hash of all Nix and Cargo configuration files, including `flake.lock`, `rust-toolchain.toml`, and `Cargo.lock` [[.github/actions/setup-nix-cache/action.yaml:54-54]]().

### Windows Cargo Cache
Since Windows does not use the Nix build path in this repo, `.github/actions/build-windows-native-package` uses `.github/actions/setup-native-build-cache` to provide a standard `actions/cache` for `~/.cargo/registry`, `~/.cargo/git`, and `rust/target` [[.github/actions/setup-native-build-cache/action.yaml:10-25]]().

**Sources:** [[.github/actions/setup-nix-cache/action.yaml:1-72]](), [[.github/actions/setup-native-build-cache/action.yaml:1-25]]().

---

# Page: Pricing Data Pipeline

# Pricing Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/actions/commit-and-push-main/action.yaml](.github/actions/commit-and-push-main/action.yaml)
- [.github/scripts/update-litellm-lock.nu](.github/scripts/update-litellm-lock.nu)
- [.github/scripts/update-models-dev-lock.nu](.github/scripts/update-models-dev-lock.nu)
- [.github/workflows/update-pricing.yaml](.github/workflows/update-pricing.yaml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [rust/crates/ccusage-core/src/models-dev-pricing.json](rust/crates/ccusage-core/src/models-dev-pricing.json)
- [rust/crates/ccusage-core/src/pricing.rs](rust/crates/ccusage-core/src/pricing.rs)

</details>



The pricing data pipeline ensures that `ccusage` has access to accurate, up-to-date token costs for a wide range of LLMs while remaining functional in offline environments. It combines automated upstream tracking via GitHub Actions, reproducible pinning through Nix flakes, and build-time embedding in the Rust binary.

## Pipeline Overview

The pipeline sources data from two primary upstream repositories:
1.  **LiteLLM**: The main source for model pricing and context windows, fetched from `BerriAI/litellm` [rust/crates/ccusage-core/src/pricing.rs:18-19]().
2.  **models.dev**: A fallback source used to resolve models missing from LiteLLM, particularly newer Anthropic versions or Kimi/Moonshot models [rust/crates/ccusage-core/src/pricing.rs:20]().

### Data Flow Diagram

The following diagram illustrates how pricing data moves from upstream sources into the final `ccusage` binary.

**Pricing Data Ingestion Flow**
```mermaid
graph TD
    subgraph "Upstream Space"
        LITELLM["BerriAI/litellm"]
        MODELS_DEV["anomalyco/models.dev"]
    end

    subgraph "Automation (GitHub Actions)"
        UP_WORKFLOW["update-pricing.yaml"]
        LITELLM_SCRIPT["update-litellm-lock.nu"]
        MODELS_DEV_SCRIPT["update-models-dev-lock.nu"]
    end

    subgraph "Source Code Space"
        FLAKE_LOCK["flake.lock"]
        SNAPSHOT["models-dev-pricing.json"]
    end

    subgraph "Build Space (Cargo)"
        BUILD_RS["build.rs"]
        COMPACT["compact_pricing_json()"]
    end

    LITELLM -->|Pinned Rev| LITELLM_SCRIPT
    MODELS_DEV -->|Pinned Rev| MODELS_DEV_SCRIPT
    LITELLM_SCRIPT -->|nix flake update| FLAKE_LOCK
    MODELS_DEV_SCRIPT -->|nix flake update| FLAKE_LOCK
    MODELS_DEV_SCRIPT -->|just gen-models-dev-pricing| SNAPSHOT
    
    FLAKE_LOCK -->|Fetch URL via rev| BUILD_RS
    BUILD_RS -->|minreq::get| COMPACT
    COMPACT -->|include_str!| PRICING_RS["pricing.rs"]
    SNAPSHOT -->|include_str!| PRICING_RS
```
**Sources:** [.github/workflows/update-pricing.yaml:1-81](), [.github/scripts/update-litellm-lock.nu:1-32](), [.github/scripts/update-models-dev-lock.nu:1-49](), [rust/crates/ccusage-core/src/pricing.rs:14-20](), [flake.nix:20-27]()

---

## Automated Updates

Updates are handled by the `update-pricing` GitHub Actions workflow, which runs hourly or via manual dispatch [ .github/workflows/update-pricing.yaml:3-6]().

### LiteLLM Updates
The workflow updates the `litellm` flake input via `.github/scripts/update-litellm-lock.nu` [ .github/workflows/update-pricing.yaml:30-32](). The script compares the new pricing JSON against the previous version by fetching the file content at the revision pinned in `flake.lock` [ .github/scripts/update-litellm-lock.nu:28-31](). If changes are detected, it signals the workflow to commit the updated lockfile [ .github/scripts/update-litellm-lock.nu:21-24]().

### models.dev Transformation
Because `models.dev` provides extensive model data, `ccusage` uses a transformation script to maintain a compact snapshot:
1.  **Pinning**: The `models-dev` input is updated in `flake.lock` [ .github/scripts/update-models-dev-lock.nu:22]().
2.  **Generation**: The `just gen-models-dev-pricing` recipe is executed to regenerate the local JSON snapshots [ .github/scripts/update-models-dev-lock.nu:23]().
3.  **Snapshots**: The result is saved to `rust/crates/ccusage-core/src/models-dev-pricing.json` [ rust/crates/ccusage-core/src/models-dev-pricing.json:1-42]() and `rust/adapters/codex/src/codex-auto-review-fallbacks.json` [ .github/scripts/update-models-dev-lock.nu:6-9]().
4.  **Verification**: The script `update-models-dev-lock.nu` verifies that the snapshots actually changed before committing, dropping the update if it was just lockfile churn [ .github/scripts/update-models-dev-lock.nu:31-35]().

**Sources:** [.github/workflows/update-pricing.yaml:17-81](), [.github/scripts/update-litellm-lock.nu:1-32](), [.github/scripts/update-models-dev-lock.nu:1-49](), [rust/crates/ccusage-core/src/models-dev-pricing.json:1-100]()

---

## Build-Time Embedding

The Rust binary does not perform network requests for pricing data during standard builds. Instead, it embeds the data using `build.rs`.

### LiteLLM Fetching
During compilation, `build.rs` (in `ccusage-core`) fetches the LiteLLM pricing JSON using the revision pinned in `flake.lock`. This ensures reproducible builds that always use the data verified by CI. The resulting file is written to the Cargo output directory and included via `include_str!(concat!(env!("OUT_DIR"), "/litellm-pricing.json"))` [rust/crates/ccusage-core/src/pricing.rs:14-15]().

### Environment Overrides
The build system supports a `CCUSAGE_PRICING_JSON_PATH` environment variable. If set, `build.rs` will skip the network fetch and instead use the JSON file at the specified path to populate the embedded pricing data.

### Fast Multiplier Overrides
In addition to standard token costs, `ccusage` embeds a set of "fast multiplier" overrides in `fast-multiplier-overrides.json` [rust/crates/ccusage-core/src/pricing.rs:17](). These are used to calculate costs for models billed at a premium rate relative to their base model.

**Sources:** [rust/crates/ccusage-core/src/pricing.rs:14-20](), [rust/crates/ccusage-core/src/pricing.rs:198-208]()

---

## Runtime Resolution

At runtime, the `PricingMap` struct manages model costs and context limits.

### Pricing Hierarchy
When calculating costs, `ccusage` resolves pricing in the following order:
1.  **User Overrides**: Values provided via `PricingOverride` (CLI flags or config file) [rust/crates/ccusage-core/src/pricing.rs:7]().
2.  **Embedded LiteLLM**: The primary `BUILD_TIME_PRICING_JSON` [rust/crates/ccusage-core/src/pricing.rs:14]().
3.  **Embedded models.dev**: The `BUILD_TIME_MODELS_DEV_JSON` snapshot used as a fallback [rust/crates/ccusage-core/src/pricing.rs:16]().
4.  **Network Refresh**: If enabled and not in offline mode, `ModelsDevPricingCache` can attempt to fetch `MODELS_DEV_API_URL` [rust/crates/ccusage-core/src/pricing.rs:20]().

### Implementation Entities
The following diagram maps the logical pricing concepts to the Rust implementation in `ccusage-core`.

**Pricing Logic to Code Mapping**
```mermaid
classDiagram
    class Pricing {
        +f64 input
        +f64 output
        +f64 cache_read
        +f64 fast_multiplier
        +Option~u64~ long_context_threshold
    }
    class PricingMap {
        +FxHashMap entries
        +FxHashMap context_limits
        +bool enable_models_dev_fallback
        +OnceLock find_cache
    }
    class ModelsDevPricingCache {
        +OnceLock pricing
        +Mutex last_failure
        +get_or_try_load()
    }
    class LiteLlmPricing {
        +Option~f64~ input_cost_per_token
        +Option~f64~ output_cost_per_token
        +Option~u64~ max_input_tokens
    }

    PricingMap "1" *-- "many" Pricing : contains
    PricingMap ..> ModelsDevPricingCache : fallbacks to
    PricingMap ..> LiteLlmPricing : deserializes from
```

### Key Functions and Structs
- `Pricing`: Holds specific rates, including tiered pricing for long contexts (e.g., `input_above_200k`) [rust/crates/ccusage-core/src/pricing.rs:27-43]().
- `PricingMap`: The central registry for all model pricing, using `FxHashMap` for fast lookups [rust/crates/ccusage-core/src/pricing.rs:72-78]().
- `ModelsDevPricingCache`: Handles lazy loading and retries for the `models.dev` fallback API [rust/crates/ccusage-core/src/pricing.rs:136-176]().
- `FastMultiplierOverrides`: Manages model-specific cost multipliers for "fast" or "turbo" model variants [rust/crates/ccusage-core/src/pricing.rs:198-208]().

**Sources:** [rust/crates/ccusage-core/src/pricing.rs:26-90](), [rust/crates/ccusage-core/src/pricing.rs:136-208]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/crates/ccusage-cli/Cargo.toml](rust/crates/ccusage-cli/Cargo.toml)
- [rust/crates/ccusage-test-support/Cargo.toml](rust/crates/ccusage-test-support/Cargo.toml)
- [rust/crates/ccusage-test-support/src/lib.rs](rust/crates/ccusage-test-support/src/lib.rs)

</details>



The `ccusage` project employs a multi-layered testing strategy to ensure the reliability of its Rust core engine, the Node.js distribution layer, and the end-to-end CLI experience. The suite ranges from low-level unit tests for log parsers to high-level integration tests that validate the entire toolchain in CI.

## Testing Architecture

The testing landscape is divided into three primary domains: Rust logic, Node.js launcher behavior, and E2E/Performance validation.

### Code-to-Entity Mapping
The following diagram illustrates how testing concepts map to specific code entities within the repository.

**Testing Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["Unit Testing"]
        B["Snapshot Testing"]
        C["E2E Testing"]
        D["Mocking/Fixtures"]
        E["Performance Benchmarking"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        A1["#[test]_in_Rust_crates"]
        A2["ccusage-test-support"]
        B1["insta_crate"]
        C1["cli.test.ts"]
        C2["generate-e2e-fixture.nu"]
        D1["assert_fs"]
        D2["Fixture_struct"]
        D3["fs_fixture!_macro"]
        E1["compare-pr-performance.nu"]
    end

    A --- A1
    A --- A2
    B --- B1
    C --- C1
    C --- C2
    D --- D1
    D --- D2
    D --- D3
    E --- E1
```
**Sources:** [rust/crates/ccusage-test-support/src/lib.rs:81-83](), [rust/crates/ccusage-test-support/src/lib.rs:133-135](), [rust/crates/ccusage-test-support/Cargo.toml:1-9](), [rust/crates/ccusage-cli/Cargo.toml:1-9]()

## Rust Core Testing

The majority of the business logic resides in the Rust crates. Testing here focuses on data integrity, correct parsing of agent logs, and CLI argument dispatch.

*   **Parser & Loader Tests**: Every agent adapter includes tests to ensure raw logs (JSONL, SQLite, etc.) are correctly converted into internal events.
*   **CLI Parsing**: The `ccusage-cli` crate verifies that configuration files and CLI flags are correctly merged.
*   **Snapshot Testing**: The project extensively uses the `insta` crate for snapshot testing. This is used for CLI help text generation and complex JSON output structures.
*   **Test Support**: A dedicated crate `ccusage-test-support` provides utilities for environment and filesystem isolation.
    *   **`Fixture`**: Manages a temporary directory using `assert_fs` [rust/crates/ccusage-test-support/src/lib.rs:81-90]().
    *   **`fs_fixture!`**: A macro to declaratively create file trees for testing loaders [rust/crates/ccusage-test-support/src/lib.rs:133-142]().
    *   **`EnvVarGuard`**: Ensures thread-safe environment variable manipulation during tests by using a global `ENV_LOCK` [rust/crates/ccusage-test-support/src/lib.rs:13-23]().

For detailed information on Rust testing patterns and how to run them, see **[Rust Tests](#7.1)**.

**Sources:** [rust/crates/ccusage-test-support/src/lib.rs:13-45](), [rust/crates/ccusage-test-support/src/lib.rs:81-125](), [rust/crates/ccusage-test-support/Cargo.toml:1-9]()

## Node.js and E2E Testing

The Node.js layer in `apps/ccusage` acts as a launcher and distribution wrapper. Testing at this level ensures the correct native binary is selected and executed.

*   **Launcher Validation**: `cli.test.ts` validates the logic in the Node launcher, ensuring platform detection and binary resolution work across different environments.
*   **Performance Benchmarking**: The project uses scripts like `generate-large-fixture` to create massive datasets to stress test the Rust engine's performance.
*   **CI Validation**: Automated checks in `nix flake check` include `clippy`, `fmt`, and `schema` drift detection to ensure the Rust and Node layers remain in sync.

For details on the JS test suite and CI validation, see **[Node.js and E2E Tests](#7.2)**.

**Sources:** [rust/crates/ccusage-test-support/Cargo.toml:1-9](), [rust/crates/ccusage-cli/Cargo.toml:1-9]()

## Testing Workflow

The following diagram describes the flow from code change to verified release.

**CI/CD Verification Flow**
```mermaid
graph LR
    subgraph "LocalDevelopment" ["Local Development"]
        DEV["just_test"]
    end

    subgraph "RustCI" ["Rust CI"]
        R1["cargo_test"]
        R2["insta_snapshots"]
        R3["clippy/fmt"]
    end

    subgraph "IntegrationAndE2E" ["Integration & E2E"]
        I1["node_--test_cli.test.ts"]
        I2["nix_flake_check"]
        I3["compare-pr-performance.nu"]
    end

    DEV --> R1
    R1 --> R2
    R2 --> R3
    R3 --> I1
    I1 --> I2
    I2 --> I3
```
**Sources:** [rust/crates/ccusage-test-support/src/lib.rs:144-169](), [rust/crates/ccusage-cli/Cargo.toml:1-9]()

### Key Test Components

| Component | Responsibility | Primary Tooling |
| :--- | :--- | :--- |
| **`ccusage-test-support`** | FS Fixtures & Env isolation | `assert_fs`, `Fixture`, `EnvVarGuard` [rust/crates/ccusage-test-support/src/lib.rs:19-81]() |
| **`ccusage-cli` tests** | Flag parsing & Help generation | `insta`, `serde_json` |
| **Performance Tools** | Regression detection | `generate-large-fixture`, `hyperfine` |
| **Node Launcher** | Binary resolution | `node --test` / `cli.test.ts` |
| **Flake Checks** | Quality gates | `nix flake check` |

**Sources:** [rust/crates/ccusage-test-support/src/lib.rs:1-142](), [rust/crates/ccusage-test-support/Cargo.toml:1-9]()

---

# Page: Rust Tests

# Rust Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/tagpr-template.md](.github/tagpr-template.md)
- [.tagpr](.tagpr)
- [nix/tests.nix](nix/tests.nix)
- [nix/treefmt.nix](nix/treefmt.nix)
- [rust/crates/ccusage-cli/Cargo.toml](rust/crates/ccusage-cli/Cargo.toml)
- [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_full_table_with_multiline_cells_and_separators.snap](rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_full_table_with_multiline_cells_and_separators.snap)
- [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_narrow_table_with_wrapping_truncation_and_compact_dates.snap](rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_narrow_table_with_wrapping_truncation_and_compact_dates.snap)
- [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__title__tests__snapshots_multiline_box_title_layout.snap](rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__title__tests__snapshots_multiline_box_title_layout.snap)
- [rust/crates/ccusage-terminal/src/style.rs](rust/crates/ccusage-terminal/src/style.rs)
- [rust/crates/ccusage-terminal/src/terminal.rs](rust/crates/ccusage-terminal/src/terminal.rs)
- [rust/crates/ccusage-terminal/src/title.rs](rust/crates/ccusage-terminal/src/title.rs)
- [rust/crates/ccusage-test-support/Cargo.toml](rust/crates/ccusage-test-support/Cargo.toml)
- [rust/crates/ccusage-test-support/src/lib.rs](rust/crates/ccusage-test-support/src/lib.rs)

</details>



The `ccusage` core engine, implemented in Rust, employs a multi-layered testing strategy to ensure accuracy in token aggregation, pricing calculations, and data parsing. The suite combines unit tests, integration tests using filesystem fixtures, and extensive snapshot testing for CLI output and internal data structures.

## Testing Infrastructure

The codebase uses `ccusage-test-support` to provide a standardized environment for tests that require filesystem interaction or environment variable manipulation.

### `ccusage-test-support`
This internal crate simplifies the creation of temporary file structures and provides thread-safe environment variable guards.

*   **`Fixture`**: Wraps `assert_fs::TempDir` to manage temporary directories for parser tests [rust/crates/ccusage-test-support/src/lib.rs:81-90]().
*   **`fs_fixture!`**: A macro for declaring inline filesystem trees. It allows tests to define mock agent log files (like `.jsonl` or SQLite DBs) as a simple key-value map [rust/crates/ccusage-test-support/src/lib.rs:133-142]().
*   **`EnvVarGuard` / `EnvVarsGuard`**: Uses a global `Mutex` (`ENV_LOCK`) to safely set and unset environment variables (like `CODEX_HOME` or `CLAUDE_CONFIG_DIR`) during parallel test execution, preventing race conditions in the test environment [rust/crates/ccusage-test-support/src/lib.rs:13-79]().

### Snapshot Testing with `insta`
`ccusage` relies heavily on `insta` for snapshot testing. This ensures that changes to the aggregation logic or table rendering are explicitly reviewed via diffs.

*   **JSON Snapshots**: Used to verify the structured output of report commands, including totals and model breakdowns.
*   **Table Snapshots**: The `ccusage-terminal` crate uses snapshots to verify the rendering of tables, including complex cases like multiline cells, wrapping, truncation, and separators [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_full_table_with_multiline_cells_and_separators.snap:1-15]() [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_narrow_table_with_wrapping_truncation_and_compact_dates.snap:1-15]().
*   **UI Component Snapshots**: UI elements like the boxed titles used in reports are snapshotted to ensure layout consistency [rust/crates/ccusage-terminal/src/title.rs:75-86]() [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__title__tests__snapshots_multiline_box_title_layout.snap:1-13]().

**Sources:** [rust/crates/ccusage-test-support/src/lib.rs:1-142](), [rust/crates/ccusage-terminal/src/title.rs:47-86](), [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_full_table_with_multiline_cells_and_separators.snap:1-15]()

---

## Test Categories and Patterns

### 1. Terminal and UI Tests
The `ccusage-terminal` crate includes tests for terminal width detection and styling logic.

*   **Width Detection**: `select_terminal_width` is tested to ensure it prioritizes the `COLUMNS` environment variable over detected terminal size, and falls back to `DEFAULT_TERMINAL_WIDTH` (120) when no information is available [rust/crates/ccusage-terminal/src/terminal.rs:3-44]().
*   **Box Title Rendering**: `box_title_lines` is tested to verify it correctly calculates content width (minimum 40 characters) and wraps multiline titles into a single box structure [rust/crates/ccusage-terminal/src/title.rs:16-72]().

### 2. Path Discovery and Environment Tests
Tests ensure that the engine can locate agent data across different operating systems and configurations.

*   **Nix Hermeticity**: In CI, tests are run within a Nix sandbox. To handle timezone-dependent tests, the `TZDIR` is explicitly pointed to the `tzdata` store path [nix/tests.nix:40-45]().
*   **Home Directory Mocking**: Because the sandbox lacks a real `$HOME`, the `preBuild` phase of the `ccusage-tests` derivation seeds a temporary `HOME` with expected Claude project directories [nix/tests.nix:49-53]().

### 3. Aggregation and Totals
The core logic for merging usage data is tested extensively to ensure multi-agent reports are accurate.

*   **Snapshot Validation**: Table snapshots verify that totals are calculated correctly and that cost values are formatted as USD with appropriate precision [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_full_table_with_multiline_cells_and_separators.snap:13-14]().

**Sources:** [rust/crates/ccusage-terminal/src/terminal.rs:1-44](), [rust/crates/ccusage-terminal/src/title.rs:1-86](), [nix/tests.nix:1-57]()

---

## Data Flow: From Fixture to Snapshot

The following diagram illustrates how a Rust test moves from a filesystem fixture to a verified UI snapshot.

### Test Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "UI Requirement" --> "Mock Data"
        "Mock Data" --> "Expected Table Layout"
    end

    subgraph "Code Entity Space"
        "Mock Data" --> FS["fs_fixture! macro"]
        FS --> FIX["ccusage_test_support::Fixture"]
        FIX --> TBL["ccusage_terminal::table::SimpleTable"]
        TBL --> REND["render_lines()"]
        REND --> INSTA["insta::assert_snapshot!"]
    end

    subgraph "Storage"
        INSTA --> SNAP[".snap file"]
    end
```
**Sources:** [rust/crates/ccusage-test-support/src/lib.rs:133-142](), [rust/crates/ccusage-terminal/src/title.rs:75-86](), [rust/crates/ccusage-terminal/src/snapshots/ccusage_terminal__table__tests__snapshots_full_table_with_multiline_cells_and_separators.snap:1-4]()

---

## Configuration and Schema Testing

The system ensures that the CLI configuration schema remains in sync with the Rust implementation.

### Schema Generation Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Config Struct" --> "JSON Schema"
        "JSON Schema" --> "Documentation"
    end

    subgraph "Code Entity Space"
        "Config Struct" --> GEN["generate-config-schema binary"]
        GEN --> OFMT["oxfmt"]
        OFMT --> FILE["apps/ccusage/config-schema.json"]
    end

    subgraph "Quality Gate"
        FILE --> TF["treefmt --fail-on-change"]
    end
```
**Sources:** [nix/treefmt.nix:28-63](), [nix/treefmt.nix:183-191]()

---

## Running Tests

Tests are managed via `cargo`, `just`, and `nix`.

| Task | Command | Description |
| :--- | :--- | :--- |
| **Run All Tests** | `cargo test --workspace` | Executes all unit and integration tests across the workspace. |
| **Nix Hermetic Test** | `nix build .#ccusage-tests` | Runs the full test suite in a hermetic Nix derivation with shared `cargoArtifacts` [nix/tests.nix:29-54](). |
| **Update Snapshots** | `cargo insta review` | Interactive tool to review and accept snapshot changes. |
| **Format Check** | `treefmt` | Runs `rustfmt`, `oxfmt`, and `nufmt` across the repo [nix/treefmt.nix:72-192](). |
| **Schema Validation** | `nix run .#generate-schema` | Regenerates the `config-schema.json` from the Rust source [nix/treefmt.nix:195-197](). |

**Sources:** [nix/tests.nix:29-54](), [nix/treefmt.nix:72-197]()

---

# Page: Node.js and E2E Tests

# Node.js and E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/profile/references/rust.md](.agents/skills/profile/references/rust.md)
- [.github/scripts/generate-e2e-fixture.nu](.github/scripts/generate-e2e-fixture.nu)
- [.github/scripts/pricing-lock.nu](.github/scripts/pricing-lock.nu)
- [.github/scripts/upsert-pr-comment.nu](.github/scripts/upsert-pr-comment.nu)
- [apps/ccusage/scripts/bun-globals.d.ts](apps/ccusage/scripts/bun-globals.d.ts)
- [apps/ccusage/scripts/compare-pr-performance.bb](apps/ccusage/scripts/compare-pr-performance.bb)
- [apps/ccusage/scripts/compare-pr-performance_test.clj](apps/ccusage/scripts/compare-pr-performance_test.clj)
- [apps/ccusage/scripts/compare_pr_performance/benchmark.clj](apps/ccusage/scripts/compare_pr_performance/benchmark.clj)
- [apps/ccusage/scripts/compare_pr_performance/data.clj](apps/ccusage/scripts/compare_pr_performance/data.clj)
- [apps/ccusage/scripts/compare_pr_performance/main.clj](apps/ccusage/scripts/compare_pr_performance/main.clj)
- [apps/ccusage/scripts/ensure-native-binary.nu](apps/ccusage/scripts/ensure-native-binary.nu)
- [apps/ccusage/scripts/generate-large-fixture.ts](apps/ccusage/scripts/generate-large-fixture.ts)
- [apps/ccusage/scripts/native-binary.nu](apps/ccusage/scripts/native-binary.nu)
- [apps/ccusage/scripts/stage-native-package.nu](apps/ccusage/scripts/stage-native-package.nu)
- [apps/ccusage/scripts/verify-native-package.nu](apps/ccusage/scripts/verify-native-package.nu)
- [apps/ccusage/src/cli.js](apps/ccusage/src/cli.js)
- [apps/ccusage/src/cli.test.ts](apps/ccusage/src/cli.test.ts)
- [apps/ccusage/test/statusline-test-opus4.json](apps/ccusage/test/statusline-test-opus4.json)
- [apps/ccusage/test/statusline-test-sonnet4.json](apps/ccusage/test/statusline-test-sonnet4.json)
- [apps/ccusage/test/statusline-test-sonnet41.json](apps/ccusage/test/statusline-test-sonnet41.json)
- [apps/ccusage/test/statusline-test.json](apps/ccusage/test/statusline-test.json)

</details>



The `ccusage` test strategy employs a multi-layered approach to ensure the reliability of the Node.js launcher, the cross-platform native binary distribution, and the end-to-end (E2E) CLI behavior. While the core logic is tested in Rust, the Node.js layer focuses on platform-specific binary resolution, executable permissions, and CI-driven validation of the final published artifacts.

### Node.js Launcher Tests

The Node.js launcher, located in `apps/ccusage/src/cli.js`, is responsible for detecting the user's operating system and architecture to invoke the correct native Rust binary [apps/ccusage/src/cli.js:24-55](). The test suite for this component is defined in `apps/ccusage/src/cli.test.ts`.

#### Key Test Areas
- **Binary Resolution**: Validates that `resolveNativeBinary` correctly maps combinations of `process.platform` and `process.arch` to the corresponding `@ccusage/ccusage-{platform}-{arch}` package [apps/ccusage/src/cli.test.ts:10-35]().
- **Executable Bit Recovery**: Tests the `ensureNativeBinaryExecutable` function, which detects if a binary was extracted without executable permissions (common in some npm environments) and applies `chmod 0o755` if necessary [apps/ccusage/src/cli.test.ts:65-81]().
- **Windows Compatibility**: Ensures that Windows-specific logic, such as appending the `.exe` suffix and skipping `chmod` operations, is correctly implemented [apps/ccusage/src/cli.test.ts:24-35](), [apps/ccusage/src/cli.test.ts:98-111]().
- **Main Module Detection**: Verifies `isMainModule`, which determines if the script is being run directly via a symlink (like those in `node_modules/.bin/`) [apps/ccusage/src/cli.test.ts:113-124]().

**Launcher Execution Flow**
The following diagram illustrates how `cli.js` resolves and executes the native core.

Title: Node.js Launcher Execution Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "User_Command"["User Command"]
        "Platform_Detection"["Platform Detection"]
        "Binary_Execution"["Binary Execution"]
    end

    subgraph "Code_Entity_Space"
        "process_argv"["process.argv"] --> "runCli"["runCli()"]
        "runCli" -- "calls" --> "resolveCliRuntime"["resolveCliRuntime()"]
        "resolveCliRuntime" -- "calls" --> "resolveNativeBinary"["resolveNativeBinary()"]
        "resolveNativeBinary" -- "identifies" --> "getNativePackageName"["getNativePackageName()"]
        "resolveCliRuntime" -- "returns" --> "runtime_command"["runtime.command"]
        "runtime_command" -- "passed to" --> "ensureNativeBinaryExecutable"["ensureNativeBinaryExecutable()"]
        "ensureNativeBinaryExecutable" -- "calls" --> "chmodSync"["chmodSync()"]
        "runCli" -- "calls" --> "createNativeSpawner"["createNativeSpawner()"]
        "createNativeSpawner" -- "invokes" --> "spawn"["spawn()"]
    end

    "User_Command" --- "process_argv"
    "Platform_Detection" --- "getNativePackageName"
    "Binary_Execution" --- "spawn"
```
Sources: [apps/ccusage/src/cli.js:87-106](), [apps/ccusage/src/cli.js:187-212](), [apps/ccusage/src/cli.test.ts:10-22]()

### E2E and Integration Testing

E2E tests validate the entire distribution pipeline, from the Rust build to the npm package installation.

#### E2E Fixture Generation
To simulate real-world usage in CI without relying on local user data, the project uses Nushell scripts to generate deterministic test data. 
- `generate-e2e-fixture.nu`: Generates a synthetic Claude Code `chat.jsonl` file with 420 days of usage data [[.github/scripts/generate-e2e-fixture.nu:1-32]](). It creates structured entries with varied models (Sonnet, Opus) and token counts to verify aggregation logic in CI environments like `pkg.pr.new` previews [[.github/scripts/generate-e2e-fixture.nu:13-15]]().
- `generate-large-fixture.ts`: A Bun-based script that creates multi-gigabyte fixtures (up to 1238 MiB by default) to test the performance and memory limits of the Rust engine [apps/ccusage/scripts/generate-large-fixture.ts:7-19]().

#### Statusline JSON Fixtures
The repository includes several JSON fixtures used to test the `--json` output and integration with other tools like Claude Code's statusline. These fixtures represent various model outputs and cost states.

| Fixture File | Purpose |
| :--- | :--- |
| `apps/ccusage/test/statusline-test.json` | Baseline statusline JSON structure [apps/ccusage/test/statusline-test.json:1-30]() |
| `apps/ccusage/test/statusline-test-sonnet4.json` | Fixture for Claude 3.5 Sonnet (v4) pricing and tokens |
| `apps/ccusage/test/statusline-test-sonnet41.json` | Fixture for Claude 3.5 Sonnet (v4.1) [apps/ccusage/test/statusline-test-sonnet41.json:1-30]() |
| `apps/ccusage/test/statusline-test-opus4.json` | Fixture for Claude 3 Opus (v4) pricing |

Sources: [apps/ccusage/test/statusline-test.json:1-30](), [apps/ccusage/test/statusline-test-sonnet41.json:1-30](), [[.github/scripts/generate-e2e-fixture.nu:1-32]]()

### Performance Benchmarking

Performance is monitored using a specialized Babashka-based harness to prevent regressions in the Rust core's execution speed and memory usage, especially when processing large numbers of JSONL logs.

#### compare-pr-performance.bb
This script automates the comparison of the current PR branch against a base (usually `main`) [apps/ccusage/scripts/compare-pr-performance.bb:1-17](). It is a modular script loading several Clojure files for data handling, system interaction, benchmarking, and reporting [apps/ccusage/scripts/compare-pr-performance.bb:8-9]().

The harness uses `hyperfine` for execution timing and `/usr/bin/time` (with `-v` on Linux or `-l` on macOS) for peak RSS (memory) measurement [apps/ccusage/scripts/compare-pr-performance_test.clj:60-62]().

#### Performance Reporting
The tool generates a Markdown report containing:
- **Execution Speed**: Median time and speedup ratios (PR vs Base) [apps/ccusage/scripts/compare-pr-performance_test.clj:118-120]().
- **Memory Usage**: Peak Resident Set Size (RSS) and PR/Base RSS ratios [apps/ccusage/scripts/compare-pr-performance_test.clj:120-121]().
- **Throughput**: Data processing speed in MiB/s or GiB/s [apps/ccusage/scripts/compare-pr-performance_test.clj:124-124]().

**Performance Validation Architecture**
The following diagram shows the relationship between the benchmarking components.

Title: Performance Benchmarking Architecture
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Performance_Check"["Performance Regression Check"]
        "Memory_Profiling"["Memory Usage (RSS) Tracking"]
        "Data_Generation"["Fixture Generation"]
    end

    subgraph "Code_Entity_Space"
        "compare_pr_performance_bb"["scripts/compare-pr-performance.bb"]
        "hyperfine"["hyperfine (Nix Shell)"]
        "usr_bin_time"["/usr/bin/time"]
        "ccusage_bin"["ccusage (Rust Binary)"]
        "generate_large_fixture"["generate-large-fixture.ts"]
    end

    "Performance_Check" --- "compare_pr_performance_bb"
    "Memory_Profiling" --- "usr_bin_time"
    "Data_Generation" --- "generate_large_fixture"
    
    "compare_pr_performance_bb" -- "invokes" --> "hyperfine"
    "compare_pr_performance_bb" -- "invokes" --> "usr_bin_time"
    "hyperfine" -- "benchmarks" --> "ccusage_bin"
    "usr_bin_time" -- "measures" --> "ccusage_bin"
    "generate_large_fixture" -- "populates" --> "ccusage_bin"
```
Sources: [apps/ccusage/scripts/compare-pr-performance.bb:1-17](), [apps/ccusage/scripts/compare-pr-performance_test.clj:10-34](), [apps/ccusage/scripts/generate-large-fixture.ts:27-32]()

### Native Package Verification

Before publishing to npm, the build system ensures the native binaries are portable and correctly staged.
- `ensure-native-binary.nu`: Checks if the binary links only to system libraries (e.g., `/usr/lib/` on macOS) or is statically linked on Linux [apps/ccusage/scripts/ensure-native-binary.nu:75-93]().
- `verify-native-package.nu`: A prepack gate that ensures the binary exists in the package and has the executable bit set [apps/ccusage/scripts/verify-native-package.nu:20-37]().
- `stage-native-package.nu`: Handles the movement of binaries into the `packages/ccusage-*` directories and uses `install_name_tool` on macOS to fix library paths if needed [apps/ccusage/scripts/stage-native-package.nu:33-63]().

### Test Execution Commands

Developers can run tests and benchmarks using the following tools:

- **Launcher Tests**: `node --test apps/ccusage/src/cli.test.ts` (runs Node tests) [apps/ccusage/src/cli.test.ts:1-125]().
- **Performance Harness Tests**: `bb apps/ccusage/scripts/compare-pr-performance_test.clj` (runs Clojure unit tests for the benchmark script) [apps/ccusage/scripts/compare-pr-performance_test.clj:1-129]().
- **Manual Benchmarking**: The `compare-pr-performance.bb` script accepts flags like `--base-dir`, `--head-dir`, and `--fixture-dir` to compare local changes [apps/ccusage/scripts/compare-pr-performance_test.clj:20-23]().

Sources: [apps/ccusage/src/cli.test.ts:1-125](), [apps/ccusage/scripts/compare-pr-performance_test.clj:1-129](), [apps/ccusage/scripts/ensure-native-binary.nu:1-31]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/development/references/environment-and-validation.md](.agents/skills/development/references/environment-and-validation.md)
- [.agents/skills/testing/SKILL.md](.agents/skills/testing/SKILL.md)
- [.agents/skills/typescript/SKILL.md](.agents/skills/typescript/SKILL.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/guide/all-reports.md](docs/guide/all-reports.md)
- [docs/guide/antigravity/index.md](docs/guide/antigravity/index.md)
- [docs/guide/source-support-qa.md](docs/guide/source-support-qa.md)
- [docs/guide/sponsors.md](docs/guide/sponsors.md)
- [docs/index.md](docs/index.md)
- [docs/justfile](docs/justfile)
- [docs/public/blacksmith.png](docs/public/blacksmith.png)
- [docs/public/ccusage_thumbnail.png](docs/public/ccusage_thumbnail.png)
- [docs/public/coderabbit-logo-dark.svg](docs/public/coderabbit-logo-dark.svg)
- [docs/public/coderabbit-logo.svg](docs/public/coderabbit-logo.svg)
- [docs/wrangler.jsonc](docs/wrangler.jsonc)
- [nix/cargo-artifacts.nix](nix/cargo-artifacts.nix)

</details>



The `ccusage` documentation site is a [VitePress](https://vitepress.dev/) application located in the `docs/` directory. It provides a comprehensive guide for end-users, covering installation, supported agent sources, and advanced configuration. The site is designed to be high-performance, responsive, and easily deployable via Cloudflare Pages.

### Site Architecture and Technology Stack

The documentation infrastructure leverages modern web tooling to ensure a fast developer experience and a seamless user experience.

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Framework** | VitePress | Static site generation with Vue-powered Markdown [docs/.vitepress/config.ts:2-2]() |
| **Deployment** | Cloudflare Pages | Global hosting and edge distribution [docs/wrangler.jsonc:1-12]() |
| **Task Runner** | `just` | Pipeline orchestration for builds and type-checking [docs/justfile:1-23]() |
| **Plugins** | `vitepress-plugin-llms` | Generates `llms.txt` for AI consumption [docs/.vitepress/config.ts:4-4]() |
| **Redirects** | `vite-plugin-cloudflare-redirect` | Manages vanity URLs and legacy path migrations [docs/.vitepress/config.ts:150-162]() |
| **Icons** | `vitepress-plugin-group-icons` | Displays brand icons in code blocks [docs/.vitepress/config.ts:3-3]() |

### Documentation Build Pipeline

The documentation build is integrated into the root `justfile` but managed primarily within the `docs/` subdirectory. The build process ensures that the static site is generated and redirects are prepared for Cloudflare.

**Documentation Site Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        MD["Markdown Files (.md)"]
        TS["Config & Theme (.ts)"]
        ASSETS["Static Assets (public/)"]
    end

    subgraph "Code Entity Space (Build Pipeline)"
        JUST["just docs::build"]
        PNPM["pnpm run build"]
        VP["VitePress SSG"]
        PLUGIN_LLM["vitepress-plugin-llms"]
        PLUGIN_REDIR["cloudflareRedirect"]
    end

    subgraph "Deployment (Cloudflare)"
        DIST[".vitepress/dist/"]
        CFP["Cloudflare Pages (ccusage-guide)"]
        LLMS["llms.txt"]
        REDIR_FILE["_redirects"]
    end

    MD --> VP
    TS --> VP
    ASSETS --> DIST
    JUST --> PNPM
    PNPM --> VP
    VP --> PLUGIN_LLM
    VP --> PLUGIN_REDIR
    PLUGIN_LLM --> LLMS
    PLUGIN_REDIR --> REDIR_FILE
    LLMS --> DIST
    REDIR_FILE --> DIST
    DIST --> CFP
```
Sources: [docs/justfile:1-23](), [docs/wrangler.jsonc:1-12](), [docs/.vitepress/config.ts:148-166]()

### Navigation and Sidebar Structure

The site's structure is defined in `docs/.vitepress/config.ts`. It is organized into logical sections that mirror the CLI's capabilities:

*   **Introduction**: High-level overview, "Getting Started", and installation instructions [docs/.vitepress/config.ts:50-57]().
*   **Usage Views**: Documentation for the primary report types (`daily`, `weekly`, `monthly`, `session`) [docs/.vitepress/config.ts:58-67]().
*   **Data Sources**: Dedicated pages for each supported agent, such as Claude Code, Codex, and Antigravity [docs/.vitepress/config.ts:68-89]().
*   **Configuration**: Deep dives into CLI options, environment variables, and config files [docs/.vitepress/config.ts:90-99]().
*   **Integration**: Technical details on using the `--json` output [docs/.vitepress/config.ts:100-103]().

### Plugin Integrations

The site uses several specialized plugins to enhance functionality:
*   **vitepress-plugin-llms**: Automatically generates an `llms.txt` file via `llmstxt()`, allowing AI agents to easily parse the documentation for better assistance [docs/.vitepress/config.ts:4-4](), [docs/.vitepress/config.ts:164-164]().
*   **vitepress-plugin-group-icons**: Enables the use of brand icons within code groups and markdown content using `groupIconVitePlugin` and `groupIconMdPlugin` [docs/.vitepress/config.ts:3-3](), [docs/.vitepress/config.ts:163-163](), [docs/.vitepress/config.ts:171-171]().
*   **Cloudflare Redirects**: Handles status code 301/302 redirects at the edge via `cloudflareRedirect`. This is used for vanity links like `/gh`, `/npm`, and `/sponsor` [docs/.vitepress/config.ts:150-162]().

### Deployment via Cloudflare

The site is deployed using the Cloudflare Wrangler CLI. The configuration in `docs/wrangler.jsonc` specifies the project name and build settings.

**Deployment Configuration Mapping**

| Concept | Code Entity / Value | Source |
| :--- | :--- | :--- |
| **Project Name** | `ccusage-guide` | [docs/wrangler.jsonc:2-2]() |
| **Compatibility Date** | `2025-07-21` | [docs/wrangler.jsonc:3-3]() |
| **Build Command** | `pnpm run build` | [docs/wrangler.jsonc:6-6]() |
| **Output Directory** | `.vitepress/dist/` | [docs/wrangler.jsonc:9-9]() |
| **Fallback Page** | `404-page` | [docs/wrangler.jsonc:10-10]() |

**System Entity Mapping**

```mermaid
graph LR
    subgraph "VitePress Config"
        NAV["themeConfig.nav"]
        SIDE["themeConfig.sidebar"]
        VITE["vite.plugins"]
    end

    subgraph "Wrangler Config"
        NAME["name: ccusage-guide"]
        ASSETS_DIR["assets.directory"]
    end

    NAV --> |"Defines"| TOP_LINKS["Header Navigation"]
    SIDE --> |"Defines"| GUIDE_STRUCTURE["/guide/ Sidebar"]
    VITE --> |"Includes"| REDIRECTS["cloudflareRedirect"]
    ASSETS_DIR --> |"Points to"| DIST[".vitepress/dist/"]
    NAME --> |"Identifies"| PROJECT["Cloudflare Pages Project"]
```
Sources: [docs/.vitepress/config.ts:33-112](), [docs/wrangler.jsonc:2-11]()

## Agent Source Guides

The most critical part of the documentation for users is the `docs/guide/{agent}/` section. Each supported agent has a dedicated guide explaining how `ccusage` interacts with its local data, including default data locations and environment variables for custom paths [docs/guide/antigravity/index.md:21-38](). These guides clarify how `ccusage` detects data for specific agents and maps their specific log formats to standard token metrics [docs/guide/all-reports.md:37-45]().

The documentation covers a wide range of agents including Claude Code, Codex, OpenCode, Amp, Droid, Codebuff, Hermes Agent, pi-agent, Goose, OpenClaw, Kilo, Kimi, Qwen, GitHub Copilot CLI, Antigravity, and Gemini CLI [docs/index.md:7-7](). The criteria for supporting a source is documented in the Source Support Q&A, focusing on the availability of local token accounting rather than text-based estimation [docs/guide/source-support-qa.md:3-6]().

For details, see [Agent Source Guides](#8.1).

Sources: [docs/.vitepress/config.ts:69-88](), [docs/guide/all-reports.md:37-45](), [docs/guide/antigravity/index.md:21-38](), [docs/guide/source-support-qa.md:1-58]()

---

# Page: Agent Source Guides

# Agent Source Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/guide/all-reports.md](docs/guide/all-reports.md)
- [docs/guide/amp/index.md](docs/guide/amp/index.md)
- [docs/guide/antigravity/index.md](docs/guide/antigravity/index.md)
- [docs/guide/claude/index.md](docs/guide/claude/index.md)
- [docs/guide/codex/index.md](docs/guide/codex/index.md)
- [docs/guide/copilot/index.md](docs/guide/copilot/index.md)
- [docs/guide/kimi/index.md](docs/guide/kimi/index.md)
- [docs/guide/opencode/index.md](docs/guide/opencode/index.md)
- [docs/guide/source-support-qa.md](docs/guide/source-support-qa.md)
- [nix/cargo-artifacts.nix](nix/cargo-artifacts.nix)

</details>



This section documents the per-agent documentation structure and the implementation details for specific agent adapters within `ccusage`. Each agent source guide provides end-users with details on data locations, environment variables, and reporting capabilities.

## Overview of Agent Guides

The documentation for each agent is located in `docs/guide/{agent}/index.md`. These pages serve as the technical manual for how `ccusage` interacts with specific AI coding assistants. Every guide typically covers:

1.  **Focused Views**: Commands specific to that agent (e.g., `ccusage codex daily`) [docs/guide/codex/index.md:11-20]().
2.  **Data Source**: Where the agent stores its logs and how `ccusage` discovers them [docs/guide/opencode/index.md:33-49]().
3.  **Calculations**: How raw logs (JSONL, SQLite, Protobuf, etc.) are transformed into token counts and costs [docs/guide/codex/index.md:46-54]().
4.  **Environment Variables**: Overrides for data directories (e.g., `CODEX_HOME`, `OPENCODE_DATA_DIR`, `ANTIGRAVITY_DATA_DIR`) [docs/guide/kimi/index.md:58-63](), [docs/guide/antigravity/index.md:31-33]().

### Implementation Pattern

All adapters follow a standardized Rust module structure within `rust/crates/ccusage/src/adapter/` (or `rust/adapters/` in the monorepo structure) [nix/cargo-artifacts.nix:54-64]().
*   `paths.rs`: Logic for discovering log files and handling environment variable overrides.
*   `loader.rs`: Logic for reading files from disk and converting them into internal `LoadedEntry` records.
*   `parser.rs`: Low-level parsing of agent-specific formats.
*   `report.rs`: Aggregation logic for grouping entries into daily, monthly, or session-based summaries.

Sources: [docs/guide/codex/index.md:11-54](), [docs/guide/opencode/index.md:33-49](), [nix/cargo-artifacts.nix:54-64]()

## Agent-Specific Technical Details

### Claude Code Adapter
Claude Code is the primary supported agent. It uses standard configuration directories and supports advanced features like billing blocks.
*   **Path Discovery**: Searches `~/.config/claude/projects/` and `~/.claude/projects/` [docs/guide/claude/index.md:27-30]().
*   **Retention**: Claude Code defaults to 30-day log retention, which impacts `ccusage` visibility [docs/guide/claude/index.md:33-37]().

### OpenAI Codex Adapter
The Codex adapter processes JSONL session logs and handles complex state transitions.
*   **Path Discovery**: It looks for `sessions/` and `archived_sessions/` under `CODEX_HOME` [docs/guide/codex/index.md:26-26]().
*   **Deduplication**: If a file exists in both active and archived directories, the active version is preferred to prevent double-counting [docs/guide/codex/index.md:26-26]().
*   **Token Deltas**: Codex logs cumulative totals in `payload.type === "token_count"`. The adapter calculates deltas for per-turn usage [docs/guide/codex/index.md:48-48]().
*   **Speed Pricing**: Supports `--speed auto|standard|fast` by reading `config.toml` for `service_tier` settings [docs/guide/codex/index.md:65-72]().

### Antigravity Adapter
Antigravity support is experimental due to its use of per-conversation SQLite databases and Protobuf blobs.
*   **Data Discovery**: Reads `~/.gemini/antigravity-cli/conversations/**/*.db` [docs/guide/antigravity/index.md:23-27]().
*   **Protobuf Decoding**: Decodes blobs using field numbers recovered from schema descriptors in the `agy` binary [docs/guide/antigravity/index.md:83-85]().
*   **Cost Calculation**: Since Antigravity is quota-based and doesn't store costs, `ccusage` uses `--mode calculate` to estimate API-equivalent costs [docs/guide/antigravity/index.md:63-73]().

### Kimi Adapter
The Kimi adapter supports both standard Kimi CLI and Kimi Code logs.
*   **Data Discovery**: Discovers `wire.jsonl` files under `~/.kimi/sessions/` or `~/.kimi-code/sessions/` [docs/guide/kimi/index.md:31-36]().
*   **Token Mapping**: Maps `input_other`, `output`, `input_cache_read`, and `input_cache_creation` [docs/guide/kimi/index.md:46-53]().

Sources: [docs/guide/claude/index.md:27-37](), [docs/guide/codex/index.md:26-72](), [docs/guide/antigravity/index.md:23-85](), [docs/guide/kimi/index.md:31-53]()

## Data Flow: From Agent Logs to Reports

The following diagram illustrates how an agent adapter (using Codex as an example) transforms local filesystem data into the unified reporting format used by the CLI.

### Adapter Data Processing Pipeline
```mermaid
graph TD
    subgraph "Filesystem (Natural Language Space)"
        A["CODEX_HOME (~/.codex)"]
        B["sessions/*.jsonl"]
        C["archived_sessions/*.jsonl"]
    end

    subgraph "Code Entity Space (rust/adapters/codex/)"
        D["paths::codex_usage_sources()"]
        E["paths::collect_deduped_codex_usage_files()"]
        F["loader::load_entries()"]
        G["parser::parse_event()"]
    end

    subgraph "Unified Engine"
        H["LoadedEntry"]
        I["UsageSummary"]
        J["ccusage_terminal::SimpleTable"]
    end

    A --> D
    D --> E
    B --> E
    C --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```
**Sources**: [docs/guide/codex/index.md:26-26](), [nix/cargo-artifacts.nix:54-64]()

## Adding a New Agent Guide

To add a new agent guide and ensure it appears in the documentation site:

1.  **Create Directory**: Create `docs/guide/{agent-name}/index.md`.
2.  **Define Standard Sections**:
    *   `# {Agent} Data Source` header.
    *   `## Focused Views` showing the CLI commands.
    *   `## Data Source` explaining the file structure.
    *   `## Environment Variables` table.
3.  **VitePress Sidebar**: Add the new link to the `themeConfig.sidebar` in `docs/.vitepress/config.ts` [docs/.vitepress/config.ts:70-88]().

### Logic Association Diagram
This diagram maps the documentation requirements to the internal Rust structures that fulfill them.

```mermaid
graph LR
    subgraph "Documentation (docs/guide/)"
        DOC_DIR["'Data Source' Section"]
        DOC_ENV["'Environment Variables' Section"]
        DOC_CALC["'What Gets Calculated' Section"]
    end

    subgraph "Rust Implementation (rust/adapters/)"
        R_PATHS["paths.rs / paths()"]
        R_LOAD["loader.rs / load_entries()"]
        R_PRICE["ccusage-core / PricingMap"]
    end

    DOC_DIR -.-> R_PATHS
    DOC_ENV -.-> R_PATHS
    DOC_CALC -.-> R_LOAD
    R_LOAD --> R_PRICE
```
**Sources**: [docs/.vitepress/config.ts:70-88](), [nix/cargo-artifacts.nix:54-64]()

## Supportability Criteria

`ccusage` only supports a coding agent when it can read local usage records with enough information to produce accurate reports [docs/guide/source-support-qa.md:3-4]().

| Criteria | Description |
| :--- | :--- |
| **Token Counts** | Per-message or per-turn input/output tokens [docs/guide/source-support-qa.md:11-12]() |
| **Model IDs** | Clear model identifiers for pricing resolution [docs/guide/source-support-qa.md:13-13]() |
| **Timestamps** | Required for date filtering and grouping [docs/guide/source-support-qa.md:14-14]() |
| **Stable Format** | JSONL, SQLite, or structured telemetry [docs/guide/source-support-qa.md:16-16]() |

**Unsupported Examples**:
*   **Grok CLI**: Local SQLite data lacks usable token accounting [docs/guide/source-support-qa.md:22-26]().
*   **Devin CLI**: Usage data resides in cloud services, not local logs [docs/guide/source-support-qa.md:28-32]().

**Previously Unsupported, Now Supported**:
*   **Antigravity CLI**: Initially rejected due to opaque Protobuf, now supported via schema recovery from the binary [docs/guide/source-support-qa.md:36-46]().

Sources: [docs/guide/source-support-qa.md:3-46]()

---

# Page: Contributing and Agent Skills

# Contributing and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/ast-grep/SKILL.md](.agents/skills/ast-grep/SKILL.md)
- [.agents/skills/skill-creator/SKILL.md](.agents/skills/skill-creator/SKILL.md)
- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/contribution.yml](.github/ISSUE_TEMPLATE/contribution.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/ccusage/AGENTS.md](apps/ccusage/AGENTS.md)
- [apps/ccusage/CLAUDE.md](apps/ccusage/CLAUDE.md)
- [apps/ccusage/eslint.config.js](apps/ccusage/eslint.config.js)

</details>



This page outlines the contribution lifecycle for `ccusage`, including the automated gatekeeper system for issues and pull requests, and the repository-local **Agent Skills** system that enables AI coding agents to navigate and modify the codebase safely.

## Contributor Gate and Approval

To maintain high quality and security, `ccusage` uses an automated "Contributor Gate" for all outside contributions. By default, issues and PRs from new contributors are auto-closed to provide maintainers a buffer to review reports on their own schedule [CONTRIBUTING.md:15-16](), [CONTRIBUTING.md:62-64]().

### The LGTM Workflow
Approval is managed via specific comment triggers from repository maintainers. This updates the `.github/APPROVED_CONTRIBUTORS` file which acts as the source of truth for the gatekeeper workflows [CONTRIBUTING.md:13-27](), [.github/APPROVED_CONTRIBUTORS:1-5]().

| Trigger | Capability | Effect |
| :--- | :--- | :--- |
| `lgtmi` | `issue` | Future issues from the user will stay open [CONTRIBUTING.md:23](). |
| `lgtm` | `pr` | Future issues AND pull requests from the user will stay open [CONTRIBUTING.md:24](). |

### Workflow Implementation
- **Approved List**: The file `.github/APPROVED_CONTRIBUTORS` stores handles and their respective capabilities (e.g., `pr` or `issue`) [.github/APPROVED_CONTRIBUTORS:7-34]().
- **Gate Logic**: Issues and PRs from unapproved users are automatically closed to manage maintainer bandwidth [CONTRIBUTING.md:62-69]().
- **Issue Quality**: Contributors are encouraged to use specific templates and state their case clearly before being approved [CONTRIBUTING.md:28-38](), [.github/ISSUE_TEMPLATE/bug.yml:1-45](), [.github/ISSUE_TEMPLATE/contribution.yml:1-37]().

### Contribution Approval Process

```mermaid
graph TD
    User["Contributor"] -- "Opens Issue/PR" --> Gate["Gatekeeper Workflow"]
    Gate -- "Check .github/APPROVED_CONTRIBUTORS" --> Auth{"Is Approved?"}
    Auth -- "No" --> Close["Auto-close with instructions"]
    Auth -- "Yes" --> StayOpen["Stay Open / CI Runs"]
    
    Maintainer["Maintainer"] -- "Comment 'lgtm' or 'lgtmi'" --> ApproveBot["Approve Contributor Workflow"]
    ApproveBot -- "Update file" --> ApprovedFile[".github/APPROVED_CONTRIBUTORS"]
    ApprovedFile -- "Triggers" --> Commit["chore: approve contributor"]
```
Sources: [CONTRIBUTING.md:13-27](), [.github/APPROVED_CONTRIBUTORS:1-34]()

## PR Workflow and Standards

Contributors should follow a strict commit and PR structure to ensure changes are revertible and well-documented. AI assistance is permitted, provided the contributor understands and can explain the change [CONTRIBUTING.md:5-12]().

1.  **Understand Your Change**: Contributors must be able to explain what their code does and how it interacts with the project [CONTRIBUTING.md:6-10]().
2.  **Performance Validation**: For logic changes, use the `profile` skill to compare performance [AGENTS.md:11]().
3.  **Fixing CI**: If CI fails, use the `fix-ci` skill to diagnose and push small follow-up commits [AGENTS.md:24]().
4.  **Pre-submission Checks**: Before opening a PR, contributors must run `just fmt`, `just typecheck`, and `just test` [CONTRIBUTING.md:44-51](), [AGENTS.md:51]().
5.  **Structural Search**: Use `ast-grep` for syntax-aware code searches (e.g., finding Rust patterns) rather than plain text search where appropriate [AGENTS.md:18](), [.agents/skills/ast-grep/SKILL.md:6-9]().

For details on local setup, see [Development Environment Setup](#9.1).

## Agent Skills System

The repository includes a specialized `.agents/skills/` directory. These are Markdown-based instructions with YAML frontmatter that AI coding agents use to understand repository-specific workflows [AGENTS.md:3-5](), [.agents/skills/skill-creator/SKILL.md:2-3]().

### Skill Structure
Each skill is located in `.agents/skills/<skill-name>/SKILL.md` and contains:
- **Frontmatter**: Name and a descriptive "trigger" used for discovery [.agents/skills/skill-creator/SKILL.md:27-36]().
- **Body**: Procedural instructions including commands, references, and validation steps [.agents/skills/skill-creator/SKILL.md:77-86]().
- **Line Budgets**: To ensure agents can process them, `SKILL.md` files should be under 160 lines [.agents/skills/skill-creator/SKILL.md:89-97]().
- **References**: Detailed APIs or checklists stored in a `references/` sub-directory [.agents/skills/skill-creator/SKILL.md:110-120]().

### Skill Discovery and Routing
Agents discover these skills via `AGENTS.md` files (such as `apps/ccusage/AGENTS.md`) which map specific tasks to skill files [apps/ccusage/AGENTS.md:5-10](). The root `AGENTS.md` serves as the primary routing list [AGENTS.md:5-24]().

### Skill Execution and Discovery Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["'Add a new agent source'"]
        Discovery["Discovery: AGENTS.md / Skill Routing"]
    end

    subgraph "Code Entity Space"
        SourceSkill[".agents/skills/agent-sources/SKILL.md"]
        RustAdapters["rust/adapters/"]
        CoreEngine["rust/crates/ccusage/"]
        DocsGuide["docs/guide/"]
    end

    UserPrompt --> Discovery
    Discovery -- "Matches task to" --> SourceSkill
    SourceSkill -- "Directs edits in" --> RustAdapters
    SourceSkill -- "Updates logic in" --> CoreEngine
    SourceSkill -- "Requires docs in" --> DocsGuide
```
Sources: [AGENTS.md:14-15](), [apps/ccusage/AGENTS.md:9](), [AGENTS.md:44-47]()

### Core Skills Overview
- **`tdd`**: Enforces strict Red-Green-Refactor cycles for logic changes [AGENTS.md:20]().
- **`skill-creator`**: Guides the creation of new skills, ensuring they follow the Nix-managed `.claude/skills` generation path via `agent-skills-nix` [.agents/skills/skill-creator/SKILL.md:8-25]().
- **`ast-grep`**: Structural code searches in Rust or TypeScript and AST-based migration verification [AGENTS.md:18](), [.agents/skills/ast-grep/SKILL.md:1-4]().
- **`rust-binary-size`**: Provides guidance on reducing executable bloat and managing dependency features [AGENTS.md:19]().
- **`agent-sources`**: Handles agent adapter log locations, token mappings, and CLI behavior [AGENTS.md:14]().

For a full directory of available skills, see [Agent Skills Reference](#9.2).

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/renovate.json](.github/renovate.json)
- [.gitleaks.toml](.gitleaks.toml)
- [.oxfmtrc.json](.oxfmtrc.json)
- [.oxlintrc.json](.oxlintrc.json)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [justfile](justfile)
- [nix/checks.nix](nix/checks.nix)
- [nix/dev-shell.nix](nix/dev-shell.nix)
- [nix/git-hooks.nix](nix/git-hooks.nix)
- [nix/oxlint-check.json](nix/oxlint-check.json)
- [rust-toolchain.toml](rust-toolchain.toml)
- [rust/crates/ccusage-core/src/models-dev-pricing.json](rust/crates/ccusage-core/src/models-dev-pricing.json)

</details>



This page provides technical details for setting up and maintaining the local development environment for `ccusage`. The repository uses a multi-layered environment strategy combining **Nix** for reproducible system dependencies, **pnpm** for Node.js workspace management, and **just** as the primary task runner.

## Core Environment: Nix & direnv

The development environment is defined via a Nix Flake [flake.nix:1-63](), which provides a consistent `devShell` across Linux and macOS systems.

### Dev Shell Configuration
The `devShells.default` is defined in [nix/dev-shell.nix:21-113](). It includes:
*   **Runtimes**: `nodejs`, `pnpm`, `bun`, and `rust-bin` (via `rust-toolchain.toml`) [nix/dev-shell.nix:29-37]().
*   **Rust Tooling**: `cargo-edit`, `cargo-insta`, `cargo-llvm-cov`, and `cargo-hawk` [nix/dev-shell.nix:34-40]().
*   **Linters/Formatters**: `oxlint`, `oxfmt`, `treefmt`, `clippy`, `actionlint`, `zizmor`, `gitleaks`, `statix`, `deadnix`, and `typos` [nix/dev-shell.nix:43-55]().
*   **Utilities**: `just`, `jq`, `gh`, `hyperfine`, `ast-grep`, `ripgrep`, `fd`, and `fzf` [nix/dev-shell.nix:53-66]().

### Automatic Activation
The repository uses `direnv` via `.envrc` [envrc:1-14]() to automatically load the Nix shell. It is configured to watch for changes in:
*   `flake.nix` and `flake.lock` [envrc:8-9]()
*   `rust-toolchain.toml` [envrc:10]()
*   The `nix/` directory [envrc:11]()
*   `pnpm-lock.yaml` and `pnpm-workspace.yaml` [envrc:2-3]()

### System-Specific Hooks
The `shellHook` [nix/dev-shell.nix:78-111]() performs runtime environment adjustments:
1.  **Linux Optimization**: Exports `RUSTFLAGS` to use the `mold` linker for faster Rust compilation [nix/dev-shell.nix:79-84]().
2.  **Dependency Management**: Automatically runs `just install` if `pnpm-lock.yaml` or tool-specific `bun.lock` files are newer than the local `.install-stamp` [nix/dev-shell.nix:92-105]().
3.  **Agent Skills**: Executes `syncAgentSkills` to update AI agent navigation metadata [nix/dev-shell.nix:107]().
4.  **Git Hooks**: Installs pre-commit hooks defined in `nix/git-hooks.nix` [nix/git-hooks.nix:1-130]() via the hook setup in [nix/dev-shell.nix:108]().

**Sources:** [nix/dev-shell.nix:1-113](), [.envrc:1-14](), [flake.nix:1-63](), [nix/git-hooks.nix:1-130]()

## Rust Toolchain and Build Integration

The Rust environment is pinned to a specific version via `rust-toolchain.toml`, which is consumed by both the Nix build system and local `cargo` commands.

### Toolchain Resolution
The Nix environment uses `rust-overlay` to resolve the toolchain file [nix/dev-shell.nix:17](). This ensures that the version of `rustc` used in the dev shell matches the one used by the `crane`-based build system defined in `nix/checks.nix` [nix/checks.nix:17-18](). The toolchain is currently pinned to `1.85.0` [rust-toolchain.toml:2]().

### Quality Checks
Rust-specific quality gates are integrated into the Nix check system:
*   **Clippy**: Runs with `--all-targets` and denies warnings [nix/checks.nix:36-46]().
*   **Cargo Hawk**: Checks for unnecessary `pub` items in the workspace [nix/checks.nix:51-62]().
*   **Formatting**: Uses `cargoFmt` to verify source style [nix/checks.nix:63-69]().
*   **Schema Drift**: A specialized check ensures `apps/ccusage/config-schema.json` is in sync with the Rust source by building the `generate-config-schema` binary [nix/checks.nix:73-117]().

**Sources:** [nix/checks.nix:1-187](), [rust-toolchain.toml:1-4](), [nix/dev-shell.nix:12-18]()

## Task Management via just

The `justfile` serves as the primary entry point for all development tasks, aggregating commands across the monorepo [justfile:1-17]().

### Common Recipes
*   **`just install`**: Installs JS dependencies for the root workspace and specialized Nix tools [justfile:23-37]().
*   **`just fmt`**: Formats the entire tree using `nix fmt` (which wraps `treefmt`) [justfile:59-60]().
*   **`just test`**: Runs the Rust workspace tests and Node.js tests in parallel [justfile:47-48]().
*   **`just schema`**: Regenerates the configuration schema from Rust source via `nix run .#generate-schema` [justfile:71-72]().
*   **`just update-litellm-pricing`**: Updates the pinned LiteLLM pricing snapshot [justfile:85-87]().

### Task Mapping
The following diagram maps high-level development goals to the underlying code entities and tools.

**Build and Maintenance Task Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Format All Code"]
        N2["Check Lint/Types"]
        N3["Sync JSON Schema"]
        N4["Run All Tests"]
    end

    subgraph "Code Entity Space"
        J_FMT["just fmt (nix fmt)"]
        J_TC["just typecheck (oxlint .)"]
        J_SCH["just schema (nix run .#generate-schema)"]
        J_TEST["just test (rust::test + test-node)"]
        
        RS_GEN["ccusage-config (bin generate-config-schema)"]
        JS_SCH_FILE["apps/ccusage/config-schema.json"]
        TS_TEST["apps/ccusage/src/cli.test.ts"]
    end

    N1 --> J_FMT
    N2 --> J_TC
    N3 --> J_SCH
    N4 --> J_TEST

    J_SCH --> RS_GEN
    RS_GEN -- "outputs to" --> JS_SCH_FILE
    J_TEST -- "executes" --> TS_TEST
```

**Sources:** [justfile:1-102](), [nix/checks.nix:73-85](), [.oxlintrc.json:1-17]()

## Git Hooks and Pre-push Validation

Git hooks are managed via `nix/git-hooks.nix` [nix/git-hooks.nix:1-130]() and installed automatically during the `devShell` `shellHook` [nix/dev-shell.nix:108]().

### Hook Logic Flow
The hooks ensure that only high-quality code is committed or pushed to the remote.

**Git Hook Execution Pipeline**
```mermaid
graph TD
    subgraph "Git Events"
        PRE_COMMIT["pre-commit hook"]
        PRE_PUSH["pre-push hook"]
    end

    subgraph "Validation Logic (nix/git-hooks.nix)"
        HOOK_TF["ccusage-treefmt (priority 10)"]
        HOOK_LEAKS_P["gitleaks-protect (priority 20)"]
        HOOK_CLIPPY["ccusage-clippy (pre-push)"]
        HOOK_TEST_N["node-test (pre-push)"]
        HOOK_TEST_C["cargo-test (pre-push)"]
    end

    subgraph "Tools and Runtimes"
        T_TF["treefmt (config.treefmt.build.wrapper)"]
        T_CARGO["cargo clippy/test"]
        T_NODE["node --test"]
    end

    PRE_COMMIT --> HOOK_TF
    PRE_COMMIT --> HOOK_LEAKS_P
    
    PRE_PUSH --> HOOK_CLIPPY
    PRE_PUSH --> HOOK_TEST_N
    PRE_PUSH --> HOOK_TEST_C

    HOOK_TF --> T_TF
    HOOK_CLIPPY --> T_CARGO
    HOOK_TEST_N --> T_NODE
    HOOK_TEST_C --> T_CARGO
```

### Hook Implementation
*   **pre-commit**: Runs `treefmt` via `ccusage-treefmt` [nix/git-hooks.nix:45-60]() with `--no-cache` to ensure safe parallel execution.
*   **pre-push**: Runs rigorous checks including `cargo clippy` [nix/git-hooks.nix:98-106](), `cargo test` [nix/git-hooks.nix:116-124](), and `node --test` for `cli.test.ts` and `compact.test.ts` [nix/git-hooks.nix:107-115]().
*   **Security**: `gitleaks` runs on both `pre-commit` (protect) [nix/git-hooks.nix:61-69]() and `pre-push` (detect) [nix/git-hooks.nix:79-88]().
*   **Configuration**: `renovate-config-validator` ensures Renovate configurations remain valid [nix/git-hooks.nix:31-44]().

**Sources:** [nix/git-hooks.nix:1-130](), [nix/dev-shell.nix:108](), [.gitleaks.toml:1-14]()

---

# Page: Agent Skills Reference

# Agent Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/ast-grep/SKILL.md](.agents/skills/ast-grep/SKILL.md)
- [.agents/skills/commit/SKILL.md](.agents/skills/commit/SKILL.md)
- [.agents/skills/create-pr/SKILL.md](.agents/skills/create-pr/SKILL.md)
- [.agents/skills/create-pr/references/ai-review.md](.agents/skills/create-pr/references/ai-review.md)
- [.agents/skills/create-pr/references/branch-and-commit.md](.agents/skills/create-pr/references/branch-and-commit.md)
- [.agents/skills/create-pr/references/ci.md](.agents/skills/create-pr/references/ci.md)
- [.agents/skills/create-pr/references/completion.md](.agents/skills/create-pr/references/completion.md)
- [.agents/skills/create-pr/references/gh-review.md](.agents/skills/create-pr/references/gh-review.md)
- [.agents/skills/create-pr/references/open-pr.md](.agents/skills/create-pr/references/open-pr.md)
- [.agents/skills/development/references/commands.md](.agents/skills/development/references/commands.md)
- [.agents/skills/fix-ci/SKILL.md](.agents/skills/fix-ci/SKILL.md)
- [.agents/skills/profile/references/rust.md](.agents/skills/profile/references/rust.md)
- [.agents/skills/rust-binary-size/SKILL.md](.agents/skills/rust-binary-size/SKILL.md)
- [.agents/skills/skill-creator/SKILL.md](.agents/skills/skill-creator/SKILL.md)
- [.agents/skills/tdd/SKILL.md](.agents/skills/tdd/SKILL.md)
- [apps/ccusage/CLAUDE.md](apps/ccusage/CLAUDE.md)
- [apps/ccusage/scripts/compare-pr-performance.bb](apps/ccusage/scripts/compare-pr-performance.bb)
- [apps/ccusage/scripts/compare-pr-performance_test.clj](apps/ccusage/scripts/compare-pr-performance_test.clj)
- [apps/ccusage/scripts/compare_pr_performance/benchmark.clj](apps/ccusage/scripts/compare_pr_performance/benchmark.clj)
- [apps/ccusage/scripts/compare_pr_performance/data.clj](apps/ccusage/scripts/compare_pr_performance/data.clj)
- [apps/ccusage/scripts/compare_pr_performance/main.clj](apps/ccusage/scripts/compare_pr_performance/main.clj)
- [docs/README.md](docs/README.md)
- [nix/agent-skills.nix](nix/agent-skills.nix)

</details>



The `ccusage` repository utilizes a repo-local "Agent Skills" system located in the `.agents/skills/` directory. These skills provide structured guidance, specialized workflows, and command sequences for AI agents (such as Claude Code or Codex) to ensure they follow project-specific conventions, testing patterns, and infrastructure requirements.

## Overview and Architecture

Agent skills are defined as Markdown files with YAML frontmatter. They bridge the gap between natural language instructions and the technical execution of tasks within the `ccusage` monorepo.

### Data Flow and Lifecycle
The skills are managed via Nix and synchronized to agent-specific configuration directories.

1.  **Source of Truth**: All skills reside in `.agents/skills/<skill-name>/SKILL.md` [ .agents/skills/skill-creator/SKILL.md:21-25 ]().
2.  **Generation**: The Nix dev-shell hook uses `nix/agent-skills.nix` to bundle these skills. The `.claude/skills` directory is generated by `agent-skills-nix` and must not be edited directly [ .agents/skills/skill-creator/SKILL.md:21-25 ]().
3.  **Discovery**: Agents discover skills via the `description` field in the frontmatter and the root `AGENTS.md` Skill Routing list [ .agents/skills/skill-creator/SKILL.md:16-16 ](), [ .agents/skills/skill-creator/SKILL.md:40-44 ]().

### Skill Structure
Each skill directory typically follows this layout:
*   `SKILL.md`: The entry point containing the purpose, triggers, and core procedural steps [ .agents/skills/skill-creator/SKILL.md:13-14 ]().
*   `references/*.md`: Detailed technical specifications, API references, or long checklists to keep the main skill file concise [ .agents/skills/skill-creator/SKILL.md:112-120 ]().
*   `scripts/`: Deterministic scripts for repeated operations [ .agents/skills/skill-creator/SKILL.md:15-15 ]().

**Skill Composition Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g., '/tdd fix bug')"]
        Description["Frontmatter 'description' field"]
    end

    subgraph "Code Entity Space"
        SkillMD[".agents/skills/SKILL.md"]
        RefMD[".agents/skills/references/*.md"]
        ClaudeDir[".claude/skills/ (Generated)"]
        NixWiring["nix/agent-skills.nix"]
    end

    UserPrompt -->|Triggers| Description
    Description -->|Points to| SkillMD
    SkillMD -->|Includes| RefMD
    NixWiring -->|Generates| ClaudeDir
    ClaudeDir -.->|Mirror of| SkillMD
```
Sources: [ .agents/skills/skill-creator/SKILL.md:3-3 ](), [ .agents/skills/skill-creator/SKILL.md:21-25 ]()

---

## Core Skills

### Development and Quality
*   **`skill-creator`**: Guides the creation and updating of these very skills. It enforces line budgets (e.g., `SKILL.md` < 160 lines) and YAML frontmatter standards [ .agents/skills/skill-creator/SKILL.md:3-3 ](), [ .agents/skills/skill-creator/SKILL.md:90-103 ]().
*   **`tdd`**: Implements strict "t-wada" style Red-Green-Refactor. It requires failing tests before any production code is written [ .agents/skills/tdd/SKILL.md:13-25 ]().
*   **`commit`**: Enforces Conventional Commits and atomic, revertible units. It explicitly forbids interactive commands like `git add -p`, favoring `git apply --cached -v <patch>` for precision [ .agents/skills/commit/SKILL.md:16-17 ](), [ .agents/skills/commit/SKILL.md:44-48 ]().
*   **`development`**: Provides repo-wide entry points via `just` recipes and standard `pnpm` start commands for the CLI [ .agents/skills/development/references/commands.md:3-12 ](), [ .agents/skills/development/references/commands.md:19-33 ]().
*   **`profile`**: Guides native CLI performance work, including branch-vs-main comparisons using `hyperfine` and `jq` for parity validation [ .agents/skills/profile/references/rust.md:1-56 ]().

### Automation and CI/CD
*   **`create-pr`**: Manages the full PR lifecycle, including requesting reviews from bots like `@coderabbitai` and `@cubic-dev-ai` [ .agents/skills/create-pr/SKILL.md:8-9 ]().
*   **`fix-ci`**: A diagnostic skill that uses the GitHub CLI (`gh`) to fetch failed logs and validate fixes locally before re-committing [ .agents/skills/fix-ci/SKILL.md:8-28 ]().

### Inspection and Specialized Tasks
*   **`ast-grep`**: Used for structural code searches when plain text `rg` is insufficient.
*   **`agent-sources`**: Specifically used for navigating Claude Code data directories, JSONL structures, and report behavior [ apps/ccusage/CLAUDE.md:9-9 ]().
*   **`rust-binary-size`**: Monitors and optimizes the footprint of the compiled Rust binary.
*   **`reduce-similarities`**: Detects duplicate Rust code to identify refactoring opportunities.
*   **`cmux-debug`**: Guides terminal debugging by capturing `cmux` pane output to verify responsive tables.
*   **`nushell`**: Used for executing or writing `.nu` scripts within the build and validation pipeline.

---

## Technical Implementation Detail

### Git Integration and Atomic Commits
The `commit` skill is critical for maintaining repository history. It instructs agents to analyze hunks and create patches to ensure each commit is a "revertible unit" [ .agents/skills/commit/SKILL.md:36-40 ]().

**Commit Workflow Diagram**
```mermaid
sequenceDiagram
    participant Agent
    participant Git as "git CLI"
    participant File as "Source Code"

    Agent->>Git: "git status --short"
    Agent->>Git: "git diff HEAD"
    Agent->>Agent: Identify revertable units (hunks)
    Agent->>Git: "git diff <file> > patch.diff"
    Agent->>Git: "git apply --cached -v patch.diff"
    Note over Git: Stages only specific hunks
    Agent->>Git: "git commit -m 'feat(scope): message'"
    Agent->>Git: "git show HEAD"
```
Sources: [ .agents/skills/commit/SKILL.md:18-24 ](), [ .agents/skills/commit/SKILL.md:37-42 ]()

### Performance Benchmarking (Profile Skill)
The `profile` skill leverages a specialized Babashka script `compare-pr-performance.bb` to automate performance regression testing. This script supports measuring both Rust binaries and the Node.js package wrapper [ apps/ccusage/scripts/compare-pr-performance.bb:1-18 ](), [ apps/ccusage/scripts/compare_pr_performance/main.clj:64-85 ]().

**Performance Comparison Logic**
```mermaid
graph TD
    subgraph "Benchmarking Tools"
        HF["hyperfine (Execution Time)"]
        Time["/usr/bin/time (Memory/RSS)"]
        BB["compare-pr-performance.bb"]
    end

    subgraph "Execution Targets"
        BaseBin["Base Binary (origin/main)"]
        HeadBin["Head Binary (PR Branch)"]
        PkgWrapper["apps/ccusage/src/cli.js"]
    end

    BB -->|Invokes| HF
    BB -->|Invokes| Time
    HF --> BaseBin
    HF --> HeadBin
    Time --> PkgWrapper
    BB -->|Generates| Report["Performance Comment (Markdown)"]
```
Sources: [ .agents/skills/profile/references/rust.md:43-46 ](), [ apps/ccusage/scripts/compare_pr_performance/benchmark.clj:21-38 ](), [ apps/ccusage/scripts/compare_pr_performance/main.clj:81-83 ]()

### Testing Integration
The `tdd` skill maps different runners based on the file type:
| Domain | Runner | Reference File |
| :--- | :--- | :--- |
| **Rust CLI** | `cargo test` | `.agents/skills/tdd/references/rust.md` |
| **TS Tooling** | `node --test` | `.agents/skills/tdd/references/node-test.md` |

Sources: [ .agents/skills/tdd/SKILL.md:15-18 ](), [ .agents/skills/tdd/SKILL.md:53-58 ]()

### Skill Summary Table

| Skill | Trigger Context | Primary Tools |
| :--- | :--- | :--- |
| `skill-creator` | Editing `.agents/skills` | `just fmt`, `fd`, `wc` |
| `tdd` | Implementing logic/fixing bugs | `cargo test`, `node --test` |
| `commit` | Saving changes | `git apply`, `git commit` |
| `create-pr` | Pushing for review | `gh pr create`, `git push` |
| `fix-ci` | GitHub Action failure | `gh run view --log-failed` |
| `profile` | Optimizing performance | `hyperfine`, `compare-pr-performance.bb` |
| `agent-sources` | Claude Code data structure | `rg`, `cat` |
| `development` | Repo-wide tasks | `just`, `pnpm` |

Sources: [ .agents/skills/skill-creator/SKILL.md:3-3 ](), [ .agents/skills/tdd/SKILL.md:2-3 ](), [ .agents/skills/commit/SKILL.md:2-3 ](), [ .agents/skills/fix-ci/SKILL.md:2-3 ](), [ .agents/skills/profile/references/rust.md:43-46 ](), [ apps/ccusage/CLAUDE.md:7-10 ](), [ .agents/skills/development/references/commands.md:3-12 ]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [apps/ccusage/README.md](apps/ccusage/README.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/adapters/common/src/lib.rs](rust/adapters/common/src/lib.rs)
- [rust/adapters/opencode/src/lib.rs](rust/adapters/opencode/src/lib.rs)
- [rust/adapters/opencode/src/loader.rs](rust/adapters/opencode/src/loader.rs)
- [rust/crates/ccusage-adapter-all/src/loader.rs](rust/crates/ccusage-adapter-all/src/loader.rs)
- [rust/crates/ccusage-core/src/date_utils.rs](rust/crates/ccusage-core/src/date_utils.rs)
- [rust/crates/ccusage-core/src/models-dev-pricing.json](rust/crates/ccusage-core/src/models-dev-pricing.json)
- [rust/crates/ccusage-core/src/summary.rs](rust/crates/ccusage-core/src/summary.rs)
- [rust/crates/ccusage-terminal/Cargo.toml](rust/crates/ccusage-terminal/Cargo.toml)
- [rust/crates/ccusage/Cargo.toml](rust/crates/ccusage/Cargo.toml)

</details>



This page defines codebase-specific terms, domain concepts, and technical abbreviations used throughout the `ccusage` repository. It serves as a reference for engineers to understand the mapping between high-level features and their implementation details.

## Domain Concepts

### Agent Adapter
A modular subsystem responsible for discovering, parsing, and normalizing usage logs from a specific AI coding agent (e.g., Claude Code, Codex, OpenCode, Amp).
*   **Implementation**: Adapters are implemented as independent crates or modules within the `rust/adapters/` directory or `rust/crates/ccusage/src/adapter/` [rust/crates/ccusage/Cargo.toml:18-35](). The `ccusage-adapter-all` crate serves as the primary aggregator for all supported sources [rust/crates/ccusage/Cargo.toml:18-18]().
*   **Data Flow**: Adapters locate log files (JSONL, SQLite, Protobuf, etc.) using path discovery logic and parse them into a `LoadedEntry` format within the `ccusage-core` domain.
*   **Sources**: [README.md:60-80](), [CLAUDE.md:44-47](), [rust/crates/ccusage/Cargo.toml:18-35]()

### Billing Block (5-hour window)
A specific cost calculation logic used by Claude Code where billing is aggregated into 5-hour "blocks". The `blocks` command visualizes these windows, including "burn rate" and active/gap status.
*   **Implementation**: The core logic resides in the `ccusage-core` crate, specifically handling `identify_session_blocks` and burn rate calculations.
*   **CLI Command**: Dispatched via the `blocks` subcommand in the main entry point [README.md:118-118]().
*   **Sources**: [README.md:118-118](), [CLAUDE.md:14-14]()

### Pricing Engine
The subsystem that resolves token costs for various models using a hierarchy of data sources: user overrides, LiteLLM snapshots, and `models.dev` fallbacks.
*   **Implementation**: Managed by the `PricingMap` struct in `ccusage-core`.
*   **Data Sources**:
    *   `litellm-pricing.json`: Embedded LiteLLM data [flake.nix:20-23]().
    *   `models-dev-pricing.json`: Snapshot of `models.dev` data for fallback models [rust/crates/ccusage-core/src/models-dev-pricing.json:1-10]().
*   **Sources**: [flake.nix:20-27](), [rust/crates/ccusage-core/src/models-dev-pricing.json:1-10]()

## Technical Terms & Abbreviations

### JSONL (JSON Lines)
The primary file format used by many agents (Claude Code, Codex, Amp, Copilot) to store usage logs. Each line is a valid JSON object representing one interaction or token usage event.
*   **Implementation**: Parsed efficiently using crates like `serde_json` and `memchr` for line detection in the Rust adapters [rust/crates/ccusage/Cargo.toml:41-41]().
*   **Sources**: [rust/crates/ccusage/Cargo.toml:41-41]()

### Native Package
Platform-specific npm packages (e.g., `@ccusage/ccusage-linux-x64`) that contain the pre-compiled Rust binary. The main `ccusage` package acts as a shim that selects and executes the correct native binary for the user's OS and CPU.
*   **Implementation**: Built using `crane` and `nix` to produce static binaries for Linux (musl) and dynamic for macOS [flake.nix:10-10](), [flake.nix:55-57]().
*   **Sources**: [flake.nix:10-10](), [flake.nix:55-57]()

### Skill
A markdown-based instruction file located in `.agents/skills/` that provides context and rules for AI coding agents (like Claude) when performing specific tasks in the repository.
*   **Sources**: [CLAUDE.md:5-25]()

### Terminal UI (TUI)
The responsive terminal output system implemented in the `ccusage-terminal` crate. It handles `SimpleTable` rendering, ANSI colors, and Unicode width calculations.
*   **Implementation**: Defined in `rust/crates/ccusage-terminal/Cargo.toml` [rust/crates/ccusage-terminal/Cargo.toml:2-2]().
*   **Sources**: [rust/crates/ccusage-terminal/Cargo.toml:2-9]()

## Architecture Diagrams

### From CLI Command to Code Entity
This diagram maps natural language CLI commands to the Rust crates and modules that handle them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserCmd["'ccusage claude daily'"]
    end

    subgraph "CodeEntitySpace"
        Main["rust/crates/ccusage/src/main.rs"]
        CliParser["ccusage-cli-parser"]
        CliDispatch["ccusage-cli"]
        
        subgraph "Adapters"
            ClaudeAdapter["ccusage-adapter-claude"]
            CommonAdapter["ccusage-adapter-common"]
        end
        
        subgraph "CoreEngine"
            Aggregator["ccusage-core::summary"]
            Pricing["ccusage-core::pricing"]
        end
        
        subgraph "Output"
            TUI["ccusage-terminal::SimpleTable"]
        end
    end

    UserCmd --> Main
    Main --> CliParser
    CliParser --> CliDispatch
    CliDispatch -- "claude" --> ClaudeAdapter
    ClaudeAdapter --> CommonAdapter
    CommonAdapter --> Aggregator
    Aggregator --> Pricing
    Aggregator --> TUI
```
**Sources**: [rust/crates/ccusage/Cargo.toml:18-39](), [CLAUDE.md:44-48]()

### Pricing Data Flow
How pricing information is sourced from external repositories and embedded into the Rust binary.

```mermaid
graph TD
    subgraph "ExternalSourceSpace"
        LiteLLMRepo["BerriAI/litellm (GitHub)"]
        ModelsDevRepo["anomalyco/models.dev (GitHub)"]
    end

    subgraph "BuildSystemSpace"
        NixFlake["flake.nix inputs"]
        BuildRs["rust/crates/ccusage/build.rs"]
    end

    subgraph "CodeEntitySpace"
        CoreCrate["ccusage-core"]
        ModelsDevJson["models-dev-pricing.json"]
        PricingMap["PricingMap struct"]
    end

    LiteLLMRepo --> NixFlake
    ModelsDevRepo --> NixFlake
    NixFlake --> BuildRs
    BuildRs -- "embeds" --> CoreCrate
    ModelsDevRepo -- "snapshot" --> ModelsDevJson
    CoreCrate --> PricingMap
    ModelsDevJson --> PricingMap
```
**Sources**: [flake.nix:20-27](), [rust/crates/ccusage/Cargo.toml:5-5](), [rust/crates/ccusage-core/src/models-dev-pricing.json:1-10]()

## Codebase Map

| Term | File Path / Pointer | Description |
| :--- | :--- | :--- |
| **Main Binary** | [rust/crates/ccusage/src/main.rs:9-10]() | The entry point for the compiled Rust executable. |
| **Pricing Data** | [rust/crates/ccusage-core/src/models-dev-pricing.json:1-10]() | Local snapshot of model costs for Kimi and others. |
| **Terminal Logic** | [rust/crates/ccusage-terminal/Cargo.toml:2-2]() | Crate responsible for rendering tables and ANSI output. |
| **Build Script** | [rust/crates/ccusage/Cargo.toml:5-5]() | Executes `build.rs` to prepare pricing data at compile time. |
| **Nix Entry** | [flake.nix:1-41]() | Defines the reproducible build environment and dependencies. |
| **Agent Skills** | [CLAUDE.md:5-25]() | Defines the routing for AI agents to specific task domains. |

**Sources**: [rust/crates/ccusage/Cargo.toml:1-42](), [flake.nix:1-64](), [CLAUDE.md:1-68]()