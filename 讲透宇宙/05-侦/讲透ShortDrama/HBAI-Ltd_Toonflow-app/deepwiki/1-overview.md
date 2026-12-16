<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/debug.yml
- README.md
- apps/desktop/scripts/build.ts
- apps/desktop/scripts/macXcrun.ts
- apps/server/src/router.ts
- bun.lock
- docs/readme/readmeAr.md
- docs/readme/readmeBn.md
- docs/readme/readmeEn.md
- docs/readme/readmeFa.md
- electrobun.config.ts
- package.json
- packages/nodeScaffold/package.json
- packages/nodeScaffold/readme.md
- packages/nodeScaffold/src/runtime.ts
- packages/toolScaffold/readme.md

</details>



Toonflow is an open-source AI short-drama, manga, and short-video creation platform [README.md:51](). It is built as a Bun monorepo, integrating an Electrobun desktop shell, Android and HarmonyOS mobile builds, a Vue 3 web UI featuring an infinite canvas, and an Express/Bun server hosting an advanced AI agent runtime [README.md:95-97](), [electrobun.config.ts:13-15](), [apps/server/src/router.ts:132-141](). The platform relies on an extensive plugin architecture supporting nodes, tools, skills, providers, and file extensions [electrobun.config.ts:27-38]().

This page introduces Toonflow's high-level architecture and core components. Detailed explanations, setup instructions, and deeper technical breakdowns are delegated to the child pages linked throughout.

## Purpose and Scope

Toonflow streamlines the creation of short-form visual narratives by combining multi-model AI orchestration with interactive canvas workflows. It allows creators to write scripts, execute complex media pipelines, manage files, and generate video/audio assets within a unified environment.

