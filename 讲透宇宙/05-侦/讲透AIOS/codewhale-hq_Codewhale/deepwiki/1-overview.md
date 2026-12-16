<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.es-419.md](README.es-419.md)
- [README.id.md](README.id.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.ru.md](README.ru.md)
- [README.uk.md](README.uk.md)
- [README.vi.md](README.vi.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/agent/Cargo.toml](crates/agent/Cargo.toml)
- [crates/app-server/Cargo.toml](crates/app-server/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/config/Cargo.toml](crates/config/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/execpolicy/Cargo.toml](crates/execpolicy/Cargo.toml)
- [crates/hooks/Cargo.toml](crates/hooks/Cargo.toml)
- [crates/tools/Cargo.toml](crates/tools/Cargo.toml)
- [crates/tui/Cargo.toml](crates/tui/Cargo.toml)
- [crates/tui/src/lib.rs](crates/tui/src/lib.rs)
- [crates/tui/src/receipts.rs](crates/tui/src/receipts.rs)
- [crates/tui/src/receipts/tests.rs](crates/tui/src/receipts/tests.rs)
- [crates/tui/src/tools/review.rs](crates/tui/src/tools/review.rs)
- [crates/tui/src/tools/review_hunks.rs](crates/tui/src/tools/review_hunks.rs)
- [crates/tui/src/tools/review_pr.rs](crates/tui/src/tools/review_pr.rs)
- [crates/tui/src/tools/shell.rs](crates/tui/src/tools/shell.rs)
- [crates/tui/src/tools/shell/tests.rs](crates/tui/src/tools/shell/tests.rs)
- [crates/tui/src/tools/tasks.rs](crates/tui/src/tools/tasks.rs)
- [docs/RECEIPTS.md](docs/RECEIPTS.md)
- [npm/deepseek-tui/package.json](npm/deepseek-tui/package.json)

</details>



Codewhale is an open-source terminal coding agent designed to automate development tasks. It interacts with your repository, edits files, runs commands, and integrates with various LLM providers and local models. The agent operates within your terminal, providing an interactive Text User Interface (TUI) for managing tasks and reviewing its actions.

This page provides a high-level overview of Codewhale's architecture, repository layout, and core concepts. For detailed information on specific topics, refer to the linked child pages.

Sources:
- [README.md:8-14]()

## High-Level Architecture

Codewhale's architecture follows a layered approach, starting from the command-line interface (CLI) and progressing through the TUI to the core agent engine, which interacts with various providers and tools.

### Architecture Diagram

```mermaid
graph TD
    User["User (Natural Language)"] --> CLI["codewhale CLI (crates/cli)"]
    CLI --> TUI["Terminal UI (crates/tui)"]
    TUI --> Engine["Agent Engine (crates/tui/src/core)"]
    Engine --> Providers["LLM Providers (e.g., OpenAI, DeepSeek)"]
    Engine --> Tools["Tools (e.g., shell, file, git, web_search)"]
    Tools --> Workspace["Workspace (Files, Git)"]
    Providers --> LLM_Models["LLM Models"]

    subgraph "Codewhale System"
        CLI
        TUI
        Engine
        Providers
        Tools
    end

    subgraph "External Systems"
        Workspace
        LLM_Models
    end

    style CLI fill:#ace,stroke:#333,stroke-width:2px
    style TUI fill:#ace,stroke:#333,stroke-width:2px
    style Engine fill:#ace,stroke:#333,stroke-width:2px
    style Providers fill:#ace,stroke:#333,stroke-width:2px
    style Tools fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Codewhale High-Level Architecture**

Sources:
- [crates/cli/src/main.rs]()
- [crates/tui/src/lib.rs]()
- [crates/tui/src/core.rs]()
- [crates/tui/src/tools/shell.rs]()
- [crates/tui/src/llm_client.rs]()

### Component Breakdown

*   **CLI (`crates/cli`)**: The entry point for Codewhale. It handles command-line arguments, dispatches commands, and can run tasks non-interactively using `codewhale exec`.
    *   For details, see [CLI and Entrypoints](#2).
*   **Terminal UI (`crates/tui`)**: Provides an interactive full-screen terminal interface. It manages application state, renders views, handles user input, and displays agent activity.
    *   For details, see [Terminal UI (crates/tui/src/tui)](#3).
*   **Agent Engine (`crates/tui/src/core`)**: The core intelligence of Codewhale. It orchestrates the agent's turn loop, manages context, handles approvals, delegates to subagents, and utilizes various tools.
    *   For details, see [Agent Engine](#4).
*   **Providers**: Integrates with various Large Language Model (LLM) providers (e.g., Anthropic, OpenAI, DeepSeek) and local models (e.g., Ollama). It handles model selection, API key management, and communication with LLMs.
    *   For details, see [Providers, Models and Configuration](#7).
*   **Tools**: A collection of capabilities the agent can use to interact with the environment. This includes file system operations, shell command execution, Git operations, web search, and more.
    *   For details, see [Tools and Extensibility](#5).

## Repository Layout

The Codewhale repository is organized into several top-level directories, primarily `crates/`, `web/`, `pet/`, and `docs/`.

```mermaid
graph TD
    Repo["Codewhale Repository"]
    Repo --> Crates["crates/"]
    Repo --> Web["web/"]
    Repo --> Pet["pet/"]
    Repo --> Docs["docs/"]
    Repo --> OtherFiles["(README.md, Cargo.toml, etc.)"]

    subgraph "crates/"
        Cli["cli/"]
        Tui["tui/"]
        Agent["agent/"]
        Models["models/"]
        ToolsCrate["tools/"]
        Config["config/"]
        Runtime["runtime/"]
        AppServer["app-server/"]
        Workflow["workflow/"]
        Localization["localization/"]
        // ... many other crates
    end

    Crates --> Cli
    Crates --> Tui
    Crates --> Agent
    Crates --> Models
    Crates --> ToolsCrate
    Crates --> Config
    Crates --> Runtime
    Crates --> AppServer
    Crates --> Workflow
    Crates --> Localization
