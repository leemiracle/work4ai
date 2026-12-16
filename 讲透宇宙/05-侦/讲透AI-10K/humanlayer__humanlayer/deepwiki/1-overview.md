<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



HumanLayer (codename RIPTIDE) is a monorepo containing a comprehensive platform for running coding agents (Claude Code, Codex, OpenCode, Pi) on user machines while enabling teams to steer them from a centralized workspace via tasks, sessions, plans, and reviews [README.md:1-4](). The repository integrates desktop applications, web interfaces, background daemons, and cloud synchronization engines into a cohesive ecosystem [README.md:3-23]().

This document provides a high-level summary of the monorepo organization, core concepts, system architecture, and setup procedures. For detailed explorations, refer to the designated child pages.

### HumanLayer RIPTIDE Monorepo Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["Team Steering & Oversight"]
        Agents["Coding Agents (Claude Code, Codex, OpenCode, Pi)"]
    end

    subgraph "Code Entity Space - apps/"
        UI["riptide-ui / riptide-cloud<br/>apps/riptide-ui/"]
        API["riptide-api<br/>apps/riptide-api/"]
        Daemon["riptide-daemon<br/>apps/riptide-daemon/"]
        Proxy["riptide-electric-proxy<br/>apps/riptide-electric-proxy/"]
    end

    subgraph "Code Entity Space - contracts/ & packages/"
        APIContract["riptide-api-contract<br/>contracts/riptide-api-contract/"]
        DBPkg["packages/db<br/>packages/db/"]
        SyncPkg["packages/sync<br/>packages/sync/"]
    end

    User -->|Steers via UI| UI
    UI -->|oRPC / TanStack DB| API
    API -->|Postgres Sync via Electric| Proxy
    Proxy -->|Syncs state| Daemon
    Daemon -->|Spawns agent runtime| Agents
    API --- APIContract
    API --- DBPkg
    Daemon --- DBPkg
```

Sources: [README.md:1-24](), [AGENTS.md:5-35]()

---

## 1.1. Key Concepts

The domain model revolves around structured agent execution and human oversight. Key primitives include tasks, sessions, artifacts, approvals, hosts, daemons, projects/workspaces, worktrees, and the Research-Plan-Implement (RPI) workflow [README.md:1-20](). 

For a complete breakdown of the domain model and human-in-the-loop oversight mechanisms, see [Key Concepts](#1.1).

Sources: [README.md:1-20](), [AGENTS.md:13-22]()

---

## 1.2. System Architecture

The end-to-end architecture connects `apps/riptide-ui` (web and desktop shells via Electron and Tauri), `apps/riptide-api` (built with oRPC and Hono), `apps/riptide-daemon` running on each host, Electric SQL synchronization via `apps/riptide-electric-proxy`, and a Postgres database managed with Drizzle ORM [README.md:9-16]().

For detailed service topologies and communication flows, see [System Architecture](#1.2).

### Monorepo Layout and Data Flow

```mermaid
graph LR
    subgraph "Workspaces"
        Apps["apps/<br/>riptide-ui, riptide-daemon, riptide-api"]
        Contracts["contracts/<br/>riptide-api-contract, riptide-electron-rpc"]
        Packages["packages/<br/>db, sync, ai, ui, logger, test-fixtures"]
    end

    Apps --> Contracts
    Apps --> Packages
```

Sources: [README.md:9-24](), [AGENTS.md:5-35]()

---

## 1.3. Getting Started

Local development requires [Bun](https://bun.sh) and Docker, with optional Rust support for building `apps/riptide-native` [README.md:27-30](). Standard initialization involves running `bun install`, copying `.env.example` to `.env`, and executing typechecks and tests [README.md:30-34](). The `apps/devstack` tool orchestrates running the entire local stack per worktree [README.md:21]().

For step-by-step setup instructions and quality check commands, see [Getting Started](#1.3).

Sources: [README.md:25-37](), [AGENTS.md:36-88]()

---

## 1.4. Monorepo Layout and Tooling

Managed via Turborepo and Bun workspaces, the repository is partitioned into `apps/`, `packages/`, `contracts/`, and `tools/` [README.md:5-24](). Code quality is governed by `oxlint` and `oxfmt` configurations, alongside shared TypeScript and Vitest packages [AGENTS.md:47-53]().

For complete details on workspace scripts, lint rules, and configuration packages, see [Monorepo Layout and Tooling](#1.4).

Sources: [README.md:5-24](), [AGENTS.md:5-35]()

---

