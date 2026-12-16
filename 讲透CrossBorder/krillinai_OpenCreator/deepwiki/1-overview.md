<!-- source: DeepWiki mcp.deepwiki.com · repo krillinai/OpenCreator · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ar/README.md](docs/ar/README.md)
- [docs/de/README.md](docs/de/README.md)
- [docs/es/README.md](docs/es/README.md)
- [docs/fr/README.md](docs/fr/README.md)
- [docs/id/README.md](docs/id/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/pt/README.md](docs/pt/README.md)
- [docs/ru/README.md](docs/ru/README.md)
- [docs/zh/README.md](docs/zh/README.md)

</details>



OpenCreator (formerly KrillinAI) is a local-first AI creator workspace built on top of Codex CLI [README.md:1-14, README.md:32-35]. It integrates visual content creation tools, reusable agent skills, and natural language agent workflows into a unified desktop and web environment [README.md:9-12]. 

The system architecture combines a React Single Page Application (SPA), a Fastify local runtime daemon, an Electron desktop host, and a Go-based media processing runtime [README.md:32-42]. This page provides a high-level summary of the monorepo layout, system components, and links to detailed child pages.

For setup instructions and development commands, see [Getting Started & Development Workflow](#1.1). For runtime state machines and security boundaries, see [System Architecture & Data Flow](#1.2). For multilingual guides and documentation assets, see [Documentation & Localization](#1.3).

---

## 1. Core Monorepo Subsystems & Layout

OpenCreator is organized as a monorepo containing frontend applications, background daemons, native desktop shells, high-performance media binaries, and shared protocol packages.

```mermaid
graph TD
    subgraph "Frontend & Host"
        Web["React SPA (apps/web)"]
        Desktop["Electron Host (apps/desktop)"]
    end
    subgraph "Backend Services"
        Daemon["Fastify Daemon (apps/daemon)"]
        GoRuntime["Go Media Service (runtime/krillinai)"]
    end
    subgraph "Shared Ecosystem"
        Protocol["Shared Protocol (@opencreator/protocol)"]
        Skills["Agent Skills (skills/)"]
    end

    Desktop --> Web
    Web -->|"HTTP / SSE / Runtime API"| Daemon
    Daemon -->|"CLI / Subprocess"| GoRuntime
    Daemon -->|"Agent Loop"| CodexCLI["Codex CLI Engine"]
    Web -.- Protocol
    Daemon -.- Protocol
```
*Figure 1: High-level monorepo subsystem relationships.*

Sources: [README.md:32-42]

---

## 2. Subsystem Architecture & Code Entity Mapping

To bridge natural language creator prompts and visual workspace actions down to underlying code implementation, the following diagram maps user-facing concepts to specific code modules and entry points across the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["Agent Conversation"]
        NL2["Visual Creator Workspace"]
        NL3["Media Subtitles & TTS"]
    end

    subgraph "Code Entity Space"
        CE1["apps/daemon/src/routes/runs.ts"]
        CE2["apps/web/src/pages/DashboardPage.tsx"]
        CE3["runtime/krillinai/internal/cli"]
    end

    NL1 -->|Dispatches Run| CE1
    NL2 -->|Renders UI| CE2
    NL3 -->|Executes Pipeline| CE3
```
*Title: Natural Language Space to Code Entity Space Mapping*

Sources: [README.md:32-42]

---

## 3. Dual-Mode Workspace and State Machine Mapping

OpenCreator synchronizes visual tools and agent loops via a shared execution state machine and SQLite persistence layer. User interactions map directly to backend run lifecycles and thread management routines.

```mermaid
graph TD
    subgraph "Workspace Action"
        W1["User Modification"]
    end

    subgraph "State Machine & Runtime"
        SM1["apps/daemon/src/services/threadManager.ts"]
        SM2["apps/daemon/src/services/scheduler.ts"]
    end

    subgraph "Persistence"
        DB["SQLite Storage Repositories"]
    end

    W1 -->|Trigger| SM1
    SM1 -->|Schedule Run| SM2
    SM2 -->|Persist Snapshot| DB
```
*Title: Dual-Mode Execution State Machine to Storage Entities*

Sources: [README.md:36-41]

---

## Child Pages

- [Getting Started & Development Workflow](#1.1) — pnpm workspace setup, development scripts (`web:dev`, `daemon:dev`, `desktop:dev`), environment variables (`OPENCREATOR_DATA_DIR`, `CODEX_HOME`), `.runtime` layout, and Vite configuration.
- [System Architecture & Data Flow](#1.2) — Dual-mode workspace/agent state machine, collaboration core, Server-Sent Events (SSE) + Runtime API, SQLite persistence, and loopback + bearer token security boundaries.
- [Documentation & Localization](#1.3) — `docs/` directory structure, multilingual README files, plans, specifications, operations runbooks, performance reports, and media asset directories.

Sources: [README.md:18-26]

---

