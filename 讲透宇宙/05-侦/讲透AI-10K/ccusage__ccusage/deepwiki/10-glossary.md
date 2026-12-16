<!-- source: DeepWiki mcp.deepwiki.com · repo ccusage/ccusage · page 10 Glossary · fetched 2026-11-19 -->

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