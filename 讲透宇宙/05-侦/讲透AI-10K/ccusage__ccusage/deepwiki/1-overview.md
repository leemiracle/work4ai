<!-- source: DeepWiki mcp.deepwiki.com · repo ccusage/ccusage · page 1 Overview · fetched 2026-11-19 -->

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

