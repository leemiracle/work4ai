<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/generate_star_history.py](.github/scripts/generate_star_history.py)
- [.github/workflows/update-star-history.yml](.github/workflows/update-star-history.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [OAUTH.md](OAUTH.md)
- [README.md](README.md)
- [changelog/index.json](changelog/index.json)
- [changelog/v0.81.3.json](changelog/v0.81.3.json)
- [changelog/v0.81.4.json](changelog/v0.81.4.json)
- [changelog/v0.81.5.json](changelog/v0.81.5.json)
- [changelog/v0.81.6.json](changelog/v0.81.6.json)
- [changelog/v0.81.7.json](changelog/v0.81.7.json)
- [changelog/v0.82.0.json](changelog/v0.82.0.json)
- [changelog/v0.83.0.json](changelog/v0.83.0.json)
- [changelog/v0.84.0.json](changelog/v0.84.0.json)
- [crates/jcode-app-core/Cargo.toml](crates/jcode-app-core/Cargo.toml)
- [crates/jcode-base/Cargo.toml](crates/jcode-base/Cargo.toml)
- [crates/jcode-base/src/lib.rs](crates/jcode-base/src/lib.rs)
- [crates/jcode-tui/Cargo.toml](crates/jcode-tui/Cargo.toml)
- [docs/images/star-history.svg](docs/images/star-history.svg)
- [scripts/bench_headless_memory.py](scripts/bench_headless_memory.py)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



`jcode` is a high-performance, native AI coding agent harness engineered for deep terminal integration, rapid rendering, and multi-model orchestration [README.md:11-13](), [Cargo.toml:1-5](). Implemented entirely in Rust, it supports interactive TUI sessions, headless background agent swarms, and non-interactive CLI workflows [src/lib.rs:11-24](), [src/main.rs:105-145]().

## Key Capabilities

*   **High Performance & Low Memory Footprint**: Optimized memory management via `jemalloc` and allocator tuning (`malloc_conf`), yielding low memory overhead (~32.9 MB baseline for an idle session) [README.md:76-78](), [src/main.rs:1-26]().
*   **Multi-Model Orchestration**: Native integration with Anthropic, OpenAI, Google Gemini, OpenRouter, and AWS Bedrock through direct API keys or OAuth subscription flows [Cargo.toml:53-67](), [OAUTH.md:1-24]().
*   **Rich Tool Ecosystem**: Over 30 built-in tools covering file manipulation (`read`, `write`, `edit`), structural search (`agentgrep`), shell execution (`bash`), web fetching, and browser automation [README.md:4](), [Cargo.lock:32-42]().
*   **Swarm Multi-Agent Coordination**: Autonomous collaboration across multiple agent sessions sharing repositories via `crates/jcode-swarm-core` [README.md:110-125](), [Cargo.toml:39-39]().
*   **Persistent Memory & Compaction**: Short-term token context budgeting (`crates/jcode-compaction-core`) and long-term vector embeddings (`crates/jcode-embedding`) [Cargo.toml:18-18](), [Cargo.toml:26-26]().

Sources: [README.md:11-98](), [Cargo.toml:1-67](), [src/lib.rs:11-24](), [src/main.rs:1-26]()

## Workspace Layout and Crate Architecture

The `jcode` project is structured as a Cargo workspace enforcing strict compile-isolation boundaries. It decouples foundational types, core business logic, presentation layers, and provider backends into dedicated modular crates [Cargo.toml:8-93]().

| Crate | Responsibility | Key Entities / Path |
| :--- | :--- | :--- |
| **`jcode-base`** | Downward-closed foundational layer: config, auth, session, memory, protocol, and base types. | `crates/jcode-base/src/lib.rs` [crates/jcode-base/src/lib.rs:1-112]() |
| **`jcode-app-core`** | Non-presentation business logic, server socket handling, agent turn loop, and tools. | `crates/jcode-app-core/Cargo.toml` [crates/jcode-app-core/Cargo.toml:1-15]() |
| **`jcode-tui`** | Terminal user interface presentation layer, ratatui widgets, and rendering pipelines. | `crates/jcode-tui/Cargo.toml` [crates/jcode-tui/Cargo.toml:1-19]() |
| **Provider Crates** | Specialized model backends (`jcode-provider-anthropic`, `jcode-provider-openai`, etc.). | `Cargo.toml` [Cargo.toml:53-67]() |

Title: "Workspace Compile-Isolation and Crate Layers"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept["Workspace & Compile Isolation"]
    end

    subgraph "Code Entity Space"
        Root["jcode Root Crate src/lib.rs"]
        TUI["jcode-tui crates/jcode-tui"]
        AppCore["jcode-app-core crates/jcode-app-core"]
        Base["jcode-base crates/jcode-base/src/lib.rs"]
        Providers["Provider Crates crates/jcode-provider-*"]

        Root -- "pub use jcode_tui::*" --> TUI
        TUI -- "depends on" --> AppCore
        AppCore -- "depends on" --> Base
        Base -- "depends on" --> Providers
    end

    Concept --> Root
```
Sources: [Cargo.toml:8-93](), [src/lib.rs:11-24](), [crates/jcode-base/src/lib.rs:1-112](), [crates/jcode-app-core/Cargo.toml:1-15]()

Title: "Intent to Agent Dispatch Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User TUI Input or CLI Command"]
    end

    subgraph "Code Entity Space"
        CliStartup["cli::startup::run src/lib.rs:31-33"]
        TuiApp["jcode_tui App crates/jcode-tui"]
        Server["Server handle_client crates/jcode-app-core"]
        AgentRuntime["Agent Runtime crates/jcode-agent-runtime"]

        CliStartup --> TuiApp
        TuiApp -- "Request::Message" --> Server
        Server -- "run_turn" --> AgentRuntime
    end

    UserIntent --> CliStartup
```
Sources: [src/lib.rs:29-33](), [Cargo.toml:8-93]()

## Child Sections and Detailed Guides

For deeper technical specifications, see the child pages:

*   **[Getting Started](#1.1)** — Installation (`install.sh`, PowerShell, Homebrew, source build), first-run setup, CLI modes (`tui`, `serve`, `connect`, `run`, `login`), setup hints, and hotkey integration.
*   **[Configuration Reference](#1.2)** — Complete reference for `~/.jcode/config.toml` and `jcode-config-types`: compaction modes, display options, safety policies, MCP entries, keybindings, lifecycle hooks, and environment overrides.
*   **[Workspace Crate Map](#1.3)** — Detailed guide to crate decomposition (`jcode-base`, `jcode-app-core`, `jcode-tui`, utility crates) and compile-isolation rules.

Sources: [Cargo.toml:8-93](), [README.md:1-47]()

---

