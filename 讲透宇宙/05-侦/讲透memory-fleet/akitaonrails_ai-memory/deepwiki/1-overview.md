<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/ai-memory-cli/Cargo.toml](crates/ai-memory-cli/Cargo.toml)
- [crates/ai-memory-cli/src/cli.rs](crates/ai-memory-cli/src/cli.rs)
- [crates/ai-memory-cli/src/commands/install_hooks.rs](crates/ai-memory-cli/src/commands/install_hooks.rs)
- [crates/ai-memory-cli/src/commands/install_mcp.rs](crates/ai-memory-cli/src/commands/install_mcp.rs)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)
- [crates/ai-memory-cli/src/commands/setup_agent.rs](crates/ai-memory-cli/src/commands/setup_agent.rs)
- [crates/ai-memory-cli/src/commands/uninstall.rs](crates/ai-memory-cli/src/commands/uninstall.rs)
- [crates/ai-memory-cli/src/config.rs](crates/ai-memory-cli/src/config.rs)
- [crates/ai-memory-cli/templates/config.default.toml](crates/ai-memory-cli/templates/config.default.toml)
- [crates/ai-memory-core/src/routing_snippet.rs](crates/ai-memory-core/src/routing_snippet.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/config-properties.md](docs/config-properties.md)
- [docs/install.md](docs/install.md)
- [docs/mcp-install.md](docs/mcp-install.md)
- [docs/support-matrix.md](docs/support-matrix.md)
- [docs/usage.md](docs/usage.md)

</details>



`ai-memory` is a single-binary Rust application designed to provide long-term, cross-agent memory for AI coding tools [docs/ARCHITECTURE.md:9-11](). It eliminates context loss when switching between different AI agents (such as moving from Claude Code to OpenAI Codex or OpenCode) or starting fresh sessions [README.md:8-11](). By capturing lifecycle events—prompts, tool calls, and session boundaries—automatically, `ai-memory` maintains a versioned Markdown wiki backed by a derived SQLite index [README.md:39-44]().

For installation instructions, see [Getting Started & Installation](#1.1). For configuration options, see [Configuration Reference](#1.2). For historical background and research notes, see [Design Rationale & Research Notes](#1.3).

Sources: [README.md:8-44](), [docs/ARCHITECTURE.md:9-11]()

---

## Key Concepts

The system bridges raw agent activity and structured knowledge through several key pillars:

| Concept | Description |
|---|---|
| **Zero-Friction Capture** | Lifecycle hook scripts record agent actions automatically without manual `write_note` commands [README.md:54-55](). |
| **Markdown-in-Git Wiki** | The source of truth is a Git-versioned collection of `.md` files, ensuring human readability, portability, and inspectability [README.md:52-54](). |
| **Derived SQLite Index** | A SQLite database indexes the wiki via FTS5 and vector embeddings for fast hybrid retrieval [docs/ARCHITECTURE.md:19-22](). |
| **Agent Handoffs** | Session-end hooks synthesize "where you left off" handoff batons, enabling seamless cross-harness continuation [README.md:56-58](). |
| **Zero-LLM Default** | Core capture, search, handoffs, and basic deduplication require zero API keys and run entirely locally [README.md:52-54](). |

Sources: [README.md:52-67](), [docs/ARCHITECTURE.md:19-22]()

---

## Cargo Workspace Crate Topology

The `ai-memory` codebase is organized as a Cargo workspace with distinct crates separating core types, storage, wiki management, MCP protocol handling, hook ingestion, LLM integrations, and the CLI binary interface [Cargo.toml:3-13]().

---
title: "Cargo Workspace Crate Topology"
---
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Thin Client"]
        MCP["MCP Server & Tools"]
        Hooks["Lifecycle Hook Ingestion"]
        Store["SQLite Storage Layer"]
        Wiki["Markdown Wiki Layer"]
        LLM["LLM & Embedder Providers"]
    end

    subgraph "Code Entity Space"
        C_CLI["ai-memory-cli (crates/ai-memory-cli)"]
        C_MCP["ai-memory-mcp (crates/ai-memory-mcp)"]
        C_HOOKS["ai-memory-hooks (crates/ai-memory-hooks)"]
        C_STORE["ai-memory-store (crates/ai-memory-store)"]
        C_WIKI["ai-memory-wiki (crates/ai-memory-wiki)"]
        C_LLM["ai-memory-llm (crates/ai-memory-llm)"]
    end

    CLI --> C_CLI
    MCP --> C_MCP
    Hooks --> C_HOOKS
    Store --> C_STORE
    Wiki --> C_WIKI
    LLM --> C_LLM
```
Sources: [Cargo.toml:3-13](), [CHANGELOG.md:12-21]()

---

## Subsystems & Architecture Data Flow

The architecture employs a single-writer actor model (`WriterHandle`) to ensure synchronization between filesystem mutations (`git2` wiki commits) and derived SQLite indices (`rusqlite`) [docs/ARCHITECTURE.md:27-31]().

---
title: "Subsystems & Architecture Data Flow"
---
```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Coding Agent"]
        User["Human Operator"]
    end

    subgraph "Code Entity Space"
        Router["Axum Hook Router (crates/ai-memory-hooks/src/router.rs)"]
        Server["MCP Server Handler (crates/ai-memory-mcp/src/server.rs)"]
        Writer["WriterHandle Actor (crates/ai-memory-store/src/writer.rs)"]
        DB["SQLite Storage (memory.sqlite)"]
        WikiStore["Markdown Wiki (crates/ai-memory-wiki)"]
    end

    Agent -- "POST /hook" --> Router
    Agent -- "MCP Tool Calls" --> Server
    User -- "CLI Commands" --> Router
    Router -- "WriteCmd / Observation" --> Writer
    Server -- "Query / Read" --> Writer
    Writer -- "SQL Transactions" --> DB
    Writer -- "Atomic File Writes" --> WikiStore
```
Sources: [Cargo.toml:46-165](), [docs/ARCHITECTURE.md:27-31]()

---

## Child Pages

- **Getting Started & Installation (#1.1)** — Step-by-step guide for new users: installing the binary (Docker, native, AUR, Nix), running the server, creating the `.ai-memory.toml` marker, and verifying with status/search.
- **Configuration Reference (#1.2)** — Reference for `config.toml`, `AI_MEMORY_*` environment variables, `RuntimeEnv`, `DecaySettings`, `MaintenanceSettings`, `DreamSettings`, `AuthSettings`, and the `figment` layered configuration system.
- **Design Rationale & Research Notes (#1.3)** — Summarizes architectural design decisions, roadmap notes, and research documents explaining why the markdown-in-git + SQLite design and memory-tier model were chosen.

Sources: [CHANGELOG.md:1-110](), [Cargo.toml:1-167](), [README.md:1-152](), [docs/install.md:1-50](), [docs/ARCHITECTURE.md:1-117]()

---