```
**Diagram: Codewhale Repository Structure**

Sources:
- [Cargo.toml:2-34]()

### Directory Breakdown

*   **`crates/`**: This directory contains the core Rust crates that make up the Codewhale application. Each subdirectory within `crates/` is a separate Rust package.
    *   **`crates/cli`**: The command-line interface executable. [crates/cli/Cargo.toml:1-9]()
    *   **`crates/tui`**: The main Text User Interface application and the agent engine. [crates/tui/Cargo.toml:1-8]()
    *   **`crates/agent`**: Core agent logic and abstractions.
    *   **`crates/models`**: Data structures for LLM requests, responses, and internal models.
    *   **`crates/tools`**: Definitions and implementations of the tools the agent uses.
    *   **`crates/config`**: Configuration management and parsing.
    *   **`crates/runtime`**: Shared runtime utilities and components.
    *   **`crates/app-server`**: The HTTP API server for integrations. [crates/app-server/Cargo.toml:1-8]()
    *   **`crates/workflow`**: Logic for defining and executing workflows.
    *   **`crates/localization`**: Internationalization resources.
    *   For a detailed map of all crates, see [Workspace and Crate Map](#1.2).
*   **`web/`**: Contains the source code for the Codewhale marketing website and documentation portal, built with Next.js.
    *   For details, see [Website, Docs and Localization](#10).
*   **`pet/`**: Houses the cross-platform companion application, which includes the animated whale pet mode.
    *   For details, see [Website, Docs and Localization](#10).
*   **`docs/`**: Contains documentation files, including installation guides, conceptual explanations, and feature descriptions.
    *   For details, see [Website, Docs and Localization](#10).
*   **Other top-level files**: Include `README.md`, `Cargo.toml` (workspace root), `LICENSE`, `CHANGELOG.md`, and `CONTRIBUTING.md`.

## Getting Started and Installation

Codewhale can be installed via various methods, including a shell script for macOS/Linux, `winget` for Windows, `npm`, and `cargo`. The installation process typically places the `codewhale` binary in your system's PATH. Upon first run, users are guided through setting up LLM providers and API keys.

For detailed installation instructions and first-run setup, see [Getting Started and Installation](#1.1).

Sources:
- [README.md:32-62]()

## Modes, Permissions, and Core Concepts

Codewhale operates with distinct modes and permission levels to control its behavior and access to your system.

*   **Modes**:
    *   **Plan**: Reads and searches the repository without making changes.
    *   **Work**: Edits files and runs commands.
    *   **Operate**: Treats your request as a goal and continues until verified or input is needed.
*   **Permissions**:
    *   **Ask**: Applies file edits without asking but prompts before non-read-only shell commands.
    *   **Auto-Review**: Uses rules and a reviewer model to approve routine actions and refuse high-risk ones.
    *   **Full Access**: Never asks for approval and disables Codewhale's sandbox.

Other core concepts include goals, receipts (audit trails of agent actions), and trust mechanisms.

For a comprehensive explanation of modes, permissions, and other core concepts, see [Modes, Permissions and Core Concepts](#1.3).

Sources:
- [README.md:96-104]()

---

