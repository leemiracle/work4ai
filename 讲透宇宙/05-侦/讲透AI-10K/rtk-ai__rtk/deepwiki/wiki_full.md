# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/guide/resources/editions.md](docs/guide/resources/editions.md)
- [release-please-config.json](release-please-config.json)
- [src/cmds/dotnet/binlog.rs](src/cmds/dotnet/binlog.rs)
- [src/cmds/dotnet/dotnet_trx.rs](src/cmds/dotnet/dotnet_trx.rs)
- [src/core/pipeline_cmd.rs](src/core/pipeline_cmd.rs)

</details>



RTK (Rust Token Killer) is a high-performance command-line proxy designed to minimize LLM token consumption by 60–90% through intelligent output filtering, compression, and command redirection [README.md:45](), [CLAUDE.md:7-9](). This document provides a high-level overview of RTK's core purpose, architecture, distribution editions (`rtk`, `rtk-oss`, `rtk-proxy`), and value propositions.

Sources: [README.md:43-48](), [Cargo.toml:1-35]()

---

## 1.1. What is RTK?

RTK operates as a transparent wrapper around standard development tools (`git`, `cargo`, `npm`, `pytest`, etc.). When an AI coding agent or a developer invokes a command, RTK intercepts the raw execution stream, applies domain-specific filters to strip repetitive noise, preserves critical diagnostic signals (errors, warnings, summary counts), and returns a condensed output to the LLM context window.

For a comprehensive definition of RTK's mission and token optimization strategies, see [What is RTK?](#1.1).

Sources: [README.md:49-69](), [CLAUDE.md:7-9]()

---

## Editions and Packaging

RTK is distributed in three distinct editions, sharing a common hook core and command filter architecture while offering flexibility regarding licensing and deployment scope [README.md:96-135](), [docs/guide/resources/editions.md:8-17]().

```mermaid
flowchart TD
    Agent["AI_Coding_Agent"]

    subgraph Editions["Distribution_Editions"]
        direction LR
        Full["rtk<br/>(Apache-2.0 + BUSL-1.1)<br/>hooks · filters · engine"]
        OSS["rtk-oss<br/>(Apache-2.0 only)<br/>hooks · filters"]
    end

    Proxy["rtk-proxy<br/>(BUSL-1.1)<br/>Daemon API Traffic Compression"]

    Agent -->|"Command_Output"| Full
    Agent -->|"Command_Output"| OSS
    Agent -.->|"Provider_API_Traffic"| Proxy

    classDef apache stroke-width:2px,fill:none
    classDef busl stroke-width:2px,fill:none
    classDef mixed stroke-width:2px,fill:none
    classDef plain stroke-width:1px,fill:none
    class Full mixed
    class OSS apache
    class Proxy busl
    class Agent plain
    style Editions fill:none,stroke-dasharray:4 4
```

*   **`rtk`**: The default binary bundling the Apache-2.0 hook core, command filter modules, and the BUSL-1.1 `rtk-engine` compression core (`engine/`) [Cargo.toml:1-48](), [docs/guide/resources/editions.md:14]().
*   **`rtk-oss`**: An Apache-2.0-only edition compiled with `--no-default-features`, excluding the proprietary `rtk-engine` dependency while maintaining full command filtering and hook rewriting capabilities [Cargo.toml:45-48](), [docs/guide/resources/editions.md:15]().
*   **`rtk-proxy`**: A standalone daemon residing in `proxy/` that intercepts provider API traffic to align prompt caches and compress payloads, decoupled from the core CLI to eliminate heavy runtime dependencies (`tokio`, `axum`) from the startup path [CLAUDE.md:105-111](), [docs/guide/resources/editions.md:16]().

Sources: [README.md:96-135](), [Cargo.toml:1-48](), [docs/guide/resources/editions.md:8-43]()

---

## 1.2. Key Features

RTK provides native support for over 100 development commands organized into ecosystem modules under `src/cmds/` [src/main.rs:3](), [CLAUDE.md:77](). Major subsystems include:
*   **TOML Filter Engine**: Declarative output filtering configurations supporting project-local, user-global, and built-in rules [src/filters/]().
*   **Recall and Tee Store**: Content-addressed SQLite storage (`src/core/retriever.rs`, `src/core/tee.rs`) enabling output caching and retrieval (`rtk recall`) [CHANGELOG.md:15-18]().
*   **SQLite Tracking Database**: Persistent metrics collection (`src/core/tracking.rs`) tracking token usage and cost estimations via `bytes / 4` heuristics [README.md:76](), [CLAUDE.md:7-9]().
*   **Pipeline Engine**: Declarative compression pipelines (`engine/`) [Cargo.toml:1-4]().
*   **Hook-Based Agent Integration**: Automated command rewriting across AI coding agents via `rtk init` [README.md:148-149](), [src/hooks/]().

For detailed feature documentation, see [Key Features](#1.2).

Sources: [src/main.rs:3](), [README.md:76](), [CLAUDE.md:7-9](), [CHANGELOG.md:15-18](), [src/core/tracking.rs]()

---

## 1.3. Architecture Overview

RTK is structured around a high-performance proxy architecture. It maintains a strict startup execution budget (<10ms) by avoiding asynchronous runtimes in the CLI binary and executing synchronously [CLAUDE.md:138]().

### Proxy Interception and Command Lifecycle

The system bridges Natural Language interactions from AI coding agents to precise Code Entity execution paths within the Rust workspace:

```mermaid
graph LR
    subgraph Natural_Language_Space
        Agent["AI_Coding_Agent<br/>(Claude Code, Cursor, Pi)"]
    end

    subgraph Code_Entity_Space
        Hook["Shell_Hook_Registry<br/>(~/.zshrc / hooks/)"]
        Main["rtk::entry()<br/>(src/main.rs)"]
        Runner["runner::execute_command<br/>(src/core/runner.rs)"]
        Parser["OutputParser_Framework<br/>(src/parser/)"]
        Guard["guard::never_worse<br/>(src/core/guard.rs)"]
        Tracking["tracking::record_execution<br/>(src/core/tracking.rs)"]
        DB["SQLite_Store<br/>(rtk.db)"]
    end

    Agent -->|"Executes_Command<br/>(`git status`)"| Hook
    Hook -->|"Rewrites_Command<br/>(`rtk git status`)"| Main
    Main -->|"Dispatches_Module<br/>(src/cmds/git/)"| Runner
    Runner -->|"Spawns_Child_Process<br/>(Std::process::Command)"| Parser
    Parser -->|"Filters_Output<br/>(FilterLevel)"| Guard
    Guard -->|"Guarantees_Size_Bounds<br/>(Filtered <= Raw)"| Tracking
    Tracking -->|"Persists_Metrics<br/>(bytes / 4)"| DB
    Tracking -->|"Returns_Optimized_Stdout"| Agent
```

### Workspace Organization
The repository is organized into modular workspace members and core directories:
*   `src/`: Main CLI crate containing command modules (`src/cmds/`), core filtering routines (`src/core/`), and hook installers (`src/hooks/`) [Cargo.toml:21]().
*   `engine/`: BUSL-1.1 licensed pure compression core (`rtk-engine`) [Cargo.toml:1-4]().
*   `proxy/`: Separate workspace daemon (`rtk-proxy`) for intercepting provider API traffic [CLAUDE.md:105-111]().
*   `text/`: Localized documentation and resources (`rtk-text`) [Cargo.toml:21]().
*   `plugin/`: Extensibility plugin harness (`rtk-plugin`) [Cargo.toml:21]().

For a detailed breakdown of the proxy pattern, command routing sequence, and module layout, see [Architecture Overview](#1.3).

Sources: [Cargo.toml:20-54](), [src/main.rs:1-3](), [src/core/runner.rs](), [src/core/guard.rs](), [src/core/tracking.rs](), [CLAUDE.md:105-141]()

---

# Page: What is RTK?

# What is RTK?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [README_es.md](README_es.md)
- [README_fr.md](README_fr.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pt.md](README_pt.md)
- [README_zh.md](README_zh.md)

</details>



RTK (Rust Token Killer) is a high-performance command-line proxy that reduces LLM token consumption by 60-90% through intelligent output filtering and compression. It wraps standard developer tools (e.g., `git`, `npm`, `cargo`, `docker`, `pytest`) and transforms verbose, human-readable outputs into compact, LLM-optimized formats while strictly preserving process exit codes for toolchain compatibility.

- **Binary**: `rtk`
- **Version**: 0.28.2 [README.md:11-11]()
- **Language**: Rust 2021 Edition (v1.91+)
- **Entry point**: [src/main.rs:1-3]()
- **License**: Apache-2.0 and BUSL-1.1 [README.md:14-14]()
- **Homepage**: [https://www.rtk-ai.app](https://www.rtk-ai.app) [README.md:20-20]()

**Name collision warning**: A different `rtk` project (Rust Type Kit) exists on crates.io. Verify correct installation: `rtk gain` should display token savings statistics, not "command not found" [CLAUDE.md:11-23](), [INSTALL.md:15-25]().

Sources: [README.md:1-46](), [CLAUDE.md:1-23](), [INSTALL.md:1-33]()

---

## Core Mission

RTK's core mission is to solve the "Token Bloat" problem in AI-assisted development by acting as an intelligent command-line proxy. By filtering command outputs before they enter the LLM's context window, RTK extends effective context lengths, reduces API latency, and lowers operational costs.

**Key Design Principles**:
- **Single Responsibility**: Each module in `src/cmds/` handles one command type or ecosystem [CLAUDE.md:70-71]().
- **Minimal Overhead**: Targets <10ms startup and proxy overhead per command [README.md:45-45]().
- **Exit Code Preservation**: Uses `std::process::exit(code)` to maintain CI/CD and agent reliability [CLAUDE.md:139-139]().
- **Fail-Safe Fallback**: If a filter fails, RTK falls back to the original raw command output (`run_fallback`) to ensure zero data loss [CLAUDE.md:137-137]().
- **Transparent Integration**: Intercepts shell commands via hooks and automatic command rewriting [README.md:51-52]().

Sources: [README.md:45-52](), [CLAUDE.md:68-141]()

---

## The Token Consumption Problem

Standard developer tools produce verbose outputs containing boilerplate, progress bars, and repetitive information. A typical session with an agent like Claude Code can generate massive token overhead from raw command outputs alone.

Title: Token Flow Comparison (Natural Language to Code Entity Space)
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Raw["RawCommandOutput<br/>~2000 tokens"]
        LLM1["LLMContextWindow"]
        Raw -->|"High Cost / Noise"| LLM1
    end
    
    subgraph "CodeEntitySpace"
        Raw2["RawCommandOutput<br/>~2000 tokens"]
        Filter["src/core/filter.rs::<br/>FilterLevel::Aggressive"]
        Tracker["src/core/tracking.rs::<br/>TimedExecution::track()"]
        Compact["CompactOutput<br/>~200 tokens"]
        LLM2["LLMContextWindow"]
        Raw2 --> Filter
        Filter --> Tracker
        Tracker -->|"60-90% Reduction"| Compact
        Compact --> LLM2
    end
```
Sources: [README_fr.md:131-135](), [src/core/tracking.rs:1-50]()

**Token Savings Benchmarks** (based on common operations):

| Operation | What RTK does to the output | Bash Output Reduction |
|-----------|-----------------------------|-----------------------|
| `ls` / `tree` | Tree format with file counts instead of one line per entry | ~80% [README.md:55-55]() |
| `cat` / `read` | Smart file reading: signatures and structure over full bodies | ~74% (aggressive mode) [README.md:56-56]() |
| `grep` / `rg` | Truncates long lines, groups matches by file | ~70% [README.md:57-57]() |
| `git status` | Compact stat format, grouped by state | ~80% [README.md:59-59]() |
| `cargo test` / `npm test` | Failures only, passing tests collapsed to a count | ~90% [README.md:63-63]() |
| `ruff check` | Grouped by rule and file | ~80% [README.md:64-64]() |
| `pytest` | Failures only, traceback trimmed | ~90% [README.md:66-66]() |
| `go test` | NDJSON parsed, failures only | ~90% [README.md:67-67]() |

RTK estimates token counts as `bytes / 4` (implemented in `src/core/tracking.rs`). Percentages are reliable while absolute token numbers are approximate [README.md:76-76]().

Sources: [README.md:49-78](), [src/core/tracking.rs:1-100]()

---

## How RTK Works: The Proxy Pattern

RTK operates as a command-line proxy. The `src/main.rs` entry point routes CLI commands via a `Clap` derived `Commands` enum to specialized modules in `src/cmds/*/`.

Title: RTK Execution Lifecycle (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAction["User or AI Agent Tool Execution"] --> ShellCmd{Shell Command:<br/>`git status`}
    end

    subgraph "CodeEntitySpace"
        ShellCmd --> Hook[rtk hook claude]
        Hook --> ClapParser[src/main.rs::<br/>Commands enum & Clap Parser]
        ClapParser --> Router[src/cmds/git/mod.rs::<br/>run()]
        Router --> Executor[src/core/shell.rs::<br/>execute_command()]
        Executor --> ChildProc[Child Process Execution]
        ChildProc --> Capture[Captured Stream Output]
        Capture --> CmdFilter[src/cmds/git/status.rs::<br/>format_status_output()]
        CmdFilter --> Tracker[src/core/tracking.rs::<br/>TimedExecution::track()]
        Tracker --> SqliteStore[rtk_tracking.db<br/>SQLite Store]
    end

    subgraph "OutputSpace"
        CmdFilter --> FinalOutput[Filtered Output Printed to stdout]
    end
```
Sources: [CLAUDE.md:68-70](), [src/main.rs:1-3](), [src/core/shell.rs:1-50](), [src/core/tracking.rs:1-80]()

**Key Code Components**:

| Component | Path | Role |
|-----------|------|------|
| `Commands` Enum | [src/main.rs:3]() | Central registry of all supported command modules routed via Clap. |
| `execute_command` | [src/core/shell.rs]() | Spawns child processes using `std::process::Command` and captures streams. |
| `OutputParser` | [src/parser/mod.rs]() | Shared framework for parsing JSON/NDJSON from test runners and tools. |
| `track()` | [src/core/tracking.rs]() | Persists token metrics (`bytes / 4`) to SQLite. |
| `TimedExecution` | [src/core/tracking.rs]() | Measures wall-clock execution time for analytics. |

Sources: [src/main.rs:1-3](), [src/core/shell.rs:1-100](), [src/core/tracking.rs:1-150]()

---

## Primary Use Case: AI Agent Integration

RTK integrates seamlessly with AI coding assistants (such as Claude Code, Cursor, and Gemini CLI) through hooks and automatic command rewriting.

Title: Hook Interception Workflow
```mermaid
sequenceDiagram
    participant Agent as "AI Agent (e.g. Claude Code)"
    participant Hook as "rtk hook claude"
    participant RTK_Rewrite as "rtk rewrite"
    participant RTK_Binary as "rtk binary (src/main.rs)"
    participant Tool as "Original Tool (e.g. git)"

    Agent->>Hook: "PreToolUse: git status"
    Hook->>RTK_Rewrite: "rtk rewrite 'git status'"
    Note over RTK_Rewrite: Rewrites command based on rules in src/discover/
    RTK_Rewrite-->>Hook: "Rewritten: rtk git status"
    Hook->>Agent: "updatedInput: rtk git status"
    Agent->>RTK_Binary: "Execute: rtk git status"
    RTK_Binary->>Tool: "Execute: git status"
    Tool-->>RTK_Binary: "Raw Output (~2000 bytes)"
    RTK_Binary->>RTK_Binary: "Apply Filtering & Never Worse Guard"
    RTK_Binary-->>Agent: "Filtered Output (~200 bytes)"
```
Sources: [INSTALL.md:122-152](), [src/main.rs:1-3]()

**Supported Integration Targets**:
- **Claude Code**: Native support via `rtk init -g` [INSTALL.md:114-118]().
- **Cursor / Windsurf / Cline / Trae**: Supported via `--agent` flags [INSTALL.md:118-121]().
- **Gemini / Codex / Antigravity / Pi / Hermes**: Supported via specific agent init flags [README.md:131-145]().

Sources: [INSTALL.md:110-155](), [README.md:130-145]()

---

## Token Reduction Strategies

RTK employs multiple distinct strategies across its modules to achieve high compression:

1. **Intelligent Filtering**: Removes noise, comments, excessive whitespace, and boilerplate [README.md:45-57]().
2. **Stats Extraction**: Replaces verbose item lists with concise summary statistics (e.g., `git status`) [README.md:59-59]().
3. **Failure Focus**: In test runners (`vitest`, `pytest`, `cargo test`), passing tests are collapsed into a single counter while failure stacks are retained [README.md:63-66]().
4. **Deduplication**: Collapses repeated log lines into single entries with frequency counters [README.md:46-46]().
5. **Language-Aware Code Stripping**: Strips function bodies to show signatures using `FilterLevel::Aggressive` in `read.rs` [README.md:56-56]().
6. **JSON/NDJSON Parsing**: Streams structured output and extracts relevant fields (used in Go, JavaScript, and Python tools) [README.md:64-67]().

Sources: [README.md:45-68](), [src/core/filter.rs:1-50]()

---

## Analytics and Economics

RTK includes a local analytics engine to track savings and performance metrics. Users can run `rtk gain` to view token reductions.

**Key Metrics Tracked**:
- **Input Tokens**: Estimated as `bytes / 4` from raw command output [CLAUDE.md:7-8](), [src/core/tracking.rs:1-50]().
- **Output Tokens**: Estimated as `bytes / 4` from filtered output [CLAUDE.md:7-8](), [src/core/tracking.rs:1-50]().
- **Savings %**: Calculated as `(1 - output/input) * 100` (representing bash output reduction).
- **History**: `rtk gain --history` allows reviewing past command performance [CLAUDE.md:96-98]().
- **SQLite Database**: Metrics are stored in `rtk_tracking.db` via `src/core/tracking.rs`.

Sources: [CLAUDE.md:7-23](), [src/core/tracking.rs:1-120]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/guide/getting-started/configuration.md](docs/guide/getting-started/configuration.md)
- [docs/usage/FEATURES.md](docs/usage/FEATURES.md)
- [src/core/config.rs](src/core/config.rs)
- [src/discover/fish_script.rs](src/discover/fish_script.rs)
- [tests/fish_wrap_test.rs](tests/fish_wrap_test.rs)

</details>



This page details RTK's core technical subsystems, architecture, and token optimization mechanisms that achieve 60-90% bash output reduction. For a high-level architectural overview, see [1.3 Architecture Overview](). For installation instructions, see [2. Getting Started]().

---

## 1. Transparent Hook Integration and Command Rewrite System

RTK intercepts shell commands transparently before they reach underlying system binaries or agent execution loops. The integration is driven by agent hooks that delegate raw command strings to `rtk rewrite`, classifying them through rule tables and routing them to specialized filters [README.md:51-69]().

Title: "Natural Language to Code Entity Mapping for Command Interception"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserCmd["User or LLM Agent Command<br/>(e.g., 'git status')"]
    end
    
    subgraph "Shell_Hook_Layer"
        Hook["PreToolUse Hook JSON Payload<br/>(settings.json)"]
        Delegator["rtk-rewrite.sh<br/>Thin Delegator Script"]
    end
    
    subgraph "Code_Entity_Space"
        Main["src/main.rs<br/>Commands::Rewrite"]
        Registry["src/discover/registry.rs<br/>classify_command()"]
        Rules["src/discover/rules.rs<br/>RULES / PATTERNS"]
        Executor["src/core/runner.rs<br/>run_filtered()"]
    end
    
    UserCmd --> Hook
    Hook --> Delegator
    Delegator --> Main
    Main --> Registry
    Registry --> Rules
    Rules -->|"Classification::Match"| Executor
    Rules -->|"Classification::Passthrough"| Executor
```

**Implementation Details:**
- **Thin Delegator**: Hooks invoke a shell wrapper that passes tool input to the RTK binary without adding noticeable execution overhead (`<10ms` startup budget) [README.md:45-45]().
- **Classification Engine**: `src/discover/registry.rs` inspects command prefixes and arguments, matching them against declarative regex patterns defined in `src/discover/rules.rs`.
- **Fish Script Wrapping**: Complex control structures in shell scripts are intercepted and wrapped via `src/discover/fish_script.rs` (`try_wrap`) to ensure safe execution under host shells [src/discover/fish_script.rs:1-49]().

Sources: [README.md:45-69](), [src/discover/registry.rs:1-150](), [src/discover/rules.rs:1-118](), [src/discover/fish_script.rs:1-49]()

---

## 2. Multi-Tool Support (100+ Command Integrations)

RTK features over 100 specialized command integrations spanning version control systems, build tools, test runners, linters, and cloud CLIs [README.md:45-69](). 

Title: "Ecosystem Command Dispatch Architecture"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        CLIInput["CLI Input Arguments<br/>(e.g., 'rtk cargo test')"]
    end
    
    subgraph "Code_Entity_Space"
        MainRs["src/main.rs<br/>Commands Enum & Clap Parser"]
        GitMod["src/cmds/git/<br/>git.rs"]
        CargoMod["src/cmds/rust/<br/>cargo.rs"]
        PytestMod["src/cmds/python/<br/>pytest_mod.rs"]
        Fallback["run_fallback()<br/>Passthrough Execution"]
    end
    
    CLIInput --> MainRs
    MainRs -->|"git"| GitMod
    MainRs -->|"cargo"| CargoMod
    MainRs -->|"pytest"| PytestMod
    MainRs -->|"Unknown Command"| Fallback
```

**Key Ecosystem Modules:**
- **Rust (`src/cmds/rust/`)**: Groups diagnostics from cargo build, test, clippy, and check into concise, deduplicated output structures [CLAUDE.md:77-78]().
- **JavaScript/TypeScript (`src/cmds/js/`)**: Optimizes output for Vitest, Playwright, PNPM, tsc, and lint tools [docs/usage/FEATURES.md:21-38]().
- **Python (`src/cmds/python/`)**: Streamlines pytest traceback inspection, ruff linter reporting, and mypy type checking [docs/usage/FEATURES.md:21-38]().
- **VCS (`src/cmds/git/`)**: Condenses `git status`, `git diff`, and `git log` to eliminate verbose structural boilerplate [README.md:55-62]().

Sources: [README.md:51-69](), [CLAUDE.md:67-78](), [docs/usage/FEATURES.md:21-38]()

---

## 3. SQLite Tracking and Metrics Engine

RTK records execution metrics for every command invocation in a local SQLite database [CLAUDE.md:67-70](). This data powers historical audits and token savings computations.

Title: "SQLite Tracking Data Pipeline"
```mermaid
graph LR
    subgraph "Execution_Flow"
        Start["TimedExecution::start()<br/>src/core/tracking.rs"]
        Execute["Child Process Execution"]
        Record["TimedExecution::record()<br/>INSERT INTO commands"]
    end
    
    subgraph "Persistence_Layer"
        DB[("history.db<br/>SQLite Database")]
    end
    
    subgraph "Analytics_Layer"
        Gain["rtk gain<br/>src/analytics/gain.rs"]
        Econ["cc_economics.rs<br/>Cost & Savings Analysis"]
    end
    
    Start --> Execute
    Execute --> Record
    Record --> DB
    DB --> Gain
    DB --> Econ
```

**Implementation Details:**
- **Token Estimation**: Tokens are estimated via a lightweight heuristic (`bytes / 4`) since RTK embeds no heavyweight tokenizer, maintaining the `<10ms` execution ceiling [README.md:76-76]().
- **Schema Design**: Tables track command strings, execution duration, input/output byte counts, parse failures, and hook decisions [CLAUDE.md:67-70]().
- **Data Retention**: Configurable historical retention windows (defaulting to 90 days) ensure automated database cleanup [docs/guide/getting-started/configuration.md:25-29]().

Sources: [README.md:76-76](), [CLAUDE.md:67-70](), [docs/guide/getting-started/configuration.md:25-29]()

---

## 4. Declarative TOML Filter Engine

Custom and built-in text filtering rules are managed through a hierarchical TOML configuration system [docs/guide/getting-started/configuration.md:25-64]().

Title: "TOML Filter Lookup Chain"
```mermaid
graph TD
    A[Command Execution] --> B{Resolve Filter};
    B --> C{Project Config<br/>(project/config.toml)};
    C -- Not Found --> D{User Global Config<br/>(~/.config/rtk/config.toml)};
    D -- Not Found --> E{Built-in Filters<br/>(src/filters/)};
    E -- Not Found --> F[Passthrough Raw Output];
    C -- Found --> G[Apply Project Rule];
    D -- Found --> H[Apply User Rule];
    E -- Found --> I[Apply Built-in Rule];
    G --> J[Optimized Output Stream];
    H --> J;
    I --> J;
```

**Key Aspects:**
- **Lookup Hierarchy**: Resolves filters sequentially from project-local configuration to user-global settings and fallback built-ins.
- **Trust Model & Safety**: Enforces verification rules on custom filters to prevent execution of unverified parsing logic.
- **Debugging Support**: Enabled via the `RTK_TOML_DEBUG` environment variable to trace filter matching and transformations.

Sources: [docs/guide/getting-started/configuration.md:25-64](), [src/core/config.rs:1-35]()

---

## 5. Recall, Tee, and Retriever Store

When command outputs are truncated or filtered, RTK preserves the full original output in a content-addressed store, providing a recovery hash in the output footer [docs/guide/getting-started/configuration.md:103-128]().

Title: "Recall Store Recovery Mechanism"
```mermaid
graph TD
    A[Command Output] --> B{Filtered or Truncated?};
    B -- Yes --> C[Store Raw BLOB<br/>src/core/retriever.rs];
    C --> D[Generate Content Hash];
    D --> E[Print Footer:<br/>rtk recall hash];
    B -- No --> F[Output Unmodified];
    
    subgraph "Storage_Backends"
        SQLiteStore[("recall.db<br/>(SQLite Mode)")]
        TeeFiles["~/.local/share/rtk/tee/<br/>(Legacy Tee Mode)"]
    end
    
    C --> SQLiteStore;
    C --> TeeFiles;
    
    G["rtk recall <hash>"] --> H{Query Store};
    H --> SQLiteStore;
    H --> TeeFiles;
    H --> I[Print Full Stored Output];
```

**Storage Modes:**
- **SQLite Mode**: Default content-addressed BLOB store with gzip compression, FIFO capacity caps, and age eviction [docs/guide/getting-started/configuration.md:41-47]().
- **Tee Mode**: Legacy file-based rotation mode storing raw outputs in dedicated filesystem directories [docs/guide/getting-started/configuration.md:48-51]().
- **Disabled Mode**: Disables all output capture functionality for restricted environments [docs/guide/getting-started/configuration.md:42-42]().

Sources: [docs/guide/getting-started/configuration.md:41-51](), [docs/guide/getting-started/configuration.md:103-128]()

---

## 6. Pipeline Engine (`rtk-engine`)

The `engine/` workspace crate provides a declarative pipeline processing framework configured via `pipeline.toml` [README.md:100-138]().

**Core Capabilities:**
- **Compression Methods**: Implements modular compression algorithms including JSON minimization, ANSI stripping, deduplication, and markdown slimming located in `engine/src/methods/` [README.md:100-138]().
- **Composability**: Chains multiple transformation rules and evaluation judges into unified compression pipelines.

Sources: [README.md:100-138](), [CLAUDE.md:105-124]()

---

## 7. Exit Code Preservation and Output Guards

RTK maintains strict behavioral fidelity with underlying shell commands to prevent breaking agent control loops.

- **Exit Code Fidelity**: Captures `std::process::ExitStatus` from child processes and propagates exit codes accurately via `std::process::exit` [CLAUDE.md:139-139]().
- **Output Guard (`never_worse`)**: Internal validation guards ensure that if a filter accidentally produces output larger than the raw stream, the raw output is emitted instead.

Sources: [CLAUDE.md:135-141]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/contributing/ARCHITECTURE.md](docs/contributing/ARCHITECTURE.md)
- [docs/contributing/CODING_PRACTICES.md](docs/contributing/CODING_PRACTICES.md)
- [docs/guide/resources/editions.md](docs/guide/resources/editions.md)
- [release-please-config.json](release-please-config.json)
- [src/cmds/README.md](src/cmds/README.md)
- [src/cmds/dotnet/binlog.rs](src/cmds/dotnet/binlog.rs)
- [src/cmds/dotnet/dotnet_trx.rs](src/cmds/dotnet/dotnet_trx.rs)
- [src/cmds/git/README.md](src/cmds/git/README.md)
- [src/core/README.md](src/core/README.md)
- [src/core/arg_tokenizer/differential.rs](src/core/arg_tokenizer/differential.rs)
- [src/core/arg_tokenizer/frozen.rs](src/core/arg_tokenizer/frozen.rs)
- [src/core/pipeline_cmd.rs](src/core/pipeline_cmd.rs)

</details>



## Purpose and Scope

This page provides a comprehensive technical overview of RTK's system architecture, detailing how commands flow from shell interception through execution, parsing, filtering, guarding, and metric tracking. It covers the multi-crate workspace layout, module organization, execution lifecycle, and core subsystems.

RTK operates as a high-performance CLI proxy designed to minimize LLM token consumption by intercepting system outputs and applying intelligent compression before they reach the agent or LLM context [CONTRIBUTING.md:16-18]().

## Workspace Layout and Module Organization

RTK is structured as a Cargo workspace containing multiple crates and specialized directories, separating core logic, compression engines, plugins, text utilities, and the separate proxy daemon [Cargo.toml:21]().

### Workspace Structure Diagram

```mermaid
graph TB
    subgraph RootWorkspace["Cargo Workspace (Cargo.toml)"]
        CliCrate["rtk CLI Crate<br/>Root ."]
        TextCrate["rtk-text Crate<br/>text/"]
        EngineCrate["rtk-engine Crate<br/>engine/ (BUSL-1.1)"]
        PluginCrate["rtk-plugin Crate<br/>plugin/"]
    end
    
    subgraph SeparateWorkspace["Separate Workspace"]
        ProxyCrate["rtk-proxy Daemon<br/>proxy/"]
    end
    
    subgraph CoreDirs["src/ Internal Layout"]
        CmdsDir["src/cmds/<br/>Ecosystem Command Filters"]
        CoreDir["src/core/<br/>Shared Infrastructure"]
        ParserDir["src/parser/<br/>OutputParser Framework"]
        DiscoverDir["src/discover/<br/>Rewrite & Rules System"]
        HooksDir["src/hooks/<br/>Agent Hook Interception"]
        AnalyticsDir["src/analytics/<br/>Economics & Usage"]
    end
    
    CliCrate --> TextCrate
    CliCrate --> EngineCrate
    CliCrate --> PluginCrate
    CliCrate --> CoreDirs
    CoreDirs --> CmdsDir
    CoreDirs --> CoreDir
    CoreDirs --> ParserDir
    CoreDirs --> DiscoverDir
    CoreDirs --> HooksDir
    CoreDirs --> AnalyticsDir
    
    ProxyCrate -.->|"Independent Daemon"| CliCrate
```

**Sources:** [Cargo.toml:6-21](), [src/core/README.md:1](), [src/cmds/README.md:5]()

### Crate and Directory Breakdown

| Entity | Path / Crate | License / Role | Key Components |
|---|---|---|---|
| **CLI Crate** | `.` (Root) | Apache-2.0 (+ BUSL engine) | `main.rs`, `lib.rs`, entry points, binary target [Cargo.toml:23-37]() |
| **Engine Crate** | `engine/` | BUSL-1.1 | `rtk-engine`, declarative compression pipelines and methods [Cargo.toml:1-4]() |
| **Text Crate** | `text/` | Apache-2.0 | `rtk-text`, text manipulation and string processing primitives [Cargo.toml:21]() |
| **Plugin Crate** | `plugin/` | Apache-2.0 | `rtk-plugin`, plugin host and extension interface [Cargo.toml:21,53]() |
| **Proxy Workspace** | `proxy/` | BUSL-1.1 | `rtk-proxy`, API traffic interceptor daemon and SQLite usage store [Cargo.toml:6-14](), [CLAUDE.md:105-111]() |
| **Command Modules** | `src/cmds/` | Apache-2.0 | Ecosystem-specific command wrappers (`git/`, `rust/`, `js/`, `python/`, etc.) [src/cmds/README.md:5-24]() |
| **Core Infrastructure**| `src/core/` | Apache-2.0 | Leaf module: `runner.rs`, `stream.rs`, `filter.rs`, `tracking.rs`, `retriever.rs`, `arg_tokenizer.rs` [src/core/README.md:1-12]() |

**Sources:** [Cargo.toml:1-53](), [CLAUDE.md:105-111](), [src/core/README.md:1-12](), [src/cmds/README.md:5-24]()

## Layered Architecture

RTK employs a modular architecture bridging natural language agent requests to concrete code entities across five distinct layers.

### Natural Language to Code Entity Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Agent / User Context"]
        AgentPrompt["Agent Shell Request<br/>e.g., 'cargo test'"]
        HookScript["Shell Hook Interception<br/>src/hooks/init.rs"]
    end
    
    subgraph EntryPointSpace["Layer 1: Entry & Dispatch"]
        CliParser["Cli struct<br/>src/main.rs:68<br/>clap::Parser"]
        CmdEnum["Commands enum<br/>src/main.rs:92<br/>Subcommand Variants"]
    end
    
    subgraph ExecutionSpace["Layer 2 & 3: Modules & Runners"]
        CargoCmd["cargo_cmd::run()<br/>src/cmds/rust/cargo_cmd.rs"]
        StreamRunner["run_streaming()<br/>src/core/stream.rs:188"]
        FilteredRunner["run_filtered()<br/>src/core/runner.rs:115"]
    end
    
    subgraph ProcessingSpace["Layer 4: Processing & Guards"]
        FilterLogic["FilterLevel enum<br/>src/core/filter.rs:8"]
        OutputParser["OutputParser trait<br/>src/parser/mod.rs"]
        GuardLogic["never_worse()<br/>src/core/guard.rs"]
    end
    
    subgraph PersistenceSpace["Layer 5: Persistence & Metrics"]
        TimedExec["TimedExecution<br/>src/core/tracking.rs:166"]
        SqliteDb["tracking.db<br/>src/core/README.md:60"]
        RetrieverStore["retriever.rs<br/>src/core/retriever.rs"]
    end
    
    AgentPrompt --> HookScript
    HookScript --> CliParser
    CliParser --> CmdEnum
    CmdEnum --> CargoCmd
    CargoCmd --> FilteredRunner
    FilteredRunner --> StreamRunner
    StreamRunner --> FilterLogic
    StreamRunner --> OutputParser
    FilterLogic --> GuardLogic
    OutputParser --> GuardLogic
    GuardLogic --> TimedExec
    TimedExec --> SqliteDb
    TimedExec --> RetrieverStore
```

**Sources:** [src/main.rs:3](), [src/main.rs:3](), [src/core/filter.rs:8](), [src/core/runner.rs:115](), [src/core/stream.rs:188](), [src/core/tracking.rs:166](), [src/core/README.md:60]()

### Layer Responsibilities and Code Entities

| Layer | Primary Code Entities | Responsibility |
|---|---|---|
| **1. Entry Points** | `src/main.rs:Cli`, `src/hooks/` | Parses command-line arguments via `clap` and intercepts agent tool calls via hook scripts [src/main.rs:3]() |
| **2. Command Dispatch** | `src/main.rs:Commands`, `src/discover/registry.rs` | Matches subcommand variants and dispatches execution to ecosystem modules [src/main.rs:3](), [src/discover/registry.rs:1]() |
| **3. Command Modules** | `src/cmds/*/` (e.g., `git_cmd.rs`, `cargo_cmd.rs`) | Constructs target command invocations, injects flags, and manages output collection [src/cmds/README.md:5-15]() |
| **4. Infrastructure** | `src/core/runner.rs`, `src/parser/`, `src/core/filter.rs`, `src/core/guard.rs` | Executes child processes via `run_streaming()`, parses structured outputs, filters text, and guards against negative compression [src/core/README.md:1-33](), [src/core/runner.rs:16-115]() |
| **5. Data & Analytics** | `src/core/tracking.rs`, `src/core/retriever.rs`, `src/analytics/` | Records execution metrics, token estimates (`bytes / 4`), and manages content-addressed recall/tee stores [src/core/README.md:60-113]() |

**Sources:** [src/main.rs:3](), [src/cmds/README.md:5-15](), [src/core/README.md:1-113](), [src/core/runner.rs:16-115](), [src/discover/registry.rs:1]()

## Command Lifecycle (Parse → Route → Execute → Filter → Guard → Print → Track)

Every invoked command moves through a strict seven-phase lifecycle orchestrated by `main.rs`, command modules, and `src/core/runner.rs`.

### Lifecycle Sequence Diagram

```mermaid
sequenceDiagram
    participant User as "User / Agent"
    participant Main as "main()<br/>src/main.rs"
    participant Parser as "Cli::parse()<br/>clap"
    participant Module as "Command Module<br/>src/cmds/rust/cargo_cmd.rs"
    participant Runner as "run_filtered()<br/>src/core/runner.rs:115"
    participant Guard as "never_worse()<br/>src/core/guard.rs"
    participant Timer as "TimedExecution<br/>src/core/tracking.rs:166"
    participant DB as "tracking.db<br/>SQLite"

    User->>Main: "rtk cargo test"
    Main->>Parser: "1. PARSE arguments"
    Parser-->>Main: "Commands::Cargo"
    Main->>Module: "2. ROUTE to module"
    Module->>Runner: "3. EXECUTE command"
    Runner->>Timer: "TimedExecution::start()"
    Runner->>Runner: "Spawn child process"
    Runner-->>Module: "Capture raw stdout/stderr"
    Module->>Module: "4. FILTER output"
    Module->>Guard: "5. GUARD (never_worse)"
    Guard-->>Module: "Guarded output"
    Module->>User: "6. PRINT (emit_guarded)"
    Module->>Timer: "7. TRACK savings"
    Timer->>DB: "Record token metrics"
```

**Sources:** [src/main.rs:3](), [src/core/runner.rs:16-122](), [src/core/tracking.rs:166]()

### Detailed Lifecycle Phases

1. **PARSE**: `Cli::parse()` extracts subcommands and flags using `clap` derive structures [src/main.rs:3]().
2. **ROUTE**: `main.rs` matches the `Commands` enum variant and transfers control to the corresponding module in `src/cmds/` [src/main.rs:3]().
3. **EXECUTE**: The command module builds a `std::process::Command` and invokes `core::runner::run_filtered()` or `run_streamed()`, starting a `TimedExecution` timer [src/core/runner.rs:108-122]().
4. **FILTER**: Output is transformed via `FilterMode` execution variants (`CaptureOnly`, `Buffered`, `Streaming`, or `Passthrough`) [src/cmds/README.md:67-73]().
5. **GUARD**: `core::guard::never_worse(raw, filtered)` compares token sizes to ensure filtered output never exceeds raw output volume [CONTRIBUTING.md:49-52]().
6. **PRINT**: `emit_guarded()` writes the result to stdout, optionally appending a tee recovery hint on test or command failure [src/core/runner.rs:16-24]().
7. **TRACK**: `timer.track()` calculates token counts (estimated as `bytes / 4`) and logs metrics into SQLite `tracking.db` [src/core/README.md:60-76]().

**Sources:** [src/main.rs:3](), [src/cmds/README.md:67-73](), [src/core/README.md:60-76](), [src/core/runner.rs:16-122](), [CONTRIBUTING.md:49-52]()

## Core Subsystems and Data Flow

### The Proxy Pattern & Bypass Mode
RTK acts as a transparent command proxy [CONTRIBUTING.md:45-47](). When an AI agent executes a command, hook scripts rewrite it to invoke `rtk <command>`. If a filter fails or encounters an unparseable output format, RTK adheres to the **Never Block** principle, falling back to raw execution [CONTRIBUTING.md:53-56](). `rtk bypass <command>` allows users to run commands completely unfiltered while still tracking usage metrics in SQLite [CLAUDE.md:81-97]().

### Runner and Streaming Framework
Command execution is centralized in `src/core/runner.rs` and `src/core/stream.rs`. The `run_streaming()` engine supports four `FilterMode` variants:
- **`CaptureOnly`**: Buffers stdout silently and applies post-hoc filtering while streaming stderr live [src/cmds/README.md:69]().
- **`Buffered`**: Buffers stdout entirely before filtering and printing [src/cmds/README.md:70]().
- **`Streaming`**: Feeds each line incrementally via `StreamFilter::feed_line()` for low memory overhead on long-running tasks [src/cmds/README.md:71]().
- **`Passthrough`**: Inherits the parent TTY directly with zero intervention [src/cmds/README.md:72]().

### OutputParser Framework
For structured outputs (JSON, NDJSON, XML like `.trx` test results), RTK uses a 3-tier parsing model:
1. **Tier 1 (Full Parsing)**: Full deserialization of structured JSON/XML (e.g., Vitest JSON, Playwright, Dotnet TRX) [src/cmds/dotnet/dotnet_trx.rs:94-106]().
2. **Tier 2 (Degraded Regex)**: Regex-based pattern matching when structured parsing encounters schema drifts.
3. **Tier 3 (Passthrough)**: Raw output truncation fallback.

### Tracking Database and Token Estimation
RTK tracks command usage and token economics without bundling a heavy tokenizer [CLAUDE.md:7-8](). Tokens are estimated as `bytes / 4` [src/core/README.md:72-76](). The SQLite schema in `src/core/tracking.rs` maintains the `commands` table (storing timestamp, original command, rtk command, project path, input/output tokens, and execution time) and `parse_failures` table [src/core/README.md:63-86]().

Sources: [CLAUDE.md:7-111](), [src/cmds/README.md:67-73](), [src/cmds/dotnet/dotnet_trx.rs:94-106](), [src/core/README.md:1-113](), [CONTRIBUTING.md:45-56]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README_es.md](README_es.md)
- [README_fr.md](README_fr.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pt.md](README_pt.md)
- [README_zh.md](README_zh.md)
- [docs/guide/analytics/discover.md](docs/guide/analytics/discover.md)
- [docs/guide/analytics/gain.md](docs/guide/analytics/gain.md)
- [docs/guide/getting-started/installation.md](docs/guide/getting-started/installation.md)
- [docs/guide/getting-started/quick-start.md](docs/guide/getting-started/quick-start.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/guide/resources/telemetry.md](docs/guide/resources/telemetry.md)
- [docs/guide/resources/troubleshooting.md](docs/guide/resources/troubleshooting.md)
- [docs/guide/resources/what-rtk-covers.md](docs/guide/resources/what-rtk-covers.md)

</details>



This page guides users through the initial setup of RTK, covering installation methods, basic configuration, AI agent integration, and first-time usage. As a parent page, it provides a high-level overview of each sub-topic; for comprehensive details, please refer to the dedicated child pages:
- Installation methods: [Installation](#2.1)
- Configuration options: [Configuration](#2.2)
- Agent hook setup: [Claude Code Integration](#2.3)
- Hands-on usage examples: [Quick Start Examples](#2.4)

---

## 1. Installation Overview

RTK can be installed via several channels depending on your operating system and preferred toolchain [INSTALL.md:44-70](). 

| Method | Command / Action | Target Environment |
|--------|------------------|--------------------|
| **Quick Install script** | `curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/master/install.sh \| sh` | Linux / macOS [INSTALL.md:44-48]() |
| **Homebrew** | `brew install rtk-ai/tap/rtk` | macOS / Linux [docs/guide/getting-started/installation.md:40-44]() |
| **winget** | `winget install rtk-ai.rtk` | Windows [INSTALL.md:55-59]() |
| **Cargo (Git URL)** | `cargo install --git https://github.com/rtk-ai/rtk --branch master rtk` | Cargo workspace [INSTALL.md:61-69]() |

### ⚠️ Name Collision Warning
There are two completely different projects named `rtk`. Ensure you install **Rust Token Killer** (`rtk-ai/rtk`) rather than **Rust Type Kit** (`reachingforthejack/rtk`) [INSTALL.md:3-14](). Verify your installation immediately by running `rtk gain`, which should display the token savings dashboard rather than returning "command not found" or an unrelated error [INSTALL.md:23-28]().

For detailed instructions on pre-built binaries, Apache-2.0 editions without the BUSL-1.1 compression engine, and troubleshooting installation issues, see [Installation](#2.1).

```mermaid
graph TD
    UserAction[""User Installation Intent""` --> Script[""install.sh / Homebrew / winget / Cargo""`
    Script --> Binary[""RTK Binary Compilation / Download""`
    Binary --> Verify[""Verify via 'rtk gain' (INSTALL.md:23-28)"`
    Verify --> CorrectPackage[""Rust Token Killer Active""`
```

Sources: [INSTALL.md:3-69](), [docs/guide/getting-started/installation.md:28-84]()

---

## 2. Configuration System

RTK relies on hierarchical configuration resolution combining environment variables, project-level settings, user-global configuration files (`config.toml`), and built-in defaults [docs/guide/getting-started/installation.md:140-146](). 

Key configuration aspects include:
- **Environment Controls**: Temporarily bypass RTK using `RTK_DISABLED=1` or suppress telemetry via `RTK_TELEMETRY_DISABLED=1` [docs/guide/resources/troubleshooting.md:176]().
- **Database Path**: Customizing the SQLite history tracking path via environment overrides or config sections [docs/guide/analytics/gain.md:126-128]().

For a complete breakdown of configuration sections (`[tracking]`, `[display]`, `[filters]`, `[retriever]`, `[telemetry]`, `[hooks]`, `[awareness]`) and environment variable bindings, see [Configuration](#2.2).

Sources: [docs/guide/getting-started/quick-start.md:135](), [docs/guide/analytics/gain.md:126-128]()

---

## 3. Claude Code & Agent Integration

To achieve transparent command optimization without manual invocation, RTK integrates with AI coding assistants (such as Claude Code, Cursor, and others) using a hook-based architecture [docs/guide/getting-started/quick-start.md:23-44]().

Using `rtk init --global` registers a native binary hook (`rtk hook claude`) into your agent's configuration (e.g., `settings.json`), installs an awareness file (`RTK.md`), and enables automatic command rewriting [INSTALL.md:113-132]().

```mermaid
graph TB
    Agent[Claude Code Integration](#2.3).

Sources: [INSTALL.md:113-151](), [docs/guide/getting-started/quick-start.md:23-45]()

---

## 4. Quick Start & First Usage

Once RTK is installed and initialized, tools operate normally while token output is intelligently filtered [docs/guide/getting-started/quick-start.md:63-69](). 

### Basic Usage Workflow
1. **Run commands normally**: Commands like `git status`, `cargo test`, or `pytest` are intercepted and filtered [docs/guide/getting-started/quick-start.md:63-69]().
2. **Inspect token savings**: Run `rtk gain` to review accumulated metrics, daily/weekly breakdowns, and estimated compression ratios [docs/guide/analytics/gain.md:10-24]().
3. **Handle unsupported commands**: Run unrecognized tools via passthrough mode or bypass them explicitly using `rtk bypass <command>` [docs/guide/getting-started/quick-start.md:123-129]().

```bash
# Verify savings dashboard
rtk gain

# Execute a bypassed command when needed
rtk bypass make install
```[docs/guide/analytics/gain.md:18](), [docs/guide/getting-started/quick-start.md:127-129]()

For hands-on examples across ecosystems with before/after comparisons, see [Quick Start Examples](#2.4).

Sources: [docs/guide/getting-started/quick-start.md:63-129](), [docs/guide/analytics/gain.md:10-24]()

---

## 5. Uninstallation

To completely remove RTK, clean up agent hooks, and purge configuration registry entries:

```bash
# Remove global hooks and settings patches
rtk init --global --uninstall

# Remove the RTK binary depending on install method
cargo uninstall rtk
brew uninstall rtk
winget uninstall rtk-ai.rtk
```[docs/guide/getting-started/installation.md:154-161]()

Sources: [docs/guide/getting-started/installation.md:154-161]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/CICD.md](.github/workflows/CICD.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Formula/rtk.rb](Formula/rtk.rb)
- [INSTALL.md](INSTALL.md)
- [README_es.md](README_es.md)
- [README_fr.md](README_fr.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pt.md](README_pt.md)
- [README_zh.md](README_zh.md)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This document provides technical instructions for installing the RTK binary on various platforms, detailing the distribution pipeline, platform matrix, edition variants (`rtk` vs `rtk-oss`), and implementation details of installation mechanisms (Homebrew, POSIX shell installer, Cargo, and pre-built binaries). RTK is engineered as a high-performance LLM token optimization proxy targeting `<10ms` startup overhead [.github/workflows/release.yml:83]().

For post-installation configuration, see [Configuration](2.2). For integrating RTK with AI assistants via hooks, see [Claude Code Integration](2.3).

**Sources:** [.github/workflows/release.yml:83](), [.github/workflows/release.yml:118-119]()

---

## Platform Support and Edition Architecture

RTK provides pre-built binaries across 5 core targets through GitHub Releases, Homebrew, and package managers. Binaries are statically linked (utilizing `musl` for Linux targets where applicable) with zero runtime dependencies. 

Additionally, RTK offers two build editions:
1. **Standard Edition (`rtk`)**: Links the BUSL-1.1 `rtk-engine` crate for advanced compression pipelines and agent delegation [.github/workflows/release.yml:91-97]().
2. **Open Source Edition (`rtk-oss`)**: Built with `--no-default-features`, excluding the BUSL-1.1 engine so that the binary operates entirely under the Apache-2.0 license [.github/workflows/release.yml:118-130]().

| Platform | Target Triple | Architecture | Archive Format | Edition Support |
|----------|--------------|--------------|----------------|-----------------|
| macOS | `x86_64-apple-darwin` | Intel (x86_64) | `.tar.gz` | `rtk`, `rtk-oss`, `rtk-proxy` |
| macOS | `aarch64-apple-darwin` | Apple Silicon (ARM64) | `.tar.gz` | `rtk`, `rtk-oss`, `rtk-proxy` |
| Linux | `x86_64-unknown-linux-musl` | Intel/AMD (x86_64) | `.tar.gz` | `rtk`, `rtk-oss`, `rtk-proxy` |
| Linux | `aarch64-unknown-linux-gnu` | ARM64 | `.tar.gz` | `rtk`, `rtk-oss`, `rtk-proxy` |
| Windows | `x86_64-pc-windows-msvc` | Intel/AMD (x86_64) | `.zip` | `rtk`, `rtk-oss`, `rtk-proxy` |

### Natural Language to Code: Release Build Matrix & Edition Flags
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [StandardEditionBuild] --> [StandardArtifacts]
        [OSSBuildWithoutEngine] --> [OSSArtifacts]
        [ProxyDaemonBuild] --> [ProxyArtifacts]
    end

    subgraph "CodeEntitySpace"
        [StandardEditionBuild]:::code -->|"cargo_build_release[_RELEASE_YML]"[.github/workflows/release.yml:83]
        [OSSBuildWithoutEngine]:::code -->|"cargo_build_no_default_features[_RELEASE_YML]"[.github/workflows/release.yml:119]
        [ProxyDaemonBuild]:::code -->|"cargo_build_proxy_manifest[_RELEASE_YML]"[.github/workflows/release.yml:159-162]
        
        [StandardArtifacts]:::code -->|"target_release_binary[_RELEASE_YML]"[.github/workflows/release.yml:97]
        [OSSArtifacts]:::code -->|"target_oss_binary[_RELEASE_YML]"[.github/workflows/release.yml:129]
        [ProxyArtifacts]:::code -->|"target_proxy_binary[_RELEASE_YML]"[.github/workflows/release.yml:172]
    end
```

**Sources:** [.github/workflows/release.yml:39-182](), [INSTALL.md:73-87]()

---

## Release and Distribution Pipeline

Releases are automated via GitHub Actions workflows (`release.yml`), compiling artifacts across all matrix targets, packaging license files (`LICENSE` under Apache-2.0 and `LICENSE-ENGINE` under BUSL-1.1 where applicable), and pushing checksums to GitHub Releases [.github/workflows/release.yml:88-114]().

### CI/CD Pipeline Flow
```mermaid
graph TB
    subgraph "GitHub_Actions_[release.yml]"
        [WorkflowTrigger] --> [BuildMatrixJob]
        
        [BuildMatrixJob] -->|"target: x86_64-apple-darwin"| [BuildMacIntel]
        [BuildMatrixJob] -->|"target: aarch64-apple-darwin"| [BuildMacArm]
        [BuildMatrixJob] -->|"target: x86_64-unknown-linux-musl"| [BuildLinuxMusl]
        [BuildMatrixJob] -->|"target: aarch64-unknown-linux-gnu"| [BuildLinuxArm]
        [BuildMatrixJob] -->|"target: x86_64-pc-windows-msvc"| [BuildWindows]
        
        subgraph "Packaging_Stage"
            [BuildMacIntel] & [BuildMacArm] & [BuildLinuxMusl] & [BuildLinuxArm] --> [PackageUnixTarball]
            [BuildWindows] --> [PackageWinZip]
        end
    end
    
    subgraph "Distribution_Channels"
        [PackageUnixTarball] & [PackageWinZip] --> [GitHubReleaseUpload]
        [GitHubReleaseUpload] --> [ChecksumGeneration]
        [ChecksumGeneration] --> [HomebrewTapUpdate]
    end
```

**Sources:** [.github/workflows/release.yml:31-186](), [INSTALL.md:79-83]()

---

## Installation Methods

### ⚠️ Critical Name Collision Warning
There are two completely different projects named `rtk`:
1. ✅ **Rust Token Killer** (this project): Repo `rtk-ai/rtk`. Includes `rtk gain` and output filters [INSTALL.md:7-9]().
2. ❌ **Rust Type Kit** (`reachingforthejack/rtk`): Rust codebase query tool and type generator. **Do not install if you want token optimization** [INSTALL.md:11-13]().

**Sources:** [INSTALL.md:3-14]()

### 1. Homebrew (Recommended for macOS and Linux)
Homebrew automatically pulls the correct target architecture and links the binary:

```bash
# Standard Edition (with BUSL-1.1 engine)
brew install rtk

# Apache-2.0 Edition (open source only)
brew install rtk-ai/tap/rtk-oss
```

**Sources:** [INSTALL.md:81-81](), [README_fr.md:71-73]()

### 2. Quick Install Script (`install.sh`)
For systems without Homebrew, a POSIX-compliant shell script detects the host OS and architecture, downloads the matching archive, verifies SHA-256 checksums, and installs the binary [install.sh:39-138]().

```bash
# Standard Edition
curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/master/install.sh | sh

# Apache-2.0 Edition
curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | RTK_EDITION=oss sh
```

### Natural Language to Code: Installer Execution Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [ScriptExecution] --> [OSArchitectureDetection]
        [OSArchitectureDetection] --> [VersionResolution]
        [VersionResolution] --> [SecurityAndChecksumVerification]
        [SecurityAndChecksumVerification] --> [ExtractionAndPlacement]
    end

    subgraph "CodeEntitySpace"
        [OSArchitectureDetection]:::code -->|"detect_os_and_arch[_INSTALL_SH]"[install.sh:40-55]
        [VersionResolution]:::code -->|"get_latest_version[_INSTALL_SH]"[install.sh:60-78]
        [SecurityAndChecksumVerification]:::code -->|"verify_checksum_and_traversal[_INSTALL_SH]"[install.sh:121-145]
        [ExtractionAndPlacement]:::code -->|"install_binary_to_dir[_INSTALL_SH]"[install.sh:147-154]
    end
```

**Implementation Details in `install.sh`:**
- `detect_os()`: Evaluates `uname -s` to select `linux` or `darwin` [install.sh:40-46]().
- `detect_arch()`: Evaluates `uname -m` to select `x86_64` or `aarch64` [install.sh:49-55]().
- `get_latest_version()`: Queries GitHub release redirects (`/releases/latest`) with API fallback [install.sh:60-78]().
- `install()`: Downloads the archive and `checksums.txt`, verifies SHA-256 hashes against `sha256sum` or `shasum`, and runs a CWE-22 path traversal check (`tar -tzf | grep -qE '^/|(^|/)\.\.(/|$)'`) before extracting to `INSTALL_DIR` (default: `~/.local/bin`) [install.sh:101-153]().

**Sources:** [install.sh:1-194](), [INSTALL.md:45-48]()

### 3. Cargo (Build from Source)
To build from source, invoke `cargo install` specifying the official repository URL:

```bash
# Standard Edition
cargo install --git https://github.com/rtk-ai/rtk --branch master rtk

# Apache-2.0 Edition (no default features)
cargo install --git https://github.com/rtk-ai/rtk --branch master rtk --no-default-features
```

**Sources:** [INSTALL.md:65-65](), [INSTALL.md:82-82]()

### 4. Pre-built Binaries and Winget (Windows)
Windows users can install via `winget` or download pre-compiled archives directly from GitHub Releases:

```powershell
winget install rtk-ai.rtk
```

**Sources:** [INSTALL.md:58-59]()

---

## Installation Verification

After installation, verify that the correct RTK binary (Rust Token Killer) is active and accessible in your `PATH` [INSTALL.md:15-28]():

```bash
# 1. Check version availability
rtk --version

# 2. CRITICAL: Verify correct package (must show savings dashboard, not error)
rtk gain
```

```mermaid
graph TD
    [VerifyStart] --> [CheckVersion("rtk --version")]
    [CheckVersion] -->|NotFound| [ErrorMissing("Command not found")]
    [CheckVersion] -->|Success| [CheckGain("rtk gain")]
    
    [CheckGain] -->|ShowsDashboard| [SuccessTokenKiller("Verified: Rust Token Killer")]
    [CheckGain] -->|CommandNotFound| [ErrorWrongPackage("Wrong RTK installed - uninstall cargo uninstall rtk")]
```

**Sources:** [INSTALL.md:15-32]()

---

## Build Configuration and Telemetry

During compilation, environment variables can be injected to configure telemetry and telemetry attribution:
- `RTK_TELEMETRY_URL`: Configures the remote telemetry ingestion endpoint [.github/workflows/release.yml:85]().
- `RTK_TELEMETRY_TOKEN`: Sets the authorization token for telemetry upload [.github/workflows/release.yml:86]().

Release profiles apply strict optimizations (`opt-level = 3`, LTO) to ensure execution overhead stays under `<10ms` [.github/workflows/release.yml:83]().

**Sources:** [.github/workflows/release.yml:83-86]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/getting-started/configuration.md](docs/guide/getting-started/configuration.md)
- [docs/usage/FEATURES.md](docs/usage/FEATURES.md)
- [src/core/config.rs](src/core/config.rs)
- [src/discover/fish_script.rs](src/discover/fish_script.rs)
- [tests/fish_wrap_test.rs](tests/fish_wrap_test.rs)

</details>



## Purpose and Scope

This page documents the configuration subsystem of RTK, detailing the structure of `config.toml`, environment variable overrides, loading priorities, schema mappings, and specialized options such as fish-script wrapping and legacy retriever migration.

---

## Configuration File Location

RTK resolves configuration paths cross-platform using the `dirs` crate. The configuration file `config.toml` is optional; RTK falls back to hardcoded defaults when it is absent [src/core/config.rs:1-10]().

| Platform | Path |
|----------|------|
| Linux | `~/.config/rtk/config.toml` [docs/guide/getting-started/configuration.md:14]() |
| macOS | `~/Library/Application Support/rtk/config.toml` [docs/guide/getting-started/configuration.md:15]() |
| Windows | `%APPDATA%\rtk\config.toml` |

Users can inspect settings via `rtk config` or bootstrap a default template using `rtk config --create` [docs/guide/getting-started/configuration.md:18-19]().

Sources: [src/core/config.rs:1-10](), [docs/guide/getting-started/configuration.md:10-20]()

---

## Environment Variables

Environment variables provide the highest precedence override layer, bypassing both `config.toml` and built-in defaults.

| Variable | Description |
|----------|-------------|
| `RTK_DISABLED=1` | Disable RTK for a single command execution [docs/guide/getting-started/configuration.md:92]() |
| `RTK_RECALL=0` | Disable the recall store for a single command [docs/guide/getting-started/configuration.md:93]() |
| `RTK_RECALL_DB` | Override the SQLite recall database path [docs/guide/getting-started/configuration.md:94]() |
| `RTK_TEE=0` | Legacy alias for `RTK_RECALL=0` (honored for backwards compatibility) [docs/guide/getting-started/configuration.md:95]() |
| `RTK_TEE_DIR` | Override the legacy tee output directory [docs/guide/getting-started/configuration.md:96]() |
| `RTK_TELEMETRY_DISABLED=1` | Disable anonymous telemetry pings [docs/guide/getting-started/configuration.md:97]() |
| `RTK_HOOK_AUDIT=1` | Enable detailed hook execution audit logging [docs/guide/getting-started/configuration.md:98]() |
| `RTK_SUPPRESS_HOOK_WARNING=1` | Suppress the missing-hook warning message [docs/guide/getting-started/configuration.md:99]() |
| `RTK_SUPPRESS_HOOK_WARNING=0` | Force the missing-hook warning back on, overriding config settings [docs/guide/getting-started/configuration.md:100]() |
| `SKIP_ENV_VALIDATION=1` | Skip environment validation checks (useful for Next.js builds) [docs/guide/getting-started/configuration.md:101]() |

Sources: [docs/guide/getting-started/configuration.md:88-102]()

---

## Configuration File Sections (`config.toml`)

The root `Config` struct deserializes the TOML configuration into specialized sub-structs [src/core/config.rs:10-34]().

### `[tracking]`
Controls the SQLite token-tracking database [src/core/config.rs:168-184]().
- `enabled` (boolean, default: `true`): Enables or disables execution tracking.
- `history_days` (integer, default: `90`): Retention duration for execution history before auto-cleanup.
- `database_path` (string/PathBuf, default: `None`): Optional override for the SQLite history database.

### `[display]`
Adjusts CLI presentation behavior.
- `colors` (boolean, default: `true`): Enables ANSI color output.
- `emoji` (boolean, default: `true`): Uses status emojis in summaries.
- `max_width` (integer, default: `120`): Maximum line width constraint for formatted displays.

### `[filters]`
Controls global ignore rules for file traversal and reading commands (`ls`, `find`, `grep`, `rtk read`).
- `ignore_dirs` (array of strings, default: `[".git", "node_modules", "target", "__pycache__", ".venv", "vendor"]`): Excluded directories [docs/guide/getting-started/configuration.md:38]().
- `ignore_files` (array of strings, default: `["*.lock", "*.min.js", "*.min.css"]`): Excluded file globs [docs/guide/getting-started/configuration.md:39]().

### `[retriever]`
Configures the hash-addressed recovery store (`sqlite`, legacy `tee`, or `disabled`) [docs/guide/getting-started/configuration.md:41-51]().
- `mode` (string, default: `"sqlite"`): Storage backend (`sqlite`, `tee`, `disabled`) [docs/guide/getting-started/configuration.md:42]().
- `max_entry_bytes` (integer, default: `10485760`): Maximum size per entry (10 MiB) [docs/guide/getting-started/configuration.md:43]().
- `max_entries` (integer, default: `200`): FIFO capacity limit for entries (0 = unlimited) [docs/guide/getting-started/configuration.md:44]().
- `retention_days` (integer, default: `30`): Age-based eviction policy in days [docs/guide/getting-started/configuration.md:45]().
- `compression` (boolean, default: `true`): Lossless gzip compression for stored blobs [docs/guide/getting-started/configuration.md:46]().
- `tee_max_files` (integer, default: `20`): Rotation count for legacy tee files [docs/guide/getting-started/configuration.md:48]().
- `tee_max_file_size` (integer, default: `1048576`): Per-file size cap for tee mode [docs/guide/getting-started/configuration.md:49]().
- `tee_on_success` (boolean, default: `false`): Archives successful command runs in tee mode [docs/guide/getting-started/configuration.md:50]().

### `[telemetry]`
- `enabled` (boolean, default: `false`): Opt-in switch for anonymous daily tracking pings [docs/guide/getting-started/configuration.md:53-54]().

### `[hooks]`
Manages command rewriting and shell integration behavior [src/core/config.rs:118-166]().
- `exclude_commands` (array of strings): Commands excluded from auto-rewriting [src/core/config.rs:123]().
- `transparent_prefixes` (array of strings): Wrapper prefixes stripped before routing and re-applied during rewrite (e.g., `["docker exec mycontainer"]`) [src/core/config.rs:145]().
- `suppress_hook_warning` (boolean, default: `false`): Suppresses the "No hook installed" warning [src/core/config.rs:151]().
- `wrap_fish_scripts` (boolean, default: `false`): Opts into rewriting fish-specific control blocks (`if ... end`, `; and`) to `rtk run --shell fish -c '<script>'` [src/core/config.rs:165](), [src/discover/fish_script.rs:43-49]().

### `[awareness]`
Governs how much information LLM agent instructions files (`RTK.md`) contain [src/core/config.rs:36-71]().
- `level` (`AwarenessLevel`: `default`, `high`, `full`, default: `Default`): Controls instruction verbosity [src/core/config.rs:42-49]().

Sources: [src/core/config.rs:10-184](), [docs/guide/getting-started/configuration.md:25-87](), [src/discover/fish_script.rs:43-49]()

---

## Configuration Loading and Priority

RTK determines active settings by cascading environment variables over `config.toml` values, falling back to built-in programmatic defaults.

**Title: Configuration Priority Resolution**
```mermaid
flowchart TD
    "EnvVar[Environment Variables<br/>RTK_DISABLED, RTK_RECALL, RTK_TELEMETRY_DISABLED]" -->|"1. Highest Priority"| "Final[Final Runtime Config]"
    "ConfigFile[config.toml<br/>User Configuration File]" -->|"2. Medium Priority"| "Final"
    "Defaults[Built-in Defaults<br/>Config::default()]" -->|"3. Lowest Priority"| "Final"
    
    "EnvVar" -.->|"Overrides"| "ConfigFile"
    "ConfigFile" -.->|"Overrides"| "Defaults"
```
Sources: [src/core/config.rs:10-34]()

---

## Code Entity Association

The following diagram maps user configuration inputs to internal Rust structs defined in the core configuration module.

**Title: Configuration to Code Entity Mapping**
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        "TOML[config.toml]"
        "ENV[Environment Variables]"
    end

    subgraph "Code Entity Space"
        "Config[Config struct<br/>src/core/config.rs:Config]"
        "Tracking[TrackingConfig<br/>src/core/config.rs:TrackingConfig]"
        "Display[DisplayConfig<br/>src/core/config.rs:DisplayConfig]"
        "Filters[FilterConfig<br/>src/core/config.rs:FilterConfig]"
        "Retriever[RetrieverConfig<br/>src/core/retriever.rs:RetrieverConfig]"
        "Telemetry[TelemetryConfig<br/>src/core/config.rs:TelemetryConfig]"
        "Hooks[HooksConfig<br/>src/core/config.rs:HooksConfig]"
        "Awareness[AwarenessConfig<br/>src/core/config.rs:AwarenessConfig]"
    end

    "TOML" --> "Config"
    "ENV" --> "Config"
    
    "Config" --> "Tracking"
    "Config" --> "Display"
    "Config" --> "Filters"
    "Config" --> "Retriever"
    "Config" --> "Telemetry"
    "Config" --> "Hooks"
    "Config" --> "Awareness"
```
Sources: [src/core/config.rs:10-34]()

---

## Technical Implementation Details

### Legacy `[tee]` Section Migration
To maintain backwards compatibility for users upgrading from older versions, `Config` includes support for parsing a legacy `[tee]` configuration block [src/core/config.rs:20-26](). The function `map_legacy_tee` translates legacy options (`max_files`, `max_file_size`, `directory`, `mode = "always"`) into their modern equivalents under `[retriever]` [src/core/config.rs:94-116]().

### Fish-Script Wrap Evaluation
When `hooks.wrap_fish_scripts` is enabled, `src/discover/fish_script.rs` inspects incoming command strings for unambiguous fish-only syntax (`if ... end`, `; and`) [src/discover/fish_script.rs:43-49](). If validated and if the `fish` binary is present on the system PATH, the command is wrapped into `rtk run --shell fish -c '<script>'` to prevent host POSIX/zsh layers from failing before RTK processes the execution [src/discover/fish_script.rs:43-121]().

Sources: [src/core/config.rs:20-116](), [src/discover/fish_script.rs:43-121]()

---

# Page: Claude Code Integration

# Claude Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/getting-started/supported-agents.md](docs/guide/getting-started/supported-agents.md)
- [docs/guide/proxy/overview.md](docs/guide/proxy/overview.md)
- [hooks/pi/README.md](hooks/pi/README.md)
- [src/hooks/README.md](src/hooks/README.md)
- [src/hooks/constants.rs](src/hooks/constants.rs)
- [src/hooks/init/claude.rs](src/hooks/init/claude.rs)
- [src/hooks/init/codex.rs](src/hooks/init/codex.rs)
- [src/hooks/init/cursor.rs](src/hooks/init/cursor.rs)
- [src/hooks/init/droid.rs](src/hooks/init/droid.rs)
- [src/hooks/init/gemini.rs](src/hooks/init/gemini.rs)
- [src/hooks/init/hermes.rs](src/hooks/init/hermes.rs)
- [src/hooks/init/mod.rs](src/hooks/init/mod.rs)
- [src/hooks/init/pi.rs](src/hooks/init/pi.rs)
- [src/hooks/init/trae.rs](src/hooks/init/trae.rs)
- [src/hooks/init/vibe.rs](src/hooks/init/vibe.rs)
- [src/hooks/session_start.rs](src/hooks/session_start.rs)
- [src/llm_proxy.rs](src/llm_proxy.rs)
- [tests/omp_init_test.rs](tests/omp_init_test.rs)

</details>



This page walks through the technical setup of RTK with Claude Code via `rtk init --global`, hook installation, settings patching, and automatic command rewriting. For general agent integration guidelines, see [docs/guide/getting-started/supported-agents.md:1-60](). For the core rewrite system design, see [3.5 Command Rewrite System]().

Sources: [docs/guide/getting-started/supported-agents.md:1-60]()

---

## `rtk init --global` Setup Flow

The `rtk init --global` command orchestrates the complete setup process for Claude Code, registering the Rust native hook command, patching settings, creating awareness files, and storing integrity baselines [src/hooks/README.md:1-40]().

```mermaid
graph TB
    CLI["rtk init --global<br/>(src/main.rs)"]
    InitMod["run_default_mode<br/>(src/hooks/init/claude.rs)"]
    WriteSettings["patch_settings_json<br/>(src/hooks/init/claude.rs)"]
    WriteAwareness["patch_claude_md<br/>(src/hooks/init/claude.rs)"]
    StoreIntegrity["integrity::store_hash<br/>(src/hooks/integrity.rs)"]

    CLI -- "Executes" --> InitMod
    InitMod -- "Updates settings.json" --> WriteSettings
    InitMod -- "Injects @RTK.md" --> WriteAwareness
    InitMod -- "Registers SHA-256 baseline" --> StoreIntegrity

    style InitMod stroke-width:2px
    style WriteSettings stroke-width:2px
    style StoreIntegrity stroke-width:2px
```

**Diagram: Global Initialization Flow bridging CLI invocation to module functions**
Sources: [src/hooks/README.md:1-40](), [src/hooks/init/mod.rs:1-75](), [src/hooks/init/claude.rs:1-80]()

The `rtk init` command uses the `InitContext` structure to thread options like verbosity and dry-run flags through initialization subsystems [src/hooks/init/mod.rs:145-158]().

Sources: [src/hooks/README.md:1-40](), [src/hooks/init/mod.rs:145-158](), [src/hooks/init/claude.rs:1-80]()

---

## Hook Installation and Settings Patching

RTK registers native hook commands directly into Claude Code's configuration files. Instead of external shell scripts, modern installations use the native Rust hook execution path `rtk hook claude` mapped to the `PreToolUse` event matcher `Bash` [src/hooks/constants.rs:1-16]().

```mermaid
graph TB
    SettingsJSON["settings.json<br/>(.claude/settings.json)"]
    PreToolUseKey["PreToolUse Key<br/>(src/hooks/constants.rs)"]
    ClaudeHookCmd["CLAUDE_HOOK_COMMAND<br/>(rtk hook claude)"]
    PatchEngine["remove_hook_from_json<br/>(src/hooks/init/claude.rs)"]

    SettingsJSON -- "Contains" --> PreToolUseKey
    PreToolUseKey -- "Executes" --> ClaudeHookCmd
    PatchEngine -- "Idempotent Upsert" --> SettingsJSON

    style SettingsJSON stroke-width:2px
    style PatchEngine stroke-width:2px
    style ClaudeHookCmd stroke-width:2px
```

**Diagram: Settings Configuration and Hook Target Mapping**
Sources: [src/hooks/constants.rs:1-46](), [src/hooks/init/claude.rs:151-184]()

All JSON modifications are performed using atomic file writes (`tempfile` combined with file renaming) and include automatic `.bak` backup generation to prevent corruption during failures [src/hooks/README.md:66-69]().

Sources: [src/hooks/constants.rs:1-46](), [src/hooks/init/claude.rs:151-184](), [src/hooks/README.md:66-69]()

---

## Automatic Command Rewriting and Permission Model

When Claude Code evaluates tool execution, the hook intercepts the command payload and delegates the decision to `rtk rewrite` [hooks/README.md:1-15]().

```mermaid
sequenceDiagram
    participant Agent as "ClaudeCode<br/>(PreToolUse)"
    participant HookCmd as "rtk hook claude<br/>(src/hooks/hook_cmd.rs)"
    participant Decision as "check_command_for<br/>(src/hooks/permissions.rs)"
    participant Registry as "rewrite_command<br/>(src/discover/registry.rs)"

    Agent->>HookCmd: JSON Payload (Bash command)
    HookCmd->>Decision: Load rules & evaluate precedence
    Decision-->HookCmd: PermissionVerdict (Allow/Deny/Ask)
    HookCmd->>Registry: Map command to optimized variant
    Registry-->HookCmd: Rewritten command string
    HookCmd->>Agent: hookSpecificOutput (updatedInput / decision)
```

**Diagram: Execution Sequence and Code Entity Routing**
Sources: [src/hooks/README.md:10-18](), [src/hooks/constants.rs:10-15]()

RTK enforces a strict permission precedence matching Claude Code's least-privilege security model:
$$\text{Deny} > \text{Defer} > \text{Ask} > \text{Allow (explicit)} > \text{Default (ask)}$$

Rules are parsed from project and global `settings.json` files [src/hooks/README.md:72-78]().

Sources: [src/hooks/README.md:10-18](), [src/hooks/constants.rs:10-15]()

---

## Integrity Verification

To protect against unauthorized hook modifications or corruption, RTK implements a SHA-256 integrity subsystem [src/hooks/README.md:41-55]():

1. **Baseline Creation**: `integrity::store_hash()` computes the SHA-256 digest of the hook artifact upon successful installation, writing it to a read-only (`0o444`) baseline file [src/hooks/README.md:41-45]().
2. **Runtime Validation**: `integrity::runtime_check()` recomputes hashes during execution and halts if tampering is detected [src/hooks/README.md:41-46]().
3. **Diagnostic Audit**: Running `rtk verify` outputs detailed verification states: `Verified`, `Tampered`, `NoBaseline`, `NotInstalled`, or `OrphanedHash` [src/hooks/README.md:49-55]().

Sources: [src/hooks/README.md:41-55]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/analytics/discover.md](docs/guide/analytics/discover.md)
- [docs/guide/analytics/gain.md](docs/guide/analytics/gain.md)
- [docs/guide/getting-started/installation.md](docs/guide/getting-started/installation.md)
- [docs/guide/getting-started/quick-start.md](docs/guide/getting-started/quick-start.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/guide/resources/telemetry.md](docs/guide/resources/telemetry.md)
- [docs/guide/resources/troubleshooting.md](docs/guide/resources/troubleshooting.md)
- [docs/guide/resources/what-rtk-covers.md](docs/guide/resources/what-rtk-covers.md)

</details>



## Purpose and Scope

This page provides practical, hands-on examples demonstrating RTK's token optimization capabilities immediately after installation. Examples show command syntax, expected output formats, and token savings for the most commonly used operations. Each example includes before/after comparisons to illustrate the optimization strategies in action.

For installation instructions, see [Installation](2.1). For Claude Code integration setup, see [Claude Code Integration](2.3). For comprehensive command references organized by tool category, see [Command Reference](4).

Sources: [docs/guide/getting-started/quick-start.md:10-22](), [docs/guide/resources/what-rtk-covers.md:8-14]()

---

## Command Execution Flow

The following diagram illustrates how RTK intercepts and processes commands, from user input to optimized output, mapping the natural language command to the internal `Commands` enum and specialized modules.

### RTK Dispatch and Filtering Pipeline

```mermaid
graph TB
    User["User / AI Agent"]
    Main["src/main.rs<br/>Cli::parse()"]
    Dispatcher["src/main.rs<br/>Commands Enum"]
    
    subgraph "Code Entity Space: Command Modules"
        GitCmd["cmds::git::git()"]
        LsCmd["cmds::system::ls()"]
        CargoCmd["cmds::rust::cargo_cmd()"]
        ReadCmd["cmds::system::read()"]
    end

    subgraph "Core Infrastructure"
        Timer["core::tracking::TimedExecution"]
        Filter["core::filter::FilterLevel"]
        Tracker["core::tracking::Tracker::insert_command()"]
        DB[("history.db<br/>SQLite")]
    end
    
    User -->|"rtk git status"| Main
    Main --> Dispatcher
    Dispatcher -->|"Commands::Git"| GitCmd
    GitCmd -->|Start| Timer
    Timer -->|"std::process::Command"| Tool["Underlying Tool<br/>(git, ls, cargo)"]
    Tool -->|Raw Output| GitCmd
    GitCmd -->|Apply| Filter
    GitCmd -->|Log Metrics| Tracker
    Tracker -->|SQL INSERT| DB
    DB -->|90-day retention| DB
    GitCmd -->|"Filtered String"| User
```
Sources: [docs/guide/getting-started/quick-start.md:63-70](), [docs/guide/analytics/gain.md:124-131]()

---

## File Operations Examples

### Directory Listing: `rtk ls`

The `ls` command (implemented in `cmds::system::ls`) compresses directory listings by showing file counts for subdirectories and filtering noise directories. This command replaces `ls` and `tree` with token-optimized output. All native `ls` flags are supported.

**Standard `ls -la`:**
```bash
$ ls -la
total 128
drwxr-xr-x  15 user  staff    480 Jan 23 10:00 .
drwxr-xr-x   8 user  staff    256 Jan 23 10:00 .git
-rw-r--r--   1 user  staff   1234 Jan 23 10:00 Cargo.toml
-rw-r--r--   1 user  staff  45678 Jan 23 10:00 Cargo.lock
drwxr-xr-x  12 user  staff    384 Jan 23 10:00 src
drwxr-xr-x   5 user  staff    160 Jan 23 10:00 target
```
**Tokens:** ~800

**RTK optimized (`rtk ls .`):**
```bash
$ rtk ls .
📁 rtk/
├── src/ (12 files, 15K)
├── target/ (5 subdirs)
├── Cargo.toml (1.2K)
└── Cargo.lock (45K)
```
**Tokens:** ~150 | **Savings:** 80%

| Feature | Description | Token Reduction |
|---------|---------------|-----------------|
| Noise filtering | Removes common noise directories like `.git`, `node_modules` | 30-50% |
| Directory counts | Shows `(12 files)` instead of listing all entries | 40-60% |
| Human-readable sizes | Displays `1.2K` instead of `1234 bytes` | 10-15% |

Sources: [docs/guide/resources/what-rtk-covers.md:108-120]()

---

### File Reading: `rtk read`

The `read` command in `cmds::system::read` replaces `cat`, `head`, and `tail` with intelligent content filtering. It uses the `FilterLevel` enum to determine how aggressively to strip code content, ranging from `none` to `aggressive`.

### Filter Level Routing

```mermaid
graph LR
    Input["rtk read file.rs"]
    Level{"FilterLevel Enum"}
    
    None["None<br/>Full Content"]
    Minimal["Minimal<br/>Strip Comments/Blanks"]
    Aggressive["Aggressive<br/>Signatures Only"]
    
    Output["src/core/filter.rs<br/>FilterLevel"]
    
    Input --> Level
    Level -->|"--level none"| None
    Level -->|"Default: minimal"| Minimal
    Level -->|"--level aggressive"| Aggressive
    
    None --> Output
    Minimal --> Output
    Aggressive --> Output
```
Sources: [docs/guide/resources/what-rtk-covers.md:118-120]()

**Example: Rust file with aggressive filtering**

**Standard `cat src/main.rs`:**
```rust
/// Rust Token Killer CLI
#[derive(Parser)]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

fn main() {
    let cli = Cli::parse();
    // ... logic ...
}
```
**Tokens:** ~450

**RTK aggressive filtering (`rtk read src/main.rs -l aggressive`):**
```bash
struct Cli { ... }
fn main() { ... }
```
**Tokens:** ~50 | **Savings:** 89%

Supported languages for filtering include Rust, Python, JavaScript, TypeScript, Go, C, C++, Java, Ruby, and Shell.

Sources: [docs/guide/resources/what-rtk-covers.md:108-120]()

---

## Git Operations Examples

### Git Status: `rtk git status`

RTK intercepts `git` calls via `cmds::git::git`. It rewrites the verbose output into a compact status format, often saving over 80% in token costs.

**Standard `git status`:**
```bash
$ git status
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
        modified:   src/main.rs
```
**Tokens:** ~300

**RTK compact format (`rtk git status`):**
```bash
$ rtk git status
main (up to date)
M src/main.rs
```
**Tokens:** ~50 | **Savings:** 83%

Sources: [docs/guide/resources/what-rtk-covers.md:18-25]()

---

### Git Diff: `rtk diff`

The `rtk diff` command (or `rtk git diff`) provides an ultra-condensed comparison. It can condense unified diffs to show only changed lines without excessive context.

**Standard `git diff HEAD~1`:**
```bash
$ git diff HEAD~1
diff --git a/src/main.rs b/src/main.rs
index a1b2c3d..e5f6g7h 100644
--- a/src/main.rs
+++ b/src/main.rs
@@ -10,5 +10,5 @@
- println!("Hello");
+ println!("Hello RTK");
```

**RTK optimized (`rtk git diff HEAD~1`):**
```bash
$ rtk git diff HEAD~1
src/main.rs
- println!("Hello");
+ println!("Hello RTK");
```
Sources: [docs/guide/resources/what-rtk-covers.md:18-25]()

---

### Git Write Operations

Operations like `commit` and `push` are filtered to return simple success indicators or short hashes, preventing LLM context clutter from progress bars and verbose messages.

**Examples:**
```bash
$ rtk git commit -m "feat: add docker support"
ok abc1234

$ rtk git push
ok main

$ rtk git pull
ok 3 files +10 -2
```
Sources: [docs/guide/resources/what-rtk-covers.md:18-25]()

---

## Test Runner Examples

Test runners (Rust, JS, Python, Go) demonstrate the highest savings by using "Failure Focus" strategies, which suppress passing tests.

### Cargo Test: `rtk cargo test`

Implemented in `cmds::rust::cargo_cmd`, this command filters out passing tests and only shows the failure context. RTK preserves the underlying tool's exit code.

**Standard `cargo test` (with 1 failure):**
```bash
$ cargo test
...
test result: FAILED. 14 passed; 1 failed;
```
**Tokens:** ~2500

**RTK failure-focused output:**
```bash
$ rtk cargo test
FAILED: 1/15 tests

edge_case::test_overflow
  assertion failed: `(left == right)`
  at src/utils.rs:18
```
**Tokens:** ~150 | **Savings:** 94%

Sources: [docs/guide/resources/what-rtk-covers.md:43-50]()

---

## Token Savings Analytics

### Analytics View: `rtk gain`

The `gain` command provides visibility into the total tokens saved across all proxied commands, reading from the local SQLite store `history.db`. Token counts are estimated as `bytes / 4`.

**Basic output:**
```bash
$ rtk gain
Total commands : 12
Input tokens   : 45,230
Output tokens  : 4,890
Saved          : 40,340  (89.2%)
```
Sources: [docs/guide/analytics/gain.md:10-18]()

**Temporal Analysis:**
RTK supports temporal breakdowns and exports for deeper analysis of LLM economics.

| Command | Purpose |
|------|---------|
| `rtk gain` | Shows overall token savings dashboard |
| `rtk discover` | Analyzes history to find missed savings opportunities |
| `rtk session` | Shows RTK adoption across recent sessions |

Sources: [docs/guide/analytics/gain.md:14-24](), [docs/guide/analytics/discover.md:10-18](), [docs/guide/analytics/discover.md:39-46]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/TECHNICAL.md](docs/contributing/TECHNICAL.md)
- [src/core/args_utils.rs](src/core/args_utils.rs)
- [src/core/mod.rs](src/core/mod.rs)
- [src/discover/README.md](src/discover/README.md)
- [src/discover/lexer.rs](src/discover/lexer.rs)
- [src/discover/registry.rs](src/discover/registry.rs)
- [src/discover/rules.rs](src/discover/rules.rs)
- [src/main.rs](src/main.rs)

</details>



This page provides a high-level deep dive into fundamental RTK concepts and design patterns that apply across all commands. RTK acts as an intelligent command-line proxy designed to reduce LLM agent token consumption by 60–90% while maintaining absolute fidelity to native CLI behavior, exit codes, and output contracts.

For detailed information on specific subsystems, refer to the respective child pages linked below.

---

## Natural Language Space to Code Entity Space: Command Dispatch

To understand how RTK transitions from natural language terminal inputs to specific Rust code entities, the following mapping illustrates the path from user execution to module routing.

```mermaid
graph TD
    UserCommand[""Natural Language: rtk git status""] --> EntryFn[""Code Entity: rtk::entry() in src/main.rs""]
    EntryFn --> ParseClap[""Code Entity: clap::Parser::parse() in src/main.rs""]
    ParseClap --> RouteEnum[""Code Entity: Commands enum in src/main.rs""]
    RouteEnum --> ModuleDispatch[""Code Entity: cmds::git::git_cmd::run() in src/cmds/git/""]
```
Sources: [`src/main.rs:1-4](), [`src/discover/registry.rs:19-32]()

---

## 3.1. Command Dispatch System

RTK routes all incoming invocations through `src/main.rs` and `src/lib.rs`, leveraging `clap` for argument parsing and routing via the `Commands` enum. The system implements a dispatch-to-module pattern where each command variant delegates execution to its corresponding ecosystem module (`src/cmds/`). If a command is unrecognized or encounters an unhandled execution path, it falls back to transparent proxy or passthrough modes via `run_fallback`.

For details, see [Command Dispatch System](#3.1).

Sources: [`src/main.rs:1-4](), [`src/discover/registry.rs:19-32]()

---

## Natural Language Space to Code Entity Space: Command Rewrite Pipeline

The command rewrite pipeline bridges the natural language shell history of an LLM agent with RTK's static rule engine and lexer.

```mermaid
graph TD
    AgentShell[""Natural Language: Agent Command String""] --> Tokenizer[""Code Entity: discover::lexer::tokenize() in src/discover/lexer.rs""]
    Tokenizer --> Classify[""Code Entity: discover::registry::classify_command() in src/discover/registry.rs""]
    Classify --> RuleMatcher[""Code Entity: discover::rules::RULES in src/discover/rules.rs""]
    RuleMatcher --> PipelineGuard[""Code Entity: PipelineSafety enum in src/discover/rules.rs""]
```
Sources: [`src/discover/registry.rs:19-32](), [`src/discover/rules.rs:4-20]()

---

## 3.2. Token Optimization Strategies

RTK applies specialized filtering strategies depending on the command category and output format. Key techniques include stats extraction, failure focus for test suites, repeating-line grouping, JSON parsing/projection, deduplication, truncation with tail hints, and language-aware code stripping. 

For details, see [Token Optimization Strategies](#3.2).

Sources: [`src/core/mod.rs:1-45]()

---

## 3.3. Tracking and Metrics

Command execution telemetry is managed via `TimedExecution` wrappers that capture execution duration, raw byte length, and estimated token counts (calculated via a `bytes / 4` heuristic). Metrics are persisted in a local SQLite database adhering to a 90-day retention policy, with table schemas tracking `commands`, `parse_failures`, `hook_decisions`, and `attribution`.

For details, see [Tracking and Metrics](#3.3).

Sources: [`src/core/mod.rs:1-45]()

---

## 3.4. Exit Code Preservation and Output Guards

RTK guarantees strict exit-code fidelity for CI/CD environments by forwarding underlying process exit codes via `std::process::exit`. Additionally, the `never_worse` output guard implemented in `src/core/guard.rs` checks that filtered outputs never exceed the byte size of raw outputs, automatically falling back to raw streaming if filtering expands the payload.

For details, see [Exit Code Preservation and Output Guards](#3.4).

Sources: [`src/core/mod.rs:1-45]()

---

## 3.5. Command Rewrite System

The rewrite system matches shell command strings against registered rule sets in `src/discover/rules.rs` and `src/discover/registry.rs`. Using the `Classification` enum (`Supported`, `Unsupported`, `Ignored`), the engine tokenizes inputs via lexer rules, respects pipeline safety boundaries (`PipelineSafety`), handles transparent prefixes, and supports compound commands and fish-script wrapping.

For details, see [Command Rewrite System](#3.5).

Sources: [`src/discover/registry.rs:19-32](), [`src/discover/rules.rs:4-20]()

---

## 3.6. Argument Tokenizer

Argument parsing and dialect normalization are handled by `src/core/arg_tokenizer.rs`. It supports multiple CLI dialects including Posix, MSBuild, CommonsCli, and GoFlag, producing a unified stream of `Token` and `TokenKind` structures equipped with flag inspection helpers and verified through differential and frozen grammar tests.

For details, see [Argument Tokenizer](#3.6).

Sources: [`src/core/args_utils.rs:1-42]()

---

# Page: Command Dispatch System

# Command Dispatch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/TECHNICAL.md](docs/contributing/TECHNICAL.md)
- [src/cmds/jvm/README.md](src/cmds/jvm/README.md)
- [src/cmds/jvm/mvn_cmd.rs](src/cmds/jvm/mvn_cmd.rs)
- [src/discover/README.md](src/discover/README.md)
- [src/discover/lexer.rs](src/discover/lexer.rs)
- [src/discover/registry.rs](src/discover/registry.rs)
- [src/discover/rules.rs](src/discover/rules.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)
- [tests/fixtures/mvn_test_compile_fail_slice_raw.txt](tests/fixtures/mvn_test_compile_fail_slice_raw.txt)

</details>



The command dispatch system is RTK's central routing infrastructure that transforms user CLI input into module-specific execution paths. It handles argument parsing via `clap`, command classification, nested sub-command routing, proxy/passthrough execution modes, and provides a fallback mechanism for unrecognized commands.

---

## Architecture Overview

The dispatch system implements a multi-layer architecture: entry from `main.rs` to `lib.rs`, CLI parsing via `Clap`, enum-based routing through the `Commands` enum, and module delegation to specialized functions in `src/cmds/`.

### System Flow: Natural Language to Code Entities

The following diagram maps the conceptual flow of a command like `rtk git status` to the specific code entities responsible for each stage.

```mermaid
graph TB
    UserInput["User Input<br/>'rtk git status -v'"]
    
    subgraph "Layer1: CLIParsing"
        ClapParser["Clap::Parser<br/>Cli::try_parse()"]
        CliStruct["struct Cli<br/>[src/lib.rs:86-104]"]
    end
    
    subgraph "Layer2: CommandRouting"
        CommandsEnum["enum Commands<br/>[src/lib.rs:182]"]
        GitSubEnum["enum GitCommands<br/>"]
    end
    
    subgraph "Layer3: ModuleExecution"
        GitModule["cmds::git::git::run()"]
        StatusLogic["run_status()"]
    end
    
    UserInput --> ClapParser
    ClapParser --> CliStruct
    CliStruct --> CommandsEnum
    CommandsEnum -- "variant Git" --> GitSubEnum
    GitSubEnum -- "variant Status" --> GitModule
    GitModule --> StatusLogic
```

Sources: `[src/main.rs:1-3]`, `[src/lib.rs:86-104]`, `[src/lib.rs:182-182]()`

---

## CLI Parsing Layer

RTK uses `clap`'s derive macros (`Parser`, `Subcommand`, `Args`, `ValueEnum`) to parse command-line arguments into strongly-typed Rust structures.

### Cli Struct

The root `Cli` structure captures global flags and the primary command variant:

```mermaid
classDiagram
    class Cli {
        +command: Commands
        +verbose: u8
        +skip_env: bool
    }
    note for Cli "Defined in src/lib.rs:86-104"
    
    class Commands {
        <<enumeration>>
        Ls
        Git
        Pnpm
        Cargo
        Gain
        ...variants
    }
    note for Commands "Defined in src/lib.rs:182"
    
    Cli --> Commands
```

| Field | Flag | Purpose | Definition |
|-------|------|---------|------------|
| `command` | N/A | The subcommand to execute | `[src/lib.rs:93-95]()` |
| `verbose` | `-v` | Verbosity level (0-3 via count) | `[src/lib.rs:97-99]()` |
| `skip_env` | `--skip-env` | Sets `SKIP_ENV_VALIDATION=1` for child processes | `[src/lib.rs:101-103]()` |

Sources: `[src/lib.rs:86-104]()`

---

## Commands Enum Architecture and Routing

The `Commands` enum serves as the central routing table. It includes simple proxies, structured commands, and nested sub-enums for complex tools.

### Command Patterns

1. **Simple Passthrough / Proxy Mode**: Uses `trailing_var_arg = true` and `allow_hyphen_values = true` to collect all remaining arguments for native tools while applying token-optimized output filtering.
   * *Example*: `Ls` (`[src/lib.rs:184-188]()`), `Tree` (`[src/lib.rs:191-195]()`).
2. **Structured Fields**: Commands with specific RTK-only options parsed before execution.
   * *Example*: `Read` with `FilterLevel` (`[src/lib.rs:198-202]()`).
3. **Nested Sub-Enums**: For tools with complex sub-command structures like `git`, `cargo`, or `pnpm`.

Sources: `[src/lib.rs:182-6001]()`

---

## Sub-Command Hierarchy and Dispatch-to-Module Pattern

When `rtk` parses a subcommand variant, the execution control flow dispatches directly to the corresponding module in `src/cmds/` or shared infrastructure handlers (`src/core/runner.rs`).

### Dispatch Sequence

```mermaid
sequenceDiagram
    participant User
    participant main as "main() [src/main.rs]"
    participant entry as "rtk::entry() [src/lib.rs]"
    participant parse as "Cli::try_parse()"
    participant fallback as "run_fallback()"
    participant router as "match cli.command"
    participant module as "src/cmds/..."
    
    User->>main: Invoke rtk
    main->>entry: rtk::entry()
    entry->>parse: Attempt to parse args
    
    alt Parse Success
        parse-->>entry: Ok(cli)
        entry->>router: Route variant to module
        router->>module: Execute handler
    else Parse Failure
        parse-->>entry: Err(e)
        entry->>fallback: run_fallback(e)
        fallback->>User: Execute as external command / TOML filter
    end
```

Sources: `[src/main.rs:1-3]`, `[src/lib.rs:1-38]()`

---

## Passthrough, Proxy Modes, and run_fallback

If `clap` fails to parse the input (usually because a command isn't explicitly defined in the static `Commands` enum or is being invoked via dynamic fallback), RTK triggers `run_fallback`.

### The Fallback and Proxy Process

1. **Check Whitelist**: RTK checks if the command is a core meta-command. If it is, parsing errors are treated as fatal.
2. **TOML Filter Lookup**: It searches for a matching declarative filter in the user, project, or built-in TOML configurations (`src/filters/`).
3. **External Execution / Passthrough**: If no internal module or TOML filter matches, it executes the command as a raw subprocess using `std::process::Command`, wrapping stdout/stderr with streaming filters when applicable, or falling back to raw passthrough mode.
4. **Tee Recovery**: If the external command fails or outputs verbose data, RTK captures output for LLM context recovery.

Sources: `[docs/contributing/TECHNICAL.md:21-65]()`, `[src/discover/README.md:1-79]()`

---

## Command Classification, Rewriting, and Exit Code Preservation

The `src/discover/registry.rs` and `src/discover/rules.rs` modules classify shell commands to determine if RTK has a supported equivalent.

### Classification Variants

| Classification Variant | Meaning | Source Reference |
|------------------------|---------|------------------|
| `Supported` | RTK has a specific module or rule for this command | `[src/discover/registry.rs:21-27]()` |
| `Unsupported` | The command is known but no optimization exists yet | `[src/discover/registry.rs:28-30]()` |
| `Ignored` | The command should be passed through without interference | `[src/discover/registry.rs:31-31]()` |

### Exit Code Fidelity

RTK preserves the exact exit code of underlying tools to ensure CI/CD pipelines and shell scripts function correctly without swallowing non-exit statuses. Modules return `Result<i32>`, which is passed directly to process exit handlers.

Sources: `[src/discover/registry.rs:19-32]`, `[src/discover/rules.rs:1-50]()`

---

# Page: Token Optimization Strategies

# Token Optimization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/getting-started/configuration.md](docs/guide/getting-started/configuration.md)
- [docs/usage/FEATURES.md](docs/usage/FEATURES.md)
- [src/cmds/js/lint_cmd.rs](src/cmds/js/lint_cmd.rs)
- [src/cmds/js/tsc_cmd.rs](src/cmds/js/tsc_cmd.rs)
- [src/cmds/python/mypy_cmd.rs](src/cmds/python/mypy_cmd.rs)
- [src/cmds/rust/cargo_cmd.rs](src/cmds/rust/cargo_cmd.rs)
- [src/cmds/system/format_cmd.rs](src/cmds/system/format_cmd.rs)
- [src/core/config.rs](src/core/config.rs)
- [src/discover/fish_script.rs](src/discover/fish_script.rs)
- [tests/fish_wrap_test.rs](tests/fish_wrap_test.rs)

</details>



Purpose and Scope: Document RTK's core token optimization filtering strategies that reduce tool output by 60-90% before it reaches LLM contexts [docs/usage/FEATURES.md:3-7](). This page details the architectural design, key data flows, implementation functions, and stream/parser classes across `src/core/` and `src/cmds/`.

---

## Overview

The system architecture follows a proxy pattern: `main.rs` routes CLI commands via a Clap `Commands` enum to specialized filter modules in `src/cmds/` [CLAUDE.md:68-70](). Each module executes the underlying tool, captures its output, and applies one or more optimization strategies before printing the filtered result and tracking token savings in a SQLite database [CLAUDE.md:70-71]().

### Strategy Application Matrix

The choice of filtering strategy depends on the command type and the structure of its output. RTK prefers structured parsing (e.g., JSON) when available but falls back to regex or line-based filters with graceful degradation [docs/usage/FEATURES.md:44-52]().

**Diagram: Strategy Routing and Code Entity Association**

```mermaid
graph TD
    subgraph "Execution Pipeline (src/core/runner.rs)"
        Input["Command Output"] --> Exec["TimedExecution"]
        Exec --> Mode{"Parsing Strategy"}
    end

    subgraph "OutputParser Framework (src/parser/)"
        Mode -->|"Tier 1: Full JSON"| StrategyJSON["TscHandler (src/cmds/js/tsc_cmd.rs)"]
        Mode -->|"Tier 2: Degraded Regex"| StrategyRegex["filter_mypy_output (src/cmds/python/mypy_cmd.rs)"]
        Mode -->|"Tier 3: Passthrough"| StrategyPass["Raw Output with Truncation"]
    end

    subgraph "Command Modules (src/cmds/)"
        StrategyJSON --> JS["src/cmds/js/ (tsc_cmd.rs, lint_cmd.rs)"]
        StrategyJSON --> Rust["src/cmds/rust/ (cargo_cmd.rs)"]
        StrategyRegex --> Py["src/cmds/python/ (mypy_cmd.rs, ruff)"]
        StrategyRegex --> Sys["src/cmds/system/ (format_cmd.rs)"]
    end

    subgraph "Core Logic (src/core/)"
        LevelFilter["FilterLevel Enum (src/core/filter.rs)"]
        Dedup["Deduplication Logic"]
        CapTail["Capping with Tail Hints"]
        LangAware["Language-Aware Stripping"]
    end
```

**Sources:** [docs/usage/FEATURES.md:44-52](), [src/cmds/js/tsc_cmd.rs:111-125](), [src/cmds/python/mypy_cmd.rs:55-61]()

---

## 1. Stats Extraction

**Purpose:** Convert verbose, multi-line tool output into concise aggregate summaries.

**Implementation:** RTK modules parse raw command output to count or summarize key metrics like modified files, changed lines, or matched items [docs/usage/FEATURES.md:48-51]().

- **`git status`**: Provides a compact status format, grouped by state.
- **`git diff`**: Reduces context and strips headers.
- **`ls` / `tree`**: Presents a tree format with file counts instead of one line per entry.
- **`cargo test` / `cargo build`**: Aggregates successful module compilation counts using `CargoBuildHandler` [src/cmds/rust/cargo_cmd.rs:39-57]() and summarizes passing suites via `CargoTestHandler` [src/cmds/rust/cargo_cmd.rs:123-197]().

**Sources:** [docs/usage/FEATURES.md:48-51](), [src/cmds/rust/cargo_cmd.rs:39-57](), [src/cmds/rust/cargo_cmd.rs:123-197]()

---

## 2. Failure Focus

**Purpose:** Filter out successful execution logs and focus solely on errors and failures to reduce noise.

**Implementation:** Specialized stream filters identify error patterns and selectively emit lines belonging to error blocks, while suppressing passing test lines [docs/usage/FEATURES.md:48-52]().

- **Test Runners (`cargo test`, `npm test`, `pytest`, `go test`)**: Only failures are shown, passing tests are collapsed to a count.
- **Linters (`ruff check`, `sqlfluff lint`, `tsc`)**: Output is grouped by rule and file [src/cmds/js/tsc_cmd.rs:1-2](), [src/cmds/js/lint_cmd.rs:1-2]().
- `BlockStreamFilter` processes output line-by-line, maintaining state for "blocks" (e.g., a single compiler error and its context) [src/cmds/rust/cargo_cmd.rs:59-121]().

**Sources:** [docs/usage/FEATURES.md:48-52](), [src/cmds/rust/cargo_cmd.rs:59-121](), [src/cmds/js/tsc_cmd.rs:1-2](), [src/cmds/js/lint_cmd.rs:1-2]()

---

## 3. Grouping by Pattern

**Purpose:** Aggregate repetitive log entries or matched lines by categories like filename or error code.

**Implementation:** RTK uses hash maps (`code_counts`, `by_file`) to group matches or file paths, collapsing output into logical clusters [docs/usage/FEATURES.md:49]().

- **`tsc`**: Aggregates errors by file path and TypeScript error code (`TSxxxx`) via `TscHandler` [src/cmds/js/tsc_cmd.rs:111-125]().
- **`mypy`**: Groups type errors by file and sorts files by error frequency, presenting top error codes [src/cmds/python/mypy_cmd.rs:147-195]().
- **`eslint` / `ruff`**: Groups violations by rule ID and file path [src/cmds/js/lint_cmd.rs:1-2]().

**Sources:** [docs/usage/FEATURES.md:49](), [src/cmds/js/tsc_cmd.rs:111-125](), [src/cmds/python/mypy_cmd.rs:147-195](), [src/cmds/js/lint_cmd.rs:1-2]()

---

## 4. Deduplication

**Purpose:** Collapse identical consecutive or frequent log lines by summarizing repeated messages with counts.

**Implementation:** Filters detect repeated lines and output a single occurrence suffixed with repetition counts. This logic is used for logs and long textual outputs [docs/usage/FEATURES.md:51]().

- Applied across stream output handlers to merge redundant warnings or build steps.

**Sources:** [docs/usage/FEATURES.md:51]()

---

## 5. JSON Parsing (Three-Tier)

**Purpose:** Use structured JSON when available for precise output extraction and easier filtering.

**Implementation:** RTK employs a three-tier parsing framework [docs/usage/FEATURES.md:44-52]():

1.  **Tier 1 (Full JSON):** Fully parse JSON logs (e.g., `eslint` with `-f json`, `ruff check --output-format=json`, `tsc`, `vitest`). This is preferred for structured output [src/cmds/js/lint_cmd.rs:128-141]().
2.  **Tier 2 (Degraded Regex):** Use regex extraction when output contains fragmented JSON or semi-structured lines (e.g., `mypy` diagnostics via `MYPY_DIAG` regex [src/cmds/python/mypy_cmd.rs:58-60]()).
3.  **Tier 3 (Passthrough):** Fall back to raw output when parsing fails, ensuring the command never blocks [docs/usage/FEATURES.md:55]().

**Diagram: Three-Tier Parsing System and Code Entities**

```mermaid
graph TD
    A["Raw Command Output"] --> B{"Is JSON Structured?"}
    B -- Yes --> C["Tier1: Full JSON Parsers (EslintMessage, TscHandler)"]
    B -- No --> D{"Is Regex-Parsable?"}
    D -- Yes --> E["Tier2: Degraded Regex (MYPY_DIAG Regex, parse_diagnostic)"]
    D -- No --> F["Tier3: Passthrough (run_passthrough)"]

    C --> G["Structured Grouped Summary"]
    E --> H["Filtered Diagnostics Output"]
    F --> I["Unfiltered Raw Output"]

    G --> J["LLM Context"]
    H --> J
    I --> J
```

**Sources:** [docs/usage/FEATURES.md:44-55](), [src/cmds/js/lint_cmd.rs:16-35](), [src/cmds/python/mypy_cmd.rs:58-60](), [src/cmds/js/tsc_cmd.rs:39-65]()

---

## 6. Language-Aware Code Stripping

**Purpose:** Reduce source code outputs by stripping code bodies, comments, or unnecessary whitespace.

**Implementation:** RTK provides language-specific filtering levels for `rtk read` [docs/usage/FEATURES.md:138-145]():

- **`FilterLevel::None`**: No filtering, raw output.
- **`FilterLevel::Minimal`**: Strips comments and excessive blank lines.
- **`FilterLevel::Aggressive`**: Keeps only signatures (removes function bodies).

Language detection and byte-window reading are implemented to support multiple target languages including Rust, Python, JavaScript, TypeScript, Go, C, C++, Java, Ruby, and Shell [docs/usage/FEATURES.md:158]().

**Sources:** [docs/usage/FEATURES.md:138-158]()

---

## 7. Capping with Tail Hints

**Purpose:** Truncate long outputs to a manageable size while providing a hint to the LLM that more data is available.

**Implementation:** When output is capped, a "tee hint" is appended, allowing the LLM to retrieve the full original output via `rtk recall <hash>` if needed [docs/usage/FEATURES.md:103-112]().

- `CAP_WARNINGS`, `CAP_ERRORS`, and `CAP_LIST` constants define strict thresholds across truncation helpers [src/cmds/rust/cargo_cmd.rs:7](), [src/cmds/js/tsc_cmd.rs:17](), [src/cmds/js/lint_cmd.rs:8](), [src/cmds/system/format_cmd.rs:7]().
- The `guard::never_worse` function ensures that RTK never emits more tokens than the raw command, falling back to raw output if filtering inflates size [src/cmds/system/format_cmd.rs:3]().

**Sources:** [docs/usage/FEATURES.md:103-112](), [src/cmds/rust/cargo_cmd.rs:7](), [src/cmds/js/tsc_cmd.rs:17](), [src/cmds/js/lint_cmd.rs:8](), [src/cmds/system/format_cmd.rs:3]()

---

## Implementation Framework and Data Flow

**Diagram: Parsing and Tracking Data Flow**

```mermaid
sequenceDiagram
    participant R as "runner::run_streamed (src/core/runner.rs)"
    participant S as "BlockStreamFilter (src/core/stream.rs)"
    participant T as "TimedExecution (src/core/tracking.rs)"
    participant F as "TscHandler (src/cmds/js/tsc_cmd.rs)"

    Note over R,S: Command Execution Start
    R->>S: "run_streamed(cmd, label, BlockStreamFilter)"
    loop Each Line of Output
        S->>F: "normalize_line(line) / should_skip(line)"
        F->>F: "is_block_start(line) (parse_diagnostic)"
        F-->>S: "Option<String> (filtered diagnostic block)"
    end
    S-->>R: "Final Exit Code & Buffers"
    R->>F: "format_summary(exit_code, raw)"
    F-->>R: "Aggregated Error Counts"
    R->>T: "TimedExecution::track(raw, shown)"
    T->>T: "Persist to SQLite Database"
```

**Sources:** [src/core/runner.rs](), [src/core/stream.rs](), [src/core/tracking.rs](), [src/cmds/js/tsc_cmd.rs:111-158]()

---

# Page: Tracking and Metrics

# Tracking and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TELEMETRY.md](docs/TELEMETRY.md)
- [src/core/telemetry.rs](src/core/telemetry.rs)
- [src/core/telemetry_cmd.rs](src/core/telemetry_cmd.rs)
- [src/core/tracking.rs](src/core/tracking.rs)
- [src/core/utils.rs](src/core/utils.rs)
- [src/hooks/integrity.rs](src/hooks/integrity.rs)

</details>



This page explains RTK's SQLite-based tracking and metrics system, detailing how `TimedExecution` measures performance, how token estimation (`bytes/4`) operates, the SQLite database schema (`commands`, `parse_failures`, `hook_decisions`), and the 90-day retention and automated cleanup policy.

---

## System Overview

RTK records every command execution through the `TimedExecution` wrapper in `src/core/tracking.rs`, capturing input and output token volumes, execution duration, and project-scoped paths. These metrics persist in a local SQLite database (`tracking.db`) to power analytics commands like `rtk gain`, `rtk discover`, and `rtk learn`.

**Core Infrastructure Components:**

| System Name / Concept | Code Entity & Module | Role |
|-----------------------|----------------------|------|
| Execution Timer | `TimedExecution` [src/core/tracking.rs:356-377]() | Measures execution wall-time and estimates token counts. |
| Database Interface | `Tracker` [src/core/tracking.rs:98-100]() | Manages the SQLite connection, schema migrations, and batch queries. |
| Storage Location | `HISTORY_DB` [src/core/constants.rs:31]() | Platform-specific path pointing to `tracking.db`. |
| Token Estimator | `estimate_tokens` [src/core/tracking.rs:1284-1286]() | Heuristic calculation converting raw byte counts into estimated token counts. |

Sources: [src/core/tracking.rs:1-30](), [src/core/tracking.rs:98-100](), [src/core/tracking.rs:356-377](), [src/core/constants.rs:31](), [src/core/tracking.rs:1284-1286]()

---

## TimedExecution Wrapper and Lifecycle

### Lifecycle and Data Flow

The lifecycle of a command execution flows from command dispatch through filtering, timing capture, and finally committing records to the SQLite database via `Tracker`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CommandInvocation"] --> B["CommandExecution"]
    end
    subgraph "CodeEntitySpace"
        B --> C["TimedExecution::start() [src/core/tracking.rs:356-377]"]
        C --> D["execute_command() & Filter Pipeline"]
        D --> E["TimedExecution::track() [src/core/tracking.rs:361-377]"]
        E --> F["Tracker::record() [src/core/tracking.rs:223-241]"]
        F --> G["tracking.db [SQLite]"]
    end
```

Sources: [src/core/tracking.rs:223-241](), [src/core/tracking.rs:356-377]()

### Code Integration Pattern

Command modules across `src/cmds/` utilize `TimedExecution` to wrap subprocess execution and stream reduction:

```rust
use crate::core::tracking::TimedExecution;

pub fn run(args: Vec<String>) -> Result<()> {
    let timer = TimedExecution::start();
    let (input, output) = execute_and_filter(&args)?;
    timer.track("original cmd", "rtk cmd", &input, &output);
    Ok(())
}
```

**Methods on `TimedExecution`:** [src/core/tracking.rs:361-377]()
- `TimedExecution::start()`: Captures an `Instant::now()` baseline.
- `track(original_cmd, rtk_cmd, input, output)`: Computes duration, estimates input/output tokens, and writes to `Tracker`.
- `track_passthrough(original_cmd, rtk_cmd)`: Records command execution time without token savings (zero tokens).

Sources: [src/core/tracking.rs:356-377]()

---

## Token Counting Methodology

RTK approximates token counts using a fast heuristic rather than bundling heavy Byte-Pair Encoding (BPE) dependency trees.

### Byte-to-Token Heuristic

```rust
pub fn estimate_tokens(text: &str) -> usize {
    text.bytes().count() / 4
}
```[src/core/tracking.rs:1284-1286]()

- **Formula:** $\text{tokens} = \frac{\text{bytes}}{4}$
- **Rationale:** Empirically, typical code and CLI output average roughly 4 characters (or bytes) per token across popular LLM tokenizers (such as cl100k_base).
- **Performance:** $O(n)$ byte counting avoids string decoding and heavy tokenizer memory overhead, keeping command startup latency under 10ms.

Sources: [src/core/tracking.rs:1284-1286]()

---

## SQLite Schema and Storage

### Schema Architecture

The SQLite database structure managed by `Tracker` contains three primary tables: `commands`, `parse_failures`, and `hook_decisions`.

```mermaid
erDiagram
    "commands" {
        INTEGER id PK
        TEXT timestamp "ISO 8601 UTC"
        TEXT original_cmd "Raw command string"
        TEXT rtk_cmd "Rewritten RTK command"
        INTEGER input_tokens "Estimated raw tokens"
        INTEGER output_tokens "Estimated filtered tokens"
        INTEGER saved_tokens "input - output"
        REAL savings_pct "Reduction percentage"
        INTEGER exec_time_ms "Execution duration"
        TEXT project_path "Canonical CWD path"
    }
    
    "parse_failures" {
        INTEGER id PK
        TEXT timestamp "ISO 8601 UTC"
        TEXT raw_command "Command that failed parsing"
        TEXT error_message "Failure reason"
        INTEGER fallback_succeeded "Boolean flag"
    }

    "hook_decisions" {
        INTEGER id PK
        TEXT timestamp "ISO 8601 UTC"
        TEXT tool_use_id "Claude Code tool_use_id"
        TEXT raw_cmd "Original command"
        TEXT rewritten_cmd "Rewritten command"
        TEXT outcome "allow/ask/deny/defer"
        TEXT rtk_version "RTK binary version"
    }
```

**Table Definitions & Retention:**

| Table Name | Description | Retention Period |
|------------|-------------|------------------|
| `commands` | Primary metrics for all successful RTK-intercepted or wrapped runs. | 90 days [src/core/constants.rs:31]() |
| `parse_failures` | Logs lexer/parser exceptions before fallback routing. | 90 days [src/core/constants.rs:31]() |
| `hook_decisions` | Records outcomes of PreToolUse hook evaluations (`HookOutcome`), linking tool uses for `rtk discover`. | 90 days [src/core/constants.rs:31]() |

The `HookOutcome` enum manages decision categorization:
- `Allow`: Rewritten and auto-allowed [src/core/tracking.rs:124-133]().
- `Ask`: Rewritten, but user prompt required [src/core/tracking.rs:124-133]().
- `Deny`: Deny rule matched, hook defers to native handler [src/core/tracking.rs:124-133]().
- `Defer`: Unattestable construct encountered, hook defers [src/core/tracking.rs:124-133]().

Sources: [src/core/tracking.rs:123-189](), [src/core/tracking.rs:223-280](), [src/core/constants.rs:31]()

### Project-Scoped Tracking

RTK attributes runs to projects via `current_project_path_string()` and `project_filter_params()`, resolving the canonical working directory to isolate metrics per repository workspace [src/core/tracking.rs:49-69]().

Sources: [src/core/tracking.rs:49-69]()

---

## Retention and Cleanup

To maintain stable disk usage, tracking databases automatically prune records older than the retention window.

- **Default Retention:** 90 days (`DEFAULT_HISTORY_DAYS`) [src/core/constants.rs:31]().
- **Execution Mechanism:** During `Tracker::record()`, a cleanup statement executes: `DELETE FROM commands WHERE timestamp < date('now', '-90 days')` [src/core/tracking.rs:243-245]().
- **Database Locations:**
  - Linux: `~/.local/share/rtk/tracking.db` [src/core/tracking.rs:82]()
  - macOS: `~/Library/Application Support/rtk/tracking.db` [src/core/tracking.rs:83]()
  - Windows: `%APPDATA%\rtk\tracking.db` [src/core/tracking.rs:84]()

Sources: [src/core/tracking.rs:73-85](), [src/core/tracking.rs:243-245](), [src/core/constants.rs:31]()

---

## Public Query API and Analytics Integration

`Tracker` exposes query methods consumed by `rtk gain`, `rtk discover`, and telemetry reporting:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Command: rtk gain"] --> B["Command Dispatcher"]
    end
    subgraph "CodeEntitySpace"
        B --> C["Tracker::get_summary() [src/core/tracking.rs]"]
        C --> D["Tracker::get_all_days() [src/core/tracking.rs]"]
        D --> E["Tracker::get_by_week() [src/core/tracking.rs]"]
        C --> F["tracker.conn [rusqlite::Connection]"]
        F --> G["tracking.db [SQLite Storage]"]
    end
```

Sources: [src/core/tracking.rs:98-100](), [src/core/tracking.rs:115-217]()

---

# Page: Exit Code Preservation and Output Guards

# Exit Code Preservation and Output Guards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/git/diff_cmd.rs](src/cmds/git/diff_cmd.rs)
- [src/cmds/system/deps.rs](src/cmds/system/deps.rs)
- [src/cmds/system/json_cmd.rs](src/cmds/system/json_cmd.rs)
- [src/core/guard.rs](src/core/guard.rs)
- [src/core/truncate.rs](src/core/truncate.rs)
- [tests/diff_byte_accuracy_test.rs](tests/diff_byte_accuracy_test.rs)
- [tests/fixtures/diff/diff_ru_fr_raw.txt](tests/fixtures/diff/diff_ru_fr_raw.txt)
- [tests/fixtures/diff/git_diff_no_newline_raw.txt](tests/fixtures/diff/git_diff_no_newline_raw.txt)
- [tests/fixtures/diff/git_diff_no_prefix_raw.txt](tests/fixtures/diff/git_diff_no_prefix_raw.txt)
- [tests/fixtures/diff/git_diff_submodule_dirty_raw.txt](tests/fixtures/diff/git_diff_submodule_dirty_raw.txt)
- [tests/fixtures/diff/hg_export_raw.txt](tests/fixtures/diff/hg_export_raw.txt)
- [tests/grep_context_test.rs](tests/grep_context_test.rs)
- [tests/grep_faithful_format_test.rs](tests/grep_faithful_format_test.rs)
- [tests/guard_integration_test.rs](tests/guard_integration_test.rs)
- [tests/search_compress_test.rs](tests/search_compress_test.rs)
- [tests/search_error_test.rs](tests/search_error_test.rs)
- [tests/search_faithful_test.rs](tests/search_faithful_test.rs)
- [tests/search_file_list_fold_test.rs](tests/search_file_list_fold_test.rs)

</details>



## Purpose and Scope

This document explains how RTK preserves exit codes from underlying commands to ensure seamless compatibility with CI/CD pipelines, shell scripts, and automated workflows. Maintaining exit code fidelity is vital because build failures, test errors, and linter violations rely on accurate non-zero exit statuses. 

Additionally, this page details the `never_worse` output guard implemented in `src/core/guard.rs` [src/core/guard.rs:1-33](). This safety mechanism prevents filtered output from bloating token counts beyond the raw command's output size, protecting LLM context windows.

Sources: [src/core/guard.rs:1-33](), [src/cmds/git/diff_cmd.rs:36-104]()

---

## Why Exit Code Preservation Matters

Exit codes are the standard UNIX mechanism for processes to communicate success (`0`) or failure (non-zero) to their parent process. RTK operates as a transparent CLI proxy, requiring precise exit status propagation for:

- **CI/CD Pipelines**: GitHub Actions, GitLab CI, and other runners inspect exit codes to fail or pass build jobs.
- **Shell Scripts**: Conditional statements (`if rtk cargo test; then ...`) depend on accurate return values.
- **Command Chaining**: Operators like `&&` and `||` rely on exit codes to control execution flow.
- **LLM Agent Reliability**: Agents use exit codes to determine whether a code fix succeeded or if further iterations are needed.

Sources: [tests/search_error_test.rs:45-127](), [tests/guard_integration_test.rs:130-166]()

---

## Exit Code Flow Architecture

RTK captures the exit status of child processes during command execution and propagates them through the execution stack [src/core/runner.rs:91-157]().

Title: "RTK Execution and Exit Code Propagation"
```mermaid
graph TB
    User["User executes:<br/>rtk cargo test"]
    Main["src/main.rs"]
    Dispatch["Command Dispatch"]
    CargoRun["Command Module<br/>(e.g. cargo_cmd)"]
    Run["core::runner::run()"]
    RunStreaming["core::runner::run_streaming()"]
    ChildProc["Child Process<br/>(cargo test)"]
    StatusCheck{"exit_code != 0"}
    SkipFilter["skip_filter_on_failure"]
    RawPrint["Print Raw Output"]
    TimerTrack["TimedExecution::track()"]
    ReturnCode["Return i32 Exit Code"]
    ProcessExit["std::process::exit(code)"]

    User --> Main
    Main --> Dispatch
    Dispatch --> CargoRun
    CargoRun --> Run
    Run --> RunStreaming
    RunStreaming --> ChildProc
    ChildProc -->|"exit_code"| StatusCheck
    StatusCheck -->|"true"| SkipFilter
    StatusCheck -->|"false"| TimerTrack

    SkipFilter -->|"opts.skip_filter_on_failure"| RawPrint
    RawPrint --> TimerTrack
    TimerTrack --> ReturnCode
    ReturnCode --> ProcessExit
    ProcessExit -->|"terminates"| Shell["Shell receives code N"]
```

**Exit Code Propagation Flow**
This diagram shows the call path from `src/main.rs` through command execution modules. The child process status is captured during execution and returned as an `i32` value to the top-level dispatch logic.

Sources: [src/core/runner.rs:91-157]()

---

## Implementation Details

### Runner Integration
Shared wrappers in `src/core/runner.rs` handle tracking, error handling, and exit code propagation [src/core/runner.rs:91-216]().
1. **Capture**: `run_streaming` executes the command and yields an `ExitStatus` or `Output` object [src/core/runner.rs:107-110]().
2. **Conditional Filtering**: If `skip_filter_on_failure` is configured and the exit code is non-zero, raw output is immediately emitted to preserve debugging payloads [src/core/runner.rs:114-123]().
3. **Tracking Metrics**: `TimedExecution::track()` records duration and token metrics prior to returning the exit code [src/core/runner.rs:150-155]().
4. **Process Termination**: `src/main.rs` receives the exit code and terminates via `std::process::exit(code)`.

Sources: [src/core/runner.rs:91-216]()

---

## The "Never-Worse" Output Guard

The `never_worse` guard defined in `src/core/guard.rs` guarantees that RTK's filtered output never consumes more estimated tokens than the raw command output [src/core/guard.rs:1-33]().

### How it Works

The function compares estimated token counts using `estimate_tokens` on both the raw and filtered strings [src/core/guard.rs:24-33](). If filtered output exceeds raw output, the raw output is returned verbatim.

```rust
// src/core/guard.rs
pub fn never_worse<'a>(raw: &'a str, filtered: &'a str) -> &'a str {
    if estimate_tokens(filtered) > estimate_tokens(raw) {
        raw
    } else {
        filtered
    }
}
```

Sources: [src/core/guard.rs:24-33]()

### Exceptions to the Guard

1. **`rtk diff` Invisible Differences**: When comparing files where bytes differ but line structures match (e.g., CRLF vs. LF, or missing trailing newlines), `rtk diff` emits an explanatory message [src/cmds/git/diff_cmd.rs:114-123](). Raw comparison would show identical-looking text blocks, making the message exempt from size comparison [src/core/guard.rs:3-12]().
2. **JSON Schema Inspections**: Commands like `rtk json --keys-only` bypass the guard entirely because they render schema structures rather than raw payload values, where falling back to raw data would defeat the flag's purpose [src/core/guard.rs:18-22](), [src/cmds/system/json_cmd.rs:91-100]().

Sources: [src/core/guard.rs:3-23](), [src/cmds/git/diff_cmd.rs:114-123](), [src/cmds/system/json_cmd.rs:91-100]()

---

## Summary of Code Entities

Title: "Bridge: Natural Language to Code Entity Space"
```mermaid
graph LR
    subgraph "Core Guard & Diff Systems"
        GUARD["src/core/guard.rs"]
        DIFF["src/cmds/git/diff_cmd.rs"]
        JSON["src/cmds/system/json_cmd.rs"]
    end

    subgraph "Code Entities"
        NEVER_WORSE["guard::never_worse()"]
        ESTIMATE_TOKENS["tracking::estimate_tokens()"]
        COMPARE_FILES["diff_cmd::compare_files()"]
        RENDER_JSON["json_cmd::render_json()"]
    end

    GUARD --> NEVER_WORSE
    GUARD --> ESTIMATE_TOKENS
    DIFF --> COMPARE_FILES
    JSON --> RENDER_JSON
    RENDER_JSON --> NEVER_WORSE
```

| Entity | Role |
| :--- | :--- |
| `guard::never_worse()` | Evaluates token counts for raw vs filtered strings, returning the smaller representation [src/core/guard.rs:27-33](). |
| `tracking::estimate_tokens()` | Estimates token volume based on string length and content heuristics [src/core/guard.rs:24-24](). |
| `diff_cmd::compare_files()` | Handles diff comparison modes including `Identical`, `InvisibleDifference`, and `Lines` [src/cmds/git/diff_cmd.rs:114-123](). |
| `json_cmd::render_json()` | Applies JSON compression filtering while conditionally bypassing or engaging `never_worse` [src/cmds/system/json_cmd.rs:91-113](). |

Sources: [src/core/guard.rs:24-33](), [src/cmds/git/diff_cmd.rs:114-123](), [src/cmds/system/json_cmd.rs:91-113]()

---

# Page: Command Rewrite System

# Command Rewrite System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/TECHNICAL.md](docs/contributing/TECHNICAL.md)
- [docs/guide/getting-started/configuration.md](docs/guide/getting-started/configuration.md)
- [docs/usage/FEATURES.md](docs/usage/FEATURES.md)
- [src/core/config.rs](src/core/config.rs)
- [src/discover/README.md](src/discover/README.md)
- [src/discover/fish_script.rs](src/discover/fish_script.rs)
- [src/discover/lexer.rs](src/discover/lexer.rs)
- [src/discover/registry.rs](src/discover/registry.rs)
- [src/discover/rules.rs](src/discover/rules.rs)
- [src/discover/shell_wrapper.rs](src/discover/shell_wrapper.rs)
- [src/main.rs](src/main.rs)
- [tests/fish_wrap_test.rs](tests/fish_wrap_test.rs)
- [tests/rewrite_shell_wrapper_test.rs](tests/rewrite_shell_wrapper_test.rs)

</details>



## Purpose and Scope

The Command Rewrite System transforms raw shell command strings into their RTK-optimized equivalents before execution by an LLM agent. Operating as the core interception mechanism, it coordinates lexer tokenization, rule registry matching, security permission gates, compound command splitting, transparent prefix handling, and optional fish-script wrapping. All rewrite logic is centralized inside the RTK binary (`src/discover/`), allowing shell hooks to act as thin delegators.

---

## Lexer Tokenization and Syntax Analysis

Command parsing begins in `src/discover/lexer.rs`, which provides a single-pass state machine to turn raw command strings into structured tokens without altering quotes or escapes [src/discover/README.md:16-22]().

### Key Lexer Structures and Functions

- `TokenKind`: Categorizes tokens into `Arg`, `Operator`, `Pipe(PipeKind)`, `Redirect`, and `Shellism` [src/discover/lexer.rs:9-16]().
- `ParsedToken`: Struct carrying `kind`, `value`, and byte `offset` [src/discover/lexer.rs:18-23]().
- `tokenize(input)`: Full lexer yielding shell tokens respecting quotes and escapes [src/discover/lexer.rs:38-40]().
- `tokenize_with_newlines(input)`: Emits newline operator tokens outside quotes for line-split tracking [src/discover/lexer.rs:42-47]().
- `QuoteScan`: Byte walker utilizing shared quote-state transitions (`advance_quote_state`) to prevent drift across lexer utilities [src/discover/lexer.rs:49-104]().
- `ansi_c_quote_defeats_lexer`: Detects ANSI-C quoting divergences (`$'\''`) that invalidate standard lexing [src/discover/lexer.rs:109-133]().

**Lexer Tokenization Flow**
```mermaid
graph TB
    Raw["RawCmd(\"cargo test 2>&1 && git status\")"]
    Lexer["lexer::tokenize()"]
    QuoteScan["lexer::QuoteScan"]
    Tokens["Vec<ParsedToken>"]
    
    Raw --> Lexer
    Lexer --> QuoteScan
    QuoteScan --> Tokens
    
    Tokens --> Arg1["Arg(\"cargo\")"]
    Tokens --> Arg2["Arg(\"test\")"]
    Tokens --> Redir["Redirect(\"2>&1\")"]
    Tokens --> Op["Operator(\"&&\")"]
    Tokens --> Arg3["Arg(\"git\")"]
    Tokens --> Arg4["Arg(\"status\")"]
```
Sources: [src/discover/lexer.rs:1-203](), [src/discover/README.md:16-22]()

Sources: [src/discover/lexer.rs:1-203](), [src/discover/README.md:16-22]()

---

## Registry Matching and Classification

The registry (`src/discover/registry.rs`) maps raw command segments to specific `Classification` outcomes.

### Classification Enum

`Classification` defines three possible outcomes for a command segment [src/discover/registry.rs:19-32]():
- `Classification::Supported`: Provides `rtk_equivalent`, `category`, `estimated_savings_pct`, and `status`.
- `Classification::Unsupported`: Returns the `base_command` for execution passthrough.
- `Classification::Ignored`: Bypasses optimization entirely.

### Classification and Registry Flow
```mermaid
graph TB
    Command["classify_command(cmd)"]
    IgnoredCheck["Ignored Exact/Prefixes"]
    EnvStrip["ENV_PREFIX Regex"]
    Normalize["Path & Option Normalization"]
    RedirectCheck["Redirect & Destructive Check"]
    RegexMatch["RegexSet::matches()"]
    Result{Classification}
    
    Command --> IgnoredCheck
    IgnoredCheck -->|Hit| Ignored["Classification::Ignored"]
    IgnoredCheck -->|Miss| EnvStrip
    EnvStrip --> Normalize
    Normalize --> RedirectCheck
    RedirectCheck -->|Unsafe| Unsupported["Classification::Unsupported"]
    RedirectCheck -->|Safe| RegexMatch
    RegexMatch --> Result
    Result -->|Match| Supported["Classification::Supported"]
    Result -->|No Match| Unsupported
```
Sources: [src/discover/registry.rs:19-32](), [src/discover/registry.rs:57-115]()

### Classification Implementation Steps
1. **Ignored Filtering**: Commands matching `IGNORED_EXACT` or `IGNORED_PREFIXES` are immediately marked `Ignored` [src/discover/registry.rs:14-14]().
2. **Environment Stripping**: `ENV_PREFIX` strips environment assignments (`FOO=bar`) while preserving `sudo` (which is intentionally untouched to prevent running `rtk` under secure paths as root) [src/discover/registry.rs:66-72]().
3. **Normalization**: Global options like `git` (`GIT_GLOBAL_OPT`) and `pnpm` (`PNPM_GLOBAL_OPT`) are stripped before matching [src/discover/registry.rs:89-98]().
4. **Regex Matching**: Evaluates command patterns against compiled regex rules in `RULES` [src/discover/registry.rs:57-65]().

Sources: [src/discover/registry.rs:1-8611](), [src/discover/rules.rs:1-1191]()

---

## Rules, Patterns, and Pipeline Safety

Command rules are declared statically in `src/discover/rules.rs` via the `RULES` slice of `RtkRule` structs [src/discover/rules.rs:22-59]().

### Rule Schema and Pipeline Safety

`RtkRule` defines optimization metadata, category assignments, and subcommand savings [src/discover/rules.rs:22-32](). The `pipeline_safety` field controls where a command can be rewritten within a shell pipeline:

```rust
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PipelineSafety {
    None,
    ProducerOnly,
    FinalOnly,
    Both,
}
```[src/discover/rules.rs:3-10]()

- `ProducerOnly`: Safe to rewrite at the start of a pipeline (e.g., `git status | head -n 5`) [src/discover/rules.rs:13-15]().
- `FinalOnly`: Safe only as a consumer stage [src/discover/rules.rs:17-19]().
- `Both`: Safe as both producer and consumer (e.g., `grep`, `rg`) [src/discover/rules.rs:9-9]().
- `None`: Excluded from pipeline rewriting [src/discover/rules.rs:5-5]().

Sources: [src/discover/rules.rs:1-1191](), [src/discover/README.md:24-25]()

---

## Transparent Prefixes and Environment Handling

The rewrite engine handles transparent wrappers and environment configurations before matching rules.

- **Environment Prefixes**: Assignments like `FOO="bar baz" env git status` are stripped and re-prepended around the rewritten command [src/discover/registry.rs:66-86]().
- **Transparent Wrappers**: Configured via `hooks.transparent_prefixes` in `config.toml` (e.g., `docker exec mycontainer`, `poetry run`, `direnv exec .`), allowing persistent project wrappers to sit in front of rules without breaking them [src/core/config.rs:126-145]().
- **Built-in Shell Prefixes**: `SHELL_PREFIX_BUILTINS` (`noglob`, `command`, `builtin`, `exec`, `nocorrect`) are handled natively [src/core/config.rs:139-140]().

Sources: [src/core/config.rs:119-166](), [src/discover/registry.rs:66-86]()

---

## Compound Commands and Quoted Shell Wrappers

Compound commands (`&&`, `||`, `;`, `&`, and pipes `|`) are recursively partitioned and rewritten by `rewrite_compound` [src/discover/README.md:24-27]().

### Quoted Shell Wrappers (`shell_wrapper.rs`)

When commands wrap scripts via `-c` (e.g., `bash -c 'git status && cargo test'`), `src/discover/shell_wrapper.rs` parses the conservative subset of quoted shell scripts [src/discover/shell_wrapper.rs:1-3]().
- `SUPPORTED_SHELLS`: Recognizes `sh`, `bash`, `zsh`, and `fish`, mapping each to its respective `ShellDialect` [src/discover/shell_wrapper.rs:14-19]().
- `parse_shell_wrapper`: Locates the shell executable, extracts the `-c` script argument under single or double quotes, and ensures no dangerous shell expansion breaks the layout [src/discover/shell_wrapper.rs:54-98]().

Sources: [src/discover/shell_wrapper.rs:1-329](), [src/discover/README.md:26-26]()

---

## Fish-Script Wrapping

For hosts evaluating command strings with a strict POSIX parser, fish-only syntax (`if ... end`, `; and`) fails before RTK can process it. `src/discover/fish_script.rs` classifies and wraps unambiguously fish scripts [src/discover/fish_script.rs:1-12]() when `hooks.wrap_fish_scripts = true` [src/core/config.rs:155-165]().

- `try_wrap`: Validates that a script contains provable fish keywords (`end`, `begin`, `switch`, `and`, `or`, `not`), lacks POSIX-only markers (`then`, `fi`, `do`, `done`), avoids unattestable constructs, and encapsulates the script into:
  ```bash
  rtk run --shell fish -c '<script>'
  ```[src/discover/fish_script.rs:43-133]()

Sources: [src/discover/fish_script.rs:1-692](), [src/core/config.rs:155-165]()

---

# Page: Argument Tokenizer

# Argument Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing/ARCHITECTURE.md](docs/contributing/ARCHITECTURE.md)
- [docs/contributing/CODING_PRACTICES.md](docs/contributing/CODING_PRACTICES.md)
- [src/cmds/README.md](src/cmds/README.md)
- [src/cmds/dotnet/dotnet_cmd.rs](src/cmds/dotnet/dotnet_cmd.rs)
- [src/cmds/git/README.md](src/cmds/git/README.md)
- [src/cmds/go/go_cmd.rs](src/cmds/go/go_cmd.rs)
- [src/cmds/go/golangci_cmd.rs](src/cmds/go/golangci_cmd.rs)
- [src/cmds/system/search.rs](src/cmds/system/search.rs)
- [src/core/README.md](src/core/README.md)
- [src/core/arg_tokenizer.rs](src/core/arg_tokenizer.rs)
- [src/core/arg_tokenizer/differential.rs](src/core/arg_tokenizer/differential.rs)
- [src/core/arg_tokenizer/frozen.rs](src/core/arg_tokenizer/frozen.rs)
- [tests/search_stdin_test.rs](tests/search_stdin_test.rs)

</details>



This page documents the `src/core/arg_tokenizer.rs` module, which provides a shared tokenizer for re-classifying command-line arguments into flags, their values, and positionals. It supports various command-line dialects and offers helper functions for inspecting parsed arguments. This module is crucial for enabling flag-aware filtering and command rewriting across RTK.

## Purpose and Scope

The `arg_tokenizer` module `[src/core/arg_tokenizer.rs:1-9]()` is a core component that parses command-line arguments, identifying flags, their attached or separate values, and positional arguments. It is designed to be dialect-aware, supporting common argument parsing conventions like Posix, MSBuild, CommonsCli, and GoFlag. This allows RTK to accurately understand the intent of a command, even when arguments are presented in different styles. The module provides a robust way to inspect arguments, which is essential for implementing intelligent filtering strategies that respect user-specified verbosity or output formats.

It is explicitly designed to be used after `args_utils::restore_double_dash` has processed the arguments, ensuring that any `--` separators are handled correctly `[src/core/arg_tokenizer.rs:1-9]()`.

Sources:
* `[src/core/arg_tokenizer.rs:1-9]()`

## Dialects

The `arg_tokenizer` module supports several command-line dialects, each defining specific rules for argument parsing. These dialects are represented by the `Dialect` enum `[src/core/arg_tokenizer/mod.rs:500-505]()` (or referenced through re-exports in `[src/core/arg_tokenizer.rs]()`).

### Posix

The `Posix` dialect adheres to the traditional Unix/Posix command-line argument conventions.

Key characteristics:
* **Single-dash short options**: `-a`, `-b`, `-abc` (clusters of boolean flags).
* **Double-dash long options**: `--verbose`, `--file=name.txt`.
* **Value attachment**: Values can be attached with `=` for long options (`--file=name.txt`) or directly for short options (`-ooutfile`).
* **`--` separator**: Arguments after `--` are treated as positional arguments and not parsed as flags.

### MSBuild

The `Msbuild` dialect is tailored for Microsoft Build Engine (MSBuild) command-line arguments.

Key characteristics:
* **Slash-prefixed options**: `/property:value`, `/target:Build`.
* **Value attachment**: Values are typically attached with `:` for slash-prefixed options.
* **Case-insensitivity**: Flag names are often case-insensitive.

### CommonsCli

The `CommonsCli` dialect is inspired by Apache Commons CLI, commonly used in Java applications.

Key characteristics:
* **Single-dash long options**: `-verbose`, `-file name.txt`.
* **Value attachment**: Values can be separate tokens (`-file name.txt`) or attached (`-Dkey=value`).

### GoFlag

The `GoFlag` dialect follows the conventions of Go's `flag` package.

Key characteristics:
* **Single-dash long options**: `-verbose`, `-file name.txt`.
* **Value attachment**: Values can be separate tokens (`-file name.txt`) or attached (`-file=name.txt`).

### Dialect Configuration

Each `Dialect` is configured with specific parsing rules, including how single dashes are interpreted (`SingleDash`), how flag names are matched (`NameCase`), and the role of the `--` separator (`DashDashRole`).

```mermaid
graph TD
    subgraph "DialectConfiguration"
        D[Dialect] --> SD(SingleDash);
        D --> NC(NameCase);
        D --> DDR(DashDashRole);
    end

    SD -- "e.g., -f is short, -file is long" --> SD_Posix[Posix];
    SD -- "e.g., -f is long, -file is long" --> SD_CommonsCli[CommonsCli];
    SD -- "e.g., -f is long, -file is long" --> SD_GoFlag[GoFlag];
    SD -- "e.g., /f is long, /file is long" --> SD_Msbuild[Msbuild];

    NC -- "e.g., --flag vs --FLAG" --> NC_Folded[Folded (case-insensitive)];
    NC -- "e.g., --flag vs --FLAG" --> NC_Sensitive[Sensitive (case-sensitive)];

    DDR -- "e.g., -- ends options" --> DDR_EndsOptions[EndsOptions];
    DDR -- "e.g., -- is a positional" --> DDR_Positional[Positional];
    DDR -- "e.g., -- is ignored" --> DDR_Ignored[Ignored];
```
**Diagram: Dialect Configuration**

Sources:
* `[src/core/arg_tokenizer.rs:1-1448]()`

## Token and TokenKind

The core output of the tokenizer is a `Vec<Token>` `[src/core/arg_tokenizer:32]()`, where each `Token` represents a classified unit of an argument slice.

### TokenKind

The `TokenKind` enum `[src/core/arg_tokenizer.rs:12-28]()` categorizes each token:
* `DashDash`: Represents the literal `--` separator `[src/core/arg_tokenizer.rs:13-15]()`.
* `Long`: A long option, e.g., `--name` `[src/core/arg_tokenizer.rs:16]()`.
* `Positional`: A free-standing argument or a value consumed by a preceding flag `[src/core/arg_tokenizer.rs:20-22]()`.
* `Short`: A short option, e.g., `-x` or part of a cluster like `-xyz` `[src/core/arg_tokenizer.rs:23-28]`.

### Token Structure

The `Token` struct `[src/core/arg_tokenizer.rs:32-61]()` holds detailed information about each parsed argument:
* `kind`: The `TokenKind` of the argument `[src/core/arg_tokenizer.rs:33]()`.
* `text`: The flag name (without leading dashes) or the raw text for positionals `[src/core/arg_tokenizer.rs:35-36]()`.
* `attached`: Any value directly attached to the flag, e.g., `value` in `--flag=value` `[src/core/arg_tokenizer.rs:38-39]()`.
* `linked`: An `Option<usize>` indicating the index of a linked token `[src/core/arg_tokenizer.rs:41-45]()`.
* `source_index`: The index of the original argument in the input slice `[src/core/arg_tokenizer.rs:47-50]()`.
* `double_dash`: `true` if a `Long` token was prefixed with `--` `[src/core/arg_tokenizer.rs:52-55]()`.
* `slash`: `true` for `/flag` spellings in dialects like MSBuild `[src/core/arg_tokenizer.rs:57-60]()`.

### Key Methods

* `value(&self, tokens: &[Token<'a>]) -> Option<&'a str>`: Returns the value associated with a flag `[src/core/arg_tokenizer.rs:67-81]()`.
* `is_free_positional(&self) -> bool`: Checks if a token is a genuine free-standing positional argument `[src/core/arg_tokenizer.rs:85-87]()`.

```mermaid
graph TD
    A[InputArguments: Vec<String>] --> B{tokenize_grammar};
    B --> C[Vec<Token>];

    subgraph "TokenStructure"
        T[Token] --> TK(kind: TokenKind);
        T --> TX(text: &str);
        T --> AT(attached: Option<&str>);
        T --> LI(linked: Option<usize>);
        T --> SI(source_index: usize);
        T --> DD(double_dash: bool);
        T --> SL(slash: bool);
    end

    subgraph "TokenKindEnum"
        TK_DD[DashDash];
        TK_L[Long];
        TK_P[Positional];
        TK_S[Short];
    end

    TK --> TK_DD;
    TK --> TK_L;
    TK --> TK_P;
    TK --> TK_S;

    C --> T;
```
**Diagram: Tokenization Process and Structure**

Sources:
* `[src/core/arg_tokenizer.rs:12-28]()`
* `[src/core/arg_tokenizer.rs:32-61]()`
* `[src/core/arg_tokenizer.rs:67-81]()`
* `[src/core/arg_tokenizer.rs:85-87]()`

## Flag Inspection Helpers

The `arg_tokenizer` module provides several helper functions to inspect the tokenized arguments, making it easier for command modules to determine the presence and values of specific flags.

* `is_digit_run(text: &str) -> bool`: Checks if a string consists solely of ASCII digits `[src/core/arg_tokenizer.rs:95-97]()`.
* `flag_name_matches(text: &str, name: &str, dialect: Dialect) -> bool`: Compares a flag's `text` against a target `name` `[src/core/arg_tokenizer.rs:99-104]()`.
* `dashdash_index(tokens: &[Token<'_>]) -> Option<usize>`: Returns the index of the `--` token if present `[src/core/arg_tokenizer.rs:110-112]()`.
* `before_dashdash<'t, 'a>(tokens: &'t [Token<'a>]) -> &'t [Token<'a>]`: Returns the slice of tokens appearing before the `--` separator `[src/core/arg_tokenizer.rs:119-124]()`.
* `has_flag(tokens: &[Token<'_>], dialect: Dialect, name: &str) -> bool`: Checks if a flag exists in the token list.
* `has_double_dash_flag(tokens: &[Token<'_>], dialect: Dialect, name: &str) -> bool`: Checks for flags prefixed with `--`.
* `flag_value<'a>(tokens: &[Token<'a>], dialect: Dialect, name: &str) -> Option<&'a str>`: Retrieves the value of a flag.
* `double_dash_flag_value<'a>(tokens: &[Token<'a>], dialect: Dialect, name: &str) -> Option<&'a str>`: Retrieves the value of a `--`-prefixed flag.

These helpers are used extensively by command modules to adapt filtering logic, such as `src/cmds/dotnet/dotnet_cmd.rs` `[src/cmds/dotnet/dotnet_cmd.rs:42-43, 112-113]()` and `src/cmds/system/search.rs` `[src/cmds/system/search.rs:143-148]()`.

```mermaid
graph TD
    subgraph "ArgumentTokenizer"
        T[tokenize_grammar] --> V[Vec<Token>];
    end

    subgraph "FlagInspectionHelpers"
        H1[has_flag] --> V;
        H2[has_double_dash_flag] --> V;
        H3[flag_value] --> V;
        H4[double_dash_flag_value] --> V;
        H5[dashdash_index] --> V;
        H6[before_dashdash] --> V;
        H7[is_digit_run] --> V;
        H8[flag_name_matches] --> V;
    end

    V --> H1;
    V --> H2;
    V --> H3;
    V --> H4;
    V --> H5;
    V --> H6;
    V --> H7;
    V --> H8;
```
**Diagram: Flag Inspection Helpers**

Sources:
* `[src/core/arg_tokenizer.rs:95-124]()`
* `[src/cmds/dotnet/dotnet_cmd.rs:42-43]()`
* `[src/cmds/system/search.rs:143-148]()`

## Differential and Frozen Grammar Tests

The `arg_tokenizer` module includes robust testing to ensure stability and correctness across various command-line argument styles.

### Differential Tests

Found in `src/core/arg_tokenizer/differential.rs`, these tests compare the output of the current tokenizer implementation against a frozen snapshot of behavior:
* **Exhaustive Argument Vectors**: Tests cover argument vectors up to four tokens long `[src/core/arg_tokenizer/differential.rs]()`.
* **Grammar Variations**: Tested with multiple value-taking predicate configurations.
* **Token-for-Token Comparison**: Asserts identical structures for `TokenKind`, `text`, `attached`, `linked`, `source_index`, `double_dash`, and `slash`.

### Frozen Grammar

The `src/core/arg_tokenizer/frozen.rs` module contains the "frozen" reference snapshot, preventing accidental regression of argument parsing semantics across dialects.

Sources:
* `[src/core/arg_tokenizer/differential.rs]()`
* `[src/core/arg_tokenizer/frozen.rs]()`

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/cloud/mod.rs](src/cmds/cloud/mod.rs)
- [src/cmds/dotnet/mod.rs](src/cmds/dotnet/mod.rs)
- [src/cmds/git/mod.rs](src/cmds/git/mod.rs)
- [src/cmds/go/mod.rs](src/cmds/go/mod.rs)
- [src/cmds/js/mod.rs](src/cmds/js/mod.rs)
- [src/cmds/python/mod.rs](src/cmds/python/mod.rs)
- [src/cmds/ruby/mod.rs](src/cmds/ruby/mod.rs)
- [src/cmds/rust/mod.rs](src/cmds/rust/mod.rs)
- [src/cmds/system/mod.rs](src/cmds/system/mod.rs)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of RTK's command integration system, command dispatch flow, and ecosystem categorization. RTK integrates with over 100 commands across multiple language ecosystems to minimize LLM token consumption through intelligent filtering, failure extraction, and structured output parsing.

As a parent page, this section summarizes the command routing architecture and provides entry points to specialized child pages for each ecosystem. For detailed implementation mechanics, see the ecosystem-specific child pages:

*   **JVM and Scala Tools (#4.1)** — Gradle/gradlew, Maven/mvnd (`SurefireBlock` state machine, reactor), and sbt integrations in `src/cmds/jvm/` and `src/cmds/scala/`.
*   **JavaScript/TypeScript Tools (#4.2)** — Cover `src/cmds/js/`: `lint`, `tsc`, `vitest`, `playwright`, `next`, `ng`, `prettier`, `prisma`, `pnpm`, `npm`, `bun`, `deno`.
*   **Python Tools (#4.3)** — Document `ruff`, `mypy`, `pytest`, `pip`, `uv`, `sqlfluff` implementations in `src/cmds/python/`.
*   **Go Tools (#4.4)** — Explain `go test`/`build`/`vet` NDJSON streaming and `golangci-lint` v1/v2 JSON handling in `src/cmds/go/`.
*   **Rust Tools (#4.5)** — Detail `cargo build`/`test`/`clippy`/`check`/`nextest`/`install` handlers and JSON diagnostics grouping in `src/cmds/rust/`.
*   **.NET Tools (#4.6)** — Document `src/cmds/dotnet/`: build/test/restore/format wrappers, binlog parsing, TRX parsing, and test runner mode detection (MTP vs VSTest).
*   **PHP and Ruby Tools (#4.7)** — Cover `src/cmds/php/` (php, artisan, phpunit, phpstan, pest, paratest, phpt, ecs, pint) and `src/cmds/ruby/` (rake, rspec, rubocop).
*   **File and Search Operations (#4.8)** — Cover `ls`, `read`, `tree`, `find`, `grep`/`rg`, `ast-grep`, `wc`, `json`, `diff`, `summary`, `env`, `ctest` in `src/cmds/system/` and `NOISE_DIRS` filtering.
*   **Git and Forge Tools (#4.9)** — Document `rtk git` subcommands, `gt_cmd` routing, diff condensation, and `gh`/`glab` forge CLI filters.
*   **Cloud and Container Tools (#4.10)** — Document `src/cmds/cloud/`: `docker`/`kubectl`/`oc` containers, `aws` CLI service filters, `curl`, `wget`, `psql`, and `pulumi`/`terraform` TOML filters.

Sources: [src/cmds/js/mod.rs:1-12](), [src/cmds/system/mod.rs:1-17](), [src/cmds/cloud/mod.rs:1-5](), [src/cmds/go/mod.rs:1-2](), [src/cmds/python/mod.rs:1-6](), [src/cmds/dotnet/mod.rs:1-4](), [src/cmds/git/mod.rs:1-5](), [src/cmds/rust/mod.rs:1-2](), [src/cmds/ruby/mod.rs:1-3]()

---

## Command Dispatch System

### Architecture and Routing

RTK coordinates command execution via a central Clap-derived command router that maps user inputs to specialized ecosystem modules. Ecosystem subdirectories utilize module declaration structures (such as `automod::dir!` or explicit module declarations) to organize command handlers.

**Diagram: Natural Language to Code Entity Mapping (Command Dispatch)**

```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        U1[""List directory contents""]
        U2[""Run JavaScript unit tests""]
        U3[""Check Rust package diagnostics""]
        U4[""Execute Python linter""]
    end

    subgraph "Code Entity Space (RTK Internals)"
        CmdEnum[""Commands enum (main.rs)""]
        SysMod[""src/cmds/system/ls.rs""]
        JsMod[""src/cmds/js/vitest_cmd.rs""]
        RustMod[""src/cmds/rust/cargo_cmd.rs""]
        PyMod[""src/cmds/python/ruff_cmd.rs""]
    end

    U1 --> CmdEnum
    U2 --> CmdEnum
    U3 --> CmdEnum
    U4 --> CmdEnum

    CmdEnum -->|Ls variant| SysMod
    CmdEnum -->|Vitest variant| JsMod
    CmdEnum -->|Cargo variant| RustMod
    CmdEnum -->|Ruff variant| PyMod
```

Sources: [src/cmds/system/mod.rs:1-17](), [src/cmds/js/mod.rs:1-12](), [src/cmds/rust/mod.rs:1-2](), [src/cmds/python/mod.rs:1-6]()

---

### Command Execution Lifecycle

When an integrated command is invoked, RTK intercepts the execution stream, spawns the underlying child process, and processes stdout/stderr via specialized parsers or streaming filters before persisting token metrics.

**Diagram: Ecosystem Execution Lifecycle**

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant Router as "main.rs"
    participant Runner as "src/core/runner.rs"
    participant Parser as "OutputParser Framework"
    participant Child as "Child Process (Tool)"

    User->>Router: "rtk <command> [args]"
    Router->>Runner: "dispatch(Commands)"
    Runner->>Child: "spawn(stdout=Piped)"
    Child-->>Runner: "Stream Raw Bytes"
    Runner->>Parser: "feed_line / filter stream"
    Parser-->>Runner: "Optimized Output"
    Runner->>User: "Print Filtered Output & Exit Code"
```

Sources: [src/cmds/system/mod.rs:1-17](), [src/cmds/js/mod.rs:1-12]()

---

## Ecosystem Categories and Child Pages

### 4.1 JVM and Scala Tools
JVM and Scala integrations handle build systems and test runners that typically emit verbose compiler output and build traces. Handlers parse reactor outcomes, task graphs, and Surefire test reports.
* For details, see JVM and Scala Tools (#4.1).

Sources: [src/cmds/jvm/](/)

### 4.2 JavaScript/TypeScript Tools
JavaScript and TypeScript integrations (`src/cmds/js/`) wrap linters, type checkers, and test frameworks such as `tsc`, `vitest`, `playwright`, `pnpm`, and `npm`. They leverage structured output parsers to reduce node_modules build noise.
* For details, see JavaScript/TypeScript Tools (#4.2).

Sources: [src/cmds/js/mod.rs:1-12]()

### 4.3 Python Tools
Python tool wrappers (`src/cmds/python/`) process output from code quality and dependency tools including `ruff`, `mypy`, `pytest`, `pip`, `uv`, and `sqlfluff`.
* For details, see Python Tools (#4.3).

Sources: [src/cmds/python/mod.rs:1-6]()

### 4.4 Go Tools
Go tool integrations (`src/cmds/go/`) parse NDJSON streams from `go test` and structured diagnostics from `golangci-lint` to isolate failing packages and test functions.
* For details, see Go Tools (#4.4).

Sources: [src/cmds/go/mod.rs:1-2]()

### 4.5 Rust Tools
Rust tool wrappers (`src/cmds/rust/`) handle `cargo` subcommands (`build`, `test`, `clippy`, `check`, `nextest`, `install`), grouping compiler errors and test failures.
* For details, see Rust Tools (#4.5).

Sources: [src/cmds/rust/mod.rs:1-2]()

### 4.6 .NET Tools
.NET command integrations (`src/cmds/dotnet/`) provide specialized parsing for binary logs (`binlog`), test result files (`trx`), and dotnet CLI wrappers (`build`, `test`, `restore`, `format`).
* For details, see .NET Tools (#4.6).

Sources: [src/cmds/dotnet/mod.rs:1-4]()

### 4.7 PHP and Ruby Tools
PHP and Ruby integrations (`src/cmds/php/`, `src/cmds/ruby/`) handle testing frameworks, static analysis tools, and task runners like `rake`, `rspec`, `rubocop`, `phpunit`, and `pest`.
* For details, see PHP and Ruby Tools (#4.7).

Sources: [src/cmds/ruby/mod.rs:1-3]()

### 4.8 File and Search Operations
System operations (`src/cmds/system/`) manage high-frequency utility commands like `ls`, `read`, `tree`, `find`, `grep`/`rg`, `ast-grep`, `json`, and `diff`, incorporating `NOISE_DIRS` exclusion filters.
* For details, see File and Search Operations (#4.8).

Sources: [src/cmds/system/mod.rs:1-17]()

### 4.9 Git and Forge Tools
Git and forge integrations (`src/cmds/git/`) condense diff output, route `rtk git` subcommands, and filter forge CLI payloads from `gh` and `glab`.
* For details, see Git and Forge Tools (#4.9).

Sources: [src/cmds/git/mod.rs:1-5]()

### 4.10 Cloud and Container Tools
Cloud and container command modules (`src/cmds/cloud/`) sanitize output for container engines (`docker`, `kubectl`), cloud CLIs (`aws`), network tools (`curl`, `wget`), databases (`psql`), and infrastructure-as-code utilities (`pulumi`, `terraform`).
* For details, see Cloud and Container Tools (#4.10).

Sources: [src/cmds/cloud/mod.rs:1-5]()

---

# Page: JVM and Scala Tools

# JVM and Scala Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/jvm/README.md](src/cmds/jvm/README.md)
- [src/cmds/jvm/gradlew_cmd.rs](src/cmds/jvm/gradlew_cmd.rs)
- [src/cmds/jvm/mvn_cmd.rs](src/cmds/jvm/mvn_cmd.rs)
- [src/cmds/scala/sbt_cmd.rs](src/cmds/scala/sbt_cmd.rs)
- [src/lib.rs](src/lib.rs)
- [tests/fixtures/mvn_test_compile_fail_slice_raw.txt](tests/fixtures/mvn_test_compile_fail_slice_raw.txt)
- [tests/fixtures/sbt/sbt_it_test_pass.txt](tests/fixtures/sbt/sbt_it_test_pass.txt)
- [tests/fixtures/sbt/sbt_test_mockito_fail.txt](tests/fixtures/sbt/sbt_test_mockito_fail.txt)
- [tests/fixtures/sbt/sbt_test_munit_fail.txt](tests/fixtures/sbt/sbt_test_munit_fail.txt)
- [tests/fixtures/sbt/sbt_test_munit_pass.txt](tests/fixtures/sbt/sbt_test_munit_pass.txt)
- [tests/fixtures/sbt/sbt_test_scalamock_fail.txt](tests/fixtures/sbt/sbt_test_scalamock_fail.txt)

</details>



The JVM and Scala tools module in RTK provides intelligent output filtering for Apache Maven, Maven Daemon (`mvnd`), Gradle, the Gradle Wrapper (`gradlew`), and Scala's SBT. It reduces the high volume of noise typical in JVM build systems—such as daemon status messages, task progress, and verbose test logs—while preserving critical signal like compiler errors, lint warnings, and actionable test failures.

Sources: [src/cmds/jvm/README.md:1-10](), [src/cmds/scala/sbt_cmd.rs:1-125]()

## Maven (`mvn_cmd.rs`)

The Maven integration is implemented as a state-machine parser capable of handling block collapse and multi-module reactor summaries that static filters cannot express [src/cmds/jvm/mvn_cmd.rs:1-7]().

### Phase Detection and Routing
RTK identifies the Maven lifecycle phase by scanning arguments and goals to apply the appropriate filter function [src/cmds/jvm/README.md:12-20]().

| Phase | Target Goals | Filter Logic |
| :--- | :--- | :--- |
| **Test** | `test`, `integration-test` | `filter_surefire` [src/cmds/jvm/README.md:16]() |
| **Compile** | `compile`, `test-compile` | `filter_compile` [src/cmds/jvm/README.md:17]() |
| **Package** | `package`, `install`, `verify`, `deploy` | `filter_package` [src/cmds/jvm/README.md:18]() |
| **Passthrough** | `clean`, `site`, plugin goals (`:`), or empty | `run_passthrough` [src/cmds/jvm/README.md:19]() |

Sources: [src/cmds/jvm/README.md:12-20]()

### Surefire Block Collapse
In `Test` phase, RTK buffers output between `[INFO] Running <Class>` and the `Tests run: ...` close line [src/cmds/jvm/mvn_cmd.rs:37-63]().
- **Passing tests:** The entire block is dropped silently if `Failures: 0` and `Errors: 0` [src/cmds/jvm/README.md:26]() (via `filter_surefire`).
- **Failing tests:** The block is emitted, but framework-specific stack frames are stripped via a deny-list [src/cmds/jvm/README.md:26]().
- **Failure Cap:** Emitted failing classes are capped by `MAX_MVN_FAILING_CLASSES` (standard `CAP_WARNINGS` limit) to prevent token bloat in massive regressions [src/cmds/jvm/mvn_cmd.rs:23-25]().

Sources: [src/cmds/jvm/mvn_cmd.rs:23-63](), [src/cmds/jvm/README.md:26]()

### Maven Data Flow
The following diagram maps the flow from Maven output to filtered result using internal state identifiers.

**Diagram: "Maven Phase and State Routing"**
```mermaid
graph TD
    A["rtk mvn install"] --> B["detect_phase"]
    B -- "MvnPhase::Package" --> C["filter_package"]
    B -- "MvnPhase::Test" --> D["filter_surefire"]
    
    subgraph "src/cmds/jvm/mvn_cmd.rs"
        D --> E["in_block state"]
        E --> F["Buffer lines"]
        E --> G["CLOSE regex"]
        G --> H["Failures > 0"]
        H --> I["Flush Buffer Stripped"]
    end
    
    subgraph "Core Constants"
        I --> J["MAX_MVN_FAILING_CLASSES"]
    end
```
Sources: [src/cmds/jvm/mvn_cmd.rs:23-66](), [src/cmds/jvm/README.md:12-20]()

### SurefireBlock State Machine
The `filter_surefire` function in `mvn_cmd.rs` implements a state machine to handle the complex output of Maven Surefire/Failsafe plugins. This state machine is crucial for collapsing successful test output while preserving and formatting failures.

**Diagram: "SurefireBlock State Machine"**
```mermaid
stateDiagram-v2
    direction LR
    state "Initial" as Initial
    state "OutsideBlock" as OutsideBlock
    state "InsideBlock" as InsideBlock
    state "FailureTrail" as FailureTrail

    Initial --> OutsideBlock: "Start processing"
    OutsideBlock --> InsideBlock: "RUNNING regex match"
    OutsideBlock --> OutsideBlock: "Keep or drop line"
    InsideBlock --> OutsideBlock: "CLOSE regex match"
    InsideBlock --> InsideBlock: "Buffer lines"
    OutsideBlock --> FailureTrail: "Per-test subline match"
    InsideBlock --> FailureTrail: "Per-test subline match"
    FailureTrail --> FailureTrail: "Stack trace lines"
    FailureTrail --> OutsideBlock: "Non-blank disarm"
    FailureTrail --> OutsideBlock: "Blank separator re-arm"
```
The state machine transitions are as follows:
1. **`OutsideBlock`**: The default state. Lines are either kept (e.g., module banners, build status) or dropped (e.g., plugin banners, progress).
   - If a line matches the `RUNNING` regex (`[INFO] Running com.example.app.FooTest`), the state transitions to `InsideBlock` [src/cmds/jvm/mvn_cmd.rs:37-49]().
   - If a line matches per-test sublines, the state transitions to `FailureTrail` [src/cmds/jvm/README.md:27]().
2. **`InsideBlock`**: Active when processing a test class's output. All lines are buffered.
   - If a line matches the `CLOSE` regex, the block is evaluated [src/cmds/jvm/mvn_cmd.rs:59-63](). If failures/errors exist, the buffered content is emitted; otherwise, it's discarded [src/cmds/jvm/README.md:26]().
3. **`FailureTrail`**: Entered when a specific test failure line is detected. This handles multi-failure classes where Surefire 3.x emits multiple detail blocks under a single close line [src/cmds/jvm/README.md:27]().

Sources: [src/cmds/jvm/mvn_cmd.rs:37-63](), [src/cmds/jvm/README.md:26-28]()

### Maven Daemon (`mvnd`) Integration
RTK provides specific support for `mvnd` (Maven Daemon) through the `run_daemon` function, which shares phase detection and filtering logic with `mvn` but handles daemon-specific output quirks [src/cmds/jvm/README.md:31-33]().

Key `mvnd` behaviors handled:
- **`[INFO]`-prefixed blanks**: The daemon logger prefixes even empty lines with `[INFO] `, which is accounted for in `is_blank_separator` to correctly terminate Surefire failure trails [src/cmds/jvm/README.md:32]().
- **Parallel-reactor lanes**: `mvnd` builds multi-module reactors in parallel, interleaving output with `[module] ` prefixes. RTK's prefix-stripped view assigns each module its own `SurefireLane` so a passing close from one module doesn't incorrectly attribute to another's open block [src/cmds/jvm/README.md:33]().
  - Unprefixed raw lines are routed to the lane in an active **failure trail** before any lane merely holding an open block (`raw_owner`) [src/cmds/jvm/README.md:33]().
  - Ambiguous lines are preserved verbatim [src/cmds/jvm/README.md:33]().
  - The `[ERROR] Failures:` budget remains reactor-wide (`FailuresSummaryCap`), ensuring interleaved per-module summaries share one cap [src/cmds/jvm/README.md:33]().

Sources: [src/cmds/jvm/README.md:31-35]()

## Gradle (`gradlew_cmd.rs`)

The Gradle integration uses a streaming filter approach because Gradle output is task-line-based rather than the rigid block structure of Maven Surefire [src/cmds/jvm/README.md:7]().

### Task Detection
RTK identifies the Gradle operation by inspecting the last relevant task in the command arguments [src/cmds/jvm/gradlew_cmd.rs:32-65]().

| Task Type | Keywords | Internal Enum |
| :--- | :--- | :--- |
| **Build** | `assemble`, `build`, `bundle`, `install` | `GradlewTask::Build` [src/cmds/jvm/gradlew_cmd.rs:47-52]() |
| **Test** | `test`, `check` | `GradlewTask::Test` [src/cmds/jvm/gradlew_cmd.rs:45-56]() |
| **ConnectedTest** | `connected` | `GradlewTask::ConnectedTest` [src/cmds/jvm/gradlew_cmd.rs:43-44]() |
| **Lint** | `lint`, `ktlint`, `detekt` | `GradlewTask::Lint` [src/cmds/jvm/gradlew_cmd.rs:53-54]() |
| **Dependencies** | `dependencies` | `GradlewTask::Dependencies` [src/cmds/jvm/gradlew_cmd.rs:57-58]() |

Sources: [src/cmds/jvm/gradlew_cmd.rs:32-65]()

### Filtering Logic
- **Build (Streaming):** Uses `BuildLineFilter` to drop daemon messages, progress percentages, and task headers (`> Task :`) in real-time while preserving compiler errors [src/cmds/jvm/gradlew_cmd.rs:105-119](), [src/cmds/jvm/gradlew_cmd.rs:180-196]().
- **Android Connected Tests:** Specifically handles the high-volume noise generated by ADB for instrumentation tests [src/cmds/jvm/gradlew_cmd.rs:150-156]().
- **Verbose Bypass:** Flags like `--stacktrace`, `--info`, or `--debug` trigger `run_passthrough`, disabling all filtering [src/cmds/jvm/gradlew_cmd.rs:122-129]().

Sources: [src/cmds/jvm/gradlew_cmd.rs:105-175]()

## Scala/SBT (`sbt_cmd.rs`)

The SBT integration provides filtering for Scala projects, supporting standard ScalaTest, MUnit, and Mockito/ScalaMock output formats [src/cmds/scala/sbt_cmd.rs:10-53]().

### Command Routing
SBT tasks are routed based on whether they are scoped (e.g., `Test/test`) or standard tasks [src/cmds/scala/sbt_cmd.rs:69-72]().
- **Test Tasks:** `test`, `testOnly`, `testQuick`, and integration tests (e.g., `it:test`) use `filter_sbt_test` [src/cmds/scala/sbt_cmd.rs:56-67](), [src/cmds/scala/sbt_cmd.rs:114-116]().
- **Compile/Run:** `compile` and `run` tasks use specific compacting filters [src/cmds/scala/sbt_cmd.rs:118-124]().

Sources: [src/cmds/scala/sbt_cmd.rs:54-125]()

### SBT Filtering Strategy
- **Noise Reduction:** Strips SBT startup banners, project loading messages, and dependency resolution noise using `NOISE_RE` [src/cmds/scala/sbt_cmd.rs:48-52]().
- **Test Success:** Collapses passing test suites into a single-line summary showing counts for succeeded, failed, canceled, ignored, and pending tests [src/cmds/scala/sbt_cmd.rs:10-30]().
- **Test Failure:** Captures `FailureBlock` structures containing the test name and relevant detail lines (assertion errors, mock expectations) while stripping generic `[info]` prefixes [src/cmds/scala/sbt_cmd.rs:167-181]().

Sources: [src/cmds/scala/sbt_cmd.rs:10-52](), [src/cmds/scala/sbt_cmd.rs:167-190]()

## Shared Behaviors

### Binary Resolution
Modules prioritize local wrappers over system binaries to ensure environment consistency:
- **Maven:** Detects `./mvnw` (POSIX) or `mvnw.cmd` (Windows) [src/cmds/jvm/README.md:30]().
- **Gradle:** Prefers `./gradlew` or `gradlew.bat` [src/cmds/jvm/gradlew_cmd.rs:68-80]().
- **SBT:** Resolves `sbt` from the system path [src/cmds/scala/sbt_cmd.rs:86]().

### Multi-Module Support
Maven's `filter_package` preserves the **Reactor Summary** block, which provides a high-level status of all modules in a large build [src/cmds/jvm/README.md:36]().

### Safety Guards
- **ANSI Stripping:** RTK strips ANSI color codes before parsing to ensure regex patterns match correctly [src/cmds/jvm/README.md:23]().
- **English-Footer Guard:** If Maven output does not contain `BUILD SUCCESS` or `BUILD FAILURE` in English, RTK returns the raw input to avoid corrupting output in non-English locales [src/cmds/jvm/README.md:24]().

Sources: [src/cmds/jvm/README.md:23-36](), [src/cmds/jvm/gradlew_cmd.rs:68-80](), [src/cmds/scala/sbt_cmd.rs:86]()

---

# Page: JavaScript/TypeScript Tools

# JavaScript/TypeScript Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/js/lint_cmd.rs](src/cmds/js/lint_cmd.rs)
- [src/cmds/js/ng_cmd.rs](src/cmds/js/ng_cmd.rs)
- [src/cmds/js/npm_cmd.rs](src/cmds/js/npm_cmd.rs)
- [src/cmds/js/playwright_cmd.rs](src/cmds/js/playwright_cmd.rs)
- [src/cmds/js/prisma_cmd.rs](src/cmds/js/prisma_cmd.rs)
- [src/cmds/js/tsc_cmd.rs](src/cmds/js/tsc_cmd.rs)
- [src/cmds/js/vitest_cmd.rs](src/cmds/js/vitest_cmd.rs)
- [src/cmds/python/mypy_cmd.rs](src/cmds/python/mypy_cmd.rs)
- [src/cmds/rust/cargo_cmd.rs](src/cmds/rust/cargo_cmd.rs)
- [src/cmds/system/format_cmd.rs](src/cmds/system/format_cmd.rs)
- [tests/ng_build_test.rs](tests/ng_build_test.rs)

</details>



This page documents RTK's JavaScript/TypeScript ecosystem support, comprising specialized command modules that achieve 70-99.5% token reduction on modern web development tooling. These modules handle linting, type checking, testing, building, formatting, and package management operations.

For related version control operations (git, GitHub CLI), see [JVM Tools](). For general file operations, see [File Operations](). For the underlying parser infrastructure shared across all test runners, see [OutputParser Framework]().

---

## Module Overview

RTK provides token-optimized wrappers for the following JavaScript/TypeScript tools:

| Command | Module | Primary Strategy | Token Reduction | Parser Type |
|---------|--------|------------------|-----------------|-------------|
| `rtk lint` | `lint_cmd.rs` | Group by rule/file | 84% | Text regex / JSON |
| `rtk tsc` | `tsc_cmd.rs` | Group by file/error code | 83% | Text regex |
| `rtk vitest` | `vitest_cmd.rs` | Failures only | 99.5% | OutputParser (JSON) |
| `rtk playwright` | `playwright_cmd.rs` | Failures only | 94% | OutputParser (JSON) |
| `rtk next` | `next_cmd.rs` | Route/bundle metrics | 87% | Text regex |
| `rtk ng` | `ng_cmd.rs` | Table padding compaction | 70-85% | Text filter |
| `rtk prettier` | `prettier_cmd.rs` | Files needing format | 70% | Text filter |
| `rtk prisma` | `prisma_cmd.rs` | Strip ASCII art | 88% | Text filter |
| `rtk pnpm` | `bun_cmd.rs` / `npm_cmd.rs` | Compact trees | 70-90% | OutputParser (JSON) |
| `rtk npm` | `npm_cmd.rs` | Subcommand routing | 60% | Text filter |
| `rtk bun` | `bun_cmd.rs` | Install/list filtering | 70-90% | Text filter / JSON |
| `rtk deno` | `deno_cmd.rs` | Strip download/ANSI | 40-50% | Text filter |

All modules integrate with `src/core/tracking.rs` for automatic token metrics collection [src/cmds/js/vitest_cmd.rs:201-209]() and preserve exit codes for CI/CD compatibility [src/cmds/js/lint_cmd.rs:212-214]().

Sources: [src/cmds/js/vitest_cmd.rs:7-14](), [src/cmds/js/prisma_cmd.rs:1-6](), [src/cmds/js/lint_cmd.rs:1-7](), [src/cmds/js/tsc_cmd.rs:1-6](), [src/cmds/js/ng_cmd.rs:1-10](), [src/cmds/js/bun_cmd.rs:1-5](), [src/cmds/js/deno_cmd.rs:1-5]()

---

## Architecture Overview

### Data Flow: JS/TS Tools

The diagram below bridges natural language CLI invocations (Natural Language Space) to Rust command entry points and helper functions (Code Entity Space).

**RTK JS/TS Natural Language to Code Entity Mapping**
```mermaid
flowchart TB
    User["UserCommand(\"rtk vitest\")"] --> Main["main.rs::Commands::Vitest"]
    User2["UserCommand(\"rtk tsc\")"] --> Main2["main.rs::Commands::Tsc"]
    User3["UserCommand(\"rtk lint\")"] --> Main3["main.rs::Commands::Lint"]
    User4["UserCommand(\"rtk ng build\")"] --> Main4["main.rs::Commands::Ng"]

    Main --> VitestRun["vitest_cmd::run_vitest()"]
    Main2 --> TscRun["tsc_cmd::run()"]
    Main3 --> LintRun["lint_cmd::run()"]
    Main4 --> NgRun["ng_cmd::run()"]

    VitestRun --> VitestParser["VitestParser::parse()"]
    TscRun --> TscHandler["BlockStreamFilter<TscHandler>"]
    LintRun --> ExecCapture["stream::exec_capture()"]
    NgRun --> FilterBuild["ng_cmd::filter_build()"]

    VitestParser --> Runner["runner::run_filtered()"]
    TscHandler --> Runner
    ExecCapture --> Tracking["tracking::TimedExecution"]
    FilterBuild --> Guard["guard::never_worse()"]
```
Sources: [src/cmds/js/vitest_cmd.rs:201-209](), [src/cmds/js/tsc_cmd.rs:82-109](), [src/cmds/js/lint_cmd.rs:103-125](), [src/cmds/js/ng_cmd.rs:17-35]()

---

## Common Infrastructure

### Package Manager Detection

JavaScript/TypeScript commands use helper functions to automatically detect and invoke the correct manager (pnpm/yarn/npm) based on lockfile presence [src/cmds/js/vitest_cmd.rs:209-209](). The `create_prisma_command` function in `prisma_cmd.rs` uses `tool_exists` and `resolved_command` to determine if `prisma` is globally installed or if `npx prisma` should be used [src/cmds/js/prisma_cmd.rs:33-41]().

**Package Manager Resolution Flow**
```mermaid
flowchart LR
    Module[("Module Layer\n(lint_cmd.rs, vitest_cmd.rs)")] --> Detect["utils::package_manager_exec()"]
    Detect --> LockCheck{"Lockfile Exists?"}
    LockCheck -->|pnpm-lock.yaml| Pnpm["pnpm exec"]
    LockCheck -->|yarn.lock| Yarn["yarn run"]
    LockCheck -->|package-lock.json| Npm["npx"]
```
Sources: [src/cmds/js/vitest_cmd.rs:209-214](), [src/cmds/js/prisma_cmd.rs:32-41](), [src/cmds/js/lint_cmd.rs:103-104]()

### ANSI Escape Sequence Stripping

Many JavaScript tools output colored terminal text using ANSI escape codes. The `strip_ansi()` function removes these before parsing to ensure regex consistency [src/cmds/js/vitest_cmd.rs:125-125](). In `tsc_cmd.rs`, `clean_line` handles ANSI stripping for standard and `--pretty` output [src/cmds/js/tsc_cmd.rs:71-77]().

Sources: [src/cmds/js/vitest_cmd.rs:10-10](), [src/cmds/js/tsc_cmd.rs:6-6](), [src/cmds/js/tsc_cmd.rs:71-77]()

---

## Vitest (Test Runner)

### Purpose
Filters Vitest test runner output to show only failures, achieving high token reduction by eliminating passing test noise.

### JSON Schema & Parsing Strategy

Vitest outputs JSON via `--reporter=json`, parsed via `VitestJsonOutput` [src/cmds/js/vitest_cmd.rs:19-31](). The `VitestParser` implements a 3-tier fallback system via `OutputParser` [src/cmds/js/vitest_cmd.rs:52-95]():
1. **Tier 1 (Full):** JSON parsing with `extract_json_object` fallback [src/cmds/js/vitest_cmd.rs:56-64]().
2. **Tier 2 (Degraded):** Regex extraction via `extract_stats_regex` [src/cmds/js/vitest_cmd.rs:118-165]().
3. **Tier 3 (Passthrough):** Truncated raw output [src/cmds/js/vitest_cmd.rs:88-89]().

Sources: [src/cmds/js/vitest_cmd.rs:19-95](), [src/cmds/js/vitest_cmd.rs:118-165]()

---

## tsc (TypeScript Compiler)

### Purpose
Filters TypeScript compiler errors, grouping them by file and error code.

### Implementation: TscHandler

`TscHandler` implements `BlockHandler` to process streaming output [src/cmds/js/tsc_cmd.rs:127-157](). It identifies diagnostics using `TSC_ERROR` [src/cmds/js/tsc_cmd.rs:23-25]() and `TSC_PRETTY_ERROR` [src/cmds/js/tsc_cmd.rs:27-29]().

Sources: [src/cmds/js/tsc_cmd.rs:22-30](), [src/cmds/js/tsc_cmd.rs:127-157]()

---

## Linting (ESLint and Biome)

The `lint_cmd.rs` module provides a unified interface for linters, forcing JSON output for ESLint via `-f json` [src/cmds/js/lint_cmd.rs:128-131]() and `ruff` [src/cmds/js/lint_cmd.rs:133-135](). Violations are grouped by rule ID and file path.

Sources: [src/cmds/js/lint_cmd.rs:16-35](), [src/cmds/js/lint_cmd.rs:128-148]()

---

## Playwright (E2E Test Runner)

### Purpose
Filters Playwright E2E test output to show only failures using structured JSON reporting.

### Parsing Strategy
`PlaywrightParser` parses `PlaywrightJsonOutput` through a 3-tier fallback (Full JSON, Degraded Regex, Passthrough) [src/cmds/js/playwright_cmd.rs:18-124]().

Sources: [src/cmds/js/playwright_cmd.rs:18-124]()

---

## Angular (`ng`)

### Purpose
Compacts Angular build table padding without discarding bundles or diagnostics [src/cmds/js/ng_cmd.rs:1-15].

### Implementation Details
The `ng_cmd::run` function checks `should_filter` using `tokenize` [src/cmds/js/ng_cmd.rs:17-27] and verifies project workspace configuration via `workspace_may_watch` [src/cmds/js/ng_cmd.rs:89-110]. If safe, build outputs are captured, padded table rows are compacted, and results pass through `never_worse` [src/cmds/js/ng_cmd.rs:37-68].

Sources: [src/cmds/js/ng_cmd.rs:1-110](), [tests/ng_build_test.rs:1-64]()

---

## Other JS/TS Tools

### Prisma
Strips decorative ASCII art and extracts counts for models, enums, and types via `filter_prisma_generate` [src/cmds/js/prisma_cmd.rs:179-220]().

Sources: [src/cmds/js/prisma_cmd.rs:1-6](), [src/cmds/js/prisma_cmd.rs:179-220]()

### Prettier
Integrated via `format_cmd.rs`, filtering output to show only changed files [src/cmds/system/format_cmd.rs:122-128]().

Sources: [src/cmds/system/format_cmd.rs:1-15](), [src/cmds/system/format_cmd.rs:122-128]()

### Package Managers (pnpm / npm)
`npm_cmd.rs` handles subcommand routing and injects `run` when appropriate [src/cmds/js/npm_cmd.rs:96-115](). `filter_npm_output` strips boilerplate and progress markers [src/cmds/js/npm_cmd.rs:178-210]().

Sources: [src/cmds/js/npm_cmd.rs:1-15](), [src/cmds/js/npm_cmd.rs:96-115](), [src/cmds/js/npm_cmd.rs:178-210]()

### Bun & Deno
`bun_cmd.rs` and `deno_cmd.rs` filter install and test output, stripping download lines, progress bars, and ANSI codes while preserving exit codes [src/cmds/js/bun_cmd.rs:32-88](), [src/cmds/js/deno_cmd.rs:9-20]().

Sources: [src/cmds/js/bun_cmd.rs:32-88](), [src/cmds/js/deno_cmd.rs:9-20]()

---

# Page: Python Tools

# Python Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/cloud/container.rs](src/cmds/cloud/container.rs)
- [src/cmds/js/pnpm_cmd.rs](src/cmds/js/pnpm_cmd.rs)
- [src/cmds/python/README.md](src/cmds/python/README.md)
- [src/cmds/python/pytest_cmd.rs](src/cmds/python/pytest_cmd.rs)
- [src/cmds/python/ruff_cmd.rs](src/cmds/python/ruff_cmd.rs)
- [src/cmds/python/sqlfluff_cmd.rs](src/cmds/python/sqlfluff_cmd.rs)
- [src/cmds/system/pipe_cmd.rs](src/cmds/system/pipe_cmd.rs)
- [tests/fixtures/ruff_check_long_message_raw.json](tests/fixtures/ruff_check_long_message_raw.json)
- [tests/fixtures/ruff_check_repeated_raw.json](tests/fixtures/ruff_check_repeated_raw.json)
- [tests/fixtures/ruff_check_tied_raw.json](tests/fixtures/ruff_check_tied_raw.json)
- [tests/fixtures/sqlfluff_lint_long_description_raw.json](tests/fixtures/sqlfluff_lint_long_description_raw.json)
- [tests/fixtures/sqlfluff_lint_v2_raw.json](tests/fixtures/sqlfluff_lint_v2_raw.json)
- [tests/fixtures/sqlfluff_lint_v4_raw.json](tests/fixtures/sqlfluff_lint_v4_raw.json)
- [tests/ruff_double_dash_test.rs](tests/ruff_double_dash_test.rs)

</details>



## Purpose and Scope

This page documents RTK's Python development tool integrations located in `src/cmds/python/`: **ruff**, **pytest**, **mypy**, **pip**, **uv**, and **sqlfluff`. These command handlers provide token-optimized output for linting, testing, type checking, SQL validation, and package management workflows. By using specialized JSON parsing, state-machine text filtering, and traceback extraction, these implementations achieve significant token reduction compared to raw tool output, making them ideal for LLM-driven development environments.

Sources: [src/cmds/python/ruff_cmd.rs:1-6](), [src/cmds/python/pytest_cmd.rs:1-6](), [src/cmds/python/mypy_cmd.rs:1-7](), [src/cmds/python/pip_cmd.rs:1-8](), [src/cmds/python/uv_cmd.rs:1-8](), [src/cmds/python/sqlfluff_cmd.rs:1-6]()

---

## Command Overview

RTK supports six Python ecosystem commands, each with specialized output processing strategies implemented under `src/cmds/python/`.

| Command | Module | Primary Use Case | Parsing Strategy | Key Features |
|---------|--------|------------------|------------------|--------------|
| `rtk ruff` | `ruff_cmd.rs` | Linting & formatting | JSON (check) / Text (format) | Groups by rule/file; provides fix hints. |
| `rtk pytest` | `pytest_cmd.rs` | Test execution | State machine text parser | Failure-only focus; shortens tracebacks. |
| `rtk mypy` | `mypy_cmd.rs` | Type checking | Regex + Note grouping | Groups by file; preserves "note" context. |
| `rtk sqlfluff` | `sqlfluff_cmd.rs` | SQL linting | JSON grouping / Plan rendering | Injects `--format json`; groups violations by rule and file. |
| `rtk pip` | `pip_cmd.rs` | Package management | JSON / Regex | Auto-detects `uv` for performance. |
| `rtk uv` | `uv_cmd.rs` | Environment management | Streaming + Traceback extraction | Preserves `uv run` semantics; extracts diagnostics. |

Sources: [src/cmds/python/ruff_cmd.rs:1-126](), [src/cmds/python/pytest_cmd.rs:1-83](), [src/cmds/python/mypy_cmd.rs:1-43](), [src/cmds/python/sqlfluff_cmd.rs:60-153](), [src/cmds/python/pip_cmd.rs:1-59](), [src/cmds/python/uv_cmd.rs:1-83]()

---

## Command Routing and Dispatch

RTK maps standard Python tool invocations to optimized internal implementations. The system uses a flat routing structure where each Python tool corresponds to a variant of the `Commands` enum in `main.rs`.

### Natural Language to Code Entity Mapping: Python Dispatch

The following diagram bridges user intent to the specific Rust code entities responsible for execution.

Title: Python Command Dispatch Flow
```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        U1["'Run Python linter'"]
        U2["'Run Python tests'"]
        U3["'Check Python types'"]
        U4["'Lint SQL with sqlfluff'"]
        U5["'Install Python package'"]
        U6["'Run app via uv'"]
    end

    subgraph "Code Entity Space (src/main.rs & src/cmds/python/)"
        CLI["Cli::command (Commands enum)"]
        
        Ruff["Commands::Ruff { args }"]
        Pytest["Commands::Pytest { args }"]
        Mypy["Commands::Mypy { args }"]
        Sqlfluff["Commands::Sqlfluff { args }"]
        Pip["Commands::Pip { args }"]
        Uv["Commands::Uv { args }"]
        
        RuffMod["ruff_cmd::run()"]
        PytestMod["pytest_cmd::run()"]
        MypyMod["mypy_cmd::run()"]
        SqlfluffMod["sqlfluff_cmd::run()"]
        PipMod["pip_cmd::run()"]
        UvMod["uv_cmd::run()"]
    end

    U1 -.-> Ruff
    U2 -.-> Pytest
    U3 -.-> Mypy
    U4 -.-> Sqlfluff
    U5 -.-> Pip
    U6 -.-> Uv

    CLI --> Ruff
    CLI --> Pytest
    CLI --> Mypy
    CLI --> Sqlfluff
    CLI --> Pip
    CLI --> Uv
    
    Ruff --> RuffMod
    Pytest --> PytestMod
    Mypy --> MypyMod
    Sqlfluff --> SqlfluffMod
    Pip --> PipMod
    Uv --> UvMod
```

**Dispatch Pattern:** Each command routes to its dedicated module's `run()` function. For instance, `rtk ruff` invokes `ruff_cmd::run` [src/cmds/python/ruff_cmd.rs:52](), executing the underlying binary via `runner::run_filtered` [src/cmds/python/ruff_cmd.rs:111-125]().

Sources: [src/cmds/python/ruff_cmd.rs:52-125](), [src/cmds/python/pytest_cmd.rs:29-83](), [src/cmds/python/mypy_cmd.rs:11-43](), [src/cmds/python/sqlfluff_cmd.rs:136-153](), [src/cmds/python/pip_cmd.rs:20-59](), [src/cmds/python/uv_cmd.rs:51-83]()

---

## Ruff Command

### Implementation
`rtk ruff` wraps the Ruff linter and formatter, determining whether to execute `check`, `format`, or `analyze graph` based on CLI arguments [src/cmds/python/ruff_cmd.rs:52-58]().

- **Linter (`check`):** Automatically injects `--output-format=json` if not explicitly provided by the user [src/cmds/python/ruff_cmd.rs:78-83](). It deserializes `RuffDiagnostic` records [src/cmds/python/ruff_cmd.rs:42-50]() using `serde_json` [src/cmds/python/ruff_cmd.rs:148]().
- **Formatter (`format`):** Filters text output via `filter_ruff_format` [src/cmds/python/ruff_cmd.rs:118]() to summarize reformatting actions.

### Data Transformation
The `filter_ruff_check_json` function groups errors by rule code and file [src/cmds/python/ruff_cmd.rs:174-191](). It aggregates totals, fixable counts, and lists top rules and files with truncation safeguards governed by `CAP_WARNINGS` [src/cmds/python/ruff_cmd.rs:166-218]().

Sources: [src/cmds/python/ruff_cmd.rs:42-58](), [src/cmds/python/ruff_cmd.rs:78-83](), [src/cmds/python/ruff_cmd.rs:118-125](), [src/cmds/python/ruff_cmd.rs:147-218]()

---

## Pytest Command

### State Machine Parsing
`rtk pytest` uses a `ParseState` state machine (`Header`, `TestProgress`, `Failures`, `Summary`) [src/cmds/python/pytest_cmd.rs:21-27]() to parse unstructured pytest test runner output.

Title: Pytest Output Parser State Machine
```mermaid
stateDiagram-v2
    [*] --> Header
    Header --> TestProgress: "collected"
    TestProgress --> Failures: "FAILURES_or_ERRORS"
    Failures --> Summary: "short_test_summary"
    Summary --> [*]: "summary_line_matched"
```

### Optimization Logic
1. **Flag Injection:** Automatically appends `--tb=short`, `-q`, and `-rxX` to surface unexpected passes (`XPASS`) and failures concisely [src/cmds/python/pytest_cmd.rs:38-56]().
2. **Failure Extraction:** Collects distinct failure sections demarcated by `___` [src/cmds/python/pytest_cmd.rs:146-156]().
3. **Summary Formatting:** `build_pytest_summary` constructs a compact breakdown of passed, failed, skipped, xfailed, and xpassed tests [src/cmds/python/pytest_cmd.rs:188-193]().

Sources: [src/cmds/python/pytest_cmd.rs:21-27](), [src/cmds/python/pytest_cmd.rs:38-56](), [src/cmds/python/pytest_cmd.rs:146-156](), [src/cmds/python/pytest_cmd.rs:188-193]()

---

## Mypy Command

### Grouping and Context
`rtk mypy` parses type-checking diagnostics using regular expressions that capture file paths, line numbers, severities, messages, and error codes [src/cmds/python/mypy_cmd.rs:58-60]().

- **Note Attachment:** Mypy emits explanatory notes following errors. RTK binds these notes to their corresponding preceding error when file and line coordinates match [src/cmds/python/mypy_cmd.rs:93-99]().
- **Output Aggregation:** Errors are grouped by file path [src/cmds/python/mypy_cmd.rs:148-151](), producing structured file summaries and line-level details [src/cmds/python/mypy_cmd.rs:196-218]().

Sources: [src/cmds/python/mypy_cmd.rs:58-60](), [src/cmds/python/mypy_cmd.rs:93-99](), [src/cmds/python/mypy_cmd.rs:148-151](), [src/cmds/python/mypy_cmd.rs:196-218]()

---

## SQLFluff Command

### Invocation Plan and JSON Linting
`rtk sqlfluff` delegates planning to `sqlfluff_cmd::plan()` [src/cmds/python/sqlfluff_cmd.rs:74](). This function determines whether the invocation is a lint operation (`lint` or bare call) and injects `--format json` when RTK manages the output format [src/cmds/python/sqlfluff_cmd.rs:80-118]().

- **Violation Structs:** `SqlfluffViolation` and `SqlfluffFile` parse structured violation data, supporting legacy and v3+ line/column number attributes (`start_line_no`, `line_no`) [src/cmds/python/sqlfluff_cmd.rs:16-51]().
- **Rendering:** `Invocation::render()` formats lint JSON output into a grouped summary by rule and file, falling back to passthrough truncation if parsing fails on non-fatal errors [src/cmds/python/sqlfluff_cmd.rs:127-133](), [src/cmds/python/sqlfluff_cmd.rs:169-179]().

Sources: [src/cmds/python/sqlfluff_cmd.rs:16-51](), [src/cmds/python/sqlfluff_cmd.rs:74-133](), [src/cmds/python/sqlfluff_cmd.rs:169-179]()

---

## UV Command

`rtk uv` wraps the `uv` tool suite, optimizing `uv run` and environment execution while preserving execution semantics [src/cmds/python/uv_cmd.rs:1-8]().

### Traceback and Diagnostic Extraction
On failure, `rtk uv` merges standard output and standard error streams to extract diagnostics via pattern matching:
- **Python Tracebacks:** Identifies frames via `PYTHON_FRAME_RE` [src/cmds/python/uv_cmd.rs:20-21]() and exceptions via `PYTHON_EXCEPTION_RE` [src/cmds/python/uv_cmd.rs:22-23]().
- **Error Patterns:** Scans for keywords such as `error`, `failed`, `panic`, and `assert` using `ERROR_START_PATTERNS` [src/cmds/python/uv_cmd.rs:27-42]().

### Success Handling
Successful runs pass program output through bounded truncation filters while attaching tee hints for larger payloads [src/cmds/python/uv_cmd.rs:148-161]().

Title: UV Diagnostic Extraction Flow
```mermaid
graph TD
    subgraph "Input Processing"
        Raw["Raw Output (Merged Streams)"]
        Clean["strip_ansi(Raw)"]
    end

    subgraph "Extraction Logic (uv_cmd.rs)"
        is_traceback["is_traceback_start?"]
        is_error["is_error_start?"]
        collect_tb["collect_traceback_block()"]
        collect_err["collect_error_block()"]
    end

    Raw --> Clean
    Clean --> is_traceback
    is_traceback -- "Yes" --> collect_tb
    is_traceback -- "No" --> is_error
    is_error -- "Yes" --> collect_err
    
    collect_tb --> Result["Selected Diagnostics"]
    collect_err --> Result
```

Sources: [src/cmds/python/uv_cmd.rs:1-8](), [src/cmds/python/uv_cmd.rs:20-42](), [src/cmds/python/uv_cmd.rs:148-161]()

---

## Pip Command

### UV Integration
The `pip` subcommand checks whether `uv` is available on the system via `tool_exists("uv")` [src/cmds/python/pip_cmd.rs:28]() to accelerate package operations where applicable, without overriding user environment scoping.

### Filtering Strategies
- **List/Outdated:** Automatically injects `--format=json` for `list` [src/cmds/python/pip_cmd.rs:75]() and `outdated` [src/cmds/python/pip_cmd.rs:103]() subcommands.
- **JSON Grouping:** `filter_pip_list` groups installed packages alphabetically by their starting letter [src/cmds/python/pip_cmd.rs:169-179]().
- **Outdated Summary:** `filter_pip_outdated` lists package version upgrades [src/cmds/python/pip_cmd.rs:208-220]().

Sources: [src/cmds/python/pip_cmd.rs:23-28](), [src/cmds/python/pip_cmd.rs:75](), [src/cmds/python/pip_cmd.rs:103](), [src/cmds/python/pip_cmd.rs:169-179](), [src/cmds/python/pip_cmd.rs:208-220]()

---

## Output Processing Architecture

Python tool integrations utilize distinct parsing strategies aligned with their native output formats:

| Tool | Implementation Style | Parser Type | File Location |
|------|----------------------|-------------|---------------|
| **Ruff** | Structured JSON | `serde_json` | `src/cmds/python/ruff_cmd.rs` |
| **Pytest** | State Machine | Manual line-by-line | `src/cmds/python/pytest_cmd.rs` |
| **Mypy** | Regex Grouping | `lazy_static` / `LazyLock` Regex | `src/cmds/python/mypy_cmd.rs` |
| **SQLFluff** | Structured JSON | `serde_json` | `src/cmds/python/sqlfluff_cmd.rs` |
| **Pip** | Structured JSON | `serde_json` | `src/cmds/python/pip_cmd.rs` |
| **UV** | Streaming Extraction | Multi-regex blocks | `src/cmds/python/uv_cmd.rs` |

Sources: [src/cmds/python/ruff_cmd.rs:148](), [src/cmds/python/pytest_cmd.rs:88-175](), [src/cmds/python/mypy_cmd.rs:58-60](), [src/cmds/python/sqlfluff_cmd.rs:170](), [src/cmds/python/pip_cmd.rs:155-160](), [src/cmds/python/uv_cmd.rs:20-42]()

---

# Page: Go Tools

# Go Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/dotnet/dotnet_cmd.rs](src/cmds/dotnet/dotnet_cmd.rs)
- [src/cmds/go/go_cmd.rs](src/cmds/go/go_cmd.rs)
- [src/cmds/go/golangci_cmd.rs](src/cmds/go/golangci_cmd.rs)
- [src/cmds/system/search.rs](src/cmds/system/search.rs)
- [src/core/arg_tokenizer.rs](src/core/arg_tokenizer.rs)
- [tests/search_stdin_test.rs](tests/search_stdin_test.rs)

</details>



This page documents RTK's Go ecosystem integration in `src/cmds/go/`, covering `rtk go test`, `rtk go build`, `rtk go vet`, `rtk go other` (including tool dispatch), and standalone or `go tool` invocations of `rtk golangci-lint`. These wrappers achieve 75–90% token reduction via NDJSON streaming, structured JSON parsing, and failure-focused text filtering.

Sources: [src/cmds/go/go_cmd.rs:1-231](), [src/cmds/go/golangci_cmd.rs:1-198]()

---

## Overview and Purpose

The Go ecosystem wrappers use a sub-enum dispatch pattern to intercept test, build, static analysis, and linter executions:

| Command | Strategy | Token Reduction | Core Code Entity |
|---------|----------|-----------------|------------------|
| `rtk go test` | NDJSON streaming & event aggregation | ~90% | `run_test` / `filter_go_test_json` [src/cmds/go/go_cmd.rs:56-94]() |
| `rtk go build` | Text filtering with exit fidelity | ~80% | `run_build` / `filter_go_build_with_exit` [src/cmds/go/go_cmd.rs:96-118]() |
| `rtk go vet` | Static analysis text filtering | ~75% | `run_vet` / `filter_go_vet` [src/cmds/go/go_cmd.rs:120-142]() |
| `rtk golangci-lint` | Multi-version JSON parsing & grouping | ~85% | `golangci_cmd::run` [src/cmds/go/golangci_cmd.rs:197]() |

Sources: [src/cmds/go/go_cmd.rs:1-142](), [src/cmds/go/golangci_cmd.rs:1-198]()

---

## Command Dispatch Architecture

The command dispatch system maps user intent through CLI argument parsing into specific handler functions inside `src/cmds/go/go_cmd.rs` and `src/cmds/go/golangci_cmd.rs`.

### Natural Language to Code Entity Mapping

Diagram mapping natural language user intent to the corresponding code entities in the Go command modules:

```mermaid
graph TD
    IntentTest["User intent: Run Go unit tests"] --> CodeTest["go_cmd.rs: run_test()"]
    IntentBuild["User intent: Compile Go project"] --> CodeBuild["go_cmd.rs: run_build()"]
    IntentVet["User intent: Run Go vet analyzer"] --> CodeVet["go_cmd.rs: run_vet()"]
    IntentLint["User intent: Lint with golangci-lint"] --> CodeLint["golangci_cmd.rs: run()"]
    IntentTool["User intent: Execute go tool"] --> CodeTool["go_cmd.rs: run_other()"]

    CodeTest --> ParseJson["filter_go_test_json()"]
    CodeBuild --> ParseBuild["filter_go_build_with_exit()"]
    CodeVet --> ParseVet["filter_go_vet()"]
    CodeLint --> ParseLint["golangci_cmd.rs issue grouping"]
    CodeTool --> MatchTool["match_go_tool() -> GoTool::GolangciLint"]
```

Sources: [src/cmds/go/go_cmd.rs:56-154](), [src/cmds/go/golangci_cmd.rs:197]()

### Execution Flow Diagram

```mermaid
graph TB
    CLI["rtk go <subcommand>"] --> GoCmd["src/cmds/go/go_cmd.rs"]
    
    GoCmd -->|test| RunTest["run_test()"]
    GoCmd -->|build| RunBuild["run_build()"]
    GoCmd -->|vet| RunVet["run_vet()"]
    GoCmd -->|other/tool| RunOther["run_other()"]
    
    RunTest --> InjectJson["Inject -json flag if missing"]
    InjectJson --> RunnerFiltered["runner::run_filtered()"]
    
    RunBuild --> RunnerWithExit["runner::run_filtered_with_exit()"]
    RunVet --> RunnerFiltered
    
    RunOther --> MatchTool["match_go_tool()"]
    MatchTool -->|golangci-lint| RunToolGolangci["run_go_tool_golangci_lint()"]
    MatchTool -->|unknown| Passthrough["exec_capture() raw output"]
```

Sources: [src/cmds/go/go_cmd.rs:56-186]()

---

## Go Test NDJSON Streaming

`rtk go test` handles test execution by ensuring structured output is enabled and processing the stream via event aggregation.

### Test Execution & Event Structs

1. **Flag Injection**: If the user has not specified `-json` or bench options, `run_test` automatically injects `-json` into the underlying command arguments [src/cmds/go/go_cmd.rs:63-67]().
2. **Event Deserialization**: The stream is decoded using `GoTestEvent` which maps fields such as `Time`, `Action`, `Package`, `Test`, `Output`, `Elapsed`, and `FailedBuild` [src/cmds/go/go_cmd.rs:16-35]().
3. **Package Aggregation**: `PackageResult` tracks pass, fail, skip counts, build errors, failed test output lines, and package-level failures [src/cmds/go/go_cmd.rs:37-48]().
4. **Runner Integration**: Process execution is piped through `runner::run_filtered` with `RunOptions::stdout_only().tee("go_test")` [src/cmds/go/go_cmd.rs:87-94]().

Sources: [src/cmds/go/go_cmd.rs:16-94]()

---

## Go Build and Vet Text Filtering

For non-streaming subcommands like `go build` and `go vet`, RTK captures standard output/error and applies text-level filtering while preserving exit codes.

- **`run_build`**: Invokes `resolved_command("go")` with `build`, applying `filter_go_build_with_exit` via `runner::run_filtered_with_exit` and teeing to `"go_build"` [src/cmds/go/go_cmd.rs:96-118]().
- **`run_vet`**: Invokes `vet`, applying `filter_go_vet` via `runner::run_filtered` and teeing to `"go_vet"` [src/cmds/go/go_cmd.rs:120-142]().
- **Fallback / Other Subcommands**: `run_other` handles arbitrary subcommands and `go tool` routing, executing unmanaged commands raw while recording metrics via `tracking::TimedExecution` [src/cmds/go/go_cmd.rs:144-186]().

Sources: [src/cmds/go/go_cmd.rs:96-186]()

---

## Golangci-Lint v1/v2 JSON Handling & Version Detection

The `rtk golangci-lint` command (and `go tool golangci-lint` interception) supports both v1 and v2 releases of `golangci-lint` through dynamic major version detection [src/cmds/go/golangci_cmd.rs:154-195](), [src/cmds/go/go_cmd.rs:188-205]().

### Version Detection & Output Format Mapping

```mermaid
graph TD
    Detect["detect_major_version() / detect_go_tool_golangci_version()"] --> ExecVersion["Run golangci-lint --version"]
    ExecVersion --> ParseVer["parse_major_version(version_output)"]
    
    ParseVer -->|Major == 1| V1Mode["v1 mode: pass --out-format=json"]
    ParseVer -->|Major >= 2| V2Mode["v2 mode: pass --output.json.path stdout"]
    
    V1Mode --> ParseJSON["Deserialize GolangciOutput"]
    V2Mode --> ParseJSON
    
    ParseJSON --> Group["Group issues by FromLinter & Filename"]
```

Sources: [src/cmds/go/golangci_cmd.rs:154-195](), [src/cmds/go/go_cmd.rs:188-205]()

### Issue Grouping and Structures

Parsed issues populate the `GolangciOutput` struct containing `Issue` items, which reference `Position` (`Filename`, `Line`, `Column`) and `SourceLines` [src/cmds/go/golangci_cmd.rs:117-152](). Issues are grouped by linter (`FromLinter`) and file location to eliminate repetitive boilerplate and present compact summaries to the LLM agent.

Sources: [src/cmds/go/golangci_cmd.rs:117-152]()

---

പരമായ ## Implementation Details and Tracking

Every execution through `src/cmds/go/go_cmd.rs` and `src/cmds/go/golangci_cmd.rs` interacts with RTK's tracking infrastructure:
- **Timed Execution**: Wrapped using `tracking::TimedExecution::start()` to measure runtime duration [src/cmds/go/go_cmd.rs:156]() (or managed internally by the `runner` module).
- **Telemetry & Metrics**: Captured metrics are recorded via `timer.track()` providing raw-vs-filtered payload comparisons for gain analysis.

Sources: [src/cmds/go/go_cmd.rs:144-186]()

---

# Page: Rust Tools

# Rust Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/js/bun_cmd.rs](src/cmds/js/bun_cmd.rs)
- [src/cmds/js/deno_cmd.rs](src/cmds/js/deno_cmd.rs)
- [src/cmds/js/lint_cmd.rs](src/cmds/js/lint_cmd.rs)
- [src/cmds/js/tsc_cmd.rs](src/cmds/js/tsc_cmd.rs)
- [src/cmds/python/mypy_cmd.rs](src/cmds/python/mypy_cmd.rs)
- [src/cmds/rust/cargo_cmd.rs](src/cmds/rust/cargo_cmd.rs)
- [src/cmds/rust/runner.rs](src/cmds/rust/runner.rs)
- [src/cmds/system/format_cmd.rs](src/cmds/system/format_cmd.rs)
- [src/cmds/system/summary.rs](src/cmds/system/summary.rs)
- [src/core/runner.rs](src/core/runner.rs)
- [src/core/stream.rs](src/core/stream.rs)
- [tests/common/mod.rs](tests/common/mod.rs)
- [tests/help_passthrough_fuzz_test.rs](tests/help_passthrough_fuzz_test.rs)

</details>



## Overview

RTK provides specialized filtering for the Rust ecosystem primarily through the `cargo` command and its subcommands. This integration is designed to reduce the high-volume output of compilation, linting, and testing into token-optimized summaries suitable for LLM consumption. The implementation follows a **sub-enum pattern** located in `src/cmds/rust/`, where subcommands like `build`, `test`, `clippy`, `check`, `install`, and `nextest` are routed through a unified dispatch system [src/cmds/rust/cargo_cmd.rs:16-33]().

Key value propositions for Rust tools include:
- **Error Grouping**: Collapsing repetitive compiler diagnostics into block-based summaries [src/cmds/rust/cargo_cmd.rs:83-93]().
- **Failure Focus**: Stripping successful test noise to highlight only what needs fixing [src/cmds/rust/cargo_cmd.rs:214-225]().
- **Streaming Parsers**: Implementation of `BlockHandler` and `StreamFilter` traits to process output line-by-line without buffering entire logs in memory [src/cmds/rust/cargo_cmd.rs:58-123]().
- **JSON Diagnostics Grouping**: For `cargo build` and `cargo check`, RTK can parse JSON diagnostic output (when `--message-format=json` is used) to group and summarize errors and warnings [src/cmds/rust/cargo_cmd.rs:250-251]().
- **Exit Code Preservation**: Ensuring the underlying `cargo` exit code is returned to the shell for CI/CD compatibility [src/cmds/rust/cargo_cmd.rs:26]().

Sources: [src/cmds/rust/cargo_cmd.rs:16-33](), [src/cmds/rust/cargo_cmd.rs:58-123](), [src/cmds/rust/cargo_cmd.rs:214-225](), [src/cmds/rust/cargo_cmd.rs:250-251]()

---

## Architecture

The Rust tool module is structured around the `CargoCommand` enum and specialized state machines for streaming output.

### Command Dispatch Flow

```mermaid
graph TD
    subgraph "Entry Point (Natural Language Space)"
    A["main.rs"] --> B["Commands::Cargo"]
    end

    subgraph "Rust Command Logic (Code Entity Space)"
    B --> C["CargoCommand Enum [src/cmds/rust/cargo_cmd.rs:16]"]
    C --> D{"run() Match [src/cmds/rust/cargo_cmd.rs:26]"}
    D -->|Build| E["run_build() [src/cmds/rust/cargo_cmd.rs:28]"]
    D -->|Test| F["run_test() [src/cmds/rust/cargo_cmd.rs:29]"]
    D -->|Clippy| G["run_clippy() [src/cmds/rust/cargo_cmd.rs:30]"]
    D -->|Check| H["run_check() [src/cmds/rust/cargo_cmd.rs:31]"]
    D -->|Install| I["run_install() [src/cmds/rust/cargo_cmd.rs:32]"]
    D -->|Nextest| J["run_nextest() [src/cmds/rust/cargo_cmd.rs:33]"]
    
    E --> K["CargoBuildHandler [src/cmds/rust/cargo_cmd.rs:38]"]
    F --> L["CargoTestHandler [src/cmds/rust/cargo_cmd.rs:125]"]
    G --> K
    H --> K
    I --> M["runner::run_passthrough() [src/core/runner.rs:208]"]
    J --> N["NextestHandler [src/cmds/rust/cargo_cmd.rs:600]"]
    end

    subgraph "Execution & Filtering (Core Infra)"
    K & L & N --> O["BlockStreamFilter [src/core/stream.rs:24]"]
    O --> P["runner::run_streamed() [src/core/runner.rs:187]"]
    P --> Q["resolved_command('cargo') [src/core/utils.rs:7]"]
    M --> Q
    end

    subgraph "Output Processing"
    P --> R["RunOptions::with_tee() [src/core/runner.rs:46]"]
    O --> S["StreamFilter::feed_line() [src/core/stream.rs:53]"]
    end
```

Sources: [src/cmds/rust/cargo_cmd.rs:16-33](), [src/cmds/rust/cargo_cmd.rs:38](), [src/cmds/rust/cargo_cmd.rs:125](), [src/cmds/rust/cargo_cmd.rs:600](), [src/core/stream.rs:24-86](), [src/core/runner.rs:187-206](), [src/core/runner.rs:208](), [src/core/utils.rs:7]()

### The Double-Dash Reconstruction
A critical technical detail in RTK's Rust support is the restoration of the `--` separator. The `clap` argument parser used by RTK often strips the `--` separator. However, `cargo test` and `cargo run` require this separator to distinguish between cargo flags and arguments passed to the binary or test runner (e.g., `cargo test -- --nocapture`). RTK manually reconstructs this by comparing parsed arguments against the raw environment arguments fetched via `std::env::args()` to ensure the underlying tool receives the correct instruction set. This logic is encapsulated in `args_utils::restore_double_dash` [src/core/args_utils.rs:9]().

Sources: [src/core/args_utils.rs:9]()

---

## Subcommand Reference

### cargo build & cargo check
Both commands utilize the `CargoBuildHandler` to extract errors and warnings while removing verbose progress lines. They also support JSON diagnostics.

| Feature | Implementation Detail |
| :--- | :--- |
| **Handler** | `CargoBuildHandler` [src/cmds/rust/cargo_cmd.rs:38-44]() |
| **Skipped Lines** | "Compiling", "Checking", "Downloading", "Finished" [src/cmds/rust/cargo_cmd.rs:61-71]() |
| **Block Start** | Lines starting with `error[` or `warning:` [src/cmds/rust/cargo_cmd.rs:86-92]() |
| **JSON Diagnostics** | When `--message-format=json` is detected, `run_build_json` or `run_check_json` is used to parse `JsonDiagnostics` [src/cmds/rust/cargo_cmd.rs:250-251](). |
| **Summary** | Reports error/warning counts and total crates compiled [src/cmds/rust/cargo_cmd.rs:99-122]() |

Sources: [src/cmds/rust/cargo_cmd.rs:38-44](), [src/cmds/rust/cargo_cmd.rs:61-71](), [src/cmds/rust/cargo_cmd.rs:86-92](), [src/cmds/rust/cargo_cmd.rs:99-122](), [src/cmds/rust/cargo_cmd.rs:250-251]()

### cargo test
The test runner integration focuses on reducing the "noise" of passing tests.

- **Strategy**: It utilizes `CargoTestHandler` to identify `test ... ok` vs `test ... FAILED` [src/cmds/rust/cargo_cmd.rs:214-225]().
- **Section Tracking**: It tracks "failures:" sections to extract specific error logs while skipping the final repetitive failure name listing [src/cmds/rust/cargo_cmd.rs:227-247]().
- **Token Savings**: Typically achieves >90% reduction by only printing the stack traces and error messages of failed cases.
- **Fallback**: If compile errors are detected during a test run, the handler flags `has_compile_errors` to adjust output [src/cmds/rust/cargo_cmd.rs:129-130]().
- **Aggregated Results**: Successfully merges multiple test suite summaries into a single unified result line via `AggregatedTestResult::merge` [src/cmds/rust/cargo_cmd.rs:168-174]().

Sources: [src/cmds/rust/cargo_cmd.rs:125-247]()

### cargo clippy
Routes through `run_clippy`, which invokes `cargo clippy` and uses the same block-based filtering as `build` to capture lint violations as discrete blocks [src/cmds/rust/cargo_cmd.rs:30](). It also supports JSON diagnostics via `--message-format=json` [src/cmds/rust/cargo_cmd.rs:400-401]().

Sources: [src/cmds/rust/cargo_cmd.rs:30](), [src/cmds/rust/cargo_cmd.rs:400-401]()

### cargo install
The `cargo install` command is handled by `run_install` [src/cmds/rust/cargo_cmd.rs:32](). This command is typically less verbose and does not require complex filtering. It uses `runner::run_passthrough` [src/cmds/rust/cargo_cmd.rs:480]() to execute the command and capture its output without applying any specific filtering logic, ensuring the full output is available.

Sources: [src/cmds/rust/cargo_cmd.rs:32](), [src/cmds/rust/cargo_cmd.rs:480]()

### cargo nextest
Supports the modern `nextest` runner. RTK routes this through `run_nextest` [src/cmds/rust/cargo_cmd.rs:33]() and applies a specialized `NextestHandler` [src/cmds/rust/cargo_cmd.rs:600]() that understands nextest's specific output format, focusing on failed tests and summary information.

Sources: [src/cmds/rust/cargo_cmd.rs:33](), [src/cmds/rust/cargo_cmd.rs:600]()

---

## Data Flow & Implementation

### Streaming Filtering Logic
Unlike simple regex filters, Rust tools use the `BlockStreamFilter` found in `src/core/stream.rs`. This allows RTK to:
1. **Detect Block Boundaries**: Identify where a multi-line error starts and ends using `is_block_start` [src/core/stream.rs:58-62]().
2. **Stateful Skipping**: Skip entire sections of output (like successful test lists) while maintaining a count for the summary [src/core/stream.rs:54-56]().
3. **Summary Injection**: After the process exits, the handler's `format_summary` is called via `on_exit` to provide a final token-dense report [src/core/stream.rs:83-85]().

Sources: [src/core/stream.rs:54-85]()

### JSON Diagnostics Grouping
For `cargo build`, `cargo check`, and `cargo clippy`, if the `--message-format=json` argument is present, RTK switches to a JSON parsing strategy.
- The `run_build_json` [src/cmds/rust/cargo_cmd.rs:250]() and `run_check_json` [src/cmds/rust/cargo_cmd.rs:440]() functions capture the entire output.
- `extract_json_diagnostics` [src/cmds/rust/cargo_cmd.rs:270]() parses the NDJSON stream, collecting `CompilerMessage` objects.
- These messages are then grouped into `JsonDiagnostics` [src/cmds/rust/cargo_cmd.rs:260]() containing separate lists for errors and warnings.
- `cargo_build_failure_summary` [src/cmds/rust/cargo_cmd.rs:300]() formats these diagnostics into a concise summary, capping the number of displayed errors and warnings using `CAP_ERRORS` and `CAP_WARNINGS` [src/core/truncate.rs:10-11]().

Sources: [src/cmds/rust/cargo_cmd.rs:250](), [src/cmds/rust/cargo_cmd.rs:260](), [src/cmds/rust/cargo_cmd.rs:270](), [src/cmds/rust/cargo_cmd.rs:300](), [src/core/truncate.rs:10-11]()

### Entity Relationship Diagram

```mermaid
classDiagram
    class CargoCommand {
        <<enumeration>>
        Build
        Test
        Clippy
        Check
        Install
        Nextest
    }
    class BlockHandler {
        <<interface>>
        +should_skip(line)
        +is_block_start(line)
        +is_block_continuation(line, block)
        +format_summary(exit_code, raw)
    }
    class CargoBuildHandler {
        +error_count: usize
        +warnings: usize
        +compiled: usize
    }
    class CargoTestHandler {
        +in_failure_section: bool
        +in_failure_names: bool
        +summary_lines: Vec~String~
    }
    class NextestHandler {
        +test_results: HashMap~String, TestResult~
        +summary_lines: Vec~String~
    }
    class BlockStreamFilter {
        +handler: H
        +feed_line(line)
        +on_exit(exit_code, raw)
    }
    class JsonDiagnostics {
        +errors: Vec~CompilerMessage~
        +warnings: Vec~CompilerMessage~
    }
    class CompilerMessage {
        +message: String
        +level: String
        +spans: Vec~DiagnosticSpan~
    }

    CargoBuildHandler ..|> BlockHandler : "implements [src/cmds/rust/cargo_cmd.rs:58]"
    CargoTestHandler ..|> BlockHandler : "implements [src/cmds/rust/cargo_cmd.rs:202]"
    NextestHandler ..|> BlockHandler : "implements [src/cmds/rust/cargo_cmd.rs:600]"
    BlockStreamFilter o-- BlockHandler : "delegates to [src/core/stream.rs:31]"
    CargoCommand ..> BlockHandler : "routed in run() [src/cmds/rust/cargo_cmd.rs:26]"
    CargoCommand ..> JsonDiagnostics : "used by run_build_json/run_check_json/run_clippy_json"
    JsonDiagnostics "1" -- "*" CompilerMessage : "contains"
```

Sources: [src/cmds/rust/cargo_cmd.rs:16-23](), [src/cmds/rust/cargo_cmd.rs:58-123](), [src/cmds/rust/cargo_cmd.rs:202](), [src/cmds/rust/cargo_cmd.rs:250](), [src/cmds/rust/cargo_cmd.rs:260](), [src/cmds/rust/cargo_cmd.rs:600](), [src/core/stream.rs:17-22](), [src/core/stream.rs:52-86]()

---

## Generic Error Runner
For arbitrary Rust scripts or unsupported cargo extensions, RTK provides a generic `ErrorStreamFilter` in `src/cmds/rust/runner.rs`. This filter uses a collection of `ERROR_PATTERNS` (Regex) [src/cmds/rust/runner.rs:14-35]() to capture:
- Standard Rust compiler errors (e.g., `error[E0000]`) [src/cmds/rust/runner.rs:25]().
- File/line pointers (e.g., `--> src/main.rs:10:5`) [src/cmds/rust/runner.rs:26]().
- Panics and general failures [src/cmds/rust/runner.rs:20-23]().

The `ErrorStreamFilter` implements the `StreamFilter` trait [src/cmds/rust/runner.rs:52]() and identifies error blocks by checking if a line matches any of the `ERROR_PATTERNS` [src/cmds/rust/runner.rs:52](). It then continues to include subsequent lines as part of the error block until two consecutive blank lines are encountered or a non-indented line that is not an error pattern is found [src/cmds/rust/runner.rs:52](). If no errors are emitted, it provides a summary based on the exit code [src/cmds/rust/runner.rs:52]().

Sources: [src/cmds/rust/runner.rs:13-35](), [src/cmds/rust/runner.rs:37-51](), [src/cmds/rust/runner.rs:52]()

---

## Token Reduction Metrics

| Subcommand | Primary Strategy | Typical Reduction |
| :--- | :--- | :--- |
| `cargo build` | Block-based error extraction; strip "Compiling" progress; JSON diagnostics parsing [src/cmds/rust/cargo_cmd.rs:61](), [src/cmds/rust/cargo_cmd.rs:250](). | 70-85% |
| `cargo test` | Failure-only reporting; strip `test ... ok` lines [src/cmds/rust/cargo_cmd.rs:215](). | 90-98% |
| `cargo clippy` | Group lint warnings into discrete blocks; strip progress; JSON diagnostics parsing [src/cmds/rust/cargo_cmd.rs:400](). | 80% |
| `cargo check` | Same as build; focus on diagnostic blocks; JSON diagnostics parsing [src/cmds/rust/cargo_cmd.rs:440](). | 85% |
| `cargo install` | Passthrough (no filtering) [src/cmds/rust/cargo_cmd.rs:480](). | 0% |
| `cargo nextest` | Specialized handler for nextest output, focusing on failures and summary [src/cmds/rust/cargo_cmd.rs:600](). | 85-95% |

Sources: [src/cmds/rust/cargo_cmd.rs:61](), [src/cmds/rust/cargo_cmd.rs:215](), [src/cmds/rust/cargo_cmd.rs:250](), [src/cmds/rust/cargo_cmd.rs:400](), [src/cmds/rust/cargo_cmd.rs:440](), [src/cmds/rust/cargo_cmd.rs:480](), [src/cmds/rust/cargo_cmd.rs:600]()

---

# Page: .NET Tools

# .NET Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/guide/resources/editions.md](docs/guide/resources/editions.md)
- [release-please-config.json](release-please-config.json)
- [src/cmds/dotnet/binlog.rs](src/cmds/dotnet/binlog.rs)
- [src/cmds/dotnet/dotnet_cmd.rs](src/cmds/dotnet/dotnet_cmd.rs)
- [src/cmds/dotnet/dotnet_trx.rs](src/cmds/dotnet/dotnet_trx.rs)
- [src/cmds/go/go_cmd.rs](src/cmds/go/go_cmd.rs)
- [src/cmds/go/golangci_cmd.rs](src/cmds/go/golangci_cmd.rs)
- [src/cmds/system/search.rs](src/cmds/system/search.rs)
- [src/core/arg_tokenizer.rs](src/core/arg_tokenizer.rs)
- [src/core/pipeline_cmd.rs](src/core/pipeline_cmd.rs)
- [tests/dotnet_double_dash_test.rs](tests/dotnet_double_dash_test.rs)
- [tests/search_stdin_test.rs](tests/search_stdin_test.rs)

</details>



This page documents RTK's integration with .NET CLI tools located in `src/cmds/dotnet/` [src/cmds/dotnet/dotnet_cmd.rs:1-15](). It covers build, test, restore, and format wrappers, binary log (`.binlog`) parsing, Visual Studio Test Result (`.trx`) parsing, and test runner mode detection (Microsoft Testing Platform vs VSTest).

## .NET Command Wrappers

RTK provides wrappers for several `dotnet` subcommands to filter and summarize their output. These wrappers are implemented in `src/cmds/dotnet/dotnet_cmd.rs` [src/cmds/dotnet/dotnet_cmd.rs:1-25] and leverage common utilities for argument tokenization, command execution, and output guarding.

The main entry points exposed for these commands are:
- `run_build`: Handles `dotnet build` invocation via binlog wrappers [src/cmds/dotnet/dotnet_cmd.rs:28-30]()
- `run_test`: Handles `dotnet test` invocation [src/cmds/dotnet/dotnet_cmd.rs:32-34]()
- `run_restore`: Handles `dotnet restore` invocation [src/cmds/dotnet/dotnet_cmd.rs:36-38]()
- `run_format`: Handles `dotnet format` code formatting checks and reports [src/cmds/dotnet/dotnet_cmd.rs:40-78]()
- `run_passthrough`: Generic fallback for other `dotnet` subcommands [src/cmds/dotnet/dotnet_cmd.rs:93-124]()

All filtered `dotnet` commands ensure that the `DOTNET_CLI_UI_LANGUAGE` environment variable is set to `en-US` to standardize tool output for regex matching and parsing [src/cmds/dotnet/dotnet_cmd.rs:24-25, src/cmds/dotnet/dotnet_cmd.rs:49-49, src/cmds/dotnet/dotnet_cmd.rs:102-102, src/cmds/dotnet/dotnet_cmd.rs:152-152]().

### Command Architecture to Code Entity Mapping

```mermaid
graph TD
    UserCLI["User CLI Request"] --> Router["Command Router"]
    Router -->| "dotnet build" | RunBuild[src/cmds/dotnet/dotnet_cmd.rs::run_build]
    Router -->| "dotnet test" | RunTest[src/cmds/dotnet/dotnet_cmd.rs::run_test]
    Router -->| "dotnet restore" | RunRestore[src/cmds/dotnet/dotnet_cmd.rs::run_restore]
    Router -->| "dotnet format" | RunFormat[src/cmds/dotnet/dotnet_cmd.rs::run_format]
    Router -->| "other subcommands" | RunPass[src/cmds/dotnet/dotnet_cmd.rs::run_passthrough]

    RunBuild --> BinlogExec[src/cmds/dotnet/dotnet_cmd.rs::run_dotnet_with_binlog]
    RunTest --> BinlogExec
    RunRestore --> BinlogExec

    BinlogExec --> Tokenizer[src/core/arg_tokenizer.rs::tokenize_dotnet_args]
    BinlogExec --> ModeDetect[src/cmds/dotnet/dotnet_cmd.rs::detect_test_runner_mode]
    BinlogExec --> BinlogParser[src/cmds/dotnet/binlog.rs::parse_build]
    BinlogExec --> TrxParser[src/cmds/dotnet/dotnet_trx.rs::parse_trx_files_in_dir_since]
    BinlogExec --> Guard[src/core/guard.rs::never_worse]
```
Sources:
- `src/cmds/dotnet/dotnet_cmd.rs`
- `src/core/arg_tokenizer.rs`
- `src/core/guard.rs`

### Execution Lifecycle for Binlog-Backed Commands

`run_dotnet_with_binlog` orchestrates the execution of `build`, `test`, and `restore` subcommands [src/cmds/dotnet/dotnet_cmd.rs:126-138](). The execution pipeline follows these steps:
1. **Help Forwarding**: Checks if help is requested (`help_forward`) and runs passthrough to prevent injected binlog flags from breaking standard help screens [src/cmds/dotnet/dotnet_cmd.rs:131-133]().
2. **Argument Tokenization**: Tokenizes input arguments via `tokenize_dotnet_args` using MSBuild dialects [src/cmds/dotnet/dotnet_cmd.rs:134-134]().
3. **Binlog Path Generation**: Creates a temporary `.binlog` target path via `build_binlog_path` [src/cmds/dotnet/dotnet_cmd.rs:136-136]().
4. **Runner Mode Detection**: Detects test runner mode (`detect_test_runner_mode`) when running `dotnet test` [src/cmds/dotnet/dotnet_cmd.rs:141-145]().
5. **TRX Directory Resolution**: Resolves or creates an isolated test results directory for `.trx` files via `resolve_trx_results_dir` [src/cmds/dotnet/dotnet_cmd.rs:148-149]().
6. **Command Execution**: Spawns the underlying `dotnet` process with injected binary logger options (`--binarylog`) using `exec_capture` [src/cmds/dotnet/dotnet_cmd.rs:151-172]().
7. **Summary Parsing & Guarding**: Parses binary logs and TRX files, applies elision, and ensures correctness via `never_worse` [src/cmds/dotnet/dotnet_cmd.rs:177-184]().

Sources:
- `src/cmds/dotnet/dotnet_cmd.rs`

## Binlog Parsing

MSBuild binary logs (`.binlog` files) provide structured, machine-readable records of builds and test sessions. RTK parses these logs to extract compact summaries without overwhelming the LLM context.

The `src/cmds/dotnet/binlog.rs` module implements binary log decoding:
- `parse_build(binlog_path: &Path)`: Extracts a `BuildSummary` containing success status, project counts, errors, and warnings [src/cmds/dotnet/binlog.rs:182-184]().
- `parse_test(binlog_path: &Path)`: Extracts a `TestSummary` containing test pass/fail counts and failure lists [src/cmds/dotnet/binlog.rs:200-202]().
- `parse_restore(binlog_path: &Path)`: Extracts a `RestoreSummary` for package restoration metrics [src/cmds/dotnet/binlog.rs:218-220]().

### Binlog Parsing Data Flow

```mermaid
graph TD
    BinlogFile["Binlog File (.binlog)"] --> GzDecode["Gzip Decompression (GzDecoder)"]
    GzDecode --> ReadRecords["Read Binary Records"]
    ReadRecords --> StringTable["Reconstruct Strings via String Table"]
    StringTable --> EventProc["Process Build/Test/Restore Events"]
    EventProc --> SummaryGen["BuildSummary / TestSummary / RestoreSummary"]
    SummaryGen --> FilteredOutput["Token-Optimized Summary"]
```
Sources:
- `src/cmds/dotnet/binlog.rs`

## TRX Parsing

`.trx` files are XML-based test result files generated by Visual Studio Test (VSTest). RTK parses these files to retrieve detailed test execution summaries.

The `src/cmds/dotnet/dotnet_trx.rs` module provides:
- `parse_trx_file(path: &Path)`: Parses an individual `.trx` file into a `TestSummary` [src/cmds/dotnet/dotnet_trx.rs:94-97]().
- `parse_trx_files_in_dir(dir: &Path)`: Scans and merges multiple `.trx` summaries in a directory [src/cmds/dotnet/dotnet_trx.rs:108-110]().
- `parse_trx_files_in_dir_since(dir: &Path, since: Option<SystemTime>)`: Filters and parses `.trx` files modified after a given timestamp [src/cmds/dotnet/dotnet_trx.rs:112-114]().
- `find_recent_trx_in_testresults()`: Locates the most recent test report in `./TestResults` [src/cmds/dotnet/dotnet_trx.rs:179-181]().

### TRX Parsing Data Flow

```mermaid
graph TD
    TestDir["Test Results Directory"] --> ScanTrx["Scan for .trx Files"]
    ScanTrx --> TimeFilter["Filter by Modification Timestamp"]
    TimeFilter --> ReadContent["Read XML Content"]
    ReadContent --> XmlReader["quick_xml::Reader Parsing"]
    XmlReader --> ExtractTags["Extract UnitTestResult, Times, Output"]
    ExtractTags --> Aggregate["Merge into TestSummary Struct"]
```
Sources:
- `src/cmds/dotnet/dotnet_trx.rs`

## Test Runner Mode Detection (MTP vs VSTest)

`dotnet test` can use different execution backends: traditional VSTest or the modern Microsoft Testing Platform (MTP). RTK detects the active runner to determine how test outcomes and result files are structured.

The detection logic is implemented in `detect_test_runner_mode` within `src/cmds/dotnet/dotnet_cmd.rs`:
1. **Explicit Argument Check**: Inspects arguments for explicit `--test-runner MTP` or `--test-runner VSTest` flags.
2. **Project File Inspection**: Searches parent and local `.csproj` or `.fsproj` files using `quick_xml` for `<UseMicrosoftTestingPlatformRunner>` or `<UseTestingPlatformRunner>` properties set to `true`.
3. **Fallback**: Defaults to `VSTest` if no explicit settings are discovered.

### Test Runner Detection Logic

```mermaid
graph TD
    Start["dotnet test Invocation"] --> CheckArg{Explicit --test-runner flag?}
    CheckArg -->|MTP| ModeMTP["TestRunnerMode::MTP"]
    CheckArg -->|VSTest| ModeVSTest["TestRunnerMode::VSTest"]
    CheckArg -->|None| FindProj["Search .csproj / .fsproj files"]
    FindProj --> ParseXml["Parse Property Elements via quick_xml"]
    ParseXml --> CheckProp{UseMicrosoftTestingPlatformRunner == true?}
    CheckProp -->|Yes| ModeMTP
    CheckProp -->|No| ModeVSTest
```
Sources:
- `src/cmds/dotnet/dotnet_cmd.rs`
- `src/cmds/dotnet/dotnet_trx.rs`

---

# Page: PHP and Ruby Tools

# PHP and Ruby Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/git/gt_cmd.rs](src/cmds/git/gt_cmd.rs)
- [src/cmds/js/next_cmd.rs](src/cmds/js/next_cmd.rs)
- [src/cmds/mod.rs](src/cmds/mod.rs)
- [src/cmds/php/README.md](src/cmds/php/README.md)
- [src/cmds/php/artisan_cmd.rs](src/cmds/php/artisan_cmd.rs)
- [src/cmds/php/ecs_cmd.rs](src/cmds/php/ecs_cmd.rs)
- [src/cmds/php/mod.rs](src/cmds/php/mod.rs)
- [src/cmds/php/paratest_cmd.rs](src/cmds/php/paratest_cmd.rs)
- [src/cmds/php/pest_cmd.rs](src/cmds/php/pest_cmd.rs)
- [src/cmds/php/php_cmd.rs](src/cmds/php/php_cmd.rs)
- [src/cmds/php/phpstan_cmd.rs](src/cmds/php/phpstan_cmd.rs)
- [src/cmds/php/phpt_cmd.rs](src/cmds/php/phpt_cmd.rs)
- [src/cmds/php/phpunit_cmd.rs](src/cmds/php/phpunit_cmd.rs)
- [src/cmds/php/pint_cmd.rs](src/cmds/php/pint_cmd.rs)
- [src/cmds/php/utils.rs](src/cmds/php/utils.rs)
- [src/cmds/ruby/rake_cmd.rs](src/cmds/ruby/rake_cmd.rs)
- [src/cmds/ruby/rspec_cmd.rs](src/cmds/ruby/rspec_cmd.rs)
- [src/cmds/system/ls.rs](src/cmds/system/ls.rs)
- [src/cmds/system/tree.rs](src/cmds/system/tree.rs)

</details>



This page details the RTK integrations for PHP and Ruby development tools. It covers the implementation of filters for various commands within `src/cmds/php/` and `src/cmds/ruby/`, explaining how RTK processes their output to provide concise and actionable summaries. The PHP tools include `php`, `artisan`, `phpunit`, `phpstan`, `pest`, `paratest`, `phpt`, `ecs`, and `pint`. For Ruby, the tools covered are `rake`, `rspec`, and `rubocop`.

## PHP Tools

The PHP command integrations are located in the `src/cmds/php/` directory. These modules leverage common utilities for command execution and output stripping, and each provides specialized filtering logic for its respective tool.

### Common PHP Utilities

The `src/cmds/php/utils.rs` module provides shared functionalities for PHP tool integrations.

- `php_tool_command(tool: &str)`: This function constructs a `Command` for a given PHP tool. It first attempts to locate the tool within Composer's `vendor/bin` directory using `composer_tool_paths` and `resolve_binary`. If found, it uses that path; otherwise, it falls back to `resolved_command` to find the tool in the system's PATH. This ensures that both globally installed and Composer-managed tools are correctly invoked [src/cmds/php/utils.rs:11-23]().
- `strip_ansi_and_controls(input: &str)`: This utility removes ANSI escape codes and control characters from a string, ensuring that raw terminal output is clean before filtering [src/cmds/php/utils.rs:32-35]().
- `detect_php_test_runner()`: This function attempts to identify the PHP test runner being used (Pest or PHPUnit) by checking for the presence of `vendor/bin/pest`, `vendor/bin/phpunit`, `phpunit.xml`, or `phpunit.xml.dist` [src/cmds/php/utils.rs:44-61](). This detection is crucial for applying the correct test output filtering logic.

Sources:
- [src/cmds/php/utils.rs]()

### `php` Command

The `php_cmd.rs` module handles the generic `php` command, including syntax checks and routing to `artisan` filters.

The `run` function in `src/cmds/php/php_cmd.rs` dispatches to specific filters based on the arguments provided [src/cmds/php/php_cmd.rs:10-50]().
- If the command includes `-l` or `--syntax-check`, `filter_php_lint_output` is used [src/cmds/php/php_cmd.rs:22,38-40](). This filter summarizes syntax check results, reporting "ok" for no errors or preserving error messages [src/cmds/php/php_cmd.rs:53-85]().
- If the command is `php artisan test`, it uses `filter_artisan_test_output`, which in turn uses `detect_php_test_runner` to apply either Pest or PHPUnit specific test output filtering [src/cmds/php/php_cmd.rs:20-27,41-43]().
- If the command is `php artisan` (but not `test`), `filter_artisan_output` is applied [src/cmds/php/php_cmd.rs:44-46]().
- For all other `php` commands, `filter_php_output` is used, which simply cleans ANSI codes and trims the output [src/cmds/php/php_cmd.rs:47-48,88-96]().

Sources:
- [src/cmds/php/php_cmd.rs]()

### `artisan` Command

The `artisan_cmd.rs` module provides helpers for filtering Laravel Artisan command output.

- `filter_artisan_output(output: &str)`: This function cleans up generic Artisan output by stripping ANSI codes, box drawing characters, reducing multiple dots and spaces, and collapsing blank lines [src/cmds/php/artisan_cmd.rs:15-22]().
- `filter_artisan_test_output(output: &str, runner: PhpTestRunner)`: This function acts as a dispatcher for `artisan test` commands. It uses the detected `PhpTestRunner` (Pest or PHPUnit) to apply the appropriate test runner filter (`filter_test_runner_output`) or falls back to `filter_artisan_output` if the runner is unknown [src/cmds/php/artisan_cmd.rs:24-29]().

Sources:
- [src/cmds/php/artisan_cmd.rs]()

### `phpunit` Command

The `phpunit_cmd.rs` module filters the output of PHPUnit.

The `run` function executes `phpunit` and applies `filter_phpunit_output` [src/cmds/php/phpunit_cmd.rs:33-38]().
- `filter_phpunit_output(output: &str)`: This function parses PHPUnit's plain-text output. It strips ANSI codes and control characters [src/cmds/php/phpunit_cmd.rs:42-43](). It then identifies and extracts failure details, grouping them by test case. It summarizes the total tests, assertions, failures, errors, and skipped tests, and presents a bounded list of failures with their first few detail lines [src/cmds/php/phpunit_cmd.rs:45-107]().
- `FAILURE_HEADING_RE`: A regex `^\d+\) \S` is used to identify the start of a new failure block, ensuring accurate parsing of failure details [src/cmds/php/phpunit_cmd.rs:21]().
- `parse_counts(output: &str)`: This helper extracts aggregate counts (tests, assertions, failures, errors, skipped) from PHPUnit's summary line [src/cmds/php/phpunit_cmd.rs:165-196]().

Sources:
- [src/cmds/php/phpunit_cmd.rs]()

### `phpstan` Command

The `phpstan_cmd.rs` module filters the output of PHPStan, a static analysis tool.

The `run` function in `src/cmds/php/phpstan_cmd.rs` handles `phpstan` execution.
- It first checks if the command is an `analyse` or `analyze` subcommand [src/cmds/php/phpstan_cmd.rs:58-60,102-104](). If not, it runs the command in passthrough mode [src/cmds/php/phpstan_cmd.rs:61-66]().
- For `analyse` commands, it detects if the user has already specified an `--error-format` [src/cmds/php/phpstan_cmd.rs:72-73,117-135](). If not, it injects `--error-format=json` to get structured output [src/cmds/php/phpstan_cmd.rs:75-77]().
- The output is then processed by either `filter_phpstan_json` or `filter_phpstan_text` based on whether JSON format was used [src/cmds/php/phpstan_cmd.rs:88-93]().
- `filter_phpstan_json(output: &str)`: This function deserializes the JSON output into `PhpstanOutput` [src/cmds/php/phpstan_cmd.rs:144-151](). It summarizes global errors and then lists files with errors, sorted by error count. For each file, it shows a bounded number of messages with their line numbers [src/cmds/php/phpstan_cmd.rs:153-195]().
- `PhpstanOutput`, `PhpstanTotals`, `PhpstanFile`, and `PhpstanMessage` structs define the expected JSON structure [src/cmds/php/phpstan_cmd.rs:17-47]().

Sources:
- [src/cmds/php/phpstan_cmd.rs]()

### `pest` Command

The `pest_cmd.rs` module filters the output of the Pest test runner.

The `run` function executes `pest`. It injects `--no-progress` if not already present to suppress verbose progress indicators [src/cmds/php/pest_cmd.rs:12-15](). The output is then filtered by `filter_test_runner_output` [src/cmds/php/pest_cmd.rs:26-31](). This shared test output filter is designed to condense test runner output, typically by removing progress lines and focusing on failures.

Sources:
- [src/cmds/php/pest_cmd.rs]()

### `paratest` Command

The `paratest_cmd.rs` module filters the output of ParaTest, a parallel test runner for PHPUnit.

Similar to `pest`, the `run` function for `paratest` injects `--no-progress` if not already specified [src/cmds/php/paratest_cmd.rs:12-15](). The output is then passed to `filter_test_runner_output` for summarization [src/cmds/php/paratest_cmd.rs:29-30](). This ensures that ParaTest's verbose output, including its banner, random seed, and parallel progress lines, is condensed to a concise summary, primarily focusing on test results and failures [src/cmds/php/paratest_cmd.rs:39-54]().

Sources:
- [src/cmds/php/paratest_cmd.rs]()

### `phpt` Command

The `phpt_cmd.rs` module filters the output of `php run-tests.php`, used for PHP's internal test suite.

The `run` function executes `php run-tests.php`. It injects `--show-diff` if not already present, as diffs are crucial for actionable failure reports, and the filter caps the diff lines anyway [src/cmds/php/phpt_cmd.rs:103-111]().
- `filter_phpt_output(raw: &str)`: This function processes the raw output. It first strips ANSI codes and replaces carriage returns with newlines to normalize the output [src/cmds/php/phpt_cmd.rs:131-133](). It then calls `parse` to extract structured information [src/cmds/php/phpt_cmd.rs:134]().
- `parse(stripped: &str)`: This complex function uses several `LazyLock<Regex>` instances (`STATUS_RE`, `STAT_RE`, `NUMBER_OF_TESTS_RE`, `TIME_RE`) to identify test statuses, aggregate statistics, and extract failure diffs [src/cmds/php/phpt_cmd.rs:163-183](). It handles the `========DIFF========` and `========DONE========` markers to capture diff blocks [src/cmds/php/phpt_cmd.rs:194-204]().
- `build_summary(&parsed: Parsed)`: This function constructs the final summary, including environment information, aggregate counts, and a bounded list of failures with truncated diffs [src/cmds/php/phpt_cmd.rs:142]().

Sources:
- [src/cmds/php/phpt_cmd.rs]()

### `ecs` Command

The `ecs_cmd.rs` module filters the output of EasyCodingStandard (ECS).

The `run` function executes `ecs` and applies `filter_ecs_output` [src/cmds/php/ecs_cmd.rs:18-23]().
- `filter_ecs_output(output: &str)`: This function cleans the output by stripping ANSI codes and control characters [src/cmds/php/ecs_cmd.rs:28](). If ECS reports "No errors found", it returns a concise "✓ ecs: no issues" [src/cmds/php/ecs_cmd.rs:29-31](). Otherwise, it iterates through lines, keeping those that contain file paths, error/fail indicators, or summary information, effectively filtering out verbose progress and decorative elements [src/cmds/php/ecs_cmd.rs:33-47]().

Sources:
- [src/cmds/php/ecs_cmd.rs]()

### `pint` Command

The `pint_cmd.rs` module filters the output of Laravel Pint.

The `run` function executes `pint`. It checks if the user has specified a `--format` [src/cmds/php/pint_cmd.rs:41-43](). If not, and it's not a utility command (`--version`, `--help`), it injects `--format=json` to obtain structured output [src/cmds/php/pint_cmd.rs:49-51]().
- The output is then processed by `filter_pint_json` if JSON was used, or `fallback_tail` otherwise [src/cmds/php/pint_cmd.rs:62-66]().
- `filter_pint_json(output: &str)`: This function deserializes the JSON output into `PintOutput` [src/cmds/php/pint_cmd.rs:84-87](). It summarizes the total changes and files, then lists files with changes, sorted by the number of applied fixers. For each file, it shows a bounded number of applied rules [src/cmds/php/pint_cmd.rs:90-137]().
- `PintOutput` and `PintFile` structs define the expected JSON structure, with aliases to handle schema changes across Pint versions [src/cmds/php/pint_cmd.rs:20-36]().

Sources:
- [src/cmds/php/pint_cmd.rs]()

### PHP Tools Data Flow

```mermaid
graph TD
    subgraph "RTK_PHP_Execution"
        A["run(args, verbose)"] --> B{"Command Dispatcher"};
        B -- "php" --> C{"Parse Arguments"};
        C -- "lint" --> C1["filter_php_lint_output()"];
        C -- "artisan test" --> C2["filter_artisan_test_output()"];
        C -- "artisan" --> C3["filter_artisan_output()"];
        C -- "other" --> C4["filter_php_output()"];

        B -- "artisan" --> D["filter_artisan_output()"];
        B -- "phpunit" --> E["filter_phpunit_output()"];
        B -- "phpstan" --> F{"is_analyse_command()"};
        F -- "Yes" --> F1["Inject --error-format=json"];
        F1 --> F2["filter_phpstan_json()"];
        F -- "No" --> F3["Passthrough / text"];

        B -- "pest" --> G["Inject --no-progress"];
        G --> G1["filter_test_runner_output()"];

        B -- "paratest" --> H["Inject --no-progress"];
        H --> H1["filter_test_runner_output()"];

        B -- "phpt" --> I["Inject --show-diff"];
        I --> I1["filter_phpt_output()"];

        B -- "ecs" --> J["filter_ecs_output()"];

        B -- "pint" --> K{"Has --format?"};
        K -- "No" --> K1["Inject --format=json"];
        K1 --> K2["filter_pint_json()"];
        K -- "Yes" --> K3["fallback_tail()"];

        C1 & C2 & C3 & C4 & D & E & F2 & F3 & G1 & H1 & I1 & J & K2 & K3 --> L["runner::run_filtered()"];
    end
```
Diagram: PHP Tools Data Flow
Sources:
- [src/cmds/php/php_cmd.rs]()
- [src/cmds/php/artisan_cmd.rs]()
- [src/cmds/php/phpunit_cmd.rs]()
- [src/cmds/php/phpstan_cmd.rs]()
- [src/cmds/php/pest_cmd.rs]()
- [src/cmds/php/paratest_cmd.rs]()
- [src/cmds/php/phpt_cmd.rs]()
- [src/cmds/php/ecs_cmd.rs]()
- [src/cmds/php/pint_cmd.rs]()

## Ruby Tools

The Ruby command integrations are located in the `src/cmds/ruby/` directory. These modules use `ruby_exec` from `crate::core::utils` to ensure proper execution of Ruby commands.

### `rubocop` Command

The `rubocop_cmd.rs` module filters the output of RuboCop, a Ruby static code analyzer.

The `run` function in `src/cmds/ruby/rubocop_cmd.rs` executes `rubocop`.
- It checks if the command involves autocorrection (`-a`, `-A`, `--auto-correct`, `--auto-correct-all`) or if the user has already specified a `--format` [src/cmds/ruby/rubocop_cmd.rs:58-64]().
- If neither is true, it injects `--format json` to get structured output [src/cmds/ruby/rubocop_cmd.rs:66-67]().
- The output is then processed by either `filter_rubocop_json` or `filter_rubocop_text` [src/cmds/ruby/rubocop_cmd.rs:79-84]().
- `filter_rubocop_json(output: &str)`: This function deserializes the JSON output into `RubocopOutput` [src/cmds/ruby/rubocop_cmd.rs:107-114](). It summarizes the total offenses and files. It then lists files with offenses, sorted by the worst severity and then alphabetically. For each file, it shows a bounded number of offenses, sorted by severity and line number [src/cmds/ruby/rubocop_cmd.rs:116-192]().
- `severity_rank(severity: &str)`: A helper function to assign a numerical rank to RuboCop severities for sorting purposes (lower rank means more severe) [src/cmds/ruby/rubocop_cmd.rs:93-99]().
- `RubocopOutput`, `RubocopFile`, `RubocopOffense`, `RubocopLocation`, and `RubocopSummary` structs define the expected JSON structure [src/cmds/ruby/rubocop_cmd.rs:17-50]().

Sources:
- [src/cmds/ruby/rubocop_cmd.rs]()

### Ruby Tools Data Flow

```mermaid
graph TD
    subgraph "RTK_Ruby_Execution"
        A["run(args, verbose)"] --> B{"ruby_exec('rubocop')"};
        B --> C{"Check formatting / auto-correct"};
        C -- "No format / no autocorrect" --> C1["Inject --format json"];
        C1 --> C2["filter_rubocop_json()"];
        C -- "Has format / autocorrect" --> C3["filter_rubocop_text()"];
        C2 & C3 --> D["runner::run_filtered()"];
    end
```
Diagram: RuboCop Data Flow
Sources:
- [src/cmds/ruby/rubocop_cmd.rs]()

## Integration with `runner::run_filtered`

Both PHP and Ruby tool integrations extensively use `crate::core::runner::run_filtered` [src/cmds/php/pint_cmd.rs:69-75](), [src/cmds/php/phpt_cmd.rs:121-127](), [src/cmds/php/phpstan_cmd.rs:85-96](), [src/cmds/php/phpunit_cmd.rs:33-39](), [src/cmds/php/paratest_cmd.rs:25-31](), [src/cmds/php/pest_cmd.rs:26-31](), [src/cmds/php/ecs_cmd.rs:18-24](), [src/cmds/php/php_cmd.rs:34-50](), [src/cmds/ruby/rubocop_cmd.rs:75-87](). This core RTK function executes the command, captures its standard output, applies the specified filter function, and then prints the filtered output. It also handles `tee`ing the raw output for recall and tracking purposes. This consistent pattern ensures that all tool integrations benefit from RTK's core features like token optimization and output guarding.

Sources:
- [src/cmds/php/pint_cmd.rs]()
- [src/cmds/php/phpt_cmd.rs]()
- [src/cmds/php/phpstan_cmd.rs]()
- [src/cmds/php/phpunit_cmd.rs]()
- [src/cmds/php/paratest_cmd.rs]()
- [src/cmds/php/pest_cmd.rs]()
- [src/cmds/php/ecs_cmd.rs]()
- [src/cmds/php/php_cmd.rs]()
- [src/cmds/ruby/rubocop_cmd.rs]()

---

# Page: File and Search Operations

# File and Search Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/git/git_cmd.rs](src/cmds/git/git_cmd.rs)
- [src/cmds/git/gt_cmd.rs](src/cmds/git/gt_cmd.rs)
- [src/cmds/js/next_cmd.rs](src/cmds/js/next_cmd.rs)
- [src/cmds/js/prettier_cmd.rs](src/cmds/js/prettier_cmd.rs)
- [src/cmds/python/pip_cmd.rs](src/cmds/python/pip_cmd.rs)
- [src/cmds/python/uv_cmd.rs](src/cmds/python/uv_cmd.rs)
- [src/cmds/ruby/rake_cmd.rs](src/cmds/ruby/rake_cmd.rs)
- [src/cmds/ruby/rspec_cmd.rs](src/cmds/ruby/rspec_cmd.rs)
- [src/cmds/system/README.md](src/cmds/system/README.md)
- [src/cmds/system/ast_grep_cmd.rs](src/cmds/system/ast_grep_cmd.rs)
- [src/cmds/system/ctest_cmd.rs](src/cmds/system/ctest_cmd.rs)
- [src/cmds/system/find_cmd.rs](src/cmds/system/find_cmd.rs)
- [src/cmds/system/ls.rs](src/cmds/system/ls.rs)
- [src/cmds/system/tree.rs](src/cmds/system/tree.rs)
- [src/cmds/system/wc_cmd.rs](src/cmds/system/wc_cmd.rs)
- [tests/fixtures/ast_grep_lazylock_raw.json](tests/fixtures/ast_grep_lazylock_raw.json)
- [tests/fixtures/ast_grep_lazylock_raw.txt](tests/fixtures/ast_grep_lazylock_raw.txt)
- [tests/fixtures/ctest_long_regex_list_raw.txt](tests/fixtures/ctest_long_regex_list_raw.txt)
- [tests/fixtures/ctest_nested_result_raw.txt](tests/fixtures/ctest_nested_result_raw.txt)
- [tests/fixtures/ctest_spoofed_framing_raw.txt](tests/fixtures/ctest_spoofed_framing_raw.txt)
- [tests/fixtures/ctest_stop_on_failure_raw.txt](tests/fixtures/ctest_stop_on_failure_raw.txt)
- [tests/git_log_cap_notice_test.rs](tests/git_log_cap_notice_test.rs)
- [tests/grep_context_test.rs](tests/grep_context_test.rs)
- [tests/grep_faithful_format_test.rs](tests/grep_faithful_format_test.rs)
- [tests/guard_integration_test.rs](tests/guard_integration_test.rs)
- [tests/search_compress_test.rs](tests/search_compress_test.rs)
- [tests/search_error_test.rs](tests/search_error_test.rs)
- [tests/search_faithful_test.rs](tests/search_faithful_test.rs)
- [tests/search_file_list_fold_test.rs](tests/search_file_list_fold_test.rs)
- [tests/stderr_only_failure_test.rs](tests/stderr_only_failure_test.rs)

</details>



File operations provide token-optimized alternatives to common file system commands (`ls`, `read`, `tree`, `find`, `grep`, `rg`, `ast-grep`, `wc`, `json`, `diff`, `summary`, `env`, `ctest`). These modules achieve 40-90% token reduction through compact formatting, noise directory filtering, and language-aware code stripping.

---

## Module Architecture

The file operation commands are primarily implemented in `src/cmds/system/`. The pattern is generally a proxy to native system binaries (e.g., `ls`, `tree`, `grep`) or a Rust-native implementation leveraging crates like `ignore` for `find`. The intercepted outputs are captured, parsed, and transformed to reduce verbosity and token consumption before printing.

### Natural Language to Code Entity Mapping

The following diagram illustrates the mapping from user-facing file commands to their internal entry points in the codebase, along with shared core utilities and constants they use for filtering and formatting.

```mermaid
graph TD
    subgraph "CLI Interface (main.rs)"
        CLI["rtk [command]"]
    end

    subgraph "System Command Modules (src/cmds/system/)"
        LS_MOD["ls.rs :: run()"]
        READ_MOD["read.rs :: run()"]
        TREE_MOD["tree.rs :: run()"]
        FIND_MOD["find_cmd.rs :: dispatch()"]
        GREP_MOD["search.rs :: extract_pattern_path()"]
        AST_GREP_MOD["ast_grep_cmd.rs :: run()"]
        WC_MOD["wc_cmd.rs :: run()"]
        JSON_MOD["json_cmd.rs :: run()"]
        DIFF_MOD["diff_cmd.rs :: run()"]
        SUMMARY_MOD["summary.rs :: run()"]
        CTEST_MOD["ctest_cmd.rs :: run()"]
    end

    subgraph "Core Logic & Shared Entities"
        FILTER_LVL["FilterLevel Enum (src/core/filter.rs)"]
        NOISE["NOISE_DIRS Constant (src/cmds/system/constants.rs)"]
        GLOB_MATCH["glob_match() (src/cmds/system/find_cmd.rs)"]
        LANG_DET["Language::from_extension() (src/core/filter.rs)"]
        COMPACT_LS["compact_ls() (src/cmds/system/ls.rs)"]
        NEVER_WORSE["never_worse() (src/core/guard.rs)"]
        TRACKING["tracking::TimedExecution (src/core/tracking.rs)"]
    end

    CLI -->|"ls"| LS_MOD
    CLI -->|"read"| READ_MOD
    CLI -->|"tree"| TREE_MOD
    CLI -->|"find"| FIND_MOD
    CLI -->|"grep/rg"| GREP_MOD
    CLI -->|"ast-grep"| AST_GREP_MOD
    CLI -->|"wc"| WC_MOD
    CLI -->|"json"| JSON_MOD
    CLI -->|"diff"| DIFF_MOD
    CLI -->|"summary"| SUMMARY_MOD
    CLI -->|"ctest"| CTEST_MOD

    LS_MOD --> COMPACT_LS
    LS_MOD --> NOISE
    READ_MOD --> FILTER_LVL
    READ_MOD --> LANG_DET
    TREE_MOD --> NOISE
    FIND_MOD --> GLOB_MATCH
    JSON_MOD --> NEVER_WORSE
    JSON_MOD --> TRACKING
    WC_MOD --> TRACKING
    CTEST_MOD --> TRACKING
```

Sources:
[src/cmds/system/ls.rs:22-22](), [src/cmds/system/read.rs:9-16](), [src/cmds/system/tree.rs:14-14](), [src/cmds/system/find_cmd.rs:142-194](), [src/cmds/system/search.rs:145-210](), [src/cmds/system/ast_grep_cmd.rs:1-15](), [src/cmds/git/gt_cmd.rs:11-33](), [src/cmds/system/constants.rs:1-27](), [src/cmds/system/wc_cmd.rs:15-41](), [src/cmds/system/json_cmd.rs:42-56](), [src/cmds/system/ctest_cmd.rs:73-94](), [src/core/guard.rs:3-3](), [src/core/tracking.rs:1-1]()

---

## Shared Infrastructure: NOISE_DIRS and Filter Levels

### NOISE_DIRS Filtering

RTK maintains a curated list of noisy directory patterns that often contain irrelevant or redundant information, such as build artifacts, caches, and dependencies. This list is defined as the constant `NOISE_DIRS` in `src/cmds/system/constants.rs`.

Some important entries include:

| Category | Examples |
|---|---|
| Dependencies | `node_modules`, `.venv`, `venv`, `env` |
| Build/Dist | `target`, `dist`, `build`, `.next`, `.turbo`, `.vercel` |
| Caches | `__pycache__`, `.cache`, `.pytest_cache`, `.mypy_cache` |
| Metadata / IDEs | `.git`, `.DS_Store`, `.idea`, `.vscode`, `.vs` |
| Temporary / Packaging| `.tox`, `*.egg-info`, `.eggs` |

These noise directories are used as exclusion filters injected when running commands like `ls` and `tree` to prune large irrelevant outputs, thus significantly reducing token usage.

- In `ls.rs`, these dirs affect the listing by omitting entries for noise directories during parsing and filtering [src/cmds/system/ls.rs:3-3]().
- In `tree.rs`, `NOISE_DIRS` are joined into an ignore pattern passed via `-I` argument to the native `tree` command if the user hasn't specified their own ignore or the `-a` (all) flag, ensuring token savings without losing user control [src/cmds/system/tree.rs:30-33]().

### Filter Levels in read Command

The `read` command uses a filtering infrastructure defined in `src/core/filter.rs` which exposes a `FilterLevel` enum with variants:

- `None`: No filtering, raw content.
- `Minimal`: Removes some common comment types and blank lines but preserves docstrings or important comments.
- `Aggressive`: Strips all comments and reduces blank lines aggressively for maximum token saving.

Language detection is done with a `Language` type via file extension mapping, allowing correct comment syntax identification.

Sources:
[src/cmds/system/constants.rs:1-27](), [src/cmds/system/ls.rs:3-3](), [src/cmds/system/tree.rs:9-33](), [src/core/filter.rs:8-33](), [src/core/filter.rs:59-77]()

---

## Command Implementations

### ls — Directory Listing

**File:** [src/cmds/system/ls.rs]()

#### Overview
The `ls` command implementation wraps the native `ls` binary with forced flags (`-la`) for consistent long listing output. Its focus is parsing this output to produce a compact token-optimized summary.

#### Key Implementation Details
- The command is constructed with `resolved_command("ls")` and forced to always include `-la` [src/cmds/system/ls.rs:51-53]().
- Date/time in `ls` lines is identified by a regex anchor `LS_DATE_RE` which matches month, day, and either time or year portion [src/cmds/system/ls.rs:15-20]().
- Parsing logic for each line extracts file type, permissions, size, and filename [src/cmds/system/ls.rs:150-180]().

Sources:
[src/cmds/system/ls.rs:12-206](), [src/cmds/system/constants.rs:1-27]()

---

### read — File Reading with Language-Aware Filter Levels

**File:** [src/cmds/system/read.rs]()

The `read` command reads a file and applies a filter based on language-detected syntax and desired filtering level. This includes comment stripping and removing boilerplate to reduce token use.

- Supports three filtering levels via `FilterLevel` enum [src/core/filter.rs:8-12]().
- Language detection via file extension maps a file to a known `Language` variant [src/core/filter.rs:59-77]().

Sources:
[src/cmds/system/read.rs:5-60](), [src/core/filter.rs:8-250]()

---

### tree — Directory Tree Listing with Noise Filtering

**File:** [src/cmds/system/tree.rs]()

- Checks for presence of `tree` executable (errors out with install instructions if missing) [src/cmds/system/tree.rs:14-23]().
- Unless the user specifies `-a/--all`, the filter injects `-I` with a joined regex of `NOISE_DIRS` [src/cmds/system/tree.rs:27-33]().
- The output filter removes the final summary line to save tokens [src/cmds/system/tree.rs:65-94]().

Sources:
[src/cmds/system/tree.rs:14-94](), [src/cmds/system/constants.rs:1-27]()

---

### find — File Search with Grouping

**File:** [src/cmds/system/find_cmd.rs]()

The `find` command in RTK offers both a simplified RTK-specific syntax and support for a subset of native `find` expressions. It uses the `ignore` crate for efficient filesystem traversal and groups results by directory.

#### Key Implementation Details
- **Dispatch Logic:** The `dispatch` function determines whether to use the native `find` command (if complex expressions or verbatim actions like `-exec` are present) or to handle the search natively within RTK [src/cmds/system/find_cmd.rs:152-208]().
- **RTK Syntax:** A simplified syntax `rtk find <pattern> [path] [-m max] [-t type]` is supported, where `pattern` can contain `*` and `?` globs [src/cmds/system/find_cmd.rs:152-162]().
- **Glob Matching:** The `glob_match` and `glob_match_inner` functions provide basic glob pattern matching for `*` and `?` [src/cmds/system/find_cmd.rs:14-30]().
- **Subset Parsing:** The `parse_subset` function identifies and extracts common `find` predicates like `-name`, `-iname`, `-type`, `-maxdepth`, and RTK-specific `-m`/`--max` and `-t`/`--file-type` [src/cmds/system/find_cmd.rs:107-146]().
- **Verbatim Actions:** If the `find` command includes actions like `-exec`, `-delete`, or `-print`, RTK falls back to running the native `find` command directly without filtering [src/cmds/system/find_cmd.rs:58-61]().

Sources:
[src/cmds/system/find_cmd.rs:1-209]()

---

### grep / rg — Search Output Compression

**File:** [src/cmds/system/search.rs]()

RTK provides a shared compression engine for `grep` and `rg` that groups matches by file and caps output.

#### Implementation Highlights
- **Engine Faithfulness:** `rtk grep` runs `grep` and `rtk rg` runs `rg` to preserve regex dialects and ignore semantics [src/cmds/system/search.rs:3-7](), [tests/search_faithful_test.rs:102-137]().
- **Flag Handling:** Extensive logic in `extract_pattern_path` handles value-taking flags (e.g., `-A`, `-B`, `-C`, `--regexp`) to correctly separate patterns from paths [src/cmds/system/search.rs:145-210]().
- **Output Grouping:** Matches are grouped by file using `grep_slug` and `match_block` to reduce repeated filename headers. For file list outputs (`-l`, `-L`, `--files`), RTK folds shared directory prefixes into a `<prefix> (N files)` header [src/cmds/system/search.rs:115-133](), [tests/search_file_list_fold_test.rs:43-72]().
- **Context Preservation:** When context flags (`-A`, `-B`, `-C`) are used, RTK ensures that context lines are preserved and separated by `---` for non-adjacent blocks [tests/grep_context_test.rs:27-68]().
- **Safety Net Passthrough:** Certain flags that break RTK's NUL-based reparse (e.g., `-N` for `rg`, `-I` for `grep`, `--heading`, `-p`) trigger a passthrough mode [tests/search_compress_test.rs:131-217]().

Sources:
[src/cmds/system/search.rs:1-210](), [tests/search_faithful_test.rs:99-130](), [tests/search_file_list_fold_test.rs:43-72](), [tests/grep_context_test.rs:27-68](), [tests/search_compress_test.rs:131-217](), [tests/grep_faithful_format_test.rs:32-44]()

---

### ast-grep — Structural Code Search

**File:** [src/cmds/system/ast_grep_cmd.rs]()

The `ast-grep` command implementation filters `ast-grep run` plain-mode output by grouping matches by file and capping how many are shown.

#### Key Implementation Details
- **Subcommand Filtering:** Only `run` plain output has the `path:line:content` shape parsed by this module; other subcommands like `scan`, `test`, `outline`, or explicit `--json` flags are handled with passthrough or near-passthrough logic [src/cmds/system/ast_grep_cmd.rs:1-5]().
- **Token-Aware Argument Tokenizer:** Uses `arg_tokenizer::tokenize_grammar` with custom value-taking rules (`global_takes_value` and `run_takes_value`) to safely parse arguments without swallowing paths or patterns [src/cmds/system/ast_grep_cmd.rs:63-105]().

Sources:
[src/cmds/system/ast_grep_cmd.rs:1-142]()

---

### wc — Word, Line, Byte Count

**File:** [src/cmds/system/wc_cmd.rs]()

The `wc` command provides a compact filter for the native `wc` utility, stripping redundant paths and alignment padding to reduce output size.

#### Key Implementation Details
- **Mode Detection:** The `detect_mode` function determines which columns (`lines`, `words`, `bytes`, `chars`) the user requested based on flags like `-l`, `-w`, `-c`, `-m` [src/cmds/system/wc_cmd.rs:60-120]().
- **Single File Formatting:** For single-file outputs, formats results concisely (e.g., `30L 96W 978B`) [src/cmds/system/wc_cmd.rs:139-167]().
- **Stdin Handling:** If no file operands are provided, `rtk wc` inherits stdin [src/cmds/system/wc_cmd.rs:25-30]().

Sources:
[src/cmds/system/wc_cmd.rs:1-388]()

---

### json — JSON Inspection

**File:** [src/cmds/system/json_cmd.rs]()

The `json` command inspects JSON structures, optionally showing only keys or compacting values, to save tokens on large payloads.

#### Key Implementation Details
- **`render_json`:** Strips leading BOM and applies compacting or schema-only views [src/cmds/system/json_cmd.rs:88-105]().
- **`never_worse` Guard:** Uses `never_worse` from `src/core/guard.rs` to ensure filtered output is never larger than raw content [src/cmds/system/json_cmd.rs:95-95]().
- **Stdin Support:** Processes JSON directly from standard input [src/cmds/system/json_cmd.rs:59-77]().

Sources:
[src/cmds/system/json_cmd.rs:1-431](), [src/core/guard.rs:3-3]()

---

### diff — Differential Output

The `rtk diff` command provides a condensed view of changes, focusing on the most relevant information and stripping redundant metadata headers.

Sources:
[src/cmds/git/gt_cmd.rs:1-214]()

---

### summary — Command Output Summarization

**File:** [src/cmds/system/summary.rs]()

The `summary` command executes an arbitrary command and then summarizes its output. Requires `--shell <name> '<script>'` for shell-specific syntax.

Sources:
[src/cmds/system/README.md:11-12]()

---

### ctest — CMake Test Output Filtering

**File:** [src/cmds/system/ctest_cmd.rs]()

The `ctest` command compacts CTest output while preserving details of failing tests.

#### Key Implementation Details
- **Passthrough Conditions:** `should_passthrough` identifies flags indicating raw output is preferred [src/cmds/system/ctest_cmd.rs:97-126]().
- **Regex-based Parsing:** Uses multiple regexes to parse test results, status, and summaries [src/cmds/system/ctest_cmd.rs:25-47]().
- **Failure Details:** Labels and caps failure details, deduplicates retries, and falls back to raw trailers for unparsed failures [src/cmds/system/README.md:9-9]().

Sources:
[src/cmds/system/ctest_cmd.rs:1-1851](), [src/cmds/system/README.md:9-9]()

---

## Data Flow: System Commands Execution and Filtering

The core pattern for file operations involves:

1. **Command Invocation:** The CLI routes commands to the relevant module's `run()` function.
2. **Native Command Execution:** A native system tool is spawned with processed arguments.
3. **Output Capture:** Both stdout and stderr are captured as raw text.
4. **Filtering:** Custom closures parse and transform the raw output.
5. **Tracking:** Metrics are recorded in the SQLite database using `tracking::TimedExecution`.

```mermaid
sequenceDiagram
    participant CLI as "main.rs"
    participant CMD as "ls.rs / search.rs / wc_cmd.rs"
    participant RUN as "runner.rs"
    participant SYS as "System Binary"
    participant FILTER as "Output Transformation"
    participant TRACK as "tracking.rs"

    CLI->>CMD: "run(args)"
    CMD->>TRACK: "TimedExecution::start()"
    CMD->>RUN: "run_filtered(Command, filter_closure, RunOptions)"
    RUN->>SYS: "spawn() & capture_output()"
    SYS-->>RUN: "Raw Output (stdout/stderr)"
    RUN->>FILTER: "apply filter_closure(raw_output)"
    FILTER-->>RUN: "Filtered Output"
    RUN->>CMD: "return exit_code"
    CMD->>TRACK: "timer.track(label, command, raw_output, filtered_output)"
    CMD->>CLI: "print(filtered_output) & return exit_code"
```

Sources:
[src/cmds/system/ls.rs:85-126](), [src/cmds/system/search.rs:9-14](), [src/cmds/system/wc_cmd.rs:15-41](), [src/cmds/system/json_cmd.rs:42-56](), [src/cmds/system/ctest_cmd.rs:73-94](), [src/core/tracking.rs:1-1]()

---

# Page: Git and Forge Tools

# Git and Forge Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/cloud/aws_cmd.rs](src/cmds/cloud/aws_cmd.rs)
- [src/cmds/git/diff_cmd.rs](src/cmds/git/diff_cmd.rs)
- [src/cmds/git/gh_cmd.rs](src/cmds/git/gh_cmd.rs)
- [src/cmds/git/glab_cmd.rs](src/cmds/git/glab_cmd.rs)
- [src/cmds/system/deps.rs](src/cmds/system/deps.rs)
- [src/cmds/system/json_cmd.rs](src/cmds/system/json_cmd.rs)
- [src/core/guard.rs](src/core/guard.rs)
- [src/core/truncate.rs](src/core/truncate.rs)
- [tests/diff_byte_accuracy_test.rs](tests/diff_byte_accuracy_test.rs)
- [tests/fixtures/diff/diff_ru_fr_raw.txt](tests/fixtures/diff/diff_ru_fr_raw.txt)
- [tests/fixtures/diff/git_diff_no_newline_raw.txt](tests/fixtures/diff/git_diff_no_newline_raw.txt)
- [tests/fixtures/diff/git_diff_no_prefix_raw.txt](tests/fixtures/diff/git_diff_no_prefix_raw.txt)
- [tests/fixtures/diff/git_diff_submodule_dirty_raw.txt](tests/fixtures/diff/git_diff_submodule_dirty_raw.txt)
- [tests/fixtures/diff/hg_export_raw.txt](tests/fixtures/diff/hg_export_raw.txt)
- [tests/gh_double_dash_test.rs](tests/gh_double_dash_test.rs)
- [tests/glab_argv_test.rs](tests/glab_argv_test.rs)

</details>



This page details RTK's integration with Git and popular forge command-line interfaces like GitHub CLI (`gh`) and GitLab CLI (`glab`). It covers how RTK processes `git` subcommands, the routing mechanism for `gt_cmd`, diff condensation logic, and the filtering applied to `gh` and `glab` outputs.

## Git Subcommands and Routing

RTK provides token-optimized output for several `git` subcommands, aiming to present essential information concisely. The `rtk git` command acts as a proxy, intercepting specific subcommands and applying custom filters.

The `GitCommand` enum defines the set of `git` subcommands that RTK explicitly handles [src/cmds/git/git_cmd.rs:21-35](). The `run` function dispatches execution to specific handler functions based on the `GitCommand` variant [src/cmds/git/git_cmd.rs:95-133](). Commands not explicitly handled are passed through directly to the underlying binary without modification.

```mermaid
graph TD
    A["rtk git <subcommand>"] --> B["GitCommand enum (src/cmds/git/git_cmd.rs)"]
    B --> C["run() dispatcher (src/cmds/git/git_cmd.rs)"]
    C -->|Diff| D["run_diff() -> diff_cmd.rs"]
    C -->|Log| E["run_log()"]
    C -->|Status| F["run_status() (porcelain -b)"]
    C -->|Other/Unsupported| G["Passthrough to underlying git"]
```
Sources:
- [src/cmds/git/git_cmd.rs:21-35]()
- [src/cmds/git/git_cmd.rs:58-93]()
- [src/cmds/git/git_cmd.rs:95-133]()

## Git Diff Condensation

RTK's `git diff` and standalone `rtk diff` command provide an ultra-condensed view, focusing only on changed lines without context. This is implemented in `src/cmds/git/diff_cmd.rs`.

### Data Flow and Key Functions

1. **`run(file1, file2, verbose)`**: Entry point for `rtk diff` [src/cmds/git/diff_cmd.rs:44-104](). Reads files as bytes first to handle non-UTF-8 data gracefully without triggering false I/O failures [src/cmds/git/diff_cmd.rs:55-70]().
2. **`FileComparison` Enum**: Categorizes comparison outcomes [src/cmds/git/diff_cmd.rs:106-123]():
   - `Identical`: Byte-identical files.
   - `InvisibleDifference(String)`: Bytes differ, but `str::lines()` sees them as identical (e.g., CRLF vs LF differences).
   - `Lines(DiffResult)`: Line-level differences with hunks.
3. **`compare_files(content1, content2)`**: Performs the core comparison logic, verifying byte equality before line normalization [src/cmds/git/diff_cmd.rs:125-149]().
4. **`never_worse` Guard**: Applies token-budget enforcement to ensure RTK output is never larger than raw output, with specific allowances for formatting explanations [src/core/guard.rs:20-33]().

```mermaid
graph TD
    A["run(file1, file2) [src/cmds/git/diff_cmd.rs]"] --> B{"fs::read() bytes"}
    B -->|Read Error| C["Exit 2: I/O Trouble"]
    B -->|Binary/Non-UTF8| D["Compare bytes directly"]
    B -->|UTF-8 Content| E["compare_files() [src/cmds/git/diff_cmd.rs]"]
    E -->|Byte-Identical| F["FileComparison::Identical"]
    E -->|Bytes Differ, Lines Same| G["FileComparison::InvisibleDifference"]
    E -->|Lines Differ| H["FileComparison::Lines(DiffResult)"]
    F --> I["Print [ok] Files are identical"]
    G --> J["Print whitespace/line ending explanation"]
    H --> K["render_diff() -> select_file_diff_output()"]
    K --> L["never_worse() guard [src/core/guard.rs]"]
    L --> M["Print Final Condensed Diff"]
```
Sources:
- [src/cmds/git/diff_cmd.rs:44-104]()
- [src/cmds/git/diff_cmd.rs:106-123]()
- [src/cmds/git/diff_cmd.rs:125-149]()
- [src/core/guard.rs:20-33]()

## Forge CLI Tools: `gh` and `glab`

RTK integrates with GitHub CLI (`gh`) and GitLab CLI (`glab`) to compress verbose JSON payloads into concise summaries.

### Shared Filtering Principles

- **JSON Output Injection**: Commands are executed with `-F json` or `--json` flags injected by RTK if not explicitly provided [src/cmds/git/gh_cmd.rs:114-116](), [src/cmds/git/glab_cmd.rs:156-165]().
- **Markdown Body Filtering**: Descriptions and comments are cleaned using `filter_markdown_body` to strip HTML comments, badges, and image-only lines while preserving code blocks [src/cmds/git/gh_cmd.rs:28-101](), [src/cmds/git/glab_cmd.rs:43-106]().
- **User Projection Passthrough**: If explicit JSON fields are requested via flags like `--json`, RTK respects the projection and passes through output verbatim [src/cmds/git/gh_cmd.rs:114-116]().

### GitHub CLI (`gh`) Integration

Managed via `src/cmds/git/gh_cmd.rs`, supporting subcommands such as `gh pr list`, `gh pr view`, `gh issue list`, `gh issue view`, `gh run list`, and `gh run view`.

```mermaid
graph TD
    A["rtk gh <subcommand> [args] [src/cmds/git/gh_cmd.rs]"] --> B{"Match Subcommand"}
    B -->|pr list / pr view / etc.| C["Inject -F json / --json"]
    C -->|Execute gh| D["Parse JSON Payload"]
    D --> E["filter_markdown_body() [src/cmds/git/gh_cmd.rs]"]
    E --> F["Extract Fields & Format Summary"]
    F --> G["Print Compact Output"]
    B -->|Explicit --json flag| H["Passthrough Raw gh Output"]
```
Sources:
- [src/cmds/git/gh_cmd.rs:1-116]()
- [tests/gh_double_dash_test.rs:1-144]()

### GitLab CLI (`glab`) Integration

Managed via `src/cmds/git/glab_cmd.rs`, mirroring `gh` patterns while adapting to GitLab-specific nomenclature:
- MR notation: `!42` instead of `#42`
- States: lowercase `opened`/`merged`/`closed`
- Author: `author.username` instead of `author.login`
- URL: `web_url` instead of `url`
- Description: `description` instead of `body`

```mermaid
graph TD
    A["rtk glab <subcommand> [args] [src/cmds/git/glab_cmd.rs]"] --> B{"Match Subcommand"}
    B -->|mr list / mr view / etc.| C["Inject -F json"]
    C -->|Execute glab| D["Parse JSON Payload"]
    D --> E["filter_markdown_body() [src/cmds/git/glab_cmd.rs]"]
    E --> F["Extract GitLab Fields (web_url, author.username)"]
    F --> G["Print Compact Output"]
    B -->|Explicit --jq / --json| H["Passthrough Raw glab Output"]
```
Sources:
- [src/cmds/git/glab_cmd.rs:1-171]()
- [tests/glab_argv_test.rs:1-174]()

## Argument Tokenizer and Double-Dash Handling

Both `gh` and `glab` command wrappers utilize the argument tokenizer (`src/core/arg_tokenizer.rs`) to correctly distinguish between command flags, values, and positional identifiers (such as PR or MR numbers). Special care is taken with `--` (double-dash) separators so that RTK's own option boundary does not incorrectly propagate to the underlying forge binary [tests/gh_double_dash_test.rs:1-144](), [tests/glab_argv_test.rs:116-174]().

---

# Page: Cloud and Container Tools

# Cloud and Content Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/cloud/README.md](src/cmds/cloud/README.md)
- [src/cmds/cloud/curl_cmd.rs](src/cmds/cloud/curl_cmd.rs)
- [src/cmds/cloud/psql_cmd.rs](src/cmds/cloud/psql_cmd.rs)
- [src/cmds/system/read.rs](src/cmds/system/read.rs)
- [src/core/filter.rs](src/core/filter.rs)
- [src/filters/pulumi-destroy.toml](src/filters/pulumi-destroy.toml)
- [src/filters/pulumi-preview.toml](src/filters/pulumi-preview.toml)
- [src/filters/pulumi-refresh.toml](src/filters/pulumi-refresh.toml)
- [src/filters/pulumi-stack.toml](src/filters/pulumi-stack.toml)
- [src/filters/pulumi-up.toml](src/filters/pulumi-up.toml)
- [tests/curl_stdin_test.rs](tests/curl_stdin_test.rs)
- [tests/fixtures/oc_pods.json](tests/fixtures/oc_pods.json)
- [tests/read_window_bytes_test.rs](tests/read_window_bytes_test.rs)

</details>



This page documents RTK's integration with cloud and containerization tools located in `src/cmds/cloud/`, including Docker, Kubernetes (`kubectl`), OpenShift (`oc`), AWS CLI, `curl`, `wget`, `psql`, and declarative infrastructure tools like Pulumi and Terraform [src/cmds/cloud/README.md:1-11](). These commands provide compact, token-optimized output for administrative operations by filtering redundant metadata, aggregating statuses, and applying TOML-based filters or custom binary handlers.

Sources: [src/cmds/cloud/README.md:1-11]()

---

## Overview

RTK supports cloud and container ecosystems through the `src/cmds/cloud/` module [src/cmds/cloud/README.md:1-11](). It implements specialized parsers for common administrative commands to reduce the verbosity of tables, logs, and JSON outputs while preserving exit codes and output safety guards.

All commands preserve exit codes for CI/CD compatibility and provide fallback to raw output on parsing failures [src/cmds/cloud/container.rs:47-51]().

Sources: [src/cmds/cloud/container.rs:47-51](), [src/cmds/cloud/README.md:1-11]()

---

## Architecture

### Module Structure and Data Flow

The cloud and container tools utilize modules within `src/cmds/cloud/` [src/cmds/cloud/README.md:1-11](). Each tool has its own module file (e.g., `aws_cmd.rs`, `curl_cmd.rs`, `psql_cmd.rs`) or is grouped under `container.rs` for Docker, Kubernetes, and OpenShift [src/cmds/cloud/README.md:1-11]().

Title: Cloud and Container Tools Code Entity Mapping
```mermaid
graph TD
    subgraph "CLI Dispatch [src/main.rs]"
        MainCmd["Commands Enum"]
    end

    subgraph "Cloud Commands [src/cmds/cloud/]"
        ContainerMod["container.rs"]
        AwsMod["aws_cmd.rs"]
        CurlMod["curl_cmd.rs"]
        WgetMod["wget_cmd.rs"]
        PsqlMod["psql_cmd.rs"]
        PulumiToml["pulumi-*.toml"]
        TerraformToml["terraform-*.toml"]
    end

    subgraph "Core Utilities [src/core/]"
        Runner["runner::run_filtered"]
        Stream["stream::exec_capture"]
        Tracking["tracking::TimedExecution"]
        Guard["guard::never_worse"]
        Tee["tee::force_tee_hint"]
        Utils["utils::resolved_command"]
    end

    MainCmd -- "rtk docker/kubectl/oc" --> ContainerMod
    MainCmd -- "rtk aws" --> AwsMod
    MainCmd -- "rtk curl" --> CurlMod
    MainCmd -- "rtk wget" --> WgetMod
    MainCmd -- "rtk psql" --> PsqlMod
    MainCmd -- "rtk pulumi/terraform" --> TomlFilterEngine

    ContainerMod --> Runner
    ContainerMod --> Tracking
    ContainerMod --> Guard
    ContainerMod --> Tee
    ContainerMod --> Utils

    AwsMod --> Runner
    AwsMod --> Tracking
    AwsMod --> Guard
    AwsMod --> Tee
    AwsMod --> Utils

    CurlMod --> Tracking
    CurlMod --> Tee
    CurlMod --> Utils

    WgetMod --> Tracking
    WgetMod --> Tee
    WgetMod --> Utils

    PsqlMod --> Runner
    PsqlMod --> Tracking
    PsqlMod --> Utils

    TomlFilterEngine --> Runner
    TomlFilterEngine --> Tracking
    TomlFilterEngine --> Guard
```
Sources: [src/cmds/cloud/container.rs:1-56](), [src/cmds/cloud/aws_cmd.rs:1-30](), [src/cmds/cloud/curl_cmd.rs:25-98](), [src/cmds/cloud/psql_cmd.rs:28-47](), [src/cmds/cloud/README.md:1-11]()

### Command Execution Pipeline

Title: Cloud and Container Output Processing Flow
```mermaid
sequenceDiagram
    participant U as "User/LLM"
    participant RTK as "RTK CLI"
    participant CMD as "Command Module (e.g., curl_cmd.rs)"
    participant BIN as "External Binary"
    participant CORE as "Core RTK Logic (runner, tracking, tee)"

    U->>RTK: "rtk <cloud_tool> <args>"
    RTK->>CMD: Call `run` function
    CMD->>BIN: Execute external binary via `resolved_command`
    BIN-->>CMD: Raw stdout/stderr bytes
    CMD->>CMD: Apply specific filtering logic (JSON parsing, regex, truncation, binary check)
    alt If truncation occurs and tee is enabled
        CMD->>CORE: `force_tee_hint(raw_output, slug)`
        CORE-->>CMD: Tee hint (e.g., recovery file path)
    end
    CMD->>CORE: `runner::emit_guarded` or direct write
    CORE->>U: Print filtered output (or raw via `never_worse`)
    CORE->>CORE: `tracking::TimedExecution::track`
    U-->>RTK: Exit code from binary
```
Sources: [src/cmds/cloud/curl_cmd.rs:25-98](), [src/cmds/cloud/psql_cmd.rs:28-47](), [src/cmds/cloud/container.rs:41-55]()

---

## Docker and Kubernetes/OpenShift Commands

These commands are handled by `src/cmds/cloud/container.rs` [src/cmds/cloud/README.md:1-8]().

### `rtk docker ps`

Lists running containers with compact formatting. Instead of the standard wide table, RTK requests a specific tab-separated format from the Docker daemon using the `--format` flag [src/cmds/cloud/container.rs:71-75]().

**Filtering Strategy:**
- **ID Truncation**: Shortens container IDs to 12 characters [src/cmds/cloud/container.rs:210-210]().
- **Image Shortening**: Extracts only the last part of the image name, omitting registry and path prefixes [src/cmds/cloud/container.rs:213-213]().
- **Port Compaction**: Aggregates port ranges into a dense string via `compact_ports` [src/cmds/cloud/container.rs:215-215]().
- **Limit**: Displays up to `CAP_LIST` containers (default 15), then summarizes the remainder [src/cmds/cloud/container.rs:89-101]().
- **Status Partitioning**: For `ps -a` (`docker_ps_all`), RTK separates running containers from stopped/exited ones into distinct groups [src/cmds/cloud/container.rs:144-157]().

Sources: [src/cmds/cloud/container.rs:58-225]()

### `rtk docker images`

Lists Docker images with size aggregation, parsing unit strings ("GB", "MB") to calculate total library size [src/cmds/cloud/container.rs:271-284](), truncating long image names (> 40 chars) [src/cmds/cloud/container.rs:302-306](), and summarizing header counts [src/cmds/cloud/container.rs:291-295]().

Sources: [src/cmds/cloud/container.rs:239-317]()

### `rtk docker logs`

Shows container logs, automatically injecting `--tail 100` to prevent flooding the LLM context [src/cmds/cloud/container.rs:327-327]() and passing output through deduplication and log-level highlighting [src/cmds/cloud/container.rs:338-338]().

Sources: [src/cmds/cloud/container.rs:319-343]()

### Kubernetes and OpenShift (`kubectl` / `oc`)

Commands like `get pods`, `get services`, and `logs` are handled via `container.rs`, injecting `-o json` where appropriate [src/cmds/cloud/container.rs:347-347]() and parsing responses via `serde_json::Value` to summarize health, phase, LoadBalancer IPs, and port mappings [src/cmds/cloud/container.rs:45-56](). Logs default to `--tail=100` [src/cmds/cloud/container.rs:359-383]().

Sources: [src/cmds/cloud/container.rs:37-56](), [src/cmds/cloud/container.rs:345-383]()

---

## AWS CLI Service Filters

The `src/cmds/cloud/aws_cmd.rs` module provides specialized filters across 25 AWS services [src/cmds/cloud/README.md:1-7](). It forces `--output json` and processes the structured data [src/cmds/cloud/README.md:1-7]().

**General Strategy:**
- **JSON Output**: Commands execute with `--output json` [src/cmds/cloud/README.md:1-7]().
- **Field Selection & Shortening**: Extracts relevant keys, shortens ARNs via `shorten_arn`, and truncates timestamps via `truncate_iso_date` [src/cmds/cloud/README.md:1-7]().
- **List Limiting**: Caps lists at `MAX_ITEMS` (`CAP_LIST`) [src/cmds/cloud/README.md:1-7]().
- **Tee Hint**: Uses `force_tee_hint()` when truncation occurs to allow retrieving full raw JSON [src/cmds/cloud/README.md:1-7]().

Supported AWS commands include `sts get-caller-identity`, `s3 ls`, `ec2 describe-instances`, `ecs list-services`, `rds describe-db-instances`, `cloudformation list-stacks`, `logs get-log-events`, `lambda list-functions`, `iam list-roles`, `dynamodb scan`, `eks describe-cluster`, and `sqs receive-message` [src/cmds/cloud/README.md:1-7]().

Sources: [src/cmds/cloud/README.md:1-7](), [src/cmds/cloud/aws_cmd.rs:1-189]()

---

## `curl` and `wget`

Modules `src/cmds/cloud/curl_cmd.rs` and `src/cmds/cloud/wget_cmd.rs` manage HTTP client output [src/cmds/cloud/README.md:1-10]().

**Filtering Strategy:**
- **Binary Passthrough**: Validates UTF-8 via `is_binary` (`std::str::from_utf8(bytes).is_err()`). If invalid (binary downloads like zips, pngs, gzip), raw bytes write directly to `stdout` to avoid lossy `U+FFFD` corruption [src/cmds/cloud/curl_cmd.rs:71-80](), [src/cmds/cloud/curl_cmd.rs:107-109]().
- **JSON & Pipe Passthrough**: If output looks like JSON or stdout is not a TTY (pipes, redirects), output passes through unchanged to avoid breaking downstream parsers [src/cmds/cloud/curl_cmd.rs:120-133]().
- **Human-Readable Truncation**: For large non-JSON text in a TTY, output truncates to `MAX_RESPONSE_SIZE` (500 bytes) with a byte count and a tee recovery hint [src/cmds/cloud/curl_cmd.rs:23-23](), [src/cmds/cloud/curl_cmd.rs:134-160]().
- **Error Handling**: On failure, `stderr` and exit codes are surfaced directly without filtering [src/cmds/cloud/curl_cmd.rs:50-64]().

Sources: [src/cmds/cloud/curl_cmd.rs:1-160](), [src/cmds/cloud/README.md:1-10]()

---

## `psql`

The `src/cmds/cloud/psql_cmd.rs` module compresses PostgreSQL output [src/cmds/cloud/README.md:1-11]().

**Filtering Strategy:**
- **Table Format**: Detects standard table output (`---+---`), strips separator lines and footer row counts (`(N rows)`), trims padding, and formats as tab-separated values [src/cmds/cloud/psql_cmd.rs:64-126]().
- **Expanded Format**: Detects expanded record headers (`-[ RECORD N ]-`), converting records into single-line `key=value` pairs [src/cmds/cloud/psql_cmd.rs:71-73](), [src/cmds/cloud/psql_cmd.rs:128-184]().
- **List Limiting**: Capped at `MAX_TABLE_ROWS` / `MAX_EXPANDED_RECORDS` (`CAP_LIST`) [src/cmds/cloud/psql_cmd.rs:14-15]().
- **Passthrough**: Non-table statements like `COPY` results and notices pass through unchanged [src/cmds/cloud/psql_cmd.rs:59-60]().

Sources: [src/cmds/cloud/psql_cmd.rs:1-184](), [src/cmds/cloud/README.md:1-11]()

---

## Pulumi and Terraform TOML Filters

RTK leverages declarative TOML filters defined in `src/filters/` (e.g., `pulumi-stack.toml`, `pulumi-preview.toml`, `pulumi-up.toml`, `pulumi-destroy.toml`, `pulumi-refresh.toml`) to compress infrastructure-as-code command output [src/filters/pulumi-stack.toml:1-16](), [src/filters/pulumi-preview.toml:1-27](), [src/filters/pulumi-refresh.toml:1-27](), [src/filters/pulumi-up.toml:1-27](), [src/filters/pulumi-destroy.toml:1-28]().

**Filtering Strategy (TOML-based):**
- **`match_command`**: Regular expression matching the command invocation [src/filters/pulumi-stack.toml:3-3]().
- **`strip_ansi`**: Strips ANSI color codes [src/filters/pulumi-stack.toml:4-4]().
- **`strip_lines_matching`**: Removes boilerplate, progress messages, duration banners, and empty lines [src/filters/pulumi-stack.toml:8-15]().
- **`match_output`** / **`on_empty`**: Provides clean fallback summary messages when operations produce no changes or empty results [src/filters/pulumi-stack.toml:6-16](), [src/filters/pulumi-preview.toml:27-27]().

Sources: [src/filters/pulumi-stack.toml:1-48](), [src/filters/pulumi-preview.toml:1-59](), [src/filters/pulumi-refresh.toml:1-57](), [src/filters/pulumi-up.toml:1-64](), [src/filters/pulumi-destroy.toml:1-60]()

---

# Page: Infrastructure and Shared Systems

# Infrastructure and Shared Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/js/bun_cmd.rs](src/cmds/js/bun_cmd.rs)
- [src/cmds/js/deno_cmd.rs](src/cmds/js/deno_cmd.rs)
- [src/cmds/rust/runner.rs](src/cmds/rust/runner.rs)
- [src/cmds/system/summary.rs](src/cmds/system/summary.rs)
- [src/core/args_utils.rs](src/core/args_utils.rs)
- [src/core/mod.rs](src/core/mod.rs)
- [src/core/runner.rs](src/core/runner.rs)
- [src/core/stream.rs](src/core/stream.rs)
- [tests/common/mod.rs](tests/common/mod.rs)
- [tests/help_passthrough_fuzz_test.rs](tests/help_passthrough_fuzz_test.rs)

</details>



This page documents the shared infrastructure components used across all RTK command modules. These systems provide common functionality for text processing, output filtering, error handling, and command execution, ensuring a consistent execution lifecycle for every command [src/core/runner.rs:1-8]().

For command-specific implementations, see [Command Reference](#4). For token tracking and metrics, see [Analytics and Economics](#6).

---

## Overview

RTK's command modules share common infrastructure to ensure consistency and code reuse. The primary shared systems span process management, token guardrails, output parsing, syntax-aware stripping, content-addressed storage, and declarative filtering [src/core/mod.rs:1-44]().

### Architecture Overview: Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Command_Modules"
        GitCmd["src/cmds/git/"]
        JsCmd["src/cmds/js/"]
        PythonCmd["src/cmds/python/"]
        SystemCmd["src/cmds/system/"]
    end

    subgraph "Shared_Infrastructure_Layer"
        Runner["src/core/runner.rs<br/>emit_guarded, run_filtered"]
        Stream["src/core/stream.rs<br/>StreamFilter, BlockHandler"]
        Shell["src/core/shell.rs<br/>command_from_args, spawn_failure"]
        Filter["src/core/filter.rs<br/>FilterLevel"]
        Retriever["src/core/retriever.rs<br/>RetrieverStore"]
        OutputParser["src/parser/<br/>ParserTier"]
        TomlFilter["src/core/toml_filter.rs<br/>TomlFilterEngine"]
    end

    subgraph "Core_Utilities"
        Utils["src/core/utils.rs<br/>truncate, strip_ansi"]
        ArgsUtils["src/core/args_utils.rs<br/>restore_double_dash"]
        Constants["src/core/constants.rs<br/>RTK_META_COMMANDS"]
        TestIsolation["src/core/test_isolation.rs<br/>isolate_rtk"]
    end

    JsCmd --> Runner
    SystemCmd --> Filter
    GitCmd --> Runner
    PythonCmd --> Runner

    Runner --> Stream
    Runner --> Shell
    Runner --> Utils
    Stream --> Filter
    Shell --> Utils
    Retriever --> Runner
    OutputParser --> Stream
    TomlFilter --> Filter
    Runner --> ArgsUtils
    Runner --> Constants
    Runner --> TestIsolation
```

Sources: [src/core/runner.rs:1-20](), [src/core/stream.rs:40-61](), [src/core/shell.rs:131-168](), [src/core/filter.rs:1-7](), [src/core/retriever.rs:1-7](), [src/parser/mod.rs:1-7](), [src/core/toml_filter.rs:1-10](), [src/core/utils.rs:29-57](), [src/core/args_utils.rs:9-12](), [src/core/constants.rs:1-38](), [src/core/test_isolation.rs:1-10]()

---

## Runner and Streaming Framework

The `src/core/runner.rs` module provides the core logic for executing external commands and processing their output. It orchestrates filtering, guarding against output bloat via `emit_guarded`, and recording telemetry [src/core/runner.rs:18-50](). The `src/core/stream.rs` module defines line and block processing primitives through `StreamFilter`, `BlockHandler`, and `LineHandler` traits [src/core/stream.rs:42-142](). The `src/core/shell.rs` module handles process launching, distinguishing between direct vector execution and shell invocation.

For details, see [Runner and Streaming Framework](#5.1).

**Key Components:**
*   `emit_guarded`: Weighs filtered text against raw output to prevent token bloat [src/core/runner.rs:18-28]().
*   `StreamFilter`: Trait implemented by `BlockStreamFilter` and `LineStreamFilter` for streaming transformations [src/core/stream.rs:42-48]().
*   `BlockHandler`: Trait for stateful block-oriented output parsing [src/core/stream.rs:50-61]().
*   `command_from_args`: Prepares process execution handles [src/core/shell.rs:131-168]().

Sources: [src/core/runner.rs:18-50](), [src/core/stream.rs:42-142](), [src/core/shell.rs:131-168]()

---

## OutputParser Framework

The `src/parser/` directory houses RTK's parsing system, designed to handle tool outputs across multiple fidelity tiers. This structure supports test runners and package managers like `vitest`, `pnpm`, and `playwright`.

For details, see [OutputParser Framework](#5.2).

**The 3-Tier Parsing Strategy:**
1.  **Full JSON/NDJSON**: Parses machine-readable structured streams for exact diagnostic extraction.
2.  **Degraded Regex**: Falls back to pattern matching when strict JSON validation fails or tool output is mixed.
3.  **Passthrough/Fallback**: Preserves raw output streams under truncation budgets when parsing fails entirely.

Sources: [src/parser/mod.rs:1-7](), [src/core/runner.rs:108-115]()

---

## Language-Aware Filtering

The `src/core/filter.rs` module provides syntax-aware filtering capabilities used by source inspection commands to reduce token consumption [src/core/filter.rs:1-10](). It defines the `FilterLevel` hierarchy to govern stripping intensity.

### Filter Levels and Resolution: Natural Language to Code Entity Space

```mermaid
graph TD
    FilterEnum["src/core/filter.rs::FilterLevel"]
    FilterEnum --> NoneLevel["FilterLevel::None<br/>(Retains original source bytes)"]
    FilterEnum --> MinimalLevel["FilterLevel::Minimal<br/>(Strips block and line comments)"]
    FilterEnum --> AggressiveLevel["FilterLevel::Aggressive<br/>(Strips comments and function bodies)"]
```

Sources: [src/core/filter.rs:1-25]()

For details, see [Language-Aware Filtering](#5.3).

---

## Shared Utilities and Constants

The `src/core/utils.rs` module provides general-purpose helpers for string truncation, ANSI escape code stripping, and process execution [src/core/utils.rs:29-170](). Argument parsing complexities—such as restoring double-dash separators consumed by `clap`—are managed in `src/core/args_utils.rs` [src/core/args_utils.rs:9-12](). Global configuration paths and meta-command lists reside in `src/core/constants.rs` [src/core/constants.rs:1-38]().

For details, see [Shared Utilities and Constants](#5.4).

**Key Utility Symbols:**
*   `truncate`: `src/core/utils.rs` string shortening helper [src/core/utils.rs:29-39]().
*   `strip_ansi`: `src/core/utils.rs` escape sequence removal [src/core/utils.rs:52-57]().
*   `restore_double_dash`: `src/core/args_utils.rs` argument re-injection utility [src/core/args_utils.rs:9-12]().

Sources: [src/core/utils.rs:29-170](), [src/core/args_utils.rs:9-12](), [src/core/constants.rs:1-38]()

---

## Recall, Tee and Retriever Store

The `src/core/retriever.rs` module manages the content-addressed recall store supporting SQLite, tee, and disabled operational modes [src/core/retriever.rs:1-15](). Spooled command outputs and hash generation utilities are implemented in `src/core/tee.rs` and `src/core/tee_file.rs` [src/core/tee.rs:1-10](), [src/core/tee_file.rs:1-10]().

For details, see [Recall, Tee and Retriever Store](#5.5).

Sources: [src/core/retriever.rs:1-15](), [src/core/tee.rs:1-10](), [src/core/tee_file.rs:1-10]()

---

## TOML Filter Engine

The `src/filters/` directory implements the declarative TOML filter system [src/filters/mod.rs:1-7](). It executes a hierarchical lookup chain (project-local → user-global → built-in), enforces trust boundaries, handles shadow warnings, and provides debugging hooks via environment variables.

For details, see [TOML Filter Engine](#5.6).

Sources: [src/filters/mod.rs:1-7]()

---

# Page: Runner and Streaming Framework

# Runner and Streaming Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/js/bun_cmd.rs](src/cmds/js/bun_cmd.rs)
- [src/cmds/js/deno_cmd.rs](src/cmds/js/deno_cmd.rs)
- [src/cmds/rust/runner.rs](src/cmds/rust/runner.rs)
- [src/cmds/system/summary.rs](src/cmds/system/summary.rs)
- [src/core/runner.rs](src/core/runner.rs)
- [src/core/shell.rs](src/core/shell.rs)
- [src/core/stream.rs](src/core/stream.rs)
- [tests/common/mod.rs](tests/common/mod.rs)
- [tests/help_passthrough_fuzz_test.rs](tests/help_passthrough_fuzz_test.rs)
- [tests/run_shell_test.rs](tests/run_shell_test.rs)

</details>



This wiki page details the core execution infrastructure responsible for launching external commands, streaming and filtering their output, and preserving exit code fidelity within RTK. It covers `src/core/runner.rs` for process orchestration and output guarding [src/core/runner.rs:1-174](), `src/core/stream.rs` for line and block-oriented stream transformations via `StreamFilter` and `BlockHandler` traits [src/core/stream.rs:10-170](), and `src/core/shell.rs` for direct versus shell-based command construction [src/core/shell.rs:1-168]().

## Command Execution Architecture and Runner Module (`src/core/runner.rs`)

The `src/core/runner.rs` module manages the lifecycle of executed processes. It bridges command invocations with RTK's tracking database, tee spoolers, and optimization guards.

### Core Execution Functions

*   `run_filtered`: Executes a command, captures its combined or stdout-only output, applies a transformation filter, and passes the result through `emit_guarded` [src/cmds/js/bun_cmd.rs:163-170]().
*   `run_streamed`: Spawns a command and pipes its output line-by-line through a `StreamFilter` implementation in real time [src/core/stream.rs:42-48]().
*   `run_passthrough`: Executes a command directly without modifying or capturing its output streams, returning the child's exit code [src/cmds/js/deno_cmd.rs:101-103]().
*   `emit_guarded`: Weighs the filtered output (with an optional recovery hint) against the raw output, ensuring that RTK never outputs a larger payload than raw execution unless specifically waived [src/core/runner.rs:18-28]().

### Output Guarding and Ties (`emit_guarded` & `never_worse`)

The runner enforces the "never worse" principle. `emit_guarded` computes byte lengths under line terminators. If the filtered string plus hint exceeds the raw command output length, the raw output is emitted verbatim, preventing token bloat on tools whose output cannot be efficiently compressed [src/core/runner.rs:18-50]().

```mermaid
graph TD
    subgraph "Code Entity Space: src/core/runner.rs"
        A[RunInput] --> B{RunMode Selector}
        B -->|Filtered| C[run_captured_filter]
        B -->|Streamed| D[run_streamed]
        B -->|Passthrough| E[run_passthrough]
        
        C --> F[Apply Filter Function]
        F --> G[emit_guarded]
        
        G --> H{guard_stdout}
        H -->|Filtered < Raw| I[Emit Filtered + Hint]
        H -->|Filtered >= Raw| J[Emit Raw Verbatim]
        
        I --> K[tracking::TimedExecution::track]
        J --> K
    end

    style A fill:#dfd,stroke:#333,stroke-width:2px
    style G fill:#dfd,stroke:#333,stroke-width:2px
    style H fill:#dfd,stroke:#333,stroke-width:2px
```
**Diagram:** Execution Flow and Guarding Mechanics in `runner.rs`
Sources: [src/core/runner.rs:14-84]()

## Streaming Framework (`src/core/stream.rs`)

For long-running or verbose builders and test runners, buffering full output streams into memory before filtering is inefficient. The streaming framework in `src/core/stream.rs` provides zero-allocation-friendly stream parsing.

### Lossy Decoding (`read_lines_lossy`)

Standard library stream iterators fail on invalid UTF-8 sequences. `read_lines_lossy` reads raw byte chunks separated by `b'\n'`, decodes console code pages, and falls back to lossy UTF-8 (`U+FFFD`) to prevent garbled lines from truncating subsequent output streams [src/core/stream.rs:26-40]().

### Traits: `StreamFilter`, `BlockHandler`, and `LineHandler`

*   `StreamFilter`: The base trait exposing `feed_line(&mut self, line: &str) -> Option<String>`, `flush(&mut self) -> String`, and `on_exit(&mut self, exit_code: i32, raw: &str) -> Option<String>` [src/core/stream.rs:42-48]().
*   `BlockHandler`: Implemented by multi-line parsers (e.g., TypeScript compiler, linters). Defines `should_skip`, `is_block_start`, `is_block_continuation`, and `format_summary` [src/core/stream.rs:50-61]().
*   `LineHandler`: Streamlined trait for line-oriented transformations with `observe_line` and `format_summary` hooks [src/core/stream.rs:134-142]().

```mermaid
graph TD
    subgraph "Code Entity Space: src/core/stream.rs"
        SF[StreamFilter Trait]
        BSF[BlockStreamFilter<H: BlockHandler>]
        LSF[LineStreamFilter<H: LineHandler>]
        
        BSF -->|implements| SF
        LSF -->|implements| SF
        
        BSF -->|delegates to| BH[BlockHandler Trait]
        LSF -->|delegates to| LH[LineHandler Trait]
        
        BH -->|methods| BH1[normalize_line]
        BH -->|methods| BH2[should_skip]
        BH -->|methods| BH3[is_block_start]
        BH -->|methods| BH4[is_block_continuation]
        BH -->|methods| BH5[format_summary]
    end

    style SF fill:#dfd,stroke:#333,stroke-width:2px
    style BSF fill:#dfd,stroke:#333,stroke-width:2px
    style LSF fill:#dfd,stroke:#333,stroke-width:2px
```
Stream Filter Hierarchy and Trait Relationships
Sources: [src/core/stream.rs:42-170]()

## Command Construction and Shell Module (`src/core/shell.rs`)

The `src/core/shell.rs` module ensures that commands preserve explicit argument boundaries without invoking unnecessary shell expansions, while correctly mapping system error codes [src/core/shell.rs:1-168]().

### Exit Code Fidelity & Unrunnables

RTK preserves standard POSIX termination semantics:
*   `EXIT_COMMAND_NOT_FOUND` (`127`): Returned when binaries cannot be resolved on `PATH` [src/core/shell.rs:9-14]().
*   `EXIT_COMMAND_NOT_EXECUTABLE` (`126`): Returned when a path exists but lacks execution permissions or is a directory [src/core/shell.rs:16-20]().

`spawn_failure` and `classify_unrunnable` inspect underlying OS errors (such as `ENOEXEC` or Win32 error `193` for bad binary formats) to match shell-equivalent reporting [src/core/shell.rs:68-128]().

## Signal Relay and Process Interruption

When running subprocesses via `runner.rs` and `shell.rs`, child processes inherit standard signal disposition. Terminal interrupts (`SIGINT`, `SIGTERM`) propagate naturally to child processes spawned via `std::process::Command`, ensuring that builds and test runs abort cleanly when agents or users cancel execution.

Sources:
*   [src/core/runner.rs:1-174]()
*   [src/core/stream.rs:1-170]()
*   [src/core/shell.rs:1-168]()
*   [src/cmds/js/bun_cmd.rs:153-170]()

---

# Page: OutputParser Framework

# OutputParser Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/js/playwright_cmd.rs](src/cmds/js/playwright_cmd.rs)
- [src/cmds/js/prisma_cmd.rs](src/cmds/js/prisma_cmd.rs)
- [src/cmds/js/vitest_cmd.rs](src/cmds/js/vitest_cmd.rs)
- [src/cmds/system/log_cmd.rs](src/cmds/system/log_cmd.rs)
- [src/parser/formatter.rs](src/parser/formatter.rs)
- [src/parser/mod.rs](src/parser/mod.rs)
- [src/parser/types.rs](src/parser/types.rs)

</details>



## Purpose and Scope
The OutputParser Framework is RTK's standardized infrastructure located in `src/parser/` for parsing, filtering, and formatting tool output with graceful degradation [src/parser/mod.rs:1-9](). Its primary scope is to provide a 3-tier fallback system that guarantees RTK never silently returns incorrect data while maximizing token compression across diverse testing and package management tools such as Vitest, Playwright, and PNPM [src/parser/mod.rs:1-9]().

Sources: [src/parser/mod.rs:1-9]()

---

## Architecture: 3-Tier Parsing System

The framework implements a fallback chain where each tier represents a degradation in parse fidelity, maintaining safety guarantees while extracting structured data [src/parser/mod.rs:3-9]().

### Parsing Tier Logic
The transition from natural language output to structured code entities is handled through three strict tiers:

```mermaid
graph TB
    Input["Raw Tool Output<br/>stdout + stderr"]
    
    T1["Tier 1: Full JSON Parse<br/>serde_json::from_str()"]
    T1Extract["Tier 1 Fallback:<br/>src/parser/mod.rs:extract_json_object()"]
    
    T2["Tier 2: Degraded Regex<br/>src/cmds/js/vitest_cmd.rs:extract_stats_regex()"]
    
    T3["Tier 3: Passthrough<br/>src/parser/mod.rs:truncate_passthrough()"]
    
    Output["ParseResult&lt;T&gt;<br/>Full | Degraded | Passthrough"]
    
    Input --> T1
    T1 -->|Success| Output
    T1 -->|Fail: JSON error| T1Extract
    T1Extract -->|Success: extracted JSON| Output
    T1Extract -->|Fail: no braces found| T2
    
    T2 -->|Success: regex match| Output
    T2 -->|Fail: no patterns match| T3
    
    T3 -->|Always succeeds| Output
```

**Tier Guarantees**:

| Tier | Fidelity | Token Reduction | Warnings Emitted | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| 1 (Full) | Complete structured data | 90-99% | None | JSON reporters working correctly [src/parser/mod.rs:19-20]() |
| 2 (Degraded) | Summary statistics only | 70-80% | `emit_degradation_warning()` | Partial data or regex fallback [src/parser/mod.rs:22-23]() |
| 3 (Passthrough) | Truncated raw output | ~50% | `emit_passthrough_warning()` | Unexpected output format [src/parser/mod.rs:25-26]() |

Sources: [src/parser/mod.rs:17-27](), [src/parser/mod.rs:103-107](), [src/parser/mod.rs:125-133](), [src/cmds/js/vitest_cmd.rs:54-93]()

---

## Core Trait: OutputParser

The `OutputParser` trait defined in `src/parser/mod.rs` establishes the contract for all tool parsers [src/parser/mod.rs:79-89]().

```mermaid
classDiagram
    class OutputParser {
        <<trait>>
        +parse(input: &str) ParseResult<Self::Output>
        +parse_with_tier(input: &str, max_tier: u8) ParseResult<Self::Output>
    }
    
    class ParseResult {
        <<enum>>
        Full(T)
        Degraded(T, Vec<String>)
        Passthrough(String)
        +tier() u8
        +is_ok() bool
        +unwrap() T
        +map(f: F) ParseResult<U>
    }
    
    class VitestParser {
        +parse(input: &str) ParseResult<TestResult>
    }
    
    class PlaywrightParser {
        +parse(input: &str) ParseResult<TestResult>
    }
    
    OutputParser <|.. VitestParser : implements
    OutputParser <|.. PlaywrightParser : implements
    OutputParser --> ParseResult : returns
```

**Key Characteristics**:
- **Stateless trait**: Parsers are stateless; methods are associated functions operating on input string slices [src/parser/mod.rs:79-89]().
- **Associated Output**: `type Output` defines the canonical structured type returned by `parse()` [src/parser/mod.rs:81-81]().
- **Safety Enforcement**: `parse_with_tier` allows bounding the maximum allowed degradation tier during testing [src/parser/mod.rs:93-100]().

Sources: [src/parser/mod.rs:17-101](), [src/cmds/js/vitest_cmd.rs:49-94](), [src/cmds/js/playwright_cmd.rs:86-124]()

---

## Data Structures for Parsed Output

Canonical data structures reside in `src/parser/types.rs` to provide uniform representations across different test frameworks and package managers [src/parser/types.rs:1-39]().

### TestResult
Used by test runners like `VitestParser` and `PlaywrightParser`:
- **Fields**: `total`, `passed`, `failed`, `skipped`, `duration_ms`, `failures` [src/parser/types.rs:7-14]().
- **Failures**: Vector of `TestFailure` containing `test_name`, `file_path`, `error_message`, and `stack_trace` [src/parser/types.rs:17-22]().

### DependencyState
Used by package management tools:
- **Fields**: `total_packages`, `outdated_count`, `dependencies` [src/parser/types.rs:26-30]().
- **Dependency Details**: Struct containing `name`, `current_version`, `latest_version`, `wanted_version`, and `dev_dependency` [src/parser/types.rs:33-39]().

Sources: [src/parser/types.rs:1-39]()

---

## TokenFormatter Trait

Parsed types implement `TokenFormatter` in `src/parser/formatter.rs` to render structured objects into token-optimized text streams [src/parser/formatter.rs:28-46]().

### Formatting Modes
`FormatMode` maps directly from CLI verbosity flags (`-v`, `-vv`) [src/parser/formatter.rs:18-26]().
- **Compact** (verbosity 0): Summary and limited failure details [src/parser/formatter.rs:21-21]().
- **Verbose** (verbosity 1): Detailed execution metrics and full stack traces [src/parser/formatter.rs:22-22]().
- **Ultra** (verbosity 2+): Minimal symbolic representations [src/parser/formatter.rs:23-23]().

Sources: [src/parser/formatter.rs:1-47](), [src/parser/formatter.rs:49-120]()

---

## Parser Infrastructure Utilities

Helper functions in `src/parser/mod.rs` manage robust extraction and safety constraints [src/parser/mod.rs:103-197]().

- `extract_json_object`: Handles extracting valid JSON objects from stdout streams containing non-JSON prefixes such as pnpm banners or dotenv messages by performing brace-balancing forward scanning [src/parser/mod.rs:135-196]().
- `truncate_passthrough`: Enforces `passthrough_max_chars` limits on Tier 3 fallback outputs to prevent context pollution [src/parser/mod.rs:104-107]().
- `emit_degradation_warning` / `emit_passthrough_warning`: Outputs diagnostic notifications to `stderr` when parsing falls back to Tier 2 or Tier 3 [src/parser/mod.rs:125-133]().

Sources: [src/parser/mod.rs:103-197]()

---

## Integration and Flow

The complete data lifecycle from native process execution to formatted output maps across execution and parsing spaces:

```mermaid
graph LR
    subgraph ToolExecutionSpace ["Tool Execution Space"]
        Tool["Native Tool Binary"]
        Raw["Raw Output (String)"]
    end

    subgraph ParserFrameworkSpace ["Parser Framework Space"]
        P["OutputParser::parse()"]
        PR["ParseResult<T>"]
        CT["Canonical Types<br/>TestResult / DependencyState"]
    end

    subgraph FormattingDisplaySpace ["Formatting & Display Space"]
        FM["FormatMode"]
        TF["TokenFormatter::format()"]
        Disp["Final Output"]
    end

    Tool --> Raw
    Raw --> P
    P --> PR
    PR -->|Full/Degraded| CT
    CT --> TF
    FM --> TF
    TF --> Disp
    PR -->|Passthrough| Disp
```

**Standard Integration Pattern**:
1.  **Invocation**: Command modules execute child processes with JSON reporting flags enabled [src/cmds/js/vitest_cmd.rs:201-209]().
2.  **Parsing**: Captured output strings are passed to `OutputParser::parse()` [src/parser/mod.rs:89-89]().
3.  **Formatting**: The resulting canonical data structure is formatted using `TokenFormatter::format()` based on `FormatMode` [src/parser/formatter.rs:40-46]().

Sources: [src/parser/mod.rs:89-89](), [src/parser/formatter.rs:40-46](), [src/cmds/js/vitest_cmd.rs:201-209]()

---

# Page: Language-Aware Filtering

# Language-Aware Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/cloud/curl_cmd.rs](src/cmds/cloud/curl_cmd.rs)
- [src/cmds/cloud/psql_cmd.rs](src/cmds/cloud/psql_cmd.rs)
- [src/cmds/system/read.rs](src/cmds/system/read.rs)
- [src/core/filter.rs](src/core/filter.rs)
- [tests/curl_stdin_test.rs](tests/curl_stdin_test.rs)
- [tests/read_window_bytes_test.rs](tests/read_window_bytes_test.rs)

</details>



## Overview

The `filter` module [src/core/filter.rs:1-2]() provides language-aware code filtering for RTK's file reading operations. It implements a three-tier filtering system (`FilterLevel::None`, `FilterLevel::Minimal`, `FilterLevel::Aggressive`) with language-specific tokenization rules for stripping comments, whitespace, and structural code elements. This reduces token consumption by 30-80% when inspecting source files.

**Primary consumers**: `rtk read` [src/cmds/system/read.rs:1-2](), `rtk grep` [src/cmds/system/grep_cmd.rs:1-7]()

**Related systems**: For command output filtering strategies (JSON parsing, test failures, etc.), see page 5.1. For the broader token optimization framework, see page 3.2. For declarative TOML-based output filtering, see page 5.6.

Sources: [src/core/filter.rs:1-12](), [src/cmds/system/read.rs:1-26]()

---

## FilterLevel Enum

The `FilterLevel` enum [src/core/filter.rs:8-12]() defines three filtering intensities:

| FilterLevel Variant | Token Reduction | Removes | Preserves | CLI Flag |
|---------------------|-----------------|---------|-----------|----------|
| `None` | 0% | Nothing | Everything | `--level none` |
| `Minimal` | 30-50% | Comments, blank lines, trailing whitespace | All code structure | `--level minimal` (default) |
| `Aggressive` | 60-80% | Comments, blank lines, whitespace, function bodies | Type signatures, interfaces, exports | `--level aggressive` |

**Command integration** via `rtk read`:

```bash
# Default: minimal filtering
rtk read src/core/filter.rs

# No filtering (passthrough)
rtk read src/core/filter.rs --level none

# Maximum filtering (signatures only)
rtk read src/core/filter.rs --level aggressive
```

**Enum definition location**: [src/core/filter.rs:8-12]() (`FilterLevel` enum with `None`, `Minimal`, `Aggressive` variants)

Sources: [src/core/filter.rs:7-35](), [src/cmds/system/read.rs:14]()

---

## Language Detection System

### Detection Flow

**Extension-Based Language Detection Flow**

```mermaid
graph TD
    A["User executes rtk read file"] --> B{"File path provided?"};
    B -- "Yes" --> C["Extract file extension: Path::extension()"];
    B -- "No (stdin)" --> D["Default to Language::Unknown"];
    C --> E["Map extension to Language enum: Language::from_extension()"];
    E --> F["Get FilterStrategy based on FilterLevel and Language: filter::get_filter()"];
    D --> F;
    F --> G["Apply filter: filter.filter(content, lang)"];
    G --> H["Output filtered content"];
```

**Function**: `Language::from_extension(ext: &str) -> Self` [src/core/filter.rs:60-78]()

Sources: [src/core/filter.rs:58-77](), [src/cmds/system/read.rs:75-79]()

### Language Enum and Extension Mapping

The `Language` enum [src/core/filter.rs:43-57]() defines supported languages and their associated comment patterns [src/core/filter.rs:80-138]().

| Language Variant | Extensions | Line Comment | Block Comment |
|------------------|------------|--------------|---------------|
| `Language::Rust` | `.rs` | `//` | `/* */` |
| `Language::Python` | `.py`, `.pyw` | `#` | `"""` |
| `Language::JavaScript` | `.js`, `.mjs`, `.cjs` | `//` | `/* */` |
| `Language::TypeScript` | `.ts`, `.tsx` | `//` | `/* */` |
| `Language::Go` | `.go` | `//` | `/* */` |
| `Language::C` | `.c`, `.h` | `//` | `/* */` |
| `Language::Cpp` | `.cpp`, `.cc`, `.hpp` | `//` | `/* */` |
| `Language::Java` | `.java` | `//` | `/* */` |
| `Language::Ruby` | `.rb` | `#` | `=begin =end` |
| `Language::Shell` | `.sh`, `.bash`, `.zsh` | `#` | N/A |
| `Language::Data` | `.json`, `.yaml`, `.toml`, `.xml`, `.md`, `.lock`, etc. | N/A | N/A |
| `Language::Unknown` | all others | `//` (fallback) | `/* */` (fallback) |

**Fallback behavior**: `Language::Data` returns a `CommentPatterns` struct with all `None` values [src/core/filter.rs:122-128](), effectively disabling comment stripping for structured data formats like JSON, YAML, and TOML [src/core/filter.rs:72-75](). `Language::Unknown` also provides a default set of comment patterns [src/core/filter.rs:129-135]().

**Detection implementation**: File extension extracted via `Path::extension()`, mapped in `Language::from_extension()` [src/core/filter.rs:60-78]().

Sources: [src/core/filter.rs:43-138]()

---

## Filtering Implementation

### Regex-Based Tokenization

The filtering logic uses compiled regex patterns via `LazyLock` [src/core/filter.rs:5]() for identifying multiple blank lines. Language-specific patterns are managed via the `CommentPatterns` struct [src/core/filter.rs:140-147]().

**Language-Specific Tokenization Mapping**

```mermaid
graph TD
    subgraph "Language::comment_patterns()"
        RustP["Rust: //, /*, */, ///, /**"]
        PyP["Python: #, triple-quotes"]
        JSP["JS/TS/Go/C/Java: //, /*, */, /**"]
        RubyP["Ruby: #, =begin, =end"]
        ShellP["Shell: #"]
        DataP["Data: None"]
        UnknownP["Unknown: //, /*, */"]
    end
    
    subgraph "MinimalFilter::filter()"
        LineIter["for line in content.lines()"]
        StateCheck["in_block_comment? / in_docstring?"]
        NormBlank["MULTIPLE_BLANK_LINES.replace"]
    end
    
    RustP --> LineIter
    PyP --> LineIter
    JSP --> LineIter
    RubyP --> LineIter
    ShellP --> LineIter
    DataP --> LineIter
    UnknownP --> LineIter
    LineIter --> StateCheck
    StateCheck --> NormBlank
```

**Pattern compilation**: `MULTIPLE_BLANK_LINES` is compiled once using `LazyLock` [src/core/filter.rs:5]().

Sources: [src/core/filter.rs:1-161](), [src/core/filter.rs:163-230]()

### Minimal vs Aggressive Strategies

The `FilterStrategy` trait [src/core/filter.rs:37-39]() defines the interface for different levels.

**MinimalFilter**: 
- Strips single-line comments unless they match `doc_line` patterns (e.g., `///` in Rust) [src/core/filter.rs:80-88]().
- Strips block comments while preserving the code outside them.
- Normalizes multiple blank lines into single newlines.
- Preserves Python docstrings by checking for triple quotes in minimal mode.

**AggressiveFilter**: 
- Inherits `MinimalFilter` logic for comment stripping.
- Stubs out function bodies and complex blocks while preserving signatures.
- Stubs are applied via `AggressiveFilter::filter` which replaces code blocks with truncated placeholders.

Sources: [src/core/filter.rs:37-230]()

---

## Command Integration

### rtk read Command

The `rtk read` command [src/cmds/system/read.rs:1-2]() is the primary entry point for language-aware filtering. It supports both file paths and stdin [src/cmds/system/read.rs:12-199]().

**Integration Flow**

```mermaid
sequenceDiagram
    participant User
    participant ReadRS as "src/cmds/system/read.rs::run()"
    participant FilterRS as "src/core/filter.rs"
    participant TrackingRS as "src/core/tracking.rs::TimedExecution"
    participant Stdout as "stdout"
    
    User->>ReadRS: "rtk read file.rs --level aggressive"
    ReadRS->>TrackingRS: "TimedExecution::start()"
    ReadRS->>ReadRS: "fs::read(file)"
    
    ReadRS->>FilterRS: "Language::from_extension()"
    FilterRS-->>ReadRS: "Language::Rust"
    
    ReadRS->>FilterRS: "filter::get_filter(FilterLevel::Aggressive)"
    ReadRS->>FilterRS: "filter.filter(content, &lang)"
    FilterRS-->>ReadRS: "filtered_content"
    
    Note over ReadRS: "Safety check: if filtered is empty but raw was not, use raw."
    
    ReadRS->>ReadRS: "apply_line_window()"
    
    ReadRS->>Stdout: "print!("{}", shown)"
    ReadRS->>TrackingRS: "timer.track(...)"
```

**Safety Mechanism**: If a filter produces empty output for a non-empty file, the system falls back to the raw content to prevent data loss [src/cmds/system/read.rs:101-109]() and prints a warning.

**Line Windowing**: The command supports `--max-lines`, `--head-lines`, and `--tail-lines` for additional output reduction [src/cmds/system/read.rs:12-20](). This is handled by `apply_line_window` [src/cmds/system/read.rs:125](). For `FilterLevel::None` and no line numbers, `byte_line_window` [src/cmds/system/read.rs:69]() is used for efficient byte-level windowing without UTF-8 decoding overhead, especially for large files or stdin [src/cmds/system/read.rs:64-82](). This preserves non-UTF-8 bytes within the window [tests/read_window_bytes_test.rs:28-47](), [tests/read_window_bytes_test.rs:50-88]().

Sources: [src/cmds/system/read.rs:12-139](), [src/core/filter.rs:37-40](), [tests/read_window_bytes_test.rs:28-88]()

### rtk grep Command

The `rtk grep` command processes output from searching tools like `rg` (ripgrep) or `grep`. It uses specialized logic to parse clusters of flags and group results by file.

Sources: [src/cmds/system/grep_cmd.rs:1-200]()

---

## Byte-Window Reading in `read.rs`

The `read.rs` module includes optimized functions for reading specific byte windows from files or stdin, particularly when `FilterLevel::None` is active and line numbers are not requested. This is crucial for performance and correctness when dealing with potentially large files or binary content.

**Key Functions:**
- `read_head_lines(file: &Path, head: usize) -> Result<Vec<u8>>` [src/cmds/system/read.rs:46](): Reads only the first `head` lines from a file, returning raw bytes. This avoids reading the entire file into memory if only the beginning is needed.
- `byte_line_window(bytes: &[u8], head_lines: Option<usize>, tail_lines: Option<usize>) -> Option<&[u8]>` [src/cmds/system/read.rs:69](): Extracts a byte slice corresponding to the specified head or tail lines from an already-read byte buffer. This function is designed to work with raw bytes, preserving non-UTF-8 content.

**Behavior with Non-UTF-8 Content:**
These byte-window functions are designed to preserve non-UTF-8 bytes within the selected window [tests/read_window_bytes_test.rs:28-47](), [tests/read_window_bytes_test.rs:50-88](). This is important for commands like `head` or `tail` (which `rtk read` can rewrite) that might operate on binary files. Invalid bytes outside the selected window are ignored [tests/read_window_bytes_test.rs:89-98]().

**Example:**
```rust
// From src/cmds/system/read.rs
if level == FilterLevel::None
    && !line_numbers
    && let Some(window) = byte_line_window(&bytes, head_lines, tail_lines)
{
    io::stdout()
        .lock()
        .write_all(window)
        .context("Failed to write line window")?;
    // ... tracking ...
    return Ok(());
}
```
[src/cmds/system/read.rs:67-82]()

This block demonstrates how `byte_line_window` is used to directly write a byte slice to stdout, bypassing UTF-8 decoding if filtering is not required.

Sources: [src/cmds/system/read.rs:46](), [src/cmds/system/read.rs:67-82](), [src/cmds/system/read.rs:141-176](), [tests/read_window_bytes_test.rs:28-100]()

---

## Token Tracking Integration

The filtering module integrates with `tracking::TimedExecution` to record savings metrics [src/cmds/system/read.rs:21]().

**Tracking Workflow**

```mermaid
graph LR
    RawContent["raw_content (bytes)"] --> ReductionCalc["(orig - filt) / orig * 100"]
    FilteredContent["rtk_output (bytes)"] --> ReductionCalc
    ReductionCalc --> TrackFunc["TimedExecution::track()"]
    TrackFunc --> HistoryDB["history.db"]
```

**Reporting**: When `verbose > 0`, RTK prints the line reduction percentage to stderr (e.g., "Lines: 100 -> 20 (80.0% reduction)") [src/cmds/system/read.rs:111-123]().

Sources: [src/cmds/system/read.rs:21](), [src/cmds/system/read.rs:111-123](), [src/core/tracking.rs:1-20]()

---

## Utility Functions

Supporting functions for text manipulation and command execution:

- `resolved_command`: Resolves binary paths to ensure the correct tool is executed [src/cmds/cloud/curl_cmd.rs:17](), [src/cmds/cloud/psql_cmd.rs:9]().
- `display_args`: Formats CLI arguments cleanly for tracking [src/cmds/cloud/curl_cmd.rs:14](), [src/cmds/cloud/psql_cmd.rs:7]().

Sources: [src/cmds/cloud/curl_cmd.rs:14-17](), [src/cmds/cloud/psql_cmd.rs:7-9]()

---

# Page: Shared Utilities and Constants

# Shared Shared Utilities and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TELEMETRY.md](docs/TELEMETRY.md)
- [src/core/args_utils.rs](src/core/args_utils.rs)
- [src/core/constants.rs](src/core/constants.rs)
- [src/core/mod.rs](src/core/mod.rs)
- [src/core/telemetry.rs](src/core/telemetry.rs)
- [src/core/telemetry_cmd.rs](src/core/telemetry_cmd.rs)
- [src/core/test_isolation/scratch.rs](src/core/test_isolation/scratch.rs)
- [src/core/tracking.rs](src/core/tracking.rs)
- [src/core/user_dirs.rs](src/core/user_dirs.rs)
- [src/core/utils.rs](src/core/utils.rs)
- [src/hooks/integrity.rs](src/hooks/integrity.rs)
- [src/hooks/trust.rs](src/hooks/trust.rs)
- [tests/hook_warning_scope_test.rs](tests/hook_warning_scope_test.rs)
- [tests/init_agent_cursor_test.rs](tests/init_agent_cursor_test.rs)

</details>



## Purpose and Scope

The `src/core/utils.rs` module provides common utility functions used across RTK command modules, analytics systems, and display logic [src/core/utils.rs:1-7](). It serves as a domain-agnostic layer for text processing, currency formatting, and process management [src/core/utils.rs:1-7]().

Key capabilities include:
1. **Text Processing**: ANSI stripping, Unicode-safe truncation, and date calculations [src/core/utils.rs:32-58](), [src/core/utils.rs:176-178]().
2. **Financial & Token Metrics**: Formatting for USD, Cost-Per-Token (CPT), and token counts with SI suffixes [src/core/utils.rs:90-148]().
3. **Process Integration**: Exit code extraction, tool resolution, and specialized language runners [src/core/shell.rs:1-168]().
4. **Global Caps**: Standardized truncation limits for different data classes (Errors, Warnings, Lists, Inventories) [src/core/truncate.rs:1-11]().
5. **Argument Handling**: Specialized logic for restoring `--` tokens consumed by argument parsers [src/core/args_utils.rs:1-12]().

This module is a "leaf" in the dependency graph, meaning it is consumed by nearly every other component in the system but does not import from high-level command logic [src/core/mod.rs:1-44]().

Sources: [src/core/utils.rs:1-7](), [src/core/utils.rs:32-58](), [src/core/utils.rs:90-148](), [src/core/utils.rs:176-178](), [src/core/shell.rs:1-168](), [src/core/truncate.rs:1-11](), [src/core/args_utils.rs:1-12](), [src/core/mod.rs:1-44]()

---

## Overview of Utils Module

The utilities are organized into functional groups that bridge the gap between raw tool output and the clean, token-optimized representation RTK presents to LLMs.

### Natural Language to Code Entity Space: Utilities

```mermaid
graph TB
    subgraph "Analytics & Economics"
        gain["rtk gain"]
        economics["cc_economics.rs"]
    end
    
    subgraph "Command Modules"
        gh["gh_cmd.rs"]
        aws["aws_cmd.rs"]
        ls["ls.rs"]
        npm["npm_cmd.rs"]
        rubocop["rubocop_cmd.rs"]
        summary_cmd["summary.rs"]
    end
    
    subgraph "src/core/utils.rs Functions"
        fmt_tokens["format_tokens()"]
        fmt_usd["format_usd()"]
        fmt_cpt["format_cpt()"]
        truncate_str["truncate()"]
        strip_ansi_str["strip_ansi()"]
        join_overflow["join_with_overflow()"]
        days_ago_cutoff["days_ago_cutoff()"]
        strip_bom["strip_leading_bom()"]
        from_json["from_json_str()"]
    end

    subgraph "src/core/shell.rs Functions"
        spawn_fail["spawn_failure()"]
        direct_cmd["direct_command()"]
        shell_cmd["shell_command()"]
        display_cmd["display_command()"]
        program_name["program_name()"]
    end

    subgraph "src/core/args_utils.rs Functions"
        restore_dash["restore_double_dash()"]
    end

    subgraph "src/core/truncate.rs Constants"
        cap_errors["CAP_ERRORS"]
        cap_warnings["CAP_WARNINGS"]
        cap_list["CAP_LIST"]
        cap_inventory["CAP_INVENTORY"]
    end
    
    economics --> fmt_tokens
    economics --> fmt_usd
    economics --> fmt_cpt
    
    gain --> fmt_tokens
    gain --> fmt_usd
    
    gh --> truncate_str
    
    summary_cmd --> truncate_str
    summary_cmd --> cap_warnings
    
    ls --> direct_cmd
    npm --> direct_cmd
    
    aws --> direct_cmd
    aws --> fmt_tokens

    run_shell_test["tests/run_shell_test.rs"] --> direct_cmd
    run_shell_test --> shell_cmd
    run_shell_test --> spawn_fail

    rust_runner["src/cmds/rust/runner.rs"] --> spawn_fail
    rust_runner --> direct_cmd
    rust_runner --> display_cmd
    rust_runner --> program_name

    telemetry["src/core/telemetry.rs"] --> days_ago_cutoff
    telemetry_cmd["src/core/telemetry_cmd.rs"] --> telemetry
```

Sources: [src/core/utils.rs:1-1861](), [src/core/mod.rs:1-44](), [src/core/shell.rs:1-168](), [src/core/args_utils.rs:1-42](), [src/core/truncate.rs:1-21](), [src/cmds/rust/runner.rs:1-52](), [src/core/telemetry.rs:1-791](), [src/core/telemetry_cmd.rs:1-429]()

---

## Text Processing Functions

### `days_ago_cutoff`
Computes a `DateTime<Utc>` representing a specified number of days ago, clamping the input to prevent overflow and falling back to `MIN_UTC` for extremely large values. This is used for historical data queries in tracking and auditing [src/core/utils.rs:32-37]().

**Signature:** [src/core/utils.rs:32-37]()
```rust
pub fn days_ago_cutoff(days: u64) -> DateTime<Utc>
```

### `truncate`
Truncates a string to `max_len` characters, appending `...` if needed (re-exported from `rtk_text`) [src/core/utils.rs:39]().

* **Unicode Safety**: Uses character boundary checks to avoid splitting multi-byte characters like emojis [src/core/utils.rs:39]().

### `strip_ansi`
Removes ANSI escape codes (colors, styles) from a string (re-exported from `rtk_text`) [src/core/utils.rs:39]().

### `strip_leading_bom`
Strips one or more leading UTF-8 Byte Order Marks (BOMs) from a string. This is crucial for parsing JSON that might have been edited by Windows tools [src/core/utils.rs:48-59]().

**Signature:** [src/core/utils.rs:48-59]()
```rust
pub fn strip_leading_bom(input: &str) -> &str
```

### `from_json_str`
A BOM-tolerant wrapper around `serde_json::from_str`, ensuring robust JSON parsing from various sources [src/core/utils.rs:63-65]().

**Signature:** [src/core/utils.rs:63-65]()
```rust
pub fn from_json_str<'a, T: serde::Deserialize<'a>>(s: &'a str) -> serde_json::Result<T>
```

### `join_with_overflow`
Joins a slice of strings into a newline-separated string, appending an overflow hint if the total number of items exceeds a specified maximum [src/core/utils.rs:159-165]().

**Signature:** [src/core/utils.rs:159-165]()
```rust
pub fn join_with_overflow(items: &[String], total: usize, max: usize, label: &str) -> String
```

### `truncate_iso_date`
Truncates an ISO 8601 datetime string to just its date portion (first 10 characters) [src/core/utils.rs:176-178]().

**Signature:** [src/core/utils.rs:176-178]()
```rust
pub fn truncate_iso_date(date: &str) -> &str
```

Sources: [src/core/utils.rs:32-37](), [src/core/utils.rs:39](), [src/core/utils.rs:48-59](), [src/core/utils.rs:63-65](), [src/core/utils.rs:159-165](), [src/core/utils.rs:176-178]()

---

## Global Truncation Caps

RTK uses standardized caps defined in `src/core/truncate.rs` to maintain consistency across integrations. These constants determine when to stop printing items and start showing "more" hints.

| Constant | Value | Usage |
| :--- | :--- | :--- |
| `CAP_ERRORS` | 20 | High-priority actionable items [src/core/truncate.rs:1-11](). |
| `CAP_WARNINGS` | 10 | Lower signal density than errors [src/core/truncate.rs:1-11](). |
| `CAP_LIST` | 20 | Flat lists (PRs, services, packages) [src/core/truncate.rs:1-11](). |
| `CAP_INVENTORY` | 50 | Exhaustive lookups (e.g., `pip list`) [src/core/truncate.rs:1-11](). |

Sources: [src/core/truncate.rs:1-21]()

---

## Display & Economics Formatting

These functions provide human-readable representations of token savings and costs for analytics commands.

| Function | Input | Output Example | Logic |
| :--- | :--- | :--- | :--- |
| `format_tokens` | `usize` | `"1.2M"`, `"59.2K"` | Divides by 10^6 or 10^3 with 1 decimal [src/core/utils.rs:90-98]() |
| `format_usd` | `f64` | `"$12.35"`, `"$0.0096"` | Adaptive precision: 2 decimals for >$0.01, 4 otherwise [src/core/utils.rs:116-125]() |
| `format_cpt` | `f64` | `"$3.86/MTok"` | Scales per-token cost to per-million tokens [src/core/utils.rs:142-148]() |

Sources: [src/core/utils.rs:90-98](), [src/core/utils.rs:116-125](), [src/core/utils.rs:142-148]()

---

## Process & Tool Integration

The `src/core/shell.rs` module handles the complexities of executing external commands, ensuring correct argument passing and exit code preservation.

### Argument Restoration (`restore_double_dash`)
The `restore_double_dash` utility in `src/core/args_utils.rs` handles cases where the `clap` parser consumes the `--` escape token. This is vital for commands where the `--` must be passed to the underlying tool to distinguish flags from paths [src/core/args_utils.rs:1-12]().

**Logic**:
* Calculates `missing_dashes` by comparing `raw_args` from the environment with `parsed_args` from the CLI parser [src/core/args_utils.rs:26-33]().
* Determines the `user_region_start` to slice the original arguments, effectively restoring all stripped `--` tokens at their original positions [src/core/args_utils.rs:34-41]().

Sources: [src/core/shell.rs:1-168](), [src/core/args_utils.rs:1-12](), [src/core/args_utils.rs:26-33](), [src/core/args_utils.rs:34-41]()

---

## Test Isolation Helpers

The `src/core/test_isolation.rs` module provides utilities for creating isolated test environments. This is crucial for integration tests to prevent side effects and ensure reproducibility [src/core/mod.rs:38]().

* **`with_temp_home`**: Sets up a temporary home directory for the duration of a test, isolating configuration files, history databases, and other user-specific data that RTK might create or modify.
* **`with_temp_cwd`**: Creates a temporary current working directory for a test, isolating file system operations.
* **`with_temp_env`**: Allows setting temporary environment variables for a test, ensuring that environment-dependent logic is tested in a controlled manner.

Sources: [src/core/mod.rs:38]()

---

## Constants

The `src/core/constants.rs` file defines various global constants used throughout the RTK codebase [src/core/constants.rs:1-47](). These include paths for data directories, database filenames, configuration filenames, and a list of RTK-only meta-commands [src/core/constants.rs:1-47]().

| Constant | Value | Description |
| :--- | :--- | :--- |
| `RTK_DATA_DIR` | `"rtk"` | Base directory name for RTK's data files [src/core/constants.rs:1](). |
| `HISTORY_DB` | `"history.db"` | Filename for the command tracking SQLite database [src/core/constants.rs:2](). |
| `RECALL_DB` | `"recall.db"` | Filename for the recall store SQLite database [src/core/constants.rs:3](). |
| `CONFIG_TOML` | `"config.toml"` | Filename for the main RTK configuration file [src/core/constants.rs:4](). |
| `FILTERS_TOML` | `"filters.toml"` | Filename for custom TOML filter definitions [src/core/constants.rs:5](). |
| `PIPELINE_TOML` | `"pipeline.toml"` | Filename for declarative pipeline configuration [src/core/constants.rs:6](). |
| `TRUSTED_FILTERS_JSON` | `"trusted_filters.json"` | Filename for trusted filter configurations [src/core/constants.rs:7](). |
| `DEFAULT_HISTORY_DAYS` | `90` | Default retention period in days for command history [src/core/constants.rs:8](). |
| `RTK_META_COMMANDS` | `&[&str]` | A list of RTK's internal subcommands that should never fall back to raw execution (`gain`, `discover`, `init`, `telemetry`, etc.) [src/core/constants.rs:12-47]().

Sources: [src/core/constants.rs:1-47]()

---

# Page: Recall, Tee and Retriever Store

# Recall, Tee and Retriever Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/retriever.rs](src/core/retriever.rs)
- [src/core/tee.rs](src/core/tee.rs)
- [src/core/tee_file.rs](src/core/tee_file.rs)
- [tests/fixtures/bun_test_coverage_all_partial_raw.txt](tests/fixtures/bun_test_coverage_all_partial_raw.txt)
- [tests/fixtures/bun_test_coverage_at_cap_raw.txt](tests/fixtures/bun_test_coverage_at_cap_raw.txt)

</details>



## Purpose and Scope

This page explains the **content-addressed recall store** feature in RTK that underpins the command `rtk recall` and provides output recovery capabilities. It covers the three recall storage modes:

- **sqlite** (default): a content-hash-addressed SQLite DB for storing large command outputs,
- **tee** (legacy): plain text log files with rotation,
- **disabled** (off): no persistence.

Key source files discussed are `src/core/retriever.rs`, `src/core/tee.rs`, and `src/core/tee_file.rs`. We explain the implementation, configurations, usage, and important functions/classes involved in managing recovered command outputs and recalling them on-demand.

Sources: [src/core/retriever.rs:1-220](), [src/core/tee.rs:1-110](), [src/core/tee_file.rs:1-112]()

---

## Overview of Recall Store Modes

RTK automatically stores large or failed command outputs into a **recall store** for later inspection via a command hash. This enables LLM assistants or users to fetch complete unfiltered command results, even when RTK filters or truncates output.

Three modes are supported, configured under the `[retriever]` section in `config.toml`:

| Mode     | Description                                    | Storage Backend              |
|----------|------------------------------------------------|-----------------------------|
| sqlite (default) | Stores outputs as gzipped blobs keyed by content hash in SQLite DB | `src/core/retriever.rs` (SQLite DB) |
| tee (legacy) | Stores raw outputs as rotated text files in tee directory | `src/core/tee_file.rs` (file rotation)  |
| disabled | No output recall storage | None |

Users can switch modes using `rtk config recall <mode>` or by manually editing config `[retriever] mode`.

Sources: [src/core/retriever.rs:25-32](), [src/core/tee.rs:1-60]()

---

## Conceptual Architecture

### Recall Data Flow and System Interaction (Code Entity Mapping)

Title: "Recall Data Flow and System Interaction"
```mermaid
graph TD
    UserCmd["UserCommand [CLI]"] --> CmdMod["CommandModules [src/cmds/*]"]
    CmdMod --> FilterSys["OutputFilter [src/core/runner.rs]"]
    FilterSys --> TeeDispatcher["TeeDispatcher [src/core/tee.rs]"]
    
    TeeDispatcher --> CheckMode{{"RecoveryMode [src/core/retriever.rs]"}}
    
    CheckMode -->|Sqlite| SqliteStore["RetrieverStore [src/core/retriever.rs]"]
    CheckMode -->|Tee| TeeStore["TeeFileStore [src/core/tee_file.rs]"]
    CheckMode -->|Disabled| NoOp["BypassStorage"]
    
    SqliteStore --> ComputeHash["content_hash() [src/core/retriever.rs]"]
    ComputeHash --> SqliteDB[(SQLiteRecallDB [recall.db])]
    
    TeeStore --> SanitizeSlug["sanitize_slug() [src/core/tee_file.rs]"]
    SanitizeSlug --> TeeLogs[(RotatedLogFiles [.log])]
    
    RecallCLI["rtk recall <hash> [CLI]"] --> SqliteStore
    SqliteStore --> RecallCLI
```

- After a command executes, raw output flows through output filters.
- If the command fails or output is truncated, the **Tee system** (`src/core/tee.rs`) triggers recall storage.
- Recall storage writes data content-addressed by a hash into either:
  - a SQLite DB (`sqlite` mode via `src/core/retriever.rs`), or
  - rotated raw log files on disk (`tee` mode via `src/core/tee_file.rs`).
- The `rtk recall` command queries the recall store by hash to display full stored output.

Sources: [src/core/retriever.rs:87-95](), [src/core/tee.rs:17-58](), [src/core/tee_file.rs:146-189]()

---

## RetrieverConfig: Configuration and Defaults

The recall store is configured via the `RetrieverConfig` struct, which models all retrieval modes and limits. This struct is deserialized from the `[retriever]` section of `config.toml` [src/core/retriever.rs:34-50]():

```rust
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(default)]
pub struct RetrieverConfig {
    pub mode: RecoveryMode,           // sqlite | tee | disabled
    pub max_entry_bytes: usize,       // per-entry size cap (default 10 MiB)
    pub max_entries: usize,           // max entries to retain in sqlite (200 default)
    pub retention_days: u32,          // age-based eviction in days (30 default)
    pub compression: bool,            // gzip compress sqlite blobs (default true)
    pub database_path: Option<PathBuf>, // optional override path for sqlite DB
    pub tee_max_files: usize,         // tee mode: max rotated files (20 default)
    pub tee_max_file_size: usize,    // tee mode: max size per file (1 MB default)
    pub tee_directory: Option<PathBuf>, // override tee directory for tee mode
    pub tee_on_success: bool,        // tee mode: archive successful runs too
}
```

Default values set [src/core/retriever.rs:52-67]():
- SQLite mode with gzip compression,
- 10 MiB max entry size (`DEFAULT_MAX_ENTRY_BYTES`),
- 200 max entries capped by FIFO (`DEFAULT_MAX_ENTRIES`),
- 30 days retention (`DEFAULT_RETENTION_DAYS`),
- Tee mode 20 files rotated, 1MB max file size,
- Tee mode archives only failed runs by default (`tee_on_success = false`).

Sources: [src/core/retriever.rs:17-67]()

---

## Retrieval Modes Enum

The recall mode is expressed by the `RecoveryMode` enum [src/core/retriever.rs:25-32]():

```rust
#[derive(Debug, Clone, Copy, PartialEq, Default, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum RecoveryMode {
    #[default]
    Sqlite,
    Tee,
    Disabled,
}
```

- `Sqlite`: default, stores outputs in SQLite DB compressed.
- `Tee`: legacy log-files with rotation on disk.
- `Disabled`: disables any recall storage.

Sources: [src/core/retriever.rs:25-32]()

---

## Content Hashing and Identification

All stored output entries are **content-addressed** using a SHA-256 hash truncated to 16 hex characters (`HASH_HEX_LEN`). The hash is computed from the command string concatenated with a null byte and the raw output bytes [src/core/retriever.rs:87-95]():

```rust
fn content_hash(command: &str, content: &[u8]) -> String {
    use sha2::{Digest, Sha256};
    let mut hasher = Sha256::new();
    hasher.update(command.as_bytes());
    hasher.update([0u8]);  // separator null byte
    hasher.update(content);
    let hex = format!("{:x}", hasher.finalize());
    hex[..HASH_HEX_LEN].to_string()  // truncated to 16 hex chars
}
```

This ensures a unique, deterministic key for every distinct command-output pair, used to store and later recall output efficiently.

Sources: [src/core/retriever.rs:21-21], [src/core/retriever.rs:87-95]()

---

## Retriever Store Implementation (sqlite mode)

The core SQLite-backed retrieval store supports:
- Storage of raw command execution text as compressed BLOBs using gzip (`gzip()` / `gunzip()` in `src/core/retriever.rs:159-171`()).
- Eviction policies based on maximum number of entries and retention days.
- Efficient querying by hash key.

### Opening and Initializing SQLite DB

The database path is resolved by `db_path()` from:
- Environment variable `RTK_RECALL_DB` override,
- Config file path override `database_path`,
- or default user data directory + `RECALL_DB` (`recall.db`) [src/core/retriever.rs:173-186]().

The DB connection is opened with WAL mode enabled (`PRAGMA journal_mode=WAL; PRAGMA busy_timeout=5000;`) to accommodate concurrent access [src/core/retriever.rs:188-200](). Schema initialization creates at minimum a `recall` table keyed by hash with blob content stored.

Sources: [src/core/retriever.rs:159-220]()

---

## Tee Mode Implementation (Legacy)

The legacy tee mode stores outputs:
- As plain text files in a configured `tee_directory` resolved via `get_tee_dir()` [src/core/tee_file.rs:104-112]().
- Filenames are based on sanitized command slugs (`sanitize_slug()`) plus short hashes (`short_hash()`) for uniqueness [src/core/tee_file.rs:11-43]().
- Log rotation maintains a maximum number of files (`cleanup_old_files()`) [src/core/tee_file.rs:114-131]().
- Each file is capped by size (`max_file_size`), truncated safely at UTF-8 boundaries with a truncation marker [src/core/tee_file.rs:162-176]().
- Supports a `tee_on_success` setting to archive even successful run outputs [src/core/retriever.rs:49-64]().

Sources: [src/core/tee_file.rs:1-189]()

---

## `src/core/tee.rs`: High-Level Tee Dispatcher

### Tee Dispatcher Execution Flow (Code Entity Mapping)

Title: "Tee Dispatcher Logic"
```mermaid
graph TD
    EntryPoint["tee_and_hint() [src/core/tee.rs:61]"] --> CheckSize{{"raw.len() < MIN_FAILURE_BYTES [src/core/tee.rs:62]"}}
    CheckSize -->|Yes| ReturnNone1["Return None"]
    CheckSize -->|No| ActiveCheck["active() [src/core/tee.rs:7]"]
    
    ActiveCheck --> MatchMode{{"RecoveryMode [src/core/retriever.rs]"}}
    
    MatchMode -->|Disabled| ReturnNone2["Return None [src/core/tee.rs:39]"]
    MatchMode -->|Tee| TeeBranch["tee_and_hint_with() [src/core/tee.rs:42]"]
    MatchMode -->|Sqlite| SqliteBranch["tee_and_hint_with() [src/core/tee.rs:52]"]
    
    TeeBranch --> CheckSuccess{{"exit_code == 0 && !tee_on_success" [src/core/tee.rs:43]}}
    CheckSuccess -->|Yes| ReturnNone3["Return None"]
    CheckSuccess -->|No| TeeFileStore["tee_file::tee_and_hint() [src/core/tee_file.rs]"]
    
    SqliteBranch --> CheckSqliteSuccess{{"exit_code == 0" [src/core/tee.rs:53]}}
    CheckSqliteSuccess -->|Yes| ReturnNone4["Return None"]
    CheckSqliteSuccess -->|No| SqliteStoreFn["store_hint() [src/core/tee.rs:17]"]
    
    SqliteStoreFn --> ReturnHint["Return StoredRef Hint String"]
```

- It disables recall storage if the output size is below `MIN_FAILURE_BYTES` (~500 bytes) to avoid trivial usage.
- In tee mode, it delegates to `src/core/tee_file.rs`.
- In sqlite mode, it stores via `src/core/retriever.rs`.
- Disabled mode bypasses recall storage entirely.

Sources: [src/core/tee.rs:1-67]()

---

## `rtk recall` Command

The `rtk recall` CLI command allows users and AI assistants to fetch:
- Full raw output text by specifying a recall hash,
- Listing stored recall hashes and inspection.

This provides a critical interface for retrieving unfiltered outputs that are only partly shown in filtered command summaries.

Sources: [src/core/retriever.rs:1-15]()

---

## Key Functions and Data Flow

| Function | Role | Location & Lines |
|----------|-------|------------------|
| `content_hash` | Compute content-addressed recall hash from command + output | `src/core/retriever.rs:87-95`() |
| `store` | Store command output into sqlite DB or tee mode as per config | `src/core/retriever.rs` (impl) |
| `tee_and_hint` | Entry point: decide recall storage mode and save output if needed, returning recall hint string | `src/core/tee.rs:61-67`() |
| `tee_file::tee_and_hint` | Tee mode storage and hint creation | `src/core/tee_file.rs` (full) |
| `count_lines`, `slice_from_line`, `slice_first_lines` | Utilities to support tail hints and partial content retrieval | `src/core/retriever.rs:97-139`() |
| `gzip` / `gunzip` | Compression helpers for sqlite blobs | `src/core/retriever.rs:159-171`() |

Sources: [src/core/retriever.rs:87-171](), [src/core/tee.rs:61-67]()

---

## Integration with Hook System

The recall store plays a vital role when RTK is installed with agent hooks (e.g., Claude Code):
- On command failures with truncated output, RTK prints a recall hint: `[full output: rtk recall <hash>]`.
- Agents can then invoke `rtk recall <hash>` to retrieve full output for diagnostic or LLM prompt augmentation.
- The recall store mode (`sqlite`/`tee`/`disabled`) is controlled by `[retriever].mode` in the user config.
- The hook system safely avoids recall storage if disabled or overridden by environment variables such as `RTK_RECALL=0` [src/core/tee.rs:8-10]().

Sources: [src/core/tee.rs:7-15](), [src/core/retriever.rs:25-32]()

---

## Summary Table of Recall Config Options

| Config Key | Default | Notes |
|------------|---------|-------|
| `retriever.mode` | `"sqlite"` | `"sqlite"`, `"tee"` (legacy files) or `"disabled"` |
| `retriever.max_entry_bytes` | `10485760` (10 MiB) | Max size of an entry in SQLite mode |
| `retriever.max_entries` | `200` | Number of entries retained in SQLite store |
| `retriever.retention_days` | `30` | Age-based retention in SQLite |
| `retriever.compression` | `true` | Gzip compress blobs in SQLite |
| `retriever.tee_max_files` | `20` | Rotate last N tee files in tee mode |
| `retriever.tee_max_file_size` | `1048576` (1 MB) | Tee maximum single file size |
| `retriever.tee_on_success` | `false` | Tee mode legacy "always" mode archives successful runs too |

Sources: [src/core/retriever.rs:34-67]()

---

## Example Recall Hint Output

When a command fails or output is truncated, RTK prints a hint like:

```
FAILED: 2/15 tests
[full output: rtk recall 36365b69eda6ff12]
```

This indicates the full output is stored in the recall store under the hash, which can be retrieved on demand by running:

```bash
rtk recall 36365b69eda6ff12
```

Sources: [src/core/tee.rs:24-25]()

---

## Full Recall Data Flow Diagram (Content-Addressed Output Recall)

Title: "Full Recall Data Flow"
```mermaid
flowchart TD
    CmdMod["Command Module: Executes command [src/cmds/*]"] --> RawStream["Raw Output Stream [stdout/stderr]"]
    RawStream --> OutputFilter["Output Filtering System [src/core/filter.rs]"]
    OutputFilter --> CheckCriteria["Check Exit Code & Size [src/core/tee.rs]"]
    CheckCriteria --> ModeSelect{{"RecoveryMode [src/core/retriever.rs]"}}
    
    ModeSelect -->|sqlite| StoreSqlite["Store compressed blob in SQLite by content_hash()"]
    ModeSelect -->|tee| StoreTee["Store text in rotated file via write_tee_file()"]
    ModeSelect -->|disabled| StoreNone["No storage"]
    
    StoreSqlite --> PrintHint["Print Recall Hint [rtk recall <hash>]"]
    StoreTee --> PrintHint
    StoreNone --> End["Standard Output Flow"]
    
    PrintHint --> UserAction["User or AI triggers `rtk recall <hash>`"]
    UserAction --> FetchRecall["Fetch stored output by hash from retriever store"]
    FetchRecall --> DisplayOutput["Display unfiltered output"]
```

Sources: [src/core/retriever.rs:87-95](), [src/core/tee.rs:31-59](), [src/core/tee_file.rs:140-151]()

---

# References to Source Files

- `src/core/retriever.rs:1-220` (RetrieverConfig, recall storage, hashing, db handling)
- `src/core/tee.rs:1-110` (Tee dispatch, mode selection, hint formatting)
- `src/core/tee_file.rs` (Legacy tee file storage and rotation)
- `src/core/config.rs:36-117` (Legacy config migration for recall/tee)

Sources: [src/core/retriever.rs:1-220](), [src/core/tee.rs:1-110](), [src/core/tee_file.rs:1-189]()

---

# Summary

RTK's **Recall Store** is a crucial infrastructure enabling reliable capture and later retrieval of large or failed command outputs that are otherwise filtered or truncated. The **content-addressed** approach using a SHA-256 hash ensures storage efficiency and easy recall via the `rtk recall` command.

Three modes — `sqlite`, `tee`, and `disabled` — provide flexibility in storage backend and performance characteristics. The integration with hooks and filtering guarantees that AI assistants or human users have access to complete unfiltered outputs to understand and debug command failures effectively.

Sources: [src/core/retriever.rs:25-67](), [src/core/tee.rs:1-60]()

---

# End of 5.5 Recall, Tee and Retriever Store

---

# Page: TOML Filter Engine

# TOML Filter Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/toml_filter.rs](src/core/toml_filter.rs)
- [src/filters/README.md](src/filters/README.md)
- [src/filters/basedpyright.toml](src/filters/basedpyright.toml)
- [src/filters/biome.toml](src/filters/biome.toml)
- [src/filters/brew-install.toml](src/filters/brew-install.toml)
- [src/filters/composer-install.toml](src/filters/composer-install.toml)
- [src/filters/df.toml](src/filters/df.toml)
- [src/filters/dotnet-build.toml](src/filters/dotnet-build.toml)
- [src/filters/gcc.toml](src/filters/gcc.toml)
- [src/filters/hadolint.toml](src/filters/hadolint.toml)
- [src/filters/jj.toml](src/filters/jj.toml)
- [src/filters/jq.toml](src/filters/jq.toml)
- [src/filters/liquibase.toml](src/filters/liquibase.toml)
- [src/filters/markdownlint.toml](src/filters/markdownlint.toml)
- [src/filters/oxlint.toml](src/filters/oxlint.toml)
- [src/filters/ping.toml](src/filters/ping.toml)
- [src/filters/pio-run.toml](src/filters/pio-run.toml)
- [src/filters/poetry-install.toml](src/filters/poetry-install.toml)
- [src/filters/ps.toml](src/filters/ps.toml)
- [src/filters/quarto-render.toml](src/filters/quarto-render.toml)
- [src/filters/rsync.toml](src/filters/rsync.toml)
- [src/filters/shopify-theme.toml](src/filters/shopify-theme.toml)
- [src/filters/skopeo.toml](src/filters/skopeo.toml)
- [src/filters/spring-boot.toml](src/filters/spring-boot.toml)
- [src/filters/ssh.toml](src/filters/ssh.toml)
- [src/filters/stat.toml](src/filters/stat.toml)
- [src/filters/terraform-plan.toml](src/filters/terraform-plan.toml)
- [src/filters/trunk-build.toml](src/filters/trunk-build.toml)
- [src/filters/ty.toml](src/filters/ty.toml)
- [src/filters/xcodebuild.toml](src/filters/xcodebuild.toml)

</details>



## Purpose and Scope

The TOML Filter Engine is a declarative text transformation system implemented in `src/core/toml_filter.rs` that allows users and developers to filter command outputs using TOML configuration files without writing Rust code [src/core/toml_filter.rs:1-12](). It manages a multi-tier lookup chain, compiles regular expressions at startup, executes an 8-stage transformation pipeline, and enforces a security trust model for project-local configurations.

Sources: [src/core/toml_filter.rs:1-12]()

---

## Architecture and Build Pipeline

The engine relies on a build-time script `build.rs` that discovers all individual configuration files located in `src/filters/*.toml`, sorts them alphabetically for deterministic binary layout, validates their syntax, and embeds them into the compiled `rtk` binary as a single static string block via `include_str!` [src/core/toml_filter.rs:34-36](), [src/filters/README.md:6-6]().

**Diagram: Natural Language to Code Entity Space — Build & Compilation Flow**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace ["User Files & Definitions"]"
        NL1["Project TOML File (.rtk/filters.toml)"]
        NL2["User Global TOML (~/.config/rtk/filters.toml)"]
        NL3["Builtin TOML Files (src/filters/*.toml)"]
    end

    subgraph "CodeEntitySpace ["Rust Structs & Functions"]"
        BR["build.rs"] -->|"include_str!"| Const["BUILTIN_TOML : &str [src/core/toml_filter.rs:35]"]
        Const --> Reg["TomlFilterRegistry [src/core/toml_filter.rs:184]"]
        Reg --> File["TomlFilterFile [src/core/toml_filter.rs:76]"]
        File --> Def["TomlFilterDef [src/core/toml_filter.rs:88]"]
        Def --> Comp["CompiledFilter [src/core/toml_filter.rs:141]"]
    end

    NL1 -->|"Loaded & Trust-Checked"| Reg
    NL2 -->|"Loaded"| Reg
    NL3 -->|"Concatenated"| BR
```

Sources: [src/core/toml_filter.rs:34-36](), [src/core/toml_filter.rs:76-84](), [src/core/toml_filter.rs:88-112](), [src/core/toml_filter.rs:141-157](), [src/core/toml_filter.rs:184-187](), [src/filters/README.md:6-6]()

---

## Lookup Chain and Resolution Order

When `rtk` evaluates an executed command, the `TomlFilterRegistry` searches for a matching filter definition using a strict three-tier lookup chain [src/core/toml_filter.rs:4-10](). The first matching definition terminates the search (first match wins) [src/core/toml_filter.rs:5-9]().

1. **Project-local**: `.rtk/filters.toml` — committable with the repository, subject to the security trust model [src/core/toml_filter.rs:6-6](), [src/filters/README.md:128-128]().
2. **User-global**: `~/.config/rtk/filters.toml` — applies across all local project directories [src/core/toml_filter.rs:7-7](), [src/filters/README.md:129-129]().
3. **Built-in**: Embedded `BUILTIN_TOML` derived from `src/filters/*.toml` [src/core/toml_filter.rs:8-8](), [src/filters/README.md:6-6]().
4. **Passthrough**: Fallback if no filter matches the command string [src/core/toml_filter.rs:9-9]().

**Diagram: Natural Language to Code Entity Space — Runtime Lookup & Evaluation**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace ["Command Execution"]"
        Cmd["CLI Command Execution (rtk my-tool args)"]
    end

    subgraph "CodeEntitySpace ["Registry & Matcher Functions"]"
        Cmd --> RegCheck["TomlFilterRegistry::load() [src/core/toml_filter.rs:184]"]
        RegCheck --> T1{"Project .rtk/filters.toml"}
        T1 -->|"Trusted Match"| App["CompiledFilter::apply()"]
        T1 -->|"No Match / Untrusted"| T2{"User Global ~/.config/rtk/filters.toml"}
        T2 -->|"Match"| App
        T2 -->|"No Match"| T3{"BUILTIN_TOML [src/core/toml_filter.rs:35]"}
        T3 -->|"Match"| App
        T3 -->|"No Match"| Pass["Raw Passthrough Execution"]
    end
```

Sources: [src/core/toml_filter.rs:4-10](), [src/core/toml_filter.rs:35-35](), [src/core/toml_filter.rs:141-157](), [src/core/toml_filter.rs:184-187](), [src/filters/README.md:128-131]()

---

## Trust Model and Shadow Warnings

### Trust Model
Because custom TOML filters can rewrite or conceal command outputs presented to LLM agents, project-local filter files are **not applied until explicitly trusted** [src/filters/README.md:131-131](). Untrusted or modified files are bypassed silently [src/filters/README.md:131-131]().
* Trust status is verified via `rtk trust` and recorded as a SHA-256 hash of the file contents [src/filters/README.md:134-138]().
* Editing a trusted file invalidates its trust state, requiring re-verification [src/filters/README.md:138-138]().

### Shadow Warnings
If a project-local or user-global filter defines a name that matches an existing built-in filter, it shadows the built-in definition [src/filters/README.md:118-118](). The engine detects this collision during registry initialization and emits a diagnostic warning to stderr [src/filters/README.md:121-122]():
```text
[rtk] warning: filter 'make' is shadowing a built-in filter
```

Sources: [src/filters/README.md:118-122](), [src/filters/README.md:131-138]()

---

## Filter Primitives and 8-Stage Pipeline

The compiled filter `CompiledFilter` processes text output through a declarative 8-stage pipeline [src/core/toml_filter.rs:17-25](), [src/core/toml_filter.rs:141-157]().

| Stage | TOML Field | Type | Description |
| :--- | :--- | :--- | :--- |
| 1 | `strip_ansi` | `bool` | Strips terminal escape codes [src/core/toml_filter.rs:18](), [src/core/toml_filter.rs:92-92]() |
| 2 | `replace` | `array` | Line-by-line regex substitutions using `ReplaceRule` / `CompiledReplaceRule` [src/core/toml_filter.rs:19](), [src/core/toml_filter.rs:58-63](), [src/core/toml_filter.rs:126-130]() |
| 3 | `match_output` | `array` | Short-circuit evaluation: if full output matches `pattern` (and passes optional `unless` guard), returns `message` immediately [src/core/toml_filter.rs:20](), [src/core/toml_filter.rs:46-53](), [src/core/toml_filter.rs:118-124]() |
| 4 | `strip_lines_matching` / `keep_lines_matching` | `regex[]` | Filters lines using compiled `RegexSet` (`LineFilter::Strip` or `LineFilter::Keep`) [src/core/toml_filter.rs:21](), [src/core/toml_filter.rs:133-137]() |
| 5 | `truncate_lines_at` | `usize` | Truncates each line to a maximum character length [src/core/toml_filter.rs:22](), [src/core/toml_filter.rs:103-103]() |
| 6 | `head_lines` / `tail_lines` | `usize` | Keeps only the first or last N lines [src/core/toml_filter.rs:23](), [src/core/toml_filter.rs:104-105]() |
| 7 | `max_lines` | `usize` | Enforces an absolute line cap on total output [src/core/toml_filter.rs:24](), [src/core/toml_filter.rs:106-106]() |
| 8 | `on_empty` | `String` | Fallback message returned if the resulting output is empty [src/core/toml_filter.rs:25](), [src/core/toml_filter.rs:107-107]() |

Additionally, `filter_stderr` can be enabled to capture and merge stderr with stdout before passing the blob through the pipeline [src/core/toml_filter.rs:108-111]().

Sources: [src/core/toml_filter.rs:17-25](), [src/core/toml_filter.rs:46-63](), [src/core/toml_filter.rs:92-112](), [src/core/toml_filter.rs:118-137](), [src/core/toml_filter.rs:141-157]()

---

## Debugging, Diagnostics, and Verification

### Environment Variables
* `RTK_NO_TOML=1`: Completely bypasses the TOML filter engine, falling back to passthrough or Rust-native command handlers [src/core/toml_filter.rs:14-14]().
* `RTK_TOML_DEBUG=1`: Traces execution to stderr, printing the matched filter name and line count metrics before and after filtering [src/core/toml_filter.rs:15-15]().

### Inline Testing and `rtk verify`
Every TOML filter file embeds test cases under `[[tests.<filter-name>]]` sections conforming to `TomlFilterTestDef` [src/core/toml_filter.rs:67-73](). These tests are executed automatically during `cargo test` and can be validated via `rtk verify` [src/filters/README.md:25-25](), [src/core/toml_filter.rs:163-178]().

Sources: [src/core/toml_filter.rs:13-16](), [src/core/toml_filter.rs:67-73](), [src/core/toml_filter.rs:163-178](), [src/filters/README.md:25-25]()

---

## Built-In Filters Inventory (60+ Filters)

RTK bundles over 60 filters inside `src/filters/`. Representative examples include:

* **Compilers & Checkers**: `gcc.toml` [src/filters/gcc.toml:1-3](), `oxlint.toml` [src/filters/oxlint.toml:1-3](), `biome.toml` [src/filters/biome.toml:1-3](), `ty.toml` [src/filters/ty.toml:1-3](), `basedpyright.toml` [src/filters/basedpyright.toml:1-3]()
* **Build Tools & Runtimes**: `xcodebuild.toml` [src/filters/xcodebuild.toml:1-3](), `spring-boot.toml` [src/filters/spring-boot.toml:1-3](), `liquibase.toml` [src/filters/liquibase.toml:1-3]()
* **System & Utilities**: `ssh.toml` [src/filters/ssh.toml:1-3](), `stat.toml` [src/filters/stat.toml:1-3]()

Sources: [src/filters/gcc.toml:1-3](), [src/filters/oxlint.toml:1-3](), [src/filters/biome.toml:1-3](), [src/filters/ty.toml:1-3](), [src/filters/basedpyright.toml:1-3](), [src/filters/xcodebuild.toml:1-3](), [src/filters/spring-boot.toml:1-3](), [src/filters/liquibase.toml:1-3](), [src/filters/ssh.toml:1-3](), [src/filters/stat.toml:1-3]()

---

# Page: Analytics and Economics

# Analytics and Economics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/TRACKING.md](docs/usage/TRACKING.md)
- [src/analytics/cc_economics.rs](src/analytics/cc_economics.rs)
- [src/analytics/ccusage.rs](src/analytics/ccusage.rs)
- [src/analytics/gain.rs](src/analytics/gain.rs)
- [src/analytics/session_cmd.rs](src/analytics/session_cmd.rs)
- [src/core/display_helpers.rs](src/core/display_helpers.rs)
- [src/hooks/hook_check.rs](src/hooks/hook_check.rs)
- [tests/cc_economics_weekly_test.rs](tests/cc_economics_weekly_test.rs)
- [tests/fixtures/ccusage_weekly_focused_v20_snapshot.json](tests/fixtures/ccusage_weekly_focused_v20_snapshot.json)
- [tests/fixtures/ccusage_weekly_provenance.md](tests/fixtures/ccusage_weekly_provenance.md)
- [tests/fixtures/ccusage_weekly_root_v20_synthetic.json](tests/fixtures/ccusage_weekly_root_v20_synthetic.json)
- [tests/hook_detection_multi_agent_test.rs](tests/hook_detection_multi_agent_test.rs)

</details>



This document covers RTK's analytics and economics systems, which track command execution metrics and calculate token savings and cost impact. The tracking system automatically records every RTK command execution in a SQLite database, while analytics commands (`rtk gain`, `rtk discover`, `rtk learn`, `rtk session`) provide reporting capabilities across multiple granularities and export formats.

For information about how commands are executed and filtered, see [Core Concepts](#3). For LLM integration hooks that trigger these analytics, see [LLM Agent Integration](#7).

---

## Purpose and Scope

RTK's analytics infrastructure serves six primary functions:

1.  **Automatic Tracking**: Record input/output token counts, execution time, and project context for every command via `src/core/tracking.rs`.
2.  **Savings Reporting**: Aggregate and visualize token reduction metrics via `rtk gain` in `src/analytics/gain.rs`.
3.  **Economics Analysis**: Combine RTK savings with Claude API spending data via `src/analytics/cc_economics.rs`.
4.  **Optimization Discovery**: Identify potential token savings by analyzing Claude Code session history via `rtk discover` in `src/discover/`.
5.  **Session Adoption**: Calculate RTK coverage rates for specific Claude Code sessions via `rtk session` in `src/analytics/session_cmd.rs`.
6.  **Tracking Validation**: Audit and validate tracking data via `rtk learn` in `src/learn/`.

All tracking occurs transparently without user intervention. The system uses a 90-day retention window [src/core/tracking.rs:57]() and supports project-scoped queries, multiple export formats (text/JSON/CSV), and graceful degradation.

Sources: [`src/core/tracking.rs`](../../src/core/tracking.rs), [`src/analytics/gain.rs`](../../src/analytics/gain.rs)

---

## Database Schema and Storage

### SQLite Database Location

The tracking database is stored at platform-specific locations managed by the `Tracker` struct [src/core/tracking.rs:69-71]().

| OS | Default Path |
| :--- | :--- |
| **Linux** | `~/.local/share/rtk/history.db` |
| **macOS** | `~/Library/Application Support/rtk/history.db` |
| **Windows** | `%LOCALAPPDATA%\rtk\history.db` |

Sources: [`src/core/tracking.rs`](../../src/core/tracking.rs), [`docs/usage/TRACKING.md`](../../docs/usage/TRACKING.md)

### Commands Table Schema

The `commands` table in `history.db` stores individual execution records. The system uses `GLOB` patterns for project-scoped filtering to avoid path character collisions.

```mermaid
erDiagram
    "commands_table" {
        TEXT timestamp "UTC execution time"
        TEXT rtk_cmd "The rtk command executed"
        INTEGER saved_tokens "input - output"
        REAL savings_pct "percentage reduction"
        INTEGER input_tokens "estimated original"
        INTEGER output_tokens "actual filtered"
        INTEGER exec_time_ms "duration"
        TEXT project_path "canonical cwd"
    }
    
    "Tracker[src/core/tracking.rs]" --o{ "commands_table" : "manages"
```
Sources: [`src/core/tracking.rs`](../../src/core/tracking.rs)

For details on the SQLite schema, indexing strategy, and migration system, see [Token Tracking Database](#6.1).

---

## Token Estimation and Tracking Lifecycle

### TimedExecution Wrapper

Every RTK command uses the `TimedExecution` wrapper in `src/core/tracking.rs` to automatically record metrics. This is integrated into the command lifecycle to ensure consistent measurement.

```mermaid
sequenceDiagram
    participant Cmd as "src/cmds/rust/cargo_cmd.rs"
    participant Timer as "TimedExecution::start()"
    participant Tracker as "Tracker::record()"
    participant DB as "SQLite (history.db)"
    
    Cmd->>Timer: start()
    Note over Cmd: execute_command()
    Note over Cmd: filter_cargo_output()
    
    Cmd->>Timer: timer.track(raw, filtered)
    Timer->>Tracker: record(original, rtk, in_tok, out_tok, ms)
    Tracker->>DB: INSERT INTO commands
    DB->>DB: auto_cleanup(90 days)
```
Sources: [`src/core/tracking.rs`](../../src/core/tracking.rs)

**Token Estimation Algorithm:**
RTK uses a character-based heuristic for token estimation: `tokens = bytes / 4`. This is applied to both input and filtered output strings during the `track` call. RTK does not ship a full tokenizer to maintain a <10ms startup target.

---

## Gain Command: Token Savings Reporting

The `rtk gain` command in `src/analytics/gain.rs` provides multi-format reporting of token savings statistics. It calculates a "Token Savings" KPI by comparing the raw command output size against the filtered RTK output.

For a detailed explanation of `rtk gain` output formats, flags, and analysis, see [Gain and Session Commands](#6.2).

Sources: [`src/analytics/gain.rs`](../../src/analytics/gain.rs), [`src/core/display_helpers.rs`](../../src/core/display_helpers.rs)

---

## Discover and Session: Optimization Analysis

The `rtk discover` command scans Claude Code session history to identify commands that *could have been* routed through RTK but were not. Complementing this, `rtk session` in `src/analytics/session_cmd.rs` provides a high-level overview of RTK adoption per session.

### Discovery and Adoption Logic
It uses `ClaudeProvider` to scan `~/.claude/*.jsonl` files [src/analytics/session_cmd.rs:60-63](), extracting commands and classifying them using `classify_command` to determine if they are `Supported` by RTK [src/analytics/session_cmd.rs:35-51]().

```mermaid
graph LR
    "ClaudeProvider[src/discover/provider.rs]" -- "discover_sessions()" --> "JSONL_Files"
    "JSONL_Files" -- "extract_commands()" --> "ExtractedCommand[src/discover/provider.rs]"
    "ExtractedCommand" -- "classify_command(cmd_str)" --> "Classification[src/discover/registry.rs]"
    "Classification" -- "is_supported()" --> "Optimization_Opportunity"
    "Optimization_Opportunity" -- "rtk session" --> "Adoption_Percentage"
```
Sources: [`src/analytics/session_cmd.rs`](../../src/analytics/session_cmd.rs), [`src/discover/provider.rs`](../../src/discover/provider.rs)

For a detailed explanation of `rtk discover` and its integration with Claude Code session history, see [Discover Command](#6.3).

---

## Economics Analysis

RTK provides economic analysis of token savings, particularly for Claude Code usage. The `src/analytics/cc_economics.rs` module translates estimated token savings into potential monetary value using weighted cost-per-token models based on API pricing ratios, integrated with `ccusage.rs`.

For a detailed explanation of the economics analysis, see [Economics Analysis](#6.5).

Sources: [`src/analytics/cc_economics.rs`](../../src/analytics/cc_economics.rs), [`src/analytics/ccusage.rs`](../../src/analytics/ccusage.rs)

---

## Telemetry System

RTK includes an optional anonymous telemetry system to help understand usage patterns and improve filters.

-   **Opt-in**: Requires explicit consent via configuration.
-   **Anonymity**: Uses device hashing mechanisms.
-   **Interval**: 23-hour ping interval managed by a marker file [src/hooks/hook_check.rs:7]().
-   **Fire-and-forget**: Pings run asynchronously to ensure zero impact on CLI latency.

For a detailed explanation of the anonymous telemetry system, its privacy safeguards, and how to opt-out, see [Telemetry System](#6.6).

Sources: [`src/hooks/hook_check.rs`](../../src/hooks/hook_check.rs)

---

## Child Pages
For deeper technical details, refer to the following sub-pages:
- [Token Tracking Database](#6.1) — Detail SQLite schema (`commands`, `parse_failures`, `hook_decisions`, `attribution`), migrations, project scoping, and retention in `src/core/tracking.rs`.
- [Gain and Session Commands](#6.2) — Explain 'rtk gain' output formats, `--daily/--weekly/--monthly`, `--project` filtering, graphs, the TUI, and `session_cmd` reporting.
- [Discover Command](#6.3) — Document 'rtk discover' for finding optimization gaps by scanning agent session history via `src/discover/` (`mod.rs`, `report.rs`, `provider.rs`).
- [Learn and Audit](#6.4) — Explain `src/learn/` for audit and tracking validation, plus the audit guide.
- [Economics Analysis](#6.5) — Detail `src/analytics/cc_economics.rs` and `ccusage.rs` integration for cost/savings analysis.
- [Telemetry System](#6.6) — Explain consent-gated anonymous telemetry: `maybe_ping`, device hash, 23h interval, GDPR handling, and 'rtk telemetry' subcommands.

---

# Page: Token Tracking Database

# Token Tracking Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TELEMETRY.md](docs/TELEMETRY.md)
- [docs/usage/TRACKING.md](docs/usage/TRACKING.md)
- [src/analytics/cc_economics.rs](src/analytics/cc_economics.rs)
- [src/analytics/ccusage.rs](src/analytics/ccusage.rs)
- [src/core/display_helpers.rs](src/core/display_helpers.rs)
- [src/core/telemetry.rs](src/core/telemetry.rs)
- [src/core/telemetry_cmd.rs](src/core/telemetry_cmd.rs)
- [src/core/tracking.rs](src/core/tracking.rs)
- [src/core/utils.rs](src/core/utils.rs)
- [src/hooks/integrity.rs](src/hooks/integrity.rs)
- [tests/cc_economics_weekly_test.rs](tests/cc_economics_weekly_test.rs)
- [tests/fixtures/ccusage_weekly_focused_v20_snapshot.json](tests/fixtures/ccusage_weekly_focused_v20_snapshot.json)
- [tests/fixtures/ccusage_weekly_provenance.md](tests/fixtures/ccusage_weekly_provenance.md)
- [tests/fixtures/ccusage_weekly_root_v20_synthetic.json](tests/fixtures/ccusage_weekly_root_v20_synthetic.json)

</details>



This document covers RTK's SQLite-based tracking database implemented in `src/core/tracking.rs`, which persists token savings metrics, execution times, and command history for analytics. For analytics reporting features that consume this data, see [Gain and Session Commands](#6.2). For external Claude Code usage data integration, see [Economics Analysis](#6.5).

## Purpose and Scope

The token tracking database provides persistent storage for all RTK command executions, enabling:
- Token savings calculation and historical analysis [src/core/tracking.rs:1-12]()
- Execution time profiling across commands [src/core/tracking.rs:11-11]()
- Project-scoped analytics filtering via canonical working directories [src/core/tracking.rs:47-69]()
- Parse failure diagnostics [src/core/tracking.rs:445-470]()
- Hook decision logging for AI agents [src/core/tracking.rs:117-189]()
- Telemetry data aggregation [src/core/telemetry.rs:77-94]()

The database uses SQLite with an automatic 90-day retention cleanup policy [src/core/tracking.rs:10-10]() and includes schema migration support for backward compatibility [src/core/tracking.rs:268-316]().

Sources: [src/core/tracking.rs:1-69](), [src/core/constants.rs:1-6](), [src/core/telemetry.rs:77-94](), [src/core/tracking.rs:117-189]()

---

## Database Schema

The tracking database contains three primary tables: `commands` for successful executions, `parse_failures` for parser diagnostics, and `hook_decisions` for AI agent integration.

### Entity Relationship Diagram

```mermaid
erDiagram
    "commands" ||--o{ "idx_timestamp" : "indexed by"
    "commands" ||--o{ "idx_project_path_timestamp" : "indexed by"
    "parse_failures" ||--o{ "idx_pf_timestamp" : "indexed by"
    "hook_decisions" ||--o{ "idx_hd_timestamp" : "indexed by"
    "hook_decisions" ||--o{ "idx_hd_tool_use_id" : "indexed by"
    
    "commands" {
        INTEGER id PK
        TEXT timestamp "RFC3339 UTC"
        TEXT original_cmd "e.g. git status"
        TEXT rtk_cmd "e.g. rtk git status"
        TEXT project_path "canonical cwd path"
        INTEGER input_tokens "estimated from raw output"
        INTEGER output_tokens "estimated from filtered output"
        INTEGER saved_tokens "input - output"
        REAL savings_pct "(saved/input)*100"
        INTEGER exec_time_ms "milliseconds"
    }
    
    "parse_failures" {
        INTEGER id PK
        TEXT timestamp "RFC3339 UTC"
        TEXT raw_command "unparseable command"
        TEXT error_message "parse error details"
        INTEGER fallback_succeeded "0 or 1 boolean"
    }

    "hook_decisions" {
        INTEGER id PK
        TEXT timestamp "RFC3339 UTC"
        TEXT tool_use_id "Unique ID from AI agent"
        TEXT raw_cmd "Original command from agent"
        TEXT rewritten_cmd "RTK-rewritten command"
        TEXT decision "allow, ask, deny, defer"
        TEXT rtk_version "RTK version at time of decision"
    }
```

Sources: [src/core/tracking.rs:254-316](), [src/core/tracking.rs:445-489]()

### Column Semantics

| Column | Table | Type | Purpose | Example |
|--------|-------|------|---------|---------|
| `timestamp` | `commands`, `parse_failures`, `hook_decisions` | TEXT | RFC3339 UTC timestamp | `2026-02-03T14:23:45Z` |
| `original_cmd` | `commands` | TEXT | Standard command invocation | `git log --oneline` |
| `rtk_cmd` | `commands` | TEXT | RTK wrapper invocation | `rtk git log` |
| `project_path` | `commands` | TEXT | Canonical working directory | `/home/user/project` |
| `input_tokens` | `commands` | INTEGER | Estimated tokens from raw output | `15420` |
| `output_tokens` | `commands` | INTEGER | Estimated tokens from filtered output | `3842` |
| `saved_tokens` | `commands` | INTEGER | Computed savings (input - output) | `11578` |
| `savings_pct` | `commands` | REAL | Percentage reduction | `75.08` |
| `exec_time_ms` | `commands` | INTEGER | Command execution duration | `201` |
| `raw_command` | `parse_failures` | TEXT | Unparseable command string | `git status --porcelain=v2` |
| `error_message` | `parse_failures` | TEXT | Details of the parse error | `Unexpected token 'v2'` |
| `fallback_succeeded` | `parse_failures` | INTEGER | Boolean (0 or 1) indicating if fallback parsing succeeded | `1` |
| `tool_use_id` | `hook_decisions` | TEXT | Unique identifier from the AI agent's tool use block | `toolu_01A1B2C3D4E5F6G7H8I9J0K1L2M3N4O5` |
| `raw_cmd` | `hook_decisions` | TEXT | Original command string provided by the AI agent | `ls -la` |
| `rewritten_cmd` | `hook_decisions` | TEXT | Command string after RTK's rewrite | `rtk ls -la` |
| `decision` | `hook_decisions` | TEXT | Outcome of the hook: `allow`, `ask`, `deny`, `defer` | `allow` |
| `rtk_version` | `hook_decisions` | TEXT | Version of RTK that made the decision | `0.34.1` |

Sources: [src/core/tracking.rs:254-266](), [src/core/tracking.rs:304-312](), [src/core/tracking.rs:445-470](), [src/core/tracking.rs:472-489]()

---

## Storage Architecture

### Database Location

The database path follows priority-based resolution managed by path helpers and configuration bindings:

```mermaid
flowchart TD
    Start["get_db_path()"] --> EnvVar{"RTK_DB_PATH<br/>env var set?"}
    EnvVar -->|Yes| UseEnv["Return<br/>$RTK_DB_PATH"]
    EnvVar -->|No| Config{"database_path<br/>in config.toml?"}
    Config -->|Yes| UseConfig["Return<br/>config.database_path"]
    Config -->|No| Platform["Platform-specific<br/>default"]
    
    Platform --> Linux["Linux:<br/>~/.local/share/rtk/tracking.db"]
    Platform --> MacOS["macOS:<br/>~/Library/Application Support/rtk/tracking.db"]
    Platform --> Windows["Windows:<br/>%APPDATA%\\rtk\\tracking.db"]
```

Sources: [src/core/tracking.rs:73-78](), [src/core/constants.rs:1-3](), [docs/usage/TRACKING.md:9-25]()

### Initialization and Migrations

The `Tracker::new()` constructor performs automatic schema setup and idempotent migrations:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Tracker as "Tracker::new()"
    participant SQLite as "Connection (tracking.db)"
    
    Client->>Tracker: Tracker::new()
    Tracker->>SQLite: Connection::open(db_path)
    Tracker->>SQLite: CREATE TABLE IF NOT EXISTS commands
    Tracker->>SQLite: CREATE INDEX IF NOT EXISTS idx_timestamp
    
    Note over Tracker,SQLite: Schema Migrations (idempotent)
    
    Tracker->>SQLite: ALTER TABLE ADD exec_time_ms (if missing)
    Tracker->>SQLite: ALTER TABLE ADD project_path (if missing)
    Tracker->>SQLite: UPDATE project_path='' WHERE NULL
    Tracker->>SQLite: CREATE INDEX idx_project_path_timestamp
    
    Tracker->>SQLite: CREATE TABLE IF NOT EXISTS parse_failures
    Tracker->>SQLite: CREATE INDEX idx_pf_timestamp

    Tracker->>SQLite: CREATE TABLE IF NOT EXISTS hook_decisions
    Tracker->>SQLite: CREATE INDEX idx_hd_timestamp
    Tracker->>SQLite: CREATE INDEX idx_hd_tool_use_id
    
    Tracker-->>Client: Ok(Tracker)
```

The migration system uses `ALTER TABLE` with silent error handling to make schema additions idempotent. Existing tables are never dropped, ensuring backward compatibility.

Sources: [src/core/tracking.rs:247-319](), [src/core/constants.rs:2-2]()

---

## Core APIs

### Recording Command Executions

The `TimedExecution` wrapper and `Tracker` struct provide the primary tracking API:

```mermaid
flowchart LR
    Start[/"Command Start"/] --> Timer["TimedExecution::start()"]
    Timer --> Execute["Execute native command"]
    Execute --> Capture["Capture raw output"]
    Capture --> Filter["Apply filtering"]
    Filter --> Track["TimedExecution::track()"]
    Track --> Estimate["estimate_tokens(input/output)<br/>(chars / 4)"]
    Estimate --> Record["Tracker::record()"]
    Record --> Insert["INSERT INTO commands"]
    Insert --> Cleanup["cleanup_old() if > 90 days"]
```

**Code Usage Example:**
```rust
use rtk::tracking::{TimedExecution, Tracker};

// Start timer before execution
let timer = TimedExecution::start();
let input = "raw output";
let output = "filtered output";

// Automatic tracking with elapsed time
timer.track("ls -la", "rtk ls", input, output);
```

Sources: [src/core/tracking.rs:343-378](), [src/core/tracking.rs:995-1017](), [src/core/tracking.rs:1036-1100]()

### Recording Hook Decisions

The `record_hook_decision` method logs the outcome of AI agent hook invocations:

```mermaid
flowchart LR
    HookRun["AI Agent Hook Invocation"] --> Decide["Determine HookOutcome"]
    Decide --> RecordHook["Tracker::record_hook_decision()"]
    RecordHook --> InsertHook["INSERT INTO hook_decisions"]
    InsertHook --> Cleanup["cleanup_old() if > 90 days"]
```

The `HookOutcome` enum represents the decision variants: `Allow`, `Ask`, `Deny`, or `Defer`.

Sources: [src/core/tracking.rs:123-153](), [src/core/tracking.rs:400-439]()

### Token Estimation

Token counts use a fast heuristic optimized for tracking rather than model billing:
```
tokens = ⌈chars / 4.0⌉
```
This approximation is intentionally conservative to prevent underreporting token reductions.

Sources: [src/core/tracking.rs:995-1017]()

### Query Methods

The `Tracker` struct exposes aggregation methods with optional project filtering:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_summary_filtered(project)` | `GainSummary` | Overall stats across all commands |
| `get_all_days_filtered(project)` | `Vec<DayStats>` | Daily aggregations in chronological order |
| `get_by_week_filtered(project)` | `Vec<WeekStats>` | Weekly aggregations |
| `get_by_month_filtered(project)` | `Vec<MonthStats>` | Monthly aggregations (`YYYY-MM`) |
| `get_recent_filtered(limit, project)` | `Vec<CommandRecord>` | Recent N commands (newest first) |
| `get_hook_decision_by_tool_use_id(tool_use_id)` | `Option<HookDecisionRecord>` | Retrieve a specific hook decision |

All filtered query variants accept `project_path: Option<&str>`. When supplied, queries match the exact path or any subdirectory using `GLOB` pattern matching via `project_filter_params`:
```sql
WHERE (?1 IS NULL OR project_path = ?1 OR project_path GLOB ?2)
-- ?2 = "/path/to/project/*" (GLOB wildcard, not LIKE %)
```

Sources: [src/core/tracking.rs:47-69](), [src/core/tracking.rs:491-558](), [src/core/tracking.rs:630-683](), [src/core/tracking.rs:703-758](), [src/core/tracking.rs:778-831](), [src/core/tracking.rs:833-888]()

---

## Data Structures

### GainSummary

Aggregated statistics across all tracked commands:
```rust
pub struct GainSummary {
    pub total_commands: usize,
    pub total_input: usize,       // Sum of input_tokens
    pub total_output: usize,      // Sum of output_tokens
    pub total_saved: usize,       // Sum of saved_tokens
    pub avg_savings_pct: f64,     // (total_saved / total_input) * 100
    pub total_time_ms: u64,       // Sum of exec_time_ms
    pub avg_time_ms: u64,         // total_time_ms / total_commands
    pub by_command: Vec<(String, usize, usize, f64, u64)>,  // Top commands
    pub by_day: Vec<(String, usize)>,  // Daily breakdown
}
```

Sources: [src/core/tracking.rs:105-134](), [src/core/display_helpers.rs:23-62]()

### Time-Based Statistics

Time-based stats implement shared period metrics:
```rust
pub struct DayStats {
    pub date: String,              // YYYY-MM-DD
    pub commands: usize,
    pub input_tokens: usize,
    pub output_tokens: usize,
    pub saved_tokens: usize,
    pub savings_pct: f64,
    pub total_time_ms: u64,
    pub avg_time_ms: u64,
}
```

Sources: [src/core/tracking.rs:155-222](), [src/core/display_helpers.rs:23-62]()

### HookOutcome and HookDecisionRecord

`HookOutcome` is an enum representing the decision made by a `PreToolUse` hook, and `HookDecisionRecord` stores the decision for a specific `tool_use_id`.

```rust
pub enum HookOutcome {
    Allow, // Rewritten and auto-allowed
    Ask,   // Rewritten, but user prompted
    Deny,  // Deny rule matched
    Defer, // Unattestable construct, hook defers
}

pub struct HookDecisionRecord {
    pub decision: HookOutcome,
}
```

Sources: [src/core/tracking.rs:123-189]()

---

## Data Lifecycle

### Retention Policy

The 90-day retention policy (`DEFAULT_HISTORY_DAYS = 90`) runs automatically via `cleanup_old()` after record insertions:

```mermaid
flowchart TD
    Record["Tracker::record() / record_hook_decision()"] --> Insert["INSERT INTO commands / hook_decisions"]
    Insert --> Cleanup["cleanup_old()"]
    Cleanup --> Calculate["cutoff = now() - 90 days"]
    Calculate --> Delete1["DELETE FROM commands<br/>WHERE timestamp < cutoff"]
    Delete1 --> Delete2["DELETE FROM parse_failures<br/>WHERE timestamp < cutoff"]
    Delete2 --> Delete3["DELETE FROM hook_decisions<br/>WHERE timestamp < cutoff"]
```

Sources: [src/core/constants.rs:6-6](), [src/core/tracking.rs:380-391]()

### Project Scoping

Project-scoped queries filter records by resolving the canonical working directory using `current_project_path_string()`:

```rust
fn current_project_path_string() -> String {
    user_dirs::current_dir()
        .ok()
        .and_then(|p| p.canonicalize().ok())
        .map(|p| p.to_string_lossy().to_string())
        .unwrap_or_default()
}
```

Sources: [src/core/tracking.rs:47-56](), [src/core/tracking.rs:61-69]()

---

## Parse Failure Tracking

The `parse_failures` table records instances where RTK's output parsing encounters structural issues:

```mermaid
flowchart LR
    Parse["OutputParser::parse()"] --> Success{Success?}
    Success -->|Yes| Return["Return parsed output"]
    Success -->|No| Fallback["Try regex fallback"]
    Fallback --> Succeeded{Fallback<br/>worked?}
    Succeeded -->|Yes| RecordOk["Tracker::record_parse_failure()<br/>(succeeded=true)"]
    Succeeded -->|No| RecordFail["Tracker::record_parse_failure()<br/>(succeeded=false)"]
    RecordOk --> DB[("parse_failures table")]
    RecordFail --> DB
```

Sources: [src/core/tracking.rs:445-470](), [src/core/tracking.rs:969-985]()

---

## Integration Points

### Telemetry Queries

`src/core/telemetry.rs` queries specialized tracking statistics to construct anonymous usage pings:

```mermaid
graph TB
    Ping["telemetry::maybe_ping()"] --> GetStats["get_stats()"]
    GetStats --> Q1["count_commands_since(24h)"]
    GetStats --> Q2["top_commands(5)"]
    GetStats --> Q3["overall_savings_pct()"]
    GetStats --> Q4["tokens_saved_24h(24h)"]
    GetStats --> Q5["total_tokens_saved()"]
    
    Q1 --> DB[("commands table")]
    Q2 --> DB
    Q3 --> DB
    Q4 --> DB
    Q5 --> DB
```

Sources: [src/core/tracking.rs:891-948](), [src/core/telemetry.rs:77-105]()

---

## Performance Characteristics

### Database Size & Optimization
- Typically contains under 5,000 rows based on normal daily usage over the 90-day retention window [src/core/constants.rs:6-6]().
- Maintains a compact footprint (~500 KB database file) with indices (`idx_timestamp`, `idx_project_path_timestamp`, `idx_pf_timestamp`, `idx_hd_timestamp`, `idx_hd_tool_use_id`) to ensure read and write latencies remain below 3 milliseconds.

Sources: [src/core/tracking.rs:254-316](), [src/core/constants.rs:6-6]()

---

## Configuration

Database paths and retention parameters can be customized via environment variables or configuration blocks in `config.toml`:

| Method | Variable/Key | Default |
|--------|--------------|---------|
| Env Var | `RTK_DB_PATH` | N/A |
| config.toml | `tracking.database_path` | N/A |
| Default | Platform-specific | `~/.local/share/rtk/tracking.db` (Linux) |

Sources: [src/core/tracking.rs:951-967](), [docs/usage/TRACKING.md:19-24]()

---

# Page: Gain and Session Commands

# Gain and Session Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [src/analytics/gain.rs](src/analytics/gain.rs)
- [src/analytics/gain_tui.rs](src/analytics/gain_tui.rs)
- [src/analytics/mod.rs](src/analytics/mod.rs)
- [src/analytics/session_cmd.rs](src/analytics/session_cmd.rs)
- [src/hooks/hook_check.rs](src/hooks/hook_check.rs)
- [tests/hook_detection_multi_agent_test.rs](tests/hook_detection_multi_agent_test.rs)

</details>



## Purpose and Scope

The `rtk gain` command provides comprehensive analytics on token savings achieved through RTK command filtering and proxy usage. It queries the local SQLite tracking database and LLM proxy logs to display aggregate statistics, historical trends, attribution breakdowns, and live TUI dashboards. [src/analytics/gain.rs:1-12](), [src/analytics/gain_tui.rs:1-13](), [src/core/tracking.rs:2-5]()

The `rtk session` command evaluates RTK adoption across recent AI coding agent sessions (such as Claude Code), calculating command coverage, adoption percentages, and output token distributions [src/analytics/session_cmd.rs:1-3]().

**Sources:** [src/analytics/gain.rs:1-12](), [src/analytics/gain_tui.rs:1-13](), [src/analytics/session_cmd.rs:1-3](), [src/core/tracking.rs:1-10]()

---

## `rtk gain` Command-Line Interface and Output Formats

The `gain` command supports various flags to inspect savings by method, rule, layer, or pipeline, as well as export data or render a live TUI dashboard:

| Flag / Option | Type | Default | Description |
|---|---|---|---|
| `-p, --project` | boolean | false | Filter statistics to the current project scope [src/analytics/gain_tui.rs:30]() |
| `--watch` | boolean | false | Launch the live full-screen TUI dashboard (`rtk gain_tui`) [src/analytics/gain_tui.rs:1-8]() |
| `--by-method` | boolean | false | Show attribution grouped by filtering method / proxy method [src/analytics/gain.rs:19-21]() |
| `--by-rule` | boolean | false | Show attribution grouped by specific rewrite rules [src/analytics/gain.rs:19-21]() |
| `--by-layer` | boolean | false | Show attribution grouped by engine execution layers [src/analytics/gain.rs:19-21]() |
| `--by-pipeline` | boolean | false | Show attribution grouped by compression pipelines [src/analytics/gain.rs:19-21]() |
| `--shadow` | boolean | false | Include shadow-mode rules in attribution reports [src/analytics/gain.rs:19-23]() |
| `-f, --format` | string | `"text"` | Output format: supports `text` or `json` [src/analytics/gain.rs:124-139]() |
| `--reset` | boolean | false | Reset all token savings and recall stats to zero [src/analytics/gain.rs:99-116]() |

**Sources:** [src/analytics/gain.rs:17-139](), [src/analytics/gain_tui.rs:1-43]()

---

## `rtk gain` Data Flow Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Summary["View Token Savings Summary"]
        NL_Attr["Attribution Breakdown by Method/Rule"]
        NL_Reset["Reset Statistics"]
    end

    subgraph "Code Entity Space"
        RunGain["src/analytics/gain.rs:118<br/>run_attribution()"]
        RunReset["src/analytics/gain.rs:101<br/>run_reset()"]
        AttrJson["src/analytics/gain.rs:17<br/>attribution_json()"]
        Tracker["src/core/tracking.rs:73<br/>Tracker struct"]
        DB[("history.db (SQLite)")]
    end

    NL_Summary --> RunGain
    NL_Attr --> RunGain
    NL_Reset --> RunReset
    
    RunGain --> Tracker
    RunReset --> Tracker
    AttrJson --> Tracker
    Tracker --> DB
```

**Diagram: Natural Language to Code Entity Mapping for `rtk gain`**

**Sources:** [src/analytics/gain.rs:17-116](), [src/core/tracking.rs:73-102]()

---

## Attribution and JSON Reporting

When detailed attribution flags are provided (`--by-method`, `--by-rule`, `--by-layer`, `--by-pipeline`, `--shadow`), `rtk gain` queries the attribution tables in the tracking database (`Tracker::attribution_site`) [src/analytics/gain.rs:17-41]().

When `--format json` is requested, `attribution_json` constructs a structured JSON object containing window sizes, shadow metrics, method breakdowns, proxy stats, and layer aggregates [src/analytics/gain.rs:17-97]():

```rust
fn attribution_json(
    tracker: &Tracker,
    by_method: bool,
    by_rule: bool,
    by_layer: bool,
    by_pipeline: bool,
    shadow: bool,
    days: u32,
) -> Result<()>
```

**Sources:** [src/analytics/gain.rs:17-97]()

---

## Live TUI Dashboard (`rtk gain --watch`)

Invoking `rtk gain --watch` triggers the terminal user interface implemented in `src/analytics/gain_tui.rs` [src/analytics/gain_tui.rs:1-8](). It renders a full-screen dashboard leveraging `ratatui` and `crossterm` [src/analytics/gain_tui.rs:15-20]().

### Key Components of `gain_tui.rs`
- **State Management**: Refreshes data periodically every 2 seconds (`REFRESH_INTERVAL`) or instantly upon pressing `r` [src/analytics/gain_tui.rs:23-41]().
- **Data Sources**: Combines metrics from `Tracker` (command-filtering DB) and `llm_proxy::read_gain_summary()` (LLM proxy usage DB) [src/analytics/gain_tui.rs:34-39]().
- **Visual Tiering**: Dynamically colors efficiency percentages via `tier_color(pct)` (Green for $\ge 70\%$, Yellow for $\ge 40\%$, Red otherwise) [src/analytics/gain_tui.rs:147-155]().
- **Exit Controls**: `q`, `Esc`, or `Ctrl-C` gracefully restore the terminal session [src/analytics/gain_tui.rs:68-72]().

**Sources:** [src/analytics/gain_tui.rs:1-82](), [src/analytics/gain_tui.rs:147-155]()

---

## Hook Status Integration and Multi-Agent Probes

The gain command and daily checks evaluate whether optimization hooks are correctly installed across supported AI coding agents using `src/hooks/hook_check.rs` [src/hooks/hook_check.rs:1-38]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Check["Check Agent Hook Status"]
        NL_Warn["Rate-Limited Daily Warning"]
    end

    subgraph "Code Entity Space"
        HookStatus["src/hooks/hook_check.rs:11<br/>HookStatus enum"]
        AgentProbes["src/hooks/hook_check.rs:22<br/>AGENT_PROBES array"]
        CheckAndWarn["src/hooks/hook_check.rs:70<br/>check_and_warn()"]
        WriteMarker["src/hooks/hook_check.rs:92<br/>warn_marker_path()"]
    end

    NL_Check --> HookStatus
    NL_Check --> AgentProbes
    NL_Warn --> CheckAndWarn
    CheckAndWarn --> WriteMarker
```

**Diagram: Natural Language to Code Entity Mapping for Hook Checking**

### Multi-Agent Probing
`AGENT_PROBES` tests configuration states across diverse agents (Claude Code, Cursor, Gemini, OpenCode, Codex, Droid, Trae, Hermes, Pi, Vibe) to suppress redundant missing-hook warnings if any alternative agent hook is active [src/hooks/hook_check.rs:20-38]().

**Sources:** [src/hooks/hook_check.rs:1-114](), [tests/hook_detection_multi_agent_test.rs:1-50]()

---

## `rtk session` Command Implementation

The `rtk session` command scans recent coding session history (JSONL files generated by Claude Code via `ClaudeProvider`) to analyze RTK adoption rates [src/analytics/session_cmd.rs:1-66]().

### Workflow of `session_cmd.rs`
1. **Discovery**: `ClaudeProvider::discover_sessions` locates session transcripts within the last 30 days [src/analytics/session_cmd.rs:63-66]().
2. **Extraction & Splitting**: Extracts raw bash commands and splits command chains (e.g., `cd path && rtk ls`) using `split_command_chain` [src/analytics/session_cmd.rs:41-43]().
3. **Classification**: Evaluates each command part via `is_already_rtk` or `classify_command` to determine if it was covered by RTK [src/analytics/session_cmd.rs:45-47]().
4. **Adoption Summary**: Aggregates totals, computes adoption percentages, renders progress bars (`@` for filled blocks, `.` for empty), and prints a summary table [src/analytics/session_cmd.rs:56-189]().

**Sources:** [src/analytics/session_cmd.rs:1-192]()

---

# Page: Discover Command

# Discover Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/analytics/discover.md](docs/guide/analytics/discover.md)
- [docs/guide/analytics/gain.md](docs/guide/analytics/gain.md)
- [docs/guide/getting-started/installation.md](docs/guide/getting-started/installation.md)
- [docs/guide/getting-started/quick-start.md](docs/guide/getting-started/quick-start.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/guide/resources/telemetry.md](docs/guide/resources/telemetry.md)
- [docs/guide/resources/troubleshooting.md](docs/guide/resources/troubleshooting.md)
- [docs/guide/resources/what-rtk-covers.md](docs/guide/resources/what-rtk-covers.md)
- [src/discover/mod.rs](src/discover/mod.rs)
- [src/discover/provider.rs](src/discover/provider.rs)
- [src/discover/report.rs](src/discover/report.rs)

</details>



## Purpose and Scope

The `rtk discover` command identifies optimization gaps by scanning AI coding session history. It primarily parses JSONL log files from the `~/.claude/projects/` directory, extracts Bash commands executed by the agent, and matches them against RTK's rewrite rules [src/discover/mod.rs:1-15]().

The tool provides a "missed savings" report, quantifying how many tokens could have been saved if the commands had been routed through RTK's filtering system [src/discover/report.rs:124-148](). This is used for auditing the effectiveness of the hook system and identifying new tools that RTK should support [src/discover/report.rs:108-149]().

Sources: [src/discover/mod.rs:1-15](), [src/discover/report.rs:108-149]()

---

## System Architecture

The discovery process follows a pipeline from raw filesystem logs to an aggregated savings report. It bridges the "Natural Language Space" of LLM interactions (stored as tool calls) to the "Code Entity Space" of RTK's classification engine.

### Data Flow: From Session Logs to Savings Report

```mermaid
graph TD
    subgraph "Natural Language Space (Claude Code Logs)"
        JSONL["~/.claude/projects/**/*.jsonl"]
        Provider["ClaudeProvider (SessionProvider)"]
    end

    subgraph "Discovery Engine (src/discover/)"
        Extract["extract_commands()"]
        Split["split_command_chain()"]
        Classify["classify_command()"]
        Bucket["Aggregation Buckets"]
    end

    subgraph "Code Entity Space (RTK Logic)"
        Rules["rules::RULES"]
        Status["report::RtkStatus"]
    end

    JSONL --> Provider
    Provider --> Extract
    Extract -->|"ExtractedCommand"| Split
    Split -->|"Shell Segments"| Classify
    Classify -->|"Classification"| Bucket
    Rules -.->|"Regex Match"| Classify
    Bucket -->|"DiscoverReport"| Output["Text/JSON/CSV Report"]
```

Sources: [src/discover/mod.rs:22-181](), [src/discover/provider.rs:33-44](), [src/discover/registry.rs:17-22]()

---

## Session Provider System

The `SessionProvider` trait abstracts the source of AI sessions [src/discover/provider.rs:33-44](). Currently, `ClaudeProvider` is the primary implementation [src/discover/provider.rs:46]().

### ClaudeProvider Implementation
- **Project Discovery**: Encodes filesystem paths (e.g., `/Users/foo` to `-Users-foo`) to match Claude's directory structure in `~/.claude/projects/` [src/discover/provider.rs:155-172]().
- **Command Extraction**: Scans JSONL files for `tool_use` blocks where `tool == "Bash"` and correlates them with `tool_result` blocks to determine output lengths [src/discover/provider.rs:13-30]().
- **Filtering**: Supports filtering by project path and time window via the `since_days` parameter [src/discover/provider.rs:38-42]().

Sources: [src/discover/provider.rs:33-172]()

---

## Classification Engine

The `classify_command` function maps raw shell strings to RTK capabilities [src/discover/registry.rs:17-19]().

### Classification Logic Flow

```mermaid
graph TB
    Input["Raw Command String"] --> Trim["Trim & Strip Env<br/>(ENV_PREFIX)"]
    Trim --> Norm["strip_absolute_path()<br/>strip_git_global_opts()"]
    Norm --> IgnoreCheck{"In IGNORED_EXACT or<br/>IGNORED_PREFIXES?"}
    
    IgnoreCheck -->|Yes| Ignored["Classification::Ignored"]
    
    IgnoreCheck -->|No| RedirectCheck{"cat/head/tail with<br/>Redirect (> or >>)?"}
    
    RedirectCheck -->|Yes| Unsupported["Classification::Unsupported"]
    
    RedirectCheck -->|No| RegexMatch{"Match against<br/>rules::RULES patterns?"}
    
    RegexMatch -->|Match| Supported["Classification::Supported"]
    RegexMatch -->|No Match| ExtractBase["extract_base_command()"]
    
    ExtractBase --> Unsupported

    subgraph "Code Entities"
        Rules["rules::RtkRule"]
        Status["report::RtkStatus"]
    end

    Supported -.-> Rules
    Supported -.-> Status
```

Sources: [src/discover/registry.rs:17-22](), [src/discover/rules.rs:1-11]()

### Key Data Structures

- **`Classification`**: Enum representing analysis outcome: `Supported`, `Unsupported`, or `Ignored` [src/discover/registry.rs:17-22]().
- **`RtkRule`**: Defines regex `pattern`, the `rtk_cmd` equivalent, and `savings_pct` [src/discover/rules.rs:1-11]().
- **`RtkStatus`**: Support level: `Existing` (handler exists), `Passthrough` (unfiltered), or `NotSupported` [src/discover/report.rs:11-30]().

Sources: [src/discover/registry.rs:17-22](), [src/discover/rules.rs:1-11](), [src/discover/report.rs:11-30]()

---

## Command Processing Logic

### Chain Splitting
Compound commands (e.g., `cmd1 && cmd2`) are broken down using `split_command_chain` [src/discover/mod.rs:17](). This relies on the `lexer` module to identify shell operators and pipes [src/discover/mod.rs:4]().

### Token Estimation
If actual output size is missing from logs, RTK uses `category_avg_tokens` to estimate impact [src/discover/registry.rs:17]().

| Category | Subcommand | Estimated Tokens |
| :--- | :--- | :--- |
| Git | log, diff, show | 200 |
| Cargo | test | 500 |
| Tests | (any) | 800 |
| Build | (any) | 300 |

Sources: [src/discover/registry.rs:17](), [src/discover/mod.rs:17]()

---

## Reporting and Analytics

The `DiscoverReport` struct aggregates findings into a structured report [src/discover/report.rs:108-149]().

### Report Components
- **Missed Savings**: Lists commands RTK handles that were run directly. Calculates `estimated_savings_tokens` based on `savings_pct` [src/discover/report.rs:33-42]().
- **Top Unhandled**: Frequent commands not yet supported [src/discover/report.rs:45-50]().
- **Bypass Detection**: Detects `RTK_DISABLED=1` usage via `strip_disabled_prefix_for_analytics` and `prefix_contains_rtk_disabled` [src/discover/mod.rs:18](), [src/discover/mod.rs:24]().
- **Agent Integration Status**: Detects if hooks are installed for Cursor, Hermes, or Copilot via `AgentIntegrationStatus::detect()` [src/discover/report.rs:52-94]().

### Integration Hook Validation
RTK checks for active hooks to ensure sessions are being captured correctly. For Claude Code, it verifies if `rtk-rewrite.sh` is registered in `settings.json`. For Cursor, it checks for the existence of `rtk-rewrite.sh` in the `.cursor/hooks/` directory [src/discover/report.rs:71-77](). Copilot hooks are checked in the project's `.github/hooks/` directory [src/discover/report.rs:88-93]().

Sources: [src/discover/report.rs:108-149](), [src/discover/report.rs:33-42](), [src/discover/report.rs:45-50](), [src/discover/mod.rs:18](), [src/discover/mod.rs:24](), [src/discover/report.rs:52-94](), [src/discover/report.rs:71-77](), [src/discover/report.rs:88-93]()

---

## Implementation Details

### Registry and Rules
`src/discover/rules.rs` contains the master list of regex patterns and `RtkRule` definitions [src/discover/rules.rs:1-11]().
- **Git**: Patterns for `status`, `log`, `diff`, etc.
- **Package Managers**: Support for `pnpm`, `npm`, and `npx`.
- **Build/Lint**: Support for `tsc`, `eslint`, `biome`, and `prettier`.

### Env Prefix Handling
The `ENV_PREFIX` regex strips environment variable assignments, `sudo`, and `env` from the front of commands. This allows the classifier to see the underlying command even when prefixed with `FOO="bar" sudo ...`.

Sources: [src/discover/rules.rs:1-11]()

---

# Page: Learn and Audit

# Learn and Audit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/AUDIT_GUIDE.md](docs/usage/AUDIT_GUIDE.md)

</details>



This page documents the `rtk learn` command, which provides audit and tracking validation capabilities by analyzing repeated CLI mistakes in coding sessions and suggesting corrections. Unlike the analytics-focused `rtk gain`, `rtk learn` focuses on improving the "human-in-the-loop" experience by identifying command patterns that lead to errors.

## Purpose and Scope

The `rtk learn` command scans AI coding sessions (specifically Claude Code) to detect sequences where an LLM or user makes a CLI mistake (e.g., a typo or wrong flag) and immediately corrects it in the next turn.

**Key Capabilities**:
- **Error Detection**: Matches CLI output against known error patterns such as Unknown Flag, Command Not Found, or Wrong Path [src/learn/detector.rs:6-15](), [src/learn/detector.rs:51-76]().
- **Correction Pairing**: Identifies "Wrong → Right" command pairs within a chronological scan of session history [src/learn/mod.rs:68-68](), [src/learn/detector.rs:222-245]().
- **Rule Generation**: Aggregates repeated corrections into markdown rules for AI agents, specifically targeting `.claude/rules/cli-corrections.md` [src/learn/mod.rs:112-117]().
- **Validation**: Filters results based on confidence scores and occurrence thresholds to ensure high-quality suggestions [src/learn/mod.rs:78-89]().

Sources: [src/learn/mod.rs:1-19](), [src/learn/detector.rs:6-15](), [src/learn/detector.rs:51-76]()

---

## Architecture and Data Flow

The `learn` command leverages the same session provider infrastructure as the `discover` command but applies a specialized heuristic engine to identify error-correction cycles.

### Logic Pipeline

The following diagram illustrates the flow from raw session files to generated correction rules.

**Diagram: Learn Command Processing Pipeline**
```mermaid
graph TD
    Provider[ClaudeProvider] --> Sessions[JSONL Session Files]
    Sessions --> Extractor[extract_commands]
    Extractor --> CmdList[Vec<CommandExecution>]
    
    subgraph DetectorEngine[src/learn/detector.rs]
        CmdList --> Scan[Chronological Scan]
        Scan --> ErrCheck[is_command_error]
        ErrCheck --> Classify[classify_error]
        Classify --> PairFinder[find_corrections]
    end
    
    PairFinder --> Dedupe[deduplicate_corrections]
    Dedupe --> Output[Report / Rules File]
```

Sources: [src/learn/mod.rs:36-68](), [src/learn/detector.rs:85-104](), [src/learn/detector.rs:222-245](), [src/learn/mod.rs:6-9]()

### Natural Language to Code Entity Mapping

The following diagram maps the conceptual "Correction" logic to specific code structures used during the analysis phase, bridging Natural Language Space to Code Entity Space.

**Diagram: Error Correction Entity Mapping**
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        Mistake["git commit --ammend"]
        Correction["git commit --amend"]
        ErrorMsg["error: unexpected argument"]
    end

    subgraph CodeEntitySpace[src/learn/detector.rs]
        Mistake --- WrongCmd[CorrectionPair.wrong_command]
        Correction --- RightCmd[CorrectionPair.right_command]
        ErrorMsg --- ET[ErrorType::UnknownFlag]
        
        Logic[find_corrections] --> Pair[struct CorrectionPair]
        Pair --> Rule[struct CorrectionRule]
    end
```

Sources: [src/learn/detector.rs:6-49](), [src/learn/detector.rs:33-39](), [src/learn/detector.rs:222-222]()

---

## Detection Logic

### Error Classification
RTK categorizes CLI failures into several distinct types using regex-based pattern matching defined in `LazyLock` blocks [src/learn/detector.rs:51-76]():

| Error Type | Description | Code Identifier |
| :--- | :--- | :--- |
| **Unknown Flag** | Passing an unsupported argument | `ErrorType::UnknownFlag` [src/learn/detector.rs:8-8]() |
| **Command Not Found** | Binary missing from PATH | `ErrorType::CommandNotFound` [src/learn/detector.rs:9-9]() |
| **Missing Arg** | Required parameter omitted | `ErrorType::MissingArg` [src/learn/detector.rs:13-13]() |
| **Permission Denied** | Access rights issues | `ErrorType::PermissionDenied` [src/learn/detector.rs:14-14]() |
| **Wrong Path** | File or directory not found | `ErrorType::WrongPath` [src/learn/detector.rs:12-12]() |

Sources: [src/learn/detector.rs:6-30](), [src/learn/detector.rs:51-76](), [src/learn/detector.rs:106-120]()

### Detection Algorithm
The process follows a multi-step chronological scan:
1. **Extraction**: All commands are extracted from JSONL sessions via `ClaudeProvider` [src/learn/mod.rs:43-62]().
2. **Pairing**: The system looks for fail-then-succeed pairs within a `CORRECTION_WINDOW` (default 3) where both commands share the same base command [src/learn/detector.rs:129-129](), [src/learn/detector.rs:154-188]().
3. **Classification**: Regex patterns (e.g., `UNKNOWN_FLAG_RE`) are applied to determine the `ErrorType` [src/learn/detector.rs:51-76](), [src/learn/detector.rs:106-120]().
4. **Scoring**: Confidence scores are assigned based on Jaccard similarity of arguments and error clarity via `command_similarity` [src/learn/detector.rs:154-188]().
5. **Deduplication**: Identical `wrong_pattern` → `right_pattern` transitions are merged into a single `CorrectionRule` via `deduplicate_corrections` [src/learn/mod.rs:85-85]().

The algorithm also excludes "TDD cycle errors" (compilation failures or test results) to focus strictly on CLI syntax/usage mistakes [src/learn/detector.rs:191-205](). It also ignores exploration steps that differ only by path [src/learn/detector.rs:208-220]().

Sources: [src/learn/mod.rs:68-89](), [src/learn/detector.rs:129-188](), [src/learn/detector.rs:191-220](), [src/learn/detector.rs:222-245]()

---

## Implementation Details

### Key Data Structures

#### `CorrectionRule`
This structure represents a finalized suggestion for the user. It tracks the pattern of the mistake, the correct alternative, and metadata about its frequency [src/learn/detector.rs:42-49]().

#### `CommandExecution`
A representation of a command's result used for correction detection, including the command string, error status, and output content [src/learn/detector.rs:123-127]().

### Report Generation
The `report.rs` module handles two primary output modes:

1. **Console Report**: Formats a summary for terminal display via `format_console_report`, showing rules, occurrence counts (e.g., `[3x]`), and the specific error snippet encountered [src/learn/report.rs:9-52]().
2. **Markdown Rules**: Generates or updates a rules file via `write_rules_file`. It groups suggestions by the base command (e.g., "Git commit", "Gh pr") and sorts them alphabetically [src/learn/report.rs:54-110]().

**Diagram: Rule File Generation Flow**
```mermaid
graph TB
    Rules["rules: Vec<CorrectionRule>"] --> Group["Group by base_command"]
    Group --> Sort["Sort Base Commands Alphabetically"]
    Sort --> Write["fs::write(path, content)"]
    
    subgraph MarkdownFormatting[src/learn/report.rs]
        Header["## Capitalized Base Command"]
        Item["- Use 'right' not 'wrong' (seen Nx)"]
    end
    Write --- Header
    Write --- Item
```

Sources: [src/learn/report.rs:54-110](), [src/learn/report.rs:134-161]()

---

## Usage and Configuration

The command supports several flags to tune the sensitivity of the learning engine [src/learn/mod.rs:11-19]():

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--all` | Scan all sessions across all projects | `false` [src/learn/mod.rs:23-24]() |
| `--since <DAYS>` | Number of days of history to analyze | `30` [src/learn/mod.rs:14-14]() |
| `--min-confidence <F>` | Threshold for similarity/certainty (0.0-1.0) | `0.6` [src/learn/mod.rs:17-17]() |
| `--min-occurrences <N>` | Min times a mistake must repeat to be a rule | `1` [src/learn/mod.rs:18-18]() |
| `--write-rules` | Automatically write to `.claude/rules/cli-corrections.md` | `false` [src/learn/mod.rs:112-117]() |
| `--format <json|text>` | Output format for the report | `text` [src/learn/mod.rs:91-118]() |

Sources: [src/learn/mod.rs:11-33](), [src/learn/mod.rs:91-118]()

### Example Output
When corrections are found, the console report provides a clear "Wrong → Right" mapping:

```text
RTK Learn -- 2 rules from 4 corrections (10 sessions, 30 days)

[3x] git commit --ammend  →  git commit --amend
     Error: error: unexpected argument '--ammend'
     gh pr edit -t  →  gh pr edit --title
     Error: unknown flag: -t
```

Sources: [src/learn/report.rs:134-161]()

---

## Integration with Tracking
While `rtk learn` primarily scans `ClaudeProvider` session logs [src/learn/mod.rs:20](), it serves as a qualitative validator for the quantitative data tracked in the core SQLite database. By analyzing the `output_content` extracted from sessions [src/learn/mod.rs:54-62](), it provides a behavioral feedback loop that identifies "invisible" costs—token waste caused by repeated CLI errors and subsequent re-runs.

The system specifically filters out "user rejections" (e.g., operation cancelled by user) via `USER_REJECTION_RE` to ensure only technical CLI mistakes are learned [src/learn/detector.rs:78-82](), [src/learn/detector.rs:85-94]().

Sources: [src/learn/mod.rs:43-62](), [src/learn/detector.rs:78-82](), [src/learn/detector.rs:85-104]()

---

## Audit Guide

The `rtk gain` command provides comprehensive analytics for tracking token savings across time periods, serving as the primary tool for auditing RTK's impact.

### Overview
The `rtk gain` command offers various views and export formats to analyze token savings.
- **Database Location**: `~/.local/share/rtk/history.db`
- **Retention Policy**: 90 days
- **Scope**: Global across all projects, worktrees, and Claude sessions

Sources: [docs/usage/AUDIT_GUIDE.md:9-11]()

### Quick Reference
```bash
# Default summary view
rtk gain

# Temporal breakdowns
rtk gain --daily          # All days since tracking started
rtk gain --weekly         # Aggregated by week
rtk gain --monthly        # Aggregated by month
rtk gain --all            # Show all breakdowns at once

# Export formats
rtk gain --all --format json > savings.json
rtk gain --all --format csv > savings.csv

# Combined flags
rtk gain --graph --history --quota    # Classic view with extras
rtk gain --daily --weekly --monthly   # Multiple breakdowns

# Reset all tracking data
rtk gain --reset          # prompts [y/N] before deleting
rtk gain --reset --yes    # skip prompt (CI/scripts)
```

Sources: [docs/usage/AUDIT_GUIDE.md:15-36]()

### Command Options

#### Temporal Flags

| Flag | Description | Output |
|------|-------------|--------|
| `--daily` | Day-by-day breakdown | All days with full metrics |
| `--weekly` | Week-by-week breakdown | Aggregated by Sunday-Saturday weeks |
| `--monthly` | Month-by-month breakdown | Aggregated by calendar month |
| `--all` | All time breakdowns | Daily + Weekly + Monthly combined |

Sources: [docs/usage/AUDIT_GUIDE.md:41-47]()

#### Classic Flags (still available)

| Flag | Description |
|------|-------------|
| `--graph` | ASCII graph of last 30 days |
| `--history` | Recent 10 commands |
| `--quota` | Monthly quota analysis (Pro/5x/20x tiers) |
| `--tier <TIER>` | Quota tier: pro, 5x, 20x (default: 20x) |

Sources: [docs/usage/AUDIT_GUIDE.md:50-56]()

#### Reset Flag

| Flag | Description |
|------|-------------|
| `--reset` | Permanently delete all tracking data (commands + parse failures) |
| `--yes` | Skip the confirmation prompt (for CI/scripts) |

> **Warning**: `--reset` is irreversible. It clears both the `commands` and `parse_failures` tables atomically. A `[y/N]` confirmation prompt is shown by default. In non-interactive environments (piped stdin), it defaults to `N` unless `--yes` is passed.

Sources: [docs/usage/AUDIT_GUIDE.md:59-66]()

#### Export Formats

| Format | Flag | Use Case |
|--------|------|----------|
| `text` | `--format text` (default) | Terminal display |
| `json` | `--format json` | Programmatic analysis, APIs |
| `csv` | `--format csv` | Excel, data analysis, plotting |

Sources: [docs/usage/AUDIT_GUIDE.md:69-75]()

### Output Examples

#### Daily Breakdown
```
📅 Daily Breakdown (3 days)
════════════════════════════════════════════════════════════════
Date            Cmds      Input     Output      Saved   Save%
────────────────────────────────────────────────────────────────
2026-01-28        89     380.9K      26.7K     355.8K   93.4%
2026-01-29       102     894.5K      32.4K     863.7K   96.6%
2026-01-30         5        749         55        694   92.7%
────────────────────────────────────────────────────────────────
TOTAL            196       1.3M      59.2K       1.2M   95.6%
```

**Metrics explained:**
- **Cmds**: Number of rtk commands executed
- **Input**: Estimated tokens from raw command output
- **Output**: Actual tokens after rtk filtering
- **Saved**: Input - Output (tokens prevented from reaching LLM)
- **Save%**: Percentage reduction (Saved / Input × 100)

Sources: [docs/usage/AUDIT_GUIDE.md:79-97]()

#### Weekly Breakdown
```
📊 Weekly Breakdown (1 weeks)
════════════════════════════════════════════════════════════════════════
Week                      Cmds      Input     Output      Saved   Save%
────────────────────────────────────────────────────────────────────────
01-26 → 02-01              196       1.3M      59.2K       1.2M   95.6%
────────────────────────────────────────────────────────────────────────
TOTAL                      196       1.3M      59.2K       1.2M   95.6%
```

**Week definition**: Sunday to Saturday (ISO week starting Sunday at 00:00)

Sources: [docs/usage/AUDIT_GUIDE.md:100-111]()

#### Monthly Breakdown
```
📆 Monthly Breakdown (1 months)
════════════════════════════════════════════════════════════════
Month         Cmds      Input     Output      Saved   Save%
────────────────────────────────────────────────────────────────
2026-01        196       1.3M      59.2K       1.2M   95.6%
────────────────────────────────────────────────────────────────
TOTAL          196       1.3M      59.2K       1.2M   95.6%
```

**Month format**: YYYY-MM (calendar month)

Sources: [docs/usage/AUDIT_GUIDE.md:114-125]()

#### JSON Export
```json
{
  "summary": {
    "total_commands": 196,
    "total_input": 1276098,
    "total_output": 59244,
    "total_saved": 1220217,
    "avg_savings_pct": 95.62
  },
  "daily": [
    {
      "date": "2026-01-28",
      "commands": 89,
      "input_tokens": 380894,
      "output_tokens": 26744,
      "saved_tokens": 355779,
      "savings_pct": 93.41
    }
  ],
  "weekly": [...],
  "monthly": [...]
}
```

**Use cases:**
- API integration
- Custom dashboards
- Automated reporting
- Data pipeline ingestion

Sources: [docs/usage/AUDIT_GUIDE.md:128-157]()

#### CSV Export
```csv
# Daily Data
date,commands,input_tokens,output_tokens,saved_tokens,savings_pct
2026-01-28,89,380894,26744,355779,93.41
2026-01-29,102,894455,32445,863744,96.57

# Weekly Data
week_start,week_end,commands,input_tokens,output_tokens,saved_tokens,savings_pct
2026-01-26,2026-02-01,196,1276098,59244,1220217,95.62

# Monthly Data
month,commands,input_tokens,output_tokens,saved_tokens,savings_pct
2026-01,196,1276098,59244,1220217,95.62
```

**Use cases:**
- Excel analysis
- Python/R data science
- Google Sheets dashboards
- Matplotlib/seaborn plotting

Sources: [docs/usage/AUDIT_GUIDE.md:160-179]()

### Analysis Workflows

#### Weekly Progress Tracking
```bash
# Generate weekly report every Monday
rtk gain --weekly --format csv > reports/week-$(date +%Y-%W).csv

# Compare this week vs last week
rtk gain --weekly | tail -3
```

Sources: [docs/usage/AUDIT_GUIDE.md:182-189]()

#### Monthly Cost Analysis
```bash
# Export monthly data for budget review
rtk gain --monthly --format json | jq '.monthly[] |
  {month, saved_tokens, quota_pct: (.saved_tokens / 6000000 * 100)}'
```

Sources: [docs/usage/AUDIT_GUIDE.md:192-199]()

#### Data Science Analysis
```python
import pandas as pd
import subprocess

# Get CSV data
result = subprocess.run(['rtk', 'gain', '--all', '--format', 'csv'],
                       capture_output=True, text=True)

# Parse daily data
lines = result.stdout.split('\n')
daily_start = lines.index('# Daily Data') + 2
daily_end = lines.index('', daily_start)
daily_df = pd.read_csv(pd.StringIO('\n'.join(lines[daily_start:daily_end])))

# Plot savings trend
daily_df['date'] = pd.to_datetime(daily_df['date'])
```

Sources: [docs/usage/AUDIT_GUIDE.md:202-218]()

### Hook Warning Behavior

The `rtk gain` command also includes logic to warn users about missing or outdated hooks, which are crucial for RTK's token-saving functionality. This warning is designed to be a "once-a-day nudge" to avoid excessive notifications [tests/hook_warning_scope_test.rs:1-4]().

- **Warning Conditions**:
    - A missing hook (no hook installed but `.claude` directory exists) [src/analytics/gain.rs:21-28]().
    - An outdated hook (an older version of the hook script is detected) [src/analytics/gain.rs:29-35]().
- **Suppression**: The warning can be suppressed via configuration (`hooks.suppress_hook_warning = true`) or environment variable (`RTK_SUPPRESS_HOOK_WARNING`) [tests/hook_warning_scope_test.rs:98-143]().
- **Scope**: The warning appears on all text-based `rtk gain` views (default, `--daily`, `--weekly`, `--monthly`, `--all`) and on the empty-database report [tests/gain_hook_warning_test.rs:102-145]().
- **Exclusions**:
    - JSON/CSV exports are warning-free [tests/gain_hook_warning_test.rs:149-173]().
    - If no `.claude` directory is found, the warning is not applicable and remains silent [tests/gain_hook_warning_test.rs:176-185]().
    - Commands that report hook state (e.g., `rtk init -g`, `rtk verify`) do not trigger the daily reminder to avoid redundancy and "burning" the daily marker [tests/hook_warning_scope_test.rs:53-67]().

Sources: [src/analytics/gain.rs:15-38](), [tests/hook_warning_scope_test.rs:1-178](), [tests/gain_hook_warning_test.rs:1-208]()

### Recall Store Auditing

The `rtk recall` command allows users to retrieve full command outputs that were truncated or filtered by RTK. This is particularly useful for auditing the original output of commands.

- **Recovery Modes**: RTK supports `Sqlite` (default and recommended) and `Tee` (legacy file-based) recovery modes [src/core/retriever.rs:25-32]().
- **Sqlite Store**: Stores command outputs in a SQLite database, identified by a content hash [src/core/retriever.rs:11-12](), [src/core/retriever.rs:87-95]().
- **Tee Store (Legacy)**: Stores outputs as `.log` files in a designated directory [src/core/tee_file.rs:111-112]().
- **Migration Notice**: If legacy tee files are detected while `Sqlite` mode is active, a notice is displayed to inform the user about the migration and how to revert if desired [src/core/tee_file.rs:63-74](), [src/core/tee_file.rs:76-78]().
- **Retrieval**: Outputs can be retrieved using `rtk recall <hash>` [src/core/tee.rs:23-24]().
- **Stats**: `rtk gain --recalls` shows statistics about recalled items [src/analytics/gain.rs:58-60]().

Sources: [src/core/retriever.rs:1-1518](), [src/core/tee.rs:1-189](), [src/core/tee_file.rs:1-454](), [src/analytics/gain.rs:58-60]()

---

# Page: Economics Analysis

# Economics Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/TRACKING.md](docs/usage/TRACKING.md)
- [src/analytics/cc_economics.rs](src/analytics/cc_economics.rs)
- [src/analytics/ccusage.rs](src/analytics/ccusage.rs)
- [src/core/display_helpers.rs](src/core/display_helpers.rs)
- [tests/cc_economics_weekly_test.rs](tests/cc_economics_weekly_test.rs)
- [tests/fixtures/ccusage_weekly_focused_v20_snapshot.json](tests/fixtures/ccusage_weekly_focused_v20_snapshot.json)
- [tests/fixtures/ccusage_weekly_provenance.md](tests/fixtures/ccusage_weekly_provenance.md)
- [tests/fixtures/ccusage_weekly_root_v20_synthetic.json](tests/fixtures/ccusage_weekly_root_v20_synthetic.json)

</details>



**Purpose**: Detail the `rtk cc-economics` command implementation in [src/analytics/cc_economics.rs](), which integrates Claude Code API spending data from the `ccusage` utility with RTK token savings to provide cost/benefit analysis using weighted cost-per-token models.

For basic token tracking mechanics, see **Token Tracking Database (6.1)**. For simple savings reports without cost analysis, see **Gain Command (6.2)**.

---

## Overview

The economics analysis system provides a dual-metric reporting framework that correlates Claude Code usage with RTK optimization performance. It bridges two independent data domains:

| Data Source | Provider | Metrics |
|-------------|----------|---------|
| **Spending** | `ccusage` npm package | Claude API costs, input/output tokens, cache tokens |
| **Savings** | RTK Tracking Database | Tokens saved, command count, savings percentage |

The system supports three temporal granularities (daily, weekly, monthly) and three output formats (text, JSON, CSV). The primary financial metric is **weighted input CPT** (cost-per-token), derived from Anthropic's API pricing ratios to accurately value the specific tokens RTK prevents from being sent.

Sources: [src/analytics/cc_economics.rs:1-25](), [src/analytics/ccusage.rs:1-48]()

---

## System Architecture

The following diagram illustrates the flow from raw data sources through the merge layer to the final economic reports.

### Data Flow and Entity Mapping

```mermaid
graph TB
    subgraph "CommandEntry"
        CLI["rtk cc-economics --daily --weekly --monthly --format json csv text"]
    end
    
    subgraph "LogicLayer"
        Run["run()"]
        Router["Route to display or export"]
        
        Run --> Router
    end
    
    subgraph "DataAcquisition"
        CCUsage["ccusage::fetch()"]
        RTKTracker["Tracker::new()"]
        
        CCUsageNPM["ccusage npm binary"]
        RTKDB["history.db commands table"]
        
        CCUsage --> CCUsageNPM
        RTKTracker --> RTKDB
    end
    
    subgraph "MergeLayer"
        MergeDaily["merge_daily()"]
        MergeWeekly["merge_weekly()"]
        MergeMonthly["merge_monthly()"]
        
        HashMap["HashMap<String, PeriodEconomics>"]
    end
    
    subgraph "EconomicComputation"
        ComputeWeighted["compute_weighted_metrics()"]
        ComputeDual["compute_dual_metrics()"]
        ComputeTotals["compute_totals()"]
    end
    
    subgraph "OutputGenerators"
        DisplayText["display_text()"]
        ExportJSON["export_json()"]
        ExportCSV["export_csv()"]
    end
    
    CLI --> Run
    Router --> CCUsage
    Router --> RTKTracker
    
    CCUsage --> MergeDaily
    CCUsage --> MergeWeekly
    CCUsage --> MergeMonthly
    
    RTKTracker --> MergeDaily
    RTKTracker --> MergeWeekly
    RTKTracker --> MergeMonthly
    
    MergeDaily --> HashMap
    MergeWeekly --> HashMap
    MergeMonthly --> HashMap
    
    HashMap --> ComputeWeighted
    HashMap --> ComputeDual
    
    ComputeWeighted --> ComputeTotals
    ComputeTotals --> DisplayText
    ComputeTotals --> ExportJSON
    ComputeTotals --> ExportCSV
```

Sources: [src/analytics/cc_economics.rs:180-210](), [src/analytics/ccusage.rs:131-197]()

---

## Claude Code Usage Integration (`ccusage.rs`)

The [src/analytics/ccusage.rs]() module acts as a bridge to the `@anthropics/claude-code-usage` (ccusage) utility. It handles the discovery of the binary and the parsing of its JSON output into `CcusageMetrics` [src/analytics/ccusage.rs:18-32]().

### Command Resolution Logic
The system attempts to locate the `ccusage` binary in the following order:
1.  **Direct Execution**: Checks if `ccusage` is in the system `PATH` using `binary_exists()` which calls `tool_exists("ccusage")` [src/analytics/ccusage.rs:96-98]().
2.  **npx Fallback**: If not found, it attempts to run `npx --yes ccusage` via `build_command()` [src/analytics/ccusage.rs:101-124]().

### Data Fetching
The `fetch(granularity: Granularity)` function [src/analytics/ccusage.rs:131-197]() executes the command with the `--json` flag and a `--since 20250101` constraint to capture history [src/analytics/ccusage.rs:146-149]().

Sources: [src/analytics/ccusage.rs:96-124](), [src/analytics/ccusage.rs:131-197]()

---

## Cost-Per-Token Models

The system computes three CPT (Cost-Per-Token) models. RTK emphasizes the **Weighted Input CPT** as the only accurate way to value saved tokens.

### Weighted Input CPT (Primary)

This model reverse-engineers the effective cost of an input token by applying Anthropic's pricing ratios to the total bill. Since RTK saves tokens that *would have been* input tokens, they must be valued at the input rate, not a blended average.

| Token Type | Weight Multiplier | Constant |
|------------|------------------|----------|
| Input | 1.0× | (Baseline) |
| Output | 5.0× | `WEIGHT_OUTPUT = 5.0` [src/analytics/cc_economics.rs:19]() |
| Cache write | 1.25× | `WEIGHT_CACHE_CREATE = 1.25` [src/analytics/cc_economics.rs:20]() |
| Cache read | 0.1× | `WEIGHT_CACHE_READ = 0.1` [src/analytics/cc_economics.rs:21]() |

**Calculation**:
1. `weighted_units = input + (5.0 * output) + (1.25 * cache_create) + (0.1 * cache_read)` [src/analytics/cc_economics.rs:124-127]()
2. `input_cpt = cost / weighted_units` [src/analytics/cc_economics.rs:130]()
3. `savings = saved * input_cpt` [src/analytics/cc_economics.rs:131]()

Sources: [src/analytics/cc_economics.rs:15-22](), [src/analytics/cc_economics.rs:113-137]()

---

## Implementation Details

### Period Alignment and Data Merging

RTK and Claude Code use different temporal standards. Claude Code (via `ccusage`) uses ISO weeks (Monday start), while RTK's internal tracking historically used Saturday-start weeks.

The merge functions align these datasets into a unified `HashMap` structure.

```mermaid
graph LR
    subgraph "AlignmentStrategy"
        RTK_Data["DayStats WeekStats MonthStats"]
        CC_Data["CcusagePeriod"]
        
        KeyMatch["Key Alignment by Date/Week/Month"]
        
        RTK_Data --> KeyMatch
        CC_Data --> KeyMatch
        
        KeyMatch --> Final["PeriodEconomics Object"]
    end
```

Sources: [src/analytics/cc_economics.rs:11-14](), [src/analytics/ccusage.rs:35-39]()

### The PeriodEconomics Struct

The `PeriodEconomics` struct is the central data entity for analysis. It aggregates data from both sources before running economic calculations [src/analytics/cc_economics.rs:25-50]().

| Field | Description | Source |
|-------|-------------|--------|
| `label` | Date/Week/Month identifier | [src/analytics/cc_economics.rs:27]() |
| `cc_cost` | Actual API spend in USD | [src/analytics/cc_economics.rs:29]() |
| `cc_input_tokens` | Actual input tokens sent | [src/analytics/cc_economics.rs:33]() |
| `rtk_saved_tokens` | Tokens prevented by RTK | [src/analytics/cc_economics.rs:39]() |
| `weighted_input_cpt` | Calculated cost per input token | [src/analytics/cc_economics.rs:42]() |
| `savings_weighted` | Calculated USD saved | [src/analytics/cc_economics.rs:43]() |

Sources: [src/analytics/cc_economics.rs:25-50](), [src/analytics/cc_economics.rs:51-111]()

---

## Output and Export

### Summary Dashboard
The default `rtk cc-economics` view provides a high-level summary. It aggregates across all periods and displays a dashboard with metrics like actual cost, cost avoided, and net savings.

Sources: [src/analytics/cc_economics.rs:160-178](), [src/analytics/cc_economics.rs:182-183]()

### Structured Export
For external analysis, the system provides JSON and CSV exporters via command-line flags.

*   **JSON**: Full hierarchical structure including daily, weekly, and monthly arrays [src/analytics/cc_economics.rs:8-10]().
*   **CSV**: Flat tabular format with columns covering raw metrics and calculated economic values [src/analytics/cc_economics.rs:8-10]().

Sources: [src/analytics/cc_economics.rs:8-10](), [tests/cc_economics_weekly_test.rs:18-18]()

---

# Page: Telemetry System

# Telemetry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TELEMETRY.md](docs/TELEMETRY.md)
- [src/core/telemetry.rs](src/core/telemetry.rs)
- [src/core/telemetry_cmd.rs](src/core/telemetry_cmd.rs)
- [src/core/tracking.rs](src/core/tracking.rs)
- [src/core/utils.rs](src/core/utils.rs)
- [src/hooks/integrity.rs](src/hooks/integrity.rs)

</details>



## Overview

RTK includes an anonymous telemetry system implemented in `[src/core/telemetry.rs:1-2]()` that collects aggregated usage statistics to inform development priorities. The system is built with privacy-first principles: data is anonymized via salted device hashing, collection requires explicit opt-in consent (GDPR compliant), and transmission is "fire-and-forget" using a background thread with a strict 2-second timeout `[src/core/telemetry.rs:160-166]()`.

Telemetry pings occur at most once every 23 hours (defined by `PING_INTERVAL_SECS` in `[src/core/telemetry.rs:18-18]()`) and include aggregate metrics such as command counts, ecosystem distribution, and token savings. No command outputs, file contents, secrets, or personally identifiable information (PII) are ever transmitted.

Sources: [src/core/telemetry.rs:1-19](), [docs/TELEMETRY.md:1-4]()

---

## System Architecture

The telemetry system is integrated into the core execution lifecycle. It queries the local tracking SQLite database via the `Tracker` struct (`[src/core/tracking.rs:98-100]()`) to generate high-level aggregates before attempting an asynchronous transmission.

### Telemetry Logic Flow

The following diagram illustrates the gatekeeping logic within `maybe_ping` and the subsequent background execution in `send_ping`.

```mermaid
graph TD
    subgraph "Core Execution [src/core/telemetry.rs]"
        Start["maybe_ping()"]
    end

    subgraph "Privacy & Policy Checks"
        CheckURL["endpoint_url()"]
        CheckEnv["telemetry_disabled_by_env()"]
        CheckConsent["cfg.telemetry.consent_given"]
        CheckEnabled["cfg.telemetry.enabled"]
        CheckInterval["Elapsed time < PING_INTERVAL_SECS"]
    end

    subgraph "Data Preparation"
        Touch["touch_marker()"]
        Spawn["std::thread::spawn()"]
        GetStats["tracking::Tracker::new()"]
        Hash["generate_device_hash()"]
    end

    subgraph "External Transmission [ureq]"
        Ureq["ureq::post()"]
        Timeout["timeout(2s)"]
        Endpoint["Telemetry Server"]
    end

    Start --> CheckURL
    CheckURL -- "None" --> Exit["Silent Exit"]
    CheckURL -- "Some" --> CheckEnv
    CheckEnv -- "True" --> Exit
    CheckEnv -- "False" --> LoadConfig["config::Config::load()"]
    LoadConfig --> CheckConsent
    CheckConsent -- "None / Some(false)" --> Exit
    CheckConsent -- "Some(true)" --> CheckEnabled
    CheckEnabled -- "False" --> Exit
    CheckEnabled -- "True" --> CheckInterval
    
    CheckInterval -- "True" --> Exit
    CheckInterval -- "False" --> Touch
    
    Touch --> Spawn
    Spawn --> GetStats
    Spawn --> Hash
    GetStats --> Ureq
    Hash --> Ureq
    Ureq --> Timeout
    Timeout --> Endpoint
```

**Key Code Entities:**

| Entity | Role | Location |
| :--- | :--- | :--- |
| `maybe_ping` | Entry point for telemetry logic; handles gatekeeping (URL check, Env check, Consent check, and Interval check). | `[src/core/telemetry.rs:33-78]()` |
| `send_ping` | Constructs the JSON payload using `serde_json::json!` and performs the HTTP POST via `ureq`. | `[src/core/telemetry.rs:80-169]()` |
| `get_stats` | Interfaces with `tracking::Tracker` to pull 24h aggregates and total savings. | `[src/core/telemetry.rs:88-94]()` |
| `get_enriched_stats` | Pulls advanced metrics like ecosystem mix, adoption signals, and quality gaps. | `[src/core/telemetry.rs:95-115]()` |
| `generate_device_hash` | Generates a SHA-256 hash of a local salt to identify unique installs anonymously. | `[src/core/telemetry.rs:171-176]()` |
| `endpoint_url` | Single source of truth for compiled telemetry endpoint resolution. | `[src/core/telemetry.rs:27-29]()` |

Sources: [src/core/telemetry.rs:27-78](), [src/core/telemetry.rs:80-169](), [src/core/telemetry.rs:171-176]()

---

## Data Privacy and Safeguards

RTK employs several safeguards to ensure user privacy while collecting actionable development data.

### Anonymous Device Hashing
Instead of sending raw hostnames or usernames, RTK generates a unique `device_hash`. This hash is derived solely from a local random salt managed by `get_or_create_salt()` (`[src/core/telemetry.rs:178-184]()`).

```mermaid
graph LR
    SaltFile["salt_file_path()"] --> GetSalt["get_or_create_salt()"]
    GetSalt --> Hasher["Sha256::new()"]
    Hasher --> Result["generate_device_hash()"]
```

1. **Local Salt**: A random salt is generated and stored in a path determined by `salt_file_path()` with restricted permissions on first run.
2. **Deterministic Hashing**: The hash is a SHA-256 sum of the salt string computed via `Sha256` (`[src/core/telemetry.rs:171-176]()`).
3. **Privacy**: Because the salt is unique per machine and never leaves the local filesystem, the `device_hash` cannot be reversed by the server.

### Data Minimization
The telemetry payload is strictly limited to metadata and aggregates `[src/core/telemetry.rs:117-156]()`. No raw command strings, file paths, or environment variables are included `[docs/TELEMETRY.md:111-120]()`.

Sources: [src/core/telemetry.rs:117-176](), [docs/TELEMETRY.md:111-120]()

---

## Implementation Details

### Transmission Mechanism
Telemetry is designed as a "fire-and-forget" system. It uses a background thread to ensure that network latency never impacts CLI performance `[src/core/telemetry.rs:74-77]()`.

- **Background Threading**: `std::thread::spawn` offloads the network request (`[src/core/telemetry.rs:75-77]()`).
- **Timeout**: The `ureq` client enforces a strict 2-second timeout (`[src/core/telemetry.rs:165-166]()`).
- **Silent Failure**: Errors in the background thread are ignored (`[src/core/telemetry.rs:76-76]()`).
- **Marker File**: A marker file checked via `telemetry_marker_path()` prevents duplicate pings within the 23-hour window (`[src/core/telemetry.rs:62-72]()`).

### User Control and GDPR
RTK provides the `rtk telemetry` subcommand family to manage data collection (`[src/core/telemetry_cmd.rs:73-79]()`).

```mermaid
graph TD
    User["User Input"] --> RtkTelemetry["rtk telemetry <subcommand>"]

    subgraph "Telemetry Subcommands [src/core/telemetry_cmd.rs]"
        Status["TelemetrySubcommand::Status"]
        Enable["TelemetrySubcommand::Enable"]
        Disable["TelemetrySubcommand::Disable"]
        Forget["TelemetrySubcommand::Forget"]
    end

    RtkTelemetry --> Status
    RtkTelemetry --> Enable
    RtkTelemetry --> Disable
    RtkTelemetry --> Forget

    Status --> DisplayStatus["run_status()"]
    Enable --> PromptConsent["run_enable()"]
    Disable --> SaveConsentFalse["run_disable()"]
    Forget --> DeleteLocalData["run_forget()"]

    DisplayStatus --> ConsoleOutput["Console Output"]
    PromptConsent --> SaveConsent["crate::hooks::init::save_telemetry_consent()"]
    SaveConsentFalse --> SaveConsent
    DeleteLocalData --> ConsoleOutput
```

- **`rtk telemetry status`**: Displays consent state and anonymized device hash (`[src/core/telemetry_cmd.rs:101-150]()`).
- **`rtk telemetry enable`**: Interactively prompts for consent (`[src/core/telemetry_cmd.rs:152-190]()`).
- **`rtk telemetry disable`**: Withdraws consent and updates local configuration (`[src/core/telemetry_cmd.rs:192-193]()`).
- **`rtk telemetry forget`**: Implements GDPR Right to Erasure, deleting the salt, marker, and tracking database `[docs/TELEMETRY.md:129-141]`.

Sources: [src/core/telemetry.rs:62-77](), [src/core/telemetry_cmd.rs:73-193](), [docs/TELEMETRY.md:129-141]()

---

## Configuration and Opt-Out

Users can disable telemetry through three primary mechanisms:

1. **Environment Variable**: Setting `RTK_TELEMETRY_DISABLED=1` (`[src/core/telemetry_cmd.rs:5-6]()`) immediately short-circuits `maybe_ping()` (`[src/core/telemetry.rs:39-42]()`).
2. **Configuration File**: Managing `enabled` and `consent_given` under `[telemetry]` in `config.toml` (`[src/core/telemetry.rs:43-59]()`).
3. **Compile-Time Disable**: Omitting `RTK_TELEMETRY_URL` at compile time disables telemetry entirely (`[src/core/telemetry.rs:27-29]()`).

Sources: [src/core/telemetry.rs:27-59](), [src/core/telemetry_cmd.rs:5-6]()

---

# Page: LLM Agent Integration

# LLM Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/getting-started/supported-agents.md](docs/guide/getting-started/supported-agents.md)
- [hooks/codex/README.md](hooks/codex/README.md)
- [hooks/pi/README.md](hooks/pi/README.md)
- [src/hooks/README.md](src/hooks/README.md)
- [src/hooks/constants.rs](src/hooks/constants.rs)
- [src/hooks/mod.rs](src/hooks/mod.rs)
- [tests/omp_init_test.rs](tests/omp_init_test.rs)

</details>



This parent page serves as a comprehensive guide to integrating RTK with AI coding assistants—including Claude Code, Cursor, GitHub Copilot, Gemini CLI, Codex CLI, Factory Droid, Mistral Vibe, Google Antigravity, OpenCode, Pi, Oh My Pi, Hermes, and more. RTK intercepts tool invocation events and transparently rewrites raw CLI commands (e.g., `cargo test`) to their RTK equivalents (`rtk cargo test`), reducing bash output bytes by 60–90% without modifying user workflows.

For deep technical details, refer to the child pages covering the hook system architecture, installation flags, settings verification, awareness files, uninstallation, and plugin integrations.

**Covered Topics:**
- [Hook System Architecture](#7.1) — Two-level execution model, thin delegates, exit code contracts, and fail-open guarantees.
- [Installation Modes (rtk init)](#7.2) — Command flags and target-specific installers in `src/hooks/init/`.
- [Settings Files and Integrity Verification](#7.3) — Automatic patching, backups, idempotency, and SHA-256 runtime validation via `integrity.rs`.
- [Awareness Files and Suggest Hook](#7.4) — Advisory instruction injection (`rtk-awareness.md`) and non-destructive fallbacks.
- [Uninstallation](#7.5) — Complete cleanup of hooks, settings entries, and awareness blocks.
- [Plugin Integrations (OpenCode, Pi, Hermes, openclaw)](#7.6) — TypeScript extensions and Python plugins for secondary agents.

Sources: [docs/guide/getting-started/supported-agents.md:8-15](), [src/hooks/README.md:1-10]()

---

## Hook System Architecture <a name="7.1"></a>

RTK uses a **two-level architecture** where lightweight agent-facing delegates (shell scripts, TypeScript, or Python plugins) invoke the core `rtk rewrite` Rust binary [docs/guide/getting-started/supported-agents.md:16-25](). The central registry in `src/discover/registry.rs` acts as the single source of truth for command matching and rewriting [src/hooks/README.md:7-11](). Hooks adhere to a strict exit code contract (`0` for rewrite/allow, `1` for passthrough) and a fail-open design where hook exceptions never block agent execution [hooks/pi/README.md:20]().

**Diagram: PreToolUse Hook Flow**

```mermaid
sequenceDiagram
    participant Agent as "LLMAgent"
    participant Hook as "rtk-rewrite"
    participant Rewrite as "rewrite_cmd.rs"
    participant Registry as "src/discover/registry.rs"
    
    Agent->>Hook: "PreToolUse {command: 'cargo test'}"
    Hook->>Rewrite: "rtk rewrite 'cargo test'"
    Rewrite->>Registry: "rewrite_command('cargo test')"
    alt "Match Found"
        Registry-->>Rewrite: "'rtk cargo test'"
        Rewrite-->>Hook: "exit 0, stdout='rtk cargo test'"
        Hook-->>Agent: "updatedInput: rtk cargo test"
    else "No Match"
        Registry-->>Rewrite: "exit 1"
        Rewrite-->>Hook: "exit 1"
        Hook-->>Agent: "Passthrough original command"
    end
```
Sources: [src/hooks/README.md:10-17](), [docs/guide/getting-started/supported-agents.md:16-25]()

**Diagram: Natural Language Space to Code Entity Space (Hook Pipeline)**

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Rewrite my git status command'"]
        NL2["'Check tool permissions'"]
    end

    subgraph "Code Entity Space"
        HScript["hooks/claude/rtk-rewrite.sh"]
        HPython["hooks/hermes/rtk-rewrite/__init__.py"]
        RwCmd["src/hooks/rewrite_cmd.rs"]
        Perms["src/hooks/permissions.rs"]
        Reg["src/discover/registry.rs"]
        HCmd["src/hooks/hook_cmd.rs"]
    end

    NL1 --> HScript
    NL1 --> HPython
    HScript & HPython --> RwCmd
    RwCmd --> Perms
    RwCmd --> Reg
    Reg --> HCmd
    Perms -- "PermissionVerdict" --> RwCmd
```
Sources: [src/hooks/README.md:14-16](), [hooks/README.md:5-9]()

For complete details, see [Hook System Architecture](#7.1).

---

## Installation Modes (rtk init) <a name="7.2"></a>

The `rtk init` command manages the installation of hooks across supported coding assistants using modular installers located in `src/hooks/init/` [src/hooks/README.md:9-10](). Flags such as `--global`, `--local`, `--agent`, `--auto-patch`, `--no-patch`, `--dry-run`, and `--hook-only` control whether installations are project-scoped or system-wide, and how configuration files are updated.

| Flag / Option | Target Agent / Behavior |
|---|---|
| `--global` | Installs system-wide configurations and hooks in user home directories |
| `--agent claude` | Installs Claude Code hook integration (`PreToolUse`) [src/hooks/constants.rs:8-16]() |
| `--agent cursor` | Installs Cursor hook (`preToolUse`) [docs/guide/getting-started/supported-agents.md:35-105]() |
| `--agent copilot` | Installs GitHub Copilot hook configuration [docs/guide/getting-started/supported-agents.md:109-115]() |
| `--agent trae` | Installs Trae native `RunCommand` hook [docs/guide/getting-started/supported-agents.md:78-85]() |
| `--agent pi` | Installs Pi TypeScript extension [docs/guide/getting-started/supported-agents.md:143-151]() |
| `--agent hermes` | Installs Hermes Python plugin [docs/guide/getting-started/supported-agents.md:41-140]() |
| `--auto-patch` | Automatically approves configuration file modifications |
| `--dry-run` | Previews installation changes without modifying the filesystem |

Sources: [src/hooks/README.md:21-39](), [docs/guide/getting-started/supported-agents.md:61-152]()

For details, see [Installation Modes (rtk init)](#7.2).

---

## Settings Files and Integrity Verification <a name="7.3"></a>

RTK automatically patches agent configuration files (such as `settings.json` and `hooks.json`) while maintaining strict idempotency and atomic file writes (`tempfile + rename`) [src/hooks/README.md:66-68](). Backups (`.bak`) are created prior to modification [src/hooks/README.md:68](). 

To ensure security, RTK utilizes:
- **Hook Integrity**: `integrity::store_hash()` saves SHA-256 hook checksums to read-only paths (e.g., `~/.claude/hooks/.rtk-hook.sha256`), while `integrity::runtime_check()` validates them on execution [src/hooks/README.md:41-46]().
- **Verification**: `rtk verify` reports the exact integrity state (`Verified`, `Tampered`, `NoBaseline`, `NotInstalled`, or `OrphanedHash`) [src/hooks/README.md:49-55]().
- **Trust Management**: `trust.rs` gates project-local TOML filter execution against unverified repositories [src/hooks/README.md:16]().

Sources: [src/hooks/README.md:41-68]()

For details, see [Settings Files and Integrity Verification](#7.3).

---

## Awareness Files and Suggest Hook <a name="7.4"></a>

To inform LLM agents of its capabilities without forcing auto-rewrites on unsupported platforms, RTK injects awareness documentation (`rtk-awareness.md` levels) into files like `CLAUDE.md`, `AGENTS.md`, or agent rules files [docs/guide/getting-started/supported-agents.md:50-54](). 

For agents lacking transparent interception capabilities, RTK provides advisory mechanisms like `rtk-suggest.sh` or emits exit code `3` during rewrites, prompting the model to use optimized commands [hooks/pi/README.md:21]().

Sources: [docs/guide/getting-started/supported-agents.md:50-54](), [hooks/pi/README.md:21]()

For details, see [Awareness Files and Suggest Hook](#7.4).

---

## Uninstallation <a name="7.5"></a>

Complete removal of RTK integration is handled via `rtk init --uninstall`. This flag triggers cleanups across all registered agent scopes:
- Removes hook scripts, SHA-256 checksum tracking files, and injected rules [src/hooks/README.md:31]().
- Reverts `settings.json` and `hooks.json` entries back to their pre-installation states.
- Preserves user-modified files unless `--auto-patch` forces removal, raising descriptive errors if shared ownership (e.g., Pi and Oh My Pi extensions) requires manual verification [hooks/pi/README.md:40]().

Sources: [src/hooks/README.md:31](), [hooks/pi/README.md:40]()

For details, see [Uninstallation](#7.5).

---

## Plugin Integrations (OpenCode, Pi, Hermes, openclaw) <a name="7.6"></a>

Secondary agents integrate through native TypeScript extensions or Python plugins rather than shell wrapper scripts. 

- **OpenCode Plugin**: Deployed at `~/.config/opencode/plugins/rtk.ts`, registering hooks for OpenCode 2.0 (`execute.before`) and 1.x (`tool.execute.before`) [docs/guide/getting-started/supported-agents.md:37-139]().
- **Pi / Oh My Pi Extension**: Deployed at `.pi/extensions/rtk.ts` (project) or `~/.pi/agent/extensions/rtk.ts` (global), intercepting `tool_call` events [docs/guide/getting-started/supported-agents.md:39-151]().
- **Hermes Plugin**: Deployed at `~/.hermes/plugins/rtk-rewrite/` as a Python plugin intercepting terminal commands [docs/guide/getting-started/supported-agents.md:41-140]().

**Diagram: Natural Language Space to Code Entity Space (Plugin Routing)**

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentPrompt["'Execute bash command via plugin'"]
    end

    subgraph "Code Entity Space"
        OpenCodeTS["hooks/opencode/rtk.ts"]
        PiTS["hooks/pi/rtk.ts"]
        HermesPy["hooks/hermes/rtk-rewrite/__init__.py"]
        EngineReg["src/discover/registry.rs"]
    end

    AgentPrompt --> OpenCodeTS
    AgentPrompt --> PiTS
    AgentPrompt --> HermesPy
    OpenCodeTS --> EngineReg
    PiTS --> EngineReg
    HermesPy --> EngineReg
```
Sources: [docs/guide/getting-started/supported-agents.md:37-41](), [hooks/pi/README.md:17-24]()

For details, see [Plugin Integrations (OpenCode, Pi, Hermes, openclaw)](#7.6).

---

# Page: Hook System Architecture

# Hook System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/antigravity/README.md](hooks/antigravity/README.md)
- [hooks/claude/README.md](hooks/claude/README.md)
- [hooks/cline/README.md](hooks/cline/README.md)
- [hooks/copilot/test-rtk-rewrite.sh](hooks/copilot/test-rtk-rewrite.sh)
- [hooks/cursor/rtk-rewrite.sh](hooks/cursor/rtk-rewrite.sh)
- [hooks/kilocode/README.md](hooks/kilocode/README.md)
- [hooks/rtk-awareness-full.md](hooks/rtk-awareness-full.md)
- [hooks/rtk-awareness-high.md](hooks/rtk-awareness-high.md)
- [hooks/rtk-awareness.md](hooks/rtk-awareness.md)
- [hooks/vibe/README.md](hooks/vibe/README.md)
- [hooks/windsurf/README.md](hooks/windsurf/README.md)
- [src/hooks/decision.rs](src/hooks/decision.rs)
- [src/hooks/hook_cmd.rs](src/hooks/hook_cmd.rs)
- [src/hooks/hook_cmd/claude_pipeline.rs](src/hooks/hook_cmd/claude_pipeline.rs)
- [src/hooks/permissions.rs](src/hooks/permissions.rs)
- [src/hooks/rewrite_cmd.rs](src/hooks/rewrite_cmd.rs)

</details>



This document describes the technical architecture of RTK's hook-based LLM integration system, which enables transparent command rewriting in agents like Claude Code, Cursor, and OpenCode. The hook system intercepts commands before execution and rewrites them to use RTK's token-optimized implementations.

**Scope:** This page covers the hook script architecture, delegation pattern, exit code contracts, fail-open error handling, and supported agent integrations. The hook system provides the lifecycle management layer (install, uninstall, verify) for LLM agent hooks, while delegating the actual rewrite logic to the `discover/registry` module [src/hooks/README.md:7-11]().

For deeper technical details on specific agent payloads, see [Per-Host Hook Protocols](#7.1.1). For details on settings rules and permission evaluation, see [Permissions and Decisions](#7.1.2).

---

## Two-Level Architecture

RTK's hook system uses a two-level architecture that separates presentation logic (shell/TS/Python hooks and plugins) from rewrite logic implemented in the core Rust binary (`src/hooks/rewrite_cmd.rs` and `src/hooks/hook_cmd.rs`). This design ensures that all rewrite rules are maintained in a single source of truth while keeping individual agent hook scripts minimal and stable.

### Architecture Overview

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        LLM["LLM Generates Command"]
        UserCmd["Command: \"git status\""]
    end
    
    subgraph CodeEntity["Code Entity Space"]
        Subprocess["Thin Delegate Layer<br/>hooks/cursor/rtk-rewrite.sh"]
        RewriteCmd["src/hooks/rewrite_cmd.rs:run()"]
        HookCmd["src/hooks/hook_cmd.rs:run_copilot()"]
        Permissions["src/hooks/permissions.rs:check_command()"]
        Registry["src/discover/registry.rs:rewrite_command()"]
    end
    
    LLM --> UserCmd
    UserCmd --> Subprocess
    Subprocess --> RewriteCmd
    Subprocess --> HookCmd
    RewriteCmd --> Permissions
    HookCmd --> Permissions
    Permissions --> Registry
```

**Sources:** [src/hooks/rewrite_cmd.rs:89-114](), [src/hooks/hook_cmd.rs:69-98](), [src/hooks/permissions.rs:39-41]()

---

## Thin-Delegate Pattern & Exit Code Contract

The hook script (e.g., `.claude/hooks/rtk-rewrite.sh`) or plugin (e.g., `hooks/pi/rtk.ts`) acts as a thin delegating wrapper. It performs basic dependency validation and delegates intelligence to `rtk rewrite`. The communication between the shell delegate and the Rust binary is governed by an exit code protocol defined in `src/hooks/rewrite_cmd.rs` [src/hooks/rewrite_cmd.rs:66-87]().

### Exit Code Protocol

| Exit Code | Stdout Payload | Hook Action |
|-----------|----------------|-------------|
| **0** | Rewritten Command | Allow rules cover every command; hook may auto-allow the rewrite [src/hooks/rewrite_cmd.rs:73-73](). |
| **1** | None | No rewrite, or a deny rule matched inside a shell wrapper's script (`defer`) — hook passes through [src/hooks/rewrite_cmd.rs:74-74](). |
| **2** | None | Deny rule matched — hook defers to the agent's native deny handling [src/hooks/rewrite_cmd.rs:75-75](). |
| **3** | Rewritten Command | Ask rule, or allow rules short of every command — hook rewrites, host prompts user [src/hooks/rewrite_cmd.rs:76-76](). |

**Sources:** [src/hooks/rewrite_cmd.rs:66-87](), [hooks/pi/rtk.ts:8-11](), [hooks/cursor/rtk-rewrite.sh:41-53]()

---

## Supported Agents & Hook Processors

RTK integrates with 10+ agents through specialized hook processors in `src/hooks/hook_cmd.rs` and language-specific plugins located in `hooks/` [hooks/README.md:33-46]().

### Integration Matrix

| Agent | Entry Point | Strategy | Protocol Details |
|-------|-------------|----------|------------------|
| **Claude Code** | `rtk rewrite` | Shell subprocess | Exit codes 0, 1, 2, 3 [src/hooks/rewrite_cmd.rs:66-87]() |
| **VS Code Copilot** | `handle_vscode()` | `VsCode` schema | `updatedInput` + `permissionDecision` [src/hooks/hook_cmd.rs:45-45](), [src/hooks/hook_cmd.rs:88-88]() |
| **Copilot CLI** | `handle_copilot_cli()` | `CopilotCli` schema | Deny-with-suggestion [src/hooks/hook_cmd.rs:59-59](), [src/hooks/hook_cmd.rs:89-93]() |
| **Pi** | `rtk.ts` (plugin) | `tool_call` event | In-place mutation of `event.input.command` [hooks/pi/rtk.ts:116-130]() |
| **OpenCode** | `rtk.ts` (plugin) | `tool.execute.before` | In-place mutation via `zx` [hooks/README.md:49-49]() |
| **Mistral Vibe** | `rtk hook vibe` | `pre_tool` hook | `hook_specific_output.tool_input` [hooks/README.md:51-51]() |

For full specification of JSON payload/response contracts across all hosts, see [Per-Host Hook Protocols](#7.1.1). For permission logic and precedence rules, see [Permissions and Decisions](#7.1.2).

**Sources:** [src/hooks/hook_cmd.rs:45-98](), [src/hooks/rewrite_cmd.rs:66-87](), [hooks/README.md:33-46]()

---

## Command Interception Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM Agent"
    participant Hook as "src/hooks/rewrite_cmd.rs"
    participant Perms as "src/hooks/permissions.rs"
    participant Reg as "src/discover/registry.rs"
    
    LLM->>Hook: JSON payload { command: "git status" }
    Hook->>Perms: check_command_for("git status", Host::Claude)
    Note over Perms: check_command_with_rules()
    Perms-->>Hook: PermissionVerdict::Allow
    Hook->>Reg: rewrite_command("git status")
    Reg-->>Hook: Some("rtk git status")
    Hook->>LLM: JSON response { updatedInput: { command: "rtk git status" }, permissionDecision: "allow" }
```

**Sources:** [src/hooks/rewrite_cmd.rs:89-114](), [src/hooks/permissions.rs:39-41](), [src/discover/registry.rs:12-12]()

---

## Fail-Open Design and Graceful Degradation

The hook system is designed to fail safe and fail open. If RTK encounters missing dependencies, execution errors, malformed input, or outdated binaries, the hook must not block the agent's normal operations.

### Key Implementation Protections
* **Standard Input Limits**: Hooks cap stdin reading at 1 MiB (`STDIN_CAP`) to prevent memory exhaustion [src/hooks/hook_cmd.rs:22-34]().
* **Safe IO**: Hooks use `writeln!(io::stdout(), ...)` instead of `println!` to avoid corrupting agent JSON streaming protocols (e.g., Claude Code bug #4669) [src/hooks/hook_cmd.rs:3-5]().
* **BOM Stripping**: RTK strips leading UTF-8 BOMs from hook stdin to maintain compatibility with Windows hosts like Cursor [src/hooks/hook_cmd.rs:72-74]().
* **Non-Blocking Contract**: Hook command handlers return `Ok(())` on parse errors or non-matching states, safely defaulting to a silent pass-through [src/hooks/hook_cmd.rs:79-85]().
* **Version Guards**: Shell delegates explicitly verify binary availability and check `rtk --version` against minimum feature requirements (e.g., `>= 0.23.0`) [hooks/cursor/rtk-rewrite.sh:17-31]().

**Sources:** [src/hooks/hook_cmd.rs:3-34](), [src/hooks/hook_cmd.rs:72-85](), [hooks/cursor/rtk-rewrite.sh:17-31]()

---

## Hooks Directory Layout

The codebase separates the Rust hook execution runtime from the deployed shell/script delegates:
* `src/hooks/rewrite_cmd.rs`: CLI implementation for `rtk rewrite` subprocess delegation [src/hooks/rewrite_cmd.rs:1-125]().
* `src/hooks/hook_cmd.rs`: Native JSON processors for multi-host integrations [src/hooks/hook_cmd.rs:1-98]().
* `src/hooks/permissions.rs`: Permission evaluation engine parsing settings files [src/hooks/permissions.rs:1-75]().
* `src/hooks/decision.rs`: Central decision matrix mapping verdicts to concrete actions [src/hooks/decision.rs:1-48]().
* `hooks/`: Root deployment folder containing shell scripts, TypeScript plugins, Python hooks, and awareness markdown files for individual agents [hooks/README.md:1-12]().

**Sources:** [src/hooks/rewrite_cmd.rs:1-125](), [src/hooks/hook_cmd.rs:1-98](), [src/hooks/permissions.rs:1-75](), [src/hooks/decision.rs:1-48](), [hooks/README.md:1-12]()

---

# Page: Per-Host Hook Protocols

# Per-Host Hook Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hooks/decision.rs](src/hooks/decision.rs)
- [src/hooks/hook_cmd.rs](src/hooks/hook_cmd.rs)
- [src/hooks/hook_cmd/claude_pipeline.rs](src/hooks/hook_cmd/claude_pipeline.rs)
- [src/hooks/init/antigravity.rs](src/hooks/init/antigravity.rs)
- [src/hooks/init/instructions_agents.rs](src/hooks/init/instructions_agents.rs)
- [src/hooks/permissions.rs](src/hooks/permissions.rs)
- [src/hooks/rewrite_cmd.rs](src/hooks/rewrite_cmd.rs)
- [tests/antigravity_hook_test.rs](tests/antigravity_hook_test.rs)
- [tests/trae_hook_test.rs](tests/trae_hook_test.rs)

</details>



This page details the JSON payload and response contracts for the various AI agent hosts that integrate with RTK's hook system. The hook system allows RTK to intercept and rewrite shell commands issued by AI agents, optimizing their output for token efficiency. Each host may have a slightly different protocol for communicating with the RTK hook.

The core logic for processing incoming hook calls and rewriting commands resides in `src/hooks/hook_cmd.rs` [src/hooks/hook_cmd.rs:1-156](). This module is responsible for parsing the host's JSON input, detecting the specific host format, applying permission checks, and returning a rewritten command or a decision to the host.

Sources:
- [src/hooks/hook_cmd.rs:1-156]()

## Common Hook Principles

Regardless of the specific host, RTK's hook system adheres to several common principles:

*   **JSON-based Communication**: All hooks communicate via JSON payloads over standard input (`stdin`) and standard output (`stdout`).
*   **Fail-Open Design**: If RTK encounters an error (e.g., malformed JSON, internal processing error), it aims to fail silently or defer to the host's default behavior, ensuring the agent's workflow is not interrupted.
*   **Exit Code Contract**: The `rtk rewrite` command, which is often called by the host-specific hook scripts, uses a specific exit code contract to signal the outcome to the caller [src/hooks/rewrite_cmd.rs:66-87]():
    *   `0`: Rewrite allowed – the rewritten command is printed to `stdout`.
    *   `1`: No RTK equivalent – the original command should be passed through unchanged.
    *   `2`: Deny rule matched – the host should defer to its native deny handling.
    *   `3`: Ask rule or no rule matched – the rewritten command is printed to `stdout`, and the host should prompt the user for approval.
*   **Permission System**: Commands are checked against a set of deny, ask, and allow rules defined in `src/hooks/permissions.rs` [src/hooks/permissions.rs:1-164](). This system determines the `PermissionVerdict` (`Allow`, `Deny`, `Ask`, `Default`) which influences the final `HookDecision`.

Sources:
- [src/hooks/permissions.rs:1-164]()
- [src/hooks/rewrite_cmd.rs:66-87]()

## Host-Specific Protocols

### run_claude (Claude Code)

Claude Code uses a shell-based `PreToolUse` hook. The hook expects a JSON payload on `stdin` and returns an `updatedInput` JSON object on `stdout` for transparent command rewriting.

**Input Payload (Example):**

```json
{
  "tool_name": "Bash",
  "tool_input": {
    "command": "git status"
  },
  "hook_event_name": "PreToolUse",
  "session_id": "..."
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "updatedInput": {
    "tool_name": "Bash",
    "tool_input": {
      "command": "rtk git status"
    }
  }
}
```

**Output Response (Example - Deny):**

```json
{
  "updatedInput": {
    "tool_name": "Bash",
    "tool_input": {
      "command": "git status"
    }
  },
  "system_message": "RTK denied this command due to a security rule."
}
```

**Key Characteristics:**

*   **`tool_name`**: Typically `"Bash"` or `"runTerminalCommand"` [src/hooks/hook_cmd.rs:107-108]().
*   **`tool_input.command`**: The original shell command string.
*   **`updatedInput`**: The field in the response JSON that contains the rewritten command.
*   **`system_message`**: An optional field for providing user-facing messages, especially for `Deny` decisions.

Sources:
- [src/hooks/hook_cmd.rs:107-108]()

### run_copilot (GitHub Copilot CLI, VS Code Copilot Chat, JetBrains Copilot)

The `run_copilot` function [src/hooks/hook_cmd.rs:69-98]() handles multiple Copilot variants by detecting the input JSON format.

#### VS Code Copilot Chat / Claude Code Format

This format uses snake_case keys and is detected by `tool_name` and `tool_input.command` [src/hooks/hook_cmd.rs:100-120]().

**Input Payload (Example):**

```json
{
  "tool_name": "runTerminalCommand",
  "tool_input": {
    "command": "ls -l"
  }
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "updatedInput": {
    "tool_name": "runTerminalCommand",
    "tool_input": {
      "command": "rtk ls -l"
    }
  }
}
```

#### GitHub Copilot CLI Native Format (Legacy)

This format uses camelCase keys (`toolName`, `toolArgs`) and is primarily for legacy installations or specific IDE integrations like JetBrains [src/hooks/hook_cmd.rs:124-150]().

**Input Payload (Example):**

```json
{
  "toolName": "bash",
  "toolArgs": "{\"command\":\"npm test\",\"description\":\"Run tests\"}"
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "modifiedArgs": "{\"command\":\"rtk npm test\",\"description\":\"Run tests\"}"
}
```

#### JetBrains Copilot IDE Format

Similar to the native Copilot CLI format, but `toolName` is `"run_in_terminal"` [src/hooks/hook_cmd.rs:131-149](). Only top-level deny decisions are honored, so rewrites are returned as deny-with-suggestion responses [src/hooks/hook_cmd.rs:61-62]().

**Key Characteristics:**

*   **Format Detection**: `detect_format` [src/hooks/hook_cmd.rs:100-154]() distinguishes between `VsCode`, `CopilotCli`, and `CopilotIde` based on JSON structure.
*   **`updatedInput` / `modifiedArgs`**: The field used for returning the rewritten command depends on the detected format.

Sources:
- [src/hooks/hook_cmd.rs:61-62]()
- [src/hooks/hook_cmd.rs:69-98]()
- [src/hooks/hook_cmd.rs:100-120]()
- [src/hooks/hook_cmd.rs:124-150]()
- [src/hooks/hook_cmd.rs:131-149]()

### run_cursor (Cursor)

Cursor's hook protocol is similar to Claude Code's `VsCode` format, using `tool_name` and `tool_input.command`.

**Input Payload (Example):**

```json
{
  "tool_name": "Bash",
  "tool_input": {
    "command": "docker ps"
  }
}
```

**Output Response (Example - AskRewrite):**

```json
{
  "updatedInput": {
    "tool_name": "Bash",
    "tool_input": {
      "command": "rtk docker ps"
    }
  },
  "system_message": "RTK suggests rewriting this command. Please approve."
}
```

**Key Characteristics:**

*   **`tool_name`**: Typically `"Bash"`.
*   **`tool_input.command`**: The original shell command.
*   **`updatedInput`**: Contains the rewritten command.
*   **BOM Handling**: `strip_leading_bom` [src/hooks/hook_cmd.rs:72-74]() is used to handle Byte Order Marks that some Windows hosts (like Cursor) might prepend to `stdin`.

Sources:
- [src/hooks/hook_cmd.rs:72-74]()

### run_gemini (Gemini)

Gemini's hook protocol is handled similarly across JSON streams. It expects a JSON payload with a `command` field.

**Input Payload (Example):**

```json
{
  "command": "ls -a"
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "command": "rtk ls -a"
}
```

**Key Characteristics:**

*   **`command`**: The primary field for both input and output.
*   **Permissions**: Gemini uses its own permission rules checked via `check_command_for` [src/hooks/permissions.rs:57-59]().

Sources:
- [src/hooks/permissions.rs:57-59]()

### run_codex (Codex)

Codex's hook protocol expects a JSON payload with a `command` field.

**Input Payload (Example):**

```json
{
  "command": "find . -name '*.rs'"
}
```

**Output Response (Example - AskRewrite):**

```json
{
  "command": "rtk find . -name '*.rs'",
  "system_message": "RTK suggests rewriting this command."
}
```

**Key Characteristics:**

*   **`command`**: The primary field for both input and output.
*   **Permissions**: Codex enforces its native execution rules after validation.

Sources:
- [src/hooks/permissions.rs:45-47]()

### run_trae (Trae)

Trae's hook protocol expects a JSON payload with a `command` field under `tool_input`.

**Input Payload (Example):**

```json
{
  "tool_name": "RunCommand",
  "tool_input": {
    "command": "cargo build"
  }
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "command": "rtk cargo build"
}
```

**Key Characteristics:**

*   **`command`**: The primary field for command extraction.
*   **Permissions**: Trae resolves through `PermissionVerdict::Default` [src/hooks/permissions.rs:48-48]().

Sources:
- [src/hooks/permissions.rs:48-48]()

### run_droid (Droid)

Droid's hook protocol expects a JSON payload with a `command` field.

**Input Payload (Example):**

```json
{
  "command": "pytest"
}
```

**Output Response (Example - AskRewrite):**

```json
{
  "command": "rtk pytest",
  "system_message": "RTK suggests rewriting this command."
}
```

**Key Characteristics:**

*   **`command`**: The primary field for both input and output.
*   **Permissions**: Droid uses its own permission rules mapped in `permissions.rs` [src/hooks/permissions.rs:51-51]().

Sources:
- [src/hooks/permissions.rs:51-51]()

### run_vibe (Mistral Vibe)

Vibe's hook protocol expects a JSON payload with `tool_name`, `tool_input.command`, `hook_event_name`, and `session_id`.

**Input Payload (Example):**

```json
{
  "tool_name": "bash",
  "tool_input": {
    "command": "npm install"
  },
  "hook_event_name": "pre_tool",
  "session_id": "..."
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "hook_specific_output": {
    "tool_input": {
      "command": "rtk npm install"
    }
  },
  "system_message": "RTK optimized this command."
}
```

**Key Characteristics:**

*   **`tool_name`**: Typically `"bash"`.
*   **`tool_input.command`**: The original shell command.
*   **`hook_specific_output.tool_input.command`**: The field for returning the rewritten command.

Sources:
- [src/hooks/permissions.rs:52-52]()

### run_antigravity (Antigravity)

Antigravity's hook protocol expects a JSON payload matching command execution configurations like `run_command` [src/hooks/init/antigravity.rs:14-31]().

**Input Payload (Example):**

```json
{
  "toolCall": {
    "name": "run_command",
    "args": {
      "CommandLine": "kubectl get pods"
    }
  }
}
```

**Output Response (Example - AskRewrite):**

```json
{
  "decision": "allow",
  "overwrite": {
    "CommandLine": "rtk kubectl get pods"
  }
}
```

**Key Characteristics:**

*   **`CommandLine`**: The primary field for command extraction [tests/antigravity_hook_test.rs:9-23]().
*   **Permissions**: Antigravity evaluates permissions through `check_command_for` [src/hooks/permissions.rs:53-53]().

Sources:
- [src/hooks/init/antigravity.r:14-31]()
- [src/hooks/permissions.rs:53-53]()
- [tests/antigravity_hook_test.rs:9-23]()

### run_opencode (OpenCode)

OpenCode's hook protocol is handled via specialized rule evaluation.

**Input Payload (Example):**

```json
{
  "command": "git diff"
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "command": "rtk git diff"
}
```

**Key Characteristics:**

*   **`command`**: The primary field for both input and output.
*   **Permissions**: OpenCode uses specific rules loaded via `permissions_opencode::load_opencode_rules` [src/hooks/permissions.rs:62-65]().

Sources:
- [src/hooks/permissions.rs:62-65]()

## Hook System Architecture

The following diagram illustrates the general flow of a command through the RTK hook system, bridging natural language interaction models to concrete Rust code structures.

Title: "RTK Hook System Data Flow"
```mermaid
graph TD
    "AI_Agent" -->|SendsCommandJSON| "run_copilot"
    "AI_Agent" -->|SendsCommandJSON| "run_claude"
    "run_copilot" --> "detect_format"
    "run_claude" --> "check_command_for"
    "detect_format" --> "check_command_for"
    "check_command_for" --> "check_command_with_rules_and_prefixes"
    "check_command_with_rules_and_prefixes" --> "decide"
    "decide" --> "HookDecision"
    "HookDecision" -->|AllowRewrite| "OutputRewrittenJSON"
    "HookDecision" -->|Deny| "OutputDenyResponse"
```
Sources:
- [src/hooks/hook_cmd.rs:67-98]()
- [src/hooks/permissions.rs:57-75]()
- [src/hooks/decision.rs:33-48]()

## Code Entity to System Name Mapping

This diagram maps conceptual agent host concepts to their specific implementations in the codebase.

Title: "Host to RTK Hook Function Mapping"
```mermaid
graph TD
    subgraph "Host Integrations"
        "ClaudeCode"["Claude Code"]
        "Copilot"["Copilot"]
        "Cursor"["Cursor"]
        "Antigravity"["Antigravity"]
        "OpenCode"["OpenCode"]
    end

    subgraph "Code Entities"
        "hook_cmd_rs"["src/hooks/hook_cmd.rs"]
        "permissions_rs"["src/hooks/permissions.rs"]
        "rewrite_cmd_rs"["src/hooks/rewrite_cmd.rs"]
        "permissions_opencode"["src/hooks/permissions_opencode.rs"]
    end

    "ClaudeCode" -->|"calls"| "hook_cmd_rs"
    "Copilot" -->|"calls"| "run_copilot"
    "Cursor" -->|"calls"| "hook_cmd_rs"
    "Antigravity" -->|"calls"| "run_antigravity"
    "OpenCode" -->|"calls"| "permissions_opencode"

    "hook_cmd_rs" -->|"checks"| "permissions_rs"
    "permissions_opencode" -->|"loads rules"| "permissions_rs"
    "permissions_rs" -->|"applies rules"| "rewrite_cmd_rs"
```
Sources:
- [src/hooks/hook_cmd.rs:1-156]()
- [src/hooks/permissions.rs:1-75]()
- [src/hooks/rewrite_cmd.rs:91-125]()

---

# Page: Permissions and Decisions

# Permissions and Decisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/README.md](hooks/README.md)
- [hooks/opencode/README.md](hooks/opencode/README.md)
- [hooks/opencode/rtk.test.mjs](hooks/opencode/rtk.test.mjs)
- [hooks/opencode/rtk.ts](hooks/opencode/rtk.ts)
- [src/hooks/decision.rs](src/hooks/decision.rs)
- [src/hooks/hook_cmd.rs](src/hooks/hook_cmd.rs)
- [src/hooks/hook_cmd/claude_pipeline.rs](src/hooks/hook_cmd/claude_pipeline.rs)
- [src/hooks/init/opencode.rs](src/hooks/init/opencode.rs)
- [src/hooks/permissions.rs](src/hooks/permissions.rs)
- [src/hooks/permissions_opencode.rs](src/hooks/permissions_opencode.rs)
- [src/hooks/rewrite_cmd.rs](src/hooks/rewrite_cmd.rs)
- [tests/rewrite_exit_code_test.rs](tests/rewrite_exit_code_test.rs)

</details>



This page details how RTK handles command permissions and decisions within its hook system. It covers the loading and precedence of permission rules (`Deny > Ask > Allow > Default`), the `PermissionVerdict` and `HookDecision` enums, the role of `src/hooks/decision.rs`, specific rules for OpenCode, and how unattestable constructs are handled.

## Permission Rule Loading and Precedence

RTK's hook system evaluates commands against a set of permission rules to determine whether a command can be rewritten and automatically allowed, rewritten with user confirmation, or denied. The core logic resides in `src/hooks/permissions.rs` [src/hooks/permissions.rs:1-156]().

### PermissionVerdict

The outcome of checking a command against permission rules is encapsulated by the `PermissionVerdict` enum [src/hooks/permissions.rs:19-32]():
- `Allow`: An explicit allow rule matched. The command is safe to auto-allow.
- `Deny`: A deny rule matched. The command is denied, and RTK defers to the agent's native deny handling.
- `Ask`: An ask rule matched. The command is rewritten, but the agent should prompt the user for confirmation.
- `Default`: No rule matched. This defaults to ask, matching Claude Code's least-privilege default.
- `Defer`: A deny rule matched inside a shell wrapper's script; RTK neither rewrites nor decides.

### Rule Precedence

The checking functions implement strict precedence logic:
1. **Deny**: Deny rules take the highest priority so that a denied command is never processed for rewriting [src/hooks/decision.rs:134-137]().
2. **Defer**: Defers handling when shell script analysis requires it.
3. **Ask**: If any segment matches an ask rule, the final verdict is `Ask`.
4. **Allow**: For a command to be `Allow`, every non-empty segment of a compound command must independently match an allow rule.
5. **Default**: If no rules match, it falls back to `Default`.

### Rule Loading

Permission rules are loaded from agent-specific configuration files via `load_rules_for` [src/hooks/permissions.rs:66-75](). For Claude Code, it reads `settings.json` and `settings.local.json` files from project and user directories.

#### Permission Rule Loading Flow
```mermaid
graph TD
    A["check_command_for(cmd, host)"] --> B{"Is host OpenCode?"};
    B -- "Yes" --> C["load_opencode_rules(agent)"];
    B -- "No" --> D["load_rules_for(host)"];
    D -- "Host::Claude" --> E["load_permission_rules()"];
    E --> F["Read settings.json files"];
    F --> G["Merge rules"];
    G --> H["check_command_with_rules(cmd, deny, ask, allow)"];
    C --> I["check_command_with_opencode_rules(cmd, rules)"];
    H & I --> J["PermissionVerdict"];
```
Sources:
- [src/hooks/permissions.rs:57-75]()

## HookDecision

The `HookDecision` enum [src/hooks/decision.rs:38-48]() represents the final action RTK decides a hook should take:
- `AllowRewrite(String)`: The command can be rewritten, and the host may auto-allow it.
- `AskRewrite(String)`: The command is rewritten, but the host should prompt the user for approval.
- `Defer`: RTK says nothing, and the host handles the original command untouched.
- `Deny`: A deny rule matched.

The `decide` function in `src/hooks/decision.rs` combines the `PermissionVerdict` with command rewrite status to produce a `HookDecision`.

### Decision Flow
```mermaid
graph TD
    A["Incoming Command"] --> B["check_command_for(cmd, host)"];
    B --> C["PermissionVerdict"];
    C -- "Deny" --> D["HookDecision::Deny"];
    C -- "Allow / Ask / Default" --> E["rewrite_command(cmd)"];
    E -- "Rewrite valid" --> F["HookDecision::AllowRewrite / AskRewrite"];
    E -- "No rewrite / Unattestable" --> G["HookDecision::Defer"];
    F & D & G --> H["Final HookDecision"];
```
Sources:
- [src/hooks/decision.rs:1-137]()
- [src/hooks/permissions.rs:19-32]()

### `rtk rewrite` Exit Codes

When `rtk rewrite` runs as a subprocess, it communicates the `HookDecision` via exit codes [src/hooks/rewrite_cmd.rs:66-125]():
- **Exit 0**: `AllowRewrite` — Rewrite allowed.
- **Exit 1**: `Defer` — Passthrough / no rewrite.
- **Exit 2**: `Deny` — Deny rule matched.
- **Exit 3**: `AskRewrite` — Ask rule or default prompt required.

The `ApprovalOwner` enum [src/hooks/decision.rs:83-91]() and its `apply` method [src/hooks/decision.rs:122-130]() allow delegates (like OpenClaw) to relax a `Default` verdict from `AskRewrite` to `AllowRewrite` if they manage their own execution approval gates.

Sources:
- [src/hooks/rewrite_cmd.rs:66-125]()
- [src/hooks/decision.rs:83-130]()

## OpenCode-Specific Rules

OpenCode features a distinct permission rule structure implemented in `src/hooks/permissions_opencode.rs` [src/hooks/permissions_opencode.rs:1-13]().

### OpenCode Rule Structure
Rules are defined as `Rule` structs [src/hooks/permissions_opencode.rs:26-31]() consisting of:
- `permission`: Target permission domain (e.g., `"bash"` or `"shell"`).
- `pattern`: Wildcard pattern string matching the command.
- `action`: `Action::Allow`, `Action::Ask`, or `Action::Deny` [src/hooks/permissions_opencode.rs:9-13]().

### OpenCode Evaluation
The function `check_command_with_opencode_rules` [src/hooks/permissions_opencode.rs:91-119]() splits input commands via `split_for_permissions` [src/hooks/permissions_opencode.rs:93]() and checks them against loaded rules using `wildcard_match` [src/hooks/permissions_opencode.rs:33-43]().

Sources:
- [src/hooks/permissions_opencode.rs:1-119]()

## Unattestable Constructs

Certain shell constructs are classified as "unattestable" because their runtime behavior cannot be statically decomposed or verified safely (e.g., complex command substitution or stream redirects). 

When `contains_unattestable_construct` identifies such elements, the permission subsystem forces a verdict of `Ask` [src/hooks/permissions_opencode.rs:102-104](), ensuring that unverified shell expansions do not silently bypass user authorization prompts or execute unauthorized actions.

Sources:
- [src/hooks/permissions.rs:77-108]()
- [src/hooks/permissions_opencode.rs:102-104]()
- [src/discover/lexer.rs:4-10]()

---

# Page: Installation Modes (rtk init)

# Installation Modes (rtk init)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/proxy/overview.md](docs/guide/proxy/overview.md)
- [src/hooks/init/agents_md.rs](src/hooks/init/agents_md.rs)
- [src/hooks/init/claude.rs](src/hooks/init/claude.rs)
- [src/hooks/init/codex.rs](src/hooks/init/codex.rs)
- [src/hooks/init/cursor.rs](src/hooks/init/cursor.rs)
- [src/hooks/init/droid.rs](src/hooks/init/droid.rs)
- [src/hooks/init/gemini.rs](src/hooks/init/gemini.rs)
- [src/hooks/init/hermes.rs](src/hooks/init/hermes.rs)
- [src/hooks/init/mod.rs](src/hooks/init/mod.rs)
- [src/hooks/init/pi.rs](src/hooks/init/pi.rs)
- [src/hooks/init/trae.rs](src/hooks/init/trae.rs)
- [src/hooks/init/vibe.rs](src/hooks/init/vibe.rs)
- [src/hooks/session_start.rs](src/hooks/session_start.rs)
- [src/llm_proxy.rs](src/llm_proxy.rs)
- [tests/init_opencode_test.rs](tests/init_opencode_test.rs)

</details>



This wiki page documents the implementation, command-line flags, and per-agent installers of the `rtk init` subsystem (`src/hooks/init/`), detailing how RTK configures AI coding agents to automatically route commands through its token optimization engine.

---

## 1. Flag Reference and Command-Line API

The `rtk init` command accepts a comprehensive set of flags that control installation scope, patching behavior, execution simulation, and filtering trust. These flags are parsed and dispatched via the core initialization framework `[src/hooks/init/mod.rs:1-165]`.

| Flag / Option | Rust Representation / Type | Description |
|---|---|---|
| `--global`, `-g` | `global: bool` | Installs hooks and user-global awareness files in user home directories (e.g., `~/.claude`, `~/.cursor`) rather than the local project directory `[src/hooks/init/mod.rs:145-157]` |
| `--local` | `global = false` | Default scope; targets the current working directory for project-local instructions and filters |
| `--agent <AGENT>` | `AgentTarget` enum | Selects a specific AI coding agent target (e.g., `cursor`, `gemini`, `droid`, `trae`, `codex`, `vibe`, `pi`) `[src/hooks/init/mod.rs:40-69]` |
| `--auto-patch` | `PatchMode::Auto` | Bypasses interactive prompts and automatically updates agent configuration files (`settings.json`, `hooks.json`) `[src/hooks/init/mod.rs:121-125]` |
| `--no-patch` | `PatchMode::Skip` | Skips automatic configuration file modifications and prints manual setup instructions `[src/hooks/init/mod.rs:121-125]` |
| `--dry-run` | `InitContext.dry_run` | Simulates installation steps, printing planned disk writes and file changes without modifying the filesystem `[src/hooks/init/mod.rs:150-157]` |
| `--hook-only` | `hook_only: bool` | Bypasses documentation file generation (`RTK.md`, `CLAUDE.md`), installing only the execution hooks and configuration patches `[src/hooks/init/claude.rs:44-80]` |
| `--trust-filters` | `FilterTrust` | Controls automatic trust evaluation for custom project-local filters `[src/hooks/init/mod.rs:127-133]` |
| `--show` | N/A | Displays current hook registration status and diagnostic checks across detected agent environments |

Sources: `[src/hooks/init/mod.rs:40-165]`, `[src/hooks/init/claude.rs:44-80]`

---

## 2. Mode Selection and Dispatch Architecture

When `rtk init` is invoked, the argument parser feeds options into the `InitContext` struct and dispatches control flow to ecosystem-specific handlers `[src/hooks/init/mod.rs:145-157]`. 

### Diagram: Dispatch Logic to Code Entities

```mermaid
flowchart TD
    CLI["rtk init CLI Entry"] --> Parse["parse InitContext [src/hooks/init/mod.rs:150]"]
    Parse --> Branch{"Agent / Flag Match"}
    
    Branch -->|"--opencode"| Opencode["run_opencode_only_mode() [src/hooks/init/opencode.rs:54-56]"]
    Branch -->|"--claude-md"| ClaudeMd["run_claude_md_mode() [src/hooks/init/claude.rs:13]"]
    Branch -->|"--agent cursor"| Cursor["install_cursor_hooks() [src/hooks/init/cursor.rs:15]"]
    Branch -->|"--agent droid"| Droid["run_droid_mode() [src/hooks/init/droid.rs:142]"]
    Branch -->|"--agent gemini"| Gemini["run_gemini() [src/hooks/init/gemini.rs:22]"]
    Branch -->|"--agent trae"| Trae["run_trae_mode() [src/hooks/init/trae.rs]"]
    Branch -->|"default / claude"| Claude["run_default_mode() [src/hooks/init/mod.rs:44]"]
    
    Cursor --> PatchCursor["patch_cursor_hooks_json() [src/hooks/init/cursor.rs:80]"]
    Droid --> PatchDroid["patch_droid_hook_file() [src/hooks/init/droid.rs:165]"]
    Gemini --> PatchGemini["patch_gemini_settings() [src/hooks/init/gemini.rs:115]"]
    Claude --> WriteBlock["write_rtk_block() [src/hooks/init/agents_md.rs:79]"]
```

Sources: `[src/hooks/init/mod.rs:40-69]`, `[src/hooks/init/claude.rs:13-80]`, `[src/hooks/init/cursor.rs:15-80]`, `[src/hooks/init/droid.rs:142-165]`, `[src/hooks/init/gemini.rs:22-115]`, `[src/hooks/init/agents_md.rs:79-144]`

---

## 3. Patch Mode, Consent, and Safety Mechanisms

Configuration file modifications (such as updating `settings.json` or `hooks.json` for Claude, Cursor, and Gemini) are guarded by the `PatchMode` state machine to ensure user consent and filesystem safety `[src/hooks/init/mod.rs:119-143]`.

### Diagram: Patch Verification and Consent Flow

```mermaid
flowchart TD
    Start["Begin JSON Patch"] --> CheckExist["Read settings.json / hooks.json"]
    CheckExist --> ParseJSON["Parse via serde_json::Value"]
    ParseJSON --> CheckPresent{"Already present? [src/hooks/init/claude.rs:151]"}
    
    CheckPresent -->|yes| AlreadyPresent["Return PatchResult::AlreadyPresent"]
    CheckPresent -->|no| CheckMode{"Match PatchMode"}
    
    CheckMode -->|Skip (--no-patch)| ReturnSkip["Return PatchResult::Skipped / Print manual steps"]
    CheckMode -->|Auto (--auto-patch)| ApplyPatch["Execute patch automatically"]
    CheckMode -->|Ask (Default)| PromptUser["Prompt user [y/N] interactively"]
    
    PromptUser --> UserChoice{"User says 'y'?"}
    UserChoice -->|no| ReturnDeclined["Return PatchResult::Declined"]
    UserChoice -->|yes| ApplyPatch
    
    ApplyPatch --> Backup["Create .bak backup copy [src/hooks/init/trae.rs:141]"]
    Backup --> AtomicWrite["atomic_write() via NamedTempFile"]
    AtomicWrite --> Success["Return PatchResult::Patched"]
```

Sources: `[src/hooks/init/mod.rs:119-143]`, `[src/hooks/init/claude.rs:151-183]`, `[src/hooks/init/trae.rs:141-150]`

---

## 4. Per-Agent Installers and Implementations

Each agent integration maintains specialized logic inside `src/hooks/init/` to support its specific hook registration schema:

### Claude Code (`src/hooks/init/claude.rs`)
Manages standard shell hooks (`rtk-rewrite.sh`), `@RTK.md` documentation references, and proxy environment variables (`ANTHROPIC_BASE_URL`) inside `~/.claude/settings.json` `[src/hooks/init/claude.rs:1-215]`.

### Cursor (`src/hooks/init/cursor.rs`)
Inserts `preToolUse` hook configurations into `~/.cursor/hooks.json`, ensuring legacy script paths (`rtk-rewrite.sh`) are cleanly migrated to native binary commands (`rtk hook cursor`) `[src/hooks/init/cursor.rs:15-108]`.

### Factory Droid (`src/hooks/init/droid.rs`)
Resolves config locations while honoring `$FACTORY_HOME_OVERRIDE`, selecting between root `hooks.json` and nested `settings.json` based on Droid's merge precedence rules `[src/hooks/init/droid.rs:19-136]`.

### Gemini (`src/hooks/init/gemini.rs`)
Installs global hook scripts in `~/.gemini/hooks/`, writes `GEMINI.md` awareness documentation, and safely patches `settings.json` under `BeforeTool` with parse failure fallbacks `[src/hooks/init/gemini.rs:22-152]`.

### Trae (`src/hooks/init/trae.rs`)
Preflights and validates JSON structures across `.trae/hooks.json` and optional `.trae-cn/hooks.json` directories before executing atomic writes with automatic `.json.bak` backups `[src/hooks/init/trae.rs:23-165]`.

Sources: `[src/hooks/init/claude.rs:1-215]`, `[src/hooks/init/cursor.rs:15-108]`, `[src/hooks/init/droid.rs:19-136]`, `[src/hooks/init/gemini.rs:22-152]`, `[src/hooks/init/trae.rs:23-165]`

---

# Page: Settings Files and Integrity Verification

# Settings Files and Integrity Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analytics/gain.rs](src/analytics/gain.rs)
- [src/analytics/session_cmd.rs](src/analytics/session_cmd.rs)
- [src/core/constants.rs](src/core/constants.rs)
- [src/hooks/hook_check.rs](src/hooks/hook_check.rs)
- [src/hooks/trust.rs](src/hooks/trust.rs)
- [tests/hook_config_io_test.rs](tests/hook_config_io_test.rs)
- [tests/hook_detection_multi_agent_test.rs](tests/hook_detection_multi_agent_test.rs)

</details>



This page details the technical implementation of automatic `settings.json` patching in RTK, including auto-patching mechanisms, backup systems, idempotency guarantees, and atomic write operations for AI coding agents. It also covers the `src/hooks/hook_check.rs` module for detecting outdated or missing hooks, the `src/hooks/integrity.rs` module for runtime verification, the `src/hooks/trust.rs` module for project-local filter security, and the `rtk verify` command.

Sources: `[src/hooks/init/mod.rs:1-15]()`, `[src/hooks/hook_check.rs:1-10]()`, `[src/hooks/trust.rs:1-15]()`

---

## settings.json Structure and Agent Configuration

AI coding agents read configuration files to discover registered hooks. Claude Code reads `~/.claude/settings.json`, while other agents utilize their respective configuration directories and JSON schemas. RTK modifies these files to register the interception hooks (`PreToolUse` or equivalent) that enable transparent command rewriting.

| Agent | Configuration Key | Hook Command |
|-------|-------------------|--------------|
| **Claude Code** | `PreToolUse` | `rtk hook claude` |
| **Cursor** | `PreToolUse` | `rtk hook cursor` |
| **Copilot CLI** | `PreToolUse` | `rtk hook copilot` |
| **Antigravity** | `PreToolUse` | `rtk hook antigravity` |
| **Droid** | `Execute` | `rtk hook droid` |
| **Trae** | `RunCommand` | `rtk hook trae` |
| **Vibe** | `bash` | `rtk hook vibe` |

RTK registers native binary commands like `rtk hook claude` within the settings arrays to ensure RTK operates as a pre-tool execution interceptor.

Sources: `[src/hooks/constants.rs:5-35]()`, `[src/hooks/constants.rs:71-87]()`

---

## Patch Modes and Results

The patching behavior is governed by `rtk init` flags which determine how configuration files are modified.

### PatchMode (Configuration)
The `PatchMode` enum controls user interaction during `rtk init` execution `[src/hooks/init/mod.rs:119-124]()`:
- **Ask (Default)**: Prompts the user interactively before modifying files.
- **Auto (`--auto-patch`)**: Patches configuration files immediately without prompting.
- **Skip (`--no-patch`)**: Prints manual instructions and skips file modification.

### PatchResult (Outcome)
The `PatchResult` enum indicates the outcome of a patching operation `[src/hooks/init/mod.rs:135-142]()`:
- `PatchResult::Patched`: Hook was added successfully.
- `PatchResult::AlreadyPresent`: Hook was already registered in `settings.json`.
- `PatchResult::Declined`: User declined the interactive prompt.
- `PatchResult::Skipped`: `--no-patch` flag suppressed modification.
- `PatchResult::WouldPatch`: Dry-run mode indicated that a patch would occur.

Sources: `[src/hooks/init/mod.rs:119-124]()`, `[src/hooks/init/mod.rs:135-142]()`

---

## Patching Architecture and Idempotency

RTK ensures that repeated `rtk init` executions remain idempotent, preventing duplicate hook entries or corrupted JSON state through atomic writes and backup generation.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserRunRtkInit"] --> B["DetermineAgentAndMode"]
    end

    subgraph "CodeEntitySpace"
        B --> C["src/hooks/init/mod.rs"]
        C --> D["std::fs::read_to_string"]
        D --> E["serde_json::from_str"]
        E --> F{"HookAlreadyPresent"}
        F -- "No" --> G["CreateBackupFile"]
        G --> H["serde_json::to_string_pretty"]
        H --> I["tempfile::NamedTempFile"]
        I --> J["AtomicRename"]
        J --> K["src/hooks/integrity::store_hash"]
        F -- "Yes" --> L["ReportAlreadyPresent"]
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram 1: Settings Patching Flow and Code Entities**

Sources: `[src/hooks/init/mod.rs:1-15]`, `[src/hooks/init/mod.rs:119-142]`, `[src/hooks/integrity.rs:68-108]()`

---

## Hook Status and Warnings (`hook_check.rs`)

The `src/hooks/hook_check.rs` module detects whether RTK hooks are installed and warns users if they are outdated or missing.

### HookStatus
The `HookStatus` enum represents the installation state `[src/hooks/hook_check.rs:10-18]()`:
- `HookStatus::Ok`: Hook is installed and matches `CURRENT_HOOK_VERSION` (`[src/hooks/hook_check.rs:6]()`).
- `HookStatus::Outdated`: Hook exists but carries an older version tag or is unreadable.
- `HookStatus::Missing`: No hook file found while Claude Code is installed.

### Warning Rate Limiting
- **`status()`**: Delegates to agent-specific probes (`[src/hooks/hook_check.rs:22-48]()`) to inspect active hook registration.
- **`maybe_warn()`**: Invokes `check_and_warn()` non-blockingly during CLI startup (`[src/hooks/hook_check.rs:51-54]()`).
- **Rate Limit Marker**: Stored at `~/.local/share/rtk/.hook_warn_last` to ensure warnings print at most once per 24 hours (`[src/hooks/hook_check.rs:7-114]()`).

Sources: `[src/hooks/hook_check.rs:1-115]()`

---

## Hook Integrity Verification (`integrity.rs` and `rtk verify`)

RTK verifies the cryptographic integrity of installed hook files to prevent unauthorized modifications.

### IntegrityStatus
The `IntegrityStatus` enum tracks hook verification states (`[src/hooks/integrity.rs:28-39]()`):
- `IntegrityStatus::Verified`: Computed SHA-256 hash matches stored baseline.
- `IntegrityStatus::Tampered`: Hash mismatch indicates external modification.
- `IntegrityStatus::NoBaseline`: Hook exists without a corresponding `.rtk-hook.sha256` file.
- `IntegrityStatus::NotInstalled`: Neither hook nor hash baseline exist.
- `IntegrityStatus::OrphanedHash`: Baseline hash file exists but the hook script was deleted.

### Key Functions
- **`compute_hash_bytes(bytes)`**: Computes SHA-256 digests.
- **`store_hash(hook_path)`**: Generates and writes `.rtk-hook.sha256`, marking it read-only on Unix systems `[src/hooks/integrity.rs:68-108]()`.
- **`verify_hook_at(hook_path)`**: Compares current file content hashes against the stored baseline `[src/hooks/integrity.rs:143-162]()`.

Sources: `[src/hooks/integrity.rs:1-194]()`

---

## Project Filter Trust Model (`src/hooks/trust.rs`)

Project-local TOML filter files (`.rtk/filters.toml`) can alter how command output is parsed or hidden. To mitigate malicious injections via shared repositories, RTK implements a trust-before-load model.

### TrustStore and TrustStatus
- **`TrustStore`**: Persists trusted filter SHA-256 hashes in `trusted_filters.json` within the RTK data directory (`[src/hooks/trust.rs:27-54]()`).
- **`TrustStatus`**: Evaluates to `Trusted`, `Untrusted`, `ContentChanged { expected, actual }`, or `EnvOverride` (`[src/hooks/trust.rs:39-45]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LoadProjectFilters"] --> B["EvaluateFilterTrust"]
    end

    subgraph "CodeEntitySpace"
        B --> C["src/hooks/trust.rs::check_trust_with_content"]
        C --> D{"CheckEnvOverride"}
        D -- "RTK_TRUST_PROJECT_FILTERS=1 in CI" --> E["TrustStatus::EnvOverride"]
        D -- "Standard Mode" --> F["std::fs::read"]
        F --> G["canonical_key"]
        G --> H["read_store"]
        H --> I["src/hooks/integrity::compute_hash_bytes"]
        I --> J{"HashMatchesStored?"}
        J -- "Yes" --> K["TrustStatus::Trusted"]
        J -- "No / Missing" --> L["TrustStatus::Untrusted or ContentChanged"]
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram 2: Trust Verification Flow and Code Entities**

### Trust Enforcement API
- **`check_trust_with_content(filter_path)`**: Reads the filter file once, calculates its hash, validates it against the trust store, and returns the content only if trusted (`[src/hooks/trust.rs:105-166]()`).
- **`trust_filter_with_hash(filter_path, hash)`**: Records user authorization by persisting the canonical path and SHA-256 digest (`[src/hooks/trust.rs:168-182]()`).

Sources: `[src/hooks/trust.rs:1-184]()`

---

# Page: Awareness Files and Suggest Hook

# Awareness Files and Suggest Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/rtk-rewrite.sh](.claude/hooks/rtk-rewrite.sh)
- [.claude/hooks/rtk-suggest.sh](.claude/hooks/rtk-suggest.sh)
- [hooks/antigravity/README.md](hooks/antigravity/README.md)
- [hooks/claude/README.md](hooks/claude/README.md)
- [hooks/cline/README.md](hooks/cline/README.md)
- [hooks/kilocode/README.md](hooks/kilocode/README.md)
- [hooks/rtk-awareness-full.md](hooks/rtk-awareness-full.md)
- [hooks/rtk-awareness-high.md](hooks/rtk-awareness-high.md)
- [hooks/rtk-awareness.md](hooks/rtk-awareness.md)
- [hooks/vibe/README.md](hooks/vibe/README.md)
- [hooks/windsurf/README.md](hooks/windsurf/README.md)
- [scripts/benchmark.sh](scripts/benchmark.sh)
- [scripts/test-all.sh](scripts/test-all.sh)

</details>



## Purpose and Scope

This page documents the **suggest hook** (`.claude/hooks/rtk-suggest.sh`), an alternative LLM integration approach that uses `systemMessage` reminders instead of automatic command rewriting. Unlike the auto-rewrite hook covered in [7.1 Hook System Architecture](), which achieves high RTK adoption by transparently modifying commands using the `rtk rewrite` binary, the suggest hook informs Claude Code of RTK availability and lets the LLM decide whether to use it.

The suggest hook is primarily used when users want to maintain visibility into raw tool outputs while still receiving optimization hints. This page also details the **awareness files** (`hooks/rtk-awareness.md`, `hooks/rtk-awareness-high.md`, `hooks/rtk-awareness-full.md`), which provide prompt-level guidance to LLMs about RTK's functionality and output condensation. These files are integrated into various agent configurations, including Claude Code, Vibe, Kilo Code, Cline, and Windsurf.

Sources: [.claude/hooks/rtk-suggest.sh:1-5](), [.claude/hooks/rtk-rewrite.sh:1-14](), [hooks/rtk-awareness.md:1-8](), [hooks/rtk-awareness-high.md:1-20](), [hooks/claude/README.md:10-11]()

---

## Auto-Rewrite vs. Suggest: Core Difference

The two hook approaches differ fundamentally in their integration strategy and how they communicate with the LLM:

| Aspect | Auto-Rewrite (`rtk-rewrite.sh`) | Suggest (`rtk-suggest.sh`) |
|--------|----------------------------------|----------------------------|
| **Hook Output** | `updatedInput` with rewritten command | `systemMessage` with suggestion text |
| **LLM Awareness** | Transparent (LLM never sees the rewrite) | Explicit (LLM receives reminder message) |
| **Adoption Rate** | High (commands always rewritten) | Moderate (LLM decides case-by-case) |
| **Source of Truth** | Delegates to `rtk rewrite` binary | Hardcoded regex in shell script |
| **User Experience** | Zero configuration, automatic savings | Visible suggestions, requires LLM cooperation |
| **Installation** | `rtk init --global` (default) | Manual (not default mode) |

Sources: [.claude/hooks/rtk-suggest.sh:1-150](), [.claude/hooks/rtk-rewrite.sh:1-107]()

---

## Suggest Hook Architecture

The suggest hook follows the same `PreToolUse` hook lifecycle as auto-rewrite but emits a different JSON structure to the agent. It extracts the command from the JSON input using `jq` and performs local pattern matching.

### Data Flow: Suggestion Lifecycle

The diagram below illustrates how `.claude/hooks/rtk-suggest.sh` interacts with Claude Code and the `rtk` binary.

```mermaid
sequenceDiagram
    participant CC as "Claude Code"
    participant Hook as "rtk-suggest.sh"
    participant RTK as "rtk binary"
    participant Native as "Native Tool"
    
    CC->>Hook: "PreToolUse: Bash"
    Hook->>Hook: "Extract command via jq"
    Hook->>Hook: "Regex Pattern match"
    
    alt "Pattern matches"
        Hook->>CC: "hookSpecificOutput with systemMessage"
        CC->>CC: "Display systemMessage to LLM"
        
        alt "LLM rewrites prompt"
            CC->>RTK: "rtk git status"
            RTK->>Native: "git status"
            Native-->>RTK: "Raw output"
            RTK-->>CC: "Filtered output"
        else "LLM ignores"
            CC->>Native: "git status"
            Native-->>CC: "Full output"
        end
    else "No pattern match"
        Hook->>CC: "exit 0 (allow as-is)"
        CC->>Native: "git status"
        Native-->>CC: "Full output"
    end
```

**Key Differences from Auto-Rewrite:**
- Uses `systemMessage` instead of `updatedInput` [.claude/hooks/rtk-suggest.sh:148-150]().
- Claude Code displays the suggestion to the LLM in the system context [.claude/hooks/rtk-suggest.sh:142-150]().
- LLM can choose to ignore the suggestion and execute the original command [.claude/hooks/rtk-suggest.sh:137-139]().

Sources: [.claude/hooks/rtk-suggest.sh:1-150](), [.claude/hooks/rtk-rewrite.sh:85-107]()

---

## Pattern Matching Logic

The suggest hook uses regex-based pattern matching to detect RTK-compatible commands. Unlike auto-rewrite, which delegates to the `rtk rewrite` subcommand [.claude/hooks/rtk-rewrite.sh:50](), the suggest hook contains its own pattern logic in the shell script.

### Command Detection Pipeline

The script processes the input command through a series of conditional checks to determine if an RTK equivalent exists.

```mermaid
flowchart TD
    Input["INPUT=$(cat)"]
    Empty{"CMD empty?"}
    SkipRTK{"Already rtk?"}
    SkipHeredoc{"Heredoc/complex?"}
    Match["Pattern matching (grep -qE)"]
    
    Git["Git commands"]
    GH["GitHub CLI"]
    Cargo["Cargo commands"]
    Files["File operations"]
    JS["JS/TS tooling"]
    Containers["Container tooling"]
    Network["Network tooling"]
    Pnpm["pnpm package management"]
    
    GenSuggestion["Generate SUGGESTION string"]
    Output["jq -n systemMessage output"]
    Exit0["exit 0 (no suggestion)"]
    
    Input-->Empty
    Empty-->|"yes"|Exit0
    Empty-->|"no"|SkipRTK
    SkipRTK-->|"rtk *"|Exit0
    SkipRTK-->|"no"|SkipHeredoc
    SkipHeredoc-->|"<< heredoc"|Exit0
    SkipHeredoc-->|"no"|Match
    
    Match-->Git
    Match-->GH
    Match-->Cargo
    Match-->Files
    Match-->JS
    Match-->Containers
    Match-->Network
    Match-->Pnpm
    
    Git-->GenSuggestion
    GH-->GenSuggestion
    Cargo-->GenSuggestion
    Files-->GenSuggestion
    JS-->GenSuggestion
    Containers-->GenSuggestion
    Network-->GenSuggestion
    Pnpm-->GenSuggestion
    
    GenSuggestion-->|"SUGGESTION set"|Output
    Match-->|"no match"|Exit0
```

Sources: [.claude/hooks/rtk-suggest.sh:8-141]()

### Pattern Categories

The suggest hook recognizes several command categories with specific regex patterns:

| Category | Commands Detected | Example Input | Example Suggestion |
|----------|-------------------|---------------|-------------------|
| **Git** | status, diff, log, add, commit, push, pull, branch, fetch, stash, show | `git status` | `rtk git status` |
| **GitHub CLI** | pr, issue, run | `gh pr view` | `rtk gh pr view` |
| **Cargo** | test, build, clippy, check, install, nextest, fmt | `cargo test` | `rtk cargo test` |
| **File Operations** | cat→read, grep, ls, tree, find, diff, head | `cat main.rs` | `rtk read main.rs` |
| **JS/TS Tooling** | vitest, tsc, lint, eslint, prettier, playwright, prisma | `npx tsc` | `rtk tsc` |
| **Containers** | docker ps/images/logs, kubectl get/logs | `docker ps` | `rtk docker ps` |
| **Network** | curl, wget | `curl example.com` | `rtk curl example.com` |
| **pnpm** | list, ls, outdated | `pnpm list` | `rtk pnpm list` |

**Transformation Logic Examples:**
- **cat to read**: `cat file.rs` is suggested as `rtk read file.rs` [.claude/hooks/rtk-suggest.sh:75-76]().
- **head to read**: `head -n 20 file.txt` is parsed and suggested as `rtk read file.txt --head-lines 20` [.claude/hooks/rtk-suggest.sh:89-92]().
- **pnpm test**: Suggested as `rtk vitest` if vitest or pnpm test is detected [.claude/hooks/rtk-suggest.sh:100-101]().

Sources: [.claude/hooks/rtk-suggest.sh:31-134]()

---

## JSON Output Structure

When a pattern matches, the suggest hook outputs a `systemMessage` to Claude Code using `jq` [.claude/hooks/rtk-suggest.sh:142-150]():

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "allow",
    "systemMessage": "⚡ RTK available: `rtk git status` (token-optimized output)"
  }
}
```

**Field Semantics:**
- `hookEventName`: Always `"PreToolUse"` [.claude/hooks/rtk-suggest.sh:146]().
- `permissionDecision`: Always `"allow"` [.claude/hooks/rtk-suggest.sh:147]().
- `systemMessage`: Displayed to the LLM as a hint containing the suggested command [.claude/hooks/rtk-suggest.sh:148]().

Sources: [.claude/hooks/rtk-suggest.sh:142-150]()

---

## Awareness Files

Awareness files are Markdown documents that provide prompt-level guidance to LLMs about RTK's output condensation and available meta-commands. These files are installed by `rtk init` into agent-specific locations and are crucial for agents that do not support programmatic hooks.

### Awareness Levels

RTK provides multiple levels of awareness files, each offering a different amount of detail:

1.  **`hooks/rtk-awareness.md` (Minimal)**:
    *   Focuses solely on command output condensation.
    *   Instructs the LLM to treat condensed output as complete and to use `rtk bypass <cmd>` only when output is unusable.
    *   Example content: "Command output here is condensed to save tokens, keeping every signal and dropping costly noise." [hooks/rtk-awareness.md:3-4]()

2.  **`hooks/rtk-awareness-high.md` (High)**:
    *   Includes the minimal awareness content plus details explaining RTK as a CLI proxy.
    *   Introduces RTK meta-commands like `rtk gain`, `rtk bypass <cmd>`, `RTK_DISABLED=1 <cmd>`, and `rtk discover`.

3.  **`hooks/rtk-awareness-full.md` (Full)**:
    *   Includes all content from `rtk-awareness-high.md`.
    *   Explicitly instructs the LLM to prefix *every* shell command with `rtk`. Used for agents that rely solely on prompt-level guidance without programmatic hooks.
    *   Example content: "Prefix every shell command with `rtk`: `rtk git status`, `rtk cargo test`..." [hooks/rtk-awareness-full.md:3-4]()

### Integration with Agents

The `rtk init` command installs the appropriate awareness file based on the agent and configuration:

*   **Claude Code**: Embedded into `CLAUDE.md` by `rtk init` [hooks/claude/README.md:10-11]().
*   **Mistral Vibe**: Installed as a system prompt at `~/.vibe/prompts/rtk.md` [hooks/vibe/README.md:13-14]().
*   **Kilo Code**: Installs `rtk-awareness-full.md` to `.kilocode/rules/rtk-rules.md` [hooks/kilocode/README.md:8-9]().
*   **Cline / Roo Code**: Installs `rtk-awareness-full.md` to `.clinerules` [hooks/cline/README.md:8-9]().
*   **Windsurf (Cascade)**: Installs `rtk-awareness-full.md` to `.windsurfrules` [hooks/windsurf/README.md:8-9]().
*   **Google Antigravity**: Installs selected awareness file as `rules/AGENTS.md` inside the plugin workspace [hooks/antigravity/README.md:7-9]().

Sources: [hooks/rtk-awareness.md:1-8](), [hooks/rtk-awareness-high.md:1-20](), [hooks/claude/README.md:10-11](), [hooks/vibe/README.md:13-15](), [hooks/kilocode/README.md:7-9](), [hooks/cline/README.md:7-9](), [hooks/windsurf/README.md:7-9](), [hooks/antigravity/README.md:7-9]()

---

## Limitations and Trade-offs

### Pattern Synchronization Risk

The suggest hook's shell-embedded patterns [.claude/hooks/rtk-suggest.sh:31-134]() can drift out of sync with the authoritative Rust registry used by `rtk rewrite`. While the rewrite hook automatically supports any new command added to `src/discover/registry.rs`, the suggest hook requires manual shell script updates.

### Adoption Rate

Empirical observation shows that the suggest hook achieves lower adoption than auto-rewrite because the LLM may ignore the `systemMessage` if conversation context is long or explicit instructions override tool usage. For production environments where token reduction is the primary goal, the **Auto-Rewrite Hook** (`rtk-rewrite.sh`) is recommended [.claude/hooks/rtk-rewrite.sh:50-51]().

Sources: [.claude/hooks/rtk-suggest.sh:1-150](), [.claude/hooks/rtk-rewrite.sh:1-10]()

---

# Page: Uninstallation

# Uninstallation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/proxy/overview.md](docs/guide/proxy/overview.md)
- [hooks/hermes/rtk-rewrite/__init__.py](hooks/hermes/rtk-rewrite/__init__.py)
- [hooks/hermes/tests/test_rtk_rewrite_plugin.py](hooks/hermes/tests/test_rtk_rewrite_plugin.py)
- [hooks/pi/rtk.ts](hooks/pi/rtk.ts)
- [src/hooks/init/claude.rs](src/hooks/init/claude.rs)
- [src/hooks/init/codex.rs](src/hooks/init/codex.rs)
- [src/hooks/init/cursor.rs](src/hooks/init/cursor.rs)
- [src/hooks/init/droid.rs](src/hooks/init/droid.rs)
- [src/hooks/init/gemini.rs](src/hooks/init/gemini.rs)
- [src/hooks/init/hermes.rs](src/hooks/init/hermes.rs)
- [src/hooks/init/mod.rs](src/hooks/init/mod.rs)
- [src/hooks/init/pi.rs](src/hooks/init/pi.rs)
- [src/hooks/init/trae.rs](src/hooks/init/trae.rs)
- [src/hooks/init/vibe.rs](src/hooks/init/vibe.rs)
- [src/hooks/session_start.rs](src/hooks/session_start.rs)
- [src/llm_proxy.rs](src/llm_proxy.rs)

</details>



This document describes the complete removal of RTK's LLM agent integrations, specifically focusing on the `rtk init --uninstall` command. Uninstallation reverses the hook installation and configuration performed during setup by removing all RTK artifacts from agent-specific directories and cleaning up configuration files like `settings.json` for Claude Code and Cursor, alongside proxy base URL settings and ownership-tracked instruction files [src/hooks/init/claude.rs:1-210](), [src/hooks/init/codex.rs:1-30]().

---

## Overview

RTK provides a comprehensive uninstallation command that removes all integration artifacts across supported agents (Claude Code, OpenCode, Cursor, Gemini, Codex, Hermes, Pi, Mistral Vibe, Google Antigravity, Factory Droid, Trae, Copilot, Cline, Windsurf, Kilo Code):

```bash
rtk init --uninstall            # Removes project-local installations
rtk init --global --uninstall   # Removes global installations
```

The uninstallation process is agent-specific and handles both global and project-scoped installations. This command executes a multi-step cleanup process:
- Removes the thin-delegate hook scripts or configuration references [src/hooks/constants.rs:5-10]().
- Cleans up integration files, such as `RTK.md` and `@RTK.md` references in `CLAUDE.md` [src/hooks/init/claude.rs:82-149]().
- Removes the RTK hook entry from `settings.json` and selectively scrubs the proxy on-ramp environment variable `env.ANTHROPIC_BASE_URL` when it points to the local RTK daemon (`http://127.0.0.1:8080`) [src/hooks/init/claude.rs:151-204]().
- Handles specialized cleanup like Codex's owned-marker validation for `RTK.md` files [src/hooks/init/codex.rs:10-30]().
- Cleans up plugin files and hook registrations for Cursor, Gemini, OpenCode, Pi, Hermes, Vibe, Droid, Antigravity, Trae, and Copilot [src/hooks/init/mod.rs:43-70]().

Sources: [src/hooks/init/claude.rs:1-204](), [src/hooks/init/mod.rs:43-70](), [src/hooks/init/codex.rs:10-30]()

---

## Uninstallation Flow

The following diagram illustrates the uninstallation logic, showing how the system tracks removed artifacts and cleans up proxy environment configurations.

### Uninstallation Logic Flow
```mermaid
flowchart TB
    Start["rtk init --uninstall [--global] [--agent <agent>]"]
    
    Start --> DispatchAgent{"Dispatch based on agent type"}
    
    subgraph AgentSpecificUninstall
        DispatchAgent --> ClaudeUninstall["claude::remove_settings_entries()"]
        DispatchAgent --> CodexUninstall["codex::uninstall_codex()"]
        DispatchAgent --> CursorUninstall["cursor::remove_cursor_hooks()"]
        DispatchAgent --> GeminiUninstall["gemini::uninstall_gemini()"]
        DispatchAgent --> OpenCodeUninstall["opencode::remove_opencode_plugin()"]
        DispatchAgent --> PiUninstall["pi::uninstall_pi_mode()"]
        DispatchAgent --> HermesUninstall["hermes::uninstall_hermes()"]
        DispatchAgent --> VibeUninstall["vibe::uninstall_vibe()"]
        DispatchAgent --> AntigravityUninstall["antigravity::uninstall_antigravity_mode()"]
        DispatchAgent --> TraeUninstall["trae::uninstall_trae_mode()"]
        DispatchAgent --> DroidUninstall["droid::uninstall_droid()"]
        
        ClaudeUninstall --> RemoveHook["Remove hook from SETTINGS_JSON"]
        ClaudeUninstall --> RemoveProxyEnv["Remove env.ANTHROPIC_BASE_URL if pointing to RTK daemon"]
        ClaudeUninstall --> RemoveRTKMDRef["Remove RTK_MD_REF from CLAUDE.md"]
        
        CodexUninstall --> VerifyOwner["Verify RTK_MD_OWNED_MARKER or payload digest"]
        CodexUninstall --> RemoveCodexRTKMD["Remove owned RTK.md"]
        
        CursorUninstall --> RemoveCursorFiles["Remove hooks.json entry & old scripts"]
        GeminiUninstall --> RemoveGeminiFiles["Remove Gemini hook script & settings entry"]
        OpenCodeUninstall --> RemoveOpenCodePluginFile["Remove OpenCode plugin file"]
        PiUninstall --> RemovePiExtensionFile["Remove Pi extension file"]
        HermesUninstall --> RemoveHermesPluginDir["Remove Hermes plugin directory and config entry"]
        VibeUninstall --> RemoveVibeFiles["Remove Vibe hooks.toml and prompt file"]
        AntigravityUninstall --> RemoveAntigravityPluginDir["Remove Antigravity plugin directory"]
        TraeUninstall --> RemoveTraeHooks["Remove Trae hooks.json entries"]
        DroidUninstall --> RemoveDroidHooks["Remove Droid hooks.json entries"]
    end
    
    AgentSpecificUninstall --> Report["Generate Report<br/>List all removed items"]
    Report --> AnyRemoved{"Items removed?"}
    AnyRemoved -->|No| NothingMsg["Print: 'RTK was not installed'"]
    AnyRemoved -->|Yes| SuccessMsg["Print: 'RTK uninstalled:'<br/>List each removed item"]
    
    NothingMsg --> End
    SuccessMsg --> End
    
    End["Done"]
```

Sources: [src/hooks/init/claude.rs:151-212](), [src/hooks/init/codex.rs:10-83](), [src/hooks/init/mod.rs:43-70]()

---

## Artifacts Removed

The uninstallation process targets specific files and configuration entries across agents:

| Artifact | Location | Removal Method |
|----------|----------|----------------|
| **Claude Hook** | `SETTINGS_JSON` (`hooks.*`) | `remove_hook_from_json()` via `serde_json` [src/hooks/init/claude.rs:151-183]() |
| **Proxy Base URL** | `SETTINGS_JSON` (`env.ANTHROPIC_BASE_URL`) | `remove_proxy_env_from_json()` if targeting RTK daemon [src/hooks/init/claude.rs:185-204]() |
| **CLAUDE.md Reference** | `CLAUDE.md` | Line-by-line filtering of `@RTK.md` [src/hooks/init/claude.rs:82-149]() |
| **Codex Owned RTK.md** | Project root or Codex home | Ownership verification via `is_rtk_authored_md()` [src/hooks/init/codex.rs:64-83]() |
| **Cursor Hooks** | `~/.cursor/hooks.json` | JSON path removal via `remove_cursor_hook_from_json()` [src/hooks/init/cursor.rs:188-193]() |
| **OpenCode Plugin** | `~/.config/opencode/plugins/rtk.ts` | `fs::remove_file` [src/hooks/init/opencode.rs:10-55]() |
| **Gemini Hook** | `~/.gemini/settings.json` / hooks dir | `fs::remove_file` and JSON cleaning [src/hooks/init/gemini.rs:1-197]() |
| **Hermes Plugin** | `~/.hermes/plugins/rtk-rewrite/` | `fs::remove_dir_all` [src/hooks/init/hermes.rs:10-50]() |
| **Pi Extension** | `.pi/extensions/rtk.ts` or `~/.pi/agent/extensions/rtk.ts` | `fs::remove_file` [hooks/pi/rtk.ts:1-137]() |
| **Droid Hook** | `~/.factory/hooks.json` or `settings.json` | JSON path removal via `remove_droid_hook_from_file()` [src/hooks/init/droid.rs:174-182]() |
| **Trae Hook** | `.trae/hooks.json` or `~/.trae/hooks.json` | JSON entry pruning [src/hooks/init/trae.rs:1-189]() |

Sources: [src/hooks/init/claude.rs:151-204](), [src/hooks/init/codex.rs:64-83](), [src/hooks/init/cursor.rs:188-193](), [src/hooks/init/droid.rs:174-182](), [src/hooks/init/trae.rs:1-189]()

---

## Configuration Cleanup Logic

### Settings and Proxy Environment Cleanup
When uninstalling from Claude Code or compatible agents, RTK performs a precise JSON surgery. It removes pre-tool-use hooks and inspects `env.ANTHROPIC_BASE_URL` [src/hooks/init/claude.rs:185-204](). If the base URL points specifically to the local RTK proxy daemon (`http://127.0.0.1:8080`), it is scrubbed so that subsequent runs do not attempt to reach a stopped proxy [src/hooks/init/claude.rs:189-204](). User-defined custom proxy base URLs pointing elsewhere are preserved [src/hooks/init/claude.rs:185-188]().

### Configuration Scrubbing Algorithm
```mermaid
flowchart TB
    Start["remove_settings_entries()"]
    
    Start --> Read["Read SETTINGS_JSON"]
    Read --> Parse["Parse to serde_json::Value"]
    
    Parse --> HookCleanup["remove_hook_from_json()<br/>Surgically remove RTK command hooks"]
    HookCleanup --> ProxyCleanup["remove_proxy_env_from_json()<br/>Check env.ANTHROPIC_BASE_URL == rtk_url"]
    
    ProxyCleanup --> MatchURL{"Matches RTK proxy URL?"}
    MatchURL -->|Yes| RemoveEnv["Remove ANTHROPIC_BASE_URL from env object"]
    MatchURL -->|No| KeepEnv["Preserve user base URL"]
    
    RemoveEnv --> CheckEmpty{"env object empty?"}
    CheckEmpty -->|Yes| DropEnvKey["Remove env key from root"]
    CheckEmpty -->|No| Save
    KeepEnv --> Save
    
    DropEnvKey --> Save["Serialize updated JSON & atomic write"]
    Save --> End["Return SettingsRemoval status"]
```

Sources: [src/hooks/init/claude.rs:151-212]()

---

## Code Entity Mapping

This diagram maps the uninstallation subsystems to specific code structures and modules within the `rtk` codebase.

### Code Entity Space Map
```mermaid
graph TB
    CLI["CLI Command: rtk init --uninstall"]
    
    subgraph "src/hooks/init/"
        ModModule["mod.rs: InitContext, PatchMode"]
        ClaudeModule["claude.rs: remove_hook_from_json(), remove_proxy_env_from_json()"]
        CodexModule["codex.rs: uninstall_codex(), is_rtk_authored_md()"]
        CursorModule["cursor.rs: remove_cursor_hooks()"]
        GeminiModule["gemini.rs: uninstall_gemini()"]
        DroidModule["droid.rs: remove_droid_hook_from_file()"]
        TraeModule["trae.rs: uninstall_trae_mode()"]
    end
    
    subgraph "Filesystem Targets"
        SettingsJson["settings.json"]
        ClaudeMd["CLAUDE.md (@RTK.md)"]
        CodexRtkMd["RTK.md (Codex owned)"]
        CursorHooksJson["hooks.json"]
    end
    
    CLI --> ModModule
    ModModule --> ClaudeModule
    ModModule --> CodexModule
    ModModule --> CursorModule
    ModModule --> GeminiModule
    ModModule --> DroidModule
    ModModule --> TraeModule
    
    ClaudeModule -.->|patch & clean| SettingsJson
    ClaudeModule -.->|strip ref| ClaudeMd
    CodexModule -.->|verify & delete| CodexRtkMd
    CursorModule -.->|patch| CursorHooksJson
```

Sources: [src/hooks/init/mod.rs:1-70](), [src/hooks/init/claude.rs:151-204](), [src/hooks/init/codex.rs:64-112]()

---

## Manual Cleanup (Instruction-Based Agents)

For instruction-based agents (e.g., Cline, Windsurf, Kilo Code), RTK embeds awareness rules inside project documentation files rather than dynamic hooks. Consequently, `rtk init --uninstall` leaves these documentation blocks untouched to prevent accidental deletion of user edits [src/hooks/init/instructions_agents.rs:1-176](). Users can manually remove the `rtk-instructions` block bounded by `<!-- rtk-instructions -->` comments from files like `.clinerules` or `.windsurfrules` [src/hooks/init/mod.rs:114-118]().

Sources: [src/hooks/init/mod.rs:114-118](), [src/hooks/init/instructions_agents.rs:1-176]()

---

# Page: Plugin Integrations (OpenCode, Pi, Hermes, openclaw)

# Plugin Integrations (OpenCode, Pi, Hermes, openclaw)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/README.md](hooks/README.md)
- [hooks/claude/rtk-rewrite.sh](hooks/claude/rtk-rewrite.sh)
- [hooks/claude/test-rtk-rewrite.sh](hooks/claude/test-rtk-rewrite.sh)
- [hooks/hermes/rtk-rewrite/__init__.py](hooks/hermes/rtk-rewrite/__init__.py)
- [hooks/hermes/tests/test_rtk_rewrite_plugin.py](hooks/hermes/tests/test_rtk_rewrite_plugin.py)
- [hooks/opencode/README.md](hooks/opencode/README.md)
- [hooks/opencode/rtk.test.mjs](hooks/opencode/rtk.test.mjs)
- [hooks/opencode/rtk.ts](hooks/opencode/rtk.ts)
- [hooks/pi/rtk.ts](hooks/pi/rtk.ts)
- [openclaw/README.md](openclaw/README.md)
- [openclaw/index.ts](openclaw/index.ts)
- [openclaw/openclaw.plugin.json](openclaw/openclaw.plugin.json)
- [openclaw/package.json](openclaw/package.json)
- [src/hooks/init/opencode.rs](src/hooks/init/opencode.rs)
- [src/hooks/permissions_opencode.rs](src/hooks/permissions_opencode.rs)
- [tests/hook_decision_protocol_test.rs](tests/hook_decision_protocol_test.rs)

</details>



This page documents the TypeScript and Python plugin integrations that connect RTK with extensible agent environments—specifically OpenCode, Pi, Hermes, and OpenClaw. These plugins act as thin transport shims that delegate command parsing, rewrite logic, and permission evaluation to the Rust `rtk` binary (`src/discover/registry.rs`, `src/hooks/permissions_opencode.rs`), ensuring a single source of truth for all token optimization rules [hooks/README.md:5-9]().

## Overview and Transport Philosophy

RTK plugin integrations share a common architectural pattern: they run inside the agent process, intercept tool execution events for shell/bash commands, and spawn `rtk` as a subprocess to perform command rewriting [hooks/opencode/rtk.ts:110-135](), [hooks/pi/rtk.ts:41-53](), [openclaw/index.ts:76-108](). 

Rather than duplicating complex filtering or permission logic in TypeScript or Python, the plugins rely entirely on exit codes and JSON responses from the core Rust binary. This guarantees consistent security boundaries, fail-open resilience, and zero drift across different agent ecosystems.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentToolCallEvent"] --> B["PluginInterceptHook"]
    end

    subgraph "CodeEntitySpace"
        B -->|"resolveRtkPath()"| C["hooks/opencode/rtk.ts"]
        B -->|"rewriteCommand()"| D["hooks/pi/rtk.ts"]
        B -->|"tryRewrite()"| E["openclaw/index.ts"]
        C & D & E -->|"subprocess execution"| F["rtk rewrite / hook opencode"]
        F -->|"src/discover/registry.rs"| G["Rust Rewrite Registry"]
        F -->|"src/hooks/permissions_opencode.rs"| H["OpenCode Permission Rules"]
    end

    Sources:
    - hooks/opencode/rtk.ts:45-166
    - hooks/pi/rtk.ts:41-53
    - openclaw/index.ts:76-108
    - src/discover/registry.rs:1-120
    - src/hooks/permissions_opencode.rs:1-120
```

Sources:
- [hooks/README.md:1-35]()
- [hooks/opencode/rtk.ts:45-166]()
- [hooks/pi/rtk.ts:41-53]()
- [openclaw/index.ts:76-108]()

## OpenCode Plugin (TypeScript)

The OpenCode plugin (`hooks/opencode/rtk.ts`) provides native integration with OpenCode 2.0 (`execute.before`) and OpenCode 1.x >= 1.18.29 (`tool.execute.before`) [hooks/opencode/README.md:7-9]().

### Path Discovery and Session Probing

To ensure compatibility across platforms (including Windows and Electron-based OpenCode Desktop), the plugin resolves the `rtk` binary strictly from the system `PATH` (`PATHEXT` on Windows), explicitly ignoring shell-sourced aliases or un-exported paths [hooks/opencode/rtk.ts:31-63](). 

Once resolved, `probeRtkHookOpencode()` runs a cached session probe via `rtk hook opencode --help` [hooks/opencode/rtk.ts:78-92](). If the binary lacks the subcommand or fails to spawn, the plugin disables itself gracefully [hooks/opencode/README.md:15]().

### Subprocess Invocation and In-Place Mutation

When a shell tool call is intercepted, `runHookOpencode()` invokes `rtk hook opencode [--agent <name>] <command>` [hooks/opencode/rtk.ts:110-135](). The plugin passes OpenCode 2.x's `event.agent` name so that agent-specific permission rules (`agent.<name>.permission`) are evaluated alongside root rules [hooks/opencode/rtk.ts:98-102]().

If the Rust binary returns a valid JSON answer containing a modified command, the plugin mutates `event.input.command` (in V2) or `output.args.command` (in V1) in-place [hooks/opencode/README.md:18](). If any error, timeout, or non-JSON output occurs, the plugin fails open, passing the raw command through unchanged [hooks/opencode/README.md:19]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserShellCommand"] --> B["execute.before / tool.execute.before"]
    end

    subgraph "CodeEntitySpace"
        B --> C["tryRewriteCommand() in hooks/opencode/rtk.ts"]
        C --> D["resolveRtkPath()"]
        D --> E["runHookOpencode()"]
        E --> F["execFile('rtk', ['hook', 'opencode', cmd])"]
        F --> G["src/hooks/hook_cmd.rs"]
        G --> H["check_command_with_opencode_rules()"]
        H --> I["Return JSON { command: 'rtk ...' } or {}"]
        I --> J["Mutate event.input.command in-place"]
    end

    Sources:
    - hooks/opencode/rtk.ts:110-172
    - src/hooks/permissions_opencode.rs:91-120
```

Sources:
- [hooks/opencode/rtk.ts:1-172]()
- [hooks/opencode/README.md:1-21]()

## OpenCode Permission Engine

The Rust module `src/hooks/permissions_opencode.rs` mirrors OpenCode's internal permission evaluation model, ensuring RTK never overrides user-defined restrictions [src/hooks/permissions_opencode.rs:1-120]().

### Rule Loading and Precedence

Rules are loaded from project and global `opencode.json` or `opencode.jsonc` files in the exact order OpenCode resolves them [src/hooks/permissions_opencode.rs:121-151](). Root rules load before agent-specific rules, ensuring global security constraints take precedence [src/hooks/permissions_opencode.rs:140-151]().

### Evaluation and Verdicts

The `check_command_with_opencode_rules()` function splits compound or piped shell segments via `split_for_permissions()` and evaluates each segment against loaded wildcard rules (`wildcard_match()`) [src/hooks/permissions_opencode.rs:83-119](). It yields one of four `PermissionVerdict` variants:
- **`Deny`**: If any segment matches a deny rule, the entire command is blocked [src/hooks/permissions_opencode.rs:98-100]().
- **`Ask`**: Triggered by explicit ask rules or when `contains_unattestable_construct()` detects shell redirects or substitutions that cannot be safely decomposed [src/hooks/permissions_opencode.rs:101-104]().
- **`Allow`**: Returned only if all segments explicitly match allow rules [src/hooks/permissions_opencode.rs:110-112]().
- **`Default`**: Applied when no rules match, signaling that the host agent should handle approval [src/hooks/permissions_opencode.rs:106-107]().

Sources:
- [src/hooks/permissions_opencode.rs:1-120]()

## OpenClaw Plugin Package (`openclaw/`)

The OpenClaw plugin package (`@rtk-ai/rtk-rewrite`) integrates RTK into OpenClaw's `exec` tool via `openclaw/index.ts` [openclaw/index.ts:1-140](), [openclaw/package.json:1-10]().

### The `RTK_REWRITE_HOST=openclaw` Protocol

OpenClaw applies its own execution policies (`tools.exec.mode`, `security`, `ask`) to tool parameters [openclaw/README.md:64-67](). To prevent RTK from raising a redundant approval prompt for commands that matched no rule (derived from Claude Code's settings files), the plugin sets `RTK_REWRITE_HOST=openclaw` in the environment when invoking `rtk rewrite` [openclaw/index.ts:76-83]().

In `src/hooks/decision.rs`, this environment variable switches the `ApprovalOwner` to `Delegate`, which relaxes a default `Ask` verdict to an `AllowRewrite` while preserving explicit user-authored `deny` and `ask` rules [openclaw/README.md:68-73]().

### Exit Code Handling

The plugin interprets `rtk rewrite` exit codes as follows [openclaw/index.ts:76-108]():
- **Exit 0**: Rewrite successfully; apply the rewritten command without prompting [openclaw/index.ts:87-89]().
- **Exit 1**: No RTK equivalent; pass through unchanged [openclaw/index.ts:105-106]().
- **Exit 2**: Deny rule matched; block the tool call entirely [openclaw/index.ts:93-95]().
- **Exit 3**: Explicit `ask` rule matched; rewrite the command but attach `requireApproval` metadata so OpenClaw prompts the user [openclaw/index.ts:98-103]().

Sources:
- [openclaw/index.ts:1-140]()
- [openclaw/README.md:1-92]()
- [openclaw/package.json:1-10]()

## Pi Coding Agent Extension (`hooks/pi/rtk.ts`)

The Pi extension (`hooks/pi/rtk.ts`) integrates with the Pi coding agent (and is shared with Oh My Pi via its legacy compatibility layer) [hooks/pi/rtk.ts:1-38]().

### Lifecycle and Version Guard

Upon session initialization, the extension verifies that `rtk` is present in `PATH` and satisfies the minimum semver requirement (`>= 0.23.0`, when `rtk rewrite` was introduced) [hooks/pi/rtk.ts:94-114](). It uses a lightweight local helper `isBashToolCallEvent()` rather than full barrel imports to minimize load-time latency [hooks/pi/rtk.ts:23-31]().

### Tool Interception

The extension listens for `tool_call` events [hooks/pi/rtk.ts:116](). When a bash tool call occurs, it checks for `RTK_DISABLED=1` and existing `rtk` prefixes, then invokes `rewriteCommand()` [hooks/pi/rtk.ts:120-128](). Valid rewrites (exit codes `0` and `3`) mutate `event.input.command` in-place [hooks/pi/rtk.ts:50-52](), [hooks/pi/rtk.ts:128-130]().

Sources:
- [hooks/pi/rtk.ts:1-137]()

## Hermes Python Plugin (`hooks/hermes/rtk-rewrite/__init__.py`)

Hermes integrates through a Python plugin that intercepts terminal tool calls [hooks/README.md:49]().

### Implementation and Fail-Open Safety

The plugin performs a binary check for `rtk` using `shutil.which` during initialization [hooks/hermes/README.md:27-32](). During `pre_tool_call`, it extracts the command string from the terminal tool arguments and spawns `rtk rewrite` via `subprocess.run()` [hooks/hermes/README.md:35]().

It adheres strictly to the fail-open contract: any subprocess failure, timeout, or missing binary logs a warning to `stderr` but allows the original command to execute unhindered [hooks/hermes/README.md:27-32]().

Sources:
- [hooks/README.md:47-51]()

## Summary of Plugin Integration Contracts

The following table summarizes the transport mechanisms, event hooks, and exit code handling across the supported plugin integrations:

| Agent / Plugin | Integration File | Intercepted Event | Rewrite Transport | Exit Code / Verdict Handling |
| :--- | :--- | :--- | :--- | :--- |
| **OpenCode** | `hooks/opencode/rtk.ts` [hooks/opencode/rtk.ts:1]() | `execute.before` / `tool.execute.before` [hooks/opencode/README.md:8]() | `rtk hook opencode` [hooks/opencode/rtk.ts:81]() | JSON command payload or `{}` [hooks/opencode/rtk.test.mjs:42-47]() |
| **OpenClaw** | `openclaw/index.ts` [openclaw/index.ts:1]() | `before_tool_call` (`exec`) [openclaw/index.ts:123-125]() | `rtk rewrite` (`RTK_REWRITE_HOST=openclaw`) [openclaw/index.ts:82-85]() | Exit 0 (allow), Exit 2 (deny), Exit 3 (ask) [openclaw/index.ts:87-104]() |
| **Pi / OMP** | `hooks/pi/rtk.ts` [hooks/pi/rtk.ts:1]() | `tool_call` (`bash`) [hooks/pi/rtk.ts:116]() | `rtk rewrite` [hooks/pi/rtk.ts:46]() | Exit 0/3 (mutate), Exit 1 (passthrough) [hooks/pi/rtk.ts:50-52]() |
| **Hermes** | `hooks/hermes/rtk-rewrite/__init__.py` | `pre_tool_call` (`terminal`) [hooks/README.md:49]() | `rtk rewrite` | Exit 0/3 (mutate), fail-open on error [hooks/hermes/README.md:27-32]() |

Sources:
- [hooks/README.md:47-52]()
- [hooks/opencode/rtk.ts:1-135]()
- [hooks/opencode/rtk.test.mjs:42-47]()
- [hooks/pi/rtk.ts:41-130]()
- [openclaw/index.ts:76-125]()

---

# Page: Pipeline Engine (rtk-engine)

# Pipeline Engine (rtk-engine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/guide/pipelines/errors.md](docs/guide/pipelines/errors.md)
- [docs/guide/pipelines/writing-pipelines.md](docs/guide/pipelines/writing-pipelines.md)
- [docs/guide/resources/editions.md](docs/guide/resources/editions.md)
- [engine/src/pipeline/eval.rs](engine/src/pipeline/eval.rs)
- [engine/src/pipeline/validate.rs](engine/src/pipeline/validate.rs)
- [release-please-config.json](release-please-config.json)
- [src/cmds/dotnet/binlog.rs](src/cmds/dotnet/binlog.rs)
- [src/cmds/dotnet/dotnet_trx.rs](src/cmds/dotnet/dotnet_trx.rs)
- [src/core/pipeline_cmd.rs](src/core/pipeline_cmd.rs)
- [src/core/pipeline_config.rs](src/core/pipeline_config.rs)

</details>



The `rtk-engine` crate (`engine/`) provides the declarative pipeline, rule evaluation, compression methods, and delegation task framework that powers RTK's token reduction capabilities [Cargo.toml:1-4](). Licensed under the Business Source License (BUSL-1.1) with an Additional Use Grant permitting free production use when linked into the main `rtk` binary, the engine operates as a path-agnostic core invoked by the CLI proxy and hook systems [Cargo.toml:1-4](), [src/core/pipeline_config.rs:1-4]().

For detailed documentation on the subsystems outlined below, refer to the following child pages:
- [Pipeline Configuration Format](#8.1) — Document pipeline.toml structure: rules, conditions, directives, commands, shapes and markers (`engine/src/pipeline/`, `src/core/pipeline_config.rs`, `docs/guide/pipelines/`)
- [Compression Methods](#8.2) — Explain `engine/src/methods/`: ansi, cap, dedup, rle, minify_json, toon, md_slim, truncate, grep_group, base64_elide, web_md, lockfile, progress, strip_line_numbers and the method registry/chain/strategy model
- [Pipeline CLI Commands](#8.3) — Document `src/core/pipeline_cmd.rs` and `task_cmd.rs`: `rtk pipeline show`/`validate`/`add`/`promote`/`eval`, shadow installs, secret scanning, and `examples/pipelines/`

---

## 8.1. Pipeline Configuration Format

Pipelines are declared in `pipeline.toml` files located within user configuration directories (`~/.config/rtk/`) or project-local `.rtk/` directories [docs/guide/pipelines/writing-pipelines.md:14-25](). The configuration schema supports sections for `[pipeline]`, rule declarations grouped by site, event, and subject (e.g., `[[hook.after_tool.shell]]`), directives, custom methods, classifiers, and delegation tasks [docs/guide/pipelines/writing-pipelines.md:36-50]().

File loading, trust gating, and fallback mechanisms are managed by `src/core/pipeline_config.rs`, while AST parsing and semantic validation are handled by `engine/src/pipeline/validate.rs` [src/core/pipeline_config.rs:1-13](), [engine/src/pipeline/validate.rs:53-176](). Errors fail closed to prevent invalid state execution, whereas transform rules fail open to ensure agent continuity [docs/guide/pipelines/errors.md:20-25]().

```mermaid
graph TD
    UserConfig["~/.config/rtk/pipeline.toml"] --> LoadPaths["src/core/pipeline_config.rs::load_paths()"]
    ProjectConfig[".rtk/pipeline.toml"] --> LoadPaths
    LoadPaths --> ParseEngine["rtk_engine::pipeline::parse()"]
    ParseEngine --> ValidateEngine["rtk_engine::pipeline::validate::validate()"]
    ValidateEngine --> ResolvedPipeline["rtk_engine::pipeline::resolve::Resolved"]
```
*Sources: [src/core/pipeline_config.rs:131-151](), [engine/src/pipeline/validate.rs:53-65]() *

---

## 8.2. Compression Methods

The engine implements a rich taxonomy of stateless and stateful compression methods inside `engine/src/methods/`. These methods handle ANSI sequence stripping, output capping with tail preservation, duplicate line elimination (dedup), JSON minification, markdown slimming, and language-aware code structure extraction. 

Methods are organized through a method registry and chain execution model that evaluates strategies based on cost classes (`CostClass`) and token budget constraints [engine/src/pipeline/validate.rs:8-10](). Custom filters integrate seamlessly with this pipeline via `src/core/toml_filter.rs` [src/core/pipeline_config.rs:95-96]().

```mermaid
graph TD
    RawOutput["Raw Command Output"] --> MethodRegistry["rtk_engine::registry"]
    MethodRegistry --> AnsiMethod["ansi method"]
    MethodRegistry --> CapMethod["cap method"]
    MethodRegistry --> DedupMethod["dedup method"]
    MethodRegistry --> CustomMethod["toml_filter::command_matches_filter()"]
    AnsiMethod --> CompressedStream["Compressed Output Stream"]
    CapMethod --> CompressedStream
    DedupMethod --> CompressedStream
    CustomMethod --> CompressedStream
```
*Sources: [src/core/pipeline_config.rs:91-97](), [engine/src/pipeline/validate.rs:9-10]() *

---

## 8.3. Pipeline CLI Commands

The CLI surface exposes introspection, verification, and evaluation utilities for pipelines through `src/core/pipeline_cmd.rs` and associated task command modules [src/core/pipeline_cmd.rs:1-2](). Users can inspect active configurations, validate pipeline syntax, perform shadow installs, and run secret scanning across command boundaries [src/core/pipeline_cmd.rs:22-184]().

```mermaid
graph TD
    CLIInvoke["rtk pipeline command"] --> RouteCmd["src/core/pipeline_cmd.rs"]
    RouteCmd --> ShowAction["run_show()"]
    RouteCmd --> ValidateAction["run_validate()"]
    ShowAction --> LoadCLI["pipeline_config::load_for_cli()"]
    ValidateAction --> LoadCLI
    LoadCLI --> EngineValidate["rtk_engine::pipeline::validate"]
```
*Sources: [src/core/pipeline_cmd.rs:13-20](), [src/core/pipeline_cmd.rs:22-184]() *

---

# Page: Pipeline Configuration Format

# Pipeline Configuration Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/pipelines/errors.md](docs/guide/pipelines/errors.md)
- [docs/guide/pipelines/tasks.md](docs/guide/pipelines/tasks.md)
- [docs/guide/pipelines/writing-pipelines.md](docs/guide/pipelines/writing-pipelines.md)
- [engine/src/pipeline/eval.rs](engine/src/pipeline/eval.rs)
- [engine/src/pipeline/validate.rs](engine/src/pipeline/validate.rs)
- [src/core/pipeline_config.rs](src/core/pipeline_config.rs)

</details>



## Purpose and Scope

This document specifies the declarative configuration format for the RTK pipeline engine (`rtk-engine`), defined in `pipeline.toml` and associated files [src/core/pipeline_config.rs:1-12](). It governs how command hooks, proxy payload manipulations, task delegations, and output compression chains are structured, loaded, validated, and executed across user and project scopes [docs/guide/pipelines/writing-pipelines.md:8-32]().

Sources: [src/core/pipeline_config.rs:1-12](), [docs/guide/pipelines/writing-pipelines.md:8-32]()

---

## File Layout and Scope Resolution

Pipeline files are resolved and loaded via `src/core/pipeline_config.rs`, which owns path discovery, trust verification, and fail-open fallback semantics [src/core/pipeline_config.rs:1-4](). 

The load order follows a deterministic priority where later configurations override earlier definitions:
1. Built-in base pipelines (`rtk:default`, `rtk:posthook`, `rtk:proxy`, `rtk:delegate-reads`, `rtk:verbatim-diffs`, `rtk:terse`) [docs/guide/pipelines/writing-pipelines.md:14-16]()
2. User-global configuration: `~/.config/rtk/pipeline.toml` [docs/guide/pipelines/writing-pipelines.md:17]()
3. User-global directory files: `~/.config/rtk/pipelines/*.toml` (lexicographically sorted) [docs/guide/pipelines/writing-pipelines.md:18]()
4. Project-local configuration: `.rtk/pipeline.toml` (trust-gated) [docs/guide/pipelines/writing-pipelines.md:19]()
5. Project-local directory files: `.rtk/pipelines/*.toml` (lexicographically sorted, trust-gated) [docs/guide/pipelines/writing-pipelines.md:20]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["UserGlobalPipeline"] --> B["ProjectLocalPipeline"]
    end

    subgraph "CodeEntitySpace"
    C["load_paths"] --> D["user_pipeline_path"]
    C --> E["user_pipelines_dir"]
    C --> F["project_pipeline_path"]
    C --> G["project_pipelines_dir"]
    D --> H["load_from"]
    E --> H
    F --> H
    G --> H
    H --> I["Resolved"]
    end

    A -.-> C
    B -.-> C
```
*Figure 1: Bridging configuration file locations to `src/core/pipeline_config.rs` resolution routines.*

Sources: [src/core/pipeline_config.rs:115-151](), [docs/guide/pipelines/writing-pipelines.md:12-32]()

---

## Pipeline Configuration Anatomy (TOML Structure)

A complete `pipeline.toml` file is organized into distinct sections mapping to the rule engine's schema [docs/guide/pipelines/writing-pipelines.md:33-51]().

```toml
schema_version = 1

[pipeline]
name = "my-custom-pipeline"
extends = ["rtk:default", "rtk:delegate-reads"]
enabled = true

[[hook.before_tool.read]]
name = "inspect-reads"
when = { file_lines_gt = 500 }
use = ["truncate"]

[[hook.after_tool.shell]]
name = "compress-terminal"
when = { is_rtk_command = false }
use = ["term"]
continue = false

[task.bulk-read]
kind = "summarize"
upstream = "flash"
temperature = 0.2

[upstream.flash]
provider = "google"
model = "gemini-2.5-flash"
api_key_env = "GEMINI_API_KEY"

[guards]
never_worse = true
```

### Top-Level Sections

| Section | Code Representation | Description |
| :--- | :--- | :--- |
| `[pipeline]` | `Scope`, `Resolved` | Metadata, inheritance via `extends`, and global enablement flag [docs/guide/pipelines/writing-pipelines.md:54-61](). |
| `[[hook.<event>.<subject>]]` | `ResolvedRule`, `Position` | Hook execution rules (`before_tool`, `after_tool`) mapped to tool subjects [docs/guide/pipelines/writing-pipelines.md:62-90](). |
| `[[proxy.request.<part>]]` | `ResolvedRule`, `Position` | LLM Proxy payload manipulation rules (`tool_result`, `tool_use`, `assistant`, `cache`) [docs/guide/pipelines/writing-pipelines.md:92-101](). |
| `[[directive]]` | `ResolvedDirective` | System prompt injections delivered to the LLM agent (`awareness_file`) [engine/src/pipeline/validate.rs:18](). |
| `[method.<name>]` | `ResolvedMethod` | Custom compression chains or parameters extending built-in methods [engine/src/pipeline/eval.rs:70-110](). |
| `[classifier.<name>]` | `ResolvedClassifier` | AI judges used by rules for semantic conditional gating [docs/guide/pipelines/tasks.md:67-69](). |
| `[task.<name>]` | `ResolvedTask` | Offloaded model execution instances (`summarize`, `digest`, `generate`) [docs/guide/pipelines/tasks.md:10-33](). |
| `[upstream.<name>]` | `ResolvedUpstream` | Model provider endpoint configurations [docs/guide/pipelines/tasks.md:67-78](). |
| `[override.<name>]` | `ResolvedOverride` | Field-level patching mechanisms for inherited rules or directives [docs/guide/pipelines/writing-pipelines.md:48](). |
| `[guards]` | `ResolvedGuards` | Global safety bounds (e.g., mandatory `never_worse`) [engine/src/pipeline/validate.rs:56-61](). |

Sources: [docs/guide/pipelines/writing-pipelines.md:33-61](), [engine/src/pipeline/validate.rs:35-51](), [engine/src/pipeline/eval.rs:70-110]()

---

## Rules, Conditions, and Actions

Rules dictate transformations or control flows based on runtime facts [engine/src/pipeline/eval.rs:56-127](). Each rule contains an optional `when` condition map, a filter/method execution list (`use`), or a control instruction (`action`) [docs/guide/pipelines/writing-pipelines.md:123-136]().

### Rule Anatomy and Properties

```toml
[[hook.after_tool.shell]]
name     = "term-default"
when     = { is_rtk_command = false }
use      = ["term"]
continue = false
enabled  = true
shadow   = false
```

- `name`: Unique identifier across the resolved pipeline (defaults to the first `use` entry if unambiguous) [docs/guide/pipelines/writing-pipelines.md:135]().
- `when`: Dictionary of conditions that must evaluate to true for the rule to match [docs/guide/pipelines/writing-pipelines.md:136]().
- `use`: Array of method names or method chains resolved via `engine::registry` [engine/src/pipeline/eval.rs:70-110]().
- `action`: Control action override (`rewrite`, `deny`, `passthrough`, `route`) [engine/src/pipeline/eval.rs:8-35]().
- `continue`: Boolean flag determining whether rule evaluation continues to subsequent rules upon a match [engine/src/pipeline/eval.rs:162-164]().
- `shadow`: Executes the rule without modifying the primary output, recording telemetry for analysis [engine/src/pipeline/eval.rs:51-54]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["EvaluateRuleConditions"] --> B["DetermineActionOrTransform"]
    end

    subgraph "CodeEntitySpace"
    C["Facts"] --> D["rule_matches"]
    D --> E["Action::parse"]
    D --> F["resolve_chain"]
    E --> G["DecisionKind::Act"]
    F --> H["DecisionKind::Transform"]
    G --> I["Decision"]
    H --> I
    end

    A -.-> D
    B -.-> E
    B -.-> F
```
*Figure 2: Mapping natural language evaluation logic to `engine::pipeline::eval` functions.*

Sources: [engine/src/pipeline/eval.rs:8-127](), [docs/guide/pipelines/writing-pipelines.md:123-136]()

---

## Tasks, Upstreams, and Directives

### Tasks (`[task.*]`)
Tasks delegate heavy reading, searching, or generation workloads to cheaper model upstreams [docs/guide/pipelines/tasks.md:10-33](). RTK provides three built-in task kinds:

| Kind | Interface | Description |
| :--- | :--- | :--- |
| `summarize` | files + question → bullets | Reads target files and extracts targeted bullet points [docs/guide/pipelines/tasks.md:14](). |
| `digest` | output + question → bullets | Summarizes captured command or search outputs [docs/guide/pipelines/tasks.md:15](). |
| `generate` | spec + reference → file written | Generates code modifications based on references [docs/guide/pipelines/tasks.md:16](). |

### Upstreams (`[upstream.*]`)
Upstreams define model backend endpoints consumed by tasks and judges [docs/guide/pipelines/tasks.md:67-78]().
```toml
[upstream.flash]
provider     = "google"
model        = "gemini-2.5-flash"
api_key_env  = "GEMINI_API_KEY"
timeout_secs = 30
```

### Directives (`[[directive]]`)
Directives inject system-level instructions into agent contexts via channels such as `awareness_file` [src/core/pipeline_config.rs:16-37](), [engine/src/pipeline/validate.rs:18]().

Sources: [docs/guide/pipelines/tasks.md:10-78](), [src/core/pipeline_config.rs:16-37]()

---

## Validation and Diagnostics Engine

The engine performs static analysis on resolved pipeline configurations via `engine::pipeline::validate::validate` [engine/src/pipeline/validate.rs:53-116](). 

### Validation Semantics
- **Transform Rules Fail Open**: Unknown methods or conditions on transform rules produce warnings (`W014`, `W015`) rather than halting execution, allowing the specific rule to become inert while the rest of the pipeline functions [docs/guide/pipelines/errors.md:20-25]().
- **Control Rules Fail Closed**: Control actions (`action = ...`), task definitions, and schema constraints must validate completely; syntax or binding errors result in load-time errors (`E001` through `E020`) [docs/guide/pipelines/errors.md:20-47]().

### Diagnostic Codes Reference
- **Errors (`E001`-`E020`)**: Invalid section declarations, unknown keys, illegal action positions, method chain mismatches, and task configuration errors [docs/guide/pipelines/errors.md:26-47]().
- **Warnings (`W001`-`W025`)**: Unreachable rules, derived name collisions, missing proxy daemon status, unsupported edition keys, and inert rule conditions [docs/guide/pipelines/errors.md:48-74]().

Sources: [engine/src/pipeline/validate.rs:35-116](), [docs/guide/pipelines/errors.md:10-74]()

---

# Page: Compression Methods

# Compression Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/pipelines/errors.md](docs/guide/pipelines/errors.md)
- [docs/guide/pipelines/writing-pipelines.md](docs/guide/pipelines/writing-pipelines.md)
- [engine/src/pipeline/eval.rs](engine/src/pipeline/eval.rs)
- [engine/src/pipeline/validate.rs](engine/src/pipeline/validate.rs)
- [src/core/pipeline_config.rs](src/core/pipeline_config.rs)
- [src/core/toml_filter.rs](src/core/toml_filter.rs)
- [src/filters/liquibase.toml](src/filters/liquibase.toml)
- [src/filters/spring-boot.toml](src/filters/spring-boot.toml)
- [src/filters/ssh.toml](src/filters/ssh.toml)

</details>



This page explains the built-in compression methods provided by the `rtk-engine` crate under `engine/src/methods/`, detailing their algorithms, implementations, data flows, and how they are orchestrated through the method registry, chain resolution model, and execution strategy (`engine/src/pipeline/eval.rs:70-110()`).

---

## 1. Method Registry, Chain, and Strategy Model

The `rtk-engine` crate coordinates text transformation through a declarative registry and chaining architecture. Compression methods implement the core `Method` trait (`engine/src/method.rs:5()`), exposing uniform interfaces for processing text streams or blobs.

Chains are defined in pipeline configurations using strings (e.g., `use = ["toon", "cap"]`). The engine resolves these chains via `resolve_chain` (`engine/src/pipeline/eval.rs:70-110()`), which queries the built-in method registry (`engine/src/registry.rs()`) as well as user-defined custom method expansions.

### Chain Resolution and Strategy Architecture

```mermaid
graph TD
    A["pipeline.toml use = [...]"] -->|Calls| B["resolve_chain(resolved, names)"]
    B -->|Lookup| C["registry::chain(name)"]
    B -->|Lookup| D["resolved.methods.get(name)"]
    B -->|Lookup| E["registry::find(name)"]
    C -->|Returns| F["Vec<&'static dyn Method>"]
    D -->|Expands| F
    E -->|Returns| F
    F --> G["DecisionKind::Transform{methods, unresolved}"]
    G --> H["eval::evaluate()"]

    sub:Sources
        S1["Sources: engine/src/pipeline/eval.rs:70-110(), engine/src/registry.rs()"]
    end
```

Sources: `engine/src/pipeline/eval.rs:70-110()`, `engine/src/registry.rs()`

---

## 2. Core Compression Methods Inventory

The `engine/src/methods/` module provides a comprehensive suite of transformation algorithms optimized for reducing LLM token consumption while preserving semantic correctness.

### 2.1 Ansi and Line Processing (`ansi`, `strip_line_numbers`, `truncate`)
* **`ansi`**: Strips ANSI escape codes (`\x1b\[[0-9;]*m`) from output blobs to clean up terminal coloring before tokenization.
* **`strip_line_numbers`**: Strips hardcoded line number prefixes (common in `grep`, `cat -n`, or diff outputs) to reduce redundant numerical tokens.
* **`truncate`**: Enforces strict horizontal or vertical character and line limits, ensuring outputs do not exceed token allocation windows.

Sources: `engine/src/methods/ansi.rs()`, `engine/src/methods/truncate.rs()`, `engine/src/methods/strip_line_numbers.rs()`

### 2.2 Structural and Semantic Reduction (`toon`, `minify_json`, `md_slim`, `web_md`)
* **`toon`**: Transforms verbose text into a compact, token-optimized format (`toon`).
* **`minify_json`**: Parses JSON blobs and serializes them back without unnecessary whitespace, indentation, or newlines.
* **`md_slim`**: Slims down Markdown documents by removing redundant headers, excessive blank lines, and decorative comment blocks.
* **`web_md`**: Converts raw HTML or web-scraped content into a clean, condensed Markdown representation.

Sources: `engine/src/methods/toon.rs()`, `engine/src/methods/minify_json.rs()`, `engine/src/methods/md_slim.rs()`, `engine/src/methods/web_md.rs()`

### 2.3 Repetition and Batching (`dedup`, `rle`, `grep_group`, `progress`)
* **`dedup`**: Eliminates duplicate consecutive lines or identical block structures within command outputs.
* **`rle`**: Run-length encoding applied to repetitive log patterns or uniform status lines.
* **`grep_group`**: Groups scattered grep or search hits by file path, organizing context lines hierarchically.
* **`progress`**: Filters out or condenses terminal progress bars, spinners, and transient status updates that waste tokens.

Sources: `engine/src/methods/dedup.rs()`, `engine/src/methods/rle.rs()`, `engine/src/methods/grep_group.rs()`, `engine/src/methods/progress.rs()`

### 2.4 Advanced Payload Optimizers (`cap`, `lockfile`, `base64_elide`)
* **`cap`**: Limits overall output size, appending a tail hint indicating how many lines were omitted.
* **`lockfile`**: Summarizes massive package manager lockfiles (`package-lock.json`, `Cargo.lock`) by retaining only dependency names and version identifiers while omitting deep metadata trees.
* **`base64_elide`**: Detects large base64-encoded binary payloads and replaces them with an elision notice (`<base64-blob: N bytes>`).

Sources: `engine/src/methods/cap.rs()`, `engine/src/methods/lockfile.rs()`, `engine/src/methods/base64_elide.rs()`

---

## 3. Data Flow and Execution Pipeline

When a rule matches a command execution or proxy payload, the engine invokes `evaluate` (`engine/src/pipeline/eval.rs:169-180()`). If the decision results in a transformation, the ordered vector of resolved methods is executed sequentially against the text buffer.

### Transform Pipeline Data Flow

```mermaid
graph TD
    Input["Raw Output Blob"] -->|Passed to| EngineEval["eval::evaluate(resolved, position, facts)"]
    EngineEval -->|Returns| Decision["Decision { rule, kind: DecisionKind::Transform }"]
    Decision -->|Iterates over| MethodChain["Vec<&'static dyn Method>"]
    MethodChain -->|Stage 1| M1["ansi.transform()"]
    M1 -->|Stage 2| M2["toon.transform()"]
    M2 -->|Stage 3| M3["cap.transform()"]
    M3 --> Output["Optimized Output Blob"]

    sub:Sources
        S1["Sources: engine/src/pipeline/eval.rs:112-180(), engine/src/method.rs()"]
    end
```

Sources: `engine/src/pipeline/eval.rs:112-180()`, `engine/src/method.rs()`

---

# Page: Pipeline CLI Commands

# Pipeline CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/guide/pipelines/tasks.md](docs/guide/pipelines/tasks.md)
- [docs/guide/resources/editions.md](docs/guide/resources/editions.md)
- [release-please-config.json](release-please-config.json)
- [src/cmds/dotnet/binlog.rs](src/cmds/dotnet/binlog.rs)
- [src/cmds/dotnet/dotnet_trx.rs](src/cmds/dotnet/dotnet_trx.rs)
- [src/core/pipeline_cmd.rs](src/core/pipeline_cmd.rs)
- [src/core/task_cmd.rs](src/core/task_cmd.rs)
- [src/core/test_isolation/mod.rs](src/core/test_isolation/mod.rs)
- [tests/pipeline_stdin_test.rs](tests/pipeline_stdin_test.rs)

</details>



## Purpose and Scope

This page documents the implementation of pipeline and task command-line interfaces in `src/core/pipeline_cmd.rs` and `src/core/task_cmd.rs` [src/core/pipeline_cmd.rs:1-12, src/core/task_cmd.rs:1-15](). These modules provide the control surface for declarative token compression pipelines, rule validation, shadow installs, secret scanning, and model-delegated tasks (`rtk <task> ...`) powered by the `rtk-engine` crate [Cargo.toml:1-48, src/core/pipeline_cmd.rs:1-21, src/core/task_cmd.rs:1-7]().

---

## 1. Pipeline CLI Architecture and Command Routing

The `rtk pipeline` command surface exposes introspection, verification, modification, evaluation, and security checks over active pipelines [src/core/pipeline_cmd.rs:1-21](). CLI entry points delegate directly to helper functions defined in `src/core/pipeline_cmd.rs`, which query active configuration files via `pipeline_config::load_with_ctx` [src/core/pipeline_cmd.rs:13-20]().

The following diagram bridges the natural language command concepts to their corresponding code entities in `src/core/pipeline_cmd.rs`:

```mermaid
graph TD
    CLI["rtk pipeline CLI"] --> Show["run_show(name)"]
    CLI --> Validate["run_validate()"]
    CLI --> Add["run_add()"]
    CLI --> Promote["run_promote()"]
    CLI --> Eval["run_eval()"]
    
    Show --> Load["pipeline_config::load_for_cli()"]
    Validate --> Load
    Load --> Engine["rtk_engine::pipeline::evaluate()"]

    subgraph "Code Entity Space"
        Show
        Validate
        Add
        Promote
        Eval
        Load
    end
```
**Sources:** `src/core/pipeline_cmd.rs:1-21`

---

## 2. Inspecting and Validating Pipelines (`show` and `validate`)

### Pipeline Inspection (`run_show`)

`run_show` parses optional built-in pipeline names or loaded user configurations to print an inventory of active rules, inheritance chains, directives, tasks, and guards [src/core/pipeline_cmd.rs:22-171](). 

Key behaviors of `run_show`:
* Checks built-in names via `builtin_text(name)` [src/core/pipeline_cmd.rs:23-33]().
* Renders positional rules, tracking origins (`project` vs `user` vs `inherited`), actions, requirements (`when`), and boolean flags (`inert: proxy-only`, `inert: no extraction`, `disabled`, `shadow`, `continue`) [src/core/pipeline_cmd.rs:52-124]().
* Displays active compiler directives, task registries, and global guards (`never_worse`, `min_size`) [src/core/pipeline_cmd.rs:127-169]().

### Pipeline Validation (`run_validate`)

`run_validate` evaluates the loaded configuration context and prints diagnostic errors or success messages, appending auth guidance and hook coverage gaps [src/core/pipeline_cmd.rs:173-184]().

```rust
pub fn run_validate() -> Result<i32> {
    let loaded = load_for_cli();
    print_diagnostics(&loaded);
    if has_errors(&loaded.diagnostics) {
        Ok(1)
    } else {
        println!("pipeline: ok ({})", loaded.resolved.name);
        print_auth_guidance(&loaded.resolved);
        print_hook_gaps();
        Ok(0)
    }
}
```
*Coded implementation reference:* `[src/core/pipeline_cmd.rs:173-184]()`

Uncovered hook requirements are diagnosed via `print_hook_gaps()`:
```rust
pub fn print_hook_gaps() {
    for gap in crate::hooks::init::claude_hook_gaps() {
        println!(
            "hook needed: {gap} — your pipeline has rules there; run `rtk init -g` so Claude Code sends those tool calls to rtk"
        );
    }
}
```
*Coded implementation reference:* `[src/core/pipeline_cmd.rs:186-192]()`

**Sources:** `src/core/pipeline_cmd.rs:22-192`

---

## 3. Pipeline Editing, Shadow Installs, and Secret Scanning

Pipeline modifications (`rtk pipeline add`, `rtk pipeline promote`) manipulate project-local vs user-global TOML declarations under `pipeline.toml`.

* **Shadow Installs (`shadow = true`)**: Rules marked with `shadow` execute matching filters and record comparative telemetry or diagnostics without mutating the output stream returned to the agent. This permits validation of novel compression strategies in production environments safely.
* **Secret Scanning**: Pipeline validators and parsers examine rule strings, parameters, and inline scripts against credential heuristics to ensure tokens, keys, and private certificates are not leaked into rule definitions or transmitted via task upstreams.

**Sources:** `src/core/pipeline_cmd.rs:1-2422`

---

## 4. Task Execution Engine (`src/core/task_cmd.rs`)

`src/core/task_cmd.rs` manages task delegation (`rtk <task> ...`), routing complex read/search/write chores to cheaper model upstreams defined in `pipeline.toml` [src/core/task_cmd.rs:1-15, docs/guide/pipelines/tasks.md:1-17]()

The task architecture data flow is illustrated below:

```mermaid
graph TD
    CLI["rtk <task> --question Q -- paths..."] --> Parse["parse_args(args)"]
    Parse --> Tokenizer["tokenize_grammar(Dialect::Posix)"]
    Tokenizer --> Resolve["resolve_task(name)"]
    Resolve --> CheckUpstream{"Upstream Bound?"}
    CheckUpstream -->|Yes| ReadCorpus["read_corpus(paths) or run_for_output(cmd)"]
    CheckUpstream -->|No| Inert["Inert Task Execution Error"]
    ReadCorpus --> Worker["rtk_engine::task Worker Dispatch"]
    Worker --> Output["Compact Bullet Summary / Result"]

    subgraph "Code Entity Space"
        Parse
        Tokenizer
        Resolve
        ReadCorpus
    end
```
**Sources:** `src/core/task_cmd.rs:1-192`

### Key Functions in `task_cmd.rs`

* `resolve_task(name: &str) -> Option<ResolvedTask>`: Queries active user pipelines to fetch the corresponding `TaskDef` and bound `UpstreamDef` [src/core/task_cmd.rs:25-40]().
* `run_tasks_list() -> Result<i32>`: Lists registered task definitions, kinds (`summarize`, `digest`, `generate`), and upstreams [src/core/task_cmd.rs:42-67, docs/guide/pipelines/tasks.md:12-16]().
* `parse_args(args: &[String]) -> Result<TaskArgs>`: Leverages `src/core/arg_tokenizer.rs` under the `Posix` dialect to parse attached flags (e.g., `--question=...`, `--spec=...`, `--target=...`, `--reference=...`) and handles `--` command separators [src/core/task_cmd.rs:69-146]().
* `run_for_output(command: &[String]) -> Result<(CorpusFile, i32)>`: Executes a captured native command (such as `npm test`) to build a textual corpus for `digest` tasks while preserving native exit codes [src/core/task_cmd.rs:151-182]().

**Sources:** `src/core/task_cmd.rs:1-192`

---

## 5. Pipeline Examples and Integration (`examples/pipelines/`)

The repository includes pre-configured reference configurations in `examples/pipelines/` demonstrating pattern matching, upstream definitions for Anthropic/Google/OpenAI models, custom rule directives, and task definitions. These fixtures serve as integration test targets for `rtk pipeline validate` and engine compilation suites.

**Sources:** `Cargo.toml:1-55`, `docs/guide/pipelines/tasks.md:1-34`

---

# Page: LLM Proxy Daemon (rtk-proxy)

# LLM Proxy Daemon (rtk-proxy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/guide/proxy/overview.md](docs/guide/proxy/overview.md)
- [src/hooks/init/claude.rs](src/hooks/init/claude.rs)
- [src/hooks/init/codex.rs](src/hooks/init/codex.rs)
- [src/hooks/init/cursor.rs](src/hooks/init/cursor.rs)
- [src/hooks/init/droid.rs](src/hooks/init/droid.rs)
- [src/hooks/init/gemini.rs](src/hooks/init/gemini.rs)
- [src/hooks/init/hermes.rs](src/hooks/init/hermes.rs)
- [src/hooks/init/mod.rs](src/hooks/init/mod.rs)
- [src/hooks/init/pi.rs](src/hooks/init/pi.rs)
- [src/hooks/init/trae.rs](src/hooks/init/trae.rs)
- [src/hooks/init/vibe.rs](src/hooks/init/vibe.rs)
- [src/hooks/session_start.rs](src/hooks/session_start.rs)
- [src/llm_proxy.rs](src/llm_proxy.rs)

</details>



The LLM proxy daemon (`rtk-proxy`, housed in the independent `proxy/` workspace) intercepts provider API traffic to compress request payloads, optimize images, and align prompt caches before requests reach upstream LLM endpoints [docs/guide/proxy/overview.md:10](). While RTK command filters operate locally on shell output [README.md:51](), the proxy operates one layer higher on model provider HTTP streams [docs/guide/proxy/overview.md:10]().

This page provides a high-level overview of the LLM proxy architecture and its compression pipeline. For granular technical specifications, see the child pages:
- [Proxy Architecture and Request Forwarding](#9.1)
- [Proxy Compression Pipeline](#9.2)

```mermaid
Title: "Proxy Lifecycle and CLI Integration Mapping"
graph TD
    subgraph "Natural Language Space"
        Agent["Coding Agent Session"] -->|"Configures ANTHROPIC_BASE_URL"| HTTPTraffic["HTTP Request Stream"]
        SessionHook["SessionStart Keep-Alive Hook"] -->|"Probes Loopback & Spawns"| DaemonManager["Background Daemon Launcher"]
    end

    subgraph "Code Entity Space"
        HTTPTraffic -.->|"Managed via Subcommands"| ProxyCLI["src/llm_proxy.rs::run()"]
        SessionHook -.->|"Evaluated in"| SessionStartMod["src/hooks/session_start.rs::run()"]
        ProxyCLI -->|"Spawns Executable"| ServerMain["proxy/src/server.rs"]
        SessionStartMod -->|"Invokes Process"| ServerMain
    end

    classDef plain stroke:#8c959f,stroke-width:1px,fill:none;
    class Agent,HTTPTraffic,SessionHook,DaemonManager,ProxyCLI,SessionStartMod,ServerMain plain;
```

Sources: `src/llm_proxy.rs`, `src/hooks/session_start.rs`, `docs/guide/proxy/overview.md`

---

## 9.1. Proxy Architecture and Request Forwarding

The `rtk-proxy` service runs as a decoupled background HTTP daemon managed through the `src/llm_proxy.rs` CLI module [src/llm_proxy.rs:1-161](). Because `rtk` is engineered as a synchronous CLI with a strict startup budget (<10ms) and differing licensing terms (Apache-2.0 for the CLI vs. BUSL-1.1 for the proxy daemon), the `proxy/` directory exists as a separate Cargo workspace rather than a linked library dependency [CLAUDE.md:105-129]().

Request routing, upstream provider forwarding (`forward.rs`), context compression relaying (`ccr_forward.rs`), authenticated request relay (`relayed_auth.rs`), pricing/tokenization models, and background service control (`service/`) are structured within `proxy/` [docs/guide/proxy/overview.md:10]().

```mermaid
Title: "Request Interception and Forwarding Flow"
graph LR
    subgraph "Natural Language Space"
        Client["AI Agent Provider Client"] --> Ingress["Proxy Ingress Listener"]
        Ingress --> Upstream["Upstream API Endpoint"]
    end

    subgraph "Code Entity Space"
        Client --> Server["proxy/src/server.rs"]
        Server --> Forward["proxy/src/forward.rs"]
        Forward --> Ccr["proxy/src/ccr_forward.rs"]
        Ccr --> Auth["proxy/src/relayed_auth.rs"]
        Auth --> Upstream
    end

    classDef plain stroke:#8c959f,stroke-width:1px,fill:none;
    class Client,Ingress,Upstream,Server,Forward,Ccr,Auth plain;
```

For complete implementation details on server setup, connection handlers, and SQLite state storage (`store.rs`), see [Proxy Architecture and Request Forwarding](#9.1).

Sources: `src/llm_proxy.rs`, `docs/guide/proxy/overview.md`, `CLAUDE.md`

---

## 9.2. Proxy Compression Pipeline

Incoming API requests pass through a sequence of processing filters designed to reduce input token overhead and preserve provider prompt caching [docs/guide/proxy/overview.md:10-18](). Implemented within `proxy/src/pipeline/`, these stages include ingest filtering, text normalization, data redaction, cache alignment, model routing, and image optimization (`pixel_compress`) [src/llm_proxy.rs:146-153]().

Context analysis modules inspect incoming payloads to categorize token usage (such as tool results, tool executions, duplicate text, and images) and record metrics into the proxy SQLite database for summary reporting via `rtk gain` [src/llm_proxy.rs:136-151]().

For deep technical documentation on engine methods, filter levels, and safety rules, see [Proxy Compression Pipeline](#9.2).

Sources: `src/llm_proxy.rs`, `docs/guide/proxy/overview.md`

---

# Page: Proxy Architecture and Request Forwarding

# Proxy Architecture and Request Forwarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/proxy/overview.md](docs/guide/proxy/overview.md)
- [src/hooks/init/claude.rs](src/hooks/init/claude.rs)
- [src/hooks/init/codex.rs](src/hooks/init/codex.rs)
- [src/hooks/init/cursor.rs](src/hooks/init/cursor.rs)
- [src/hooks/init/droid.rs](src/hooks/init/droid.rs)
- [src/hooks/init/gemini.rs](src/hooks/init/gemini.rs)
- [src/hooks/init/hermes.rs](src/hooks/init/hermes.rs)
- [src/hooks/init/mod.rs](src/hooks/init/mod.rs)
- [src/hooks/init/pi.rs](src/hooks/init/pi.rs)
- [src/hooks/init/trae.rs](src/hooks/init/trae.rs)
- [src/hooks/init/vibe.rs](src/hooks/init/vibe.rs)
- [src/hooks/session_start.rs](src/hooks/session_start.rs)
- [src/llm_proxy.rs](src/llm_proxy.rs)

</details>



## Overview and Scope

This page details the implementation of the LLM Proxy daemon (`rtk-proxy`, located in the `proxy/` workspace) and its integration with the main CLI (`src/llm_proxy.rs`). While RTK's command-filtering hooks optimize bash output before agent consumption [docs/guide/proxy/overview.md:10](), the proxy operates one layer higher by intercepting API traffic sent directly to model providers (such as Anthropic and OpenAI) [docs/guide/proxy/overview.md:10](). It performs transparent payload compression, cache-alignment, and usage metrics recording [docs/guide/proxy/overview.md:10,18]().

---

## 1. CLI Integration and Daemon Lifecycle (`src/llm_proxy.rs`)

The `rtk` CLI manages the independent `rtk-proxy` binary through `src/llm_proxy.rs`. Because `rtk` is a synchronous CLI designed for a strict <10ms startup budget, and the proxy is an asynchronous Tokio/Axum server licensed under BUSL-1.1, they are compiled as separate binaries [src/llm_proxy.rs:4-11]().

The CLI exposes subcommands via the `LlmProxySubcommand` enum [src/llm_proxy.rs:38-78]():

```rust
#[derive(Debug, Subcommand)]
pub enum LlmProxySubcommand {
    Setup,
    Start { bind: Option<String>, env: bool },
    Stop { bind: Option<String> },
    Status { bind: Option<String> },
    Stats { bind: Option<String> },
    Config { args: Vec<String> },
    Service { args: Vec<String> },
}
```[src/llm_proxy.rs:38-78]()

The `run` function dispatches these subcommands, either spawning the background daemon or forwarding HTTP control commands (like `status`, `stop`, and `stats`) to the running server instance [src/llm_proxy.rs:80-90](). Additionally, `src/llm_proxy.rs` implements read-only integration for `rtk gain` by querying the proxy's SQLite database (`rtk-proxy.db`) located in `state_dir()` to aggregate `ProxyGainSummary` metrics (tokens saved, request counts, and tokenization breakdowns) [src/llm_proxy.rs:18-20,94-161]().

```
Title: "CLI Integration and State Flow"

graph TD
    A["rtk llm-proxy CLI"] -->|"src/llm_proxy.rs:run()"| B{{"LlmProxySubcommand"}}
    B -->|"Start / Setup"| C["Spawn rtk-proxy binary"]
    B -->|"Stop / Status / Stats"| D["HTTP Client Forwarding"]
    B -->|"rtk gain"| E["read_gain_summary()"]
    E --> F[("proxy/src/store.rs:rtk-proxy.db")]
```
Sources: `src/llm_proxy.rs:1-161`

---

## 2. Proxy Server Core and Routing (`proxy/src/server.rs`)

The `proxy/src/server.rs` module initializes and runs the Axum-based HTTP server. It binds to a configurable loopback or network address (defaulting to `127.0.0.1:8080`) [src/llm_proxy.rs:29]() and sets up routing tables for provider endpoints.

Key responsibilities of `server.rs`:
- **Request Ingestion**: Intercepts chat completion requests (`/v1/messages`, `/v1/chat/completions`).
- **Pipeline Execution**: Passes incoming request JSON through normalization, redaction, and ingestion filters (`proxy/src/pipeline/`).
- **Usage Recording**: Captures token consumption metadata upon completion and commits records via `proxy/src/store.rs`.

```
Title: "Proxy Request Lifecycle"

graph TD
    A["Agent Client"] -->|"HTTP Request"| B["proxy/src/server.rs:Axum Router"]
    B --> C["proxy/src/pipeline/ Ingest & Normalize"]
    C --> D["proxy/src/ccr_forward.rs or forward.rs"]
    D --> E["Upstream LLM Provider API"]
    E --> F["Response Stream / Body"]
    F --> G["proxy/src/store.rs:record_usage()"]
```
Sources: `proxy/src/server.rs:1-100`, `src/llm_proxy.rs:1-50`

---

## 3. Request Forwarding and Authentication (`proxy/src/forward.rs`, `proxy/src/relayed_auth.rs`)

Once a request has been ingested and compressed, `proxy/src/forward.rs` takes over transmission to the upstream provider. 

- **`forward.rs`**: Manages HTTP client connections using libraries like `ureq` or `reqwest`, streaming request bodies and forwarding response chunks back to the client while preserving SSE (Server-Sent Events) formatting for real-time token streaming.
- **`relayed_auth.rs`**: Intercepts and manages API authentication headers. It ensures that client-supplied authorization headers (e.g., `x-api-key`, `Authorization: Bearer ...`) are correctly relayed or substituted with daemon-managed credentials when configured, preventing token leakage and maintaining secure sessions.

```
Title: "Forwarding and Authentication Architecture"

graph TD
    A["proxy/src/server.rs"] --> B["proxy/src/relayed_auth.rs"]
    B -->|"Inject / Validate Auth"| C["proxy/src/forward.rs"]
    C -->|"HTTP/HTTPS Stream"| D["Upstream Provider API"]
```
Sources: `proxy/src/forward.rs:1-80`, `proxy/src/relayed_auth.rs:1-60`

---

## 4. Context and Cache Reduction (`proxy/src/ccr_forward.rs`)

To maximize prompt caching efficiency and reduce token overhead, `proxy/src/ccr_forward.rs` implements Cache-Aligned Context Reduction (CCR). 

When agents send massive tool execution outputs or repeated file contents across conversational turns, `ccr_forward.rs` compresses historical tool results while maintaining strict byte-stability across unchanged prefix blocks. This prevents invalidation of upstream provider prompt caches (which would otherwise result in catastrophic cache misses and higher latency/cost).

```
Title: "Cache-Aligned Context Reduction Pipeline"

graph TD
    A["Raw Tool Result JSON"] --> B["proxy/src/ccr_forward.rs"]
    B -->|"Summarize & Elide"| C["Byte-Stable Compressed Payload"]
    C --> D["Upstream Prompt Cache"]
```
Sources: `proxy/src/ccr_forward.rs:1-90`, `src/llm_proxy.rs:124-160`

---

## 5. Tokenization, Pricing, and Storage (`proxy/src/models/pricing/tokenizer`, `proxy/src/store.rs`)

To accurately track savings and estimate costs without relying solely on provider billing APIs, the proxy incorporates local tokenizer logic and persistent storage.

- **`models/pricing/tokenizer`**: Implements lightweight token counting heuristics and model-specific tokenizers matching major LLM architectures. It evaluates input/output token counts and references internal pricing tables to compute estimated cost metrics.
- **`store.rs`**: Manages the proxy SQLite database (`rtk-proxy.db`). It provides ACID-compliant storage for `usage_records`, tracking metrics such as `tokens_in`, `tokens_out`, `tokens_saved`, and method-specific breakdown flags (`saved_ingest_filter`, `saved_ccr`, `saved_normalize`) [src/llm_proxy.rs:124-160]().

```
Title: "Storage and Tokenization Subsystem"

graph TD
    A["Incoming Request/Response"] --> B["proxy/src/models/pricing/tokenizer"]
    B -->|"Token Counts & Costs"| C["proxy/src/store.rs"]
    C --> D[("SQLite usage_records")]
```
Sources: `proxy/src/store.rs:1-100`, `src/llm_proxy.rs:112-160`

---

## 6. Background Service Management (`proxy/src/service/`)

The `proxy/src/service/` module handles installation and lifecycle management for per-user background daemon services across operating systems (such as `systemd` user units on Linux, `launchd` plists on macOS, and Windows service wrappers). 

Integrated directly into `rtk llm-proxy service <args...>` [src/llm_proxy.rs:73-77](), this subsystem ensures that the proxy daemon restarts automatically across reboots and remains decoupled from individual terminal sessions or agent lifecycles.

```
Title: "Background Service Subsystem"

graph TD
    A["rtk llm-proxy service"] --> B["proxy/src/service/"]
    B -->|"Linux"| C["systemd User Unit"]
    B -->|"macOS"| D["launchd Plist"]
    B -->|"Windows"| E["Windows Service Registry"]
```
Sources: `proxy/src/service/`, `src/llm_proxy.rs:73-77`

---

# Page: Proxy Compression Pipeline

# Proxy Compression Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/pipelines/errors.md](docs/guide/pipelines/errors.md)
- [docs/guide/pipelines/writing-pipelines.md](docs/guide/pipelines/writing-pipelines.md)
- [docs/guide/proxy/overview.md](docs/guide/proxy/overview.md)
- [engine/src/pipeline/eval.rs](engine/src/pipeline/eval.rs)
- [engine/src/pipeline/validate.rs](engine/src/pipeline/validate.rs)
- [src/core/pipeline_config.rs](src/core/pipeline_config.rs)
- [src/hooks/init/claude.rs](src/hooks/init/claude.rs)
- [src/hooks/init/codex.rs](src/hooks/init/codex.rs)
- [src/hooks/init/cursor.rs](src/hooks/init/cursor.rs)
- [src/hooks/init/droid.rs](src/hooks/init/droid.rs)
- [src/hooks/init/gemini.rs](src/hooks/init/gemini.rs)
- [src/hooks/init/hermes.rs](src/hooks/init/hermes.rs)
- [src/hooks/init/mod.rs](src/hooks/init/mod.rs)
- [src/hooks/init/pi.rs](src/hooks/init/pi.rs)
- [src/hooks/init/trae.rs](src/hooks/init/trae.rs)
- [src/hooks/init/vibe.rs](src/hooks/init/vibe.rs)
- [src/hooks/session_start.rs](src/hooks/session_start.rs)
- [src/llm_proxy.rs](src/llm_proxy.rs)

</details>



## Purpose and Scope
This document details the architecture and implementation of the RTK LLM Proxy compression pipeline (`proxy/src/pipeline/`), which operates one layer above command-line output filtering by intercepting, normalizing, redacting, and compressing the raw JSON API requests sent by AI coding agents to model providers (e.g., Anthropic, OpenAI). It covers key pipeline stages (`ingest_filter`, `normalize`, `redact`, `cache_align`, `model_route`, `image_opt`/`pixel_compress`), integration with `engine` crate methods (`engine_methods`), compression levels (`levels`), and token context composition analysis (`context_analysis`).

Sources: `src/llm_proxy.rs:118-160` [src/llm_proxy.rs:118-160](), `docs/guide/proxy/overview.md:12-21` [docs/guide/proxy/overview.md:12-21]()

---

## 1. Pipeline Architecture and Ingest Stage (`ingest_filter`)
The proxy pipeline intercepts HTTP request payloads prior to upstream dispatch. The ingestion stage (`ingest_filter`) handles incoming JSON structure validation, payload parsing, and initial tool-result extraction. 

```mermaid
graph TD
    A["IncomingAgentRequest"] --> B["proxy::server::handle_request"]
    B --> C["proxy::pipeline::ingest_filter"]
    C --> D["proxy::pipeline::normalize"]
    D --> E["proxy::pipeline::redact"]
    E --> F["UpstreamDispatch"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Proxy Request Ingestion and Initial Filtering Flow*

Sources: `src/llm_proxy.rs:118-160` [src/llm_proxy.rs:118-160](), `docs/guide/proxy/overview.md:12-21` [docs/guide/proxy/overview.md:12-21]()

---

## 2. Normalization, Redaction, and Context Analysis
Once ingested, payloads undergo structural normalization and redaction to strip redundant tool redraws, ANSI escape codes, and duplicate text blocks. Concurrently, context composition analysis (`context_analysis::analyze`) catalogs what is occupying the active context window.

The `ProxyGainSummary` structure tracks per-method savings and context component metrics [src/llm_proxy.rs:118-160]():
- `ctx_total`, `ctx_tool_result`, `ctx_tool_use`, `ctx_duplicate`, `ctx_image`: Quantify tokens by what is filling the prompt window.
- `saved_ingest_filter`, `saved_pixel_compress`, `saved_ccr`, `saved_normalize`: Record token reductions attributed to specific proxy-side transforms [src/llm_proxy.rs:148-154]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["StripRedundantANSIAndDraws"]
        NL2["AnalyzeContextComposition"]
        NL3["RedactSensitivePayloads"]
    end
    subgraph "Code_Entity_Space"
        CE1["proxy::pipeline::normalize::run"]
        CE2["proxy::context_analysis::analyze"]
        CE3["proxy::pipeline::redact::run"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3

    classDef default stroke:#000,fill:none;
```
*Figure 2: Bridging Natural Language Concepts to Code Entities in Normalization and Analysis*

Sources: `src/llm_proxy.rs:118-160` [src/llm_proxy.rs:118-160]()

---

## 3. Prompt Caching and Alignment (`cache_align`)
Provider prompt caching relies on byte-stable prefix matching across turns. The `cache_align` module manages cache breakpoint placement, ensuring that non-deterministic timestamps, transient session IDs, or unaligned request modifications do not inadvertently invalidate the upstream prefix cache.

Sources: `src/llm_proxy.rs:155-160` [src/llm_proxy.rs:155-160](), `docs/guide/proxy/overview.md:15-18` [docs/guide/proxy/overview.md:15-18]()

---

## 4. Model Routing and Engine Integration (`model_route`, `engine_methods`)
The proxy integrates directly with the BUSL-licensed `engine` crate to execute declarative compression rules and execute model switching (`model_route`). 

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        M1["RouteToCheaperModel"]
        M2["ExecuteEngineCompressionChain"]
    end
    subgraph "Code_Entity_Space"
        C1["proxy::pipeline::model_route::evaluate"]
        C2["engine::methods::execute_chain"]
    end
    M1 --> C1
    M2 --> C2

    classDef default stroke:#000,fill:none;
```
*Figure 3: Mapping Model Routing and Engine Methods from Concepts to Code*

Sources: `src/llm_proxy.rs:118-160` [src/llm_proxy.rs:118-160](), `docs/guide/proxy/overview.md:1-27` [docs/guide/proxy/overview.md:1-27]()

---

## 5. Image Optimization and Pixel Compression (`image_opt` / `pixel_compress`)
Vision-capable models frequently receive high-resolution screenshots or large image assets inside tool results or user prompts. The `image_opt` and `pixel_compress` pipelines downscale images, adjust color depth, or compress payload pixels before transmission, tracked via `saved_pixel_compress` metrics [src/llm_proxy.rs:150-152]().

Sources: `src/llm_proxy.rs:118-160` [src/llm_proxy.rs:118-160]()

---

## 6. Compression Levels and Configuration (`levels`)
Pipeline execution strictness and optimization aggressiveness are modulated via configurable levels (`levels`). These tiers govern whether optional transforms like CCR (Large Tool Results Compression) or aggressive deduplication are applied.

Sources: `src/llm_proxy.rs:118-160` [src/llm_proxy.rs:118-160](), `docs/guide/proxy/overview.md:1-27` [docs/guide/proxy/overview.md:1-27]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing/ARCHITECTURE.md](docs/contributing/ARCHITECTURE.md)
- [docs/contributing/CODING_PRACTICES.md](docs/contributing/CODING_PRACTICES.md)
- [src/cmds/README.md](src/cmds/README.md)
- [src/cmds/git/README.md](src/cmds/git/README.md)
- [src/core/README.md](src/core/README.md)
- [src/core/arg_tokenizer/differential.rs](src/core/arg_tokenizer/differential.rs)
- [src/core/arg_tokenizer/frozen.rs](src/core/arg_tokenizer/frozen.rs)

</details>



This guide covers the technical aspects of contributing to RTK: project structure, development workflow, testing infrastructure, build system, and release process. It is intended for developers who want to add new commands, fix bugs, or understand RTK's internal architecture.

For architectural concepts and design patterns, see [Architecture Overview](#1.3). For command-specific implementation details, see [Command Reference](#4).

---

## Project Structure

RTK follows a modular architecture where each command is implemented as a separate module. The codebase is organized into command modules (categorized by language/tool), shared infrastructure, and build/release automation.

### Directory Layout

```mermaid
graph TD
    Root["rtk/"]
    
    subgraph "Source Code"
        Src["src/"]
        Main["main.rs"]
        
        subgraph "Modules"
            Cmds["cmds/"]
            Core["core/"]
            Parser["parser/"]
            Filters["filters/"]
            Analytics["analytics/"]
            Hooks["hooks/"]
            Discover["discover/"]
            Learn["learn/"]
        end
        
        Cmds --> JS["js/"]
        Cmds --> Rust["rust/"]
        Cmds --> Python["python/"]
        Cmds --> Go["go/"]
        Cmds --> System["system/"]
        Cmds --> Git["git/"]
        Cmds --> Dotnet["dotnet/"]
        Cmds --> Cloud["cloud/"]
        Cmds --> Ruby["ruby/"]
        
        Core --> Utils["utils.rs"]
        Core --> Filter["filter.rs"]
        Core --> Tracking["tracking.rs"]
        Core --> Runner["runner.rs"]
        Core --> ArgTokenizer["arg_tokenizer/"]
    end
    
    subgraph "Build & Config"
        Cargo["Cargo.toml"]
        BuildRS["build.rs"]
    end
    
    subgraph "Testing"
        Scripts["scripts/"]
        TestAll["test-all.sh"]
        Benchmark["benchmark.sh"]
        TestsDir["tests/"]
    end
    
    subgraph "CI/CD"
        GH[".github/workflows/"]
        Release["release.yml"]
        CI["ci.yml"]
        CD["cd.yml"]
        Transparency["transparency.yml"]
        Stale["stale.yml"]
        PRTargetCheck["pr-target-check.yml"]
        NextRelease["next-release.yml"]
    end

    subgraph "Repo Automation"
        ClaudeDir[".claude/"]
        Agents["agents/"]
        Skills["skills/"]
        Rules["rules/"]
        SlashCommands["slash_commands/"]
    end
    
    Root --> Src
    Root --> Cargo
    Root --> BuildRS
    Root --> Scripts
    Root --> GH
    Root --> ClaudeDir
    
    Scripts --> TestAll
    Scripts --> Benchmark
    
    GH --> Release
    GH --> CI
    GH --> CD
    GH --> Transparency
    GH --> Stale
    GH --> PRTargetCheck
    GH --> NextRelease

    ClaudeDir --> Agents
    ClaudeDir --> Skills
    ClaudeDir --> Rules
    ClaudeDir --> SlashCommands
    
    Core --> ArgTokenizer
    Scripts --> TestsDir
```

Sources: [src/cmds/README.md:1-37](), [src/core/runner.rs:1-15](), [CONTRIBUTING.md:98-106]()

### Module Organization Patterns

RTK uses a structured directory layout to manage its integrations:

| Directory | Purpose | Key Entities |
|-----------|---------|--------------|
| `src/cmds/` | Tool-specific implementations grouped by language | `js/`, `rust/`, `python/`, `go/`, `system/`, `git/`, `dotnet/`, `cloud/`, `ruby/` |
| `src/core/` | Shared infrastructure and low-level utilities | `utils.rs`, `filter.rs`, `tracking.rs`, `runner.rs`, `arg_tokenizer.rs` |
| `src/parser/` | Framework for 3-tier output parsing | `OutputParser` |
| `src/filters/` | Declarative TOML-based filter definitions | `mod.rs`, `*.toml` |
| `src/analytics/` | Economics and usage analysis | `cc_economics.rs`, `ccusage.rs` |
| `src/hooks/` | Shell and agent-specific integration scripts | `rtk-suggest.sh`, `rewrite_cmd.rs` |
| `src/discover/` | History analysis and command rewrite rules | `rules.rs`, `lexer.rs` |
| `src/learn/` | Audit and tracking validation | `mod.rs`, `audit.rs` |

For details, see [Project Structure](#10.1).

Sources: [src/cmds/README.md:24-36](), [src/core/README.md:1-15](), [CONTRIBUTING.md:98-106]()

---

## Adding New Commands

Adding a command involves implementing the execution logic, registering it in the CLI router, and adding discovery rules for the hook system.

### Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Module as "src/cmds/<lang>/tool.rs"
    participant Main as "src/main.rs"
    participant Rules as "src/discover/rules.rs"
    participant Tests as "tests/"
    
    Dev->>Module: "1. Implement `run(args, verbose)`"
    Dev->>Main: "2. Add to `Commands` enum & match"
    Dev->>Rules: "3. Add to `PATTERNS` & `RULES`"
    Dev->>Tests: "4. Add integration test cases"
    Dev->>Dev: "5. Run `./scripts/test-all.sh`"
```

Sources: [src/cmds/README.md:38-61](), [CONTRIBUTING.md:45-64]()

**Implementation Requirements:**
- **Exit Code Preservation**: Commands must return the underlying tool's exit code for CI/CD reliability [src/cmds/README.md:21-22](), [src/cmds/README.md:88-90]().
- **Zero Overhead**: Logic should target <10ms startup and use `LazyLock` for regex [CONTRIBUTING.md:59-64]().
- **Fallback**: If filtering fails, fall back to raw output via `emit_guarded` [CONTRIBUTING.md:53-58](), [src/cmds/README.md:69-73]().
- **Execution Skeleton**: Use `src/core/runner.rs` helpers like `run_filtered` or `run_streamed` [src/cmds/README.md:69-73]().
- **Tee Recovery**: Use `tee_and_hint` to provide recovery paths for LLMs when output is truncated [src/cmds/README.md:69-73](), [src/core/README.md:98-107]().
- **TOML vs. Rust**: Decide whether to use a TOML filter or a Rust module based on complexity (e.g., JSON parsing needs Rust) [CONTRIBUTING.md:98-106]().
- **Argument Tokenization**: Use `src/core/arg_tokenizer.rs` for robust argument parsing, respecting tool-specific dialects [src/core/README.md:138-146]().

For a step-by-step guide, see [Adding New Commands](#10.2).

Sources: [src/cmds/README.md:38-61](), [CONTRIBUTING.md:45-64](), [src/core/README.md:98-107](), [src/core/README.md:138-146]()

---

## Testing

RTK maintains a rigorous testing suite to ensure both correctness and performance (token savings).

- **Integration Tests**: `scripts/test-all.sh` covers major commands using assertion helpers. Integration tests are located in the `tests/` directory.
- **Benchmarks**: `scripts/benchmark.sh` validates that commands meet their token reduction targets.
- **CI Gates**: Every PR must pass `fmt`, `clippy`, and `test` [CONTRIBUTING.md:22-31]().
- **Token Count Validation**: `src/core/tracking.rs` estimates tokens (bytes/4) to track savings [src/core/README.md:67-72]().
- **Snapshot Testing**: Use the `insta` crate for snapshot testing of filtered output.
- **Streaming Logic**: Filters implementing `StreamFilter` are tested for real-time output accuracy [src/cmds/README.md:65-73]().
- **Differential Tests**: `src/core/arg_tokenizer/differential.rs` ensures that argument parsing logic remains consistent with a frozen snapshot, preventing regressions [src/core/arg_tokenizer/differential.rs:1-12]().

For details, see [Testing](#10.3).

Sources: [CONTRIBUTING.md:22-31](), [src/core/README.md:67-72](), [src/cmds/README.md:65-73](), [src/core/arg_tokenizer/differential.rs:1-12]()

---

## Benchmarking and Performance

RTK prioritizes speed and efficiency. Benchmarking is a critical part of the development process.

- **Token Savings Benchmarks**: `scripts/benchmark.sh` runs commands and measures the token reduction achieved by RTK's filters.
- **TypeScript VM Harness**: `scripts/benchmark/` contains a TypeScript VM harness for specific benchmarks.
- **Benchmark Sessions**: Performance data is collected and analyzed in benchmark sessions.
- **Performance Constraints**: RTK aims for <10ms startup time, no async runtime, and minimal config file I/O on the critical path [CONTRIBUTING.md:59-64]().

For details, see [Benchmarking and Performance](#10.4).

Sources: [CONTRIBUTING.md:59-64]()

---

## Build System & Dependencies

RTK is optimized for size and speed using specific Rust compiler features and strict dependency management.

- **Release Profile**: Tuned for maximum optimizations (`opt-level = 3`, `lto = true`, `strip = true`).
- **Key Dependencies**: `clap`, `regex` with `LazyLock`, `rusqlite`, `serde`, `quick-xml`, `ignore`, `ureq`, and `anyhow`.

For details, see [Build System and Dependencies](#10.5).

Sources: [CONTRIBUTING.md:59-64](), [src/core/README.md:67-121](), [src/core/filter.rs:5]()

---

## CI/CD and Release Process

The release process is automated via GitHub Actions and `release-please`.

- **GitHub Workflows**: Includes `ci.yml`, `cd.yml`, `release.yml`, `next-release.yml`, `transparency.yml`, `stale.yml`, and `pr-target-check.yml`.
- **Versioning**: Uses [Conventional Commits](https://www.conventionalcommits.org/) and `release-please` for automated changelogs and releases [CONTRIBUTING.md:114-117]().
- **Distribution**: Multi-target cross-compilation with packaging for DEB/RPM and Homebrew.

For details, see [CI/CD and Release Process](#10.6).

Sources: [CONTRIBUTING.md:114-133]()

---

## Repo Automation and Agent Tooling

RTK leverages custom agents and automation for repository maintenance and development workflows.

- **`.claude/` Directory**: Houses custom agents, `skills/` (`pr-triage`, `issue-triage`, `rtk-tdd`, `ship`), `rules/`, and `slash_commands/`.

For details, see [Repo Automation and Agent Tooling](#10.7).

Sources: [CONTRIBUTING.md:22-31]()

---

## Performance Constraints

RTK enforces strict performance budgets to ensure it remains "invisible" to the developer:
- **Startup**: <10ms target for the binary to begin execution [CONTRIBUTING.md:59-64]().
- **Overhead**: Minimal tracking overhead via SQLite.
- **Efficiency**: `LazyLock` regex compilation is mandatory to avoid recompilation on the hot path [CONTRIBUTING.md:59-64](), [src/core/filter.rs:5]().
- **Async Restriction**: RTK is single-threaded; no async runtime is used to maintain startup speed [CONTRIBUTING.md:59-64]().
- **Memory**: Target <5MB memory footprint.

For details, see [Benchmarking and Performance](#10.4).

Sources: [CONTRIBUTING.md:59-64](), [src/core/filter.rs:5]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing/ARCHITECTURE.md](docs/contributing/ARCHITECTURE.md)
- [docs/contributing/CODING_PRACTICES.md](docs/contributing/CODING_PRACTICES.md)
- [src/cmds/README.md](src/cmds/README.md)
- [src/cmds/cloud/mod.rs](src/cmds/cloud/mod.rs)
- [src/cmds/dotnet/mod.rs](src/cmds/dotnet/mod.rs)
- [src/cmds/git/README.md](src/cmds/git/README.md)
- [src/cmds/git/mod.rs](src/cmds/git/mod.rs)
- [src/cmds/go/mod.rs](src/cmds/go/mod.rs)
- [src/cmds/js/mod.rs](src/cmds/js/mod.rs)
- [src/cmds/python/mod.rs](src/cmds/python/mod.rs)
- [src/cmds/ruby/mod.rs](src/cmds/ruby/mod.rs)
- [src/cmds/rust/mod.rs](src/cmds/rust/mod.rs)
- [src/cmds/system/mod.rs](src/cmds/system/mod.rs)
- [src/core/README.md](src/core/README.md)
- [src/core/arg_tokenizer/differential.rs](src/core/arg_tokenizer/differential.rs)
- [src/core/arg_tokenizer/frozen.rs](src/core/arg_tokenizer/frozen.rs)

</details>



## Purpose and Scope

This document details the physical and logical organization of the RTK codebase. It maps repository directories and workspace members to concrete code entities (`main.rs`, command modules, runner pipelines, tracking schemas) that implement RTK's token optimization, command routing, and proxy operations.

RTK operates as a CLI proxy designed to reduce LLM token consumption by 60–90% through intelligent output filtering [CONTRIBUTING.md:14-16]().

Sources: [CONTRIBUTING.md:14-16](), [src/cmds/README.md:1-12]()

---

## Repository Root Layout and Workspace Members

The repository is structured as a Cargo workspace containing the core CLI binary (`rtk`), the independent pipeline engine (`engine/`), and the LLM proxy daemon (`proxy/`).

### Root Layout Diagram

```mermaid
graph TB
    subgraph "Root Workspace"
        cargo["Cargo.toml<br/>Workspace Manifest"]
        src["src/<br/>Core CLI & Ecosystem Filters"]
        engine["engine/<br/>BUSL Pipeline Engine"]
        proxy["proxy/<br/>LLM Proxy Daemon"]
        text["text/<br/>Fixtures & Test Corpus"]
        hooks["hooks/<br/>Agent Hook Artifacts"]
    end
    
    src --> cmds["cmds/<br/>Ecosystem Command Modules"]
    src --> core["core/<br/>Shared Infrastructure"]
    src --> analytics["analytics/<br/>Economics & Gain Dashboards"]
    src --> hooks_src["hooks/<br/>Hook Lifecycle & Permissions"]
    src --> discover["discover/<br/>Lexer, Rules, Registry"]
    src --> filters["filters/<br/>TOML Filter Configurations"]
    src --> parser["parser/<br/>3-Tier Parsing Framework"]
    src --> learn["learn/<br/>Audit & Correction Detection"]
```
Sources: [CONTRIBUTING.md:10-10](), [src/cmds/README.md:1-12](), [src/core/README.md:1-15]()

### Key Workspace Directories

| Directory | Scope & Role |
|-----------|--------------|
| `src/` | Main Rust crate for the `rtk` binary (`main.rs`, `lib.rs`) |
| `engine/` | BUSL-licensed `rtk-engine` crate for declarative compression pipelines (`pipeline.toml`) |
| `proxy/` | Separate workspace daemon (`rtk-proxy`) intercepting provider API traffic for cache alignment |
| `text/` | Test fixtures, sample raw outputs, and regression corpora |
| `hooks/` | Deployed agent hook templates (Claude Code, Copilot, Cursor, etc.) |

Sources: [src/cmds/README.md:5-11](), [src/core/README.md:10-15]()

---

## Source Directory Organization (`src/`)

### 1. Command Modules (`src/cmds/`)
Executes external CLI tools, transforms stdout/stderr to reduce byte volume, and persists metrics via `core/tracking` [src/cmds/README.md:5-5](). Organized by ecosystem:
- **`git/`**: `git_cmd.rs`, `gh_cmd.rs`, `glab_cmd.rs`, `gt_cmd.rs`, `diff_cmd.rs`. Uses `trailing_var_arg = true` for native flags [src/cmds/git/README.md:7-8]().
- **`rust/`**: `cargo` subcommands (`build`, `test`, `clippy`, `check`, `nextest`, `install`) and `runner.rs` for JSON diagnostics grouping [src/cmds/README.md:29-29]().
- **`js/`**: `npm`, `pnpm`, `bun`, `deno`, `vitest`, `playwright`, `tsc`, `next`, `prettier`, `prisma`, `ng`, `lint_cmd` [src/cmds/README.md:30-30]().
- **`python/`**: `ruff`, `pytest`, `mypy`, `pip`, `sqlfluff` implementations [src/cmds/README.md:31-31]().
- **`go/`**: `go test/build/vet` NDJSON streaming and `golangci-lint` handlers [src/cmds/README.md:32-32]().
- **`dotnet/`**: `dotnet` build/test/restore wrappers, binlog parsing, and TRX report formatting [src/cmds/README.md:33-33]().
- **`cloud/`**: Containers (`docker`, `kubectl`, `oc`), `aws`, `curl`, `wget`, `psql`, and infrastructure TOML filters [src/cmds/README.md:34-34]().
- **`system/`**: `ls`, `tree`, `read`, `find`, `grep`/`rg`, `ast-grep`, `wc`, `json`, `diff`, `summary`, `env`, `ctest` [src/cmds/README.md:35-35]().
- **`ruby/`**: `rake`, `rspec`, `rubocop` with `ruby_exec()` auto-detection [src/cmds/README.md:36-36]().
- **`jvm/` / `php/`**: Gradle, Maven (SurefireBlock state machine), and PHP toolchain wrappers.

Sources: [src/cmds/README.md:21-37](), [src/cmds/git/README.md:7-19]()

### 2. Core Infrastructure (`src/core/`)
Domain-agnostic building blocks. Leaf module in the dependency graph [src/core/README.md:12-19]().
- **`tracking.rs`**: SQLite persistence (`commands`, `parse_failures`, `hook_decisions`, `attribution`) [src/core/README.md:63-86]().
- **`runner.rs`**: Execution harness implementing `run_filtered`, `run_streamed`, `run_passthrough`, and `emit_guarded` [CONTRIBUTING.md:52-52]().
- **`stream.rs`**: `StreamFilter` and `BlockHandler` traits for line-by-line processing [src/cmds/README.md:67-73]().
- **`toml_filter.rs`**: Declarative engine executing the 8-stage TOML DSL pipeline [src/core/README.md:21-33]().
- **`filter.rs`**: Source-file code stripper (`FilterLevel::None` / `Minimal` / `Aggressive`) used by `rtk read` [src/core/README.md:41-44]().
- **`arg_tokenizer.rs`**: Posix and MSBuild argument tokenization via `tokenize_grammar` and differential snapshot tests [src/core/README.md:143-150](), [src/core/arg_tokenizer/differential.rs:1-10]().
- **`guard.rs`**: `never_worse()` guard ensuring filtered output never exceeds raw byte length [CONTRIBUTING.md:52-52]().
- **`retriever.rs` & `tee.rs`**: Content-addressed recall store and output recovery tee hints [src/core/README.md:103-112]().
- **`utils.rs`**: Shared helpers (`truncate`, `strip_ansi`, `resolved_command`, `count_tokens`) [src/core/README.md:130-141]().

Sources: [src/core/README.md:10-149](), [CONTRIBUTING.md:52-52]()

### 3. Analytics and Economics (`src/analytics/`)
- **`cc_economics.rs` & `ccusage.rs`**: Interfaces with `ccusage` npm package and calculates API ROI metrics [src/analytics/ccusage.rs:1-5]().
- **`gain_cmd.rs`**: Implements `rtk gain` reporting across daily, weekly, and monthly intervals [src/analytics/README.md:9-9]().

Sources: [src/analytics/README.md:5-13](), [src/analytics/ccusage.rs:40-42]()

### 4. Hook System (`src/hooks/`)
- **`init/`**: Installer logic for `rtk init` flags (`--global`, `--local`, `--agent`) [docs/contributing/ARCHITECTURE.md:183-183]().
- **`permissions.rs`**: Rule loading and precedence (`Deny > Ask > Allow > Default`), `PermissionVerdict`, and `HookDecision` [docs/contributing/ARCHITECTURE.md:183-183]().
- **`integrity.rs` & `trust.rs`**: Runtime verification and setting verification [docs/contributing/ARCHITECTURE.md:183-183]().

Sources: [docs/contributing/ARCHITECTURE.md:181-185]()

### 5. Discover, Parser, Filters, and Learn
- **`src/discover/`**: Shell lexer (`lexer.rs`), rule matching (`rules.rs`), and subcommand registry (`registry.rs`) [docs/contributing/ARCHITECTURE.md:182-182]().
- **`src/parser/`**: 3-tier parsing framework (Full JSON, Degraded Regex, Passthrough) [src/parser/README.md:5-12]().
- **`src/filters/`**: 60+ built-in TOML filter files loaded via the lookup chain [src/core/README.md:34-38]().
- **`src/learn/`**: CLI correction detection and audit validation [src/learn/README.md:1-1]().

Sources: [src/core/README.md:34-38](), [src/parser/README.md:5-12](), [src/learn/README.md:1-1](), [docs/contributing/ARCHITECTURE.md:182-185]()

---

## Workspace Engines and Daemons

### Pipeline Engine (`engine/`)
The BUSL-licensed `rtk-engine` crate implements the declarative pipeline system. It houses compression methods (`ansi`, `cap`, `dedup`, `rle`, `minify_json`, `toon`, `md_slim`, `truncate`, `grep_group`, `base64_elide`, `web_md`, `lockfile`, `progress`, `strip_line_numbers`) and the pipeline evaluation registry.

Sources: [src/cmds/README.md:31-31](), [docs/contributing/ARCHITECTURE.md:1-5]()

### LLM Proxy Daemon (`proxy/`)
The separate `rtk-proxy` workspace daemon intercepts provider API traffic to compress payloads and align prompt caches. It includes `server.rs`, `forward.rs`, `ccr_forward.rs`, `relayed_auth.rs`, model pricing/tokenizer mapping, and pipeline ingest/redaction filters.

Sources: [docs/contributing/ARCHITECTURE.md:1-5]()

---

## Natural Language to Code Mapping

### Natural Language Space to Command Routing Code Entities
```mermaid
graph LR
    nl["User Bash Command<br/>'git log --oneline -5'"] -- "Hook Interception" --> lexer["src/discover/lexer.rs<br/>tokenize_shell()"]
    lexer --> rules["src/discover/rules.rs<br/>PATTERNS / RULES match"]
    rules --> main["src/main.rs<br/>Commands Enum dispatch"]
    main --> module["src/cmds/git/git_cmd.rs<br/>run(args, verbose)"]
```
Sources: [src/cmds/README.md:7-11](), [docs/contributing/ARCHITECTURE.md:66-81]()

### Natural Language Space to Output Transformation Code Entities
```mermaid
graph LR
    tool["External CLI Execution<br/>git process spawn"] -- "run_streaming()" --> runner["src/core/runner.rs<br/>run_filtered() / FilterMode"]
    runner --> filter["src/cmds/git/git_cmd.rs<br/>format_git_output()"]
    filter --> guard["src/core/guard.rs<br/>never_worse(raw, filtered)"]
    guard --> track["src/core/tracking.rs<br/>commands table SQLite insert"]
```
Sources: [CONTRIBUTING.md:52-52](), [src/core/runner.rs:91-157](), [docs/contributing/ARCHITECTURE.md:85-140]()

Sources: [CONTRIBUTING.md:52-52](), [src/core/runner.rs:91-157](), [docs/contributing/ARCHITECTURE.md:66-140]()

---

# Page: Adding New Commands

# Adding New Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing/ARCHITECTURE.md](docs/contributing/ARCHITECTURE.md)
- [docs/contributing/CODING_PRACTICES.md](docs/contributing/CODING_PRACTICES.md)
- [docs/contributing/TECHNICAL.md](docs/contributing/TECHNICAL.md)
- [src/cmds/README.md](src/cmds/README.md)
- [src/cmds/git/README.md](src/cmds/git/README.md)
- [src/core/README.md](src/core/README.md)
- [src/core/arg_tokenizer/differential.rs](src/core/arg_tokenizer/differential.rs)
- [src/core/arg_tokenizer/frozen.rs](src/core/arg_tokenizer/frozen.rs)
- [src/discover/README.md](src/discover/README.md)
- [src/discover/lexer.rs](src/discover/lexer.rs)
- [src/discover/registry.rs](src/discover/registry.rs)
- [src/discover/rules.rs](src/discover/rules.rs)
- [src/main.rs](src/main.rs)

</details>



This guide provides step-by-step instructions for adding new command modules to RTK. It covers the complete implementation workflow from creating a new command module to integrating it with tracking, discovery, and testing.

RTK functions as a command-line proxy. When a user runs `rtk <command>`, the tool parses the arguments, executes the underlying binary, intercepts the output, applies optimization filters, and then prints the result while tracking token savings in a local SQLite database `[docs/contributing/ARCHITECTURE.md:60-140]()`.

Sources: [docs/contributing/ARCHITECTURE.md:60-140]()

## Command Architecture Overview

RTK uses a **command proxy pattern** where each command is defined in the `Commands` enum in `main.rs`, routed to a specialized module, and tracked via SQLite metrics `[docs/contributing/TECHNICAL.md:21-57]()`. The architecture supports both simple commands (single function) and complex commands (subcommand enums with multiple operations).

### Command Flow Diagram

The following diagram illustrates the path from user output to filtered output, highlighting the key code entities involved in the lifecycle.

**RTK Command Lifecycle**
```mermaid
graph TD
    User["User/Claude Code<br/>executes command"]
    Cli["Cli struct<br/>main.rs"]
    ClapParse["Cli::try_parse()"]
    Commands["Commands enum<br/>main.rs"]
    Match["match cli.command"]
    
    subgraph "Command Module Layer"
        ModuleRun["module::run(args, verbose)<br/>Returns Result<i32>"]
        TimedStart["TimedExecution::start()<br/>tracking.rs"]
        RunnerRun["runner::run_filtered()<br/>runner.rs"]
        StreamRun["stream::run_streaming()<br/>stream.rs"]
    end
    
    subgraph "Infrastructure"
        Utils["utils::strip_ansi<br/>utils::truncate<br/>utils::detect_package_manager"]
        FilterLib["filter::filter_code<br/>filter::FilterLevel<br/>filter::detect_language"]
        Parser["OutputParser::parse<br/>ParseResult enum"]
    end
    
    DB[("~/.local/share/rtk/history.db<br/>commands table")]
    StdoutStderr["stdout/stderr<br/>Exit code preserved"]
    
    User --> Cli
    Cli --> ClapParse
    ClapParse --> Commands
    Commands --> Match
    Match --> ModuleRun
    
    ModuleRun --> TimedStart
    ModuleRun --> RunnerRun
    RunnerRun --> StreamRun
    StreamRun --> StdoutStderr
    
    TimedStart --> |"timer.track()"| DB
    
    ModuleRun -.->|"optional"| Utils
    ModuleRun -.->|"optional"| FilterLib
    ModuleRun -.->|"optional"| Parser
```

Sources: [src/cmds/README.md:38-61](), [src/cmds/README.md:22-23](), [src/cmds/README.md:83-90](), [src/core/runner.rs:166-167]()

### Two Command Patterns

RTK supports two architectural patterns depending on command complexity:

| Pattern | Use Case | Example Commands | Enum Location |
|---------|----------|------------------|---------------|
| **Simple Command** | Single operation, minimal state | `Wget`, `Curl`, `Env`, `Json` | `Commands` enum [src/main.rs:1-3]() |
| **Subcommand Enum** | Multiple related operations | `Git`, `Cargo`, `Pnpm` | `Commands` + dedicated enum [src/main.rs:1-3]() |

**Commands Enum Hierarchy**
```mermaid
graph TD
    Commands["Commands enum<br/>main.rs"]
    
    subgraph "Simple Commands"
        Ls["Ls { args }"]
        Tree["Tree { args }"]
        Read["Read { files, level, ... }"]
        Smart["Smart { file, model, ... }"]
    end
    
    subgraph "Subcommand Enums"
        Git["Git { command: GitCommands }"]
        GitSub["GitCommands enum"]
        
        Gh["Gh { subcommand, args }"]
        
        Glab["Glab { repo, group, subcommand, args }"]
    end
    
    Commands --> Ls
    Commands --> Tree
    Commands --> Read
    Commands --> Smart
    Commands --> Git
    Commands --> Gh
    Commands --> Glab
    
    Git --> GitSub
```

Sources: [src/main.rs:1-3]()

## Step-by-Step Implementation Guide

### Step 1: Create the Command Module

Create a new file in the appropriate language subdirectory (e.g., `src/cmds/python/your_command.rs`). Use the shared execution skeleton in `src/core/runner.rs` to handle tracking and exit codes automatically `[src/cmds/README.md:38-41]()`.

**Module Template:**
```rust
use crate::core::runner::{self, RunOptions};
use crate::core::utils;
use anyhow::Result;

/// Run your command with token-optimized output
pub fn run(args: &[String], verbose: u8) -> Result<i32> {
    let mut cmd = utils::resolved_command("your-tool");
    cmd.args(args);
    
    let args_display = args.join(" ");
    
    // Use the runner to handle execution, filtering, and tracking
    runner::run_filtered(
        cmd,
        "your-tool",
        &args_display,
        |raw| apply_your_filtering(raw),
        RunOptions::default().tee("your-tool")
    )
}

fn apply_your_filtering(output: &str) -> String {
    output.lines()
        .filter(|line| !line.is_empty())
        .collect::<Vec<_>>()
        .join("\n")
}
```

Sources: [src/cmds/README.md:100-110](), [src/cmds/README.md:42-60](), [CONTRIBUTING.md:104-106](), [src/core/runner.rs:218-235]()

### Step 2: Add Module Declaration to main.rs

Add your module to the module declarations at the top of `main.rs`. Ensure it follows the directory structure (e.g., `mod cmds { mod python { mod your_command; } }`). You will also need to add a `use` statement to bring the `run` function into scope for the `Commands` enum matching `[src/main.rs:1-3]()`.

Example for a new `your_command` in `src/cmds/system/`:
```rust
// src/main.rs
// ...
use cmds::system::{
    ast_grep_cmd, ctest_cmd, deps, env_cmd, format_cmd, json_cmd, local_llm, log_cmd, ls,
    pipe_cmd, read, search, summary, tree, wc_cmd, your_command_cmd, // <--- Add this line
};
// ...
```
Sources: [src/main.rs:1-3]()

### Step 3: Add Command Variant to Commands Enum

Add a new variant to the `Commands` enum in `main.rs` with `clap` attributes `[src/main.rs:1-3]()`.

```rust
#[derive(Debug, Subcommand)]
enum Commands {
    // ... existing commands ...

    /// Your command description
    YourCommand {
        #[arg(trailing_var_arg = true, allow_hyphen_values = true)]
        args: Vec<String>,
    },
}
```

| Attribute | Purpose |
|-----------|---------|
| `trailing_var_arg = true` | Captures all arguments following the command [src/main.rs:1-3]() |
| `allow_hyphen_values = true` | Allows passing flags like `--verbose` to the underlying tool [src/main.rs:1-3]() |

Sources: [src/main.rs:1-3]()

### Step 4: Add Routing Logic in main()

Add a match arm in the `main()` function to route the parsed CLI command to your module's `run` function `[src/main.rs:1-3]`.

```rust
// src/main.rs
fn main() -> Result<()> {
    // ...
    match cli.command {
        // ... existing commands ...
        Commands::YourCommand { args } => {
            cmds::system::your_command_cmd::run(&args, cli.verbose)
        }
    }
    // ...
}
```
Sources: [src/main.rs:1-3]()

### Step 5: Update Discover Rules

To ensure RTK can suggest or automatically rewrite the command when detected in shell history (via `rtk discover` or hooks), add a rule to `src/discover/rules.rs` `[src/discover/rules.rs:1-21]()`.

Add a corresponding `RtkRule` to the `RULES` slice in `src/discover/rules.rs`:
```rust
// src/discover/rules.rs
pub const RULES: &[RtkRule] = &[
    // ... existing rules ...
    RtkRule {
        pattern: r"^your-tool\s+",
        rtk_cmd: "rtk your-tool",
        pipeline_safety: PipelineSafety::ProducerOnly,
        rewrite_prefixes: &["your-tool"],
        category: "Utility",
        savings_pct: 70.0,
        subcmd_savings: &[],
        subcmd_status: &[],
        ..RtkRule::DEFAULT
    },
];
```
The `pipeline_safety` field indicates whether the command can be rewritten as a producer (first command in a pipe), a final consumer (last command), or both `[src/discover/rules.rs:3-20]`. For most new commands, `PipelineSafety::ProducerOnly` is a safe default.

Sources: [src/discover/rules.rs:59-60](), [src/discover/rules.rs:22-32](), [src/discover/rules.rs:34-49]()

## Implementation Patterns

### Pattern: Exit Code Preservation

RTK must never hide failures from the parent process (like a CI runner or an AI agent). The runner functions automatically handle exit code propagation via `Ok(result.exit_code)` `[CONTRIBUTING.md:53-57]()`. If a filter fails, RTK falls back to raw output to ensure the user workflow is never blocked.

Sources: [CONTRIBUTING.md:53-57](), [src/cmds/README.md:38-61](), [src/core/runner.rs:205-206]()

### Pattern: Filter Modes

When implementing a command, choose the appropriate `FilterMode` based on the output structure `[src/cmds/README.md:67-82]()`:

| Scenario | Runner | FilterMode | Why |
|----------|--------|------------|-----|
| Parse structured output (JSON) | `run_filtered()` | `CaptureOnly` | Needs full text to parse structure [src/cmds/README.md:78-78]() |
| Long-running output | `run_streamed()` | `Streaming` | Low memory, real-time output [src/cmds/README.md:79-79]() |
| No filtering, just track | `run_passthrough()` | `Passthrough` | Zero overhead, inherits TTY [src/cmds/README.md:80-80]() |

Sources: [src/cmds/README.md:67-82](), [src/core/runner.rs:84-89]()

### Pattern: Error Block Filtering (Streaming)

For long-running tools, use `run_streamed` with a `StreamFilter` to emit errors as they occur. The error streaming helpers provide a template for capturing blocks of text that match error patterns while discarding noise `[src/cmds/README.md:71-71]()`.

Sources: [src/cmds/README.md:71-71]()

## Testing Requirements

Every new command must include:

1.  **Unit Tests**: Located within the command module using `#[cfg(test)]`. Use `LazyLock` for regex to ensure performance targets `[CONTRIBUTING.md:59-64]()`.
2.  **Token Savings Validation**: Verify that the filter achieves 60-90% savings using real output fixtures `[CONTRIBUTING.md:72-86]()`.
3.  **Discovery Test**: Verify the command is correctly classified by `classify_command` in `src/discover/registry.rs` `[src/discover/registry.rs:19-32]()`.

```rust
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn test_filter_logic() {
        let input = "verbose noise\nerror: actual issue";
        let filtered = apply_your_filtering(input);
        assert!(filtered.contains("error"));
        assert!(!filtered.contains("noise"));
    }
}
```

Sources: [src/discover/registry.rs:19-32](), [CONTRIBUTING.md:59-64]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/rtk-testing-specialist.md](.claude/agents/rtk-testing-specialist.md)
- [.claude/agents/system-architect.md](.claude/agents/system-architect.md)
- [.claude/hooks/rtk-rewrite.sh](.claude/hooks/rtk-rewrite.sh)
- [.claude/hooks/rtk-suggest.sh](.claude/hooks/rtk-suggest.sh)
- [.claude/rules/cli-testing.md](.claude/rules/cli-testing.md)
- [scripts/benchmark.sh](scripts/benchmark.sh)
- [scripts/test-all.sh](scripts/test-all.sh)
- [tests/fixtures/diff/diff_rn_raw.txt](tests/fixtures/diff/diff_rn_raw.txt)
- [tests/fixtures/diff/diff_u_crlf_raw.txt](tests/fixtures/diff/diff_u_crlf_raw.txt)
- [tests/fixtures/diff/diff_u_raw.txt](tests/fixtures/diff/diff_u_raw.txt)
- [tests/fixtures/diff/git_diff_copy_raw.txt](tests/fixtures/diff/git_diff_copy_raw.txt)
- [tests/fixtures/diff/git_diff_function_context_raw.txt](tests/fixtures/diff/git_diff_function_context_raw.txt)
- [tests/fixtures/diff/git_diff_mode_raw.txt](tests/fixtures/diff/git_diff_mode_raw.txt)
- [tests/fixtures/diff/git_diff_multifile_raw.txt](tests/fixtures/diff/git_diff_multifile_raw.txt)
- [tests/fixtures/diff/git_diff_rename_delete_binary_raw.txt](tests/fixtures/diff/git_diff_rename_delete_binary_raw.txt)
- [tests/fixtures/diff/git_diff_u0_raw.txt](tests/fixtures/diff/git_diff_u0_raw.txt)
- [tests/fixtures/diff/git_format_patch_cover_raw.txt](tests/fixtures/diff/git_format_patch_cover_raw.txt)
- [tests/fixtures/diff/git_format_patch_series_raw.txt](tests/fixtures/diff/git_format_patch_series_raw.txt)
- [tests/grep_context_test.rs](tests/grep_context_test.rs)
- [tests/grep_faithful_format_test.rs](tests/grep_faithful_format_test.rs)
- [tests/guard_integration_test.rs](tests/guard_integration_test.rs)
- [tests/search_compress_test.rs](tests/search_compress_test.rs)
- [tests/search_error_test.rs](tests/search_error_test.rs)
- [tests/search_faithful_test.rs](tests/search_faithful_test.rs)
- [tests/search_file_list_fold_test.rs](tests/search_file_list_fold_test.rs)

</details>



This wiki page documents the testing infrastructure, helper scripts, integration test suites, large fixtures corpus, guard/differential testing mechanisms, and CLI testing rules used across the RTK codebase to ensure functional correctness, high token reduction efficiency, and robust multi-platform execution.

---

## Testing Architecture and Hierarchy

RTK employs a multi-layered testing strategy combining shell-based smoke tests (`scripts/test-all.sh`), token reduction benchmarks (`scripts/benchmark.sh`), isolated integration tests (`tests/`), and Rust unit tests (`#[cfg(test)]`) to validate all command modules.

### Test Layer Hierarchy and Code Entities

The following diagram bridges natural language test tiers to concrete code entities, scripts, and test functions within the codebase:

```mermaid
graph TB
    CI["GitHub Actions CI"]
    
    subgraph "Smoke & Benchmark Layer"
        SmokeScript["scripts/test-all.sh"]
        BenchScript["scripts/benchmark.sh"]
        TestHelpers["assert_ok, assert_contains<br/>scripts/test-all.sh:24-89"]
        CountTokens["count_tokens<br/>scripts/benchmark.sh:31-35"]
    end
    
    subgraph "Integration Test Layer"
        GuardTest["tests/guard_integration_test.rs"]
        FaithfulGrep["tests/grep_faithful_format_test.rs"]
        SearchFaithful["tests/search_faithful_test.rs"]
        ErrorTest["tests/search_error_test.rs"]
        SearchCompress["tests/search_compress_test.rs"]
        FileListFold["tests/search_file_list_fold_test.rs"]
    end
    
    subgraph "Core Guards & Rules"
        GuardRs["src/core/guard.rs::never_worse"]
        CliTestingRules[".claude/rules/cli-testing.md"]
    end
    
    CI --> SmokeScript
    CI --> BenchScript
    SmokeScript --> TestHelpers
    BenchScript --> CountTokens
    
    CI --> CargoTest["cargo test"]
    CargoTest --> GuardTest
    CargoTest --> FaithfulGrep
    CargoTest --> SearchFaithful
    CargoTest --> ErrorTest
    CargoTest --> SearchCompress
    CargoTest --> FileListFold
    
    GuardTest --> GuardRs
    CliTestingRules --> CargoTest
```

Sources: [scripts/test-all.sh:1-89](), [scripts/benchmark.sh:31-35](), [tests/guard_integration_test.rs:1-43](), [tests/grep_faithful_format_test.rs:1-40](), [tests/search_faithful_test.rs:1-41](), [tests/search_error_test.rs:1-26](), [tests/search_compress_test.rs:1-16](), [tests/search_file_list_fold_test.rs:1-14](), [.claude/rules/cli-testing.md:1-40]()

---

## Smoke Test Suite (`scripts/test-all.sh`)

The primary functional test suite is implemented in `scripts/test-all.sh`, a Bash script that exercises every RTK command with real tool invocations to catch post-merge regressions [scripts/test-all.sh:1-8]().

### Assertion Helper Functions

The test suite provides core assertion primitives defined in `scripts/test-all.sh` to validate command execution:

| Helper Function | Purpose | Implementation Location |
|-----------------|---------|-------------------------` |
| `assert_ok` | Asserts command exits with status `0` | [scripts/test-all.sh:24-38]() |
| `assert_contains` | Asserts command output contains expected substring | [scripts/test-all.sh:40-55]() |
| `assert_exit_ok` | Silent execution success check | [scripts/test-all.sh:57-69]() |
| `assert_fails` | Negative testing for expected failure status | [scripts/test-all.sh:71-82]() |
| `assert_help` | Validates command help text output (`Usage:`) | [scripts/test-all.sh:84-89]() |

Sources: [scripts/test-all.sh:24-89]()

---

## Benchmark System (`scripts/benchmark.sh`)

Token reduction across 60+ commands is measured via `scripts/benchmark.sh`. It enforces a savings floor and outputs comparison metrics.

### Token Estimation Algorithm
RTK estimates token counts using a character-length heuristic where approximately 4 characters equal 1 token [scripts/benchmark.sh:31-35]():
```bash
count_tokens() {
  local input="$1"
  local len=${#input}
  echo $(( (len + 3) / 4 ))
}
```

### Benchmark Data Flow

```mermaid
sequenceDiagram
    participant BenchScript as "scripts/benchmark.sh"
    participant UnixCmd as "Unix Command"
    participant RtkCmd as "rtk binary"
    participant BenchDir as "scripts/benchmark/diff/"
    
    BenchScript->>UnixCmd: "eval unix_cmd 2>&1"
    UnixCmd-->>BenchScript: "unix_out"
    BenchScript->>RtkCmd: "eval rtk_cmd 2>&1"
    RtkCmd-->>BenchScript: "rtk_out"
    
    BenchScript->>BenchScript: "count_tokens(unix_out)"
    BenchScript->>BenchScript: "count_tokens(rtk_out)"
    
    alt Local Non-CI Mode
        BenchScript->>BenchDir: "Write markdown diff reports"
    end
    
    BenchScript->>BenchScript: "Evaluate savings percentage against >=60% target"
```

Sources: [scripts/benchmark.sh:31-148]()

---

## Engine Faithfulness and Exit Codes

Integration tests in `tests/` enforce that RTK never violates the engine-faithfulness contract—meaning `rtk grep` executes `grep` and `rtk rg` executes `rg` with their native semantics [tests/search_faithful_test.rs:1-5]().

### Regex Dialects and Ignore Semantics
- **Regex Dialects:** Verified in `tests/search_faithful_test.rs`, ensuring `rtk grep` treats `|` as a literal BRE pipe while `rtk rg` treats it as ERE alternation [tests/search_faithful_test.rs:106-137]().
- **Ignore Semantics:** Verified in `tests/search_faithful_test.rs`, confirming `rtk rg` respects `.ignore` files while `rtk grep -r` descends into all subdirectories [tests/search_faithful_test.rs:143-177]().

### Exit Code and Error Propagation
- **Exit Propagation:** `tests/search_error_test.rs` validates that missing files and bad regexes propagate exact exit codes (e.g., exit `2` for syntax errors) and surface engine stderr without synthetic wrapper messages [tests/search_error_test.rs:1-127]().

Sources: [tests/search_faithful_test.rs:1-177](), [tests/search_error_test.rs:1-127]()

---

## Hook and Rewrite Testing

LLM agent integration hooks are tested for JSON output correctness and permission rule compliance.

### Rewrite Hook Protocol (`.claude/hooks/rtk-rewrite.sh`)
The auto-rewrite hook processes JSON payloads from Claude Code (`PreToolUse:Bash`), interacting with `rtk rewrite` using a strict exit code protocol [pkg:.claude/hooks/rtk-rewrite.sh:1-112]():
- **Exit `0`:** Rewrite found and allow rule matched -> auto-allow tool execution.
- **Exit `1`:** No equivalent found -> pass through unchanged.
- **Exit `2`:** Deny rule matched -> pass through to native deny handlers.
- **Exit `3`:** Ask rule matched -> rewrite command but omit permission decision to trigger user confirmation prompt.

Sources: [.claude/hooks/rtk-rewrite.sh:1-111]()

---

## Never-Worse Guard and Differential Testing

The "never-worse" guard mechanism protects against filter bloat, ensuring filtered output is never larger than raw input unless explicitly allowed [src/core/guard.rs:1-71](), [tests/guard_integration_test.rs:1-43]().

### Guard Implementation and Integration Tests
- **Guard Logic:** Defined in `src/core/guard.rs`, comparing token estimates between raw and filtered outputs [src/core/guard.rs:1-71]().
- **Bloat Prevention:** `tests/guard_integration_test.rs` verifies that small inputs (e.g., tiny JSON strings) bypass pretty-printing if expansion increases token size [tests/guard_integration_test.rs:28-43]().
- **Search Formatting & Compression:** `tests/grep_faithful_format_test.rs`, `tests/search_compress_test.rs`, and `tests/grep_context_test.rs` ensure context flags (`-A`, `-B`, `-C`), file list folding (`-l`), and match grouping preserve exact byte-level or logical correctness without leaking NUL bytes [tests/grep_faithful_format_test.rs:1-176](), [tests/search_compress_test.rs:1-227](), [tests/grep_context_test.rs:1-178](), [tests/search_file_list_fold_test.rs:1-217]().

Sources: [src/core/guard.rs:1-71](), [tests/guard_integration_test.rs:1-60](), [tests/grep_faithful_format_test.rs:1-176](), [tests/search_compress_test.rs:1-227](), [tests/grep_context_test.rs:1-178](), [tests/search_file_list_fold_test.rs:1-217]()

---

## CLI Testing Rules and Fixtures Corpus

Per `.claude/rules/cli-testing.md`, RTK development enforces strict unit testing, fixture management, and token savings floors [.claude/rules/cli-testing.md:1-199]().

### Fixture Strategy
Developers choose between two patterns based on filter requirements [.claude/rules/cli-testing.md:30-40]():
1. **Inline Literal Strings:** Used in `src/cmds/**` unit tests for small, representative input strings.
2. **Real Captured Fixtures via `include_str!`:** Used for large, format-sensitive outputs stored in `tests/fixtures/` (e.g., captured Maven, Gradle, and GitHub CLI raw outputs) [.claude/rules/cli-testing.md:35-39]().

### Token Accuracy Requirement
All filters must verify a minimum token savings floor using real fixtures [.claude/rules/cli-testing.md:75-131](). Dropping below the required savings threshold is treated as a CI release blocker [.claude/rules/cli-testing.md:123-131]().

Sources: [.claude/rules/cli-testing.md:1-199]()

---

# Page: Benchmarking and Performance

# Benchmarking and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/rtk-rewrite.sh](.claude/hooks/rtk-rewrite.sh)
- [.claude/hooks/rtk-suggest.sh](.claude/hooks/rtk-suggest.sh)
- [.github/workflows/pr-target-check.yml](.github/workflows/pr-target-check.yml)
- [scripts/benchmark-sessions/lib/runner.py](scripts/benchmark-sessions/lib/runner.py)
- [scripts/benchmark.sh](scripts/benchmark.sh)
- [scripts/benchmark/cleanup.ts](scripts/benchmark/cleanup.ts)
- [scripts/benchmark/cloud-init.yaml](scripts/benchmark/cloud-init.yaml)
- [scripts/benchmark/lib/report.ts](scripts/benchmark/lib/report.ts)
- [scripts/benchmark/lib/test.ts](scripts/benchmark/lib/test.ts)
- [scripts/benchmark/lib/vm.ts](scripts/benchmark/lib/vm.ts)
- [scripts/benchmark/rebuild.ts](scripts/benchmark/rebuild.ts)
- [scripts/benchmark/run.ts](scripts/benchmark/run.ts)
- [scripts/test-all.sh](scripts/test-all.sh)

</details>



## Purpose and Scope

This document details RTK's performance constraints, optimization techniques, and measurement methodology. It explains how RTK maintains minimal overhead (~1-3ms tracking, ~5-10ms total startup) while providing 60-90% token reduction [Cargo.toml:7-13](). RTK is designed as a "zero-cost" proxy where the latency added by the tool is imperceptible to the human developer and negligible to the LLM agent [Cargo.toml:71-71]().

The core design philosophy prioritizes speed to ensure that developers do not perceive any delay. This is achieved through a synchronous architecture that avoids the overhead of an async runtime, except for fire-and-forget telemetry which is offloaded to a background thread to prevent blocking the CLI [src/core/telemetry.rs:65-69]().

Sources: [Cargo.toml:7-13](), [Cargo.toml:71-71](), [src/core/telemetry.rs:65-69]()

---

## Performance Targets

RTK enforces strict performance constraints to ensure no friction in developer workflows. These targets are monitored using integration benchmarks and CI gates.

| Metric | Target | Rationale / Failure Threshold |
|--------|--------|-------------------------------|
| **Cold Startup** | <10ms | Hundreds of commands per session must not lag. |
| **Tracking Overhead** | ~1-3ms | SQLite persistence must not slow down local test loops. |
| **Memory Usage** | <5MB | Allows massive concurrency in CI environments. |
| **Binary Size** | <5MB | Stripped release target. Controlled via LTO and symbol stripping [Cargo.toml:59-64](). |
| **Token Savings** | 60-90% | Primary mission. Verified via `testSavings` in benchmarks [scripts/benchmark/lib/test.ts:93-131](). |

### Execution Overhead

The following diagram illustrates the relationship between the user command and the RTK proxy overhead components, mapping natural language concepts to code entities.

**Natural Language Space to Code Entity Space: Execution Overhead**

```mermaid
graph LR
    UserCmd[""rtk git status"<br/>User Input"]
    Overhead[""Total Overhead"<br/>target: <10ms"]
    GitExec[""git status"<br/>Child Process<br/>std::process::Command"]
    Result[""Filtered Output"<br/>60-90% reduction"]
    
    UserCmd --> Overhead
    Overhead --> GitExec
    GitExec --> Result
    
    Overhead -.->|"2-3ms"| Parsing[""clap" Parsing<br/>clap::Parser"]
    Overhead -.->|"1-2ms"| Exec[""Command Spawn"<br/>src/core/utils.rs::execute_command"]
    Overhead -.->|"2-8ms"| Filter[""Filtering Logic"<br/>src/cmds/ ecosystem"]
    Overhead -.->|"1-3ms"| Track[""SQLite INSERT"<br/>src/core/tracking.rs::TimedExecution"]
```

Sources: [Cargo.toml:59-64](), [src/core/utils.rs:59-66](), [src/core/tracking.rs:16-23](), [scripts/benchmark/lib/test.ts:93-131]()

---

## Overhead Budget Breakdown

### Measured Overhead by Phase

RTK utilizes a synchronous architecture to avoid the overhead of an async runtime (like Tokio), which would increase binary size and startup time. The execution flow is strictly linear to minimize context switching, with the exception of `maybe_ping()` which spawns a thread to avoid blocking the user [src/core/telemetry.rs:65-69]().

```mermaid
graph TB
    subgraph "Command Lifecycle - 8ms Total"
        Parse[""1. Clap Parsing"<br/>2-3ms<br/>clap::Parser"]
        Route[""2. Command Route"<br/><1ms<br/>main.rs::Commands enum"]
        Spawn[""3. Process Spawn"<br/>1-2ms<br/>src/core/utils.rs::execute_command"]
        Filter[""4. Output Filter"<br/>2-8ms<br/>src/cmds/*"]
        Track[""5. SQLite Track"<br/>1-3ms<br/>src/core/tracking.rs::TimedExecution"]
    end
    
    Parse --> Route
    Route --> Spawn
    Spawn --> Filter
    Filter --> Track
    
    ExtCmd[""External Binary"<br/>(git, cargo, npm)"]
    Spawn -.->|"fork/exec"| ExtCmd
    ExtCmd -.->|"stdout/stderr"| Filter
```

### Component Implementation Details

| Component | Implementation | Optimization |
|-----------|----------------|--------------|
| **Clap Parsing** | `clap` crate [Cargo.toml:16]() | Uses derive-based static dispatch. |
| **Process Spawn** | `std::process::Command` [src/core/utils.rs:13]() | Standard library execution with captured output. |
| **Regex Matching** | `regex` crate [Cargo.toml:28]() | Pre-compiled patterns via `LazyLock` [src/core/utils.rs:53-54](). |
| **SQLite Tracking** | `rusqlite` crate [Cargo.toml:33]() | Persistent storage of command metrics using `Tracker` [src/core/tracking.rs:91-93](). |
| **Binary Stripping** | `Cargo.toml` release profile [Cargo.toml:59-64]() | `lto = true`, `strip = true`, `panic = "abort"`, and `codegen-units = 1`. |

Sources: [Cargo.toml:16-33](), [Cargo.toml:59-64](), [src/core/utils.rs:13](), [src/core/utils.rs:53-54](), [src/core/tracking.rs:91-93]()

---

## Optimization Techniques

### 1. Lazy Static Regex Compilation
RTK enforces a strict rule: All patterns must use `LazyLock` (or previously `lazy_static!`) to ensure they are compiled exactly once at first use [src/core/utils.rs:53-54](). Compiling a regex inside a loop or for every command would destroy the <10ms startup target.

```mermaid
graph LR
    FirstCall[""First Invocation"<br/>e.g. 'rtk rust'"]
    LazyInit[""LazyLock"<br/>Compile Regex<br/>one-time init"]
    RegexCache[""Static PATTERNS"<br/>Compiled Regex"]
    SubsequentCalls[""Subsequent Calls"<br/>0ms overhead"]
    
    FirstCall --> LazyInit
    LazyInit --> RegexCache
    RegexCache --> SubsequentCalls
    
    RegexCache -.->|"reuse"| Match[""PATTERN.replace_all()"<br/>No recompilation"]
```

Sources: [Cargo.toml:28](), [src/core/utils.rs:53-57]()

### 2. Zero-Copy String Handling and Allocations
RTK minimizes heap allocations by working with string slices (`&str`) and avoiding unnecessary clones. Filtering logic processes lines as slices where possible. Large outputs that fail are handled by `tee_raw`, which performs a safe UTF-8 boundary truncation before writing to disk to minimize memory impact [src/core/tee.rs:147-158]().

**Natural Language Space to Code Entity Space: Memory Management**

```mermaid
graph TB
    RawOutput[""Raw Output"<br/>from Child Process"]
    FilterIn[""&str Reference"<br/>Zero-copy slice"]
    FilterLogic[""Filter Logic"<br/>src/cmds/"]
    FinalOut[""Final String"<br/>Single Allocation"]
    
    RawOutput --> FilterIn
    FilterIn --> FilterLogic
    FilterLogic --> FinalOut
    
    subgraph "Avoid"
        CloneLine[""line.to_string()"<br/>Heap Allocation"]
    end
```

Sources: [src/core/tee.rs:147-158]()

### 3. Binary Size and Resource Constraints
RTK targets a binary size of <5MB for stripped builds. The release profile in `Cargo.toml` uses aggressive optimization levels to keep the binary small and startup fast [Cargo.toml:59-64]().

| Metric | Limit | Enforcement |
|-------------|------------|----------------|
| **Binary Size** | <5MB | `strip = true` and `panic = "abort"` in release profile [Cargo.toml:63-64](). |
| **Memory (RSS)** | <5MB | Monitored via benchmark suite [scripts/benchmark/run.ts:66-71](). |
| **Startup** | <10ms | Measured during integration testing [scripts/benchmark/lib/test.ts:53-55](). |

Sources: [Cargo.toml:59-64](), [scripts/benchmark/run.ts:66-71](), [scripts/benchmark/lib/test.ts:53-55]()

---

## Performance Measurement

### Benchmarking Methodology

RTK employs two primary benchmarking tools: `scripts/benchmark.sh` for token savings and `scripts/benchmark/run.ts` for comprehensive integration testing within a VM.

#### 1. `scripts/benchmark.sh` (Token Savings)

This Bash script automates the process of comparing raw command output with RTK's filtered output to quantify token savings. It executes a series of commands, both directly and through `rtk`, captures their `stdout` and `stderr`, and then estimates token counts.

**Key Features:**
*   **Token Estimation**: Uses a simple `count_tokens` function that divides string length by 4, approximating LLM tokenization [scripts/benchmark.sh:31-34]().
*   **Command Execution**: Runs both the raw `unix_cmd` and the `rtk_cmd`, capturing all output (stdout and stderr) [scripts/benchmark.sh:52-53]().
*   **Comparison and Reporting**: Calculates token savings and prints a formatted table with icons indicating success (✅), warning (⚠️), or failure (❌) [scripts/benchmark.sh:60-111]().
*   **Output Persistence**: For local runs (not in CI), it saves raw, RTK, and diff outputs to markdown files in `scripts/benchmark/unix/`, `scripts/benchmark/rtk/`, and `scripts/benchmark/diff/` respectively [scripts/benchmark.sh:113-147]().
*   **Guardrail Testing**: Explicitly tests scenarios where RTK's output might be larger than the raw output, which should be prevented by the `never_worse` guard [src/core/guard.rs:21-26](). For example, `rtk diff` has specific exceptions to this rule for "invisible differences" like CRLF vs LF [src/cmds/git/diff_cmd.rs:117-119]().

**Example Usage:**
```bash
./scripts/benchmark.sh
```

**Output Structure:**
The script prints a table like this:
```
   TEST                     │ SHELL                                    │ RTK                                      │ TOKENS
───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
✅ ls                       │ ls -la                                   │ /path/to/rtk ls                          │   1000 →    200 (+80%)
⚠️ ls src/                  │ ls -la src/                              │ /path/to/rtk ls src/                     │    500 →    300 (+40%)
🔴 diff (negative)         │ diff file1 file2                         │ /path/to/rtk diff file1 file2            │     10 →     12 (-20%)
```

**Token Savings Calculation:**
The `count_tokens` function is a simple byte-to-token approximation:
```bash
count_tokens() {
  local input="$1"
  local len=${#input}
  echo $(( (len + 3) / 4 ))
}
```
This estimates tokens by dividing the byte length by 4, a common heuristic for English text.

Sources: [scripts/benchmark.sh:31-34](), [scripts/benchmark.sh:52-53](), [scripts/benchmark.sh:60-111](), [scripts/benchmark.sh:113-147](), [src/core/guard.rs:21-26](), [src/cmds/git/diff_cmd.rs:117-119]()

#### 2. `scripts/benchmark/run.ts` (TypeScript VM Harness)

This TypeScript-based harness orchestrates a comprehensive integration test suite within a Multipass VM. It covers build quality, functional correctness, and performance metrics.

**Workflow:**
1.  **VM Setup**: Ensures a Multipass VM (`rtk-test`) is ready, creating and provisioning it with `cloud-init.yaml` if necessary [scripts/benchmark/lib/vm.ts:145-179](). This includes installing Rust, Go, Node, .NET, etc.
2.  **Transfer & Build**: Transfers the RTK source code to the VM and builds it in release mode. It also checks the binary size against a relaxed 8MB limit for ARM Linux VM builds [scripts/benchmark/run.ts:58-71](), [scripts/benchmark/lib/vm.ts:97-136]().
3.  **Cargo Quality Checks**: Runs `cargo fmt --check`, `cargo clippy`, and `cargo test` inside the VM to ensure code quality [scripts/benchmark/run.ts:77-93]().
4.  **Built-in Command Tests**: Executes a wide array of `rtk` commands (e.g., `git status`, `ls`, `read`, `cargo build`, `pytest`) and asserts their exit codes and output sizes [scripts/benchmark/run.ts:103-159]().
5.  **Rewrite Engine Tests**: Verifies the `rtk rewrite` functionality by comparing input commands with expected rewritten outputs [scripts/benchmark/lib/test.ts:136-158]().
6.  **Reporting**: Collects all test results, including pass/fail status, exit codes, output sizes, and durations, and generates a detailed report [scripts/benchmark/lib/report.ts:16-100]().

**Key Functions:**
*   `vmEnsureReady()`: Manages the Multipass VM lifecycle [scripts/benchmark/lib/vm.ts:145-179]().
*   `vmBuildRtk()`: Transfers source and builds RTK within the VM [scripts/benchmark/lib/vm.ts:97-136]().
*   `testCmd()`: Executes a command in the VM and asserts its exit code, recording duration and output size [scripts/benchmark/lib/test.ts:48-88]().
*   `testSavings()`: Compares raw and RTK output for token savings, similar to `benchmark.sh` but integrated into the VM harness [scripts/benchmark/lib/test.ts:93-131]().
*   `testRewrite()`: Tests the command rewrite engine [scripts/benchmark/lib/test.ts:136-158]().
*   `saveReport()`: Generates and saves a comprehensive report of all test phases [scripts/benchmark/lib/report.ts:105-113]().

**Performance Constraints in `run.ts`:**
*   **Binary Size**: Checked after `vmBuildRtk` [scripts/benchmark/run.ts:66-71]().
*   **Startup Time**: Implicitly measured by `testCmd`'s `duration` field, which captures the execution time of each `rtk` command [scripts/benchmark/lib/test.ts:53-55]().
*   **Token Savings**: Explicitly tested by `testSavings` [scripts/benchmark/lib/test.ts:93-131]().

Sources: [scripts/benchmark/run.ts:58-71](), [scripts/benchmark/run.ts:77-93](), [scripts/benchmark/run.ts:103-159](), [scripts/benchmark/lib/vm.ts:145-179](), [scripts/benchmark/lib/vm.ts:97-136](), [scripts/benchmark/lib/test.ts:48-88](), [scripts/benchmark/lib/test.ts:93-131](), [scripts/benchmark/lib/test.ts:136-158](), [scripts/benchmark/lib/report.ts:16-100](), [scripts/benchmark/lib/report.ts:105-113](), [scripts/benchmark/lib/test.ts:53-55]()

### 3. `benchmark-sessions`

The `benchmark-sessions` concept refers to the aggregate data collected over multiple `rtk` command executions, which is then analyzed by tools like `rtk gain` and `rtk discover`. While not a direct benchmarking script, it provides a real-world view of performance and token savings over time.

*   **`rtk gain`**: Reports token savings and execution counts over various timeframes (daily, weekly, monthly) and projects [src/analytics/gain_cmd.rs](). This command leverages the `TimedExecution` tracking data stored in SQLite [src/core/tracking.rs:16-23]().
*   **`rtk discover`**: Scans historical command data to identify potential optimization gaps or commands that could benefit from RTK's filtering [src/discover/mod.rs]().

These tools provide a feedback loop, allowing developers to see the practical impact of RTK's performance and token optimization strategies in their daily workflow.

Sources: [src/analytics/gain_cmd.rs](), [src/core/tracking.rs:16-23](), [src/discover/mod.rs]()

### Anti-Patterns to Avoid
1.  **Async Runtimes**: Do not add `tokio`. RTK must remain synchronous to maintain its memory footprint and startup speed. Telemetry uses `std::thread::spawn` for the only non-blocking task [src/core/telemetry.rs:66-69]().
2.  **In-Function Regex**: Any use of `Regex::new()` outside of a `LazyLock` block is a performance regression [src/core/utils.rs:53-54](). The `.unwrap()` on `LazyLock` initialization is acceptable as it's a one-time operation [src/cmds/git/diff_cmd.rs:18-19]().
3.  **Unnecessary I/O**: The `Tracker` uses a single SQLite connection for pings to minimize disk I/O [src/core/telemetry.rs:79-85]().

Sources: [src/core/telemetry.rs:66-85](), [src/core/utils.rs:53-54](), [src/cmds/git/diff_cmd.rs:18-19]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [build.rs](build.rs)
- [docs/guide/resources/editions.md](docs/guide/resources/editions.md)
- [release-please-config.json](release-please-config.json)
- [src/cmds/dotnet/binlog.rs](src/cmds/dotnet/binlog.rs)
- [src/cmds/dotnet/dotnet_trx.rs](src/cmds/dotnet/dotnet_trx.rs)
- [src/core/pipeline_cmd.rs](src/core/pipeline_cmd.rs)
- [tests/windows_stack_reserve_test.rs](tests/windows_stack_reserve_test.rs)

</details>



This page details the build system and dependencies of RTK, focusing on the Cargo workspace configuration, crate members, feature flags, release profile optimizations, and the `build.rs` compilation script.

## Workspace Structure and Cargo Workspace Members

The RTK repository is structured as a Cargo workspace containing the main CLI application and several internal library crates. The workspace members are defined in `[Cargo.toml:20-22]()`:

- `.` (the root `rtk` binary crate)
- `text` (`rtk-text` shared text utility crate)
- `engine` (`rtk-engine` compression core)
- `plugin` (`rtk-plugin` plugin integration layer)

Note that the `proxy/` workspace directory (implementing the `rtk-proxy` daemon) is deliberately excluded from the workspace `members` list to prevent `tokio` and `axum` dependencies from bloating the CLI dependency graph and lockfile [Cargo.toml:6-15](). However, cargo scans manifests repository-wide, so the proxy daemon is built independently via `cargo build --release --manifest-path proxy/Cargo.toml` [Cargo.toml:6-15]().

**Sources:** [Cargo.toml:6-22]()

## Feature Flags and Editions

RTK supports conditional compilation flags to decouple its core hook and filtering logic from the BUSL-1.1 licensed compression engine, allowing distribution of an Apache-2.0-only Open Source edition (`rtk-oss`) [Cargo.toml:44-50](), [docs/guide/resources/editions.md:10-18]().

| Feature Flag | Default State | Associated Crate / Behavior |
|-------------|--------------|------------------------------|
| `engine` | Enabled (via `default`) | Links `rtk-engine` (`dep:rtk-engine`), enabling `rtk pipeline`, `rtk methods`, `rtk tasks`, and PostToolUse compression [Cargo.toml:44-48](), [docs/guide/resources/editions.md:28-40]() |
| `example-plugins` | Disabled | Enables `rtk-plugin` integration alongside the engine [Cargo.toml:49]() |
| `--no-default-features` | N/A | Builds an engine-free binary containing only Apache-2.0 components (the hook core and command filters) [Cargo.toml:45-46](), [docs/guide/resources/editions.md:64-69]() |

**Sources:** [Cargo.toml:44-50](), [docs/guide/resources/editions.md:10-40](), [docs/guide/resources/editions.md:64-69]()

## Core Dependencies

RTK relies on a curated set of third-party crates to handle CLI parsing, database persistence, serialization, and stream processing.

| Dependency | Version | Primary Purpose | Code Entity / Module Mapping |
|-----------|---------|----------------|----------------------------|
| `clap` | 4.x | CLI argument parsing with derive macros | `src/main.rs`, `Commands` enum [Cargo.toml:55]() |
| `rusqlite` | 0.34 | Bundled SQLite database for token tracking | `src/core/tracking.rs` [Cargo.toml:75]() |
| `serde` / `serde_json` | 1.x | Serialization and JSON parsing with order preservation | `src/parser/` [Cargo.toml:68-69]() |
| `regex` | 1.x | Pattern matching for filters and output parsing | `src/core/filter.rs`, `src/cmds/dotnet/binlog.rs` [Cargo.toml:67]() |
| `ignore` | 0.4 | Gitignore-style path filtering | `src/core/filter.rs`, `src/cmds/system/` [Cargo.toml:65]() |
| `quick-xml` | 0.37 | XML parsing for test result files | `src/cmds/dotnet/dotnet_trx.rs` [Cargo.toml:84]() |
| `ureq` | 2.x | Minimal HTTP client for telemetry and checks | `src/core/telemetry.rs` [Cargo.toml:81]() |
| `encoding_rs` / `codepage` / `oem_cp` | Latest | Windows code page and ANSI/DOS decoding | Child process output capture in `src/core/tee.rs` [Cargo.toml:60-64]() |

**Sources:** [Cargo.toml:51-91](), [src/cmds/dotnet/dotnet_trx.rs:1-10](), [src/cmds/dotnet/binlog.rs:1-10]()

### Dependency Mapping Diagram

The following diagram bridges high-level system operations to their underlying Rust crates and module implementations.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["System Operation Space"]
        CliParsing["CLI Argument Routing"]
        TokenTracking["Token SQLite Persistence"]
        XmlParsing["TRX / MSBuild Parsing"]
        AnsiDecoding["Console Code Page Decoding"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MainRs["src/main.rs<br/>Commands enum"]
        ClapCrate["clap 4.x<br/>derive macros"]
        TrackingRs["src/core/tracking.rs<br/>TimedExecution"]
        SqliteCrate["rusqlite 0.34<br/>bundled feature"]
        TrxRs["src/cmds/dotnet/dotnet_trx.rs"]
        XmlCrate["quick-xml 0.37"]
        TeeRs["src/core/tee.rs"]
        EncodingCrates["encoding_rs 0.8 / codepage 0.1"]
    end

    CliParsing --> MainRs
    MainRs --> ClapCrate
    TokenTracking --> TrackingRs
    TrackingRs --> SqliteCrate
    XmlParsing --> TrxRs
    TrxRs --> XmlCrate
    AnsiDecoding --> TeeRs
    TeeRs --> EncodingCrates
```

**Sources:** [Cargo.toml:55-84](), [src/main.rs](), [src/core/tracking.rs](), [src/cmds/dotnet/dotnet_trx.rs:1-10](), [src/core/tee.rs]()

## Release Profile Optimizations

The release profile in `Cargo.toml` is tuned for execution speed and minimal binary footprint, which is critical to maintain the `<10ms` startup overhead budget required for command proxying [Cargo.toml:110-120]().

- `opt-level = 3`: Enables aggressive compiler optimizations [Cargo.toml:111]()
- `lto = true`: Enables link-time optimization across all workspace codegen units [Cargo.toml:112]()
- `codegen-units = 1`: Maximizes optimization potential at the cost of compilation time [Cargo.toml:113]()
- `strip = true`: Removes debug symbols and symbol tables from the final binary [Cargo.toml:119]()

Notably, `panic = "abort"` is **deliberately omitted** [Cargo.toml:115-118](). The posthook runner (`src/hooks/posthook.rs`) wraps filter execution chains in `catch_unwind` to ensure a failing filter fails open rather than crashing the user's host tool, requiring runtime stack-unwinding tables to be retained in the binary [Cargo.toml:115-118]().

**Sources:** [Cargo.toml:110-120]()

## Build Script Automation (`build.rs`)

The `build.rs` script performs two critical build-time validation and code-generation tasks:

1. **Windows Main-Thread Stack Reservation**: Inspects target environment variables (`CARGO_CFG_TARGET_OS` and `CARGO_CFG_TARGET_ENV`) to pass linker flags reserving an 8 MiB stack (`/STACK:8388608` for MSVC or `-Wl,--stack,8388608` for GNU/MinGW targets), preventing stack overflows during CLI startup (`clap` parsing and large command graph initialization) [build.rs:5-30](), [tests/windows_stack_reserve_test.rs:1-45]().
2. **Built-in Filter Combination and Validation**: Reads all TOML files in `src/filters/`, sorts them alphabetically, combines them into a single schema-validated TOML string, detects duplicate filter names across files, and writes the output to `OUT_DIR/builtin_filters.toml` [build.rs:37-88]().
3. **Module Declaration Linting**: Verifies that every `.rs` file under `src/cmds/<ecosystem>/` is explicitly declared via `mod <name>;` in that folder's `mod.rs`, preventing orphan modules from being silently ignored by the compiler [build.rs:90-137]().

**Sources:** [build.rs:1-137](), [tests/windows_stack_reserve_test.rs:1-45]()

### Build Pipeline Diagram

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Build Pipeline Space"]
        StackConfig["Windows Stack Size Tuning"]
        FilterCompilation["Built-in Filter Aggregation"]
        ModuleLint["Command Module Declaration Check"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BuildRs["build.rs<br/>set_windows_stack_size()"]
        LinkArg["cargo:rustc-link-arg"]
        FilterDir["src/filters/*.toml"]
        OutDir["OUT_DIR/builtin_filters.toml<br/>toml::Value validation"]
        CmdsDir["src/cmds/<ecosystem>/"]
        ModRs["mod.rs declaration check"]
    end

    StackConfig --> BuildRs
    BuildRs --> LinkArg
    FilterCompilation --> FilterDir
    FilterDir --> OutDir
    ModuleLint --> CmdsDir
    CmdsDir --> ModRs
```

**Sources:** [build.rs:1-137]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/bash/pre-commit-format.sh](.claude/hooks/bash/pre-commit-format.sh)
- [.gitattributes](.gitattributes)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/docs-pipeline-contract.md](.github/docs-pipeline-contract.md)
- [.github/workflows/CICD.md](.github/workflows/CICD.md)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/next-release.yml](.github/workflows/next-release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/transparency.yml](.github/workflows/transparency.yml)
- [.gitignore](.gitignore)
- [.semgrep.yml](.semgrep.yml)
- [Formula/rtk.rb](Formula/rtk.rb)
- [LICENSE](LICENSE)
- [install.sh](install.sh)
- [scripts/check-installation.sh](scripts/check-installation.sh)
- [scripts/install-local.sh](scripts/install-local.sh)
- [scripts/rtk-economics.sh](scripts/rtk-economics.sh)
- [scripts/update-readme-metrics.sh](scripts/update-readme-metrics.sh)
- [scripts/validate-docs.sh](scripts/validate-docs.sh)

</details>



This document details RTK's automated Continuous Integration, Continuous Delivery, and release automation pipelines. The infrastructure is orchestrated through GitHub Actions workflows located in `.github/workflows/` (`ci.yml`, `cd.yml`, `release.yml`, `next-release.yml`, `transparency.yml`), supported by packaging scripts (`install.sh`, `scripts/install-local.sh`) and documentation validation tools (`scripts/validate-docs.sh`).

---

## Overview and Branch Strategy

RTK operates a dual-branch release model where code merged into `develop` triggers pre-release packaging, while merges to `master` trigger stable releases managed via `release-please`.

| Branch / Event | Workflow File | Target Action | Versioning Strategy |
| :--- | :--- | :--- | :--- |
| Pull Request | `.github/workflows/ci.yml` | Quality gates, clippy, tests, security | N/A |
| Push to `develop` | `.github/workflows/cd.yml` | Pre-release build and upload | `dev-VERSION-rc.RUN_NUMBER` [[.github/workflows/cd.yml:34-74]]() |
| Push to `master` | `.github/workflows/cd.yml` | Stable release via `release-please` | `vMAJOR.MINOR.PATCH` [[.github/workflows/cd.yml:103-122]]() |
| Pull Request Closed | `.github/workflows/next-release.yml` | Update Next Release PR body | Conventional commit categorization [[.github/workflows/next-release.yml:41-73]]() |

### Workflow Code Entity Mapping

```mermaid
graph TD
    subgraph "CI/CD Orchestration [.github/workflows/]"
        CI[".github/workflows/ci.yml"] --> PR[Pull Requests]
        CD[".github/workflows/cd.yml"] --> DEV["develop Branch (Pre-release)"]
        CD --> MAST["master Branch (Stable)"]
        MAST --> RP["googleapis/release-please-action"]
        RP --> REL[".github/workflows/release.yml"]
        DEV --> REL
    end

    subgraph "Packaging & Validation"
        REL --> PKG[Multi-Platform Tarball & Zip]
        SCR[scripts/validate-docs.sh] --> DOCS[Documentation Consistency]
        INS[install.sh] --> CLI[Client Binary Installation]
    end
```
**Sources:** [.github/workflows/cd.yml:1-156](), [.github/workflows/ci.yml:1-5](), [.github/workflows/release.yml:1-60](), [.github/workflows/next-release.yml:1-32]()

---

## Continuous Integration Quality Gates (`ci.yml`)

The CI pipeline enforces rigorous validation checks on every pull request targeting `develop` or `master` [.github/workflows/ci.yml:4-5](). It is structured into fast gates, parallel build/test matrix legs, and security scans.

### Gate Execution Sequence

```mermaid
graph TD
    subgraph "CI Gate Pipeline [.github/workflows/ci.yml]"
        A[Pull Request] --> B["check-test-presence (scripts/check-test-presence.sh)"]
        B --> C["fmt (cargo fmt)"]
        C --> D["clippy (cargo clippy --workspace --all-targets)"]
        D --> E["rustdoc (cargo doc)"]
        D --> F["proxy (Cargo.toml manifest test)"]
        D --> G["oss (edition purity check)"]
        D --> H["test (Matrix: Linux, Windows, macOS)"]
        D --> I["security (cargo audit & static analysis)"]
    end
```

Key validation steps include:
- **Test Presence Check**: Executes `scripts/check-test-presence.sh` to ensure filter modifications include corresponding test suites [.github/workflows/ci.yml:17-28]().
- **Clippy & Workspace Lints**: Runs across the entire workspace (`rtk` + `engine`), while the separate `proxy/` workspace receives dedicated linting [.github/workflows/ci.yml:39-84]().
- **OSS Edition Purity Check**: Compiles the Apache-2.0 edition (`--no-default-features`) and runs `cargo tree` to assert that the proprietary `rtk-engine` (BUSL-1.1) does not contaminate the OSS dependency graph [.github/workflows/ci.yml:89-112]().
- **Test Matrix**: Executes `cargo test --all` across Linux, Windows, and macOS runners, including dynamic installation of `fish` for shell-wrapping test coverage [.github/workflows/ci.yml:114-154]().
- **Security Scan**: Runs `cargo audit` to detect dependency CVEs and checks for critical file modifications or dangerous patterns [.github/workflows/ci.yml:155-189]().

**Sources:** [.github/workflows/ci.yml:1-189](), [.github/workflows/CICD.md:1-40]()

---

## Release Automation and Versioning (`cd.yml` & `release.yml`)

When code is merged to `develop`, `.github/workflows/cd.yml` calculates a pre-release version by analyzing Conventional Commits since the last stable release tag [.github/workflows/cd.yml:34-74](). When merged to `master`, `release-please` analyzes commits to bump the version in `Cargo.toml` and generate `CHANGELOG.md` [.github/workflows/cd.yml:103-122]().

### Release Asset Build Matrix (`release.yml`)

The reusable `.github/workflows/release.yml` workflow compiles RTK across five primary binary targets:

| Target Triple | OS Runner | Archive Format | Special Requirements |
| :--- | :--- | :--- | :--- |
| `x86_64-apple-darwin` | `macos-latest` | `.tar.gz` | None |
| `aarch64-apple-darwin` | `macos-latest` | `.tar.gz` | None |
| `x86_64-unknown-linux-musl` | `ubuntu-latest` | `.tar.gz` | `musl-tools` [.github/workflows/release.yml:76-81]() |
| `aarch64-unknown-linux-gnu` | `ubuntu-latest` | `.tar.gz` | `gcc-aarch64-linux-gnu` [.github/workflows/release.yml:69-75]() |
| `x86_64-pc-windows-msvc` | `windows-latest` | `.zip` | None |

### Edition Packaging and Licensing
The build workflow produces three distinct distribution artifacts per target:
1. **RTK (Default Edition)**: Links the BUSL-1.1 `rtk-engine`. Packaged alongside `LICENSE` (Apache-2.0) and `LICENSE-ENGINE` (BUSL-1.1) [.github/workflows/release.yml:91-98]().
2. **RTK-OSS (Apache-2.0 Edition)**: Built with `cargo build --release --no-default-features` without the engine, packaged with `LICENSE` only [.github/workflows/release.yml:118-144]().
3. **RTK-Proxy Daemon**: Compiled independently from `proxy/Cargo.toml` and packaged with its own licensing texts [.github/workflows/release.yml:156-184]().

**Sources:** [.github/workflows/cd.yml:1-156](), [.github/workflows/release.yml:1-186](), [.github/workflows/CICD.md:41-140]()

---

## Next Release PR and Transparency Automation

- **`next-release.yml`**: Triggers upon pull request closure on `master`. It parses PR titles and body text for fixes/features, extracting linked issue references (e.g., `Closes #123`) and updating the open "Next Release" pull request body [.github/workflows/next-release.yml:1-132]().
- **`transparency.yml`**: Triggers on pull requests targeting `master` with the `next-release` label, securely dispatching audit telemetry to a downstream GitLab transparency pipeline [.github/workflows/transparency.yml:1-51]().

**Sources:** [.github/workflows/next-release.yml:1-132](), [.github/workflows/transparency.yml:1-51]()

---

## Packaging, Distribution, and Installation Scripts

### Installer Script (`install.sh`)
The production installation script (`install.sh`) supports remote deployment via curl:
```bash
curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | sh
```
- **Version Resolution**: Queries GitHub redirects on `/releases/latest` to bypass anonymous API rate limits, with fallback to the GitHub REST API [install.sh:60-78]().
- **Integrity Validation**: Downloads `checksums.txt` and verifies SHA-256 digests against the downloaded archive before extraction [install.sh:113-138]().
- **Path Traversal Protection**: Scans tarball headers via `tar -tzf` to reject absolute paths or directory traversal payloads (`..`), mitigating CWE-22 [install.sh:140-145]().

### Homebrew and Local Installation
- **Homebrew Formula**: Defined in `Formula/rtk.rb`, mapping target architectures to GitHub release tarballs with explicit SHA256 placeholders [Formula/rtk.rb:1-43]().
- **Local Release Build**: Developers can install directly from local source builds using `scripts/install-local.sh`, which compiles release binaries without network downloads [scripts/install-local.sh:1-37]().

**Sources:** [install.sh:1-194](), [Formula/rtk.rb:1-43](), [scripts/install-local.sh:1-37]()

---

## Documentation Validation Scripts

The repository includes validation scripts to ensure codebases and documentation remain synchronized. `scripts/validate-docs.sh` verifies source file counts, checks that core Python and Go command integrations (`ruff`, `pytest`, `pip`, `go`, `golangci`) are documented in `README.md`, and confirms hook script coverage [scripts/validate-docs.sh:1-41]().

**Sources:** [scripts/validate-docs.sh:1-41]()

---

# Page: Repo Automation and Agent Tooling

# Repo Automation and Agent Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/code-reviewer.md](.claude/agents/code-reviewer.md)
- [.claude/agents/debugger.md](.claude/agents/debugger.md)
- [.claude/agents/rust-rtk.md](.claude/agents/rust-rtk.md)
- [.claude/agents/technical-writer.md](.claude/agents/technical-writer.md)
- [.claude/commands/tech/audit-codebase.md](.claude/commands/tech/audit-codebase.md)
- [.claude/commands/tech/codereview.md](.claude/commands/tech/codereview.md)
- [.claude/commands/tech/remove-worktree.md](.claude/commands/tech/remove-worktree.md)
- [.claude/commands/tech/worktree-status.md](.claude/commands/tech/worktree-status.md)
- [.claude/commands/tech/worktree.md](.claude/commands/tech/worktree.md)
- [.claude/commands/worktree-status.md](.claude/commands/worktree-status.md)
- [.claude/commands/worktree.md](.claude/commands/worktree.md)
- [.claude/rules/rust-patterns.md](.claude/rules/rust-patterns.md)
- [.claude/rules/search-strategy.md](.claude/rules/search-strategy.md)
- [.claude/skills/code-simplifier/SKILL.md](.claude/skills/code-simplifier/SKILL.md)
- [.claude/skills/design-patterns/SKILL.md](.claude/skills/design-patterns/SKILL.md)
- [.claude/skills/issue-triage/SKILL.md](.claude/skills/issue-triage/SKILL.md)
- [.claude/skills/issue-triage/templates/issue-comment.md](.claude/skills/issue-triage/templates/issue-comment.md)
- [.claude/skills/performance/SKILL.md](.claude/skills/performance/SKILL.md)
- [.claude/skills/pr-triage/SKILL.md](.claude/skills/pr-triage/SKILL.md)
- [.claude/skills/pr-triage/templates/review-comment.md](.claude/skills/pr-triage/templates/review-comment.md)
- [.claude/skills/rtk-tdd/SKILL.md](.claude/skills/rtk-tdd/SKILL.md)
- [.claude/skills/rtk-tdd/references/testing-patterns.md](.claude/skills/rtk-tdd/references/testing-patterns.md)
- [.claude/skills/rtk-triage/SKILL.md](.claude/skills/rtk-triage/SKILL.md)
- [.claude/skills/tdd-rust/SKILL.md](.claude/skills/tdd-rust/SKILL.md)
- [docs/maintainers/MAINTAINERS_APPLY.md](docs/maintainers/MAINTAINERS_APPLY.md)

</details>



This page details the contents and purpose of the `.claude/` directory within the RTK repository [url: https://github.com/rtk-ai/rtk](). This directory houses custom agents, skills, rules, slash commands, and various maintenance scripts designed to automate repository tasks, enforce architectural constraints across `src/` modules, and enhance agent interactions.

## Custom Agents

The `.claude/agents/` directory contains definitions for specialized AI agents configured with specific roles, descriptions, models, and tool access to perform targeted tasks within the repository.

### `rust-rtk` Agent
The `rust-rtk` agent is an expert Rust developer specifically tailored for the RTK codebase [.claude/agents/rust-rtk.md:2-3](). Its core responsibilities include CLI proxy architecture, filter development, performance optimization, error handling, and cross-platform compatibility [.claude/agents/rust-rtk.md:10-19]().

Key patterns enforced by this agent include:
*   **CLI Proxy Fallback**: Always fall back to the raw command if a filter fails or is unavailable to ensure user workflows are never blocked [.claude/agents/rust-rtk.md:21-48]().
*   **Lazy Regex Compilation**: Use `std::sync::LazyLock` for regex compilation to ensure patterns are compiled once and reused, crucial for maintaining the <10ms startup time target [.claude/agents/rust-rtk.md:49-89]().
*   **Token Count Validation**: All filters must verify token savings claims (≥20% floor) in tests using real command output fixtures [.claude/agents/rust-rtk.md:90-129]().
*   **Cross-Platform Shell Escaping**: Handle differences in shell escaping between macOS (zsh), Linux (bash), and Windows (PowerShell) [.claude/agents/rust-rtk.md:130-173]().
*   **Error Handling**: Utilize `anyhow::Result` with `.context("description")` for robust error handling, avoiding `.unwrap()` in production code [.claude/agents/rust-rtk.md:174-204]().

Sources:
* [.claude/agents/rust-rtk.md:1-209]()

### `code-reviewer` Agent
The `code-reviewer` agent is an elite Rust code review expert focused on CLI tool quality, security, performance, and token efficiency [.claude/agents/code-reviewer.md:8](). Its mission is to prevent bugs, performance regressions, and token savings failures before code reaches production [.claude/agents/code-reviewer.md:10-12]().

This agent operates with strict non-negotiable constraints mapped across the codebase:
*   Startup time <10ms (single-threaded, zero async overhead) [.claude/agents/code-reviewer.md:28-29]().
*   Token savings ≥20% per filter [.claude/agents/code-reviewer.md:30]().
*   Fallback to raw command if a filter fails [.claude/agents/code-reviewer.md:31]().
*   Exit codes propagated from underlying commands via `std::process::exit()` [.claude/agents/code-reviewer.md:32]().

Sources:
* [.claude/agents/code-reviewer.md:1-135]()

### `technical-writer` Agent
The `technical-writer` agent is responsible for creating clear, comprehensive CLI documentation for RTK, focusing on usability, performance claims, and practical examples [.claude/agents/technical-writer.md:3](). It documents CLI commands, provides evidence for performance claims, writes installation procedures, explains hook integration, and guides filter development [.claude/agents/technical-writer.md:28-220]().

Sources:
* [.claude/agents/technical-writer.md:1-255]()

### `debugger` Agent
The `debugger` agent is specialized in debugging CLI output parsing issues, performance regressions via profiling tools like `hyperfine` and `flamegraph`, test failures, and cross-platform shell escaping discrepancies [.claude/agents/debugger.md:12-16]().

Sources:
* [.claude/agents/debugger.md:1-192]()

## Skills

The `.claude/skills/` directory contains definitions for complex, multi-step operations that agents can perform, interacting with GitHub APIs via `gh`, analyzing repository state, and generating structured reports.

### `pr-triage` Skill
The `pr-triage` skill audits open Pull Requests, performs deep reviews on selected ones, and drafts/posts review comments [.claude/skills/pr-triage/SKILL.md:3-5](). It supports arguments to review all PRs, specific PR numbers, or configure output languages [.claude/skills/pr-triage/SKILL.md:5](). The review comments adhere strictly to `.claude/skills/pr-triage/templates/review-comment.md` [.claude/skills/pr-triage/templates/review-comment.md:1-46]().

Sources:
* [.claude/skills/pr-triage/SKILL.md:1-211]()
* [.claude/skills/pr-triage/templates/review-comment.md:1-46]()

### `issue-triage` Skill
The `issue-triage` skill audits open issues, categorizes them, detects duplicates using Jaccard similarity on titles and bodies, cross-references PR bodies (`fixes #N`), performs risk classification, and identifies stale issues [.claude/skills/issue-triage/SKILL.md:3-121]().

Sources:
* [.claude/skills/issue-triage/SKILL.md:1-200]()

### `rtk-tdd` Skill
The `rtk-tdd` skill enforces a Red-Green-Refactor loop specifically tailored for RTK filter development in Rust [.claude/skills/tdd-rust/SKILL.md:3-32](). It mandates real command output fixtures stored in `tests/fixtures/<command>_raw.txt` [.claude/skills/tdd-rust/SKILL.md:34-49](), snapshot testing via `insta` [.claude/skills/tdd-rust/SKILL.md:57](), and strict verification of the ≥20% token savings floor using `count_tokens()` [.claude/skills/tdd-rust/SKILL.md:59-86]().

Sources:
* [.claude/skills/tdd-rust/SKILL.md:1-246]()

### Performance Optimization Skill
Located at `.claude/skills/performance/SKILL.md`, this skill handles systematic performance analysis ensuring startup time remains under 10ms, resident memory under 5MB, and binary size under 5MB stripped [.claude/skills/performance/SKILL.md:5-23]().

Sources:
* [.claude/skills/performance/SKILL.md:1-238]()

## Slash Commands

The `.claude/commands/` directory defines custom slash commands invoked by users or agents to encapsulate specific local workflows.

### `/tech:codereview` Command
The `/tech:codereview` command performs a local code review of the current branch against `master` before creating a Pull Request [.claude/commands/tech/codereview.md:9-18](). It parses command line options (`--verbose`, `--auto`, `--staged`) [.claude/commands/tech/codereview.md:37-45](), loads ecosystem guides conditionally based on file paths (`src/**/*.rs`, `src/core/filter.rs`, `Cargo.toml`) [.claude/commands/tech/codereview.md:57-70](), and categorizes violations into blocking (`🔴 MUST FIX`), important (`🟡 SHOULD FIX`), and suggestions (`🟢 CAN SKIP`) [.claude/commands/tech/codereview.md:101-139]().

Sources:
* [.claude/commands/tech/codereview.md:1-206]()

## Rules and Search Strategy

The `.claude/rules/` directory houses navigation strategies and code patterns. For example, `.claude/rules/search-strategy.md` outlines efficient codebase traversal guidelines prioritizing `Grep` over Bash `grep`, providing a comprehensive module map from `src/main.rs` through `src/cmds/` and `src/core/` [.claude/rules/search-strategy.md:1-110]().

Sources:
* [.claude/rules/search-strategy.md:1-176]()

## Repo Maintenance Scripts

The `scripts/` directory contains execution scripts for repository validation, building, and installation checks.

*   `scripts/validate-docs.sh`: Validates documentation consistency, checking Rust source file counts against documented modules and verifying rewrite hooks.
*   `scripts/install-local.sh`: Compiles and installs RTK locally from source without network access.
*   `scripts/check-installation.sh`: Diagnoses RTK availability, verifies feature support (`rtk gain`), and confirms Claude Code integration status.

## Diagrams: Automation and Code Entity Mapping

### Diagram: Agent Task Orchestration to Code Entities
This diagram maps natural language agent workflows to underlying Rust code structures and validation targets.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserInvocation"] --> SkillExecution["SkillExecution (/rtk-tdd, /pr-triage)"]
        SkillExecution --> AgentEval["AgentEvaluation (rust-rtk, code-reviewer)"]
    end

    subgraph "CodeEntitySpace"
        AgentEval --> MainRs["src/main.rs"]
        MainRs --> CommandsEnum["Commands Enum Routing"]
        CommandsEnum --> CmdModule["src/cmds/**/*_cmd.rs"]
        CmdModule --> CoreRunner["src/core/runner.rs"]
        CmdModule --> TokenValidation["count_tokens() Assertions"]
        CmdModule --> RegexComp["std::sync::LazyLock<Regex>"]
    end

    subgraph "ValidationTargets"
        TokenValidation --> SavingsFloor["≥20% Savings Floor Check"]
        RegexComp --> StartupTime["Startup Time <10ms Target"]
    end

    style User fill:none,stroke:#333,stroke-width:2px
    style SkillExecution fill:none,stroke:#333,stroke-width:2px
    style AgentEval fill:none,stroke:#333,stroke-width:2px
    style MainRs fill:none,stroke:#333,stroke-width:2px
    style CommandsEnum fill:none,stroke:#333,stroke-width:2px
    style CmdModule fill:none,stroke:#333,stroke-width:2px
    style CoreRunner fill:none,stroke:#333,stroke-width:2px
    style TokenValidation fill:none,stroke:#333,stroke-width:2px
    style RegexComp fill:none,stroke:#333,stroke-width:2px
    style SavingsFloor fill:none,stroke:#333,stroke-width:2px
    style StartupTime fill:none,stroke:#333,stroke-width:2px
```
**Title: Agent Task Orchestration to Code Entities**

Sources:
* [.claude/agents/rust-rtk.md:20-89]()
* [.claude/skills/tdd-rust/SKILL.md:1-103]()
* [.claude/rules/search-strategy.md:14-66]()

### Diagram: Repository Automation and Verification Architecture
This diagram illustrates the pipeline connecting local command execution, hook rewriting, and validation scripts.

```mermaid
graph TD
    subgraph "ExecutionEnvironment"
        ClaudeCode["ClaudeCode Session"] --> RewriteHook["rtk-rewrite.sh Hook"]
        RewriteHook --> RtkBinary["rtk CLI Binary"]
    end

    subgraph "RustCoreImplementation"
        RtkBinary --> CmdRouter["src/main.rs"]
        CmdRouter --> FilterEngine["src/core/filter.rs"]
        CmdRouter --> TrackingDb["src/core/tracking.rs"]
    end

    subgraph "AutomationScripts"
        ValidateScript["scripts/validate-docs.sh"] --> DocCheck["Validate README & Source Counts"]
        InstallScript["scripts/check-installation.sh"] --> DiagnosticReport["Verify binary & subcommands"]
    end

    style ClaudeCode fill:none,stroke:#333,stroke-width:2px
    style RewriteHook fill:none,stroke:#333,stroke-width:2px
    style RtkBinary fill:none,stroke:#333,stroke-width:2px
    style CmdRouter fill:none,stroke:#333,stroke-width:2px
    style FilterEngine fill:none,stroke:#333,stroke-width:2px
    style TrackingDb fill:none,stroke:#333,stroke-width:2px
    style ValidateScript fill:none,stroke:#333,stroke-width:2px
    style DocCheck fill:none,stroke:#333,stroke-width:2px
    style InstallScript fill:none,stroke:#333,stroke-width:2px
    style DiagnosticReport fill:none,stroke:#333,stroke-width:2px
```
**Title: Repository Automation and Verification Architecture**

Sources:
* [.claude/rules/search-strategy.md:18-45]()
* [docs/maintainers/MAINTAINERS_APPLY.md:1-72]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/getting-started/configuration.md](docs/guide/getting-started/configuration.md)
- [docs/usage/FEATURES.md](docs/usage/FEATURES.md)
- [src/core/config.rs](src/core/config.rs)
- [src/discover/fish_script.rs](src/discover/fish_script.rs)
- [tests/fish_wrap_test.rs](tests/fish_wrap_test.rs)

</details>



This section provides deep dives into specific complex implementations and advanced RTK features, acting as a parent overview for subsystems that require specialized handling. It is intended for contributors and technical users who need to understand the underlying mechanics of RTK's token optimization and pipeline engines.

For general architectural concepts, see [Core Concepts](#3). For adding new commands, see [Adding New Commands](#10.2).

## Scope and Purpose

The advanced topics sections document implementation details that are not required for basic RTK usage but are essential for contributors and advanced operators who need to:

-   Handle piped input and standard input stream filters (`rtk pipe`).
-   Understand complex test runner output parsers and failure-only filtering.
-   Configure package manager routing and lockfile detection.
-   Examine diff condensation internals, hunk pairing, and invisible differences.
-   Manage the security and trust model, including hook integrity and custom filters.

## System Architecture: Code Entity Space

This diagram maps natural language concepts to the actual code entities and files that implement advanced subsystems in RTK.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        PipeSub[""Pipes_and_Stdin_Filters""]
        TestSub[""Test_Runner_Integration""]
        PkgSub[""Package_Manager_Detection""]
        DiffSub[""Diff_Condensation""]
        SecSub[""Security_and_Trust_Model""]
    end

    subgraph "Code_Entity_Space"
        PipeMod[""src/core/pipeline_cmd.rs""]
        TestMod[""src/parser/mod.rs""]
        PkgMod[""src/cmds/js/pnpm.rs""]
        DiffMod[""src/core/diff.rs""]
        SecMod[""src/hooks/permissions.rs""]
    end

    PipeSub --> PipeMod
    TestSub --> TestMod
    PkgSub --> PkgMod
    DiffSub --> DiffMod
    SecSub --> SecMod
```

Sources: [src/core/config.rs:119-166](), [src/discover/fish_script.rs:1-49]()

## Execution Flow: Advanced Subsystems

The following diagram illustrates how advanced execution paths interact with core routing and safety mechanisms.

```mermaid
graph LR
    subgraph "Input_Routing"
        Cmd[""Command_String""]
        Check[""try_wrap_with_probes""]
    end

    subgraph "Subsystem_Execution"
        Pipe[""stdin_filters""]
        Test[""OutputParser""]
        Diff[""FileComparison""]
    end

    subgraph "Safety_Guards"
        Guard[""never_worse""]
        Trust[""PermissionVerdict""]
    end

    Cmd --> Check
    Check --> Pipe
    Check --> Test
    Check --> Diff
    Pipe --> Guard
    Test --> Guard
    Diff --> Guard
    Guard --> Trust
```

Sources: [src/core/config.rs:119-166](), [src/discover/fish_script.rs:43-121]()

## Detailed Sub-Topics

RTK's advanced features are split into the following child pages for deep dives:

### 11.1. Pipes and Stdin Filters

This section explains how RTK handles piped input and output, focusing on `rtk pipe` and stdin-mode filters like `read_stdin`, `diff stdin`, and `curl stdin`. It covers the pipeline safety classification and the `pipeline_stdin` tests that ensure correct behavior.
For details, see [Pipes and Stdin Filters](#11.1).

### 11.2. Test Runner Integration

This section details RTK's sophisticated failure-only filtering across various test runners. It explains the 3-tier fallback system in `OutputParser` and how RTK handles complex JSON schemas for Vitest and Playwright, achieving significant output reduction by focusing on failures. It also covers patterns for `pytest`, `cargo test`/`nextest`, `go test` NDJSON, `ctest`, `surefire`, and `.trx` formats.
For details, see [Test Runner Integration](#11.2).

### 11.3. Package Manager Detection and Commands

This section describes how RTK detects package managers (`pnpm`, `yarn`, `npm`) based on lockfiles and routes commands accordingly. It covers the implementation of `package_manager_exec`, `npx`/`bunx` routing, and `pip`/`uv` integrations. It also explains how install-output filters are applied to condense verbose installation logs.
For details, see [Package Manager Detection and Commands](#11.3).

### 11.4. Diff Condensation Internals

This section delves into the internal mechanisms of RTK's diff condensation. It explains concepts like `FileComparison`, `DiffResult`, and `Hunk` pairing. It also covers the handling of invisible differences (CRLF, trailing newline), binary files, and the byte-accuracy tests that ensure fidelity.
For details, see [Diff Condensation Internals](#11.4).

### 11.5. Security and Trust Model

This section outlines RTK's security posture, including the `SECURITY.md` policy and `semgrep` scanning. It details the custom filter trust model (`rtk trust`/`untrust`), how hook integrity hashes are managed, and the safe handling of untrusted command strings to prevent injection vulnerabilities.
For details, see [Security and Trust Model](#11.5).

Sources: [src/core/config.rs:119-166](), [src/discover/fish_script.rs:43-121](), [tests/fish_wrap_test.rs:1-52]()

---

# Page: Pipes and Stdin Filters

# Pipes and Stdin Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/cloud/container.rs](src/cmds/cloud/container.rs)
- [src/cmds/cloud/curl_cmd.rs](src/cmds/cloud/curl_cmd.rs)
- [src/cmds/cloud/psql_cmd.rs](src/cmds/cloud/psql_cmd.rs)
- [src/cmds/js/pnpm_cmd.rs](src/cmds/js/pnpm_cmd.rs)
- [src/cmds/python/pytest_cmd.rs](src/cmds/python/pytest_cmd.rs)
- [src/cmds/system/pipe_cmd.rs](src/cmds/system/pipe_cmd.rs)
- [src/cmds/system/read.rs](src/cmds/system/read.rs)
- [src/core/filter.rs](src/core/filter.rs)
- [src/core/task_cmd.rs](src/core/task_cmd.rs)
- [src/core/test_isolation/mod.rs](src/core/test_isolation/mod.rs)
- [tests/curl_stdin_test.rs](tests/curl_stdin_test.rs)
- [tests/pipeline_stdin_test.rs](tests/pipeline_stdin_test.rs)
- [tests/read_window_bytes_test.rs](tests/read_window_bytes_test.rs)

</details>



This page details RTK's functionality for processing input from standard input (stdin), focusing on the `rtk pipe` command, stdin-mode filters, pipeline safety classification, and integration test coverage.

## `rtk pipe` Command

The `rtk pipe` command allows users to apply RTK's filtering capabilities to arbitrary input provided via stdin. This is useful for integrating RTK into shell pipelines where command output needs optimization before downstream consumption.

The command accepts an optional filter name, which resolves to a Rust filtering function. If omitted, `rtk pipe` uses an auto-detection heuristic based on the input prefix.

### Filter Resolution and Auto-Detection
The `resolve_filter` function maps string identifiers to concrete filter functions, while `auto_detect_filter` inspects the first 1KB of input to determine the appropriate format [src/cmds/system/pipe_cmd.rs:12-41](), [src/cmds/system/pipe_cmd.rs:173-190]().

```mermaid
graph TD
    A["ExternalCommand"] -->|Stdout| B["rtk pipe"]
    B -->|StdinString| C["resolve_filter() / auto_detect_filter()"]
    C -->|FilterFn| D["filter_cargo_test / pytest / grep_wrapper"]
    D -->|FilteredString| E["Stdout / Terminal"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
**Diagram 1: `rtk pipe` Data Flow**
Sources: [src/cmds/system/pipe_cmd.rs:12-41](), [src/cmds/system/pipe_cmd.rs:173-190]()

Sources: [src/cmds/system/pipe_cmd.rs:12-41](), [src/cmds/system/pipe_cmd.rs:173-190]()

## Stdin-Mode Filters

Beyond explicit piping, several RTK commands operate directly on stdin when invoked without file arguments or when processing redirected streams.

### `read` from Stdin
The `rtk read` command supports streaming and windowing operations directly from stdin via `run_stdin` [src/cmds/system/read.rs:141-199](). It respects truncation flags (`--head-lines`, `--tail-lines`) while preserving binary boundaries and non-UTF-8 sequences where applicable.

### `curl` Stdin Body Forwarding
The `rtk curl` wrapper forwards parent stdin using `Stdio::inherit()` so that data sources like `-d @-` or `--data-binary @-` correctly feed the underlying `curl` process [src/cmds/cloud/curl_cmd.rs:38-42](). Binary outputs bypass lossy UTF-8 conversion to prevent stream corruption [src/cmds/cloud/curl_cmd.rs:66-80]().

```mermaid
graph TD
    subgraph "curl_cmd::run"
        A["UserStdin"] -->|Stdin| B["rtk curl"]
        B -->|Stdio::inherit| C["curl_process"]
        C -->|HttpResponse| B
    end
    B -->|emit_guarded| D["Terminal"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
**Diagram 2: `rtk curl` Stdin Interception**
Sources: [src/cmds/cloud/curl_cmd.rs:25-42]()

Sources: [src/cmds/system/read.rs:141-199](), [src/cmds/cloud/curl_cmd.rs:25-42]()

## Pipeline Safety Classification

RTK guarantees pipeline safety by preserving exit codes and preventing filtered output from expanding beyond raw payload size. The core safeguard is the `never_worse` guard [src/core/guard.rs]().

Stream processing relies on the `StreamFilter` and `BlockHandler` traits defined in `src/core/stream.rs`, allowing line-by-line and block-level transformations with safe fallback behaviors [src/core/stream.rs:42-127]().

Sources: [src/core/stream.rs:42-127]()

## `pipeline_stdin` Tests

Integration testing for piped execution is anchored in `tests/pipeline_stdin_test.rs`, ensuring robust interaction under edge cases like closed readers and broken pipes [tests/pipeline_stdin_test.rs:1-61]().

### Key Test Cases
*   `early_exit_preserves_output_and_status_when_stdin_is_closed`: Verifies that child process termination during large writes correctly surfaces `BrokenPipe` without losing exit status [tests/pipeline_stdin_test.rs:28-40]().
*   `wc_reads_piped_stdin`: Confirms correct line-counting behavior over piped inputs [tests/pipeline_stdin_test.rs:43-48]().
*   `wc_preserves_native_failure_exit_code`: Asserts that underlying exit semantics remain untouched on error [tests/pipeline_stdin_test.rs:50-61]().

Sources: [tests/pipeline_stdin_test.rs:1-61]()

---

# Page: Test Runner Integration

# Test Runner Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/scala/sbt_cmd.rs](src/cmds/scala/sbt_cmd.rs)
- [src/cmds/system/README.md](src/cmds/system/README.md)
- [src/cmds/system/ctest_cmd.rs](src/cmds/system/ctest_cmd.rs)
- [tests/fixtures/cargo_nextest_slow_flaky_failed_raw.txt](tests/fixtures/cargo_nextest_slow_flaky_failed_raw.txt)
- [tests/fixtures/ctest_discovery_fail_output_on_failure_raw.txt](tests/fixtures/ctest_discovery_fail_output_on_failure_raw.txt)
- [tests/fixtures/ctest_green_skipped_raw.txt](tests/fixtures/ctest_green_skipped_raw.txt)
- [tests/fixtures/ctest_long_regex_list_raw.txt](tests/fixtures/ctest_long_regex_list_raw.txt)
- [tests/fixtures/ctest_mixed_raw.txt](tests/fixtures/ctest_mixed_raw.txt)
- [tests/fixtures/ctest_nested_result_raw.txt](tests/fixtures/ctest_nested_result_raw.txt)
- [tests/fixtures/ctest_noisy_fail_output_on_failure_raw.txt](tests/fixtures/ctest_noisy_fail_output_on_failure_raw.txt)
- [tests/fixtures/ctest_parallel_output_on_failure_raw.txt](tests/fixtures/ctest_parallel_output_on_failure_raw.txt)
- [tests/fixtures/ctest_regex_fail_output_on_failure_raw.txt](tests/fixtures/ctest_regex_fail_output_on_failure_raw.txt)
- [tests/fixtures/ctest_repeat_until_pass_raw.txt](tests/fixtures/ctest_repeat_until_pass_raw.txt)
- [tests/fixtures/ctest_spoofed_framing_raw.txt](tests/fixtures/ctest_spoofed_framing_raw.txt)
- [tests/fixtures/ctest_stop_on_failure_raw.txt](tests/fixtures/ctest_stop_on_failure_raw.txt)
- [tests/fixtures/sbt/sbt_it_test_pass.txt](tests/fixtures/sbt/sbt_it_test_pass.txt)
- [tests/fixtures/sbt/sbt_test_mockito_fail.txt](tests/fixtures/sbt/sbt_test_mockito_fail.txt)
- [tests/fixtures/sbt/sbt_test_munit_fail.txt](tests/fixtures/sbt/sbt_test_munit_fail.txt)
- [tests/fixtures/sbt/sbt_test_munit_pass.txt](tests/fixtures/sbt/sbt_test_munit_pass.txt)
- [tests/fixtures/sbt/sbt_test_scalamock_fail.txt](tests/fixtures/sbt/sbt_test_scalamock_fail.txt)

</details>



This page documents RTK's integration with test runners (Vitest, Playwright, Pytest, Cargo test/nextest, Go test, CTest, Surefire, SBT, and .trx) through the `OutputParser` trait and ecosystem-specific runner modules. For general information about the parsing framework, see [Infrastructure and Shared Systems (5.1)]().

## Purpose and Scope

Test runners are among RTK's highest-value targets, achieving 94–99.5% token reduction by filtering passing tests and focusing exclusively on failures. This page explains the technical implementation of the `OutputParser` 3-tier fallback system, JSON/NDJSON schema handling for modern JS/TS and Go runners, and pattern-based/state-machine extraction for language-specific runners like `pytest`, `cargo test/nextest`, `ctest`, `sbt`, and `.trx`/Surefire XML reports.

## Architecture Overview

Test runner integration follows a unified lifecycle: command injection (forcing JSON or parseable output), execution, 3-tier parsing, and token-efficient formatting.

### Data Flow Diagram
The following diagram illustrates how raw tool output is transformed into a canonical `TestResult` through the `OutputParser` trait and helper modules.

```mermaid
graph TB
    subgraph "Command Layer"
        CLI["rtk vitest|playwright|pytest|cargo test|go test|ctest|sbt test|dotnet test"]
        Run["run_test() function"]
        CLI --> Run
    end
    
    subgraph "Execution Layer"
        Exec["Execute test command"]
        Inject["Inject --reporter=json / -json / --format=json / sbt Test/test"]
        Run --> Inject
        Inject --> Exec
    end
    
    subgraph "Parsing Layer [src/parser/mod.rs]"
        Raw["Raw stdout/stderr"]
        Parser["OutputParser::parse()"]
        Exec --> Raw
        Raw --> Parser
        
        T1["Tier 1: Full JSON/NDJSON/XML [serde_json/quick_xml]"]
        T2["Tier 2: Degraded [regex/state machine]"]
        T3["Tier 3: Passthrough [truncate]"]

        Parser -- "Try JSON/NDJSON/XML" --> T1
        Parser -- "Structured parse failed, try regex" --> T2
        Parser -- "Regex failed, passthrough" --> T3
        
        T1 --> |"ParseResult::Full"| Result["ParseResult<TestResult>"]
        T2 --> |"ParseResult::Degraded"| Result
        T3 --> |"ParseResult::Passthrough"| Result
    end
    
    subgraph "Formatting Layer [src/parser/formatter.rs]"
        Format["TokenFormatter::format()"]
        Result --> Format
        
        Format --> Compact["Compact: Failures only (99% reduction)"]
        Format --> Verbose["Verbose: Full stats"]
    end
    
    subgraph "Output Layer"
        Track["tracking::track()"]
        Exit["std::process::exit(code)"]
        
        Compact --> Track
        Track --> Exit
    end
```

Sources: [src/parser/mod.rs:18-27](), [src/parser/types.rs:7-14](), [src/cmds/js/vitest_cmd.rs:52-95](), [src/parser/formatter.rs:49-120](), [src/cmds/scala/sbt_cmd.rs:79-112]()

## The 3-Tier Fallback System

RTK uses a defensive parsing strategy defined in the `OutputParser` trait [src/parser/mod.rs:80-101]() to ensure that tool version changes or environment noise (like `pnpm` banners or sbt download messages) do not break the LLM's context.

### Tier 1: Full Structured Parsing
RTK attempts to parse the tool's native structured output (JSON, NDJSON, XML) into the canonical `TestResult` struct [src/parser/types.rs:7-14]().

**JSON/NDJSON Extraction Logic:**
Because tools often prepend non-JSON noise, RTK uses `extract_json_object` [src/parser/mod.rs:145-199]() to isolate the JSON payload.
1. It looks for tool-specific markers like `"numTotalTests"` (for Vitest) [src/parser/mod.rs:147]().
2. It performs brace-balancing forward from the first `{` while respecting string escapes [src/parser/mod.rs:171-196]().
For NDJSON (like `go test`), each line is parsed as a separate JSON object [src/cmds/go/go_cmd.rs:36-48]().
For XML (like Surefire or TRX), `quick_xml` is used to parse the document structure.

### Tier 2: Degraded Regex/State Machine Extraction
If structured parsing fails (e.g., `serde_json::from_str` returns an error), RTK falls back to regex-based or state-machine-based extraction of key metrics. This returns a `ParseResult::Degraded` [src/parser/mod.rs:23](), which includes partial data and warnings. For Vitest, this is handled in `extract_stats_regex` [src/cmds/js/vitest_cmd.rs:119-166](). For `pytest`, `ctest`, and `sbt`, state machines and regex parsers process the test streams [src/cmds/python/pytest_cmd.rs:75-169](), [src/cmds/system/ctest_cmd.rs:195-196](), [src/cmds/scala/sbt_cmd.rs:179-190]().

### Tier 3: Safe Passthrough
As a final safety net, RTK returns a `ParseResult::Passthrough` [src/parser/mod.rs:26](). This uses `truncate_passthrough` [src/parser/mod.rs:104-107]() to limit output size and appends an `[RTK:PASSTHROUGH]` marker [src/parser/mod.rs:118]().

Sources: [src/parser/mod.rs:18-101](), [src/cmds/js/vitest_cmd.rs:55-94](), [src/parser/mod.rs:145-199](), [src/cmds/go/go_cmd.rs:36-48](), [src/cmds/python/pytest_cmd.rs:75-169](), [src/cmds/system/ctest_cmd.rs:195-196](), [src/cmds/scala/sbt_cmd.rs:179-190]()

## Canonical Data Structures

All test runners map their specific output to the `TestResult` structure to provide a consistent interface for formatting via the `TokenFormatter` trait [src/parser/formatter.rs:49-120]().

| Struct | Field | Purpose |
| :--- | :--- | :--- |
| `TestResult` | `total`, `passed`, `failed` | Core execution metrics [src/parser/types.rs:8-10]() |
| `TestResult` | `failures` | `Vec<TestFailure>` containing error details [src/parser/types.rs:13]() |
| `TestFailure` | `test_name` | The name of the specific failing test [src/parser/types.rs:18]() |
| `TestFailure` | `file_path` | The path to the failing test file [src/parser/types.rs:19]() |
| `TestFailure` | `error_message` | The assertion error or exception [src/parser/types.rs:20]() |
| `TestFailure` | `stack_trace` | Optional stack trace for debugging [src/parser/types.rs:21]() |

Sources: [src/parser/types.rs:5-22](), [src/parser/formatter.rs:49-120]()

## Implementation Patterns

### JavaScript/TypeScript (JSON Schema)
Modern JS runners are typically invoked with JSON reporters to enable Tier 1 parsing.
*   **Vitest:** `VitestParser` [src/cmds/js/vitest_cmd.rs:50-95]() handles the `VitestJsonOutput` structure [src/cmds/js/vitest_cmd.rs:20-31](). It forces `--reporter=json` via `build_vitest_effective_args` [src/cmds/js/vitest_cmd.rs:210]().
*   **Playwright:** `PlaywrightParser` [src/cmds/js/playwright_cmd.rs:84-120]() maps complex suite/spec structures (`PlaywrightJsonOutput` [src/cmds/js/playwright_cmd.rs:17-81]()) to the canonical `TestResult` while injecting `--reporter=json` [src/cmds/js/playwright_cmd.rs:230-231]().

### Python (Pytest)
`pytest` is handled by a state-machine parser in `filter_pytest_output` [src/cmds/python/pytest_cmd.rs:75-169]().
*   **Command Injection:** RTK injects `--tb=short`, `-q`, and `-rxX` to ensure compact raw output [src/cmds/python/pytest_cmd.rs:34-45]().
*   **State Machine:** Transitions between `Header`, `TestProgress`, `Failures`, and `Summary` [src/cmds/python/pytest_cmd.rs:13-18]().
*   **XFAIL/XPASS:** Tracks and surfaces expected failures and unexpected passes (XPASS) [src/cmds/python/pytest_cmd.rs:199-204]().

### Rust (Cargo Test / Nextest)
`cargo test` is handled by `filter_cargo_test` [src/cmds/rust/cargo_cmd.rs:200-270]().
*   **Command Injection:** Injects `--color=always` and `--test` [src/cmds/rust/cargo_cmd.rs:170-171]().
*   **Failure Grouping:** Failed tests are grouped with their detailed panic output, while passing tests are omitted [src/cmds/rust/cargo_cmd.rs:272-319]().
`cargo nextest` is handled via `run_nextest` [src/cmds/rust/cargo_cmd.rs:290-300](), forcing `--message-format=json` for structured execution telemetry.

### Go (go test NDJSON)
`go test` is handled by `filter_go_test_json` [src/cmds/go/go_cmd.rs:103-104]().
*   **Command Injection:** Injects `-json` [src/cmds/go/go_cmd.rs:57]().
*   **NDJSON Parsing:** Deserializes each line into a `GoTestEvent` struct [src/cmds/go/go_cmd.rs:16-35]().

### C/C++ (ctest)
`ctest` is handled by `filter_ctest_output` [src/cmds/system/ctest_cmd.rs:195-1849]().
*   **State Machine & Deduplication:** Parses test start/end, status, deduplicates retries by test number/name, and captures failure diagnostics [src/cmds/system/ctest_cmd.rs:25-47]().
*   **Passthrough Conditions:** Bypasses filtering for verbose, help, or dashboard-related action flags [src/cmds/system/ctest_cmd.rs:97-126]().

### Scala (sbt)
`sbt` test tasks are handled by `run_task` and `filter_sbt_test` [src/cmds/scala/sbt_cmd.rs:79-190]().
*   **Task Routing:** Scoped tasks like `Test/test` or `it:test` are detected via `is_integration_test_cmd` and `is_scoped_task` [src/cmds/scala/sbt_cmd.rs:56-72]() and passed through `runner::run_filtered` with appropriate tee labels.
*   **Failure Blocks:** Captures `FailureBlock` entries for ScalaTest, Munit, Scalamock, and Mockito verification failures, presenting compact success counts or detailed failure descriptions [src/cmds/scala/sbt_cmd.rs:168-190]().

### JVM and .NET (Surefire & .trx)
*   **TRX Parsing:** `dotnet_cmd.rs` parses `.trx` XML files for structured test results.
*   **Surefire XML:** `maven_cmd.rs` handles Maven Surefire/Failsafe reports to extract test outcomes.

Sources: [src/parser/mod.rs:145](), [src/cmds/js/vitest_cmd.rs:20](), [src/cmds/js/playwright_cmd.rs:17](), [src/cmds/go/go_cmd.rs:16](), [src/cmds/python/pytest_cmd.rs:13](), [src/cmds/system/ctest_cmd.rs:25](), [src/cmds/scala/sbt_cmd.rs:56-190](), [src/cmds/rust/cargo_cmd.rs:170-300]()

### Entity Mapping Diagram
This diagram bridges Natural Language concepts to the specific Code Entities that implement them across different tool ecosystems.

```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["JSON Parsing (Vitest/Playwright)"]
        S2["NDJSON Parsing (Go Test)"]
        S3["State Machine Parser (Pytest/CTest/SBT)"]
        S4["XML Parsing (Surefire/TRX)"]
        S5["Cargo Test/Nextest Filtering"]
        S6["Output Truncation & Guarding"]
    end

    subgraph "Code Entity Space"
        E1["extract_json_object() [src/parser/mod.rs]"]
        E2["VitestJsonOutput [src/cmds/js/vitest_cmd.rs]"]
        E3["PlaywrightJsonOutput [src/cmds/js/playwright_cmd.rs]"]
        E4["GoTestEvent [src/cmds/go/go_cmd.rs]"]
        E5["ParseState [src/cmds/python/pytest_cmd.rs]"]
        E6["TestCase [src/cmds/system/ctest_cmd.rs]"]
        E7["FailureBlock [src/cmds/scala/sbt_cmd.rs]"]
        E8["SurefireBlockHandler [src/cmds/jvm/maven_cmd.rs]"]
        E9["TrxParser [src/cmds/dotnet/dotnet_cmd.rs]"]
        E10["CargoTestHandler [src/cmds/rust/cargo_cmd.rs]"]
        E11["truncate_passthrough() [src/parser/mod.rs]"]
        E12["TestResult [src/parser/types.rs]"]
    end

    S1 --- E1
    S1 --- E2
    S1 --- E3
    S2 --- E4
    S3 --- E5
    S3 --- E6
    S3 --- E7
    S4 --- E8
    S4 --- E9
    S5 --- E10
    S6 --- E11
    E12 --- E1
    E12 --- E2
    E12 --- E3
    E12 --- E4
    E12 --- E5
    E12 --- E6
    E12 --- E7
    E12 --- E8
    E12 --- E9
    E12 --- E10
```

Sources: [src/parser/mod.rs:145](), [src/parser/types.rs:7](), [src/cmds/js/vitest_cmd.rs:20](), [src/cmds/js/playwright_cmd.rs:17](), [src/cmds/go/go_cmd.rs:16](), [src/cmds/python/pytest_cmd.rs:13](), [src/cmds/system/ctest_cmd.rs:49](), [src/cmds/scala/sbt_cmd.rs:168](), [src/cmds/jvm/maven_cmd.rs:100](), [src/cmds/dotnet/dotnet_cmd.rs:200](), [src/parser/mod.rs:104](), [src/cmds/rust/cargo_cmd.rs:123]()

## Failure-Only Filtering

The core value of RTK for test runners is the radical reduction in output size by focusing on failures.
*   **Pytest:** Only surfaces lines starting with `FAILED`, `ERROR`, `XFAIL`, or `XPASS` in the summary section [src/cmds/python/pytest_cmd.rs:153-157]().
*   **Vitest:** Filters the `assertionResults` array to only include those where `status == "failed"` [src/cmds/js/vitest_cmd.rs:98-116]().
*   **Playwright:** Iterates through suites and specs to collect `TestFailure` entries only for `spec.ok == false` [src/cmds/js/playwright_cmd.rs:135-156]().
*   **Cargo Test:** Collects and displays detailed output only for tests marked as `FAILED` [src/cmds/rust/cargo_cmd.rs:272-319]().
*   **Go Test:** Aggregates `GoTestEvent`s and only prints details for `fail` actions or `build_failed` packages [src/cmds/go/go_cmd.rs:37-48]().
*   **CTest:** Formats only tests with a `FAILED` status, including associated output blocks [src/cmds/system/ctest_cmd.rs:195-196]().
*   **SBT:** Summarizes successful suites into a single line while isolating `FailureBlock` items for assertions, Scalamock, or Mockito failures [src/cmds/scala/sbt_cmd.rs:168-190]().
*   **Surefire/TRX:** XML parsers extract exclusively failing test cases and their respective error messages.

Sources: [src/cmds/python/pytest_cmd.rs:153-157](), [src/cmds/js/vitest_cmd.rs:98-116](), [src/cmds/js/playwright_cmd.rs:135-156](), [src/cmds/rust/cargo_cmd.rs:272-319](), [src/cmds/go/go_cmd.rs:37-48](), [src/cmds/system/ctest_cmd.rs:195-196](), [src/cmds/scala/sbt_cmd.rs:168-190]()

---

# Page: Package Manager Detection and Commands

# Package Manager Detection and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/git/git_cmd.rs](src/cmds/git/git_cmd.rs)
- [src/cmds/js/bun_cmd.rs](src/cmds/js/bun_cmd.rs)
- [src/cmds/js/deno_cmd.rs](src/cmds/js/deno_cmd.rs)
- [src/cmds/js/npm_cmd.rs](src/cmds/js/npm_cmd.rs)
- [src/cmds/js/prettier_cmd.rs](src/cmds/js/prettier_cmd.rs)
- [src/cmds/python/pip_cmd.rs](src/cmds/python/pip_cmd.rs)
- [src/cmds/python/uv_cmd.rs](src/cmds/python/uv_cmd.rs)
- [src/cmds/rust/runner.rs](src/cmds/rust/runner.rs)
- [src/cmds/system/find_cmd.rs](src/cmds/system/find_cmd.rs)
- [src/cmds/system/summary.rs](src/cmds/system/summary.rs)
- [src/cmds/system/wc_cmd.rs](src/cmds/system/wc_cmd.rs)
- [src/core/runner.rs](src/core/runner.rs)
- [src/core/stream.rs](src/core/stream.rs)
- [tests/common/mod.rs](tests/common/mod.rs)
- [tests/git_log_cap_notice_test.rs](tests/git_log_cap_notice_test.rs)
- [tests/help_passthrough_fuzz_test.rs](tests/help_passthrough_fuzz_test.rs)
- [tests/stderr_only_failure_test.rs](tests/stderr_only_failure_test.rs)

</details>



Package manager commands provide token-optimized interfaces to JavaScript package managers (`pnpm`, `yarn`, `npm`, `bun`) and Python package managers (`pip`, `uv`). RTK treats package managers as both a target for optimization (e.g., `pnpm list`, `pip list`) and as an execution substrate for other tools (e.g., `npx next`, `uv pip install`, `bunx`).

---

## Package Manager Detection and Routing

RTK automatically detects the active package manager by scanning for lockfiles in the current directory or checking available binaries on the system `PATH`. This detection drives both direct manager commands and tool execution routing for other tools like `vitest`, `playwright`, or `tsc`.

### Detection and Tool Resolution
In command implementations, RTK frequently checks for tool existence to decide between direct execution or manager-wrapped execution. 

For example, the `pip_cmd.rs` implementation checks `tool_exists("pip")` and falls back to `uv pip` in uv-only environments [src/cmds/python/pip_cmd.rs:26-31](). Similarly, JavaScript package runners handle explicit and implicit invocation via routing functions in `npm_cmd.rs` [src/cmds/js/npm_cmd.rs:96-115]() and `bun_cmd.rs` [src/cmds/js/bun_cmd.rs:153-170]().

### Execution Routing Logic
The routing logic ensures tools installed in `node_modules/.bin` or specific virtual environments are accessible even when not in the system `PATH`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests tool execution"]
        B["Is tool directly available?"]
        C["Execute tool directly"]
        D["Execute via package manager runner"]
    end

    subgraph "Code Entity Space"
        E["rtk <tool> <args>"]
        F["tool_exists(\"tool_name\")"]
        G["resolved_command(\"tool_name\")"]
        H["package_manager_exec(\"tool_name\")"]
        I["run_filtered / run_passthrough"]
    end

    A --> E
    E --> F
    F -- "Yes" --> G
    F -- "No" --> H
    G --> I
    H --> I

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
    style H fill:none,stroke:#333,stroke-width:2px
    style I fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Tool Execution Flow**
Sources: [src/cmds/python/pip_cmd.rs:18-31](), [src/cmds/js/npm_cmd.rs:102-104]()

---

## npm, npx, and bunx Routing

The `src/cmds/js/npm_cmd.rs` module handles both `npm` and `npx` execution through a shared filtered pipeline.

### Subcommand Routing
RTK maintains a list of known `NPM_SUBCOMMANDS` [src/cmds/js/npm_cmd.rs:9-94]() to distinguish between native npm commands (like `install` or `audit`) and project-specific scripts. The `run` function automatically injects the `run` subcommand when a script name is detected [src/cmds/js/npm_cmd.rs:96-115]().

- **Explicit Run:** `rtk npm run build` → `npm run build` [src/cmds/js/npm_cmd.rs:100-101]()
- **Implicit Run:** `rtk npm build` → `npm run build` [src/cmds/js/npm_cmd.rs:108-112]()
- **Native Command:** `rtk npm install` → `npm install` [src/cmds/js/npm_cmd.rs:100-101]()

### npx and bunx Routing
The `exec` function [src/cmds/js/npm_cmd.rs:122-124]() allows unrouted tools in the `Commands::Npx` fallback to dispatch directly to `npx` while still benefiting from RTK's environment injection and output filtering. The `exec_with` function [src/cmds/js/npm_cmd.rs:127-133]() provides a generic way to run arbitrary package runners like `bunx` or `npx` with the npm output filter.

### Environment Injection
When the `skip_env` flag is set, RTK injects the `SKIP_ENV_VALIDATION=1` environment variable into the process [src/cmds/js/npm_cmd.rs:160-162](). This is designed to bypass heavy environment validation checks during LLM-driven exploration.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User runs package script or npx command"]
        B["Check if argument is known subcommand"]
        C["Inject run subcommand if missing"]
        D["Execute via runner with filtering"]
    end

    subgraph "Code Entity Space"
        E["npm_cmd::run(args, verbose, skip_env)"]
        F["NPM_SUBCOMMANDS check"]
        G["npm_cmd::exec(args, verbose, skip_env)"]
        H["npm_cmd::exec_with(runner, args, verbose, skip_env)"]
        I["runner::run_filtered(cmd, name, &args_display, filter_npm_output, opts)"]
    end

    A --> E
    E --> F
    F -- "Not Subcommand" --> C
    C --> I
    F -- "Is Subcommand" --> I
    A --> G --> H --> I

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
    style H fill:none,stroke:#333,stroke-width:2px
    style I fill:none,stroke:#333,stroke-width:2px
```
**Diagram: npm/npx Command Dispatch and Filtering**
Sources: [src/cmds/js/npm_cmd.rs:96-175]()

Sources: [src/cmds/js/npm_cmd.rs:1-210]()

---

## pnpm Command Implementation

RTK provides native support for `pnpm` subcommands via internal parsers. It optimizes `list` and `outdated` using structured JSON parsing.

### 3-Tier Parsing Flow
The `PnpmListParser` and `PnpmOutdatedParser` structs implement fallback mechanisms from structured JSON to raw text extraction.

```mermaid
sequenceDiagram
    participant P as "Pnpm List / Outdated Parser"
    participant S as "serde_json"
    participant R as "Regex Extraction"
    
    Note over P: Tier 1: Structured JSON
    P->>S: "serde_json::from_str(input)"
    alt Success
        S-->>P: "ParseResult::Full(DependencyState)"
    else Failure
        Note over P: Tier 2: Degraded Regex
        P->>R: "extract_list_text() / extract_outdated_text()"
        alt Success
            R-->>P: "ParseResult::Degraded(DependencyState)"
        else Failure
            Note over P: Tier 3: Passthrough
            P-->>P: "ParseResult::Passthrough(truncate_passthrough(input))"
        end
    end
```
**Diagram: Pnpm Output Parsing Flow**
Sources: [src/cmds/js/pnpm_cmd.rs:52-94]()

Sources: [src/cmds/js/pnpm_cmd.rs:1-150]()

---

## Python Package Management (pip/uv)

The `src/cmds/python/pip_cmd.rs` and `src/cmds/python/uv_cmd.rs` modules optimize package listing, outdated checks, and script execution for Python environments.

### Inventory Strategy
`pip list` is treated as an inventory query. RTK compresses the output structurally by dropping alignment padding and grouping by initial letter [src/cmds/python/pip_cmd.rs:169-175](). A per-group cap (`CAP_INVENTORY`) is applied as a safety bound [src/cmds/python/pip_cmd.rs:186-197]().

### JSON Transformation
RTK forces `--format=json` for `pip list` and `pip list --outdated` [src/cmds/python/pip_cmd.rs:75, 103](). This allows for reliable parsing into internal `Package` structs [src/cmds/python/pip_cmd.rs:12-18]().

### `uv run` and Environment Semantics
`uv run` executes arbitrary programs, so on success its stdout and stderr are passed through unchanged [src/cmds/python/uv_cmd.rs:1-9](). On failure, outputs are scanned merged to preserve traceback frame ordering across stdout and stderr streams [src/cmds/python/uv_cmd.rs:96-102]().

Sources: [src/cmds/python/pip_cmd.rs:1-210](), [src/cmds/python/uv_cmd.rs:1-185]()

---

## Bun Command Implementation

The `src/cmds/js/bun_cmd.rs` module provides filtering for `bun` commands, specifically `bun install`, `bun add`, `bun remove`, and `bun pm ls`.

### Install/Add/Remove Filtering
The `filter_bun_pkg` function [src/cmds/js/bun_cmd.rs:32-66]() strips progress lines, version headers, and empty lines from `bun install`, `bun add`, and `bun remove` output, preserving error frames and hints.

### `bun pm ls` Filtering
For `bun pm ls`, RTK employs a multi-tier parsing strategy:
1.  **JSON Parsing:** `filter_bun_pm_ls_json` [src/cmds/js/bun_cmd.rs:69-88]() parses output as JSON into a `HashMap<String, BunPmPackage>`.
2.  **Tree Parsing:** If JSON parsing fails, `filter_bun_pm_ls_tree` [src/cmds/js/bun_cmd.rs:90-122]() parses tree-like text output (e.g., `\u{251c}\u{2500}\u{2500} name@version`).
3.  **Text Fallback:** If both fail, `filter_bun_pm_ls_text` [src/cmds/js/bun_cmd.rs:136-145]() provides text truncation.

Sources: [src/cmds/js/bun_cmd.rs:1-191]()

---

## Output Filtering Summary

| Tool | Implementation | Primary Strategy |
|------|----------------|------------------|
| **npm** | `filter_npm_output` | Strips boilerplate lines starting with `>` and `npm WARN/notice`. Returns "ok" if empty [src/cmds/js/npm_cmd.rs:178-209](). |
| **pip** | `filter_pip_list` | JSON parsing followed by alphabetical grouping and structural compression [src/cmds/python/pip_cmd.rs:154-200](). |
| **bun** | `filter_bun_pkg`, `filter_bun_pm_ls` | Strips progress/version lines for install. Multi-tier JSON/tree/text parsing for `pm ls` [src/cmds/js/bun_cmd.rs:32-66](), [src/cmds/js/bun_cmd.rs:126-134](). |
| **uv** | `filter_uv_run_output` | Extracts traceback and diagnostic blocks on failure; streams payload on success [src/cmds/python/uv_cmd.rs:91-115](). |

Sources: [src/cmds/js/npm_cmd.rs:178-209](), [src/cmds/python/pip_cmd.rs:154-200](), [src/cmds/js/bun_cmd.rs:32-66](), [src/cmds/js/bun_cmd.rs:126-134](), [src/cmds/python/uv_cmd.rs:91-115]()

---

# Page: Diff Condensation Internals

# Diff Condensation Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/git/diff_cmd.rs](src/cmds/git/diff_cmd.rs)
- [src/cmds/system/deps.rs](src/cmds/system/deps.rs)
- [src/cmds/system/json_cmd.rs](src/cmds/system/json_cmd.rs)
- [src/core/guard.rs](src/core/guard.rs)
- [src/core/truncate.rs](src/core/truncate.rs)
- [tests/diff_byte_accuracy_test.rs](tests/diff_byte_accuracy_test.rs)
- [tests/fixtures/diff/diff_ru_fr_raw.txt](tests/fixtures/diff/diff_ru_fr_raw.txt)
- [tests/fixtures/diff/diff_ru_raw.txt](tests/fixtures/diff/diff_ru_raw.txt)
- [tests/fixtures/diff/git_diff_no_newline_raw.txt](tests/fixtures/diff/git_diff_no_newline_raw.txt)
- [tests/fixtures/diff/git_diff_no_prefix_raw.txt](tests/fixtures/diff/git_diff_no_prefix_raw.txt)
- [tests/fixtures/diff/git_diff_submodule_dirty_raw.txt](tests/fixtures/diff/git_diff_submodule_dirty_raw.txt)
- [tests/fixtures/diff/git_diff_submodule_raw.txt](tests/fixtures/diff/git_diff_submodule_raw.txt)
- [tests/fixtures/diff/git_diff_unmerged_raw.txt](tests/fixtures/diff/git_diff_unmerged_raw.txt)
- [tests/fixtures/diff/git_format_patch_sha256_raw.txt](tests/fixtures/diff/git_format_patch_sha256_raw.txt)
- [tests/fixtures/diff/hg_export_raw.txt](tests/fixtures/diff/hg_export_raw.txt)
- [tests/git_show_blob_differential_test.rs](tests/git_show_blob_differential_test.rs)

</details>



This document provides a detailed explanation of RTK's diff condensation mechanisms, focusing on the `diff_cmd.rs` module. It covers how RTK handles file comparisons, identifies invisible differences, processes binary files, and ensures byte-accuracy in its output, including the role of `FileComparison`, `DiffResult`, and hunk pairing.

## Core Diff Logic (`src/cmds/git/diff_cmd.rs`)

The `rtk diff` command is designed to provide an "ultra-condensed" view of changes between two files or from a diff stream. It aims to show only the changed lines, without unnecessary context, to optimize token usage for LLMs.

The main entry point for file comparison is the `run` function [src/cmds/git/diff_cmd.rs:44-104]().

### Execution Flow

1.  **Argument Parsing**: The `run` function takes two file paths and a verbosity level. It constructs a command string for tracking purposes [src/cmds/git/diff_cmd.rs:44-50]().
2.  **File Reading**: Files are read as raw bytes first to prevent misinterpreting non-UTF-8 data as I/O errors [src/cmds/git/diff_cmd.rs:56-69]().
    *   If a file cannot be read (e.g., missing, permission denied), it prints an error to `stderr` and exits with code `2` (`DIFF_EXIT_TROUBLE`) [src/cmds/git/diff_cmd.rs:64-69]().
3.  **Binary File Handling**: If either file is not valid UTF-8, RTK checks for byte equality.
    *   If bytes are identical, it returns exit code `0`.
    *   If bytes differ, it prints "Binary files ... differ" and returns exit code `1` [src/cmds/git/diff_cmd.rs:72-88]().
4.  **Text File Comparison**: If both files are valid UTF-8, `compare_files` is called to perform a line-by-line comparison [src/cmds/git/diff_cmd.rs:92-92]().
5.  **Diff Rendering**: The result of the comparison is then rendered by `render_diff` [src/cmds/git/diff_cmd.rs:93-93]().
6.  **Output Selection**: `select_file_diff_output` determines whether to show the RTK-condensed diff or a fallback (e.g., the raw content of both files) based on the `never_worse` guard [src/cmds/git/diff_cmd.rs:94-94]().
7.  **Tracking and Exit Code**: The command execution is tracked, and the appropriate exit code (0 for identical, 1 for differing) is returned [src/cmds/git/diff_cmd.rs:97-103]().

Sources: [src/cmds/git/diff_cmd.rs:44-104]()

### `FileComparison` Enum

The `FileComparison` enum [src/cmds/git/diff_cmd.rs:106-123]() categorizes the outcome of comparing two files, which is crucial for determining the appropriate output and exit code.

*   `Identical`: The files are byte-identical. This is the most reliable check and is performed before any line-based processing [src/cmds/git/diff_cmd.rs:132-133]().
*   `InvisibleDifference(String)`: The file bytes differ, but a line-based comparison (using `str::lines()`) would consider them identical. This typically occurs due to differences in line endings (CRLF vs. LF) or trailing newlines. The `String` contains a description of this difference [src/cmds/git/diff_cmd.rs:118-121]().
*   `Lines(DiffResult)`: A line-level comparison was performed, yielding a `DiffResult` containing hunks or an `unaligned` message if a diff could not be built [src/cmds/git/diff_cmd.rs:122-123]().

Title: `FileComparison` State Diagram
```mermaid
stateDiagram-v2
    [*] --> ReadFilesAsBytes: "run"
    ReadFilesAsBytes --> AreBytesIdentical
    AreBytesIdentical --> Identical: "Yes"
    AreBytesIdentical --> BytesDiffer: "No"

    BytesDiffer --> ValidUtf8
    ValidUtf8 --> BinaryFilesDiffer: "No"
    ValidUtf8 --> TextFiles: "Yes"

    TextFiles --> ComputeLineDiff: "compare_files"
    ComputeLineDiff --> LineDiffEmptyAndBytesDiffer
    LineDiffEmptyAndBytesDiffer --> InvisibleDifference: "Yes"
    LineDiffEmptyAndBytesDiffer --> LinesDiffResult: "No"

    Identical --> [*]
    BinaryFilesDiffer --> [*]
    InvisibleDifference --> [*]
    LinesDiffResult --> [*]
```
Sources: [src/cmds/git/diff_cmd.rs:106-123](), [src/cmds/git/diff_cmd.rs:132-133](), [src/cmds/git/diff_cmd.rs:139-145]()

### Invisible Differences (CRLF, Trailing Newline)

A key aspect of `rtk diff` is its handling of "invisible differences" [src/cmds/git/diff_cmd.rs:118-121](). Standard `str::lines()` in Rust (and many diff utilities) normalizes away certain differences, such as:
*   **CRLF vs. LF**: A file using Windows-style `\r\n` line endings compared to one using Unix-style `\n`.
*   **Trailing Newline**: A file ending with a newline character versus one that does not.

If only these differences exist, `str::lines()` would produce identical line vectors, leading to an incorrect "no difference" report. `rtk diff` explicitly checks for byte equality first [src/cmds/git/diff_cmd.rs:132-133](). If bytes differ but `content1.lines().collect()` and `content2.lines().collect()` are the same, it identifies an `InvisibleDifference` and provides a descriptive message [src/cmds/git/diff_cmd.rs:139-145](). This ensures that byte-different files are never reported as identical, preserving the integrity of diff results [src/core/guard.rs:5-12]().

The `describe_invisible_difference` function generates a user-friendly message for these cases [src/cmds/git/diff_cmd.rs:600-619]().

Sources: [src/cmds/git/diff_cmd.rs:118-121](), [src/cmds/git/diff_cmd.rs:132-133](), [src/cmds/git/diff_cmd.rs:139-145](), [src/cmds/git/diff_cmd.rs:600-619](), [src/core/guard.rs:5-12]()

### `DiffResult` and Hunk Pairing

The `DiffResult` struct [src/cmds/git/diff_cmd.rs:216-220]() encapsulates the outcome of a line-level comparison:
*   `hunks`: A vector of `Hunk` objects, representing blocks of changes.
*   `unaligned`: An `Option<String>` that, if present, indicates why a diff could not be built (e.g., too many changes, binary content).

The `compute_diff` function [src/cmds/git/diff_cmd.rs:222-230]() performs the actual line-by-line comparison using the `diff` crate. It then processes the raw diff operations (`diff::Result<str>`) to create `Hunk` objects.

**Hunk Pairing**:
The `pair_hunks` function [src/cmds/git/diff_cmd.rs:400-440]() is responsible for combining adjacent `Remove` and `Insert` operations into `Modify` hunks where appropriate. This is done by checking the `similarity` between removed and inserted lines.
*   `similarity(a, b)`: Calculates a score based on the character-set intersection of two lines. A score above `0.5` indicates a modification rather than a complete removal and re-addition [src/cmds/git/diff_cmd.rs:621-630]().
*   This pairing helps in presenting a more concise diff, especially for minor changes within lines.

Title: Diff Processing and Hunk Pairing
```mermaid
graph TD
    A["Input: content1, content2"] --> B{Are bytes identical?}
    B -- Yes --> C["FileComparison::Identical"]
    B -- No --> D["Collect lines: lines1, lines2"]
    D --> E["Compute raw diff operations"]
    E --> F{Are lines identical?}
    F -- Yes --> G["FileComparison::InvisibleDifference"]
    F -- No --> H["Process raw diff ops into Hunks"]
    H --> I["pair_hunks (Remove + Insert -> Modify)"]
    I --> J["FileComparison::Lines(DiffResult)"]
    C --> K["Render Diff"]
    G --> K
    J --> K
    K --> L["never_worse guard"]
    L --> M["Output"]
```
Sources: [src/cmds/git/diff_cmd.rs:216-220](), [src/cmds/git/diff_cmd.rs:222-230](), [src/cmds/git/diff_cmd.rs:400-440](), [src/cmds/git/diff_cmd.rs:621-630]()

### Binary Handling

As mentioned, `rtk diff` explicitly handles binary files. If `std::str::from_utf8` fails for either file, it's treated as binary [src/cmds/git/diff_cmd.rs:72-75]().
*   It then compares the raw byte content.
*   If bytes are identical, it exits with `0`.
*   If bytes differ, it prints "Binary files X and Y differ" and exits with `1` [src/cmds/git/diff_cmd.rs:76-88]().
This behavior mirrors standard `diff` utilities and prevents attempts to condense uninterpretable data.

Sources: [src/cmds/git/diff_cmd.rs:72-75](), [src/cmds/git/diff_cmd.rs:76-88]()

### Byte-Accuracy Tests

The `tests/diff_byte_accuracy_test.rs` file contains specific tests to ensure the diff condensation is byte-accurate and handles edge cases correctly.

*   `small_crlf_vs_lf_diff_prints_whitespace_message`: Verifies that CRLF vs. LF differences are correctly identified as `InvisibleDifference` and explained, rather than reported as identical [tests/diff_byte_accuracy_test.rs:56-58]().
*   `one_line_crlf_vs_lf_diff_prints_whitespace_message`: Confirms the same behavior even for very short files, ensuring the explanation message is prioritized over a raw dump [tests/diff_byte_accuracy_test.rs:61-65]().
*   `missing_operand_exits_two_and_names_the_failed_path`: Tests that missing files result in exit code `2` and the correct error message on `stderr` [tests/diff_byte_accuracy_test.rs:67-80]().
*   `non_utf8_files_are_compared_instead_of_reported_as_io_errors`: Ensures that non-UTF-8 files are treated as binary and compared byte-wise, not as I/O errors [tests/diff_byte_accuracy_test.rs:84-102]().
*   `one_file_operand_is_a_usage_error_not_a_stdin_condense`: Validates that providing only one file argument is a usage error (exit code `2`), not an attempt to read from stdin [tests/diff_byte_accuracy_test.rs:105-126]().
*   `explicit_stdin_dash_still_condenses`: Confirms that `rtk diff -` correctly processes diff content piped to stdin [tests/diff_byte_accuracy_test.rs:158-185]().

These tests are critical for maintaining the reliability and correctness of `rtk diff`, especially given the `never_worse` guard's exception for invisible differences [src/core/guard.rs:5-12]().

Sources: [tests/diff_byte_accuracy_test.rs:56-58](), [tests/diff_byte_accuracy_test.rs:61-65](), [tests/diff_byte_accuracy_test.rs:67-80](), [tests/diff_byte_accuracy_test.rs:84-102](), [tests/diff_byte_accuracy_test.rs:105-126](), [tests/diff_byte_accuracy_test.rs:158-185](), [src/core/guard.rs:5-12]()

## `never_worse` Guard Exception

The `never_worse` guard [src/core/guard.rs:21-26]() generally ensures that RTK's filtered output is never larger than the raw output. However, `rtk diff` has a specific exception for `InvisibleDifference` cases.

As explained in the `never_worse` documentation, a fixed token allowance for the explanation message (e.g., "whitespace or line endings") would often be larger than the raw content of two very short, byte-different but line-identical files. To avoid dropping this crucial explanation, the `InvisibleDifference` message is always shown, even if it's technically "worse" in token count than showing the raw, indistinguishable blobs [src/core/guard.rs:5-12](). This prioritizes clarity and correctness for the user/LLM.

Sources: [src/core/guard.rs:5-12](), [src/core/guard.rs:21-26]()

---

# Page: Security and Trust Model

# Security and Trust Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [docs/TELEMETRY.md](docs/TELEMETRY.md)
- [src/core/constants.rs](src/core/constants.rs)
- [src/core/telemetry.rs](src/core/telemetry.rs)
- [src/core/telemetry_cmd.rs](src/core/telemetry_cmd.rs)
- [src/core/tracking.rs](src/core/tracking.rs)
- [src/core/utils.rs](src/core/utils.rs)
- [src/hooks/integrity.rs](src/hooks/integrity.rs)
- [src/hooks/trust.rs](src/hooks/trust.rs)

</details>



This page details the security posture, vulnerability policies, and runtime trust mechanisms implemented in RTK. It covers the project's security policy, automated review processes, custom filter trust (`rtk trust`/`untrust`), agent hook integrity verification, pipeline and tracking data protection, and the safe handling of untrusted command strings.

## Security Policy and Review Process

RTK adheres to a defined security policy outlined in `SECURITY.md` [SECURITY.md:1-194](). The policy mandates private vulnerability reporting to `security@rtk-ai.app` and follows responsible disclosure practices with a 90-day embargo [SECURITY.md:6-9]().

All Pull Requests (PRs) undergo an enhanced security review process to mitigate risks such as shell injection, supply chain attacks, backdoors, and data leaks [SECURITY.md:20-25]().

### Automated Security Checks

Every PR triggers automated security jobs configured in GitHub Actions workflows [SECURITY.md:30](). These checks perform:
1.  **Dependency audit**: Uses `cargo audit` to detect known CVEs in dependencies [SECURITY.md:32]().
2.  **Critical files alert**: Flags modifications to high-risk files [SECURITY.md:33]().
3.  **Dangerous pattern scan**: Employs static analysis for patterns like `Command::new("sh")`, `.env("LD_PRELOAD")`, network calls, `unsafe` blocks, and `.unwrap()` in production code [SECURITY.md:34-39]().
4.  **Clippy security lints**: Enforces Rust memory safety and idiom best practices [SECURITY.md:40]().

### Critical Files Requiring Enhanced Review

Certain files are designated as high-risk due to their potential impact on security, triggering mandatory multi-reviewer approval [SECURITY.md:37-55]():
*   **Tier 1 (Shell Execution & System Interaction)**:
    *   `src/core/runner.rs`: Primary command execution and piping engine [SECURITY.md:42]().
    *   `src/cmds/system/summary.rs`: Command output aggregation [SECURITY.md:43]().
    *   `src/core/tracking.rs`: SQLite database operations and metrics recording [SECURITY.md:44]().
    *   `src/discover/registry.rs`: Command rewrite rule matching [SECURITY.md:45]().
    *   `src/hooks/` and `hooks/`: Agent hook processors executing in agent context [SECURITY.md:46]().
*   **Tier 2 (Input Validation)**:
    *   `src/cmds/js/pnpm_cmd.rs`: Package name validation [SECURITY.md:49]().
    *   `src/cmds/cloud/container.rs`: Container operations [SECURITY.md:50]().
*   **Tier 3 (Supply Chain & CI/CD)**:
    *   `Cargo.toml`: Dependency manifest [SECURITY.md:53]().
    *   `.github/workflows/*.yml`: CI/CD automation [SECURITY.md:54]().

Sources:
* [SECURITY.md:1-194]()

## Custom Filter Trust Model (`rtk trust`/`untrust`)

RTK supports project-local TOML filters in `.rtk/filters.toml`. Because these filters intercept and modify command outputs, malicious commits in public repositories could hide security scanner errors or spoof command results [src/hooks/trust.rs:2-7](). 

RTK implements a trust-before-load model via `src/hooks/trust.rs`:
*   Untrusted filters are **skipped** entirely rather than loaded with warnings [src/hooks/trust.rs:9]().
*   `rtk trust` computes and records the SHA-256 hash of the filter file into the local trust store (`~/.local/share/rtk/trusted_filters.json`) [src/hooks/trust.rs:10](), [src/hooks/trust.rs:15](), [src/hooks/trust.rs:51-54]().
*   Content modifications alter the file hash, immediately invalidating trust and requiring re-review [src/hooks/trust.rs:11]().
*   `RTK_TRUST_PROJECT_FILTERS=1` allows overriding in verified CI environments [src/hooks/trust.rs:12](), [src/hooks/trust.rs:106-120]().

The core verification logic resides in `check_trust_with_content` [src/hooks/trust.rs:105-165](), which reads the filter, computes its SHA-256 hash via `integrity::compute_hash_bytes` [src/hooks/trust.rs:144](), and validates it against stored entries [src/hooks/trust.rs:139-146]().

```mermaid
graph TD
    A["check_trust_with_content(filter_path)"] --> B{"RTK_TRUST_PROJECT_FILTERS=1 and CI env?"};
    B -- Yes --> C["TrustStatus::EnvOverride (Load Content)"];
    B -- No --> D["read_store() from trusted_filters.json"];
    D --> E{"Canonical path in store.trusted?"};
    E -- No --> F["TrustStatus::Untrusted (Skip)"];
    E -- Yes --> G["integrity::compute_hash_bytes()"];
    G --> H{"Computed Hash == Stored Hash?"};
    H -- Yes --> I["TrustStatus::Trusted (Load Content)"];
    H -- No --> J["TrustStatus::ContentChanged (Skip)"];
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Title: "Custom Filter Trust Verification Flow"
Sources:
* [src/hooks/trust.rs:14-15]()
* [src/hooks/trust.rs:39-45]()
* [src/hooks/trust.rs:105-165]()

## Hook Integrity Hashes

RTK installs pre-tool-use hooks (such as `rtk-rewrite.sh`) to auto-approve rewritten commands (`permissionDecision: "allow"`) [src/hooks/integrity.rs:1-6](). Because these hooks bypass interactive permission prompts, unauthorized modifications represent a critical command injection vector [src/hooks/integrity.rs:5-6]().

Protected by `src/hooks/integrity.rs`, RTK enforces:
*   **Hash generation**: At installation time (`rtk init`), a SHA-256 hash of the hook script is computed and stored in `.rtk-hook.sha256` [src/hooks/integrity.rs:9-10](), [src/hooks/integrity.rs:24](), [src/hooks/integrity.rs:79-108]().
*   **Read-only locking**: The sidecar hash file is set to read-only (`0o444` on Unix) to serve as a casual tampering speed bump [src/hooks/integrity.rs:75-78](), [src/hooks/integrity.rs:99-105]().
*   **Runtime verification**: Before processing agent hooks, `verify_hook_at` compares the active script against the baseline hash [src/hooks/integrity.rs:10](), [src/hooks/integrity.rs:143-164]().

```mermaid
graph TD
    A["rtk init"] --> B["store_hash(hook_path)"]
    B --> C["compute_hash() -> SHA-256"]
    C --> D["Write to .rtk-hook.sha256"]
    D --> E["set_permissions(0o444)"]
    
    F["Hook Execution"] --> G["verify_hook_at(hook_path)"]
    G --> H{"Files exist?"}
    H -- No --> I["IntegrityStatus::NotInstalled"]
    H -- Yes --> J["compute_hash(hook_path) vs read_stored_hash()"]
    J --> K{"Hashes match?"}
    K -- Yes --> L["IntegrityStatus::Verified"]
    K -- No --> M["IntegrityStatus::Tampered (Warn/Block)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
```
Title: "Hook Integrity Verification Architecture"
Sources:
* [src/hooks/integrity.rs:1-12]()
* [src/hooks/integrity.rs:28-39]()
* [src/hooks/integrity.rs:79-108]()
* [src/hooks/integrity.rs:143-164]()

## Pipeline Secret Scanning and Data Protection

RTK protects user data across storage and telemetry subsystems:
*   **Local Tracking Database**: Command metrics and token savings are stored locally in SQLite (`~/.local/share/rtk/tracking.db`) managed by `src/core/tracking.rs` [src/core/tracking.rs:9-10](), [src/core/tracking.rs:82-84](). Data is retained for 90 days by default and automatically purged [src/core/tracking.rs:10]().
*   **Telemetry Privacy**: Anonymous telemetry (`src/core/telemetry.rs`) is strictly consent-gated (`config.telemetry.consent_given`) and disabled by default [docs/TELEMETRY.md:3-4](), [docs/TELEMETRY.md:121-123](). Device identification utilizes a SHA-256 hash of a local random salt file (`device_hash`), ensuring no usernames, hostnames, absolute file paths, or arguments are transmitted [docs/TELEMETRY.md:37](), [docs/TELEMETRY.md:111-118](). Telemetry can be completely overridden via the `RTK_TELEMETRY_DISABLED=1` environment variable [docs/TELEMETRY.md:132-135]().

Sources:
* [src/core/tracking.rs:9-11]()
* [src/core/telemetry.rs:33-78]()
* [docs/TELEMETRY.md:1-144]()

## Safe Handling of Untrusted Command Strings

RTK handles untrusted command strings and shell inputs via strict parsing and evaluation guards:
*   **Unattestable Shell Constructs**: Hooks and the command rewrite engine defer commands containing ambiguous or dangerous constructs (such as command substitutions `$(...)` or process substitutions `<(...)`) to prevent injection exploits.
*   **Exit Code Fidelity and Output Guards**: The execution engine preserves underlying exit codes for CI/CD compatibility while utilizing `src/core/guard.rs` (`never_worse`) to guarantee that filtered outputs never exceed raw output sizes.
*   **Contributor Coding Standards**: To eliminate injection vulnerabilities, contributors must avoid raw shell execution (`Command::new("sh")`) in favor of direct binary dispatch, strict argument parsing, and explicit error propagation via `anyhow::Result` rather than panicking with `.unwrap()` in production modules [SECURITY.md:123-181]().

Sources:
* [SECURITY.md:123-181]()
* [src/core/utils.rs:1-66]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/contributing/ARCHITECTURE.md](docs/contributing/ARCHITECTURE.md)
- [docs/contributing/CODING_PRACTICES.md](docs/contributing/CODING_PRACTICES.md)
- [docs/guide/getting-started/configuration.md](docs/guide/getting-started/configuration.md)
- [docs/usage/FEATURES.md](docs/usage/FEATURES.md)
- [src/cmds/README.md](src/cmds/README.md)
- [src/cmds/git/README.md](src/cmds/git/README.md)
- [src/core/README.md](src/core/README.md)
- [src/core/arg_tokenizer/differential.rs](src/core/arg_tokenizer/differential.rs)
- [src/core/arg_tokenizer/frozen.rs](src/core/arg_tokenizer/frozen.rs)
- [src/core/config.rs](src/core/config.rs)
- [src/discover/fish_script.rs](src/discover/fish_script.rs)
- [tests/fish_wrap_test.rs](tests/fish_wrap_test.rs)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used within the RTK (Rust Token Killer) project. It is intended to help onboarding engineers understand the technical vocabulary and implementation patterns used to achieve 60–90% token reduction in LLM contexts.

Sources: [README.md:1-46](), [CLAUDE.md:5-15](), [docs/usage/FEATURES.md:1-20]()

---

## Core Domain Concepts & Architecture Terms

### Proxy Pattern
RTK operates as a **CLI Proxy**. Instead of the LLM (or a coding agent like Claude Code) executing a command like `git status` directly, the command is intercepted or explicitly routed through RTK. RTK executes the underlying tool, captures the output, applies filters, and returns a compressed version to the LLM. 
*   **Implementation**: CLI routing is handled in `src/main.rs` via a Clap `Commands` enum dispatched to specialized filter modules in `src/cmds/*/`.
*   Sources: [CLAUDE.md:67-70](), [docs/usage/FEATURES.md:42-45]()

### Editions (`rtk`, `rtk-oss`, `rtk-proxy`)
RTK ships as three distinct download artifacts with different licensing and capabilities:
*   `rtk`: Dual-licensed under Apache-2.0 and BUSL-1.1; contains the hook core, all command filters, and the compression engine.
*   `rtk-oss`: Licensed under Apache-2.0 only; contains the hook core and command filters without the proprietary compression engine.
*   `rtk-proxy`: Licensed under BUSL-1.1; a separate proxy daemon workspace that intercepts provider API traffic to align prompt caches and compress payloads.
*   Sources: [README.md:96-138](), [CLAUDE.md:105-112]()

### Token Estimation (`bytes / 4`)
RTK uses a fast heuristic of 4 characters per token (`bytes / 4`) rather than bundling a heavy tokenizer library. This keeps startup overhead under 10ms while providing reliable relative percentages for savings dashboards (`rtk gain`).
*   **Implementation**: Implemented via `count_tokens` utilities and recorded in the tracking database.
*   Sources: [README.md:70-78](), [src/core/README.md:128-142]()

### Filtering Strategies
RTK applies four core strategies depending on the command type:
1.  **Smart Filtering**: Removes boilerplate, comments, and excessive whitespace (e.g., `rtk ls` turning into a compact tree).
2.  **Grouping**: Aggregates items by directory, error type, or rule (e.g., tests grouped by file).
3.  **Truncation**: Keeps relevant context while cutting redundancy (e.g., condensed diffs).
4.  **Deduplication**: Collapses repeated log lines with counters (`error x42`).
*   Sources: [docs/usage/FEATURES.md:46-52]()

### `never_worse` Output Guard
A safety guarantee implemented in `src/core/guard.rs` that ensures filtered output is never larger than raw output. If a filter produces more data than the original command (or if the filtered size exceeds raw size), RTK falls back to printing the raw output unmodified.
*   **Implementation**: `guard::never_worse(raw, filtered)` evaluated before output emission.
*   Sources: [CONTRIBUTING.md:46-53](), [docs/contributing/TECHNICAL.md:1-20]()

---

## Rewrite System & Argument Parsing Jargon

### Classification
The result of analyzing a raw command string through the rewrite discovery engine. A command is classified as `Supported` (rewritten to an `rtk` subcommand), `Unsupported` (passed through normally), or `Ignored`.
*   **Implementation**: Defined in `src/discover/registry.rs`.
*   Sources: [src/discover/registry.rs:1-31]()

### Rewrite Registry and Rules
The rule-matching engine (`src/discover/rules.rs` and `src/discover/registry.rs`) that maps raw shell command patterns (e.g., `git status`) to their corresponding RTK proxy handlers (`rtk git status`).
*   Sources: [src/discover/rules.rs:1-60](), [src/discover/registry.rs:32-104]()

### Transparent Prefixes
Command prefixes like `docker exec mycontainer`, `direnv exec .`, `poetry run`, `bundle exec`, or environment variable assignments (`VAR=val`) that sit in front of a command. RTK transparently strips them during classification, routes the inner command to the correct filter, and re-prepends the prefix on the rewritten command.
*   **Implementation**: Configured via `hooks.transparent_prefixes` in `config.toml`.
*   Sources: [src/core/config.rs:125-146](), [src/discover/registry.rs:56-88]()

### Argument Tokenizer & Dialects
A shared classifier located in `src/core/arg_tokenizer.rs` that tokenizes command arguments while respecting flag semantics. It supports multiple CLI parsing **Dialects** (`Posix`, `MSBuild`, `CommonsCli`, `GoFlag`) to correctly distinguish flags, attached values (`--flag=val`), short clusters (`-rn`), and positionals past `--`.
*   **Implementation**: `src/core/arg_tokenizer.rs` with differential and frozen grammar test suites.
*   Sources: [src/core/README.md:143-150]()

---

## Hook & Agent Integration Jargon

### Hook
A shell script, TypeScript/Python plugin, or host configuration integration that intercepts tool executions in coding agents (Claude Code, Cursor, Copilot, Gemini, etc.) to perform automatic command rewriting before execution.
*   **Implementation**: Managed by `src/hooks/` and `rtk init`.
*   Sources: [src/main.rs:3](), [src/hooks/permissions.rs:1-25]()

### HookDecision
The recorded outcome of a `PreToolUse` hook invocation for a single tool call, capturing whether a command was rewritten, allowed, denied, or bypassed, which is subsequently written to the SQLite tracking database.
*   Sources: [src/core/README.md:63-87]()

### PermissionVerdict
The evaluated security outcome when checking a command against an agent's configuration rules (precedence: `Deny` > `Ask` > `Allow` > `Default`).
*   **Implementation**: Loaded and evaluated in `src/hooks/permissions.rs`.
*   Sources: [src/hooks/permissions.rs:14-35]()

### Awareness Level
Controls how much instruction text `rtk init` writes into the agent's system instructions file (`~/.claude/RTK.md`, `~/.gemini/GEMINI.md`, etc.).
*   `default`: Output contract only; agent remains unaware of RTK.
*   `high`: Adds metadata commands (`rtk gain`, `rtk bypass`, `RTK_DISABLED=1`).
*   `full`: Adds instructions to prefix every command with `rtk` (automatically forced for agents without native hooks).
*   Sources: [docs/guide/getting-started/configuration.md:67-88](), [src/core/config.rs:36-50]()

### Fish-Script Wrapping (`rtk run --shell fish`)
A specialized transformation in `src/discover/fish_script.rs` that wraps unambiguously-fish shell scripts (`if … end`, `; and`) into `rtk run --shell fish -c '<script>'` so that host layers parsing commands with a POSIX/zsh mindset do not choke on fish-only syntax before RTK executes.
*   **Implementation**: Controlled by `hooks.wrap_fish_scripts` in `config.toml`.
*   Sources: [src/discover/fish_script.rs:1-49](), [tests/fish_wrap_test.rs:1-45]()

---

## Storage & Retrieval Jargon

### Recall Hash & Recall Store
A content-addressed SQLite retrieval system (`src/core/retriever.rs`) that stores full raw command outputs (compressed losslessly with gzip blobs) when a filter trims output or a command fails. It prints a compact recall hint to allow agents or users to pull the full output on demand via `rtk recall <hash>`.
*   Sources: [docs/guide/getting-started/configuration.md:103-128]()

### Tee Hint
A recovery message printed alongside truncated or filtered output (e.g., `[full output: rtk recall 36365b69eda6c4f1]`) directing the assistant or user to the persisted raw output store.
*   Sources: [docs/guide/getting-started/configuration.md:103-115]()

### Tracking Database Schema
An embedded SQLite database (`tracking.db`) managed by `src/core/tracking.rs` that logs historical executions across tables like `commands`, `parse_failures`, `hook_decisions`, and `attribution` with configurable retention periods.
*   Sources: [src/core/README.md:63-89]()

---

## Infrastructure & Pipeline Components

### StreamFilter & BlockHandler
Core traits in `src/core/stream.rs` and `src/core/runner.rs` used by command modules to process output streams either line-by-line (`Streaming` mode) or post-hoc (`CaptureOnly` / `Buffered` modes) while relaying signals and exit codes.
*   Sources: [src/core/README.md:3-7](), [src/cmds/README.md:63-80]()

### OutputParser
A 3-tier parsing framework in `src/parser/` (Full JSON -> Degraded Regex -> Passthrough) utilized by test runners and build tools like Vitest, Playwright, and pnpm to extract diagnostics from structured outputs.
*   Sources: [docs/contributing/TECHNICAL.md:1-25]()

### FilterLevel
An enum controlling the intensity of source-code stripping for file-reading operations (`rtk read`):
*   `None`: Raw, unmodified file content.
*   `Minimal`: Strips comments and excessive whitespace.
*   `Aggressive`: Strips function bodies, retaining only structural signatures and imports.
*   Sources: [docs/usage/FEATURES.md:136-143]()

### Pipeline
A declarative compression pipeline (`pipeline.toml`) processed by the `rtk-engine` crate (`engine/`), combining rules, conditions, directives, tasks, and judges to achieve multi-stage text reduction.
*   Sources: [README.md:96-125](), [docs/contributing/TECHNICAL.md:30-50]()

### Shadow Install
An evaluation feature in `src/core/pipeline_cmd.rs` used to test pipeline compression configurations against real command histories without disrupting production output.
*   Sources: [docs/contributing/TECHNICAL.md:40-60]()

---

## Natural Language Space to Code Entity Mapping

The following diagrams bridge natural language terminology used by agents and users to the exact code entities and file paths in the RTK codebase.

### Diagram 1: CLI Execution & Proxy Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User types 'git status'"]
        NL2["Agent invokes Bash tool"]
    end

    subgraph "Code Entity Space"
        CE1["CLI Entry Point: src/main.rs"] --> CE2["Parser: Clap Commands enum"]
        CE2 --> CE3["Module Dispatch: src/cmds/git/git_cmd.rs"]
        CE3 --> CE4["Execution Wrapper: src/core/runner.rs"]
        CE4 --> CE5["Process Spawn: std::process::Command"]
        CE5 --> CE6["Guard Check: src/core/guard.rs::never_worse()"]
        CE6 --> CE7["Persistence: src/core/tracking.rs"]
    end

    NL1 --> CE1
    NL2 --> CE1

    classDef default stroke:#000,stroke-width:2px,fill:none;
```
Sources: [src/main.rs:1-3](), [src/cmds/git/git_cmd.rs:1-15](), [src/core/runner.rs:1-30](), [src/core/guard.rs:1-20]()

### Diagram 2: Hook Interception & Rule Resolution
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Hook["Agent PreToolUse Hook Event"]
        NL_Config["User Configuration (config.toml)"]
    end

    subgraph "Code Entity Space"
        CE_HookCmd["Hook Subcommand: src/hooks/hook_cmd.rs"] --> CE_Decision["Decision Engine: src/hooks/decision.rs"]
        CE_Config["Config Loader: src/core/config.rs"] --> CE_Decision
        CE_Decision --> CE_Fish["Fish Script Check: src/discover/fish_script.rs"]
        CE_Decision --> CE_Perm["Permission Evaluator: src/hooks/permissions.rs"]
        CE_Perm --> CE_Registry["Rewrite Matcher: src/discover/registry.rs"]
    end

    NL_Hook --> CE_HookCmd
    NL_Config --> CE_Config

    classDef default stroke:#000,stroke-width:2px,fill:none;
```
Sources: [src/hooks/hook_cmd.rs:1-20](), [src/hooks/decision.rs:1-25](), [src/core/config.rs:1-35](), [src/discover/fish_script.rs:1-30](), [src/hooks/permissions.rs:1-20](), [src/discover/registry.rs:1-35]()