Because this is a parent page, it summarizes the broader system layout and design. For comprehensive technical guides, refer to the child pages:
- [Monorepo & Package Layout](#1.1)
- [Technology Stack](#1.2)
- [Getting Started](#1.3)

Sources: [README.md:51](), [README.md:95-97]()

## Monorepo Structure and Package Layout

Toonflow uses Bun Workspaces to manage a multi-package repository structure [bun.lock:4-156](). The codebase separates applications (`apps/`) from reusable libraries and plugins (`packages/`), along with platform compatibility modules (`compat/`) [electrobun.config.ts:13-38](), [apps/desktop/scripts/build.ts:15-65]().

For a complete map of the directory layout, package naming conventions (`@toonflow/*`), and build scripts, see [Monorepo & Package Layout](#1.1).

Sources: [electrobun.config.ts:13-38](), [bun.lock:4-156]()

## Technology Stack

The platform is built on modern high-performance runtimes and frameworks, leveraging Bun [README.md:95]() for server execution and script tooling, Electrobun [README.md:97]() for desktop packaging, Vue 3 [README.md:96]() with Vue Flow and Element Plus/TDesign for the web interface, Express [bun.lock:64]() for HTTP routing, and Zod [bun.lock:69]() for schema validation. AI agent orchestration is powered by the `pi-coding-agent` SDK [bun.lock:48](), while persistence is handled via `conf` [bun.lock:62]() and local JSONL session files.

For a comprehensive breakdown of core libraries, wrappers, and runtime dependencies, see [Technology Stack](#1.2).

Sources: [README.md:95-98](), [bun.lock:48-69]()

## Core Architecture

Toonflow's architecture decouples the presentation layer from the execution backend, enabling seamless cross-platform deployment as a desktop app, mobile application, or remote web server.

### High-Level System Architecture

```mermaid
graph TD
    User["User Interaction"]
    DesktopApp["Electrobun Desktop Shell apps/desktop/src/index.ts"]
    WebApp["Vue 3 Web UI apps/web"]
    BunExpressServer["Bun Express Server apps/server/src/core.ts"]
    AgentRuntime["AI Agent Runtime pi-coding-agent"]
    PluginEcosystem["Plugin Ecosystem packages/"]

    User --> DesktopApp
    User --> WebApp
    DesktopApp -- "Embeds view" --> WebApp
    DesktopApp -- "Spawns" --> BunExpressServer
    WebApp -- "HTTP/SSE /api/*" --> BunExpressServer
    BunExpressServer -- "Hosts" --> AgentRuntime
    BunExpressServer -- "Manages" --> PluginEcosystem
    AgentRuntime -- "Executes" --> PluginEcosystem
    PluginEcosystem -- "Extends UI" --> WebApp
    PluginEcosystem -- "Extends Server" --> BunExpressServer

    subgraph "Plugin Types"
        Nodes["Nodes packages/nodes"]
        Tools["Tools packages/tools"]
        Skills["Skills packages/skills"]
        Providers["Providers packages/providers"]
        Ext["Extensions packages/ext"]
    end

    PluginEcosystem --> Nodes
    PluginEcosystem --> Tools
    PluginEcosystem --> Skills
    PluginEcosystem --> Providers
    PluginEcosystem --> Ext
```

Sources: [electrobun.config.ts:13-38](), [apps/desktop/scripts/build.ts:31-72](), [apps/server/src/router.ts:132-147]()

### Bridging Natural Language and Code Entities

Toonflow connects user-facing concepts (such as canvas nodes, tools, and skills) directly to underlying code packages and routing entities in the monorepo.

#### Plugin Ecosystem Mapping

```mermaid
graph TD
    NL_PluginConcept["Natural Language: 'Plugin System'"]
    CE_PluginPackages["Code Entity: packages/"]

    NL_NodeConcept["Natural Language: 'Canvas Nodes'"]
    CE_NodeScaffold["Code Entity: packages/nodeScaffold"]
    CE_Nodes["Code Entity: packages/nodes/*"]

    NL_ToolConcept["Natural Language: 'Agent Tools'"]
    CE_ToolScaffold["Code Entity: packages/toolScaffold"]
    CE_Tools["Code Entity: packages/tools/*"]

    NL_SkillConcept["Natural Language: 'Markdown Skills'"]
    CE_Skills["Code Entity: packages/skills/*"]

    NL_ProviderConcept["Natural Language: 'AI Providers'"]
    CE_Providers["Code Entity: packages/providers"]
    CE_ProviderUtils["Code Entity: apps/server/src/utils/ai"]

    NL_ExtConcept["Natural Language: 'File Extensions'"]
    CE_Ext["Code Entity: packages/ext/*"]

    NL_PluginConcept --> CE_PluginPackages
    CE_PluginPackages --> NL_NodeConcept
    CE_PluginPackages --> NL_ToolConcept
    CE_PluginPackages --> NL_SkillConcept
    CE_PluginPackages --> NL_ProviderConcept
    CE_PluginPackages --> NL_ExtConcept

    NL_NodeConcept --> CE_NodeScaffold
    NL_NodeConcept --> CE_Nodes

    NL_ToolConcept --> CE_ToolScaffold
    NL_ToolConcept --> CE_Tools

    NL_SkillConcept --> CE_Skills

    NL_ProviderConcept --> CE_Providers
    NL_ProviderConcept --> CE_ProviderUtils

    NL_ExtConcept --> CE_Ext

    subgraph "Server API Integration"
        ServerRouter["Code Entity: apps/server/src/router.ts"]
    end

    CE_PluginPackages -- "Loaded via" --> ServerRouter
```

Sources: [apps/server/src/router.ts:1-147](), [packages/nodeScaffold/readme.md:1-25]()

## Getting Started

Setting up Toonflow for development or production use requires installing Bun, running workspace installations, and executing the development build tasks. Configuration keys (such as TF-Router API keys) and local environment variables control external model access and data storage directories (`TOONFLOW_DATA_DIR`).

For detailed prerequisites, command-line instructions, and initial workspace navigation, see [Getting Started](#1.3).

Sources: [apps/desktop/scripts/build.ts:1-21](), [.github/workflows/debug.yml:87-160]()

---

