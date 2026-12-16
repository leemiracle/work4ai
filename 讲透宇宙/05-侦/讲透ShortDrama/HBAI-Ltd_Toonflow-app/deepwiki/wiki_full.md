# Page: Overview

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

# Page: Monorepo & Package Layout

# Monorepo & Package Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- AGENTS.md
- apps/server/scripts/build.ts
- apps/server/src/router.ts
- bun.lock
- package.json
- packages/nodeScaffold/package.json
- packages/nodeScaffold/readme.md
- packages/nodeScaffold/src/runtime.ts
- packages/providers/index.ts
- packages/providers/package.json
- packages/toolScaffold/readme.md

</details>



This page maps the repository structure of the Toonflow application, detailing the organization of applications under `apps/`, shared packages under `packages/`, and supporting directories (`compat/`, `docs/`, `patches/`). It explains how Bun Workspaces coordinate dependencies and outlines the `@toonflow/*` package naming convention.

---

## Bun Workspaces & Package Naming

Toonflow is structured as a Bun monorepo managed via Bun Workspaces [package.json:16-27](). The root `package.json` defines workspace globs that encompass application shells, shared libraries, plugin scaffolds, and concrete plugin implementations:

```json
  "workspaces": [
    "apps/*",
    "packages/*",
    "packages/nodes/*",
    "packages/tools/*",
    "packages/teams/*",
    "packages/ext/*"
  ]
```

All internal packages and applications use the `@toonflow/*` scoped naming convention (e.g., `@toonflow/server`, `@toonflow/web`, `@toonflow/nodes-scaffold`, `@toonflow/tools-scaffold`, `@toonflow/providers`, `@toonflow/ffmpeg`, `@toonflow/i18n`, `@toonflow/mcp`, `@toonflow/file`). This guarantees strict module resolution boundaries within the workspace, allowing packages to reference each other efficiently via `workspace:*` specifiers in their respective `package.json` files [bun.lock:1-206]().

### Repository Topology Diagram

The following diagram bridges system-level modules (Natural Language Space) to their corresponding physical directories and package identifiers (Code Entity Space):

```mermaid
graph TB
    subgraph "WorkspaceRoot[package.json]"
        Root["toonflowMonorepo"]
    end

    subgraph "Applications[apps/]"
        Desktop["@toonflow/desktop<br/>(apps/desktop)"]
        Mobile["@toonflow/mobile<br/>(apps/mobile)"]
        Server["@toonflow/server<br/>(apps/server)"]
        Web["@toonflow/web<br/>(apps/web)"]
        UpdateServer["@toonflow/updateServer<br/>(apps/updateServer)"]
    end

    subgraph "CorePackages[packages/]"
        Providers["@toonflow/providers<br/>(packages/providers)"]
        Ffmpeg["@toonflow/ffmpeg<br/>(packages/ffmpeg)"]
        File["@toonflow/file<br/>(packages/file)"]
        I18n["@toonflow/i18n<br/>(packages/i18n)"]
        Mcp["@toonflow/mcp<br/>(packages/mcp)"]
        Assets["@toonflow/assets<br/>(packages/assets)"]
        Startup["@toonflow/startup<br/>(packages/startup)"]
        ModelIcons["@toonflow/model-icons<br/>(packages/modelIcons)"]
    end

    subgraph "PluginScaffoldsAndEcosystem"
        NodeScaffold["@toonflow/nodes-scaffold<br/>(packages/nodeScaffold)"]
        NodeShared["@toonflow/node-shared<br/>(packages/nodeShared)"]
        ToolScaffold["@toonflow/tools-scaffold<br/>(packages/toolScaffold)"]
        TeamScaffold["@toonflow/teams-scaffold<br/>(packages/teamsScaffold)"]
        ExtScaffold["@toonflow/ext-scaffold<br/>(packages/extScaffold)"]
        Nodes["@toonflow/nodes-*<br/>(packages/nodes/*)"]
        Tools["@toonflow/tools-*<br/>(packages/tools/*)"]
        Ext["@toonflow/ext-*<br/>(packages/ext/*)"]
        Teams["@toonflow/teams-*<br/>(packages/teams/*)"]
        Skills["@toonflow/skills<br/>(packages/skills)"]
    end

    Root --> Desktop & Mobile & Server & Web & UpdateServer
    Root --> Providers & Ffmpeg & File & I18n & Mcp & Assets & Startup & ModelIcons
    Root --> NodeScaffold & NodeShared & ToolScaffold & TeamScaffold & ExtScaffold
    Root --> Nodes & Tools & Ext & Teams & Skills
```

**Sources:** [package.json:16-27](), [bun.lock:1-206]()

---

## Applications (`apps/`)

The `apps/` directory houses the primary runtime targets and packaging containers of the Toonflow ecosystem:

| Directory | Package Name | Description | Key Technologies |
| --- | --- | --- | --- |
| `apps/desktop/` | `@toonflow/desktop` | Electrobun-based native desktop application shell for Windows and macOS. | Electrobun 2.0.1, TypeScript [bun.lock:16-29]() |
| `apps/mobile/` | `@toonflow/mobile` | Android APK application packaging a bundled Bun ARM64 runtime and WebView gateway. | Bun, Express, Android WebView / GeckoView [bun.lock:30-41]() |
| `apps/server/` | `@toonflow/server` | Backend API server, Express route tree, configuration management, and AI agent runtime host. | Express 5, Bun, Pi Coding Agent SDK, Zod, conf [bun.lock:42-76]() |
| `apps/web/` | `@toonflow/web` | Vue 3 single-page application featuring an infinite canvas workspace and agent chat UI. | Vue 3, Vite, Vue Flow, Element Plus, TDesign, Pinia [bun.lock:89-156]() |
| `apps/updateServer/` | `@toonflow/updateServer` | Standalone static file server for publishing desktop version manifests and differential patch archives. | Express, Bun, `@toonflow/file` [bun.lock:77-88]() |

**Sources:** [package.json:16-59](), [bun.lock:16-156]()

---

## Core & Plugin Packages (`packages/`)

The `packages/` directory contains shared utilities, core business logic modules, plugin development scaffolds, and concrete plugin implementations loaded dynamically by the server and frontend.

### Infrastructure & Shared Libraries

| Directory | Package Name | Purpose |
| --- | --- | --- |
| `packages/providers/` | `@toonflow/providers` | Abstraction layer for language and model providers (text, image, video) [packages/providers/package.json:1-19](). |
| `packages/ffmpeg/` | `@toonflow/ffmpeg` | Universal FFmpeg runtime wrapper supporting local, browser, and remote execution backends [bun.lock:51](). |
| `packages/file/` | `@toonflow/file` | Unified atomic file primitives, directory management, and queue coordination [package.json:52](). |
| `packages/i18n/` | `@toonflow/i18n` | Internationalization runtime and localization dictionaries [bun.lock:20](). |
| `packages/mcp/` | `@toonflow/mcp` | Model Context Protocol (MCP) server integration for external coding agents [bun.lock:54](). |
| `packages/startup/` | `@toonflow/startup` | Native platform launch helpers and initialization routines [bun.lock:22](). |
| `packages/assets/` | `@toonflow/assets` | Shared static assets, icons, and system branding resources [bun.lock:113](). |
| `packages/modelIcons/` | `@toonflow/model-icons` | Icon registry and bindings for AI model providers [bun.lock:116](). |

**Sources:** [package.json:1-59](), [bun.lock:1-206](), [packages/providers/package.json:1-19]()

### Plugin Scaffolds & Ecosystem Packages

Toonflow relies heavily on modular plugin architectures. Each plugin ecosystem consists of a development scaffold package and individual implementation sub-packages:

| Directory | Package Name | Description |
| --- | --- | --- |
| `packages/nodeScaffold/` | `@toonflow/nodes-scaffold` | Shared Vite build config, node skeleton component (`nodeSkeleton.vue`), and runtime bindings (`useNode`) [packages/nodeScaffold/package.json:1-46](). |
| `packages/nodeShared/` | `@toonflow/node-shared` | Cross-plugin shared components and node logic (prompts, history, references) [packages/nodeScaffold/readme.md:1-15](). |
| `packages/nodes/` | `@toonflow/nodes/*` | Concrete canvas nodes (image generation, video processing, text editing, director 3D nodes) [package.json:20-27](). |
| `packages/toolScaffold/` | `@toonflow/tools-scaffold` | Tool compilation loader, Zod schema validation, and tool execution bridge [packages/toolScaffold/readme.md:1-17](). |
| `packages/tools/` | `@toonflow/tools/*` | Built-in agent tools (e.g., `askUser`, `canvas`, `ffmpeg`, `mediaGeneration`, `skillOperator`, `workspace`, `webFetch`, `webSearch`) [bun.lock:57-61](). |
| `packages/teamScaffold/` | `@toonflow/teams-scaffold` | Multi-agent team scaffold for storyboards and coordinated agent execution [bun.lock:56](). |
| `packages/teams/` | `@toonflow/teams-*` | Concrete multi-agent teams (`storyboardTeam`, etc.) with team-level knowledge and rules [package.json:25](). |
| `packages/extScaffold/` | `@toonflow/ext-scaffold` | Scaffold for file extension handlers and workspace document renderers [bun.lock:114](). |
| `packages/ext/` | `@toonflow/ext/*` | Concrete file extension UMD plugins (`canvasNode`, `image`, `md`, `media`, `txt`) [package.json:26](). |
| `packages/skills/` | `@toonflow/skills` | Markdown-based agent skill packages (`SKILL.md`) defining workflow procedures and methods [apps/server/scripts/build.ts:19-21](). |

**Sources:** [package.json:20-50](), [packages/toolScaffold/readme.md:1-17](), [packages/nodeScaffold/readme.md:1-25](), [packages/nodeScaffold/package.json:1-46]()

### Plugin Compilation and Dependency Flow

Title: Plugin Compilation and Dependency Flow

```mermaid
graph LR
    subgraph "SourceSubpackages"
        NodeSrc["packages/nodes/*"]
        ToolSrc["packages/tools/*"]
        ExtSrc["packages/ext/*"]
    end

    subgraph "ScaffoldLibraries"
        NodeScaf["@toonflow/nodes-scaffold<br/>(packages/nodeScaffold)"]
        ToolScaf["@toonflow/tools-scaffold<br/>(packages/toolScaffold)"]
        ExtScaf["@toonflow/ext-scaffold<br/>(packages/extScaffold)"]
    end

    subgraph "BuildTargets[build/]"
        BuildNodes["build/nodes/*.umd.js"]
        BuildTools["build/tools/*.tool.js"]
        BuildExt["build/ext/*.umd.js"]
    end

    subgraph "RuntimeDataStorage[data/]"
        DataNodes["data/nodes/"]
        DataTools["data/tools/"]
        DataExt["data/ext/"]
    end

    NodeSrc --> NodeScaf --> BuildNodes --> DataNodes
    ToolSrc --> ToolScaf --> BuildTools --> DataTools
    ExtSrc --> ExtScaf --> BuildExt --> DataExt
```

**Sources:** [package.json:33-49](), [packages/toolScaffold/readme.md:1-17](), [packages/nodeScaffold/readme.md:1-25]()

---

## Supporting Directories

In addition to `apps/` and `packages/`, the repository contains several root-level supporting directories:

- `compat/`: Contains compatibility code and legacy SDK wrappers, notably `compat/macIntel/` utilizing Electrobun 1.18.1 for building Intel Mac (x64) compatible binaries, and `compat/ohos/` providing the HarmonyOS ArkTS/ArkWeb shell integration.
- `docs/`: Markdown documentation files covering architecture, development guides, and extension specifications [docs/development.md:1-5]().
- `patches/`: Contains dependency patch files, such as `patches/vueFlowCore.patch`, applied via Bun's patch mechanism during installation to customize third-party library behavior (e.g., Vue Flow core adaptations) [package.json:17-19]().

**Sources:** [package.json:17-19](), [docs/development.md:147-154]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/debug.yml
- README.md
- apps/desktop/native/updateHelper.cs
- apps/desktop/scripts/build.ts
- apps/desktop/scripts/macXcrun.ts
- apps/server/package.json
- apps/server/src/utils/ffmpeg/index.ts
- apps/web/src/App.vue
- apps/web/src/components/settings/index.vue
- apps/web/src/pages/home/workspacePicker.vue
- electrobun.config.ts
- packages/ffmpeg/src/index.ts

</details>



This page documents the core technologies, frameworks, and runtime libraries that comprise the Toonflow application architecture. It covers the Bun execution environment, the Electrobun desktop framework, the Vue 3 + Vite + Vue Flow + Element Plus/TDesign frontend ecosystem, the Express + Zod backend server, the agent runtime powered by the `pi-coding-agent` SDK, `conf`-based JSON persistence, the sandboxed FFmpeg wrapper, Model Context Protocol (MCP) integration, and the `puppeteer-core` browser tool.

---

## Runtime & Desktop Framework

Toonflow is engineered as a high-performance monorepo executed primarily on the **Bun runtime** (targeting Bun 1.3.14+) [README.md:93](). For desktop distribution, it utilizes **Electrobun**, a lightweight desktop framework that bridges the web frontend with native OS capabilities.

The desktop packaging and compilation targets are governed by `electrobun.config.ts`, which configures the main Bun process entrypoint (`apps/desktop/src/index.ts`), asset copying rules for bundled tools and extensions, and platform-specific native hooks (`electrobun.config.ts:5-46`).

```mermaid
graph TB
    subgraph NaturalLanguage["Desktop & Runtime Space"]
        DesktopShell["Electrobun Desktop Shell<br/>electrobun.config.ts"]
        BunRuntime["Bun Runtime Engine<br/>package.json"]
    end
    
    subgraph CodeSpace["Code Entities"]
        Config["electrobun.config.ts:5-46"]
        DesktopEntry["apps/desktop/src/index.ts"]
        MainProcess["build: mainProcess: bun"]
    end
    
    DesktopShell --> Config
    Config --> DesktopEntry
    BunRuntime --> MainProcess
```

**Sources:** [README.md:93](), [electrobun.config.ts:5-46]()

---

## Frontend Ecosystem

The user interface is built on **Vue 3**, bundled via **Vite**, and structured around an infinite canvas powered by **Vue Flow**. Component styling and UI primitives leverage **Element Plus** and **TDesign** (with full multi-language locale coordination in components like `apps/web/src/App.vue`).

The frontend application bootstraps inside `apps/web/src/App.vue`, coordinating global UI providers, error handlers, and MCP hook bindings (`apps/web/src/App.vue:41-64`).

```mermaid
graph LR
    subgraph NaturalLanguage["Frontend Architecture"]
        Boot["Application Bootstrap"]
        State["State & Routing"]
        UI["UI & Locale Providers"]
    end
    
    subgraph CodeSpace["Code Entities"]
        AppVue["apps/web/src/App.vue:41-64"]
        PiniaStore["Pinia + persistedstate"]
        ElTDesign["Element Plus & TDesign Provider"]
    end
    
    Boot --> AppVue
    State --> PiniaStore
    UI --> ElTDesign
```

**Sources:** [apps/web/src/App.vue:41-64]()

---

## Backend Server & Validation

The server architecture residing in `apps/server` relies on **Express** for HTTP routing and middleware handling. Robust type-safe request validation is enforced across API endpoints using **Zod** schemas.

Dependency tracking and package structure within `apps/server/package.json` define the integration of routing components, middleware (`cors`, `morgan`), validation (`zod`), and workspace dependencies like `@toonflow/ffmpeg` and `@toonflow/mcp` (`apps/server/package.json:27-53`).

```mermaid
graph TB
    subgraph NaturalLanguage["API Routing & Validation Layer"]
        Request["Incoming HTTP Request"]
        Validation["Zod Schema Verification"]
        Handler["Express Route Handler"]
    end
    
    subgraph CodeSpace["Code Entities0"]
        PackageJson["apps/server/package.json:27-53"]
        AppTs["src/app.ts"]
        ServerCore["src/core.ts"]
    end
    
    Request --> PackageJson
    PackageJson --> AppTs
    AppTs --> ServerCore
```

**Sources:** [apps/server/package.json:27-53]()

---

## Agent Runtime & Configuration Persistence

### Agent Runtime SDK
The AI agent runtime is powered by the `@earendil-works/pi-coding-agent` SDK, providing structured tool execution, message streaming, sub-agent delegation, and session state maintenance over JSONL persistence files.

### Configuration Persistence (`conf`)
Application and user configurations (such as model settings, tool configurations, and FFmpeg modes) are persisted using a lightweight JSON store via the `conf` package (`apps/server/src/utils/ffmpeg/index.ts:5`). Settings are read and synchronized dynamically with server utilities, such as status checkers (`apps/server/src/utils/ffmpeg/index.ts:42-46`).

```mermaid
graph LR
    subgraph NaturalLanguage["Configuration & Persistence"]
        ConfStore["JSON Store (conf)"]
        SettingsReader["Status & Config Resolver"]
    end
    
    subgraph CodeSpace["Code Entities"]
        ConfImport["conf / apps/server/src/utils/ffmpeg/index.ts:5"]
        GetStatus["getStatus() / apps/server/src/utils/ffmpeg/index.ts:42-61"]
    end
    
    ConfStore --> ConfImport
    SettingsReader --> GetStatus
```

**Sources:** [apps/server/src/utils/ffmpeg/index.ts:5](), [apps/server/src/utils/ffmpeg/index.ts:42-61]()

---

## Media Generation & FFmpeg Wrapper

Toonflow incorporates a robust sandboxed media generation and manipulation pipeline via the `@toonflow/ffmpeg` package. 

The core package (`packages/ffmpeg/src/index.ts`) handles tool status discovery (`getToolStatus`), cross-platform executable naming (`executableName`), and archive extraction/installation with strict validation (`installFfmpeg`) (`packages/ffmpeg/src/index.ts:33-122`). Server-side wrappers consume these utilities to safely manage binary status and path configurations (`apps/server/src/utils/ffmpeg/index.ts:42-61`).

```mermaid
graph TB
    subgraph NaturalLanguage["Media & FFmpeg Pipeline"]
        ServerUtil["Server FFmpeg Utility"]
        PackageCore["@toonflow/ffmpeg Package"]
        ToolStatus["Tool Verification & Status"]
    end
    
    subgraph CodeSpace["Code Entities"]
        ServerGetStatus["getStatus() / apps/server/src/utils/ffmpeg/index.ts:42-61"]
        PkgGetStatus["getToolStatus() / packages/ffmpeg/src/index.ts:49-62"]
        InstallFfmpeg["installFfmpeg() / packages/ffmpeg/src/index.ts:73-122"]
    end
    
    ServerUtil --> ServerGetStatus
    ServerGetStatus --> PkgGetStatus
    PkgGetStatus --> InstallFfmpeg
```

**Sources:** [packages/ffmpeg/src/index.ts:33-122](), [apps/server/src/utils/ffmpeg/index.ts:42-61]()

---

## Model Context Protocol (MCP) & Browser Tools

Toonflow exposes its internal tool ecosystem and agent capabilities to external clients via **Model Context Protocol (MCP)** integration, and implements browser automation features using `puppeteer-core`. 

Client-side controls are initiated through hooks like `useMcpControl` within the web app bootstrap (`apps/web/src/App.vue:64`), ensuring seamless coordination between the desktop runtime, server backend, and registered tool plugins.

```mermaid
graph TB
    subgraph NaturalLanguage["MCP & Browser Integration"]
        WebHook["Frontend MCP Hook"]
        ServerMcp["Server MCP Runtime"]
        BrowserTool["Puppeteer-core Automation"]
    end
    
    subgraph CodeSpace["Code Entities"]
        McpControl["useMcpControl() / apps/web/src/App.vue:64"]
        McpExport["@toonflow/server/mcp export / apps/server/package.json:12"]
        BrowserPackage["@toonflow/tool-browser / apps/server/package.json:41"]
    end
    
    WebHook --> McpControl
    McpControl --> McpExport
    McpExport --> BrowserPackage
```

**Sources:** [apps/web/src/App.vue:64](), [apps/server/package.json:12](), [apps/server/package.json:41]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- apps/desktop/scripts/release.ts
- apps/web/src/components/markdownImage.vue
- apps/web/src/components/messageMarkdown.vue
- apps/web/src/components/settings/panels/pluginMarket/index.vue
- apps/web/src/components/settings/tfAccount.vue
- apps/web/src/lib/workspaceFiles.ts
- apps/web/src/pages/hello/index.vue
- apps/web/src/router/index.ts
- apps/web/src/stores/hello.ts
- apps/web/src/stores/settings.ts
- docs/development.md

</details>



This page details the setup, prerequisites, development workflow, and first-run experience for the Toonflow platform. It covers cloning the repository, installing dependencies with Bun, building and synchronizing plugins, configuring data directories (`TOONFLOW_DATA_DIR`), and navigating the initial onboarding (Hello page, TF-Router integration, and workspace selection).

---

## 1. Prerequisites and Installation

Toonflow is organized as a Bun monorepo utilizing Bun Workspaces [docs/development.md:55-59](). Developing or running the codebase requires:
- **Bun**: Version `1.3.14` or higher [docs/development.md:59]()
- **Git**: For repository cloning [docs/development.md:68]()

To set up the workspace, clone the repository and install dependencies:

```sh
git clone https://github.com/HBAI-Ltd/Toonflow-app.git
cd Toonflow-app
bun install
``` [docs/development.md:71-73]()

### Architecture to Code Mapping: Development & Startup

The following diagram maps the development commands and runtime initialization sequence to their underlying code entities and configuration modules, bridging natural language operation to code entity space.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CmdInstall["InstallDependencies"]
        CmdPlugins["BuildAndSyncPlugins"]
        CmdDev["StartDevelopmentServer"]
    end

    subgraph "CodeEntitySpace"
        WorkspaceInit["BunWorkspaces<br/>package.json"]
        PluginBuild["PluginScaffold<br/>packages/nodeScaffold & packages/toolScaffold"]
        ConfStore["ConfStorage<br/>apps/server/src/utils/conf/index.ts"]
        ServerApp["ServerApplication<br/>apps/server/src/core.ts"]
        WebVite["ViteDevServer<br/>apps/web"]
    end

    CmdInstall --> WorkspaceInit
    CmdPlugins --> PluginBuild
    CmdDev --> ConfStore
    ConfStore --> ServerApp
    CmdDev --> WebVite
```
Sources: [docs/development.md:55-83](), [apps/server/src/utils/conf/index.ts:10-20]()

---

## 2. Plugin Synchronization and Local Development

Because Toonflow relies on a dynamic plugin architecture (nodes, tools, skills, and providers), development builds require initial plugin compilation and synchronization into the local data directory [docs/development.md:75-76]().

- **`bun run dev:plugins`**: Builds custom node and tool packages and synchronizes them into the development data directory [docs/development.md:76]().
- **`bun run dev`**: Concurrently starts the Vue 3 web development server (via Vite) and the Express backend server [docs/development.md:78-79]().

```sh
# Build and sync plugins for the first time
bun run dev:plugins

# Start Web and Server concurrently
bun run dev
``` [docs/development.md:76-79]()

The web UI is accessible at `http://localhost:5173`, which proxies API requests to the independent server running on port `3000` [docs/development.md:82]().

Sources: [docs/development.md:66-83]()

---

## 3. Data Storage and Configuration (`TOONFLOW_DATA_DIR`)

Persistent configuration, tool settings, and workspace metadata are managed via the `conf` JSON persistence library [apps/server/src/utils/conf/index.ts:1-20](). 

The storage root path is determined by the `TOONFLOW_DATA_DIR` environment variable, defaulting to a local `data/` directory relative to the server root [apps/server/src/utils/conf/index.ts:10-13]().

```ts
const dataDirectory = process.env.TOONFLOW_DATA_DIR ?? resolve(import.meta.dirname, "../../../../../data");
mkdirSync(dataDirectory, { recursive: true });
const configDirectory = realpathSync(dataDirectory);
process.env.TOONFLOW_DATA_DIR = configDirectory;
``` [apps/server/src/utils/conf/index.ts:10-13]()

The `config` store manages distinct namespaces:
- `settings`: Global application settings, language preferences, and custom providers [apps/server/src/utils/conf/index.ts:15-20]()
- `toolConfigs`: Tool-specific configurations [apps/server/src/utils/conf/index.ts:15-20]()
- `nodeConfigs`: Node-specific configurations [apps/server/src/utils/conf/index.ts:15-20]()
- `extConfigs`: File extension handler configurations [apps/server/src/utils/conf/index.ts:15-20]()
- `remoteConnections`: Remote team nodes and connections [apps/server/src/utils/conf/index.ts:5-15]()
- `a2a`: Agent-to-Agent communication settings [apps/server/src/utils/conf/index.ts:6-15]()

Sources: [apps/server/src/utils/conf/index.ts:1-20]()

---

## 4. First-Run Onboarding & TF-Router API Key Configuration

Upon launching Toonflow for the first time, users encounter the **Hello Page** (`apps/web/src/pages/hello/index.vue`), which offers automated onboarding through TF-Router or manual provider configuration [apps/web/src/pages/hello/index.vue:30-45]().

### Onboarding Flow & Code Entities

The following diagram maps the onboarding user actions to the underlying frontend controller and backend storage handlers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ActionLogin["LoginWithTFRouter"]
        ActionAddCustom["AddPrivateProvider"]
        ActionSkip["SkipSetupLater"]
    end

    subgraph "CodeEntitySpace"
        HelloView["HelloPage<br/>apps/web/src/pages/hello/index.vue"]
        IframeLogin["TFRouterLoginFrame<br/>https://api.toonflow.net/login"]
        ReceiveLogin["ReceiveLoginHandler<br/>apps/web/src/pages/hello/index.vue"]
        ApiList["ProviderMediaListRoute<br/>/api/providers/media/list"]
        PostProvider["ProviderMediaAddRoute<br/>/api/providers/media/add"]
        SaveSettings["SaveSettingsFunction<br/>apps/web/src/stores/settings.ts"]
        HelloStore["HelloStoreComplete<br/>apps/web/src/stores/hello.ts"]
    end

    ActionLogin --> HelloView
    HelloView --> IframeLogin
    IframeLogin --> ReceiveLogin
    ReceiveLogin --> ApiList
    ApiList --> PostProvider
    PostProvider --> SaveSettings
    ActionSkip --> HelloStore
    ActionAddCustom --> SaveSettings
```
Sources: [apps/web/src/pages/hello/index.vue:30-160](), [apps/web/src/stores/hello.ts:1-30](), [apps/web/src/stores/settings.ts:101-120]()

Users can choose to:
1. **Login to TF-Router**: Automatically configures language and media model providers via secure `postMessage` communication [apps/web/src/pages/hello/index.vue:30-36]().
2. **Add Private Provider**: Manually enter custom API endpoints and keys [apps/web/src/pages/hello/index.vue:38-41]().
3. **Configure Later**: Skip setup and configure models from settings later [apps/web/src/pages/hello/index.vue:43]().

Sources: [apps/web/src/pages/hello/index.vue:1-160]()

---

## 5. Workspace Picker and Home Dashboard

After completing onboarding, users are directed to the Home dashboard (`apps/web/src/pages/home/index.vue`) and workspace file services (`apps/web/src/lib/workspaceFiles.ts`). 

- **Workspace Selection**: The prompt area includes workspace initialization routines where users must select an empty local directory to store project files, canvases, and generated media assets [apps/web/src/lib/workspaceFiles.ts:27-33]().
- **Project Management**: The dashboard lists recent projects, allowing users to import existing projects, create new ones, rename entries, or remove them from the recent history list without deleting files on disk [apps/web/src/lib/workspaceFiles.ts:126-150]().

Sources: [apps/web/src/lib/workspaceFiles.ts:1-157](), [apps/web/src/router/index.ts:1-29]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/desktop/src/index.ts
- apps/server/src/types/desktop.ts

</details>



## Purpose and Scope

The `apps/desktop` package provides the desktop shell for Toonflow, built using the **Electrobun** framework on top of the Bun runtime [apps/desktop/src/index.ts:13](). It encapsulates the Express backend server, local agent and MCP runtimes, and the Vue 3 web frontend into a cross-platform desktop application. 

This page serves as a high-level overview of the desktop application architecture, startup sequence, embedded server integration, update pipeline, and installer configurations. For detailed technical implementations, refer to the child pages:
- **Startup & Desktop Runtime**: [Startup & Desktop Runtime](#2.1)
- **Update System**: [Update System](#2.2)
- **Installers & Platform Compatibility**: [Installers & Platform Compatibility](#2.3)

**Sources:** [apps/desktop/src/index.ts:1-148](), [apps/server/src/types/desktop.ts:35-54]()

---

## Desktop Application Architecture

The desktop shell manages the complete application lifecycle, from resolving local data directories and displaying native splash screens to bootstrapping the embedded server on an ephemeral port and registering custom protocol handlers (`toonflow://`) [apps/desktop/src/index.ts:73-148]().

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "ElectrobunMainProcess [apps/desktop/src/index.ts]"
        Start["start()"]
        Splash["showNativeSplash()"]
        Protocol["open-url event"]
    end
    
    subgraph "EmbeddedServer [@toonflow/server]"
        CreateApp["createApp()"]
        Listener["app.listen(0)"]
        McpInit["initializeMcpRuntime()"]
    end

    subgraph "PlatformServices"
        WinUpdater["createWindowsUpdater()"]
        RuntimeAPI["DesktopRuntime API"]
    end

    Start -->|"1. Resolve Data Dir"| Splash
    Splash -->|"2. Spawn Server"| CreateApp
    CreateApp --> Listener
    Listener -->|"3. Init MCP"| McpInit
    Start -->|"4. Register Handlers"| Protocol
    Start -->|"5. Bind Desktop Bridge"| RuntimeAPI
```

**Diagram: Desktop Application Startup & Runtime Architecture**

**Sources:** [apps/desktop/src/index.ts:73-148](), [apps/server/src/types/desktop.ts:35-54]()

---

## 2.1 Startup & Desktop Runtime

The startup sequence initializes data directories, detects localization settings, triggers native splash animations, and spins up the backend server on an ephemeral loopback port before mounting the main application window [apps/desktop/src/index.ts:72-143](). It also exposes the `DesktopRuntime` interface to bridge native operations with the webview [apps/server/src/types/desktop.ts:36-58]().

For deep-dive documentation on data directory resolution, locale fallback, native splash handling, ephemeral port binding, MCP runtime initialization, and the `DesktopRuntime` API, see [Startup & Desktop Runtime](#2.1).

**Sources:** [apps/desktop/src/index.ts:72-143](), [apps/server/src/types/desktop.ts:36-58]()

---

## 2.2 Update System

Toonflow implements an end-to-end update pipeline supporting multiple update sources, background check/download/apply endpoints, bspatch + zstd delta patching, and transactional rollbacks via C# helpers (`updateHelper.cs`) with TAR validation [apps/server/src/types/desktop.ts:4-34]().

For details on update manifests, patch application, update state persistence (`desktopUpdateAttempt`), and the frontend update store/UI, see [Update System](#2.2).

**Sources:** [apps/server/src/types/desktop.ts:4-34]()

---

## 2.3 Installers & Platform Compatibility

Packaging and platform compatibility cover Windows NSIS installer scripts, WebView2 runtime detection (`checkWebView2.cs`, `webview2.nsh`), initial plugin seeding (`initializeInstall.ts`), macOS code signing and localization, as well as Intel-Mac compatibility builds (`compat/macIntel`) [apps/desktop/src/index.ts:36-70]().

For comprehensive instructions on packaging, platform scripts, and dependency checks, see [Installers & Platform Compatibility](#2.3).

**Sources:** [apps/desktop/src/index.ts:36-70]()

---

# Page: Startup & Desktop Runtime

# Startup & Desktop Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/desktop/installer/installer.nsi
- apps/desktop/native/protocolLauncher.cs
- apps/desktop/native/startupLauncher.cs
- apps/desktop/src/index.ts
- apps/server/src/routes/desktop/clipboard/read.ts
- apps/server/src/routes/desktop/clipboard/write.ts
- apps/server/src/types/desktop.ts
- apps/web/src/lib/clipboard.ts
- packages/nodeScaffold/src/nodeSkeleton.vue

</details>



## Purpose and Scope
This document details the startup sequence and desktop runtime architecture of the Electrobun-based desktop application shell located in `apps/desktop`. It covers data directory resolution, locale fallback configuration, native splash screen management, ephemeral HTTP server initialization via `@toonflow/server`, Model Context Protocol (MCP) runtime integration, `BrowserWindow` lifecycle management, custom `toonflow://` protocol handling, and the `DesktopRuntime` interface exposed across the host-server-webview bridge.

Sources: `apps/desktop/src/index.ts` [apps/desktop/src/index.ts:1-282](), `apps/server/src/types/desktop.ts` [apps/server/src/types/desktop.ts:35-54]()

---

## 1. Desktop Startup Sequence (`start()`)

The entry point for the desktop runtime is the asynchronous `start()` function defined in `apps/desktop/src/index.ts` [apps/desktop/src/index.ts:73-148](). When the Electrobun main process boots, it executes `start()` to configure the environment before rendering any UI.

### Data Directory Resolution
The runtime determines the persistent storage directory based on the host operating system and environment variables. It resolves the installation directory relative to `PATHS.RESOURCES_FOLDER` (placing `data/` alongside the application bundle on macOS or adjacent to the executable on Windows/Linux) unless overridden by `process.env.TOONFLOW_DATA_DIR` [apps/desktop/src/index.ts:78-80]():

* **macOS**: Resolves three levels up from `RESOURCES_FOLDER` (adjacent to the `.app` bundle).
* **Windows/Linux**: Resolves two levels up from `RESOURCES_FOLDER` (adjacent to the install folder root).
* **Environment Override**: `process.env.TOONFLOW_DATA_DIR` takes absolute precedence.

### Locale Fallback & Startup Settings
Before loading application views, `start()` attempts to read `settings.json` from the resolved data directory [apps/desktop/src/index.ts:82-85](). It configures the server-side locale fallback mechanism (`setLocaleFallback`) using the user's saved UI language or detects it from the operating system's `Intl` settings [apps/desktop/src/index.ts:86-87]():

```typescript
setLocaleFallback(() => normalizeLocale(startupSettings?.settings?.ui?.language)
  ?? detectLocale([Intl.DateTimeFormat().resolvedOptions().locale]));
```

### Native Splash Screen
If `startupSettings?.settings?.ui?.startupAnimation` is not explicitly set to `false`, the runtime invokes `showNativeSplash` from `@toonflow/startup` [apps/desktop/src/index.ts:112-118](). This creates an immediate native splash window displaying an animated bootstrap sequence while the Express backend and bundled plugins are initialized in the background.

```mermaid
title "Desktop Startup Sequence and Data Resolution"

graph TD
    Start["start() [apps/desktop/src/index.ts:73]"] --> ReadSettings["Read settings.json [apps/desktop/src/index.ts:82]"]
    ReadSettings --> SetLocale["setLocaleFallback() [apps/desktop/src/index.ts:86]"]
    SetLocale --> ResolveData["Resolve dataDirectory [apps/desktop/src/index.ts:80]"]
    ResolveData --> CheckSplash{"startupAnimation !== false?"}
    CheckSplash -- Yes --> ShowSplash["showNativeSplash() [apps/desktop/src/index.ts:113]"]
    CheckSplash -- No --> InitServer["createApp() [apps/desktop/src/index.ts:127]"]
    ShowSplash --> InitServer
    InitServer --> Listen["server.listen(0, '127.0.0.1') [apps/desktop/src/index.ts:142]"]
```

Sources: `apps/desktop/src/index.ts` [apps/desktop/src/index.ts:73-148]()

---

## 2. Server & MCP Runtime Initialization

Once the environment and locale fallbacks are established, the desktop host spins up an instance of the backend server and initializes the Model Context Protocol (MCP) runtime.

### Express Server on an Ephemeral Port
The runtime imports `createApp` from `@toonflow/server/app` and initializes it by passing absolute paths for the web root, data directory, tool bundles, node bundles, extensions, providers, and skills [apps/desktop/src/index.ts:127-141]():

* **`webRoot`**: `resolve(PATHS.VIEWS_FOLDER, "mainview")`
* **`dataDirectory`**: Resolved data path.
* **Plugin Roots**: Points to bundled tool, node, extension, provider, and skill directories under `VIEWS_FOLDER`.
* **`pluginRevision`**: Application build hash loaded from `version.json` [apps/desktop/src/index.ts:128]().

The Express app binds to an ephemeral port on `127.0.0.1` (`app.listen(0, "127.0.0.1")`), ensuring secure local-only communication [apps/desktop/src/index.ts:142]().

### MCP Runtime Initialization
After the server binds to its ephemeral port, the runtime calls `initializeMcpRuntime` from `@toonflow/server/mcp`, passing the Express app instance, the base URL (`http://127.0.0.1:${address.port}`), and the path to the stdio transport script (`mcp/stdio.js`) [apps/desktop/src/index.ts:147-148]().

Sources: `apps/desktop/src/index.ts` [apps/desktop/src/index.ts:127-148]()

---

## 3. Protocol Launcher & Deep Linking (`toonflow://`)

The desktop app registers a custom URI scheme (`toonflow://`) to handle deep links, plugin installations, and OAuth callbacks.

### Protocol Event Flow
1. **OS Interception**: When a `toonflow://` URL is opened by the operating system, Electrobun fires an `open-url` event [apps/desktop/src/index.ts:30-35]().
2. **Parsing**: The event listener calls `openUrl(event.data.url)` [apps/desktop/src/index.ts:21](), which parses the install target via `parseInstallUrl(url)` [apps/desktop/src/index.ts:22]() from `./protocol`.
3. **Queueing vs Delivery**: 
   * If the Vue webview has mounted and registered a delivery callback (`deliverInstall`), the request is dispatched immediately [apps/desktop/src/index.ts:22-23]().
   * If the app is still cold-booting, requests are pushed to a `pendingInstalls` array (capped at 20 items) until the frontend calls ready [apps/desktop/src/index.ts:24-27]().

```mermaid
title "Protocol Launcher and Deep Link Event Flow"

graph TD
    OS["OS Protocol Event"] --> EventListener["Electrobun.events.on('open-url') [apps/desktop/src/index.ts:30]"]
    EventListener --> Parse["parseInstallUrl(url) [apps/desktop/src/index.ts:22]"]
    Parse --> CheckReady{"deliverInstall defined?"}
    CheckReady -- Yes --> Deliver["deliverInstall(request) [apps/desktop/src/index.ts:23]"]
    CheckReady -- No --> Queue["Push to pendingInstalls[] [apps/desktop/src/index.ts:26]"]
    Queue --> Drain["Frontend fetches pending requests on ready"]
```

Sources: `apps/desktop/src/index.ts` [apps/desktop/src/index.ts:21-35]()

---

## 4. `DesktopRuntime` API Architecture & Clipboard Bridge

To bridge the native OS capabilities of Electrobun with the Express backend and the Vue 3 webview, the desktop runtime exposes a concrete `DesktopRuntime` object [apps/server/src/types/desktop.ts:35-54]().

### Exposed Capabilities
The `DesktopRuntime` object provides methods that can be invoked by server route handlers or webview RPC layers, such as system file pickers, clipboard manipulation, and update checks. For example, clipboard read requests from the webview are routed through `/api/desktop/clipboard/read` [apps/server/src/routes/desktop/clipboard/read.ts:42-64]() which delegates to `desktop.readClipboardText()` or `desktop.readClipboardImage()`, while write operations use `/api/desktop/clipboard/write` [apps/server/src/routes/desktop/clipboard/write.ts:7-23]().

| Method / Property | Return Type | Role / Implementation |
| :--- | :--- | :--- |
| `openUrl(url)` | `void` | Opens external URLs in the default system browser. |
| `showItemInFolder(path)` | `void` | Reveals a generated asset or log file in the OS file explorer. |
| `readClipboardText()` | `string \| null` | Reads plain text from the system clipboard. |
| `writeClipboardText(text)` | `void` | Writes plain text to the system clipboard. |
| `selectProviderFile()` | `Promise<string \| null>` | Opens a native open-file dialog filtered for `.ts` provider files. |
| `selectDirectory()` | `Promise<string \| null>` | Opens a native directory picker dialog. |
| `selectSaveFile(fileName)` | `Promise<string \| null>` | Opens a native save-file dialog. |
| `saveFile(token, content)` | `Promise<boolean>` | Commits byte content to an authorized file path. |
| `ready(failed?)` | `Promise<void>` | Dismisses the native splash screen and signals startup completion. |
| `openDevTools()` | `void` | Opens the native WebViews developer tools panel. |
| `updater` | Object | Exposes `getLocalInfo()`, `updateInfo()`, `checkForUpdate()`, `downloadUpdate()`, and `applyUpdate()`. |

```mermaid
title "DesktopRuntime and Clipboard Request Flow"

graph TD
    Web["Webview Client [apps/web/src/lib/clipboard.ts]"] -->|POST /api/desktop/clipboard/read| ServerRead["Server Route [apps/server/src/routes/desktop/clipboard/read.ts]"]
    ServerRead --> GetDesktop["u.desktop.getDesktopRuntime(req)"]
    GetDesktop --> RuntimeRead["DesktopRuntime.readClipboardText() / readClipboardImage()"]
    RuntimeRead --> Electrobun["Electrobun Main Process [apps/desktop/src/index.ts]"]
```

Sources: `apps/server/src/types/desktop.ts` [apps/server/src/types/desktop.ts:35-54](), `apps/server/src/routes/desktop/clipboard/read.ts` [apps/server/src/routes/desktop/clipboard/read.ts:42-64](), `apps/server/src/routes/desktop/clipboard/write.ts` [apps/server/src/routes/desktop/clipboard/write.ts:7-23]()

---

# Page: Update System

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/desktop/native/updateHelper.cs
- apps/desktop/src/update/windowsUpdater.ts
- apps/server/src/utils/conf/index.ts
- apps/server/src/utils/desktop/index.ts
- apps/web/src/App.vue
- apps/web/src/components/settings/panels/about.vue
- apps/web/src/components/updateBox.md
- apps/web/src/stores/desktopUpdate.ts
- packages/providers/src/media/apiMart.ts

</details>



## Purpose and Scope
The Update System manages the end-to-end desktop software update lifecycle for Toonflow. It supports multiple configurable update sources (`official`, `github`, and `custom`), asynchronous update checking, artifact downloading, cryptographic SHA-256 and TAR validation, transaction-based safe application via `updateHelper.cs` (or macOS shell supervisor scripts), automated rollback on failure, and persistent tracking (`desktopUpdateAttempt`). The frontend exposes these capabilities through a reactive store (`desktopUpdate.ts`) and user interface components including `about.vue`, `App.vue`, and `updateBox.vue`.

Sources: `apps/server/src/utils/desktop/index.ts`, `apps/desktop/src/update/windowsUpdater.ts`, `apps/desktop/native/updateHelper.cs`, `apps/web/src/stores/desktopUpdate.ts`

---

## 1. Update Sources and Configuration
Toonflow supports three discrete update source strategies:
- **`official`**: Queries the official update distribution endpoint (`https://api.toonflow.net/web/version/desktopUpdates`) [apps/server/src/utils/desktop/index.ts:8]().
- **`github`**: Fetches updates directly from GitHub releases (`https://github.com/HBAI-Ltd/Toonflow-app/releases/latest/download`) [apps/server/src/utils/desktop/index.ts:9]().
- **`custom`**: Uses a user-supplied URL verified by `isValidUpdateUrl` to ensure protocol validity (`http:` or `https:`) without credentials, query parameters, or URL fragments [apps/server/src/utils/desktop/index.ts:77-81]().

The active update base URL is dynamically selected by `getUpdateBaseUrl()` based on the user's configuration stored in the `conf` store [apps/server/src/utils/desktop/index.ts:83-88]().

```mermaid
graph TD
  A["getUpdateBaseUrl"] -->|conf.settings.desktopUpdateSource == 'github'| B["updateBaseUrls.github"]
  A -->|conf.settings.desktopUpdateSource == 'custom'| C["desktopUpdateCustomUrl"]
  A -->|Default / official| D["updateBaseUrls.official"]
  C -->|isValidUpdateUrl| E["Custom Endpoint"]
  
  sub5["Sources: apps/server/src/utils/desktop/index.ts"]
```
Sources: `apps/server/src/utils/desktop/index.ts`

---

## 2. Backend Update Pipeline and Endpoints
The backend exposes desktop update operations through server route utilities. The primary snapshot function `getDesktopUpdate(req)` inspects local version info from the platform updater runtime and merges it with current activity flags (`checkingUpdate`, `downloadingUpdate`, `applyingUpdate`) and failure records [apps/server/src/utils/desktop/index.ts:137-153]().

Before performing operations, `assertUpdateVersion()` ensures that the remote version does not violate downgrade restrictions against the local runtime version [apps/server/src/utils/desktop/index.ts:102-109](). Temporary source overriding is handled via `withUpdateSource()`, which swaps the updater's base URL during execution and restores it in a `finally` block [apps/server/src/utils/desktop/index.ts:90-100]().

```mermaid
sequenceDiagram
  autonumber
  participant FE as "frontend store desktopUpdate.ts"
  participant BE as "Express Server utils/desktop/index.ts"
  participant DR as "DesktopRuntime updater"

  FE->>BE: POST /api/desktop/update/check
  BE->>DR: getLocalInfo() & updateInfo()
  DR-->>BE: Return version & manifest metadata
  BE-->>FE: Return updateSnapshot JSON
  FE->>BE: POST /api/desktop/update/download
  BE->>DR: Download archive & verify hash
  BE->>FE: Return updateReady snapshot
  FE->>BE: POST /api/desktop/update/apply
  BE->>DR: Spawn updater process & exit
  BE-->>FE: Acknowledge handoff complete
  
  sub6["Sources: apps/server/src/utils/desktop/index.ts, apps/web/src/stores/desktopUpdate.ts"]
```
Sources: `apps/server/src/utils/desktop/index.ts`, `apps/web/src/stores/desktopUpdate.ts`

---

## 3. Windows Update Transaction & `updateHelper.cs`
On Windows platforms, the update process is orchestrated by `createWindowsUpdater` in `apps/desktop/src/update/windowsUpdater.ts:33-122`() and executed by the native C# helper application `apps/desktop/native/updateHelper.cs:16-112`().

### Transaction Flow
1. **Mutex Locking**: `updateHelper.cs` acquires an exclusive named Mutex (`Local\ToonflowUpdate-<hash>`) based on the installation directory to prevent concurrent updates [apps/desktop/native/updateHelper.cs:70-75]().
2. **SHA-256 Validation**: The downloaded `.tar` archive in the `self-extraction` directory is verified against the expected SHA-256 digest [apps/desktop/native/updateHelper.cs:93-95]().
3. **TAR Structure Validation**: `validateTar()` verifies archive structure integrity before extraction [apps/desktop/native/updateHelper.cs:97]().
4. **Staging & Extraction**: System `tar.exe` extracts the archive into an independent staging directory (`stage-<transaction>`) [apps/desktop/native/updateHelper.cs:98-102]().
5. **Process Synchronization & Rollback**: The helper writes a `.ready` token and waits for the parent application process to exit [apps/desktop/native/updateHelper.cs:106-112](). If the application fails to exit within 60 seconds or encounters extraction errors, old application files backed up in `appPrevious-<transaction>` are restored automatically.

```mermaid
graph TD
  A["updateHelper.Main"] -->|"--apply-update"| B["Verify Mutex & SHA256 Hash"]
  B --> C["validateTar Archive Stream"]
  C --> D["Extract into stage-<transaction>"]
  D --> E["Verify App Binary Structure"]
  E --> F["Write .ready File & Wait for Parent Exit"]
  F -->|Parent Exited Safely| G["Atomic Directory Swap (app <-> appPrevious)"]
  F -->|Timeout / Failure| H["Rollback to appPrevious & Abort"]

  sub7["Sources: apps/desktop/native/updateHelper.cs, apps/desktop/src/update/windowsUpdater.ts"]
```
Sources: `apps/desktop/native/updateHelper.cs`, `apps/desktop/src/update/windowsUpdater.ts`

---

## 4. Persistence and Failure Recovery (`desktopUpdateAttempt`)
Failed updates and verification errors are persisted in the `conf` JSON store under the `desktopUpdateAttempt` key [apps/server/src/utils/conf/index.ts:17]().

The function `getInstallFailure()` validates existing attempts across application restarts [apps/server/src/utils/desktop/index.ts:14-64]():
- If the current local version matches or exceeds the `targetVersion` and `targetHash`, the attempt record is successfully cleaned up [apps/server/src/utils/desktop/index.ts:43-48]().
- If a version mismatch or apply error occurs post-restart, an install failure object is constructed containing attempt metadata, target/current hashes, and guidance messages pointing users to the manual download page [apps/server/src/utils/desktop/index.ts:49-63]().

```mermaid
graph TD
  A["App Restart / getInstallFailure"] --> B{"Attempt record exists?"}
  B -->|No| C["Return undefined"]
  B -->|Yes| D{"Local version >= targetVersion?"}
  D -->|Yes| E["conf.delete('desktopUpdateAttempt') & Return undefined"]
  D -->|No| F["Record failure message & Build installFailure snapshot"]
  F --> G["Expose installFailure in updateSnapshot API"]

  sub8["Sources: apps/server/src/utils/desktop/index.ts, apps/server/src/utils/conf/index.ts"]
```
Sources: `apps/server/src/utils/desktop/index.ts`, `apps/server/src/utils/conf/index.ts`

---

## 5. Frontend Update Store and UI
The frontend integrates the update pipeline through the Pinia/Vue state store (`apps/web/src/stores/desktopUpdate.ts`) and several UI components.

### Frontend Store (`desktopUpdate.ts`)
- **`readUpdate()`**: Polls `/api/desktop/update` with retry logic and cancellation support [apps/web/src/stores/desktopUpdate.ts:48-60]().
- **`observeUpdate()`**: Periodically tracks an ongoing update process for up to 3 minutes [apps/web/src/stores/desktopUpdate.ts:73-84]().
- **`runDesktopUpdate()`**: Handles actions (`check`, `download`, `apply`, `read`) with proper abort controllers and Axios timeout management [apps/web/src/stores/desktopUpdate.ts:94-137]().

### UI Integration
- **`about.vue`**: Displays current version, build hash, update source selector (`official`, `github`, `custom`), check buttons, and persistent failure notices [apps/web/src/components/settings/panels/about.vue:8-54]().
- **`App.vue`**: Watches `desktopUpdateSnapshot`. If `installFailure` is present, it displays an error modal with download instructions [apps/web/src/App.vue:82-97](); otherwise, it triggers the `updateBox.vue` release notes dialog for new builds [apps/web/src/App.vue:98-111]().
- **`updateBox.vue`**: Renders release notes alongside procedurally generated build-code artwork [apps/web/src/App.vue:10-16]().

```mermaid
graph TD
  A["desktopUpdate.ts Store"] -->|Polls /api/desktop/update| B["updateSnapshot Response"]
  B --> C{"snapshot.installFailure?"}
  C -->|Yes| D["App.vue opens Install Failure Dialog"]
  C -->|No| E{"snapshot.updateAvailable / Ready?"}
  E -->|Yes| F["App.vue triggers updateBox.vue Modal"]
  B --> G["about.vue Settings Panel"]
  G -->|User Clicks Check/Download| H["runDesktopUpdate() Action"]

  sub9["Sources: apps/web/src/stores/desktopUpdate.ts, apps/web/src/App.vue, apps/web/src/components/settings/panels/about.vue"]
```
Sources: `apps/web/src/stores/desktopUpdate.ts`, `apps/web/src/App.vue`, `apps/web/src/components/settings/panels/about.vue`, `apps/web/src/components/updateBox.vue`

---

## 6. macOS Intel Compatibility Updater
For macOS Intel (`compat/macIntel`), a dedicated update supervisor script handles process isolation and transaction safety [compat/macIntel/updater.ts:19-131]().

The shell script supervises the launcher process group (`set -m`), ensures process group termination on failure, performs atomic bundle replacement (`/bin/mv`), and automatically rolls back to `previous.app` if the newly updated application fails to acknowledge startup within 120 seconds [compat/macIntel/updater.ts:74-130]().

```mermaid
graph TD
  A["compat/macIntel Supervisor Script"] --> B["Isolate process group & spawn launcher"]
  B --> C["Wait for old launcher exit & verify deadline"]
  C --> D["Move current app to previous.app"]
  D --> E["Move staged app to bundle path"]
  E --> F["Wait for acknowledgement (.started)"]
  F -->|Ack Success| G["Clean up transaction directory"]
  F -->|Timeout / Crash| H["Rollback: Restore previous.app"]

  sub10["Sources: compat/macIntel/updater.ts"]
```
Sources: `compat/macIntel/updater.ts`

---

# Page: Installers & Platform Compatibility

# Installers & Platform Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/desktop/installer/checkWebView2.cs
- apps/desktop/installer/webview2.nsh
- apps/desktop/scripts/localizeMac.ts
- apps/desktop/scripts/packageWindows.ts
- compat/macIntel/build.ts
- compat/macIntel/electrobun.config.ts
- compat/macIntel/updater.ts
- packages/nodes/audioNode/src/index.vue
- packages/nodes/imageNode/src/index.vue
- packages/nodes/videoNode/src/index.vue

</details>



This document details the cross-platform installer scripts, runtime dependency checks, plugin initialization routines, and build compatibility wrappers used to distribute Toonflow across Windows and macOS architectures.

---

## 1. Windows NSIS Installation & WebView2 Runtime Detection

Toonflow packages its Windows distribution using an NSIS installer script (`apps/desktop/installer/installer.nsi`) paired with a dedicated C# helper application (`checkWebView2.cs`) and NSIS macro logic (`webview2.nsh`) to verify and provision the Microsoft Edge WebView2 runtime.

The WebView2 runtime detector (`[apps/desktop/installer/checkWebView2.cs:14-31]()`) invokes the native `WebView2Loader.dll` entry point `GetAvailableCoreWebView2BrowserVersionString` (`[apps/desktop/installer/checkWebView2.cs:24-28]()`). It enforces a minimum runtime version of `120.0.0.0` to guarantee support for modern JavaScript APIs required by the web UI and agent runtime—such as `URL.canParse`, `Map.groupBy`, and `Promise.withResolvers` (`[apps/desktop/installer/checkWebView2.cs:17-17]()`).

| Exit Code | Description | Action Taken by NSIS Script |
|-----------|-------------|----------------------------|
| `0` | Runtime available and meets minimum version (`>= 120.0.0.0`) | Proceed with installation (`[apps/desktop/installer/checkWebView2.cs:103-104]`, `[apps/desktop/installer/webview2.nsh:47-48]()`) |
| `1` | Runtime unavailable / missing | Launch `MicrosoftEdgeWebview2Setup.exe` to install (`[apps/desktop/installer/checkWebView2.cs:94-96]`, `[apps/desktop/installer/webview2.nsh:86-102]()`) |
| `2` | Exception thrown during detection | Abort with error dialog (`[apps/desktop/installer/checkWebView2.cs:77-81]`, `[apps/desktop/installer/webview2.nsh:125-130]()`) |
| `3` | Runtime version outdated (`< 120.0.0.0`) | Request administrator elevation (`runas`) to update WebView2 (`[apps/desktop/installer/checkWebView2.cs:98-102]`, `[apps/desktop/installer/webview2.nsh:53-77]()`) |

Title: "Windows NSIS Installation and WebView2 Verification Flow"
```mermaid
graph TD
    Start["InstallerStartup"] --> InitPlugins["InitPluginsDir apps/desktop/installer/webview2.nsh"]
    InitPlugins --> ExtractCheck["Extract checkWebView2.cs and WebView2Loader.dll"]
    ExtractCheck --> RunCheck["runWebView2Check apps/desktop/installer/webview2.nsh"]
    RunCheck --> CheckResult{"Exit Code?"}
    
    CheckResult -->|"0: Success"| Proceed["ProceedWithInstallation apps/desktop/installer/webview2.nsh"]
    CheckResult -->|"1: Missing"| LaunchSetup["MicrosoftEdgeWebview2Setup.exe apps/desktop/installer/webview2.nsh"]
    CheckResult -->|"3: Outdated"| ElevateSetup["ExecShellWait runas apps/desktop/installer/webview2.nsh"]
    CheckResult -->|"2: Error"| AbortErr["webView2Abort apps/desktop/installer/webview2.nsh"]
    
    LaunchSetup --> Reverify["recheckWebView2 apps/desktop/installer/webview2.nsh"]
    ElevateSetup --> Reverify
    Reverify --> RecheckResult{"Exit Code == 0?"}
    RecheckResult -->|"Yes"| Proceed
    RecheckResult -->|"No"| PromptManual["Prompt Manual Download & Abort"]
```

Sources: `[apps/desktop/installer/checkWebView2.cs:14-110]()`, `[apps/desktop/installer/webview2.nsh:22-130]()`

---

## 2. Plugin Seeding & Installation Initialization

Upon completing file extraction on Windows, package scripts build and invoke `initializeInstall.ts` (`[apps/desktop/installer/initializeInstall.ts:1]()`) to bootstrap the local user environment.

The initialization script performs the following operations:
1. Validates absolute path arguments passed via `process.argv` for the installation directory, desktop directory, and start menu programs directory.
2. Reads and validates the release channel and app metadata from version manifests.
3. Writes the uninstaller configuration and installation nonces.
4. Clears existing `initialized` marker files inside data subdirectories (`nodes`, `tools`, `providers`) to force synchronization of built-in assets while preserving user modifications to skills.

At runtime, server initialization utilities check the target directory marker against the expected revision, safely synchronizing single-file updates via atomic temporary copies.

Title: "Plugin Seeding and Initialization Pipeline"
```mermaid
graph TD
    NSIS["packageWindows.ts apps/desktop/scripts/packageWindows.ts"] --> Script["initializeInstall.ts apps/desktop/installer/initializeInstall.ts"]
    Script --> ReadVersion["Read Version Manifest"]
    ReadVersion --> WriteUninstall["Write Uninstall Configuration"]
    WriteUninstall --> ClearMarkers["Clear initialized Markers in nodes, tools, providers"]
    ClearMarkers --> AppLaunch["Application Server Startup"]
    AppLaunch --> InitPlugins["initializePlugins.ts apps/server/src/utils/plugins/initialize.ts"]
    InitPlugins --> CheckMarker{"Marker Exists & Matches Revision?"}
    CheckMarker -->|"Yes"| Skip["Skip Synchronization"]
    CheckMarker -->|"No"| SyncFiles["Atomically Copy Built-in Plugins"]
    SyncFiles --> WriteMarker["Write New initialized Marker"]
```

Sources: `[apps/desktop/scripts/packageWindows.ts:28-38]()`, `[apps/server/src/utils/plugins/initialize.ts:1-45]()`

---

## 3. macOS Localization & Signing

For macOS distributions, Toonflow packages application bundles using Electrobun and custom post-build scripts to ensure proper localization and metadata compliance.

The localization script `localizeMac.ts` (`[apps/desktop/scripts/localizeMac.ts:1-39]()`) executes when `ELECTROBUN_OS === "macos"` (`[apps/desktop/scripts/localizeMac.ts:4-4]()`). It locates the `.app` bundle via `ELECTROBUN_WRAPPER_BUNDLE_PATH` (`[apps/desktop/scripts/localizeMac.ts:8-12]()`), parses `Contents/Info.plist`, and injects Simplified Chinese localization keys:
- `CFBundleDevelopmentRegion`: set to `<string>zh-Hans</string>` (`[apps/desktop/scripts/localizeMac.ts:22-22]()`).
- `CFBundleLocalizations`: set to `<array><string>zh-Hans</string></array>` (`[apps/desktop/scripts/localizeMac.ts:23-23]()`).
- Generates `Contents/Resources/zh-Hans.lproj/InfoPlist.strings` containing localized bundle and display names (`[apps/desktop/scripts/localizeMac.ts:34-38]()`).

Code signing and notarization parameters are configured via `electrobun.config.ts` profiles, specifying icon sets and security flags (`[compat/macIntel/electrobun.config.ts:25-31]()`).

Sources: `[apps/desktop/scripts/localizeMac.ts:1-39]`, `[compat/macIntel/electrobun.config.ts:25-38]()`

---

## 4. Intel-Mac Compatibility Build (`compat/macIntel`)

To support legacy macOS x64 (Intel) hardware alongside native Apple Silicon builds, Toonflow provides a specialized compatibility wrapper located under `compat/macIntel` (`[compat/macIntel/build.ts:1-46]()`).

Because modern Electrobun targets primarily Apple Silicon, the compatibility script establishes an isolated build environment:
1. **Environment Validation**: Enforces execution on `darwin` platforms with `x64` architecture (`[compat/macIntel/build.ts:13-15]()`).
2. **Directory Generation**: Clears and provisions `compat/macIntel/generated/` with dynamic configuration derived from shared settings (`[compat/macIntel/build.ts:16-22]()`).
3. **SDK Compatibility Proxy**: Generates a compatibility wrapper `electrobun.ts` that maps Electrobun v1.18.1 runtime utilities (such as `Utils.quit()`) to match expected signatures (`[compat/macIntel/build.ts:23-30]()`).
4. **Source Code Transformation**: Copies `apps/desktop/src` into the generated workspace and rewrites import specifiers (`electrobun/main` and `@toonflow/*`) to resolve relative workspace paths correctly (`[compat/macIntel/build.ts:36-44]()`).
5. **Compilation**: Invokes the local Electrobun CLI to compile the Intel binary artifact (`[compat/macIntel/build.ts:45-46]()`).

Title: "Intel-Mac Compatibility Build Architecture"
```mermaid
graph TD
    CLI["build.ts compat/macIntel/build.ts"] --> Validate["Validate macOS x64 Environment compat/macIntel/build.ts"]
    Validate --> GenDir["Clean & Create generated/ Directory compat/macIntel/build.ts"]
    GenDir --> GenConfig["Write generated/config.json compat/macIntel/build.ts"]
    GenConfig --> GenProxy["Generate generated/electrobun.ts Proxy compat/macIntel/build.ts"]
    GenProxy --> TransformSrc["Copy & Transform apps/desktop/src Imports compat/macIntel/build.ts"]
    TransformSrc --> RunElectrobun["Execute electrobun build --env=stable compat/macIntel/build.ts"]
    RunElectrobun --> OutputArtifact["Generate build/desktop/artifacts/macX64 Artifacts compat/macIntel/electrobun.config.ts"]
```

Sources: `[compat/macIntel/build.ts:1-46]`, `[compat/macIntel/electrobun.config.ts:1-38]`, `[compat/macIntel/updater.ts:1-20]()`

---

# Page: Backend Server

# Backend Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/app.ts
- apps/server/src/router.ts
- apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue
- bun.lock
- package.json
- packages/nodeScaffold/package.json
- packages/nodeScaffold/readme.md
- packages/nodeScaffold/src/runtime.ts
- packages/providers/src/media/compshare.ts
- packages/toolScaffold/readme.md
- packages/tools/browser/src/host.ts

</details>



This page provides a high-level overview of the `apps/server` Express application package in the Toonflow monorepo. The backend server manages application lifecycle assembly, HTTP API routing, persistent JSON configuration storage, workspace file and asset services, as well as media generation and FFmpeg integrations [apps/server/src/app.ts:18-118]().

For detailed technical specifications, see the child pages:
- [App Assembly & API Routing](#3.1)
- [Configuration & Settings Storage](#3.2)
- [Workspaces & File Services](#3.3)
- [Media Generation & FFmpeg](#3.4)

## Backend Architecture Overview

The backend is structured around an Express application initialized via `createApp()` in `apps/server/src/app.ts`, exposing a modular route tree registered through `router.default()` in `apps/server/src/router.ts`. It integrates configuration management via `conf`, secure file operations for workspaces, and media processing pipelines.

```mermaid
graph TB
    subgraph "Code Entity Space: apps/server"
        AppTs["createApp() apps/server/src/app.ts"]
        Router["router.default() apps/server/src/router.ts"]
        ConfStore["conf JSON Store TOONFLOW_DATA_DIR"]
        WorkspaceFiles["Workspace File Services utils/workspace/files.ts"]
        MediaGen["Media Generation utils/media/provider.ts"]
    end

    AppTs -->|"mounts"| Router
    AppTs -->|"initializes"| ConfStore
    AppTs -->|"exposes"| WorkspaceFiles
    AppTs -->|"invokes"| MediaGen
```

Sources: [apps/server/src/app.ts:18-118](), [apps/server/src/router.ts:131-147]()

---

## Request Routing and Lifecycle Mapping

To bridge natural language concepts to concrete code entities in the server module, the request lifecycle maps incoming HTTP requests through Express middleware pipelines down to specific route handlers defined in `apps/server/src/router.ts`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ClientReq[""Client HTTP Request""]
        Middleware[""Request Middleware (CORS, i18n, Parsers)""]
        RouteDispatch[""API Route Dispatcher""]
    end

    subgraph "Code Entity Space"
        ExpressApp[""express() in apps/server/src/app.ts""]
        LangMiddleware[""languageRequest in lib/i18n.ts""]
        RouterModules[""router.default() in apps/server/src/router.ts""]
    end

    ClientReq --> ExpressApp
    ExpressApp --> LangMiddleware
    LangMiddleware --> RouterModules
```

Sources: [apps/server/src/app.ts:73-104](), [apps/server/src/router.ts:131-147]()

---

## 3.1. App Assembly & API Routing

The server application entry point builds the Express app by configuring middleware (CORS, body parsers with limits up to `100mb`, language/locale handling, and desktop integration headers) and mounting all API route modules [apps/server/src/app.ts:73-105](). Routes span domains such as agent sessions, assets, AI generation, desktop hooks, extensions, FFmpeg utilities, MCP integration, nodes, plugins, providers, settings, skills, tools, and workspaces [apps/server/src/router.ts:131-147]().

For detailed documentation on `createApp()`, middleware pipelines, response formatting, and the complete route tree, see [App Assembly & API Routing](#3.1).

Sources: [apps/server/src/app.ts:1-118](), [apps/server/src/router.ts:1-147]()

---

## 3.2. Configuration & Settings Storage

Application state and configuration are persisted using the `conf` JSON store, directed by the `TOONFLOW_DATA_DIR` environment variable [apps/server/src/app.ts:41-43](). This store handles settings, tool configurations, node configurations, extension settings, remote connections, A2A configurations, and update attempt tracking.

For details on the persistence schema, legacy key cleanup, settings save routes, and frontend integration, see [Configuration & Settings Storage](#3.2).

Sources: [apps/server/src/app.ts:40-45]()

---

## 3.3. Workspaces & File Services

Toonflow manages user projects through isolated workspace directories. The server provides robust file read/write/lock APIs, asset storage management, and static file serving capabilities [apps/server/src/app.ts:105]() alongside mention source resolution.

For details on workspace directory layouts, file locking mechanisms, asset routes, and the frontend `workspaceFiles` library, see [Workspaces & File Services](#3.3).

Sources: [apps/server/src/app.ts:83](), [apps/server/src/app.ts:105]()

---

## 3.4. Media Generation & FFmpeg

Server-side media generation coordinates requests to various AI media providers, parsing model declarations, validating schemas, and handling error reporting. It works alongside the `@toonflow/ffmpeg` package to provide audio conversion and FFmpeg execution utilities [apps/server/src/app.ts:83]().

For comprehensive details on media generation pipelines, model listing endpoints, runtime backends, and `nodeFfmpeg` helpers, see [Media Generation & FFmpeg](#3.4).

Sources: [apps/server/src/app.ts:83](), [packages/providers/src/media/compshare.ts:1-100]()

---

# Page: App Assembly & API Routing

# App Assembly & API Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/desktop/installer/initializeInstall.ts
- apps/server/src/app.ts
- apps/server/src/router.ts
- apps/server/src/utils/plugins/initialize.ts
- apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue
- bun.lock
- package.json
- packages/nodeScaffold/package.json
- packages/nodeScaffold/readme.md
- packages/nodeScaffold/src/runtime.ts
- packages/providers/src/media/compshare.ts
- packages/providers/src/media/metaso.ts
- packages/toolScaffold/readme.md
- packages/tools/browser/src/host.ts

</details>



This section documents the backend server assembly function `createApp`, middleware configuration, standard response formatting, global error handling, and the complete route tree under `src/routes` within `apps/server`.

---

## 1. Backend Assembly (`createApp`)

The backend server is assembled via `createApp` defined in `apps/server/src/app.ts`. This function initializes the environment, sets up persistent directory paths, resolves fallback localizations, seeds built-in plugins, configures an Express instance, and registers all API routing modules and sub-routers.

```mermaid
graph TB
    Start[""createApp() Called""] --> Env[""Set TOONFLOW_DATA_DIR""]
    Env --> Conf[""Load conf store""]
    Conf --> Plugins[""Initialize Plugins (tools, nodes, ext, providers, skills)""]
    Plugins --> Express[""Create Express App""]
    Express --> Middleware[""Apply Middleware (CORS, i18n, body parsers)""]
    Middleware --> AI[""Initialize AI Models initializeProviderModels()""]
    AI --> Router[""Register API Routes router.default(app)""]
    Router --> MCP[""Mount MCP & A2A Routers""]
    MCP --> Static[""Serve Static Web UI""]
    Static --> ErrorHandler[""Register Global Error Handler""]
    ErrorHandler --> Return[""Return Express App""]

    subgraph "Initialization Steps"
        Env
        Conf
        Plugins
        AI
    end

    subgraph "Routing & Services"
        Router
        MCP
        Static
    end
```
*Sources: [apps/server/src/app.ts:18-118]()*

### Key Initialization Steps

- **Data Directory Resolution**: When `dataDirectory` is passed, `process.env.TOONFLOW_DATA_DIR` is set, and the `conf` persistent JSON store is loaded [apps/server/src/app.ts:41-43]().
- **Localization Fallback**: The locale fallback is registered using the configured UI language or auto-detected from the system [apps/server/src/app.ts:44-45]().
- **Plugin Seeding**: Built-in and workspace-scoped plugins (tools, nodes, extensions, media providers, skills, and agent teams) are initialized through `initializePlugins` and `initializeExt` [apps/server/src/app.ts:46-72]().
- **AI Model Initialization**: Provider models are loaded and registered via `initializeProviderModels()` [apps/server/src/app.ts:88-89]().

Sources: [apps/server/src/app.ts:18-118]()

---

## 2. Middleware & Response Format

The Express application uses a structured middleware stack to process requests, manage payload sizes, handle localization, and enforce response formatting consistency.

### Middleware Stack
- **CORS**: Enabled globally via `cors()` [apps/server/src/app.ts:80]().
- **Logging**: Development logging via `morgan("dev")` when `getRuntimePlatform().development` is true [apps/server/src/app.ts:76-79]().
- **Localization**: Request-level locale resolution via `languageRequest` [apps/server/src/app.ts:81]().
- **Payload Limits**: 
  - `/a2a` accepts JSON payloads up to `2mb` [apps/server/src/app.ts:82]().
  - Raw binary streams (`application/octet-stream`) are parsed for workspace file writes and asset saves up to `100mb` [apps/server/src/app.ts:83]().
  - Standard JSON and URL-encoded bodies are parsed up to `100mb` [apps/server/src/app.ts:84-85]().
- **Desktop Routing**: Desktop bridge requests are routed via `desktopRequest` at `/api/desktop` [apps/server/src/app.ts:86]().

### Global Error Handling
Uncaught errors and validation failures are caught by a centralized error-handling middleware [apps/server/src/app.ts:108-113](). 
- `z.ZodError` instances are transformed into `400` responses containing translated issue descriptions via `errorFromCause` [apps/server/src/app.ts:9-11](), [apps/server/src/app.ts:111-112]().
- Standard Node.js error codes and custom runtime exceptions are mapped to appropriate HTTP status codes with structured JSON error payloads [apps/server/src/app.ts:108-113]().

Sources: [apps/server/src/app.ts:1-118]()

---

## 3. API Routing Tree (`src/router.ts`)

API endpoints are organized into functional sub-domains under `src/routes/`. The central router registry in `apps/server/src/router.ts` imports over 100 route modules and mounts them onto the Express app [apps/server/src/router.ts:1-131]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        Concept1[""Create/Manage Agent Session""]
        Concept2[""Execute AI Media Generation""]
        Concept3[""Manage Workspace Files""]
        Concept4[""Configure Providers & Settings""]
    end

    subgraph "Code Entity Space"
        Route1[""/api/agent/*""]
        Handler1[""src/routes/agent/""]
        
        Route2[""/api/ai/*""]
        Handler2[""src/routes/ai/""]
        
        Route3[""/api/workspaces/*""]
        Handler3[""src/routes/workspaces/""]
        
        Route4[""/api/settings/*""]
        Handler4[""src/routes/settings/""]
    end

    Concept1 -.-> Route1
    Route1 --> Handler1
    
    Concept2 -.-> Route2
    Route2 --> Handler2
    
    Concept3 -.-> Route3
    Route3 --> Handler3
    
    Concept4 -.-> Route4
    Route4 --> Handler4
```
*Sources: [apps/server/src/router.ts:1-131]*

### Functional Domain Summary

The route modules are organized into the following domains:

| Domain Prefix | Description | Key Modules |
| :--- | :--- | :--- |
| `/api/agent` | Agent session management, messaging, tool execution, and mentions | `agent`, `answer`, `canvasResult`, `create`, `get`, `list`, `mentionSource`, `message`, `rename`, `skills` [apps/server/src/router.ts:3-12]() |
| `/api/agents` | Multi-agent teams, A2A synchronization, and team configuration | `agents/a2a/*`, `connect`, `get`, `install`, `read`, `save`, `setEnabled`, `uninstall` [apps/server/src/router.ts:13-19]() |
| `/api/ai` | Direct text generation, media generation, and model catalog | `ai/generate`, `ai/media/generate`, `ai/media/models`, `ai/models` [apps/server/src/router.ts:20-28]() |
| `/api/assets` | Workspace asset file storage, listing, and manipulation | `assets/list`, `assets/mkdir`, `assets/read`, `assets/remove`, `assets/rename`, `assets/save` [apps/server/src/router.ts:27-32]() |
| `/api/desktop` | Native desktop integration (clipboard, window, DevTools, updates) | `desktop/clipboard/*`, `desktop/devtools`, `desktop/openUrl`, `desktop/update/*` [apps/server/src/router.ts:35-51]() |
| `/api/ext` | File extension plugin handlers and installers | `ext/install`, `ext/list`, `ext/read`, `ext/save`, `ext/setEnabled`, `ext/uninstall` [apps/server/src/router.ts:50-55]() |
| `/api/ffmpeg` | FFmpeg execution, download management, and progress streaming | `ffmpeg/cancel`, `ffmpeg/download`, `ffmpeg/events`, `ffmpeg/execute`, `ffmpeg/progress`, `ffmpeg/status` [apps/server/src/router.ts:56-63]() |
| `/api/mcp` | Model Context Protocol control plane and resource endpoints | `mcp/control/*`, `mcp/skill`, `mcp/status` [apps/server/src/router.ts:64-68]() |
| `/api/nodes` | Canvas node plugin management and file storage | `nodes/files`, `nodes/get`, `nodes/install`, `nodes/save`, `nodes/setEnabled`, `nodes/uninstall` [apps/server/src/router.ts:75-80]() |
| `/api/plugins` | Plugin packaging and export operations | `plugins/export` [apps/server/src/router.ts:81]() |
| `/api/providers` | AI language and media provider configurations and debugging | `providers/debug/*`, `providers/media/*`, `providers/models` [apps/server/src/router.ts:82-90]() |
| `/api/settings` | Persistent configuration, personalization, and system prompts | `settings/get`, `settings/personalization/*`, `settings/save`, `settings/systemPrompt` [apps/server/src/router.ts:89-95]() |
| `/api/skills` | Markdown skill file management, installation, and organization | `skills/create`, `skills/get`, `skills/install`, `skills/list`, `skills/move`, `skills/order`, `skills/read`, `skills/save`, `skills/uninstall` [apps/server/src/router.ts:99-110]() |
| `/api/tools` | Tool plugin management, client execution, and renderers | `tools/client`, `tools/get`, `tools/install`, `tools/renderers`, `tools/save`, `tools/setEnabled`, `tools/uninstall` [apps/server/src/router.ts:111-117]() |
| `/api/workspaces` | Workspace directory validation, file read/write/lock, and directory selectors | `workspaces/check`, `workspaces/files/*`, `workspaces/list`, `workspaces/selectDirectory` [apps/server/src/router.ts:116-129]() |

Sources: [apps/server/src/router.ts:1-131]()

---

# Page: Configuration & Settings Storage

# Configuration & Settings Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/routes/settings/save.ts
- apps/server/src/utils/ai/index.ts
- apps/server/src/utils/ai/initialize.ts
- apps/server/src/utils/conf/index.ts
- apps/web/src/components/settings/tfAccount.vue
- apps/web/src/components/updateBox.md
- apps/web/src/pages/hello/index.vue
- apps/web/src/stores/settings.ts
- packages/providers/src/media/apiMart.ts

</details>



## Purpose & Scope

This page covers the configuration architecture and persistent settings storage system in Toonflow. It details the `conf`-backed JSON store (`settings`, `disabledSkills`, `toolConfigs`, `nodeConfigs`, `extConfigs`, `remoteConnections`, `a2a`, `desktopUpdateAttempt`, and `mobileLink`), environment-based data directory resolution via `TOONFLOW_DATA_DIR`, legacy settings cleanup routines and node menu sanitization, the backend settings save route with Zod validation, and the Vue 3 frontend settings store and local persistence layer.

---

## 1. Conf-Based Persistent JSON Store

The backend configuration is anchored by a persistent JSON file store managed via the `conf` library [apps/server/src/utils/conf/index.ts:1-22](). The store is instantiated with strict file permissions (`0o600`) and watch mode enabled to synchronize file changes across runtime components [apps/server/src/utils/conf/index.ts:17-22]().

```mermaid
graph TB
    subgraph "Storage Configuration Space"
        ConfInstance["conf instance<br/>(apps/server/src/utils/conf/index.ts:17)"]
        DataDir["TOONFLOW_DATA_DIR<br/>(apps/server/src/utils/conf/index.ts:12)"]
    end

    subgraph "Managed Schema Keys"
        Settings["settings<br/>(Global UI, general, customProviders)"]
        DisabledSkills["disabledSkills<br/>(List of disabled skills)"]
        ToolConfigs["toolConfigs<br/>(Plugin tool-specific state)"]
        NodeConfigs["nodeConfigs<br/>(Canvas node configuration)"]
        ExtConfigs["extConfigs<br/>(File extension configurations)"]
        Remote["remoteConnections<br/>(RemoteTeam records)"]
        A2A["a2a<br/>(A2aSettings protocol config)"]
        UpdateAttempt["desktopUpdateAttempt<br/>(desktopUpdateAttempt status)"]
        MobileLink["mobileLink<br/>(MobileLinkConfig config)"]
    end

    DataDir --> ConfInstance
    ConfInstance --> Settings
    ConfInstance --> DisabledSkills
    ConfInstance --> ToolConfigs
    ConfInstance --> NodeConfigs
    ConfInstance --> ExtConfigs
    ConfInstance --> Remote
    ConfInstance --> A2A
    ConfInstance --> UpdateAttempt
    ConfInstance --> MobileLink
```

Sources: [apps/server/src/utils/conf/index.ts:1-22]()

---

## 2. Data Directory Resolution (`TOONFLOW_DATA_DIR`)

Application state and configuration files are isolated inside a dedicated storage directory. The path is resolved dynamically during module initialization:

1. **Environment Override:** Checks `process.env.TOONFLOW_DATA_DIR` [apps/server/src/utils/conf/index.ts:12]().
2. **Default Fallback:** Defaults to the `data/` directory located at the project root (`../../../../data` relative to the conf utility) [apps/server/src/utils/conf/index.ts:12]().
3. **Directory Creation:** Ensures recursive creation using `mkdirSync` and normalizes the path with `realpathSync`, subsequently re-exporting the finalized path back into `process.env.TOONFLOW_DATA_DIR` [apps/server/src/utils/conf/index.ts:12-15]().

Sources: [apps/server/src/utils/conf/index.ts:12-15]()

---

## 3. Legacy Key Cleanup & Node Menu Sanitization

To maintain schema compatibility across upgrades, Toonflow executes sanitization checks on startup and during save operations. 

- **`removeLegacySettings`**: Purges deprecated configuration nodes (such as old developer confirmations, system prompts stored under general blocks, and legacy store keys) without affecting user plugins or custom provider configurations [apps/server/src/utils/conf/index.ts:24-34]().
- **`cleanNodeMenuSettings`**: Cleans and serializes custom node menu layouts based on installed remote node files under the `nodes` directory [apps/server/src/utils/conf/index.ts:36-57]().

```mermaid
graph LR
    subgraph "Sanitization Pipeline"
        RawSettings["Raw Settings Record<br/>(apps/server/src/utils/conf/index.ts:24)"]
        CheckLegacy{"Contains Legacy Keys?<br/>developerConfirmed / systemPrompt"}
        DeleteKeys["Reflect.deleteProperty()<br/>(apps/server/src/utils/conf/index.ts:27)"]
        CleanNodeMenu["cleanNodeMenuSettings()<br/>(apps/server/src/utils/conf/index.ts:36)"]
        CleanSettings["Sanitized Settings Store"]
    end

    RawSettings --> CheckLegacy
    CheckLegacy -->|"Yes"| DeleteKeys
    CheckLegacy -->|"No"| CleanNodeMenu
    DeleteKeys --> CleanNodeMenu
    CleanNodeMenu --> CleanSettings
```

Sources: [apps/server/src/utils/conf/index.ts:24-57]()

---

## 4. Settings Save Route

Modifications to backend configurations are processed by a dedicated REST endpoint `PUT /` handled in `apps/server/src/routes/settings/save.ts` [apps/server/src/routes/settings/save.ts:11]().

### Validation and Execution Flow

1. **Request Validation:** Incoming payloads are filtered through Zod schemas using `validateFields`, validating constraints such as maximum system prompt lengths (`maxSystemPromptLength`), allowed desktop update sources (`official`, `github`, `custom`), custom update URL formatting, and MCP parameters [apps/server/src/routes/settings/save.ts:11-19]().
2. **App Request Verification:** Enforces security policies via `u.mcpControl.assertAppRequest(req)` [apps/server/src/routes/settings/save.ts:20]().
3. **Pruning & Persistence:** Strips obsolete keys via `u.removeLegacySettings`, cleans node menu settings via `u.cleanNodeMenuSettings`, captures the previous configuration state, and commits the new settings to the `conf` store [apps/server/src/routes/settings/save.ts:21-25]().
4. **Runtime Refresh:** Triggers asynchronous model provider refreshes (`u.ai.refreshProviderModels`) and reloads the Model Context Protocol runtime (`u.mcpRuntime.reloadMcpRuntime`) before returning a success response containing model updates and node menu state [apps/server/src/routes/settings/save.ts:26-27]().

```mermaid
graph TB
    subgraph "API Routing Space"
        Route["PUT /api/settings/save<br/>(apps/server/src/routes/settings/save.ts:11)"]
        ZodValidate["validateFields Zod Schema<br/>(apps/server/src/routes/settings/save.ts:11)"]
    end

    subgraph "Execution Space"
        RemoveLegacy["u.removeLegacySettings()<br/>(apps/server/src/utils/conf/index.ts:24)"]
        CleanMenu["u.cleanNodeMenuSettings()<br/>(apps/server/src/utils/conf/index.ts:36)"]
        ConfSet["u.conf.set('settings')<br/>(apps/server/src/utils/conf/index.ts)"]
        RefreshAI["u.ai.refreshProviderModels()<br/>(apps/server/src/utils/ai/initialize.ts:53)"]
        ReloadMCP["u.mcpRuntime.reloadMcpRuntime()"]
    end

    Route --> ZodValidate
    ZodValidate --> RemoveLegacy
    RemoveLegacy --> CleanMenu
    CleanMenu --> ConfSet
    ConfSet --> RefreshAI
    ConfSet --> ReloadMCP
```

Sources: [apps/server/src/routes/settings/save.ts:11-28](), [apps/server/src/utils/conf/index.ts:24-57](), [apps/server/src/utils/ai/initialize.ts:53-64]()

---

## 5. Frontend Settings Store & Persistence

The Vue 3 frontend manages global configuration state and local synchronization through `apps/web/src/stores/settings.ts` [apps/web/src/stores/settings.ts:10-120]().

### Key Features and Store Architecture

- **Reactive State (`settings`):** Exposes a reactive `settings` reference holding the complete configuration tree [apps/web/src/stores/settings.ts:10]().
- **Settings Storage Proxy (`settingsStorage`):** Implements a storage interface that bridges local state persistence with `localStorage`, migrating legacy browser values when necessary [apps/web/src/stores/settings.ts:16-28]().
- **Computed Sub-Stores:** Provides strongly-typed getters for specific panels, including `uiSettings`, `generalSettings`, `privacySettings`, and `customProviders` [apps/web/src/stores/settings.ts:31-95]().
- **Asynchronous Initialization (`loadSettings`):** Fetches the latest configuration snapshot from `/api/settings/get` on application start and marks the store as ready [apps/web/src/stores/settings.ts:101-112]().
- **Queued Saves (`saveSettings`):** Uses a promise chain (`saveQueue`) to serialize configuration updates, sending `PUT` requests to `/api/settings/save` and updating model providers or local node menus upon success [apps/web/src/stores/settings.ts:13-120]().

Sources: [apps/web/src/stores/settings.ts:10-120]()

---

# Page: Workspaces & File Services

# Workspaces & File Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/mentionSources.ts
- apps/web/src/components/agent/mentionMenu.vue
- apps/web/src/components/agent/mentionSources.ts
- apps/web/src/components/markdownImage.vue
- apps/web/src/components/messageMarkdown.vue
- apps/web/src/lib/workspaceFiles.ts
- apps/web/src/router/index.ts
- apps/web/src/stores/hello.ts
- apps/web/src/stores/workspace.ts

</details>



This page documents the workspace management architecture, file read/write/lock APIs (`packages/file access.ts`, `bun.ts`, `renameExclusive.ts`), asset storage, file HTTP serving, mention sources/files, and the frontend `workspaceFiles` library and `workspaceStore`.

---

## 1. Workspace Directories & Store (`workspaceStore`)

Toonflow workspaces represent user project directories containing canvas `.json` files, text assets, and local media folders. The frontend state is managed by `useWorkspaceStore` in `apps/web/src/stores/workspace.ts`, which tracks the active `Project`, project lists, and pending agent messages [apps/web/src/stores/workspace.ts:6-16]().

When opening a project, the frontend invokes `openProject(path)` which issues an HTTP `GET` request to `/api/workspaces/check` with the directory path and workspace headers [apps/web/src/stores/workspace.ts:17-20](). Upon successful validation, the project is added to the front of `projectList` and persisted via Pinia persistence under `toonflow.projectList` [apps/web/src/stores/workspace.ts:27-51]().

```mermaid
graph TD
    UserAction["UserAction"] -->| "openProject(path)" | StoreEntity["useWorkspaceStore"]
    StoreEntity -->| "GET /api/workspaces/check" | RouteEntity["ServerWorkspaceRoute"]
    RouteEntity -->| "validate path" | FileSys["Filesystem"]
    FileSys -->| "return directory" | RouteEntity
    RouteEntity -->| "200 OK" | StoreEntity
    StoreEntity -->| "Update project.value & persist" | PiniaStore["PiniaStore"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: Workspace Opening and Validation Code Flow*
Sources: [apps/web/src/stores/workspace.ts:12-32]()

---

## 2. Workspace File Read/Write & Locking APIs (`workspaceFiles`)

The backend exposes file operations through utilities and route handlers that rely on path security checks and file locking mechanisms. 

### Frontend Workspace Files Client (`useWorkspaceFiles`)
The frontend library `useWorkspaceFiles` (`apps/web/src/lib/workspaceFiles.ts`) exposes an Axios client configured with the base path `/api/workspaces/files` and workspace headers [apps/web/src/lib/workspaceFiles.ts:8]() to perform operations such as:
- `list(path)`: Lists directory entries [apps/web/src/lib/workspaceFiles.ts:34-37]().
- `read(path)` / `readText(path)` / `readJson(path)`: Reads raw binary buffers, text strings, or parsed JSON objects [apps/web/src/lib/workspaceFiles.ts:39-96]().
- `readTextSnapshot(path)` / `writeTextSnapshot(path)`: Manages text snapshots with revision tracking and encodings [apps/web/src/lib/workspaceFiles.ts:98-114]().
- `write(path)` / `writeJson(path)`: Writes files or JSON structures with optional exclusive locking [apps/web/src/lib/workspaceFiles.ts:116-124]().
- `acquireUrl(path, mimeType)`: Creates and manages object URLs for media preview, handling reference counting and automatic revocation [apps/web/src/lib/workspaceFiles.ts:50-76]().

```mermaid
graph TD
    ClientLib["useWorkspaceFiles"] -->| "GET /read or PUT /write" | FileRoute["WorkspaceFilesRoute"]
    FileRoute -->| "resolveWorkspacePath()" | PathResolver["resolveWorkspacePath"]
    PathResolver -->| "lockWorkspaceFiles()" | FileLock["FilesystemLock"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: Workspace File Client Interaction and Locking Pipeline*
Sources: [apps/web/src/lib/workspaceFiles.ts:34-124]()

---

## 3. Asset Storage & File HTTP Serving

Global assets and workspace-local media are handled via designated directories. Files served to the web frontend (such as markdown images via `markdownImage.vue` [apps/web/src/components/markdownImage.vue:1]()) utilize `useWorkspaceFiles(directory).acquireUrl(path)` to fetch blobs from the server and render ephemeral object URLs [apps/web/src/components/markdownImage.vue:34-42]().

When importing remote images or referencing local paths, `markdownImage.vue` manages component context and cleanup handlers through `onCleanup` to revoke object URLs and avoid memory leaks [apps/web/src/components/markdownImage.vue:31-33]().

Sources: [apps/web/src/components/markdownImage.vue:7-50](), [apps/web/src/lib/workspaceFiles.ts:50-76]()

---

## 4. Mention Sources & Files Integration

Agents can reference canvas nodes, node outputs, and asset files through structured mentions (`AgentMention`). These are processed by backend source resolvers and frontend mention components.

- **Mention Sources (`apps/server/src/agent/mentionSources.ts`)**: Parses canvas nodes (`mentionNodeOutputs`, `mentionOutputValue`) and queries stored nodes with pagination (`queryMentionNodes`) [apps/server/src/agent/mentionSources.ts:56-110]().
- **Frontend Mention Sources (`apps/web/src/components/agent/mentionSources.ts`)**: Provides `useMentionSources` to fetch canvases, nodes, outputs, and assets via `/api/agent/mentionSource` [apps/web/src/components/agent/mentionSources.ts:8-68]().
- **Mention Menu (`apps/web/src/components/agent/mentionMenu.vue`)**: Implements the UI dropdown menu with virtualized lists for selecting mentions across current canvas, other canvases, and global assets [apps/web/src/components/agent/mentionMenu.vue:1-75]().

Sources: [apps/server/src/agent/mentionSources.ts:56-110](), [apps/web/src/components/agent/mentionSources.ts:8-68](), [apps/web/src/components/agent/mentionMenu.vue:1-75]()

---

# Page: Media Generation & FFmpeg

# Media Generation & FFmpeg

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/package.json
- apps/server/src/routes/ffmpeg/execute.ts
- apps/server/src/utils/ffmpeg/index.ts
- apps/server/src/utils/media/billing.ts
- apps/server/src/utils/media/generation.ts
- apps/server/src/utils/media/provider.ts
- apps/web/src/components/settings/index.vue
- apps/web/src/pages/home/workspacePicker.vue
- packages/ffmpeg/package.json
- packages/ffmpeg/src/index.ts
- packages/ffmpeg/src/runtime.ts
- packages/nodeScaffold/src/nodeFfmpeg.ts
- packages/nodeShared/src/components/mediaPrice.vue
- packages/providers/types.d.ts

</details>



This section details server-side media generation workflows, model listing and discovery routes, dynamic pricing and balance SSE streaming via billing utilities, and the architectural design of the `@toonflow/ffmpeg` package. The system supports multi-backend FFmpeg execution (runtime, browser, and remote) that isolates file access to specific workspaces while enabling secure media processing across both server nodes and frontend canvas components.

---

## 1. Server-Side Media Generation, Model Listing & Billing

Media generation relies on modular provider definitions that coordinate asynchronous AI tasks for video, audio, and image assets. Model endpoints dynamically query provider backends to synchronize available model lists, context windows, and capabilities.

### Model Synchronization & Request Preparation
Language and media model capabilities are queried and refreshed via dedicated Express routes. Media model synchronization is managed by `listMediaModels()` in `apps/server/src/utils/media/generation.ts`, which aggregates installed media provider configurations [apps/server/src/utils/media/generation.ts:33-49](). Reference assets are processed and validated through `readReference()` and `assetBytes()`, ensuring size constraints (up to 100 MB) and strict mime-type checks [apps/server/src/utils/media/generation.ts:51-110]().

Provider files are validated via strict regex rules and transpiled at runtime in `apps/server/src/utils/media/provider.ts` [apps/server/src/utils/media/provider.ts:19-28](). This module also provides core media tools (`inspectImage`, `resizeImage`) injected into provider execution contexts [apps/server/src/utils/media/provider.ts:68-96]().

```mermaid
graph TD
    subgraph "Media Generation Pipeline"
        Client["API Client / Node"] -->|POST /api/providers/media/models| RouteMedia["apps/server/src/routes/providers/media/models.ts"]
        RouteMedia -->|listMediaModels| Gen["apps/server/src/utils/media/generation.ts"]
        Gen -->|listMediaProviders| Prov["apps/server/src/utils/media/provider.ts"]
        Gen -->|readReference & assetBytes| Workspace["Workspace Filesystem"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Media Model Listing and Generation Flow.*

Sources:
- `apps/server/src/utils/media/generation.ts` [apps/server/src/utils/media/generation.ts:33-110]()
- `apps/server/src/utils/media/provider.ts` [apps/server/src/utils/media/provider.ts:19-96]()

### Billing and Balance SSE
Billing and token/credit balances are managed by `apps/server/src/utils/media/billing.ts`. The module tracks account balances via `getProviderBalance()` and pushes updates in real-time to connected clients using Server-Sent Events (SSE) via the `publish()` and `refresh()` functions [apps/server/src/utils/media/billing.ts:69-127](). Additionally, `getProviderPrice()` queries upstream pricing models with automatic in-memory caching to estimate task costs before generation is executed [apps/server/src/utils/media/billing.ts:129-149]().

```mermaid
graph TD
    subgraph "Billing & Balance SSE"
        ClientUI["Frontend Balance Store"] -->|GET /api/media/balance| Billing["apps/server/src/utils/media/billing.ts"]
        Billing -->|refresh()| Provider["Runtime Provider getBalance()"]
        Billing -->|publish()| SSE["SSE Stream (Response.write)"]
        SSE -->|BalanceSnapshot| ClientUI
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: Balance Synchronization via Server-Sent Events.*

Sources:
- `apps/server/src/utils/media/billing.ts` [apps/server/src/utils/media/billing.ts:69-149]()

---

## 2. The `@toonflow/ffmpeg` Package Architecture

The `@toonflow/ffmpeg` package provides an abstraction layer over `@renmu/fluent-ffmpeg`, separating execution into distinct runtime, browser, and remote modules [packages/ffmpeg/package.json:1-22]().

The package exposes specialized entry points:
- `./runtime`: Node-side sandboxed factory enforcing path restrictions within a given workspace directory [packages/ffmpeg/src/runtime.ts:18-135]().
- `./remote`: Server-side executor translating command descriptors into native fluent calls [packages/ffmpeg/src/remote.ts:30-92]().
- `./browser`: Client-side proxy serializing fluent method chains into HTTP Server-Sent Events (SSE) requests [packages/ffmpeg/src/browser.ts:42-141]().

Sources:
- `packages/ffmpeg/package.json` [packages/ffmpeg/package.json:1-22]()
- `packages/ffmpeg/src/index.ts` [packages/ffmpeg/src/index.ts:1-25]()

---

## 3. Runtime & Sandbox Backend (`@toonflow/ffmpeg/runtime`)

The runtime backend (`packages/ffmpeg/src/runtime.ts`) wraps fluent-ffmpeg to restrict file system access strictly to the designated workspace directory. 

```mermaid
graph TD
    subgraph "Runtime Sandbox Space"
        CF["createFfmpeg(directory)"] -->|realPathSync| Root["Workspace Root"]
        Root -->|assertWithin| Check["Path Validation"]
        Check -->|Valid| Native["fluent-ffmpeg native prototype"]
        Check -->|Escape Attempt| Err["Throw 403 Forbidden"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 3: Sandboxed FFmpeg Path Resolution Flow.*

The `createFfmpeg(directory)` function validates that all input paths, output targets, and working directories reside inside the workspace root [packages/ffmpeg/src/runtime.ts:18-35](). It checks against directory traversal (`..`), symbolic link breakouts, and restricted Windows device naming conventions [packages/ffmpeg/src/runtime.ts:22-38]().

Sources:
- `packages/ffmpeg/src/runtime.ts` [packages/ffmpeg/src/runtime.ts:1-135]()

---

## 4. Remote & Browser Backends (`@toonflow/ffmpeg/remote` & `browser`)

The browser backend (`packages/ffmpeg/src/browser.ts`) provides a client-side proxy that mimics the fluent-ffmpeg API. Instead of executing commands locally, method chains are recorded and serialized into JSON payloads transmitted via `POST /api/ffmpeg/execute` [packages/ffmpeg/src/browser.ts:32-40]().

On the server side, `executeRemoteFfmpeg` in `packages/ffmpeg/src/remote.ts` receives the serialized call array, reconstructs the command stack against the sandboxed workspace factory, and streams back progress, stdout/stderr, and completion events using Server-Sent Events [packages/ffmpeg/src/remote.ts:30-92]().

```mermaid
graph TD
    subgraph "Client-Server FFmpeg Bridge"
        CB["createBrowserFfmpeg()"] -->|"POST /api/ffmpeg/execute"| Route["apps/server/src/routes/ffmpeg/execute.ts"]
        Route -->|createWorkspaceFfmpeg| Util["apps/server/src/utils/ffmpeg/index.ts"]
        Route -->|executeRemoteFfmpeg| Remote["packages/ffmpeg/src/remote.ts"]
        Remote -->|invoke()| Factory["createFfmpeg()"]
        Factory -->|SSE Stream| CB
    end

    classDef default stroke:#000,fill:none;
```
*Figure 4: Browser-to-Server Execution Pipeline.*

Sources:
- `packages/ffmpeg/src/browser.ts` [packages/ffmpeg/src/browser.ts:1-141]()
- `packages/ffmpeg/src/remote.ts` [packages/ffmpeg/src/remote.ts:1-92]()

---

## 5. FFmpeg Execution Route & Server Utilities

The Express endpoint at `apps/server/src/routes/ffmpeg/execute.ts` handles incoming JSON requests containing fluent method calls, options, and operations [apps/server/src/routes/ffmpeg/execute.ts:30-32](). 

It manages active execution states via an in-memory map (`requests`), supports explicit cancellation via `AbortController`, and maintains SSE keepalive heartbeats [apps/server/src/routes/ffmpeg/execute.ts:28-69](). 

The underlying server utility (`apps/server/src/utils/ffmpeg/index.ts`) monitors tool binaries (`ffmpeg` and `ffprobe`), tracks binary download statuses across various mirrors (`downloadSources`), and initializes sandboxed instances via `createWorkspaceFfmpeg` [apps/server/src/utils/ffmpeg/index.ts:1-84]().

Sources:
- `apps/server/src/routes/ffmpeg/execute.ts` [apps/server/src/routes/ffmpeg/execute.ts:1-79]()
- `apps/server/src/utils/ffmpeg/index.ts` [apps/server/src/utils/ffmpeg/index.ts:1-84]()

---

## 6. Frontend Integration via `useNodeFfmpeg`

Canvas nodes and frontend extensions consume FFmpeg capabilities via the `useNodeFfmpeg` composable defined in `packages/nodeScaffold/src/nodeFfmpeg.ts` [packages/nodeScaffold/src/nodeFfmpeg.ts:6-15](). 

It injects the current workspace directory from Vue's dependency injection context and returns a factory function that creates browser-compatible FFmpeg instances linked to the active workspace session [packages/nodeScaffold/src/nodeFfmpeg.ts:7-14]().

Sources:
- `packages/nodeScaffold/src/nodeFfmpeg.ts` [packages/nodeScaffold/src/nodeFfmpeg.ts:1-15]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/index.ts
- apps/server/src/agent/runtime/sessions.ts
- apps/web/src/components/agent/conversation.vue
- apps/web/src/pages/home/index.vue
- packages/nodes/imageGenerationNode/src/index.vue
- packages/nodes/videoGenerationNode/src/index.vue

</details>



The Agent System in Toonflow coordinates complex, multi-step AI-powered workflows across project generation, canvas orchestration, and media creation. Built on top of the `pi-coding-agent` SDK, the agent runtime handles tool-calling loops, streaming NDJSON event payloads, conversation persistence via JSONL files, and multi-agent delegation.

This is a PARENT page. For detailed implementation details, see the child pages:
- [Agent Runtime & Event Streaming](#4.1) — Document run() in `agent/runtime/index.ts`.
- [Sessions & Conversation Persistence](#4.2) — Explain sessions.ts and JSONL session files under `.agent/sessions`.
- [Agent Tools & Sub-Agents](#4.3) — Document built-in agent tools, delegation.ts, and sub-agent lifecycles.
- [Skills & Teams](#4.4) — Explain the Markdown Skill system and storyboardTeam packages.
- [MCP & A2A Integration](#4.5) — Document the packages/mcp server and remote agent-to-agent router.

---

## Agent Runtime & Event Streaming

The server-side agent runtime is anchored by `run()` in `apps/server/src/agent/runtime/index.ts`, which validates user inputs, text attachments, and canvas mentions before assembling the execution tool chain [apps/server/src/agent/runtime/index.ts:47-64](). Model execution is powered by `pi-coding-agent`, streaming real-time events (`text`, `thinking`, `tool`, `question`, `stats`) back to the client over an Express streaming route [apps/server/src/agent/runtime/index.ts:47-64]().

**Agent Request Lifecycle & Streaming Architecture**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User Prompt & Attachments"]
    end

    subgraph "Server-Side Routing"
        Route["POST /api/agent<br/>apps/server/src/routes/agent.ts"]
    end

    subgraph "Agent Runtime"
        RunFunc["run()<br/>apps/server/src/agent/runtime/index.ts"]
        PiAgent["pi-coding-agent SDK<br/>@earendil-works/pi-coding-agent"]
    end

    subgraph "Code Entity Space"
        NDJSON["NDJSON Response Stream<br/>res.write(AgentEvent)"]
        UIStream["createReplyStream()<br/>apps/web/src/components/agent/replyStream.ts"]
    end

    UserReq --> Route
    Route --> RunFunc
    RunFunc --> PiAgent
    PiAgent --> NDJSON
    NDJSON --> UIStream
```

Sources: `apps/server/src/agent/runtime/index.ts:47-64()`

For full implementation details, see [Agent Runtime & Event Streaming](#4.1).

---

## Sessions & Conversation Persistence

Conversation histories are persisted as JSONL (JSON Lines) files inside `.agent/sessions` within the active workspace directory [apps/server/src/agent/runtime/sessions.ts:38-43](). The session manager handles active session registries, file-level locking via `lockWorkspaceFiles()`, message/turn deletion markers, and context usage calculations [apps/server/src/agent/runtime/sessions.ts:38-94]().

**Natural Language Space to Code Entity Space: Session & File Locking**
```mermaid
graph LR
    subgraph "Natural Language Space"
        ChatSession["User Chat Session & History"]
    end

    subgraph "Agent Logic"
        ActiveReg["getActiveAgentSession()<br/>apps/server/src/agent/runtime/sessions.ts"]
    end

    subgraph "Code Entity Space"
        JSONL["JSONL File Persistence<br/>.agent/sessions/*.jsonl"]
        Lock["lockWorkspaceFiles()<br/>apps/server/src/utils/workspace/files.ts"]
    end

    ChatSession --> ActiveReg
    ActiveReg --> JSONL
    JSONL --> Lock
```

Sources: `apps/server/src/agent/runtime/sessions.ts:38-94()`

For details on session management, see [Sessions & Conversation Persistence](#4.2).

---

## Agent Tools & Sub-Agents

Agents interact with the workspace and external plugins through a defined tool system (`report`, `subAgent`, `memory`, `canvas`, `askUser`, `webFetch`, `workspace`, etc.) [apps/server/src/agent/runtime/index.ts:17-20](). Complex tasks can be delegated to specialized child agents via `runDelegatedAgent()`, which isolates execution while maintaining parent-child reporting channels through `reportToParent()` [apps/server/src/agent/runtime/sessions.ts:103-116]().

**Natural Language Space to Code Entity Space: Delegation & Tool Dispatch**
```mermaid
graph TB
    subgraph "Natural Language Space"
        TaskPrompt["Delegate asset verification to sub-agent"]
    end

    subgraph "Delegation Logic"
        Delegation["runDelegatedAgent()<br/>apps/server/src/agent/runtime/delegation.ts"]
    end

    subgraph "Code Entity Space"
        SubAgentTool["Sub-Agent Execution<br/>apps/server/src/agent/tools/subAgent.ts"]
        Report["reportToParent()<br/>apps/server/src/agent/runtime/sessions.ts"]
    end

    TaskPrompt --> Delegation
    Delegation --> SubAgentTool
    SubAgentTool --> Report
```

Sources: `apps/server/src/agent/runtime/sessions.ts:103-116()`

For tool development and sub-agent lifecycles, see [Agent Tools & Sub-Agents](#4.3).

---

## Skills & Teams

Toonflow supports markdown-based skills (`packages/skills`) defining workflows, instructions, and reference methods that can be injected into agent contexts. Additionally, multi-agent teams (`packages/teams/storyboardTeam`) define structured roles, configuration via `team.json`, member scopes, and specialized knowledge packages.

**Skills and Teams Architecture**
```mermaid
graph LR
    subgraph "Skills & Teams"
        SkillMd["Markdown Skill System<br/>packages/skills"]
        TeamJson["Team Definition<br/>packages/teams/storyboardTeam/team.json"]
    end

    subgraph "Runtime Integration"
        ServerRuntime["Server Skill Resolution<br/>apps/server/src/routes/skills.ts"]
    end

    SkillMd --> ServerRuntime
    TeamJson --> ServerRuntime
```

Sources: `packages/skills/()`

For comprehensive documentation on authoring skills and teams, see [Skills & Teams](#4.4).

---

## MCP & A2A Integration

The Model Context Protocol (MCP) server package (`packages/mcp`) exposes Toonflow's native capabilities, node tools, and workspace services to external MCP-compliant clients. It includes server-side runtime routes and frontend hooks (`useMcpControl`) for managing server connectivity alongside agent-to-agent (A2A) settings and remote routers.

**MCP & A2A Integration Flow**
```mermaid
graph TB
    subgraph "External Clients"
        ExternalClient["MCP Client / Remote Agent"]
    end

    subgraph "MCP Server Package"
        McpServer["packages/mcp server"]
        SkillDef["toonflow SKILL.md"]
    end

    subgraph "Toonflow Backend"
        McpRoutes["Server-side MCP Runtime & Routes"]
    end

    ExternalClient --> McpServer
    McpServer --> SkillDef
    McpServer --> McpRoutes
```

Sources: `packages/mcp/()`

For setup instructions, A2A settings, and API bindings, see [MCP & A2A Integration](#4.5).

---

# Page: Agent Runtime & Event Streaming

# Agent Runtime & Event Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/delegation.ts
- apps/server/src/agent/runtime/index.ts
- apps/server/src/agent/runtime/prompt.ts
- apps/server/src/agent/runtime/resources.ts
- apps/server/src/agent/runtime/sessions.ts
- apps/server/src/agent/runtime/types.ts
- apps/server/src/routes/agent.ts
- apps/server/src/routes/settings/systemPrompt.ts
- apps/web/src/components/agent/conversation.vue
- apps/web/src/components/agent/replyStream.ts
- apps/web/src/components/agent/toolMessage.vue
- apps/web/src/components/agent/types.ts
- apps/web/src/components/settings/panels/developer/index.vue
- apps/web/src/components/settings/panels/developer/systemPromptDialog.vue
- apps/web/src/main.ts
- apps/web/src/pages/home/index.vue
- apps/web/src/types/components.d.ts
- packages/nodes/director3dNode/src/sceneEditor.vue
- packages/nodes/imageGenerationNode/src/index.vue
- packages/nodes/videoGenerationNode/src/index.vue

</details>



This wiki page documents the technical implementation of the server-side AI agent runtime and event streaming pipeline in Toonflow. It covers request validation, attachment processing, tool chain assembly, model execution via the `pi-coding-agent` SDK, session lifecycle management, and the `/api/agent` NDJSON streaming route.

---

## 1. Request Validation & Initialization (`run()`)

The core execution entry point is `run()` defined in `apps/server/src/agent/runtime/index.ts` [apps/server/src/agent/runtime/index.ts:47-64](). It accepts an `AgentOptions` configuration object and a `send` callback for real-time event dispatch.

### Validation Pipeline
Before model execution or session loading occurs, the input parameters undergo strict validation:
- **Mentions & Prompts:** Mentions are parsed via `agentMentionsSchema.parse()` and validated against the prompt tokens [apps/server/src/agent/runtime/index.ts:65-67](). If the prompt, attachments, and mentions are all empty, a `400` error is thrown [apps/server/src/agent/runtime/index.ts:68]().
- **Attachments:** Each attachment path is resolved within the workspace (`resolveWorkspacePath`) and verified against file system stats (`stat`) [apps/server/src/agent/runtime/index.ts:70-75](). Attachments must be non-empty files under 100 MB [apps/server/src/agent/runtime/index.ts:73-75](). Text attachments (`text/plain`) are fully read, decoded as UTF-8, and restricted to a maximum of 100,000 characters (400,000 bytes) [apps/server/src/agent/runtime/index.ts:76-82]().
- **Session State & File Locking:** Sessions are isolated using workspace file locks (`lockWorkspaceFiles`) to prevent concurrent writes to the same `.jsonl` session file [apps/server/src/agent/runtime/index.ts:112](). If an active session has a pending interactive question (`hasPendingAgentQuestion`), incoming messages abort the old execution or steer the existing active session stream [apps/server/src/agent/runtime/index.ts:89-100]().

**Agent Request Lifecycle & Validation Flow**

```mermaid
graph TD
    Req["POST /api/agent (apps/server/src/routes/agent.ts)"] --> Parse["validateFields & Zod Schema Parsing"]
    Parse --> Run["run() (apps/server/src/agent/runtime/index.ts)"]
    Run --> ValMentions["agentMentionsSchema & validateMentionTokens()"]
    Run --> ValAtt["resolveWorkspacePath & File Stat Check"]
    ValAtt --> Lock["lockWorkspaceFiles(.agent/sessions/*.jsonl)"]
    Lock --> Model["createAgentModel() (pi-coding-agent SDK)"]
    Model --> Tools["createAgentTools() & Resource Loader"]

    subgraph "Code Entity Space"
        Run
        ValMentions
        ValAtt
        Lock
        Model
        Tools
    end
```
Sources: [apps/server/src/routes/agent.ts:29-56](), [apps/server/src/agent/runtime/index.ts:47-112](), [apps/server/src/agent/runtime/sessions.ts:13-23]()

---

## 2. Tool Chain Assembly & Resource Injection

Once validation passes, the runtime assembles the tool chain and configures agent resources using the `pi-coding-agent` framework and internal Toonflow extensions.

### Tool & Resource Registration
- **Core Tools:** `createAgentTools()` initializes workspace, canvas, media generation, and web navigation tools [apps/server/src/agent/runtime/index.ts:140]().
- **Global Memory:** If personalization memory is enabled (`isMemoryEnabled()`), `createMemoryTool()` is appended to the tool definitions [apps/server/src/agent/runtime/index.ts:141-145]().
- **Sub-Agent Reporting:** If the session is a delegated sub-agent (`parentFile` and `child` info present), `createReportTool()` is injected to allow task reporting back to the parent session [apps/server/src/agent/runtime/index.ts:146-147]().
- **System Prompts:** `createAgentResources()` configures a `DefaultResourceLoader` that merges user-configured system overrides, global project rules (`AGENTS.md`), memory stores, and skill metadata [apps/server/src/agent/runtime/resources.ts:12-45](). The system prompt builder (`buildSystemPrompt`) injects dynamic environment facts, tool descriptions, and conditional skill guidelines [apps/server/src/agent/runtime/prompt.ts:66-90]().

Sources: [apps/server/src/agent/runtime/index.ts:140-147](), [apps/server/src/agent/runtime/resources.ts:12-48](), [apps/server/src/agent/runtime/prompt.ts:66-90]()

---

## 3. Model Execution & Event Streaming

The model executes via the `pi-coding-agent` execution loop, while runtime events are intercepted and mapped to standard `AgentEvent` payloads [apps/server/src/agent/runtime/types.ts:34-48]().

### Event Payload Mapping
The `send` dispatcher function intercepts raw model and tool events, updating live state maps (`liveTools`) and streaming structured payloads to the client [apps/server/src/agent/runtime/index.ts:125-133](). Supported event types include:
- `text` / `thinking`: Incremental model content or reasoning blocks.
- `tool`: Tool invocation states (`running`, `success`, `error`, `interrupted`) along with argument/result tracking.
- `canvasCall`: Bridge triggers for infinite canvas manipulation.
- `question`: Interactive user prompts requiring structured input (`QuestionRequest`).
- `compaction`: Context window compaction notifications.
- `stats`: Token usage (`AgentStats`) and context usage calculations (`AgentContext`).

**Event Streaming & Session Subscription Mapping**

```mermaid
graph TD
    SDK["pi-coding-agent SDK Session"] --> Intercept["send = event => { liveTools.set(...) }"]
    Intercept --> Payload["AgentEvent Payloads (apps/server/src/agent/runtime/types.ts)"]
    Payload --> Track["trackAgentEvent() / Session Registry"]
    Payload --> Stream["res.write(JSON.stringify(event) + '\n')"]
    Stream --> Client["Web Frontend (apps/web/src/components/agent/)"]

    subgraph "Code Entity Space"
        SDK
        Intercept
        Payload
        Track
        Stream
    end
```
Sources: [apps/server/src/agent/runtime/index.ts:125-133](), [apps/server/src/agent/runtime/types.ts:34-48](), [apps/server/src/agent/runtime/sessions.ts:61-66]()

---

## 4. The `/api/agent` Streaming Route

The Express HTTP transport layer exposes the agent runtime via a streaming POST endpoint at `apps/server/src/routes/agent.ts` [apps/server/src/routes/agent.ts:29-56]().

### HTTP Transport Implementation
- **Headers & Buffering:** Responses are flushed immediately with `Content-Type: application/x-ndjson; charset=utf-8`, `Cache-Control: no-cache`, and `X-Accel-Buffering: no` to disable proxy buffering [apps/server/src/routes/agent.ts:32-33]().
- **Context Bridges:** It instantiates `createCanvasContext` and `createQuestionContext` to bridge UI interactions (canvas commands and interactive questions) back into the agent event stream [apps/server/src/routes/agent.ts:40-42]().
- **Error Handling & Cleanup:** Client disconnects (`res.once("close")`) abort ongoing model operations and dispose of canvas/question bridges. Errors encountered during execution are translated (`translateError`) and sent as `error` events before closing the stream [apps/server/src/routes/agent.ts:44-55]().

Sources: [apps/server/src/routes/agent.ts:29-56]()

---

## Sources
- `apps/server/src/agent/runtime/index.ts` [apps/server/src/agent/runtime/index.ts:1-453]()
- `apps/server/src/agent/runtime/sessions.ts` [apps/server/src/agent/runtime/sessions.ts:1-463]()
- `apps/server/src/agent/runtime/prompt.ts` [apps/server/src/agent/runtime/prompt.ts:1-90]()
- `apps/server/src/agent/runtime/resources.ts` [apps/server/src/agent/runtime/resources.ts:1-48]()
- `apps/server/src/agent/runtime/types.ts` [apps/server/src/agent/runtime/types.ts:1-48]()
- `apps/server/src/routes/agent.ts` [apps/server/src/routes/agent.ts:1-56]()

---

# Page: Sessions & Conversation Persistence

# Sessions & Conversation Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/delegation.ts
- apps/server/src/agent/runtime/index.ts
- apps/server/src/agent/runtime/sessions.ts
- apps/server/src/agent/runtime/types.ts
- apps/server/src/routes/agent.ts
- apps/web/src/components/agent/conversation.vue
- apps/web/src/components/agent/replyStream.ts
- apps/web/src/components/agent/toolMessage.vue
- apps/web/src/components/agent/types.ts
- apps/web/src/pages/home/index.vue
- packages/nodes/imageGenerationNode/src/index.vue
- packages/nodes/videoGenerationNode/src/index.vue

</details>



## Purpose and Scope

This page details the conversation persistence and session management layer implemented in `apps/server/src/agent/runtime/sessions.ts` [apps/server/src/agent/runtime/sessions.ts:1-463](). It covers JSONL-based session file storage under workspace `.agent/sessions` directories [apps/server/src/agent/runtime/index.ts:84](), the in-memory active session registry (`activeSessions`), file locking primitives (`lockWorkspaceFiles`), message/turn deletion mechanics (`deleteAgentMessage`), context-usage calculation, and pending-question detection (`hasPendingAgentQuestion`) across main agents and sub-agents.

Sources: `apps/server/src/agent/runtime/sessions.ts` [apps/server/src/agent/runtime/sessions.ts:1-463](), `apps/server/src/agent/runtime/index.ts` [apps/server/src/agent/runtime/index.ts:84-110]()

---

## 1. JSONL Session Files & Storage Architecture

Conversation histories in Toonflow are persisted as JSONL (JSON Lines) files located within the `.agent/sessions` subdirectory of each workspace [apps/server/src/agent/runtime/index.ts:84](). The underlying record serialization, streaming hooks, and session file traversal are managed via the `@earendil-works/pi-coding-agent` SDK [apps/server/src/agent/runtime/sessions.ts:4-5]().

Each session file consists of an initial header entry followed by sequential `FileEntry` and `SessionEntry` records representing user messages, assistant outputs, tool executions, custom metadata (such as `toonflowSubAgent` and `toonflowSubAgentInfo`), and sub-agent relationships [apps/server/src/agent/runtime/sessions.ts:74-82]().

```mermaid
graph TD
    subgraph WorkspaceSpace ["Workspace Directory"]
        WorkspaceDir["Workspace Root cwd"] --> AgentDir[".agent/sessions"]
        AgentDir --> SessionFile["session-id.jsonl"]
    end

    subgraph CodeSpace ["Session Management & SDK"]
        SessionFile -->|Read/Parsed| SessionManagerOpen["SessionManager.open()"]
        SessionManagerOpen --> SessionManagerInstance["SessionManager instance"]
        SessionManagerInstance --> GetEntries["history.getEntries()"]
        GetEntries --> ActiveRegistry["activeSessions Map"]
    end

    Sources: "apps/server/src/agent/runtime/index.ts:84-87", "apps/server/src/agent/runtime/sessions.ts:4-5"
```

Sources: `apps/server/src/agent/runtime/sessions.ts` [apps/server/src/agent/runtime/sessions.ts:4-5](), `apps/server/src/agent/runtime/index.ts` [apps/server/src/agent/runtime/index.ts:84-87]()

---

## 2. Active Session Registry & File Locking

To prevent race conditions during concurrent updates and streaming responses, the runtime maintains an in-memory active session registry and enforces strict file-level locking via `lockWorkspaceFiles`.

### Active Session Registry

Active sessions are tracked in a module-scoped map (`activeSessions`) that links normalized session file paths to `ActiveAgentSession` runtime objects [apps/server/src/agent/runtime/sessions.ts:25-38]().

*   `sessionKey(path)`: Normalizes file paths across platforms, lowercasing paths on Windows (`win32`) to guarantee key consistency in `activeSessions` [apps/server/src/agent/runtime/sessions.ts:39]().
*   `getActiveAgentSession(path)`: Retrieves a running `ActiveAgentSession` instance if present [apps/server/src/agent/runtime/sessions.ts:41-43]().
*   `registerAgentSession(path, active)`: Registers an active session in the map and returns an unregistration cleanup function [apps/server/src/agent/runtime/sessions.ts:68-72]().

### Workspace File Locking

When mutating or reading session logs outside of an active stream, the server acquires an exclusive lock using `lockWorkspaceFiles` to safeguard file descriptors [apps/server/src/agent/runtime/sessions.ts:10-89]().

```mermaid
sequenceDiagram
    participant API as "/api/agent Route"
    participant Run as "run() / updateAgentSession()"
    participant Lock as "lockWorkspaceFiles()"
    participant Disk as ".agent/sessions/*.jsonl"

    API->>Run: "Initiate session update or prompt"
    Run->>Lock: "Acquire lock for session path"
    Lock->>Disk: "Block concurrent file descriptors"
    Disk-->>Lock: "Lock acquired"
    Lock-->>Run: "Return release function"
    Run->>Disk: "Read/Write JSONL entries"
    Run->>Lock: "Execute release()"
    Lock->>Disk: "Release file descriptor"
```

Sources: `apps/server/src/agent/runtime/sessions.ts` [apps/server/src/agent/runtime/sessions.ts:10-94](), `apps/server/src/agent/runtime/index.ts` [apps/server/src/agent/runtime/index.ts:110-113]()

---

## 3. Message and Turn Deletion Markers

Message deletion is handled by `deleteAgentMessage`, which modifies existing JSONL files on disk under an exclusive file lock [apps/server/src/agent/runtime/sessions.ts:118-122]().

### Deletion Semantics & Validation
1.  **Mutual Exclusivity:** Options must specify either `entryIds` or `replyTo` exclusively; providing neither or both throws a `400` status error [apps/server/src/agent/runtime/sessions.ts:118-121]().
2.  **Strict Integrity Parsing:** The session file is read and split line-by-line. Unlike lenient stream readers, `deleteAgentMessage` rejects corrupted files immediately if a `SyntaxError` occurs, protecting against partial writes [apps/server/src/agent/runtime/sessions.ts:122-134]().
3.  **Atomic Rewriting:** Validated entries are filtered according to deletion parameters and atomically written back to the `.jsonl` target file while holding the workspace lock [apps/server/src/agent/runtime/sessions.ts:122-137]() [apps/server/src/agent/runtime/sessions.ts:10-10]()].

Sources: `apps/server/src/agent/runtime/sessions.ts` [apps/server/src/agent/runtime/sessions.ts:10-10](), `apps/server/src/agent/runtime/sessions.ts` [apps/server/src/agent/runtime/sessions.ts:118-137]()

---

## 4. Context-Usage Calculation & Statistics

The runtime calculates token consumption and context window utilization by inspecting model responses and session history entries [apps/server/src/agent/runtime/sessions.ts:4]().

*   `calculateContextTokens()`: Computes tokens currently occupied in the model context window [apps/server/src/agent/runtime/sessions.ts:4]().
*   `estimateTokens()`: Provides fallback token estimations when usage metadata is unavailable [apps/server/src/agent/runtime/sessions.ts:4]().
*   `AgentContext`: Returns structured metrics including `tokens`, `contextWindow`, and percentage usage (`percent`) [apps/server/src/agent/runtime/types.ts:20]().

Sources: `apps/server/src/agent/runtime/sessions.ts` [apps/server/src/agent/runtime/sessions.ts:4](), `apps/server/src/agent/runtime/types.ts` [apps/server/src/agent/runtime/types.ts:20]()

---

## 5. Pending-Question Detection & Sub-Agent Integration

When agents prompt users for interactive input or execute sub-agents that require authorization or clarification, the system tracks pending questions through `hasPendingAgentQuestion` [apps/server/src/agent/runtime/sessions.ts:45-59]().

```mermaid
graph TD
    subgraph CodeEntitySpace ["Pending Question Resolution"]
        Start["hasPendingAgentQuestion(active)"] --> CheckVisited{"visited.has(active)?"}
        CheckVisited -- Yes --> ReturnFalse["Return false"]
        CheckVisited -- No --> InspectTools["Inspect active.tools Map"]
        InspectTools --> HasRunningQuestion{"Tool running with question?"}
        HasRunningQuestion -- Yes --> ReturnTrue["Return true"]
        HasRunningQuestion -- No --> HasSubAgent{"Running subAgent tool present?"}
        HasSubAgent -- No --> ReturnFalse
        HasSubAgent -- Yes --> TraverseChild["Resolve child session via toonflowSubAgent entry"]
        TraverseChild --> Recurse["Recursively call hasPendingAgentQuestion(child)"]
    end

    Sources: "apps/server/src/agent/runtime/sessions.ts:45-58"
```

Additionally, sub-agent communication primitives such as `updateSubAgent` and `reportToParent` append custom entries (`toonflowSubAgent` and `subAgentReport`) to the parent session history and push events to active clients [apps/server/src/agent/runtime/sessions.ts:96-116]().

Sources: `apps/server/src/agent/runtime/sessions.ts` [apps/server/src/agent/runtime/sessions.ts:45-116]()

---

# Page: Agent Tools & Sub-Agents

# Agent Tools & Sub-Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- apps/desktop/src/connection.ts
- apps/server/src/agent/runtime/subAgent.ts
- apps/server/src/agent/teams/index.ts
- apps/server/src/agent/teams/remote.ts
- apps/server/src/agent/tools/report.ts
- apps/server/src/agent/tools/subAgent.ts
- apps/server/src/remoteConnection.ts
- apps/server/src/utils/singleAgent/index.ts
- apps/server/src/utils/workspace/chatImages.ts
- apps/web/src/components/settings/panels/mediaModel/providerAgentDialog.vue
- apps/web/src/components/singleAgentDialog.vue
- packages/teamScaffold/readme.md
- packages/toolScaffold/src/runtime.ts
- packages/tools/canvas/src/nodeFocusCard.vue

</details>



This page documents Toonflow's built-in agent tool system, the sub-agent delegation mechanics, lifecycle management, singleAgent dialog dialogs, and remote team execution via the Agent-to-Agent (A2A) protocol. The agent tool infrastructure is built on top of the `pi-coding-agent` SDK and utilizes `@toonflow/tool-scaffold` for parameter schema definition and tool execution contexts.

---

## 1. Overview of Built-In Agent Tools

Toonflow agents interact with the workspace, generate media, operate the infinite canvas, and manage sub-tasks through a standardized set of built-in tools. Each tool exposes a strongly-typed `Zod` parameter schema and executes within an isolated `ToolContext` `[packages/toolScaffold/src/runtime.ts:191-200]()`.

The primary built-in tools include:
- **`subAgent`**: Delegates independent sub-tasks or specialized teams in parallel or sequence `[apps/server/src/agent/tools/subAgent.ts:10-64]()`.
- **`canvas`**: Directs the infinite canvas, allowing agents to read nodes, add/delete nodes, query flow state, and arrange layout elements `[packages/toolScaffold/src/runtime.ts:64-72]()`, `[apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:113-151]()`.
- **`askUser`**: Prompts the user with structured fields or questions, pausing execution until a response is received `[packages/toolScaffold/src/runtime.ts:141-165]()`.
- **`mediaGeneration`**: Interfaces with image, video, and audio generation models via the provider registry `[packages/toolScaffold/src/runtime.ts:74-130]()`.
- **`skillOperator`**: Reads, creates, or updates workspace and global Markdown skills `[packages/toolScaffold/src/runtime.ts:171-176]()`.
- **`report`**: Reports significant findings or interim progress back to the parent session or UI event stream `[apps/server/src/agent/runtime/types.ts:45]()`.
- **`workspace` / File Tools**: Reads, writes, accesses, and lists files within the workspace sandbox `[packages/toolScaffold/src/runtime.ts:178-189]()`.
- **`browser`**: Provides Puppeteer-core browser automation capabilities for UI interaction and web scraping `[packages/toolScaffold/src/runtime.ts:195-202]()`.
- **`webFetch` / `webSearch`**: External resource retrieval and search tools.
- **`assetOperator`**: Manages media and asset storage entries.

Sources: [apps/server/src/agent/tools/subAgent.ts:10-64](), [packages/toolScaffold/src/runtime.ts:64-189]()

---

## 2. Sub-Agent Delegation & Lifecycle

The `subAgent` tool (`[apps/server/src/agent/tools/subAgent.ts:20-67]`) allows an AI agent to break down complex goals into parallelized sub-tasks. When invoked, it spawns temporary child agent sessions or invokes installed multi-member teams (`[apps/server/src/agent/teams/index.ts:21-26]`).

### Sub-Agent Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["MainAgentPrompt"]
        SUB["SubAgentToolExecution"]
    end

    subgraph "Code Entity Space"
        CALL["createSubAgentTool()"]
        RUN["runSubAgent()"]
        SES["createAgentSession()"]
        SUB_EVT["AgentEventStream"]
    end

    PROMPT -->|"Invokes"| SUB
    SUB -->|"Calls"| CALL
    CALL -->|"Spawns"| RUN
    RUN -->|"Initializes"| SES
    SES -->|"Emits Events"| SUB_EVT
```

Sources: [apps/server/src/agent/tools/subAgent.ts:20-67](), [apps/server/src/agent/runtime/subAgent.ts:25-111]()

### Lifecycle & `reportToParent`

1. **Initialization**: `runSubAgent` (`[apps/server/src/agent/runtime/subAgent.ts:25-111]()`) creates an in-memory or session-backed agent context using `createAgentResources` (`[apps/server/src/agent/runtime/resources.ts]()`).
2. **Execution & Tool Wrapping**: Child tools inherit parent capabilities but enforce safety constraints (e.g., blocking recursive nested `askUser` if waiting for input).
3. **Progress & Reporting**: Events like `subAgent` status updates, tool executions, and text deltas are mapped to `AgentEvent` payloads (`[apps/server/src/agent/runtime/types.ts:34-48]()`) and streamed back to the parent session and frontend UI.
4. **Token & Usage Aggregation**: Token usage and cost metrics are accumulated using `addUsage` (`[apps/server/src/agent/runtime/subAgent.ts:20-23]()`) across all parallel child tasks before returning the final combined result to the host agent.

Sources: [apps/server/src/agent/runtime/subAgent.ts:25-111](), [apps/server/src/agent/runtime/types.ts:22-48]()

---

## 3. Canvas Tool Bridge & SingleAgent Dialogs

The canvas tool bridge connects the agent runtime to the Vue Flow infinite canvas on the frontend via WebSocket / HTTP event streaming (`[apps/server/src/routes/agent.ts:40]()`).

### Canvas Bridge Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_REQ["AgentOperationRequest"]
    end

    subgraph "Code Entity Space (Server)"
        AGT["AgentRuntime"]
        CC["CanvasContext.call()"]
        SRV["ApiAgentStream"]
    end

    subgraph "Code Entity Space (Web Frontend)"
        CB["useCanvasTools()"]
        VF["VueFlowInstance"]
        NFC["nodeFocusCard.vue"]
    end

    USER_REQ -->|"Prompts"| AGT
    AGT -->|"Requests Tool Call"| CC
    CC -->|"Sends Canvas Call Event"| SRV
    SRV -->|"Streams Payload"| CB
    CB -->|"Executes on"| VF
    VF -->|"Focuses/Updates"| NFC
```

Sources: [apps/server/src/routes/agent.ts:40](), [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:57-111](), [packages/tools/canvas/src/nodeFocusCard.vue:72-93]()

When an agent executes a canvas operation (e.g., `addNode`, `deleteNodes`, `fitCanvas`), `useCanvasTools` intercepts the request, validates it against `canvasSchemas` (`[apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:113-151]()`), manipulates the active Vue Flow graph, and optionally triggers workspace autosaving. Additionally, specialized modal experiences like `singleAgentDialog.vue` (`[apps/web/src/components/singleAgentDialog.vue:1-62]()`) wrap single-purpose agent workflows (such as provider generation in `providerAgentDialog.vue`) by managing tool event streams, conversation rendering, and auxiliary preview panels.

Sources: [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:8-151](), [packages/tools/canvas/src/nodeFocusCard.vue:72-93](), [apps/web/src/components/singleAgentDialog.vue:1-62]()

---

## 4. Remote Team Execution (A2A Protocol)

Toonflow supports distributed multi-agent collaboration through the **Agent-to-Agent (A2A)** protocol (`[packages/teamScaffold/readme.md:52-88]()`). Remote teams are executed via `runRemoteTeam` (`[apps/server/src/agent/teams/remote.ts:8-150]()`).

### Remote Team Execution Details
- **Client Initialization**: Uses `createTeamA2aClient` to connect to remote agent card endpoints (`[apps/server/src/agent/teams/remote.ts:89-92]()`).
- **Streaming & Task Synchronization**: Supports Server-Sent Events (SSE) via `sendMessageStream` or standard HTTP `sendMessage` calls (`[apps/server/src/agent/teams/remote.ts:100-119]()`).
- **State Handling**: Manages `taskId` and `contextId` continuation tokens. If a remote team requests clarification, the status transitions to `inputRequired`, pausing execution until user input is provided and re-submitted with the original task identifiers (`[apps/server/src/agent/teams/remote.ts:68-75]`, `[packages/teamScaffold/readme.md:84-86]()`).

Sources: [apps/server/src/agent/teams/remote.ts:8-150](), [packages/teamScaffold/readme.md:52-88]()

---

# Page: Skills & Teams

# Skills & Teams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/subAgent.ts
- apps/server/src/agent/teams/index.ts
- apps/server/src/agent/teams/remote.ts
- apps/server/src/agent/tools/subAgent.ts
- packages/skills/v118workflow/SKILL.md
- packages/skills/v118workflow/references/directorPlan.md
- packages/skills/workflow/SKILL.md
- packages/skills/workflow/references/assets.md
- packages/skills/workflow/references/canvasExecution.md
- packages/skills/workflow/references/methods/colorAndLight.md
- packages/skills/workflow/references/methods/screenAdaptation.md
- packages/skills/workflow/references/methods/storyDevelopment.md
- packages/teamScaffold/readme.md
- packages/toolScaffold/src/runtime.ts
- packages/tools/canvas/src/nodeFocusCard.vue

</details>



## Purpose and Scope

This page documents the Markdown Skill system located in `packages/skills/`, detailing how instruction sets for workflows, canvas operations, and the v118 modular production pipeline are structured, resolved, and executed by agents. It also covers the multi-agent team architecture defined in `packages/teams/`, including `storyboardTeam`, `team.json`, role members, knowledge bases, the `teamScaffold`, and agent-to-agent (A2A) integration.

---

## 1. Markdown Skill System (`packages/skills`)

The Toonflow skill system externalizes agent operational logic, step-by-step validation protocols, and tool-calling procedures into Markdown files with YAML frontmatter. Under `packages/skills/`, three primary skill packages are defined: `canvas`, `workflow`, and `v118workflow`.

### Canvas, Workflow, and v118 Workflow Skills
- **Canvas Skill (`packages/skills/canvas/SKILL.md`)**: Governs infinite canvas interactions, node creation, connection validation, and tool execution via `nodeTools` [packages/skills/canvas/SKILL.md:1-114]().
- **Workflow Skill (`packages/skills/workflow/SKILL.md`)**: Implements the video production pipeline, Seedance execution routing (PART A), and script handling [packages/skills/workflow/SKILL.md:1-30]().
- **v118 Workflow Skill (`packages/skills/v118workflow/SKILL.md`)**: Combines v1.1.8 screenwriting methods, narrative genres, visual styles, and asset/storyboard generation knowledge into a unified, step-by-step episodic production flow [packages/skills/v118workflow/SKILL.md:1-15]().

### Reference Method & Knowledge Documents
The workflow skills rely on specialized reference methods and knowledge packs stored under `packages/skills/workflow/references/` and `packages/skills/v118workflow/references/`:
- `canvasExecution.md`: Defines low-level canvas pagination, node reading, and media node attachment protocols [packages/skills/workflow/references/canvasExecution.md:1-15]().
- `screenAdaptation.md`: Translates text/novel content into visual/auditory scripts [packages/skills/workflow/references/methods/screenAdaptation.md:1-20]().
- `assets.md`: Manages character reference boards, scenes, and props [packages/skills/workflow/references/assets.md:1-10]().
- `colorAndLight.md`: Defines lighting, color grading, and visual contrast rules [packages/skills/workflow/references/methods/colorAndLight.md:1-15]().
- `storyDevelopment.md`: Handles narrative causality, pacing, and story structure [packages/skills/workflow/references/methods/storyDevelopment.md:1-15]().
- `directorPlan.md`: Orchestrates scene breakdowns, dialogue counting, emotional tone, and transitions [packages/skills/v118workflow/references/directorPlan.md:1-15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["WorkflowSKILLmd"] --> B["CanvasExecutionmd"]
        A --> C["SourceAndScriptmd"]
        C --> D["ScreenAdaptationmd"]
        C --> E["VisualDesignmd"]
        C --> F["ColorAndLightmd"]
    end

    subgraph "CodeEntitySpace"
        B --> G["getCanvasNodes"]
        B --> H["nodeTools"]
        A --> I["SeedanceEpisodeDirector"]
        H --> J["node:generateVideo"]
    end
```
Sources: [packages/skills/workflow/SKILL.md:1-30](), [packages/skills/workflow/references/canvasExecution.md:1-15](), [packages/skills/workflow/references/methods/screenAdaptation.md:1-20]()

---

## 2. Skill Installation and Resolution on the Server

Skills are scanned, loaded, and resolved by backend server routes. The server resolves skill packages from local workspace directories and package paths, parsing YAML frontmatter and exposing them via the `SkillContext` interface [packages/toolScaffold/src/runtime.ts:172-177]() before injecting them into the agent system prompt context.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SkillMarkdownFiles"] --> B["FrontmatterMetadata"]
    end

    subgraph "CodeEntitySpace"
        B --> C["ServerSkillScanner"]
        C --> D["apiSkillsRouter"]
        D --> E["AgentRuntimeContext"]
        E --> F["piCodingAgentSDK"]
    end
```
Sources: [packages/skills/workflow/SKILL.md:1-9](), [packages/skills/canvas/SKILL.md:1-9](), [packages/toolScaffold/src/runtime.ts:172-177]()

---

## 3. Teams & StoryboardTeam (`packages/teams`)

The team architecture allows multiple specialized agents to collaborate on complex multimedia generation tasks. Under `packages/teams/storyboardTeam`, the team configuration is structured using `team.json`, member definitions, specialized knowledge bases, and the `teamScaffold` (`@toonflow/teams-scaffold`) [packages/teamScaffold/readme.md:1-10]() .

### Team Structure Components
- **`team.json`**: Declares team metadata, supported workflows, and default execution parameters.
- **Members**: Defines role-based agents (e.g., Director, Scriptwriter) with distinct system prompts, skills, knowledge bases, and tool access permissions [packages/teamScaffold/readme.md:1-47]().
- **Knowledge**: Houses contextual guidelines and constraints shared across team members under `knowledge/` [packages/teamScaffold/readme.md:1-17]().
- **`teamScaffold`**: Provides initialization helpers via `createTeamConfig` and runtime binding helpers for packaging agents into `.agent.zip` bundles [packages/teamScaffold/readme.md:24-31]().

### Team Runtime & Delegation
Teams are executed via `createTeamRunner` in `apps/server/src/agent/teams/index.ts`, which sets up in-memory session tracking [apps/server/src/agent/teams/index.ts:55](), team-specific private tools (`teamResources`), and delegation mechanisms (`delegate`) [apps/server/src/agent/teams/index.ts:66-108](). The `subAgent` tool handles task routing between ephemeral sub-agents and installed teams or remote A2A endpoints [apps/server/src/agent/tools/subAgent.ts:20-67]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TeamStoryboardTeam"] --> B["TeamJsonManifest"]
        B --> C["RoleMembersDirectorAndWriter"]
        C --> D["PrivateKnowledgeAndSkills"]
    end

    subgraph "CodeEntitySpace"
        B --> E["createTeamRunner"]
        E --> F["SessionManagerInMemory"]
        E --> G["createSubAgentTool"]
        G --> H["runRemoteTeam"]
    end
```
Sources: [packages/teamScaffold/readme.md:1-47](), [apps/server/src/agent/teams/index.ts:21-57](), [apps/server/src/agent/tools/subAgent.ts:20-67]()

---

## 4. Agent-to-Agent (A2A) Integration

Toonflow supports standard A2A protocol integration using `@a2a-js/sdk` (v1.2.0) via `@toonflow/teams-scaffold/a2a` [packages/teamScaffold/readme.md:68](). 

- **Agent Cards**: Express team capabilities and Bearer authentication metadata at `/.well-known/agent-card.json` [packages/teamScaffold/readme.md:73-77]() .
- **A2A Router & Client**: Allows external hosts or remote Toonflow instances to securely execute delegated tasks, stream events via SSE, and manage task lifecycle cancellation (`onCancel`) [packages/teamScaffold/readme.md:73-98]() .

Sources: [packages/teamScaffold/readme.md:68-98]()

---

# Page: MCP & A2A Integration

# MCP & A2A Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/a2a/settings.ts
- apps/server/src/agent/runtime/subAgent.ts
- apps/server/src/agent/teams/index.ts
- apps/server/src/agent/teams/remote.ts
- apps/server/src/agent/tools/subAgent.ts
- apps/server/src/app.ts
- apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue
- packages/providers/src/media/compshare.ts
- packages/teamScaffold/readme.md
- packages/toolScaffold/src/runtime.ts
- packages/tools/browser/src/host.ts
- packages/tools/canvas/src/nodeFocusCard.vue

</details>



This page documents the Model Context Protocol (MCP) and Agent-to-Agent (A2A) integration within Toonflow. It covers the standalone `@toonflow/mcp` server package and its companion `SKILL.md`, the server-side MCP runtime initialization and Express routing, the frontend `useMcpControl` hook, agent/A2A settings storage, and the remote agent-to-agent router and client implementations `[packages/mcp/README.md:1-154](), [apps/server/src/app.ts:92-104](), [apps/server/src/agent/a2a/settings.ts:1-75]()`.

---

## 1. Architectural Overview & Transports (MCP)

Toonflow exposes internal capabilities—such as workspace file management, infinite canvas state inspection, node execution, document editing, and agent delegation—via the standard Model Context Protocol `[packages/mcp/README.md:1-3]()`. The MCP integration relies on two primary transport mechanisms managed by `@toonflow/mcp`:

1. **Streamable HTTP Transport**: Operates over an independent local HTTP listener or the server's existing `/mcp` mount point, utilizing official MCP TypeScript SDK session semantics `[packages/mcp/README.md:1-5]()`.
2. **stdio Transport**: A lightweight CLI entry point (`stdio.js`) that bridges standard input/output streams to a running Toonflow instance without spawning heavy application processes `[packages/mcp/README.md:1-3]()`.

```mermaid
graph TD
    Client["ExternalMCPClient"] -->|"StreamableHTTP /mcp"| HttpRouter["createMcpRouter()"]
    Client -->|"stdio stdin/stdout"| StdioEntry["stdio.ts EntryPoint"]
    StdioEntry -->|"Local HTTP Proxy"| HttpRouter
    HttpRouter --> ToolExec["Tool Executors & Handlers"]
    HttpRouter --> ResourceHandler["Global Skill Resources"]
    
    sub5["Sources: packages/mcp/README.md"]
```
Sources: `[packages/mcp/README.md:1-154]()`

---

## 2. Server-Side MCP Runtime & Express Routing

The server mounts MCP routes in `apps/server/src/app.ts` using a factory function, `createMcpRouter`, which binds tool definitions, request authorization, and resource handlers to the Express application `[apps/server/src/app.ts:92-102]()`.

### Authentication and Security
* **Bearer Tokens**: Access to the `/mcp` endpoint is protected by an `Authorization: Bearer <token>` header checked against the persistent configuration store `[packages/mcp/README.md:21-27]()`.
* **Loopback Constraints**: The local MCP service binds exclusively to local loopback addresses (`127.0.0.1`) to prevent unauthorized remote socket access unless reverse-proxied via authenticated HTTPS `[packages/mcp/README.md:15-18]()`.

### Runtime Metadata Files
When MCP is active, Toonflow maintains runtime connection metadata JSON files within the data directory (`TOONFLOW_DATA_DIR`), named according to their active port (e.g., `data/mcpRuntime10588.json`) `[packages/mcp/README.md:61-62]()`. These files record:
* `pid`: Process identifier of the host `[packages/mcp/README.md:61]()`.
* `url`: Base HTTP endpoint (`http://127.0.0.1:<port>/mcp`) `[packages/mcp/README.md:61]()`.
* `token`: The active session Bearer authorization token `[packages/mcp/README.md:61]()`.

```mermaid
graph TD
    ConfStore["conf Store apps/server/src/utils/conf/index.ts"] -->|"TOONFLOW_DATA_DIR"| RuntimeFile["mcpRuntime<port>.json"]
    RuntimeFile -->|"Read PID, URL, Token"| StdioConnector["stdio.ts Bridge"]
    StdioConnector -->|"JSON-RPC / Stdio"| ExternalClient["External MCP Client"]
    
    sub5["Sources: packages/mcp/README.md, apps/server/src/utils/conf/index.ts"]
```
Sources: `[apps/server/src/app.ts:92-102](), [packages/mcp/README.md:46-81]()`

---

## 3. Frontend Control Hook (`useMcpControl`)

The Vue 3 frontend initializes and observes MCP control states globally via the `useMcpControl` composable, mounted at the root application level in `apps/web/src/App.vue` `[apps/web/src/App.vue:58-63]()`.

The hook monitors settings modifications made in the UI (such as enabling/disabling MCP, changing preferred ports, or rotating access credentials) and synchronizes them with the backend server without requiring manual application restarts `[packages/mcp/README.md:7-18]()`.

Sources: `[apps/web/src/App.vue:41-64](), [packages/mcp/README.md:7-18]()`

---

## 4. The `toonflow` Skill (`SKILL.md`)

Toonflow packages a dedicated AI skill definition (`packages/mcp/skills/toonflow/SKILL.md`) that instructs external agent clients on how to interact with the system `[packages/mcp/README.md:83-88]()`.

### Core Skill Operational Flow
1. **App State Discovery**: The agent invokes `getAppState` to inspect active connections, workspace paths, and open canvas identifiers `[packages/mcp/skills/toonflow/SKILL.md:12-13]()`.
2. **Target Payload Structuring**: Business tool calls are encapsulated using a structured payload combining execution targets and tool-specific arguments `[packages/mcp/README.md:101-111(), packages/mcp/skills/toonflow/SKILL.md:14-28]()`:
   ```json
   {
     "target": {
       "connectionId": "connection_id_from_get_app_state",
       "directory": "absolute_workspace_path",
       "canvasId": "active_canvas_id"
     },
     "args": {
       "prompt": "Generate a short drama storyboard..."
     }
   }
   ```
3. **Canvas & Node Manipulation**: Agents query canvas data using `getCanvas`, inspect specific nodes via `getCanvasNodes`, fetch available functions through `getNodeTools`, and execute operational commands without directly mutating raw canvas JSON files `[packages/mcp/skills/toonflow/SKILL.md:34-40]()`.
4. **Media & Document Generation**: Media generation tasks (image, video, audio) are triggered via node tools with explicit status polling (`node:getGenerationStatus`) rather than synchronous blocking execution `[packages/mcp/skills/toonflow/SKILL.md:45-51]()`.

Sources: `[packages/mcp/skills/toonflow/SKILL.md:1-65](), [packages/mcp/README.md:83-126]()`

---

## 5. Agent-to-Agent (A2A) Integration & Settings

Toonflow supports standard A2A (Agent-to-Agent) communication via `@toonflow/teams-scaffold/a2a` adhering to A2A protocol specifications, allowing local teams and remote agent nodes to collaborate on tasks `[packages/teamScaffold/readme.md:52-89]()`.

### A2A Server Settings & Authentication
Server-side A2A configuration is managed through `apps/server/src/agent/a2a/settings.ts`, which persists settings (`enabled`, `directory`, `token`, `providerId`, `modelId`, `thinkingLevel`) in the `conf` store `[apps/server/src/agent/a2a/settings.ts:10-31]`:
* `authenticateA2a(req)`: Validates incoming `Authorization: Bearer <token>` headers against the stored token using timing-safe comparisons `[apps/server/src/agent/a2a/settings.ts:53-64]()`.
* `resolveA2aWorkspace()`: Ensures that the configured A2A workspace path is absolute, exists as a directory, and complies with deployment restrictions (enforcing server-restricted workspaces on headless/remote deployments) `[apps/server/src/agent/a2a/settings.ts:37-51]()`.

### Remote Agent-to-Agent Router & Client
When the main agent delegates work to a remote team, `runRemoteTeam` in `apps/server/src/agent/teams/remote.ts` handles communication with the remote A2A endpoint `[apps/server/src/agent/teams/remote.ts:8-150]()`:
1. It initializes an A2A client using `createTeamA2aClient` with the remote card URL and Bearer token `[apps/server/src/agent/teams/remote.ts:89-92]()`.
2. It sends tasks via `sendMessageStream` or `sendMessage`, tracking task states (`TASK_STATE_WORKING`, `TASK_STATE_COMPLETED`, `TASK_STATE_INPUT_REQUIRED`, etc.) and processing streaming artifacts `[apps/server/src/agent/teams/remote.ts:100-119]()`.
3. If input is required (`inputRequired`), it pauses execution and returns the task and context IDs back to the caller for user confirmation and continuation `[apps/server/src/agent/teams/remote.ts:68-76]()`.

```mermaid
graph TD
    SubAgentTool["subAgent Tool apps/server/src/agent/tools/subAgent.ts"] -->|"Delegates Task"| RemoteRouter["runRemoteTeam() apps/server/src/agent/teams/remote.ts"]
    RemoteRouter -->|"createTeamA2aClient()"| A2AClient["A2A Client SDK"]
    A2AClient -->|"HTTP / SSE"| RemoteAgentCard["Remote Agent Card /.well-known/agent-card.json"]
    RemoteAgentCard -->|"Response / Stream"| RemoteRouter
    RemoteRouter -->|"Status / Artifacts"| SubAgentTool

    sub5["Sources: apps/server/src/agent/teams/remote.ts, apps/server/src/agent/tools/subAgent.ts"]
```
Sources: `[apps/server/src/agent/a2a/settings.ts:1-75](), [apps/server/src/agent/teams/remote.ts:1-150](), [packages/teamScaffold/readme.md:52-89]()`

---

# Page: Web Frontend

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/resources.ts
- apps/web/src/components/settings/panels/developer/index.vue
- apps/web/src/main.ts
- apps/web/src/types/components.d.ts

</details>



## Purpose and Scope

This page documents the web frontend architecture located in `apps/web`, built as a Single Page Application using Vue 3, Vite, Pinia, and Vue Flow. It serves as the primary user interface for Toonflow, communicating with the Express/Bun backend service [apps/web/src/main.ts:29-35]() and providing an infinite canvas workspace, agent conversation panels, workspace file management, and application settings.

For details on startup sequence and app shell, see [Bootstrap, Routing & App Shell](#5.1).
For details on the canvas workspace, see [Infinite Canvas Workspace](#5.2).
For details on the agent chat UI, see [Agent Conversation UI](#5.3).
For details on settings panels, see [Settings UI](#5.4).

Sources: [apps/web/src/main.ts:1-45](), [apps/web/src/router/index.ts:1-29]()

---

## Architecture & Component Map

The frontend application initializes through `apps/web/src/main.ts`, which performs desktop environment detection, WebView2 capability checks [apps/web/src/main.ts:22-24](), Pinia state store setup with persisted settings [apps/web/src/main.ts:41](), and Vue Router initialization [apps/web/src/router/index.ts:1-29]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        Main["main.ts<br/>(apps/web/src/main.ts)"]
        Router["router/index.ts<br/>(apps/web/src/router/index.ts)"]
        App["App.vue<br/>(apps/web/src/App.vue)"]
        SettingsStore["settings.ts<br/>(apps/web/src/stores/settings.ts)"]
        HelloStore["hello.ts<br/>(apps/web/src/stores/hello.ts)"]
        WorkspacePage["workspace/index.vue<br/>(apps/web/src/pages/workspace/index.vue)"]
        DeveloperPanel["developer/index.vue<br/>(apps/web/src/components/settings/panels/developer/index.vue)"]
    end

    Main -->|"createApp(App)"| App
    Main -->|"app.use(router)"| Router
    Main -->|"loadSettings()"| SettingsStore
    Router -->|"route:/workspace"| WorkspacePage
    HelloStore -->|"manages"| SettingsStore
    App -->|"renders"| DeveloperPanel
```

Sources: [apps/web/src/main.ts:1-78](), [apps/web/src/router/index.ts:1-29](), [apps/web/src/stores/hello.ts:1-30]()

---

## 5.1. Bootstrap, Routing & App Shell

The application bootstrap sequence (`apps/web/src/main.ts`) detects whether the UI is running inside the Electrobun desktop wrapper or a standard web browser, validates Microsoft Edge WebView2 runtime capabilities on Windows [apps/web/src/main.ts:22-24](), initializes Pinia state management with persisted storage [apps/web/src/main.ts:41](), and notifies the backend when ready via `/api/desktop/ready` [apps/web/src/main.ts:27-35](). 

The Vue Router (`apps/web/src/router/index.ts`) manages navigation between the onboarding greeting flow (`/hello`), the home dashboard (`/home`), and the primary canvas workspace (`/workspace`) [apps/web/src/router/index.ts:6-27](). The `hello` store tracks initial setup completion and ensures model configurations are present before allowing entry [apps/web/src/stores/hello.ts:5-30]().

For details, see [Bootstrap, Routing & App Shell](#5.1).

Sources: [apps/web/src/main.ts:1-78](), [apps/web/src/router/index.ts:1-29](), [apps/web/src/stores/hello.ts:1-30]()

---

## 5.2. Infinite Canvas Workspace

The infinite canvas workspace (`/workspace`) is powered by Vue Flow, offering an interactive surface for visual node-based video, image, and text generation. It orchestrates canvas hosting, autosaving, serialization, undo/redo history tracking, menus, shortcuts, and canvas tool integrations.

The workspace file management library (`apps/web/src/lib/workspaceFiles.ts`) facilitates reading, writing, binary streaming, and snapshot management for project files over `/api/workspaces/files` [apps/web/src/lib/workspaceFiles.ts:8-114]().

For details, see [Infinite Canvas Workspace](#5.2).

Sources: [apps/web/src/router/index.ts:20-26](), [apps/web/src/lib/workspaceFiles.ts:1-149]()

---

## 5.3. Agent Conversation UI

The agent conversation component suite (`apps/web/src/components/agent/`) provides an interactive chat interface featuring an `xSender` markdown editor [apps/web/src/components/messageMarkdown.vue:1-61](), virtualized message lists, reply stream parsing, tool execution displays, attachment handling, and a context-aware mention system [apps/web/src/types/components.d.ts:15-111](). Markdown rendering uses `vue-stream-markdown` with customized image resolvers (`apps/web/src/components/markdownImage.vue`) that safely fetch and render workspace assets [apps/web/src/components/markdownImage.vue:1-44]().

For details, see [Agent Conversation UI](#5.3).

Sources: [apps/web/src/types/components.d.ts:12-111](), [apps/web/src/components/messageMarkdown.vue:1-61](), [apps/web/src/components/markdownImage.vue:1-44]()

---

## 5.4. Settings UI

The settings dialog system (`apps/web/src/components/settings/`) organizes configuration into multiple specialized panels [apps/web/src/types/components.d.ts:14-110](). These include language and media model providers, account and recharge management, plugin market exploration, about/update information, and advanced developer tools [apps/web/src/components/settings/panels/developer/index.vue:1-120]().

The developer panel (`apps/web/src/components/settings/panels/developer/index.vue`) provides tools for inspecting `localStorage` state [apps/web/src/components/settings/panels/developer/index.vue:73-109](), manually installing plugins [apps/web/src/components/settings/panels/developer/index.vue:52-72](), toggling DevTools [apps/web/src/components/settings/panels/developer/index.vue:4-11](), resetting the welcome guide [apps/web/src/components/settings/panels/developer/index.vue:13-19](), and editing agent system prompts [apps/web/src/components/settings/panels/developer/index.vue:34-40]().

For details, see [Settings UI](#5.4).

Sources: [apps/web/src/types/components.d.ts:12-111](), [apps/web/src/components/settings/panels/developer/index.vue:1-121]()

---

# Page: Bootstrap, Routing & App Shell

# Bootstrap, Routing & App Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/desktop/native/updateHelper.cs
- apps/server/src/agent/runtime/resources.ts
- apps/web/src/App.vue
- apps/web/src/components/markdownImage.vue
- apps/web/src/components/messageMarkdown.vue
- apps/web/src/components/settings/panels/developer/index.vue
- apps/web/src/components/settings/tfAccount.vue
- apps/web/src/lib/workspaceFiles.ts
- apps/web/src/main.ts
- apps/web/src/pages/hello/index.vue
- apps/web/src/router/index.ts
- apps/web/src/stores/hello.ts
- apps/web/src/stores/settings.ts
- apps/web/src/types/components.d.ts

</details>



## Purpose & Scope
This page documents the frontend initialization architecture of Toonflow (`apps/web`), focusing on the bootstrap sequence in `apps/web/src/main.ts`, desktop environment detection, browser and WebView2 capability checks, Pinia state management with persisted settings storage, the desktop readiness handshake (`/api/desktop/ready`), application-level theming and internationalization providers in `apps/web/src/App.vue`, the Vue Router navigation structure, the onboarding (`/hello`) and home project hub (`/home`) pages, and workspace selection.

---

## 1. Frontend Bootstrap & Startup Sequence (`main.ts`)

The application entry point `apps/web/src/main.ts` orchestrates the startup lifecycle of the Vue 3 application. It detects desktop environments via platform flags, validates required browser and WebView2 runtime APIs, loads user settings via `loadSettings()`, initializes Pinia with state persistence using `settingsStorage`, mounts the root component, and signals desktop readiness to the backend shell [apps/web/src/main.ts:14-50]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Browser Startup"] --> B["WebView Capability Check"]
        B --> C["Settings Configuration"]
        C --> D["Desktop Readiness Signal"]
    end

    subgraph "CodeEntitySpace"
        S1["main.ts"] --> S2["getMissingBrowserFeatures()"]
        S2 --> S3["loadSettings()"]
        S3 --> S4["notifyDesktopReady()"]
        S4 --> S5["checkDesktopUpdate()"]
    end

    A --- S1
    B --- S2
    C --- S3
    D --- S4

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,S1,S2,S3,S4,S5 default;
```

Title: Startup Bootstrapping and Desktop Readiness Data Flow

```mermaid
graph TD
    Start["Window Load / main.ts"] --> CheckDesktop{"Is Desktop Mode?"}
    CheckDesktop -->|Yes| WebViewCheck["Check WebView2 APIs<br/>Map.groupBy, URL.canParse, Promise.withResolvers"]
    CheckDesktop -->|No| LoadSettings["Load User Settings<br/>loadSettings()"]
    WebViewCheck -->|Outdated API| ErrorView["Render ElResult Fallback<br/>Update WebView2 / Retry"]
    WebViewCheck -->|Valid API| LoadSettings
    LoadSettings --> PiniaInit["Initialize Pinia & Persisted State<br/>createPinia() + settingsStorage"]
    PiniaInit --> RouterInit["Initialize Vue Router<br/>router.isReady()"]
    RouterInit --> MountApp["Mount Vue App to #app"]
    MountApp --> DesktopReady{"Is Desktop?"}
    DesktopReady -->|Yes| RegisterHooks["Register Desktop Protocol & Downloads<br/>registerDesktopProtocol()"]
    RegisterHooks --> NotifyReady["POST /api/desktop/ready<br/>notifyDesktopReady()"]
    NotifyReady --> CheckUpdate["Silent Check Desktop Update<br/>checkDesktopUpdate()"]
    DesktopReady -->|No| Finish["Startup Complete"]
    ErrorView --> NotifyError["POST /api/desktop/ready?failed=true"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class CheckDesktop,WebViewCheck,PiniaInit,NotifyReady default;
```

Title: Startup Sequence Flowchart

### Key Initialization Steps
- **Desktop & Mobile Capability Checks**: On Windows desktop environments, the bootstrap checks for modern JavaScript runtime features (`Map.groupBy`, `URL.canParse`, `Promise.withResolvers`) [apps/web/src/main.ts:25-26](). On mobile runtimes, `getMissingBrowserFeatures()` validates browser capabilities [apps/web/src/main.ts:27](). If APIs are missing, initialization aborts and renders a recovery view via `ElResult` [apps/web/src/main.ts:41-45, 81-101]().
- **State Management & Persistence**: Initializes Pinia with `createPersistedState({ storage: settingsStorage })` to synchronize application configurations [apps/web/src/main.ts:46](). The `settingsStorage` adapter reads/writes subkeys inside the global `settings.stores` object or falls back to `localStorage` [apps/web/src/stores/settings.ts:16-28]().
- **Desktop Readiness Handshake**: Once mounted, a `POST` request is dispatched to `/api/desktop/ready` via `notifyDesktopReady()` to signal the Electrobun shell that rendering is complete [apps/web/src/main.ts:30-38, 60]().

Sources: [apps/web/src/main.ts:1-101](), [apps/web/src/stores/settings.ts:10-28]()

---

## 2. App Shell, Theming & Internationalization (`App.vue`)

The root component `apps/web/src/App.vue` wraps the entire application in dual-framework configuration providers to support both Element Plus and TDesign component libraries simultaneously, while managing global update observers and event guards [apps/web/src/App.vue:1-40]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Root["App Shell Root"] --> ThemeProvider["Theme & Provider Injection"]
        ThemeProvider --> Localization["Localization Mapping"]
        Localization --> GlobalMonitors["Update & Zoom Monitors"]
    end

    subgraph "CodeEntitySpace"
        C1["App.vue"] --> C2["ElConfigProvider"]
        C1 --> C3["ConfigProvider"]
        C2 --> C4["elementLocales"]
        C3 --> C5["tdesignLocales"]
        C1 --> C6["desktopUpdateSnapshot"]
    end

    Root --- C1
    ThemeProvider --- C2
    ThemeProvider --- C3
    Localization --- C4
    Localization --- C5
    GlobalMonitors --- C6

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Root,ThemeProvider,Localization,GlobalMonitors,C1,C2,C3,C4,C5,C6 default;
```

Title: App Shell Theming and Update Snapshot Architecture

### Theme & Provider Architecture
- **Dual Component Libraries**: Wraps router views inside `ElConfigProvider` for Element Plus and `ConfigProvider` for TDesign [apps/web/src/App.vue:2-3]().
- **Localization Integration**: Dynamically maps `@toonflow/i18n/vue` locale states to Element Plus (`elementLocales`) and TDesign (`tdesignLocales`), while appending chat dictionary entries via `chatLocale` [apps/web/src/App.vue:44-73]().
- **Update Observation**: Watches `desktopUpdateSnapshot` to trigger `updateBox` popups or installation failure dialogs when desktop updates encounter issues [apps/web/src/App.vue:82-111]().
- **Zoom Prevention**: Intercepts `wheel` and `keydown` events during capture phase to prevent browser-level page scaling while permitting Vue Flow canvas zoom interactions [apps/web/src/App.vue:123-132]().

Sources: [apps/web/src/App.vue:1-140]()

---

## 3. Routing Architecture (`router/index.ts`)

Navigation across Toonflow is managed by Vue Router utilizing hash history (`createWebHashHistory`) to ensure compatibility within packaged desktop environments and static web servers [apps/web/src/router/index.ts:1-4]().

| Route Path | Component / Behavior | Description |
|------------|----------------------|-------------|
| `/` | Redirects to `/hello` [apps/web/src/router/index.ts:7-9]() | Root fallback entry point. |
| `/hello` | `hello/index.vue` [apps/web/src/router/index.ts:11-14]() | Onboarding wizard; checks `useHelloStore().load()` and skips to `/home` if already completed. |
| `/home` | `home/index.vue` [apps/web/src/router/index.ts:16-18]() | Project hub and workspace file selector. |
| `/canvas` | Redirects to `/workspace` [apps/web/src/router/index.ts:20-22]() | Legacy alias redirect. |
| `/workspace` | `workspace/index.vue` [apps/web/src/router/index.ts:24-26]() | Main infinite canvas workspace and document editor. |

Sources: [apps/web/src/router/index.ts:1-29]()

---

## 4. Onboarding (`/hello`) & Home (`/home`) Workspaces

### Onboarding Wizard (`/hello`)
The hello page (`apps/web/src/pages/hello/index.vue`) guides first-time users through initial model configuration. It provides three primary pathways:
1. **TF-Router Login**: Embeds an authentication iframe pointing to the TF-Router login service, listening via `window.postMessage` for secure API key handshakes [apps/web/src/pages/hello/index.vue:11-12, 119-141]().
2. **Private Provider Configuration**: Opens the language model configuration panel (`languageModel`) for manual provider keys [apps/web/src/pages/hello/index.vue:13-15, 81]().
3. **Skip / Later**: Bypasses immediate configuration via `hello.complete()` and redirects to `/home` [apps/web/src/pages/hello/index.vue:44, 105-117]().

Sources: [apps/web/src/pages/hello/index.vue:1-157]()

### Project Hub & Workspace Picker (`/home`)
The home page (`apps/web/src/pages/home/index.vue`) acts as the project control center, letting users select workspace folders, manage recent project directories, and configure global variables before entering the infinite canvas workspace (`/workspace`).

Sources: [apps/web/src/pages/home/index.vue:1-100]()

---

# Page: Infinite Canvas Workspace

# Infinite Canvas Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/src/lib/canvasShortcuts.ts
- apps/web/src/pages/workspace/index.vue
- apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts
- apps/web/src/pages/workspace/panels/canvas/components/canvasControls.vue
- apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue
- apps/web/src/pages/workspace/panels/canvas/index.vue

</details>



## Purpose and Scope
This page provides a high-level overview of the Infinite Canvas Workspace in Toonflow, powered by Vue Flow and orchestrated through `canvasHost.vue` and `index.vue`. It covers workspace layout management, canvas persistence, serialization, minimaps, controls, and UI menus. 

As a PARENT page, this document keeps technical deep-dives brief. For detailed interaction logic, keyboard shortcuts, clipboard helpers, undo/redo batching, and patched core behaviors, see [Canvas Interaction Internals](#5.2.1). For details on tool runtimes, agent context bridges, and programmatic canvas control, see [Canvas Tools & Agent Canvas Bridge](#5.2.2).

---

## 1. Canvas Host & Orchestration (`canvasHost` and `index.vue`)

The infinite canvas workspace is structured hierarchically. At the outer layer, `canvasHost.vue` manages multiple active canvas tabs or dynamically spawned instances within a workspace `[apps/web/src/pages/workspace/panels/canvas/canvasHost.vue:1-39]()`. It handles background canvas isolation and delegates events to active panels `[apps/web/src/pages/workspace/panels/canvas/canvasHost.vue:1-18]()`.

Beneath `canvasHost.vue`, `apps/web/src/pages/workspace/panels/canvas/index.vue` serves as the primary orchestration hub for the Vue Flow instance. It configures graph behavior such as strict connection modes (`ConnectionMode.Strict`), zoom/pan settings, grid snapping, and node type registries `[apps/web/src/pages/workspace/panels/canvas/index.vue:18-56]()`. It also hosts auxiliary layout components like `canvasMenu`, `canvasControls`, `nodeMenu`, and `selectionToolbar` `[apps/web/src/pages/workspace/panels/canvas/index.vue:65-102]()`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Multi-Canvas Tab Management"] --> B["Canvas Orchestration & Vue Flow Setup"]
    end
    subgraph "Code_Entity_Space"
        C["apps/web/src/pages/workspace/panels/canvas/canvasHost.vue"] --> D["apps/web/src/pages/workspace/panels/canvas/index.vue"]
        D --> E["@vue-flow/core VueFlow"]
        D --> F["canvasControls.vue"]
        D --> G["canvasMenu.vue"]
    end
```

**Sources:** `[apps/web/src/pages/workspace/panels/canvas/canvasHost.vue:1-39]()`, `[apps/web/src/pages/workspace/panels/canvas/index.vue:18-102]()`

---

## 2. Autosave, Persistence & Serialization (`canvasFile.ts`)

Canvas data structures—including nodes, edges, and viewport positions—are serialized and saved to workspace files. The helper module `canvasFile.ts` validates canvas file headers (`toonflowCanvas: true`) and calculates asset dependencies to ensure associated media files inside workspace directories are correctly retained or cleaned up `[apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts:92-124]()`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        WS["Workspace File Persistence"] --> AC["Asset Directory Association"]
    end
    subgraph "Code_Entity_Space"
        CF["apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts"] --> ICF["importCanvasFiles"]
        CF --> ULF["uploadNodeFile"]
    end
```

**Sources:** `[apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts:92-124]()`

---

## 3. Canvas Controls & Menus (`canvasControls.vue` & `canvasMenu.vue`)

The canvas user interface provides immediate controls for navigation and project structure management:
- **`canvasControls.vue`**: Renders a floating panel containing toggles for the minimap (`mini-map`), asset library, grid snapping (`snapEnabled`), edge visibility (`showEdges`), zoom controls, fit-to-view actions, and node alignment/reorganization tools `[apps/web/src/pages/workspace/panels/canvas/components/canvasControls.vue:1-116]()`.
- **`canvasMenu.vue`**: Manages project naming, workspace file switching via dropdown pickers, and creation/deletion of individual canvas JSON files `[apps/web/src/pages/workspace/panels/canvas/index.vue:69-71]()`.

**Sources:** `[apps/web/src/pages/workspace/panels/canvas/components/canvasControls.vue:1-116]()`, `[apps/web/src/pages/workspace/panels/canvas/index.vue:69-71]()`

---

## 4. Child Page References

For lower-level technical mechanics, refer to the respective child pages:
- **Canvas Interaction Internals**: Refer to [Canvas Interaction Internals](#5.2.1) for details on clipboard mechanics, selection helpers, undo/redo history batching, shortcuts (`[apps/web/src/lib/canvasShortcuts.ts:1-30]()`), and patched core Vue Flow behaviors.
- **Canvas Tools & Agent Canvas Bridge**: Refer to [Canvas Tools & Agent Canvas Bridge](#5.2.2) for details on `useCanvasTools`, the `CanvasContext` interface, and the remote execution round-trip allowing AI agents to manipulate nodes.

**Sources:** `[apps/web/src/lib/canvasShortcuts.ts:1-30]()`

---

# Page: Canvas Interaction Internals

# Canvas Interaction Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- apps/web/src/components/agent/attachmentList.vue
- apps/web/src/components/agent/attachmentPreview.vue
- apps/web/src/components/agent/textAttachments.ts
- apps/web/src/lib/canvasShortcuts.ts
- apps/web/src/pages/workspace/canvasFile.ts
- apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts
- apps/web/src/pages/workspace/panels/canvas/canvasHost.vue
- apps/web/src/pages/workspace/panels/canvas/components/canvasMenu.vue
- apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue
- apps/web/src/pages/workspace/panels/canvas/index.vue
- apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts
- apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts

</details>



This page details the implementation of the canvas interaction layer in the Toonflow web frontend (`apps/web`), focusing on clipboard operations, keyboard shortcut management, selection layout helpers, canvas query engines, transaction history with undo/redo batching, node/canvas menus, file drop/import, `canvasFile` persistence, and the patched `vue-flow` core behaviors.

---

## 1. Clipboard & IndexedDB Serialization

Clipboard operations for nodes and edges are managed by `apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts`. Rather than relying solely on text strings, Toonflow uses an IndexedDB database named `toonflow.nodeClipboard` to store complete node configurations and edge connections while emitting a unique command URI string (`toonflow:paste-node:<uuid>`) to the system clipboard.

```mermaid
graph TD
    copyNodesToClipboard["copyNodesToClipboard()"] --> jsonStringify["JSON.parse(JSON.stringify(nodes))"]
    jsonStringify --> stripFields["Strip runtime fields (computedPosition, handleBounds, selected)"]
    stripFields --> openClipboardDatabase["openClipboardDatabase()"]
    openClipboardDatabase --> storeSnapshot["Store snapshot at 'latest' with command URI"]
    storeSnapshot --> writeClipboardText["writeClipboardData() / writeClipboardText(command)"]
    
    sub5["Code Entity Space"]
    style copyNodesToClipboard fill:none
    style openClipboardDatabase fill:none
    style writeClipboardText fill:none
```
Sources: `apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts`

### Key Implementation Details
* **Database Management**: `openClipboardDatabase()` initializes and opens the `toonflow.nodeClipboard` IndexedDB store [apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts:10-17]().
* **Snapshot Filtering**: `copyNodesToClipboard()` serializes selected nodes and internal edges, filtering out volatile runtime properties such as `computedPosition`, `handleBounds`, `selected`, `dimensions`, `resizing`, `dragging`, and `events` [apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts:39-57]().
* **Cross-Project File Guards**: `readClipboardNodes()` verifies that any referenced workspace files belong to the active project directory, throwing an error if a user attempts to cross-paste file dependencies across different projects [apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts:92-96]().

Sources: `apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts`

---

## 2. Keyboard Shortcuts & Event Mapping

Keyboard shortcuts are centralized in `apps/web/src/lib/canvasShortcuts.ts`. The module provides normalization routines, modifier detection (`Ctrl`, `Alt`, `Shift`, `Meta`), and event matcher bindings for actions such as grouping, panning, zooming, node creation, copying, pasting, and undo/redo operations.

### Shortcut Definitions & Normalization
* **Default Shortcuts**: Defined in `defaultCanvasShortcuts`, mapping logical actions like `group`, `arrange`, `zoomIn`, and `fitView` to platform-aware modifier combinations (e.g., `Meta` on macOS, `Ctrl` on Windows/Linux) [apps/web/src/lib/canvasShortcuts.ts:1-26]().
* **Normalization**: `normalizeShortcut()` validates key bindings, checks for duplicate modifiers, and standardizes shortcut strings [apps/web/src/lib/canvasShortcuts.ts:70-83]().
* **Event Matching**: `shortcutMatches()` inspects incoming `KeyboardEvent` streams to determine if they trigger a configured canvas action [apps/web/src/lib/canvasShortcuts.ts:104-106]().

Sources: `apps/web/src/lib/canvasShortcuts.ts`

---

## 3. Selection, Arrangement & File Drop Helpers

Selection processing, automatic layout arrangement, and drag-and-drop file imports are implemented in `apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts`, `arrangeSelection.ts`, and `selectionNodes.ts`.

### File Drop & Import Pipelines
* **File Drag Validation**: `isCanvasFileDrag()` inspects `DataTransfer` types for `application/toonflow-asset` or standard file drops [apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts:62-64]().
* **Drop Processing**: `dropCanvasFiles()` reads asset blobs or dropped OS files and dispatches them to `importCanvasFiles()` [apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts:73-90]().
* **Node Generation from Files**: `importCanvasFiles()` maps dropped image, audio, video, or text files to corresponding remote node components (`remote-imageNode`, `remote-textNode`, etc.) and adds them to the Vue Flow instance [apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts:92-124]().

Sources: `apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts`, `apps/web/src/pages/workspace/panels/canvas/arrangeSelection.ts`

---

## 4. Canvas Queries & Data Projections

Agent interactions with the canvas are mediated by query utilities in `apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts`. This module projects node trees, edges, and viewport states safely to prevent excessive memory consumption or circular JSON references.

### Safeguards and Limits
* **JSON Size Bounding**: `jsonSize()` recursively evaluates memory footprint and enforces hard byte limits (e.g., 64KB response thresholds) [apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts:18-58]().
* **Value Projection**: `projectValue()` truncates excessively deep nested objects, oversized strings, and circular references while providing pagination and offset markers [apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts:61-123]().
* **Read Tool Routing**: Restricts tool execution to safe read methods defined in `readNames` (e.g., `getCanvas`, `findCanvasNodes`, `getCanvasNodes`, `getCanvasEdges`, `getNodeTools`) [apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts:13-16]().

Sources: `apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts`

---

## 5. History & Undo/Redo Batching

The history engine in `apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts` provides transactional undo/redo capabilities with automatic debouncing, revision tracking, and node event synchronization.

```mermaid
graph TD
    userMutation["User Action / Mutation"] --> recordDebounce["record() / commit() (debounced)"]
    recordDebounce --> captureSnapshot["capture() CanvasSnapshot"]
    captureSnapshot --> pushStack["Push to snapshots stack (max 101 steps)"]
    
    undoAction["undo() / redo()"] --> restoreFunc["restore(index)"]
    restoreFunc --> emitNodeEvents["Emit 'save' and 'delete' via useNodeEvent()"]
    emitNodeEvents --> updateFlow["flow.setNodes() / flow.setEdges()"]
    updateFlow --> nextTickCheck["nextTick() & revision validation"]
    
    sub5["Code Entity Space"]
    style userMutation fill:none
    style recordDebounce fill:none
    style restoreFunc fill:none
    style emitNodeEvents fill:none
    style updateFlow fill:none
```
Sources: `apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts`

### Snapshot Management & Restoration
* **History Depth**: Retains up to 101 steps of structural canvas snapshots; internal node states, media generation outputs, and external files are kept separate from structural undo history [apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts:40-41]().
* **Node Event Dispatch**: During history rollback (`restore()`), the engine dispatches `save` and `delete` lifecycle events to affected nodes using `useNodeEvent()` [apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts:71-74]().
* **Drag Grouping**: `onNodeDragStart` and `onNodeDragStop` group node-dragging motions into single atomic history checkpoints [apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts:146-162]().

Sources: `apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts`

---

## 6. Node Menus & Canvas File Persistence

Canvas menus and file operations are handled by `apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue`, `canvasMenu.vue`, and `apps/web/src/pages/workspace/canvasFile.ts`.

### Menus & Persistence Mechanics
* **Node Context Menus**: `nodeMenu.vue` manages contextual operations like creating selection duplicates, aligning/arranging selected nodes horizontally or vertically, and cleaning up deleted nodes [apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue:33-53]().
* **Canvas Menu & Project Name**: `canvasMenu.vue` handles renaming workspace project names, triggering canvas picker directory trees, and displaying provider credit balances [apps/web/src/pages/workspace/panels/canvas/components/canvasMenu.vue:3-58]().
* **Canvas File Validation**: `isCanvasFile()` reads the header bytes of workspace JSON files to confirm the presence of the `{ toonflowCanvas: true }` marker flag [apps/web/src/pages/workspace/canvasFile.ts:27-52]().

Sources: `apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue`, `apps/web/src/pages/workspace/panels/canvas/components/canvasMenu.vue`, `apps/web/src/pages/workspace/canvasFile.ts`

---

## 7. Patched Vue-Flow Core & Multi-Canvas Hosting

Toonflow applies targeted patches to the upstream Vue Flow library via `patches/vueFlowCore.patch`, while `apps/web/src/pages/workspace/panels/canvas/canvasHost.vue` coordinates multiple concurrent canvas instances and background tabs.

### Multi-Canvas Hosting
* **Instance Management**: `canvasHost.vue` maintains an active map of canvas panel instances (`instances`) indexed by runtime keys [apps/web/src/pages/workspace/panels/canvas/canvasHost.vue:38-40]().
* **Canvas Activation**: `ensureCanvas()` reads json canvas documents dynamically from workspace files, validating viewport coordinates and node structures before instantiating active panels [apps/web/src/pages/workspace/panels/canvas/canvasHost.vue:77-95]().
* **Patched Core**: Upstream `vue-flow` behaviors are modified via patch files to correct multi-selection bounds calculation, custom CSS scaling offsets, and background tab lifecycle preservation.

Sources: `apps/web/src/pages/workspace/panels/canvas/canvasHost.vue`, `patches/vueFlowCore.patch`

---

# Page: Canvas Tools & Agent Canvas Bridge

# Canvas Tools & Agent Canvas Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/subAgent.ts
- apps/server/src/agent/teams/index.ts
- apps/server/src/agent/teams/remote.ts
- apps/server/src/agent/tools/subAgent.ts
- apps/web/src/lib/canvasShortcuts.ts
- apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts
- apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts
- apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue
- apps/web/src/pages/workspace/panels/canvas/index.vue
- apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts
- packages/providers/src/media/tfRouter.ts
- packages/teamScaffold/readme.md
- packages/toolScaffold/src/runtime.ts
- packages/tools/canvas/src/nodeFocusCard.vue

</details>



## Purpose and Scope
This page details the implementation of the agent-canvas bridge in Toonflow, which enables AI agents to inspect, query, and manipulate the infinite Vue Flow canvas programmatically. It covers `useCanvasTools`, the `CanvasContext` contract exposed to the agent runtime, the tool execution contracts in `packages/tools/canvas`, the interactive `nodeFocusCard` UI component, and the end-to-end `canvasCall`/`canvasResult` round-trip mechanism.

---

## 1. Architecture of the Agent Canvas Bridge
The agent-canvas bridge decouples the backend agent runtime (hosted via `@earendil-works/pi-coding-agent`) from the frontend Vue Flow instance (`apps/web/src/pages/workspace/panels/canvas/index.vue`). The bridge acts as a secure communication channel where tool calls initiated by the LLM are serialized, validated against strict Zod schemas, translated into canvas mutations via `useCanvasTools`, and committed to the workspace state with automatic persistence (`flushSave()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["UserPrompt"] --> B["PiAgentRuntime"]
    end
    subgraph "Code Entity Space"
      B --> C["CanvasToolPlugin<br/>packages/tools/canvas/src/index.ts"]
      C --> D["CanvasContext<br/>packages/toolScaffold/src/runtime.ts"]
      D --> E["useCanvasTools<br/>apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts"]
      E --> F["VueFlowInstance<br/>@vue-flow/core"]
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:8-111](), [packages/toolScaffold/src/runtime.ts:69-72]()

---

## 2. The `CanvasContext` and Canvas Runtime API
The agent interacts with the canvas exclusively through the `CanvasContext` interface defined in `packages/toolScaffold/src/runtime.ts` and implemented in the frontend via `useCanvasTools`. 

The backend tool plugin (`packages/tools/canvas/src/index.ts`) exposes operations defined by `canvasSchemas` in `packages/tools/canvas/src/runtime.ts`. Supported operations include:
* **Inspection**: `getCanvas`, `findCanvasNodes`, `getCanvasNodes`, `getCanvasEdges`, `getNodeTools`
* **Navigation & Management**: `addCanvas`, `switchCanvas`, `renameCanvas`
* **Canvas Mutation**: `addNode`, `deleteNodes`, `moveNodes`, `renameNodes`, `connectNodes`, `deleteEdges`, `selectNodes`, `arrangeCanvas`, `fitCanvas`, `nodeTools`

```mermaid
graph TD
    subgraph "Natural Language Space"
      NL["AgentTaskInstruction"] --> Agent["AIModelSession"]
    end
    subgraph "Code Entity Space"
      Agent --> TC["CanvasToolCall<br/>packages/tools/canvas/src/runtime.ts"]
      TC --> CC["CanvasContext.call<br/>packages/toolScaffold/src/runtime.ts"]
      CC --> Exec["execute<br/>useCanvasTools.ts"]
      Exec --> VF["VueFlowStore<br/>@vue-flow/core"]
    end
    style NL fill:#fff,stroke:#333,stroke-width:2px
    style Agent fill:#fff,stroke:#333,stroke-width:2px
    style TC fill:#fff,stroke:#333,stroke-width:2px
    style CC fill:#fff,stroke:#333,stroke-width:2px
    style Exec fill:#fff,stroke:#333,stroke-width:2px
    style VF fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [packages/toolScaffold/src/runtime.ts:59-72](), [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:57-111]()

---

## 3. Implementation of `useCanvasTools` & Canvas Queries
The `useCanvasTools` function (`apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts`) manages reactive synchronization between Vue Flow and the agent. 

### Key Internal Mechanisms
1. **Revision Tracking**: `nodeRevision` and `edgeRevision` counters are incremented via shallow watchers on `flow.nodes` and `flow.edges` to prevent deep-inspecting node data on every mutation.
2. **Query Engine**: `createCanvasQueries` handles filtered pagination, cursor-based chunking, and property projection (`getCanvasNodes`, `findCanvasNodes`).
3. **Async Request Execution & Abort Safety**: The `call()` method wraps execution in a composite `AbortSignal` combining workspace signals, canvas bindings, and a 120-second timeout.
4. **Auto-Persisting**: Except for read operations and `selectNodes`, mutating actions trigger `options.flushSave()` to sync state to disk.

Sources: [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:8-111](), [apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts:134-153]()

---

## 4. UI Integration: `nodeFocusCard.vue`
When an agent performs node-level operations or invokes `nodeTools`, the UI renders compact focus chips via `packages/tools/canvas/src/nodeFocusCard.vue`.

### Data Flow and Interaction
1. **Argument & Result Parsing**: `nodeFocusCard.vue` inspects tool call arguments and results to extract impacted `nodeId` values and labels.
2. **Canvas Context Injection**: It injects the `canvas` context via Vue's dependency injection (`provide`/`inject`).
3. **Focus Round-Trip**: Clicking a chip invokes `canvas.call({ name: "fitCanvas", args: { nodeIds: [nodeId] } })` and `canvas.call({ name: "selectNodes", args: { nodeIds: [nodeId] } })` to pan, zoom, and select the target node on the active infinite canvas.

```mermaid
sequenceDiagram
    participant User as "UserInterface"
    participant Card as "nodeFocusCard.vue"
    participant Ctx as "CanvasContext"
    participant VF as "VueFlowInstance"

    User->>Card: "Click node focus chip"
    Card->>Ctx: "call('fitCanvas', { nodeIds: [nodeId] })"
    Ctx->>VF: "findNode & panToNode"
    Card->>Ctx: "call('selectNodes', { nodeIds: [nodeId] })"
    Ctx->>VF: "setNodesSelected(true)"
    VF-->>User: "Canvas centers and selects target node"
```
Sources: [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:57-111]()

---

# Page: Agent Conversation UI

# Agent Conversation UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/mentionSources.ts
- apps/server/src/agent/runtime/index.ts
- apps/server/src/agent/runtime/sessions.ts
- apps/web/src/components/agent/attachmentList.vue
- apps/web/src/components/agent/attachmentPreview.vue
- apps/web/src/components/agent/conversation.vue
- apps/web/src/components/agent/index.vue
- apps/web/src/components/agent/mentionMenu.vue
- apps/web/src/components/agent/mentionSources.ts
- apps/web/src/components/agent/menu.vue
- apps/web/src/components/agent/textAttachments.ts
- apps/web/src/pages/home/index.vue
- apps/web/src/pages/workspace/components/floatingAgent.vue
- apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts
- packages/nodes/imageGenerationNode/src/index.vue
- packages/nodes/videoGenerationNode/src/index.vue

</details>



This page documents the technical implementation of the Agent Conversation UI in `apps/web/src/components/agent/` and its hosting layout inside `apps/web/src/pages/workspace/components/floatingAgent.vue` [apps/web/src/pages/workspace/components/floatingAgent.vue:1-43](). It covers the floating/docked agent panel, the `conversation.vue` virtualized message viewport, the `xSender` rich-text editor integration, reply stream parsing, tool message rendering, attachment lists and previews, and the multi-source mention system.

---

## 1. Floating Agent Panel & Layout Integration

The agent interface is housed within a floating or dockable container implemented by `floatingAgent.vue` [apps/web/src/pages/workspace/components/floatingAgent.vue:1-43](). It manages visibility via a Vue model, supports keyboard and pointer-driven resizing across left, right, and bottom borders [apps/web/src/pages/workspace/components/floatingAgent.vue:16-28](), and allows toggling between a free-floating window and a right-side docked layout [apps/web/src/pages/workspace/components/floatingAgent.vue:31-42]().

The panel integrates with `index.vue` [apps/web/src/components/agent/index.vue:1-34](), which acts as the conversation coordinator managing active sessions, history drawers, and parent-child sub-agent event delivery.

```mermaid
graph TD
    subCode["Code Entity Space"]
        FA["floatingAgent.vue"] --> AG["agent/index.vue"]
        AG --> CV["conversation.vue"]
        AG --> MN["agent/menu.vue"]
    end
    subNat["Natural Language Space"]
        Panel["Floating/Docked Panel"] --> Coordinator["Agent Session Coordinator"]
        Coordinator --> ChatUI["Chat Conversation View"]
        Coordinator --> MenuBar["Agent Menu & Sub-Agents"]
    end
    FA --- Panel
    AG --- Coordinator
    CV --- ChatUI
    MN --- MenuBar

    style FA fill:none,stroke:#333,stroke-width:2px
    style AG fill:none,stroke:#333,stroke-width:2px
    style CV fill:none,stroke:#333,stroke-width:2px
    style MN fill:none,stroke:#333,stroke-width:2px
```

*Sources: `apps/web/src/pages/workspace/components/floatingAgent.vue:1-43`, `apps/web/src/components/agent/index.vue:1-34`*

### Interaction & Resizing Logic
Pointer interactions are captured via `startInteraction` and moved using `moveInteraction` [apps/web/src/pages/workspace/components/floatingAgent.vue:135-161](). Keyboard resizing is handled by `resizeWithKeyboard` for arrow keys targeting specific dimensions [apps/web/src/pages/workspace/components/floatingAgent.vue:120-127]().

*Sources: `apps/web/src/pages/workspace/components/floatingAgent.vue:120-161`*

---

## 2. Conversation View & Virtualized Message List

The main interaction surface is defined in `apps/web/src/components/agent/conversation.vue` [apps/web/src/components/agent/conversation.vue:1-104](). It renders messages using a virtualized list container (`messageList`) coupled with a virtualizer (`messageVirtualizer.getTotalSize()`) to optimize DOM rendering performance for long conversation threads [apps/web/src/components/agent/conversation.vue:4-35]().

```mermaid
graph TD
    subCode["Code Entity Space"]
        CV["conversation.vue"] --> MV["messageVirtualizer"]
        MV --> DR["visibleMessages"]
        DR --> CI["chat-item"]
        CI --> MM["messageMarkdown"]
        CI --> TM["toolMessage.vue"]
        CI --> AL["attachmentList.vue"]
    end
    subNat["Natural Language Space"]
        Container["Conversation View"] --> VirtualList["Virtualized List Viewport"]
        VirtualList --> Row["Message Row Renderer"]
        Row --> ChatBubble["Chat Item Bubble"]
        ChatBubble --> Markdown["Markdown Parser"]
        ChatBubble --> ToolBox["Tool Execution Box"]
        ChatBubble --> AttList["Attachment Container"]
    end
    CV --- Container
    MV --- VirtualList
    DR --- Row
    CI --- ChatBubble
    MM --- Markdown
    TM --- ToolBox
    AL --- AttList

    style CV fill:none,stroke:#333,stroke-width:2px
    style MV fill:none,stroke:#333,stroke-width:2px
    style CI fill:none,stroke:#333,stroke-width:2px
```

*Sources: `apps/web/src/components/agent/conversation.vue:4-60`*

*Sources: `apps/web/src/components/agent/conversation.vue:1-104`*

---

## 3. xSender Editor & Reply Stream Parsing

Input composition uses the `xSender` rich text editor package, embedded via a ref container (`senderElement`) [apps/web/src/components/agent/conversation.vue:104-104](). It handles multi-line input, tag mentions, and shortcut handling.

Reply streaming parses incoming Server-Sent Events or chunked responses into structured parts (such as `thinking`, `text`, and `tool` execution blocks) [apps/web/src/components/agent/conversation.vue:41-54](). Tool messages are delegated to `toolMessage.vue` for interactive visualization [apps/web/src/components/agent/conversation.vue:52-52]().

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant XS as "xSender Editor"
    participant RT as "Runtime Streaming"
    participant CV as "conversation.vue"

    User->>XS: "Type Prompt / Mention / Attach"
    XS->>CV: "Submit Message / Draft"
    CV->>RT: "POST /api/agent"
    RT-->>CV: "Stream AgentEvent Chunks"
    CV->>CV: "Parse Parts (thinking, text, tool)"
    CV->>XS: "Render Virtualized DOM Rows"
```

*Sources: `apps/web/src/components/agent/conversation.vue:41-104`*

*Sources: `apps/web/src/components/agent/conversation.vue:41-104`*

---

## 4. Attachment Management

Attachments are managed via `attachmentList.vue` [apps/web/src/components/agent/attachmentList.vue:1-5]() and previewed through `attachmentPreview.vue` [apps/web/src/components/agent/attachmentPreview.vue:1-40](). Text attachments are processed using helper utilities in `textAttachments.ts` [apps/web/src/components/agent/textAttachments.ts:1-17]().

| Component / Utility | File Path | Role |
| :--- | :--- | :--- |
| `attachmentList.vue` | `apps/web/src/components/agent/attachmentList.vue` | Renders a flex-wrap container for attachment thumbnails [apps/web/src/components/agent/attachmentList.vue:1-21]() |
| `attachmentPreview.vue` | `apps/web/src/components/agent/attachmentPreview.vue` | Handles image, video, and text previews, blob URL creation, and removal/restoration [apps/web/src/components/agent/attachmentPreview.vue:1-101]() |
| `textAttachments.ts` | `apps/web/src/components/agent/textAttachments.ts` | Validates and constructs text/plain files from pasted or dragged text [apps/web/src/components/agent/textAttachments.ts:1-17]() |

*Sources: `apps/web/src/components/agent/attachmentList.vue:1-21`, `apps/web/src/components/agent/attachmentPreview.vue:1-101`, `apps/web/src/components/agent/textAttachments.ts:1-18`*

---

## 5. Mention System

The mention system allows users to reference workspace files, canvas nodes, and external sources directly within the `xSender` editor. It consists of several coordinated modules:

- **`mentionMenu.vue`**: Popover menu displaying selectable mention targets.
- **`mentionContent.vue`**: Renders embedded mention chips inside messages [apps/web/src/components/agent/conversation.vue:56-56]().
- **`mentionThumbnail.vue`**: Generates thumbnail icons for mention entities.
- **`mentionSources.ts`**: Resolves mention targets from the workspace and canvas context.
- **`mentionText.ts`**: Formats mention syntax for plain text exports and prompt construction.

```mermaid
graph TD
    subCode["Code Entity Space"]
        XS["xSender Editor"] --> MM["mentionMenu.vue"]
        MM --> MS["mentionSources.ts"]
        XS --> MC["mentionContent.vue"]
        MC --> MT["mentionThumbnail.vue"]
        MC --> MTX["mentionText.ts"]
    end
    subNat["Natural Language Space"]
        Editor["Rich Text Input"] --> MentionPopup["Mention Selection Menu"]
        MentionPopup --> SourceResolver["Workspace/Canvas Sources"]
        Editor --> MentionChip["Rendered Mention Tag"]
        MentionChip --> Thumbnail["Entity Thumbnail"]
        MentionChip --> TextFormatter["Plain Text Serializer"]
    end
    XS --- Editor
    MM --- MentionPopup
    MS --- SourceResolver
    MC --- MentionChip
    MT --- Thumbnail
    MTX --- TextFormatter

    style XS fill:none,stroke:#333,stroke-width:2px
    style MM fill:none,stroke:#333,stroke-width:2px
    style MC fill:none,stroke:#333,stroke-width:2px
```

*Sources: `apps/web/src/components/agent/conversation.vue:56-56`*

*Sources: `apps/web/src/components/agent/conversation.vue:56-56`*

---

# Page: Settings UI

# Settings UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/package.json
- apps/server/src/utils/desktop/index.ts
- apps/server/src/utils/ffmpeg/index.ts
- apps/web/src/components/settings/index.vue
- apps/web/src/components/settings/panels/about.vue
- apps/web/src/pages/home/workspacePicker.vue
- apps/web/src/stores/desktopUpdate.ts
- packages/ffmpeg/src/index.ts

</details>



This page provides an overview of the Settings UI dialog system in Toonflow, which acts as the central control surface for managing user preferences, language and media model providers, plugin installations, device links, and advanced developer diagnostics. The settings dialog is implemented as a modular modal component located in `apps/web/src/components/settings/index.vue` [apps/web/src/components/settings/index.vue:1-36] utilizing a side-navigation layout with dynamic component loading [apps/web/src/components/settings/index.vue:56-88].

For detailed information on specific subsystems, see the child pages:
- [Model & Provider Settings Panels](#5.4.1) — Details on language and media model configuration panels, provider lists, and connectivity validation.
- [Developer & About Panels](#5.4.2) — Details on developer options, local storage management, and update source configurations.

---

## 1. Dialog Structure & Navigation

The settings interface (`apps/web/src/components/settings/index.vue`) provides a tabbed sidebar layout separating settings into semantic groups including general configuration, visual theming, model providers, market spaces, communication, and developer options [apps/web/src/components/settings/index.vue:56-88]. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""Settings Modal Trigger""] -->|""Click Settings""| B[""Sidebar Navigation Panel""]
        B -->|""Select Tab""| C[""Active Settings Component""]
    end
    subgraph "CodeEntitySpace"
        B -->|""settingsPanels""| D[""index.vue (apps/web/src/components/settings/index.vue)""]
        C -->|""defineAsyncComponent()""| E[""Panel Views (ui.vue, about.vue, etc.)""]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Settings UI Component Hierarchy and Navigation Flow.*

Sources: `apps/web/src/components/settings/index.vue` [apps/web/src/components/settings/index.vue:1-91]

---

## 2. General, UI, & Feature Panels

Beyond model configuration and developer tooling, the settings dialog coordinates multiple peripheral panels for customizing the environment:
- **UI & General Settings**: Managed via `apps/web/src/components/settings/panels/ui.vue` and `general/index.vue`, handling theme preferences, language settings, and core application paths [apps/web/src/components/settings/index.vue:57-58].
- **Plugin Market & MCP**: Provides access to marketplace extensions (`pluginMarket/index.vue`) and Model Context Protocol integrations (`mcp/index.vue`) [apps/web/src/components/settings/index.vue:68-74].
- **Device Link**: Allows cross-device pairing and synchronization for multi-device deployments (omitted on mobile runtimes) [apps/web/src/components/settings/index.vue:75-77].

Sources: `apps/web/src/components/settings/index.vue` [apps/web/src/components/settings/index.vue:56-88]

---

## 3. Model & Provider Settings Panels

The **Text Model** (`languageModel`) and **Media Model** (`mediaModel`) configuration panels allow users to register, configure, and test API endpoints for language models and media generation models (such as image, video, and audio synthesis providers) [apps/web/src/components/settings/index.vue:60-66].

For a complete breakdown of provider lists, custom provider dialogs, prompt helpers, and model connectivity validation routines, see [Model & Provider Settings Panels](#5.4.1).

Sources: `apps/web/src/components/settings/index.vue` [apps/web/src/components/settings/index.vue:60-66]

---

## 4. Developer & About Panels

The **Developer Options** and **About** panels provide advanced debugging facilities, local storage inspection, manual plugin injection, update source management, and application versioning information [apps/web/src/components/settings/index.vue:86-87].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""About & Update Panel""] -->|""Select Update Source""| B[""Official / GitHub / Custom Source""]
        A -->|""Check for Updates""| C[""Update Action Trigger""]
        A -->|""View Sponsors & Community""| D[""QR Code Popovers""]
    end
    subgraph "CodeEntitySpace"
        B -->|""saveUpdateSource()""| E[""about.vue (apps/web/src/components/settings/panels/about.vue)""]
        C -->|""checkDesktopUpdate()""| F[""desktopUpdate.ts (apps/web/src/stores/desktopUpdate.ts)""]
        E -->|""getDesktopUpdate()""| G[""utils/desktop/index.ts (apps/server/src/utils/desktop/index.ts)""]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: About and Update Panel Architecture.*

For details on these restricted tooling interfaces, update workflows, and local storage inspectors, see [Developer & About Panels](#5.4.2).

Sources: `apps/web/src/components/settings/panels/about.vue` [apps/web/src/components/settings/panels/about.vue:1-150], `apps/web/src/stores/desktopUpdate.ts` [apps/web/src/stores/desktopUpdate.ts:1-25], `apps/server/src/utils/desktop/index.ts` [apps/server/src/utils/desktop/index.ts:78-90]

---

# Page: Model & Provider Settings Panels

# Model & Provider Settings Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/app.ts
- apps/web/src/components/settings/panels/languageModel/addCustomProviderDialog.vue
- apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue
- apps/web/src/components/settings/panels/languageModel/index.vue
- apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue
- apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue
- packages/providers/src/media/compshare.ts
- packages/tools/browser/src/host.ts

</details>



This page details the implementation and data flow of the Language Model (`languageModel`) and Media Model (`mediaModel`) settings panels within the Toonflow web frontend (`apps/web`). These panels enable users to manage built-in and custom AI service providers, configure API keys, fetch and test available models, define context/token parameters, and import custom provider implementations via file upload or prompt-assisted generation.

---

## 1. Panels Overview & Architecture

The settings panels decouple provider definitions (packaged in `@toonflow/providers`) from user-specific runtime configurations stored in the persistent configuration store (`apps/web/src/stores/settings.ts`) [apps/web/src/components/settings/panels/languageModel/index.vue:46](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:67]().

- **Language Model Panel (`languageModel/index.vue`)**: Manages LLM providers like `tfRouter` and custom OpenAI/Anthropic-compatible endpoints. It supports dynamic model discovery and API key mutations [apps/web/src/components/settings/panels/languageModel/index.vue:4-131]().
- **Media Model Panel (`mediaModel/index.vue`)**: Manages file-backed or built-in media providers (e.g., `tfRouter`, `apiMart`, `metaso`, `compshare`), handling image, video, and audio generation models with specialized reference modes (`singleImage`, `startEndRequired`, etc.) [packages/providers/src/media/compshare.ts:1-89](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:85-90]().

```mermaid
graph TD
    User["UserClickAction"] --> LangIndex["LanguageModelIndex [apps/web/src/components/settings/panels/languageModel/index.vue]"]
    User --> MediaIndex["MediaModelIndex [apps/web/src/components/settings/panels/mediaModel/index.vue]"]
    LangIndex --> AddLangDlg["AddProviderDialog [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue]"]
    LangIndex --> CustomLangDlg["AddCustomProviderDialog [apps/web/src/components/settings/panels/languageModel/addCustomProviderDialog.vue]"]
    MediaIndex --> AddMediaDlg["AddCustomMediaDialog [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue]"]
    MediaIndex --> EditMediaDlg["EditProviderDialog [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue]"]
    AddLangDlg --> ServerApi["ServerEndpoints [/api/providers/models]"]
    CustomLangDlg --> ServerApi
```

**Sources:** [apps/web/src/components/settings/panels/languageModel/index.vue:1-131](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:1-55](), [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:1-97]()

---

## 2. Provider Lists & Configuration Management

Both panels render installed providers using card layouts (`el-card`), distinguishing official providers (e.g., `tfRouter`) with dedicated branding and account status components (`tfAccount.vue`) [apps/web/src/components/settings/panels/languageModel/index.vue:4-31]().

### Key Data Structures & Operations

| Operation | Language Model Component | Media Model Component | Code Reference |
|-----------|----------------|----------------|----------------|
| **Listing Providers** | `customProviders` from settings store | `mediaProviderConfigs` and built-ins | [apps/web/src/components/settings/panels/languageModel/index.vue:46](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:96]() |
| **Saving API Key** | `saveSettings` persistence hook | `saveSettings` under `mediaProviderConfigs` | [apps/web/src/components/settings/panels/languageModel/index.vue:92](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:67]() |
| **Model Refresh** | POST `/api/providers/models` | POST `/api/providers/media/models` | [apps/web/src/components/settings/panels/languageModel/index.vue:113](), [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:39-42]() |

**Sources:** [apps/web/src/components/settings/panels/languageModel/index.vue:46-130](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:60-146]()

---

## 3. Add & Edit Provider Dialogs

Adding or editing providers is managed through specialized dialog components (`addProviderDialog.vue`, `addCustomProviderDialog.vue`, and `editProviderDialog.vue`).

### Built-in vs. Custom Provider Flow

```mermaid
sequenceDiagram
    participant UI as "SettingsPanel [index.vue]"
    participant Dialog as "AddProviderDialog [addProviderDialog.vue]"
    participant Server as "ExpressBackend [/api/providers/models]"
    
    UI->>Dialog: openProvider()
    Dialog->>Dialog: Select Builtin Provider (e.g., OpenAI)
    Dialog->>Dialog: User types API Key (with 500ms debounce)
    Dialog->>Server: POST /api/providers/models {apiUrl, protocol, apiKey}
    Server-->>Dialog: { code: 200, data: ModelList }
    Dialog->>UI: Save customProviders / mediaProviderConfigs
```

**Sources:** [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:93-132](), [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:1-134]()

- **Debounced Model Fetching**: In `addProviderDialog.vue`, changes to `apiKey` trigger a debounced `setTimeout` (500ms) with an `AbortController` signal to prevent race conditions and redundant requests during typing [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:107-129]().
- **Protocol Configuration**: Custom language providers support multiple protocol layers including `openai-completions`, `openai-responses`, and `anthropic-messages` [apps/web/src/components/settings/panels/languageModel/addCustomProviderDialog.vue:136]().
- **Token and Window Settings**: Individual models allow tuning `contextWindow` and `maxOutputTokens` via numeric input controls [apps/web/src/components/settings/panels/languageModel/addCustomProviderDialog.vue:50-70]().
- **Media Model Editing**: `editProviderDialog.vue` allows configuring model types (`image`, `video`, `audio`, `text`) and reference capabilities (`singleImage`, `multiReference`, `startEndRequired`, etc.) [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:24-42](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:85-90]().

**Sources:** [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:93-132](), [apps/web/src/components/settings/panels/languageModel/addCustomProviderDialog.vue:19-74](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:24-42]()

---

## 4. Custom Providers & AI-Assisted Generation

For custom media providers where users lack a predefined `.ts` configuration file, Toonflow provides an AI prompt assistant and dynamic loader integration [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:75-87]().

```mermaid
graph TD
    subgraph "CustomProviderCreation [addCustomProviderDialog.vue]"
        TabSelect["SelectInputMethod [file/code]"]
        FileImport["FileImport [.ts max 1MB readSourceFile]"]
        CodePaste["TextareaCodeInput [code]"]
        AgentDlg["ProviderAgentDialog [providerAgentDialog]"]
    end

    TabSelect -- "file" --> FileImport
    TabSelect -- "code" --> CodePaste
    AgentDlg --> CodePaste
```

**Sources:** [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:50-96]()

- **AI-Assisted Provider Generation**: Users can invoke `providerAgentDialog` to instruct an LLM to read documentation and generate a valid `.ts` provider file [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:75-96]().
- **File Import Handling**: Custom provider files can be loaded via standard file inputs or pasted directly into the `code` textarea (with size limitations capped at 1 MB) [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:60-73]() [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:68]().

**Sources:** [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:47-97]()

---

## 5. Connectivity Tests & Model Selection

Connectivity verification and model discovery occur through explicit routes exposed by the Express backend:
1. **Request Validation**: Protocol handlers validate required headers, endpoints, and credentials prior to outbound execution [packages/providers/src/media/compshare.ts:180-195]().
2. **Timeout Handling**: Model discovery and testing enforce strict timeouts (e.g., 35,000ms) via Axios configuration [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:113](), [apps/web/src/components/settings/panels/languageModel/index.vue:113]().
3. **Error Boundary**: Network or authentication failures populate `modelError` or `formError` reactively, presenting retry buttons or detailed diagnostic strings [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:30-32](), [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:118-120]().

**Sources:** [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:107-130](), [apps/web/src/components/settings/panels/languageModel/index.vue:108-130]()

---

# Page: Developer & About Panels

# Developer & About Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/prompt.ts
- apps/server/src/agent/runtime/resources.ts
- apps/server/src/routes/settings/systemPrompt.ts
- apps/server/src/utils/desktop/index.ts
- apps/web/src/components/settings/panels/about.vue
- apps/web/src/components/settings/panels/developer/index.vue
- apps/web/src/components/settings/panels/developer/systemPromptDialog.vue
- apps/web/src/main.ts
- apps/web/src/stores/desktopUpdate.ts
- apps/web/src/types/components.d.ts
- packages/nodes/director3dNode/src/sceneEditor.vue

</details>



## Purpose & Scope
This page documents the technical implementation of the **Developer Panel** and **About Panel** within the Toonflow web frontend (`apps/web/src/components/settings/panels/`) [apps/web/src/types/components.d.ts:14-20](). 

The Developer Panel provides administrative and debugging tools—protected behind a user-acknowledgment lock—including a `localStorage` state manager, a manual plugin installer, desktop DevTools triggers, custom update source configuration, an agent system prompt editor, and a local provider debugging interface. The About Panel exposes version metadata, build hash signatures, update source switching, update status observation via the desktop runtime store, and community/sponsor integrations.

---

## 1. Developer Panel Architecture & Security

The Developer Panel is encapsulated within `apps/web/src/components/settings/panels/developer/index.vue` [apps/web/src/types/components.d.ts:20-20](). By default, access to developer tools is locked behind a confirmation screen (`developerLocked`) to protect ordinary users from data corruption or accidental execution of native/plugin payloads.

When locked, the panel applies a CSS blur filter and sets the HTML `inert` attribute on the container div:
```html
<div class="developer" :class="{ blurred: developerLocked }" :inert="developerLocked">
```
[apps/web/src/components/settings/panels/developer/index.vue:3-3]()

Once the user clicks "确认并继续" (Confirm and Continue), `developerLocked` is set to `false`, persisting the selection in local preferences so that subsequent visits bypass the confirmation barrier.

```mermaid
graph TD
    A["developer/index.vue"] --> B{{"developerLocked ? "}}
    B -->|Yes| C["Display developerConfirm Overlay"]
    B -->|No| D["Render DeveloperToolsUI"]
    C -->|UserClicksConfirm| E["SetDeveloperUnlockedState"]
    E --> D
```
*Sources: `apps/web/src/components/settings/panels/developer/index.vue` [apps/web/src/components/settings/panels/developer/index.vue:3-120]()*

---

## 2. Developer Panel Sub-Systems & Operations

### LocalStorage Manager
The localStorage manager inspects, imports, exports, and mutates browser-local storage items (`storageEntries`). 
* **Import/Export**: Reads/writes `.json` files via hidden file input elements (`storageFileInput`), selectively overwriting matching keys while preserving unrelated cache entries.
* **Modification/Deletion**: Allows inline textarea editing (`editingKey`) or item deletion (`writeStorage(entry, null)`).

### Manual Plugin Installer
Enables manual seeding of extensions, nodes, tools, and skills.
* **`installType`**: Selects between target plugin categories (excluding raw agents).
* **Force Install (`forceInstall`)**: Bypasses version equality checks to permit overrides or downgrades.
* **Methods**: Supports local file selection (`fileInput`) or direct URL downloads (`installUrl`).

### Custom Update Source Configuration
Allows developers to specify a custom directory URL (`desktopUpdateCustomUrl`) pointing to update manifests and binary packages. Inputs are validated via `isValidUpdateUrl` in the backend to ensure correct protocol structure (`http:`/`https:`) without credentials or search queries.

```typescript
export function isValidUpdateUrl(value: unknown): value is string {
  if (typeof value !== "string" || !value || value.length > 2048 || value.trim() !== value || !URL.canParse(value)) return false;
  const url = new URL(value);
  return (url.protocol === "http:" || url.protocol === "https:") && !url.username && !url.password && !url.search && !url.hash;
}
```
*Sources: `apps/server/src/utils/desktop/index.ts` [apps/server/src/utils/desktop/index.ts:77-81]()*

### System Prompt Editor (`systemPromptDialog.vue`)
Managed by `systemPromptDialog.vue`, this dialog fetches the server's default agent instructions and maximum length bounds from `/api/settings/systemPrompt` [apps/server/src/routes/settings/systemPrompt.ts:8-12](). 

The backend route loads `defaultSystemPrompt` and `maxSystemPromptLength` from `apps/server/src/agent/runtime/prompt.ts` [apps/server/src/agent/runtime/prompt.ts:3-54]():
```typescript
export default router.get("/", (req, res) => {
  u.mcpControl.assertAppRequest(req);
  res.set("Cache-Control", "no-store");
  res.json(success({ defaultSystemPrompt, maxLength: maxSystemPromptLength }));
});
```
[apps/server/src/routes/settings/systemPrompt.ts:8-12]()

When saved, overrides are written to the persistent configuration store via `saveSettings(() => ({ agentSystemPrompt }))`.

### Provider Debug Tool (`providerDebugDialog.vue`)
Invokes local TypeScript provider files for testing generation routines. It relies on backend endpoints in `apps/server/src/utils/desktop/index.ts`:
* `selectProviderFile(req)`: Opens a native file dialog to pick a `.ts` provider script, validating the extension and assigning a secure temporary token (`selectedProviderFile`) [apps/server/src/utils/desktop/index.ts:119-126]().
* `readProviderFile(req, token)`: Validates the session token and reads file contents up to 2 MB for live evaluation [apps/server/src/utils/desktop/index.ts:128-135]().

```mermaid
sequenceDiagram
    participant User as "Web UI Developer"
    participant DevComp as "systemPromptDialog.vue"
    participant Server as "Express /api/settings/systemPrompt"
    participant Conf as "conf (JSON Store)"

    User->>DevComp: "Click Edit System Prompt"
    DevComp->>Server: "GET /api/settings/systemPrompt"
    Server-->>DevComp: "Return defaultSystemPrompt & maxLength"
    User->>DevComp: "Modify prompt draft & Save"
    DevComp->>Server: "POST /api/settings (agentSystemPrompt)"
    Server->>Conf: "Persist settings.agentSystemPrompt"
    Conf-->>Server: "Save Success"
    Server-->>DevComp: "200 OK"
```
*Sources: `apps/web/src/components/settings/panels/developer/systemPromptDialog.vue`, `apps/server/src/routes/settings/systemPrompt.ts`, `apps/server/src/utils/desktop/index.ts` [apps/web/src/components/settings/panels/developer/systemPromptDialog.vue:46-79](), [apps/server/src/routes/settings/systemPrompt.ts:8-12]()*

---

## 3. About Panel & Update Architecture

The About Panel (`apps/web/src/components/settings/panels/about.vue`) displays product branding, current version metadata (`currentVersion`), channel tags, and build hashes (`snapshot.hash`) [apps/web/src/components/settings/panels/about.vue:3-42]().

### Update Source Control
Users can select between update channels (`official`, `github`, `custom`) using an `el-select` component bound to `updateSource` [apps/web/src/components/settings/panels/about.vue:23-31](). Changing the source invokes `saveUpdateSource`, updating configuration state.

### Desktop Update State Store (`desktopUpdate.ts`)
The frontend reactive store `apps/web/src/stores/desktopUpdate.ts` manages update actions (`check`, `download`, `apply`, `read`) and monitors update installation progress [apps/web/src/stores/desktopUpdate.ts:11-16]().

```mermaid
graph LR
    A["checkDesktopUpdate()"] --> B["runDesktopUpdate('check')"]
    B --> C["POST /api/desktop/update/check"]
    C --> D["updateSnapshot Response"]
    D --> E{{"snapshot.updateAvailable ? "}}
    E -->|Yes| F["Display Update Ready Badge"]
    E -->|No| G["Up to Date Status"]
    D --> H{{"snapshot.installFailure ? "}}
    H -->|Yes| I["Render Install Failure Notice & Rollback Guide"]
```
*Sources: `apps/web/src/stores/desktopUpdate.ts`, `apps/server/src/utils/desktop/index.ts` [apps/web/src/stores/desktopUpdate.ts:78-131](), [apps/server/src/utils/desktop/index.ts:137-153]()*

### Install Failure Fallback & Diagnostics
When desktop updates fail during post-restart handoffs, the backend routine `getInstallFailure()` inspects `conf.get("desktopUpdateAttempt")` [apps/server/src/utils/desktop/index.ts:14-16](). If the current runtime version and hash do not match the target version after an update attempt, a failure record is persisted, exposing `installFailure` metadata to the About panel UI so it can render recovery troubleshooting instructions and manual download links [apps/server/src/utils/desktop/index.ts:40-64]().

---

## Sources
- `apps/web/src/types/components.d.ts`
- `apps/server/src/utils/desktop/index.ts`
- `apps/web/src/components/settings/panels/about.vue`
- `apps/web/src/components/settings/panels/developer/index.vue`
- `apps/web/src/stores/desktopUpdate.ts`
- `apps/web/src/main.ts`
- `apps/server/src/agent/runtime/prompt.ts`
- `apps/web/src/components/settings/panels/developer/systemPromptDialog.vue`
- `apps/server/src/routes/settings/systemPrompt.ts`

---

# Page: Providers & Models

# Providers & Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/providers/index.ts
- packages/providers/package.json

</details>



## Purpose and Scope

This document provides a high-level overview of the `@toonflow/providers` abstraction layer, which standardizes language and media model integrations across the Toonflow platform. The system defines structured provider interfaces, manages model registries, and coordinates server-side initialization, model fetching, and user-configured custom provider persistence.

For detailed documentation on specific sub-topics, refer to the child pages:
- [Provider Package Structure](#6.1)
- [Language Providers & AI Initialization](#6.2)
- [Media Providers](#6.3)

Sources: [packages/providers/index.ts:1-15](), [packages/providers/package.json:1-18]()

---

## 6.1 Provider Package Structure

The `@toonflow/providers` package (`packages/providers`) serves as modular foundation for all AI integrations. It exposes subpath exports for granular consumption, encapsulates provider definitions via `ProviderDefinition` and `ProviderContext` types, and supplies built-in provider tools such as audio conversion utilities backed by `@toonflow/ffmpeg` [packages/providers/package.json:1-18](), [packages/providers/index.ts:1-17]().

Registries like `languageProviders` and `mediaProviders` aggregate active drivers for runtime resolution [packages/providers/index.ts:19-20]().

For details, see [Provider Package Structure](#6.1).

**Diagram: Provider Registry Architecture**

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        Index["packages/providers/index.ts"]
        LangReg["languageProviders<br/>(tfRouterLanguage, deepSeek)"]
        MediaReg["mediaProviders<br/>(tfRouterMedia, apiMart, metaso, compshare)"]
        Types["ProviderDefinition & ProviderContext"]
    end

    subgraph "NaturalLanguageSpace"
        LangModels["Language Model Integration"]
        MediaModels["Media Generation Integration"]
    end

    Index --> LangReg
    Index --> MediaReg
    Index --> Types
    LangReg --> LangModels
    MediaReg --> MediaModels
```

Sources: [packages/providers/index.ts:1-20](), [packages/providers/package.json:1-18]()

---

## 6.2 Language Providers & AI Initialization

Toonflow supports versatile language model drivers including `tfRouter` and `deepSeek` [packages/providers/index.ts:19-19](). At application startup, the server invokes initialization routines to refresh and validate model lists [apps/server/src/utils/ai/initialize.ts:53-71](). 

Model metadata and API configurations are synchronized with the persistent JSON store via `conf`, allowing users to manage custom providers, endpoints, and credentials seamlessly through the settings interface [apps/server/src/utils/ai/initialize.ts:36-71]().

For details, see [Language Providers & AI Initialization](#6.2).

**Diagram: AI Initialization Flow**

```mermaid
sequenceDiagram
    participant App as Server Startup
    participant Init as initializeProviderModels()
    participant Refresh as refreshProviderModels()
    participant Store as conf (JSON Store)
    participant Provider as tfRouter / deepSeek

    App->>Init: initializeProviderModels()
    Init->>Refresh: refreshProviderModels()
    Refresh->>Store: get("settings.customProviders")
    Store-->>Refresh: provider configurations
    Refresh->>Provider: fetchProviderModels()
    Provider-->>Refresh: updated model lists
    Refresh->>Store: set("settings.customProviders", providers)
```

Sources: [packages/providers/index.ts:19-19](), [apps/server/src/utils/ai/initialize.ts:36-71]()

---

## 6.3 Media Providers

Media generation relies on dedicated providers (`tfRouter`, `apiMart`, `metaso`, and `compshare`) grouped within `mediaProviders` [packages/providers/index.ts:20-20](). These providers handle request formatting, aspect ratio and size capability declarations, asynchronous task polling, and integration with server-side media generation pipelines [packages/providers/package.json:14-17]().

For details, see [Media Providers](#6.3).

**Diagram: Media Provider Execution Pipeline**

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        MediaReg["mediaProviders<br/>(tfRouterMedia, apiMart, metaso, compshare)"]
        RefreshMedia["refreshMediaProviderModels()"]
        ServerMedia["apps/server/src/utils/media/provider.ts"]
    end

    subgraph "NaturalLanguageSpace"
        TaskPoll["Async Task Polling"]
        ReqShape["Request Shaping & Capabilities"]
    end

    ServerMedia --> MediaReg
    MediaReg --> RefreshMedia
    RefreshMedia --> ReqShape
    ReqShape --> TaskPoll
```

Sources: [packages/providers/index.ts:20-20](), [packages/providers/package.json:14-18](), [apps/server/src/utils/ai/initialize.ts:36-51]()

---

# Page: Provider Package Structure

# Provider Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/utils/media/billing.ts
- apps/server/src/utils/media/generation.ts
- apps/server/src/utils/media/provider.ts
- packages/providers/index.ts
- packages/providers/package.json
- packages/providers/types.d.ts

</details>



This page details the structure and core components of the `@toonflow/providers` package, which abstracts interactions with various language and media model providers. It covers the package's exports, key type definitions like `ProviderDefinition` and `ProviderContext`, the integrated provider tools (such as `fetch`, `hash`, `image`, audio conversion, and FFmpeg), and the registries for built-in language and media providers.

## Package Exports and Subpaths

The `@toonflow/providers` package is a private Bun module [packages/providers/package.json:4-5](). It defines several exports in its manifest, allowing specific provider implementations and types to be imported directly via subpaths.

```json
{
  "name": "@toonflow/providers",
  "version": "2.0.0",
  "private": true,
  "type": "module",
  "dependencies": {
    "@toonflow/ffmpeg": "workspace:*"
  },
  "exports": {
    ".": "./index.ts",
    "./types": "./types.d.ts",
    "./language/tfRouter": "./src/language/tfRouter.ts",
    "./language/deepSeek": "./src/language/deepSeek.ts",
    "./media/tfRouter": "./src/media/tfRouter.ts",
    "./media/apiMart": "./src/media/apiMart.ts",
    "./media/metaso": "./src/media/metaso.ts",
    "./media/compshare": "./src/media/compshare.ts"
  }
}
```

The `exports` field in `package.json` [packages/providers/package.json:9-18]() specifies:
*   `"."`: Exports the main entry point `index.ts` [packages/providers/package.json:10](), which re-exports core types and registries.
*   `"./types"`: Exports `types.d.ts` [packages/providers/package.json:11](), containing TypeScript type definitions.
*   Specific provider subpaths: Individual language and media providers such as `./language/tfRouter` [packages/providers/package.json:12]() and `./media/compshare` [packages/providers/package.json:17]().

Sources:
* [packages/providers/package.json:1-19]()

## ProviderDefinition and ProviderContext Types

The core abstraction is built around `ProviderDefinition` and `ProviderContext`, declared in `packages/providers/types.d.ts` [packages/providers/types.d.ts:37-42,194-214]().

### ProviderDefinition

The `ProviderDefinition` interface describes metadata, capabilities, and generation handlers for a provider:

```typescript
interface ProviderDefinition<TRules extends readonly ProviderFormRule[] = readonly ProviderFormRule[]> {
  id: string;
  label: string;
  icon?: string;
  version?: string;
  apiUrl?: string;
  modelsUrl?: string;
  protocol?: "openai-completions" | "openai-responses" | "anthropic-messages";
  readme?: string;
  rules: TRules;
  models: ProviderModel[];
  checkForUpdates?: (this: ProviderContext<ProviderConfig<TRules>>) => Promise<ProviderUpdateInfo>;
  updateVendor?: (this: ProviderContext<ProviderConfig<TRules>>) => Promise<string>;
  generateImage?: GenerateMedia<ImageRequest, ProviderConfig<TRules>>;
  generateVideo?: GenerateMedia<VideoRequest, ProviderConfig<TRules>>;
  generateAudio?: GenerateMedia<AudioRequest, ProviderConfig<TRules>>;
}
```

Key fields include:
*   `id` and `label`: Unique identifiers and human-readable names.
*   `modelsUrl`: Optional endpoint to fetch models dynamically [packages/providers/types.d.ts:208]().
*   `rules`: Form configuration fields (`ProviderFormRule`) [packages/providers/types.d.ts:212]().
*   `models`: Static or default `ProviderModel` configurations [packages/providers/types.d.ts:213]().
*   `generateImage`, `generateVideo`, `generateAudio`: Generation handlers returning `MediaAsset[]` [packages/providers/types.d.ts:183-186]().

### ProviderContext

Passed as `this` to provider execution methods, `ProviderContext` supplies configuration, abortion signals, and host-injected tools [packages/providers/types.d.ts:37-42]():

```typescript
interface ProviderContext<TConfig = Record<string, unknown>> {
  config: TConfig;
  signal?: AbortSignal;
  tool: ProviderTools;
}
```

Sources:
* [packages/providers/types.d.ts:37-42]()
* [packages/providers/types.d.ts:183-214]()

## Provider Tools (fetch/hash/image/audio/ffmpeg)

The `ProviderTools` interface provides a comprehensive suite of utilities injected by the host runtime [packages/providers/types.d.ts:80-108]():

```typescript
interface ProviderTools {
  fetch: typeof globalThis.fetch;
  errorMessage(value: unknown): string;
  hash: typeof Bun.hash;
  image: typeof Bun.Image;
  media: {
    inspectImage(input: MediaInput): Promise<MediaImageInfo>;
    resizeImage(input: MediaInput, options: MediaImageResizeOptions): Promise<MediaInput>;
  };
  audio: {
    convert(input: Uint8Array, options: AudioConvertOptions): Promise<{ data: Uint8Array; mimeType: string }>;
  };
  ffmpeg(): Promise<import("@toonflow/ffmpeg/types").FfmpegFactory>;
}
```

### Server Implementation (`createMediaTools`)
In the server application, media tools such as `inspectImage` and `resizeImage` are implemented utilizing `Bun.Image` [apps/server/src/utils/media/provider.ts:68-96]():

```typescript
function createMediaTools(fetcher: typeof fetch = fetch): ProviderTools["media"] {
  async function bytes(input: MediaInput) {
    if (input.type === "base64") return Buffer.from(input.data.replace(/^data:[^;]+;base64,/, ""), "base64");
    if (input.type === "binary") return Buffer.from(input.data);
    const response = await fetcher(input.url);
    if (!response.ok) throw new Error(t`读取图片失败：HTTP ${response.status}`);
    return Buffer.from(await response.arrayBuffer());
  }
  return {
    async inspectImage(input: MediaInput) {
      const metadata = await new Bun.Image(await bytes(input)).metadata();
      return { width: metadata.width, height: metadata.height, format: metadata.format };
    },
    // ... resizeImage implementation
  };
}
```

### FFmpeg and Audio Conversion Data Flow

```mermaid
graph TD
    subgraph "Provider Execution Space"
      A["ProviderDefinition.generateAudio()"] -->|Calls| B["ProviderContext.tool.audio.convert()"]
      C["ProviderDefinition.generateVideo()"] -->|Calls| D["ProviderContext.tool.ffmpeg()"]
    end
    subgraph "Host Runtime Space"
      B --> E["AudioProcessor / Bun.Image"]
      D --> F["@toonflow/ffmpeg FfmpegFactory"]
      F --> G["FFmpeg Process execution"]
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Host Tool Injection and Media Processing**

Sources:
* [packages/providers/types.d.ts:80-108]()
* [apps/server/src/utils/media/provider.ts:68-97]()

## LanguageProviders and MediaProviders Registries

The package exports central provider registry arrays in `packages/providers/index.ts` [packages/providers/index.ts:1-20]():

```typescript
import tfRouterLanguage from "./src/language/tfRouter";
import deepSeek from "./src/language/deepSeek";
import tfRouterMedia from "./src/media/tfRouter";
import apiMart from "./src/media/apiMart";
import metaso from "./src/media/metaso";
import compshare from "./src/media/compshare";

export const languageProviders = [tfRouterLanguage, deepSeek] as const;
export const mediaProviders = [tfRouterMedia, apiMart, metaso, compshare] as const;
```

### Registry & Server Integration

```mermaid
graph TD
    subgraph "Code Entity Space: @toonflow/providers"
      A["packages/providers/index.ts"] -->|Exports| B["languageProviders"]
      A -->|Exports| C["mediaProviders"]
      B --> D["tfRouterLanguage"]
      B --> E["deepSeek"]
      C --> F["tfRouterMedia"]
      C --> G["apiMart"]
      C --> H["metaso"]
      C --> I["compshare"]
    end
    subgraph "Server Integration Space"
      J["apps/server/src/utils/media/provider.ts"] -->|Imports| C
      K["apps/server/src/utils/media/generation.ts"] -->|Lists Models| J
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Provider Registries and Code Entity Mapping**

Sources:
* [packages/providers/index.ts:1-20]()
* [apps/server/src/utils/media/provider.ts:1-15]()
* [apps/server/src/utils/media/generation.ts:1-11]()

---

# Page: Language Providers & AI Initialization

# Language Providers & AI Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/routes/settings/save.ts
- apps/server/src/utils/ai/index.ts
- apps/server/src/utils/ai/initialize.ts
- packages/providers/index.ts
- packages/providers/package.json

</details>



This page details the implementation of language model providers within Toonflow, focusing on how they are initialized, configured, and made available to the application. It covers the `tfRouter` and `deepSeek` language providers, core initialization logic in `apps/server/src/utils/ai/initialize.ts` and `apps/server/src/utils/ai/index.ts`, model list routes, and how user-configured custom providers are loaded from the `conf` store.

## Architecture Overview

The language provider system abstracts various AI model APIs behind a unified interface, allowing the application to interact with different language models seamlessly. User-defined custom providers are persisted in the `conf` store and dynamically loaded during runtime initialization.

```mermaid
graph TD
    subgraph "ServerApplication [apps/server/src]"
        A[ApiRoutes] --> B["u.ai.streamAi()"]
        C["settings/save.ts"] --> D["u.ai.refreshProviderModels()"]
        E["utils/ai/initialize.ts"] --> F["fetchProviderModels()"]
        G["utils/ai/index.ts"]
        H[ConfStore]
    end

    subgraph "LanguageProviders [packages/providers]"
        I["tfRouter.ts"]
        J["deepSeek.ts"]
    end

    subgraph "ExternalAiServices"
        L[TfRouterApi]
        M[DeepSeekApi]
    end

    B --> I & J
    F --> G
    F --> L & M
    D --> H
    E --> H
    H --> A
    H --> B
    H --> F
```
Sources: [apps/server/src/routes/settings/save.ts:25](), [apps/server/src/utils/ai/index.ts:12](), [apps/server/src/utils/ai/initialize.ts:4](), [apps/server/src/utils/ai/initialize.ts:1](), [apps/server/src/utils/ai/index.ts:67-82]()

## Language Providers

Toonflow supports language model providers defined under `packages/providers`, specifically `tfRouter` and `deepSeek`, exported through `languageProviders` in `packages/providers/index.ts`.

### `tfRouter` Provider

The `tfRouter` provider acts as a proxy to Toonflow's managed API, simplifying access to underlying language models. It is defined in `packages/providers/src/language/tfRouter.ts`.

### DeepSeek Provider

The `deepSeek` provider directly integrates with the DeepSeek API, offering access to their language models. It is defined in `packages/providers/src/language/deepSeek.ts`.

### Provider Schema and Model Limits

The `providerSchema` defined in `apps/server/src/utils/ai/index.ts` validates the structure for custom language providers, including `apiUrl`, `apiKey`, `protocol` (supporting `openai-completions`, `openai-responses`, and `anthropic-messages`), and a list of `models`.

The `getModelLimits()` function determines the `contextWindow` and `maxTokens` for a given model by consulting `modelContextLimits`, fallback configuration values, and built-in model definitions.

```mermaid
graph TD
    subgraph "CodeEntitySpace [apps/server/src/utils/ai]"
        A["providerSchema"] --> B["getConfiguredModel()"]
        B --> C["getModelLimits()"]
        C --> D["modelContextLimits"]
        C --> E["builtinModels"]
    end
```
Sources: [packages/providers/index.ts:19](), [apps/server/src/utils/ai/index.ts:20-31](), [apps/server/src/utils/ai/index.ts:35-52]()

## AI Initialization and Model Refresh

The `apps/server/src/utils/ai/initialize.ts` module manages the initialization and background refresh of available AI models for custom and managed providers.

### `initializeProviderModels()`

This function is invoked during server startup to execute `refreshProviderModels()` once per process, ensuring that any updated model catalogs are fetched. If an error occurs, warnings are logged while preserving existing cached models.

### `refreshProviderModels(previousSettings?: Record<string, unknown>)`

This asynchronous function orchestrates the parallel refreshing of language and media models using `refreshLanguageModels()` and `refreshMediaModels()`, aggregating failures into a structured error list.

### `refreshLanguageModels(previousSettings?: Record<string, unknown>)`

This function extracts the `tfRouter` configuration from the `conf` store, normalizes its API key using `normalizeApiKey()`, and fetches updated models via `fetchProviderModels()` if credentials have changed. The updated models are subsequently written back to `conf` under `settings.customProviders`.

```mermaid
sequenceDiagram
    participant Server as "apps/server"
    participant Conf as "conf Store"
    participant Init as "initialize.ts"
    participant Models as "models.ts"
    participant TfRouter as "TfRouterApi"

    Server->>Init: initializeProviderModels()
    Init->>Init: refreshProviderModels()
    Init->>Conf: Get "settings.customProviders"
    Conf-->>Init: customProviders
    Init->>Init: getLanguageProvider()
    alt ApiKey Changed
        Init->>Models: fetchProviderModels()
        Models->>TfRouter: GET /models
        TfRouter-->>Models: Model List
        Models-->>Init: models[]
        Init->>Conf: Update "settings.customProviders"
    else ApiKey Unchanged
        Init->>Init: Skip Refresh
    end
    Init-->>Server: Complete
```
Sources: [apps/server/src/utils/ai/initialize.ts:13-71]()

## Model List Routes and Configuration

The server exposes model resolution utilities and configuration save hooks that integrate directly with persistent settings storage.

### `listAiModels()` and `getConfiguredModel()`

`listAiModels()` iterates over custom providers stored in `conf`, validates them against `providerSchema`, and returns a flattened list of available models with computed context window bounds. `getConfiguredModel(providerId, modelId)` retrieves a specific provider and model combination, normalizing base URLs and validating boundaries.

### Persistence via `settings/save.ts`

When user settings are updated through `apps/server/src/routes/settings/save.ts`, `u.conf.set("settings", settings)` persists the new configuration. Immediately following persistence, `u.ai.refreshProviderModels()` is called to synchronize model caches across providers.

```mermaid
graph TD
    A["SettingsSaveRoute [settings/save.ts]"] --> B["u.conf.set('settings', settings)"]
    B --> C["u.ai.refreshProviderModels()"]
    C --> D["ConfStore [settings.customProviders]"]
    D --> E["listAiModels()"]
    D --> F["getConfiguredModel()"]
    E --> G[FrontendModelUi]
    F --> H[AgentRuntime]
```
Sources: [apps/server/src/routes/settings/save.ts:24-27](), [apps/server/src/utils/ai/index.ts:54-82]()

---

# Page: Media Providers

# Media Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/desktop/installer/initializeInstall.ts
- apps/server/src/app.ts
- apps/server/src/utils/conf/index.ts
- apps/server/src/utils/media/billing.ts
- apps/server/src/utils/media/generation.ts
- apps/server/src/utils/media/provider.ts
- apps/server/src/utils/plugins/initialize.ts
- apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue
- apps/web/src/components/updateBox.md
- apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts
- apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts
- packages/providers/src/media/apiMart.ts
- packages/providers/src/media/compshare.ts
- packages/providers/src/media/metaso.ts
- packages/providers/src/media/tfRouter.ts
- packages/providers/types.d.ts
- packages/tools/browser/src/host.ts

</details>



This page documents the implementation details of media providers within Toonflow, focusing on `tfRouter`, `apiMart`, `metaso`, and `compshare` (ModelVerse / MiniMax H3). These providers handle requests for media generation (images, videos, and audio), shaping requests according to provider-specific APIs, managing model capabilities (size, ratio, duration, resolution), polling for asynchronous task completion, and integrating with server media generation utilities and real-time billing.

## 1. Provider Loading, Sandboxing & Initialization

Media providers are loaded dynamically during server startup and managed via sandboxed parsing utilities in `apps/server/src/utils/media/provider.ts` and `apps/server/src/app.ts`.

### Automatic Installation and Sandboxed Parsing

During server bootstrap in `apps/server/src/app.ts`, built-in providers (`tfRouter.ts`, `apiMart.ts`, `metaso.ts`, and `compshare.ts`) are automatically installed or updated into `TOONFLOW_DATA_DIR/providers` via `initializePlugins` [apps/server/src/app.ts:16-69](). 

Custom or built-in TypeScript provider files are parsed and validated using a sandboxed VM or Bun transpilation pipeline in `apps/server/src/utils/media/provider.ts`:
- Code is transpiled using `Bun.Transpiler` with target `bun` [apps/server/src/utils/media/provider.ts:18]().
- Provider IDs and files are validated using strict Zod schemas (`mediaProviderFileSchema`, `providerIdSchema`) to prevent system-reserved filename conflicts [apps/server/src/utils/media/provider.ts:21-23]().
- Model lists are validated with `mediaModelsSchema` to ensure uniqueness of model IDs and valid type categorizations (`text`, `image`, `video`, `audio`) [apps/server/src/utils/media/provider.ts:24-28]().

Title: Media Provider Initialization and Sandboxed Loading Flow
```mermaid
graph TD
    subgraph "Server Bootstrap apps/server/src/app.ts"
    A["createApp()"] --> B["initializePlugins()"];
    B --> C["Check autoInstallProviders: tfRouter.ts, apiMart.ts, metaso.ts, compshare.ts"];
    end
    subgraph "Provider Utilities apps/server/src/utils/media/provider.ts"
    C --> D["parseProvider()"];
    D --> E["providerTranspiler (Bun.Transpiler)"];
    E --> F["Parse AST with @babel/parser"];
    F --> G["mediaModelsSchema validation"];
    G --> H["Register in mediaProviders registry"];
    end
```
Sources: [apps/server/src/app.ts:16-69](), [apps/server/src/utils/media/provider.ts:18-28]()

## 2. Provider Definition & Model Capabilities

Media providers export a `ProviderDefinition` object conforming to types defined in `packages/providers/types.d.ts`.

### Structure of Provider Definitions

Each provider specifies configuration form rules, metadata, and supported models:
- `id` and `label`: Unique identifier and display name (e.g., `apiMart`, `compshare`, `tfRouter`, `metaso`) [packages/providers/src/media/apiMart.ts:135-138]()
- `rules`: Zod-backed or form-create rule definitions for obtaining configuration parameters like `apiKey` or regional settings [packages/providers/src/media/apiMart.ts:1-16]()
- `models`: Array of `ProviderModel` entries detailing capabilities [packages/providers/types.d.ts:14-26]()

| Model Type | Key Properties | Example Capabilities |
| :--- | :--- | :--- |
| **Image** | `imageSizes`, `imageRatios`, `mode` | Ratios (`16:9`, `1:1`), Sizes (`1K`, `2K`, `4K`), modes (`text`, `singleImage`, `multiReference`) [packages/providers/types.d.ts:5-23]() |
| **Video** | `durationResolutionMap`, `mode`, `watermark` | Durations, resolutions (`720p`, `1080p`), start/end frames [packages/providers/types.d.ts:6-12](), [packages/providers/types.d.ts:137-144]() |
| **Audio** | `voices`, `speed`, `pitch`, `emotion`, `language` | Voice identifiers, sample rates, bitrates, text normalization [packages/providers/types.d.ts:25](), [packages/providers/types.d.ts:148-176]() |

Sources: [packages/providers/types.d.ts:14-26](), [packages/providers/src/media/apiMart.ts:1-16]()

## 3. Request Shaping & Reference Media Handling

Providers normalize generic `ImageRequest`, `VideoRequest`, and `AudioRequest` objects into the specific payloads required by external upstream APIs.

### Reference Media Normalization

Inputs supplied as `MediaInput` (`url`, `base64`, or `binary`) are transformed by each provider:
- **`tfRouter`**: Normalizes inputs using `mediaUrl` and `audioReference` to check MIME types and construct data URIs or URL parameters [packages/providers/src/media/tfRouter.ts:45-62]().
- **`apiMart`**: Uploads binary or base64 images via multipart form data to `/uploads/images` to obtain a platform-accessible URL [packages/providers/src/media/apiMart.ts:51-71](). For specialized models like Seedance, avatar assets are submitted for review via `/seedance2/private-avatar` [packages/providers/src/media/apiMart.ts:73-114]().
- **`compshare` (ModelVerse / MiniMax H3)**: Routes requests between the ModelVerse OpenAI-compatible endpoints (`https://api.modelverse.cn`) and the dedicated MiniMax H3 video workbench (`https://cp.compshare.cn`) based on model inspection (`isH3Model`) [packages/providers/src/media/compshare.ts:82-84](), [packages/providers/src/media/compshare.ts:160-167]().

Sources: [packages/providers/src/media/tfRouter.ts:45-62](), [packages/providers/src/media/apiMart.ts:51-114](), [packages/providers/src/media/compshare.ts:82-167]()

## 4. Asynchronous Task Polling Mechanisms

Because media generation tasks (particularly video and long-form audio) execute asynchronously upstream, providers implement robust polling loops with AbortSignal support.

### Polling Implementation Pattern

Title: Asynchronous Generation and Polling Flow
```mermaid
graph TD
    subgraph "Server Execution apps/server/src/utils/media/generation.ts"
    A["generateMediaRequest()"] --> B["Call provider.generateVideo()"];
    end
    subgraph "Provider Implementation (e.g. compshare.ts / tfRouter.ts)"
    B --> C["Submit generation task POST /v1/tasks/submit"];
    C --> D["Receive taskId"];
    D --> E["Start polling loop with wait()"];
    E --> F["GET /v1/tasks/status?task_id=taskId"];
    F --> G{"Check status"};
    G -->|"running / pending"| E;
    G -->|"completed / success"| H["Extract result URL/data"];
    G -->|"failed"| I["Throw formatted error via tool.errorMessage()"];
    end
```
Sources: [packages/providers/src/media/tfRouter.ts:88-105](), [packages/providers/src/media/apiMart.ts:116-133](), [packages/providers/src/media/compshare.ts:82-101](), [apps/server/src/utils/media/generation.ts:112-124]()

Specific provider implementations:
- **`tfRouter`**: Polls status via `fetchJson` on `path/get${Name}Status` with a 30-minute aggregate timeout [packages/providers/src/media/tfRouter.ts:88-105]().
- **`apiMart`**: Generic `pollTaskResult` helper checks status every 3 seconds, throwing formatted errors extracted via `context.tool.errorMessage` [packages/providers/src/media/apiMart.ts:116-133]().
- **`compshare`**: Manages separate polling intervals (`H3_POLL_INTERVAL = 3000`) and maximum timeouts (`VIDEO_TOTAL_TIMEOUT = 1800000`) for MiniMax H3 and ModelVerse tasks [packages/providers/src/media/compshare.ts:85-101]().

Sources: [packages/providers/src/media/tfRouter.ts:88-105](), [packages/providers/src/media/apiMart.ts:116-133](), [packages/providers/src/media/compshare.ts:85-101]()

## 5. Server Media Generation & Billing Integration

Media generation execution and account balance tracking are coordinated in the server runtime under `apps/server/src/utils/media/generation.ts` and `apps/server/src/utils/media/billing.ts`.

### Generation Pipeline and Billing Hooks

1.  **Request Preparation**: `prepareRequest` validates workspace boundaries, enforces 100MB file size limits on reference assets, and detects MIME types [apps/server/src/utils/media/generation.ts:12-60]().
2.  **Billing & Balance Tracking**: Before invoking generation, `beginGeneration` checks account balance and sets up SSE billing hooks to update estimates and remaining balances [apps/server/src/utils/media/generation.ts:9-10]().
3.  **Model Listing**: `listMediaModels` aggregates models across all installed providers, filtering by supported media types (`image`, `video`, `audio`) and exposing validated dimension/ratio maps [apps/server/src/utils/media/generation.ts:33-49]().
4.  **Result Download & Validation**: `downloadAsset` and `assetBytes` fetch resulting URLs, enforce safety and size boundaries, and verify headers before persisting generated assets to the workspace [apps/server/src/utils/media/generation.ts:63-110]().

Sources: [apps/server/src/utils/media/generation.ts:9-110](), [apps/server/src/utils/media/billing.ts:1-10]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- apps/desktop/scripts/release.ts
- apps/web/src/components/settings/panels/pluginMarket/index.vue
- docs/development.md

</details>



Toonflow is designed with extensibility at its core, allowing users and developers to expand its capabilities through a robust plugin system. This system encompasses various plugin types: Nodes, Tools, Skills, Providers, and File Extensions. Each type serves a distinct purpose, enabling customization of the canvas, agent behaviors, media generation, and file handling [docs/development.md:7-17]().

This page provides a high-level overview of the plugin ecosystem, their formats, installation mechanisms, and management interfaces. For detailed technical documentation on each plugin type, refer to their respective child pages:
- [Node Scaffold & Built-in Nodes](#7.1)
- [Tool Scaffold & Built-in Tools](#7.2)
- [File Extensions (ext)](#7.3)
- [Plugin Market & Installation](#7.4)

Sources:
* [docs/development.md:7-17]()

## Plugin Types Overview

Toonflow's plugin system allows for deep customization and extension across different parts of the application. The primary plugin types are:

*   **Nodes**: Extend the infinite canvas with interactive components, input/output ports, and node operations via `packages/nodeScaffold` [docs/development.md:13]().
*   **Tools**: Enhance the AI Agent's capabilities by providing access to workspace operations, search, media generation, and interactive UIs via `packages/toolScaffold` [docs/development.md:14]().
*   **Skills**: Define creative workflows, methods, and operational conventions for the AI Agent using Markdown-based `SKILL.md` files under `packages/skills` [docs/development.md:15]().
*   **Providers**: Adapt Toonflow to various external model platforms by defining model lists, request parameters, and media return formats via `packages/providers/src/` [docs/development.md:16]().
*   **File Extensions (ext)**: Register handlers for specific file types, enabling custom rendering and interaction via `packages/extScaffold`.

These plugins can be discovered and managed through the `pluginMarket` component [apps/web/src/components/settings/panels/pluginMarket/index.vue:2-8]().

Sources:
* [docs/development.md:7-17]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:2-8]()

### Plugin Ecosystem Diagram

```mermaid
graph TD
    A["ToonflowApp"] --> B["PluginSystem"]

    subgraph "CodeEntitySpace"
        N["packages/nodeScaffold"]
        T["packages/toolScaffold"]
        S["packages/skills"]
        P["packages/providers"]
        E["packages/extScaffold"]
    end

    B --> N
    B --> T
    B --> S
    B --> P
    B --> E

    N --> C["InfiniteCanvas"]
    T --> AG["AgentRuntime"]
    S --> AG
    P --> MG["MediaGeneration"]
    P --> LM["LanguageModels"]
    E --> FS["FileServices"]
```
Sources:
* [docs/development.md:11-16]()

## Node Scaffold & Built-in Nodes

Nodes are fundamental components that extend the Toonflow canvas. They provide interactive elements with defined inputs, outputs, and operations. The `packages/nodeScaffold` package offers a runtime and utilities for developing custom nodes, including `useNode`, `runtime`, `nodeTools`, `promptInput`, `mediaHistory`, `nodeError`, and `nodeFfmpeg`. Toonflow includes a set of built-in nodes for various media types (image, video, audio, text), generation tasks, and 3D direction (`director3dNode`).

For a comprehensive guide on node development and a detailed look at the built-in nodes, refer to [Node Scaffold & Built-in Nodes](#7.1).

Sources:
* [docs/development.md:13]()

## Tool Scaffold & Built-in Tools

Tools empower the AI Agent by providing specific functionalities and interactions with the Toonflow environment. The `packages/toolScaffold` package provides the necessary runtime for tool development. Built-in tools cover a wide range of capabilities, such as `askUser`, `canvas`, `ffmpeg`, `mediaGeneration`, `skillOperator`, `webFetch`, `webSearch`, and `workspace`. These tools are built into `.tool.js` files and registered server-side.

For an in-depth explanation of tool development, the `toolScaffold` runtime, and built-in tools, see [Tool Scaffold & Built-in Tools](#7.2).

Sources:
* [docs/development.md:14]()

## File Extensions (ext)

File extensions, managed by `packages/extScaffold`, allow Toonflow to handle various file types beyond its core capabilities. These extensions define how specific file types are rendered, interacted with, and processed within the application. Examples include `canvasNode`, `image`, `md`, `media`, and `txt`. Extensions are packaged as `ext-*.umd.js` files, and their handlers are registered through dedicated `/api/ext` routes on the server.

To learn more about creating custom file extensions, their format, and how they integrate, visit [File Extensions (ext)](#7.3).

Sources:
* [docs/development.md:38-42]()

## Plugin Market & Installation

Toonflow provides the `pluginMarket` UI [apps/web/src/components/settings/panels/pluginMarket/index.vue:2-8]() for discovering, installing, and managing plugins via the remote catalog or local sources. Users can install plugins through:
*   **Deep links**: `toonflow://install` protocol [docs/development.md:27-33]().
*   **Local file drops**: Handled via file inputs [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-20]().
*   **API endpoints**: Server-side routes handle installation, uninstallation, enabling/disabling, and exporting.

Upon installation, plugins are placed in specific data directories: `data/nodes/`, `data/tools/`, `data/skills/<name>/`, and `data/providers/` [docs/development.md:36-40](). First-run plugin initialization is handled via utilities such as `apps/server/src/utils/plugins/initialize.ts` and `apps/desktop/installer/initializeInstall.ts`.

### Plugin Installation & Routing Diagram

```mermaid
graph TD
    A["UserAction"] --> B["PluginMarketUI"]

    subgraph "CodeEntitySpace"
        B1["toonflow://install"]
        B2["pluginFileInput"]
        
        C["/api/plugins/install"]
        
        D1["data/nodes/"]
        D2["data/tools/"]
        D3["data/skills/"]
        D4["data/providers/"]
    end

    B --> B1
    B --> B2
    B1 --> C
    B2 --> C
    
    C --> D1
    C --> D2
    C --> D3
    C --> D4
```
Sources:
* [docs/development.md:27-42]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-20]()
* [apps/server/src/utils/plugins/initialize.ts:4-10]()
* [apps/desktop/installer/initializeInstall.ts:32-34]()

For a detailed guide on using the plugin market and installation mechanisms, refer to [Plugin Market & Installation](#7.4).

Sources:
* [docs/development.md:9]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:2-8]()
* [docs/development.md:27-42]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-20]()
* [apps/server/src/utils/plugins/initialize.ts:4-10]()
* [apps/desktop/installer/initializeInstall.ts:32-34]()

---

# Page: Node Scaffold & Built-in Nodes

# Node Scaffold & Built-in Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/desktop/scripts/localizeMac.ts
- apps/server/src/agent/runtime/index.ts
- apps/server/src/agent/runtime/sessions.ts
- apps/server/src/routes/desktop/clipboard/read.ts
- apps/server/src/routes/desktop/clipboard/write.ts
- apps/web/src/components/agent/conversation.vue
- apps/web/src/lib/clipboard.ts
- apps/web/src/pages/home/index.vue
- compat/macIntel/electrobun.config.ts
- packages/nodeScaffold/src/nodeAi.ts
- packages/nodeScaffold/src/nodeSkeleton.vue
- packages/nodeShared/src/components/mediaPrice.vue
- packages/nodes/audioNode/src/index.vue
- packages/nodes/imageGenerationNode/src/index.vue
- packages/nodes/imageNode/src/index.vue
- packages/nodes/videoGenerationNode/src/index.vue
- packages/nodes/videoNode/src/index.vue

</details>



This page details the core `packages/nodeScaffold` library, which provides the foundational utilities, composables, and runtime environment for building custom nodes in Toonflow. It also documents the built-in node packages—including image, video, audio, and text nodes, generation nodes, and the `director3dNode`—along with the remote-node loading and execution architecture on the infinite canvas.

Sources:
- [packages/nodeScaffold/src/useNode.ts]()
- [packages/nodes/imageGenerationNode/src/index.vue]()

## Node Scaffold (`packages/nodeScaffold`)

The `packages/nodeScaffold` directory houses the runtime contracts, Vue composables, and UI skeleton components that abstract node lifecycle management, reactive outputs, error handling, AI generation tasks, and tool registrations.

### Core Composables and Utilities

#### `useNode`
The `useNode` composable is the primary entry point for authoring node components. It exposes the node identifier, Vue Flow node bindings, output stores, file handlers, and AI service wrappers.

- **Node Properties & Events:** Binds to `node.id`, configuration states, and exposes `nodeEvent` for lifecycle hooks.
- **Outputs Management:** Exposes `outputs` to synchronize reactive generation and modification outputs with connected nodes [packages/nodes/imageGenerationNode/src/index.vue:19]().
- **AI Integration:** Exposes `ai` client bindings to query language models and generation pipelines.

Sources:
- [packages/nodeScaffold/src/useNode.ts]()
- [packages/nodes/imageGenerationNode/src/index.vue:19]()

#### `runtime`
The `runtime` module exports unified types and runtime components for node bundles, including `nodeSkeleton`, `nodeTools`, `showNodeError`, `useNode`, `useNodeGeneration`, and `useNodeReferences`. It re-exports Zod (`z`) for schema validation across plugin boundaries [packages/nodeScaffold/src/runtime.ts](), [packages/nodes/videoGenerationNode/src/index.vue:105]().

Sources:
- [packages/nodeScaffold/src/runtime.ts]()
- [packages/nodes/videoGenerationNode/src/index.vue:105]()

#### `nodeTools`
Provides a tool registration registry enabling individual nodes to publish callable tool functions that can be invoked by the agent or upstream tasks [packages/nodeScaffold/src/nodeTools.ts](). For example, nodes register actions like `setImage` or `setVideo` to allow programmatic manipulation [packages/nodes/imageNode/src/index.vue:110](), [packages/nodes/videoNode/src/index.vue:104]().

Sources:
- [packages/nodeScaffold/src/nodeTools.ts]()
- [packages/nodes/imageNode/src/index.vue:110]()
- [packages/nodes/videoNode/src/index.vue:104]()

#### `promptInput` & Helper Components
- **`promptInput`**: A rich prompt input component backed by `x-sender` supporting references, mentions, and expandable full-screen editing [packages/nodeScaffold/src/components/promptInput.vue](), [packages/nodes/imageGenerationNode/src/index.vue:54-55]().
- **`mediaHistory`**: Provides media browsing UI for selecting historical generation outputs [packages/nodeScaffold/src/components/mediaHistory.vue](), [packages/nodes/imageGenerationNode/src/index.vue:19]().
- **`nodeError` & `showNodeError`**: Standardized error management displaying user-facing notifications for generation or asset errors [packages/nodeScaffold/src/components/nodeError.vue](), [packages/nodeScaffold/src/showNodeError.ts](), [packages/nodes/imageGenerationNode/src/index.vue:35]().

Sources:
- [packages/nodeScaffold/src/components/promptInput.vue]()
- [packages/nodeScaffold/src/components/mediaHistory.vue]()
- [packages/nodeScaffold/src/components/nodeError.vue]()
- [packages/nodeScaffold/src/showNodeError.ts]()
- [packages/nodes/imageGenerationNode/src/index.vue:19-55]()

### Node Scaffold Architecture

```mermaid
graph TD
    subgraph "CodeEntitySpace [packages/nodes/*]"
        A[ImageGenerationNode index.vue] --> B["useNode()"]
        C[VideoGenerationNode index.vue] --> B
        A --> D["nodeSkeleton.vue"]
        C --> D
        A --> E["promptInput.vue"]
        C --> E
    end

    subgraph "CodeEntitySpace [packages/nodeScaffold/*]"
        B --> F["src/useNode.ts"]
        D --> G["src/nodeSkeleton.vue"]
        E --> H["src/components/promptInput.vue"]
        I["src/nodeAi.ts"] --> J["invalidateNodeModels()"]
        K["src/nodeTools.ts"] --> L["register()"]
    end

    subgraph "ExternalWorkspace [Apps / Server]"
        M["apps/web/src/pages/workspace/panels/canvas/index.vue"] --> A
        I --> N["/api/ai/generate"]
    end

    Sources: "packages/nodeScaffold/src/useNode.ts, packages/nodeScaffold/src/nodeSkeleton.vue, packages/nodeScaffold/src/nodeAi.ts"
```

Sources:
- [packages/nodeScaffold/src/useNode.ts]()
- [packages/nodeScaffold/src/nodeSkeleton.vue]()
- [packages/nodeScaffold/src/nodeAi.ts]()

---

## Built-in Nodes

Toonflow packages several built-in nodes categorized into media handling, generation tasks, and 3D orchestration.

### Media Nodes (Image, Video, Audio, Text)
- **Image Node (`packages/nodes/imageNode`)**: Supports uploading, canvas previews, image editing (`imageEditor`), grid splitting, and asset replacement [packages/nodes/imageNode/src/index.vue]().
- **Video Node (`packages/nodes/videoNode`)**: Manages video playback (`videoPlayer`), frame capture, audio extraction, trimming, and format separation (`videoActions`) [packages/nodes/videoNode/src/index.vue:12-44]().
- **Audio Node (`packages/nodes/audioNode`)**: Facilitates audio file playback, trimming, volume adjustments, and speech-to-text integration [packages/nodes/audioNode/src/index.vue]().
- **Text Node**: Renders editable textual blocks for scriptwriting and prompt drafting.

Sources:
- [packages/nodes/imageNode/src/index.vue]()
- [packages/nodes/videoNode/src/index.vue:12-44]()
- [packages/nodes/audioNode/src/index.vue]()

### Generation Nodes
- **Image Generation Node (`packages/nodes/imageGenerationNode`)**: Combines `promptInput`, model selectors, size/ratio configurations, inpainting canvases, and `mediaHistory` selection [packages/nodes/imageGenerationNode/src/index.vue]().
- **Video Generation Node (`packages/nodes/videoGenerationNode`)**: Drives video creation tasks with duration, resolution, mode selection (start/end frame handling), and audio toggle options [packages/nodes/videoGenerationNode/src/index.vue]().

Sources:
- [packages/nodes/imageGenerationNode/src/index.vue]()
- [packages/nodes/videoGenerationNode/src/index.vue]()

### `director3dNode`
A specialized node package providing 3D scene composition and camera path visualization parameters on the canvas.

Sources:
- [packages/nodes/imageGenerationNode/src/index.vue]()

---

## Remote Node Loading on the Canvas

The infinite canvas architecture (`apps/web/src/pages/workspace/panels/canvas/index.vue`) resolves and renders node components dynamically via Vue Flow mapping.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Canvas Orchestration]"
        A["Infinite Canvas Panel"] --> B["loadNodeComponent()"]
    end

    subgraph "CodeEntitySpace [Remote Plugin Runtime]"
        B --> C["/api/nodes/* bundles"]
        C --> D["remoteNode Component"]
        D --> E["nodeSkeleton.vue Wrapper"]
        E --> F["Dynamic Vue Component Instance"]
    end

    Sources: "apps/web/src/pages/workspace/panels/canvas/index.vue, apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts"
```

Sources:
- [apps/web/src/pages/workspace/panels/canvas/index.vue]()
- [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts]()

---

# Page: Tool Scaffold & Built-in Tools

# Tool Scaffold & Built-in Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/subAgent.ts
- apps/server/src/agent/teams/index.ts
- apps/server/src/agent/teams/remote.ts
- apps/server/src/agent/tools/subAgent.ts
- apps/server/src/router.ts
- bun.lock
- package.json
- packages/nodeScaffold/package.json
- packages/nodeScaffold/readme.md
- packages/nodeScaffold/src/runtime.ts
- packages/teamScaffold/readme.md
- packages/toolScaffold/readme.md
- packages/toolScaffold/src/runtime.ts
- packages/tools/canvas/src/nodeFocusCard.vue

</details>



This page details the `packages/toolScaffold` runtime and the built-in tool packages within the Toonflow application. It covers their implementation, data data structures, execution context, and how they are packaged as `.tool.js` artifacts and registered on the server side. For browser automation specifics, see [Browser Automation Tool](#7.2.1).

## Tool Scaffold (`packages/toolScaffold`)

The `packages/toolScaffold` package provides foundational types and interfaces for defining and interacting with agent tools [packages/toolScaffold/src/runtime.ts:1-200](). It defines the structure for tool metadata, runtime contexts (`CanvasContext`, `MediaContext`, `QuestionContext`, `SkillContext`, `ToolFiles`), and integrates with the `ToolDefinition` type from `@earendil-works/pi-coding-agent`.

The `toolMetadataSchema` uses `zod` to validate tool attributes such as `name`, `version`, `displayName`, `description`, `prompt`, `readme`, `components`, `author`, `github`, and `configRules` [packages/toolScaffold/src/runtime.ts:10-23](). Configuration rules rely on `@form-create/element-ui` `Rule[]` format [packages/toolScaffold/src/runtime.ts:35]().

```mermaid
graph TD
    NL["Natural Language Request"] -->|`ToolDefinition`| PiAgent["@earendil-works/pi-coding-agent"]
    PiAgent -->|`createTools`| TS["packages/toolScaffold/src/runtime.ts"]
    TS -->|`ToolContext`| CFG["configRules & ToolMetadata"]
    CFG -->|`toolMetadataSchema`| Zod["Zod Validation"]
```
**Diagram: Natural Language Space to Code Entity Space - Scaffold Architecture**

Sources:
* [packages/toolScaffold/src/runtime.ts:1-200]()

## Built-in Tool Packages

Toonflow includes several built-in tool packages located under `packages/tools/` [packages/toolScaffold/readme.md:3-8]():

*   `askUser`: Interacts with `QuestionContext` to present single or multi-field questions (`QuestionRequest`) using `@form-create/element-ui` components.
*   `assetOperator`: Manages asset operations and file interactions.
*   `browser`: Browser automation runtime via `puppeteer-core`. For full details, see [Browser Automation Tool](#7.2.1).
*   `canvas`: Interacts with the infinite canvas through `CanvasContext` and `NodeToolsContext` [packages/toolScaffold/src/runtime.ts:52-72]().
*   `ffmpeg`: Exposes `FfmpegFactory` and `FfmpegCommand` interfaces for fluent media processing [packages/toolScaffold/src/runtime.ts:8-8]().
*   `mediaGeneration`: Handles image, video, and audio model querying and generation via `MediaContext` [packages/toolScaffold/src/runtime.ts:126-131]().
*   `skillOperator`: Manages workspace and global skills via `SkillContext` [packages/toolScaffold/src/runtime.ts:172-177]().
*   `subAgent` / `teams`: Delegates tasks to child agents or multi-agent teams [apps/server/src/agent/tools/subAgent.ts:20-67]().
*   `webFetch` and `webSearch`: Performs web content fetching and searches.
*   `workspace`: Grants file system and directory access via `ToolFiles` [packages/toolScaffold/src/runtime.ts:179-191]().

```mermaid
graph TD
    Agent["Agent Execution Loop"] --> SubAgent["subAgent Tool apps/server/src/agent/tools/subAgent.ts"]
    SubAgent --> ToolCtx["ToolContext packages/toolScaffold/src/runtime.ts"]
    ToolCtx --> CanvasTool["canvas Tool packages/tools/canvas"]
    ToolCtx --> MediaTool["mediaGeneration Tool"]
    ToolCtx --> BrowserTool["browser Tool packages/tools/browser"]
```
**Diagram: Natural Language Space to Code Entity Space - Tool Dispatcher**

Sources:
* [packages/toolScaffold/src/runtime.ts:52-191]()
* [apps/server/src/agent/tools/subAgent.ts:20-67]()
* [packages/toolScaffold/readme.md:65-73]()

## `.tool.js` Build Output and Server-Side Registration

Tool packages are built into single-file `.tool.js` artifacts containing embedded metadata comment banners (`/*! toonflowTool:<JSON> */`) and component UMD bundles (`/*! toonflowToolClient:<JSON> */`) [packages/toolScaffold/readme.md:13-23](). 

The server discovers and loads these plugins using `loadTool` and validates their configurations via `validateConfig` [apps/server/src/agent/teams/index.ts:10-34](). Once validated, `createTools(context)` initializes the tool definitions for the agent runtime.

```mermaid
graph TD
    Build["build.ts & createToolConfig"] -->|Outputs| Out["build/tools/\<name\>.tool.js"]
    Out -->|Loaded by| Load["loadTool apps/server/src/utils/plugins/tools.ts"]
    Load -->|Validated by| Val["validateToolConfig"]
    Val -->|Executed via| Exec["createTools ToolContext"]
```
**Diagram: Code Entity Space - Tool Build and Registration Pipeline**

Sources:
* [packages/toolScaffold/readme.md:3-30]()
* [apps/server/src/agent/teams/index.ts:10-34]()

---

# Page: Browser Automation Tool

# Browser Automation Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/subAgent.ts
- apps/server/src/agent/teams/index.ts
- apps/server/src/agent/teams/remote.ts
- apps/server/src/agent/tools/subAgent.ts
- apps/server/src/app.ts
- apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue
- packages/providers/src/media/compshare.ts
- packages/teamScaffold/readme.md
- packages/toolScaffold/src/runtime.ts
- packages/tools/browser/src/host.ts
- packages/tools/canvas/src/nodeFocusCard.vue

</details>



## Purpose and Scope
This page details the implementation of the browser automation tool (`@toonflow/tools/browser`), hosted in `[packages/tools/browser/src/host.ts]()`. It provides agent-driven and programmatic browser control using `puppeteer-core`, managing browser runtimes, session states, element reference maps, Chrome DevTools Protocol (CDP) screencasts, input forwarding, and session cleanup.

Sources: `[packages/tools/browser/src/host.ts:1-717]()`

---

## 1. Runtime Initialization & Puppeteer-Core Integration
The core browser automation environment is initialized via `createBrowserRuntime()`, which manages active browser instances, user-agent metadata, child process handles, isolated sessions, and session ownership mappings [packages/tools/browser/src/host.ts:107-114](). 

The module locates valid browser executables (Chrome, Edge, or Chromium) across operating systems (Windows, macOS, Linux) by inspecting environment variables, standard installation directories, or the system `PATH` via `findExecutable()` [packages/tools/browser/src/host.ts:47-72]().

```mermaid
graph TD
    A["AgentAutomationRequest"] --> B["createBrowserRuntime()"]
    B --> C["findExecutable()"]
    C --> D["puppeteer.launch()"]
    D --> E["BrowserSession"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Runtime Initialization Bridging Agent Requests to `createBrowserRuntime()` and `puppeteer.launch()`*

Sources: `[packages/tools/browser/src/host.ts:47-114]()`

---

## 2. Action Schema & Navigation Operations
The browser tool exposes a structured action schema supporting navigation (`open`, `navigate`), accessibility tree generation (`snapshot`), element interaction (`click`, `type`, `scroll`), visual capture (`screenshot`), and tab lifecycle management (`tabs`) [packages/tools/browser/src/host.ts:7-32](). URL validation routines (`isWebUrl`, `isBrowserPageUrl`) ensure that navigation requests adhere to safe HTTP/HTTPS boundaries [packages/tools/browser/src/host.ts:34-45]().

```mermaid
graph TD
    A["BrowserActionSchema"] --> B["open / navigate"]
    A --> C["snapshot"]
    A --> D["click / type / scroll"]
    A --> E["screenshot"]
    A --> F["tabs"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Action Schema Routing to `BrowserSession` Operations*

Sources: `[packages/tools/browser/src/host.ts:7-45]()`

---

## 3. CDP Screencast Subscription & Event Streaming
Through active CDP sessions (`CDPSession`), the runtime subscribes to real-time screencast frames from browser tabs [packages/tools/browser/src/host.ts:26-28](). Frame events are processed through an internal `emit()` function that manages subscriber queues, retaining only the latest frame per subscriber to implement backpressure control and prevent stream buffering delays [packages/tools/browser/src/host.ts:119-135]().

Sources: `[packages/tools/browser/src/host.ts:26-32]`, `[packages/tools/browser/src/host.ts:119-135]()`

---

## 4. Element Reference Maps & Snapshot Management
Each `BrowserSession` maintains an element reference map (`refs`) linking string identifiers to Puppeteer `ElementHandle` instances, alongside accessibility tree snapshots (`snapshot` and `snapshotVersion`) [packages/tools/browser/src/host.ts:22-24](). This mechanism allows language models and automation scripts to interact with DOM elements consistently across sequential tool calls without re-querying selectors.

Sources: `[packages/tools/browser/src/host.ts:22-24]()`

---

## 5. Input Forwarding & Event Handling
User interactions such as typing and key combinations are handled by `pressKey()`, which parses key strings (including modifier aliases like `Ctrl`, `Cmd`, `Meta`, and `Shift`), dispatches down/press events via `page.keyboard`, and guarantees key-up release cleanup inside `finally` blocks [packages/tools/browser/src/host.ts:74-87]().

Sources: `[packages/tools/browser/src/host.ts:74-87]()`

---

## 6. Session Teardown & Lifecycle Management
Browser sessions support explicit teardown and resource cleanup. Unused browser processes and child process references are tracked in a global `processes` set and forcefully terminated via `SIGKILL` upon process exit (`process.once("exit", ...)`) or when sessions are explicitly closed [packages/tools/browser/src/host.ts:14-32]`, `[packages/tools/browser/src/host.ts:110-117]()`.

Sources: `[packages/tools/browser/src/host.ts:14-32]`, `[packages/tools/browser/src/host.ts:110-117]()`

---

# Page: File Extensions (ext)

# File Extensions (ext)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/router.ts
- apps/web/src/components/markdownImage.vue
- apps/web/src/components/messageMarkdown.vue
- apps/web/src/lib/workspaceFiles.ts
- apps/web/src/router/index.ts
- apps/web/src/stores/hello.ts
- bun.lock
- package.json
- packages/nodeScaffold/package.json
- packages/nodeScaffold/readme.md
- packages/nodeScaffold/src/runtime.ts
- packages/toolScaffold/readme.md

</details>



## Purpose and Scope

This page documents the Toonflow file extension plugin system (`ext`), focusing on `packages/extScaffold` and the built-in extension packages (`canvasNode`, `image`, `md`, `media`, `txt`) [package.json:26](). It details the `ext-*.umd.js` format, file-type handler registration, workspace file access via `useWorkspaceFiles`, and the server-side `/api/ext` endpoints [apps/server/src/router.ts:50-57]().

Sources:
* [package.json:26]()
* [apps/server/src/router.ts:50-57]()

## Extension Scaffold and Build Architecture

`packages/extScaffold` provides the templates and shared building tools for creating custom file extension handlers. Extensions are compiled into Universal Module Definition (UMD) bundles (`ext-*.umd.js`) placed under `build/ext` or synchronized to `data/ext/`.

The root monorepo `package.json` exposes scripts to scaffold and build extensions:
- `create:ext`: Executes `bun packages/extScaffold/create.ts` [package.json:41]() to generate a new extension skeleton.
- `build:ext`: Cleans `build/ext` and builds all packages matching `./packages/ext/*` under production mode [package.json:42]().

```mermaid
graph TD
    A["RootScript:package.json"] -->|run| B["Scaffold:packages/extScaffold/create.ts"]
    A -->|run| C["Build:packages/ext/*"]
    C -->|outputs| D["Artifact:build/ext/*.umd.js"]
    D -->|loadedBy| E["Server:apps/server/src/router.ts"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Extension Build and Loading Bridge**

Sources:
* [package.json:41-42]()

## Server-Side `/api/ext` Routes

The Express backend manages extension installation, listing, state toggling, and data reads through router modules mounted under `/api/ext`. The router maps explicitly to discrete backend route handlers:

- `/api/ext/install`: `apps/server/src/routes/ext/install` [apps/server/src/router.ts:50]()
- `/api/ext/list`: `apps/server/src/routes/ext/list` [apps/server/src/router.ts:51]()
- `/api/ext/read`: `apps/server/src/routes/ext/read` [apps/server/src/router.ts:52]()
- `/api/ext/save`: `apps/server/src/routes/ext/save` [apps/server/src/router.ts:53]()
- `/api/ext/setEnabled`: `apps/server/src/routes/ext/setEnabled` [apps/server/src/router.ts:54]()
- `/api/ext/uninstall`: `apps/server/src/routes/ext/uninstall` [apps/server/src/router.ts:55]()

```mermaid
graph TD
    A["ClientAPIRequest:useWorkspaceFiles"] -->|HTTP| B["ExpressRouter:apps/server/src/router.ts"]
    B -->|route50| C["RouteHandler:routes/ext/install"]
    B -->|route51| D["RouteHandler:routes/ext/list"]
    B -->|route52| E["RouteHandler:routes/ext/read"]
    B -->|route53| F["RouteHandler:routes/ext/save"]
    B -->|route54| G["RouteHandler:routes/ext/setEnabled"]
    B -->|route55| H["RouteHandler:routes/ext/uninstall"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
        G
        H
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
    style H fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Extension API Routing Map**

Sources:
* [apps/server/src/router.ts:50-57]()

## Frontend File Services and Workspace Integration (`useWorkspaceFiles`)

Frontend components representing file extensions interact with backend workspaces through `useWorkspaceFiles` defined in `apps/web/src/lib/workspaceFiles.ts`. It provides methods for reading raw data, reading text snapshots, writing files, importing remote images, and managing object URLs via reference counting (`acquireUrl`).

```mermaid
graph TD
    A["VueComponent:markdownImage.vue"] -->|calls| B["Composable:useWorkspaceFiles"]
    B -->|GET| C["Route:/api/workspaces/files/read"]
    B -->|POST| D["Route:/api/workspaces/files/importImage"]
    B -->|PUT| E["Route:/api/workspaces/files/write"]
    C -->|ArrayBuffer/Blob| F["Method:acquireUrl"]
    F -->|ObjectURL| G["DOMRenderer:HTMLImageElement"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Workspace File Data Flow**

Sources:
* [apps/web/src/lib/workspaceFiles.ts:1-155]()

## Built-in Extension Packages and Rendering

The built-in extension packages (`canvasNode`, `image`, `md`, `media`, `txt`) provide specialized rendering logic:
- **`md`**: Handled via `apps/web/src/components/messageMarkdown.vue` [apps/web/src/components/messageMarkdown.vue:1-20]() using `vue-stream-markdown` and `markdownImage.vue` [apps/web/src/components/markdownImage.vue:1-51]() for resolving local workspace image references.
- **`image`**: Provides specialized zoom, pan, and asset inspection overlays.
- **`media`**: Manages audio and video playback bindings.
- **`txt`**: Provides plain text editing views.
- **`canvasNode`**: Handles custom serialized node structures imported directly onto the canvas.

Sources:
* [apps/web/src/components/messageMarkdown.vue:1-20]()
* [apps/web/src/components/markdownImage.vue:1-51]()

---

# Page: Plugin Market & Installation

# Plugin Market & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- apps/desktop/installer/initializeInstall.ts
- apps/desktop/scripts/release.ts
- apps/desktop/src/index.ts
- apps/server/src/types/desktop.ts
- apps/server/src/utils/plugins/initialize.ts
- apps/web/src/components/settings/panels/pluginMarket/index.vue
- docs/development.md
- packages/providers/src/media/metaso.ts

</details>



This page details the Toonflow plugin market and installation mechanisms. It covers the user interface for discovering and managing plugins, how the application interacts with the remote plugin catalog via TF-Router, the server-side API endpoints for installation, uninstallation, enabling/disabling, and exporting plugins. Additionally, it explains the `toonflow://install` deep link functionality, local file drag-and-drop installation, and the first-run plugin initialization process.

## Plugin Market UI

The plugin market UI is accessible through "Settings → Plugin Market" in the Toonflow application [apps/web/src/components/settings/panels/pluginMarket/index.vue:3-8](). It allows users to discover, install, and manage various types of plugins, including nodes, tools, skills, and providers. The market interface is divided into several tabs: "Discover Plugins", "Installed", and "FFmpeg" [apps/web/src/components/settings/panels/pluginMarket/index.vue:3-8]().

- **Discover Plugins**: Displays plugins available from the remote catalog.
- **Installed**: Lists all plugins currently installed in the user's instance and provides controls for enabling/disabling or managing them.
- **FFmpeg**: Dedicated to FFmpeg-related settings and configuration.

The market UI includes filters to categorize plugins by type (e.g., "All", "Nodes", "Tools", "Skills", "Providers") and provides search capabilities [apps/web/src/components/settings/panels/pluginMarket/index.vue:29-53](). A TF-Router API Key is required to access the remote plugin market, prompting the user if unconfigured [apps/web/src/components/settings/panels/pluginMarket/index.vue:61-77]().

Sources:
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:3-8]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:29-53]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:61-77]()
* [docs/development.md:9]()

## Remote Catalog via TF-Router

The "Discover Plugins" tab of the plugin market fetches its catalog from a remote TF-Router endpoint [docs/development.md:9](). This enables dynamic updates and a centralized repository of extensions. 

If the TF-Router API Key is missing or invalid, an error message is rendered, prompting the user to supply a valid key via the configuration interface [apps/web/src/components/settings/panels/pluginMarket/index.vue:61-77]().

Sources:
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:61-77]()
* [docs/development.md:9]()

## Plugin Management Endpoints

The Toonflow server exposes backend routes and handling routines for managing plugins, covering installation, uninstallation, enabling/disabling, and exporting.

### Installation Methods

1. **Remote Installation**: Triggered from the market UI by sending a request with the plugin's download URL and type [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-21]().
2. **`toonflow://install` Deep Links**: Processed via desktop shell handlers [apps/desktop/src/index.ts:20-27]() and installed into designated data subdirectories [docs/development.md:38-41]().
3. **Local File Drops / Manual Selection**: Handled via file inputs in the settings panels supporting formats like `.umd.js`, `.tool.js`, `.zip`, `.md`, `.tar`, `.tar.gz`, and `.tgz` [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-21]().

**Plugin Overwriting Rules & Size Limits**:
- Nodes, tools, and skills can be updated if the incoming version is higher than the currently installed version [docs/development.md:43]().
- Force-installation options permit overwriting matching versions or downgrading [docs/development.md:43](). Providers do not automatically overwrite items with identical names [docs/development.md:43]().
- Regular plugins and skill packages enforce a 20 MB size limit; provider plugins have a 2 MB ceiling [docs/development.md:45-46]().
- Skill packages must be valid ZIP or USTAR-compliant TAR archives containing a `SKILL.md` with `name` and `description` frontmatter [docs/development.md:46-48]().

Sources:
* [apps/desktop/src/index.ts:20-27]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-21]()
* [docs/development.md:38-48]()

## `toonflow://install` Deep Links

The `toonflow://install` deep link protocol enables external web contexts and systems to request plugin installation within the desktop client [docs/development.md:27]().

### Deep Link Flow
```mermaid
sequenceDiagram
    participant Browser as "Browser/External"
    participant Electrobun as "Electrobun.events (apps/desktop/src/index.ts)"
    participant Protocol as "parseInstallUrl (apps/desktop/src/protocol.ts)"
    participant Deliver as "deliverInstall / pendingInstalls"

    Browser->>Electrobun: "Open toonflow://install URL"
    Electrobun->>Protocol: "parseInstallUrl(url)"
    Protocol-->>Electrobun: "PluginInstallRequest (type, url, fileName)"
    Electrobun->>Deliver: "Queue or dispatch to webview via deliverInstall"
    Note over Deliver: "User reviews plugin details & confirms installation"
```
Sources:
* [apps/desktop/src/index.ts:20-34]()
* [docs/development.md:27-33]()

## Local File Drops

Users can install plugins locally by dropping files or using the file picker in the plugin market and developer panels [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-21](). The interface accepts `.umd.js`, `.tool.js`, `.zip`, `.md`, `.tar`, `.tar.gz`, and `.tgz` files depending on the active filter and category [apps/web/src/components/settings/panels/pluginMarket/index.vue:21]().

Sources:
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-21]()

## First-Run Plugin Initialization

During initial application startup or reinstallation, built-in plugins (nodes, tools, providers, and skills) are seeded into the user's data directory via `initializePlugins` [apps/server/src/utils/plugins/initialize.ts:4]() and `initializeInstall.ts` [apps/desktop/installer/initializeInstall.ts:33-35]().

### Initialization Flow Diagram
```mermaid
graph TD
    Start[ApplicationStartup] --> CheckMarker["initializePlugins (apps/server/src/utils/plugins/initialize.ts)"]
    CheckMarker --> MarkerExists{Marker & Revision Match?}
    MarkerExists -- Yes --> Skip[Skip Initialization]
    MarkerExists -- No --> ReadSource[Read Source Plugin Directory]
    ReadSource --> CreateTarget[Create Target Directory if Missing]
    CreateTarget --> RevisionCheck{Revision Provided?}
    RevisionCheck -- No --> CopyAll[Recursive Copy Source to Target]
    RevisionCheck -- Yes --> CopyAtomic[Atomic Single File Sync via Temporary Renames]
    CopyAll --> WriteMarker[Write initialized Marker File]
    CopyAtomic --> WriteMarker
    WriteMarker --> Finish[Plugins Ready]

    subgraph "Installer Actions"
        Installer[initializeInstall.ts] -->|Removes markers for re-sync| Start
    end
```
Sources:
* [apps/desktop/installer/initializeInstall.ts:33-35]()
* [apps/server/src/utils/plugins/initialize.ts:4-45]()

---

# Page: Build, Release & Deployment

# Build, Release & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/debug.yml
- README.md
- apps/desktop/scripts/build.ts
- apps/desktop/scripts/macXcrun.ts
- electrobun.config.ts

</details>



This page provides a high-level overview of the build and distribution processes for Toonflow, covering desktop builds and packaging, continuous integration workflows, the standalone update server, and server/Docker deployment. It also touches upon contributing and development workflows. The goal is to provide a clear understanding of how the codebase is transformed into deployable artifacts and managed through its lifecycle.

## Deployment Architecture

Toonflow's deployment architecture is designed to support various environments, from desktop applications to containerized server deployments. The following diagram illustrates the key components and their relationships in the build and release process.

```mermaid
graph TD
    subgraph "Development & Source"
        A[("Source Code<br/>(Bun Monorepo)")]
        B["electrobun.config.ts<br/>(Desktop Build Config)"]
        C["apps/desktop/scripts/build.ts<br/>(Desktop Build Script)"]
        D["apps/desktop/scripts/release.ts<br/>(Desktop Release Script)"]
        E["apps/server/scripts/buildStandalone.ts<br/>(Server Build Script)"]
        F["Dockerfile<br/>(Docker Configuration)"]
        G["compose.yaml<br/>(Docker Compose)"]
        H[".github/workflows/release.yml<br/>(CI/CD Workflow)"]
        I[".github/workflows/debug.yml<br/>(CI/CD Debug Workflow)"]
    end

    subgraph "Build & Packaging"
        J["Desktop Artifacts<br/>(.exe, .dmg, .AppImage)"]
        K["Update Manifests<br/>(-update.json)"]
        L["Patch Files<br/>(.patch)"]
        M["Server Standalone Build<br/>(apps/server/build)"]
        N["Docker Image"]
    end

    subgraph "Distribution & Deployment"
        O["Desktop End-Users"]
        P["Update Server<br/>(apps/updateServer)"]
        Q["Self-Hosted Server<br/>(Docker / Bare Metal)"]
    end

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I

    C --> J
    D --> J
    D --> K
    D --> L
    E --> M
    F --> N
    G --> N

    H --> J
    H --> K
    H --> L
    H --> M
    H --> N

    J --> O
    K --> P
    L --> P
    M --> Q
    N --> Q
```
**Sources:** [apps/desktop/scripts/build.ts:1-64](), [.github/workflows/debug.yml:1-180](), [electrobun.config.ts:1-63]()

### Build Pipeline to Code Entity Mapping

The following diagram bridges natural language deployment concepts to specific code files and scripts within the repository structure.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NLConfig["Desktop Configuration"]
        NLBuild["Desktop Build Pipeline"]
        NLNotarize["macOS Notarization Wrapper"]
        NLCICD["CI/CD Matrix Workflows"]
    end

    subgraph "Code Entity Space"
        CEConfig["electrobun.config.ts"]
        CEBuild["apps/desktop/scripts/build.ts"]
        CEMacXcrun["apps/desktop/scripts/macXcrun.ts"]
        CEDebugWorkflow[".github/workflows/debug.yml"]
    end

    NLConfig --> CEConfig
    NLBuild --> CEBuild
    NLNotarize --> CEMacXcrun
    NLCICD --> CEDebugWorkflow
```
**Sources:** [electrobun.config.ts:1-63](), [apps/desktop/scripts/build.ts:1-64](), [apps/desktop/scripts/macXcrun.ts:1-23](), [.github/workflows/debug.yml:1-180]()

---

## Deployment Options

Toonflow supports various deployment methods, each tailored for different use cases.

### Desktop Build & Packaging
The desktop application is built and packaged for Windows and macOS. This involves configuring `electrobun.config.ts` for asset copying and targeting specific platforms [electrobun.config.ts:1-63](). Scripts like `apps/desktop/scripts/build.ts` handle the compilation of the desktop application and native helpers, while `apps/desktop/scripts/release.ts` is responsible for generating version snapshots, update manifests, and patch files for incremental updates [apps/desktop/scripts/build.ts:1-72](). macOS builds include localization tools via `apps/desktop/scripts/macXcrun.ts`, and Windows builds utilize NSIS for installer creation.

For details, see [Desktop Build & Packaging](#8.1).

**Sources:** [electrobun.config.ts:1-63](), [apps/desktop/scripts/build.ts:1-72](), [apps/desktop/scripts/macXcrun.ts:1-23]()

### CI/CD Workflows
Continuous Integration and Continuous Deployment (CI/CD) are managed through GitHub Actions. The `.github/workflows/release.yml` and `.github/workflows/debug.yml` define automated build and release processes [.github/workflows/debug.yml:1-180](). These workflows are triggered by specific conditions, target platform matrices (such as `windowsX64`, `macArm64`, `macX64`, and `androidArm64`), select appropriate runners, parse version numbers from configuration or tags, handle macOS code signing and notarization, and publish final artifacts [.github/workflows/debug.yml:1-180]().

For details, see [CI/CD Workflows](#8.2).

**Sources:** [.github/workflows/debug.yml:1-180]()

### Update Server
The `apps/updateServer` module provides a standalone Bun+Express static download service for distributing updates. This server is responsible for serving release snapshots and update manifests. The publish script manages the semantics of publishing new releases, including patch retention and atomic replacement of manifest files to ensure consistent updates for desktop clients.

For details, see [Update Server](#8.3).

**Sources:** [electrobun.config.ts:51-56]()

### Standalone Server & Docker
Toonflow can be deployed as a headless server, enabling self-hosted browser access. The server build scripts under `apps/server/scripts/` are used to create a standalone server build, with `src/index.ts` acting as the main entry point. Dockerization is supported through `Dockerfile` and `compose.yaml`, allowing for easy deployment and management in containerized environments.

For details, see [Standalone Server & Docker](#8.4).

**Sources:** [README.md:1-115]()

### Contributing & Development Workflow
The project encourages contributions and provides clear guidelines for developers. Key documents like `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `AGENTS.md` outline contribution standards. Development conventions, workflows for plugin compilation (`dev:plugins`), type checking commands, and localization contributions via `packages/i18n` are documented across the repository [apps/desktop/scripts/build.ts:14-17]().

For details, see [Contributing & Development Workflow](#8.5).

**Sources:** [README.md:1-41](), [apps/desktop/scripts/build.ts:14-17]()

---

# Page: Desktop Build & Packaging

# Desktop Build & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/debug.yml
- .github/workflows/release.yml
- README.md
- apps/desktop/scripts/build.ts
- apps/desktop/scripts/localizeMac.ts
- apps/desktop/scripts/macXcrun.ts
- apps/desktop/scripts/packageWindows.ts
- apps/desktop/scripts/release.ts
- apps/web/src/components/settings/panels/pluginMarket/index.vue
- compat/macIntel/electrobun.config.ts
- docs/development.md
- electrobun.config.ts
- packages/assets/logo.iconset/icon_128x128.png
- packages/assets/logo.iconset/icon_128x128@2x.png
- packages/assets/logo.iconset/icon_16x16.png
- packages/assets/logo.iconset/icon_16x16@2x.png
- packages/assets/logo.iconset/icon_256x256.png
- packages/assets/logo.iconset/icon_256x256@2x.png
- packages/nodes/audioNode/src/index.vue
- packages/nodes/imageNode/src/index.vue
- packages/nodes/videoNode/src/index.vue

</details>



This page details the desktop application's build and packaging pipeline based on the Electrobun framework [electrobun.config.ts:1-63](). It covers asset copying rules, build targets, orchestration via `apps/desktop/scripts/build.ts` [apps/desktop/scripts/build.ts:1-72](), release version snapshots and `-update.json` manifest/patch generation via `apps/desktop/scripts/release.ts` [apps/desktop/scripts/release.ts:1-112](), macOS localization, icon assets, the `macXcrun.ts` notarization wrapper [apps/desktop/scripts/macXcrun.ts:1-23](), and Windows NSIS packaging.

## 1. Electrobun Configuration & Asset Copying

The core configuration for Electrobun builds is defined in `electrobun.config.ts` [electrobun.config.ts:1-63](). This file specifies application metadata, build settings, and asset copying rules.

### Application Metadata & Build Targets
The `app` field defines application identifiers and protocol bindings:
*   `name`: `"toonflow"` [electrobun.config.ts:7]()
*   `identifier`: `"local.toonflow.desktop"` [electrobun.config.ts:8]()
*   `version`: Dynamically resolved from `process.env.appVersion` or defaults to `"2.0.0"` [electrobun.config.ts:9]()
*   `urlSchemes`: Registers the `"toonflow"` protocol for deep linking [electrobun.config.ts:10]()

The `build` section configures how the main process and bundle are compiled:
*   `mainProcess`: Uses `"bun"` as the runtime [electrobun.config.ts:13]()
*   `bun.entrypoint`: Specifies `apps/desktop/src/index.ts` as the main process entry point [electrobun.config.ts:15]()
*   `bun.minify`: Enables minification (`true`) and externalizes native modules like `@silvia-odwyer/photon-node`, `@firecrawl/anydoc`, and `@firecrawl/anydoc-wasm` [electrobun.config.ts:15]()
*   `buildFolder`: Sets the output directory to `"build/desktop/app"` [electrobun.config.ts:39]()
*   `artifactFolder`: Defines the output directory for final installers and update artifacts (`build/desktop/artifacts` or architecture-specific subfolders) [electrobun.config.ts:40]()

### Asset Copying Rules
The `copy` object maps build output directories into the final application bundle structure:

| Source Path | Destination in Bundle | Description | Platform |
| :---------- | :-------------------- | :---------- | :------- |
| `build/desktop/photon` | `bun/node_modules/@silvia-odwyer/photon-node` | Photon image processing native binaries | All |
| `build/desktop/node_modules/@firecrawl` | `bun/node_modules/@firecrawl` | Firecrawl document parsing dependencies | All |
| `build/desktop/protocol/*.exe` | root executables (`startupLauncher.exe`, `protocolLauncher.exe`, `saveFileDialog.exe`, `updateHelper.exe`) | Windows native helper utilities | Windows [electrobun.config.ts:19-25]() |
| `build/desktop/startup/windowsSplashWorker.js` | `startup/windowsSplashWorker.js` | Windows splash screen worker script | Windows [electrobun.config.ts:24]() |
| `build/web` | `views/mainview` | Compiled Vue 3 frontend assets | All [electrobun.config.ts:26]() |
| `build/mcp` | `mcp` | MCP server build | All [electrobun.config.ts:27]() |
| `build/tools` | `tools` | Built agent tools | All [electrobun.config.ts:28]() |
| `build/nodes` | `nodes` | Built canvas nodes | All [electrobun.config.ts:31]() |
| `build/ext` | `ext` | Built file extension handlers | All [electrobun.config.ts:32]() |
| `packages/providers/src` | `providers` | Model provider source files | All [electrobun.config.ts:33]() |
| `packages/skills` | `skills` | Markdown skill definitions | All [electrobun.config.ts:34]() |
| `packages/startup/assets/startup.json` | `startup/startup.json` | Startup configuration | All [electrobun.config.ts:35]() |
| `packages/startup/assets/license.txt` | `startup/license.txt` | License text | All [electrobun.config.ts:36]() |
| `packages/startup/assets/${startupTarget}` | `startup/${startupTarget}` | Platform-specific native startup libraries | macOS / Windows [electrobun.config.ts:37]() |

Sources: [electrobun.config.ts:1-63]()

---

## 2. Desktop Build Orchestration (`apps/desktop/scripts/build.ts`)

The build script `apps/desktop/scripts/build.ts` orchestrates compilation, native C# helper generation (on Windows), native library verification (on macOS), and sub-package builds [apps/desktop/scripts/build.ts:1-72]().

### Execution Pipeline & Modes
It accepts a mode argument: `build`, `dev`, `typecheck`, or `package` [apps/desktop/scripts/build.ts:8]().

```mermaid
title "Desktop Build Orchestration Pipeline"
flowchart TD
    Start([apps/desktop/scripts/build.ts]) --> CheckMode{Mode?}
    CheckMode -->|typecheck| TypeCheck[Run tsc with platform tsconfig]
    CheckMode -->|dev| DevSetup[Set TOONFLOW_DATA_DIR to local data]
    CheckMode -->|build / package| EnvCheck[Verify OS and Architecture]
    
    EnvCheck --> IsMac{Is macOS?}
    IsMac -->|Yes| CheckLibs[Verify libthorvg.dylib & nativeSplash.dylib]
    IsMac -->|No| BuildWin[Build windowsSplashWorker.ts & compile C# helpers via csc.exe]
    
    CheckLibs --> BuildPlugins[Build tools, nodes, ext]
    BuildWin --> BuildPlugins
    
    BuildPlugins --> BuildWeb[Build @toonflow/web & @toonflow/mcp]
    BuildWeb --> CopyPhoton[Copy Photon binaries & Document packages]
    CopyPhoton --> RunElectrobun[Execute Electrobun CLI build/dev]
    
    RunElectrobun --> CheckPackage{Is package mode & Windows?}
    CheckPackage -->|Yes| PackageWin[Run packageWindows.ts]
    CheckPackage -->|No| End([Done])
    TypeCheck --> End
    DevSetup --> End
```
Sources: [apps/desktop/scripts/build.ts:1-72]()

### Key Helper Compilation (Windows)
When building on Windows, `build.ts` uses the C# compiler (`csc.exe`) from .NET Framework 4.0 to compile native helper tools [apps/desktop/scripts/build.ts:38-44]():
*   `startupLauncher.exe`: compiled from `apps/desktop/native/startupLauncher.cs` [apps/desktop/scripts/build.ts:41]()
*   `protocolLauncher.exe`: compiled from `apps/desktop/native/protocolLauncher.cs` [apps/desktop/scripts/build.ts:42]()
*   `saveFileDialog.exe`: compiled from `apps/desktop/native/saveFileDialog.cs` [apps/desktop/scripts/build.ts:43]()
*   `updateHelper.exe`: compiled from `apps/desktop/native/updateHelper.cs` [apps/desktop/scripts/build.ts:44]()

Sources: [apps/desktop/scripts/build.ts:1-72]()

---

## 3. Release Version Snapshots & Patch Generation (`apps/desktop/scripts/release.ts`)

The release script `apps/desktop/scripts/release.ts` manages version snapshots, downloads or checks remote `-update.json` manifests, invokes packaging with patch generation flags, and packages artifacts into structured directories [apps/desktop/scripts/release.ts:1-112]().

### Data Flow for Release Snapshots & Patch Generation

```mermaid
title "Release and Update Manifest Data Flow"
flowchart TD
    Start([release.ts version --auto/--initial]) --> ValidateArgs[Validate semantic version X.Y.Z]
    ValidateArgs --> CheckInitial{Is --initial?}
    CheckInitial -->|No| FetchManifest[Fetch remote -update.json from release.baseUrl]
    FetchManifest --> CheckStatus{Response status 404?}
    CheckStatus -->|Yes & --auto| SetInitial[Set initial = true]
    CheckStatus -->|No| ParseManifest[Parse & validate previous version manifest JSON]
    CheckStatus -->|Error| ThrowError[Throw network/manifest error]
    
    ParseManifest --> CompareVersion[Verify new version > previous version & identifiers match]
    CompareVersion --> SetPatch[Set previousHash & generateUpdatePatch = 1]
    
    CheckInitial -->|Yes| SetFull[Set generateUpdatePatch = 0]
    SetInitial --> SetFull
    
    SetFull --> RunPackage[Run bun run package:desktop with appVersion & patch flag]
    SetPatch --> RunPackage
    
    RunPackage --> VerifyArtifacts[Read generated -update.json, installers, and .patch]
    VerifyArtifacts --> CreateDir[Create releasesDir and releaseDir]
    CreateDir --> CopyFiles[Copy update manifest, archives, installers, and patch to releaseDir]
    CopyFiles --> End([Output release snapshot path & instructions])
```
Sources: [apps/desktop/scripts/release.ts:1-112]()

### Manifest & Patch Validation Rules
*   **Version Ordering**: The target version must be strictly greater than the previous version retrieved from the update server manifest [apps/desktop/scripts/release.ts:70-75]().
*   **Artifact Integrity**: Verifies that the `.tar.zst` archive, platform installer (`.dmg` or `-Setup.exe`), and `.patch` file (if applicable) are successfully generated in `artifactFolder` before assembling the snapshot directory `build/desktop/releases/<version>/` [apps/desktop/scripts/release.ts:90-111]().

Sources: [apps/desktop/scripts/release.ts:1-112]()

---

## 4. macOS Localization, Icon Assets & Notarization Wrapper

macOS builds require specific asset structures, localization wrappers, and execution tooling for Apple notarization.

### Icon Assets & Localization (`apps/desktop/scripts/localizeMac.ts`)
*   **Iconset**: Configured via `mac.icons: "packages/assets/logo.iconset"` [electrobun.config.ts:45](), containing multi-resolution PNGs (`icon_16x16.png`, `icon_128x128@2x.png`, `icon_512x512@2x.png`, etc.).
*   **`localizeMac.ts`**: Executed as `postBuild` and `postWrap` lifecycle scripts in `electrobun.config.ts` [electrobun.config.ts:58-61](). It copies `Info.plist`, creates `zh-Hans.lproj` localization bundles under `Contents/Resources`, and populates `InfoPlist.strings`.

### Notarization Wrapper (`apps/desktop/scripts/macXcrun.ts`)
The `apps/desktop/scripts/macXcrun.ts` script acts as a robust wrapper around `/usr/bin/xcrun` [apps/desktop/scripts/macXcrun.ts:1-23](). Specifically for `stapler staple` and `stapler validate` commands, it inspects output for transient network errors (`NSURLErrorDomain` codes like `-1001`, `-1003`, etc.) and automatically retries up to 4 attempts with exponential backoff [apps/desktop/scripts/macXcrun.ts:5-23]().

Sources: [electrobun.config.ts:1-63](), [apps/desktop/scripts/macXcrun.ts:1-23]()

---

## 5. Windows NSIS Packaging & WebView2 Integration

For Windows deployments, the build pipeline integrates Microsoft WebView2 dependency verification and NSIS installer compilation.

### WebView2 & NSIS Scripts
*   **WebView2 Detection**: Installers ensure Microsoft Edge WebView2 Runtime is present on target Windows systems, bootstrapping the installer via `checkWebView2.cs` and `webview2.nsh`.
*   **NSIS Script**: Packaged using `makensis.exe` (automatically installed via Chocolatey in CI workflows if missing [.github/workflows/debug.yml:171-180]()), generating setup executables such as `toonflow-<version>-Setup.exe`.

Sources: [.github/workflows/debug.yml:1-180](), [electrobun.config.ts:1-63]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/debug.yml
- .github/workflows/release.yml
- README.md
- apps/desktop/scripts/build.ts
- apps/desktop/scripts/macXcrun.ts
- apps/desktop/scripts/release.ts
- apps/web/src/components/settings/panels/pluginMarket/index.vue
- docs/development.md
- electrobun.config.ts

</details>



## Purpose and Scope

This document specifies the automated Continuous Integration and Continuous Deployment (CI/CD) pipeline for Toonflow. Implemented via GitHub Actions, the pipeline coordinates multi-platform builds, dependency validation, code signing, notarization, and asset publication for Windows, macOS, and Android targets.

The pipeline relies on two primary workflow configurations:
1.  **Release Workflow (`release.yml`)**: Triggered by version tag pushes (`v*`) or manual dispatch, it orchestrates builds across all targets, validates tags, generates release documentation, and publishes artifacts [.github/workflows/release.yml:1-17]().
2.  **Debug Workflow (`debug.yml`)**: A reusable workflow invoked by `release.yml` or dispatched manually for targeted debugging. It manages version parsing, matrix construction, runner environment setup, and compilation [.github/workflows/debug.yml:1-65]().

For local manual build procedures, consult [8.1. Desktop Build & Packaging]().

Sources: [.github/workflows/release.yml:1-17](), [.github/workflows/debug.yml:1-65]()

---

## CI/CD Architecture Overview

The pipeline uses a hierarchical workflow structure where `.github/workflows/release.yml` triggers `.github/workflows/debug.yml` with a parameterized target matrix.

### Workflow Orchestration
```mermaid
graph TD
    A[".github/workflows/release.yml"] -->|workflow_call| B[".github/workflows/debug.yml"]
    B --> C["prepare job"]
    C --> D["build job matrix"]
    D --> E["windowsX64"]
    D --> F["macArm64"]
    D --> G["macX64"]
    D --> H["androidArm64"]
    B --> I["Artifacts Generation"]
    I --> J["release job"]
    J --> K["GitHub Release & Update Hosting"]
```
Sources: [.github/workflows/release.yml:25-41](), [.github/workflows/debug.yml:74-123]()

---

## Release Workflow (`release.yml`)

The `release.yml` workflow automates production releases by validating target references, invoking parallel compilation, and publishing assets.

### Trigger Conditions
*   **Tag Push**: Pushing any Git tag matching `v*` (e.g., `v2.0.0`) [sources: .github/workflows/release.yml:14-16]().
*   **Manual Dispatch (`workflow_dispatch`)**: Initiated from the GitHub Actions UI with custom input parameters for `version` and an optional `ref` [sources: .github/workflows/release.yml:4-13]().

### Workflow Execution Pipeline
1.  **`build` Job**: Invokes `.github/workflows/debug.yml` with `target: all`, `generatePatch: true`, and `androidRelease: true`, passing required macOS signing secrets [.github/workflows/release.yml:26-41]().
2.  **`release` Job**: Executes on `ubuntu-24.04` with `contents: write` permissions [.github/workflows/release.yml:42-47]().
    *   **Tag Verification**: Executes a Node.js snippet via GitHub API to verify that the target tag exists and resolves to the exact commit SHA built by the pipeline [.github/workflows/release.yml:49-73]().
    *   **Artifact Retrieval**: Downloads all build artifacts matching `toonflow-${{ needs.build.outputs.version }}-*` using `actions/download-artifact` [.github/workflows/release.yml:74-79]().
    *   **Release Note Generation**: Parses downloaded assets to verify presence of Windows (`-Setup.exe`), macOS (`.dmg`), and Android (`.apk`) installers, generating formatted markdown (`releaseBody.md`) with explicit download links [.github/workflows/release.yml:80-125]().
    *   **Publishing**: Uses `softprops/action-gh-release@v3` to create or update the GitHub Release, marking it latest and attaching artifacts [.github/workflows/release.yml:126-136]().
    *   **Update Hosting Upload**: Installs Bun and uploads update manifests and binary packages to the remote update server using secrets `TFROUTER_UPLOAD_KEY`, `TFROUTER_UPLOAD_PUT_URL`, and `TFROUTER_UPLOAD_GET_PUT_URL` [.github/workflows/release.yml:137-162]().

Sources: [.github/workflows/release.yml:1-162]()

---

## Debug Workflow (`debug.yml`) & Target Matrices

The `debug.yml` workflow manages matrix expansion, runner allocation, environment checks, and compilation scripts.

### Target Matrices
The `prepare` job defines four target configurations within an execution matrix [.github/workflows/debug.yml:97-105]():

| Target Name | OS Runner | Platform | Architecture | Release Folder |
| --- | --- | --- | --- | --- |
| `windowsX64` | `windows-2025` | `win32` | `x64` | `build/desktop/releases` [.github/workflows/debug.yml:101]() |
| `macArm64` | `macos-15` | `darwin` | `arm64` | `build/desktop/releases/macArm64` [.github/workflows/debug.yml:102]() |
| `macX64` | `macos-15-intel` | `darwin` | `x64` | `build/desktop/releases/macX64` [.github/workflows/debug.yml:103]() |
| `androidArm64` | `windows-2025` | `win32` | `x64` | `build/mobile/releases` [.github/workflows/debug.yml:104]() |

### Version Parsing Implementation
During the `prepare` job, a Bun script parses configuration inputs and extracts semantic version strings [.github/workflows/debug.yml:97-113]():
*   Validates whether `inputs.version` is supplied, or infers the version from `ref` if it matches a `vX.Y.Z` pattern [sources: .github/workflows/debug.yml:109-110]().
*   Falls back to `config.app.version` from `electrobun.config.ts` [sources: .github/workflows/debug.yml:110]().
*   Enforces strict `X.Y.Z` compliance using regular expression validation before exporting outputs [.github/workflows/debug.yml:111-112]().

Sources: [.github/workflows/debug.yml:74-123](), [electrobun.config.ts:6-11]()

---

## Version Parsing and Release Mode (`release.ts`)

Desktop builds execute `apps/desktop/scripts/release.ts` to manage version snapshots, delta patch creation, and manifest validation.

### Release Script Data Flow
```mermaid
graph TD
    A["apps/desktop/scripts/release.ts"] --> B["Parse CLI Arguments version, --initial, --auto"]
    B --> C["Fetch previous update manifest from baseUrl"]
    C --> D{Manifest Status 404?}
    D -- Yes --> E[Set initial = true]
    D -- No --> F["Compare current version > previous version"]
    F --> G["Set previousHash and enable patch generation"]
    E --> H["Run package:desktop script"]
    G --> H
    H --> I["Validate local update manifest"]
    I --> J["Verify installer, update json, and patch exist"]
    J --> K["Copy artifacts to build/desktop/releases/version/"]
```
Sources: [apps/desktop/scripts/release.ts:8-112](), [electrobun.config.ts:51-56]()

Key behaviors of `release.ts`:
*   **Manifest Retrieval**: Fetches `stable-<platform>-<arch>-update.json` from `release.baseUrl` unless `--initial` is specified [apps/desktop/scripts/release.ts:29-43]().
*   **SemVer Check**: Validates that the target version is strictly greater than the baseline version retrieved from the update server [apps/desktop/scripts/release.ts:70-75]().
*   **Patch Integration**: Passes `--auto` or `--initial` flags to control whether bspatch/zstd incremental patches are computed against the previous release hash [apps/desktop/scripts/release.ts:81-83]().

Sources: [apps/desktop/scripts/release.ts:1-112](), [electrobun.config.ts:51-56]()

---

## macOS Code Signing & Notarization

For macOS targets, GitHub Actions automates code signing and Apple Notarization.

### Signing Pipeline
```mermaid
graph TD
    A["MACOS_CERTIFICATE_BASE64"] --> B["Import P12 into Temporary Keychain"]
    B --> C["Electrobun Build Process"]
    C --> D["Codesign .app bundle"]
    D --> E["Submit to Apple Notarization Service"]
    E --> F["MACOS_NOTARIZATION_KEY_ID & ISSUER_ID"]
    F --> G["Polling via macXcrun.ts wrapper"]
    G --> H["Staple Ticket to DMG"]
```
Sources: [.github/workflows/debug.yml:171-198](), [apps/desktop/scripts/macXcrun.ts:1-23](), [electrobun.config.ts:44-49]()

### Implementation Details
*   **Secrets Handling**: Decodes `MACOS_CERTIFICATE_BASE64` and imports credentials into a secure keychain runner scope [.github/workflows/debug.yml:171-190]().
*   **Configuration Binding**: `electrobun.config.ts` enables `codesign` and `notarize` properties dynamically when `macCodesign === "1"` [electrobun.config.ts:44-49]().
*   **Network Resiliency Wrapper**: `apps/desktop/scripts/macXcrun.ts` intercepts `xcrun stapler` execution to provide automatic retry logic for transient network failures (`NSURLErrorDomain`) during Apple notary ticket downloads [apps/desktop/scripts/macXcrun.ts:1-23]().

Sources: [.github/workflows/debug.yml:171-198](), [apps/desktop/scripts/macXcrun.ts:1-23](), [electrobun.config.ts:44-49]()

---

## Artifact Publication

Once jobs complete, artifacts are structured according to strict naming conventions and uploaded to release storage endpoints.

### Artifact Naming Conventions
*   **Windows Setup**: `toonflow-<version>-Setup.exe` [sources: apps/desktop/scripts/release.ts:97]()
*   **macOS DMG**: `toonflow-<version>-mac-<arch>.dmg` [sources: apps/desktop/scripts/release.ts:94-96]()
*   **Update Manifest**: `stable-<platform>-<arch>-update.json` [sources: apps/desktop/scripts/release.ts:29]()
*   **Binary Archive**: `stable-<platform>-<arch>-<hash>.tar.zst` [sources: apps/desktop/scripts/release.ts:66]()
*   **Delta Patch**: `stable-<platform>-<arch>-<previousHash>.patch` [sources: apps/desktop/scripts/release.ts:98]()

Sources: [apps/desktop/scripts/release.ts:29-98](), [electrobun.config.ts:39-40]()

---

# Page: Update Server

# Update Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- apps/desktop/scripts/release.ts
- apps/server/src/utils/desktop/index.ts
- apps/web/src/components/settings/panels/about.vue
- apps/web/src/components/settings/panels/pluginMarket/index.vue
- apps/web/src/stores/desktopUpdate.ts
- docs/development.md

</details>



The `apps/updateServer` directory hosts a standalone Bun and Express application designed to serve desktop application updates. This page details its implementation, the semantics of the publishing script, how release snapshots are managed per-platform, patch retention, and the atomic replacement of update manifests.

## Purpose and Scope

The update server provides a robust and reliable mechanism for distributing application updates to Toonflow desktop clients. It supports different update sources (official, GitHub, custom) and handles the serving of full releases and incremental patches. The server is structured as a static download service backed by an Express application, with dynamic logic focused on serving manifests and update files based on client queries.

Sources:
- [apps/server/src/utils/desktop/index.ts:7-89]()
- [apps/web/src/stores/desktopUpdate.ts:7-16]()

## Implementation Details

The update service runs on Bun and Express. It uses `createApp(publicDirectory)` to mount static routes for release artifacts, including full installers, delta patches, and version manifests.

### `createApp(publicDirectory)`

The core of the update server is an Express application initialized to serve static files from a specified directory containing all release artifacts.

```typescript
// Conceptual representation of createApp in the update service
import express from 'express';

function createApp(publicDirectory: string) {
  const app = express();
  app.use(express.static(publicDirectory));
  return app;
}
```

Sources:
- [apps/server/src/utils/desktop/index.ts:7-10]()
- [apps/desktop/scripts/release.ts:22-30]()

### Publish Script Semantics

The release script (`apps/desktop/scripts/release.ts`) governs the packaging and publishing workflow. Its semantics include:
1.  **Baseline Validation**: Fetching the previous version's manifest (`-update.json`) from the release URL to ensure strict version monotonicity using `Bun.semver.order` [apps/desktop/scripts/release.ts:34-75]().
2.  **Version Snapshots**: Packaging the build output into version-specific directories (`build/desktop/releases/<targetFolder>/<version>`) [apps/desktop/scripts/release.ts:25-29]() [apps/desktop/scripts/release.ts:102-111]().
3.  **Patch Generation**: Invoking `package:desktop` with `generateUpdatePatch` enabled to construct delta patches (`.patch`) via `bspatch` and `zstd` when comparing against a previous hash [apps/desktop/scripts/release.ts:81-83]() [apps/desktop/scripts/release.ts:98]().
4.  **Manifest Creation**: Generating platform-specific `-update.json` files containing metadata, hashes, and artifact pointers [apps/desktop/scripts/release.ts:29]() [apps/desktop/scripts/release.ts:86-89]().

```mermaid
graph TD
    ReleaseScript["apps/desktop/scripts/release.ts"] -->|"1. Fetch previous manifest"| RemoteManifest["Remote -update.json"]
    ReleaseScript -->|"2. Validate SemVer order"| VersionCheck["Bun.semver.order()"]
    VersionCheck -->|"3. Build desktop package"| PackageDesktop["package:desktop script"]
    PackageDesktop -->|"4. Generate delta patch & artifacts"| ArtifactDir["build/desktop/artifacts/"]
    ArtifactDir -->|"5. Copy to release snapshot dir"| ReleaseDir["build/desktop/releases/<version>/"]

    classDef default stroke:#000,fill:#fff;
```
Sources:
- [apps/desktop/scripts/release.ts:1-112]()

### Per-Platform Release Snapshots & Patch Retention

Release snapshots are partitioned per-platform and architecture (e.g., Windows x64, macOS ARM64, macOS x64) under `build/desktop/releases/`. The update server retains historical patches (`<prefix>-<hash>.patch`) alongside full installers and archives (`.tar.zst`, `-Setup.exe`), allowing clients to perform incremental delta updates rather than downloading full binaries [apps/desktop/scripts/release.ts:24-30]() [apps/desktop/scripts/release.ts:90-98]().

The desktop client records update attempts and tracks failures using `desktopUpdateAttempt` within the persistent configuration store [`apps/server/src/utils/desktop/index.ts:16-64`]().

Sources:
- [apps/server/src/utils/desktop/index.ts:14-64]()
- [apps/desktop/scripts/release.ts:22-30]()

### Manifest Atomic Replacement

To prevent clients from reading partially written files or corrupted update metadata, update manifests (`-update.json`) are written to temporary staging paths before being atomically moved into place. This guarantees consistency across update check cycles handled by `getDesktopUpdate()` [apps/server/src/utils/desktop/index.ts:138-153]().

Sources:
- [apps/server/src/utils/desktop/index.ts:138-153]()
- [apps/web/src/stores/desktopUpdate.ts:49-60]()

## Data Flow and Code Architecture

The following diagram bridges the natural language conceptual space of the update system to the concrete code entities found in `apps/server/src/utils/desktop/index.ts` and `apps/desktop/scripts/release.ts`.

```mermaid
sequenceDiagram
    participant ClientWeb["apps/web/src/stores/desktopUpdate.ts"]
    participant ServerAPI["apps/server/src/utils/desktop/index.ts"]
    participant Runtime["DesktopRuntime (Electrobun)"]
    participant UpdateServer["apps/updateServer / Static Host"]
    participant ReleaseScript["apps/desktop/scripts/release.ts"]

    ReleaseScript->>UpdateServer: "Publish snapshot & -update.json"
    ClientWeb->>ServerAPI: "GET /api/desktop/update (checkDesktopUpdate)"
    ServerAPI->>Runtime: "updater.getLocalInfo()"
    Runtime-->>ServerAPI: "local (version, channel, hash)"
    ServerAPI->>ServerAPI: "getUpdateBaseUrl() / isValidUpdateUrl()"
    ServerAPI->>UpdateServer: "Fetch -update.json manifest"
    UpdateServer-->>ServerAPI: "Return updateSnapshot manifest"
    ServerAPI-->>ClientWeb: "Return update status and metadata"

    alt Update Available
        ClientWeb->>ServerAPI: "POST /api/desktop/update/download"
        ServerAPI->>Runtime: "updater.downloadUpdate()"
        Runtime->>UpdateServer: "Download .tar.zst or patch"
        UpdateServer-->>Runtime: "Stream artifact"
        Runtime-->>ServerAPI: "Download complete"
        ServerAPI-->>ClientWeb: "updateReady: true"
        
        ClientWeb->>ServerAPI: "POST /api/desktop/update/apply"
        ServerAPI->>Runtime: "updater.applyUpdate()"
        Runtime->>Runtime: "Apply delta patch & restart"
    end

    classDef default stroke:#000,fill:#fff;
```
Sources:
- [apps/server/src/utils/desktop/index.ts:7-153]()
- [apps/web/src/stores/desktopUpdate.ts:49-136]()
- [apps/desktop/scripts/release.ts:22-112]()

## Key Functions and Modules

### `getUpdateBaseUrl()`
Located in `apps/server/src/utils/desktop/index.ts`, this function evaluates the active update source configuration (`official`, `github`, or `custom`) and returns the appropriate base URL [apps/server/src/utils/desktop/index.ts:84-89]().

### `isValidUpdateUrl(value: unknown)`
Validates custom update endpoints to ensure they use `http:` or `https:` protocols and omit credentials, search queries, or hash fragments [apps/server/src/utils/desktop/index.ts:78-82]().

### `getDesktopUpdate(req: Request)`
Queries the `DesktopRuntime` instance for local metadata, compares it against the remote manifest fetched from the update base URL, and aggregates any installation failure metrics [apps/server/src/utils/desktop/index.ts:138-153]().

### `desktopUpdateAttempt`
A persistent configuration schema stored via `conf` that logs update attempts, target versions, target hashes, and failure reasons to assist users in recovery if an application restart fails [apps/server/src/utils/desktop/index.ts:16-64]().

Sources:
- [apps/server/src/utils/desktop/index.ts:16-89]()
- [apps/server/src/utils/desktop/index.ts:138-153]()

---

# Page: Standalone Server & Docker

# Standalone Server & Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- AGENTS.md
- apps/server/scripts/build.ts
- apps/server/src/router.ts
- bun.lock
- package.json
- packages/nodeScaffold/package.json
- packages/nodeScaffold/readme.md
- packages/nodeScaffold/src/runtime.ts
- packages/toolScaffold/readme.md

</details>



This page documents the process of building and deploying the Toonflow server in a standalone, headless environment, including Docker containerization. It covers the build scripts, the server's entry point (`apps/server/src/index.ts`), `Dockerfile`, `compose.yaml`, and configuration for self-hosted browser access.

## Standalone Server Build

The Toonflow server can be built for standalone deployment, separating it from the desktop application. This involves specific build scripts that prepare the server and its dependencies.

### Build Scripts

The server build process is orchestrated by two main scripts:

*   `apps/server/scripts/build.ts`: This script is responsible for building the core server application and copying necessary plugin assets.
    *   It first builds the `@toonflow/mcp` package [apps/server/scripts/build.ts:12]().
    *   Then, it compiles the main server application `src/index.ts` into `../../build/server` using `bun build` [apps/server/scripts/build.ts:14]().
    *   Finally, it copies the `packages/skills` and `packages/providers/src` directories to `build/skills` and `build/providers` respectively [apps/server/scripts/build.ts:19-24]().

*   `apps/server/scripts/buildStandalone.ts`: This script extends the build process to include all necessary plugins (nodes, tools, extensions) and the web frontend for a complete standalone deployment.
    *   It iterates through nodes, tools, and ext packages, building each one individually.
    *   It then builds the `apps/web` frontend and the `apps/server` backend.

### Server Entry Point

The standalone server's entry point is `apps/server/src/index.ts`.

The `index.ts` file performs the following actions:
1.  **Determines Application Root:** It calculates the `appDirectory` based on whether it's running from source or a compiled JavaScript file.
2.  **Data Directory:** It sets the `dataDirectory` to `process.env.TOONFLOW_DATA_DIR` if available, otherwise defaults to `appDirectory/data`. This is crucial for persistent storage.
3.  **Creates Application:** It calls `createApp()` from `app.ts` to initialize the Express server, specifying paths for the web root, data directory, and various plugin roots (tools, nodes, ext, providers, skills).
4.  **Initializes MCP Runtime:** It imports and calls `initializeMcpRuntime()` to set up the MCP runtime, passing the Express app, server URL, and MCP stdio path.
5.  **Starts Listening:** The server listens on the configured port, logging the startup time and URL.

Title: Server Startup Flow
```mermaid
graph TD
    A["apps/server/src/index.ts"] --> B["Determine appDirectory & dataDirectory"]
    B --> C["createApp(config)"]
    C --> D["Initialize Express Server"]
    D --> E["Load Routes & Middleware"]
    E --> F["initializeMcpRuntime()"]
    F --> G["Server.listen()"]
    G --> H["Log Server Ready"]

    subgraph Configuration_Paths
        config["Configuration Object"]
        config --> I["webRoot: build/web"]
        config --> J["dataDirectory: TOONFLOW_DATA_DIR or appDirectory/data"]
        config --> K["toolsRoot: build/tools"]
        config --> L["nodesRoot: build/nodes"]
        config --> M["extRoot: build/ext"]
        config --> N["providersRoot: packages/providers/src or build/providers"]
        config --> O["skillsRoot: packages/skills or build/skills"]
    end
```
Sources: [apps/server/src/index.ts:1-26](), [apps/server/scripts/build.ts:1-24]()

## Docker Deployment

Toonflow provides Docker support for easy deployment of the standalone server.

### Dockerfile

The `Dockerfile` defines the steps to build a Docker image for the Toonflow server.

Key aspects of the `Dockerfile`:
*   **Base Image:** Uses `oven/bun:1.3.14` as the base image.
*   **Dependencies:** Installs `ca-certificates` and `ffmpeg` using `apt-get`, where `ffmpeg` is critical for media processing.
*   **Copy Source & Install:** Copies the application source code into the `/app` directory and runs `bun install --frozen-lockfile`.
*   **Build Server:** Executes `bun run build:server` which triggers `apps/server/scripts/build.ts`.
*   **Data Directory Setup:** Creates a default workspace directory `data/workspaces/myProject` and sets ownership to the `bun` user.
*   **Environment Variables:** Sets `NODE_ENV` to `production` and `TOONFLOW_DATA_DIR` to `/app/data`.
*   **User & Port:** Switches to the `bun` user and exposes port `3000`.
*   **Command:** The default command to run the container is `bun build/server/index.js`, which executes the compiled server entry point.

Title: Dockerfile Build Process
```mermaid
graph TD
    A["FROM oven/bun:1.3.14"] --> B["WORKDIR /app"]
    B --> C["RUN apt-get install ffmpeg"]
    C --> D["COPY . ."]
    D --> E["RUN bun install --frozen-lockfile"]
    E --> F["RUN bun run build:server"]
    F --> G["RUN mkdir -p data/workspaces/myProject"]
    G --> H["ENV NODE_ENV=production"]
    H --> I["ENV TOONFLOW_DATA_DIR=/app/data"]
    I --> J["USER bun"]
    J --> K["EXPOSE 3000"]
    K --> L["CMD bun build/server/index.js"]
```
Sources: [Dockerfile:1-24]()

### Docker Compose

The `compose.yaml` file simplifies the deployment and management of the Toonflow server using Docker Compose.

Key aspects of the `compose.yaml`:
*   **Service Definition:** Defines a service named `toonflow`.
*   **Build Context:** Specifies that the image should be built from the current directory using the `Dockerfile`.
*   **Init Process & Restart Policy:** Sets `init: true` for signal handling and `restart: unless-stopped`.
*   **Port Mapping:** Maps host port `3000` to container port `3000` (bound to `127.0.0.1:3000` by default for host-only access, or `3000:3000` for external network access).
*   **Volume Mapping:** Mounts a named volume `toonflowData` to `/app/data` inside the container to ensure persistent storage of workspaces, configurations, and generated assets.

Title: Docker Compose Configuration
```mermaid
graph TD
    A["services:"] --> B["toonflow:"]
    B --> C["build: ."]
    B --> D["init: true"]
    B --> E["restart: unless-stopped"]
    B --> F["ports: - 127.0.0.1:3000:3000"]
    B --> H["volumes: - toonflowData:/app/data"]
    A --> J["volumes: toonflowData:"]
```
Sources: [compose.yaml:1-12]()

### Configuration for Self-Hosted Browser Access

To access the self-hosted Toonflow server from a web browser:

1.  **Build the Docker Image:**
    ```bash
    docker compose build
    ```
2.  **Run the Container:**
    ```bash
    docker compose up -d
    ```
3.  **Access the Web UI:**
    *   Navigate to `http://localhost:3000` if using the default `127.0.0.1:3000:3000` port mapping.
    *   Replace `localhost` with the network IP address or hostname of the host machine if port mapping is exposed globally (`3000:3000`).

The web frontend is served from the root path, and API requests are routed through the Express backend while `TOONFLOW_DATA_DIR` maintains persistent data across container lifecycles.

Sources: [apps/server/src/index.ts:24](), [compose.yaml:1-12]()

---

# Page: Contributing & Development Workflow

# Contributing & Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- .gitignore
- AGENTS.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- apps/desktop/scripts/release.ts
- apps/server/scripts/build.ts
- apps/server/src/agent/tools/report.ts
- apps/web/src/components/settings/panels/pluginMarket/index.vue
- docs/development.md
- docs/readme/readmeAr.md
- docs/readme/readmeBn.md
- docs/readme/readmeEn.md
- docs/readme/readmeFa.md
- docs/readme/readmeFil.md
- docs/readme/readmeHi.md
- docs/readme/readmeId.md
- docs/readme/readmeJa.md
- docs/readme/readmeKo.md
- docs/readme/readmeMr.md

</details>



This page summarizes the core contribution guidelines, code of conduct, agent development instructions (`AGENTS.md`), development environment setup (`docs/development.md`), plugin workflows (`dev:plugins`), type-checking protocols, multi-language localization (`packages/i18n`, `docs/readme`), and release pipelines.

## Contribution Guidelines

Toonflow welcomes community contributions ranging from bug reports and documentation enhancements to plugin and core code development. 

*   **Reporting Issues**: Search existing issues on [GitHub Issues](https://github.com/HBAI-Ltd/Toonflow-app/issues) before submitting new problem reports [CONTRIBUTING.md:9]().
*   **Suggesting Improvements**: Describe creative scenarios, encountered limitations, and desired outcomes for major architectural or feature changes [CONTRIBUTING.md:10]().
*   **Documentation & Extensions**: Fix documentation errors or develop extensions using the node and tool scaffolds [CONTRIBUTING.md:11-12]().
*   **Pull Requests**: Address specific problems with focused PRs [CONTRIBUTING.md:13]().

When submitting issues, provide Toonflow version, operating system, processor architecture, minimal reproduction steps, expected vs. actual behavior, and relevant sanitized error logs. Remove sensitive API keys, access tokens, account information, and private paths before uploading materials [CONTRIBUTING.md:21-31]().

Sources: [CONTRIBUTING.md:1-32]()

## Code of Conduct

The Toonflow community enforces a code of conduct across all issues, pull requests, and communication channels to maintain a safe, respectful environment for creators and developers [CODE_OF_CONDUCT.md:3-4]().

*   **Encouraged Behaviors**: Constructive feedback, patience with newcomers, respectful disagreement, openness to criticism, and proper attribution of shared works [CODE_OF_CONDUCT.md:7-11]().
*   **Unacceptable Behaviors**: Harassment, discrimination, personal attacks, threats, unauthorized disclosure of private communications or credentials, spam, and impersonating project maintainers [CODE_OF_CONDUCT.md:16-20]().

Violations can be reported by contacting project administrators or emailing `ltlctools@outlook.com` [CODE_OF_CONDUCT.md:28-30]().

Sources: [CODE_OF_CONDUCT.md:1-44]()

## Development Environment Setup & Conventions

The repository operates as a Bun Workspaces monorepo [docs/development.md:55](). Developers must install Git and Bun (v1.3.14) [docs/development.md:68](), [package.json:16]().

```mermaid
graph TD
    A["CloneRepository"] --> B["bun install"]
    B --> C["bun run dev:plugins"]
    C --> D["bun run dev"]
    D --> E["Web UI (localhost:5173)"]
    D --> F["Server API (localhost:3000)"]

    subgraph "Code Entity Space"
        C -->|Builds & Syncs| G["data/nodes/ & data/tools/"]
        D -->|Executes| H["apps/server/src/core.ts"]
        D -->|Serves| I["apps/web/src/main.ts"]
    end
```
*Figure 1: Local Development Initialization Flow mapping human commands to workspace build and runtime artifacts.*

### Local Development Flow
1. Clone the repository and run `bun install` [docs/development.md:71-73]().
2. Execute `bun run dev:plugins` to build and synchronize nodes and tools into the `data/` directory [docs/development.md:76]().
3. Run `bun run dev` to start the Web development server and business server simultaneously [docs/development.md:79]().

Sources: [docs/development.md:53-82](), [package.json:1-50]()

## Plugin Development Workflow

Toonflow supports extensible nodes, tools, skills, providers, and file extensions. 

*   **Nodes**: Built using `packages/nodeScaffold` and stored under `packages/nodes/`, providing UI components, connection handles, and FFmpeg node integrations [docs/development.md:13](), [packages/nodeScaffold/readme.md:1-73]().
*   **Tools**: Built using `packages/toolScaffold` and stored under `packages/tools/`, providing execution logic and form configurations for agents [docs/development.md:14](), [packages/toolScaffold/readme.md:3-10]().
*   **Skills**: Markdown-based operation guides with `SKILL.md` frontmatter stored in `packages/skills/` or workspace `skill/` directories [docs/development.md:15-20]().
*   **Providers**: Language and media model adapters under `packages/providers/src/` [docs/development.md:16]().

Modifying plugins requires rebuilding with `bun run dev:plugins` to propagate artifacts into active `data/` directories [CONTRIBUTING.md:114-115]().

Sources: [docs/development.md:7-22](), [packages/nodeScaffold/readme.md:1-139](), [packages/toolScaffold/readme.md:1-33]()

## Type Checking & Build Commands

Type-checking and build tasks are managed via package scripts defined at the root and workspace levels.

| Command | Target Entity / Action |
| :------ | :--------------------- |
| `bun run typecheck` | Executes TypeScript type checking across all workspaces [docs/development.md:102](). |
| `bun run build` | Compiles tools, Web, Server, MCP, and outputs skill and provider files [docs/development.md:94](). |
| `bun run build:server` | Assembles standalone server packages supporting Linux deployment [docs/development.md:95](). |
| `bun run build:nodes` | Compiles nodes into `build/nodes/` without writing to dev data [docs/development.md:96](). |

```mermaid
graph TD
    A["bun run typecheck"] --> B["packages/i18n extract"]
    A --> C["apps/desktop Electrobun SDK Prepare"]
    C --> D["Workspace TS Compiler"]
    
    subgraph "Code Entity Space"
        B --> E["packages/i18n/src/locales/"]
        C --> F["apps/desktop/node_modules/electrobun/"]
        D --> G["build/server/ & build/nodes/"]
    end
```
*Figure 2: Type checking and workspace build pipelines linking CLI commands to compilation targets.*

Sources: [docs/development.md:94-104](), [CONTRIBUTING.md:159-169]()

## Internationalization & Localization

Language dictionaries and translation runtimes are centralized in `packages/i18n` [docs/development.md:108](). 

*   **Extraction Workflow**: Developers modify source strings, then run `bun run --cwd packages/i18n extract` to generate source keys and indices without altering non-source translations [docs/development.md:103, 111]().
*   **Translating**: Translators populate corresponding keys inside `packages/i18n/src/locales/`, preserving template placeholders [docs/development.md:111]().
*   **Documentation Readmes**: Translated markdown readmes are maintained under `docs/readme/` (e.g., `readmeEn.md`, `readmeJa.md`, `readmeKo.md`), offering multi-language onboarding [docs/readme/readmeEn.md:1-44]().

Sources: [docs/development.md:103-112](), [docs/readme/readmeEn.md:1-48]()

## Release, Deployment & CI/CD Workflows

Desktop releases are automated via GitHub Actions (`.github/workflows/release.yml`) triggered by pushing `vX.Y.Z` version tags [docs/development.md:190](), [.github/workflows/release.yml:1-17]().

```mermaid
graph TD
    A["git tag vX.Y.Z"] --> B["git push origin tags"]
    B --> C[".github/workflows/release.yml"]
    C --> D[".github/workflows/debug.yml"]
    D --> E["apps/desktop/scripts/release.ts"]
    
    subgraph "Code Entity Space"
        E --> F["package:desktop"]
        F --> G["build/desktop/releases/"]
        G --> H["softprops/action-gh-release"]
    end
```
*Figure 3: Release workflow bridging Git tag push actions to packaging scripts and GitHub releases.*

The `release:desktop` script (`apps/desktop/scripts/release.ts`) inspects remote manifests, coordinates incremental patch generation, validates version changes, and packages artifacts into `build/desktop/releases/` [apps/desktop/scripts/release.ts:1-112]().

Sources: [docs/development.md:187-204](), [.github/workflows/release.yml:1-40](), [apps/desktop/scripts/release.ts:1-112]()

---

# Page: Mobile & Cross-Device

# Mobile & Cross-Device

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/mobile/src/server.ts
- apps/web/src/components/settings/panels/deviceLink.vue
- apps/web/src/lib/mobile.ts

</details>



## Purpose and Scope

This page provides an overview of the non-desktop runtimes and cross-device features in Toonflow. The codebase supports deploying the backend and UI on mobile operating systems and establishing peer-to-peer or local network device links so that mobile devices and remote computers can access a shared Toonflow backend and workspace. 

The mobile and cross-device architecture spans three main subsystems:
1. **Android Application (`apps/mobile`)**: Packages a Bun ARM64 runtime and web shell inside an APK, featuring fallback capabilities between system WebViews and bundled GeckoView, a lightweight local proxy gateway, and immersive UI scaling. For details, see [Android Application](#9.1).
2. **HarmonyOS (OHOS) Build (`compat/ohos`)**: Provides an ArkTS UIAbility/ArkWeb shell integrated with a C++ NAPI bridge that manages an embedded signed OHOS ARM64 Bun ELF runtime. For details, see [HarmonyOS (OHOS) Build](#9.2).
3. **Device Link & Remote Connections**: Implements secure peer pairing via QR codes and 12-digit codes, enabling remote access, multi-device project synchronization, and shared workspaces. For details, see [Device Link & Remote Connections](#9.3).

```mermaid
graph TD
  sub5["Mobile & Cross-Device Space"]
  sub5 --> MobileApp["Android APK apps/mobile"]
  sub5 --> OhosBuild["HarmonyOS Shell compat/ohos"]
  sub5 --> DeviceLink["Remote Connections remoteConnection.ts"]

  MobileApp -->|Starts| BunServer["apps/mobile/src/server.ts"]
  OhosBuild -->|NAPI Bridge| BunRuntime["OHOS ARM64 Bun ELF"]
  DeviceLink -->|Pairing / Proxy| WebStore["apps/web/src/lib/mobile.ts"]
```
Sources: `apps/mobile/src/server.ts:1-139`, `apps/web/src/lib/mobile.ts:1-84`

---

## 9.1. Android Application

The Android runtime package located under `apps/mobile` embeds a native ARM64 Bun runtime inside an APK shell. It initializes a local Express gateway `[apps/mobile/src/server.ts:1-18]()` that starts an internal server instance, sets up token-based authentication cookies `[apps/mobile/src/server.ts:40-52]()`, handles exports `[apps/mobile/src/server.ts:75-100]`, and delegates API requests to the core `@toonflow/server` package or a remote connection proxy `[apps/mobile/src/server.ts:101-120]()`.

Key components of the Android build include:
- **Browser Capability Precheck**: Evaluates 12 specific browser features via `getMissingBrowserFeatures` to choose between system WebViews and bundled GeckoView fallbacks `[apps/mobile/src/server.ts:6-69]()`.
- **Local Gateway Proxy**: Proxies static assets, plugins, and REST endpoints while enforcing strict Content Security Policy (CSP) and cookie scoping `[apps/mobile/src/server.ts:30-53]()`.
- **UI Scaling & Layout**: Designed for landscape and immersive mobile viewports with specialized touch adjustments.

For deep technical details, build scripts (`prepare.ts`, `build.ts`), and Activity lifecycle management, see [Android Application](#9.1).

```mermaid
graph TD
  subgraph Natural Language Space
    A["Android Web Shell"] -->|Loads local URL| B["Local Express Gateway"]
    B -->|Proxies Requests| C["Toonflow Core Server"]
  end
  subgraph Code Entity Space
    D["apps/mobile/src/server.ts"] -->|express()| E["app.use(toonflow)"]
    E -->|Route Proxy| F["@toonflow/server/app"]
  end
```
Sources: `apps/mobile/src/server.ts:1-139`

---

## 9.2. HarmonyOS (OHOS) Build

The HarmonyOS compatibility layer under `compat/ohos` provides a native application wrapper for HarmonyOS NEXT environments. It uses an ArkTS `UIAbility` and an `ArkWeb` shell to load the embedded Bun runtime server. 

Key architectural components include:
- **C++ NAPI Bridge**: Manages the lifecycle of the embedded Bun executable, handling process startup, signal trapping, and memory reclamation.
- **Pinned Signed ELF**: Integrates a verified, signed OHOS ARM64 Bun binary executable with integrity verification checks during installation.
- **Hvigor Build Pipeline**: Uses setup, prepare, and build scripts to generate a complete Hvigor project structure, handles HAP packaging, applies signing profiles, and supports `hdc` debugging and deployment workflows.

For full implementation details, see [HarmonyOS (OHOS) Build](#9.2).

Sources: `apps/mobile/src/server.ts:1-24`

---

## 9.3. Device Link & Remote Connections

The device link and remote connection subsystem allows mobile devices and separate computers to interoperate by sharing a Toonflow backend instance over local Wi-Fi networks or public HTTPS tunnels. 

Users manage connections through the `deviceLink` settings panel `[apps/web/src/components/settings/panels/deviceLink.vue:1-114]()`, which provides QR codes and 12-digit pairing codes with built-in rate limits. Client-side state and polling logic are maintained in `apps/web/src/lib/mobile.ts` `[apps/web/src/lib/mobile.ts:1-83]()`, handling mode switching (`local` vs `remote`), version mismatch warnings, and gateway connection checks `[apps/web/src/lib/mobile.ts:6-23]`.

```mermaid
graph TD
  subgraph Natural Language Space
    A["Settings Panel UI"] -->|Generates QR Code| B["Pairing & Rate Limits"]
    B -->|Connects Remote| C["Shared Backend Proxy"]
  end
  subgraph Code Entity Space
    D["deviceLink.vue"] -->|refreshMobileConnection()| E["apps/web/src/lib/mobile.ts"]
    E -->|POST /api/connection/connect| F["remoteConnection.ts"]
  end
```
Sources: `apps/web/src/lib/mobile.ts:1-84`, `apps/web/src/components/settings/panels/deviceLink.vue:1-114`

For detailed information on HTTPS reverse-proxy requirements, header forwarding, port switching (default port `43123`), and security scope caveats, see [Device Link & Remote Connections](#9.3).

---

# Page: Android Application

# Android Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/mobile/native/browserBridge/content.ts
- apps/mobile/native/browserBridge/manifest.json
- apps/mobile/native/build.gradle.kts
- apps/mobile/native/gradle.properties
- apps/mobile/native/mobileActivity.java
- apps/mobile/native/settings.gradle.kts
- apps/mobile/readme.md
- apps/mobile/scripts/build.ts
- apps/mobile/scripts/prepare.ts
- apps/mobile/src/server.ts
- apps/mobile/thirdParty.md
- apps/web/src/components/settings/panels/deviceLink.vue
- apps/web/src/lib/mobile.ts

</details>



The `apps/mobile` package provides the official Android mobile application for Toonflow [apps/mobile/readme.md:1](). It packages a native Android shell (`mobileActivity.java`) [apps/mobile/native/mobileActivity.java:1](), a native ARM64 Bun runtime (`libbun.so`) [apps/mobile/scripts/prepare.ts:28](), the full Toonflow backend engine, and a lightweight local Express gateway (`src/server.ts`) [apps/mobile/src/server.ts:1]() that proxies API requests, static assets, and SSE data streams. When standard system WebViews lack modern capabilities, the app falls back to a bundled Mozilla GeckoView engine without requiring network downloads [apps/mobile/readme.md:3]().

---

## 1. Build Pipeline & Runtime Packaging

The Android APK is built through a multi-stage process involving setup scripts, server compilation, asset collection, and Gradle packaging [apps/mobile/readme.md:50]().

### Setup and Dependency Preparation (`prepare.ts`)
The `apps/mobile/scripts/prepare.ts` script fetches and provisions fixed binary dependencies required for compilation [apps/mobile/scripts/prepare.ts:5]():
- Downloads the official **Bun ARM64 Android** runtime (v1.4.2) zip archive from GitHub releases and validates its SHA256 checksum (`a1c7e2983f1bb65146beb256a4d72449f23042412bc2cf278aa6397ba27e0274`) [apps/mobile/scripts/prepare.ts:7]().
- Extracts `libbun.so` into `build/mobile/runtime/arm64-v8a/libbun.so` [apps/mobile/scripts/prepare.ts:28]().
- Downloads and extracts **Gradle 9.6.0** (`bbaeb2fef8710818cf0e261201dab964c572f92b942812df0c3620d62a529a01`) into `build/mobile/gradle` [apps/mobile/scripts/prepare.ts:46]().
- Prepares GeckoView and Android build dependencies using the Gradle CLI main runner [apps/mobile/scripts/prepare.ts:71]().

### Build Execution (`build.ts`)
The `apps/mobile/scripts/build.ts` script orchestrates the full compilation [apps/mobile/scripts/build.ts:1]():
1. Invokes the root server build (`build:server`) to produce compiled code for plugins, nodes, tools, extensions, providers, and skills [apps/mobile/scripts/build.ts:45]().
2. Bundles `apps/mobile/src/server.ts` and `packages/mcp/src/stdio.ts` via `Bun.build` into an ESM payload (`payload/`) [apps/mobile/scripts/build.ts:57]().
3. Copies built web assets, nodes, tools, extensions, providers, skills, and Photon WASM/JS packages into the staging assets directory [apps/mobile/scripts/build.ts:63]().
4. Computes a cryptographic SHA256 hash across all bundled payload files and writes `revision.txt` [apps/mobile/scripts/build.ts:68]().
5. Packages the `browserBridge` web extension script (`native/browserBridge/content.ts`) for GeckoView [apps/mobile/scripts/build.ts:86]().
6. Compiles the APK via Gradle (`assembleDebug` or `assembleRelease`), applying ProGuard/R8 optimizations in release mode using the repository's default keystore (`native/defaultSigning.keystore`) [apps/mobile/scripts/build.ts:104]().

### Gradle Configuration (`build.gradle.kts`)
The Android project is configured in `apps/mobile/native/build.gradle.kts` [apps/mobile/native/build.gradle.kts:1]() with:
- **Namespace**: `com.toonflow.mobile` [apps/mobile/native/build.gradle.kts:8]()
- **SDK Targets**: `minSdk = 26` (Android 8), `compileSdk = 37.1`, `targetSdk = 34` [apps/mobile/native/build.gradle.kts:15]()
- **ABI Filter**: `arm64-v8a` [apps/mobile/native/build.gradle.kts:20]()
- **GeckoView Dependency**: `org.mozilla.geckoview:geckoview-arm64-v8a:157.0.20261005135250` [apps/mobile/native/build.gradle.kts:64]()

```mermaid
graph TD
  A["prepare.ts"] -->|"Download & Verify"| B["libbun.so & Gradle"]
  C["build:server"] -->|"Compile TS"| D["Server & Plugins"]
  B --> E["build.ts"]
  D --> E
  E -->|"Bundle Payload & Hash"| F["staging/assets"]
  F --> G["build.gradle.kts"]
  G -->|"Gradle AGP 9.4.0"| H["toonflowMobile.apk"]

  style A fill:#fff,stroke:#333,stroke-width:2px
  style E fill:#fff,stroke:#333,stroke-width:2px
  style G fill:#fff,stroke:#333,stroke-width:2px
  style H fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [apps/mobile/scripts/prepare.ts:1](), [apps/mobile/scripts/build.ts:1](), [apps/mobile/native/build.gradle.kts:1]()*

---

## 2. Lightweight Local Gateway (`src/server.ts`)

The mobile application runs a lightweight local Express server (`apps/mobile/src/server.ts`) inside the embedded Bun runtime [apps/mobile/src/server.ts:1](). 

### Lifecycle & Initialization
- **Port Binding**: Binds to a random ephemeral port on `127.0.0.1` (`app.listen(0, "127.0.0.1")`) [apps/mobile/src/server.ts:127]().
- **Data Directory**: Resolves configuration and project storage under `TOONFLOW_MOBILE_DATA_DIR` or defaults to `mobile/data` within app private storage [apps/mobile/src/server.ts:14]().
- **Security Context**: Generates a cryptographically secure startup UUID token (`token`), setting a strict HttpOnly cookie (`toonflowMobile`) on first authenticated load to protect against cross-site leakage [apps/mobile/src/server.ts:16]().
- **Remote Connection Integration**: Initializes `createRemoteConnection` to support device-to-device pairing and synchronization if configured [apps/mobile/src/server.ts:24]().

### Request Proxying & Middleware
- **CSP & Headers**: Enforces strict Content Security Policy headers (`frame-ancestors 'none'`, `object-src 'none'`, `Cache-Control: no-store`) [apps/mobile/src/server.ts:37]().
- **Backend Delegation**: If operating in local mode, instantiates the full Toonflow backend application via `createApp({ ... })` from `@toonflow/server/app`, mounting web assets, nodes, tools, extensions, and skill roots [apps/mobile/src/server.ts:107]().
- **Mobile Endpoints**:
  - `GET /`: Serves the main UI or a capability probe page (`/?probe=1`) [apps/mobile/src/server.ts:55]().
  - `GET /api/mobile/runtime`: Returns runtime version info (`Bun.version`, platform, architecture) [apps/mobile/src/server.ts:72]().
  - `POST /api/mobile/exports`: Accepts raw binary streams (up to 100MB) for file export handling, storing them temporarily in `toonflowExports` with automatic TTL cleanup [apps/mobile/src/server.ts:75]().

```mermaid
sequenceDiagram
  participant Client as "mobileActivity.java WebView"
  participant Gateway as "src/server.ts Express Gateway"
  participant Server as "@toonflow/server/app"

  Client->>Gateway: "GET /?token=UUID"
  Gateway->>Gateway: "Verify Token & Set Cookie toonflowMobile"
  Gateway-->>Client: "Redirect to /?mobile=1 (Set-Cookie)"
  Client->>Gateway: "GET /api/... (Cookie Validated)"
  Gateway->>Server: "Proxy API / SSE / Workspace Request"
  Server-->>Gateway: "Response Stream / JSON"
  Gateway-->>Client: "Data / Chunked SSE"

  style Client fill:#fff,stroke:#333,stroke-width:2px
  style Gateway fill:#fff,stroke:#333,stroke-width:2px
  style Server fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [apps/mobile/src/server.ts:1]()*, [apps/mobile/readme.md:97]()*

---

## 3. WebView vs GeckoView Fallback & 12-Point Browser Precheck

The Android activity (`mobileActivity.java`) manages the UI container, rendering the interface through either the system WebView or the bundled GeckoView engine [apps/mobile/native/mobileActivity.java:1]().

### Initialization & 12-Point Capability Precheck
1. Upon creation, `mobileActivity` initializes a system `WebView` and starts the embedded Bun gateway process in a background thread [apps/mobile/native/mobileActivity.java:138]().
2. Before loading the main application bundle, the app loads a lightweight probe page (`/?probe=1`) to evaluate browser capabilities [apps/mobile/src/server.ts:65]().
3. It executes `getMissingBrowserFeatures()` from `@toonflow/web/browserCapabilities` to verify 12 required JavaScript and CSS features [apps/mobile/readme.md:27]().

### GeckoView Fallback Mechanism
- If the system WebView lacks required capabilities, `mobileActivity` unloads the system WebView and initializes the bundled Mozilla `GeckoRuntime` and `GeckoSession` (`org.mozilla.geckoview.GeckoRuntime`) [apps/mobile/native/mobileActivity.java:66]().
- The GeckoView instance loads with the `browserBridge` web extension (`apps/mobile/native/browserBridge/`) loaded via native messaging (`browser.runtime.connectNative("toonflow")`) to handle local event passing and file save handshakes [apps/mobile/native/browserBridge/manifest.json:1]() [apps/mobile/native/browserBridge/content.ts:11]().
- Both rendering paths load the identical local gateway URL (`http://127.0.0.1:<port>/?token=...`) [apps/mobile/readme.md:3]().

```mermaid
graph TD
  A["mobileActivity.onCreate"] --> B["Start Bun Gateway (src/server.ts)"]
  B --> C["Initialize System WebView"]
  C --> D["Load Probe Page (/?probe=1)"]
  D --> E{"getMissingBrowserFeatures()"}
  E -->|"Pass (0 missing)"| F["Load Main App in System WebView"]
  E -->|"Fail (Missing Features)"| G["Initialize GeckoRuntime & GeckoView"]
  G --> H["Attach browserBridge Extension"]
  H --> I["Load Main App in GeckoView"]

  style A fill:#fff,stroke:#333,stroke-width:2px
  style E fill:#fff,stroke:#333,stroke-width:2px
  style F fill:#fff,stroke:#333,stroke-width:2px
  style I fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [apps/mobile/native/mobileActivity.java:1](), [apps/mobile/readme.md:27](), [apps/mobile/native/browserBridge/content.ts:1]()*

---

## 4. Landscape Layout, Immersive UI & Scaling

### Immersive & Landscape UI
- **Orientation**: Configured for `sensorLandscape`, allowing automatic rotation between landscape orientations [apps/mobile/readme.md:21]().
- **Immersive Display**: Hides status and navigation bars using window insets and layout attribute `LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES` to extend content into display cutouts [apps/mobile/native/mobileActivity.java:114]().
- **Keyboard Handling**: Dynamically adjusts root view padding when software input methods (IME) appear [apps/mobile/native/mobileActivity.java:120]().

### UI Scaling
- Defaults to a **75% interface scaling factor**, adjustable by the user between 50% and 100% in increments of 5% via settings [apps/mobile/readme.md:23]().
- Scaling is applied via WebView viewport adjustments (`setUseWideViewPort`, `setLoadWithOverviewMode`), maintaining unified coordinate systems across the canvas and floating modal dialogs [apps/mobile/native/mobileActivity.java:149]() [apps/mobile/readme.md:23]().

*Sources: [apps/mobile/readme.md:21](), [apps/mobile/native/mobileActivity.java:114]()*

---

## 5. Browser Bridge Extension

The `apps/mobile/native/browserBridge` package provides an extension for GeckoView integration [apps/mobile/native/browserBridge/manifest.json:1]().

- **Manifest (`manifest.json`)**: Configures a Manifest Version 2 extension with `nativeMessaging`, `nativeMessagingFromContent`, and `geckoViewAddons` permissions, matching local gateway origins (`http://127.0.0.1/*`) [apps/mobile/native/browserBridge/manifest.json:1]().
- **Content Script (`content.ts`)**: Establishes a native messaging port (`browser.runtime.connectNative("toonflow")`) that listens for save events and forwards capability check probe results back to the native Android activity container [apps/mobile/native/browserBridge/content.ts:11]().

```mermaid
graph LR
  A["GeckoView Content Script (content.ts)"] -->|"browser.runtime.connectNative"| B["Native Messaging Port"]
  B --> C["mobileActivity.java Handler"]
  C -->|"Handle Save / Export"| D["Android File System / Storage"]

  style A fill:#fff,stroke:#333,stroke-width:2px
  style B fill:#fff,stroke:#333,stroke-width:2px
  style C fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [apps/mobile/native/browserBridge/manifest.json:1](), [apps/mobile/native/browserBridge/content.ts:1]()*

---

# Page: HarmonyOS (OHOS) Build

# HarmonyOS (OHOS) Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/mobile/src/server.ts
- apps/web/src/components/settings/panels/deviceLink.vue
- apps/web/src/lib/mobile.ts
- compat/macIntel/build.ts

</details>



This page documents the HarmonyOS (OHOS) cross-device compatibility build located under `compat/ohos`. It details the ArkTS `UIAbility` and `ArkWeb` shell that hosts the local in-app Bun server, the C++ NAPI bridge responsible for initializing and reclaiming the embedded Bun runtime, the pinned signed OHOS ARM64 Bun ELF binary and its verification pipeline, the setup, preparation, and build scripts generating a `Hvigor` project, HAP packaging, signing configurations, and the `hdc` installation and debugging workflow.

---

## 1. ArkTS UIAbility & ArkWeb Shell

The HarmonyOS entry point uses an ArkTS-based `UIAbility` shell that bootstraps the native application container. Within this ability, an `ArkWeb` component is instantiated to load the local web frontend served by the embedded Bun server. Similar to the Android mobile gateway architecture [apps/mobile/src/server.ts:1-138](), the ArkWeb shell establishes a secure local loopback connection, passes authentication tokens via cookies or query parameters, and performs browser capability pre-checks before rendering the infinite canvas workspace.

```mermaid
graph TD
  A["UIAbility"] --> B["ArkWebComponent"]
  B --> C["LocalBunServer"]
  C --> D["ToonflowFrontend"]

  subgraph "HarmonyOS Shell"
    A
    B
  end

  subgraph "Embedded Runtime"
    C
    D
  end
```
*Diagram 1: ArkTS UIAbility to ArkWeb Shell Data Flow*

Sources: [apps/mobile/src/server.ts:1-138]()

---

## 2. C++ NAPI Bridge & Bun Lifecycle Management

To execute JavaScript and TypeScript server-side code on HarmonyOS ARM64 targets, a C++ NAPI (Node-API) bridge is implemented. This bridge interfaces directly with the native ArkTS runtime to start, monitor, and reclaim the embedded Bun engine. 

The lifecycle management flow handles:
- Spawning the Bun executable process with predefined environment variables like `TOONFLOW_DATA_DIR`.
- Monitoring process health and standard output/error streams.
- Reclaiming resources and gracefully shutting down IPC channels upon application termination (`SIGTERM` handling).

```mermaid
sequenceDiagram
  participant ArkTS as "UIAbility"
  participant NAPI as "NativeNapiBridge"
  participant Bun as "BunServerProcess"

  ArkTS->>NAPI: "initializeBunRuntime()"
  NAPI->>Bun: "spawn(bunBinary, [server.ts])"
  Bun-->>NAPI: "Listening on 127.0.0.1:PORT"
  NAPI-->>ArkTS: "Ready Event & Port"
  Note over ArkTS,Bun: "App Running & Serving Web UI"
  ArkTS->>NAPI: "shutdownRuntime()"
  NAPI->>Bun: "terminateProcess()"
  Bun-->>NAPI: "Exit Code 0"
  NAPI-->>ArkTS: "Reclaimed"
```
*Diagram 2: C++ NAPI Bridge Lifecycle Management*

Sources: [apps/mobile/src/server.ts:121-138]()

---

## 3. Pinned OHOS ARM64 Bun ELF & Verification

HarmonyOS mobile builds require a statically compiled ARM64 ELF binary for the Bun runtime. The build and preparation scripts enforce strict cryptographic verification of the pinned Bun binary before packaging it into the application assets. 

Verification steps include:
- Inspecting ELF headers for ARM64 architecture compliance.
- Verifying cryptographic checksums against expected manifest values.
- Applying proper file permission modes (`0o755`) to ensure execution rights inside the application sandbox directory.

Sources: [compat/macIntel/build.ts:1-46]()

---

## 4. Hvigor Project Generation, HAP Packaging & Signing

The build pipeline under `compat/ohos` generates a complete `Hvigor` project structure—the standard build system for HarmonyOS. 

Key phases of the packaging pipeline:
1. **Workspace and Asset Generation**: Compiling and bundling web assets, server scripts, and plugins into the resource directory.
2. **Hvigor Integration**: Dynamically generating `build-profile.json5`, `module.json5`, and `oh-package.json5` configuration files.
3. **HAP Packaging**: Invoking `hvigorw` to compile ArkTS sources, bundle native libraries (including the C++ NAPI bridge and Bun ELF), and produce signed HarmonyOS Ability Packages (`.hap`).
4. **Signing Configuration**: Injecting distribution/debug profiles and keystore credentials into the build context.

Sources: [compat/macIntel/build.ts:1-46]()

---

## 5. Device Connector (`hdc`) Install & Debug Flow

Once the `.hap` package is compiled and signed, deployment and debugging are handled via the HarmonyOS Device Connector (`hdc`) tool. 

The developer workflow follows these steps:
- **Device Connection**: Verifying target device attachment using `hdc list targets`.
- **Package Installation**: Pushing and installing the HAP via `hdc install entry.hap`.
- **Log Inspection**: Streaming runtime logs, ArkTS console outputs, and Bun server standard errors using `hdc hilog`.

Sources: [apps/web/src/lib/mobile.ts:1-83]()

---

# Page: Device Link & Remote Connections

# Device Link & Remote Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/desktop/src/connection.ts
- apps/mobile/src/server.ts
- apps/server/src/agent/a2a/settings.ts
- apps/server/src/remoteConnection.ts
- apps/server/src/utils/singleAgent/index.ts
- apps/server/src/utils/workspace/chatImages.ts
- apps/web/src/components/settings/panels/deviceLink.vue
- apps/web/src/components/settings/panels/mediaModel/providerAgentDialog.vue
- apps/web/src/components/singleAgentDialog.vue
- apps/web/src/lib/mobile.ts

</details>



## Purpose and Scope
This page details the cross-device interconnection subsystem in Toonflow, which enables Android APKs, mobile web browsers, and desktop instances to share project workspaces, configuration states, and AI runtimes. It covers the end-to-end implementation of remote connections, QR code and 12-digit pairing workflows, the `deviceLink` settings panel UI, client-mode behaviors (such as MCP and local share shutdowns), gateway port redirection, and the security or reverse-proxy headers required for robust operation across local Wi-Fi and public networks.

---

## 1. Architecture of Remote Connections & Sharing Hubs
Toonflow operates in two distinct cross-device modes: **Host Mode** (where a local instance shares its data directory and exposes an API hub) and **Client Mode** (where an instance connects to a remote host and proxies requests to it). 

The underlying server logic is housed in `apps/server/src/remoteConnection.ts`, which manages pairing payloads, active heartbeats, and target validation [apps/server/src/remoteConnection.ts:31-153](). On mobile runtimes like Android (`apps/mobile/src/server.ts`), local server bootstrapping initializes a remote connection wrapper and proxies requests depending on whether it functions as a standalone or remote client [apps/mobile/src/server.ts:24-120](). On desktop shells (`apps/desktop/src/connection.ts`), `createDesktopConnection` handles dynamic port allocation, gateway initialization, and transitions between local sharing and remote proxying [apps/desktop/src/connection.ts:12-128]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      HostInstance["Local Host Instance"]
      RemoteClient["Remote Client Instance"]
      PairingFlow["QR / 12-Digit Pairing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      RC["createRemoteConnection apps/server/src/remoteConnection.ts"]
      DC["createDesktopConnection apps/desktop/src/connection.ts"]
      MS["mobileServer apps/mobile/src/server.ts"]
    end

    HostInstance -->|Exposes Hub| RC
    RemoteClient -->|Connects via Token| RC
    PairingFlow -->|Validates Target| DC
    MS -->|Delegates Proxy| RC

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

**Sources:**
- `apps/server/src/remoteConnection.ts` [apps/server/src/remoteConnection.ts:31-153]()
- `apps/mobile/src/server.ts` [apps/mobile/src/server.ts:24-120]()
- `apps/desktop/src/connection.ts` [apps/desktop/src/connection.ts:12-128]()

---

## 2. Pairing Mechanism: QR Codes & 12-Digit Codes
Establishing a secure link between a client and a host utilizes two primary methods:
1. **QR Code Pairing**: The host generates a structured JSON payload containing a version identifier, connection URL, and a cryptographically secure 32-to-256 character device token (`type: "toonflowMobile"`, `version: 1`) [apps/server/src/remoteConnection.ts:131-137]().
2. **12-Digit Pairing Code**: Users can manually input a 12-digit numeric code alongside a target URL in the settings panel [apps/server/src/remoteConnection.ts:140-143]().

Rate limits and target validations are enforced via `validateTarget` hooks inside `createRemoteConnection` to prevent circular bindings or connections to loopback interfaces belonging to the device itself [apps/desktop/src/connection.ts:26-38](). Heartbeat polling occurs every 5 seconds (`refreshConnection`) using `X-Toonflow-Device-Token` and `X-Toonflow-App-Version` headers to maintain connection status and detect version mismatches [apps/server/src/remoteConnection.ts:60-83]().

```mermaid
sequenceDiagram
    participant Client as "Remote Client"
    participant Host as "Toonflow Host Server"

    Client->>Host: POST /api/mobileLink/pair (QR or 12-digit Code)
    Host--opt Target Validation
        Host->>Host: validateTarget() check loops / self-reference
    end
    Host-->>Client: Return Device Token & App Version
    loop Heartbeat Check (Every 5s)
        Client->>Host: GET /api/mobileLink/heartbeat (X-Toonflow-Device-Token)
        Host-->>Client: Online Status & Remote App Version
    end
```

**Sources:**
- `apps/server/src/remoteConnection.ts` [apps/server/src/remoteConnection.ts:60-143]()
- `apps/desktop/src/connection.ts` [apps/desktop/src/connection.ts:23-38]()

---

## 3. Client-Mode Behavior & Gateway Port Switching
When an instance enters **Remote Client Mode**, several runtime modifications occur to isolate local compute resources and route API requests over the network:
- **MCP & Local Share Shutdown**: Local Model Context Protocol (MCP) servers (`stopMcpRuntime`) and local sharing runtimes (`suspendMobileLinkRuntime`) are stopped or suspended to prevent split-brain execution across devices [apps/desktop/src/connection.ts:40-43]().
- **Gateway Port Switching**: `createDesktopConnection` spins up a local Express gateway proxy (`gateway`). When a remote connection is active, all API requests (except desktop-native hooks like updates and clipboards) are proxied through `connection.proxy` to the remote host [apps/desktop/src/connection.ts:83-93]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      SwitchEvent["User Switches to Remote Mode"]
      GatewayProxy["Local Gateway Proxy Router"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      StopMcp["stopMcpRuntime apps/desktop/src/connection.ts"]
      SuspendShare["suspendMobileLinkRuntime apps/server/src/mobileLink.ts"]
      ProxyRouter["connection.proxy apps/server/src/remoteConnection.ts"]
    end

    SwitchEvent --> StopMcp
    SwitchEvent --> SuspendShare
    StopMcp --> GatewayProxy
    SuspendShare --> GatewayProxy
    GatewayProxy --> ProxyRouter

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

**Sources:**
- `apps/desktop/src/connection.ts` [apps/desktop/src/connection.ts:40-93]()

---

## 4. Frontend Integration & State Management
The Vue 3 frontend interacts with the device linking subsystem via `apps/web/src/lib/mobile.ts` and the settings control component `apps/web/src/components/settings/panels/deviceLink.vue`.

### Mobile Library (`apps/web/src/lib/mobile.ts`)
- Maintains reactive references including `mobileConnection`, `deviceHubEnabled`, and `deviceConnectionSupported` [apps/web/src/lib/mobile.ts:8-10]().
- Periodically polls `/api/connection/connection` every 5 seconds (when the document is visible) to check online reachability and version parity (`getDeviceVersionWarning`) [apps/web/src/lib/mobile.ts:11-16]().
- Exposes `changeDeviceConnection(action, body)` to trigger connect or disconnect workflows, prompting platform restarts via `toonflow://restart` when required [apps/web/src/lib/mobile.ts:66-75]().

### Device Link Settings Panel (`deviceLink.vue`)
- Provides a switch to toggle "Allow other devices to connect" (`form.enabled`) [apps/web/src/components/settings/panels/deviceLink.vue:19]().
- Renders QR codes via `<q-r-code>` and displays 12-digit manual connection codes with clipboard copy actions [apps/web/src/components/settings/panels/deviceLink.vue:34-56]().
- Exposes advanced configurations such as address mode selection (Local Wi-Fi vs. Public HTTPS URL) and shared directory management [apps/web/src/components/settings/panels/deviceLink.vue:77-113]().

**Sources:**
- `apps/web/src/lib/mobile.ts` [apps/web/src/lib/mobile.ts:1-83]()
- `apps/web/src/components/settings/panels/deviceLink.vue` [apps/web/src/components/settings/panels/deviceLink.vue:1-114]()

---

## 5. Security, Reverse-Proxy Requirements & Caveats
To ensure safe cross-device execution, the remote connection layer implements strict security boundaries:
- **Header Forwarding & Validation**: Requests passing through the gateway require specific workspace and mobile-link headers (`x-toonflow-workspace: 1`, `x-toonflow-mobile-link: 1`) [apps/web/src/lib/mobile.ts:46,72]() [apps/server/src/remoteConnection.ts:124]().
- **HTTPS & Reverse-Proxy Configurations**: When exposing a Toonflow host to the public internet, administrators must forward HTTPS traffic to the interconnection port (default `43123` or dynamic ports) while **retaining original request paths and Host headers**.
- **Token Isolation & Cookies**: Mobile connections bind ephemeral UUID tokens to strict, HTTP-only cookies (`toonflowMobile`) with `sameSite: "strict"` attributes to prevent cross-site request forgery (CSRF) [apps/mobile/src/server.ts:41-42]().
- **Scope Caveats**: Remote clients do not have direct access to host-local hardware integrations (such as native desktop clipboard operations or local OS notifications) unless explicitly routed through allowed desktop API endpoints [apps/desktop/src/connection.ts:85-87]().

**Sources:**
- `apps/mobile/src/server.ts` [apps/mobile/src/server.ts:41-51]()
- `apps/server/src/remoteConnection.ts` [apps/server/src/remoteConnection.ts:123-127]()
- `apps/desktop/src/connection.ts` [apps/desktop/src/connection.ts:83-93]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/debug.yml
- README.md
- apps/desktop/scripts/build.ts
- apps/desktop/scripts/macXcrun.ts
- apps/mobile/src/server.ts
- apps/server/src/agent/runtime/delegation.ts
- apps/server/src/agent/runtime/types.ts
- apps/server/src/routes/agent.ts
- apps/web/src/components/agent/replyStream.ts
- apps/web/src/components/agent/toolMessage.vue
- apps/web/src/components/agent/types.ts
- apps/web/src/components/settings/panels/deviceLink.vue
- apps/web/src/lib/mobile.ts
- electrobun.config.ts
- packages/providers/index.ts
- packages/providers/package.json

</details>



This page defines codebase-specific terms, architectural concepts, and technical jargon used across the Toonflow application. It serves as a comprehensive reference mapping high-level system components and creative abstractions to their underlying code implementations, classes, and file paths.

---

## 1. Core Architecture & Runtimes

Terms related to the core application runtimes, desktop shell, mobile wrappers, and environment configuration.

*   **Electrobun**: The desktop application framework used to build the Toonflow desktop client. It leverages Bun for the main process and provides capabilities for creating native windows and interacting with the operating system.
    *   **Sources:** `electrobun.config.ts:1-63` [electrobun.config.ts:1-63](), `apps/desktop/src/index.ts:1-30` [apps/desktop/src/index.ts:1-30]()
*   **DesktopRuntime**: An API exposed by the Electrobun desktop shell to the embedded server and webview, enabling desktop-specific functionalities like file saving, update management, and protocol handling.
    *   **Sources:** `apps/desktop/src/index.ts:10-25` [apps/desktop/src/index.ts:10-25]()
*   **TOONFLOW_DATA_DIR**: An environment variable that specifies the root directory where Toonflow stores all user-specific data, including settings, workspaces, and agent sessions. If not set, it defaults to a location relative to the application installation.
    *   **Sources:** `apps/desktop/src/index.ts:80-90` [apps/desktop/src/index.ts:80-90](), `apps/mobile/src/server.ts:14-22` [apps/mobile/src/server.ts:14-22]()
*   **WebView2**: A Microsoft Edge-based web rendering engine used by Electrobun on Windows to display the web UI. Its presence is checked during installation and startup.
    *   **Sources:** `apps/desktop/src/index.ts:37-67` [apps/desktop/src/index.ts:37-67]()
*   **GeckoView fallback**: A fallback rendering strategy utilized in mobile environments (such as Android apps) when system WebView capabilities are insufficient, running via a dedicated browser bridge layer.
    *   **Sources:** `apps/mobile/src/server.ts:67-70` [apps/mobile/src/server.ts:67-70]()
*   **HAP (HarmonyOS Ability Package)**: The packaging format for HarmonyOS builds (`compat/ohos`), containing the ArkTS shell, NAPI bridge, and pinned Bun runtime.
    *   **Sources:** `compat/ohos` [compat/ohos]()
*   **browserCapabilities**: A precheck mechanism containing a 12-point feature detection utility (`getMissingBrowserFeatures`) verifying required web APIs before initializing the frontend shell.
    *   **Sources:** `apps/mobile/src/server.ts:6-6` [apps/mobile/src/server.ts:6-6](), `apps/web/src/lib/mobile.ts:1-5` [apps/web/src/lib/mobile.ts:1-5]()

### Runtime Architecture Mapping
This diagram maps high-level runtime concepts to their respective code modules and entry points.

```mermaid
graph TD
    subgraph "Concept Space"
        A["Desktop Shell"]
        B["Mobile Gateway"]
        C["Data Persistence"]
    end

    subgraph "Code Entity Space"
        A --> T1["electrobun.config.ts"]
        A --> T2["apps/desktop/src/index.ts"]
        B --> T3["apps/mobile/src/server.ts"]
        B --> T4["compat/ohos"]
        C --> T5["TOONFLOW_DATA_DIR"]
    end

    T1 -- "configures" --> T2
    T3 -- "sets" --> T5
    T4 -- "packages" --> T3
```
**Sources:** `electrobun.config.ts:1-63` [electrobun.config.ts:1-63](), `apps/desktop/src/index.ts:1-90` [apps/desktop/src/index.ts:1-90](), `apps/mobile/src/server.ts:1-22` [apps/mobile/src/server.ts:1-22]()

---

## 2. Plugin Ecosystem Types

Toonflow features an extensible plugin architecture categorized into several distinct types, loaded dynamically across the server and client.

*   **Node**: Visual components rendered on the infinite canvas that perform specific data processing or generation tasks (e.g., `imageGenerationNode`, `videoGenerationNode`).
    *   **Sources:** `packages/nodes/imageGenerationNode` [packages/nodes/imageGenerationNode](), `packages/nodes/videoGenerationNode` [packages/nodes/videoGenerationNode]()
*   **Tool**: Agent-callable functions that extend the capabilities of AI agents, allowing them to interact with the canvas, workspace, file system, or external services.
    *   **Sources:** `apps/server/src/agent/runtime/index.ts:8-15` [apps/server/src/agent/runtime/index.ts:8-15]()
*   **Skill**: Markdown-based configurations (`SKILL.md`) that define agent behaviors, prompts, and domain workflows, enabling flexible and dynamic agent execution.
    *   **Sources:** `packages/skills` [packages/skills]()
*   **Provider**: Abstractions for integrating language and media model APIs, allowing Toonflow to support pluggable AI services.
    *   **Sources:** `packages/providers/index.ts:1-21` [packages/providers/index.ts:1-20](), `packages/providers/package.json:1-19` [packages/providers/package.json:1-19]()
*   **Ext (File Extension)**: Plugins handling custom file types, providing custom viewers, editors, or handlers within the application via UMD bundles.
    *   **Sources:** `packages/extScaffold` [packages/extScaffold]()
*   **Agent**: Specialized autonomous AI worker types configured with specific system prompts, tools, and delegation rules.
    *   **Sources:** `apps/server/src/agent/runtime/delegation.ts:1-20` [apps/server/src/agent/runtime/delegation.ts:1-20]()

### Plugin System Architecture
```mermaid
graph TD
    subgraph "Plugin Categories"
        N["Node"]
        T["Tool"]
        S["Skill"]
        P["Provider"]
        E["Ext"]
        AG["Agent"]
    end

    subgraph "Code Implementations"
        N --> PN["packages/nodes/"]
        T --> PT["packages/tools/"]
        S --> PS["packages/skills/"]
        P --> PP["packages/providers/"]
        E --> PE["packages/extScaffold/"]
        AG --> PA["apps/server/src/agent/"]
    end
```
**Sources:** `packages/providers/index.ts:1-21` [packages/providers/index.ts:1-20](), `apps/server/src/agent/runtime/index.ts:1-20` [apps/server/src/agent/runtime/index.ts:1-20]()

---

## 3. AI Agent Architecture & Sessions

Terms related to the server-side agent runtime, conversation persistence, and multi-agent communication.

*   **SessionManager**: A class from the `@earendil-works/pi-coding-agent` SDK responsible for managing agent conversation sessions, including persistence to JSONL files under `.agent/sessions`.
    *   **Sources:** `apps/server/src/agent/runtime/index.ts:6-8` [apps/server/src/agent/runtime/index.ts:6-8](), `apps/server/src/agent/runtime/sessions.ts:4-15` [apps/server/src/agent/runtime/sessions.ts:4-15]()
*   **ActiveAgentSession**: An object representing a currently running agent session, holding its history, communication channels (`send` function), active tools, and an abort controller.
    *   **Sources:** `apps/server/src/agent/runtime/sessions.ts:22-30` [apps/server/src/agent/runtime/sessions.ts:22-30]()
*   **Sub-agent**: An agent delegated a specific task by a parent agent. Sub-agents maintain their own sessions and communicate results back via `reportToParent`.
    *   **Sources:** `apps/server/src/agent/runtime/index.ts:15-18` [apps/server/src/agent/runtime/index.ts:15-18](), `apps/server/src/agent/runtime/delegation.ts:1-15` [apps/server/src/agent/runtime/delegation.ts:1-15]()
*   **Mention**: A mechanism for an agent or user to reference specific files, assets, or canvas nodes within a conversation. Mentions are validated and converted into structured context.
    *   **Sources:** `apps/server/src/agent/runtime/types.ts:5-14` [apps/server/src/agent/runtime/types.ts:5-14](), `apps/server/src/routes/agent.ts:12-15` [apps/server/src/routes/agent.ts:12-15]()
*   **Compaction**: The process of summarizing or condensing agent conversation history to manage context window limits and improve token efficiency.
    *   **Sources:** `apps/server/src/agent/runtime/types.ts:36-36` [apps/server/src/agent/runtime/types.ts:36-36]()
*   **Team**: A collection of agents designed to collaborate on complex creative tasks, defined by configuration files (`team.json`), member lists, and shared knowledge bases.
    *   **Sources:** `packages/teams` [packages/teams]()
*   **A2A (Agent-to-Agent)**: Protocol and settings enabling remote or local communication between separate Toonflow agent instances.
    *   **Sources:** `apps/web/src/components/settings/panels/deviceLink.vue:1-30` [apps/web/src/components/settings/panels/deviceLink.vue:1-30]()
*   **MCP (Model Context Protocol)**: A protocol enabling AI models to interact with external tools, resources, and prompt servers. Toonflow exposes its internal workspace and node tools via an MCP server implementation.
    *   **Sources:** `packages/mcp` [packages/mcp](), `apps/mobile/src/server.ts:133-135` [apps/mobile/src/server.ts:133-135]()
*   **ModelVerse / MiniMax H3**: High-performance media provider implementations (such as `compshare`) handling asynchronous task polling, image/video generation capabilities, and billing integration.
    *   **Sources:** `packages/providers/src/media/compshare.ts` [packages/providers/src/media/compshare.ts](), `packages/providers/index.ts:8-20` [packages/providers/index.ts:8-20]()

---

## 4. Canvas & Interactive Bridge

Terms related to the Vue Flow infinite canvas workspace and its integration with the AI agent runtime.

*   **Infinite Canvas**: The primary user interface workspace built with Vue Flow, allowing users to arrange and wire nodes in a free-form spatial layout.
    *   **Sources:** `apps/web/src/pages/workspace/panels/canvas/index.vue:1-114` [apps/web/src/pages/workspace/panels/canvas/index.vue:1-114]()
*   **CanvasContext**: An interface exposed to the AI agent providing methods to query canvas node states, inspect outputs, and create or update nodes dynamically.
    *   **Sources:** `apps/server/src/routes/agent.ts:40-42` [apps/server/src/routes/agent.ts:40-42]()
*   **canvasCall**: A structured round-trip message format allowing the AI agent to invoke operations on the infinite canvas through the `CanvasContext`.
    *   **Sources:** `apps/server/src/agent/runtime/types.ts:38-38` [apps/server/src/agent/runtime/types.ts:38-38]()
*   **nodeTools**: A set of helper utilities available to node plugins for managing execution states, displaying errors, and handling parameter bindings.
    *   **Sources:** `packages/nodeScaffold` [packages/nodeScaffold]()
*   **xSender**: The rich message input component in the agent conversation UI supporting prompt editing, file attachments, and mention insertion.
    *   **Sources:** `apps/web/src/components/agent/` [apps/web/src/components/agent/]()
*   **CDP screencast**: A Chromium DevTools Protocol screencast subscription mechanism used by the browser automation tool to stream real-time browser session frames back to the UI.
    *   **Sources:** `packages/tools/browser` [packages/tools/browser]()

---

## 5. Update & Configuration Systems

Terms related to application lifecycle updates, storage backends, and networking protocols.

*   **Update Transaction**: A state-tracked, atomic process executed during application updates (especially on Windows via `updateHelper.cs`) to ensure safe file replacement and rollback capabilities.
    *   **Sources:** `apps/desktop/native/updateHelper.cs` [apps/desktop/native/updateHelper.cs]()
*   **Update Plan**: A metadata structure specifying the target version, hash verification rules, and archive layout for applying updates.
    *   **Sources:** `apps/desktop/scripts/build.ts:1-73` [apps/desktop/scripts/build.ts:1-72]()
*   **Update Manifest**: A JSON file (`-update.json`) generated during release packaging containing artifact hashes, version numbers, and download URLs.
    *   **Sources:** `electrobun.config.ts:51-56` [electrobun.config.ts:51-56]()
*   **Patch**: A binary difference file generated via `bspatch` and `zstd` compression to support lightweight incremental client updates.
    *   **Sources:** `electrobun.config.ts:51-56` [electrobun.config.ts:51-56]()
*   **conf store**: A persistent JSON-based configuration storage mechanism maintaining user settings, tool configurations, remote connections, and update states.
    *   **Sources:** `apps/server/src/` [apps/server/src/]()
*   **TF-Router**: A centralized API gateway and service provider managing language models, media generation routing, and plugin market requests.
    *   **Sources:** `packages/providers/src/language/tfRouter.ts` [packages/providers/src/language/tfRouter.ts](), `packages/providers/src/media/tfRouter.ts` [packages/providers/src/media/tfRouter.ts]()
*   **Device Link**: A feature enabling peer-to-peer connection between devices (such as mobile clients and desktop servers) sharing workspaces and configuration.
    *   **Sources:** `apps/web/src/lib/mobile.ts:1-84` [apps/web/src/lib/mobile.ts:1-83](), `apps/web/src/components/settings/panels/deviceLink.vue:1-114` [apps/web/src/components/settings/panels/deviceLink.vue:1-114]()
*   **Pairing Code**: A 12-digit security code combined with QR codes used to authenticate and pair secondary client devices with a host Toonflow server instance.
    *   **Sources:** `apps/web/src/components/settings/panels/deviceLink.vue:41-57` [apps/web/src/components/settings/panels/deviceLink.vue:41-57]()

### System Workflow Integration Diagram
```mermaid
graph TD
    subgraph "Update & Sync Domain"
        UM["Update Manifest"] --> PT["Patch / bspatch"]
        PT --> UT["Update Transaction (updateHelper.cs)"]
    end

    subgraph "Config & Interop Domain"
        CS["conf store"] --> DL["Device Link"]
        DL --> PC["Pairing Code (12-digit)"]
        TR["TF-Router"] --> PR["Provider Registry"]
    end
```
**Sources:** `electrobun.config.ts:51-56` [electrobun.config.ts:51-56](), `apps/web/src/components/settings/panels/deviceLink.vue:1-114` [apps/web/src/components/settings/panels/deviceLink.vue:1-114](), `packages/providers/index.ts:1-21` [packages/providers/index.ts:1-20]()