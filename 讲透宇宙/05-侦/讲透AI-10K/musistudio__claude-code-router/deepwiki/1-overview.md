<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/src/content/docs/en/configuration/overview.md](docs/src/content/docs/en/configuration/overview.md)
- [docs/src/content/docs/en/index.md](docs/src/content/docs/en/index.md)
- [docs/src/content/docs/zh/configuration/overview.md](docs/src/content/docs/zh/configuration/overview.md)
- [docs/src/content/docs/zh/index.md](docs/src/content/docs/zh/index.md)
- [docs/src/pages/configuration.astro](docs/src/pages/configuration.astro)
- [docs/src/pages/en/configuration.astro](docs/src/pages/en/configuration.astro)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Claude Code Router (CCR) is a local model gateway and control plane designed to route AI agent requests from coding tools like **Claude Code**, **Codex**, **Grok CLI**, **Kimi CLI**, **Kilo Code**, **OpenCode**, **Pi**, **ZCode**, and **WorkBuddy** to a variety of upstream LLM providers [README.md:39-40](). It acts as a unified bridge, allowing users to leverage diverse models (OpenAI, Anthropic, Gemini, OpenRouter, DeepSeek, Moonshot, etc.) through a single local endpoint while providing advanced features such as routing rules, cost tracking, token accounting, and model fusion [README.md:39-72]().

The project is structured as a monorepo containing core services, a CLI runner, an Electron desktop shell, and a React web management UI [package.json:23-25](), offering both a headless daemon capability via `ccr` and a full desktop application experience with SQLite persistence [README.md:44-44](), [package.json:81-81]().

For detailed information about specific subsystems, see [System Architecture](#1.1) for the high-level design, [Key Features](#1.2) for a breakdown of capabilities, and [Monorepo Structure](#1.3) for the repository layout.

Sources: [README.md:39-72](), [package.json:23-25]()

## Purpose and Key Shift

The primary purpose of CCR is to decouple AI agents from specific provider backends. Instead of configuring every client separately, users point their coding tools to a local CCR endpoint, establishing a stable target while managing provider credentials, routing policies, and fallback chains centrally [README.md:60-68](). 

The architecture encompasses several key design principles:
- **Unified Local Gateway**: Exposes standard OpenAI, Anthropic, and Gemini compatible APIs locally, translating protocols dynamically for upstream providers [README.md:72-72]().
- **Multi-Client Support**: Seamlessly coordinates traffic from diverse agent tools [README.md:39-40]() into organized request logs and performance metrics [README.md:70-70]().
- **Desktop & Headless Modes**: Operates either as an Electron desktop shell (`packages/electron`) [package.json:22-22]() or a headless service via `@claude-code-router/core` and `@musistudio/claude-code-router` [packages/core/package.json:6-8](), [packages/cli/package.json:21-24]().

Sources: [README.md:39-72](), [package.json:22-25](), [packages/core/package.json:6-8]()

## System Context

The following diagram illustrates how CCR bridges the "Natural Language Space" (agent tool clients) to the "Code Entity Space" (internal gateway services, IPC channels, and SQLite persistence stores).

**Diagram: System Context and Data Flow**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [ClaudeCodeCLI]
        [CodexCLI]
        [OpenCodeApp]
    end
    
    subgraph "CodeEntitySpace"
        subgraph "DesktopApp"
            Renderer["React UI packages/ui/"]
            MainProcess["Electron Main packages/electron/dist/main/main.js"]
            
            subgraph "GatewayServices"
                GatewayService["GatewayService packages/core/dist/main/server.js"]
                ProxyService["ProxyService"]
                ToolHub["ToolHub"]
            end
            
            subgraph "PersistenceStores"
                ConfigStore["AppConfig Store"]
                RequestLogStore["RequestLogStore"]
                ApiKeyStore["ApiKeyStore"]
            end
        end
    end
    
    subgraph "ExternalProviders"
        Anthropic["Anthropic API"]
        OpenAI["OpenAI API"]
        DeepSeek["DeepSeek API"]
    end
    
    [ClaudeCodeCLI] -->|"localhost:8080"| GatewayService
    [CodexCLI] -->|"localhost:8080"| GatewayService
    [OpenCodeApp] -->|"localhost:8080"| GatewayService
    
    GatewayService -->|"reads/writes"| ConfigStore
    GatewayService -->|"logs to"| RequestLogStore
    GatewayService -->|"authorizes"| ApiKeyStore
    
    GatewayService -->|"dispatches"| Anthropic
    GatewayService -->|"dispatches"| OpenAI
    GatewayService -->|"dispatches"| DeepSeek
    
    Renderer -->|"IPC_CHANNELS"| MainProcess
    MainProcess -->|"orchestrates"| GatewayService
    MainProcess -->|"controls"| ProxyService
```

Sources: [README.md:62-66](), [package.json:22-25](), [packages/core/package.json:6-8]()

## High-Level Architecture

CCR is organized into modular packages within a monorepo workspace [package.json:23-25](). The core gateway package handles HTTP routing, protocol normalization, and upstream dispatch, while the Electron and CLI packages manage user interfaces and process supervision.

**Diagram: Monorepo Package and Runtime Supervision**

```mermaid
graph LR
    subgraph "RuntimeShell"
        CLI["@musistudio/claude-code-router packages/cli/"]
        Electron["@claude-code-router/electron packages/electron/"]
    end

    subgraph "CoreAndUI"
        Core["@claude-code-router/core packages/core/"]
        UI["@claude-code-router/ui packages/ui/"]
    end

    CLI -->|"spawns"| Core
    Electron -->|"orchestrates"| Core
    Electron -->|"renders"| UI
    UI -->|"RPC/IPC"| Electron
```

| Package / Module | Role | Key Code Entities |
| :--- | :--- | :--- |
| **`@claude-code-router/core`** | Gateway server, protocol translation, routing rules, and storage. | `packages/core/` [packages/core/package.json:2-6]() |
| **`@musistudio/claude-code-router`** | CLI runner, background daemon, and management utilities. | `packages/cli/` [packages/cli/package.json:2-5]() |
| **`@claude-code-router/electron`** | Desktop window management, tray controller, and IPC bridge. | `packages/electron/` [packages/electron/package.json:2-6]() |
| **`@claude-code-router/ui`** | React management dashboard, widgets, logs, and settings panels. | `packages/ui/` [packages/ui/package.json:2-5]() |

Sources: [package.json:23-25](), [packages/core/package.json:2-6](), [packages/cli/package.json:2-5](), [packages/electron/package.json:2-6](), [packages/ui/package.json:2-5]()

## Reading Guide

To navigate the technical documentation and explore specific subsystems in depth, refer to the following child pages:

- **[System Architecture](#1.1)** — Covers the high-level architecture, including `@claude-code-router/core` gateway services, CLI runner, Electron shell, React UI, SQLite persistence, and how agent tools connect to the local gateway endpoint.
- **[Key Features](#1.2)** — Details multi-provider support, routing rules, agent profiles, Fusion models, ToolHub, proxy mode, bot/IM relay, tray integration, observability, and credential pools.
- **[Monorepo Structure](#1.3)** — Outlines the repository layout across `packages/core`, `packages/cli`, `packages/electron`, and `packages/ui`, along with build scripts, docs site, and test suites.

Sources: [README.md:57-72](), [package.json:23-25]()

---

