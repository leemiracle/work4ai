<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 1 Overview · fetched 2026-11-19 -->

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

