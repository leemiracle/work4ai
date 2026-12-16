<!-- source: DeepWiki mcp.deepwiki.com · repo RightNow-AI/openfang · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/openfang-desktop/tauri.conf.json](crates/openfang-desktop/tauri.conf.json)
- [docs/getting-started.md](docs/getting-started.md)
- [public/assets/rightnow-logo.webp](public/assets/rightnow-logo.webp)

</details>



OpenFang is an **open-source Agent Operating System** built in Rust, designed to manage the complete lifecycle of autonomous AI agents. Unlike traditional chatbot frameworks, OpenFang provides a full orchestration layer for agents to run independently, on schedules, and across multiple messaging platforms. The system compiles to a single ~32MB binary and manages everything from spawning and configuration to execution, memory persistence, and inter-agent communication. [README.md:36-42]().

This page provides a high-level architectural introduction. For detailed information about specific subsystems, see:
- [Architecture](#2) — Workspace structure, kernel, and API server
- [Agent System](#3) — Lifecycle, execution modes, and configuration
- [LLM Integration](#4) — Provider support and driver architecture
- [Integrations and Extensions](#5) — Channel adapters, skills, and MCP
- [User Interfaces](#6) — CLI, Web Dashboard, and Desktop App
- [Configuration and Deployment](#7) — System setup and daemon management

**Sources:** [README.md:5-42](), [Cargo.toml:1-18]()

---

## System Purpose

OpenFang solves the problem of building and deploying autonomous agents that "actually work for you" rather than waiting for prompts. It provides:

1.  **Autonomous Agent Runtime** — Background execution loops for LLM agents, WASM modules, and Python scripts. [Cargo.toml:6](), [Cargo.toml:84-85]().
2.  **Hands System** — Pre-built autonomous capability packages (e.g., Lead Gen, Researcher, Browser) that run on schedules. [README.md:64-105](), [Cargo.toml:15]().
3.  **Persistent Memory** — SQLite-backed session storage with canonical cross-channel history. [Cargo.toml:5](), [Cargo.toml:58]().
4.  **Multi-Provider LLM Support** — Abstraction over 130+ models across 39+ providers (Anthropic, OpenAI, Groq, Ollama, etc.). [docs/getting-started.md:112-127]().
5.  **One-Binary Deployment** — A single Rust binary containing the kernel, API, and web dashboard. [README.md:42]().

**Sources:** [README.md:36-42](), [Cargo.toml:1-18](), [docs/getting-started.md:131-144]()

---

## Workspace Structure

OpenFang is organized as a Cargo workspace with 14 primary crates, each responsible for a distinct subsystem:

| Crate | Purpose |
| :--- | :--- |
| `openfang-kernel` | Central orchestrator and subsystem manager. [Cargo.toml:9](). |
| `openfang-runtime` | Execution environment, LLM drivers, and agent loops. [Cargo.toml:6](). |
| `openfang-api` | Axum-based HTTP server and WebSocket gateway. [Cargo.toml:8](). |
| `openfang-types` | Shared data structures (Manifests, Messages). [Cargo.toml:4](). |
| `openfang-memory` | Session storage and SQLite database management. [Cargo.toml:5](). |
| `openfang-cli` | Command-line interface and TUI. [Cargo.toml:10](). |
| `openfang-hands` | Autonomous capability package definitions. [Cargo.toml:15](). |
| `openfang-channels` | Adapters for Telegram, Discord, Slack, etc. [Cargo.toml:11](). |
| `openfang-desktop` | Tauri-based desktop application. [Cargo.toml:14](). |
| `openfang-wire` | Low-level communication protocols and serialization. [Cargo.toml:7](). |
| `openfang-skills` | Skill system and ClawHub marketplace integration. [Cargo.toml:13](). |

**Sources:** [Cargo.toml:1-18]()

---

## Core Architecture

The `OpenFangKernel` serves as the central "Operating System" kernel, coordinating subsystems for agent registration, scheduling, and resource management.

#### System Entity Map: Natural Language to Code

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRequest["'Spawn a researcher agent'"]
        ProviderConfig["'Use Anthropic for LLM'"]
        PersistentStorage["'Save chat history'"]
        ChannelInput["'Message from Telegram'"]
        DesktopApp["'Run as Desktop App'"]
    end

    subgraph "Code Entity Space"
        Kernel["OpenFangKernel<br/>(crates/openfang-kernel)"]
        Manifest["AgentManifest<br/>(crates/openfang-types)"]
        Driver["LlmDriver Trait<br/>(crates/openfang-runtime)"]
        Memory["MemorySubstrate<br/>(crates/openfang-memory)"]
        Channel["ChannelAdapter<br/>(crates/openfang-channels)"]
        Tauri["tauri.conf.json<br/>(crates/openfang-desktop)"]
    end

    UserRequest --> Kernel
    Kernel --> Manifest
    ProviderConfig --> Driver
    PersistentStorage --> Memory
    ChannelInput --> Channel
    Channel --> Kernel
    DesktopApp --> Tauri
```

**Sources:** [Cargo.toml:4-11](), [docs/getting-started.md:176-193](), [crates/openfang-desktop/tauri.conf.json:1-5]()

---

## Agent Execution Flow

When an agent is spawned or a message is sent, the system routes the request through the kernel to the runtime.

#### Request Processing Pipeline

```mermaid
sequenceDiagram
    participant CLI as "openfang-cli"
    participant API as "openfang-api (Axum)"
    participant Kernel as "OpenFangKernel"
    participant Runtime as "openfang-runtime"
    participant LLM as "LLM Provider (e.g. Anthropic)"

    CLI->>API: "POST /api/agents/{id}/message"
    API->>Kernel: "send_message(agent_id, content)"
    Kernel->>Runtime: "run_agent_loop(session, manifest)"
    Runtime->>LLM: "Chat Completion Request"
    LLM-->>Runtime: "Tool Call / Response"
    Runtime->>Kernel: "Update Session State"
    Kernel-->>API: "Stream Result"
    API-->>CLI: "Display Response"
```

**Sources:** [Cargo.toml:6-10](), [docs/getting-started.md:217-266]()

---

## Hands: Autonomous Capability Packages

The **Hands** system is OpenFang's core innovation for autonomy. Unlike standard agents that wait for user input, Hands are pre-configured packages designed to perform specific, long-running tasks on schedules. [README.md:64-68]().

- **Pre-configured**: Bundles `HAND.toml` (manifest), System Prompts, and `SKILL.md` (domain knowledge). [README.md:70-75]().
- **Scheduled**: Can be activated to run daily or on specific triggers (e.g., the `Lead` hand runs daily). [README.md:83]().
- **Safety**: Includes mandatory approval gates for sensitive actions like purchases (e.g., in the `Browser` hand). [README.md:88]().

For details, see [Hands: Autonomous Capability Packages](#1.1).

**Sources:** [README.md:64-89](), [Cargo.toml:15]()

---

## Getting Started Summary

OpenFang is designed for rapid deployment. A typical workflow involves:
1.  **Installation**: Via shell script, Cargo, or Desktop installer. [docs/getting-started.md:17-84]().
2.  **Initialization**: `openfang init` creates the `~/.openfang/` configuration directory. [docs/getting-started.md:97-110]().
3.  **Configuration**: Setting API keys for providers like Anthropic or OpenAI in `config.toml`. [docs/getting-started.md:112-144]().
4.  **Deployment**: `openfang start` launches the daemon and the Web Dashboard at `http://127.0.0.1:4200`. [docs/getting-started.md:272-290]().

**Sources:** [docs/getting-started.md:1-313](), [README.md:44-49]()

---

