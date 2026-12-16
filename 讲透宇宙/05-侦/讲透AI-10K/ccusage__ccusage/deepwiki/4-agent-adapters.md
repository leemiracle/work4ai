<!-- source: DeepWiki mcp.deepwiki.com · repo ccusage/ccusage · page 4 Agent Adapters · fetched 2026-11-19 -->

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

