<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/next/CHANGELOG.md](docs/next/CHANGELOG.md)
- [docs/next/README.md](docs/next/README.md)
- [docs/next/website/src/content/docs/agent-skill.mdx](docs/next/website/src/content/docs/agent-skill.mdx)
- [docs/next/website/src/content/docs/index.mdx](docs/next/website/src/content/docs/index.mdx)
- [docs/next/website/src/content/docs/ja/agent-skill.mdx](docs/next/website/src/content/docs/ja/agent-skill.mdx)
- [docs/next/website/src/content/docs/ja/index.mdx](docs/next/website/src/content/docs/ja/index.mdx)
- [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx](docs/next/website/src/content/docs/zh-cn/agent-skill.mdx)
- [docs/next/website/src/content/docs/zh-cn/index.mdx](docs/next/website/src/content/docs/zh-cn/index.mdx)
- [tests/cli/surface.rs](tests/cli/surface.rs)

</details>



`herdr` is a terminal workspace manager and runtime designed specifically for AI coding agents [Cargo.toml:6-6](), [README.md:29-29](). It provides a persistent background environment where multiple coding agents can operate in parallel, allowing users to monitor their status at a glance and interact with them using both keyboard and mouse-driven interfaces [README.md:31-35]().

Unlike traditional terminal multiplexers, `herdr` maintains first-class awareness of agent lifecycles, offering a socket API and CLI that allows agents to programmatically control workspaces, spawn panes, prompt each other, and coordinate actions [README.md:33-33]().

Sources: [Cargo.toml:6-6](), [README.md:29-35]()

## Key Features

*   **Agent Observability**: Real-time status tracking (working, blocked, done, idle) for agents running inside terminal panes [README.md:32-32]().
*   **Persistent Sessions**: Background server architecture ensures sessions survive client detachment, network drops, or machine restarts [README.md:31-31]().
*   **Agent-Aware API & CLI**: Programmatic JSON-RPC socket API and CLI enabling agents to inspect state, split panes, and wait for blocked peers [README.md:33-33]().
*   **Hybrid Interaction**: Combines `tmux`-style prefix keybindings with first-class mouse support for clicking, dragging, and splitting panes [README.md:35-35]().
*   **Extensible Plugin Architecture**: Plugin system supporting custom pane behaviors, overlays, and workflow extensions [README.md:36-36]().
*   **Native Performance**: Built entirely in Rust as a single compiled binary without Electron dependencies [README.md:37-37]().

Sources: [README.md:31-37](), [Cargo.toml:23-49]()

## System Architecture

`herdr` operates on a client/server model implemented via asynchronous Rust. The server manages pseudo-terminal (`portable-pty`) lifecycles, terminal emulation (`ghostty-vt`), agent detection heuristics, and session state persistence, while the TUI client renders the user interface via `ratatui` [Cargo.toml:28-49](), [Cargo.toml:56-57]().

### Natural Language Space to Code Entity Space

The following diagrams map high-level system domains to their underlying implementation files and core data structures.

**Component Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AppOrchestration["AppOrchestration"]
        TerminalRuntime["TerminalRuntime"]
        Configuration["Configuration"]
    end

    subgraph "CodeEntitySpace"
        A1["src/app/mod.rs::App"]
        A2["src/app/state.rs::AppState"]
        B1["crates/ghostty-vt::GhosttyPaneTerminal"]
        B2["vendor/portable-pty::PtyPair"]
        C1["Cargo.toml::Config"]
        C2["src/config/model.rs::UpdateConfig"]
    end

    AppOrchestration --> A1
    AppOrchestration --> A2
    TerminalRuntime --> B1
    TerminalRuntime --> B2
    Configuration --> C1
    Configuration --> C2
```
Sources: [Cargo.toml:28-57](), [Cargo.toml:56-57]()

**Subsystem Data Flow Diagram**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PTYLayer["PTYLayer"]
        VTEmulation["VTEmulation"]
        UIrendering["UIrendering"]
    end

    subgraph "CodeEntitySpace"
        P1["vendor/portable-pty::native_pty_system"]
        P2["crates/ghostty-vt::VTStateMachine"]
        A1["src/app/mod.rs::App"]
        E1["ratatui::Terminal"]
        E2["src/ui.rs::compute_view_with_runtime_registry"]
    end

    PTYLayer --> P1
    P1 --> P2
    P2 --> A1
    A1 --> E2
    E2 --> E1
```
Sources: [Cargo.toml:39-41](), [Cargo.toml:56-57]()

## Detailed Guides

For deeper technical information, refer to the following child sections:

### Getting Started
Covers installation procedures across platforms (Homebrew, `mise`, Nix, curl script, and Windows PowerShell bootstrap), quick-start workflows, and first-run setup [README.md:42-56](). It also explains the configuration of stable versus preview update channels.

For details, see [Getting Started](#1.1).

### Core Concepts
Defines the fundamental structural abstractions: **Workspace**, **Tab**, **Pane**, **Agent**, and **Session**, detailing how they compose into hierarchical layouts [README.md:31-36](). It explains the client/server separation and persistent session lifecycle.

For details, see [Core Concepts](#1.2).

### Contributing and Development Workflow
Outlines the contributor workflow, including the usage of task runners, pull request gate validation rules, commit conventions, git worktree-based development, and pre-release audits [README.md:72-81]().

For details, see [Contributing and Development Workflow](#1.3).

---
Sources: [README.md:29-81](), [Cargo.toml:28-57]()

---

